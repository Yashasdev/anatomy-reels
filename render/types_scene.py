"""The 3D layer of a "types" video made of real anatomy parts (format "types", items with "scene": "parts"). Runs
inside Blender:

    blender -b --factory-startup --python render/types_scene.py -- '<json spec>'

The same studio, camera moves, timeline and label pins as render/fracture_scene.py (which still draws the fracture
video by itself), but each type is any set of Z-Anatomy parts with something happening to it: a joint moving through
its range, a ligament tearing, a kneecap sliding out. anatomy/types.py passes, per type, a "show" block:

  "model": "knee"                      assets/models/<model>.blend
  "parts": [names]                     what's on screen (default: every part in the model)
  "orient": [rx, ry, rz]               degrees, turns the body coordinates (z up, -y front) to face the camera
  "frame": [[x0, y0, z0], [x1, y1, z1]] body-coordinate box the wide shot fits (default: the parts' box)
  "smooth": [names]                    subdivided first (the atlas menisci are low-poly)
  "moves": [{"parts": [names], "pivot": P, "keys": [[t, rx, ry, rz, tx, ty, tz], ...]}]
                                       rigid groups turning (degrees, body axes) and sliding (metres) about a pivot;
                                       t is seconds after the event; before the first key the group holds that pose.
                                       Optional "axes": {"x": [P, P], "z": [P, P]}: turn and slide about these
                                       directions instead of the body's (the atlas hand is tilted and curled, so a
                                       finger bends toward the palm about the line across the knuckles)
  "bands": [{"name", "from": P, "to": P, "width", "thick", "kind"}]
                                       a strap (tendon, ligament) drawn between two points; it stretches between the
                                       groups its ends belong to
  "spans": [{"part", "from": P, "to": P}]  an atlas part hooked between two groups, so it stretches with them
  "tears": [{"part", "at": P, "normal": [x, y, z], "gap": m, "delay": s}]
                                       the part splits along a plane at the event (+ delay) and the halves pull apart
  "lit": [names]                       glow yellow for the whole type, so the eye finds them
  "hurt": [names]                      turn red at the event
  "ghost": [names]                     see-through (an X-ray look), so a ligament inside the joint shows
  "pin": P, "focus": P, "zoom": 0.5    the label's pin, the point the camera closes in on, close distance / wide
P (a point) is {"part": name, "at": [fx, fy, fz]}: fractions of that part's box in body coordinates, snapped to the
part's nearest vertex; or {"xyz": [x, y, z]} in body coordinates. A point's group is the group of its part.

spec: {"root", "out", "fps", "width", "height", "samples", "frames", "timeline", "shows": {name: show}, "only"}
"""

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Matrix, Vector, kdtree

spec = json.loads(sys.argv[sys.argv.index("--") + 1])
ROOT = Path(spec["root"])
FPS = spec.get("fps", 30)
scene = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
SHOWS = spec["shows"]


# --- materials (the bone is the fracture video's) ----------------------------------------------------------------
def material(name, rgb, roughness, sss=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = roughness
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.004, 0.003, 0.002)
    return m


def bumped(m, scale, strength):
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])


KINDS = {  # base colour, roughness, subsurface
    "bone": ((0.74, 0.69, 0.60), 0.5, 0.12),
    "ligament": ((0.86, 0.80, 0.66), 0.35, 0.2),   # glossy white-cream, a shade off the bone
    "cartilage": ((0.62, 0.76, 0.86), 0.3, 0.25),  # the menisci: pale blue, as atlases draw them
    "muscle": ((0.45, 0.07, 0.07), 0.45, 0.1),
}
LIT, HURT = (0.96, 0.82, 0.10), (0.85, 0.06, 0.05)


def kind_of(name):
    n = name.lower()
    if "menisc" in n or "labrum" in n:
        return "cartilage"
    if "ligament" in n or "tendon" in n:
        return "ligament"
    if "muscle" in n:
        return "muscle"
    return "bone"


def part_material(tag, kind, lit=False, hurt=False):
    """A material of its own (so its colour can be keyed): the kind's colour mixed toward yellow or red."""
    rgb, rough, sss = KINDS[kind]
    m = material(tag, rgb, rough, sss)
    if kind == "bone":
        bumped(m, 260, 0.06)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    if lit or hurt:
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.inputs["A"].default_value = (*rgb, 1)
        mix.inputs["B"].default_value = (*(HURT if hurt else LIT), 1)
        mix.inputs["Factor"].default_value = 1.0 if lit and not hurt else 0.0
        nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
        nt.links.new(mix.outputs["Result"], b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 0.35 if lit and not hurt else 0.0
        if lit and hurt:  # yellow first, then red at the event
            mix.inputs["A"].default_value = (*LIT, 1)
            b.inputs["Emission Strength"].default_value = 0.35
        m["mix"] = mix.name
    return m


def ghost(m, alpha=0.22):
    m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = alpha
    m.surface_render_method = "BLENDED"
    m.use_transparency_overlap = False


# --- loading -------------------------------------------------------------------------------------------------
LIB = {}


def library(model):
    if model not in LIB:
        with bpy.data.libraries.load(str(ROOT / "assets" / "models" / f"{model}.blend")) as (src, dst):
            dst.objects = src.objects
        LIB[model] = {o.name.split(".0")[0] if o.name[-4:-3] == "." and o.name[-3:].isdigit() else o.name: o
                      for o in dst.objects if o and o.type == "MESH" and not o.name.startswith("Cross Section")}
    return LIB[model]


def bake(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear()
    o.data = me


def fresh(src, tag, smooth=False):
    """A copy of an atlas part, in body coordinates, unhidden, normals outward, smooth shaded."""
    o = bpy.data.objects.new(f"{tag}:{src.name}", src.data.copy())
    scene.collection.objects.link(o)
    o.matrix_world = src.matrix_world.copy()
    o.data.transform(o.matrix_world)
    o.matrix_world = Matrix()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(o.data)
    bm.free()
    if smooth:
        m = o.modifiers.new("smooth", "SUBSURF")
        m.levels = m.render_levels = 2
        bake(o)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def box(objs):
    pts = [o.matrix_world @ v.co for o in objs for v in o.data.vertices]
    return (Vector([min(p[i] for p in pts) for i in range(3)]), Vector([max(p[i] for p in pts) for i in range(3)]))


def band_mesh(name, a, b, width, thick, n=24):
    """A rounded strap from a to b (body coordinates), widest in the middle like a real ligament."""
    axis = (b - a)
    length = axis.length
    d = axis.normalized()
    side = d.cross(Vector((0, -1, 0)))
    side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
    up = side.cross(d).normalized()
    bm = bmesh.new()
    rings, m = [], 10
    for i in range(n + 1):
        s = i / n
        c = a + axis * s
        w = width * (0.75 + 0.25 * math.sin(math.pi * s))
        ring = []
        for j in range(m):
            ang = 2 * math.pi * j / m
            ring.append(bm.verts.new(c + side * math.cos(ang) * w / 2 + up * math.sin(ang) * thick / 2))
        rings.append(ring)
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(m):
            bm.faces.new((r0[j], r0[(j + 1) % m], r1[(j + 1) % m], r1[j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    for p in o.data.polygons:
        p.use_smooth = True
    return o, length


def split(o, point, normal):
    """Two halves of o on either side of a plane, each closed over the cut."""
    halves = []
    for keep_pos in (True, False):
        h = bpy.data.objects.new(o.name + ("+" if keep_pos else "-"), o.data.copy())
        scene.collection.objects.link(h)
        bm = bmesh.new()
        bm.from_mesh(h.data)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=point, plane_no=normal,
                                     clear_inner=keep_pos, clear_outer=not keep_pos)
        cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if cut:
            bmesh.ops.holes_fill(bm, edges=cut, sides=0)
        bm.to_mesh(h.data)
        bm.free()
        for p in h.data.polygons:
            p.use_smooth = True
        halves.append(h)
    return halves


# --- one type's assembly --------------------------------------------------------------------------------------
H0 = 0.42  # every assembly's wide shot is this tall (the femur in the fracture video is 0.45)


class Show:
    def __init__(self, name, s, tag):
        s = json.loads(json.dumps(s))  # a copy: the moves get their pivots filled in
        self.name, self.s = name, s
        lib = library(s["model"])
        wanted = s.get("parts") or list(lib)
        self.parts = {n: fresh(lib[n], tag, n in s.get("smooth", [])) for n in wanted}
        self.lit, self.hurt = set(s.get("lit", [])), set(s.get("hurt", []))
        self.mats = {}
        for n, o in self.parts.items():
            m = part_material(f"{tag}:{n}", kind_of(n), n in self.lit, n in self.hurt)
            if n in s.get("ghost", []):
                ghost(m)
            o.data.materials.clear()
            o.data.materials.append(m)
            self.mats[n] = m
        # the root: body coordinates -> centred, turned and scaled to the standard height
        lo, hi = (Vector(s["frame"][0]), Vector(s["frame"][1])) if s.get("frame") else box(self.parts.values())
        centre = (lo + hi) / 2
        rot = Euler([math.radians(a) for a in s.get("orient", [0, 0, 0])]).to_matrix().to_4x4()
        corners = [rot @ Vector((x, y, z)) - rot @ centre for x in (lo.x, hi.x) for y in (lo.y, hi.y) for z in (lo.z, hi.z)]
        h = max(c.z for c in corners) - min(c.z for c in corners)
        w = max(c.x for c in corners) - min(c.x for c in corners)
        self.scale = min(H0 / h, H0 * 0.5625 * 0.92 / w)
        self.root = bpy.data.objects.new(f"{tag}:root", None)
        scene.collection.objects.link(self.root)
        self.root_rest = Matrix.Diagonal((self.scale,) * 3 + (1,)) @ rot @ Matrix.Translation(-centre)
        self.root.matrix_basis = self.root_rest
        # groups: 0 is the still part, then one per move
        self.group_of = {n: 0 for n in self.parts}
        self.groups = [self.root]
        self.moves = s.get("moves", [])
        for k, mv in enumerate(self.moves):
            g = bpy.data.objects.new(f"{tag}:g{k + 1}", None)
            scene.collection.objects.link(g)
            g.parent = self.root
            mv["_pivot"] = self.point(mv["pivot"])[0]
            mv["_axes"] = self.axes(mv["axes"]) if mv.get("axes") else Matrix.Identity(3)
            g.location = mv["_pivot"]
            self.groups.append(g)
            for n in mv["parts"]:
                self.group_of[n] = k + 1
        for n, o in self.parts.items():
            self.attach(o, self.group_of[n])
        # straps between two points (and atlas parts hooked the same way)
        self.objs = list(self.parts.values())
        for b in s.get("bands", []):
            (pa, ga), (pb, gb) = self.point(b["from"]), self.point(b["to"])
            o, _ = band_mesh(f"{tag}:{b['name']}", pa, pb, b.get("width", 0.02), b.get("thick", 0.005))
            n = b["name"]
            m = part_material(f"{tag}:{n}", b.get("kind", "ligament"), n in self.lit, n in self.hurt)
            o.data.materials.append(m)
            self.mats[n] = m
            self.parts[n] = o
            self.group_of[n] = ga
            self.attach(o, 0)
            self.hook(o, pa, pb, ga, gb)
            self.objs.append(o)
        for sp in s.get("spans", []):
            o = self.parts[sp["part"]]
            (pa, ga), (pb, gb) = self.point(sp["from"]), self.point(sp["to"])
            o.parent = None
            self.attach(o, 0)
            self.hook(o, pa, pb, ga, gb)
        # tears: the intact part shows until the event, then its two halves
        self.tears = []
        for t in s.get("tears", []):
            o = self.parts[t["part"]]
            p = self.point(t["at"])[0]
            nrm = Vector(t["normal"]).normalized()
            halves = split(o, p, nrm)
            ga, gb = t.get("groups", [self.group_of[t["part"]]] * 2)
            pieces = []
            for h, sign, g in zip(halves, (1, -1), (ga, gb)):
                h.data.materials.clear()
                h.data.materials.append(self.mats[t["part"]])
                rec = bpy.data.objects.new(h.name + ":recoil", None)
                scene.collection.objects.link(rec)
                rec.parent = self.groups[g]
                rec.matrix_parent_inverse = self.inverse(g)
                h.parent = rec
                pieces.append((h, rec, nrm * sign * t.get("gap", 0.004)))
                self.objs.append(h)
            self.tears.append({"part": t["part"], "obj": o, "pieces": pieces, "delay": t.get("delay", 0.0)})
        self.pin_obj, self.pin_co = self.anchor(s["pin"])
        self.focus = self.point(s.get("focus", s["pin"]))[0]
        self.zoom = s.get("zoom", 0.5)

    # where things sit
    def inverse(self, g):
        return Matrix() if g == 0 else Matrix.Translation(-self.moves[g - 1]["_pivot"])

    def attach(self, o, g):
        o.parent = self.groups[g]
        o.matrix_parent_inverse = self.inverse(g)

    def point(self, p):
        """(body-coordinate point, its group) for a point spec."""
        if "xyz" in p:
            return Vector(p["xyz"]), p.get("group", 0)
        if "fit" in p:  # the centre of the sphere that best fits a part's surface near a point (a joint's ball)
            near = self.point({"part": p["fit"], "at": p["at"]})[0]
            vs = [v.co for v in self.parts[p["fit"]].data.vertices if (v.co - near).length < p.get("r", 0.02)]
            return sphere(vs), p.get("group", self.group_of.get(p["fit"], 0))
        o = self.parts[p["part"]]
        vs = [v.co for v in o.data.vertices]
        lo = Vector([min(v[i] for v in vs) for i in range(3)])
        hi = Vector([max(v[i] for v in vs) for i in range(3)])
        want = Vector([lo[i] + (hi[i] - lo[i]) * p["at"][i] for i in range(3)])
        best = min(vs, key=lambda v: (v - want).length) if p.get("snap", True) else want
        return best.copy(), p.get("group", self.group_of.get(p["part"], 0))

    def axes(self, a):
        """A rotation whose columns are the move's own x, y, z (x and z from pairs of points, made square)."""
        x = (self.point(a["x"][1])[0] - self.point(a["x"][0])[0]).normalized()
        z = (self.point(a["z"][1])[0] - self.point(a["z"][0])[0]).normalized()
        y = z.cross(x).normalized()
        z = x.cross(y).normalized()
        return Matrix((x, y, z)).transposed()

    def anchor(self, p):
        """The object a label pin rides on, and the pin in that object's mesh coordinates."""
        co, _ = self.point(p)
        name = p.get("part")
        for t in getattr(self, "tears", []):
            if t["part"] == name:  # pin the half nearest the point
                h = min((h for h, _, _ in t["pieces"]), key=lambda h: min((v.co - co).length for v in h.data.vertices))
                return h, co
        if name in self.parts:
            return self.parts[name], co
        return self.root, co

    def hook(self, o, pa, pb, ga, gb):
        """Vertices follow group ga near pa and gb near pb, blended in between."""
        d = pb - pa
        for g, name, w in ((ga, "A", lambda s: 1 - s), (gb, "B", lambda s: s)):
            vg = o.vertex_groups.new(name=name)
            for v in o.data.vertices:
                s = min(1.0, max(0.0, (v.co - pa).dot(d) / d.length_squared))
                s = s * s * (3 - 2 * s)
                vg.add([v.index], w(s), "REPLACE")
            if g == 0:
                continue  # the still part needs no hook: those vertices stay put
            e = bpy.data.objects.new(o.name + ":hook" + name, None)
            scene.collection.objects.link(e)
            e.parent = self.groups[g]
            e.matrix_parent_inverse = self.inverse(g)
            m = o.modifiers.new("hook" + name, "HOOK")
            m.object, m.vertex_group = e, name
            m.falloff_type = "NONE"
        bpy.context.view_layer.update()
        for m in o.modifiers:
            if m.type == "HOOK":
                m.matrix_inverse = m.object.matrix_world.inverted() @ o.matrix_world

    def all_objects(self):
        return self.objs

    def visible(self, t_event):
        """What's on screen t_event seconds after the event (negative: before it)."""
        out = []
        torn = {t["part"]: t for t in self.tears}
        for n, o in self.parts.items():
            t = torn.get(n)
            if t and t_event >= t["delay"]:
                out += [h for h, _, _ in t["pieces"]]
            else:
                out.append(o)
        return out

    def pose(self, t_event, k=None):
        """Key every moving thing for time t_event at frame k (or just set it, for the chart)."""
        for g, mv in zip(self.groups[1:], self.moves):
            r, tr = sample(mv["keys"], t_event)
            f = mv["_axes"]
            rot = f @ Euler([math.radians(a) for a in r]).to_matrix() @ f.transposed()
            g.rotation_euler = rot.to_euler("XYZ", g.rotation_euler)
            g.location = mv["_pivot"] + f @ Vector(tr)
            if k is not None:
                g.keyframe_insert("rotation_euler", frame=k)
                g.keyframe_insert("location", frame=k)
        for t in self.tears:
            a = ease((t_event - t["delay"]) / 0.35) if t_event >= t["delay"] else 0.0
            for _, rec, off in t["pieces"]:
                rec.location = off * a
                if k is not None:
                    rec.keyframe_insert("location", frame=k)
        for n in self.hurt:
            m = self.mats[n]
            mix = m.node_tree.nodes[m["mix"]]
            b = m.node_tree.nodes["Principled BSDF"]
            f = min(1.0, max(0.0, (t_event - 0.05) / 0.3))
            mix.inputs["Factor"].default_value = f
            b.inputs["Emission Strength"].default_value = (0.35 if n in self.lit else 0.0) * (1 - f) + 0.6 * f
            if k is not None:
                mix.inputs["Factor"].keyframe_insert("default_value", frame=k)
                b.inputs["Emission Strength"].keyframe_insert("default_value", frame=k)


def sphere(vs):
    """Least-squares sphere centre through points (|p|^2 = 2 c.p + k)."""
    import numpy as np
    a = np.array([[2 * v.x, 2 * v.y, 2 * v.z, 1.0] for v in vs])
    b = np.array([v.length_squared for v in vs])
    c = np.linalg.lstsq(a, b, rcond=None)[0]
    return Vector(c[:3])


def ease(t):
    t = min(1.0, max(0.0, t))
    return 1 - (1 - t) ** 3


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def sample(keys, t):
    """Rotation and slide at time t from [[t, rx, ry, rz, (tx, ty, tz)], ...], eased between keys."""
    full = [list(k) + [0.0] * (7 - len(k)) for k in keys]
    if t <= full[0][0]:
        k = full[0]
    elif t >= full[-1][0]:
        k = full[-1]
    else:
        i = next(i for i in range(len(full) - 1) if full[i][0] <= t < full[i + 1][0])
        a, b = full[i], full[i + 1]
        f = smooth((t - a[0]) / (b[0] - a[0]))
        k = [a[j] + (b[j] - a[j]) * f for j in range(7)]
    return k[1:4], k[4:7]


# --- extras (fmt-types-09 on): shapes the atlas lacks, all opt-in, so earlier videos keep their cache keys.
#   "blobs": [{"name", "at": P, "size": [rx, ry, rz], "kind", "square": 0-1, "grow": [t0, t1]}]
#       a rounded solid (a disc between vertebrae, a bulge of disc jelly, a bone spur) centred on P, in P's group;
#       "square" flattens its sides toward a puck; with "grow" it swells from nothing between event + t0 and + t1
#   "model": "cells": no atlas file; red blood cells built here (biconcave discs) with antigen markers: A = lime
#       spikes, B = grey beads, Rh = small blue studs. Parts "<type> <k>" (k 1-4: the slots in CELL_SLOTS) and
#       "<type> <k> A", "<type> <k> B", "<type> <k> Rh" for the markers that type carries
#   "chart_hide": [names] left out of the closing chart's picture (cells flying in, so the chart shows the type)
#   "ghost_alpha": how solid the "ghost" parts stay (default 0.22)
#   "chart_frame": the box the closing chart's picture fits (default "frame"), to crop in on the injury
#   "model": "skeleton": the Z-Anatomy pieces in SKELETON joined, right-side parts mirrored to make the left
#   blobs with "shape": "box", "kind": "slab": a glowing see-through pane (a body plane, fmt-types-12)
#   a "pin" with "group": rides that move's group, so the label's pin slides between two spots (fmt-types-13)
#   "flash_window": [t0, t1]: in the hook montage, play this stretch of the type's timeline (fmt-types-12)
KINDS.update({
    "disc": ((0.70, 0.80, 0.88), 0.35, 0.3),     # intervertebral disc: pale blue-white, like the menisci
    "nucleus": ((0.93, 0.85, 0.55), 0.3, 0.4),   # the disc's soft centre, pushed out
    "nerve": ((0.95, 0.80, 0.28), 0.4, 0.15),    # nerves are drawn yellow in atlases
    "spur": ((0.80, 0.74, 0.62), 0.5, 0.1),      # bone overgrowth, a shade off the bone
    "cell": ((0.42, 0.012, 0.01), 0.3, 0.2),   # a red blood cell
    "antigen_a": ((0.42, 0.86, 0.04), 0.4, 0.0),
    "antigen_b": ((0.56, 0.58, 0.62), 0.25, 0.0),
    "rh": ((0.12, 0.42, 0.98), 0.35, 0.0),
    "slab": ((0.30, 0.78, 1.0), 0.2, 0.0),       # a body plane: a glowing, see-through pane
})
CLUMPED = (0.09, 0.008, 0.02)  # a cell that clumps darkens to this instead of the usual red
import re  # noqa: E402
_kind_of, _part_material = kind_of, part_material


def kind_of(name):
    if re.fullmatch(r"(AB|A|B|O)[+-] \d", name):
        return "cell"
    m = re.fullmatch(r"(AB|A|B|O)[+-] \d (A|B|Rh)", name)
    if m:
        return {"A": "antigen_a", "B": "antigen_b", "Rh": "rh"}[m.group(2)]
    return _kind_of(name)


def part_material(tag, kind, lit=False, hurt=False):
    m = _part_material(tag, kind, lit, hurt)
    if kind == "cell" and hurt:
        m.node_tree.nodes[m["mix"]].inputs["B"].default_value = (*CLUMPED, 1)
    if kind == "slab":
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Color"].default_value = (*KINDS["slab"][0], 1)
        b.inputs["Emission Strength"].default_value = 0.9
        b.inputs["Alpha"].default_value = 0.2
        m.surface_render_method = "BLENDED"
    return m


def blob_mesh(name, centre, size, square=0.0, seg=40, rings=20, box=False):
    bm = bmesh.new()
    if box:  # a thin pane (a body plane), its half-sizes in `size`
        bmesh.ops.create_cube(bm, size=2.0)
        for v in bm.verts:
            v.co = Vector((centre.x + v.co.x * size[0], centre.y + v.co.y * size[1], centre.z + v.co.z * size[2]))
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        o = bpy.data.objects.new(name, me)
        scene.collection.objects.link(o)
        o.visible_shadow = False
        return o
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    for v in bm.verts:
        x, y, z = v.co
        r = math.hypot(x, y)
        if square and r > 1e-6:  # push the sides out toward a puck
            k = r ** (1 - 0.7 * square) / r
            x, y = x * k, y * k
            z = math.copysign(abs(z) ** (1 + 1.5 * square), z) if square > 0.5 else z
        v.co = Vector((centre.x + x * size[0], centre.y + y * size[1], centre.z + z * size[2]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


# --- red blood cells ---

CELL_R = 0.04
CELL_SLOTS = {1: ((0, 0, 0), (42, 0, 14)), 2: ((0.074, -0.004, 0.036), (0, 18, 28)),
              3: ((0.07, 0.006, -0.042), (10, -20, -22)), 4: ((-0.074, 0.004, 0.032), (-8, 15, -30))}
CELL_TYPES = {"O+": "Rh", "O-": "", "A+": "A Rh", "A-": "A", "B+": "B Rh", "B-": "B", "AB+": "A B Rh", "AB-": "A B"}


def cell_height(r):
    """Half-thickness of a red cell at radius r (Evans and Fung's shape), scaled to CELL_R."""
    s = min(1.0, r / CELL_R) ** 2
    return CELL_R * 0.5 * math.sqrt(max(0.0, 1 - s)) * (0.207 + 2.003 * s - 1.123 * s * s) * 0.82


def cell_body(seg=64, rings=40):
    """A biconcave disc in the x-z plane (its faces look along y), as (verts, faces)."""
    verts, faces = [], []
    for i in range(rings + 1):
        th = math.pi * i / rings
        r = CELL_R * math.sin(th)
        y = -math.copysign(cell_height(r) + 0.0012 * math.sin(th) ** 8, math.cos(th) if i != rings // 2 else 1) \
            if i != rings // 2 else 0.0
        for j in range(seg):
            ph = 2 * math.pi * j / seg
            verts.append((r * math.cos(ph), y, r * math.sin(ph)))
    for i in range(rings):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    return verts, faces


def surface(n, rng):
    """n points spread over the cell's surface, with their outward normals (more on the rim, where they show)."""
    pts = []
    golden = math.pi * (3 - math.sqrt(5))
    for i in range(n):
        u = (i + 0.5) / n
        th = math.acos(1 - 2 * u)
        ph = golden * i
        r = CELL_R * math.sin(th) ** 0.6
        side = -1 if th < math.pi / 2 else 1
        y = side * (cell_height(r) + 0.0004)
        dr = 1e-4
        slope = (cell_height(min(CELL_R, r + dr)) - cell_height(max(0.0, r - dr))) / (2 * dr)
        nrm = Vector((-side * slope * math.cos(ph), side, -side * slope * math.sin(ph)))
        if r > CELL_R * 0.93:  # the rim faces outward
            nrm = Vector((math.cos(ph), side * 0.3, math.sin(ph)))
        pts.append((Vector((r * math.cos(ph), y, r * math.sin(ph))), nrm.normalized()))
    return pts


def marker_mesh(name, kind, pts, size):
    bm = bmesh.new()
    for p, n in pts:
        if kind == "A":  # a spike: a cone on the surface
            res = bmesh.ops.create_cone(bm, cap_ends=True, segments=8, radius1=size * 0.45, radius2=0.0, depth=size * 1.6)
            off = 0.8 * size
        elif kind == "B":  # a bead on a short stalk
            res = bmesh.ops.create_icosphere(bm, subdivisions=2, radius=size * 0.55)
            off = 0.75 * size
        else:  # Rh: a squat stud
            res = bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=size * 0.42, radius2=size * 0.42, depth=size * 0.7)
            off = 0.3 * size
        rot = n.to_track_quat("Z", "Y").to_matrix().to_4x4()
        bmesh.ops.transform(bm, matrix=Matrix.Translation(p + n * off) @ rot, verts=res["verts"])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    for f in o.data.polygons:
        f.use_smooth = True
    return o


def cell_library():
    import random
    out = {}
    bv, bf = cell_body()
    for t, marks in CELL_TYPES.items():
        for k, (loc, rot) in CELL_SLOTS.items():
            m = Matrix.Translation(loc) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
            me = bpy.data.meshes.new(f"{t} {k}")
            me.from_pydata(bv, [], bf)
            o = bpy.data.objects.new(f"{t} {k}", me)
            o.matrix_world = m
            out[o.name] = o
            rng = random.Random(f"{t}{k}")
            spots = surface(170, rng)
            rng.shuffle(spots)
            have = marks.split()
            i = 0
            for kind, n, size in (("A", 52, 0.0046), ("B", 52, 0.0046), ("Rh", 26, 0.0042)):
                if kind not in have:
                    continue
                mk = marker_mesh(f"{t} {k} {kind}", kind, spots[i:i + n], size)
                i += n
                mk.matrix_world = m
                out[mk.name] = mk
    return out


_library = library


SKELETON = ("head", "spine", "chest", "pelvis", "shoulder", "forearm", "leg")  # these share body coordinates


def library(model):
    if model == "cells":
        if model not in LIB:
            LIB[model] = cell_library()
        return LIB[model]
    if model == "skeleton":  # a whole skeleton: the pieces joined, each right-side part mirrored to make the left
        if model not in LIB:
            out = {}
            for piece in SKELETON:
                for n, o in _library(piece).items():
                    if _kind_of(n) == "bone":  # bones only (the shoulder model has muscles and a labrum too)
                        out.setdefault(n, o)
            for n, o in list(out.items()):
                if n.endswith(".r") and n[:-2] + ".l" not in out:
                    m = bpy.data.objects.new(n[:-2] + ".l", o.data)
                    m.matrix_world = Matrix.Diagonal((-1, 1, 1, 1)) @ o.matrix_world
                    out[n[:-2] + ".l"] = m
            LIB[model] = out
        return LIB[model]
    return _library(model)


_show_init, _show_visible, _show_pose = Show.__init__, Show.visible, Show.pose


def _init(self, name, s, tag):
    blobs = {b["name"] for b in s.get("blobs", [])}
    later = {key: s[key] for key in ("pin", "focus") if s.get(key, {}).get("part") in blobs}
    framed = {"frame": s["chart_frame"]} if s.get("chart_frame") and tag.endswith("_grid") else {}
    _show_init(self, name, {**s, **{key: {"xyz": [0, 0, 0]} for key in later}, **framed}, tag)
    self.tag, self.grows = tag, []
    if s.get("ghost_alpha"):  # "ghost_alpha": how solid the see-through parts stay (default 0.22)
        for n in s.get("ghost", []):
            self.mats[n].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = s["ghost_alpha"]
            self.mats[n].surface_render_method = "DITHERED"  # no sorting stripes on what shows through
    for b in s.get("blobs", []):
        p, g = self.point(b["at"])
        n = b["name"]
        o = blob_mesh(f"{tag}:{n}", p, b["size"], b.get("square", 0.0), box=b.get("shape") == "box")
        m = part_material(f"{tag}:{n}", b.get("kind", "disc"), n in self.lit, n in self.hurt)
        o.data.materials.append(m)
        self.mats[n] = m
        holder = bpy.data.objects.new(f"{tag}:{n}:grow", None)
        scene.collection.objects.link(holder)
        holder.parent = self.groups[g]
        holder.matrix_parent_inverse = self.inverse(g)
        holder.location = p
        o.parent = holder
        o.matrix_parent_inverse = Matrix.Translation(-p)
        self.parts[n] = o
        self.group_of[n] = g
        self.objs.append(o)
        if b.get("grow"):
            self.grows.append((holder, b["grow"]))
    if "pin" in later:
        self.pin_obj, self.pin_co = self.anchor(later["pin"])
    if s["pin"].get("group"):  # a pin that rides a move's group (it slides from one spot to another)
        co, g = self.point(s["pin"])
        e = bpy.data.objects.new(f"{tag}:pin", None)
        scene.collection.objects.link(e)
        e.parent = self.groups[g]
        e.matrix_parent_inverse = self.inverse(g)
        e.location = co
        self.pin_obj, self.pin_co = e, Vector()
    if "focus" in later:
        self.focus = self.point(later["focus"])[0]


def _visible(self, t_event):
    out = _show_visible(self, t_event)
    hide = self.s.get("chart_hide")
    if hide and self.tag.endswith("_grid"):
        gone = {self.parts[n] for n in hide if n in self.parts}
        out = [o for o in out if o not in gone]
    return out


def _pose(self, t_event, k=None):
    _show_pose(self, t_event, k)
    for holder, (t0, t1) in self.grows:
        f = ease((t_event - t0) / max(1e-3, t1 - t0)) if t_event > t0 else 0.0
        holder.scale = (max(1e-3, f),) * 3
        if k is not None:
            holder.keyframe_insert("scale", frame=k)


Show.__init__, Show.visible, Show.pose = _init, _visible, _pose
# --- end extras

# --- breaks (fmt-types-15 on): a tear with "jagged": amp breaks the part the way the fracture video breaks its femur
# (render/fracture_scene.py): a boolean cut along a jagged surface, the cut faces pink spongy marrow with an ivory
# shell near the bone's surface, the halves pushed apart; "chips" bursts bone chips as before. anatomy/types.py leaves
# this block out of the 3D cache key when no tear is jagged.
from mathutils import noise  # noqa: E402

MARROW = material("marrow", (0.80, 0.36, 0.30), 0.8)
_nt = MARROW.node_tree
_tc = _nt.nodes.new("ShaderNodeTexCoord")
_vor = _nt.nodes.new("ShaderNodeTexVoronoi")
_vor.inputs["Scale"].default_value = 650
_nt.links.new(_tc.outputs["Object"], _vor.inputs["Vector"])
_bump = _nt.nodes.new("ShaderNodeBump")
_bump.inputs["Strength"].default_value = 0.35
_nt.links.new(_vor.outputs["Distance"], _bump.inputs["Height"])
_nt.links.new(_bump.outputs["Normal"], _nt.nodes["Principled BSDF"].inputs["Normal"])
_mix = _nt.nodes.new("ShaderNodeMix")  # dark red pits in the pink spongy bone
_mix.data_type = "RGBA"
_mix.inputs["A"].default_value = (0.82, 0.38, 0.32, 1)
_mix.inputs["B"].default_value = (0.45, 0.07, 0.06, 1)
_ramp = _nt.nodes.new("ShaderNodeMapRange")
_ramp.inputs["From Min"].default_value, _ramp.inputs["From Max"].default_value = 0.30, 0.0
_nt.links.new(_vor.outputs["Distance"], _ramp.inputs["Value"])
_nt.links.new(_ramp.outputs["Result"], _mix.inputs["Factor"])
_depth = _nt.nodes.new("ShaderNodeAttribute")  # within the shell thickness of the surface the cut face is ivory
_depth.attribute_name = "depth"
_rim = _nt.nodes.new("ShaderNodeMapRange")
_rim.inputs["From Min"].default_value, _rim.inputs["From Max"].default_value = 0.0012, 0.0024
_shell = _nt.nodes.new("ShaderNodeMix")
_shell.data_type = "RGBA"
_shell.inputs["A"].default_value = (0.76, 0.71, 0.62, 1)
_nt.links.new(_depth.outputs["Fac"], _rim.inputs["Value"])
_nt.links.new(_rim.outputs["Result"], _shell.inputs["Factor"])
_nt.links.new(_mix.outputs["Result"], _shell.inputs["B"])
_nt.links.new(_shell.outputs["Result"], _nt.nodes["Principled BSDF"].inputs["Base Color"])


def _jag(x, y, amp, seed, freq=110.0):
    v = Vector((x * freq + seed * 7.1, y * freq - seed * 3.3, seed * 1.7))
    return amp * (noise.noise(v) + 0.5 * noise.noise(v * 2.7) + 0.25 * noise.noise(v * 6.1))


def jagged_cutter(name, point, normal, amp, seed, r, far, shell):
    """The half-space on the normal's far side of a jagged surface through point (fracture_scene's halfspace), with
    the jag scaled to this model's size (`shell`: body metres per metre of the fracture video's femur). The grid is
    fine across the bone's cross-section (radius r) and coarse out to `far`, so the whole part is always cut."""
    n = normal.normalized()
    u = n.orthogonal().normalized()
    v = n.cross(u)
    frame = Matrix((u, v, n)).transposed()
    k = 140
    xs = [-far, -far / 3, -r * 1.6] + [-r + 2 * r * i / k for i in range(k + 1)] + [r * 1.6, far / 3, far]
    k = len(xs) - 1
    bm = bmesh.new()
    def grid(z):
        return [[bm.verts.new(point + frame @ Vector((x, y, z(x, y)))) for y in xs] for x in xs]
    taper = lambda x, y: max(0.0, 1 - max(0.0, max(abs(x), abs(y)) - r) / (0.6 * r))  # noqa: E731
    T = grid(lambda x, y: _jag(x / shell, y / shell, amp, seed) * taper(x, y))
    B = grid(lambda x, y: -far)
    for i in range(k):
        for j in range(k):
            bm.faces.new((T[i][j], T[i + 1][j], T[i + 1][j + 1], T[i][j + 1]))
            bm.faces.new((B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j]))
    edge = [(i, 0) for i in range(k)] + [(k, j) for j in range(k)] + [(i, k) for i in range(k, 0, -1)] + \
           [(0, j) for j in range(k, 0, -1)]
    for e, a in enumerate(edge):
        b = edge[(e + 1) % len(edge)]
        bm.faces.new((T[a[0]][a[1]], B[a[0]][a[1]], B[b[0]][b[1]], T[b[0]][b[1]]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(MARROW)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    o.hide_render = True
    return o


def jagged_halves(o, point, normal, amp, seed, shell):
    """o broken in two along a jagged surface, the cut faces marrow with an ivory shell, like the fracture video."""
    vs = [v.co for v in o.data.vertices]
    tree = kdtree.KDTree(len(vs))
    for i, v in enumerate(vs):
        tree.insert(v, i)
    tree.balance()
    n = normal.normalized()
    far = 2 * max((max(v[i] for v in vs) - min(v[i] for v in vs)) for i in range(3))
    slab = [v for v in vs if abs((v - point).dot(n)) < 0.004 and (v - point).length < 0.06]
    r = 1.3 * max([((v - point) - n * (v - point).dot(n)).length for v in slab] or [0.02])
    cutter = jagged_cutter(o.name + ":cut", point, normal, amp, seed, r, far, shell)
    halves = []
    for op in ("INTERSECT", "DIFFERENCE"):
        h = bpy.data.objects.new(o.name + (":a" if op == "INTERSECT" else ":b"), o.data.copy())
        scene.collection.objects.link(h)
        m = h.modifiers.new("cut", "BOOLEAN")
        m.object, m.operation, m.solver = cutter, op, "EXACT"
        m.material_mode = "TRANSFER"
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(h.evaluated_get(dg))
        h.modifiers.clear()
        h.data = me
        depth = me.attributes.get("depth") or me.attributes.new("depth", "FLOAT", "POINT")
        depth.data.foreach_set("value", [tree.find(v.co)[2] / shell for v in me.vertices])
        for p_ in me.polygons:
            p_.use_smooth = True
        halves.append(h)
    bpy.data.objects.remove(cutter)
    return halves  # the far side of the normal first, as split() gives the near (+) side first


_break_init = Show.__init__


def _binit(self, name, s, tag):
    jagged = [t for t in s.get("tears", []) if t.get("jagged")]
    if not jagged:
        return _break_init(self, name, s, tag)
    _break_init(self, name, {**s, "tears": [t for t in s["tears"] if not t.get("jagged")]}, tag)
    self.s = json.loads(json.dumps(s))
    plain = iter(self.tears)
    tears = []
    shell = (H0 / 0.45) / self.scale  # body metres per metre of the fracture video (its femur is 0.45 m on screen)
    for t in s["tears"]:
        if not t.get("jagged"):
            tears.append(next(plain))
            continue
        o = self.parts[t["part"]]
        p = self.point(t["at"])[0]
        nrm = Vector(t["normal"]).normalized()
        b, a = jagged_halves(o, p, nrm, t["jagged"] * shell, t.get("seed", 4), shell)
        ga, gb = t.get("groups", [self.group_of[t["part"]]] * 2)
        pieces = []
        for h, sign, g in zip((a, b), (1, -1), (ga, gb)):
            mats = list(h.data.materials)
            for i, m in enumerate(mats):  # the outside keeps the part's own (lit/hurt) material
                if m and m.name.startswith("marrow"):
                    continue
                h.data.materials[i] = self.mats[t["part"]]
            rec = bpy.data.objects.new(h.name + ":recoil", None)
            scene.collection.objects.link(rec)
            rec.parent = self.groups[g]
            rec.matrix_parent_inverse = self.inverse(g)
            h.parent = rec
            pieces.append((h, rec, nrm * sign * t.get("gap", 0.004)))
            self.objs.append(h)
        tears.append({"part": t["part"], "obj": o, "pieces": pieces, "delay": t.get("delay", 0.0)})
    self.tears = tears


Show.__init__ = _binit
# --- end breaks

# --- pills (fmt-types-16 on): "model": "pills": no atlas file; a generic pharmacy still life built here, z up, front -y:
#   two plain white bottles ("Bottle I" at x < 0, "Bottle A" at x > 0, each with a ribbed "Cap", a paper "Label" and
#   dark "Text" naming the medicine: IBUPROFEN / ACETAMINOPHEN, no brand, logo or trade dress), reddish-brown sugar-coated
#   round "Tablet 1-3" in front of the first and white oblong "Caplet 1-3" in front of the second, with a soft contact
#   "Shadow" under each. anatomy/types.py leaves this block out of the 3D cache key when no show uses them.
KINDS.update({
    "bottle": ((0.93, 0.93, 0.91), 0.38, 0.2),     # white HDPE
    "cap": ((0.95, 0.95, 0.94), 0.5, 0.1),
    "label": ((0.97, 0.965, 0.95), 0.65, 0.0),     # paper
    "ink": ((0.05, 0.06, 0.08), 0.55, 0.0),
    "coat": ((0.24, 0.065, 0.028), 0.2, 0.05),    # a glossy reddish-brown sugar coat
    "caplet": ((0.92, 0.91, 0.88), 0.7, 0.08),     # matte white
    "shadow": ((0.0, 0.0, 0.0), 1.0, 0.0),
})
_kind_of_pills, _library_pills, _material_pills, _init_pills = kind_of, library, part_material, Show.__init__
PILL_KINDS = (("Caplet", "caplet"), ("Tablet", "coat"), ("Bottle", "bottle"), ("Cap ", "cap"), ("Label", "label"),
              ("Text", "ink"), ("Shadow", "shadow"))


def kind_of(name):
    return next((k for pre, k in PILL_KINDS if name.startswith(pre)), None) or _kind_of_pills(name)


def part_material(tag, kind, lit=False, hurt=False):
    if kind != "shadow":
        return _material_pills(tag, kind, lit, hurt)
    m = bpy.data.materials.new(tag)  # black, its alpha from the disc's "shade" (1 in the middle, 0 at the rim)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0, 0, 0, 1)
    b.inputs["Roughness"].default_value = 1.0
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "shade"
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.65
    nt.links.new(at.outputs["Fac"], mul.inputs[0])
    nt.links.new(mul.outputs["Value"], b.inputs["Alpha"])
    m.surface_render_method = "BLENDED"
    return m


def _pinit(self, name, s, tag):
    _init_pills(self, name, s, tag)
    for n, o in self.parts.items():
        if kind_of(n) == "shadow":
            o.visible_shadow = False


def _mesh(name, verts, faces, shade=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    if shade is not None:
        a = me.attributes.new("shade", "FLOAT", "POINT")
        a.data.foreach_set("value", shade)
    me.validate()
    o = bpy.data.objects.new(name, me)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    return o


def lathe(name, prof, centre, seg=96, a0=0.0, a1=360.0, ribs=0, closed=True):
    """A solid (or, with a0/a1, a band) turned about the vertical through centre; angle 0 faces the camera (-y)."""
    n = seg if closed else seg + 1
    verts = []
    for i in range(n):
        th = math.radians(a0 + (a1 - a0) * i / seg)
        for r, z in prof:
            rr = r * (1 + (0.014 * math.cos(th * ribs) if ribs and 0 < r and z > prof[0][1] + 1e-4 and z < prof[-1][1] - 1e-4 else 0))
            verts.append(centre + Vector((rr * math.sin(th), -rr * math.cos(th), z)))
    m = len(prof)
    faces = [(i * m + j, ((i + 1) % n) * m + j, ((i + 1) % n) * m + j + 1, i * m + j + 1)
             for i in range(seg) for j in range(m - 1)]
    return _mesh(name, verts, faces)


def disc(name, centre, rx, ry, seg=48, rings=6):
    """A flat, soft shadow: rings of vertices whose "shade" falls from 1 in the middle to 0 at the rim."""
    verts, shade = [centre + Vector((0, 0, 0.0002))], [1.0]
    for k in range(1, rings + 1):
        f = k / rings
        for i in range(seg):
            th = 2 * math.pi * i / seg
            verts.append(centre + Vector((rx * f * math.cos(th), ry * f * math.sin(th), 0.0002)))
            shade.append((1 - f) ** 1.6)
    faces = [(0, 1 + i, 1 + (i + 1) % seg) for i in range(seg)]
    for k in range(rings - 1):
        a, b = 1 + k * seg, 1 + (k + 1) * seg
        faces += [(a + i, b + i, b + (i + 1) % seg, a + (i + 1) % seg) for i in range(seg)]
    return _mesh(name, verts, faces, shade)


def pill(name, centre, size, square, yaw):
    """A rounded solid lying flat (thin along z): a biconvex tablet or, longer in x, a caplet."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=1.0)
    turn = Matrix.Rotation(math.radians(yaw), 3, "Z")
    for v in bm.verts:
        x, y, z = v.co
        r = math.hypot(x, y)
        if r > 1e-6:
            k = r ** (1 - 0.7 * square) / r
            x, y = x * k, y * k
        z = math.copysign(abs(z) ** (1 + 1.2 * square), z)
        v.co = centre + turn @ Vector((x * size[0], y * size[1], z * size[2]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return bpy.data.objects.new(name, me)


def words(name, text, size, z, radius, width, centre):
    """Flat text (Inter Bold) wrapped onto the bottle's curve at height z, centred on the front, at most `width` wide."""
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y = text, 1.0, "CENTER", "CENTER"
    cu.font = bpy.data.fonts.load(str(ROOT / "assets" / "fonts" / "Inter-Bold.otf"), check_existing=True)
    tmp = bpy.data.objects.new(name + "-tmp", cu)
    scene.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    xs = [v.co.x for v in me.vertices]
    k = min(size, width / max(1e-6, max(xs) - min(xs)))
    for v in me.vertices:
        th = v.co.x * k / radius
        v.co = centre + Vector((radius * math.sin(th), -radius * math.cos(th), z + v.co.y * k))
    for p_ in me.polygons:
        p_.use_smooth = False
    return bpy.data.objects.new(name, me)


BOTTLE = [(0, 0), (0.0195, 0), (0.0214, 0.0012), (0.022, 0.004), (0.022, 0.050), (0.0214, 0.054), (0.0186, 0.0585),
          (0.0146, 0.0612), (0.0136, 0.0622), (0, 0.0622)]
CAP = [(0, 0.0605), (0.0150, 0.0605), (0.0156, 0.0614), (0.0156, 0.0755), (0.0149, 0.0766), (0, 0.0766)]


def pills_library():
    out = {}
    for tag, x, name, line2 in (("I", -0.027, "IBUPROFEN", "Pain reliever / fever reducer"),
                                ("A", 0.027, "ACETAMINOPHEN", "Pain reliever / fever reducer")):
        c = Vector((x, 0.014, 0))
        out[f"Bottle {tag}"] = lathe(f"Bottle {tag}", BOTTLE, c)
        out[f"Cap {tag}"] = lathe(f"Cap {tag}", CAP, c, seg=144, ribs=60)
        out[f"Label {tag}"] = lathe(f"Label {tag}", [(0.02215, 0.011), (0.02215, 0.047)], c, seg=64, a0=-82, a1=82,
                                    closed=False)
        out[f"Text {tag}"] = words(f"Text {tag}", name, 0.0066, 0.0335, 0.02235, 0.040, c)
        out[f"Text {tag}2"] = words(f"Text {tag}2", line2, 0.0026, 0.0225, 0.02235, 0.034, c)
        out[f"Shadow {tag}"] = disc(f"Shadow {tag}", c + Vector((0.004, 0.004, 0)), 0.031, 0.027)
    for i, (x, y, yaw) in enumerate(((-0.036, -0.026, 10), (-0.022, -0.033, 40), (-0.017, -0.019, 75)), 1):
        out[f"Tablet {i}"] = pill(f"Tablet {i}", Vector((x, y, 0.0024)), (0.0054, 0.0054, 0.0024), 0.5, yaw)
        out[f"Shadow t{i}"] = disc(f"Shadow t{i}", Vector((x + 0.0008, y + 0.0008, 0)), 0.0075, 0.0075, rings=4)
    for i, (x, y, yaw) in enumerate(((0.018, -0.027, 25), (0.034, -0.032, -30), (0.031, -0.018, 80)), 1):
        out[f"Caplet {i}"] = pill(f"Caplet {i}", Vector((x, y, 0.0031)), (0.0096, 0.0042, 0.0031), 0.62, yaw)
        out[f"Shadow c{i}"] = disc(f"Shadow c{i}", Vector((x + 0.0008, y + 0.0008, 0)), 0.0115, 0.0065, rings=4)
    return out


def library(model):
    if model == "pills":
        if model not in LIB:
            LIB[model] = pills_library()
        return LIB[model]
    return _library_pills(model)


Show.__init__ = _pinit
# --- end pills

# --- cracks (fmt-types-15 on): a hairline that grows across a bone, a step at each impact (a stress fracture).
#   "cracks": [{"part": name, "from": P, "to": P, "steps": [t, ...], "width": m, "jag": m, "seed": n}]
# The line runs from "from" to "to" over the part's surface, zigzagging a little ("jag"); at each step time (seconds
# after the event) the next stretch of it appears, so it creeps further with every impact. anatomy/types.py leaves
# this block out of the 3D cache key when no show has cracks.
import random  # noqa: E402

from mathutils.bvhtree import BVHTree  # noqa: E402

CRACK = material("crack", (0.16, 0.015, 0.012), 0.6)
_b = CRACK.node_tree.nodes["Principled BSDF"]
_b.inputs["Emission Color"].default_value = (0.75, 0.03, 0.02, 1)
_b.inputs["Emission Strength"].default_value = 0.9
_crack_init, _crack_visible = Show.__init__, Show.visible


def crack_pieces(sh, c, tag):
    """The crack's stretches (one mesh per step), each a thin ribbon lying on the part's surface."""
    o = sh.parts[c["part"]]
    me = o.data
    tree = BVHTree.FromPolygons([v.co for v in me.vertices], [tuple(f.vertices) for f in me.polygons])
    (pa, _), (pb, _) = sh.point(c["from"]), sh.point(c["to"])
    steps = c["steps"]
    n = 18 * len(steps)
    rnd = random.Random(c.get("seed", 3))
    pts = []
    for i in range(n + 1):
        f = i / n
        q = pa.lerp(pb, f)
        if 0 < i < n:
            q = q + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * c.get("jag", 0.0006)
        hit, nrm, _, _ = tree.find_nearest(q)
        pts.append((hit, nrm))
    w0 = c.get("width", 0.0007)
    pieces = []
    for j in range(len(steps)):
        bm = bmesh.new()
        lo, hi = j * 18, (j + 1) * 18
        prev = None
        for i in range(lo, hi + 1):
            p, nrm = pts[i]
            tan = (pts[min(i + 1, n)][0] - pts[max(i - 1, 0)][0]).normalized()
            side = nrm.cross(tan).normalized()
            w = w0 * (0.35 + 0.65 * math.sin(math.pi * min(1.0, max(0.0, i / n))) ** 0.5)
            lift = nrm * 0.00025
            ring = (bm.verts.new(p + lift - side * w), bm.verts.new(p + lift + side * w))
            if prev:
                bm.faces.new((prev[0], prev[1], ring[1], ring[0]))
            prev = ring
        mesh = bpy.data.meshes.new(f"{tag}:crack{j}")
        bm.to_mesh(mesh)
        bm.free()
        mesh.materials.append(CRACK)
        piece = bpy.data.objects.new(f"{tag}:crack{j}", mesh)
        scene.collection.objects.link(piece)
        sh.attach(piece, sh.group_of[c["part"]])
        sh.objs.append(piece)
        pieces.append((steps[j], piece))
    return pieces


def _cinit(self, name, s, tag):
    _crack_init(self, name, s, tag)
    self.crack_bits = [bit for c in s.get("cracks", []) for bit in crack_pieces(self, c, tag)]
    self.cracked = {c["part"] for c in s.get("cracks", [])}


def _cvisible(self, t_event):
    broken = min([t["delay"] for t in self.tears if t["part"] in self.cracked] or [1e9])
    return _crack_visible(self, t_event) + [o for t, o in self.crack_bits if t <= t_event < broken]


Show.__init__, Show.visible = _cinit, _cvisible
# --- end cracks

# --- props (fmt-types-23 on): things the atlas lacks, all opt-in, so earlier videos keep their cache keys.
#   "props": [{"name", "shape": "rod" | "plate" | "tube", "from": P, "to": P, "kind": "metal" | "cast" | "cartilage",
#              "radius": m (rod, tube), "width": m, "thick": m (plate), "facing": [x, y, z] (plate: the side it sits on),
#              "screws": n (plate: n screws through it into the bone, "screw_len" m deep), "head": m (rod: a screw
#              head of this radius at "from"), "shift": [x, y, z] (body metres added to both ends), "alpha": 0-1,
#              "at": t (seconds after the event it arrives; default 0), "slide": [x, y, z] (where it comes in from,
#              body metres), "dur": s, "group": g (default: the group of "from"), "squash": [t, f] (shrinks to f along
#              from->to after event + t)}]
#       surgical metal (plates, screws, rods, wires, an external frame) and casts, sliding into place after a break
#   "model": "skin": no atlas file; a textbook block of skin built here, z up, front -y: "Epidermis", "Dermis", "Fat",
#       "Muscle", "Bone", each split into its sides and a "<layer> burn" column in the middle (narrower the deeper
#       it is), plus a yellow "Nerve" running through the dermis
#   "tint": [{"parts": [names], "to": [r, g, b], "at": [t0, t1]}]: those parts' colour fades to "to" between event
#       + t0 and + t1 (a burn darkening layer by layer); a negative t0 sets it from the start
#   "cuts": [{"part", "planes": [{"at": P, "normal": [x, y, z], "only": P}], "pieces": [{"near": P, "group": g,
#       "name": n}], "delay": s}]: the part is cut by each plane in turn (with "only", just the piece nearest that
#       point), every piece closed over its cut; a piece nearest a "pieces" point rides that group and, with "name",
#       becomes a part of its own (its own colour, so it can be tinted or lit: a growth plate). Before the event +
#       delay the intact part shows, unless "always": true
KINDS.update({
    "metal": ((0.80, 0.81, 0.84), 0.22, 0.0),
    "cast": ((0.22, 0.46, 0.86), 0.55, 0.0),       # fibreglass casting tape, blue
    "epidermis": ((0.60, 0.38, 0.28), 0.5, 0.15),   # skin: warm, with light passing into it
    "dermis": ((0.86, 0.50, 0.48), 0.6, 0.2),
    "fat": ((0.96, 0.80, 0.38), 0.45, 0.25),
    "flesh": ((0.48, 0.07, 0.06), 0.55, 0.1),      # muscle, cut across
    "blister": ((0.97, 0.90, 0.62), 0.06, 0.3),    # a fluid-filled blister: pale, glassy
    "hair": ((0.07, 0.045, 0.03), 0.35, 0.0),
    "follicle": ((0.93, 0.78, 0.68), 0.5, 0.2),
    "gland": ((0.95, 0.86, 0.74), 0.5, 0.2),
    "artery": ((0.62, 0.04, 0.05), 0.35, 0.1),
    "vein": ((0.12, 0.20, 0.55), 0.35, 0.1),
})
SKIN_LAYERS = (("Epidermis", "epidermis", 0.018), ("Dermis", "dermis", 0.016), ("Fat", "fat", 0.014),
               ("Muscle", "flesh", 0.012), ("Bone", "bone", 0.010))  # name, kind, burn half-width
SKIN_W, SKIN_D = 0.042, 0.03  # the block's half-width (x) and half-depth (y)
_kind_of_props, _library_props, _material_props = kind_of, library, part_material
_init_props, _visible_props, _pose_props = Show.__init__, Show.visible, Show.pose


def kind_of(name):
    for layer, kind, _ in SKIN_LAYERS:
        if name in (layer, layer + " burn"):
            return kind
    if name == "Nerve":
        return "nerve"
    if name.startswith("Blister"):
        return "blister"
    for pre, k in (("Hair", "hair"), ("Follicle", "follicle"), ("Gland", "gland"), ("Artery", "artery"), ("Vein", "vein")):
        if name.startswith(pre):
            return k
    return _kind_of_props(name)


def part_material(tag, kind, lit=False, hurt=False):
    m = _material_props(tag, kind, lit, hurt)
    b = m.node_tree.nodes["Principled BSDF"]
    if kind == "metal":
        b.inputs["Metallic"].default_value = 1.0
    if kind == "blister":
        b.inputs["Transmission Weight"].default_value = 0.25
        b.inputs["Coat Weight"].default_value = 1.0
        b.inputs["Alpha"].default_value = 0.85
        m.surface_render_method = "DITHERED"
    if kind in SKIN_TEX:
        SKIN_TEX[kind](m)
    return m


def _tex(m, node, scale, link=True, **inputs):
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    t = nt.nodes.new(node)
    t.inputs["Scale"].default_value = scale
    for k, v in inputs.items():
        t.inputs[k].default_value = v
    nt.links.new(tc.outputs["Object"], t.inputs["Vector"])
    return t


def _colour(m, fac_socket, dark, light):
    """Base colour from a texture: dark where fac is 0, light where it's 1."""
    nt = m.node_tree
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*dark, 1)
    ramp.color_ramp.elements[1].color = (*light, 1)
    nt.links.new(fac_socket, ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    return ramp


def _bump(m, height_socket, strength, distance=0.0004):
    nt = m.node_tree
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = distance
    nt.links.new(height_socket, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])


def _skin_epidermis(m):
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.72
    b.inputs["Specular IOR Level"].default_value = 0.22  # skin is matte: less glare, so its colour reads
    b.inputs["Subsurface Radius"].default_value = (0.006, 0.0025, 0.0012)
    b.inputs["Subsurface Scale"].default_value = 0.4
    pores = _tex(m, "ShaderNodeTexVoronoi", 1800)
    blotch = _tex(m, "ShaderNodeTexNoise", 120, Detail=6.0)
    _colour(m, blotch.outputs["Fac"], (0.40, 0.22, 0.15), (0.54, 0.32, 0.23))
    _bump(m, pores.outputs["Distance"], 0.25)


def _skin_dermis(m):
    fib = _tex(m, "ShaderNodeTexNoise", 700, Detail=8.0, Distortion=2.5)
    _colour(m, fib.outputs["Fac"], (0.70, 0.33, 0.33), (0.90, 0.58, 0.55))
    _bump(m, fib.outputs["Fac"], 0.15)


def _skin_fat(m):
    nt = m.node_tree
    cells = _tex(m, "ShaderNodeTexVoronoi", 260)
    cells.feature = "DISTANCE_TO_EDGE"
    _colour(m, cells.outputs["Distance"], (0.80, 0.55, 0.22), (0.98, 0.85, 0.42))
    ramp = [n for n in nt.nodes if n.type == "VALTORGB"][-1]
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.0, 0.08
    _bump(m, cells.outputs["Distance"], 0.6)


def _skin_flesh(m):
    stri = _tex(m, "ShaderNodeTexWave", 900, Distortion=1.5, Detail=2.0)
    stri.wave_type, stri.bands_direction = "BANDS", "X"
    _colour(m, stri.outputs["Fac"], (0.36, 0.04, 0.04), (0.58, 0.10, 0.09))
    _bump(m, stri.outputs["Fac"], 0.2)


SKIN_TEX = {"epidermis": _skin_epidermis, "dermis": _skin_dermis, "fat": _skin_fat, "flesh": _skin_flesh}


def slab(name, x0, x1, y0, y1, z0, z1):
    verts = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    faces = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = _mesh(name, verts, faces)
    o.data.polygons.foreach_set("use_smooth", [False] * len(o.data.polygons))
    return o


def hf_block(name, x0, x1, top, bot, nx=None, ny=36):
    """A solid between two height functions top(x, y) and bot(x, y), over x0..x1 and the block's depth."""
    nx = nx or max(4, int((x1 - x0) / 0.0007))
    xs = [x0 + (x1 - x0) * i / nx for i in range(nx + 1)]
    ys = [-SKIN_D + 2 * SKIN_D * j / ny for j in range(ny + 1)]
    verts, faces = [], []
    T = [[len(verts) + i * (ny + 1) + j for j in range(ny + 1)] for i in range(nx + 1)]
    verts += [(x, y, top(x, y)) for x in xs for y in ys]
    B = [[len(verts) + i * (ny + 1) + j for j in range(ny + 1)] for i in range(nx + 1)]
    verts += [(x, y, bot(x, y)) for x in xs for y in ys]
    for i in range(nx):
        for j in range(ny):
            faces.append((T[i][j], T[i + 1][j], T[i + 1][j + 1], T[i][j + 1]))
            faces.append((B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j]))
    edge = [(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] + [(i, ny) for i in range(nx, 0, -1)] + \
           [(0, j) for j in range(ny, 0, -1)]
    for k, (i, j) in enumerate(edge):
        i2, j2 = edge[(k + 1) % len(edge)]
        faces.append((T[i][j], B[i][j], B[i2][j2], T[i2][j2]))
    o = _mesh(name, verts, faces)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def _n(x, y, f, seed):
    from mathutils import noise as mn
    return mn.noise(Vector((x * f + seed, y * f - seed, seed * 0.37)))


# the layer boundaries, z (metres, 0 is the skin's surface): wavy where real skin is (the rete ridges under the
# epidermis, the uneven fat), so the cut face reads as tissue and not as stacked slabs
SURF = lambda x, y: 0.00022 * _n(x, y, 700, 1) + 0.00008 * _n(x, y, 2400, 5)  # noqa: E731  fine wrinkles
DEJ = lambda x, y: -0.0032 - 0.0007 * (0.5 + 0.5 * math.sin(x * 1300) * math.sin(y * 1100))  # noqa: E731
DF = lambda x, y: -0.0165 + 0.0016 * _n(x, y, 220, 2)  # noqa: E731  dermis / fat
FM = lambda x, y: -0.031 + 0.0012 * _n(x, y, 160, 3)  # noqa: E731  fat / muscle
MB = lambda x, y: -0.042  # noqa: E731
BOT = lambda x, y: -0.05  # noqa: E731
BOUNDS = (SURF, DEJ, DF, FM, MB, BOT)


def _tube(name, pts, r, seg=10):
    """A smooth tube through points (a hair, vessel or gland)."""
    verts, faces = [], []
    n = len(pts)
    for i, p in enumerate(pts):
        a = Vector(pts[min(i + 1, n - 1)]) - Vector(pts[max(i - 1, 0)])
        d = a.normalized()
        side = d.cross(Vector((0, 1, 0)))
        side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
        up = side.cross(d).normalized()
        rr = r(i / (n - 1)) if callable(r) else r
        for k in range(seg):
            t = 2 * math.pi * k / seg
            verts.append(Vector(p) + side * math.cos(t) * rr + up * math.sin(t) * rr)
    for i in range(n - 1):
        faces += [(i * seg + k, i * seg + (k + 1) % seg, (i + 1) * seg + (k + 1) % seg, (i + 1) * seg + k) for k in range(seg)]
    faces += [tuple(range(seg))[::-1], tuple((n - 1) * seg + k for k in range(seg))]
    o = _mesh(name, verts, faces)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def _join(name, objs):
    bm = bmesh.new()
    for o in objs:
        bm.from_mesh(o.data)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    for p in me.polygons:
        p.use_smooth = True
    return o


def skin_library():
    import random as _r
    rnd = _r.Random(7)
    out = {}
    for k, (layer, _, w) in enumerate(SKIN_LAYERS):
        top, bot = BOUNDS[k], BOUNDS[k + 1]
        out[layer] = _join(layer, [hf_block(layer + "-", -SKIN_W, -w, top, bot), hf_block(layer + "+", w, SKIN_W, top, bot)])
        out[layer + " burn"] = hf_block(layer + " burn", -w, w, top, bot)
    # hairs: each from a bulb deep in the dermis, slanting up out of the skin; split by side and burn zone
    hairs = {"": [], " burn": []}
    follicles = {"": [], " burn": []}
    w0 = SKIN_LAYERS[0][2]
    for i in range(26):
        x = rnd.uniform(-SKIN_W + 0.004, SKIN_W - 0.004)
        y = -SKIN_D + 0.0002 if i % 3 == 0 else rnd.uniform(-SKIN_D + 0.004, SKIN_D - 0.004)  # a third on the cut face
        zone = " burn" if abs(x) < w0 else ""
        lean = rnd.uniform(0.35, 0.6)
        base = Vector((x, y, -0.0125 + rnd.uniform(-0.002, 0.001)))
        pts = [base + Vector((lean * t * 0.016, 0, t * 0.016 + 0.0035 * t * t)) for t in [j / 14 for j in range(15)]]
        hairs[zone].append(_tube(f"h{i}", pts, lambda f: 0.00018 * (1 - 0.6 * f), 6))
        bulb = _tube(f"f{i}", [base + Vector((0, 0, -0.0007)), base + Vector((0.0007 * lean, 0, 0.0012))], 0.00055, 10)
        follicles[zone].append(bulb)
    for zone in hairs:
        out["Hair" + zone] = _join("Hair" + zone, hairs[zone])
        out["Follicle" + zone] = _join("Follicle" + zone, follicles[zone])
    # sweat glands: coils low in the dermis (sides only), each with a duct up toward the surface
    glands = []
    for i, x in enumerate((-0.034, -0.026, 0.024, 0.033)):
        y = -SKIN_D + 0.0004
        coil = [(x + 0.0012 * math.cos(t), y + 0.0012 * math.sin(t), -0.0145 + 0.00012 * t) for t in [j * 0.35 for j in range(40)]]
        duct = [(x, y, -0.0145 + 0.00012 * 13.65 + 0.0011 * j) for j in range(1, 11)]
        glands.append(_tube(f"g{i}", coil + duct, 0.00028, 8))
    out["Gland"] = _join("Gland", glands)
    # blood vessels: a red artery and a blue vein along the dermis / fat border, near the front face, in three
    # pieces (left side, burn zone, right side) so the burnt stretch can darken with the tissue around it
    wd = SKIN_LAYERS[1][2]
    for kind, dy, dz, r in (("Artery", 0.0001, -0.0158, 0.0007), ("Vein", 0.0001, -0.0182, 0.0009)):
        for zone, (xa, xb) in (("", (-SKIN_W + 0.0005, -wd)), (" burn", (-wd, wd)), ("+", (wd, SKIN_W - 0.0005))):
            pts = [(xa + (xb - xa) * j / 30, -SKIN_D + dy, dz + 0.0005 * math.sin((xa + (xb - xa) * j / 30) * 400)) for j in range(31)]
            out[f"{kind}{zone}"] = _tube(f"{kind}{zone}", pts, r, 12)
    for k in ("Artery", "Vein"):
        out[k] = _join(k, [out[k], out.pop(k + "+")])
    nerve, _ = band_mesh("Nerve", Vector((-SKIN_W, -SKIN_D + 0.0002, -0.0125)), Vector((SKIN_W, -SKIN_D + 0.0002, -0.0115)),
                         0.0018, 0.0018)
    scene.collection.objects.unlink(nerve)
    out["Nerve"] = nerve
    return out


def library(model):
    if model == "skin":
        if model not in LIB:
            LIB[model] = skin_library()
        return LIB[model]
    return _library_props(model)


def tube_mesh(name, a, b, radius, n=40, head=0.0, open_ends=False):
    """A round rod (a screw, wire or nail) from a to b, or with open_ends a thin-walled sleeve (a cast)."""
    d = (b - a).normalized()
    side = d.cross(Vector((0, -1, 0)))
    side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
    up = side.cross(d).normalized()
    m = 32
    verts, faces = [], []
    rings = [(a, radius), (b, radius)]
    if head:  # a screw head: a short, wider cap just outside "from"
        rings = [(a - d * head * 0.8, head), (a, head), (a, radius), (b, radius)]
    for c, r in rings:
        for j in range(m):
            ang = 2 * math.pi * j / m
            verts.append(c + side * math.cos(ang) * r + up * math.sin(ang) * r)
    for i in range(len(rings) - 1):
        faces += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    if not open_ends:
        faces += [tuple(range(m))[::-1], tuple((len(rings) - 1) * m + j for j in range(m))]
    o = _mesh(name, verts, faces)
    scene.collection.objects.link(o)  # _mesh doesn't link; a prop must be in the scene to render (and to bake)
    if open_ends:  # give the sleeve a wall, so it reads as a cast and not a ghost
        s = o.modifiers.new("wall", "SOLIDIFY")
        s.thickness = radius * 0.12
        bake(o)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def plate_mesh(name, a, b, width, thick, facing):
    """A bone plate: a flat bar from a to b lying on the side `facing`, with rounded ends."""
    d = (b - a).normalized()
    n = (Vector(facing) - d * Vector(facing).dot(d)).normalized()
    side = d.cross(n).normalized()
    verts, ring = [], []
    k = 12
    outline = []
    L = (b - a).length
    for i in range(k + 1):  # a stadium outline in the (d, side) plane
        ang = math.pi * i / k
        outline.append((-math.sin(ang) * width / 2, math.cos(ang) * width / 2))
    outline = [(x, y) for x, y in outline] + [(L + math.sin(math.pi * i / k) * width / 2, -math.cos(math.pi * i / k) * width / 2)
                                              for i in range(k + 1)]
    for h in (0.0, thick):
        for x, y in outline:
            verts.append(a + d * x + side * y + n * h)
    m = len(outline)
    faces = [tuple(range(m))[::-1], tuple(m + j for j in range(m))]
    faces += [(j, (j + 1) % m, m + (j + 1) % m, m + j) for j in range(m)]
    o = _mesh(name, verts, faces)
    scene.collection.objects.link(o)
    return o, n


def piece_near(pieces, p):
    """The piece holding point p (the smallest whose box contains it), else the one with the nearest vertex."""
    def box_of(h):
        vs = [v.co for v in h.data.vertices]
        return [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
    inside = []
    for h in pieces:
        lo, hi = box_of(h)
        if all(lo[i] - 1e-5 <= p[i] <= hi[i] + 1e-5 for i in range(3)):
            inside.append(((hi[0] - lo[0]) * (hi[1] - lo[1]) * (hi[2] - lo[2]), h))
    if inside:
        return min(inside, key=lambda x: x[0])[1]
    return min(pieces, key=lambda h: min((v.co - p).length for v in h.data.vertices))


def _init(self, name, s, tag):
    _init_props(self, name, s, tag)
    self.props, self.tints, self.cut_parts = [], [], []
    for pr in s.get("props", []):
        (pa, ga), (pb, _) = self.point(pr["from"]), self.point(pr["to"])
        sh = Vector(pr.get("shift", (0, 0, 0)))
        pa, pb = pa + sh, pb + sh
        g = pr.get("group", ga)
        n = pr["name"]
        objs = []
        if pr["shape"] == "plate":
            o, nrm = plate_mesh(f"{tag}:{n}", pa, pb, pr.get("width", 0.012), pr.get("thick", 0.003), pr.get("facing", (0, -1, 0)))
            objs.append(o)
            for i in range(pr.get("screws", 0)):  # screws through the plate's holes, into the bone
                f = (i + 0.5) / pr["screws"]
                c = pa.lerp(pb, f) + nrm * pr.get("thick", 0.003)
                objs.append(tube_mesh(f"{tag}:{n} screw {i + 1}", c, c - nrm * pr.get("screw_len", 0.03),
                                      pr.get("width", 0.012) * 0.14, head=pr.get("width", 0.012) * 0.3))
        else:
            objs.append(tube_mesh(f"{tag}:{n}", pa, pb, pr.get("radius", 0.003), head=pr.get("head", 0.0),
                                  open_ends=pr["shape"] == "tube"))
        m = part_material(f"{tag}:{n}", pr.get("kind", "metal"), n in self.lit, n in self.hurt)
        if pr.get("alpha") is not None:
            m.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = pr["alpha"]
            m.surface_render_method = "BLENDED" if pr.get("kind") == "cast" else "DITHERED"  # a cast: smooth, no grain
        carrier = bpy.data.objects.new(f"{tag}:{n}:carrier", None)
        scene.collection.objects.link(carrier)
        carrier.parent = self.groups[g]
        carrier.matrix_parent_inverse = self.inverse(g)
        for o in objs:
            o.data.materials.clear()
            o.data.materials.append(m)
            o.parent = carrier
            self.objs.append(o)
        self.mats[n] = m
        self.props.append({"objs": objs, "carrier": carrier, "at": pr.get("at", 0.0), "slide": Vector(pr.get("slide", (0, 0, 0))),
                           "dur": pr.get("dur", 0.45), "squash": pr.get("squash"), "axis": (pb - pa).normalized(), "base": pa})
    for c in s.get("cuts", []):
        o = self.parts[c["part"]]
        pieces = [o]
        for pl in c["planes"]:
            p, nrm = self.point(pl["at"])[0], Vector(pl["normal"]).normalized()
            target = piece_near(pieces, self.point(pl["only"])[0]) if pl.get("only") else None
            nxt = []
            for h in pieces:
                if target is not None and h is not target:
                    nxt.append(h)
                    continue
                halves = [x for x in split(h, p, nrm) if len(x.data.vertices) > 3]
                if h is not o:
                    bpy.data.objects.remove(h)
                nxt += halves
            pieces = nxt
        assigned = {}
        for spec_p in c.get("pieces", []):
            h = piece_near(pieces, self.point(spec_p["near"])[0])
            assigned[h.name] = spec_p
        out = []
        for h in pieces:
            sp = assigned.get(h.name, {})
            g = sp.get("group", self.group_of[c["part"]])
            mat = self.mats[c["part"]]
            if sp.get("name"):
                pn = sp["name"]
                mat = part_material(f"{tag}:{pn}", sp.get("kind", kind_of(c["part"])), pn in self.lit, pn in self.hurt)
                self.mats[pn] = mat
                self.parts[pn] = h
                self.group_of[pn] = g
            h.data.materials.clear()
            h.data.materials.append(mat)
            h.parent = None
            self.attach(h, g)
            self.objs.append(h)
            out.append(h)
        self.cut_parts.append({"part": c["part"], "obj": o, "pieces": out, "delay": c.get("delay", 0.0), "always": c.get("always", False)})
    for t in s.get("tint", []):
        for n in t["parts"]:
            m = self.mats[n]
            nt = m.node_tree
            b = nt.nodes["Principled BSDF"]
            src = b.inputs["Base Color"]
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            if src.links:
                nt.links.new(src.links[0].from_socket, mix.inputs["A"])
            else:
                mix.inputs["A"].default_value = tuple(src.default_value)
            mix.inputs["B"].default_value = (*t["to"], 1)
            nt.links.new(mix.outputs["Result"], src)
            self.tints.append((mix, t["at"]))


def _visible(self, t_event):
    out = _visible_props(self, t_event)
    for c in self.cut_parts:
        if c["always"] or t_event >= c["delay"]:
            out = [o for o in out if o is not c["obj"]] + [h for h in c["pieces"] if h not in out]
        else:
            out = [o for o in out if o not in c["pieces"]]
    for pr in self.props:
        if t_event < pr["at"]:
            out = [o for o in out if o not in pr["objs"]]
        else:
            out += [o for o in pr["objs"] if o not in out]
    return out


def _pose(self, t_event, k=None):
    _pose_props(self, t_event, k)
    for pr in self.props:
        f = ease((t_event - pr["at"]) / max(1e-3, pr["dur"])) if t_event >= pr["at"] else 0.0
        c = pr["carrier"]
        c.location = pr["slide"] * (1 - f)
        if pr["squash"]:
            t0, sq = pr["squash"]
            q = 1 - (1 - sq) * ease((t_event - t0) / 0.3) if t_event > t0 else 1.0
            ax = pr["axis"]  # shrink along the prop's axis, about its first end
            m = Matrix.Identity(3) + (q - 1) * Matrix([[ax[i] * ax[j] for j in range(3)] for i in range(3)])
            c.matrix_basis = Matrix.Translation(c.location + pr["base"]) @ m.to_4x4() @ Matrix.Translation(-pr["base"])
        if k is not None:
            c.keyframe_insert("location", frame=k)
            if pr["squash"]:
                c.keyframe_insert("rotation_euler", frame=k)
                c.keyframe_insert("scale", frame=k)
    for mix, (t0, t1) in self.tints:
        f = 1.0 if t0 < 0 else (ease((t_event - t0) / max(1e-3, t1 - t0)) if t_event > t0 else 0.0)
        mix.inputs["Factor"].default_value = f
        if k is not None:
            mix.inputs["Factor"].keyframe_insert("default_value", frame=k)


Show.__init__, Show.visible, Show.pose = _init, _visible, _pose
# --- end props

SHOWN = {n: Show(n, s, n) for n, s in SHOWS.items()}


# --- stage: the fracture video's lights, render settings and camera ------------------------------------------------
def light(name, loc, power, size, color=(1, 1, 1)):
    l = bpy.data.lights.new(name, "AREA")
    l.size, l.energy, l.color = size, power, color
    o = bpy.data.objects.new(name, l)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


light("key", (-1.0, -1.1, 0.8), spec.get("key", 170), 1.0)
light("fill", (1.1, -0.9, 0.2), spec.get("fill", 22), 1.8, (0.95, 0.97, 1.0))
light("rim", (0.4, 1.2, 0.8), spec.get("rim", 220), 0.6)
scene.world = bpy.data.worlds.new("world")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.32, 0.33, 0.35, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = spec.get("world", 0.22)
scene.render.engine = spec.get("engine", "BLENDER_EEVEE_NEXT")
scene.render.film_transparent = True
scene.render.resolution_x, scene.render.resolution_y = spec.get("width", 1080), spec.get("height", 1920)
scene.render.fps = FPS
scene.eevee.taa_render_samples = spec.get("samples", 32)
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = spec.get("look", "AgX - Medium High Contrast")
scene.view_settings.exposure = spec.get("exposure", -0.7)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.lens = 70
cam.data.sensor_fit = "VERTICAL"
cam.data.clip_start = 0.005

ELEV = math.radians(4)
TAN = 12 / cam.data.lens
ASPECT = scene.render.resolution_x / scene.render.resolution_y
WIDE_D = H0 / 0.78 / (2 * TAN)


def frame_h(d):
    return 2 * d * TAN


def look(target, d, slide=0.0):
    back = Vector((0, -math.cos(ELEV), math.sin(ELEV)))
    pos = Vector(target) + back * d + Vector((slide * frame_h(d) * ASPECT, 0, 0))
    rot = (-back).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    return Matrix.Translation(pos) @ rot


def aim(point, d, ox=-0.06, oy=0.07):
    return Vector(point) - Vector((ox * frame_h(d) * ASPECT, 0, oy * frame_h(d)))


pivot = bpy.data.objects.new("pivot", None)
scene.collection.objects.link(pivot)
for sh in SHOWN.values():
    sh.root.parent = pivot


def world_focus(sh):
    """The focus point in pivot space (before the pivot turns), at rest."""
    return sh.root_rest @ sh.focus


TL = spec.get("timeline", [])
TOTAL = spec.get("frames", 1)
F = lambda t: int(round(t * FPS))  # noqa: E731
shown: dict[int, set] = {}
poses: dict = {}  # (show name) -> {frame: t_event}


def show(objs, a, b):
    for k in range(a, b):
        shown.setdefault(k, set()).update(objs)


def act(sh, a, b, event, speed=1.0):
    """Show sh from frame a to b with its event at frame `event`, playing `speed` times faster."""
    for k in range(a, b):
        te = (k - event) / FPS * speed
        show(sh.visible(te), k, k + 1)
        poses.setdefault(sh.name, {})[k] = te


def shot(seg, a, b, i, n):
    """Frames of the hook montage's i-th of n shots: even cuts, or at the seg's "cuts" (seconds; fmt-types-12, a
    shot per spoken phrase)."""
    if seg.get("cuts"):
        cuts = seg["cuts"]
        return F(cuts[i]), F(cuts[i + 1]) if i + 1 < len(cuts) else b
    step = (b - a) / n
    return a + int(i * step), a + int((i + 1) * step)


cams, pivots, pins = {}, {}, {}
for seg in TL:
    a, b = F(seg["start"]), F(seg["end"])
    if seg["kind"] == "flash":  # the hook: every type's event, fast, one after another
        names = seg["types"][:1] if seg.get("single") else seg["types"]
        for i, n in enumerate(names):
            fa, fb = shot(seg, a, b, i, len(names))
            sh = SHOWN[n]
            last = max((mv["keys"][-1][0] for mv in sh.moves), default=0.4)
            last = max([last] + [t["delay"] + 0.35 for t in sh.tears])
            if sh.s.get("flash_window"):  # play just this stretch of the type's timeline (seconds after its event)
                w0, w1 = sh.s["flash_window"]
                speed = (w1 - w0) / max(1e-3, (fb - fa) / FPS)
                act(sh, fa, fb, fa - w0 * FPS / speed, speed=speed)
            else:
                act(sh, fa, fb, fa + 1, speed=max(1.0, last / ((fb - fa - 3) / FPS)))
            for k in range(fa, fb):
                pins[k] = {"show": n, "small": True}
                cams[k] = look(Vector((0, 0, 0)), WIDE_D * (1.02 - 0.04 * (k - a) / max(1, b - a)))
                if seg.get("close"):  # framed on the injury itself, pushing in (fmt-types-14)
                    d = WIDE_D * sh.zoom * (1.08 - 0.12 * (k - fa) / max(1, fb - fa))
                    cams[k] = look(aim(world_focus(sh), d), d)
                pivots[k] = 0.0
    elif seg["kind"] == "intro":  # an extreme close-up on the first type, pulling back to the whole thing
        first = SHOWN[next(s["name"] for s in TL if s["kind"] == "type")]
        act(first, a, b, b + 10 ** 6)
        f = world_focus(first)
        for k in range(a, b):
            t = smooth((k - a) / max(1, b - a - 6))
            d = WIDE_D * (0.32 + 0.68 * t)
            cams[k] = look(f.lerp(Vector((0, 0, 0)), t), d)
            pivots[k] = math.radians(-25 * (1 - t))
    elif seg["kind"] == "type":
        sh = SHOWN[seg["name"]]
        event = a + F(seg.get("crack", 0.45))
        act(sh, a, b, event)
        whip = F(0.27)
        close = WIDE_D * sh.zoom
        for k in range(a, b):
            t = smooth((k - a - F(0.3)) / max(1, b - a - F(0.6)))
            ang = math.radians(-10 + 22 * (k - a) / max(1, b - a))
            rotz = Matrix.Rotation(ang, 4, "Z")
            d = WIDE_D + (close - WIDE_D) * t
            tgt = Vector((0, 0, 0)).lerp(aim(rotz @ world_focus(sh), close), t)
            slide = 0.0
            if seg.get("whip_in", True) and k < a + whip:
                slide = -1.3 * (1 - smooth((k - a) / whip)) ** 2
            if k >= b - whip:
                slide = 1.3 * smooth((k - (b - whip)) / whip) ** 2
            cams[k] = look(tgt, d, slide)
            pivots[k] = ang
            if k >= event:
                pins[k] = {"show": seg["name"]}
    elif seg["kind"] == "outro":  # pull far back from the last type
        last = cams.get(a - 1, look(Vector(), WIDE_D))
        lastp = pivots.get(a - 1, 0.0)
        name = TL[TL.index(seg) - 1].get("name")
        if name and poses.get(name):
            sh = SHOWN[name]
            te = poses[name][max(poses[name])]
            for k in range(a, b):
                show(sh.visible(te + (k - a) / FPS), k, k + 1)
                poses[name][k] = te + (k - a) / FPS
        for k in range(a, b):
            t = smooth((k - a) / max(1, b - a))
            cams[k] = look(Vector((0, 0, 0)), WIDE_D * (1 + 3.5 * t)) if t > 0 else last
            pivots[k] = lastp

# the closing chart: anatomy/types.py lays it out in 2D from one still per type (thumb_<name>.png: a second copy of
# the type after its event, alone, in its wide shot), so long bones are cropped the way the wide shot crops them
grid = next((s for s in TL if s["kind"] == "grid"), None)
if grid:
    a, b = F(grid["start"]), F(grid["end"])
    out_dir = Path(spec["out"])
    out_dir.mkdir(parents=True, exist_ok=True)
    thumbs = [Show(n, SHOWS[n], n + "_grid") for n in SHOWS]
    keep = (scene.render.resolution_x, scene.render.resolution_y, scene.render.use_motion_blur)
    scene.render.resolution_x, scene.render.resolution_y = int(keep[0] * 0.6), int(keep[1] * 0.6)
    scene.render.use_motion_blur = False
    cam.matrix_world = look(Vector((0, 0, 0)), WIDE_D)
    pivot.rotation_euler = (0, 0, math.radians(spec.get("chart_turn", 8)))
    for o in bpy.data.objects:
        if o.type == "MESH":
            o.hide_render = True
    for g in thumbs:
        g.root.parent = pivot
        hold = SHOWS[g.name].get("chart_t", 3.0)
        g.pose(hold)
        vis = g.visible(hold)
        for o in vis:
            o.hide_render = False
        scene.render.filepath = str(out_dir / f"thumb_{g.name}.png")
        bpy.ops.render.render(write_still=True)
        for o in vis:
            o.hide_render = True
    scene.render.resolution_x, scene.render.resolution_y, scene.render.use_motion_blur = keep
    pivot.rotation_euler = (0, 0, 0)
    for k in range(a, b):
        cams[k] = look(Vector((0, 0, 0)), WIDE_D * 50)  # nothing of the 3D layer shows during the chart
        pivots[k] = 0.0
        pins[k] = {"grid": []}

# --- chips (fmt-types-05 on): a tear with "chips": n bursts bone chips from its point, as in the fracture video.
# anatomy/types.py leaves this block out of the 3D cache key when no tear asks for chips, so 02-04 keep their cache.
import random  # noqa: E402

CHIPS = [material("chip_marrow", (0.55, 0.16, 0.10), 0.6), material("chip_ivory", KINDS["bone"][0], 0.5)]


def burst(sh, t, at, rng, n):
    """n chips flying out of tear t's point from frame `at` for ~0.7 s, in the show's body coordinates."""
    p0 = sh.point(t["at"])[0]
    rot = Euler([math.radians(a) for a in sh.s.get("orient", [0, 0, 0])]).to_matrix()
    down = rot.inverted() @ Vector((0, 0, -1))  # the screen's down, in body coordinates
    unit = 1 / sh.scale  # one metre of the fracture video's 0.45 m femur, in body units
    for i in range(n):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        for v in bm.verts:
            v.co *= rng.uniform(0.6, 1.3)
        me = bpy.data.meshes.new("chip")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(CHIPS[0] if rng.random() < 0.55 else CHIPS[1])
        o = bpy.data.objects.new("chip", me)
        scene.collection.objects.link(o)
        o.parent = sh.root
        d = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()
        v0 = d * rng.uniform(0.05, 0.2) * unit
        size = rng.uniform(0.0016, 0.0045) * unit  # bigger than the fracture video's: these are seen wide
        spin = Vector((rng.uniform(-20, 20), rng.uniform(-20, 20), rng.uniform(-20, 20)))
        life = rng.uniform(0.5, 0.9)
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=0)
        for k in range(0, int(life * FPS) + 2, 2):
            s_ = k / FPS
            o.location = p0 + v0 * (1 - math.exp(-2.2 * s_)) / 2.2 + down * 0.08 * unit * s_ * s_
            o.rotation_euler = spin * s_
            o.scale = Vector((1, 1, 1)) * size * max(0.0, 1 - (s_ / life) ** 2)
            o.keyframe_insert("location", frame=at + k)
            o.keyframe_insert("rotation_euler", frame=at + k)
            o.keyframe_insert("scale", frame=at + k)
        show([o], at, at + int(life * FPS) + 2)


rng = random.Random(9)
for seg in TL:
    a, b = F(seg["start"]), F(seg["end"])
    if seg["kind"] == "flash":
        names = seg["types"][:1] if seg.get("single") else seg["types"]
        for i, n in enumerate(names):
            sh = SHOWN[n]
            fa, fb = shot(seg, a, b, i, len(names))
            last = max((mv["keys"][-1][0] for mv in sh.moves), default=0.4)
            last = max([last] + [t["delay"] + 0.35 for t in sh.tears])
            speed = max(1.0, last / ((fb - fa - 3) / FPS))
            for t, spec_t in zip(sh.tears, sh.s.get("tears", [])):
                if spec_t.get("chips"):
                    burst(sh, spec_t, fa + 1 + int(round(t["delay"] * FPS / speed)), rng, max(6, spec_t["chips"] * 2 // 3))
    elif seg["kind"] == "type":
        sh = SHOWN[seg["name"]]
        for t, spec_t in zip(sh.tears, sh.s.get("tears", [])):
            if spec_t.get("chips"):
                burst(sh, spec_t, a + F(seg.get("crack", 0.45)) + F(t["delay"]), rng, spec_t["chips"])
# --- end chips

# key everything frame by frame
everything = [o for sh in SHOWN.values() for o in sh.all_objects()]
for o in everything:
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=0)
for name, frames in poses.items():
    sh = SHOWN[name]
    ks = sorted(frames)
    for k in ks:
        sh.pose(frames[k], k)
# --- pulse (fmt-types-07 on): a show with "pulse": hz throbs its red glow that many times a second once it is hurt
# (a headache, where nothing breaks). anatomy/types.py leaves this block out of the 3D cache key when no show pulses.
for name, frames in poses.items():
    sh = SHOWN[name]
    hz = sh.s.get("pulse")
    if not hz:
        continue
    for k in sorted(frames):
        te = frames[k]
        if te < 0.35:
            continue
        beat = 0.5 + 0.5 * math.cos(2 * math.pi * hz * (te - 0.35))
        for n in sh.hurt:
            b = sh.mats[n].node_tree.nodes["Principled BSDF"]
            b.inputs["Emission Strength"].default_value = 0.2 + 1.1 * beat
            b.inputs["Emission Strength"].keyframe_insert("default_value", frame=k)
# --- end pulse

# --- calm (fmt-types-16 on): "calm": {"parts", "at": [t0, t1], "to": [r, g, b]} fades those parts' glow out between
# event + t0 and + t1: red (hurt) parts settle back to their own colour (an inflamed joint calming down), and with "to"
# the glow's colour turns to that one instead (platelets greying out). Runs after the pulse, so it calms that too.
# anatomy/types.py leaves this block out of the 3D cache key when no show calms.
for name, frames in poses.items():
    sh = SHOWN[name]
    c = sh.s.get("calm")
    if not c:
        continue
    t0, t1 = c["at"]
    hz = sh.s.get("pulse")
    for k in sorted(frames):
        te = frames[k]
        if te < t0 - 0.1:
            continue
        a = ease((te - t0) / max(1e-3, t1 - t0)) if te > t0 else 0.0
        for n in c["parts"]:
            m = sh.mats[n]
            mix = m.node_tree.nodes[m["mix"]]
            b = m.node_tree.nodes["Principled BSDF"]
            hurt = n in sh.hurt
            f = min(1.0, max(0.0, (te - 0.05) / 0.3)) if hurt else 1.0
            if hurt and hz and te >= 0.35:
                e = 0.2 + 1.1 * (0.5 + 0.5 * math.cos(2 * math.pi * hz * (te - 0.35)))
            elif hurt:
                e = (0.35 if n in sh.lit else 0.0) * (1 - f) + 0.6 * f
            else:
                e = 0.35
            if c.get("to"):
                rgb = HURT if hurt else LIT
                mix.inputs["B"].default_value = (*[x + (y - x) * a for x, y in zip(rgb, c["to"])], 1)
                mix.inputs["B"].keyframe_insert("default_value", frame=k)
            else:
                mix.inputs["Factor"].default_value = f * (1 - a)
                mix.inputs["Factor"].keyframe_insert("default_value", frame=k)
            b.inputs["Emission Strength"].default_value = e * (1 - a)
            b.inputs["Emission Strength"].keyframe_insert("default_value", frame=k)
# --- end calm

for k in range(TOTAL):
    vis = shown.get(k, set())
    prev = shown.get(k - 1, set())
    for o in vis ^ prev:
        o.hide_render = o not in vis
        o.keyframe_insert("hide_render", frame=k)
    if k in cams:
        cam.matrix_world = cams[k]
        cam.keyframe_insert("location", frame=k)
        cam.keyframe_insert("rotation_euler", frame=k)
    if k in pivots:
        pivot.rotation_euler = (0, 0, pivots[k])
        pivot.keyframe_insert("rotation_euler", frame=k)
for o in bpy.data.objects:
    ad = o.animation_data
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR" if not fc.data_path == "hide_render" else "CONSTANT"
for m in bpy.data.materials:
    ad = m.node_tree.animation_data if m.node_tree else None
    if ad and ad.action:
        for fc in ad.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

scene.render.use_motion_blur = spec.get("blur", True)
scene.render.motion_blur_shutter = 0.6
scene.frame_start, scene.frame_end = 0, TOTAL - 1

# where each label pin lands on screen, per frame
W_, H_ = scene.render.resolution_x, scene.render.resolution_y
out = Path(spec["out"])
out.mkdir(parents=True, exist_ok=True)
anchors = {}
for k in sorted(pins):
    scene.frame_set(k)
    item = pins[k]
    if "grid" in item:
        anchors[k] = {"grid": [{"label": g["label"], "xy": [world_to_camera_view(scene, cam, Vector(g["at"])).x * W_,
                                (1 - world_to_camera_view(scene, cam, Vector(g["at"])).y) * H_]} for g in item["grid"]]}
        continue
    sh = SHOWN[item["show"]]
    p = world_to_camera_view(scene, cam, sh.pin_obj.matrix_world @ sh.pin_co)
    anchors[k] = {"label": item["show"], "xy": [p.x * W_, (1 - p.y) * H_], "small": item.get("small", False)}
(out / "anchors.json").write_text(json.dumps(anchors))

frames = spec.get("only") or list(range(TOTAL))
if spec.get("only"):
    for k in frames:
        scene.frame_set(k)
        scene.render.filepath = str(out / f"{k:05d}.png")
        bpy.ops.render.render(write_still=True)
else:
    scene.render.filepath = str(out / "#####")
    bpy.ops.render.render(animation=True)
