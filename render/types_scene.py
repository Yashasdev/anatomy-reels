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
           (+ "ride": true for a muscle that swings far, over about 45 degrees: it rides its "from" group whole and is
           only pulled toward "to", an exact blend. Two hooks in a row turn its middle twice, and it caves in)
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
    if "muscle" in n or n.startswith(("adductor longus", "tensor fasciae latae")):  # atlas muscles named without "muscle"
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
            ride = ga if sp.get("ride") else 0
            self.attach(o, ride)
            self.hook(o, pa, pb, ga, gb, ride)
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

    def hook(self, o, pa, pb, ga, gb, own=0):
        """Vertices follow group ga near pa and gb near pb, blended in between (own: the group o is attached to)."""
        d = pb - pa
        for g, name, w in ((ga, "A", lambda s: 1 - s), (gb, "B", lambda s: s)):
            vg = o.vertex_groups.new(name=name)
            for v in o.data.vertices:
                s = min(1.0, max(0.0, (v.co - pa).dot(d) / d.length_squared))
                s = s * s * (3 - 2 * s)
                vg.add([v.index], w(s), "REPLACE")
            if g == own:
                continue  # the object's own group (0, the still part) needs no hook: those vertices already follow it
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
#   "flash_zoom": z, "flash_drop": f: in a "flash_close" hook montage, this show's shot z times wider and its focus f of
#       the frame's height lower, so the moving part clears the big hook title (fmt-types-182); the step shot is as before
#   "flash_turn": deg (opt-in, Dec 31, fmt-types-195): in a "flash_close" hook montage, the assembly turned deg about the
#       vertical, as a "steady_cam" "turn" turns the step, so the hook's flash shows the step's own view; unset, 0 as before
#   "steady_cam": {"zoom", "turn", "focus"}: the step's shot keeps one framing throughout (the "steady cam" block)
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
    if model.endswith("@world"):  # "abdomen@world": the model placed by its own transforms (matrix_basis). The abdomen,
        # heart and lungs models keep their body-coordinate placement there, which an unlinked object's matrix_world
        # doesn't show, so they load on their side, and only a show that asks for this name gets the fix.
        if model not in LIB:
            LIB[model] = {}
            for n, o in _library(model[: -len("@world")]).items():
                m = bpy.data.objects.new(n, o.data)
                m.matrix_world = o.matrix_basis.copy()
                LIB[model][n] = m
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
        if t.get("hurt_at"):  # (Dec 30, fmt-types-155's radial head) only the piece nearest this point turns red
            near = self.point(t["hurt_at"])[0]
            keep = min((h for h, _, _ in pieces), key=lambda h: min((v.co - near).length for v in h.data.vertices))
            plain = part_material(f"{tag}:{t['part']}:plain", kind_of(t["part"]))  # (bone: bumped as every bone)
            for h, _, _ in pieces:
                if h is not keep:
                    for i, m in enumerate(h.data.materials):
                        if m is self.mats[t["part"]]:
                            h.data.materials[i] = plain
        tears.append({"part": t["part"], "obj": o, "pieces": pieces, "delay": t.get("delay", 0.0),
                      "show_from": t.get("show_from")})
    self.tears = tears


def _bvisible(self, t_event):
    """A jagged tear's "show_from" (Dec 30, fmt-types-155): its two pieces, still touching, replace the whole part from
    that time (so one piece can be red before the break opens at "delay"). Tears without it show as before."""
    out = _break_visible(self, t_event)
    for t in self.tears:
        if t.get("show_from") is not None and t["show_from"] <= t_event < t["delay"]:
            out = [o for o in out if o is not t["obj"]] + [h for h, _, _ in t["pieces"]]
    return out


_break_visible = Show.visible
Show.__init__, Show.visible = _binit, _bvisible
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


def _skin_bump(m, height_socket, strength, distance=0.0004):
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
    _skin_bump(m, pores.outputs["Distance"], 0.25)


def _skin_dermis(m):
    fib = _tex(m, "ShaderNodeTexNoise", 700, Detail=8.0, Distortion=2.5)
    _colour(m, fib.outputs["Fac"], (0.70, 0.33, 0.33), (0.90, 0.58, 0.55))
    _skin_bump(m, fib.outputs["Fac"], 0.15)


def _skin_fat(m):
    nt = m.node_tree
    cells = _tex(m, "ShaderNodeTexVoronoi", 260)
    cells.feature = "DISTANCE_TO_EDGE"
    _colour(m, cells.outputs["Distance"], (0.80, 0.55, 0.22), (0.98, 0.85, 0.42))
    ramp = [n for n in nt.nodes if n.type == "VALTORGB"][-1]
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.0, 0.08
    _skin_bump(m, cells.outputs["Distance"], 0.6)


def _skin_flesh(m):
    stri = _tex(m, "ShaderNodeTexWave", 900, Distortion=1.5, Detail=2.0)
    stri.wave_type, stri.bands_direction = "BANDS", "X"
    _colour(m, stri.outputs["Fac"], (0.36, 0.04, 0.04), (0.58, 0.10, 0.09))
    _skin_bump(m, stri.outputs["Fac"], 0.2)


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


def prop_tube(name, a, b, radius, n=40, head=0.0, open_ends=False):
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


def _props_init(self, name, s, tag):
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
                objs.append(prop_tube(f"{tag}:{n} screw {i + 1}", c, c - nrm * pr.get("screw_len", 0.03),
                                      pr.get("width", 0.012) * 0.14, head=pr.get("width", 0.012) * 0.3))
        else:
            objs.append(prop_tube(f"{tag}:{n}", pa, pb, pr.get("radius", 0.003), head=pr.get("head", 0.0),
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


def _props_visible(self, t_event):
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


def _props_pose(self, t_event, k=None):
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


Show.__init__, Show.visible, Show.pose = _props_init, _props_visible, _props_pose
# --- end props

# --- surgery (Dec 17, fmt-types-103 and 104): instruments and implants that read at phone size. All opt-in, per prop;
# anatomy/types.py leaves this block out of the 3D cache key of every video whose props use none of it, and a prop
# without these keys is built and moved by the props block exactly as before.
#   "shape": "drill"   a fluted twist-drill bit from "from" (its smooth shank) to "to" (its point); "radius", "flutes"
#                      (default 2), "turns" (twists along the fluted part, default 3), "shank" (share of the length, 0.3),
#                      "shank_r" (the shank's radius as a share of "radius", default 0.92; a reamer's thin shaft)
#   "shape": "screw"   a threaded screw from "from" (its head, if "head" > 0) to "to"; "radius" is the core, "thread"
#                      the thread's depth (default radius * 0.45), "pitch" (default 4 * radius)
#   "spin": rps        turns about its own axis this many times a second (a drill bit at work)
#   "grow": [t0, t1]   appears growing from "from" to "to" between event + t0 and + t1 (a tunnel as it is drilled,
#                      a graft being pulled in)
#   "leave": [t, dur]  backs out the way it came in ("slide") from event + t, over dur seconds, then is gone (plates too);
#                      [t, dur, true]: stays where it ends up (a graft strip lifted out of its tendon)
#   "sweep": [t, dur]  a band of light runs from "from" to "to" (polished metal catching the light; not on plates)
#   "glow": strength   (chrome / titanium) brighter: this emission strength (default 0.9) and a wider white highlight
#                      (a plate too, Dec 19, fmt-types-149: a polished plate laid along a bone)
#   show key "ghost_tint": [r, g, b]  the see-through ("ghost") parts take this colour (Dec 17, fmt-types-104: a dark
#                      X-ray bone behind the chrome rod, so the metal is the brightest thing on screen)
#   kinds "chrome" (polished steel, a studio reflection of its own and a cool rim, so it reads on any backdrop),
#   "titanium" (the same, blue-grey), "graft" (pink-white tendon with fibres along it), "tunnel" (a bone tunnel's
#   raw inside, dark red) and "suture" (a blue stitch)
# Such a prop is rebuilt in its own frame (z along from -> to) under two empties: "orient" and "spin", so a spin is
# one rising angle (motion blur stays clean) and "grow" is a scale along z.
SURGERY_SHAPES, SURGERY_KEYS = ("drill", "screw"), ("spin", "grow", "leave", "sweep", "glow")
KINDS.update({
    "chrome": ((0.93, 0.94, 0.96), 0.12, 0.0),
    "titanium": ((0.62, 0.70, 0.82), 0.16, 0.0),
    "graft": ((0.93, 0.48, 0.44), 0.32, 0.25),
    "tunnel": ((0.22, 0.025, 0.025), 0.55, 0.0),
    "suture": ((0.10, 0.25, 0.85), 0.35, 0.0),
})
_material_surgery = part_material
_init_surgery, _visible_surgery, _pose_surgery = Show.__init__, Show.visible, Show.pose


def part_material(tag, kind, lit=False, hurt=False):
    m = _material_surgery(tag, kind, lit, hurt)
    if kind not in ("chrome", "titanium", "graft", "tunnel", "suture"):
        return m
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    if kind in ("chrome", "titanium"):
        b.inputs["Metallic"].default_value = 1.0
        b.inputs["Coat Weight"].default_value = 0.6
        b.inputs["Coat Roughness"].default_value = 0.05
        # polished-metal banding of its own, from how squarely each spot faces the camera (the same on a rod at any
        # angle; the scene's world is a flat gray, so true reflections alone read as dull pewter): a white core
        # highlight, dark bands, a mid band, a cool rim at the outline
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.5
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        cool = (0.70, 0.85, 1.0) if kind == "titanium" else (0.60, 0.85, 1.0)
        stops = [(0.0, (1.0, 1.0, 1.0)), (0.10, (0.92, 0.95, 1.0)), (0.20, (0.05, 0.055, 0.065)),
                 (0.45, (0.42, 0.45, 0.50)), (0.68, (0.06, 0.065, 0.08)), (0.86, cool), (1.0, (0.25, 0.32, 0.40))]
        if kind == "titanium":
            stops = [(x, (c[0] * 0.85, c[1] * 0.92, c[2])) for x, c in stops]
        els = ramp.color_ramp.elements
        els[0].position, els[0].color = stops[0][0], (*stops[0][1], 1)
        els[1].position, els[1].color = stops[-1][0], (*stops[-1][1], 1)
        for x, c in stops[1:-1]:
            e = els.new(x)
            e.color = (*c, 1)
        nt.links.new(lw.outputs["Facing"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], b.inputs["Emission Color"])
        b.inputs["Base Color"].default_value = (0.55, 0.57, 0.60, 1) if not b.inputs["Base Color"].links else \
            b.inputs["Base Color"].default_value
        b.inputs["Emission Strength"].default_value = 0.9
        m["glow"] = 0.9
    elif kind == "graft":
        fib = nt.nodes.new("ShaderNodeTexWave")
        fib.wave_type, fib.bands_direction = "BANDS", "X"
        fib.inputs["Scale"].default_value = 2600
        fib.inputs["Distortion"].default_value = 3.0
        fib.inputs["Detail"].default_value = 3.0
        tc = nt.nodes.new("ShaderNodeTexCoord")
        nt.links.new(tc.outputs["Object"], fib.inputs["Vector"])
        if not b.inputs["Base Color"].links:  # a lit graft keeps the yellow highlight
            _colour(m, fib.outputs["Fac"], (0.78, 0.24, 0.24), (0.98, 0.52, 0.48))
        _skin_bump(m, fib.outputs["Fac"], 0.25, 0.0002)
        if not lit:
            b.inputs["Emission Color"].default_value = (0.95, 0.35, 0.32, 1)
            b.inputs["Emission Strength"].default_value = 0.4
    elif kind == "tunnel":
        b.inputs["Emission Color"].default_value = (0.40, 0.02, 0.02, 1)
        b.inputs["Emission Strength"].default_value = 0.3  # a dark hole that still reads through the see-through bone
    elif kind == "suture":
        b.inputs["Emission Color"].default_value = (0.15, 0.35, 1.0, 1)
        b.inputs["Emission Strength"].default_value = 0.5
    return m


def drill_mesh(name, length, r, flutes=2, turns=3.0, shank=0.3, shank_r=0.92):
    """A twist drill along +z from 0 (shank end) to length (point): a smooth shank, then helical flutes, then a cone."""
    m, rings = 48, 160
    z_sh, z_tip = length * shank, length * (1 - min(0.12, 2.5 * r / length))
    verts, faces = [], []
    for i in range(rings + 1):
        z = length * i / rings
        for j in range(m):
            th = 2 * math.pi * j / m
            if z <= z_sh:
                rr = r * shank_r if z < z_sh - r else r * (shank_r + (0.92 - shank_r) * (z - z_sh + r) / r)
            else:
                ph = th - 2 * math.pi * turns * (z - z_sh) / max(1e-6, z_tip - z_sh)
                groove = max(0.0, math.cos(flutes * ph / 2) ** 2 - 0.35) / 0.65  # land, then a deep flute
                rr = r * (1 - 0.45 * groove)
                if z > z_tip:
                    rr *= max(0.04, (length - z) / (length - z_tip))
            verts.append((rr * math.cos(th), rr * math.sin(th), z))
    for i in range(rings):
        faces += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    faces += [tuple(range(m))[::-1], tuple(rings * m + j for j in range(m))]
    return _mesh(name, verts, faces)


def screw_mesh(name, length, r, thread, pitch, head=0.0):
    """A threaded screw along +z from 0 (the head end) to length (a blunt point)."""
    m = 40
    rings = max(40, int(length / pitch * 14))
    verts, faces, lead = [], [], []
    if head:  # a domed head just behind z 0
        for z, rr in ((-head * 0.8, head * 0.7), (-head * 0.65, head), (0.0, head)):
            lead.append((z, lambda th, rr=rr: rr))
    prof = lead + [(length * i / rings, None) for i in range(rings + 1)]
    for z, f in prof:
        for j in range(m):
            th = 2 * math.pi * j / m
            if f is not None:
                rr = f(th)
            else:
                u = (z / pitch - th / (2 * math.pi)) % 1.0
                rr = r + thread * (1 - abs(2 * u - 1))
                rr *= min(1.0, 0.45 + 0.55 * (length - z) / (2 * pitch))  # tapered last turns
            verts.append((rr * math.cos(th), rr * math.sin(th), z))
    n = len(prof)
    for i in range(n - 1):
        faces += [(i * m + j, i * m + (j + 1) % m, (i + 1) * m + (j + 1) % m, (i + 1) * m + j) for j in range(m)]
    faces += [tuple(range(m))[::-1], tuple((n - 1) * m + j for j in range(m))]
    return _mesh(name, verts, faces)


def _surgery_init(self, name, s, tag):
    props = s.get("props", [])
    plain = [{**p, "shape": "rod"} if p.get("shape") in SURGERY_SHAPES else p for p in props]
    _init_surgery(self, name, {**s, "props": plain} if props else s, tag)
    if s.get("ghost_tint"):
        for gn in s.get("ghost", []):
            gb = self.mats[gn].node_tree.nodes["Principled BSDF"]
            if not gb.inputs["Base Color"].links:
                gb.inputs["Base Color"].default_value = (*s["ghost_tint"], 1)
    for pr, entry in zip(props, self.props):
        new = pr.get("shape") in SURGERY_SHAPES or any(k in pr for k in SURGERY_KEYS)
        entry["surgery"] = new
        entry["leave"] = pr.get("leave")
        if new and pr["shape"] == "plate" and pr.get("glow"):  # a polished plate: the same brighter metal as a rod's glow
            m = self.mats[pr["name"]]
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = pr["glow"]
            m["glow"] = pr["glow"]
            ramp = next(x for x in m.node_tree.nodes if x.type == "VALTORGB")
            for e in ramp.color_ramp.elements:
                if 0.05 < e.position < 0.3:
                    e.position += 0.06
        if not new or pr["shape"] == "plate":
            continue
        pa = entry["base"]  # the rod's ends, as the props block placed them
        pb = self.point(pr["to"])[0] + Vector(pr.get("shift", (0, 0, 0)))
        length = (pb - pa).length
        n = pr["name"]
        orient = bpy.data.objects.new(f"{tag}:{n}:orient", None)
        spin = bpy.data.objects.new(f"{tag}:{n}:spin", None)
        for e in (orient, spin):
            scene.collection.objects.link(e)
        orient.parent, spin.parent = entry["carrier"], orient
        orient.matrix_basis = Matrix.Translation(pa) @ entry["axis"].to_track_quat("Z", "Y").to_matrix().to_4x4()
        r = pr.get("radius", 0.003)
        if pr["shape"] == "drill":
            o = drill_mesh(f"{tag}:{n}", length, r, pr.get("flutes", 2), pr.get("turns", 3.0), pr.get("shank", 0.3),
                           pr.get("shank_r", 0.92))
            scene.collection.objects.link(o)
        elif pr["shape"] == "screw":
            o = screw_mesh(f"{tag}:{n}", length, r, pr.get("thread", r * 0.45), pr.get("pitch", 4 * r), pr.get("head", 0.0))
            scene.collection.objects.link(o)
        else:
            o = prop_tube(f"{tag}:{n}", Vector((0, 0, 0)), Vector((0, 0, length)), r, head=pr.get("head", 0.0),
                          open_ends=pr["shape"] == "tube")
        for p in o.data.polygons:
            p.use_smooth = True
        o.data.materials.clear()
        o.data.materials.append(self.mats[n])
        o.parent = spin
        for old in entry["objs"]:
            self.objs.remove(old)
            bpy.data.objects.remove(old)
        entry["objs"] = [o]
        self.objs.append(o)
        if pr.get("glow"):  # brighter metal: stronger emission, a wider white core highlight
            m = self.mats[n]
            m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = pr["glow"]
            m["glow"] = pr["glow"]
            ramp = next(x for x in m.node_tree.nodes if x.type == "VALTORGB")
            for e in ramp.color_ramp.elements:
                if 0.05 < e.position < 0.3:
                    e.position += 0.06
        entry.update({"spin_obj": spin, "spin": pr.get("spin", 0.0), "grow": pr.get("grow"), "leave": pr.get("leave"),
                      "sweep": pr.get("sweep"), "length": length})
        if pr.get("sweep"):  # a bright band along z, at a keyed position
            nt = self.mats[n].node_tree
            b = nt.nodes["Principled BSDF"]
            tc = nt.nodes.new("ShaderNodeTexCoord")
            sep = nt.nodes.new("ShaderNodeSeparateXYZ")
            nt.links.new(tc.outputs["Object"], sep.inputs["Vector"])
            pos = nt.nodes.new("ShaderNodeValue")
            pos.outputs[0].default_value = -1.0
            d = nt.nodes.new("ShaderNodeMath")
            d.operation = "SUBTRACT"
            nt.links.new(sep.outputs["Z"], d.inputs[0])
            nt.links.new(pos.outputs[0], d.inputs[1])
            band = nt.nodes.new("ShaderNodeMapRange")  # 1 at the band's centre, 0 a tenth of the length away
            band.inputs["From Min"].default_value, band.inputs["From Max"].default_value = 0.0, length * 0.1
            band.inputs["To Min"].default_value, band.inputs["To Max"].default_value = 1.0, 0.0
            ab = nt.nodes.new("ShaderNodeMath")
            ab.operation = "ABSOLUTE"
            nt.links.new(d.outputs[0], ab.inputs[0])
            nt.links.new(ab.outputs[0], band.inputs["Value"])
            boost = nt.nodes.new("ShaderNodeMath")
            boost.operation = "MULTIPLY_ADD"
            boost.inputs[1].default_value, boost.inputs[2].default_value = 4.0, self.mats[n].get("glow", 0.5)
            nt.links.new(band.outputs["Result"], boost.inputs[0])
            nt.links.new(boost.outputs[0], b.inputs["Emission Strength"])
            entry["sweep_node"] = pos


def _surgery_visible(self, t_event):
    out = _visible_surgery(self, t_event)
    for pr in self.props:
        if pr.get("leave") and t_event >= pr["leave"][0] + pr["leave"][1] and not pr["leave"][2:3] == [True]:
            out = [o for o in out if o not in pr["objs"]]
    return out


def _surgery_pose(self, t_event, k=None):
    _pose_surgery(self, t_event, k)
    for pr in self.props:
        if not pr.get("surgery"):
            continue
        c = pr["carrier"]
        if pr["leave"]:
            t0, dur = pr["leave"][:2]
            if t_event > t0:
                c.location = pr["slide"] * smooth((t_event - t0) / max(1e-3, dur))
                if k is not None:
                    c.keyframe_insert("location", frame=k)
        if "spin_obj" not in pr:
            continue
        sp = pr["spin_obj"]
        sp.rotation_euler = (0, 0, 2 * math.pi * pr["spin"] * max(0.0, t_event - pr["at"]))
        g = 1.0
        if pr["grow"]:
            t0, t1 = pr["grow"]
            g = max(1e-3, ease((t_event - t0) / max(1e-3, t1 - t0)))  # the slide's ease: keeps pace with a drill
        sp.scale = (1, 1, g)
        if k is not None:
            sp.keyframe_insert("rotation_euler", frame=k)
            sp.keyframe_insert("scale", frame=k)
        if pr.get("sweep_node") is not None:
            t0, dur = pr["sweep"]
            f = (t_event - t0) / max(1e-3, dur)
            pos = pr["sweep_node"].outputs[0]
            pos.default_value = -1.0 if not 0 <= f <= 1 else pr["length"] * (1.2 * smooth(f) - 0.1)
            if k is not None:
                pos.keyframe_insert("default_value", frame=k)


Show.__init__, Show.visible, Show.pose = _surgery_init, _surgery_visible, _surgery_pose
# --- end surgery

# --- organs (fmt-types-50 on): real soft-tissue organs and what happens to them in an emergency. A show with an
# "organ" block gets wet, living tissue instead of the bone-white kinds, and can animate:
#   "tissue": {part: kind}          materials (TISSUE below); "alpha": {part: a} see-through; "smooth" works as before
#   "also": [{"model", "parts", "kind", "alpha"}]   parts from a second model in the same body coordinates (a ghosted
#                                   sternum and ribs around the heart)
#   "tubes": [{"name", "path", "chains", "r": [r0, r1], "kind"}]   a vessel rebuilt along an atlas centre line
#                                   ("<curve> path" in the model), thicker than the atlas draws it so it reads on a phone
#   "flows": [{"name", "path", "n", "size", "kind", "v": [[t, v]], "osc": [[t, a]], "hz", "spread", "block": [s, t],
#             "drain": t, "show": [[t, on]]}]   particles (blood cells, air) running along a path at v (m/s, plus a
#                                   breathing swing a*sin), piling up behind a block at s (m along) from time t, or all
#                                   draining out of the path from t (no new ones enter: the vessel past a clot)
#   "lumps": [{"name", "kind", "size", "path", "at": [[t, s]], "grow": [[t, f]], "jolts": [[t, amp]], "spin"}]
#                                   a food bolus, clot or plaque moved along a path (s in metres along it)
#   "swell": [{"part", "by", "keys": [[t, f]], "near", "radius"}]   the part puffs up along its normals
#   "regions": [{"parts", "tubes", "seeds": [{"path", "chains", "from"}], "keys": [[t, r]], "dead": rgb}]   tissue
#                                   starved of blood: a colour spreading out from the blocked vessels (r: metres from
#                                   them), over those parts and the named tubes (the emptied arteries grey out too)
#   "window": {"parts", "keys": [[t, alpha]]}   parts that turn see-through for a while (the temporal lobe, so the
#                                   clot shows on its way up the carotid)
#   "glow": [{"parts", "color", "keys": [[t, g]]}]   an emission wash (epinephrine reaching the tissue)
#   "heart": {"parts", "pivot", "axis": [base, apex], "rhythm": [[t0, t1, mode]], "push": {"parts", "by"}}
#                                   modes: beat (a squeeze with an electric wave from the top down; "beat:2.2" at
#                                   2.2 beats a second), vf (chaotic
#                                   quivering and flicker), cpr (squeezed front to back by the sternum), still
#   "hands": {"at": P, "rot", "size", "on": [[t, f]], "lift"}   two stacked hands on the breastbone (CPR), riding the
#                                   heart's "push"; f 0 is lifted off and gone, 1 on the chest
#   "shock": {"on", "box": {"at", "size", "tilt"}, "pads": [{"at", "on", "tilt", "sag"}], "pad": [w, h], "path": [P],
#             "t", "dur"}           an AED unit, a wire to each pad (white foam, blue gel rim, a bolt on a red disc), and
#                                   at t a bright pulse running along "path" from pad to pad (no flash over the heart)
#   "notes": [{"text", "when": [t0, t1], "pins": [P or {"obj"}], "place": [x, y], "color"}]   a label (drawn by
#                                   anatomy/types.py at "place", 1080 x 1920) with a leader to each pin;
#                                   "style": "tag" (Dec 26, fmt-types-178's count) is a small number beside its pin
#                                   at pin + "offset" [dx, dy] px (no box, no leader, it follows the pin; with
#                                   "column": x its words stay at that x, a hairline to the pin), "style":
#                                   "count" a big total ("7\nVERTEBRAE") at "place" (no leader)
#   heart extras (Dec 5): "vf_parts" (where the squiggles show), "vf_rgb", "wave_rgb", "vf_scale_tex", "vf_width",
#                                   "vf_mask": [scale, level] (only some squiggles light), "vf_glow", "cpr_glow",
#                                   "vf_shake" (metres); rhythm mode "cpr_after" (pushes with no VF, after a shock)
#   "also" parts can "fade": [[t, f]] in and out
#   "section": {"at", "r", "open": [[t, f]], "glow": [[t, g]]}   a slice of the airway facing the camera; its opening
#                                   narrows as the lining swells
# Times are seconds after the event, or "L2", "L2+0.5", "E3-0.4" (line 2's start, line 3's end), "END" (the shot's
# whip out): anatomy/types.py passes each organ show its lines' times ("beats"). anatomy/types.py leaves this block
# out of the 3D cache key when no show has an organ block.
import random  # noqa: E402
import re  # noqa: E402

from mathutils import noise  # noqa: E402

TISSUE = {  # base colour (linear), roughness, subsurface, wet coat
    "mucosa": ((0.62, 0.20, 0.21), 0.30, 0.55, 0.6),
    "trachea": ((0.66, 0.26, 0.27), 0.30, 0.5, 0.6),       # its ridges turn the paler cartilage colour
    "cartilage": ((0.80, 0.58, 0.55), 0.32, 0.4, 0.5),
    "tongue": ((0.58, 0.15, 0.17), 0.38, 0.55, 0.6),
    "esophagus": ((0.52, 0.20, 0.18), 0.36, 0.45, 0.5),
    "brain": ((0.66, 0.40, 0.38), 0.40, 0.35, 0.4),
    "myocardium": ((0.42, 0.06, 0.05), 0.38, 0.45, 0.3),
    "artery": ((0.62, 0.03, 0.025), 0.28, 0.3, 0.6),
    "aorta": ((0.66, 0.12, 0.10), 0.28, 0.35, 0.6),
    "vein": ((0.12, 0.16, 0.42), 0.30, 0.3, 0.6),
    "bone": ((0.80, 0.76, 0.68), 0.5, 0.1, 0.0),
    "food": ((0.62, 0.42, 0.18), 0.6, 0.25, 0.25),
    "clot": ((0.16, 0.012, 0.012), 0.42, 0.2, 0.4),
    "plaque": ((0.88, 0.72, 0.30), 0.45, 0.35, 0.3),
    "amber": ((0.80, 0.30, 0.02), 0.42, 0.2, 0.25),       # a BONE being taught (Dec 26): strong amber, not muscle red
    "amber_late": ((0.80, 0.76, 0.68), 0.45, 0.15, 0.1),  # bone that turns amber as its glow comes on (fmt-types-179)
    "pad": ((0.85, 0.86, 0.88), 0.55, 0.0, 0.2),
    "skin": ((0.78, 0.52, 0.40), 0.48, 0.35, 0.15),
    "gel": ((0.32, 0.52, 0.72), 0.18, 0.0, 0.8),
    "aed": ((0.02, 0.38, 0.14), 0.38, 0.0, 0.5),
    "screen": ((0.02, 0.02, 0.025), 0.2, 0.0, 0.8),
    "cable": ((0.035, 0.035, 0.04), 0.42, 0.0, 0.4),
    "icon": ((0.75, 0.02, 0.02), 0.4, 0.0, 0.3),
    "white": ((0.9, 0.9, 0.9), 0.4, 0.0, 0.3),
}
CARTILAGE_RGB = (0.86, 0.66, 0.62)
PARTICLE = {"blood": ((1.0, 0.38, 0.22), 4.0), "air": ((0.55, 0.85, 1.0), 5.0), "epi": ((1.0, 0.78, 0.25), 8.0)}
_organ_init, _organ_visible, _organ_pose = Show.__init__, Show.visible, Show.pose
_FC = {}


def kf(idb, path, index, frame, value):
    """One linear keyframe, fast (no depsgraph update per key)."""
    key = (idb.as_pointer(), path, index)  # not the name: every material's node tree is called "Shader Nodetree"
    fc = _FC.get(key)
    if fc is None:
        ad = idb.animation_data or idb.animation_data_create()
        if ad.action is None:
            ad.action = bpy.data.actions.new(f"{idb.name}-act")
        fc = ad.action.fcurves.find(path, index=index) or ad.action.fcurves.new(path, index=index)
        _FC[key] = fc
    fc.keyframe_points.insert(frame, value, options={"FAST"}).interpolation = "LINEAR"


def put(obj, attr, value, k, idb=None, path=None):
    """Set obj.attr (a float or a vector) and, at frame k, key it."""
    setattr(obj, attr, value)
    if k is None:
        return
    idb, path = idb or obj, path or attr
    if hasattr(value, "__len__"):
        for i, x in enumerate(value):
            kf(idb, path, i, k, x)
    else:
        kf(idb, path, 0, k, value)


def curve(keys, t, default=0.0):
    """Piecewise-linear value of [[t, v], ...] at t (held before the first and after the last key)."""
    if not keys:
        return default
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if t <= b:
            f = smooth((t - a) / max(1e-6, b - a))
            return va + (vb - va) * f
    return keys[-1][1]


def _nodes_math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation, n.use_clamp = op, clamp
    for i, x in enumerate((a, b)):
        if x is None:
            continue
        if isinstance(x, (int, float)):
            n.inputs[i].default_value = x
        else:
            nt.links.new(x, n.inputs[i])
    return n.outputs[0]


def _value(nt, name, v=0.0):
    n = nt.nodes.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n


def organ_mat(tag, kind, alpha=1.0, ridges=False, region=None, glow=None, heart=None, window=False):
    """Living tissue: subsurface light, a wet clear coat, darker down in the folds. Optional inputs, each a Value node
    the show keys: R (how far the starved region has spread; vertex attribute "rd" is the distance from the blocked
    vessels), G (an emission wash), and for the heart W/F (the beat's electric wave and where it is along the heart)
    and E (ventricular fibrillation's chaotic flicker, its pattern moved by the Mapping node "O")."""
    rgb, rough, sss, coat = TISSUE[kind]
    m = bpy.data.materials.new(tag)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.32, 0.22)
    b.inputs["Subsurface Scale"].default_value = 0.004
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.12
    b.inputs["Specular IOR Level"].default_value = 0.55
    col = nt.nodes.new("ShaderNodeRGB")
    col.outputs[0].default_value = (*rgb, 1)
    base = col.outputs[0]
    if ridges:  # the trachea's cartilage rings: its outward ridges ("ridge" 0-1) paler than the grooves between
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "ridge"
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(base, mx.inputs["A"])
        mx.inputs["B"].default_value = (*CARTILAGE_RGB, 1)
        nt.links.new(at.outputs["Fac"], mx.inputs["Factor"])
        base = mx.outputs["Result"]
    if region:  # starved tissue: the dead colour within R of the blocked vessels, with a soft edge
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "rd"
        r = _value(nt, "R", -1.0).outputs[0]
        f = _nodes_math(nt, "DIVIDE", _nodes_math(nt, "SUBTRACT", r, at.outputs["Fac"]), region.get("soft", 0.004))
        f = _nodes_math(nt, "MINIMUM", _nodes_math(nt, "MAXIMUM", f, 0.0), 1.0)
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(base, mx.inputs["A"])
        mx.inputs["B"].default_value = (*region["dead"], 1)
        nt.links.new(f, mx.inputs["Factor"])
        base = mx.outputs["Result"]
        nt.links.new(_nodes_math(nt, "MULTIPLY", _nodes_math(nt, "SUBTRACT", 1.0, f), sss), b.inputs["Subsurface Weight"])
    if kind == "amber_late" and glow:  # (fmt-types-179's count) bone white until its glow G rises, then amber
        f = _nodes_math(nt, "DIVIDE", _nodes_math(nt, "SUBTRACT", _value(nt, "G", 0.0).outputs[0], 0.2), 0.7)
        f = _nodes_math(nt, "MINIMUM", _nodes_math(nt, "MAXIMUM", f, 0.0), 1.0)
        mx = nt.nodes.new("ShaderNodeMix")
        mx.data_type = "RGBA"
        nt.links.new(base, mx.inputs["A"])
        mx.inputs["B"].default_value = (*TISSUE["amber"][0], 1)
        nt.links.new(f, mx.inputs["Factor"])
        base = mx.outputs["Result"]
    ao = nt.nodes.new("ShaderNodeAmbientOcclusion")  # darker in the folds, so the shapes read
    ao.inputs["Distance"].default_value = 0.006
    nt.links.new(base, ao.inputs["Color"])
    dark = nt.nodes.new("ShaderNodeMix")
    dark.data_type = "RGBA"
    sep = nt.nodes.new("ShaderNodeMix")
    sep.data_type = "RGBA"
    nt.links.new(base, sep.inputs["A"])
    sep.inputs["B"].default_value = (0, 0, 0, 1)
    sep.inputs["Factor"].default_value = 0.7
    nt.links.new(sep.outputs["Result"], dark.inputs["A"])
    nt.links.new(base, dark.inputs["B"])
    nt.links.new(_nodes_math(nt, "POWER", ao.outputs["AO"], 2.0), dark.inputs["Factor"])
    nt.links.new(dark.outputs["Result"], b.inputs["Base Color"])
    emit = []
    if glow:
        g = (nt.nodes.get("G") or _value(nt, "G", 0.0)).outputs[0]  # (amber_late made it already: one G per material)
        emit.append((glow, g))
    if heart:  # the beat's electric wave (a band moving base to apex) and VF's flicker
        tc = nt.nodes.new("ShaderNodeTexCoord")
        base_p, apex = Vector(heart["axis"][0]), Vector(heart["axis"][1])
        ax = (apex - base_p)
        span = ax.length
        rel = nt.nodes.new("ShaderNodeVectorMath")
        rel.operation = "SUBTRACT"
        nt.links.new(tc.outputs["Object"], rel.inputs[0])
        rel.inputs[1].default_value = base_p
        dot = nt.nodes.new("ShaderNodeVectorMath")
        dot.operation = "DOT_PRODUCT"
        nt.links.new(rel.outputs[0], dot.inputs[0])
        dot.inputs[1].default_value = ax / (span * span)
        s = dot.outputs["Value"]  # 0 at the base, 1 at the apex
        fr = _value(nt, "F", -1.0).outputs[0]
        w = _value(nt, "W", 0.0).outputs[0]
        d = _nodes_math(nt, "DIVIDE", _nodes_math(nt, "SUBTRACT", s, fr), heart.get("wave_width", 0.09))
        band = _nodes_math(nt, "EXPONENT", _nodes_math(nt, "MULTIPLY", _nodes_math(nt, "MULTIPLY", d, d), -1.0))
        emit.append((heart.get("wave_rgb", (1.0, 0.85, 0.35)), _nodes_math(nt, "MULTIPLY", band, w)))
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.name = mp.label = "O"
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = heart.get("vf_scale_tex", 45.0)
        nz.inputs["Detail"].default_value = 2.0
        nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        e = _value(nt, "E", 0.0).outputs[0]
        # thin, broken squiggles (the noise's mid-level contour): many small chaotic wavelets instead of one wave
        spark = _nodes_math(nt, "MAXIMUM", _nodes_math(nt, "SUBTRACT", 1.0, _nodes_math(
            nt, "DIVIDE", _nodes_math(nt, "ABSOLUTE", _nodes_math(nt, "SUBTRACT", nz.outputs["Fac"], 0.5)),
            heart.get("vf_width", 0.018))), 0.0)
        if heart.get("vf_mask"):  # only some stretches of the contour light: separate short arcs, not a net (Dec 5)
            mk = nt.nodes.new("ShaderNodeTexNoise")
            mk.inputs["Scale"].default_value = heart["vf_mask"][0]
            mk.inputs["Detail"].default_value = 0.0
            nt.links.new(mp.outputs[0], mk.inputs["Vector"])
            on = _nodes_math(nt, "DIVIDE", _nodes_math(nt, "SUBTRACT", mk.outputs["Fac"], heart["vf_mask"][1]), 0.04)
            spark = _nodes_math(nt, "MULTIPLY", spark, _nodes_math(nt, "MINIMUM", _nodes_math(nt, "MAXIMUM", on, 0.0), 1.0))
        emit.append((heart.get("vf_rgb", (1.0, 0.9, 0.55)), _nodes_math(nt, "MULTIPLY", spark, e)))
    if emit:  # add the emissions up into the Principled's emission (colour x strength)
        acc = None
        for rgb_, strength in emit:
            c = nt.nodes.new("ShaderNodeMix")
            c.data_type = "RGBA"
            c.blend_type = "MULTIPLY"
            c.inputs["Factor"].default_value = 1.0
            c.inputs["A"].default_value = (*rgb_, 1)
            val = nt.nodes.new("ShaderNodeCombineColor")
            for ch in ("Red", "Green", "Blue"):
                nt.links.new(strength, val.inputs[ch])
            nt.links.new(val.outputs[0], c.inputs["B"])
            if acc is None:
                acc = c.outputs["Result"]
            else:
                add = nt.nodes.new("ShaderNodeMix")
                add.data_type = "RGBA"
                add.blend_type = "ADD"
                add.inputs["Factor"].default_value = 1.0
                nt.links.new(acc, add.inputs["A"])
                nt.links.new(c.outputs["Result"], add.inputs["B"])
                acc = add.outputs["Result"]
        nt.links.new(acc, b.inputs["Emission Color"])
        b.inputs["Emission Strength"].default_value = 1.0
    if alpha < 1 or window:  # blended, front faces only: a clean see-through skin (dithering looked like dust)
        b.inputs["Alpha"].default_value = alpha
        m.surface_render_method = "BLENDED"
        m.use_transparency_overlap = False
    if window:  # a see-through window the show opens and closes (Value "A": the alpha)
        nt.links.new(_value(nt, "A", alpha).outputs[0], b.inputs["Alpha"])
    return m


def glow_mat(tag, rgb, strength):
    m = bpy.data.materials.new(tag)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = strength
    nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m


def link_obj(name, me):
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def resample(pts, step):
    """A polyline resampled every `step` metres (Catmull-Rom between the points, so corners round off)."""
    if len(pts) < 2:
        return pts
    dense = []
    ext = [pts[0] + (pts[0] - pts[1])] + pts + [pts[-1] + (pts[-1] - pts[-2])]
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        n = max(2, int((p2 - p1).length / (step * 0.25)))
        for j in range(n):
            t = j / n
            dense.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t +
                                (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    dense.append(pts[-1])
    out, acc = [dense[0]], 0.0
    for a, b in zip(dense, dense[1:]):
        acc += (b - a).length
        if acc >= step:
            out.append(b)
            acc = 0.0
    if (out[-1] - dense[-1]).length > 1e-6:
        out.append(dense[-1])
    return out


class Path_:
    """A polyline with arc-length lookup: at(s) -> point, tangent."""

    def __init__(self, pts):
        self.pts = pts
        self.cum = [0.0]
        for a, b in zip(pts, pts[1:]):
            self.cum.append(self.cum[-1] + (b - a).length)
        self.length = self.cum[-1]

    def at(self, s):
        s = min(max(s, 0.0), self.length)
        lo, hi = 0, len(self.cum) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if self.cum[mid] <= s:
                lo = mid
            else:
                hi = mid
        a, b = self.pts[lo], self.pts[hi]
        seg = max(1e-9, self.cum[hi] - self.cum[lo])
        f = (s - self.cum[lo]) / seg
        return a.lerp(b, f), (b - a).normalized()


def chains_of(me):
    """The edge-only centre-line mesh as polylines, each in its stored order (proximal to distal for the atlas)."""
    adj = {}
    for e in me.edges:
        a, b = e.vertices
        adj.setdefault(a, []).append(b)
        adj.setdefault(b, []).append(a)
    seen, out = set(), []
    for v in sorted(adj):
        if v in seen or len(adj[v]) != 1:
            continue
        ch, prev, cur = [v], None, v
        seen.add(v)
        while True:
            nx = [n for n in adj[cur] if n != prev and n not in seen]
            if not nx:
                break
            prev, cur = cur, nx[0]
            ch.append(cur)
            seen.add(cur)
        out.append([me.vertices[i].co.copy() for i in ch])
    return out


def tube_mesh(name, pts, r0, r1, seg=12):
    bm = bmesh.new()
    rings = []
    n = len(pts)
    prev_side = None
    for i, p in enumerate(pts):
        tan = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        side = tan.orthogonal().normalized() if prev_side is None else (prev_side - tan * prev_side.dot(tan)).normalized()
        prev_side = side
        up = tan.cross(side)
        r = r0 + (r1 - r0) * i / max(1, n - 1)
        rings.append([bm.verts.new(p + (side * math.cos(2 * math.pi * j / seg) + up * math.sin(2 * math.pi * j / seg)) * r)
                      for j in range(seg)])
    for a, b in zip(rings, rings[1:]):
        for j in range(seg):
            bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    bm.faces.new(rings[0][::-1])
    bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def lump_mesh(name, size, kind, seed):
    """A food bolus (lumpy, a little flattened), a clot (a dark, knobbly plug) or a plaque (a smooth yellow mound)."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    rough = {"food": 0.22, "clot": 0.30, "plaque": 0.08}.get(kind, 0.15)
    for v in bm.verts:
        d = v.co.normalized()
        bump = noise.noise(d * 2.2 + Vector((seed, seed * 0.7, 0))) * rough + noise.noise(d * 6 + Vector((0, seed, 3))) * rough * 0.35
        v.co = Vector((d.x * size[0], d.y * size[1], d.z * size[2])) * (1 + bump)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


class Organ:
    def __init__(self, sh, o, tag, name):
        self.sh, self.o, self.tag = sh, o, tag
        self.beats, self.end = o.get("beats", []), o.get("end", 9.0)
        lib = library(sh.s["model"])
        self.paths = {}
        for n, src in lib.items():
            if n.endswith(" path"):
                self.paths[n] = [[p.copy() for p in ch] for ch in chains_of(src.data)]
        self.extra = []  # objects of ours that show with the parts (particles, lumps, pads...)
        self.keyed = []  # callables (t, k) run by pose
        self.cpr_depth = lambda t: 0.0  # how far a CPR push has the chest in, 0-1 (build_heart sets it)
        alpha = o.get("alpha", {})
        for n, kind in o.get("tissue", {}).items():
            if n not in sh.parts:
                continue
            ob = sh.parts[n]
            win = o.get("window") and n in o["window"]["parts"]
            m = organ_mat(f"{tag}:{n}:org", kind, alpha.get(n, 1.0), ridges=kind == "trachea",
                          glow=self.glow_colour(n), region=self.region_of(n), heart=self.heart_of(n), window=win)
            ob.data.materials.clear()
            ob.data.materials.append(m)
            sh.mats[n] = m
            if kind == "trachea":
                self.ridges(ob)
        for n, z in o.get("clip", {}).items():  # cut a long part (the oesophagus) off below height z, capped
            me = sh.parts[n].data
            bm = bmesh.new()
            bm.from_mesh(me)
            res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z),
                                         plane_no=(0, 0, 1), clear_inner=True)
            cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            if cut:
                bmesh.ops.holes_fill(bm, edges=cut, sides=0)
            bm.to_mesh(me)
            bm.free()
            for p_ in me.polygons:
                p_.use_smooth = True
        for a in o.get("also", []):
            src = library(a["model"])
            for n in a["parts"]:
                ob = fresh(src[n], tag, a.get("smooth", False))
                ob.data.materials.clear()
                m = organ_mat(f"{tag}:{n}:also", a.get("kind", "bone"), a.get("alpha", 1.0), window=bool(a.get("fade")))
                ob.data.materials.append(m)
                sh.parts[n], sh.mats[n], sh.group_of[n] = ob, m, 0
                sh.attach(ob, 0)
                sh.objs.append(ob)
            if a.get("fade"):  # it fades in (and out) when the story needs it (the breastbone, for CPR)
                self.keyed.append(self.fader(a["parts"], self.keys(a["fade"]), a.get("alpha", 1.0)))
        for tb in o.get("tubes", []):
            chains = self.paths[tb["path"]]
            which = tb.get("chains") or list(range(len(chains)))
            for ci in which:
                pts = resample(chains[ci], 0.0012)
                r = tb.get("r", [0.001, 0.0007])
                if ci != which[0] and tb.get("branch_r"):
                    r = tb["branch_r"]
                nm = f"{tb['name']} {ci}"
                ob = link_obj(f"{tag}:{nm}", tube_mesh(nm, pts, r[0], r[1]))
                kind = tb.get("kind", "artery")
                reg = next((r for r in o.get("regions", []) if tb["name"] in r.get("tubes", [])), None)
                m = organ_mat(f"{tag}:{nm}", kind, tb.get("alpha", 1.0), glow=self.glow_colour(tb["name"]), region=reg)
                if reg is not None:
                    reg.setdefault("_tube_parts", []).append(nm)
                ob.data.materials.append(m)
                sh.parts[nm], sh.mats[nm], sh.group_of[nm] = ob, m, 0
                sh.attach(ob, 0)
                sh.objs.append(ob)
        self.build_heart()
        for r in o.get("regions", []):
            self.build_region(r)
        for s_ in o.get("swell", []):
            self.build_swell(s_)
        for f in o.get("flows", []):
            self.build_flow(f)
        for lp in o.get("lumps", []):
            self.build_lump(lp)
        if o.get("section"):
            self.build_section(o["section"])
        if o.get("hands"):
            self.build_hands(o["hands"])
        if o.get("shock"):
            self.build_shock(o["shock"])
        if o.get("window"):
            wks = self.keys(o["window"]["keys"])

            def win_run(t, k):
                v = curve(wks, t, 1.0)
                for n in o["window"]["parts"]:
                    if n in sh.mats:
                        self.key_node(n, "A", v, k)
            self.keyed.append(win_run)
        for g in o.get("glow", []):
            if g.get("keys"):
                self.keyed.append(self.glow_keys(g))

    # --- times
    def T(self, x):
        """Seconds after the event for a time spec: a number, "L2" (line 2's start), "E2" (its end), "END" (the
        shot's end), each with an optional "+0.5" / "-0.4"."""
        if isinstance(x, (int, float)):
            return float(x)
        m = re.fullmatch(r"\s*(L|E)(\d+)|\s*(END)", x.split("+")[0].split("-")[0])
        off = 0.0
        rest = x[len(x.split("+")[0].split("-")[0]):]
        if rest:
            off = float(rest)
        if m.group(3):
            return self.end + off
        i = int(m.group(2)) - 1
        b = self.beats[min(i, len(self.beats) - 1)] if self.beats else [2.0 * i, 2.0 * i + 2.0]
        return (b[0] if m.group(1) == "L" else b[1]) + off

    def keys(self, ks):
        return sorted([[self.T(t), v] for t, v in ks], key=lambda kv: kv[0])

    def path(self, spec):
        """A path spec: "<name> path" (chain 0 or "chain": i) or a list of points ({"xyz"} or {"centre": part,
        "z": [z0, z1], "n"}: the centroid line of that part between two heights)."""
        if isinstance(spec, dict) and "path" in spec:
            return Path_(resample(self.paths[spec["path"]][spec.get("chain", 0)], spec.get("step", 0.0008)))
        pts = []
        for p in spec:
            if "xyz" in p:
                pts.append(Vector(p["xyz"]))
            elif "centre" in p:
                ob = self.sh.parts[p["centre"]]
                vs = [v.co for v in ob.data.vertices]
                z0, z1 = p["z"]
                n = p.get("n", 8)
                for i in range(n + 1):
                    z = z0 + (z1 - z0) * i / n
                    band = [v for v in vs if abs(v.z - z) < 0.004]
                    if band:
                        c = sum(band, Vector()) / len(band)
                        c.z = z
                        pts.append(c)
            elif "part" in p:
                pts.append(self.sh.point(p)[0])
        return Path_(resample(pts, 0.0008))

    # --- materials' extra inputs
    def glow_colour(self, n):
        for g in self.o.get("glow", []):
            if n in g["parts"]:
                return g["color"]
        return None

    def region_of(self, n):
        for r in self.o.get("regions", []):
            if n in r["parts"]:
                return r
        return None

    def heart_of(self, n):
        h = self.o.get("heart")
        return h if h and n in h.get("glow_parts", h["parts"]) else None

    def node(self, part, name):
        m = self.sh.mats[part]
        return m.node_tree.nodes.get(name)

    def key_node(self, part, name, value, k):
        nd = self.node(part, name)
        if nd is None:
            return
        nd.outputs[0].default_value = value
        if k is not None:
            kf(self.sh.mats[part].node_tree, f'nodes["{nd.name}"].outputs[0].default_value', 0, k, value)

    def fader(self, parts, ks, alpha):
        def run(t, k):
            v = curve(ks, t, 1.0) * alpha
            for n in parts:
                self.key_node(n, "A", v, k)
        return run

    def glow_keys(self, g):
        ks = self.keys(g["keys"])

        def run(t, k):
            v = curve(ks, t)
            for n in g["parts"]:
                if n in self.sh.mats:
                    self.key_node(n, "G", v, k)
        return run

    # --- geometry helpers
    def ridges(self, ob):
        """Vertex attribute "ridge": 1 on the trachea's outward rings, 0 in the grooves (radius vs. its neighbours
        up and down, around the local centre line)."""
        vs = [v.co for v in ob.data.vertices]
        zs = sorted(v.z for v in vs)
        z0, z1 = zs[0], zs[-1]
        bins = 60
        cent = []
        for i in range(bins + 1):
            z = z0 + (z1 - z0) * i / bins
            band = [v for v in vs if abs(v.z - z) < (z1 - z0) / bins]
            cent.append(sum(band, Vector()) / len(band) if band else None)
        def centre(z):
            i = min(bins, max(0, int(round((z - z0) / max(1e-9, z1 - z0) * bins))))
            j = i
            while cent[j] is None:
                j = j - 1 if j > 0 else j + 1
            return cent[j]
        rad = []
        for v in vs:
            c = centre(v.z)
            rad.append(math.hypot(v.x - c.x, v.y - c.y))
        tree = kdtree.KDTree(len(vs))
        for i, v in enumerate(vs):
            tree.insert(v, i)
        tree.balance()
        out = []
        for i, v in enumerate(vs):
            near = tree.find_range(v, 0.0035)
            mean = sum(rad[j] for _, j, _ in near) / max(1, len(near))
            out.append(min(1.0, max(0.0, (rad[i] - mean) / 0.0006 + 0.5)))
        a = ob.data.attributes.new("ridge", "FLOAT", "POINT")
        a.data.foreach_set("value", out)

    def build_region(self, r):
        seeds = []
        for sd in r["seeds"]:
            if "xyz" in sd:
                seeds.append(Vector(sd["xyz"]))
                continue
            chains = self.paths[sd["path"]]
            for ci in sd.get("chains", range(len(chains))):
                pts = resample(chains[ci], 0.001)
                seeds += pts[int(len(pts) * sd.get("from", 0.0)):]
        tree = kdtree.KDTree(len(seeds))
        for i, p in enumerate(seeds):
            tree.insert(p, i)
        tree.balance()
        for n in r["parts"] + r.get("_tube_parts", []):
            if n not in self.sh.parts:
                continue
            me = self.sh.parts[n].data
            a = me.attributes.get("rd") or me.attributes.new("rd", "FLOAT", "POINT")
            a.data.foreach_set("value", [tree.find(v.co)[2] for v in me.vertices])
        ks = self.keys(r["keys"])

        def run(t, k):
            v = curve(ks, t, -1.0)
            for n in r["parts"] + r.get("_tube_parts", []):
                if n in self.sh.mats:
                    self.key_node(n, "R", v, k)
        self.keyed.append(run)

    def build_swell(self, s_):
        ob = self.sh.parts[s_["part"]]
        if not ob.data.shape_keys:
            ob.shape_key_add(name="Basis", from_mix=False)
        sk = ob.shape_key_add(name="swell", from_mix=False)
        near = Vector(s_["near"]) if s_.get("near") else None
        for i, v in enumerate(ob.data.vertices):
            w = 1.0
            if near is not None:
                w = max(0.0, 1 - (v.co - near).length / s_["radius"]) ** 1.5
            sk.data[i].co = v.co + v.normal * s_["by"] * w
        ks = self.keys(s_["keys"])
        key = ob.data.shape_keys

        def run(t, k):
            v = curve(ks, t)
            sk.value = v
            if k is not None:
                kf(key, 'key_blocks["swell"].value', 0, k, v)
        self.keyed.append(run)

    def holder(self, name, p):
        """An empty at body point p under the show's root: objects parented to it move with the assembly."""
        e = bpy.data.objects.new(f"{self.tag}:{name}", None)
        scene.collection.objects.link(e)
        e.parent = self.sh.root
        e.location = p
        return e

    # --- particles
    def ride(self, ob, spec):
        """Parent to the beating heart (when there is one and the spec doesn't say "ride": false), else the root."""
        if getattr(self, "heart_e", None) is not None and spec.get("ride", True):
            ob.parent = self.heart_e
            ob.matrix_parent_inverse = Matrix.Translation(-self.heart_piv)
        else:
            ob.parent = self.sh.root

    def build_flow(self, f):
        P = self.path(f["path"])
        n, size = f.get("n", 30), f.get("size", 0.0008)
        rgb, strength = PARTICLE[f.get("kind", "blood")]
        mat = glow_mat(f"{self.tag}:{f['name']}", rgb, f.get("strength", strength))
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        me = bpy.data.meshes.new(f"{self.tag}:{f['name']}")
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(mat)
        rng = random.Random(f.get("seed", 5))
        parts = []
        for i in range(n):
            ob = link_obj(f"{self.tag}:{f['name']}:{i}", me)
            self.ride(ob, f)
            off = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * f.get("spread", 0.0)
            parts.append((ob, (i + rng.uniform(-0.3, 0.3)) / n * P.length, off, size * rng.uniform(0.75, 1.2)))
            self.extra.append(ob)
        vks, oks = self.keys(f.get("v", [[0, 0.02]])), self.keys(f.get("osc", [[0, 0.0]]))
        hz = f.get("hz", 0.3)
        shows = self.keys(f.get("show", [[0, 1.0]]))
        # distance travelled since t = -8 s, integrated finely once
        t0, dt = -8.0, 1 / 240
        table = [0.0]
        for i in range(int(60 / dt)):
            t = t0 + i * dt
            table.append(table[-1] + (curve(vks, t) + curve(oks, t) * math.sin(2 * math.pi * hz * t)
                                      + f.get("cpr_v", 0.0) * self.cpr_depth(t)) * dt)

        def D(t):
            i = (t - t0) / dt
            i0 = int(min(max(i, 0), len(table) - 2))
            return table[i0] + (table[i0 + 1] - table[i0]) * (i - i0)
        block = [self.T(f["block"][1]), f["block"][0]] if f.get("block") else None
        drain = self.T(f["drain"]) if f.get("drain") is not None else None
        L = P.length

        def place(t):
            out = []
            for ob, s0, off, r in parts:
                s = (s0 + D(t)) % L
                if block and t > block[0]:
                    sb = (s0 + D(block[0])) % L
                    s = sb + D(t) - D(block[0])
                    if sb <= block[1]:  # upstream of the clot: they pile up behind it
                        ahead = sum(1 for _, q0, _, _ in parts if sb < (q0 + D(block[0])) % L <= block[1])
                        s = min(s, block[1] - (ahead + 0.6) * r * 1.7)
                    elif s > L:
                        s = None
                if drain is not None and t > drain:
                    sd = (s0 + D(drain)) % L
                    s = sd + D(t) - D(drain)
                    if s > L:
                        s = None
                out.append(s)
            return out

        def run(t, k):
            vis = curve(shows, t, 1.0)
            for (ob, s0, off, r), s in zip(parts, place(t)):
                if s is None:
                    sc = 0.0
                    p = P.at(L)[0]
                else:
                    p = P.at(s)[0] + off
                    edge = min(1.0, s / (0.06 * L + 1e-6), (L - s) / (0.06 * L + 1e-6)) if not f.get("open_end") else min(1.0, s / (0.06 * L + 1e-6))
                    sc = r * vis * max(0.0, min(1.0, edge))
                put(ob, "location", p, k)
                put(ob, "scale", (max(sc, 1e-5),) * 3, k)
        self.keyed.append(run)

    def build_lump(self, lp):
        P = self.path(lp["path"])
        kind = lp.get("kind", "food")
        me = lump_mesh(f"{self.tag}:{lp['name']}", lp["size"], kind, lp.get("seed", 3))
        m = organ_mat(f"{self.tag}:{lp['name']}", kind, glow=lp.get("glow"))
        me.materials.append(m)
        ob = link_obj(f"{self.tag}:{lp['name']}", me)
        self.ride(ob, lp)
        self.sh.parts[lp["name"]], self.sh.mats[lp["name"]], self.sh.group_of[lp["name"]] = ob, m, 0
        self.extra.append(ob)
        at, grow = self.keys(lp["at"]), self.keys(lp.get("grow", [[0, 1.0]]))
        jolts = [[self.T(t), a] for t, a in lp.get("jolts", [])]
        glows = self.keys(lp.get("glow_keys", [[0, 0.0]]))
        spin = lp.get("spin", 0.0)
        L = P.length

        def run(t, k):
            s = curve(at, t) * (L if lp.get("frac") else 1.0)
            p, tan = P.at(s)
            for tj, a in jolts:  # a quick push back up the path, easing back
                u = t - tj
                if 0 <= u < 0.28:
                    p = p - tan * a * math.sin(math.pi * u / 0.28)
            g = curve(grow, t)
            put(ob, "location", p, k)
            put(ob, "scale", (max(g, 1e-5),) * 3, k)
            rot = tan.to_track_quat("Z", "Y").to_euler()
            rot.z += spin * t
            put(ob, "rotation_euler", rot, k)
            if lp.get("glow"):
                self.key_node(lp["name"], "G", curve(glows, t), k)
        self.keyed.append(run)

    # --- heart
    def build_heart(self):
        h = self.o.get("heart")
        if not h:
            return
        piv = self.sh.point(h["pivot"])[0]
        e = self.holder("heartbeat", piv)
        self.heart_e, self.heart_piv = e, piv
        for n in h["parts"] + h.get("ride", []):
            ob = self.sh.parts[n]
            ob.parent = e
            ob.matrix_parent_inverse = Matrix.Translation(-piv)
        jit = self.holder("vf-noise", piv)
        tex = bpy.data.textures.new(f"{self.tag}:vf", "CLOUDS")
        tex.noise_scale = h.get("vf_scale", 0.012)
        mods = []
        for n in h["parts"]:
            ob = self.sh.parts[n]
            md = ob.modifiers.new("vf", "DISPLACE")
            md.texture, md.texture_coords, md.texture_coords_object = tex, "OBJECT", jit
            md.strength = 0.0
            mods.append(ob)
        push = h.get("push")
        if push:
            pe = self.holder("push", Vector())
            self.push_e = pe
            for n in push["parts"]:
                ob = self.sh.parts[n]
                ob.parent = pe
                ob.matrix_parent_inverse = Matrix()
        rhythm = [[self.T(a), self.T(b), mode] for a, b, mode in h["rhythm"]]
        rng = random.Random(11)
        jumps = [Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))) * 0.05 for _ in range(4000)]
        glow_parts = [n for n in h.get("glow_parts", h["parts"]) if n in self.sh.mats]
        flick_parts = set(h.get("vf_parts", glow_parts))  # where VF's squiggles show (the ventricles, Dec 5)
        hz_beat, hz_cpr = h.get("hz", 1.2), h.get("cpr_hz", 1.85)
        shake = h.get("vf_shake", 0.0)

        def mode_at(t):
            if t < rhythm[0][0]:
                return rhythm[0][2], t - rhythm[0][0] + 9.0, 9.0
            for a, b, mode in rhythm:
                if a <= t < b:
                    return mode, t - a, b - t
            return rhythm[-1][2], t - rhythm[-1][0], 9.0

        def cpr_depth(t):
            mode, since, _ = mode_at(t)
            if mode not in ("cpr", "cpr_after"):
                return 0.0
            ph = (since * hz_cpr) % 1.0
            return math.sin(math.pi * min(1.0, ph / 0.5)) if ph < 0.5 else 0.0
        self.cpr_depth = cpr_depth

        def run(t, k):
            mode, since, left = mode_at(t)
            sx = sy = sz = 1.0
            vf, flick, wave, front = 0.0, 0.0, 0.0, -1.0
            depth = 0.0
            if mode == "beat" or mode.startswith("beat:"):  # "beat:2.2": a beat at its own rate (fmt-types-66)
                ph = (since * (float(mode[5:]) if ":" in mode else hz_beat)) % 1.0
                sq = math.exp(-((ph - 0.32) / 0.12) ** 2)  # the ventricles squeeze about a third into each beat
                sx, sy, sz = 1 - 0.06 * sq, 1 - 0.06 * sq, 1 - 0.035 * sq
                front, wave = ph * 1.6 - 0.15, h.get("wave_glow", 3.5)
            elif mode == "vf":
                ramp = min(1.0, since / 0.35)
                vf, flick = h.get("vf_by", 0.0016) * ramp, h.get("vf_glow", 7.0) * ramp
                sx = 1 + 0.012 * math.sin(t * 47.0) * ramp
                sy = 1 + 0.012 * math.sin(t * 53.0 + 1) * ramp
            elif mode in ("cpr", "cpr_after"):  # cpr_after: the pushes that follow a shock, VF gone (Dec 5)
                sq = cpr_depth(t)  # push half the cycle, full recoil
                sy, sx, sz = 1 - 0.22 * sq, 1 + 0.06 * sq, 1 + 0.03 * sq
                depth = sq
                if mode == "cpr":
                    vf, flick = h.get("vf_by", 0.0016) * 0.7, h.get("cpr_glow", 4.0)
            e.scale = (sx, sy, sz)
            if k is not None:
                for i, x in enumerate(e.scale):
                    kf(e, "scale", i, k, x)
            fr = int(t * 30 * 0.5)  # the quiver pattern jumps every other frame
            if shake:  # the whole heart trembles while it fibrillates
                put(e, "location", piv + (jumps[(fr * 3 + 1) % len(jumps)] / 0.05 * shake if mode == "vf" else Vector()), k)
            put(jit, "location", piv + jumps[fr % len(jumps)] * (1 if vf else 0), k)
            for ob in mods:
                md = ob.modifiers["vf"]
                md.strength = vf
                if k is not None:
                    kf(ob, 'modifiers["vf"].strength', 0, k, vf)
            for n in glow_parts:
                self.key_node(n, "F", front, k)
                self.key_node(n, "W", wave, k)
                self.key_node(n, "E", flick if n in flick_parts else 0.0, k)
                nd = self.node(n, "O")
                if nd is not None:
                    nd.inputs["Location"].default_value = jumps[(fr * 7) % len(jumps)] * 3
                    if k is not None:
                        for i in range(3):
                            kf(self.sh.mats[n].node_tree, f'nodes["{nd.name}"].inputs[1].default_value', i, k,
                               nd.inputs["Location"].default_value[i])
            if push:
                put(pe, "location", Vector(push["by"]) * depth, k)
        self.keyed.append(run)

    # --- CPR and the AED (Dec 5: Yashas couldn't tell what the old white boxes and the white-out flash were)
    def facing(self, tilt=(0, 0, 0)):
        """A rotation (body coordinates) that turns a local frame (x right, z up, -y towards us) to face the camera,
        then by `tilt` degrees, so flat things (pads, the AED's face) read on a phone."""
        back = Euler([math.radians(x) for x in self.sh.s.get("orient", [0, 0, 0])]).to_matrix().inverted()
        return back @ Euler([math.radians(x) for x in tilt]).to_matrix()

    def place(self, ob, p, rot, parent=None):
        ob.parent = parent or self.sh.root
        ob.location = p
        ob.rotation_euler = rot.to_euler()
        self.extra.append(ob)
        return ob

    def build_hands(self, hs):
        """Two hands, one on top of the other, the heel of the lower one on the lower half of the breastbone; they
        ride the push (so they go in with every compression) and come and go with "on": [[t, 0-1]] (0: lifted)."""
        at = self.sh.point(hs["at"])[0]
        k_ = hs.get("size", 0.6)
        skin = organ_mat(f"{self.tag}:hands", "skin")
        rot = Euler([math.radians(x) for x in hs.get("rot", [0, 0, 0])]).to_matrix()  # local x: the fingers, y: into the chest
        e = bpy.data.objects.new(f"{self.tag}:hands", None)
        scene.collection.objects.link(e)
        e.parent = getattr(self, "push_e", None) or self.sh.root
        e.location = at
        e.rotation_euler = rot.to_euler()
        bm = bmesh.new()

        def blob(c, r, seg=24):
            g = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=1.0)
            for v in g["verts"]:
                v.co = Vector((c[0] + v.co.x * r[0], c[1] + v.co.y * r[1], c[2] + v.co.z * r[2]))

        def finger(a, b, r):  # a capsule from a to b, made of overlapping spheres
            a, b = Vector(a), Vector(b)
            n = 6
            for i in range(n + 1):
                q = a.lerp(b, i / n)
                blob(q, (r, r, r), 16)
        for layer, dy, turn in ((0, 0.0, 0.0), (1, -0.024, 8.0)):  # the lower hand, then the upper one on its back
            tw = Matrix.Rotation(math.radians(turn), 3, "Y")
            def L(x, y, z):
                return tw @ Vector((x, y, z)) * k_ + Vector((0, dy * k_, 0))
            blob(L(0.045, -0.012, 0.0), (0.05 * k_, 0.014 * k_, 0.043 * k_), 28)  # the palm, its heel at the origin
            for j, z in enumerate((-0.027, -0.009, 0.009, 0.027)):
                ln = (0.07, 0.078, 0.074, 0.06)[j]
                bend = 0.012 if layer == 0 else 0.03  # the upper hand's fingers curl down between the lower ones
                finger(L(0.088, -0.014, z), L(0.088 + ln, -0.014 + bend, z * 1.15), 0.0085 * k_)
            finger(L(0.03, -0.014, 0.045), L(0.075, -0.02, 0.07), 0.0095 * k_)  # the thumb
        me = bpy.data.meshes.new(f"{self.tag}:hands")
        bm.to_mesh(me)
        bm.free()
        for p_ in me.polygons:
            p_.use_smooth = True
        me.materials.append(skin)
        ob = link_obj(f"{self.tag}:hands-mesh", me)
        ob.parent = e
        self.extra.append(ob)
        self.sh.parts["Hands"], self.sh.mats["Hands"] = ob, skin
        ons = self.keys(hs["on"])
        lift = Vector(hs.get("lift", [0, -0.05, 0.02]))

        def run(t, k):
            f = curve(ons, t, 0.0)
            put(e, "location", at + lift * (1 - f), k)
            sc = min(1.0, f / 0.35)
            put(ob, "scale", (max(sc, 1e-5),) * 3, k)
        self.keyed.append(run)

    def build_shock(self, sp):
        """The AED: a small green unit, a wire to each pad, the pads (white foam, a blue gel rim, a heart-and-bolt
        a bolt on a red disc) going on upper right and lower left of the chest, and the shock: a bright pulse running from one pad to
        the other across the heart. No flash over the heart or the screen; only the pads glow for a moment."""
        on, at, dur = self.T(sp["on"]), self.T(sp["t"]), sp.get("dur", 0.45)
        W, H = sp.get("pad", [0.034, 0.046])

        def outline(a, b, n=5.0, seg=48):
            pts = []
            for i in range(seg):
                th = 2 * math.pi * i / seg
                c, s_ = math.cos(th), math.sin(th)
                pts.append((a * math.copysign(abs(c) ** (2 / n), c), b * math.copysign(abs(s_) ** (2 / n), s_)))
            return pts

        def slab(name, pts, y0, y1, mat, parent):
            bm = bmesh.new()
            f = bm.faces.new([bm.verts.new((x, y0, z)) for x, z in pts])
            r = bmesh.ops.extrude_face_region(bm, geom=[f])
            for v in (g for g in r["geom"] if isinstance(g, bmesh.types.BMVert)):
                v.co.y = y1
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            me = bpy.data.meshes.new(name)
            bm.to_mesh(me)
            bm.free()
            me.materials.append(mat)
            ob = link_obj(name, me)
            ob.parent = parent
            self.extra.append(ob)
            return ob

        def bolt_pts(size, cx=0.0, cz=0.0):
            b = [(0.12, 0.5), (-0.22, -0.04), (-0.02, -0.04), (-0.12, -0.5), (0.24, 0.08), (0.03, 0.08)]
            return [(cx + x * size, cz + z * size) for x, z in b]
        white = organ_mat(f"{self.tag}:white", "white")
        red = organ_mat(f"{self.tag}:icon", "icon")
        # the unit
        bx = sp["box"]
        bsize = bx.get("size", [0.05, 0.016, 0.038])
        box_e = self.place(bpy.data.objects.new(f"{self.tag}:aed", None), self.sh.point(bx["at"])[0], self.facing(bx.get("tilt", [0, 0, 0])))
        scene.collection.objects.link(box_e)
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector((v.co.x * bsize[0], v.co.y * bsize[1], v.co.z * bsize[2]))
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=0.004, segments=4, affect="EDGES")
        me = bpy.data.meshes.new(f"{self.tag}:aed-body")
        bm.to_mesh(me)
        bm.free()
        for p_ in me.polygons:
            p_.use_smooth = True
        me.materials.append(organ_mat(f"{self.tag}:aed", "aed"))
        body = link_obj(f"{self.tag}:aed-body", me)
        body.parent = box_e
        self.extra.append(body)
        fy = -bsize[1] / 2
        slab(f"{self.tag}:aed-screen", outline(bsize[0] * 0.22, bsize[2] * 0.17), fy - 0.0003, fy + 0.001,
             organ_mat(f"{self.tag}:screen", "screen"), box_e).location = (-bsize[0] * 0.22, 0, bsize[2] * 0.2)
        slab(f"{self.tag}:aed-disc", outline(bsize[2] * 0.19, bsize[2] * 0.19, 2.0), fy - 0.0004, fy + 0.001, red, box_e).location = (bsize[0] * 0.27, 0, bsize[2] * 0.2)
        slab(f"{self.tag}:aed-bolt", bolt_pts(bsize[2] * 0.3), fy - 0.0008, fy, white, box_e).location = (bsize[0] * 0.27, 0, bsize[2] * 0.2)
        cu = bpy.data.curves.new(f"{self.tag}:aed-word", "FONT")
        cu.body, cu.size, cu.align_x, cu.align_y = "AED", 1.0, "CENTER", "CENTER"
        cu.font = bpy.data.fonts.load(str(ROOT / "assets" / "fonts" / "Inter-Bold.otf"), check_existing=True)
        cu.extrude = 0.05
        tmp = bpy.data.objects.new(f"{self.tag}:aed-word-tmp", cu)
        scene.collection.objects.link(tmp)
        wme = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
        bpy.data.objects.remove(tmp)
        xs = [v.co.x for v in wme.vertices]
        kk = bsize[0] * 0.62 / max(1e-6, max(xs) - min(xs))
        for v in wme.vertices:
            v.co = Vector((v.co.x * kk, fy - 0.0004 - v.co.z * kk, v.co.y * kk - bsize[2] * 0.24))
        wme.materials.append(white)
        word = link_obj(f"{self.tag}:aed-word", wme)
        word.parent = box_e
        self.extra.append(word)
        self.sh.parts["AED"] = body
        box_e.matrix_parent_inverse = Matrix()
        bpy.context.view_layer.update()
        port = box_e.matrix_basis @ Vector((0, 0, bsize[2] / 2))  # where the wires leave the unit (top), body coords
        # the pads and their wires
        pads, wires, pad_on = [], [], []
        for i, pd in enumerate(sp["pads"]):
            c = self.sh.point(pd["at"])[0]
            rot = self.facing(pd.get("tilt", [0, 0, 0]))
            e = self.place(bpy.data.objects.new(f"{self.tag}:pad{i}", None), c, rot)
            scene.collection.objects.link(e)
            pm = organ_mat(f"{self.tag}:pad{i}", "pad", glow=(0.6, 0.85, 1.0))
            gel = organ_mat(f"{self.tag}:gel{i}", "gel", alpha=0.8)
            slab(f"{self.tag}:pad{i}-gel", outline(W / 2 + 0.0026, H / 2 + 0.0026), 0.0003, 0.0011, gel, e)
            foam = slab(f"{self.tag}:pad{i}-foam", outline(W / 2, H / 2), -0.0016, 0.0004, pm, e)
            slab(f"{self.tag}:pad{i}-disc", outline(W * 0.3, W * 0.3, 2.0), -0.002, -0.0015, red, e)
            slab(f"{self.tag}:pad{i}-bolt", bolt_pts(W * 0.42), -0.0024, -0.0019, white, e)
            self.sh.parts[f"Pad {i}"], self.sh.mats[f"Pad {i}"] = foam, pm
            bpy.context.view_layer.update()
            tail = e.matrix_basis @ Vector((0, 0.0, -H / 2))  # the wire leaves the pad's lower edge
            mid = Vector(pd.get("sag", [0, 0, 0]))
            pts = [port, port.lerp(tail, 0.5) + mid, tail]
            dense = resample(pts, 0.0015)
            wme = tube_mesh(f"{self.tag}:wire{i}", [q - port for q in dense], 0.0011, 0.0011, seg=8)
            wme.materials.append(organ_mat(f"{self.tag}:cable{i}", "cable"))
            w = link_obj(f"{self.tag}:wire{i}", wme)
            w.parent = self.sh.root
            w.location = port
            self.extra.append(w)
            pads.append(e)
            wires.append(w)
            pad_on.append(self.T(pd.get("on", sp["on"])))
        # the shock: a bright pulse with a short trail, from pad 0 across the front of the heart to pad 1
        path = [self.sh.point(q)[0] for q in sp["path"]]
        P = Path_(resample(path, 0.0008))
        rng = random.Random(4)
        glow = glow_mat(f"{self.tag}:shock", tuple(sp.get("rgb", (0.45, 0.9, 1.0))), sp.get("strength", 30.0))
        bead_me = bpy.data.meshes.new(f"{self.tag}:bead")
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        bm.to_mesh(bead_me)
        bm.free()
        bead_me.materials.append(glow)
        nb = sp.get("beads", 70)
        beads = []
        for j in range(nb):
            s_ = P.length * j / (nb - 1)
            q, tan = P.at(s_)
            jit = tan.orthogonal().normalized() * rng.uniform(-1, 1) * 0.0012 * math.sin(math.pi * j / (nb - 1))
            ob = link_obj(f"{self.tag}:bead{j}", bead_me)
            ob.parent = self.sh.root
            ob.location = q + jit
            self.extra.append(ob)
            beads.append((ob, s_))
        head = link_obj(f"{self.tag}:spark", bead_me)
        head.parent = self.sh.root
        self.extra.append(head)
        self.sh.parts["Spark"] = head
        trail = sp.get("trail", 0.05)

        def run(t, k):
            put(box_e, "scale", (min(1.0, max(1e-5, (t - on) / 0.2)),) * 3, k)
            for e, w, t_on in zip(pads, wires, pad_on):
                g = (t - t_on) / 0.22  # the pad pressed on: a quick settle, the wire running out to it from the unit
                sc = 0.0 if g < 0 else min(1.0, g) * (1 + 0.08 * math.sin(math.pi * min(1.0, g)))
                put(e, "scale", (max(sc, 1e-5),) * 3, k)
                put(w, "scale", (max(min(1.0, (t - t_on + 0.25) / 0.25), 1e-5),) * 3, k)
            u = (t - at) / dur
            hs = P.length * ease(min(max(u, 0.0), 1.0))
            fade = 1.0 if u <= 1 else max(0.0, 1 - (t - at - dur) / 0.15)
            put(head, "location", P.at(hs)[0], k)
            put(head, "scale", ((sp.get("head", 0.0045) * fade if u >= 0 else 1e-5) or 1e-5,) * 3, k)
            for ob, s_ in beads:
                d = hs - s_
                v = (1 - d / trail) * fade if u >= 0 and 0 <= d < trail else 0.0
                if u > 1 and fade > 0 and d >= 0:  # the path stays lit for a moment as it fades
                    v = max(v, 0.5 * fade)
                put(ob, "scale", (max(sp.get("bead", 0.002) * v, 1e-5),) * 3, k)
            for i in range(len(pads)):  # only the pads glow, briefly, as the pulse leaves and arrives
                when = at if i == 0 else at + dur
                self.key_node(f"Pad {i}", "G", 2.5 * max(0.0, 1 - abs(t - when) / 0.18), k)
        self.keyed.append(run)

    # --- the labels the story needs (Dec 5: "every visual element that appears gets a label")
    def notes_at(self, te):
        """The notes showing te seconds after the event: [{"text", "pins": [(obj, local point)], "place", "age",
        "left", "color"}]; types_scene projects the pins, anatomy/types.py draws them."""
        out = []
        for n in self.o.get("notes", []):
            t0, t1 = self.T(n["when"][0]), self.T(n["when"][1])
            if t0 <= te < t1:
                pins = []
                for p in n["pins"]:
                    if "obj" in p:
                        pins.append((self.sh.parts[p["obj"]], Vector(p.get("local", [0, 0, 0]))))
                    else:
                        pins.append(self.sh.anchor(p))
                out.append({"text": n["text"], "pins": pins, "place": n["place"], "age": te - t0, "left": t1 - te,
                            "color": n.get("color", [255, 255, 255])})
                for key in ("style", "offset", "column", "tick"):  # a count tag or a big count (fmt-types-178)
                    if key in n:
                        out[-1][key] = n[key]
        return out

    def build_section(self, sc):
        """A slice of the airway turned to face the camera: a C of cartilage, the pink lining inside it and, in the
        middle, the opening air goes through (a pale blue disc) that shrinks as the lining swells."""
        c = Vector(sc["at"])
        rot = Euler([math.radians(a) for a in self.sh.s.get("orient", [0, 0, 0])]).to_matrix()
        towards = rot.inverted() @ Vector((0, -1, 0))  # the camera's side, in body coordinates
        up = rot.inverted() @ Vector((0, 0, 1))
        side = up.cross(towards).normalized()
        R = sc.get("r", 0.012)
        e = self.holder("section", c)
        e.rotation_euler = Matrix((side, up, towards)).transposed().to_euler()
        def ring(name, r0, r1, a0, a1, depth, kind, seg=64):
            bm = bmesh.new()
            rows = []
            for i in range(seg + 1):
                a = math.radians(a0 + (a1 - a0) * i / seg)
                rows.append([bm.verts.new(Vector((r * math.cos(a), r * math.sin(a), z))) for r, z in
                             ((r0, -depth), (r1, -depth), (r1, depth), (r0, depth))])
            for p, q in zip(rows, rows[1:]):
                for j in range(4):
                    bm.faces.new((p[j], p[(j + 1) % 4], q[(j + 1) % 4], q[j]))
            if a1 - a0 < 360:
                bm.faces.new(rows[0][::-1])
                bm.faces.new(rows[-1])
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            me = bpy.data.meshes.new(name)
            bm.to_mesh(me)
            bm.free()
            for p in me.polygons:
                p.use_smooth = True
            m = organ_mat(name, kind, glow=(1.0, 0.25, 0.15) if kind == "mucosa" else None)
            me.materials.append(m)
            ob = link_obj(name, me)
            ob.parent = e
            self.extra.append(ob)
            return ob, m
        # the C opens at the back (the trachealis muscle closes it); "up" on screen is the front of the neck here
        cart, _ = ring(f"{self.tag}:sec-cart", R * 0.78, R, -60, 240, R * 0.22, "cartilage")
        back, _ = ring(f"{self.tag}:sec-back", R * 0.80, R * 0.9, 240, 300, R * 0.2, "esophagus")
        lining, lm = ring(f"{self.tag}:sec-lining", R * 0.58, R * 0.8, 0, 360, R * 0.2, "mucosa")
        self.sh.parts["Section"], self.sh.mats["Section"] = lining, lm
        # the lining's inner edge moves in as it swells (a shape key), the opening disc shrinks with it
        lining.shape_key_add(name="Basis", from_mix=False)
        sk = lining.shape_key_add(name="swell", from_mix=False)
        for i, v in enumerate(lining.data.vertices):
            r = math.hypot(v.co.x, v.co.y)
            if r < R * 0.62:
                k_ = (R * 0.16) / r
                sk.data[i].co = Vector((v.co.x * k_, v.co.y * k_, v.co.z * 1.05))
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, segments=48, radius=R * 0.58)
        me = bpy.data.meshes.new(f"{self.tag}:sec-air")
        bm.to_mesh(me)
        bm.free()
        am = glow_mat(f"{self.tag}:sec-air", (0.45, 0.78, 1.0), 2.2)
        me.materials.append(am)
        air = link_obj(f"{self.tag}:sec-air", me)
        air.parent = e
        self.extra.append(air)
        opens = self.keys(sc["open"])
        glows = self.keys(sc.get("glow", [[0, 0.0]]))
        key = lining.data.shape_keys

        def run(t, k):
            f = curve(opens, t, 1.0)  # 1 open, 0 shut
            sk.value = 1 - f
            if k is not None:
                kf(key, 'key_blocks["swell"].value', 0, k, 1 - f)
            r = max(1e-4, (0.16 + 0.42 * f) / 0.58)
            put(air, "scale", (r, r, 1.0), k)
            self.key_node("Section", "G", curve(glows, t), k)
        self.keyed.append(run)

    def pose(self, t, k):
        for run in self.keyed:
            run(t, k)


def _oinit(self, name, s, tag):
    o = s.get("organ")
    if not o:
        return _organ_init(self, name, s, tag)
    later = {key: s[key] for key in ("pin",) if "obj" in s.get(key, {})}
    _organ_init(self, name, {**s, **{key: {"xyz": [0, 0, 0]} for key in later}}, tag)
    self.organ = Organ(self, o, tag, name)
    if s.get("flash_window"):
        self.s["flash_window"] = [self.organ.T(x) for x in s["flash_window"]]
    if "chart_t" in s and name in SHOWS:
        SHOWS[name]["chart_t"] = self.organ.T(s["chart_t"])
    if "pin" in later:
        self.pin_obj, self.pin_co = self.parts[later["pin"]["obj"]], Vector(later["pin"].get("local", [0, 0, 0]))


def _ovisible(self, t_event):
    out = _organ_visible(self, t_event)
    org = getattr(self, "organ", None)
    return out + [o for o in org.extra if o not in out] if org else out


def _opose(self, t_event, k=None):
    _organ_pose(self, t_event, k)
    org = getattr(self, "organ", None)
    if org:
        org.pose(t_event, k)


def _oall(self):
    org = getattr(self, "organ", None)
    return self.objs + ([o for o in org.extra if o not in self.objs] if org else [])


Show.__init__, Show.visible, Show.pose, Show.all_objects = _oinit, _ovisible, _opose, _oall
# --- end organs

# --- loads (fmt-types-55 on): forces and what they do, for the sports rankings. All opt-in:
#   "arrows": [{"name", "to": P, "dir": [x, y, z], "len", "r", "at": [t, ...]}]   a glowing blue force arrow that
#                                   shoots in along dir (body axes) and strikes P at each time, then pulls away; it
#                                   rides P's group. Times are seconds after the event
#   "fill": {"parts", "levels": [[t, z], ...], "flash": [t, ...], "soft"}   bone building up where it's loaded: the
#                                   parts fill with gold from below up to height z (body metres), a bright line at the
#                                   front, and the gold flares at each impact in "flash"
# anatomy/types.py leaves this block out of the 3D cache key when no show uses it.
FORCE = (0.0, 0.22, 1.0)
GOLD = (1.0, 0.56, 0.03)


def arrow_mesh(name, length, r, seg=20):
    """An arrow along +z with its tip at the origin: a shaft and a cone head."""
    bm = bmesh.new()
    head, shaft = length * 0.32, length * 0.68
    rings = [(-length, r), (-head, r), (-head, r * 2.4), (0.0, 0.0)]
    vs = []
    for z, rad in rings:
        ring = [bm.verts.new((rad * math.cos(2 * math.pi * j / seg), rad * math.sin(2 * math.pi * j / seg), z))
                for j in range(seg)] if rad else [bm.verts.new((0, 0, z))]
        vs.append(ring)
    bm.faces.new(vs[0][::-1])
    for a, b in zip(vs[:2], vs[1:3]):
        for j in range(seg):
            bm.faces.new((a[j], a[(j + 1) % seg], b[(j + 1) % seg], b[j]))
    for j in range(seg):
        bm.faces.new((vs[2][j], vs[2][(j + 1) % seg], vs[3][0]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    o.visible_shadow = False
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def force_mat(tag):
    m = material(tag, FORCE, 0.3)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (*FORCE, 1)
    b.inputs["Emission Strength"].default_value = 0.9
    return m


def fill_mat(tag, sss_rgb):
    """Bone that fills with gold from below a keyed level (the Value node "level"), with a bright line at the front and
    a flare (the Value node "flare") over the filled part."""
    rgb, rough, sss = KINDS["bone"]
    m = material(tag, rgb, rough, sss)
    bumped(m, 260, 0.06)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    xyz = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Object"], xyz.inputs[0])
    level = nt.nodes.new("ShaderNodeValue")
    level.name = "level"
    soft = nt.nodes.new("ShaderNodeValue")
    soft.name = "soft"
    flare = nt.nodes.new("ShaderNodeValue")
    flare.name = "flare"

    def op(kind, a, b_=None, clamp=False):
        n = nt.nodes.new("ShaderNodeMath")
        n.operation = kind
        n.use_clamp = clamp
        for i, x in enumerate((a, b_)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                n.inputs[i].default_value = x
            else:
                nt.links.new(x, n.inputs[i])
        return n.outputs[0]

    below = op("SUBTRACT", level.outputs[0], xyz.outputs["Z"])          # > 0 under the level
    f = op("ADD", op("DIVIDE", below, soft.outputs[0]), 0.5, clamp=True)  # 0 above, 1 below, soft in between
    front = op("SUBTRACT", 1.0, op("DIVIDE", op("ABSOLUTE", below), op("MULTIPLY", soft.outputs[0], 0.6)), clamp=True)
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs["A"].default_value = (*rgb, 1)
    mix.inputs["B"].default_value = (*sss_rgb, 1)
    nt.links.new(f, mix.inputs["Factor"])
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    b.inputs["Emission Color"].default_value = (*sss_rgb, 1)
    glow = op("ADD", op("MULTIPLY", f, op("ADD", 0.45, op("MULTIPLY", flare.outputs[0], 1.2))), op("MULTIPLY", front, 1.4))
    nt.links.new(glow, b.inputs["Emission Strength"])
    return m


_load_init, _load_visible, _load_pose, _load_all = Show.__init__, Show.visible, Show.pose, Show.all_objects


def _linit(self, name, s, tag):
    _load_init(self, name, s, tag)
    self.arrows, self.fill = [], None
    for i, a in enumerate(s.get("arrows", [])):
        p, g = self.point(a["to"])
        d = Vector(a["dir"]).normalized()
        o = arrow_mesh(f"{tag}:arrow{i}", a.get("len", 0.12), a.get("r", 0.008))
        o.data.materials.append(force_mat(f"{tag}:arrow{i}"))
        o.parent = self.groups[g]
        o.matrix_parent_inverse = self.inverse(g)
        o.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        self.arrows.append({"obj": o, "p": p, "d": d, "len": a.get("len", 0.12), "at": sorted(a["at"])})
        self.objs.append(o)
    fl = s.get("fill")
    if fl:
        self.fill = fl
        for n in fl["parts"]:
            m = fill_mat(f"{tag}:{n}:fill", GOLD)
            m.node_tree.nodes["soft"].outputs[0].default_value = fl.get("soft", 0.03)
            self.parts[n].data.materials.clear()
            self.parts[n].data.materials.append(m)
            self.mats[n] = m


def _arrow_at(a, t):
    """(on screen, how far back from the point it is) for arrow a at time t: it flies in over 0.22 s, holds 0.12 s at
    the strike, then pulls back and goes."""
    for ti in a["at"]:
        if ti - 0.22 <= t < ti:
            return True, a["len"] * 1.3 * (1 - smooth((t - (ti - 0.22)) / 0.22))
        if ti <= t < ti + 0.34:
            return True, a["len"] * 0.25 * smooth((t - ti - 0.12) / 0.22) if t > ti + 0.12 else 0.0
    return False, 0.0


def _lvisible(self, t_event):
    out = _load_visible(self, t_event)
    return out + [a["obj"] for a in getattr(self, "arrows", []) if _arrow_at(a, t_event)[0]]


def _lpose(self, t_event, k=None):
    _load_pose(self, t_event, k)
    for a in getattr(self, "arrows", []):
        _, back = _arrow_at(a, t_event)
        a["obj"].location = a["p"] - a["d"] * back
        if k is not None:
            a["obj"].keyframe_insert("location", frame=k)
    fl = getattr(self, "fill", None)
    if fl:
        lv = fl["levels"]
        if t_event <= lv[0][0]:
            z = lv[0][1]
        elif t_event >= lv[-1][0]:
            z = lv[-1][1]
        else:
            i = next(i for i in range(len(lv) - 1) if lv[i][0] <= t_event < lv[i + 1][0])
            z = lv[i][1] + (lv[i + 1][1] - lv[i][1]) * ease((t_event - lv[i][0]) / (lv[i + 1][0] - lv[i][0]))
        fx = max([math.exp(-(t_event - ti) / 0.18) for ti in fl.get("flash", []) if t_event >= ti] or [0.0])
        for n in fl["parts"]:
            nodes = self.mats[n].node_tree.nodes
            nodes["level"].outputs[0].default_value = z
            nodes["flare"].outputs[0].default_value = fx
            if k is not None:
                nodes["level"].outputs[0].keyframe_insert("default_value", frame=k)
                nodes["flare"].outputs[0].keyframe_insert("default_value", frame=k)


Show.__init__, Show.visible, Show.pose = _linit, _lvisible, _lpose
# --- end loads

# --- vessels (fmt-types-65 on): blood vessels the atlas lacks, for the "Never Mix Them Up Again" study videos. All
# opt-in keys of an "organ" block:
#   "vessels": [{"name", "pts": [[x, y, z], ...], "r": [r0, r1], "kind", "alpha", "grow": [[t, f]]}]   a vessel drawn
#                                   along body points (the pulmonary veins, the radial artery), wet tissue like the
#                                   atlas vessels; "grow" draws it in from its first point (f: how much shows)
#   "rings": [{"name", "at": [x, y, z], "r", "wall", "kind", "squash", "grow": [[t, f]]}]   a vessel cut across and
#                                   turned to face the camera: a wall of thickness wall * r around a dark blood-filled
#                                   lumen, squashed to an oval by "squash" (a vein's thin wall sags); "lumen_r" (a fraction of r), "lumen_kind"
#                                   and "lumen": [[t, scale]] make it an iris with a pupil that widens and narrows
#   "valves": [{"name", "at": [x, y, z], "axis": [x, y, z], "r", "open": [[t, f]]}]   a one-way valve inside a vein:
#                                   two pale cusps hinged on the wall, lying along it when open (f 1) and meeting in
#                                   the middle, pointing along "axis" (toward the heart), when shut (f 0)
# Each one is a part of the show (sh.parts[name]), so a note can pin it ({"obj": name}). anatomy/types.py leaves this
# block out of the 3D cache key when no show uses it.
_vessel_organ_init = Organ.__init__


def _ring_mesh(name, r0, r1, depth, squash=1.0, seg=72):
    """A flat ring in the local x-y plane (z toward the camera), from radius r0 to r1, squashed in y."""
    bm = bmesh.new()
    rows = []
    for i in range(seg):
        a = 2 * math.pi * i / seg
        c, s_ = math.cos(a), math.sin(a) * squash
        rows.append([bm.verts.new(Vector((r * c, r * s_, z))) for r, z in ((r0, -depth), (r1, -depth), (r1, depth),
                                                                           (r0, depth))])
    for p, q in zip(rows, rows[1:] + rows[:1]):
        for j in range(4):
            bm.faces.new((p[j], p[(j + 1) % 4], q[(j + 1) % 4], q[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def _disc_mesh(name, r, depth, squash=1.0, seg=72):
    bm = bmesh.new()
    top = [bm.verts.new(Vector((r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg) * squash,
                                depth))) for i in range(seg)]
    bot = [bm.verts.new(Vector((v.co.x, v.co.y, -depth))) for v in top]
    bm.faces.new(top)
    bm.faces.new(bot[::-1])
    for i in range(seg):
        j = (i + 1) % seg
        bm.faces.new((bot[i], bot[j], top[j], top[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def _cusp_mesh(name, r, length, seg=16, rows=8):
    """One valve cusp: a curved sheet hinged along the local x axis at the origin, reaching `length` along +z, cupped
    like the wall it hangs from (the sheet bows out in -y at its sides)."""
    bm = bmesh.new()
    grid = []
    for i in range(rows + 1):
        z = length * i / rows
        w = r * 0.95 * math.sin(math.pi * (0.5 + 0.5 * i / rows)) ** 0.35  # narrower toward the free edge
        row = []
        for j in range(seg + 1):
            u = -1 + 2 * j / seg
            x = u * w
            y = -0.35 * r * (u * u)  # follows the wall's curve
            row.append(bm.verts.new(Vector((x, y, z))))
        grid.append(row)
    for a, b in zip(grid, grid[1:]):
        for j in range(seg):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=r * 0.06)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def _vessel_organ_init_ext(self, sh, o, tag, name):
    _vessel_organ_init(self, sh, o, tag, name)
    rot = Euler([math.radians(a) for a in sh.s.get("orient", [0, 0, 0])]).to_matrix()
    towards = rot.inverted() @ Vector((0, -1, 0))  # the camera's side, in body coordinates
    up = rot.inverted() @ Vector((0, 0, 1))
    side = up.cross(towards).normalized()
    facing = Matrix((side, up, towards)).transposed().to_euler()

    def own(nm, ob, m):
        sh.parts[nm], sh.mats[nm], sh.group_of[nm] = ob, m, 0
        self.extra.append(ob)

    def grower(e, ks, axis=None):
        def run(t, k):
            f = max(1e-4, curve(ks, t, 1.0))
            put(e, "scale", (f, f, f) if axis is None else tuple(f if i == axis else 1.0 for i in range(3)), k)
        return run

    for v in o.get("vessels", []):
        pts = resample([Vector(p) for p in v["pts"]], 0.0008)
        r = v.get("r", [0.002, 0.002])
        me = tube_mesh(f"{tag}:{v['name']}", [p - pts[0] for p in pts], r[0], r[1], seg=20)
        m = organ_mat(f"{tag}:{v['name']}", v.get("kind", "artery"), v.get("alpha", 1.0), glow=self.glow_colour(v["name"]))
        me.materials.append(m)
        e = self.holder(f"vessel {v['name']}", pts[0])
        ob = link_obj(f"{tag}:{v['name']}", me)
        ob.parent = e
        own(v["name"], ob, m)
        if v.get("grow"):  # drawn in from the first point: scaled along the whole tube, so it reads as growing
            self.keyed.append(grower(e, self.keys(v["grow"])))
    for rg in o.get("rings", []):
        R, wall, sq = rg.get("r", 0.01), rg.get("wall", 0.3), rg.get("squash", 1.0)
        e = self.holder(f"ring {rg['name']}", Vector(rg["at"]))
        e.rotation_euler = facing
        me = _ring_mesh(f"{tag}:{rg['name']}", R * (1 - wall), R, R * 0.25, sq)
        m = organ_mat(f"{tag}:{rg['name']}", rg.get("kind", "artery"))
        me.materials.append(m)
        ob = link_obj(f"{tag}:{rg['name']}", me)
        ob.parent = e
        own(rg["name"], ob, m)
        lr = rg.get("lumen_r", (1 - wall) * 1.01)  # a pupil sits on the iris's face: a disc of its own size
        lme = _disc_mesh(f"{tag}:{rg['name']} lumen", R * lr, R * (0.3 if "lumen_r" in rg else 0.18), sq)
        lm = organ_mat(f"{tag}:{rg['name']} lumen", rg.get("lumen_kind", "clot"))
        lme.materials.append(lm)
        lob = link_obj(f"{tag}:{rg['name']} lumen", lme)
        lob.parent = e
        self.extra.append(lob)
        if rg.get("grow"):
            self.keyed.append(grower(e, self.keys(rg["grow"])))
        if rg.get("lumen"):  # the lumen (a pupil) widens and narrows: [[t, scale]]
            self.keyed.append(grower(lob, self.keys(rg["lumen"]), None))
    for va in o.get("valves", []):
        c, ax, R = Vector(va["at"]), Vector(va.get("axis", [0, 0, 1])).normalized(), va.get("r", 0.004)
        across = ax.orthogonal().normalized()
        across = (towards - ax * towards.dot(ax)).normalized() if abs(towards.dot(ax)) < 0.95 else across
        hinge_dir = ax.cross(across).normalized()  # the hinge lines run along this, on the wall either side
        opens = self.keys(va["open"])
        cusps = []
        for i, sgn in enumerate((1, -1)):
            nm = f"{va['name']} {i}"
            e = self.holder(f"cusp {nm}", c - hinge_dir * sgn * R * 0.97)
            # local x: along the hinge (across the screen), local y: from the hinge toward the vein's middle, z: ax
            loc_x = across
            loc_y = hinge_dir * sgn
            base = Matrix((loc_x, loc_y, ax)).transposed()
            if base.determinant() < 0:
                loc_x = -loc_x
                base = Matrix((loc_x, loc_y, ax)).transposed()
            e.rotation_euler = base.to_euler()
            me = _cusp_mesh(f"{tag}:{nm}", R, R * 1.35)
            m = organ_mat(f"{tag}:{nm}", va.get("kind", "cartilage"))
            me.materials.append(m)
            ob = link_obj(f"{tag}:{nm}", me)
            ob.parent = e
            own(nm, ob, m)
            cusps.append((ob, base))
        shut = math.asin(min(0.99, 0.97 / 1.35))  # the free edges meet in the middle

        def run(t, k, cusps=cusps, opens=opens, shut=shut):
            f = curve(opens, t, 1.0)
            ang = math.radians(6) * f + shut * (1 - f)
            for ob, _ in cusps:
                put(ob, "rotation_euler", Euler((-ang, 0, 0)), k)  # tips in toward the middle as it shuts
        self.keyed.append(run)


Organ.__init__ = _vessel_organ_init_ext


# heart valves (fmt-types-85): "flaps" in an organ block draws a valve's cusps around an opening, each a part of the show
# ("<name> flap 0".. so glow and notes can use them):
#   {"name", "at": [x, y, z] (the middle of the opening), "axis": [x, y, z] (the way the blood goes through it), "r",
#    "n" (cusps: 3 for the tricuspid and the semilunar valves, 2 for the mitral), "length" (a multiple of r, default
#    1.35), "kind", "open": [[t, f]] (1: lying back against the wall, 0: shut, free edges meeting in the middle),
#    "phase" (degrees the first cusp is turned round the axis)}
# A papillary muscle and its cords are plain "vessels" (a tube with a kind): kinds "papillary" and "cord".
TISSUE.update({
    "cusp": ((0.90, 0.78, 0.58), 0.35, 0.3, 0.5),
    "papillary": ((0.74, 0.13, 0.10), 0.38, 0.45, 0.3),
    "cord": ((0.93, 0.90, 0.80), 0.4, 0.0, 0.2),
})
_flaps_organ_init = Organ.__init__


def _flaps_init(self, sh, o, tag, name):
    _flaps_organ_init(self, sh, o, tag, name)
    for va in o.get("flaps", []):
        c, ax, R = Vector(va["at"]), Vector(va["axis"]).normalized(), va.get("r", 0.01)
        n, L = va.get("n", 3), R * va.get("length", 1.35)
        e1 = ax.orthogonal().normalized()
        e2 = ax.cross(e1).normalized()
        opens = self.keys(va["open"])
        shut = math.asin(min(0.99, 0.97 * R / L))
        cusps = []
        for i in range(n):
            a = math.radians(va.get("phase", 0)) + 2 * math.pi * i / n
            u = e1 * math.cos(a) + e2 * math.sin(a)  # from the middle out to this cusp's hinge
            nm = f"{va['name']} flap {i}"
            e = self.holder(f"cusp {nm}", c + u * R * 0.97)
            loc_x, loc_y = ax.cross(u).normalized(), -u
            base = Matrix((loc_x, loc_y, ax)).transposed()
            if base.determinant() < 0:
                loc_x = -loc_x
                base = Matrix((loc_x, loc_y, ax)).transposed()
            e.rotation_euler = base.to_euler()
            me = _cusp_mesh(f"{tag}:{nm}", R * (0.9 if n > 2 else 1.0), L)
            m = organ_mat(f"{tag}:{nm}", va.get("kind", "cusp"), glow=self.glow_colour(nm))
            me.materials.append(m)
            ob = link_obj(f"{tag}:{nm}", me)
            ob.parent = e
            sh.parts[nm], sh.mats[nm], sh.group_of[nm] = ob, m, 0
            self.extra.append(ob)
            cusps.append(ob)

        def run(t, k, cusps=cusps, opens=opens, shut=shut):
            f = curve(opens, t, 1.0)
            ang = math.radians(6) * f + shut * (1 - f)
            for ob in cusps:
                put(ob, "rotation_euler", Euler((-ang, 0, 0)), k)
        self.keyed.append(run)


Organ.__init__ = _flaps_init


# bone cells (fmt-types-67): "bone_cells" in an organ block draws a slab of bone seen up close and the cells that
# build and carve it, each a part of the show so notes can pin it:
#   {"at": [x, y, z] (the middle of the slab's top), "size": [w, d, t], "alpha": [[t, a]] (the bone turns see-through
#    so the cells inside show), "pits": [{"x", "r", "depth", "keys": [[t, f]]}] (dents dissolved into the top),
#    "blasts": {"n", "x": [x0, x1], "grow", "glow"} ("Osteoblast 0".. a row of cube-ish cells on the top),
#    "osteoid": {"grow"} ("Osteoid": the fresh layer the blasts lay down under themselves),
#    "clast": {"x", "grow", "glow"} ("Osteoclast": one big flat cell with several nuclei, over the first pit),
#    "cytes": {"n", "glow"} ("Osteocyte 0".. cells inside the bone with thin branches joining them),
#    "fill": {"pit", "grow"} ("New bone": the pit filling back in)}
TISSUE.update({
    "osteoblast": ((0.34, 0.20, 0.62), 0.42, 0.4, 0.35),
    "osteoclast": ((0.80, 0.36, 0.50), 0.42, 0.4, 0.35),
    "osteocyte": ((0.42, 0.22, 0.66), 0.42, 0.3, 0.3),
    "osteoid": ((0.88, 0.72, 0.66), 0.5, 0.3, 0.25),
    "cellnucleus": ((0.10, 0.04, 0.22), 0.4, 0.2, 0.2),
})
PARTICLE["calcium"] = ((0.85, 0.93, 1.0), 5.0)


def _slab_mesh(name, w, d, t, nx=96, ny=48):
    bm = bmesh.new()
    top = [[bm.verts.new(Vector((-w / 2 + w * i / nx, -d / 2 + d * j / ny, 0.0))) for j in range(ny + 1)]
           for i in range(nx + 1)]
    bot = [[bm.verts.new(Vector((v.co.x, v.co.y, -t))) for v in row] for row in top]
    for i in range(nx):
        for j in range(ny):
            bm.faces.new((top[i][j], top[i + 1][j], top[i + 1][j + 1], top[i][j + 1]))
            bm.faces.new((bot[i][j], bot[i][j + 1], bot[i + 1][j + 1], bot[i + 1][j]))
    for i in range(nx):  # the sides, front and back
        for row, nb in ((0, 0), (ny, ny)):
            bm.faces.new((top[i][row], bot[i][row], bot[i + 1][row], top[i + 1][row]))
    for j in range(ny):
        for col in (0, nx):
            bm.faces.new((top[col][j], top[col][j + 1], bot[col][j + 1], bot[col][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    return me


def _bone_cells(self, bc):
    sh, tag = self.sh, self.tag
    c = Vector(bc["at"])
    W, D, T = bc.get("size", [0.12, 0.06, 0.03])
    rng = random.Random(7)

    def own(nm, ob, m):
        sh.parts[nm], sh.mats[nm], sh.group_of[nm] = ob, m, 0
        self.extra.append(ob)

    def holder(nm, p):
        e = self.holder(nm, p)
        return e

    def mat(nm, kind, alpha=1.0, glow=None, window=False):
        return organ_mat(f"{tag}:{nm}", kind, alpha, glow=glow, window=window)

    def scaler(e, ks, axes=(0, 1, 2)):
        def run(t, k):
            f = max(1e-4, curve(ks, t, 1.0))
            put(e, "scale", tuple(f if i in axes else 1.0 for i in range(3)), k)
        return run

    def glower(nm, ks):
        def run(t, k):
            self.key_node(nm, "G", curve(ks, t), k)
        return run

    # the bone slab, its pits as shape keys
    me = _slab_mesh(f"{tag}:Bone", W, D, T)
    bmat = mat("Bone", "bone", 1.0, window=True)
    me.materials.append(bmat)
    e = holder("bone", c)
    slab = link_obj(f"{tag}:Bone", me)
    slab.parent = e
    own("Bone", slab, bmat)
    if bc.get("alpha"):
        ks = self.keys(bc["alpha"])
        self.keyed.append(lambda t, k, ks=ks: self.key_node("Bone", "A", curve(ks, t, 1.0), k))
    pits = bc.get("pits", [])
    if pits:
        slab.shape_key_add(name="Basis", from_mix=False)
        for i, pt_ in enumerate(pits):
            sk = slab.shape_key_add(name=f"pit{i}", from_mix=False)
            for vi, v in enumerate(slab.data.vertices):
                if v.co.z > -1e-6:
                    dx = (v.co.x - pt_["x"]) / pt_["r"]
                    dy = v.co.y / (pt_["r"] * 1.1)
                    q = dx * dx + dy * dy
                    if q < 1.0:
                        sk.data[vi].co = Vector((v.co.x, v.co.y, -pt_["depth"] * (1 - q) ** 1.5))
            ks = self.keys(pt_["keys"])
            key = slab.data.shape_keys

            def run(t, k, sk=sk, ks=ks, key=key, i=i):
                sk.value = curve(ks, t)
                if k is not None:
                    kf(key, f'key_blocks["pit{i}"].value', 0, k, sk.value)
            self.keyed.append(run)
    # osteoblasts in a row on the top, and the osteoid they lay down under themselves
    bl = bc.get("blasts")
    if bl:
        n, (x0, x1) = bl.get("n", 6), bl["x"]
        cw = (x1 - x0) / n
        if "osteoid" in bc:
            oe = holder("osteoid", c + Vector(((x0 + x1) / 2, 0, 0)))
            om = mat("Osteoid", "osteoid")
            ome = blob_mesh(f"{tag}:Osteoid", Vector((0, 0, 0.0018)), [(x1 - x0) / 2, D * 0.42, 0.0018], 0.9)
            ome.data.materials.append(om)
            ome.parent = oe
            own("Osteoid", ome, om)
            self.keyed.append(scaler(oe, self.keys(bc["osteoid"]["grow"]), (2,)))
            lift = 0.0036
        else:
            lift = 0.0
        be = holder("blasts", c + Vector((0, 0, lift)))
        bmat_ = mat("Osteoblast", "osteoblast", glow=(0.75, 0.55, 1.0))
        nmat = mat("Osteoblast nucleus", "cellnucleus")
        for i in range(n):
            x = x0 + cw * (i + 0.5)
            ob = blob_mesh(f"{tag}:Osteoblast {i}", Vector((x, rng.uniform(-0.002, 0.002), cw * 0.48)),
                           [cw * 0.46, D * 0.16, cw * 0.48], 0.7)
            ob.data.materials.append(bmat_)
            ob.parent = be
            nu = blob_mesh(f"{tag}:Osteoblast {i} nucleus", Vector((x, -D * 0.1, cw * 0.62)), [cw * 0.2] * 3)
            nu.data.materials.append(nmat)
            nu.parent = be
            sh.parts[f"Osteoblast {i}"], sh.mats[f"Osteoblast {i}"] = ob, bmat_
            sh.group_of[f"Osteoblast {i}"] = 0
            self.extra += [ob, nu]
        sh.mats["Osteoblast"] = bmat_
        if bl.get("grow"):
            self.keyed.append(scaler(be, self.keys(bl["grow"])))
        if bl.get("glow"):
            self.keyed.append(glower("Osteoblast", self.keys(bl["glow"])))
    # the osteoclast: one big, flat cell over the first pit, several nuclei inside
    cl = bc.get("clast")
    if cl:
        ce = holder("clast", c + Vector((cl["x"], 0, 0)))
        cm = mat("Osteoclast", "osteoclast", 0.55, glow=(1.0, 0.5, 0.65))
        ob = blob_mesh(f"{tag}:Osteoclast", Vector((0, 0, 0.004)), [cl.get("w", 0.026), D * 0.3, 0.009], 0.35)
        ob.data.materials.append(cm)
        ob.parent = ce
        own("Osteoclast", ob, cm)
        nmat = mat("Osteoclast nucleus", "cellnucleus")
        for i in range(5):
            nu = blob_mesh(f"{tag}:Osteoclast nucleus {i}",
                           Vector((-0.016 + 0.008 * i, rng.uniform(-0.004, 0.004) - D * 0.08, 0.007)), [0.003] * 3)
            nu.data.materials.append(nmat)
            nu.parent = ce
            self.extra.append(nu)
        if cl.get("grow"):
            self.keyed.append(scaler(ce, self.keys(cl["grow"])))
        if cl.get("glow"):
            self.keyed.append(glower("Osteoclast", self.keys(cl["glow"])))
    # osteocytes inside the bone, joined by thin branches (and up to the surface)
    cy = bc.get("cytes")
    if cy:
        n = cy.get("n", 4)
        cm = mat("Osteocyte", "osteocyte", glow=(0.75, 0.55, 1.0))
        spots = [Vector((-W * 0.35 + W * 0.7 * (i + 0.5) / n, -D * 0.2 + rng.uniform(-0.004, 0.004),
                         -T * (0.35 + 0.25 * (i % 2)))) for i in range(n)]
        for i, p_ in enumerate(spots):
            ob = blob_mesh(f"{tag}:Osteocyte {i}", c + p_, [0.0055, 0.003, 0.0028])
            ob.data.materials.append(cm)
            ob.parent = sh.root
            sh.parts[f"Osteocyte {i}"], sh.mats[f"Osteocyte {i}"], sh.group_of[f"Osteocyte {i}"] = ob, cm, 0
            self.extra.append(ob)
        sh.mats["Osteocyte"] = cm
        links = [(spots[i], spots[i + 1]) for i in range(n - 1)] + [(p_, Vector((p_.x + 0.004, p_.y, -0.0005)))
                                                                    for p_ in spots]
        for i, (a, b) in enumerate(links):
            mid = (a + b) / 2 + Vector((0, 0, 0.003 * (1 if i % 2 else -1)))
            tme = tube_mesh(f"{tag}:branch {i}", [c + a, c + mid, c + b], 0.0007, 0.0005, seg=8)
            tme.materials.append(cm)
            ob = link_obj(f"{tag}:branch {i}", tme)
            ob.parent = sh.root
            self.extra.append(ob)
        if cy.get("glow"):
            self.keyed.append(glower("Osteocyte", self.keys(cy["glow"])))
    # the first pit filling back in with new bone
    fl = bc.get("fill")
    if fl and pits:
        pt_ = pits[fl.get("pit", 0)]
        fe = holder("fill", c + Vector((pt_["x"], 0, -pt_["depth"])))
        fm = mat("New bone", "osteoid")
        ob = blob_mesh(f"{tag}:New bone", Vector((0, 0, pt_["depth"] * 0.5)), [pt_["r"] * 0.85, pt_["r"] * 0.9,
                                                                                pt_["depth"] * 0.55], 0.5)
        ob.data.materials.append(fm)
        ob.parent = fe
        own("New bone", ob, fm)
        self.keyed.append(scaler(fe, self.keys(fl["grow"])))


_vessel_organ_init_ext0 = Organ.__init__


def _bone_cells_init(self, sh, o, tag, name):
    _vessel_organ_init_ext0(self, sh, o, tag, name)
    if o.get("bone_cells"):
        _bone_cells(self, o["bone_cells"])


Organ.__init__ = _bone_cells_init
# --- end vessels

# --- sacs (Dec 17, fmt-types-105 and 106: one-shot stories). All opt-in; times are seconds after the event
# (anatomy/types.py turns "L2"-style times into seconds before the spec gets here):
#   "sacs": [{"name", "at": P, "axis": [P, P], "size": [rx, ry, rz], "kind", "keys": [[t, f] or [t, fx, fy, fz]],
#             "wobble": [[t0, amp], ...]}]   a see-through membrane drawn as an ellipsoid centred on P (in P's group), its z
#                                   along "axis": a joint's capsule ("capsule": its wall shows at the rim, with fibres),
#                                   the fluid inside it ("fluid") or a gas bubble ("gas": a bright rim, clear middle).
#                                   "keys" scale it over time (0: gone), "wobble" jiggles it from each t0 (a bubble's pop)
#   "flares": [{"parts", "color": [r, g, b] 0-1, "strength", "keys": [[t, f]]}]   the parts turn toward "color" (base
#                                   and glow, the glow at "strength") by f (0-1): a nerve firing, the fingers it reaches
# anatomy/types.py leaves this block out of the 3D cache key when no show uses it.
SAC = {  # base colour, alpha in the middle, alpha at the rim, emission at the rim, roughness (bright and saturated, so
    # a see-through sac reads against the gray studio and the white bone)
    "capsule": ((0.92, 0.36, 0.30), 0.10, 0.92, 0.9, 0.35),
    "fluid": ((1.00, 0.72, 0.12), 0.30, 0.60, 1.4, 0.10),
    "gas": ((0.45, 0.88, 1.00), 0.22, 1.00, 4.0, 0.04),
}


def sac_mesh(name, size, seg=64, rings=32):
    """An ellipsoid of half-sizes `size` about its own origin."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    for f in o.data.polygons:
        f.use_smooth = True
    o.visible_shadow = False
    return o


def _sac_curve(keys, t):
    """[[t, v...], ...] at t, eased between keys, held before the first and after the last."""
    if t <= keys[0][0]:
        return list(keys[0][1:])
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            f = smooth((t - a[0]) / max(1e-6, b[0] - a[0]))
            return [x + (y - x) * f for x, y in zip(a[1:], b[1:])]
    return list(keys[-1][1:])


def sac_mat(tag, kind):
    rgb, a_mid, a_rim, emit, rough = SAC[kind]
    m = bpy.data.materials.new(tag)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = 0.6
    b.inputs["Coat Roughness"].default_value = 0.08
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    lw = nt.nodes.new("ShaderNodeLayerWeight")  # facing: 0 where the surface faces the camera, 1 at its outline
    lw.inputs["Blend"].default_value = 0.35
    rim = nt.nodes.new("ShaderNodeMapRange")
    rim.inputs["To Min"].default_value, rim.inputs["To Max"].default_value = a_mid, a_rim
    nt.links.new(lw.outputs["Facing"], rim.inputs["Value"])
    nt.links.new(rim.outputs["Result"], b.inputs["Alpha"])
    glow = nt.nodes.new("ShaderNodeMath")
    glow.operation = "MULTIPLY"
    glow.inputs[1].default_value = emit
    nt.links.new(lw.outputs["Facing"], glow.inputs[0])
    nt.links.new(glow.outputs[0], b.inputs["Emission Strength"])
    if kind == "capsule":  # fibres running along the joint: noise stretched along the sac's z
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (60.0, 60.0, 6.0)
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 4.0
        nz.inputs["Detail"].default_value = 6.0
        nt.links.new(mp.outputs[0], nz.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = 0.35
        nt.links.new(nz.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    m.surface_render_method = "BLENDED"
    m.use_transparency_overlap = True  # no depth prepass: a sac nested inside another still shows through it
    m.use_backface_culling = True  # each sac draws its near side only
    return m


def flare_hook(m, rgb):
    """Put a "flare" mix in front of the material's emission and base colours (whatever drives them now), both keyed
    by one factor, returning it: the part itself turns the colour (strong emission alone washes out to white)."""
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    f = nt.nodes.new("ShaderNodeValue")
    f.outputs[0].default_value = 0.0
    for sock in ("Emission Color", "Base Color"):
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        old = next((ln for ln in nt.links if ln.to_socket == b.inputs[sock]), None)
        if old is not None:
            src = old.from_socket
            nt.links.remove(old)
            nt.links.new(src, mix.inputs["A"])
        else:
            mix.inputs["A"].default_value = tuple(b.inputs[sock].default_value)
        mix.inputs["B"].default_value = (*rgb, 1)
        nt.links.new(f.outputs[0], mix.inputs["Factor"])
        nt.links.new(mix.outputs["Result"], b.inputs[sock])
    return f


_sacs_init, _sacs_pose = Show.__init__, Show.pose


def _sinit(self, name, s, tag):
    _sacs_init(self, name, s, tag)
    self.sacs, self.flares = [], []
    for sc in s.get("sacs", []):
        p, g = self.point(sc["at"])
        n = sc["name"]
        o = sac_mesh(f"{tag}:{n}", sc["size"])
        o.data.materials.append(sac_mat(f"{tag}:{n}", sc.get("kind", "capsule")))
        holder = bpy.data.objects.new(f"{tag}:{n}:sac", None)
        scene.collection.objects.link(holder)
        holder.parent = self.groups[g]
        holder.matrix_parent_inverse = self.inverse(g)
        holder.location = p
        if sc.get("axis"):
            d = self.point(sc["axis"][1])[0] - self.point(sc["axis"][0])[0]
            holder.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        o.parent = holder
        self.parts[n] = o
        self.mats[n] = o.data.materials[0]
        self.group_of[n] = g
        self.objs.append(o)
        self.sacs.append((holder, sc))
    for fl in s.get("flares", []):
        mixes = []
        for n in fl["parts"]:
            m = self.mats[n]
            b = m.node_tree.nodes["Principled BSDF"]
            mixes.append((flare_hook(m, fl["color"]), b, b.inputs["Emission Strength"].default_value))
        self.flares.append((mixes, fl))


def _spose(self, t_event, k=None):
    _sacs_pose(self, t_event, k)
    for holder, sc in getattr(self, "sacs", []):
        v = _sac_curve(sc["keys"], t_event)
        f = v * 3 if len(v) == 1 else v
        for t0, amp in sc.get("wobble", []):  # each pop jiggles it, dying away
            if t_event > t0:
                u = t_event - t0
                w = amp * math.exp(-3.5 * u) * math.sin(2 * math.pi * 7.0 * u)
                f = [f[0] * (1 + w), f[1] * (1 + w), f[2] * (1 - w)]
        holder.scale = [max(1e-4, x) for x in f]
        if k is not None:
            holder.keyframe_insert("scale", frame=k)
    for mixes, fl in getattr(self, "flares", []):
        f = min(1.0, max(0.0, _sac_curve(fl["keys"], t_event)[0]))
        for val, b, base in mixes:
            val.outputs[0].default_value = f
            b.inputs["Emission Strength"].default_value = base * (1 - f) + fl.get("strength", 1.0) * f
            if k is not None:
                val.outputs[0].keyframe_insert("default_value", frame=k)
                b.inputs["Emission Strength"].keyframe_insert("default_value", frame=k)


Show.__init__, Show.pose = _sinit, _spose
# --- end sacs

# --- loop motion (Dec 20, anatomy/loop.py: every loop moves in every frame). Opt-in keys of an "organ" block:
#   a flow's "period": s   its "v" and "osc" are scaled so the particles go whole path lengths in s seconds (a loop's
#                          length), so the last frame flows into the first
#   several "swell"s on one part each key their own shape key ("swell", "swell.001", ...): a squeeze travelling
#                          along a wall (peristalsis) is a row of swells with a "near" point each, keyed in turn
#   a "swell" with "axis": [x, y, z], "half": m, "radius": m, "squeeze": 0-1 pulls the wall within "half" of "near"
#                          (along the axis, and within "radius" of it) in toward the axis by that share: a ring of
#                          muscle squeezing a tube (peristalsis), instead of puffing along the normals
#   a "swell" on a drawn vessel (its "name"): built after the vessels, so a vessel can widen and narrow (dilation)
#   kinds "nerve" (a drawn nerve, yellow as atlases draw them), "ice" (a scoop of ice cream: pale, cold, glossy) and
#                          the particle kind "chyme" (stomach contents, warm)
# anatomy/types.py leaves this block out of the 3D cache key when no show uses it (uses_loop_motion).
TISSUE.update({"nerve": ((0.95, 0.74, 0.22), 0.4, 0.2, 0.3), "ice": ((0.90, 0.80, 0.86), 0.32, 0.45, 0.5)})
PARTICLE.update({"chyme": ((1.0, 0.62, 0.18), 3.5)})
_lm_build_flow, _lm_organ_init = Organ.build_flow, Organ.__init__


def _lm_init(self, sh, o, tag, name):
    late = [x for x in o.get("swell", []) if x["part"] not in sh.parts]  # drawn vessels don't exist yet
    _lm_organ_init(self, sh, {**o, "swell": [x for x in o.get("swell", []) if x not in late]} if late else o, tag, name)
    for x in late:
        self.build_swell(x)


def _lm_flow(self, f):
    if f.get("period"):
        L = self.path(f["path"]).length
        vks, oks = self.keys(f.get("v", [[0, 0.02]])), self.keys(f.get("osc", [[0, 0.0]]))
        hz, dt = f.get("hz", 0.3), 1 / 240
        went = sum((curve(vks, i * dt) + curve(oks, i * dt) * math.sin(2 * math.pi * hz * i * dt)) * dt
                   for i in range(int(round(f["period"] / dt))))  # the same steps build_flow integrates
        sc = max(1, round(went / L)) * L / went
        f = {**f, "v": [[t, v * sc] for t, v in f.get("v", [[0, 0.02]])],
             "osc": [[t, a * sc] for t, a in f.get("osc", [[0, 0.0]])]}
    _lm_build_flow(self, f)


def _lm_swell(self, s_):
    ob = self.sh.parts[s_["part"]]
    if not ob.data.shape_keys:
        ob.shape_key_add(name="Basis", from_mix=False)
    sk = ob.shape_key_add(name="swell", from_mix=False)
    near = Vector(s_["near"]) if s_.get("near") else None
    ax = Vector(s_["axis"]).normalized() if s_.get("axis") else None
    for i, v in enumerate(ob.data.vertices):
        if ax is not None:  # a squeeze: the wall within "half" of near along the axis pulled in toward the axis
            rel = v.co - near
            along = rel.dot(ax)
            perp = rel - ax * along
            w = max(0.0, 1 - abs(along) / s_["half"]) if perp.length < s_["radius"] else 0.0
            sk.data[i].co = v.co - perp * s_["squeeze"] * w * w * (3 - 2 * w)
            continue
        w = 1.0
        if near is not None:
            w = max(0.0, 1 - (v.co - near).length / s_["radius"]) ** 1.5
        sk.data[i].co = v.co + v.normal * s_["by"] * w
    ks = self.keys(s_["keys"])
    key, path = ob.data.shape_keys, f'key_blocks["{sk.name}"].value'

    def run(t, k):
        v = curve(ks, t)
        sk.value = v
        if k is not None:
            kf(key, path, 0, k, v)
    self.keyed.append(run)


Organ.build_flow, Organ.build_swell, Organ.__init__ = _lm_flow, _lm_swell, _lm_init
# --- end loop motion

# --- nerves (Dec 20, fmt-types-145): thick, glowing nerve tubes for what the atlas lacks. All opt-in; times are seconds
# after the event (anatomy/types.py turns "L2"-style times into seconds before the spec gets here):
#   "nerves": [{"name", "path": [[x, y, z], ...] body metres, smoothed through every point; "radius": r or
#               [[u, r], ...] (u: 0 at the first point, 1 at the last, by length); "glow": rest emission (default 1.0),
#               "squeeze": {"u": [u0, u1], "dir": [x, y, z] (the way it is pressed), "to": thickness left along dir,
#               "wide": spread across it, "push": m toward dir, "keys": [[t, f]]}  (flattens that stretch as f goes 0-1),
#               "glows": [{"u": [u0, u1]} (a fixed stretch) or {"centre": [[t, u]], "width": half-width in u} (a travelling
#               pulse), "soft": edge softness in u, "color": [r, g, b], "strength", "keys": [[t, f]]}]}]
#       each nerve is a part of its own (name it in "clear_parts"); a glow turns that stretch of the nerve toward its
#       colour and emission by f (0-1): signals running down, a squeezed stretch glowing red, a numb stretch going dark
# anatomy/types.py leaves this block out of the 3D cache key when no show uses it.
NERVE_RGB = (1.0, 0.42, 0.03)


def curve_through(pts, per=10):
    """A Catmull-Rom curve through the points (Vectors)."""
    p = [pts[0] * 2 - pts[1]] + list(pts) + [pts[-1] * 2 - pts[-2]]
    out = []
    for i in range(1, len(p) - 2):
        p0, p1, p2, p3 = p[i - 1], p[i], p[i + 1], p[i + 2]
        for j in range(per):
            t = j / per
            out.append((p1 * 2 + (p2 - p0) * t + (p0 * 2 - p1 * 5 + p2 * 4 - p3) * t * t + (p3 - p0 + (p1 - p2) * 3) * t ** 3) * 0.5)
    out.append(pts[-1].copy())
    return out


def nerve_mesh(name, pts, radius, sq=None, seg=20):
    """A smooth tube through the points, with a float point attribute "u" (length share along it); with `sq` a shape key
    "squeeze" flattens the stretch sq["u"]."""
    pts = curve_through([Vector(x) for x in pts])
    ds = [0.0]
    for a, b in zip(pts, pts[1:]):
        ds.append(ds[-1] + (b - a).length)
    us = [d / ds[-1] for d in ds]
    rs = radius if isinstance(radius, list) else [[0.0, radius], [1.0, radius]]

    def r_at(u):
        for (u0, r0), (u1, r1) in zip(rs, rs[1:]):
            if u <= u1:
                return r0 + (r1 - r0) * smooth((u - u0) / max(1e-9, u1 - u0))
        return rs[-1][1]

    tans = []
    for i in range(len(pts)):
        d = pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]
        tans.append(d.normalized())
    n = tans[0].cross(Vector((0, -1, 0)))
    n = n.normalized() if n.length > 1e-6 else Vector((1, 0, 0))
    rings = []  # (centre, radius, u, tangent, normal, binormal)
    for i, (c, t) in enumerate(zip(pts, tans)):
        n = (n - t * n.dot(t))
        n = n.normalized() if n.length > 1e-6 else t.orthogonal().normalized()
        rings.append([c, r_at(us[i]), us[i], t, n, t.cross(n)])
    r0, rN = rings[0], rings[-1]
    caps0 = [[r0[0] - r0[3] * r0[1] * math.sin(a), r0[1] * math.cos(a), 0.0, r0[3], r0[4], r0[5]] for a in (math.radians(62), math.radians(32))]
    capsN = [[rN[0] + rN[3] * rN[1] * math.sin(a), rN[1] * math.cos(a), 1.0, rN[3], rN[4], rN[5]] for a in (math.radians(32), math.radians(62))]
    rings = caps0 + rings + capsN
    bm = bmesh.new()
    lu = bm.verts.layers.float.new("u")
    grid = []
    for c, r, u, t, nn, b in rings:
        ring = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            v = bm.verts.new(c + nn * math.cos(a) * r + b * math.sin(a) * r)
            v[lu] = u
            ring.append(v)
        grid.append(ring)
    for r_a, r_b in zip(grid, grid[1:]):
        for j in range(seg):
            bm.faces.new((r_a[j], r_a[(j + 1) % seg], r_b[(j + 1) % seg], r_b[j]))
    for ring, tip, flip in ((grid[0], r0[0] - r0[3] * r0[1], True), (grid[-1], rN[0] + rN[3] * rN[1], False)):
        v = bm.verts.new(tip)
        v[lu] = 0.0 if flip else 1.0
        for j in range(seg):
            bm.faces.new((ring[(j + 1) % seg], ring[j], v) if flip else (ring[j], ring[(j + 1) % seg], v))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    centres = {}
    for ring, (c, r, u, t, nn, b) in zip(grid, rings):
        for v in ring:
            centres[v.index] = c
    bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    for f in o.data.polygons:
        f.use_smooth = True
    if sq:
        pd = Vector(sq["dir"]).normalized()
        u0, u1 = sq["u"]
        mid, half = (u0 + u1) / 2, (u1 - u0) / 2
        uattr = me.attributes["u"].data
        o.shape_key_add(name="Basis")
        key = o.shape_key_add(name="squeeze")
        flat, wide, push = sq.get("to", 0.35), sq.get("wide", 1.5), sq.get("push", 0.0)
        for i, v in enumerate(me.vertices):
            u = uattr[i].value
            x = abs(u - mid) / max(1e-9, half)
            w = 0.0 if x >= 1 else smooth(min(1.0, (1 - x) / 0.45))
            c = centres.get(i, v.co)
            d = v.co - c
            dp = d.dot(pd)
            dq = d - pd * dp
            key.data[i].co = c + pd * (dp * (1 + (flat - 1) * w) + push * w) + dq * (1 + (wide - 1) * w)
    return o, us


def nerve_mat(tag, nr):
    """The nerve's material: a glowing yellow base, then one colour-and-emission mix per glow, each driven by a window
    over the point attribute "u" (its centre and amount are Value nodes, keyed every frame)."""
    m = bpy.data.materials.new(tag)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.32
    b.inputs["Coat Weight"].default_value = 0.5
    b.inputs["Coat Roughness"].default_value = 0.1
    b.inputs["Subsurface Weight"].default_value = 0.0
    col, strength = (*NERVE_RGB, 1.0), float(nr.get("glow", 1.0))
    col_sock = None
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_type, at.attribute_name = "GEOMETRY", "u"
    hooks = []
    col_in, str_in = None, None

    def math_node(op, a=None, c=None, clamp=False):
        mn = nt.nodes.new("ShaderNodeMath")
        mn.operation, mn.use_clamp = op, clamp
        for i, x in enumerate((a, c)):
            if x is None:
                continue
            if isinstance(x, (int, float)):
                mn.inputs[i].default_value = x
            else:
                nt.links.new(x, mn.inputs[i])
        return mn.outputs[0]

    for g in nr.get("glows", []):
        cen, amt = nt.nodes.new("ShaderNodeValue"), nt.nodes.new("ShaderNodeValue")
        if "u" in g:
            half = (g["u"][1] - g["u"][0]) / 2
            cen.outputs[0].default_value, width = (g["u"][0] + g["u"][1]) / 2, half
        else:
            width = g["width"]
        soft = g.get("soft", width if "u" not in g else 0.04)
        d = math_node("ABSOLUTE", math_node("SUBTRACT", at.outputs["Fac"], cen.outputs[0]))
        mask = math_node("MULTIPLY", math_node("DIVIDE", math_node("SUBTRACT", width, d), max(1e-4, soft), clamp=True), amt.outputs[0])
        cm = nt.nodes.new("ShaderNodeMix")
        cm.data_type = "RGBA"
        sm = nt.nodes.new("ShaderNodeMix")
        sm.data_type = "FLOAT"
        for node, b_val in ((cm, (*g["color"], 1.0)), (sm, g.get("strength", 3.0))):
            nt.links.new(mask, node.inputs["Factor"])
            node.inputs["B"].default_value = b_val
            a_sock, prev = node.inputs["A"], (col_in if node is cm else str_in)
            if prev is None:
                a_sock.default_value = col if node is cm else strength
            else:
                nt.links.new(prev, a_sock)
        col_in, str_in = cm.outputs["Result"], sm.outputs["Result"]
        hooks.append((cen, amt, g))
    if col_in is None:
        b.inputs["Base Color"].default_value = col
        b.inputs["Emission Color"].default_value = col
        b.inputs["Emission Strength"].default_value = strength
    else:
        for sock in ("Base Color", "Emission Color"):
            nt.links.new(col_in, b.inputs[sock])
        nt.links.new(str_in, b.inputs["Emission Strength"])
    return m, hooks


_nerves_init, _nerves_pose = Show.__init__, Show.pose


def _ninit(self, name, s, tag):
    _nerves_init(self, name, s, tag)
    self.nerves = []
    for nr in s.get("nerves", []):
        n = nr["name"]
        o, _ = nerve_mesh(f"{tag}:{n}", nr["path"], nr.get("radius", 0.006), nr.get("squeeze"))
        m, hooks = nerve_mat(f"{tag}:{n}", nr)
        o.data.materials.append(m)
        g = nr.get("group", 0)
        carrier = bpy.data.objects.new(f"{tag}:{n}:carrier", None)
        scene.collection.objects.link(carrier)
        carrier.parent = self.groups[g]
        carrier.matrix_parent_inverse = self.inverse(g)
        o.parent = carrier
        self.parts[n], self.mats[n], self.group_of[n] = o, m, g
        self.objs.append(o)
        self.nerves.append((o, hooks, nr))


def _npose(self, t_event, k=None):
    _nerves_pose(self, t_event, k)
    for o, hooks, nr in getattr(self, "nerves", []):
        for cen, amt, g in hooks:
            if "centre" in g:
                cen.outputs[0].default_value = _sac_curve(g["centre"], t_event)[0]
            amt.outputs[0].default_value = min(1.0, max(0.0, _sac_curve(g["keys"], t_event)[0]))
            if k is not None:
                if "centre" in g:
                    cen.outputs[0].keyframe_insert("default_value", frame=k)
                amt.outputs[0].keyframe_insert("default_value", frame=k)
        if nr.get("squeeze"):
            kb = o.data.shape_keys.key_blocks["squeeze"]
            kb.value = min(1.0, max(0.0, _sac_curve(nr["squeeze"]["keys"], t_event)[0]))
            if k is not None:
                kb.keyframe_insert("value", frame=k)


Show.__init__, Show.pose = _ninit, _npose
# --- end nerves

# --- chart nerves (Dec 28, fmt-types-181's review: in the end grid two of the four lit nerves could hardly be seen, thin
# and under their see-through muscle). In the closing chart's picture only (the "_grid" copy), a show's opt-in
# "chart_nerve_scale": k makes its nerves k times thicker, and "chart_alpha": a its organ block's see-through parts
# that see-through (the muscle stays, the lit nerve under it shows). The video's own shots keep them as they are.
# anatomy/types.py leaves this block out of every other 3D cache key.
_cn_init = Show.__init__


def _cninit(self, name, s, tag):
    if tag.endswith("_grid") and (s.get("chart_nerve_scale") or s.get("chart_alpha")):
        k = s.get("chart_nerve_scale", 1.0)
        thick = lambda r: [[u, v * k] for u, v in r] if isinstance(r, list) else r * k  # noqa: E731
        s = {**s, "nerves": [{**nr, "radius": thick(nr.get("radius", 0.006))} for nr in s.get("nerves", [])]}
        if s.get("chart_alpha") and s.get("organ", {}).get("alpha"):
            s["organ"] = {**s["organ"], "alpha": {n: min(a, s["chart_alpha"]) for n, a in s["organ"]["alpha"].items()}}
    _cn_init(self, name, s, tag)


Show.__init__ = _cninit
# --- end chart nerves

# --- chart tissue (Dec 31, 2026, fmt-types-194's grid: the main tab kept the intermedius cell's pale see-through rectus
# femoris while the step shows it red). In the closing chart's picture only (the "_grid" copy), a show's opt-in
# "chart_tissue": {part: kind} draws those parts in that organ tissue instead (the step's own shots keep theirs).
# anatomy/types.py leaves this block out of every other 3D cache key, and a show without it is built as before.
_ct_init = Show.__init__


def _ctinit(self, name, s, tag):
    if tag.endswith("_grid") and s.get("chart_tissue") and s.get("organ", {}).get("tissue"):
        s = {**s, "organ": {**s["organ"], "tissue": {**s["organ"]["tissue"], **s["chart_tissue"]}}}
    _ct_init(self, name, s, tag)


Show.__init__ = _ctinit
# --- end chart tissue

# --- deep (Dec 22, fmt-types-158 and 159: the premium immersive look, after PR #200's eye; Yashas reviews it). A show's
# opt-in "deep" block draws a structure in detail, all procedural (no image files), for the "macro" block's flown camera
# ("flycam") to ride through. Times are the organ block's ("L2+0.5"); [[t, v], ...] keys are eased (mx_pchip).
#   "bone": {...}   model "longbone" (no atlas file: library() returns nothing and this block builds every part): a long
#           bone in body metres (z along it, 0 at the break, front -y) with a quarter cut away (the wedge facing -y),
#           built layer by layer as closed solids (dp_solid): the "Periosteum" (a thin wet membrane), "Compact bone"
#           (osteon rings and canals on its cut faces), the "Marrow" in the shaft, "Spongy bone upper" (a lattice of
#           beams) in the top end, "Cartilage" caps, the "Vessels" on the periosteum and the "Marrow vessels" of the nutrient
#           artery. Every part except the callus is split at the break (dp_crack_z, a jagged line around the shaft):
#           "<name>" is the lower piece, "<name> upper" the upper one (a "moves" group may carry the upper pieces).
#           Keys: "crack": [[t, 0-1]] how far the "Crack" has run (a glowing line around the shaft and across both
#           cut faces), "crack_glow": [[t, w]] its brightness, "grow": [[t, 0-1]] the "Callus" (hematoma, soft and
#           hard callus in one) swelling out of the break, "stage": [[t, 0-3]] what it is made of (0 blood clot,
#           1 cartilage, 2 new spongy bone, 3 bone again; the outer ends change first), "remodel": [[t, 0-1]] the bump
#           shrinking back, "show": {part: [[t, 0/1]]} when a part is on screen, "bleed": [[t, g]] the torn vessel
#           ends glowing red
#   "acl": {"part", "femur", "tibia", "fascicles": n, "per": n, "r": m, "twist": degrees, "crimp": [amplitude m,
#           wavelength m], "tear": {"groups": [t, ...], "at": [u0, u1]}, "load": [[t, 0-1]], "show": [[t, 0/1]],
#           "graft": {"r": m, "show": [[t, 0-1]]}}   the atlas ligament ("part") redrawn as collagen fibres in twisted
#           fascicles ("ACL fibres"), each crimped at rest; "load" straightens the crimp and heats them, each tear
#           group snaps at its time (both ends recoil and fray); the tibial ends follow the tibia's move group (hooks).
#           With "graft": a tendon graft ("Graft") grows in along the same line.
#   "bones": {part: [facing parts]}   atlas bones in detail (dp_bone_mat): wet ivory with pores, and glossy articular
#           cartilage wherever the bone faces another one (within a few mm)
#   "soft": {part: kind}   other atlas parts in detail: "meniscus" or "ligament" (fibre striations)
# anatomy/types.py leaves this block out of the 3D cache key when no show has "deep".
import bisect  # noqa: E402

DP_TH0, DP_TH1 = math.radians(-45), math.radians(225)  # the long bone keeps these angles: the cut-away quarter faces -y
DP_TIP, DP_SHAFT, DP_HEAD, DP_FLARE0, DP_FLARE1 = 0.198, 0.0135, 0.0255, 0.10, 0.175
DP_WIN = -0.045  # the cut-away window runs from here up through the top end
DP_WALL, DP_WALL_END, DP_GAP = 0.0053, 0.0016, 0.0012  # the cortex's thickness in the shaft and the ends; the break's gap
DP_BONE_PARTS = ("Compact bone", "Compact bone upper", "Marrow", "Marrow upper", "Periosteum", "Periosteum upper",
                 "Spongy bone upper", "Cartilage", "Cartilage upper", "Vessels", "Vessels upper",
                 "Marrow vessels", "Marrow vessels upper", "Callus", "Crack")
_library_deep = library


def library(model):
    if model == "longbone":  # every part is built by the deep block
        return {}
    return _library_deep(model)


def dp_tri(x):
    return math.asin(math.sin(x)) * 2 / math.pi


def dp_crack_z(th, q=1.0):
    """The break's height at angle th, q through the wall (0 inside, 1 outside): a jagged, slightly spiral line."""
    return (0.0034 * math.sin(th + 0.6) + 0.0011 * math.sin(3 * th + 1.7) + 0.0006 * dp_tri(9 * th + 1.1)
            + 0.00025 * math.sin(23 * th + 2.0) + 0.0005 * math.sin(4.0 * q + 2 * th) * (0.6 + 0.4 * math.sin(5 * th)))


class DpProfile:
    """The long bone's outline (r, z) from tip to tip, sampled by arc length, with its outward normals."""

    def __init__(self):
        dome = DP_HEAD * 0.9
        pts = [(max(0.0004, DP_HEAD * math.cos(a)), -DP_FLARE1 + dome * math.sin(a))
               for a in [-math.pi / 2 + math.pi / 2 * i / 80 for i in range(80)]]  # the bottom dome
        pts += [(self.r_of(z), z) for z in [-DP_FLARE1 + 2 * DP_FLARE1 * i / 699 for i in range(700)]]
        pts += [(max(0.0004, DP_HEAD * math.cos(a)), DP_FLARE1 + dome * math.sin(a))
                for a in [math.pi / 2 * i / 80 for i in range(1, 81)]]
        self.raw = pts
        self.s = [0.0]
        for a, b in zip(pts, pts[1:]):
            self.s.append(self.s[-1] + math.dist(a, b))
        self.z = [p[1] for p in pts]
        self.length = self.s[-1]

    @staticmethod
    def r_of(z):
        a = abs(z)
        if a <= DP_FLARE0:
            return DP_SHAFT
        if a >= DP_FLARE1:
            return DP_HEAD
        f = smooth((a - DP_FLARE0) / (DP_FLARE1 - DP_FLARE0))
        return DP_SHAFT + (DP_HEAD - DP_SHAFT) * f ** 1.2

    def at(self, sg):
        """(r, z, nr, nz) at arc length sg."""
        sg = min(self.length, max(0.0, sg))
        hi = min(len(self.s) - 1, max(1, bisect.bisect_right(self.s, sg)))
        lo = hi - 1
        f = (sg - self.s[lo]) / max(1e-12, self.s[hi] - self.s[lo])
        (r0, z0), (r1, z1) = self.raw[lo], self.raw[hi]
        dr, dz = r1 - r0, z1 - z0
        n = math.hypot(dr, dz) or 1.0
        return r0 + dr * f, z0 + dz * f, dz / n, -dr / n

    def s_of_z(self, z):
        """Arc length where the outline reaches height z (z rises along the outline)."""
        hi = min(len(self.z) - 1, max(1, bisect.bisect_right(self.z, z)))
        lo = hi - 1
        f = (z - self.z[lo]) / max(1e-12, self.z[hi] - self.z[lo])
        return self.s[lo] + (self.s[hi] - self.s[lo]) * min(1.0, max(0.0, f))


def dp_rmul(th, z):
    """The shaft isn't a perfect tube: a ridge down the back (like the femur's linea aspera) and a slight oval."""
    shaft = 1 - smooth((abs(z) - DP_FLARE0 * 0.8) / (DP_FLARE1 - DP_FLARE0))
    d = math.atan2(math.sin(th - math.pi / 2), math.cos(th - math.pi / 2))
    return 1 + shaft * (0.16 * math.exp(-(d / 0.28) ** 2) + 0.035 * math.cos(2 * (th - 0.4))) \
        + 0.012 * math.sin(3 * th + z * 40) + 0.006 * math.sin(7 * th - z * 90)


def dp_wall(z):
    a = abs(z)
    return DP_WALL + (DP_WALL_END - DP_WALL) * smooth((a - DP_FLARE0 * 0.85) / (DP_FLARE1 - DP_FLARE0 * 0.85))


def dp_solid_data(nth, ns, nq, keys, mats=(0, 1, 2, 2, 3, 3), th=(DP_TH0, DP_TH1), attrs=None):
    """A closed solid over (th, s, q) in [th0, th1] x [0, 1] x [0, 1]: keys[0](th, s, q) -> (x, y, z) is its shape,
    keys[1:] its shape keys (name, function, relative-to name or None). Sides: outer (q 1), inner (q 0), the cut faces
    (th0, th1), the ends (s 0, s 1), each its material slot (mats); edges between sides are sharp. attrs: {name:
    f(th, s, q)} per point."""
    idx, par = {}, []
    for i in range(nth):
        for j in range(ns):
            for k in range(nq):
                if i in (0, nth - 1) or j in (0, ns - 1) or k in (0, nq - 1):
                    idx[(i, j, k)] = len(par)
                    par.append((th[0] + (th[1] - th[0]) * i / (nth - 1), j / (ns - 1), k / (nq - 1),
                                (i in (0, nth - 1)) + (j in (0, ns - 1)) + (k in (0, nq - 1))))
    faces, fmat = [], []

    def quads(side, n1, n2, at):
        for a in range(n1 - 1):
            for b in range(n2 - 1):
                faces.append((idx[at(a, b)], idx[at(a + 1, b)], idx[at(a + 1, b + 1)], idx[at(a, b + 1)]))
                fmat.append(mats[side])
    quads(0, nth, ns, lambda a, b: (a, b, nq - 1))
    quads(1, nth, ns, lambda a, b: (a, b, 0))
    quads(2, ns, nq, lambda a, b: (0, a, b))
    quads(3, ns, nq, lambda a, b: (nth - 1, a, b))
    quads(4, nth, nq, lambda a, b: (a, 0, b))
    quads(5, nth, nq, lambda a, b: (a, ns - 1, b))
    return {"co": [keys[0](t, s, q) for t, s, q, _ in par], "faces": faces, "mats": fmat,
            "edge": [p[3] >= 2 for p in par],
            "keys": [(kn, [fn(t, s, q) for t, s, q, _ in par], rel) for kn, fn, rel in keys[1:]],
            "attrs": {an: [fn(t, s, q) for t, s, q, _ in par] for an, fn in (attrs or {}).items()}}


def dp_solid_obj(name, datas):
    """One object from dp_solid_data pieces (the same shape keys and attributes in each)."""
    co, faces, fmat, edge = [], [], [], []
    keys, attrs = {}, {}
    for d in datas:
        off = len(co)
        co += d["co"]
        faces += [tuple(i + off for i in f) for f in d["faces"]]
        fmat += d["mats"]
        edge += d["edge"]
        for kn, pts, rel in d["keys"]:
            keys.setdefault(kn, ([], rel))[0].extend(pts)
        for an, vals in d["attrs"].items():
            attrs.setdefault(an, []).extend(vals)
    me = bpy.data.meshes.new(name)
    me.from_pydata(co, [], faces)
    me.polygons.foreach_set("material_index", fmat)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    sharp = [edge[a] and edge[b] for a, b in (e.vertices for e in me.edges)]
    at_ = me.attributes.new("sharp_edge", "BOOLEAN", "EDGE")
    at_.data.foreach_set("value", sharp)
    for an, vals in attrs.items():
        a_ = me.attributes.new(an, "FLOAT", "POINT")
        a_.data.foreach_set("value", vals)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    if keys:
        o.shape_key_add(name="Basis", from_mix=False)
        made = {}
        for kn, (pts, rel) in keys.items():
            sk = o.shape_key_add(name=kn, from_mix=False)
            sk.data.foreach_set("co", [c for p in pts for c in p])
            if rel:
                sk.relative_key = made[rel]
            made[kn] = sk
    return o


def dp_solid(name, nth, ns, nq, keys, mats=(0, 1, 2, 2, 3, 3), th=(DP_TH0, DP_TH1), attrs=None):
    return dp_solid_obj(name, [dp_solid_data(nth, ns, nq, keys, mats, th, attrs)])


def dp_tube(name, pts, radius, seg=10, uv=None):
    """A closed tube through pts (Vectors) with radius(u) (u 0-1 along); UV x = u (or uv(u)), y around."""
    n = len(pts)
    ts = [(pts[min(n - 1, i + 1)] - pts[max(0, i - 1)]).normalized() for i in range(n)]
    nn = ts[0].orthogonal().normalized()
    rows, co, uvs = [], [], []
    for i, (p, t) in enumerate(zip(pts, ts)):
        if i:
            nn = (nn - t * nn.dot(t)).normalized()
        bb = t.cross(nn).normalized()
        u = i / max(1, n - 1)
        r = radius(u)
        rows.append(len(co))
        for j in range(seg):
            a = 2 * math.pi * j / seg
            co.append(p + (nn * math.cos(a) + bb * math.sin(a)) * r)
    faces, fuv = [], []
    for i in range(n - 1):
        for j in range(seg):
            j2 = (j + 1) % seg
            faces.append((rows[i] + j, rows[i] + j2, rows[i + 1] + j2, rows[i + 1] + j))
            u0, u1 = i / max(1, n - 1), (i + 1) / max(1, n - 1)
            fuv.append(((u0, j / seg), (u0, (j + 1) / seg), (u1, (j + 1) / seg), (u1, j / seg)))
    c0, c1 = len(co), len(co) + 1
    co += [pts[0], pts[-1]]
    for j in range(seg):
        j2 = (j + 1) % seg
        faces.append((c0, rows[0] + j2, rows[0] + j))
        fuv.append(((0, 0.5), (0, 0.5), (0, 0.5)))
        faces.append((c1, rows[-1] + j, rows[-1] + j2))
        fuv.append(((1, 0.5), (1, 0.5), (1, 0.5)))
    if uv:
        fuv = [tuple((uv(a), b) for a, b in f) for f in fuv]
    return co, faces, fuv


def dp_mesh(name, parts):
    """One object from [(co, faces, uvs), ...]."""
    co, faces, uvs = [], [], []
    for c, f, u in parts:
        off = len(co)
        co += [tuple(x) for x in c]
        faces += [tuple(i + off for i in fc) for fc in f]
        uvs += u
    me = bpy.data.meshes.new(name)
    me.from_pydata(co, [], faces)
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    lay = me.uv_layers.new(name="UVMap")
    flat = [c for f in uvs for v in f for c in v]
    lay.data.foreach_set("uv", flat)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


# --- materials (procedural)
def dp_val(nt, name, v=0.0):
    n = nt.nodes.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n.outputs[0]


def dp_key(m, name, k, v):
    node = m.node_tree.nodes[name]
    node.outputs[0].default_value = v
    if k is not None:
        kf(m.node_tree, f'nodes["{name}"].outputs[0].default_value', 0, k, v)


def dp_finish(nt, b, col, height, rough, sss, coat, rad, bump_d, sss_rgb=(1.0, 0.4, 0.25)):
    ao = mx_node(nt, "ShaderNodeAmbientOcclusion", Distance=0.003)
    nt.links.new(col, ao.inputs["Color"])
    col = mx_mix(nt, mx_math(nt, "POWER", ao.outputs["AO"], 1.4), mx_mix(nt, 0.5, col, (0, 0, 0)), col)
    nt.links.new(col, b.inputs["Base Color"])
    bump = mx_node(nt, "ShaderNodeBump", Strength=0.6, Distance=bump_d * DP_SC)
    nt.links.new(height, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Coat Normal"])
    for k_, v in (("Roughness", rough), ("Subsurface Weight", sss), ("Coat Weight", coat)):
        if isinstance(v, (int, float)):
            b.inputs[k_].default_value = v
        else:
            nt.links.new(v, b.inputs[k_])
    b.inputs["Subsurface Radius"].default_value = sss_rgb
    b.inputs["Subsurface Scale"].default_value = rad * DP_SC
    b.inputs["Coat Roughness"].default_value = 0.06


def dp_osteons(nt, co, scale=850.0):
    """Compact bone in section: osteons (rings of lamellae around a dark central canal, cement lines between), long
    along z. Returns (colour, height)."""
    mp = mx_node(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale * 0.16)
    nt.links.new(co, mp.inputs["Vector"])
    vor = mx_node(nt, "ShaderNodeTexVoronoi", Scale=1.0, Randomness=0.85)
    nt.links.new(mp.outputs[0], vor.inputs["Vector"])
    edge = mx_node(nt, "ShaderNodeTexVoronoi", Scale=1.0, Randomness=0.85)
    edge.feature = "DISTANCE_TO_EDGE"
    nt.links.new(mp.outputs[0], edge.inputs["Vector"])
    d = vor.outputs["Distance"]
    rings = mx_math(nt, "MULTIPLY", mx_math(nt, "ADD", mx_math(nt, "SINE", mx_math(nt, "MULTIPLY", d, 52.0)), 1.0), 0.5)
    rings = mx_math(nt, "POWER", rings, 2.2)
    canal = mx_smooth(nt, d, 0.13, 0.08)
    cement = mx_smooth(nt, edge.outputs["Distance"], 0.03, 0.0)
    fine = mx_node(nt, "ShaderNodeTexNoise", Scale=4000.0, Detail=3.0)
    nt.links.new(co, fine.inputs["Vector"])
    col = mx_mix(nt, rings, (0.80, 0.70, 0.54), (0.44, 0.32, 0.21))
    col = mx_mix(nt, mx_math(nt, "MULTIPLY", fine.outputs["Fac"], 0.35), col, (0.62, 0.52, 0.40))
    col = mx_mix(nt, mx_math(nt, "MULTIPLY", cement, 0.9), col, (0.36, 0.24, 0.16))
    col = mx_mix(nt, mx_smooth(nt, d, 0.21, 0.13), col, (0.60, 0.30, 0.22))  # a pink halo around each canal
    col = mx_mix(nt, canal, col, (0.22, 0.02, 0.02))
    height = mx_math(nt, "SUBTRACT", mx_math(nt, "MULTIPLY", rings, 0.25),
                     mx_math(nt, "ADD", mx_math(nt, "MULTIPLY", canal, 1.0), mx_math(nt, "MULTIPLY", cement, 0.5)))
    return col, height


def dp_cortex_mats(tag):
    """[outer surface, inner surface, cut faces, broken ends] of compact bone."""
    out = []
    for kind in ("outer", "inner", "cut", "break"):
        m, nt, b = mx_new(f"{tag}:{kind}")
        co = mx_coord(nt)
        if kind in ("cut", "break"):
            col, h = dp_osteons(nt, co)
            if kind == "break":  # torn, rough, blood in it
                big = mx_node(nt, "ShaderNodeTexNoise", Scale=700.0, Detail=6.0, Roughness=0.7)
                nt.links.new(co, big.inputs["Vector"])
                col = mx_mix(nt, mx_math(nt, "MULTIPLY", big.outputs["Fac"], 0.75), col, (0.45, 0.06, 0.05))
                h = mx_math(nt, "ADD", h, mx_math(nt, "MULTIPLY", big.outputs["Fac"], 2.0))
            dp_finish(nt, b, col, h, 0.42, 0.12, 0.45, 0.0012, 0.00012)
        else:
            vor = mx_node(nt, "ShaderNodeTexVoronoi", Scale=1500.0)
            nt.links.new(co, vor.inputs["Vector"])
            pore = mx_smooth(nt, vor.outputs["Distance"], 0.16, 0.05)
            nz = mx_node(nt, "ShaderNodeTexNoise", Scale=300.0, Detail=5.0)
            nt.links.new(co, nz.inputs["Vector"])
            base = (0.80, 0.70, 0.55) if kind == "outer" else (0.62, 0.36, 0.28)
            col = mx_mix(nt, mx_math(nt, "MULTIPLY", nz.outputs["Fac"], 0.6), base, tuple(x * 0.82 for x in base))
            col = mx_mix(nt, mx_math(nt, "MULTIPLY", pore, 0.85), col, (0.36, 0.10, 0.08))
            h = mx_math(nt, "SUBTRACT", nz.outputs["Fac"], mx_math(nt, "MULTIPLY", pore, 1.2))
            dp_finish(nt, b, col, h, 0.5 if kind == "outer" else 0.65, 0.15, 0.25, 0.0012, 0.0001)
        out.append(m)
    return out


def dp_marrow_mat(tag):
    """Yellow marrow: fat cells with red streaks of blood vessels between, soft light inside it."""
    m, nt, b = mx_new(tag)
    co = mx_coord(nt)
    vor = mx_node(nt, "ShaderNodeTexVoronoi", Scale=1300.0, Randomness=1.0)
    nt.links.new(co, vor.inputs["Vector"])
    edge = mx_node(nt, "ShaderNodeTexVoronoi", Scale=1300.0, Randomness=1.0)
    edge.feature = "DISTANCE_TO_EDGE"
    nt.links.new(co, edge.inputs["Vector"])
    streak = mx_node(nt, "ShaderNodeTexNoise", Scale=180.0, Detail=6.0, Roughness=0.65)
    nt.links.new(co, streak.inputs["Vector"])
    red = mx_smooth(nt, streak.outputs["Fac"], 0.50, 0.66)
    cellc = mx_mix(nt, vor.outputs["Distance"], (0.92, 0.58, 0.10), (0.80, 0.42, 0.06))
    col = mx_mix(nt, mx_smooth(nt, edge.outputs["Distance"], 0.07, 0.0), cellc, (0.55, 0.16, 0.05))
    col = mx_mix(nt, mx_math(nt, "MULTIPLY", red, 0.95), col, (0.45, 0.03, 0.03))
    h = mx_math(nt, "ADD", mx_math(nt, "MULTIPLY", mx_smooth(nt, edge.outputs["Distance"], 0.0, 0.12), 1.0),
                mx_math(nt, "MULTIPLY", red, -0.3))
    dp_finish(nt, b, col, h, 0.3, 0.6, 0.7, 0.002, 0.00018, (1.0, 0.55, 0.25))
    return m


def dp_membrane_mat(tag):
    """The periosteum: a thin, wet, whitish-pink membrane with fibres running along the bone."""
    m, nt, b = mx_new(tag)
    co = mx_coord(nt)
    mp = mx_node(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1.0, 1.0, 0.12)  # fibres running along the bone
    nt.links.new(co, mp.inputs["Vector"])
    fib = mx_node(nt, "ShaderNodeTexNoise", Scale=2600.0, Detail=3.0, Roughness=0.5)
    nt.links.new(mp.outputs[0], fib.inputs["Vector"])
    nz = mx_node(nt, "ShaderNodeTexNoise", Scale=140.0, Detail=5.0)
    nt.links.new(co, nz.inputs["Vector"])
    cap = mx_node(nt, "ShaderNodeTexVoronoi", Scale=420.0)
    nt.links.new(co, cap.inputs["Vector"])
    caps = mx_smooth(nt, cap.outputs["Distance"], 0.05, 0.0)  # tiny capillary dots
    col = mx_mix(nt, mx_smooth(nt, fib.outputs["Fac"], 0.4, 0.7), (0.80, 0.52, 0.46), (0.93, 0.74, 0.66))
    col = mx_mix(nt, mx_smooth(nt, nz.outputs["Fac"], 0.45, 0.75), col, (0.74, 0.36, 0.34))
    col = mx_mix(nt, mx_math(nt, "MULTIPLY", caps, 0.6), col, (0.55, 0.08, 0.08))
    h = mx_math(nt, "ADD", mx_math(nt, "MULTIPLY", fib.outputs["Fac"], 0.5), mx_math(nt, "MULTIPLY", nz.outputs["Fac"], 0.6))
    dp_finish(nt, b, col, h, 0.32, 0.6, 0.9, 0.0016, 0.00004, (1.0, 0.45, 0.35))
    return m


def dp_glossy(tag, rgb, rgb2, sss, rough, coat, scale=600.0, stripes=None):
    """Smooth wet tissue (cartilage, a meniscus, a vessel): two tones, fine noise, optional stripes (a ligament's
    fibres) from the UV map's x (along) or along an object axis."""
    m, nt, b = mx_new(tag)
    co = mx_coord(nt)
    nz = mx_node(nt, "ShaderNodeTexNoise", Scale=scale, Detail=4.0)
    nt.links.new(co, nz.inputs["Vector"])
    col = mx_mix(nt, mx_smooth(nt, nz.outputs["Fac"], 0.35, 0.7), rgb, rgb2)
    h = nz.outputs["Fac"]
    if stripes:
        wv = mx_node(nt, "ShaderNodeTexWave", Scale=stripes, Distortion=3.0, **{"Detail": 3.0})
        wv.bands_direction = "X"
        nt.links.new(co, wv.inputs["Vector"])
        col = mx_mix(nt, mx_math(nt, "MULTIPLY", wv.outputs["Fac"], 0.3), col, tuple(x * 0.8 for x in rgb2))
        h = mx_math(nt, "ADD", h, wv.outputs["Fac"])
    dp_finish(nt, b, col, h, rough, sss, coat, 0.0015, 0.00008, (1.0, 0.5, 0.35))
    return m


def dp_vessel_mat(tag, rgb=(0.42, 0.015, 0.02)):
    m = dp_glossy(tag, rgb, tuple(x * 0.6 for x in rgb), 0.3, 0.25, 0.9, 900.0)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1.0, 0.12, 0.06, 1)
    nt.links.new(dp_val(nt, "BL"), b.inputs["Emission Strength"])  # torn ends bleeding: keyed glow
    return m


def dp_callus_mats(tag):
    """[outer surface, cut faces] of the callus: what it's made of follows Value "ST" (0 blood clot, 1 cartilage,
    2 new spongy bone, 3 bone), the ends ahead of the middle (point attribute "dn": 0 in the break, 1 at the ends)."""
    out = []
    for kind in ("out", "cut"):
        m, nt, b = mx_new(f"{tag}:{kind}")
        co = mx_coord(nt)
        st = dp_val(nt, "ST")
        dn = nt.nodes.new("ShaderNodeAttribute")
        dn.attribute_name = "dn"
        ls = mx_math(nt, "ADD", st, mx_math(nt, "MULTIPLY", mx_math(nt, "SUBTRACT", dn.outputs["Fac"], 0.45), 0.9))
        clot_n = mx_node(nt, "ShaderNodeTexNoise", Scale=900.0, Detail=6.0, Roughness=0.7)
        nt.links.new(co, clot_n.inputs["Vector"])
        clot = mx_mix(nt, mx_smooth(nt, clot_n.outputs["Fac"], 0.4, 0.75), (0.16, 0.006, 0.01), (0.34, 0.015, 0.02))
        wv = mx_node(nt, "ShaderNodeTexWave", Scale=600.0, Distortion=8.0, **{"Detail": 4.0})
        nt.links.new(co, wv.inputs["Vector"])
        soft = mx_mix(nt, mx_math(nt, "MULTIPLY", wv.outputs["Fac"], 0.4), (0.70, 0.78, 0.84), (0.86, 0.90, 0.93))
        vor = mx_node(nt, "ShaderNodeTexVoronoi", Scale=900.0, Randomness=1.0)
        nt.links.new(co, vor.inputs["Vector"])
        pores = mx_smooth(nt, vor.outputs["Distance"], 0.42, 0.22)
        hard = mx_mix(nt, mx_math(nt, "MULTIPLY", pores, 0.85), (0.82, 0.70, 0.52), (0.48, 0.16, 0.10))
        if kind == "cut":
            final, fh = dp_osteons(nt, co)
        else:
            fz = mx_node(nt, "ShaderNodeTexWave", Scale=420.0, Distortion=5.0, **{"Detail": 4.0})
            fz.bands_direction = "Z"
            nt.links.new(co, fz.inputs["Vector"])
            final = mx_mix(nt, mx_math(nt, "MULTIPLY", fz.outputs["Fac"], 0.35), (0.86, 0.66, 0.60), (0.95, 0.80, 0.74))
            fh = fz.outputs["Fac"]
        f1, f2, f3 = mx_smooth(nt, ls, 0.55, 1.0), mx_smooth(nt, ls, 1.55, 2.0), mx_smooth(nt, ls, 2.55, 3.0)
        col = mx_mix(nt, f3, mx_mix(nt, f2, mx_mix(nt, f1, clot, soft), hard), final)
        h = mx_mix(nt, f3, mx_mix(nt, f2, mx_mix(nt, f1, clot_n.outputs["Fac"], wv.outputs["Fac"]),
                                   mx_math(nt, "MULTIPLY", pores, -1.5)), fh)
        sep = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(h, sep.inputs[0])
        rough = mx_math(nt, "ADD", 0.12, mx_math(nt, "MULTIPLY", f2, 0.4))
        coat = mx_math(nt, "SUBTRACT", 1.0, mx_math(nt, "MULTIPLY", f2, 0.6))
        dp_finish(nt, b, col, sep.outputs[0], rough, mx_math(nt, "ADD", 0.12, mx_math(nt, "MULTIPLY", f1, 0.3)), coat, 0.0015,
                  0.00012, (1.0, 0.35, 0.25))
        out.append(m)
    return out


def dp_crack_mat(tag):
    """The crack running: hot light along the line up to Value "P" (UV x: how far along), Value "E" its brightness."""
    m, nt, b = mx_new(tag)
    uv = mx_coord(nt, "UV")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs[0])
    p = dp_val(nt, "P")
    nt.links.new(mx_math(nt, "LESS_THAN", sep.outputs["X"], p), b.inputs["Alpha"])
    b.inputs["Base Color"].default_value = (0.2, 0.05, 0.02, 1)
    b.inputs["Emission Color"].default_value = (1.0, 0.62, 0.30, 1)
    head = mx_smooth(nt, mx_math(nt, "SUBTRACT", p, sep.outputs["X"]), 0.06, 0.0)  # brighter at the running tip
    nt.links.new(mx_math(nt, "MULTIPLY", mx_math(nt, "MULTIPLY", dp_val(nt, "E"), 0.22), mx_math(nt, "ADD", 1.0, mx_math(nt, "MULTIPLY", head, 3.0))),
                 b.inputs["Emission Strength"])
    m.surface_render_method = "DITHERED"
    return m


def dp_spongy_mat(tag):
    m = dp_glossy(tag, (0.84, 0.74, 0.58), (0.70, 0.56, 0.42), 0.25, 0.4, 0.4, 2500.0)
    return m


def dp_bone_mat(tag, cart_attr=True):
    """An atlas bone in detail: warm ivory with pores and fine noise; glossy blue-white articular cartilage where the
    point attribute "cart" is 1 (faces another bone)."""
    m, nt, b = mx_new(tag)
    co = mx_coord(nt)
    vor = mx_node(nt, "ShaderNodeTexVoronoi", Scale=1200.0)
    nt.links.new(co, vor.inputs["Vector"])
    pore = mx_smooth(nt, vor.outputs["Distance"], 0.13, 0.04)
    nz = mx_node(nt, "ShaderNodeTexNoise", Scale=220.0, Detail=6.0, Roughness=0.6)
    nt.links.new(co, nz.inputs["Vector"])
    col = mx_mix(nt, mx_smooth(nt, nz.outputs["Fac"], 0.3, 0.75), (0.68, 0.57, 0.42), (0.60, 0.48, 0.34))
    col = mx_mix(nt, mx_math(nt, "MULTIPLY", pore, 0.35), col, (0.50, 0.34, 0.26))
    h = mx_math(nt, "SUBTRACT", mx_math(nt, "MULTIPLY", nz.outputs["Fac"], 0.5), mx_math(nt, "MULTIPLY", pore, 0.6))
    rough, coat, sss = 0.5, 0.2, 0.15
    if cart_attr:
        at = nt.nodes.new("ShaderNodeAttribute")
        at.attribute_name = "cart"
        c = mx_smooth(nt, at.outputs["Fac"], 0.05, 0.6)
        col = mx_mix(nt, c, col, (0.62, 0.72, 0.80))
        h = mx_mix(nt, c, h, (0.5, 0.5, 0.5))
        sep = nt.nodes.new("ShaderNodeRGBToBW")
        nt.links.new(h, sep.inputs[0])
        h = sep.outputs[0]
        rough = mx_math(nt, "SUBTRACT", 0.5, mx_math(nt, "MULTIPLY", c, 0.32))
        coat = mx_math(nt, "ADD", 0.2, mx_math(nt, "MULTIPLY", c, 0.7))
        sss = mx_math(nt, "ADD", 0.15, mx_math(nt, "MULTIPLY", c, 0.35))
    dp_finish(nt, b, col, h, rough, sss, coat, 0.0015, 0.00012)
    return m


def dp_fibre_mat(tag):
    """Collagen fibres: glossy cream with fine crimp bands along them (UV x); Value "S" heats them under load (orange
    glow), "R" reddens their torn ends (UV y: how near the tear)."""
    m, nt, b = mx_new(tag)
    uv = mx_coord(nt, "UV")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs[0])
    band = mx_math(nt, "MULTIPLY", mx_math(nt, "ADD", mx_math(nt, "SINE", mx_math(nt, "MULTIPLY", sep.outputs["X"], 260.0)), 1.0), 0.5)
    co = mx_coord(nt)
    nz = mx_node(nt, "ShaderNodeTexNoise", Scale=1500.0, Detail=3.0)
    nt.links.new(co, nz.inputs["Vector"])
    col = mx_mix(nt, mx_math(nt, "MULTIPLY", band, 0.4), (0.80, 0.72, 0.56), (0.60, 0.50, 0.36))
    col = mx_mix(nt, mx_math(nt, "MULTIPLY", nz.outputs["Fac"], 0.3), col, (0.70, 0.62, 0.52))
    s = dp_val(nt, "S")
    r = dp_val(nt, "R")
    near = mx_smooth(nt, sep.outputs["Y"], 0.12, 0.0)
    col = mx_mix(nt, mx_math(nt, "MULTIPLY", near, r), col, (0.62, 0.10, 0.08))
    b.inputs["Emission Color"].default_value = (1.0, 0.42, 0.12, 1)
    nt.links.new(mx_math(nt, "MULTIPLY", s, 3.5), b.inputs["Emission Strength"])
    dp_finish(nt, b, col, mx_math(nt, "ADD", band, nz.outputs["Fac"]), 0.3, 0.35, 0.6, 0.0008, 0.00003, (1.0, 0.6, 0.45))
    return m


def dp_reveal_mat(tag, rgb, rgb2):
    """A tendon graft: glossy with stripes along it, shown up to Value "P" along it (UV x), Value "G" a soft glow."""
    m = dp_glossy(tag, rgb, rgb2, 0.35, 0.3, 0.7, 1200.0)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    uv = mx_coord(nt, "UV")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(uv, sep.inputs[0])
    wv = mx_math(nt, "MULTIPLY", mx_math(nt, "ADD", mx_math(nt, "SINE", mx_math(nt, "MULTIPLY", sep.outputs["Y"], 90.0)), 1.0), 0.5)
    nt.links.new(mx_math(nt, "LESS_THAN", sep.outputs["X"], dp_val(nt, "P")), b.inputs["Alpha"])
    b.inputs["Emission Color"].default_value = (1.0, 0.78, 0.42, 1)
    nt.links.new(mx_math(nt, "MULTIPLY", dp_val(nt, "G"), mx_math(nt, "ADD", 0.6, mx_math(nt, "MULTIPLY", wv, 0.4))),
                 b.inputs["Emission Strength"])
    m.surface_render_method = "DITHERED"
    return m


# --- the long bone (fmt-types-158)
def dp_lattice(name, zs, sign, seed, cut_r):
    """Spongy bone: beams between nearby points filling the bone's ends inside the cortex (zs: [z0, z1] of |z|),
    thinning out toward the marrow cavity; points inside the kept angles only."""
    rng = random.Random(seed)
    prof = DP_PROF
    pts, cell = [], 0.0026
    grid = {}
    tries = 0
    while tries < 60000:
        tries += 1
        z = rng.uniform(*zs)
        dens = smooth((z - zs[0]) / 0.035)
        if rng.random() > 0.25 + 0.75 * dens:
            continue
        sgz = prof.s_of_z(sign * z) if abs(z) < DP_FLARE1 else None
        if sgz is None:  # the dome: the inner radius from the outline at this height
            a = (z - DP_FLARE1) / (DP_HEAD * 0.9)
            if a >= 0.97:
                continue
            r_out = DP_HEAD * math.sqrt(max(0.0, 1 - a * a))
        else:
            r_out = prof.at(sgz)[0]
        r_in = r_out - dp_wall(sign * z) - 0.0005
        if r_in < 0.002:
            continue
        r = r_in * math.sqrt(rng.random())
        th = rng.uniform(DP_TH0 + 0.03, DP_TH1 - 0.03)
        p = Vector((r * math.cos(th), r * math.sin(th), sign * z))
        key = tuple(int(c // cell) for c in p)
        if any((p - o).length < cell * 0.95 for dx in (-1, 0, 1) for dy in (-1, 0, 1) for dz in (-1, 0, 1)
               for o in grid.get((key[0] + dx, key[1] + dy, key[2] + dz), ())):
            continue
        grid.setdefault(key, []).append(p)
        pts.append(p)
    kd = kdtree.KDTree(len(pts))
    for i, p in enumerate(pts):
        kd.insert(p, i)
    kd.balance()
    edges = set()
    for i, p in enumerate(pts):
        for q, j, d in kd.find_n(p, 5)[1:]:
            if d < cell * 1.9:
                mid = (p + q) / 2
                th = math.atan2(mid.y, mid.x)
                if th < DP_TH0 - 0.0:
                    th += 2 * math.pi
                if DP_TH0 <= th <= DP_TH1 or mid.xy.length < 0.001:
                    edges.add((min(i, j), max(i, j)))
    parts = []
    for i, j in edges:
        a, b = pts[i], pts[j]
        r0 = 0.00028 + 0.00018 * rng.random()
        bend = (b - a).orthogonal().normalized() * (b - a).length * 0.08 * rng.uniform(-1, 1)
        line = [a.lerp(b, f) + bend * math.sin(math.pi * f) for f in (0, 0.25, 0.5, 0.75, 1)]
        parts.append(dp_tube(name, line, lambda u, r0=r0: r0 * (1.45 - 0.9 * math.sin(math.pi * u)), seg=6))
    for p in pts:  # the joints: small knots where beams meet
        r = 0.00042 + 0.0002 * rng.random()
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=r)
        co = [tuple(v.co + p) for v in bm.verts]
        faces = [tuple(v.index for v in f.verts) for f in bm.faces]
        bm.free()
        parts.append((co, faces, [tuple((0.5, 0.5) for _ in f) for f in faces]))
    return dp_mesh(name, parts)


def dp_bone_build(sh, bs, tag):
    """Every part of the long bone, in body metres; returns {name: object} and the callus/crack handles."""
    prof = DP_PROF
    out = {}
    S_end = prof.length

    TH_ALL = (DP_TH0 - math.pi / 2, DP_TH1)  # below the window the bone is whole (all the way round)
    za = DP_WIN  # the cut-away window's floor: a cross-section of the whole shaft shows there

    def zfix(z):
        return lambda th, q: z

    def cortex(zlo, zhi):
        """Compact bone between heights zlo(th, q) and zhi(th, q) (None: the bone's tip)."""
        def pos(th, s, q):
            z0, z1 = (zlo(th, q) if zlo else None), (zhi(th, q) if zhi else None)
            s0 = 0.0 if z0 is None else prof.s_of_z(z0)
            s1 = S_end if z1 is None else prof.s_of_z(z1)
            r, z, nr, nz = prof.at(s0 + (s1 - s0) * s)
            T_ = dp_wall(z)
            ro, ri, zi = r * dp_rmul(th, z), max(0.0003, r - nr * T_), z - nz * T_
            rr, zz = ri + (ro - ri) * q, zi + (z - zi) * q
            if s == 0.0 and z0 is not None:
                zz = z0
            if s == 1.0 and z1 is not None:
                zz = z1
            return (rr * math.cos(th), rr * math.sin(th), zz)
        return pos
    crack = lambda th, q: dp_crack_z(th, q)  # noqa: E731
    mats_c = dp_cortex_mats(f"{tag}:cortex")
    out["Compact bone"] = dp_solid_obj(f"{tag}:Compact bone", [
        dp_solid_data(220, 120, 9, [cortex(None, zfix(za))], (0, 1, 2, 2, 0, 2), TH_ALL),
        dp_solid_data(150, 60, 9, [cortex(zfix(za), crack)], (0, 1, 2, 2, 2, 3))])
    out["Compact bone upper"] = dp_solid(f"{tag}:Compact bone upper", 150, 230, 9, [cortex(crack, None)],
                                         mats=(0, 1, 2, 2, 3, 0))
    for n in ("Compact bone", "Compact bone upper"):
        for m in mats_c:
            out[n].data.materials.append(m)
    z_m = DP_FLARE0 + 0.015  # the marrow cavity's ends

    def marrow(zlo, zhi):
        def pos(th, s, q):
            z0, z1 = zlo(th, 0.0), zhi(th, 0.0)
            z = z0 + (z1 - z0) * s
            r_in = DP_PROF.r_of(z) - dp_wall(z) - 0.00008
            end = smooth((z_m - abs(z)) / 0.018) ** 0.5
            r = 0.0003 + (max(0.0006, r_in * end) - 0.0003) * q
            return (r * math.cos(th), r * math.sin(th), z)
        return pos
    mm = dp_marrow_mat(f"{tag}:marrow")
    out["Marrow"] = dp_solid_obj(f"{tag}:Marrow", [
        dp_solid_data(160, 40, 8, [marrow(zfix(-z_m), zfix(za))], (0, 0, 0, 0, 0, 0), TH_ALL),
        dp_solid_data(110, 40, 8, [marrow(zfix(za), crack)], (0, 0, 0, 0, 0, 0))])
    out["Marrow upper"] = dp_solid(f"{tag}:Marrow upper", 110, 120, 8, [marrow(crack, zfix(z_m))])
    for n in ("Marrow", "Marrow upper"):
        out[n].data.materials.append(mm)
    z_p = DP_FLARE1 + 0.004  # the periosteum stops where the cartilage starts

    def membrane(zlo, zhi, torn_lo=False, torn_hi=False):
        def pos(th, s, q):
            s0, s1 = prof.s_of_z(zlo(th, 1.0)), prof.s_of_z(zhi(th, 1.0))
            r, z, nr, nz = prof.at(s0 + (s1 - s0) * s)
            ro = r * dp_rmul(th, z)
            d = 0.00004 + 0.00055 * q
            if (torn_hi and s > 0.999) or (torn_lo and s < 0.001):  # its torn edge, ragged
                d *= 0.6 + 0.4 * math.sin(th * 37)
            rr = ro + nr * d
            return (rr * math.cos(th), rr * math.sin(th), z + nz * d)
        return pos
    pm = dp_membrane_mat(f"{tag}:periosteum")
    th_p = (DP_TH0 + 0.05, DP_TH1 - 0.05)
    out["Periosteum"] = dp_solid_obj(f"{tag}:Periosteum", [
        dp_solid_data(220, 120, 3, [membrane(zfix(-z_p), zfix(za - 0.0008))], (0, 0, 0, 0, 0, 0), TH_ALL),
        dp_solid_data(150, 60, 3, [membrane(zfix(za + 0.0012), lambda th, q: dp_crack_z(th, 1.0) - 0.0003, torn_hi=True)],
                      (0, 0, 0, 0, 0, 0), th_p)])
    out["Periosteum upper"] = dp_solid(f"{tag}:Periosteum upper", 150, 220, 3,
                                       [membrane(lambda th, q: dp_crack_z(th, 1.0) + 0.0003, zfix(z_p), torn_lo=True)], th=th_p)
    for n in ("Periosteum", "Periosteum upper"):
        out[n].data.materials.append(pm)

    def cartilage(lower):
        def pos(th, s, q):
            sa = prof.s_of_z(DP_FLARE1 - 0.004)
            s0, s1 = (0.0, prof.length - sa) if lower else (sa, prof.length)
            sg = s0 + (s1 - s0) * s
            r, z, nr, nz = prof.at(sg)
            edge = smooth(((prof.length - sa) - (sg if lower else prof.length - sg)) / 0.006)
            d = -0.0002 + 0.0024 * q * edge
            ro = r * dp_rmul(th, z) + nr * d
            return (ro * math.cos(th), ro * math.sin(th), z + nz * d)
        return pos
    cm = dp_glossy(f"{tag}:cartilage", (0.74, 0.80, 0.86), (0.62, 0.70, 0.78), 0.45, 0.18, 0.9, 500.0)
    for lower, n in ((True, "Cartilage"), (False, "Cartilage upper")):
        o = dp_solid(f"{tag}:{n}", 150 if not lower else 200, 50, 3, [cartilage(lower)], th=TH_ALL if lower else (DP_TH0, DP_TH1))
        o.data.materials.append(cm)
        out[n] = o
    sm = dp_spongy_mat(f"{tag}:spongy")
    o = dp_lattice(f"{tag}:Spongy bone upper", (DP_FLARE0 - 0.002, DP_FLARE1 + DP_HEAD * 0.82), 1, 7, 0)
    o.data.materials.append(sm)
    out["Spongy bone upper"] = o  # (the lower end is never cut open: no lattice drawn there)
    # vessels on the periosteum (split at the break) and the nutrient artery's branches in the marrow
    rng = random.Random(5)
    lo_v, up_v = [], []

    def on_bone(th, z, lift):
        s_ = prof.s_of_z(max(-z_p, min(z_p, z)))
        r, zz, nr, nz = prof.at(s_)
        rr = r * dp_rmul(th, zz) + nr * lift
        return Vector((rr * math.cos(th), rr * math.sin(th), zz + nz * lift))
    for v in range(14):
        th0 = DP_TH0 + 0.2 + (DP_TH1 - DP_TH0 - 0.4) * (v + 0.5) / 14 + rng.uniform(-0.06, 0.06)
        rad = rng.uniform(0.00018, 0.00036)
        ph, amp = rng.uniform(0, 6.28), rng.uniform(0.04, 0.12)
        zs = [-0.16 + 0.32 * i / 400 for i in range(401)]
        path = [(th0 + amp * math.sin(z * 38 + ph) + 0.03 * math.sin(z * 140 + ph * 2), z) for z in zs]
        for side in (True, False):
            seg_ = [(t, z) for t, z in path if (z < dp_crack_z(t) - 0.0007 if side else z > dp_crack_z(t) + 0.0007)]
            if len(seg_) > 3:
                pts = [on_bone(t, z, 0.00066 + rad * 0.55) for t, z in seg_]
                (lo_v if side else up_v).append(dp_tube("v", pts, lambda u, r=rad: r * (0.85 + 0.15 * math.sin(u * 40)), seg=10))
        for b_ in range(5):  # side branches
            zb = rng.uniform(-0.15, 0.15)
            if abs(zb) < 0.01:
                continue
            tb = th0 + amp * math.sin(zb * 38 + ph)
            dirn = rng.choice((-1, 1))
            br = [(tb + dirn * 0.22 * f + 0.05 * math.sin(f * 9), zb + 0.012 * f * rng.uniform(-1, 1)) for f in
                  [i / 30 for i in range(31)]]
            pts = [on_bone(t, z, 0.00066 + rad * 0.35) for t, z in br]
            side = zb < dp_crack_z(tb)
            (lo_v if side else up_v).append(dp_tube("b", pts, lambda u, r=rad: r * 0.55 * (1 - 0.6 * u), seg=8))
    art = dp_vessel_mat(f"{tag}:vessel")
    for n, parts_ in (("Vessels", lo_v), ("Vessels upper", up_v)):
        o = dp_mesh(f"{tag}:{n}", parts_)
        o.data.materials.append(art)
        out[n] = o
    lo_m, up_m = [], []
    for th_c in (DP_TH0 + 0.012, DP_TH1 - 0.012):  # the nutrient artery's branches, along each cut face of the marrow
        for sgn in (-1, 1):
            zs = [z for z in (sgn * (0.002 + 0.11 * i / 200) for i in range(201)) if z > DP_WIN + 0.0015]
            pts = [Vector(((DP_RI * (0.45 + 0.12 * math.sin(z * 60))) * math.cos(th_c + 0.004 * math.sin(z * 300)),
                           (DP_RI * (0.45 + 0.12 * math.sin(z * 60))) * math.sin(th_c + 0.004 * math.sin(z * 300)), z))
                   for z in zs]
            keep = [p for p in pts if abs(p.z - dp_crack_z(th_c, 0.0)) > 0.0008]
            lo, up = [p for p in keep if p.z < dp_crack_z(th_c, 0.0)], [p for p in keep if p.z > dp_crack_z(th_c, 0.0)]
            for grp, seg_ in ((lo_m, lo), (up_m, up)):
                if len(seg_) > 3:
                    grp.append(dp_tube("m", seg_, lambda u: 0.00042, seg=10))
    for n, parts_ in (("Marrow vessels", lo_m), ("Marrow vessels upper", up_m)):
        o = dp_mesh(f"{tag}:{n}", parts_)
        o.data.materials.append(art)
        out[n] = o
    # the callus: outside the shaft, inside the cavity and in the gap, one object; shape keys "grow" and "remodel"
    L, bulge, fill = 0.017, 0.0058, 0.92

    def ext(Lh, bg):
        def pos(th, s, q):
            d = 2 * s - 1
            zc = dp_crack_z(th, 1.0)
            z = zc + d * Lh
            bump = math.cos(math.pi * d / 2) ** 2
            rb = DP_PROF.r_of(z) * dp_rmul(th, z)
            lump = 1 + 0.22 * math.sin(th * 7 + z * 500) * math.sin(th * 3 - z * 230)
            r = rb - 0.0002 + (0.001 + bg * bump * lump) * q
            return (r * math.cos(th), r * math.sin(th), z)
        return pos

    def inner(Lh, fl):
        def pos(th, s, q):
            d = 2 * s - 1
            z = dp_crack_z(th, 0.0) + d * Lh
            bump = math.cos(math.pi * d / 2) ** 2
            ri = DP_PROF.r_of(z) - dp_wall(z)
            r = ri * (1 - fl * bump) + (ri + 0.0002 - ri * (1 - fl * bump)) * q
            return (r * math.cos(th), r * math.sin(th), z)
        return pos

    def gap(g):
        def pos(th, s, q):
            ri = DP_PROF.r_of(0.0) - dp_wall(0.0)
            r = ri - 0.0001 + (DP_PROF.r_of(0.0) * dp_rmul(th, 0.0) - ri + 0.0002) * q
            zc = dp_crack_z(th, q)
            return (r * math.cos(th), r * math.sin(th), zc - 0.0001 + (g + 0.0002) * s)
        return pos
    th_c = (DP_TH0 - 0.026, DP_TH1 + 0.026)
    dn = lambda t, s, q: abs(2 * s - 1)  # noqa: E731
    callus = dp_solid_obj(f"{tag}:Callus", [
        dp_solid_data(150, 60, 4, [ext(0.0018, 0.0), ("grow", ext(L, bulge), None), ("remodel", ext(L, 0.0), "grow")],
                      (0, 0, 1, 1, 0, 0), th_c, {"dn": dn}),
        dp_solid_data(110, 50, 4, [inner(0.0018, 0.03), ("grow", inner(L * 0.8, fill), None),
                                   ("remodel", inner(L * 0.8, 0.0), "grow")], (0, 0, 1, 1, 0, 0), th_c, {"dn": dn}),
        dp_solid_data(150, 4, 6, [gap(DP_GAP), ("grow", gap(DP_GAP), None), ("remodel", gap(0.0), "grow")],
                      (0, 0, 1, 1, 0, 0), th_c, {"dn": lambda t, s, q: 0.0})])
    for m in dp_callus_mats(f"{tag}:callus"):
        callus.data.materials.append(m)
    out["Callus"] = callus
    # the crack: across the first cut face, around the shaft, back across the other cut face
    line = [Vector((r_ * math.cos(DP_TH0), r_ * math.sin(DP_TH0), dp_crack_z(DP_TH0, (r_ - DP_RI) / (DP_SHAFT - DP_RI))))
            for r_ in [DP_RI + (DP_SHAFT + 0.0007 - DP_RI) * i / 20 for i in range(21)]]
    line += [on_bone(DP_TH0 + (DP_TH1 - DP_TH0) * i / 600, dp_crack_z(DP_TH0 + (DP_TH1 - DP_TH0) * i / 600), 0.0007)
             for i in range(601)]
    line += [Vector((r_ * math.cos(DP_TH1), r_ * math.sin(DP_TH1), dp_crack_z(DP_TH1, (r_ - DP_RI) / (DP_SHAFT - DP_RI))))
             for r_ in [DP_SHAFT + 0.0007 - (DP_SHAFT + 0.0007 - DP_RI) * i / 20 for i in range(21)]]
    crack = dp_mesh(f"{tag}:Crack", [dp_tube("c", line, lambda u: 0.00032, seg=8)])
    crack.data.materials.append(dp_crack_mat(f"{tag}:crack"))
    crack.visible_shadow = False
    out["Crack"] = crack
    return out


DP_PROF, DP_SC = None, 1.0
DP_RI = DP_SHAFT - DP_WALL


# --- the ACL (fmt-types-159)
def dp_acl_build(sh, ac, tag, name="ACL fibres"):
    """The atlas ACL redrawn as fibres in fascicles; returns (object, per-fibre data, groups, centre line)."""
    src = sh.parts[ac["part"]]
    fem, tib = sh.parts[ac["femur"]], sh.parts[ac["tibia"]]

    def tree(o):
        t_ = kdtree.KDTree(len(o.data.vertices))
        for i, v in enumerate(o.data.vertices):
            t_.insert(v.co, i)
        t_.balance()
        return t_
    tf, tt = tree(fem), tree(tib)
    vs = [v.co.copy() for v in src.data.vertices]
    df, dt = [tf.find(v)[2] for v in vs], [tt.find(v)[2] for v in vs]
    foot_f = [v for v, d in zip(vs, df) if d < min(df) + 0.0025]
    foot_t = [v for v, d in zip(vs, dt) if d < min(dt) + 0.0025]
    a, b = sum(foot_t, Vector()) / len(foot_t), sum(foot_f, Vector()) / len(foot_f)
    ax = (b - a).normalized()
    L = (b - a).length
    e1 = ax.cross(Vector((0, 0, 1))).normalized() if abs(ax.z) < 0.95 else ax.orthogonal().normalized()
    e2 = ax.cross(e1).normalized()
    nb = 12
    bins = [[] for _ in range(nb)]
    for v in vs:
        u = (v - a).dot(ax) / L
        bins[min(nb - 1, max(0, int(u * nb)))].append(v)
    cen, rad = [], []
    for i, bv in enumerate(bins):
        if len(bv) < 6:
            cen.append(None)
            rad.append(None)
            continue
        c = sum(bv, Vector()) / len(bv)
        xs = [((v - c).dot(e1), (v - c).dot(e2)) for v in bv]
        sxx = sum(x * x for x, _ in xs) / len(xs)
        syy = sum(y * y for _, y in xs) / len(xs)
        sxy = sum(x * y for x, y in xs) / len(xs)
        tr, det = sxx + syy, sxx * syy - sxy * sxy
        l1 = tr / 2 + math.sqrt(max(0.0, tr * tr / 4 - det))
        l2 = max(1e-10, tr - l1)
        ang = 0.5 * math.atan2(2 * sxy, sxx - syy)
        cen.append(c)
        rad.append((1.3 * math.sqrt(l1), 1.3 * math.sqrt(l2), ang))
    good = [i for i in range(nb) if cen[i] is not None]
    for i in range(nb):
        if cen[i] is None:
            j = min(good, key=lambda g: abs(g - i))
            cen[i], rad[i] = cen[j], rad[j]
    us = [(i + 0.5) / nb for i in range(nb)]

    def smooth_list(xs):
        return [sum(xs[max(0, i - 1): i + 2], type(xs[0])() if not isinstance(xs[0], float) else 0.0) /
                len(xs[max(0, i - 1): i + 2]) for i in range(len(xs))]
    cen = smooth_list(cen)
    r1 = smooth_list([r[0] for r in rad])
    r2 = smooth_list([r[1] for r in rad])
    angs = smooth_list([r[2] for r in rad])
    cp = [a + (cen[0] - a) * 0.0 - ax * 0.0015] + cen + [b + ax * 0.0015]  # dig into both bones
    up = [-0.06] + us + [1.06]
    r1 = [r1[0] * 1.15] + r1 + [r1[-1] * 1.15]
    r2 = [r2[0] * 1.15] + r2 + [r2[-1] * 1.15]
    angs = [angs[0]] + angs + [angs[-1]]

    def interp(xs, u):
        if u <= up[0]:
            return xs[0]
        for i in range(len(up) - 1):
            if u <= up[i + 1]:
                f = smooth((u - up[i]) / (up[i + 1] - up[i]))
                return xs[i] + (xs[i + 1] - xs[i]) * f
        return xs[-1]
    rng = random.Random(ac.get("seed", 4))
    nf, per = ac.get("fascicles", 10), ac.get("per", 18)
    golden = math.pi * (3 - math.sqrt(5))
    fibres = []
    for f in range(nf):
        rr = 0.62 * math.sqrt((f + 0.5) / nf)
        fa, fb = rr * math.cos(f * golden), rr * math.sin(f * golden)
        for p in range(per):
            pr = 0.24 * math.sqrt((p + 0.5) / per)
            fibres.append((f, fa + pr * math.cos(p * golden + f), fb + pr * math.sin(p * golden + f)))
    twist = math.radians(ac.get("twist", 80))
    amp, lam = ac.get("crimp", [0.00012, 0.0018])
    r_f = ac.get("r", 0.00026)
    tr = ac.get("tear") or {}
    groups = tr.get("groups") or [None]
    ng = len(groups)
    t_at = tr.get("at", [0.38, 0.62])
    data = []
    parts_geo = []
    snaps = [g for g in range(ng) if groups[g] is not None]
    keys = {"taut": [], **{f"snap{g}": [] for g in snaps}}
    weights = []
    N = 110
    for fi, (fasc, fa, fb) in enumerate(fibres):
        g = min(ng - 1, int(ng * fasc / nf))
        ut = rng.uniform(*t_at)
        ph = rng.uniform(0, 6.28)
        cdir = rng.uniform(0, 6.28)
        splay = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized()

        def centre(u, crimp, fa=fa, fb=fb, ph=ph, cdir=cdir):
            c = interp(cp, u)
            phi = twist * (u - 0.5)
            x, y = fa * math.cos(phi) - fb * math.sin(phi), fa * math.sin(phi) + fb * math.cos(phi)
            an = interp(angs, u)
            ex = e1 * math.cos(an) + e2 * math.sin(an)
            ey = -e1 * math.sin(an) + e2 * math.cos(an)
            p = c + ex * (x * interp(r1, u)) + ey * (y * interp(r2, u))
            w = crimp * amp * math.sin(2 * math.pi * u * L / lam + ph)
            return p + (ex * math.cos(cdir) + ey * math.sin(cdir)) * w
        for half in (0, 1):
            u0, u1 = (-0.06, ut) if half == 0 else (ut, 1.06)
            us_ = [u0 + (u1 - u0) * i / (N // 2) for i in range(N // 2 + 1)]
            rest = [centre(u, 1.0) for u in us_]
            taut = [centre(u, 0.0) for u in us_]
            snap = []
            for u in us_:  # recoil toward its own bone, the torn end splaying and curling (a mop end)
                anchor = -0.06 if half == 0 else 1.06
                u2 = anchor + (u - anchor) * 0.74
                tip = (1 - abs(u - ut) / abs(anchor - ut)) ** 2
                pnt = centre(u2, 0.0) + splay * (0.0016 * tip) + (ax.cross(splay)).normalized() * 0.0009 * tip * math.sin(u * 60 + ph)
                snap.append(pnt)
            rad_f = lambda u, ut=ut, half=half: r_f * (0.85 + 0.15 * math.sin(u * 31 + fi))  # noqa: E731
            co, faces, uv = dp_tube("f", rest, lambda s: rad_f(s), seg=7)
            uvx = lambda s, u0=u0, u1=u1: u0 + (u1 - u0) * s  # noqa: E731
            uv = [tuple((uvx(x), abs(uvx(x) - ut)) for x, _ in f) for f in uv]
            parts_geo.append((co, faces, uv))
            for kname, line in (("taut", taut), *((f"snap{gg}", snap if gg == g else taut) for gg in snaps)):
                c2, _, _ = dp_tube("f", line, lambda s: rad_f(s), seg=7)
                keys[kname].append(c2)
            for i_ in range(len(co)):
                ring = min(len(us_) - 1, i_ // 7) if i_ < len(us_) * 7 else (0 if i_ == len(us_) * 7 else len(us_) - 1)
                weights.append(smooth(min(1.0, max(0.0, us_[ring]))))
            data.append((fi, g, half))
    o = dp_mesh(f"{tag}:{name}", parts_geo)
    o.shape_key_add(name="Basis", from_mix=False)
    sks = {}
    for kname in ["taut"] + [f"snap{g}" for g in snaps]:
        sk = o.shape_key_add(name=kname, from_mix=False)
        sk.data.foreach_set("co", [c for chunk in keys[kname] for v in chunk for c in v])
        if kname != "taut":
            sk.relative_key = sks["taut"]
        sks[kname] = sk
    vg = o.vertex_groups.new(name="T")
    for i, w in enumerate(weights):
        vg.add([i], 1.0 - w, "REPLACE")  # "T" holds the FEMUR's share: hooks below give the tibia the rest
    return o, sks, (a, b, ax, cp, up, r1, r2, interp), weights


def dp_cartilage_attr(sh, n, facing, reach=0.0055):
    """Point attribute "cart" on part n: 1 where it faces one of the facing parts within reach (articular cartilage)."""
    o = sh.parts[n]
    trees = []
    for f in facing:
        if f in sh.parts:
            t_ = kdtree.KDTree(len(sh.parts[f].data.vertices))
            for i, v in enumerate(sh.parts[f].data.vertices):
                t_.insert(v.co, i)
            t_.balance()
            trees.append(t_)
    vals = []
    for v in o.data.vertices:
        d = min((t_.find(v.co)[2] for t_ in trees), default=1.0)
        vals.append(smooth(1 - (d - 0.0015) / reach))
    at = o.data.attributes.get("cart") or o.data.attributes.new("cart", "FLOAT", "POINT")
    at.data.foreach_set("value", vals)


_deep_init, _deep_visible, _deep_pose, _deep_all = Show.__init__, Show.visible, Show.pose, Show.all_objects


def _dinit(self, name, s, tag):
    global DP_PROF, DP_SC
    _deep_init(self, name, s, tag)
    dp = s.get("deep")
    self.deep = None
    if not dp:
        return
    DP_SC = self.scale
    T = self.organ.T
    keys = lambda ks: sorted([[T(k[0])] + list(k[1:]) for k in ks], key=lambda k: k[0])  # noqa: E731
    D = {"objs": [], "show": [], "mats": {}, "sk": [], "vals": []}
    self.deep = D
    for n, facing in dp.get("bones", {}).items():
        if n in self.parts:
            dp_cartilage_attr(self, n, facing)
            m = dp_bone_mat(f"{tag}:{n}:dp")
            self.parts[n].data.materials.clear()
            self.parts[n].data.materials.append(m)
            self.mats[n] = m
    for n, kind in dp.get("soft", {}).items():
        if n in self.parts:
            m = dp_glossy(f"{tag}:{n}:dp", (0.62, 0.66, 0.68), (0.50, 0.54, 0.58), 0.45, 0.24, 0.8, 700.0) if kind == "meniscus" \
                else dp_glossy(f"{tag}:{n}:dp", (0.90, 0.86, 0.76), (0.76, 0.70, 0.60), 0.3, 0.3, 0.6, 900.0, stripes=1400.0)
            self.parts[n].data.materials.clear()
            self.parts[n].data.materials.append(m)
            self.mats[n] = m
    if dp.get("bone"):
        bs = dp["bone"]
        if DP_PROF is None:
            DP_PROF = DpProfile()
        built = dp_bone_build(self, bs, tag)
        for n, o in built.items():
            g = self.group_of.get(n, 0)
            self.attach(o, g)
            self.parts[n] = o
            self.mats[n] = o.data.materials[0]
            self.group_of[n] = g
            D["objs"].append(o)
        for n, ks in bs.get("show", {}).items():
            if n in built:
                D["show"].append((built[n], keys(ks)))
        cal = built["Callus"]
        kb = cal.data.shape_keys.key_blocks
        D["sk"] += [(kb["grow"], keys(bs.get("grow", [[0, 0]]))), (kb["remodel"], keys(bs.get("remodel", [[0, 0]])))]
        D["vals"] += [(m, "ST", keys(bs.get("stage", [[0, 0]]))) for m in cal.data.materials]
        cm = built["Crack"].data.materials[0]
        D["vals"] += [(cm, "P", keys(bs.get("crack", [[0, 0]]))), (cm, "E", keys(bs.get("crack_glow", [[0, 6]])))]
        vm = built["Vessels"].data.materials[0]
        D["vals"].append((vm, "BL", keys(bs.get("bleed", [[0, 0]]))))
    for key_, name_ in (("acl", "ACL fibres"), ("pcl", "PCL fibres")):  # the PCL: the same fibres, never torn
        if not dp.get(key_):
            continue
        ac = dp[key_]
        o, sks, geo, _ = dp_acl_build(self, ac, tag, name_)
        D["show"].append((self.parts[ac["part"]], [[0.0, 0.0]]))  # the atlas ligament itself never shows
        g_t = self.group_of.get(ac["tibia"], 0)
        self.attach(o, 0)
        if g_t:  # the tibial ends ride the tibia's group: a hook with the femur's share taken out
            vg = o.vertex_groups["T"]
            vt = o.vertex_groups.new(name="Tib")
            for v in o.data.vertices:
                w = 1.0 - vg.weight(v.index)
                vt.add([v.index], w, "REPLACE")
            e = bpy.data.objects.new(o.name + ":hook", None)
            scene.collection.objects.link(e)
            e.parent = self.groups[g_t]
            e.matrix_parent_inverse = self.inverse(g_t)
            hm = o.modifiers.new("hookT", "HOOK")
            hm.object, hm.vertex_group, hm.falloff_type = e, "Tib", "NONE"
            bpy.context.view_layer.update()
            hm.matrix_inverse = e.matrix_world.inverted() @ o.matrix_world
        groups = (ac.get("tear") or {}).get("groups") or [None]
        ms = [dp_fibre_mat(f"{tag}:{key_}{g}") for g in range(len(groups))]
        for m in ms:
            o.data.materials.append(m)
        # each fibre's faces take its tear group's material
        nper = len(o.data.polygons) // max(1, 2 * ac.get("fascicles", 10) * ac.get("per", 18))
        ng = len(groups)
        nf = ac.get("fascicles", 10)
        per = ac.get("per", 18)
        mi = []
        for fi in range(nf * per):
            fasc = fi // per
            g = min(ng - 1, int(ng * fasc / nf))
            mi += [g] * (2 * nper)
        o.data.polygons.foreach_set("material_index", mi[:len(o.data.polygons)])
        self.parts[name_] = o
        self.mats[name_] = ms[0]
        D["objs"].append(o)
        D["show"].append((o, keys(ac.get("show", [[0, 1]]))))
        load = keys(ac.get("load", [[0, 0]]))
        D["sk"].append((sks["taut"], [[t, min(1.0, v * 1.6)] for t, v in load]))
        for g, t0 in enumerate(groups):
            if t0 is None:
                D["vals"].append((ms[g], "S", [[t, v * 0.0] for t, v in load]))
                continue
            tg = T(t0)
            D["sk"].append((sks[f"snap{g}"], [[tg - 0.01, 0.0], [tg + 0.12, 1.0]]))
            D["vals"].append((ms[g], "S", [[t, v] for t, v in load if t < tg] + [[tg, curve(load, tg)], [tg + 0.25, 0.0]]))
            D["vals"].append((ms[g], "R", [[tg, 0.0], [tg + 0.4, 0.8]]))
        if ac.get("graft"):
            gr = ac["graft"]
            a, b, ax, cp, up, r1, r2, interp = geo
            Lg = (b - a).length

            def gline(u):  # straight from one footprint to the other (a graft is pulled taut through bone tunnels)
                return a + (b - a) * u
            line = [gline(u) for u in [-0.25 + 1.5 * i / 80 for i in range(81)]]
            rg = gr.get("r", 0.0034)
            gobj = dp_mesh(f"{tag}:Graft", [dp_tube("g", line, lambda u: rg * (1.0 - 0.06 * math.sin(math.pi * u)), seg=28)])
            gm = dp_reveal_mat(f"{tag}:graft", (0.92, 0.88, 0.80), (0.80, 0.74, 0.64))
            gobj.data.materials.append(gm)
            self.attach(gobj, 0)
            self.parts["Graft"] = gobj
            self.mats["Graft"] = gm
            D["objs"].append(gobj)
            sk_ = keys(gr["show"])
            D["show"].append((gobj, [[t, 1.0 if v > 0.001 else 0.0] for t, v in sk_]))
            D["vals"] += [(gm, "P", sk_), (gm, "G", keys(gr.get("glow", [[0, 0.0]])))]


def _dvisible(self, t_event):
    out = _deep_visible(self, t_event)
    D = getattr(self, "deep", None)
    if not D:
        return out
    hide = {id(o) for o, ks in D["show"] if curve(ks, t_event) < 0.5}
    extra = [o for o in D["objs"] if o not in out]
    return [o for o in out + extra if id(o) not in hide]


def _dall(self):
    D = getattr(self, "deep", None)
    base = _deep_all(self)
    return base + [o for o in D["objs"] if o not in base] if D else base


def _dpose(self, t_event, k=None):
    _deep_pose(self, t_event, k)
    D = getattr(self, "deep", None)
    if not D:
        return
    for sk, ks in D["sk"]:
        v = min(1.0, max(0.0, mx_pchip(ks, t_event)))
        sk.value = v
        if k is not None:
            kf(sk.id_data, f'key_blocks["{sk.name}"].value', 0, k, v)
    for m, node, ks in D["vals"]:
        dp_key(m, node, k, max(0.0, mx_pchip(ks, t_event)))


Show.__init__, Show.visible, Show.pose, Show.all_objects = _dinit, _dvisible, _dpose, _dall
# --- end deep

# --- macro (Dec 21, fmt-types-144 rebuilt after Yashas's review: "the modeling is very subpar... you can barely tell
# it's an eye... as detailed and as visually stimulating as possible"). A show's opt-in "macro" block draws close-up
# anatomy in detail (all procedural shaders, no image files) and flies a free camera through it ("flycam" below):
#   "eye": {"centre", "r", "gaze", "up", "iris": [[r, g, b] by the pupil, [r, g, b] outside], "pupil": m}   a
#           real-looking eye in body coordinates: a wet sclera with faint red vessels and a dark limbal ring, a clear
#           cornea dome (IOR 1.376) with sharp highlights, a fibred iris with crypts and a collarette, the black pupil,
#           the lens behind it, a tear film
#   "face": {"centre", "lid", "upper", "lower", "face_y", "brow", "crease", "cheek", "nose", "nose_x", "temple"}
#           one seamless procedural skin around the eye ("Face skin", mx_face), its lids hugging the eye
#   "blink": {"parts", "times": [t], "centre", "split", "upper", "lower", "angle", ...}   the eyelid skin (and lashes)
#           closes over the eye and opens at each time (mx_blink; "upper_margin"/"lower_margin" follow the margins)
#   "skin": {"parts": [names]} the atlas skin around it, "tissue": {part: kind}   detailed materials (MACRO_KINDS)
#   "fades": [{"parts": [names], "keys": [[t, alpha]]}]   x-ray windows: a part (atlas or drawn) turns see-through,
#           rim first, while alpha < 1 (a blended twin swaps in for it)
#   "paths": {name: [[x, y, z], ...]}   smooth centre lines (drops, trains, lumens and the camera's rides use them)
#   "lumens": [{"name", "path", "r": [r at each path point], "wall": m, "kind", "outside", "folds", "show": [[t, 0/1]],
#           "glow": [[t, g]], "holes": [[x, y, z, r]]}]   hollow tubes the camera can ride inside: a wet, folded
#           lining inside, smooth tissue outside, openings cut in the wall where another tube comes in
#   "menisci": [{"name", "path", "r": [r per point]}]   the tear film's wet bead along a lid margin
#   "bumps": [{"name", "at", "size", "axis", "kind", "hole": r, "inside": true, "show": [[t, 0/1]]}]   small mounds
#           (the caruncle, the papillae with their puncta), or with "inside" a closed shell seen only from within
#   "lashes": {"centre", "r", "upper": [[az, el]], "lower": [[az, el]], "n": [up, low], "len": [up, low]}   eyelashes
#           ("Lashes", blinks with the lid when named in "blink")
#   "drops": [{"name", "path", "at": [[t, s]], "size": m, "grow": [[t, f]], "light": W}]   a clear water drop moved
#           along a path (s: metres along it, eased with no stops), a soft light inside it lighting the walls around it
#   "trains": [{"name", "path", "n", "v": m/s, "size", "show": [[t, f]]}]   many drops streaming along a path
#   "lights": [{"type", "at": [x, y, z], "aim", "power": W, "rgb", "size", "diffuse", "keys": [[t, f]]}]   extra lights
#           (body coordinates); "diffuse": 0 lights nothing, only its reflection shows (the eye's catchlight)
# Times are the organ block's ("L2+0.5"). anatomy/types.py leaves this block (and "flycam", "flylens") out of the 3D cache
# key when no show has "macro".
MACRO_KINDS = {  # base colour (linear), second colour, subsurface, roughness, coat, subsurface radius (body m)
    "skin": ((0.56, 0.33, 0.24), (0.60, 0.27, 0.20), 1.0, 0.44, 0.12, 0.0016),
    "lid": ((0.55, 0.32, 0.235), (0.60, 0.27, 0.205), 1.0, 0.40, 0.15, 0.0012),
    "margin": ((0.66, 0.33, 0.29), (0.56, 0.22, 0.21), 0.8, 0.3, 0.8, 0.0008),
    "gland": ((0.90, 0.42, 0.28), (0.66, 0.16, 0.14), 0.85, 0.26, 1.0, 0.0012),
    "duct": ((0.80, 0.36, 0.34), (0.62, 0.19, 0.21), 0.8, 0.28, 1.0, 0.0010),
    "mucosa": ((0.78, 0.26, 0.24), (0.48, 0.08, 0.09), 0.7, 0.32, 1.0, 0.0012),
    "concha": ((0.80, 0.30, 0.28), (0.52, 0.10, 0.10), 0.7, 0.30, 1.0, 0.0014),
    "bone": ((0.80, 0.70, 0.56), (0.66, 0.54, 0.40), 0.25, 0.5, 0.1, 0.0010),
    "caruncle": ((0.86, 0.38, 0.36), (0.70, 0.22, 0.22), 0.8, 0.25, 1.0, 0.0008),
    "hair": ((0.030, 0.018, 0.012), (0.012, 0.008, 0.006), 0.0, 0.35, 0.3, 0.0005),
}


def mx_node(nt, typ, **ins):
    n = nt.nodes.new(typ)
    for k, v in ins.items():
        n.inputs[k].default_value = v
    return n


def mx_math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation, n.use_clamp = op, clamp
    for i, x in enumerate((a, b)):
        if x is None:
            continue
        if isinstance(x, (int, float)):
            n.inputs[i].default_value = x
        else:
            nt.links.new(x, n.inputs[i])
    return n.outputs[0]


def mx_mix(nt, fac, a, b, blend="MIX"):
    """Colour mix: a where fac is 0, b where 1 (fac, a, b: sockets or values)."""
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type, n.blend_type = "RGBA", blend
    for sock, x in (("Factor", fac), ("A", a), ("B", b)):
        if isinstance(x, (int, float)):
            n.inputs[sock].default_value = x
        elif isinstance(x, tuple):
            n.inputs[sock].default_value = (*x[:3], 1)
        else:
            nt.links.new(x, n.inputs[sock])
    return n.outputs["Result"]


def mx_smooth(nt, x, lo, hi):
    """Smoothstep of a socket from lo to hi (lo > hi flips it)."""
    n = nt.nodes.new("ShaderNodeMapRange")
    n.interpolation_type = "SMOOTHSTEP"
    n.inputs["From Min"].default_value, n.inputs["From Max"].default_value = lo, hi
    nt.links.new(x, n.inputs["Value"])
    return n.outputs["Result"]


def mx_new(tag):
    m = bpy.data.materials.new(tag)
    m.use_nodes = True
    nt = m.node_tree
    return m, nt, nt.nodes["Principled BSDF"]


def mx_coord(nt, kind="Object", scale=(1, 1, 1)):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    if scale == (1, 1, 1):
        return tc.outputs[kind]
    mp = mx_node(nt, "ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs[kind], mp.inputs["Vector"])
    return mp.outputs[0]


def mx_glow_input(nt, b, rgb=(0.35, 0.65, 1.0)):
    """A keyed emission wash (Value "G"): the drain lighting up as tears pass."""
    g = nt.nodes.new("ShaderNodeValue")
    g.name = g.label = "G"
    g.outputs[0].default_value = 0.0
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    nt.links.new(g.outputs[0], b.inputs["Emission Strength"])


def mx_tissue(tag, kind, sc, uv_folds=0):
    """Wet living tissue in detail: two-tone colour that darkens in the creases, subsurface glow, a clear wet coat with
    sharp highlights, small bumps (lobules for the gland, pores for the skin, folds along a lumen's lining)."""
    rgb, rgb2, sss, rough, coat, rad = MACRO_KINDS[kind]
    m, nt, b = mx_new(tag)
    co = mx_coord(nt)
    big = mx_node(nt, "ShaderNodeTexNoise", Scale=160.0, Detail=4.0, Roughness=0.55)
    nt.links.new(co, big.inputs["Vector"])
    fine = mx_node(nt, "ShaderNodeTexNoise", Scale=1400.0, Detail=6.0, Roughness=0.6)
    nt.links.new(co, fine.inputs["Vector"])
    height = mx_math(nt, "MULTIPLY", fine.outputs["Fac"], 0.5)
    crease = None
    if kind == "gland":  # lobules: rounded cells with creases between them
        vor = mx_node(nt, "ShaderNodeTexVoronoi", Scale=650.0, Randomness=0.9)
        nt.links.new(co, vor.inputs["Vector"])
        lob = mx_math(nt, "SUBTRACT", 1.0, mx_math(nt, "POWER", vor.outputs["Distance"], 2.0))
        crease = mx_smooth(nt, vor.outputs["Distance"], 0.55, 0.95)
        height = mx_math(nt, "ADD", mx_math(nt, "MULTIPLY", lob, 1.2), height)
    elif kind in ("skin", "lid"):  # pores and a fine crease pattern
        vor = mx_node(nt, "ShaderNodeTexVoronoi", Scale=2600.0)
        nt.links.new(co, vor.inputs["Vector"])
        pore = mx_smooth(nt, vor.outputs["Distance"], 0.28, 0.0)
        wr = mx_node(nt, "ShaderNodeTexWave", Scale=420.0, Distortion=6.0, **{"Detail": 3.0})
        nt.links.new(co, wr.inputs["Vector"])
        height = mx_math(nt, "SUBTRACT", height, mx_math(nt, "ADD", mx_math(nt, "MULTIPLY", pore, 0.18),
                                                         mx_math(nt, "MULTIPLY", wr.outputs["Fac"], 0.10)))
        crease = mx_math(nt, "MULTIPLY", pore, 0.25)
    if uv_folds:  # a lumen's lining: soft folds along it, a few rings across, from its UVs (u around, v along in mm)
        uv = mx_coord(nt, "UV")
        sep = nt.nodes.new("ShaderNodeSeparateXYZ")
        nt.links.new(uv, sep.inputs[0])
        wob = mx_node(nt, "ShaderNodeTexNoise", Scale=3.0, Detail=2.0)
        nt.links.new(uv, wob.inputs["Vector"])
        ang = mx_math(nt, "ADD", mx_math(nt, "MULTIPLY", sep.outputs["X"], 2 * math.pi * uv_folds),
                      mx_math(nt, "MULTIPLY", wob.outputs["Fac"], 2.5))
        fold = mx_math(nt, "MULTIPLY", mx_math(nt, "ADD", mx_math(nt, "SINE", ang), 1.0), 0.5)
        ring = mx_math(nt, "MULTIPLY", mx_math(nt, "ADD", mx_math(nt, "SINE", mx_math(nt, "MULTIPLY", sep.outputs["Y"], 2.2)), 1.0), 0.5)
        height = mx_math(nt, "ADD", height, mx_math(nt, "ADD", mx_math(nt, "MULTIPLY", fold, 1.4), mx_math(nt, "MULTIPLY", ring, 0.35)))
        crease = mx_smooth(nt, fold, 0.35, 0.0)
    col = mx_mix(nt, big.outputs["Fac"], rgb, rgb2)
    col = mx_mix(nt, mx_smooth(nt, big.outputs["Fac"], 0.35, 0.7), rgb, col)
    if crease is not None:
        col = mx_mix(nt, mx_math(nt, "MULTIPLY", crease, 0.55), col, tuple(x * 0.45 for x in rgb2))
    ao = mx_node(nt, "ShaderNodeAmbientOcclusion", Distance=0.004)
    nt.links.new(col, ao.inputs["Color"])
    col = mx_mix(nt, mx_math(nt, "POWER", ao.outputs["AO"], 1.5), mx_mix(nt, 0.55, col, (0, 0, 0)), col)
    nt.links.new(col, b.inputs["Base Color"])
    bump = mx_node(nt, "ShaderNodeBump", Strength=0.55 if kind in ("skin", "lid") else 0.5,
                   Distance=0.00012 * sc if kind in ("skin", "lid") else 0.00025 * sc)
    nt.links.new(height, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = rough
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.35, 0.2)
    b.inputs["Subsurface Scale"].default_value = rad * sc
    b.inputs["Specular IOR Level"].default_value = 0.5 if kind in ("skin", "lid", "bone") else 0.62
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.035 if coat > 0.5 else 0.3
    nt.links.new(bump.outputs["Normal"], b.inputs["Coat Normal"])
    if kind in ("skin", "lid"):
        b.inputs["Sheen Weight"].default_value = 0.2
        b.inputs["Sheen Tint"].default_value = (1.0, 0.85, 0.75, 1)
    if kind in ("gland", "duct", "mucosa", "concha"):
        mx_glow_input(nt, b, (1.0, 0.62, 0.32) if kind == "gland" else (0.35, 0.65, 1.0))
    return m


def mx_ghost(m, tag):
    """The see-through twin of a material (an x-ray window): Value "A" is how solid it is; the rim stays more solid
    than the middle, so the shape still reads; blended, front faces only."""
    g = m.copy()
    g.name = tag
    nt = g.node_tree
    b = nt.nodes["Principled BSDF"]
    a = nt.nodes.new("ShaderNodeValue")
    a.name = a.label = "A"
    a.outputs[0].default_value = 1.0
    lw = mx_node(nt, "ShaderNodeLayerWeight", Blend=0.4)
    rim = mx_math(nt, "POWER", lw.outputs["Facing"], 1.6)
    alpha = mx_math(nt, "ADD", a.outputs[0], mx_math(nt, "MULTIPLY", mx_math(nt, "SUBTRACT", 1.0, a.outputs[0]),
                                                      mx_math(nt, "MULTIPLY", rim, 0.4)), clamp=True)
    nt.links.new(alpha, b.inputs["Alpha"])
    g.surface_render_method = "BLENDED"
    g.use_transparency_overlap = False
    g.use_backface_culling = True
    return g


# --- the eye
def mx_sclera(tag, R, z_limbus):
    """The white: warm ivory, pinker toward the back and the corners, faint branching vessels that fade out toward the
    cornea, a soft grey-blue limbal shadow at the cornea's edge, a wet coat (the tear film)."""
    m, nt, b = mx_new(tag)
    co = mx_coord(nt)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co, sep.inputs[0])
    zr = mx_math(nt, "DIVIDE", sep.outputs["Z"], R)  # 1 at the front pole
    # vessels: the edges of a noise-warped Voronoi, two sizes, thin
    warp = mx_node(nt, "ShaderNodeTexNoise", Scale=90.0, Detail=3.0)
    nt.links.new(co, warp.inputs["Vector"])
    wv = nt.nodes.new("ShaderNodeVectorMath")
    wv.operation = "MULTIPLY_ADD"
    nt.links.new(warp.outputs["Color"], wv.inputs[0])
    wv.inputs[1].default_value = (0.004, 0.004, 0.004)
    nt.links.new(co, wv.inputs[2])
    lines = None
    for scale, w, gain in ((180.0, 0.035, 1.0), (520.0, 0.05, 0.6)):
        v = mx_node(nt, "ShaderNodeTexVoronoi", Scale=scale)
        v.feature = "DISTANCE_TO_EDGE"
        nt.links.new(wv.outputs[0], v.inputs["Vector"])
        ln = mx_math(nt, "MULTIPLY", mx_smooth(nt, v.outputs["Distance"], w, 0.0), gain)
        lines = ln if lines is None else mx_math(nt, "MAXIMUM", lines, ln)
    mask = mx_smooth(nt, zr, 0.78, 0.25)  # none near the cornea, most toward the equator and the corners
    side = mx_smooth(nt, mx_math(nt, "ABSOLUTE", mx_math(nt, "DIVIDE", sep.outputs["X"], R)), 0.2, 0.85)
    ves = mx_math(nt, "MULTIPLY", lines, mx_math(nt, "MULTIPLY", mask, mx_math(nt, "ADD", 0.35, mx_math(nt, "MULTIPLY", side, 0.65))))
    ves = mx_math(nt, "MULTIPLY", ves, 0.85, clamp=True)
    base = mx_mix(nt, mx_smooth(nt, zr, 0.6, -0.2), (0.80, 0.74, 0.68), (0.78, 0.55, 0.48))
    blot = mx_node(nt, "ShaderNodeTexNoise", Scale=60.0, Detail=2.0)
    nt.links.new(co, blot.inputs["Vector"])
    base = mx_mix(nt, mx_math(nt, "MULTIPLY", mx_math(nt, "MULTIPLY", blot.outputs["Fac"], mask), 0.45), base, (0.80, 0.52, 0.44))
    col = mx_mix(nt, ves, base, (0.50, 0.035, 0.03))
    lim = mx_smooth(nt, sep.outputs["Z"], z_limbus - 0.0011 * R / 0.012, z_limbus)  # the limbal shadow
    col = mx_mix(nt, mx_math(nt, "MULTIPLY", lim, 0.55), col, (0.22, 0.26, 0.30))
    nt.links.new(col, b.inputs["Base Color"])
    bump = mx_node(nt, "ShaderNodeBump", Strength=0.15, Distance=0.0002)
    nt.links.new(ves, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.32
    b.inputs["Subsurface Weight"].default_value = 0.45
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.5, 0.35)
    b.inputs["Subsurface Scale"].default_value = 0.0015
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.02
    b.inputs["Coat IOR"].default_value = 1.336
    b.inputs["Specular IOR Level"].default_value = 0.55
    return m


def mx_iris(tag, r_in, r_out, inner, outer):
    """The iris, flat in its own x-y: fibres running out from the pupil (noise stretched around it), a warm ring by the
    pupil and a cooler outside, the bright collarette, dark crypts, a dark ruff at the pupil, a near-black limbal ring."""
    m, nt, b = mx_new(tag)
    co = mx_coord(nt)
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co, sep.inputs[0])
    rr = nt.nodes.new("ShaderNodeVectorMath")
    rr.operation = "LENGTH"
    flat = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(sep.outputs["X"], flat.inputs["X"])
    nt.links.new(sep.outputs["Y"], flat.inputs["Y"])
    nt.links.new(flat.outputs[0], rr.inputs[0])
    r = rr.outputs["Value"]
    u = mx_math(nt, "DIVIDE", mx_math(nt, "SUBTRACT", r, r_in), r_out - r_in)  # 0 at the pupil, 1 at the edge
    dirn = nt.nodes.new("ShaderNodeVectorMath")
    dirn.operation = "NORMALIZE"
    nt.links.new(flat.outputs[0], dirn.inputs[0])
    fib_v = nt.nodes.new("ShaderNodeCombineXYZ")  # direction (fast around) + radius (slow out): radial streaks
    sd = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(dirn.outputs[0], sd.inputs[0])
    nt.links.new(mx_math(nt, "MULTIPLY", sd.outputs["X"], 26.0), fib_v.inputs["X"])
    nt.links.new(mx_math(nt, "MULTIPLY", sd.outputs["Y"], 26.0), fib_v.inputs["Y"])
    nt.links.new(mx_math(nt, "MULTIPLY", u, 2.2), fib_v.inputs["Z"])
    fib = mx_node(nt, "ShaderNodeTexNoise", Scale=1.0, Detail=8.0, Roughness=0.62)
    nt.links.new(fib_v.outputs[0], fib.inputs["Vector"])
    fib2_v = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(mx_math(nt, "MULTIPLY", sd.outputs["X"], 70.0), fib2_v.inputs["X"])
    nt.links.new(mx_math(nt, "MULTIPLY", sd.outputs["Y"], 70.0), fib2_v.inputs["Y"])
    nt.links.new(mx_math(nt, "MULTIPLY", u, 5.0), fib2_v.inputs["Z"])
    fib2 = mx_node(nt, "ShaderNodeTexNoise", Scale=1.0, Detail=4.0)
    nt.links.new(fib2_v.outputs[0], fib2.inputs["Vector"])
    streak = mx_math(nt, "ADD", mx_math(nt, "MULTIPLY", fib.outputs["Fac"], 0.65), mx_math(nt, "MULTIPLY", fib2.outputs["Fac"], 0.35))
    streak = mx_smooth(nt, streak, 0.3, 0.72)
    # zones: warm by the pupil, the outer colour beyond the collarette
    zone = mx_smooth(nt, u, 0.28, 0.5)
    col = mx_mix(nt, zone, inner, outer)
    col = mx_mix(nt, streak, mx_mix(nt, 0.6, col, (0, 0, 0)), mx_mix(nt, 0.35, col, (1, 1, 1)))
    coll = mx_math(nt, "MULTIPLY", mx_smooth(nt, mx_math(nt, "ABSOLUTE", mx_math(nt, "SUBTRACT", u, 0.36)), 0.06, 0.0), streak)
    col = mx_mix(nt, mx_math(nt, "MULTIPLY", coll, 0.5), col, (0.75, 0.55, 0.30))
    crypt = mx_node(nt, "ShaderNodeTexVoronoi", Scale=1400.0, Randomness=1.0)
    nt.links.new(co, crypt.inputs["Vector"])
    holes = mx_math(nt, "MULTIPLY", mx_smooth(nt, crypt.outputs["Distance"], 0.32, 0.12),
                    mx_math(nt, "MULTIPLY", mx_smooth(nt, u, 0.32, 0.42), mx_smooth(nt, u, 0.85, 0.65)))
    col = mx_mix(nt, mx_math(nt, "MULTIPLY", holes, 0.75), col, (0.02, 0.015, 0.01))
    ruff = mx_smooth(nt, u, 0.06, 0.0)
    col = mx_mix(nt, ruff, col, (0.03, 0.015, 0.008))
    ring = mx_smooth(nt, u, 0.78, 1.0)  # the limbal ring
    col = mx_mix(nt, mx_math(nt, "MULTIPLY", ring, 0.92), col, (0.01, 0.015, 0.02))
    nt.links.new(col, b.inputs["Base Color"])
    h = mx_math(nt, "SUBTRACT", streak, mx_math(nt, "MULTIPLY", holes, 0.8))
    bump = mx_node(nt, "ShaderNodeBump", Strength=0.6, Distance=0.00012)
    nt.links.new(h, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.45
    b.inputs["Specular IOR Level"].default_value = 0.35
    return m


def mx_glass(tag, ior, tint=(1, 1, 1), rough=0.0, rim=None, rim_rgb=(0.6, 0.85, 1.0), thin=False):
    """Clear wet glass (the cornea, a tear drop, the lens): full transmission, raytraced refraction, sharp highlights;
    "rim": a soft glow at the outline so a drop reads against anything."""
    m, nt, b = mx_new(tag)
    b.inputs["Base Color"].default_value = (*tint, 1)
    b.inputs["Transmission Weight"].default_value = 1.0
    b.inputs["IOR"].default_value = ior
    b.inputs["Roughness"].default_value = rough
    b.inputs["Specular IOR Level"].default_value = 1.0
    if rim:
        lw = mx_node(nt, "ShaderNodeLayerWeight", Blend=0.25)
        b.inputs["Emission Color"].default_value = (*rim_rgb, 1)
        nt.links.new(mx_math(nt, "MULTIPLY", mx_math(nt, "POWER", lw.outputs["Facing"], 2.0), rim), b.inputs["Emission Strength"])
    m.use_raytrace_refraction = True
    m.thickness_mode = "SLAB" if thin else "SPHERE"
    m.surface_render_method = "DITHERED"
    return m


def mx_plain(tag, rgb, rough=0.4, emit=0.0):
    m, nt, b = mx_new(tag)
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if emit:
        b.inputs["Emission Color"].default_value = (*rgb, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m


def mx_lathe(name, prof, seg=128):
    """A surface of revolution about z: prof is [(r, z), ...] from one end to the other."""
    bm = bmesh.new()
    rows = []
    for r, z in prof:
        if r < 1e-7:
            rows.append([bm.verts.new((0, 0, z))])
            continue
        rows.append([bm.verts.new((r * math.cos(2 * math.pi * j / seg), r * math.sin(2 * math.pi * j / seg), z))
                     for j in range(seg)])
    for p, q in zip(rows, rows[1:]):
        if len(p) == 1:
            for j in range(seg):
                bm.faces.new((p[0], q[(j + 1) % seg], q[j]))
        elif len(q) == 1:
            for j in range(seg):
                bm.faces.new((p[j], p[(j + 1) % seg], q[0]))
        else:  # normals point away from the axis when the profile runs toward +z
            for j in range(seg):
                bm.faces.new((p[j], p[(j + 1) % seg], q[(j + 1) % seg], q[j]))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def mx_eye(sh, e, tag):
    """The eye's parts under one holder at its centre (z along the gaze, y up), in body metres. Returns (holder,
    {name: object}, the limbus's z)."""
    R = e.get("r", 0.012)
    k = R / 0.012
    r_l = 0.0058 * k  # the limbus
    z_l = math.sqrt(R * R - r_l * r_l)
    Rc = 0.0078 * k  # the cornea's curve
    z_c = z_l - math.sqrt(Rc * Rc - r_l * r_l)
    z_i = z_l - 0.0006 * k  # the iris's plane, just behind the limbus
    rp = e.get("pupil", 0.0016)
    holder = bpy.data.objects.new(f"{tag}:eye", None)
    scene.collection.objects.link(holder)
    sh.attach(holder, 0)
    holder.location = Vector(e["centre"])
    gz = Vector(e["gaze"]).normalized()
    gx = Vector(e.get("up", [0, 0, 1])).cross(gz).normalized()
    gy = gz.cross(gx).normalized()
    holder.rotation_euler = Matrix((gx, gy, gz)).transposed().to_euler()
    parts = {}
    n = 96
    sclera = [(R * math.sin(math.radians(a)), R * math.cos(math.radians(a))) for a in
              [180 - 180 * i / n for i in range(n + 1)] if R * math.cos(math.radians(a)) < z_l]
    sclera.append((r_l, z_l))
    parts["Sclera"] = mx_lathe(f"{tag}:Sclera", sclera, 160)
    parts["Sclera"].data.materials.append(mx_sclera(f"{tag}:Sclera", R, z_l))
    cap = [(Rc * math.sin(a), z_c + Rc * math.cos(a)) for a in
           [math.asin(r_l / Rc) * (1 - i / 40) for i in range(41)]]
    parts["Cornea"] = mx_lathe(f"{tag}:Cornea", cap, 160)
    parts["Cornea"].data.materials.append(mx_glass(f"{tag}:Cornea", 1.376, thin=True))
    parts["Cornea"].visible_shadow = False
    bulge = 0.00035 * k  # the iris rides forward on the lens at the pupil
    iris = [(rp + (r_l * 0.985 - rp) * i / 24, z_i + bulge * (1 - i / 24) ** 2) for i in range(25)]
    parts["Iris"] = mx_lathe(f"{tag}:Iris", iris[::-1], 192)
    parts["Iris"].data.materials.append(mx_iris(f"{tag}:Iris", rp, r_l * 0.985, tuple(e.get("iris", [[0.32, 0.16, 0.05], [0.10, 0.32, 0.30]])[0]),
                                                 tuple(e.get("iris", [[0.32, 0.16, 0.05], [0.10, 0.32, 0.30]])[1])))
    back = [(rp * 1.02, z_i - 0.0001 * k), (r_l * 0.99, z_i - 0.0001 * k)]
    parts["Iris back"] = mx_lathe(f"{tag}:Iris back", back, 96)
    parts["Iris back"].data.materials.append(mx_plain(f"{tag}:Iris back", (0.02, 0.012, 0.01), 0.6))
    lr, lt = 0.0046 * k, 0.0019 * k
    lens = [(lr * math.sin(math.radians(a)), z_i - lt * 1.05 + lt * math.cos(math.radians(a))) for a in range(180, -1, -6)]
    parts["Lens"] = mx_lathe(f"{tag}:Lens", lens, 96)
    parts["Lens"].data.materials.append(mx_glass(f"{tag}:Lens", 1.41, (0.95, 0.88, 0.72), 0.05))
    inside = [(R * 0.97 * math.sin(math.radians(a)), R * 0.97 * math.cos(math.radians(a))) for a in range(180, -1, -3)
              if R * 0.97 * math.cos(math.radians(a)) < z_i - 0.0012 * k]  # the dark inside, all behind the iris and lens
    inside.append((0.0, inside[-1][1]))
    parts["Inside"] = mx_lathe(f"{tag}:Inside", inside, 64)
    parts["Inside"].data.materials.append(mx_plain(f"{tag}:Inside", (0.012, 0.003, 0.003), 0.9))
    for o in parts.values():
        o.parent = holder
    return holder, parts, z_l


# --- the blink: the atlas's eyelid skin turns about the eye's centre, so the upper lid slides down over the eye
def mx_blink(sh, part, bl):
    """A "blink" shape key on an atlas part: each point of the upper lid (above "split" z, in front of the eye, near
    it) turns about the eye's horizontal axis through "centre" by up to "angle" degrees, fully at the lid's margin
    ("upper": its elevation, degrees up from the gaze) and less further up (none past "reach" degrees above it); the
    lower lid rises a little ("lower")."""
    o = sh.parts[part]
    c = Vector(bl["centre"])
    gz = Vector(bl.get("gaze", (0, -1, 0))).normalized()
    ax = Vector(bl.get("axis", (1, 0, 0))).normalized()
    up = gz.cross(ax).normalized() if gz.cross(ax).dot(Vector((0, 0, 1))) > 0 else ax.cross(gz).normalized()
    if not o.data.shape_keys:
        o.shape_key_add(name="Basis", from_mix=False)
    sk = o.shape_key_add(name="blink", from_mix=False)
    R = bl.get("r", 0.0128)
    for i, v in enumerate(o.data.vertices):
        rel = v.co - c
        if rel.length > R + bl.get("near", 0.006) or rel.dot(gz) < bl.get("front", 0.002):
            continue
        el = math.degrees(math.atan2(rel.dot(up), rel.dot(gz)))
        if bl.get("upper_margin"):  # the margins measured per azimuth; none past the corners
            az = math.degrees(math.atan2(rel.dot(gz.cross(up)) * -1, rel.dot(gz)))
            mu = mx_pchip(sorted(bl["upper_margin"]), az)
            ml = mx_pchip(sorted(bl["lower_margin"]), az)
            amin, amax = bl["upper_margin"][0][0], bl["upper_margin"][-1][0]
            taper = smooth((az - amin + 8) / 14) * smooth((amax + 10 - az) / 14)
            if el > (mu + ml) / 2:
                ang = bl["angle"] * (1.0 - smooth((el - mu) / bl.get("reach", 40))) * taper
            else:
                ang = -bl.get("rise", 0.15) * bl["angle"] * (1.0 - smooth((ml - el) / bl.get("reach", 40))) * taper
        elif v.co.z > bl["split"]:
            w = 1.0 - smooth((el - bl["upper"]) / bl.get("reach", 40))
            ang = bl["angle"] * w
        else:
            w = 1.0 - smooth((bl["lower"] - el) / bl.get("reach", 40))
            ang = -bl.get("rise", 0.15) * bl["angle"] * w
        if abs(ang) < 1e-3:
            continue
        rot = Matrix.Rotation(math.radians(ang), 3, ax if up.dot(Vector((0, 0, 1))) > 0 else -ax)
        sk.data[i].co = c + rot @ rel
    return sk


def mx_conform(o, cf):
    """Pull the skin around the eye onto a shell that hugs it ("shell" from "centre", fully within "near", none past
    "far"; the same field for every skin part, so their seams stay closed). Returns how the skin moved near a point."""
    c = Vector(cf["centre"])
    before = [v.co.copy() for v in o.data.vertices]
    for v in o.data.vertices:
        rel = v.co - c
        d = rel.length
        if d < 1e-6:
            continue
        w = 1.0 - smooth((d - cf["near"]) / max(1e-6, cf["far"] - cf["near"]))
        if w > 0:
            v.co = v.co.lerp(c + rel / d * cf["shell"], w)
    for p_ in o.data.polygons:
        p_.use_smooth = True
    tree = kdtree.KDTree(len(before))
    for i, co in enumerate(before):
        tree.insert(co, i)
    tree.balance()

    def moved(p):
        i = tree.find(p)[1]
        return p + (o.data.vertices[i].co - before[i])
    return moved


def mx_face(name, fc, seg=220, rows=90):
    """One seamless skin surface around the eye (body coordinates), built about the eye's "centre" in directions
    (az degrees toward the nose, el up): open between the lid margins ("upper"/"lower": [[az, el], ...], closed past the
    corners), the lids hugging the eye on a shell ("lid": radius), easing out into the face: a plane "face_y" in front
    of the eye, fuller under the brow ("brow" m forward), the upper lid's crease ("crease" m deep), the cheek, the side of
    the nose (no further toward it than x "nose_x"), the temple falling back. Rows are dense at the margins."""
    c = Vector(fc["centre"])
    up, lo = sorted(fc["upper"]), sorted(fc["lower"])
    a0, a1 = fc.get("az", (-86, 58))
    e0, e1 = fc.get("el", (-74, 62))
    cin, cout = up[-1][0] + fc.get("inner_corner", 9), up[0][0] - fc.get("outer_corner", 5)

    def margins(az):
        if az <= cout or az >= cin:
            m = (mx_pchip(up, min(max(az, up[0][0]), up[-1][0])) + mx_pchip(lo, min(max(az, lo[0][0]), lo[-1][0]))) / 2
            return m, m
        # the opening narrows to nothing at each corner
        w_in = smooth((cin - az) / max(1e-6, cin - up[-1][0])) if az > up[-1][0] else 1.0
        w_out = smooth((az - cout) / max(1e-6, up[0][0] - cout)) if az < up[0][0] else 1.0
        u = mx_pchip(up, min(max(az, up[0][0]), up[-1][0]))
        l_ = mx_pchip(lo, min(max(az, lo[0][0]), lo[-1][0]))
        mid = (u + l_) / 2
        w = min(w_in, w_out)
        return mid + (u - mid) * w, mid + (l_ - mid) * w

    def radius(az, el, dm, upper):
        a, e = math.radians(az), math.radians(el)
        d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        fy = fc["face_y"] - fc.get("brow", 0.0) * smooth((el - 30) / 25) + fc.get("cheek", 0.0) * smooth((-el - 40) / 30) \
            + fc.get("temple", 0.0) * smooth((-az - 55) / 30) - fc.get("nose", 0.0) * smooth((az - 25) / 30)
        r_face = (c.y - fy) / max(0.05, -d.y)
        if d.x > 1e-4:  # the side of the nose: no further than nose_x
            r_wall = (fc["nose_x"] - c.x) / d.x
            k = 0.003
            h = max(0.0, min(1.0, 0.5 + 0.5 * (r_wall - r_face) / k))
            r_face = r_wall + (r_face - r_wall) * h - k * h * (1 - h)
        r_lid = fc["lid"]
        s_ = smooth((dm - 1.0) / (24.0 if upper else 16.0))
        r = r_lid + (max(r_face, r_lid) - r_lid) * s_
        if upper:
            r -= fc.get("crease", 0.0) * math.exp(-((dm - 13.0) / 4.5) ** 2) * smooth((az - cout) / 12) * smooth((cin - az) / 12)
        return c + d * r

    verts, faces, shut = [], [], []
    for part, upper in (("upper", True), ("lower", False)):
        base = len(verts)
        for i in range(seg + 1):
            az = a0 + (a1 - a0) * i / seg
            mu, ml = margins(az)
            m = mu if upper else ml
            gap = mu - ml  # how far the lids must travel to meet (none past the corners)
            for j in range(rows + 1):
                v = (j / rows) ** 1.7
                el = m + ((e1 if upper else e0) - m) * v
                dm = abs(el - m)
                p_ = radius(az, el, dm, upper)
                verts.append(p_)
                # the blink: the lid slides along the eye (its margin all the way, less further from it), the upper
                # lid most of the way down, the lower a little up
                w = 1.0 - smooth(dm / (26.0 if upper else 14.0))
                de = -0.86 * gap * w if upper else 0.14 * gap * w
                rr = (p_ - c).length
                e2 = math.radians(el + de)
                a_ = math.radians(az)
                shut.append(c + Vector((math.sin(a_) * math.cos(e2), -math.cos(a_) * math.cos(e2), math.sin(e2))) * rr)
        for i in range(seg):
            for j in range(rows):
                a_, b_ = base + i * (rows + 1) + j, base + (i + 1) * (rows + 1) + j
                f = (a_, b_, b_ + 1, a_ + 1) if upper else (a_, a_ + 1, b_ + 1, b_)
                faces.append(f)
    # the two halves meet past the corners: weld them (the same point in both)
    key = {}
    remap = []
    for i, p_ in enumerate(verts):
        k_ = (round(p_.x, 7), round(p_.y, 7), round(p_.z, 7))
        remap.append(key.setdefault(k_, i))
    keep = sorted(set(remap))
    idx = {o_: n_ for n_, o_ in enumerate(keep)}
    faces = [tuple(idx[remap[a]] for a in f) for f in faces]
    faces = [f for f in faces if len(set(f)) == 4]
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(verts[i]) for i in keep], [], faces)
    for f in me.polygons:
        f.use_smooth = True
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    if sum((o.data.polygons[i].normal.y for i in range(0, len(o.data.polygons), 97))) > 0:  # out of the face (-y)
        o.data.flip_normals()
    o.shape_key_add(name="Basis", from_mix=False)
    sk = o.shape_key_add(name="blink", from_mix=False)
    for n_, i in enumerate(keep):
        sk.data[n_].co = shut[i]
    return o


def mx_lids(o, ld):
    """The atlas's eyelid skin made into real lids: a thickness ("thick") whose inner face and rounded margin take the
    second material (the wet pink lining)."""
    so = o.modifiers.new("lid", "SOLIDIFY")
    so.thickness, so.offset, so.use_rim, so.use_even_offset = ld.get("thick", 0.0016), -1.0, True, True
    so.material_offset, so.material_offset_rim = 1, 1
    sm = o.modifiers.new("round", "SUBSURF")
    sm.levels = sm.render_levels = 1


def mx_bump(sh, b, tag, sc):
    """A small rounded mound (the caruncle, a lacrimal papilla): an ellipsoid along "axis", with "hole" a dark opening
    on its top (a punctum)."""
    o = sac_mesh(f"{tag}:{b['name']}", b["size"], 48, 24)
    o.visible_shadow = not b.get("inside")
    o.data.materials.append(mx_tissue(f"{tag}:{b['name']}", b.get("kind", "caruncle"), sc))
    if b.get("inside"):  # seen only from within (deep tissue around a ride): normals in, the outside culled
        o.data.flip_normals()
        o.data.materials[0].use_backface_culling = True
    holder = bpy.data.objects.new(f"{tag}:{b['name']}:at", None)
    scene.collection.objects.link(holder)
    sh.attach(holder, 0)
    holder.location = Vector(b["at"])
    holder.rotation_euler = Vector(b.get("axis", (0, -1, 0))).to_track_quat("Z", "Y").to_euler()
    o.parent = holder
    objs = [o]
    if b.get("hole"):
        bm = bmesh.new()
        bmesh.ops.create_circle(bm, cap_ends=True, segments=32, radius=b["hole"])
        me = bpy.data.meshes.new(f"{tag}:{b['name']}:hole")
        bm.to_mesh(me)
        bm.free()
        h = bpy.data.objects.new(f"{tag}:{b['name']}:hole", me)
        scene.collection.objects.link(h)
        h.parent = holder
        h.location = (0, 0, b["size"][2] * 1.002)
        h.data.materials.append(mx_plain(f"{tag}:{b['name']}:hole", (0.008, 0.002, 0.002), 0.25))
        objs.append(h)
        sh.parts[f"{b['name']} hole"] = h
    return o, objs


def mx_lashes(name, ls):
    """Eyelashes along both lid margins: "upper"/"lower" are the margin as [[az, el], ...] (degrees about "centre": az
    toward the nose from straight ahead, el up), the roots on the lid's outer edge ("r"), "n" lashes each, "len"
    metres long, curving away from the eye (up for the upper lid, down for the lower), tapering to a point."""
    c = Vector(ls["centre"])
    rng = random.Random(7)
    verts, faces, shut = [], [], []

    def at(az, el, r):
        a, e = math.radians(az), math.radians(el)
        return c + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * r

    for which, sgn in (("upper", 1), ("lower", -1)):
        mg = sorted(ls[which])
        n = ls["n"][0 if sgn > 0 else 1]
        L0 = ls["len"][0 if sgn > 0 else 1]
        for i in range(n):
            az = mg[0][0] + (mg[-1][0] - mg[0][0]) * (i + rng.uniform(-0.4, 0.4)) / max(1, n - 1)
            el = mx_pchip(mg, az)
            mid = 1 - abs((az - (mg[0][0] + mg[-1][0]) / 2) / ((mg[-1][0] - mg[0][0]) / 2)) ** 2  # longer mid-lid
            L = L0 * (0.55 + 0.45 * mid) * rng.uniform(0.8, 1.05)
            root = at(az, el, ls["r"] - rng.uniform(0.0, 0.0006))
            radial = (root - c).normalized()
            upv = Vector((0, 0, sgn))
            d0 = (radial * 0.75 + upv * 0.35 + Vector((rng.uniform(-0.1, 0.1), 0, 0))).normalized()
            side = d0.cross(upv).normalized()
            if side.length < 0.5:
                side = Vector((1, 0, 0))
            nrm = side.cross(d0).normalized()
            r0 = ls.get("thick", 0.00005)
            ring0 = len(verts)
            gap = mx_pchip(sorted(ls["upper"]), az) - mx_pchip(sorted(ls["lower"]), az)
            turn = Matrix.Rotation(math.radians(0.86 * gap if sgn > 0 else -0.14 * gap), 3, Vector((1, 0, 0)))
            segs = 6
            for j in range(segs + 1):
                t = j / segs
                p_ = root + d0 * (L * t) + upv * (L * 0.45 * t * t)
                rr = r0 * (1 - 0.85 * t)
                for k_ in range(4):
                    a_ = math.pi / 2 * k_
                    q_ = p_ + (side * math.cos(a_) + nrm * math.sin(a_)) * rr
                    verts.append(q_)
                    shut.append(c + turn @ (q_ - c))  # the blink: the lash turns down with its lid
            for j in range(segs):
                for k_ in range(4):
                    a0, b0 = ring0 + j * 4 + k_, ring0 + j * 4 + (k_ + 1) % 4
                    faces.append((a0, b0, b0 + 4, a0 + 4))
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    for f in me.polygons:
        f.use_smooth = True
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    o.shape_key_add(name="Basis", from_mix=False)
    sk = o.shape_key_add(name="blink", from_mix=False)
    for i, q_ in enumerate(shut):
        sk.data[i].co = q_
    return o


# --- paths, lumens and drops
def mx_spline(pts, step):
    """A smooth curve through the points (centripetal Catmull-Rom), resampled every `step` metres."""
    P = [Vector(p) for p in pts]
    if len(P) < 2:
        return P
    ext = [P[0] + (P[0] - P[1])] + P + [P[-1] + (P[-1] - P[-2])]
    dense = []
    for i in range(1, len(ext) - 2):
        p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
        t0 = 0.0
        t1 = t0 + max(1e-9, (p1 - p0).length ** 0.5)
        t2 = t1 + max(1e-9, (p2 - p1).length ** 0.5)
        t3 = t2 + max(1e-9, (p3 - p2).length ** 0.5)
        for j in range(24):
            t = t1 + (t2 - t1) * j / 24
            a1 = p0 * ((t1 - t) / (t1 - t0)) + p1 * ((t - t0) / (t1 - t0))
            a2 = p1 * ((t2 - t) / (t2 - t1)) + p2 * ((t - t1) / (t2 - t1))
            a3 = p2 * ((t3 - t) / (t3 - t2)) + p3 * ((t - t2) / (t3 - t2))
            b1 = a1 * ((t2 - t) / (t2 - t0)) + a2 * ((t - t0) / (t2 - t0))
            b2 = a2 * ((t3 - t) / (t3 - t1)) + a3 * ((t - t1) / (t3 - t1))
            dense.append(b1 * ((t2 - t) / (t2 - t1)) + b2 * ((t - t1) / (t2 - t1)))
    dense.append(P[-1])
    out, acc = [dense[0]], 0.0
    for a, b in zip(dense, dense[1:]):
        d = (b - a).length
        while acc + d >= step:
            f = (step - acc) / d
            a = a + (b - a) * f
            d = (b - a).length
            out.append(a.copy())
            acc = 0.0
        acc += d
    if (out[-1] - P[-1]).length > step * 0.3:
        out.append(P[-1])
    return out


class MxPath:
    """A centre line: points every `step` metres, its length, the point and direction s metres along it, and the
    fraction of the way past each original point (for radii given per point)."""

    def __init__(self, pts, step=0.0002):
        self.src = [Vector(p) for p in pts]
        self.pts = mx_spline(pts, step)
        self.s = [0.0]
        for a, b in zip(self.pts, self.pts[1:]):
            self.s.append(self.s[-1] + (b - a).length)
        self.length = self.s[-1]
        self.src_s = [min(range(len(self.pts)), key=lambda i: (self.pts[i] - p).length) for p in self.src]
        self.src_s = [self.s[i] for i in self.src_s]

    def at(self, s):
        s = min(self.length, max(0.0, s))
        lo, hi = 0, len(self.s) - 1
        while hi - lo > 1:
            mid = (lo + hi) // 2
            if self.s[mid] <= s:
                lo = mid
            else:
                hi = mid
        f = (s - self.s[lo]) / max(1e-12, self.s[hi] - self.s[lo])
        p = self.pts[lo].lerp(self.pts[hi], f)
        d = (self.pts[hi] - self.pts[lo]).normalized()
        return p, d

    def radius(self, rs, s):
        """A radius given at each source point, eased between them."""
        if len(rs) != len(self.src_s):
            rs = [rs[0] + (rs[-1] - rs[0]) * i / max(1, len(self.src_s) - 1) for i in range(len(self.src_s))]
        for (s0, r0), (s1, r1) in zip(zip(self.src_s, rs), zip(self.src_s[1:], rs[1:])):
            if s <= s1:
                return r0 + (r1 - r0) * smooth((s - s0) / max(1e-9, s1 - s0))
        return rs[-1]


def mx_frames(path):
    """Parallel-transport frames (normal, binormal) along a path, so a tube's rings don't twist."""
    ts = [(b - a).normalized() for a, b in zip(path.pts, path.pts[1:])]
    ts.append(ts[-1])
    n = ts[0].orthogonal().normalized()
    out = []
    for i, t in enumerate(ts):
        if i:
            n = (n - t * n.dot(t)).normalized()
        out.append((t, n, t.cross(n).normalized()))
    return out


def mx_lumen_mesh(name, path, rs, wall, seg=56, seed=3, holes=(), wobble=1.0):
    """A hollow tube along a path: the lining (normals in, UVs: u around, v along in mm) and the outside (normals out),
    joined at the open ends by a rounded lip. Its radius wobbles a little, so it reads as soft tissue."""
    rng = random.Random(seed)
    ph = [rng.uniform(0, 6.28) for _ in range(4)]
    bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    fr = mx_frames(path)
    inner, outer = [], []
    for i, (p, s) in enumerate(zip(path.pts, path.s)):
        t, nn, bb = fr[i]
        r = path.radius(rs, s)
        ri, ro = [], []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            w = 1 + wobble * (0.07 * math.sin(3 * a + ph[0] + s * 900) + 0.05 * math.sin(5 * a + ph[1] - s * 1400))
            d = nn * math.cos(a) + bb * math.sin(a)
            ri.append(bm.verts.new(p + d * r * w))
            ro.append(bm.verts.new(p + d * (r * w + wall)))
        inner.append(ri)
        outer.append(ro)
    for i in range(len(inner) - 1):
        for j in range(seg):
            j2 = (j + 1) % seg
            f = bm.faces.new((inner[i][j], inner[i][j2], inner[i + 1][j2], inner[i + 1][j]))
            for lp, (u, v) in zip(f.loops, ((j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1))):
                lp[uvl].uv = (u / seg, path.s[min(v, len(path.s) - 1)] * 1000)
            f.material_index = 0
            g = bm.faces.new((outer[i][j], outer[i + 1][j], outer[i + 1][j2], outer[i][j2]))
            g.material_index = 1
    for i in (0, len(inner) - 1):
        for j in range(seg):
            j2 = (j + 1) % seg
            f = bm.faces.new((inner[i][j], outer[i][j], outer[i][j2], inner[i][j2]))
            f.material_index = 1
    for hx, hy, hz, hr in holes:  # a round opening in the wall (where another tube comes in), its edge a soft lip
        hc = Vector((hx, hy, hz))
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (f.calc_center_median() - hc).length < hr], context="FACES")
        i_ax = min(range(len(path.pts)), key=lambda i: (path.pts[i] - hc).length)
        axis_p = path.pts[i_ax]
        nrm = (hc - axis_p).normalized()  # the wall's outward normal at the hole
        for v in [v for v in bm.verts if v.is_boundary and (v.co - hc).length < hr * 1.6]:
            rel = v.co - hc
            tang = rel - nrm * rel.dot(nrm)
            if tang.length > 1e-9:
                v.co = hc + nrm * rel.dot(nrm) + tang.normalized() * hr - nrm * 0.00025  # round, raised inward
        for v in bm.verts:  # the wall swells a little toward the opening, as a lip around it
            d = (v.co - hc).length
            if hr < d < hr * 2.2:
                v.co -= nrm * 0.00022 * (1 - (d - hr) / (hr * 1.2))
    bmesh.ops.recalc_face_normals(bm, faces=[f for f in bm.faces if f.material_index == 1])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    # the lining faces inward: recalc_face_normals on a closed-ish surface may flip them, so point them at the axis
    for f in me.polygons:
        f.use_smooth = True
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    return o


def mx_drop_mesh(name, r, seg=48, rings=24):
    """A tear drop: a sphere drawn out into a short tail behind it (-z), so it reads as moving."""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=rings, radius=r)
    for v in bm.verts:
        if v.co.z < 0:
            f = (-v.co.z / r)
            v.co.z *= 1.0 + 0.9 * f ** 1.5
            k = 1.0 - 0.35 * f ** 2
            v.co.x *= k
            v.co.y *= k
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for f in me.polygons:
        f.use_smooth = True
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    o.visible_shadow = False
    return o


def mx_pchip(keys, t):
    """Monotone cubic through [[t, v], ...] (no overshoot, no stop at a key unless the values level off)."""
    if t <= keys[0][0]:
        return keys[0][1]
    if t >= keys[-1][0]:
        return keys[-1][1]
    xs, ys = [k[0] for k in keys], [k[1] for k in keys]
    n = len(xs)
    h = [xs[i + 1] - xs[i] for i in range(n - 1)]
    d = [(ys[i + 1] - ys[i]) / max(1e-9, h[i]) for i in range(n - 1)]
    m = [d[0]] + [0.0 if d[i - 1] * d[i] <= 0 else
                  (3 * (h[i - 1] + h[i])) / ((2 * h[i] + h[i - 1]) / d[i - 1] + (h[i] + 2 * h[i - 1]) / d[i])
                  for i in range(1, n - 1)] + [d[-1]]
    i = max(j for j in range(n - 1) if xs[j] <= t)
    u = (t - xs[i]) / max(1e-9, h[i])
    h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return h00 * ys[i] + h10 * h[i] * m[i] + h01 * ys[i + 1] + h11 * h[i] * m[i + 1]


_macro_init, _macro_visible, _macro_pose, _macro_all = Show.__init__, Show.visible, Show.pose, Show.all_objects


def _minit(self, name, s, tag):
    _macro_init(self, name, s, tag)
    mc = s.get("macro")
    self.macro = None
    if not mc:
        return
    org = self.organ
    sc = self.scale
    M = {"objs": [], "twins": [], "drops": [], "trains": [], "lights": [], "glows": [], "lumens": [], "blink": None}
    self.macro = M
    T = org.T
    keys = lambda ks: sorted([[T(k[0])] + list(k[1:]) for k in ks], key=lambda k: k[0])  # noqa: E731
    mats = {}
    for n, kind in mc.get("tissue", {}).items():  # the atlas parts in detail
        if n in self.parts:
            m = mx_tissue(f"{tag}:{n}:mx", kind, sc)
            self.parts[n].data.materials.clear()
            self.parts[n].data.materials.append(m)
            self.mats[n] = mats[n] = m
    if mc.get("eye"):
        holder, eparts, z_l = mx_eye(self, mc["eye"], tag)
        M["eye"] = (holder, eparts)
        for n, o in eparts.items():
            self.parts[n] = o
            self.mats[n] = mats[n] = o.data.materials[0]
            M["objs"].append(o)
    if mc.get("face"):  # the procedural skin around the eye ("Face skin")
        o = mx_face(f"{tag}:Face skin", mc["face"])
        self.attach(o, 0)
        self.parts["Face skin"] = o
        M["objs"].append(o)
    ld, cf = mc.get("skin", {}).get("lids"), mc.get("skin", {}).get("conform")
    for n in mc.get("skin", {}).get("parts", []):
        if n not in self.parts:
            continue
        o = self.parts[n]
        m = mx_tissue(f"{tag}:{n}:skin", "lid" if ld and n == ld["part"] else "skin", sc)
        o.data.materials.clear()
        o.data.materials.append(m)
        self.mats[n] = mats[n] = m
        if ld and n == ld["part"]:
            o.data.materials.append(mx_tissue(f"{tag}:{n}:lining", "margin", sc))
            if ld.get("levels", 3):
                sub = o.modifiers.new("smooth", "SUBSURF")
                sub.levels = sub.render_levels = ld.get("levels", 3)
                bake(o)
        moved = mx_conform(o, cf) if cf and n in cf["parts"] else None
        if ld and n == ld["part"]:
            mx_lids(o, ld)
            for f in ld.get("follow", []):  # the lashes ride along with the lid's margin
                if f in self.parts and moved:
                    for v in self.parts[f].data.vertices:
                        v.co = moved(v.co)
    if mc.get("lashes"):
        o = mx_lashes(f"{tag}:Lashes", mc["lashes"])
        o.data.materials.append(mx_tissue(f"{tag}:Lashes", "hair", sc))
        self.attach(o, 0)
        self.parts["Lashes"] = o
        self.mats["Lashes"] = mats["Lashes"] = o.data.materials[0]
        M["objs"].append(o)
    for b in mc.get("bumps", []):
        o, objs = mx_bump(self, b, tag, sc)
        self.parts[b["name"]] = o
        self.mats[b["name"]] = mats[b["name"]] = o.data.materials[0]
        M["objs"] += objs
        if b.get("show"):
            M["lumens"] += [(x, keys(b["show"])) for x in objs]
    if mc.get("blink"):
        M["blink"] = ([self.parts[n].data.shape_keys.key_blocks["blink"] if self.parts[n].data.shape_keys and
                       "blink" in self.parts[n].data.shape_keys.key_blocks else mx_blink(self, n, mc["blink"])
                       for n in mc["blink"]["parts"] if n in self.parts],
                      [T(b) for b in mc["blink"]["times"]])
    paths = {n: MxPath(p) for n, p in mc.get("paths", {}).items()}
    M["paths"] = paths
    for lu in mc.get("lumens", []):
        path = paths[lu["path"]]
        o = mx_lumen_mesh(f"{tag}:{lu['name']}", path, lu["r"], lu.get("wall", 0.0003), holes=lu.get("holes", ()),
                          wobble=lu.get("wobble", 1.0))
        sh_ = self
        o.data.materials.append(mx_tissue(f"{tag}:{lu['name']}:in", lu.get("kind", "mucosa"), sc, uv_folds=lu.get("folds", 7)))
        o.data.materials.append(mx_tissue(f"{tag}:{lu['name']}:out", lu.get("outside", "duct"), sc))
        sh_.attach(o, 0)
        self.parts[lu["name"]] = o
        self.mats[lu["name"]] = mats[lu["name"]] = o.data.materials[1]
        M["objs"].append(o)
        M["lumens"].append((o, keys(lu.get("show", [[0, 1]]))))
        if lu.get("glow"):
            M["glows"].append(([o.data.materials[0], o.data.materials[1]], keys(lu["glow"])))
    for mn in mc.get("menisci", []):  # the tear film's wet bead along a lid margin: thin clear water
        o = mx_lumen_mesh(f"{tag}:{mn['name']}", paths[mn["path"]], mn["r"], mn["r"][0] * 0.3, seg=16)
        wm = mx_glass(f"{tag}:{mn['name']}", 1.333, (0.95, 0.98, 1.0), 0.0)
        o.data.materials.append(wm)
        o.data.materials.append(wm)
        o.visible_shadow = False
        self.attach(o, 0)
        self.parts[mn["name"]] = o
        M["objs"].append(o)
    for g in mc.get("glows", []):
        M["glows"].append(([mats[n] for n in g["parts"] if n in mats], keys(g["keys"])))
    for d in mc.get("drops", []):
        o = mx_drop_mesh(f"{tag}:{d['name']}", d.get("size", 0.0006))
        o.data.materials.append(mx_glass(f"{tag}:{d['name']}", 1.333, (0.9, 0.96, 1.0), 0.0, rim=d.get("rim", 1.2)))
        self.attach(o, 0)
        lt = None
        if d.get("light"):
            ld_ = bpy.data.lights.new(f"{tag}:{d['name']}:light", "POINT")
            ld_.color, ld_.shadow_soft_size, ld_.use_shadow = (0.62, 0.82, 1.0), 0.00003 * sc, False
            lt = bpy.data.objects.new(f"{tag}:{d['name']}:light", ld_)
            scene.collection.objects.link(lt)
            lt.parent = o
            M["objs"].append(lt)
        self.parts[d["name"]] = o
        M["drops"].append((o, lt, d, paths[d["path"]], keys(d["at"]), keys(d.get("grow", [[0, 1]]))))
        M["objs"].append(o)
    for tr in mc.get("trains", []):
        mesh_o = mx_drop_mesh(f"{tag}:{tr['name']}:0", tr.get("size", 0.0005))
        mesh_o.data.materials.append(mx_glass(f"{tag}:{tr['name']}", 1.333, (0.9, 0.96, 1.0), 0.0, rim=tr.get("rim", 1.2)))
        objs = [mesh_o]
        for i in range(1, tr.get("n", 10)):
            o = bpy.data.objects.new(f"{tag}:{tr['name']}:{i}", mesh_o.data)
            scene.collection.objects.link(o)
            o.visible_shadow = False
            objs.append(o)
        for o in objs:
            self.attach(o, 0)
            M["objs"].append(o)
        M["trains"].append((objs, tr, paths[tr["path"]], keys(tr.get("show", [[0, 1]]))))
    for f in mc.get("fades", []):
        ks = keys(f["keys"])
        for n in f["parts"]:
            if n not in self.parts:
                continue
            o = self.parts[n]
            tw = o.copy()  # its modifiers (the lids' thickness) and place come along
            tw.data = o.data.copy()
            tw.name = o.name + ":xray"
            scene.collection.objects.link(tw)
            tw.data.materials.clear()
            for m in o.data.materials:
                tw.data.materials.append(mx_ghost(m, m.name + ":xray"))
            M["twins"].append((o, tw, ks))
            M["objs"].append(tw)
    for i, li in enumerate(mc.get("lights", [])):
        l_ = bpy.data.lights.new(f"{tag}:mxl{i}", li.get("type", "POINT"))
        l_.color = tuple(li.get("rgb", (1, 1, 1)))
        if l_.type == "AREA":
            l_.size = li.get("size", 0.002) * sc
        else:
            l_.shadow_soft_size = li.get("size", 0.002) * sc
        l_.diffuse_factor = li.get("diffuse", 1.0)  # 0: only its reflection shows (a catchlight)
        lo = bpy.data.objects.new(f"{tag}:mxl{i}", l_)
        scene.collection.objects.link(lo)
        self.attach(lo, 0)
        lo.location = Vector(li["at"])
        if li.get("aim"):
            lo.rotation_euler = (Vector(li["aim"]) - Vector(li["at"])).to_track_quat("-Z", "Y").to_euler()
        M["lights"].append((lo, li, keys(li.get("keys", [[0, 1]]))))
        M["objs"].append(lo)


def _mvisible(self, t_event):
    out = _macro_visible(self, t_event)
    M = getattr(self, "macro", None)
    if not M:
        return out
    hide = set()
    for o, tw, ks in M["twins"]:
        a = mx_pchip(ks, t_event)
        hide.add(id(tw) if a >= 0.995 else id(o))
        if a <= 0.005:  # fully gone
            hide.add(id(tw))
    for o, ks in M["lumens"]:
        if curve(ks, t_event) < 0.5:
            hide.add(id(o))
    extra = [o for o in M["objs"] if o not in out]
    return [o for o in out + extra if id(o) not in hide]


def _mall(self):
    M = getattr(self, "macro", None)
    base = _macro_all(self)
    return base + [o for o in M["objs"] if o not in base] if M else base


def _mkey(node, k, v):
    node.outputs[0].default_value = v
    if k is not None:
        kf(node.id_data, f'nodes["{node.name}"].outputs[0].default_value', 0, k, v)


def _mpose(self, t_event, k=None):
    _macro_pose(self, t_event, k)
    M = getattr(self, "macro", None)
    if not M:
        return
    te = t_event
    for o, tw, ks in M["twins"]:
        a = min(1.0, max(0.0, mx_pchip(ks, te)))
        for m in tw.data.materials:
            _mkey(m.node_tree.nodes["A"], k, a)
    for ms, ks in M["glows"]:
        g = max(0.0, curve(ks, te))
        for m in ms:
            if "G" in m.node_tree.nodes:
                _mkey(m.node_tree.nodes["G"], k, g)
    for o, lt, d, path, at, grow in M["drops"]:
        s_ = mx_pchip(at, te) * (path.length if d.get("frac") else 1.0)
        p, dirn = path.at(s_)
        _, d2 = path.at(s_ + 0.0008)
        f = max(0.0, mx_pchip(grow, te))
        put(o, "location", p, k)
        put(o, "rotation_euler", (dirn + d2).normalized().to_track_quat("Z", "Y").to_euler(), k)  # tail behind
        put(o, "scale", (max(1e-4, f),) * 3, k)
        if lt is not None:
            put(lt.data, "energy", d["light"] * f, k)
    for objs, tr, path, show in M["trains"]:
        f = max(0.0, curve(show, te))
        L = path.length
        for i, o in enumerate(objs):
            s_ = (tr.get("v", 0.01) * te + L * i / len(objs) + tr.get("phase", 0.0)) % L
            p, dirn = path.at(s_)
            edge = min(1.0, s_ / 0.0008, (L - s_) / 0.0008) if not tr.get("open_end") else min(1.0, s_ / 0.0008)
            put(o, "location", p, k)
            put(o, "rotation_euler", dirn.to_track_quat("Z", "Y").to_euler(), k)
            put(o, "scale", (max(1e-4, f * edge * (0.75 + 0.25 * math.sin(i * 2.3))),) * 3, k)
    for lo, li, ks in M["lights"]:
        put(lo.data, "energy", li["power"] * max(0.0, curve(ks, te)), k)
    if M.get("blink"):  # each blink closes and opens the lid in 0.3 s
        sks, times = M["blink"]
        c = 0.0
        for b in times:
            u = (te - b) / 0.3
            if 0 <= u <= 1:
                c = max(c, math.sin(math.pi * u) ** 0.7)
        for sk in sks:
            sk.value = c
            if k is not None:
                kf(sk.id_data, f'key_blocks["{sk.name}"].value', 0, k, c)


Show.__init__, Show.visible, Show.pose, Show.all_objects = _minit, _mvisible, _mpose, _mall
if any(sh_.get("macro") for sh_ in SHOWS.values()):  # raytraced refraction (the cornea, the drops), sharp shadows
    for _k, _v in (("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 2), ("use_fast_gi", True)):
        if hasattr(scene.eevee, _k):
            setattr(scene.eevee, _k, _v)
    scene.eevee.ray_tracing_options.resolution_scale = "1"
# --- end macro

# --- bend (Dec 25, fmt-types-172): a muscle hooked between a still group and a turning one ("spans") blends the two
# positions, so with a big turn (the arm lifting past ~45 degrees) its middle is pulled in toward the pivot and caves
# in: the deltoid pinched in two with bone showing through. Both keys are opt-in; anatomy/types.py leaves this block
# out of the 3D cache key when no show uses them, so every earlier video keeps its cache key and render.
#   span "bend": n   the turn is spread along the muscle in n equal steps (n hooks in a row, each turning by 1/n of
#                    the move about its pivot), so each slice turns its share and the muscle stays one smooth arc
#                    (one end must sit in the still group 0, as every shoulder span does)
#   span "slide": true   instead, every point of the muscle slides (no turn) by its share of how far its "from"/"to"
#                    point on the moving group travels, so each fibre runs straight from its still end to where the
#                    moving end has gone: a flat sheet like the pectoralis stretches flat instead of swinging out
#                    from the pivot and sagging like a bag (Dec 25, fmt-types-172's adduction)
#   point "follow": true   a label pin (a show's "pin", a note's pin) on a part rides the part's deformed surface (a
#                    vertex parent), so it moves with a muscle that bends instead of staying where it was at rest
from mathutils import Quaternion  # noqa: E402

_bend_init, _bend_pose, _bend_anchor = Show.__init__, Show.pose, Show.anchor


def _bend_rebuild(self, sp):
    o = self.parts[sp["part"]]
    (pa, ga), (pb, gb) = self.point(sp["from"]), self.point(sp["to"])
    if sp.get("ride") or (ga == 0) == (gb == 0):
        raise ValueError(f"{self.name}: \"bend\" needs one end of {sp['part']} in group 0 and the other moving")
    gm, far = (gb, True) if ga == 0 else (ga, False)
    n = int(sp["bend"])
    for m in [m for m in o.modifiers if m.type == "HOOK"]:
        o.modifiers.remove(m)
    mv = self.moves[gm - 1]
    e = bpy.data.objects.new(o.name + ":bend", None)
    scene.collection.objects.link(e)
    e.parent = self.root  # at rest it sits on the root; pose keys 1/n of the move's turn about its pivot
    e.rotation_mode = "QUATERNION"
    d = pb - pa
    groups = [o.vertex_groups.new(name=f"bend{i}") for i in range(n)]
    for v in o.data.vertices:
        s = min(1.0, max(0.0, (v.co - pa).dot(d) / d.length_squared))
        s = s * s * (3 - 2 * s)
        w = s if far else 1 - s
        for i, vg in enumerate(groups):
            x = min(1.0, max(0.0, w * n - i))
            if x > 0:
                vg.add([v.index], x, "REPLACE")
    bpy.context.view_layer.update()
    for i, vg in enumerate(groups):  # in a row: a vertex in step j gets j whole turns of 1/n, then a share of the next
        m = o.modifiers.new(f"bend{i}", "HOOK")
        m.object, m.vertex_group, m.falloff_type = e, vg.name, "NONE"
        m.matrix_inverse = e.matrix_world.inverted() @ o.matrix_world
    self.bends.append((e, gm, n))


def _slide_rebuild(self, sp):
    o = self.parts[sp["part"]]
    (pa, ga), (pb, gb) = self.point(sp["from"]), self.point(sp["to"])
    if sp.get("ride") or (ga == 0) == (gb == 0):
        raise ValueError(f"{self.name}: \"slide\" needs one end of {sp['part']} in group 0 and the other moving")
    gm, far, p = (gb, True, pb) if ga == 0 else (ga, False, pa)
    for m in [m for m in o.modifiers if m.type == "HOOK"]:
        o.modifiers.remove(m)
    e = bpy.data.objects.new(o.name + ":slide", None)
    scene.collection.objects.link(e)
    e.parent = self.root  # at rest on the root; pose keys how far the moving end's point has gone
    d = pb - pa
    vg = o.vertex_groups.new(name="slide")
    for v in o.data.vertices:
        s = min(1.0, max(0.0, (v.co - pa).dot(d) / d.length_squared))
        s = s * s * (3 - 2 * s)
        w = s if far else 1 - s
        if w > 0:
            vg.add([v.index], w, "REPLACE")
    bpy.context.view_layer.update()
    m = o.modifiers.new("slide", "HOOK")
    m.object, m.vertex_group, m.falloff_type = e, vg.name, "NONE"
    m.matrix_inverse = e.matrix_world.inverted() @ o.matrix_world
    self.slides.append((e, gm, p.copy()))


def _bend_init_(self, name, s, tag):
    _bend_init(self, name, s, tag)
    self.bends, self.slides = [], []
    for sp in s.get("spans", []):
        if sp.get("slide"):
            _slide_rebuild(self, sp)
        elif sp.get("bend"):
            _bend_rebuild(self, sp)


def _bend_pose_(self, t_event, k=None):
    _bend_pose(self, t_event, k)
    for e, gm, n in getattr(self, "bends", []):
        mv = self.moves[gm - 1]
        r, tr = sample(mv["keys"], t_event)
        f = mv["_axes"]
        q = (f @ Euler([math.radians(a) for a in r]).to_matrix() @ f.transposed()).to_quaternion()
        qs = Quaternion().slerp(q, 1.0 / n)
        p = mv["_pivot"]
        e.rotation_quaternion = qs
        e.location = p + f @ Vector(tr) / n - qs.to_matrix() @ p  # the turn about the pivot, not the root's origin
        if k is not None:
            e.keyframe_insert("rotation_quaternion", frame=k)
            e.keyframe_insert("location", frame=k)
    for e, gm, p in getattr(self, "slides", []):
        mv = self.moves[gm - 1]
        r, tr = sample(mv["keys"], t_event)
        f = mv["_axes"]
        rot = f @ Euler([math.radians(a) for a in r]).to_matrix() @ f.transposed()
        piv = mv["_pivot"]
        e.location = piv + f @ Vector(tr) + rot @ (p - piv) - p  # where the moving end's point went
        if k is not None:
            e.keyframe_insert("location", frame=k)


_FOLLOW = {}


def _bend_anchor_(self, p):
    if not p.get("follow") or p.get("part") not in self.parts:
        return _bend_anchor(self, p)
    o = self.parts[p["part"]]
    co = self.point(p)[0]
    i = min(range(len(o.data.vertices)), key=lambda j: (o.data.vertices[j].co - co).length)
    key = (o.name, i)
    if key not in _FOLLOW:
        e = bpy.data.objects.new(o.name + f":follow{i}", None)
        scene.collection.objects.link(e)
        e.parent, e.parent_type, e.parent_vertices = o, "VERTEX", (i, 0, 0)
        e.matrix_parent_inverse = Matrix()
        _FOLLOW[key] = e
    return _FOLLOW[key], Vector()


Show.__init__, Show.pose, Show.anchor = _bend_init_, _bend_pose_, _bend_anchor_
# --- end bend

# --- skin (Dec 25, fmt-types-173 on: the thumb's and the fingers' movers): a muscle whose tendon crosses SEVERAL moving
# joints (a finger flexor runs from the forearm to the fingertip) can't be a span, which hooks it to two groups. A show's
# "skins" bind such a part to a chain of bones instead, the way a character is skinned: each bone is a segment in one
# group (0 = still), every vertex follows the bones nearest it, blended smoothly at the joints (dual quaternions, so a
# bend keeps its volume instead of pinching). Opt-in; anatomy/types.py leaves this block out of the 3D cache key when no
# show has "skins", so every earlier video keeps its key and render.
#   "skins": [{"part": name, "bones": [[group, P, P], ...], "soft": metres}]
#            each bone: its group and its two ends; "soft" (default 0.003) is how far past the nearest bone a vertex
#            still takes a share of the next one (bigger = a longer, rounder bend at each joint)
_skin_init, _skin_pose = Show.__init__, Show.pose


def _seg_dist(v, a, b):
    d = b - a
    s = min(1.0, max(0.0, (v - a).dot(d) / max(d.length_squared, 1e-12)))
    return (v - (a + d * s)).length


def _skin_build(self, sk, tag):
    o = self.parts[sk["part"]]
    if self.group_of.get(sk["part"], 0) != 0 or any(m.type == "HOOK" for m in o.modifiers):
        raise ValueError(f"{self.name}: skinned part {sk['part']} must be still (group 0) and not a span")
    data = bpy.data.armatures.new(tag)
    arm = bpy.data.objects.new(tag, data)
    scene.collection.objects.link(arm)
    arm.parent = self.root  # armature space = body coordinates, as the part's mesh (attached to group 0)
    bones = []
    for i, (g, pa, pb) in enumerate(sk["bones"]):
        a, b = self.point(pa)[0], self.point(pb)[0]
        bones.append((f"b{i}", int(g), a, b))
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    for nm, g, a, b in bones:
        eb = data.edit_bones.new(nm)
        eb.head, eb.tail = a, (b if (b - a).length > 1e-4 else a + Vector((0, 0, 0.001)))
        eb.use_deform = True
    bpy.ops.object.mode_set(mode="OBJECT")
    soft = sk.get("soft", 0.003)
    vgs = [o.vertex_groups.new(name=nm) for nm, _, _, _ in bones]
    for v in o.data.vertices:
        ds = [_seg_dist(v.co, a, b) for _, _, a, b in bones]
        m = min(ds)
        ws = [math.exp(-((d - m) / soft) ** 2) for d in ds]
        tot = sum(ws)
        for vg, w in zip(vgs, ws):
            if w / tot > 1e-3:
                vg.add([v.index], w / tot, "REPLACE")
    md = o.modifiers.new("skin", "ARMATURE")
    md.object, md.use_deform_preserve_volume = arm, True
    for pb in arm.pose.bones:
        pb.rotation_mode = "QUATERNION"
    self.skins.append((arm, [(nm, g) for nm, g, _, _ in bones]))


def _skin_init_(self, name, s, tag):
    _skin_init(self, name, s, tag)
    self.skins = []
    for j, sk in enumerate(s.get("skins", [])):
        _skin_build(self, sk, f"{tag}:skin{j}")


def _skin_pose_(self, t_event, k=None):
    _skin_pose(self, t_event, k)
    for arm, bones in getattr(self, "skins", []):
        for nm, g in bones:
            pb = arm.pose.bones[nm]
            if g == 0:
                d = Matrix()
            else:
                d = self.groups[g].matrix_basis @ self.inverse(g)  # the group's turn and slide, in body coordinates
            prev = pb.rotation_quaternion.copy()
            pb.matrix = d @ pb.bone.matrix_local
            if prev.dot(pb.rotation_quaternion) < 0:  # keep the same hemisphere frame to frame (motion blur)
                pb.rotation_quaternion = -pb.rotation_quaternion
            if k is not None:
                pb.keyframe_insert("location", frame=k)
                pb.keyframe_insert("rotation_quaternion", frame=k)


Show.__init__, Show.pose = _skin_init_, _skin_pose_
# --- end skin

# --- root keys (Dec 30, 2026, fmt-types-188's squat): a show's opt-in "root_keys" ([[t, rx, ry, rz, dx, dy, dz]], the
#   moves' key format, degrees and metres in body coordinates) carry the WHOLE model, every group with it, about
#   "root_pivot" (a point spec) while the camera stays put: a squat's pelvis drops and leans with the body while it stays
#   the still group 0 that the muscles "bend" off, and the planted foot keeps still on screen. anatomy/types.py leaves
#   this block out of the 3D cache key when no show uses it, and without the key a show is posed exactly as before.
#   "floor": {"at": point spec, "r": [rx, ry], "group": g}  a soft contact shadow (the pills' disc) flat under a foot,
#   riding group g (the foot's), so a planted foot reads as standing on something.
_root_init, _root_pose = Show.__init__, Show.pose


def _root_init_(self, name, s, tag):
    _root_init(self, name, s, tag)
    self.root_keys = s.get("root_keys")
    if self.root_keys:
        self.root_pivot = self.point(s["root_pivot"])[0]
        self.root.rotation_mode = "XYZ"
    if s.get("floor"):
        fl = s["floor"]
        o = disc(f"{tag}:floor", self.point(fl["at"])[0], *fl["r"], rings=8)
        o.data.materials.append(part_material(f"{tag}:floor", "shadow"))
        o.visible_shadow = False
        scene.collection.objects.link(o)
        self.attach(o, fl.get("group", 0))
        self.objs.append(o)
        self.parts["Floor shadow"] = o  # (visible() shows a show's parts)
        self.group_of["Floor shadow"] = fl.get("group", 0)


def _root_pose_(self, t_event, k=None):
    _root_pose(self, t_event, k)
    if self.root_keys:
        r, tr = sample(self.root_keys, t_event)
        turn = Euler([math.radians(a) for a in r]).to_matrix().to_4x4()
        p = self.root_pivot
        self.root.matrix_basis = self.root_rest @ Matrix.Translation(p + Vector(tr)) @ turn @ Matrix.Translation(-p)
        if k is not None:
            for path in ("location", "rotation_euler", "scale"):
                self.root.keyframe_insert(path, frame=k)


Show.__init__, Show.pose = _root_init_, _root_pose_
# --- end root keys

# --- tip and windows (Dec 30, 2026, fmt-types-188's squat). Both opt-in; anatomy/types.py leaves this block out of
#   the 3D cache key when no show uses them, and a show without them is built and posed exactly as before.
#   span "tip": {"from": P, "to": P, "group": g}   (with "bend" or "slide" only) after the span's own hooks, the
#           muscle's far stretch, ramping in from "from" to "to", is shifted by how far group g carries the "to" point
#           beyond where the span's moving group carries it: the rectus femoris bends off the hip bone and rides the
#           thigh, and only its tendon end is pulled onto the kneecap, which glides on its own round the thigh bone.
#           + "turn": true  that stretch also turns with group g (beyond the turn the span already gave it: a slide
#           gives none, a bend its moving group's), so a slid sheet's end lies along its bone (the glute max's end on
#           the thigh bone, not hanging under it)
#   organ "windows": [{"parts", "keys": [[t, alpha]]}]   several "window"s, each its own fade (one muscle dissolving
#           out while another dissolves in, with the pose and camera unchanged); not with "window"
#   band "ride": true   a strap whose two ends both move rides its "from" group whole and is only pulled toward
#           "to" (one hook, an exact blend): two hooks in a row, each with a big move, fold its middle into a loop
#           (the patellar ligament between the gliding kneecap and the shin)
#   show "swap": {"at": t, "hide": [names], "clip": {name: z}}   from t (seconds after the event) these parts leave
#           and each "clip" part shows cut off below height z instead (a capped copy, as organ "clip" cuts): a step
#           that cuts from the whole body to a close-up (the glute lockout: the hip, the lower back and the thigh bone
#           cut mid-shaft, so nothing runs down into the caption). "hide" may name props too (the bench). At a time
#           its step never reaches it changes only the closing grid's cell (the squat's quadriceps: the thigh alone)
def _tip_move(self, g, p, t_event):
    """Move g's turn at t_event and where it carries point p (body coordinates, on the root)."""
    if g == 0:
        return Matrix.Identity(3), p.copy()
    mv = self.moves[g - 1]
    r, tr = sample(mv["keys"], t_event)
    f = mv["_axes"]
    rot = f @ Euler([math.radians(a) for a in r]).to_matrix() @ f.transposed()
    piv = mv["_pivot"]
    return rot, piv + f @ Vector(tr) + rot @ (p - piv)


_tip_init, _tip_pose = Show.__init__, Show.pose


def _tip_init_(self, name, s, tag):
    _tip_init(self, name, s, tag)
    self.tips = []
    for sp in s.get("spans", []):
        if not sp.get("tip"):
            continue
        if not (sp.get("bend") or sp.get("slide")):
            raise ValueError(f"{name}: a span \"tip\" needs \"bend\" or \"slide\" ({sp['part']})")
        o = self.parts[sp["part"]]
        (pa, ga), (pb, gb) = self.point(sp["from"]), self.point(sp["to"])
        gm = gb if ga == 0 else ga
        tp = sp["tip"]
        qa, qb = self.point(tp["from"])[0], self.point(tp["to"])[0]
        d = qb - qa
        vg = o.vertex_groups.new(name="tip")
        for v in o.data.vertices:
            w = min(1.0, max(0.0, (v.co - qa).dot(d) / d.length_squared))
            w = w * w * (3 - 2 * w)
            if w > 0:
                vg.add([v.index], w, "REPLACE")
        e = bpy.data.objects.new(o.name + ":tip", None)
        scene.collection.objects.link(e)
        e.parent = self.root  # at rest on the root; pose keys its shift (and turn) after the span's own hooks
        e.rotation_mode = "QUATERNION"
        bpy.context.view_layer.update()
        m = o.modifiers.new("tip", "HOOK")
        m.object, m.vertex_group, m.falloff_type = e, vg.name, "NONE"
        m.matrix_inverse = e.matrix_world.inverted() @ o.matrix_world
        self.tips.append((e, gm, tp["group"], qb.copy(), bool(tp.get("turn")), bool(sp.get("bend"))))
    for b in s.get("bands", []):
        if not b.get("ride"):
            continue
        o = self.parts[b["name"]]
        (pa, ga), (pb, gb) = self.point(b["from"]), self.point(b["to"])
        if ga == 0 or ga == gb:
            raise ValueError(f"{name}: a band \"ride\" needs two different moving groups ({b['name']})")
        for m in [m for m in o.modifiers if m.type == "HOOK"]:
            e = m.object
            o.modifiers.remove(m)
            bpy.data.objects.remove(e)
        for vg in list(o.vertex_groups):
            o.vertex_groups.remove(vg)
        self.attach(o, ga)
        self.hook(o, pa, pb, ga, gb, ga)
    self.swap = None
    sw = s.get("swap")
    if sw:
        twins = {}
        for n, z in sw.get("clip", {}).items():
            o = self.parts[n]
            tw = o.copy()  # (its parent, the group it rides, comes along)
            tw.data = o.data.copy()
            tw.name = o.name + ":cut"
            scene.collection.objects.link(tw)
            bm = bmesh.new()
            bm.from_mesh(tw.data)
            res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z),
                                         plane_no=(0, 0, 1), clear_inner=True)
            cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            if cut:
                bmesh.ops.holes_fill(bm, edges=cut, sides=0)
            bm.to_mesh(tw.data)
            bm.free()
            twins[o] = tw
            self.parts[n + ":cut"] = tw
            self.group_of[n + ":cut"] = self.group_of.get(n, 0)
            if n in self.mats:
                self.mats[n + ":cut"] = self.mats[n]
            self.objs.append(tw)
        props = {f"{self.tag}:{n}" for n in sw.get("hide", [])}  # (a prop by its name: its object is "<tag>:<name>")
        gone = {self.parts[n] for n in sw.get("hide", []) if n in self.parts} | {o for o in self.objs if o.name in props}
        self.swap = (float(sw["at"]), gone, twins)


def _tip_pose_(self, t_event, k=None):
    _tip_pose(self, t_event, k)
    for e, gm, g, p, turn, bent in getattr(self, "tips", []):
        r_g, at_g = _tip_move(self, g, p, t_event)
        r_m, at_m = _tip_move(self, gm, p, t_event)
        r = (r_g @ r_m.transposed() if bent else r_g) if turn else Matrix.Identity(3)
        e.rotation_quaternion = r.to_quaternion()
        e.location = at_g - r @ at_m  # (x -> r x + this: the span's end point lands where group g carries it)
        if k is not None:
            e.keyframe_insert("rotation_quaternion", frame=k)
            e.keyframe_insert("location", frame=k)


_win_init = Organ.__init__


def _win_init_(self, sh, o, tag, name):
    wins = o.get("windows")
    if not wins:
        return _win_init(self, sh, o, tag, name)
    if o.get("window"):
        raise ValueError(f"{name}: \"windows\" and \"window\" together")
    every = [n for w in wins for n in w["parts"]]
    _win_init(self, sh, {**o, "window": {"parts": every, "keys": [[0, 1.0]]}}, tag, name)  # (their see-through materials)
    self.keyed = [run for run in self.keyed if getattr(run, "__name__", "") != "win_run"]
    for w in wins:
        wks = self.keys(w["keys"])

        def wins_run(t, k, wks=wks, parts=w["parts"]):
            v = curve(wks, t, 1.0)
            for n in parts:
                if n in sh.mats:
                    self.key_node(n, "A", v, k)
        self.keyed.append(wins_run)


_swap_visible = Show.visible


def _swap_visible_(self, t_event):
    out = _swap_visible(self, t_event)
    if not getattr(self, "swap", None):
        return out
    at, gone, twins = self.swap
    if t_event < at:
        return [o for o in out if o not in twins.values()]
    return [o for o in out if o not in gone and o not in twins]


Show.__init__, Show.pose, Show.visible, Organ.__init__ = _tip_init_, _tip_pose_, _swap_visible_, _win_init_
# --- end tip and windows

# --- clip above (Dec 31, 2026, fmt-types-191's calves). Opt-in; anatomy/types.py leaves this block out of the 3D
#   cache key when no show uses it, and a show without it is built exactly as before.
#   organ "clip_above": {name: z}   cut a part off ABOVE height z (rest-body coordinates), capped, as organ "clip" cuts
#           below: the thigh bone kept only from the knee to mid-shaft, so a calf step shows the knee (straight or bent)
#           without the bone running up into the step tag
#   show "swap" "clip_above": {name: z}   (with "swap") from the swap's time the part shows cut off above height z
#           instead (a capped copy, as the swap's "clip" cuts below): a closing-grid cell cut to the same height in two
#           shows whose steps keep different lengths of the bone
_clipa_init, _clipa_show_init = Organ.__init__, Show.__init__


def _clipa_cut(me, z):
    bm = bmesh.new()
    bm.from_mesh(me)
    res = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, 0, z),
                                 plane_no=(0, 0, 1), clear_outer=True)
    cut = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
    if cut:
        bmesh.ops.holes_fill(bm, edges=cut, sides=0)
    bm.to_mesh(me)
    bm.free()
    for p_ in me.polygons:
        p_.use_smooth = True


def _clipa_init_(self, sh, o, tag, name):
    _clipa_init(self, sh, o, tag, name)
    for n, z in o.get("clip_above", {}).items():
        _clipa_cut(sh.parts[n].data, z)


def _clipa_show_init_(self, name, s, tag):
    _clipa_show_init(self, name, s, tag)
    above = s.get("swap", {}).get("clip_above")
    if not above:
        return
    at, gone, twins = self.swap
    for n, z in above.items():
        o = self.parts[n]
        tw = o.copy()  # (its parent, the group it rides, comes along)
        tw.data = o.data.copy()
        tw.name = o.name + ":top"
        scene.collection.objects.link(tw)
        _clipa_cut(tw.data, z)
        twins[o] = tw
        self.parts[n + ":top"] = tw
        self.group_of[n + ":top"] = self.group_of.get(n, 0)
        if n in self.mats:
            self.mats[n + ":top"] = self.mats[n]
        self.objs.append(tw)


Organ.__init__, Show.__init__ = _clipa_init_, _clipa_show_init_
# --- end clip above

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
# --- stage colours (Dec 20, fmt-types-144's warm look): an item's opt-in "stage" (anatomy/types.py) may tint the three
# lights ("key_rgb", "fill_rgb", "rim_rgb") and the ambient world ("world_rgb"), linear RGB 0-1, so the light matches a
# warm "backdrop". anatomy/types.py leaves this block out of the 3D cache key when no item sets a colour.
for _n in ("key", "fill", "rim"):
    if spec.get(f"{_n}_rgb"):
        bpy.data.objects[_n].data.color = tuple(spec[f"{_n}_rgb"])
if spec.get("world_rgb"):
    scene.world.node_tree.nodes["Background"].inputs[0].default_value = (*spec["world_rgb"], 1)
# --- end stage colours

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
HOOK_RUN = []  # the single hook shot's [name, show, event frame, speed], for an intro that plays on over it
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
                sp = max(1.0, last / ((fb - fa - 3) / FPS))
                if any(x.get("hook") for x in TL if x["kind"] == "intro"):  # it plays on under the intro: real time
                    sp = 1.0
                act(sh, fa, fb, fa + 1, speed=sp)
                HOOK_RUN[:] = [n, sh, fa + 1, sp]
            for k in range(fa, fb):
                pins[k] = {"show": n, "small": True}
                cams[k] = look(Vector((0, 0, 0)), WIDE_D * (1.02 - 0.04 * (k - a) / max(1, b - a)))
                ft = math.radians(sh.s.get("flash_turn", 0.0)) if seg.get("close") else 0.0
                if seg.get("close"):  # framed on the injury itself, pushing in (fmt-types-14)
                    d = WIDE_D * sh.zoom * sh.s.get("flash_zoom", 1.0) * (1.08 - 0.12 * (k - fa) / max(1, fb - fa))
                    fp = Matrix.Rotation(ft, 4, "Z") @ world_focus(sh) if ft else world_focus(sh)
                    cams[k] = look(aim(fp, d, oy=0.07 - sh.s.get("flash_drop", 0.0)), d)
                pivots[k] = ft
    elif seg["kind"] == "intro" and seg.get("hook") and HOOK_RUN:  # fmt-types-181: the hook's one shot plays on, its
        n, sh, ev, sp = HOOK_RUN                                       # camera still easing in, under the intro line
        act(sh, a, b, ev, speed=sp)
        for k in range(a, b):
            pins[k] = {"show": n, "small": True}
            d = WIDE_D * sh.zoom * (0.96 - 0.04 * (k - a) / max(1, b - a))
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

# --- hold (Dec 17, 2026, "end_on_shot"): the last type's shot holds to the end (the outro is said over it, its last frame
# is the cover), so it doesn't whip out: its last 0.27 s get the push-in's camera without the slide. anatomy/types.py
# leaves this block out of the 3D cache key when no segment holds, so every other video keeps its cache.
for seg in TL:
    if seg["kind"] == "type" and seg.get("hold"):
        sh = SHOWN[seg["name"]]
        a, b = F(seg["start"]), F(seg["end"])
        close = WIDE_D * sh.zoom
        for k in range(max(a + F(0.27), b - F(0.27)), b):
            t = smooth((k - a - F(0.3)) / max(1, b - a - F(0.6)))
            rotz = Matrix.Rotation(math.radians(-10 + 22 * (k - a) / max(1, b - a)), 4, "Z")
            cams[k] = look(Vector((0, 0, 0)).lerp(aim(rotz @ world_focus(sh), close), t), WIDE_D + (close - WIDE_D) * t)
# --- end hold

# --- push (Dec 27, 2026, fmt-types-179: the hand turned palm down, then shown large for the total): a type whose show
# has "push": {"t": [t0, t1], "zoom": z, "focus": point} keeps the type camera (its slow push, pan and whips) but,
# from t0 to t1 (seconds after the event), eases its close distance from the show's "zoom" to z and its focus to the
# point; held after. anatomy/types.py leaves this block out of the 3D cache key when no show has "push".
for seg in TL:
    if seg["kind"] != "type" or not SHOWN[seg["name"]].s.get("push"):
        continue
    sh = SHOWN[seg["name"]]
    p = sh.s["push"]
    a, b = F(seg["start"]), F(seg["end"])
    event = a + F(seg.get("crack", 0.45))
    whip = F(0.27)
    f0, f1 = world_focus(sh), sh.root_rest @ sh.point(p["focus"])[0]
    for k in range(a, b):
        u = smooth(min(1.0, max(0.0, ((k - event) / FPS - p["t"][0]) / max(1e-3, p["t"][1] - p["t"][0]))))
        if u <= 0:
            continue
        t = smooth((k - a - F(0.3)) / max(1, b - a - F(0.6)))
        ang = math.radians(-10 + 22 * (k - a) / max(1, b - a))
        rotz = Matrix.Rotation(ang, 4, "Z")
        close = WIDE_D * (sh.zoom + (p["zoom"] - sh.zoom) * u)
        tgt = Vector((0, 0, 0)).lerp(aim(rotz @ f0.lerp(f1, u), close), t)
        slide = 1.3 * smooth((k - (b - whip)) / whip) ** 2 if k >= b - whip else 0.0
        cams[k] = look(tgt, WIDE_D + (close - WIDE_D) * t, slide)
# --- end push

# --- steady cam (Dec 28, 2026, fmt-types-182 review: "keep the second move as big as the first"): a type whose show has
# "steady_cam": {"zoom": z, "turn": deg, "focus": point} keeps one framing for its whole shot instead of the slow push
# from the wide shot (at a zoom over 1 that pulled back while a pair's second move played): the camera WIDE_D * z from
# the body point, the assembly turned `turn` degrees; its whips in and out kept, unless the segment is a "cut" (an
# item's "quick_cuts", the 182 render review: the whips showed an empty gray screen between shots). anatomy/types.py
# leaves this block out of the 3D cache key when no show has "steady_cam".
for seg in TL:
    if seg["kind"] != "type" or not SHOWN[seg["name"]].s.get("steady_cam"):
        continue
    sh = SHOWN[seg["name"]]
    sc = sh.s["steady_cam"]
    a, b = F(seg["start"]), F(seg["end"])
    whip = F(0.27)
    ang = math.radians(sc.get("turn", 0.0))
    d = WIDE_D * sc["zoom"]
    tgt = aim(Matrix.Rotation(ang, 4, "Z") @ (sh.root_rest @ sh.point(sc["focus"])[0]), d)
    for k in range(a, b):
        slide = 0.0
        if seg.get("whip_in", True) and k < a + whip and not seg.get("cut"):
            slide = -1.3 * (1 - smooth((k - a) / whip)) ** 2
        if k >= b - whip and not seg.get("cut"):
            slide = 1.3 * smooth((k - (b - whip)) / whip) ** 2
        cams[k] = look(tgt, d, slide)
        pivots[k] = ang
# --- end steady cam

# --- steady push (Dec 28, 2026, fmt-types-183: the supraspinatus, small from the wide shot, shown large for its name
# and its fact): a "steady_cam" with "push": [{"t": [t0, t1], "zoom": z, "focus": point, "turn": deg}, ...] eases,
# from t0 to t1 (seconds after the event, or "L2-0.2"-style line times), from the framing it has to that one, held
# after; a step without "zoom", "focus" or "turn" goes back to the steady framing's, so [in, out] pushes in and back
# (a "turn" swings the assembly about the vertical, to see a part from another side). The cuts stay. A step with
# "cut": true jumps at t0 instead (t1 ignored): a straight cut inside the shot, which the cut blur block below keeps
# unsmeared (fmt-types-183's "all 4": from behind, then cut to the front; a turn swept the arm bone through the
# caption). anatomy/types.py leaves this block out of the 3D cache key when no "steady_cam" has "push".
STEADY_CUTS = set()
for seg in TL:
    sh = SHOWN.get(seg.get("name"))
    if seg["kind"] != "type" or "push" not in (sh.s["steady_cam"] if "steady_cam" in sh.s else {}):
        continue
    sc = sh.s["steady_cam"]
    a, b = F(seg["start"]), F(seg["end"])
    event = a + F(seg.get("crack", 0.45))
    whip = F(0.27)
    at = lambda p: sh.root_rest @ sh.point(p)[0]  # noqa: E731
    z0, f0, r0 = sc["zoom"], at(sc["focus"]), sc.get("turn", 0.0)
    steps = [(p["t"], p.get("zoom", z0), at(p["focus"]) if "focus" in p else f0, p.get("turn", r0), bool(p.get("cut")))
             for p in sc["push"]]
    for k in range(a, b):
        te = (k - event) / FPS
        z, f, r = z0, f0, r0
        for (t0, t1), pz, pf, pr, jump in steps:
            if jump:
                u = 1.0 if te >= t0 else 0.0
                if u and (k - 1 - event) / FPS < t0 and k > a:
                    STEADY_CUTS.add(k)
            else:
                u = smooth(min(1.0, max(0.0, (te - t0) / max(1e-3, t1 - t0))))
            if u <= 0:
                break
            z, f, r = z + (pz - z) * u, f.lerp(pf, u), r + (pr - r) * u
        ang = math.radians(r)
        rotz = Matrix.Rotation(ang, 4, "Z")
        d = WIDE_D * z
        slide = 0.0
        if seg.get("whip_in", True) and k < a + whip and not seg.get("cut"):
            slide = -1.3 * (1 - smooth((k - a) / whip)) ** 2
        if k >= b - whip and not seg.get("cut"):
            slide = 1.3 * smooth((k - (b - whip)) / whip) ** 2
        cams[k] = look(aim(rotz @ f, d), d, slide)
        pivots[k] = ang
# --- end steady push

# --- cam path (Dec 17, fmt-types-105 and 106: one-shot stories): a type whose show has "cam": [[t, zoom, turn,
# [x, y, z]], ...] gets this camera for its whole shot instead of the push-in with a whip in and out: at each key (t:
# seconds after the event) the camera is `zoom` times the wide shot's distance from the body point [x, y, z], the
# assembly turned `turn` degrees about the vertical, eased from key to key; held before the first and after the last.
# anatomy/types.py leaves this block out of the 3D cache key when no show has "cam".
def _cam_at(keys, te):
    if te <= keys[0][0]:
        return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if te <= b[0]:
            f = smooth((te - a[0]) / max(1e-6, b[0] - a[0]))
            return [a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f, Vector(a[3]).lerp(Vector(b[3]), f)]
    return keys[-1][1:]


for seg in TL:
    if seg["kind"] != "type" or not SHOWN[seg["name"]].s.get("cam"):
        continue
    sh = SHOWN[seg["name"]]
    a, b = F(seg["start"]), F(seg["end"])
    nxt = TL[TL.index(seg) + 1] if TL.index(seg) + 1 < len(TL) else None
    if nxt and nxt["kind"] == "outro":  # the outro carries on with the story's camera (its last pose holds)
        b = F(nxt["end"])
    event = a + F(seg.get("crack", 0.45))
    for k in range(a, b):
        zoom, turn, p = _cam_at(sh.s["cam"], (k - event) / FPS)
        ang = math.radians(turn)
        d = WIDE_D * zoom
        cams[k] = look(aim(Matrix.Rotation(ang, 4, "Z") @ (sh.root_rest @ Vector(p)), d), d)
        pivots[k] = ang
# --- end cam path

# --- flycam (Dec 21, fmt-types-144): a show whose "macro" block has "cam" gets a free camera for its whole shot (and,
# with "hook_cam", for the hook montage), flown through the anatomy instead of circling it:
#   "cam": [[t, [x, y, z] camera, [x, y, z] looking at, lens mm, ([x, y, z] up)], ...]   body coordinates; a smooth
#           spline through the keys (it doesn't stop at them), the lens eased key to key
#   "rides": [{"path", "t": [t0, t1], "s": [[t, s], ...], "lead": m, "lens", "up", "blend": s}]   from t0 to t1 the
#           camera rides along a path's centre line (inside a lumen) at s, looking "lead" metres ahead, blended in and
#           out of the free camera over "blend" seconds
#   "hook_cam": the same keys for the hook montage, t in seconds from its start; "fstop": depth of field (focused on
#           what it looks at). The near clip comes in to 0.3 mm so the camera fits inside a tear duct.
#   "cam_light": {"power": W, "rgb", "keys": [[t, f]]}   a soft light that rides with the camera (inside a duct)
# anatomy/types.py leaves this block out of the 3D cache key when no show has "macro".
def _fly_herm(keys, t, idx):
    """Value idx of [[t, ...], ...] at t: a cubic Hermite spline with Catmull-Rom tangents (vectors or numbers)."""
    ts = [k[0] for k in keys]
    vs = [Vector(k[idx]) if isinstance(k[idx], (list, tuple)) else k[idx] for k in keys]
    if t <= ts[0]:
        return vs[0]
    if t >= ts[-1]:
        return vs[-1]
    i = max(j for j in range(len(ts) - 1) if ts[j] <= t)
    h = ts[i + 1] - ts[i]

    def tan(j):
        a, b = max(0, j - 1), min(len(ts) - 1, j + 1)
        return (vs[b] - vs[a]) / max(1e-9, ts[b] - ts[a])
    u = (t - ts[i]) / max(1e-9, h)
    h00, h10, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, u ** 3 - 2 * u ** 2 + u, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return vs[i] * h00 + tan(i) * (h10 * h) + vs[i + 1] * h01 + tan(i + 1) * (h11 * h)


def _fly_at(sh, keys, rides, t):
    """(camera, target, up) in body coordinates and the lens at t."""
    pos, tgt = _fly_herm(keys, t, 1), _fly_herm(keys, t, 2)
    lens = mx_pchip([[k[0], k[3]] for k in keys], t)
    up = Vector(keys[0][4] if len(keys[0]) > 4 else (0, 0, 1))
    if any(len(k) > 4 for k in keys):
        up = _fly_herm([[k[0], k[4] if len(k) > 4 else [0, 0, 1]] for k in keys], t, 1)
    for r in rides or []:
        t0, t1 = sh.organ.T(r["t"][0]), sh.organ.T(r["t"][1])
        bl = r.get("blend", 0.5)
        w = min(smooth((t - t0 + bl) / bl), smooth((t1 + bl - t) / bl))
        if w <= 0:
            continue
        path = sh.macro["paths"][r["path"]]
        sk = [[sh.organ.T(x[0]), x[1]] for x in r["s"]]
        s_ = mx_pchip(sk, t) * (path.length if r.get("frac") else 1.0)
        p, _ = path.at(s_)
        q, _ = path.at(s_ + r.get("lead", 0.002))
        pos, tgt = pos.lerp(p, w), tgt.lerp(q, w)
        lens = lens + (r.get("lens", lens) - lens) * w
        up = up.lerp(Vector(r.get("up", up)), w)
    return pos, tgt, up, lens


def _fly_matrix(sh, pos, tgt, up):
    m3 = sh.root_rest.to_3x3()
    P, Q = sh.root_rest @ pos, sh.root_rest @ tgt
    fwd = (Q - P).normalized()
    u = (m3 @ up).normalized()
    if abs(fwd.dot(u)) > 0.995:
        u = fwd.orthogonal()
    x = fwd.cross(u).normalized()
    y = x.cross(fwd).normalized()
    rot = Matrix((x, y, -fwd)).transposed().to_4x4()
    return Matrix.Translation(P) @ rot, (Q - P).length


FLY = {}  # frame -> (lens, focus distance)
for seg in TL:
    a, b = F(seg["start"]), F(seg["end"])
    if seg["kind"] == "flash":
        names = seg["types"][:1] if seg.get("single") else seg["types"]
        for i, n in enumerate(names):
            sh = SHOWN[n]
            mc = sh.s.get("macro") or {}
            if not mc.get("hook_cam"):
                continue
            fa, fb = shot(seg, a, b, i, len(names))
            hk = [[sh.organ.T(k[0])] + list(k[1:]) for k in mc["hook_cam"]]
            for k in range(fa, fb):
                pos, tgt, up, lens = _fly_at(sh, hk, [], (k - a) / FPS)
                cams[k], dist = _fly_matrix(sh, pos, tgt, up)
                pivots[k] = 0.0
                FLY[k] = (lens, dist, sh, None)
    elif seg["kind"] == "type":
        sh = SHOWN[seg["name"]]
        mc = sh.s.get("macro") or {}
        if not mc.get("cam"):
            continue
        nxt = TL[TL.index(seg) + 1] if TL.index(seg) + 1 < len(TL) else None
        if nxt and nxt["kind"] == "outro":
            b = F(nxt["end"])
        event = a + F(seg.get("crack", 0.45))
        ck = [[sh.organ.T(k[0])] + list(k[1:]) for k in mc["cam"]]
        for k in range(a, b):
            pos, tgt, up, lens = _fly_at(sh, ck, mc.get("rides"), (k - event) / FPS)
            cams[k], dist = _fly_matrix(sh, pos, tgt, up)
            pivots[k] = 0.0
            FLY[k] = (lens, dist, sh, (k - event) / FPS)
if FLY:
    cam.data.clip_start = 0.0003
    fst = next((sh.s["macro"].get("fstop") for sh in SHOWN.values() if (sh.s.get("macro") or {}).get("fstop")), None)
    if fst:
        cam.data.dof.use_dof = True
        cam.data.dof.aperture_fstop = fst
# --- end flycam

# --- short whip (Dec 31, 2026, fmt-types-155: the whips into #2 and #1 left 0.2 s of empty screen): an item's "whip"
# (seconds, under the 0.27 s whip) plays each whip between two types' shots in that time. The whip's own camera frames
# are sped up (the same slide, fewer frames) and the camera holds still for the frames saved, so the shots, poses and
# timings are untouched. anatomy/types.py leaves this block out of the 3D cache key unless the item has "whip".
if spec.get("whip"):
    W0, W1 = F(0.27), max(1, min(F(0.27), F(spec["whip"])))
    for s0, s1 in zip(TL, TL[1:]):
        if s0["kind"] != "type" or s1["kind"] != "type" or s0.get("hold") or s0.get("cut") or s1.get("cut"):
            continue
        b = F(s0["end"])
        old = {k: cams[k] for k in range(b - W0 - 1, b + W0 + 1) if k in cams}
        if len(old) < 2 * W0 + 2:
            continue
        for k in range(b - W0, b - W1):  # out: hold the last frame before the whip, then the slide, faster
            cams[k] = old[b - W0 - 1]
        for k in range(b - W1, b):
            cams[k] = old[b - W0 + round((k - (b - W1) + 1) * W0 / W1) - 1]
        if s1.get("whip_in", True):  # in: the slide, faster, then hold the first frame after the whip
            for k in range(b, b + W1):
                cams[k] = old[b + round((k - b) * W0 / W1)]
            for k in range(b + W1, b + W0):
                cams[k] = old[b + W0]
# --- end short whip

# the closing chart: anatomy/types.py lays it out in 2D from one still per type (thumb_<name>.png: a second copy of
# the type after its event, alone, in its wide shot), so long bones are cropped the way the wide shot crops them
grid = next((s for s in TL if s["kind"] == "grid"), None)
if grid:
    a, b = F(grid["start"]), F(grid["end"])
    out_dir = Path(spec["out"])
    out_dir.mkdir(parents=True, exist_ok=True)
    thumbs = [Show(n, SHOWS[n], n + "_grid") for n in SHOWS if not SHOWS[n].get("no_cell")]  # ("no_cell": no cell)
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
        cc = SHOWS[g.name].get("chart_cam")  # opt-in (Dec 28, fmt-types-183's grid): the cell framed on one region
        if cc:  # {"zoom": z, "focus": point}: the camera WIDE_D * z from the point, as a steady cam frames a step
            _r = Matrix.Rotation(math.radians(spec.get("chart_turn", 8)), 4, "Z")
            cam.matrix_world = look(aim(_r @ (g.root_rest @ g.point(cc["focus"])[0]), WIDE_D * cc["zoom"]), WIDE_D * cc["zoom"])
        else:
            cam.matrix_world = look(Vector((0, 0, 0)), WIDE_D)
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

# --- clear (Dec 12, value videos): spec "clear": {"bottom", "top", "pin"} (shares of the frame height, from
# anatomy/types.py for items with "caption_clear") keeps the subject clear of the caption band. Per frame of the hook,
# intro, types and outro, every visible mesh is projected; when the subject's lowest pixel is below "bottom" (the
# caption band's top less a 50 px gap), the shot is shifted up (lens shift) and, if that would push the subject's
# top above "top" (or, for a subject already cropped at the top, the label's pin above "pin"), shrunk (focal length)
# just enough. Both are exact 2D moves of the picture, so the light, the poses and the motion are untouched, and the
# label pins below are projected through them. Smoothed per shot. A show's "clear_parts" limits what counts as the
# subject (a torso the moving limb hangs from may run behind the captions; "clear_parts": [] skips the shot).
# spec "measure": write bounds.json (the subject's top and bottom per frame, before and after) and render nothing.
# anatomy/types.py leaves this block out of the 3D cache key when no item asks for it.
import numpy as np  # noqa: E402

CLEAR = spec.get("clear")
BOUNDS = {}
if CLEAR or spec.get("measure"):
    W_c, H_c = scene.render.resolution_x, scene.render.resolution_y
    LENS0 = cam.data.lens
    _samples = {}

    def _face_verts(me):
        """The mesh's points that belong to a face (atlas meshes carry stray loose vertices: fmt-types-93's
        hypothalamus has 13, ~45 cm below the brain), at most ~3000 of them."""
        co = np.empty(len(me.vertices) * 3, np.float32)
        me.vertices.foreach_get("co", co)
        idx = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", idx)
        co = co.reshape(-1, 3)[np.unique(idx)] if len(idx) else co.reshape(-1, 3)
        return co[:: max(1, len(co) // 3000)]

    def _pts(o, dg):
        """World points of a mesh, evaluated (hooks, shape keys) when it deforms."""
        if o.modifiers or (o.data.shape_keys if hasattr(o.data, "shape_keys") else None):
            oe = o.evaluated_get(dg)
            co = _face_verts(oe.to_mesh())
            oe.to_mesh_clear()
        else:
            if o.name not in _samples:
                _samples[o.name] = _face_verts(o.data)
            co = _samples[o.name]
        m = np.array(o.matrix_world, np.float64)
        return co @ m[:3, :3].T + m[:3, 3]

    def _project(world):
        """Pixels (x, y from the top) through the unshifted camera, and which points are in front of it."""
        m = np.array(cam.matrix_world.inverted(), np.float64)
        c = world @ m[:3, :3].T + m[:3, 3]
        z = -c[:, 2]
        front = z > cam.data.clip_start
        z = np.where(front, z, 1.0)
        tan = cam.data.sensor_height / 2 / LENS0
        x = (0.5 + c[:, 0] / z / (2 * tan * W_c / H_c)) * W_c
        y = (0.5 - c[:, 1] / z / (2 * tan)) * H_c
        return x, y, front

    def _box(sh, k, dg):
        vis = [o for o in shown.get(k, ()) if o.type == "MESH" and not o.hide_render]
        if sh.s.get("clear_parts") is not None:
            keep = {id(sh.parts[n]) for n in sh.s["clear_parts"] if n in sh.parts}
            # --- clear pieces (Dec 31, 2026, fmt-types-155's biceps tear: the caption covered the torn lower end): a
            # show's "clear_pieces": true counts a torn part's halves as the part. anatomy/types.py leaves this
            # block out of the 3D cache key when no show asks for it.
            if sh.s.get("clear_pieces"):
                keep |= {id(h) for t in sh.tears if t["part"] in sh.s["clear_parts"] for h, _, _ in t["pieces"]}
            # --- end clear pieces

            vis = [o for o in vis if id(o) in keep]
        if not vis:
            return None
        x, y, front = _project(np.concatenate([_pts(o, dg) for o in vis]))
        inside = front & (x > 0) & (x < W_c)
        if not inside.any():
            return None
        px, py, _ = _project(np.array([sh.pin_obj.matrix_world @ sh.pin_co]))
        return float(y[inside].min()), float(y[inside].max()), float(py[0])

    def _fit(box):
        """(f, d): scale the picture by f about its centre, then move it up d px, so the box ends above the band."""
        if box is None:
            return 1.0, 0.0
        top, bot, pin = box
        L, cy = CLEAR["bottom"] * H_c, H_c / 2
        if bot <= L:
            return 1.0, 0.0
        u, U = (top, min(top, CLEAR["top"] * H_c)) if top >= 0 else (pin, CLEAR["pin"] * H_c)
        f = 1.0 if bot - u <= 1e-6 else min(1.0, (L - U) / (bot - u))
        f = max(0.25, f)
        return f, cy - L + (bot - cy) * f if f < 1.0 else bot - L

    shots = []  # (frames, show, frames to measure)
    for seg in TL:
        a, b = F(seg["start"]), F(seg["end"])
        if seg["kind"] == "flash":
            names = seg["types"][:1] if seg.get("single") else seg["types"]
            for i, n in enumerate(names):
                fa, fb = shot(seg, a, b, i, len(names))
                shots.append((range(fa, fb), SHOWN[n], range(fa, fb)))
        elif seg["kind"] == "intro":
            shots.append((range(a, b), SHOWN[next(s["name"] for s in TL if s["kind"] == "type")], range(a, b)))
        elif seg["kind"] == "type":
            w = F(0.27)
            shots.append((range(a, b), SHOWN[seg["name"]], range(a + w, max(a + w + 1, b - w))))
        elif seg["kind"] == "outro":
            prev = TL[TL.index(seg) - 1].get("name")
            if prev:
                shots.append((range(a, b), SHOWN[prev], range(a, b)))
    plan_ = {}
    for frames_, sh, meas in shots:
        if not CLEAR or sh.s.get("clear_parts") == []:
            continue
        fs, ds, ks = [], [], []
        for k in meas:
            if k >= TOTAL:
                continue
            scene.frame_set(k)
            box = _box(sh, k, bpy.context.evaluated_depsgraph_get())
            BOUNDS[k] = {"before": None if box is None else [round(box[0], 1), round(box[1], 1)]}
            f, _ = _fit(box)
            fs.append(f)
            ks.append((k, box))
        if not ks:
            continue
        R = max(1, F(0.4))
        fmin = [min(fs[max(0, i - R): i + R + 1]) for i in range(len(fs))]  # the most shrink near each frame
        fsm = [sum(fmin[max(0, i - R // 2): i + R // 2 + 1]) / len(fmin[max(0, i - R // 2): i + R // 2 + 1]) for i in range(len(fmin))]
        for (k, box), f in zip(ks, fsm):
            if box is None:
                ds.append(0.0)
                continue
            top, bot, pin = box
            ds.append(max(0.0, H_c / 2 + (bot - H_c / 2) * f - CLEAR["bottom"] * H_c))
        dmax = [max(ds[max(0, i - R): i + R + 1]) for i in range(len(ds))]
        dsm = [sum(dmax[max(0, i - R // 2): i + R // 2 + 1]) / len(dmax[max(0, i - R // 2): i + R // 2 + 1]) for i in range(len(dmax))]
        dsm = [max(x, y) for x, y in zip(dsm, ds)]
        by_k = {k: (f, d) for (k, _), f, d in zip(ks, fsm, dsm)}
        first, last = by_k[ks[0][0]], by_k[ks[-1][0]]
        for k in frames_:  # the whips hold the nearest measured frame's framing
            plan_[k] = by_k.get(k, first if k < ks[0][0] else last)
    if CLEAR:
        for k in range(TOTAL):
            f, d = plan_.get(k, (1.0, 0.0))
            cam.data.lens = LENS0 * f
            cam.data.shift_y = -d / max(W_c, H_c)
            cam.data.keyframe_insert("lens", frame=k)
            cam.data.keyframe_insert("shift_y", frame=k)
        if cam.data.animation_data and cam.data.animation_data.action:
            for fc in cam.data.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    kp.interpolation = "LINEAR"
        for k, (f, d) in plan_.items():  # what the subject looks like after the move
            if k in BOUNDS and BOUNDS[k]["before"]:
                t0, b0 = BOUNDS[k]["before"]
                BOUNDS[k]["after"] = [round(H_c / 2 + (t0 - H_c / 2) * f - d, 1), round(H_c / 2 + (b0 - H_c / 2) * f - d, 1)]
                BOUNDS[k]["fit"] = [round(f, 3), round(d, 1)]
    if spec.get("measure") and CLEAR:  # check the move against Blender's own projection, on the label pins
        for frames_, sh, meas in shots:
            for k in list(meas)[::10]:
                if k in BOUNDS and BOUNDS[k].get("fit"):
                    scene.frame_set(k)
                    f, d = BOUNDS[k]["fit"]
                    p0 = _project(np.array([sh.pin_obj.matrix_world @ sh.pin_co]))[1][0]
                    p = world_to_camera_view(scene, cam, sh.pin_obj.matrix_world @ sh.pin_co)
                    BOUNDS[k]["pin"] = [round(H_c / 2 + (p0 - H_c / 2) * f - d, 1), round((1 - p.y) * H_c, 1)]
    if spec.get("measure"):
        if not CLEAR:  # the audit of a video as it renders today
            for frames_, sh, meas in shots:
                for k in meas:
                    if k < TOTAL:
                        scene.frame_set(k)
                        box = _box(sh, k, bpy.context.evaluated_depsgraph_get())
                        BOUNDS[k] = {"before": None if box is None else [round(box[0], 1), round(box[1], 1)],
                                     "seg": sh.name}
        out_m = Path(spec["out"])
        out_m.mkdir(parents=True, exist_ok=True)
        (out_m / "bounds.json").write_text(json.dumps({"height": H_c, "frames": BOUNDS}))
        raise SystemExit(0)
# --- end clear

# --- flylens (Dec 21, fmt-types-144): the flown camera's lens and focus, keyed after the "clear" framing: a key at the
# standard lens keeps the clear framing's fit (it measured at that lens), a ride's wide lens its own framing (the drop
# it follows on the centre line). anatomy/types.py leaves this block out of the 3D cache key when no show has "macro".
_prev, _cl = None, {}
for k, (lens, dist, sh, te) in sorted(FLY.items()):
    cl = (sh.s.get("macro") or {}).get("cam_light")
    if cl and te is not None:
        if sh.name not in _cl:
            ld_ = bpy.data.lights.new(f"{sh.name}:camlight", "POINT")
            ld_.color, ld_.shadow_soft_size, ld_.use_shadow = tuple(cl.get("rgb", (1.0, 0.86, 0.74))), 0.002, False
            lo_ = bpy.data.objects.new(f"{sh.name}:camlight", ld_)
            scene.collection.objects.link(lo_)
            lo_.parent = cam
            _cl[sh.name] = (lo_, sh.organ.keys(cl.get("keys", [[0, 1]])))
        lo_, ks_ = _cl[sh.name]
        lo_.data.energy = cl["power"] * max(0.0, curve(ks_, te))
        lo_.data.keyframe_insert("energy", frame=k)
    _prev = cams[k].to_euler("XYZ", _prev) if _prev is not None else cams[k].to_euler("XYZ")  # no flips mid-shot
    cam.rotation_euler = _prev
    cam.keyframe_insert("rotation_euler", frame=k)
    f_, d_ = (1.0, 0.0)
    if spec.get("clear") and abs(lens - globals().get("LENS0", 70.0)) < 1e-6:  # at the lens "clear" measured with,
        f_, d_ = globals().get("plan_", {}).get(k, (1.0, 0.0))  # its fit holds; a ride's wide lens keeps its own framing
    cam.data.lens, cam.data.shift_y = lens * f_, -d_ / max(scene.render.resolution_x, scene.render.resolution_y)
    cam.data.keyframe_insert("lens", frame=k)
    cam.data.keyframe_insert("shift_y", frame=k)
    if cam.data.dof.use_dof:
        cam.data.dof.focus_distance = dist
        cam.data.dof.keyframe_insert("focus_distance", frame=k)
for idb in (cam, cam.data):
    if idb.animation_data and idb.animation_data.action:
        for fc in idb.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"
# --- end flylens

# --- cut blur (Dec 28, 2026, the 182 render review: straight cuts): an item's "quick_cuts" segments ("cut") cut with no
# whip, so the motion blur, centred on each frame, smeared the old shot into a new shot's first frame. Here the blur
# runs forward from each frame, and the camera holds on the frame before each cut (constant to the cut), so neither
# side of a cut is smeared with the other. anatomy/types.py leaves this block out of the 3D cache key when no segment
# is a "cut".
CUT_AT = {F(s["start"]) for s in TL if s.get("cut")} | {F(s["end"]) for s in TL if s.get("cut")}
for _s in TL:  # an item's "hook_cuts" (Dec 28, fmt-types-183): the hook montage's shots cut straight too (no smear)
    if _s["kind"] == "flash" and _s.get("hook_cut"):
        _n = 1 if _s.get("single") else len(_s["types"])
        for _i in range(_n):
            CUT_AT |= set(shot(_s, F(_s["start"]), F(_s["end"]), _i, _n))
CUT_AT |= globals().get("STEADY_CUTS", set())  # a steady push's "cut" steps (Dec 28, fmt-types-183)
if CUT_AT:
    scene.render.motion_blur_position = "START"
    for idb in (cam, cam.data, pivot):
        if idb.animation_data and idb.animation_data.action:
            for fc in idb.animation_data.action.fcurves:
                for kp in fc.keyframe_points:
                    if int(round(kp.co[0])) + 1 in CUT_AT:
                        kp.interpolation = "CONSTANT"
# --- end cut blur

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
# --- notes (fmt-types-50 on): an organ show's "notes" (a label for everything that appears: the breastbone, the
# hands, the pads, the shock), each pin's place on screen per frame, for anatomy/types.py to draw. anatomy/types.py
# leaves this block out of the 3D cache key when no show has notes.
for k in sorted(pins):
    item = pins[k]
    org = getattr(SHOWN.get(item.get("show")), "organ", None) if not item.get("small") else None
    ns = org.notes_at(poses[item["show"]][k]) if org is not None and org.o.get("notes") else []
    if not ns:
        continue
    scene.frame_set(k)
    for n in ns:
        n["xy"] = [[c.x * W_, (1 - c.y) * H_] for c in
                   (world_to_camera_view(scene, cam, ob.matrix_world @ co) for ob, co in n.pop("pins"))]
    anchors[k]["notes"] = ns
# --- end notes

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
