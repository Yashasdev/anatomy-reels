"""The 3D layer of a "types" video with "scene": "heart" (fmt-types-84 v2, "Blood through the heart, in order"). Runs
inside Blender, like render/types_scene.py, and writes what anatomy/types.py composites: one frame per video frame
(NNNNN.png, opaque: the dark stage is part of the picture), anchors.json (per frame: the label's pin, where the label
sits, the notes and their pins) and thumb_<type>.png (transparent, for the closing chart).

    blender -b --factory-startup -t 4 --python render/heart_path_scene.py -- '<json spec>'

The heart is the cut-open, translucent one of the heartbeat One Take v2 (assets/models/heart_cutaway.npz, from
scripts/build_heart_cutaway.py): the front wall removed and drawn back over it as a see-through glossy skin, so the four
chambers, the septum and the valves show inside; the four valves are real leaflets (the tricuspid's three and the
mitral's two hang on cords from papillary muscles and swing open into the ventricles; the pulmonary and aortic valves'
three half-moon cusps snap open and shut), the great vessels are coloured by the blood in them (blue oxygen-poor, red
oxygen-rich: the usual diagram colours), it beats, and blood cells run the whole loop through it, held back by each
valve while it is shut. The lungs (Z-Anatomy, assets/models/lungs.blend) come in for the lungs shot.

Per type, its "show" (all optional):
  "views": [[time, view], ...]       the camera eases to each view (VIEWS below) from that time
  "lights": [{"what": [names], "when": [t0, t1], "color": "gold" | "blue" | "red"}]
                                     a structure lights up bright (its colour; everything else dims) and lets go;
                                     names: PARTS (the chambers, septum, vessels), the four valves, "lungs"
  "pin": [[time, anchor], ...]       the yellow label's pin (ANCHORS below), sliding to the next on its time
  "place": [[x, y], side]            the yellow label's elbow (1080 x 1920) and side (1 right, -1 left)
  "notes": [{"text", "when", "pins": [anchor], "place", "color"}]   labels with leaders (drawn by anatomy/types.py)
  "lungs": true                      the lungs show in this shot
  "chart": {"view", "lights": [names], "color"}   its picture in the closing chart
Opt-in for other videos (fmt-types-85 v2, Dec 12; fmt-types-84 sets none of these, so it renders exactly as before):
  spec "hook_lights": [[names], ...]  what the hook lights up, in order (default: the blood's path)
  spec "papillary": true              the papillary muscles get their own part, "papillary muscles", so they can be
                                      lit; "chordae" lights the cords
  spec "valve_glow": 0.35             how brightly a lit valve's cusps glow
  spec "hook_views": [from, to]       the hook's push-in (default ["far", "hook"])
  spec "clear": {"bottom", "top", "pin"}   keeps the subject clear of the caption band (as render/types_scene.py's
                                      "clear": the picture moves up and, if needed, shrinks; see clear_fit below)
  spec "measure": true                write bounds.json (the subject's top and bottom per frame) and render nothing
Times are seconds after the type's event (0.45 s into its shot) or "L2", "E2" (line 2's start, end), "L2@0.5" (half
way through line 2), "END" (the shot's end), each with an optional "+0.3" / "-0.3".
The hook ("flash") pushes in fast on the beating heart while the blood rushes through and the path lights up in
order; the intro settles on the whole heart.

Build mode (opt-in, Dec 21, 2026: "Build a heart", fmt-types-157; videos without spec "build" render exactly as before):
  spec "build": true                  after the hook (the finished heart, beating), the heart is built piece by piece:
                                      everything starts hidden and each thing fades in when a show's "appear" names it
  show "appear": [[time, [names]]]    names: PARTS, the four VALVES, "blood" (the cells) and "pacemaker" (a glowing
                                      spark where the superior vena cava meets the right atrium: the SA node)
  show "beat": time                   the heart starts beating then (still before, after the hook)
  spec "stage_rgb": {"mid", "edge"}   the backdrop's centre and edge colours (linear RGB), e.g. a lighter navy
  spec "look": {...}                  Build a heart v2 (Dec 22, Yashas: "too light, hard to tell which part is which"):
      "side_tint": [right_k, left_k]  the right side (atrium, ventricle, venae cavae, pulmonary arteries) tinted deep
                                      blue and the left (atrium, ventricle, pulmonary veins, aorta) deep red, by that much
      "reveal": true                  a part appears by materializing (a noise dissolve with a glowing edge), over "fade" s
      "fade": seconds                 how long a part takes to appear (default 0.45)
      "bump_k": x                     the tissue's surface texture, x times as strong
      "shell": x                      the see-through front wall's opacity, x times (0 hides it)
      "glare_mix": x                  the compositor's glow mix (default -0.55)
      "drift": [yaw deg, pitch deg]   the camera's constant drift (default [3, 1.5])

spec: {"root", "out", "fps", "width", "height", "samples", "frames", "timeline", "shows": {name: show + "beats",
       "end"}, "only": [frames]}
"""

import json
import math
import re
import shutil
import sys
import time
from pathlib import Path

import bmesh
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector

spec = json.loads(sys.argv[sys.argv.index("--") + 1])
ROOT = Path(spec["root"])
OUT = Path(spec["out"])
FPS = spec.get("fps", 30)
W, H = spec.get("width", 1080), spec.get("height", 1920)
SC = W / 1080
TL = spec.get("timeline", [])
TOTAL = spec.get("frames", 1)
SHOWS = spec.get("shows", {})
BUILD = bool(spec.get("build"))
LOOK = spec.get("look") or {}
RIGHT_IDS, LEFT_IDS = (1, 2, 6, 7, 8, 9, 10), (3, 4, 11, 12)  # heart_cutaway.json part ids by side (5 = septum)
FR = json.loads((ROOT / "assets" / "models" / "heart_cutaway.json").read_text())
PARTS = FR["parts"]
if spec.get("papillary"):  # opt-in (fmt-types-85 v2): the papillary muscles become a part of their own
    PARTS = {**PARTS, "papillary muscles": max(PARTS.values()) + 1}
scene = bpy.context.scene
CM = 0.01
LIFT = 0.04  # aim this share of the distance below the target, so the subject sits higher on screen
BEAT = 1.5  # seconds per beat (slowed down, so the valves can be seen opening and shutting)
GOLD, BLUE, RED = (1.0, 0.72, 0.0), (0.0, 0.3, 1.0), (1.0, 0.03, 0.0)
COLORS = {"gold": GOLD, "blue": BLUE, "red": RED}
VALVES = ("tricuspid valve", "pulmonary valve", "mitral valve", "aortic valve")


# --- small maths ------------------------------------------------------------------------------------------------------
def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def span(t, a, b):
    return smooth((t - a) / max(1e-6, b - a))


def lerp(a, b, u):
    return a + (b - a) * u


def V(p):
    return Vector(p)


def C(p):  # cm -> world (m)
    return Vector(p) * CM


def hashf(i, k=0):
    x = math.sin(i * 127.1 + k * 311.7) * 43758.5453
    return x - math.floor(x)


def catmull(pts, n=10):
    """A smooth polyline through the points (Catmull-Rom), n steps per span."""
    pts = [V(p) for p in pts]
    out = []
    for i in range(len(pts) - 1):
        p0, p1, p2 = pts[max(0, i - 1)], pts[i], pts[i + 1]
        p3 = pts[min(len(pts) - 1, i + 2)]
        for k in range(n):
            u = k / n
            u2, u3 = u * u, u * u * u
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * u + (2 * p0 - 5 * p1 + 4 * p2 - p3) * u2 + (-p0 + 3 * p1 - 3 * p2 + p3) * u3))
    out.append(pts[-1])
    return out


class Poly:
    def __init__(self, pts):
        self.p = [V(q) for q in pts]
        self.d = [0.0]
        for a, b in zip(self.p, self.p[1:]):
            self.d.append(self.d[-1] + (b - a).length)
        self.L = self.d[-1] or 1e-9

    def at(self, s):
        """The point s (cm along the line)."""
        s = max(0.0, min(self.L, s))
        lo, hi = 0, len(self.d) - 1
        while hi - lo > 1:
            m = (lo + hi) // 2
            if self.d[m] <= s:
                lo = m
            else:
                hi = m
        k = (s - self.d[lo]) / max(1e-12, self.d[hi] - self.d[lo])
        return self.p[lo].lerp(self.p[hi], k)

    def near(self, q):
        """How far along the line its point nearest q is (cm)."""
        q = V(q)
        return self.d[min(range(len(self.p)), key=lambda i: (self.p[i] - q).length)]


# --- the beat ------------------------------------------------------------------------------------------------------------
def phases(t, rate=1.0):
    """The squeeze of the atria and the ventricles and how open the AV (tricuspid, mitral) and semilunar (pulmonary,
    aortic) valves are, t seconds in: atria squeeze, then the ventricles (the AV valves shut, the semilunar open),
    then everything relaxes and fills."""
    b = ((t * rate) % BEAT) / BEAT
    atria = span(b, 0.0, 0.08) * (1 - span(b, 0.14, 0.24))
    vent = span(b, 0.18, 0.28) * (1 - span(b, 0.55, 0.66))
    av = 1 - span(b, 0.17, 0.21) + span(b, 0.62, 0.7)
    sl = span(b, 0.24, 0.29) * (1 - span(b, 0.55, 0.6))
    return dict(atria=atria, vent=vent, av=min(1.0, av), sl=sl)


# --- materials -----------------------------------------------------------------------------------------------------------
HL = {}  # the highlight's inputs (node sockets), set every frame


def hl_group():
    """Shader group: how lit this bit of tissue is (its face attribute "part" against the per-part levels), the
    highlight colour and the global dimming."""
    g = bpy.data.node_groups.new("hl", "ShaderNodeTree")
    g.interface.new_socket("Lit", in_out="OUTPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("Dim", in_out="OUTPUT", socket_type="NodeSocketFloat")
    g.interface.new_socket("Color", in_out="OUTPUT", socket_type="NodeSocketColor")
    g.interface.new_socket("Part", in_out="OUTPUT", socket_type="NodeSocketFloat")
    n = g.nodes
    out = n.new("NodeGroupOutput")
    at = n.new("ShaderNodeAttribute")
    at.attribute_name = "part"

    def val(name, v):
        x = n.new("ShaderNodeValue")
        x.outputs[0].default_value = v
        HL[name] = x.outputs[0]
        return x.outputs[0]

    def m(op, a, b):
        x = n.new("ShaderNodeMath")
        x.operation = op
        for i, s in enumerate((a, b)):
            if isinstance(s, (int, float)):
                x.inputs[i].default_value = s
            else:
                g.links.new(s, x.inputs[i])
        return x.outputs[0]

    tot = None
    for name, pid in PARTS.items():
        eq = n.new("ShaderNodeMath")
        eq.operation = "COMPARE"
        g.links.new(at.outputs["Fac"], eq.inputs[0])
        eq.inputs[1].default_value = pid
        eq.inputs[2].default_value = 0.25
        term = m("MULTIPLY", eq.outputs[0], val(name, 0.0))
        tot = term if tot is None else m("ADD", tot, term)
    g.links.new(tot, out.inputs["Lit"])
    if BUILD:  # build mode: how much of each part is there yet (1 = fully shown)
        g.interface.new_socket("Show", in_out="OUTPUT", socket_type="NodeSocketFloat")
        shw = None
        for name, pid in PARTS.items():
            eq = n.new("ShaderNodeMath")
            eq.operation = "COMPARE"
            g.links.new(at.outputs["Fac"], eq.inputs[0])
            eq.inputs[1].default_value = pid
            eq.inputs[2].default_value = 0.25
            term = m("MULTIPLY", eq.outputs[0], val("show:" + name, 1.0))
            shw = term if shw is None else m("ADD", shw, term)
        g.links.new(shw, out.inputs["Show"])
    g.links.new(val("dim", 0.0), out.inputs["Dim"])
    rgb = n.new("ShaderNodeRGB")
    rgb.outputs[0].default_value = (*GOLD, 1)
    HL["color"] = rgb.outputs[0]
    g.links.new(rgb.outputs[0], out.inputs["Color"])
    g.links.new(at.outputs["Fac"], out.inputs["Part"])
    return g


def nodes_math(nt, op, a, b):
    x = nt.nodes.new("ShaderNodeMath")
    x.operation = op
    for i, s in enumerate((a, b)):
        if isinstance(s, (int, float)):
            x.inputs[i].default_value = s
        else:
            nt.links.new(s, x.inputs[i])
    return x.outputs[0]


def part_in(nt, part, ids):
    """1 where the face's part is one of ids."""
    tot = None
    for pid in ids:
        eq = nt.nodes.new("ShaderNodeMath")
        eq.operation = "COMPARE"
        nt.links.new(part, eq.inputs[0])
        eq.inputs[1].default_value = pid
        eq.inputs[2].default_value = 0.25
        tot = eq.outputs[0] if tot is None else nodes_math(nt, "ADD", tot, eq.outputs[0])
    return tot


def reveal(nt, show):
    """Build look "reveal": (visible, edge) for a part showing `show` (0..1): it materializes through a noise dissolve,
    a thin glowing edge running ahead of it."""
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 90.0
    nz.inputs["Detail"].default_value = 2.0
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    thr = nodes_math(nt, "SUBTRACT", nodes_math(nt, "MULTIPLY", show, 1.3), 0.15)
    vis = nodes_math(nt, "LESS_THAN", nz.outputs["Fac"], thr)
    edge = nodes_math(nt, "MULTIPLY", vis, nodes_math(nt, "GREATER_THAN", nz.outputs["Fac"],
                                                       nodes_math(nt, "SUBTRACT", thr, 0.045)))
    return vis, nodes_math(nt, "MULTIPLY", edge, nodes_math(nt, "LESS_THAN", show, 0.999))


def rim(nt, power=2.5):
    """1 at the silhouette, 0 facing the camera."""
    lw = nt.nodes.new("ShaderNodeLayerWeight")
    lw.inputs["Blend"].default_value = 0.5
    inv = nodes_math(nt, "SUBTRACT", 1.0, lw.outputs["Facing"])
    return nodes_math(nt, "POWER", inv, power)


def lit_wiring(nt, b, base_socket, grp, dim_k=0.8, glow=1.4):
    """Base colour dimmed unless lit; lit tissue turns toward the highlight colour and glows, most at its rim."""
    gn = nt.nodes.new("ShaderNodeGroup")
    gn.node_tree = grp
    lit, dim = gn.outputs["Lit"], gn.outputs["Dim"]
    unl = nodes_math(nt, "SUBTRACT", 1.0, lit)
    darken = nodes_math(nt, "SUBTRACT", 1.0, nodes_math(nt, "MULTIPLY", nodes_math(nt, "MULTIPLY", dim, unl), dim_k))
    mul = nt.nodes.new("ShaderNodeMix")
    mul.data_type = "RGBA"
    mul.blend_type = "MULTIPLY"
    mul.inputs["Factor"].default_value = 1.0
    nt.links.new(base_socket, mul.inputs["A"])
    cmb = nt.nodes.new("ShaderNodeCombineColor")
    for i in range(3):
        nt.links.new(darken, cmb.inputs[i])
    nt.links.new(cmb.outputs[0], mul.inputs["B"])
    tint = nt.nodes.new("ShaderNodeMix")
    tint.data_type = "RGBA"
    nt.links.new(nodes_math(nt, "MULTIPLY", lit, 0.85), tint.inputs["Factor"])
    nt.links.new(mul.outputs["Result"], tint.inputs["A"])
    nt.links.new(gn.outputs["Color"], tint.inputs["B"])
    nt.links.new(tint.outputs["Result"], b.inputs["Base Color"])
    nt.links.new(gn.outputs["Color"], b.inputs["Emission Color"])
    strength = nodes_math(nt, "MULTIPLY", lit, nodes_math(nt, "ADD", 0.04, nodes_math(nt, "MULTIPLY", rim(nt), glow)))
    nt.links.new(strength, b.inputs["Emission Strength"])
    return gn


def tissue(name, rgb, grp, rough=0.32, sss=0.25, coat=0.7, scale=0.0015, bump=0.25, noise=600.0, var=0.14,
           fibres=False):
    """Wet, glossy tissue (a clear coat over it), a little mottled, lit by the highlight group."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.08
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.25, 0.2)
    b.inputs["Subsurface Scale"].default_value = scale
    b.inputs["Specular IOR Level"].default_value = 0.6
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nz = nt.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = noise
    nz.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = bump * LOOK.get("bump_k", 1.0)
    bp.inputs["Distance"].default_value = 0.0004
    if fibres:  # muscle fibres on the cut face
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (1.0, 1.0, 7.0)
        nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
        wv = nt.nodes.new("ShaderNodeTexWave")
        wv.inputs["Scale"].default_value = 420
        wv.inputs["Distortion"].default_value = 9
        wv.inputs["Detail"].default_value = 3
        nt.links.new(mp.outputs[0], wv.inputs["Vector"])
        h = nodes_math(nt, "ADD", nz.outputs["Fac"], nodes_math(nt, "MULTIPLY", wv.outputs["Fac"], 0.18))
        nt.links.new(h, bp.inputs["Height"])
    else:
        nt.links.new(nz.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    nz2 = nt.nodes.new("ShaderNodeTexNoise")
    nz2.inputs["Scale"].default_value = noise / 12
    nt.links.new(tc.outputs["Object"], nz2.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (*[c * (1 - var) for c in rgb], 1)
    ramp.color_ramp.elements[1].color = (*[min(1.0, c * (1 + var)) for c in rgb], 1)
    nt.links.new(nz2.outputs["Fac"], ramp.inputs["Fac"])
    base = ramp.outputs["Color"]
    if LOOK.get("side_tint"):  # the diagram colours: right side blue, left side red
        gp = nt.nodes.new("ShaderNodeGroup")
        gp.node_tree = grp
        kr, kl = LOOK["side_tint"]
        for ids, k, rgb in ((RIGHT_IDS, kr, (0.035, 0.075, 0.42)), (LEFT_IDS, kl, (0.45, 0.012, 0.02))):
            mx = nt.nodes.new("ShaderNodeMix")
            mx.data_type = "RGBA"
            nt.links.new(nodes_math(nt, "MULTIPLY", part_in(nt, gp.outputs["Part"], ids), k), mx.inputs["Factor"])
            nt.links.new(base, mx.inputs["A"])
            mx.inputs["B"].default_value = (*rgb, 1)
            base = mx.outputs["Result"]
    gn = lit_wiring(nt, b, base, grp)
    if BUILD and LOOK.get("reveal"):
        vis, edge = reveal(nt, gn.outputs["Show"])
        nt.links.new(vis, b.inputs["Alpha"])
        old = b.inputs["Emission Strength"].links[0].from_socket
        nt.links.new(nodes_math(nt, "ADD", old, nodes_math(nt, "MULTIPLY", edge, 8.0)), b.inputs["Emission Strength"])
    elif BUILD:
        nt.links.new(gn.outputs["Show"], b.inputs["Alpha"])
    return m


def principled(name, rgb, rough, emit=0.0, coat=0.3, sss=0.0, sss_r=(1.0, 0.4, 0.3), sss_s=0.002, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = 0.1
    b.inputs["Subsurface Weight"].default_value = sss
    b.inputs["Subsurface Radius"].default_value = sss_r
    b.inputs["Subsurface Scale"].default_value = sss_s
    b.inputs["Emission Color"].default_value = (*rgb, 1)
    b.inputs["Emission Strength"].default_value = emit
    b.inputs["Alpha"].default_value = alpha
    if alpha < 1:
        m.surface_render_method = "BLENDED"
    return m


def glossy_skin(name, grp):
    """The see-through front wall: a clear, wet skin tinted by the blood under it (blue over the venae cavae and the
    pulmonary trunk, red elsewhere), brightest at its edges (the rim light), fading when something is lit."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = True
    m.use_transparency_overlap = False
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["Coat Weight"].default_value = 1.0
    b.inputs["Coat Roughness"].default_value = 0.04
    gn = nt.nodes.new("ShaderNodeGroup")
    gn.node_tree = grp
    # blue over the oxygen-poor vessels (parts 6-10), red elsewhere
    p = gn.outputs["Part"]
    blue = nodes_math(nt, "MULTIPLY", nodes_math(nt, "GREATER_THAN", p, 5.5), nodes_math(nt, "LESS_THAN", p, 10.5))
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(blue, mix.inputs["Factor"])
    mix.inputs["A"].default_value = (0.55, 0.04, 0.05, 1)
    mix.inputs["B"].default_value = (0.05, 0.12, 0.6, 1)
    nt.links.new(mix.outputs["Result"], b.inputs["Base Color"])
    nt.links.new(mix.outputs["Result"], b.inputs["Emission Color"])
    r = rim(nt, 2.2)
    nt.links.new(nodes_math(nt, "MULTIPLY", r, 0.6), b.inputs["Emission Strength"])
    # alpha: a faint body, solid-ish at the rim; less of it while something inside is lit
    a = nodes_math(nt, "ADD", 0.05, nodes_math(nt, "MULTIPLY", r, 0.22))
    keep = nodes_math(nt, "SUBTRACT", 1.0, nodes_math(nt, "MULTIPLY", gn.outputs["Dim"], 0.55))
    alpha = nodes_math(nt, "MULTIPLY", a, keep)
    if "shell" in LOOK:
        alpha = nodes_math(nt, "MULTIPLY", alpha, LOOK["shell"])
    if BUILD and LOOK.get("reveal"):
        alpha = nodes_math(nt, "MULTIPLY", alpha, reveal(nt, gn.outputs["Show"])[0])
    elif BUILD:
        alpha = nodes_math(nt, "MULTIPLY", alpha, gn.outputs["Show"])
    nt.links.new(alpha, b.inputs["Alpha"])
    return m


def halo_mat(name, rgb, strength):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    r = rim(nt, 3.0)
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*rgb, 1)
    em.inputs["Strength"].default_value = strength
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(nodes_math(nt, "MULTIPLY", r, 0.5), mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    nt.links.new(mix.outputs[0], out.inputs[0])
    m.surface_render_method = "BLENDED"
    return m


# --- the heart -----------------------------------------------------------------------------------------------------------
def mesh_from(name, verts, faces, part):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts))
    me.vertices.foreach_set("co", verts.ravel())
    me.loops.add(faces.size)
    me.loops.foreach_set("vertex_index", faces.ravel())
    me.polygons.add(len(faces))
    me.polygons.foreach_set("loop_start", np.arange(0, faces.size, 3))
    me.polygons.foreach_set("loop_total", np.full(len(faces), 3))
    me.update()
    me.validate()
    me.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    at = me.attributes.new("part", "FLOAT", "FACE")  # per face, so a highlight never bleeds across a border
    at.data.foreach_set("value", part[faces[:, 0]].astype(np.float32))
    return me


def load_heart(grp):
    d = np.load(ROOT / "assets" / "models" / "heart_cutaway.npz")
    verts, faces = d["verts"], d["faces"]
    part = d["part"]
    if spec.get("papillary"):  # the cones scripts/build_heart_cutaway.py adds (0.42 cm wide at the wall, 0.16 at the tip)
        part = part.copy()
        for pp in FR["paps"].values():
            a, b = np.array(pp["base"]), np.array(pp["tip"])
            ab = b - a
            u = np.clip((verts - a) @ ab / (ab @ ab), 0, 1.2)
            r = np.linalg.norm(verts - (a + u[:, None] * ab), axis=1)
            part[(u > 0.2) & (r < (0.0042 + (0.0016 - 0.0042) * np.minimum(u, 1.0)) + 0.0012)] = PARTS["papillary muscles"]
    me = mesh_from("heart", verts, faces, part)
    me.polygons.foreach_set("material_index", d["mat"].astype(np.int32))
    for m in (tissue("epi", (0.34, 0.018, 0.024), grp, 0.3, 0.25, coat=0.8),                   # outer surface
              tissue("endo", (0.48, 0.05, 0.055), grp, 0.25, 0.3, coat=0.9, noise=700, bump=0.45),  # chambers
              tissue("cut", (0.24, 0.006, 0.012), grp, 0.45, 0.15, coat=0.3, scale=0.0008, fibres=True, bump=0.2),
              tissue("oxy", (0.55, 0.02, 0.018), grp, 0.25, 0.25, coat=0.85),                  # aorta, pulmonary veins
              tissue("deoxy", (0.025, 0.07, 0.5), grp, 0.25, 0.2, coat=0.85)):                  # venae cavae, trunk
        me.materials.append(m)
    o = bpy.data.objects.new("heart", me)
    scene.collection.objects.link(o)
    o.shape_key_add(name="Basis")
    keys = []
    for k in ("dA", "dV"):
        sk = o.shape_key_add(name=k)
        sk.data.foreach_set("co", (verts + d[k]).ravel())
        keys.append(sk)
    sm = o.modifiers.new("smooth", "SMOOTH")
    sm.factor, sm.iterations = 0.5, 2
    sv, sf = d["shell_verts"], d["shell_faces"]
    sme = mesh_from("shell", sv, sf, d["shell_part"])
    sme.materials.append(glossy_skin("skin", grp))
    so = bpy.data.objects.new("shell", sme)
    scene.collection.objects.link(so)
    so.shape_key_add(name="Basis")
    for k in ("dA", "dV"):
        sk = so.shape_key_add(name=k)
        sk.data.foreach_set("co", (sv + d["shell_" + k]).ravel())
        keys.append(sk)
    sm = so.modifiers.new("smooth", "SMOOTH")
    sm.factor, sm.iterations = 0.5, 2
    return o, so, keys


def basis(n, toward):
    n = V(n).normalized()
    e1 = V(toward) - n * V(toward).dot(n)
    e1.normalize()
    return n, e1, n.cross(e1)


class Leaflets:
    """A valve's cusps as one mesh, reshaped every frame (from the heartbeat One Take v2). kind "av" (tricuspid,
    mitral: they hang into the ventricle when open and meet when shut) or "sl" (pulmonary, aortic: three half-moon
    pockets pressed to the wall when open, meeting in the middle when shut)."""

    NU, NS = 40, 14

    def __init__(self, name, fr, kind, toward, arcs, mat, r_scale=1.0):
        self.name, self.kind = name, kind
        self.c = V(fr["c"])
        self.R = fr["r"] * r_scale
        self.n, self.e1, self.e2 = basis(fr["n"], toward)
        self.arcs = arcs
        self.me = bpy.data.meshes.new(name)
        verts, faces = [], []
        for li in range(len(arcs)):
            base = li * self.NU * self.NS
            verts += [(0, 0, 0)] * (self.NU * self.NS)
            for i in range(self.NU - 1):
                for j in range(self.NS - 1):
                    a = base + i * self.NS + j
                    faces.append((a, a + self.NS, a + self.NS + 1, a + 1))
        self.me.from_pydata(verts, [], faces)
        for p in self.me.polygons:
            p.use_smooth = True
        self.me.materials.append(mat)
        self.o = bpy.data.objects.new(name, self.me)
        scene.collection.objects.link(self.o)
        so = self.o.modifiers.new("solid", "SOLIDIFY")
        so.thickness = 0.0006 if kind == "av" else 0.0005
        so.offset = 0.0
        sub = self.o.modifiers.new("sub", "SUBSURF")
        sub.levels, sub.render_levels = 1, 1
        self.free = []
        self.mids = []

    def d(self, th):
        return self.e1 * math.cos(th) + self.e2 * math.sin(th)

    def update(self, openness):
        o = max(0.0, min(1.0, openness))
        R, n, c = self.R, self.n, self.c
        co = []
        self.free, self.mids = [], []
        for (a0, a1, Lf, q_off) in self.arcs:
            q = c + self.e1 * (q_off * R)
            edge = []
            for i in range(self.NU):
                u = i / (self.NU - 1)
                th = math.radians(lerp(a0, a1, u))
                dr = self.d(th)
                hump = math.sin(math.pi * u)
                if self.kind == "av":
                    H_ = c + dr * R
                    g = 1 - 0.96 * hump ** 0.55
                    Fc = q + (H_ - q) * g + n * (0.32 * R * Lf * hump ** 0.8)
                    Fo = H_ + n * (0.98 * R * Lf) - dr * (0.42 * R * (0.35 + 0.65 * hump))
                    F = Fc.lerp(Fo, o)
                    bul = -n * (0.2 * R * (1 - o)) + dr * (0.06 * R * o)
                else:
                    H_ = c + dr * R + n * (0.55 * R - 0.95 * R * hump)
                    g = 1 - 0.985 * hump ** 0.7
                    Fc = c + n * (0.38 * R) + dr * (R * g)
                    Fo = c + n * (0.75 * R) + dr * (0.9 * R) + n * (0.2 * R * hump)
                    F = Fc.lerp(Fo, o)
                    bul = -n * (0.28 * R * (1 - o) * hump) + dr * (0.05 * R * o * hump)
                scal = 1.0 - (0.09 * math.sin(3 * math.pi * u) ** 2 if self.kind == "av" else 0.0)
                for j in range(self.NS):
                    s = j / (self.NS - 1) * scal
                    p = H_.lerp(F, s) + bul * math.sin(math.pi * s) * (hump if self.kind == "av" else 1.0)
                    co.extend(p)
                    if j == self.NS - 1:
                        edge.append(p)
                    if i == self.NU // 2 and j == self.NS // 2:
                        self.mids.append(p.copy())  # the middle of each cusp (a note's pin)
            self.free.append(edge)
        self.me.vertices.foreach_set("co", co)
        self.me.update()


def ring(name, c, n, R, minor, mat, toward):
    n_, e1, e2 = basis(n, toward)
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = minor
    cu.bevel_resolution = 3
    sp = cu.splines.new("POLY")
    pts = [V(c) + (e1 * math.cos(2 * math.pi * i / 96) + e2 * math.sin(2 * math.pi * i / 96)) * R for i in range(97)]
    sp.points.add(len(pts) - 1)
    for p_, q in zip(sp.points, pts):
        p_.co = (*q, 1)
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    scene.collection.objects.link(o)
    return o


class Chordae:
    """The cords from the AV cusps' free edges to the papillary muscles: slack when the valve is open, taut shut."""

    def __init__(self, name, mat, pairs):
        self.cu = bpy.data.curves.new(name, "CURVE")
        self.cu.dimensions = "3D"
        self.cu.bevel_depth = 0.00014
        self.cu.bevel_resolution = 2
        self.cu.materials.append(mat)
        self.pairs = pairs
        for _ in pairs:
            sp = self.cu.splines.new("POLY")
            sp.points.add(4)
        self.o = bpy.data.objects.new(name, self.cu)
        scene.collection.objects.link(self.o)

    def update(self, tips, openness):
        for sp, (lf, li, ei, pk) in zip(self.cu.splines, self.pairs):
            a, b = lf.free[li][ei], tips[pk]
            for k, p in enumerate(sp.points):
                u = k / 4
                q = a.lerp(b, u) + Vector((0, 0.3, -1)).normalized() * (0.036 * (a - b).length * openness) * math.sin(math.pi * u)
                p.co = (*q, 1)


def rbc_mesh(name, mat, seg=20):
    """A biconcave disc (Evans-Fung profile), radius 1."""
    bm = bmesh.new()
    rings = 10
    prof = []
    for i in range(rings + 1):
        r = math.sin(math.pi / 2 * i / rings)
        x2 = r * r
        h = 0.5 * math.sqrt(max(0.0, 1 - x2)) * (0.207 + 2.003 * x2 - 1.123 * x2 * x2)
        prof.append((r, max(h, 0.02 if i < rings else 0.0)))
    top, bot = [], []
    for i, (r, h) in enumerate(prof):
        rt, rb = [], []
        for k in range(seg):
            a = 2 * math.pi * k / seg
            rt.append(bm.verts.new((r * math.cos(a), r * math.sin(a), h)))
            if i < rings:
                rb.append(bm.verts.new((r * math.cos(a), r * math.sin(a), -h)))
        top.append(rt)
        bot.append(rb if i < rings else rt)
    for ringset, flip in ((top, False), (bot, True)):
        for i in range(rings):
            a_, b_ = ringset[i], ringset[i + 1]
            for k in range(seg):
                f = [a_[k], a_[(k + 1) % seg], b_[(k + 1) % seg], b_[k]]
                try:
                    bm.faces.new(f[::-1] if flip else f)
                except ValueError:
                    pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    me.materials.append(mat)
    return me


# --- the lungs (Z-Anatomy, moved and scaled to sit round this heart) --------------------------------------------------------
LOBES = ["Superior lobe of right lung", "Middle lobe of right lung", "Inferior lobe of right lung",
         "Superior lobe of left lung", "Inferior lobe of left lung"]
Z_HEART, LUNG_S = Vector((0.017, -0.029, 1.291)), 0.82  # the atlas heart's middle; its size against this one's
CUT_HEART = C((0.17, 0.98, 1.28))


def load_lungs():
    with bpy.data.libraries.load(str(ROOT / "assets" / "models" / "lungs.blend")) as (src, dst):
        dst.objects = [n for n in src.objects if n in LOBES]
    m = bpy.data.materials.new("lung")
    m.use_nodes = True
    m.surface_render_method = "BLENDED"
    m.use_backface_culling = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.62, 0.07, 0.12, 1)
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Coat Weight"].default_value = 0.8
    b.inputs["Coat Roughness"].default_value = 0.06
    b.inputs["Subsurface Weight"].default_value = 0.3
    b.inputs["Emission Color"].default_value = (1.0, 0.12, 0.25, 1)
    r = rim(nt, 2.0)
    glow = nt.nodes.new("ShaderNodeValue")
    glow.outputs[0].default_value = 0.0
    HL["lungs"] = glow.outputs[0]
    nt.links.new(nodes_math(nt, "MULTIPLY", r, nodes_math(nt, "ADD", 0.4, nodes_math(nt, "MULTIPLY", glow.outputs[0], 0.9))),
                 b.inputs["Emission Strength"])
    fade = nt.nodes.new("ShaderNodeValue")
    fade.outputs[0].default_value = 0.0
    HL["lung_alpha"] = fade.outputs[0]
    nt.links.new(nodes_math(nt, "MULTIPLY", nodes_math(nt, "ADD", 0.16, nodes_math(nt, "MULTIPLY", r, 0.55)), fade.outputs[0]),
                 b.inputs["Alpha"])
    out = []
    for o in dst.objects:
        if o is None:
            continue
        scene.collection.objects.link(o)
        o.data = o.data.copy()
        o.parent = None
        o.data.transform(Matrix.Rotation(math.radians(90), 4, "X"))  # the atlas lungs are stored y-up
        o.matrix_world = Matrix.Identity(4)
        o.data.transform(Matrix.Translation(CUT_HEART) @ Matrix.Scale(LUNG_S, 4) @ Matrix.Translation(-Z_HEART))
        o.data.materials.clear()
        o.data.materials.append(m)
        for p in o.data.polygons:
            p.use_smooth = True
        sub = o.modifiers.new("sub", "SUBSURF")
        sub.levels = sub.render_levels = 1
        out.append(o)
    return out


# --- stage -----------------------------------------------------------------------------------------------------------------
def backdrop():
    """The dark stage behind the heart: deep navy in the middle, near black at the edges, a faint warm glow where the
    heart sits."""
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.sqrt(((x - W * 0.5) / (W * 0.62)) ** 2 + ((y - H * 0.47) / (H * 0.5)) ** 2)
    k = np.clip(r, 0, 1)[..., None] ** 1.3
    mid, edge = np.array([0.020, 0.024, 0.060]), np.array([0.002, 0.002, 0.006])
    if spec.get("stage_rgb"):  # opt-in: e.g. the lighter navy of the Build it series
        mid, edge = np.array(spec["stage_rgb"]["mid"]), np.array(spec["stage_rgb"]["edge"])
    img = mid * (1 - k) + edge * k
    warm = np.exp(-(((x - W * 0.5) / (W * 0.3)) ** 2 + ((y - H * 0.5) / (H * 0.2)) ** 2))[..., None]
    img += warm * np.array([0.035, 0.004, 0.012])
    img += np.random.default_rng(3).normal(0, 0.0012, img.shape)
    rgba = np.concatenate([np.clip(img, 0, 1), np.ones((H, W, 1), np.float32)], -1)[::-1]
    im = bpy.data.images.new("backdrop", W, H, float_buffer=True)
    im.pixels.foreach_set(rgba.astype(np.float32).ravel())
    return im


def setup():
    scene.render.resolution_x, scene.render.resolution_y = W, H
    scene.render.engine = "BLENDER_EEVEE_NEXT"
    scene.eevee.taa_render_samples = min(spec.get("samples", 32), spec.get("max_samples", 16))  # 16 is clean here
    scene.eevee.use_raytracing = spec.get("raytracing", True)
    scene.eevee.use_shadows = True
    scene.render.film_transparent = True
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Punchy"
    scene.view_settings.exposure = spec.get("exposure", -0.6)
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    w = bpy.data.worlds.new("world")
    scene.world = w
    w.use_nodes = True
    w.node_tree.nodes["Background"].inputs[0].default_value = (0.03, 0.035, 0.07, 1)
    w.node_tree.nodes["Background"].inputs[1].default_value = 0.4
    scene.use_nodes = True
    ct = scene.node_tree
    for n_ in list(ct.nodes):
        ct.nodes.remove(n_)
    rl = ct.nodes.new("CompositorNodeRLayers")
    bg = ct.nodes.new("CompositorNodeImage")
    bg.image = backdrop()
    a1 = ct.nodes.new("CompositorNodeAlphaOver")
    ct.links.new(bg.outputs[0], a1.inputs[1])
    ct.links.new(rl.outputs["Image"], a1.inputs[2])
    gl = ct.nodes.new("CompositorNodeGlare")
    gl.glare_type, gl.quality, gl.threshold, gl.size, gl.mix = "FOG_GLOW", "HIGH", 0.75, 8, LOOK.get("glare_mix", -0.55)
    ct.links.new(a1.outputs[0], gl.inputs["Image"])
    comp = ct.nodes.new("CompositorNodeComposite")
    comp.use_alpha = False
    ct.links.new(gl.outputs[0], comp.inputs["Image"])


def area(name, power, size, colour):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = power, size, colour
    o = bpy.data.objects.new(name, ld)
    scene.collection.objects.link(o)
    return o


def aim(o, loc, target, up=Vector((0, 0, 1))):
    o.location = loc
    f = (V(target) - V(loc)).normalized()
    r = f.cross(up)
    if r.length < 1e-6:
        r = f.cross(Vector((0, 1, 0)))
    r.normalize()
    u = r.cross(f)
    o.rotation_euler = Matrix((r, u, -f)).transposed().to_euler()


# --- the places (cm) ------------------------------------------------------------------------------------------------------
def cmv(p):
    return V(p) / CM


M_, A_, P_, T_ = (cmv(FR[k]["c"]) for k in ("mitral", "aortic", "pulmonary", "tricuspid"))
RA, RV, LA, LV = (cmv(FR["chambers"][k]) for k in ("ra", "rv", "la", "lv"))
SVC, IVC = [cmv(p) for p in FR["svc"]], [cmv(p) for p in FR["ivc"]]
PT, LPA, RPA = [cmv(p) for p in FR["pt"]], [cmv(p) for p in FR["lpa"]], [cmv(p) for p in FR["rpa"]]
PVS = [[cmv(p) for p in pv] for pv in FR["pvs"]]
AORTA = [cmv(p) for p in FR["aorta"]]
RVOT, LVOT = [cmv(p) for p in FR["rvot"]], [cmv(p) for p in FR["lvot"]]
Mn, An, Pn, Tn = (V(FR[k]["n"]) for k in ("mitral", "aortic", "pulmonary", "tricuspid"))

# camera views: (target cm, distance cm, yaw deg (+: from the patient's left), pitch deg (+: from above))
VIEWS = {
    "far": ((0.6, 0.9, 1.6), 190.0, -14.0, 8.0),
    "hook": ((0.5, 0.9, 7.6), 70.0, -4.0, 6.0),
    "wide": ((0.5, 0.9, 7.4), 76.0, 0.0, 5.0),
    "cava": ((-2.6, 0.9, 2.4), 46.0, -12.0, 4.0),
    "ra": ((-2.6, 0.8, 2.0), 30.0, -8.0, 6.0),
    "tricuspid": (tuple(T_ + V((0.3, 0.0, -0.4))), 21.0, 20.0, -24.0),
    "rv": ((-0.9, 0.4, -0.6), 34.0, 0.0, 6.0),
    "pulmonary": (tuple(P_ + V((0.0, 0.0, 0.0))), 20.0, 10.0, 42.0),
    "pt": ((1.0, 1.2, 4.6), 52.0, 0.0, 10.0),
    "lungs": ((0.3, 1.0, 2.0), 125.0, 0.0, 5.0),
    "pvs": ((3.0, 2.4, 3.4), 42.0, 52.0, 18.0),
    "la": ((2.4, 1.9, 3.0), 30.0, 18.0, 12.0),
    "mitral": (tuple(M_ + V((0.0, 0.0, -0.3))), 21.0, -4.0, -18.0),
    "lv": ((1.0, 0.7, -0.9), 40.0, 4.0, 5.0),
    "aortic": (tuple(A_ + V((0.0, 0.0, 0.0))), 20.0, -8.0, 45.0),
    "aorta": ((0.9, 1.8, 5.0), 50.0, -6.0, 6.0),
    "valves": ((0.4, 0.9, 2.4), 40.0, 0.0, 12.0),
    # fmt-types-85 v2
    "strings": ((0.3, 0.8, -0.4), 44.0, 0.0, 10.0),      # both ventricles, their cords and papillary muscles
    "semilunar": ((1.0, 0.4, 2.9), 32.0, 0.0, 38.0),     # the two exits, from above and in front
    # Build a heart (Dec 21, 2026): the half-built heart, framed while there's no vessels above it yet
    "build_low": ((0.4, 0.8, -0.2), 46.0, -6.0, 6.0),     # the ventricles
    "build_mid": ((0.4, 0.9, 1.6), 54.0, -6.0, 6.0),      # four chambers and the valves
}


def view_vec(v):
    tgt, d, yaw, pitch = VIEWS[v] if isinstance(v, str) else v
    return np.array([*tgt, d, yaw, pitch], float)


def eye_of(s):
    tgt = V(s[:3])
    d, yaw, pitch = s[3], math.radians(s[4]), math.radians(s[5])
    return tgt, tgt + V((math.sin(yaw) * math.cos(pitch), -math.cos(yaw) * math.cos(pitch), math.sin(pitch))) * d


# --- times ------------------------------------------------------------------------------------------------------------------
def T(x, sh):
    """A show time: seconds after its event, or "L2", "E2", "L2@0.5", "END", with "+0.3" / "-0.3"."""
    if isinstance(x, (int, float)):
        return float(x)
    m = re.fullmatch(r"(END|([LE])(\d+)(?:@([\d.]+))?)([+-][\d.]+)?", x)
    assert m, x
    beats = sh.get("beats") or [[2.2 * i, 2.2 * i + 2.0] for i in range(8)]
    if m.group(1) == "END":
        v = sh.get("end", 4.0)
    else:
        s, e = beats[min(int(m.group(3)) - 1, len(beats) - 1)]
        v = s + (e - s) * float(m.group(4)) if m.group(4) else (s if m.group(2) == "L" else e)
    return v + (float(m.group(5)) if m.group(5) else 0.0)


# --- build mode (opt-in) ----------------------------------------------------------------------------------------------------
APPEAR, BEAT0, FLASH_END = {}, None, 0.0
if BUILD:
    for sg_ in TL:
        if sg_["kind"] == "flash":
            FLASH_END = sg_["end"]
        if sg_["kind"] != "type":
            continue
        sh_ = SHOWS.get(sg_["name"], {})
        ev_ = sg_["start"] + 0.45
        for tm, names in sh_.get("appear", []):
            for nm in names:
                APPEAR.setdefault(nm, ev_ + T(tm, sh_))
        if "beat" in sh_ and BEAT0 is None:
            BEAT0 = ev_ + T(sh_["beat"], sh_)
    _phases_free = phases

    def phases(t, rate=1.0):  # noqa: F811  the hook beats; then still until the show's "beat", then beating again
        if t < FLASH_END:
            return _phases_free(t, rate)
        if BEAT0 is None or t < BEAT0:
            return dict(atria=0.0, vent=0.0, av=1.0, sl=0.0)
        return _phases_free(t - BEAT0, rate)


def shown_level(name, t):
    """Build mode: how much of a thing is there at video time t (all of it during the hook)."""
    if not BUILD or t < FLASH_END:
        return 1.0
    a = APPEAR.get(name)
    return 0.0 if a is None else span(t, a, a + LOOK.get("fade", 0.45))


# --- main ---------------------------------------------------------------------------------------------------------------------
def main():
    for o in list(bpy.data.objects):
        bpy.data.objects.remove(o)
    setup()
    grp = hl_group()
    heart, skin, keys = load_heart(grp)
    leaf_rgb = (0.5, 0.12, 0.13)
    leaf_mats = {}
    for v in VALVES:
        m = principled(v, leaf_rgb, 0.35, coat=0.6, sss=0.35, sss_r=(1.0, 0.4, 0.3), sss_s=0.0004)
        m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (*GOLD, 1)
        leaf_mats[v] = m
    cord_m = principled("cord", (0.5, 0.2, 0.18), 0.45, coat=0.3, sss=0.3)
    ring_m = principled("ring", (0.55, 0.22, 0.2), 0.4, coat=0.4, sss=0.3)
    ao_c = V(FR["aortic"]["c"])
    mit = Leaflets("mitral", FR["mitral"], "av", ao_c - V(FR["mitral"]["c"]),
                   [(-62, 62, 1.0, -0.28), (72, 288, 0.72, -0.28)], leaf_mats["mitral valve"])
    tri = Leaflets("tricuspid", FR["tricuspid"], "av", Vector((0, -1, 0)),
                   [(-75, 62, 1.0, 0.0), (70, 172, 0.85, 0.0), (180, 278, 0.8, 0.0)], leaf_mats["tricuspid valve"])
    aov = Leaflets("aortic", FR["aortic"], "sl", Vector((0, -1, 0)),
                   [(-58, 58, 1, 0), (62, 178, 1, 0), (182, 298, 1, 0)], leaf_mats["aortic valve"], r_scale=1.08)
    pv = Leaflets("pulmonary", FR["pulmonary"], "sl", Vector((0, -1, 0)),
                  [(-58, 58, 1, 0), (62, 178, 1, 0), (182, 298, 1, 0)], leaf_mats["pulmonary valve"], r_scale=1.03)
    LEAF = {"tricuspid valve": tri, "pulmonary valve": pv, "mitral valve": mit, "aortic valve": aov}
    for v_ in (mit, tri):
        ring(v_.name + " ring", v_.c, v_.n, v_.R, 0.00045, ring_m, v_.e1)
    paps = FR["paps"]
    tips0 = {k: V(v["tip"]) for k, v in paps.items()}
    dVt = {k: V(v["dV"]) for k, v in paps.items()}
    mit.update(1.0)
    tri.update(1.0)
    pairs = []
    for li in (0, 1):
        for ei in range(3, Leaflets.NU - 3, 4):
            a = mit.free[li][ei]
            pairs.append((mit, li, ei, min(("lv_al", "lv_pm"), key=lambda k: (tips0[k] - a).length)))
    for li, key in ((0, "rv_ant"), (1, "rv_sep"), (2, "rv_inf")):
        for ei in range(3, Leaflets.NU - 3, 5):
            pairs.append((tri, li, ei, key))
    chords = Chordae("chordae", cord_m, pairs)
    lungs = load_lungs()

    # --- the blood: every cell runs the whole loop (vena cava -> right heart -> a lung -> a pulmonary vein -> left
    # heart -> aorta), held back at each valve while it is shut; blue until the middle of the lung, then red
    right_in = {"svc": [SVC[2], SVC[1], SVC[0]], "ivc": [IVC[2], IVC[1], IVC[0]]}
    right = [RA + V((0.2, -0.2, 0.2)), T_ - Tn * 0.7, T_ + Tn * 0.7, RV + V((0.1, 0.0, -0.3)), RVOT[1], P_ - Pn * 0.8,
             P_ + Pn * 0.5, PT[1], PT[2]]
    lung_l = [LPA[1], LPA[2], V((8.0, 1.0, 7.4)), V((9.2, 1.4, 4.6)), V((8.4, 2.2, 1.6)), V((6.6, 2.9, 2.4))]
    lung_r = [RPA[1], RPA[2], RPA[3], V((-8.0, 2.4, 7.2)), V((-9.6, 2.2, 3.8)), V((-8.2, 3.6, 0.8)), V((-3.0, 5.2, 1.8))]
    pv_l = [[PVS[0][2], PVS[0][1], PVS[0][0]], [PVS[1][2], PVS[1][1], PVS[1][0]]]
    pv_r = [[PVS[2][2], PVS[2][1], PVS[2][0]], [PVS[3][2], PVS[3][1], PVS[3][0]]]
    left = [LA + V((0.3, 0.0, 0.1)), M_ - Mn * 0.7, M_ + Mn * 0.7, LV + V((0.3, -0.1, 0.4)), LV + V((-0.5, 0.0, 1.4)),
            A_ - An * 0.8, A_ + An * 0.5] + AORTA[2:]
    routes = []
    for vin in ("svc", "ivc"):
        for side in ("l", "r"):
            for k in (0, 1):
                lung = lung_l if side == "l" else lung_r
                pvp = (pv_l if side == "l" else pv_r)[k]
                pts = catmull(right_in[vin] + right + lung[1:] + pvp + left, 8)
                poly = Poly(pts)
                s_of = {"tv": poly.near(T_), "pv": poly.near(P_), "mv": poly.near(M_), "av": poly.near(A_),
                        "pt": poly.near(PT[2]), "lung": poly.near(lung[-2]), "pvin": poly.near(pvp[0]),
                        "pvend": poly.near(pvp[-1]), "ra": poly.near(right[0]), "rv": poly.near(right[3]),
                        "la": poly.near(left[0]), "lv": poly.near(left[3]), "lungmid": poly.near(lung[len(lung) // 2])}
                routes.append((poly, s_of))
    N = 260
    rng = np.random.default_rng(7)
    route_of = rng.integers(0, len(routes), N)
    s = np.array([rng.uniform(0, routes[r][0].L) for r in route_of])
    nF = TOTAL + 1
    pos = np.zeros((nF, N))

    def speed(r, x, ph):
        """cm per second at x cm along route r, with the heart in phase ph (the playback is slowed down)."""
        so = routes[r][1]
        if x < so["tv"]:      # venae cavae, right atrium: fills while the tricuspid is open
            return 2.4 + 6.0 * ph["av"] * (0.4 + ph["atria"])
        if x < so["pv"]:      # right ventricle: out when it squeezes
            return 1.2 + 16.0 * ph["sl"] * ph["vent"]
        if x < so["pvin"]:    # pulmonary arteries, lungs
            return 5.0 + 10.0 * ph["sl"]
        if x < so["mv"]:      # pulmonary veins, left atrium
            return 2.6 + 6.0 * ph["av"] * (0.4 + ph["atria"])
        if x < so["av"]:      # left ventricle
            return 1.2 + 18.0 * ph["sl"] * ph["vent"]
        return 6.0 + 14.0 * ph["sl"]

    def gate(r, x, nx, ph):
        """A shut valve holds the cell just before it."""
        so = routes[r][1]
        for k, op in (("tv", ph["av"]), ("mv", ph["av"]), ("pv", ph["sl"]), ("av", ph["sl"])):
            if x < so[k] <= nx and op < 0.35:
                return min(nx, so[k] - 0.15 - 0.25 * hashf(int(x * 13), 3))
        return nx

    seg_rate = []  # the hook plays the blood faster
    for f in range(nF):
        t = f / FPS
        fl = next((sg for sg in TL if sg["kind"] == "flash"), None)
        seg_rate.append(2.2 if fl and t < fl["end"] else 1.0)
    for f in range(nF):
        t = f / FPS
        ph = phases(t)
        dt = seg_rate[f] / FPS
        for i in range(N):
            r = route_of[i]
            x = s[i]
            nx = x + speed(r, x, ph) * dt * (0.75 + 0.5 * hashf(i, 4))
            nx = gate(r, x, nx, ph)
            if nx > routes[r][0].L:
                nx -= routes[r][0].L
            s[i] = nx
        pos[f] = s
    oxy_m = principled("rbc_oxy", (0.85, 0.03, 0.02), 0.25, emit=0.7, coat=0.6, sss=0.3, sss_r=(1.0, 0.2, 0.1), sss_s=0.0003)
    deo_m = principled("rbc_deoxy", (0.04, 0.16, 1.0), 0.25, emit=0.9, coat=0.6, sss=0.3, sss_r=(0.3, 0.4, 1.0), sss_s=0.0003)
    oxy_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (1.0, 0.06, 0.03, 1)
    deo_m.node_tree.nodes["Principled BSDF"].inputs["Emission Color"].default_value = (0.1, 0.32, 1.0, 1)
    me_oxy, me_deo = rbc_mesh("rbc_oxy", oxy_m), rbc_mesh("rbc_deoxy", deo_m)
    cells = []
    for i in range(N):
        o = bpy.data.objects.new(f"cell{i}", me_deo)
        scene.collection.objects.link(o)
        cells.append(o)
    offs = [(Vector((hashf(i, 5) - 0.5, hashf(i, 6) - 0.5, hashf(i, 7) - 0.5)).normalized() * (0.15 + 0.5 * hashf(i, 8)),
             Vector((hashf(i, 9), hashf(i, 10), hashf(i, 11))) * 6.28) for i in range(N)]

    def wide_at(x, so):
        """How far a cell may stray from the line (cm): wide in the chambers and the lungs, narrow in vessels."""
        near = lambda k, r0: max(0.0, 1 - abs(x - so[k]) / r0)  # noqa: E731
        w = 0.35 + 0.9 * max(near("ra", 1.6), near("rv", 2.2), near("la", 1.4), near("lv", 2.4))
        return w + 2.6 * max(0.0, 1 - abs(x - so["lungmid"]) / 5.0)

    # --- lights, camera
    key = area("key", 60, 1.0, (1.0, 0.93, 0.86))
    rim_l = area("rim", 90, 0.7, (0.55, 0.72, 1.0))
    rim2 = area("rim2", 50, 0.7, (1.0, 0.45, 0.5))
    fill = area("fill", 18, 1.5, (0.9, 0.92, 1.0))
    cam_d = bpy.data.cameras.new("cam")
    cam_d.sensor_fit = "VERTICAL"
    cam_d.sensor_height = 24
    cam_d.lens = 50
    cam_d.clip_start = 0.002
    cam = bpy.data.objects.new("cam", cam_d)
    scene.collection.objects.link(cam)
    scene.camera = cam

    # anchors for pins (cm), the cusps' middles come from the leaflets every frame
    ANCH = {
        "svc": SVC[1] + V((0.0, -0.4, 0.0)), "ivc": IVC[1] + V((0.0, -0.6, 0.0)), "ra": RA + V((-0.3, 0.6, 0.0)),
        "rv": RV + V((-0.5, 0.5, -0.8)), "rv_wall": cmv(FR["rv_wall"]), "septum": cmv(FR["septum"]),
        "tricuspid": T_, "pulmonary": P_, "mitral": M_, "aortic": A_,
        "pt": PT[1] + V((0.0, -0.4, 0.0)), "lpa": LPA[2] + V((-0.3, 0.0, 0.1)), "rpa": RPA[3] + V((0.3, 0.0, 0.0)),
        "pv1": PVS[0][1], "pv2": PVS[1][1], "pv3": PVS[2][1], "pv4": PVS[3][1],
        "la": LA + V((0.4, 0.0, 0.3)), "lv": LV + V((0.6, 0.3, -1.0)), "lv_wall": cmv(FR["lv_wall"]),
        "aorta": AORTA[2] + V((0.0, -0.5, 0.0)), "arch": AORTA[4] + V((0.0, -0.4, 0.5)),
        "lung_r": V((-8.6, -1.0, 5.0)), "lung_l": V((8.4, -1.0, 4.0)),
        # fmt-types-85 v2: a papillary muscle's tip on each side, and the middle of the cords running up from it
        "pap_r": cmv(FR["paps"]["rv_ant"]["tip"]), "pap_l": cmv(FR["paps"]["lv_al"]["tip"]),
        "cords_r": (T_ + cmv(FR["paps"]["rv_ant"]["tip"])) / 2, "cords_l": (M_ + cmv(FR["paps"]["lv_al"]["tip"])) / 2,
    }


    spark = None
    if BUILD:  # the SA node: a glowing spot in the right atrium's wall where the superior vena cava opens into it
        sa = V(FR["svc"][0]) + V((-0.004, -0.006, 0.0))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0042, segments=24, ring_count=12, location=sa)
        spark = bpy.context.active_object
        spark.name = "pacemaker"
        spark.data.materials.append(principled("pacemaker", GOLD, 0.3, emit=6.0, coat=0.0))
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0095, segments=24, ring_count=12, location=sa)
        halo = bpy.context.active_object
        halo.name = "pacemaker halo"
        halo.data.materials.append(halo_mat("pacemaker halo", GOLD, 4.0))
        halo.parent = spark
        halo.matrix_parent_inverse = spark.matrix_world.inverted()
        ANCH["pacemaker"] = sa / CM

    def build_apply(t):
        """Build mode: fade each part in as it's named; valves, cords, blood and the spark show when they're there."""
        if not BUILD:
            return
        for n in PARTS:
            HL["show:" + n].default_value = shown_level(n, t)
        for v in VALVES:
            lv_ = shown_level(v, t)
            leaf_mats[v].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = lv_
            LEAF[v].o.hide_render = lv_ < 0.02
        for v, nm in (("mitral valve", "mitral ring"), ("tricuspid valve", "tricuspid ring")):
            o_ = bpy.data.objects.get(nm)
            if o_:
                o_.hide_render = shown_level(v, t) < 0.5
        chords.o.hide_render = max(shown_level("mitral valve", t), shown_level("tricuspid valve", t)) < 0.5
        if shown_level("blood", t) < 0.5:
            for o_ in cells:
                o_.hide_render = True
        lv_ = shown_level("pacemaker", t)
        spark.hide_render = lv_ < 0.02
        for ch_ in spark.children:
            ch_.hide_render = lv_ < 0.02
        ph_ = phases(t)
        pulse = 1.0 if BEAT0 is None or t < BEAT0 else 0.4 + 2.2 * (1 - span(((t - BEAT0) % BEAT) / BEAT, 0.0, 0.12))
        b_ = spark.data.materials[0].node_tree.nodes["Principled BSDF"]
        b_.inputs["Emission Strength"].default_value = 6.0 * lv_ * pulse
        b_.inputs["Alpha"].default_value = lv_

    def anchor(name):
        if name[:-1] in ("tri", "mit", "pulv", "aov") and name[-1].isdigit():
            lf = {"tri": tri, "mit": mit, "pulv": pv, "aov": aov}[name[:-1]]
            return lf.mids[int(name[-1]) - 1]
        return ANCH[name] * CM

    # --- the timeline, frame by frame: which shot, its time, what's lit, where the camera is
    segs = TL
    types_ = [sg for sg in segs if sg["kind"] == "type"]
    flash = next((sg for sg in segs if sg["kind"] == "flash"), None)
    intro = next((sg for sg in segs if sg["kind"] == "intro"), None)
    grid = next((sg for sg in segs if sg["kind"] == "grid"), None)
    cam_keys = []  # (abs time, view vector, ease seconds)
    if flash:  # spec "hook_views" (opt-in): where the hook's push-in starts and ends (default far to hook)
        hv = spec.get("hook_views") or ["far", "hook"]
        cam_keys += [(0.0, view_vec(hv[0]), 0.01), (0.02, view_vec(hv[1]), 0.8)]
    if intro:
        cam_keys.append((intro["start"], view_vec("wide"), 1.2))
    for sg in types_:
        sh = SHOWS.get(sg["name"], {})
        ev = sg["start"] + 0.45
        for i, (tm, v) in enumerate(sh.get("views", [[0, "wide"]])):
            at = sg["start"] if i == 0 else ev + T(tm, sh)
            cam_keys.append((at, view_vec(v), 0.55 if i == 0 else 0.9))
    out_seg = next((sg for sg in segs if sg["kind"] == "outro"), None)
    if out_seg:
        cam_keys.append((out_seg["start"], view_vec("wide"), out_seg["end"] - out_seg["start"]))
    cam_keys.sort(key=lambda k: k[0])

    def camera_at(t):
        cur = cam_keys[0][1]
        for i, (at, v, ease) in enumerate(cam_keys):
            if t < at:
                break
            prev = cur
            u = span(t, at, at + ease)
            cur = prev + (v - prev) * u
        return cur

    def seg_at(t):
        return next((sg for sg in segs if sg["start"] <= t < sg["end"]), segs[-1] if segs else None)

    hook_order = [["superior vena cava", "inferior vena cava"], ["right atrium"], ["tricuspid valve"], ["right ventricle"],
                  ["pulmonary valve"], ["pulmonary trunk", "left pulmonary artery", "right pulmonary artery"],
                  ["pulmonary veins"], ["left atrium"], ["mitral valve"], ["left ventricle"], ["aortic valve"], ["aorta"]]

    def lit_at(t):
        """{name: (level, colour)} at video time t."""
        sg = seg_at(t)
        out = {}
        if sg is None:
            return out
        if sg["kind"] == "flash":  # the path lights up in order, fast (or the item's own "hook_lights")
            order = spec.get("hook_lights") or hook_order
            step = (sg["end"] - 0.35) / len(order)
            for i, names in enumerate(order):
                a = 0.1 + i * step
                lv_ = span(t, a, a + 0.12) * (1 - span(t, a + step, a + step + 0.35))
                for n in names:
                    out[n] = (max(lv_ * 0.9, out.get(n, (0, GOLD))[0]), GOLD)
            return out
        if sg["kind"] == "intro":  # "plus a valve trick": the four valves glint once
            for i, v in enumerate(VALVES):
                a = sg["start"] + 0.9 + 0.22 * i
                out[v] = (0.8 * span(t, a, a + 0.2) * (1 - span(t, a + 0.5, a + 0.9)), GOLD)
            return out
        if sg["kind"] != "type":
            return out
        sh = SHOWS.get(sg["name"], {})
        te = t - (sg["start"] + 0.45)
        for L in sh.get("lights", []):
            t0, t1 = T(L["when"][0], sh), T(L["when"][1], sh)
            lv_ = span(te, t0, t0 + 0.25) * (1 - span(te, t1, t1 + 0.35))
            col = COLORS[L.get("color", "gold")]
            for n in L["what"]:
                if lv_ > out.get(n, (0, col))[0]:
                    out[n] = (lv_, col)
        return out

    def apply_lights(lit, dim=None):
        for n in PARTS:
            HL[n].default_value = lit.get(n, (0.0,))[0]
        top = max([v[0] for v in lit.values()] or [0.0])
        HL["dim"].default_value = top if dim is None else dim
        cols = [v[1] for v in lit.values() if v[0] > 0.01]
        col = cols[0] if cols else GOLD
        HL["color"].default_value = (*col, 1)
        for v in VALVES:
            b = leaf_mats[v].node_tree.nodes["Principled BSDF"]
            lv_ = lit.get(v, (0.0,))[0]
            b.inputs["Emission Strength"].default_value = spec.get("valve_glow", 0.35) * lv_
            b.inputs["Base Color"].default_value = (*[lerp(c, g, 0.8 * lv_) * (1 - 0.6 * top * (1 - lv_)) for c, g in zip(leaf_rgb, GOLD)], 1)
        HL["lungs"].default_value = lit.get("lungs", (0.0,))[0]
        if spec.get("papillary"):  # the cords glow with the papillary muscles' colour when "chordae" is lit
            lv_ = lit.get("chordae", (0.0,))[0]
            col = lit.get("chordae", (0.0, GOLD))[1]
            b = cord_m.node_tree.nodes["Principled BSDF"]
            b.inputs["Emission Color"].default_value = (*col, 1)
            b.inputs["Emission Strength"].default_value = 2.5 * lv_
            b.inputs["Base Color"].default_value = (*[lerp(c, g, 0.85 * lv_) for c, g in zip((0.5, 0.2, 0.18), col)], 1)
            chords.cu.bevel_depth = 0.00014 * (1 + 1.2 * lv_)  # a little thicker while lit, so they read on a phone

    def lungs_alpha(t):
        sg = seg_at(t)
        a = 0.0
        for g in types_:
            if SHOWS.get(g["name"], {}).get("lungs"):
                a = max(a, span(t, g["start"] - 0.1, g["start"] + 0.5) * (1 - span(t, g["end"] - 0.35, g["end"] + 0.15)))
        return a

    def pin_at(sh, te):
        keys_ = sh.get("pin") or [[0, "ra"]]
        cur = anchor(keys_[0][1])
        for tm, nm in keys_[1:]:
            a = T(tm, sh)
            cur = cur.lerp(anchor(nm), span(te, a - 0.1, a + 0.35))
        return cur

    def notes_at(sh, te):
        out = []
        for n in sh.get("notes", []):
            t0, t1 = T(n["when"][0], sh), T(n["when"][1], sh)
            if t0 <= te < t1:
                out.append({"text": n["text"], "pins": [anchor(p) for p in n["pins"]], "place": n["place"],
                            "age": te - t0, "left": t1 - te, "color": n.get("color", [255, 255, 255])})
        return out

    def place_scene(t, rate=1.0, ph=None):
        ph = ph or phases(t, rate)
        keys[0].value = keys[2].value = ph["atria"]
        keys[1].value = keys[3].value = ph["vent"]
        mit.update(ph["av"])
        tri.update(ph["av"])
        aov.update(ph["sl"])
        pv.update(ph["sl"])
        tips = {k: tips0[k] + dVt[k] * ph["vent"] for k in tips0}
        chords.update(tips, ph["av"])

    def place_cells(f, show_lungs):
        fi = min(f, nF - 1)
        for i, o in enumerate(cells):
            r = route_of[i]
            poly, so = routes[r]
            x = pos[fi, i]
            q = poly.at(x)
            off, rot = offs[i]
            q = q + off * wide_at(x, so)
            o.location = q * CM
            red = x > so["lungmid"]
            o.data = me_oxy if red else me_deo
            sc = 0.0011 * (0.9 + 0.25 * hashf(i, 12))
            o.scale = (sc, sc, sc)
            o.rotation_euler = (rot.x + f * 0.02, rot.y + f * 0.017, rot.z)
            in_lung = so["pt"] + 1.0 < x < so["pvend"] - 0.3
            o.hide_render = x < 0.4 or x > poly.L - 0.6 or (in_lung and not show_lungs)

    def frame_camera(t):
        sv = camera_at(t)
        sv = sv.copy()
        dy, dp = LOOK.get("drift", (3.0, 1.5))
        sv[4] += dy * math.sin(t * 0.35)  # a slow drift, so the heart always turns a little
        sv[5] += dp * math.sin(t * 0.27 + 1.0)
        tgt, eye = eye_of(sv)
        aim(cam, eye * CM, (tgt - V((0, 0, LIFT * sv[3]))) * CM)  # the subject sits above the captions
        d = sv[3] * CM
        up = Vector((0, 0, 1))
        fwd = (tgt - eye).normalized()
        side = fwd.cross(up).normalized()
        T_m, E_m = tgt * CM, eye * CM
        aim(key, T_m + (E_m - T_m) * 0.8 - side * d * 0.9 + up * d * 0.9, T_m)
        aim(rim_l, T_m - (E_m - T_m) * 0.7 + side * d * 1.1 + up * d * 0.5, T_m)
        aim(rim2, T_m - (E_m - T_m) * 0.7 - side * d * 1.1 + up * d * 0.2, T_m)
        aim(fill, T_m + (E_m - T_m) * 0.95 + side * d * 0.7 - up * d * 0.3, T_m)
        for L_, base in ((key, 60), (rim_l, 110), (rim2, 60), (fill, 16)):
            L_.data.energy = base * (d / 0.45) ** 2
            L_.data.size = max(0.01, d * 0.9)

    # --- the closing chart's pictures: each type alone in its chart view, transparent
    frames_list = spec.get("only") or list(range(TOTAL))
    OUT.mkdir(parents=True, exist_ok=True)
    if grid or spec.get("thumbs"):
        keep = (scene.render.resolution_x, scene.render.resolution_y, scene.use_nodes)
        scene.render.resolution_x, scene.render.resolution_y = int(W * 0.6), int(H * 0.6)
        scene.use_nodes = False
        for sg in types_:
            sh = SHOWS.get(sg["name"], {})
            ch = sh.get("chart", {})
            ph = phases(0.0)
            ph.update(av=0.6, sl=0.6, atria=0.0, vent=0.0)
            place_scene(0.0, ph=ph)
            lit = {n: (1.0, COLORS[ch.get("color", "gold")]) for n in ch.get("lights", [])}
            apply_lights(lit)
            HL["lung_alpha"].default_value = 1.0 if sh.get("lungs") else 0.0
            for lo in lungs:
                lo.hide_render = not sh.get("lungs")
            place_cells(int(sg["end"] * FPS) - 1, bool(sh.get("lungs")))
            tgt, eye = eye_of(view_vec(ch.get("view", "wide")))
            aim(cam, eye * CM, tgt * CM)
            frame_camera_static(tgt, eye, key, rim_l, rim2, fill)
            scene.render.filepath = str(OUT / f"thumb_{sg['name']}.png")
            bpy.ops.render.render(write_still=True)
        scene.render.resolution_x, scene.render.resolution_y, scene.use_nodes = keep

    # --- clear (opt-in, fmt-types-85 v2): where the subject sits on screen, frame by frame, and the move that keeps it
    # clear of the caption band (render/types_scene.py's "clear" block does the same for the bone videos)
    CLEAR, fits, bounds = spec.get("clear"), {}, {}
    if CLEAR or spec.get("measure"):
        co = np.empty(len(heart.data.vertices) * 3, np.float32)
        heart.data.vertices.foreach_get("co", co)
        heart_pts = co.reshape(-1, 3)[::40].astype(np.float64)
        lung_pts = []
        for lo in lungs:
            c2 = np.empty(len(lo.data.vertices) * 3, np.float32)
            lo.data.vertices.foreach_get("co", c2)
            lung_pts.append(c2.reshape(-1, 3)[::20])
        lung_pts = np.concatenate(lung_pts).astype(np.float64) if lung_pts else np.zeros((0, 3))
        lens0 = cam_d.lens

        def project(world):
            m = np.array(cam.matrix_world.inverted(), np.float64)
            c = world @ m[:3, :3].T + m[:3, 3]
            z = -c[:, 2]
            front = z > cam_d.clip_start
            z = np.where(front, z, 1.0)
            tan = cam_d.sensor_height / 2 / lens0
            return (0.5 + c[:, 0] / z / (2 * tan * W / H)) * W, (0.5 - c[:, 1] / z / (2 * tan)) * H, front

        shots_ = []  # (frames, segment) for the hook, intro, each type and the outro
        for sg in segs:
            if sg["kind"] != "grid":
                shots_.append((range(int(round(sg["start"] * FPS)), min(TOTAL, int(round(sg["end"] * FPS)))), sg))
        for frames_, sg in shots_:
            raw = []
            for k in frames_:
                t = k / FPS
                place_scene(t)
                frame_camera(t)
                bpy.context.view_layer.update()
                pts = np.concatenate([heart_pts, lung_pts]) if lungs_alpha(t) > 0.3 else heart_pts
                x, y, front = project(pts)
                ok = front & (x > 0) & (x < W)
                if sg["kind"] == "type" and t >= sg["start"] + 0.45:
                    sh = SHOWS.get(sg["name"], {})
                    pin = project(np.array([pin_at(sh, t - sg["start"] - 0.45)]))[1][0]
                else:
                    pin = H / 2
                box = (float(y[ok].min()), float(y[ok].max()), float(pin)) if ok.any() else None
                if box and box[0] < 0 and box[1] > H:  # a close-up: the heart fills the frame and is the backdrop;
                    # the subject is what's lit (the valves' cusps), or the label's pin
                    sub = [LEAF[n].me for n, (lv_, _) in lit_at(t).items() if lv_ > 0.3 and n in LEAF]
                    if sub:
                        c3 = np.concatenate([np.array([v.co[:] for v in me_.vertices]) for me_ in sub])
                        sx, sy, sf = project(c3)
                        m_ = sf & (sx > 0) & (sx < W)
                        sy = sy[m_] if m_.any() else np.array([pin])
                    else:
                        sy = np.array([pin - 40.0, pin + 40.0])
                    box = (float(sy.min()), float(sy.max()), float(pin), True)
                bounds[k] = {"before": None if box is None else [round(box[0], 1), round(box[1], 1)]}
                if box and len(box) == 4:
                    bounds[k]["backdrop"] = True
                raw.append((k, box))
            if not CLEAR:
                continue
            L, cy = CLEAR["bottom"] * H, H / 2

            def need(box):
                if box is None or len(box) == 4:  # nothing, or a close-up (only moved up, below)
                    return 1.0
                top, bot, pin = box
                if bot <= L:
                    return 1.0
                u, U = (top, min(top, CLEAR["top"] * H)) if top >= 0 else (pin, CLEAR["pin"] * H)
                return max(0.4, min(1.0, (L - U) / max(1e-6, bot - u)))

            def lift(box, f):
                if box is None:
                    return 0.0
                return max(0.0, cy + (box[1] - cy) * f - L)

            R = max(1, int(0.4 * FPS))
            fs = [need(b) for _, b in raw]
            fs = [min(fs[max(0, i - R): i + R + 1]) for i in range(len(fs))]
            fs = [sum(fs[max(0, i - R // 2): i + R // 2 + 1]) / len(fs[max(0, i - R // 2): i + R // 2 + 1]) for i in range(len(fs))]
            ds = [lift(b, f) for (_, b), f in zip(raw, fs)]
            dm = [max(ds[max(0, i - R): i + R + 1]) for i in range(len(ds))]
            dm = [sum(dm[max(0, i - R // 2): i + R // 2 + 1]) / len(dm[max(0, i - R // 2): i + R // 2 + 1]) for i in range(len(dm))]
            for (k, b), f, d0, d1 in zip(raw, fs, ds, dm):
                fits[k] = (f, max(d0, d1))
                if b is not None:
                    bounds[k]["after"] = [round(cy + (b[0] - cy) * f - max(d0, d1), 1), round(cy + (b[1] - cy) * f - max(d0, d1), 1)]
                    bounds[k]["fit"] = [round(f, 3), round(max(d0, d1), 1)]
        if spec.get("measure"):
            (OUT / "bounds.json").write_text(json.dumps({"height": H, "frames": bounds}))
            return

    # --- every frame
    anchors = {}
    blank = None
    t0 = time.time()
    for n_i, k in enumerate(frames_list):
        t = k / FPS
        sg = seg_at(t)
        f_ = OUT / f"{k:05d}.png"
        if sg and sg["kind"] == "grid":  # the chart is drawn in 2D over the black studio: nothing of the 3D shows
            if blank is None:
                blank = OUT / "_blank.png"
                im = bpy.data.images.new("blank", W, H, alpha=True)
                im.pixels.foreach_set(np.zeros(W * H * 4, np.float32))
                im.filepath_raw = str(blank)
                im.file_format = "PNG"
                im.save()
            shutil.copy(blank, f_)
            anchors[k] = {"grid": []}
            continue
        rate = 2.2 if sg and sg["kind"] == "flash" else 1.0
        place_scene(t)
        la = lungs_alpha(t)
        HL["lung_alpha"].default_value = la
        for lo in lungs:
            lo.hide_render = la < 0.01
        place_cells(k, la > 0.3)
        lit = lit_at(t)
        apply_lights(lit)
        build_apply(t)
        frame_camera(t)
        if CLEAR:  # the picture moved up (and, if needed, shrunk) clear of the captions
            f_c, d_c = fits.get(k, (1.0, 0.0))
            cam_d.lens = 50 * f_c
            cam_d.shift_y = -d_c / max(W, H)
        bpy.context.view_layer.update()

        def px(co):
            q = world_to_camera_view(scene, cam, V(co))
            return [round(q.x * W, 1), round((1 - q.y) * H, 1)]
        if sg and sg["kind"] == "type" and t >= sg["start"] + 0.45:
            sh = SHOWS.get(sg["name"], {})
            te = t - (sg["start"] + 0.45)
            a = {"label": sg["name"], "xy": px(pin_at(sh, te))}
            if sh.get("place"):
                a["place"] = sh["place"]  # 1080 x 1920 units, like the notes' places
            ns = notes_at(sh, te)
            if ns:
                for n in ns:
                    n["xy"] = [px(p) for p in n.pop("pins")]
                a["notes"] = ns
            anchors[k] = a
        elif sg and sg["kind"] in ("flash", "intro"):
            anchors[k] = {}
        scene.render.filepath = str(f_)
        bpy.ops.render.render(write_still=True)
        if n_i % 20 == 0:
            print("FRAME", k, round((time.time() - t0) / (n_i + 1), 2), "s/frame", flush=True)
    if blank is not None and blank.exists():
        blank.unlink()
    (OUT / "anchors.json").write_text(json.dumps({k: v for k, v in anchors.items() if v}))
    print("DONE", len(frames_list), "frames", round(time.time() - t0), "s", flush=True)


def frame_camera_static(tgt, eye, key, rim_l, rim2, fill):
    up = Vector((0, 0, 1))
    T_m, E_m = tgt * CM, eye * CM
    d = (E_m - T_m).length
    side = (tgt - eye).normalized().cross(up).normalized()
    aim(key, T_m + (E_m - T_m) * 0.8 - side * d * 0.9 + up * d * 0.9, T_m)
    aim(rim_l, T_m - (E_m - T_m) * 0.7 + side * d * 1.1 + up * d * 0.5, T_m)
    aim(rim2, T_m - (E_m - T_m) * 0.7 - side * d * 1.1 + up * d * 0.2, T_m)
    aim(fill, T_m + (E_m - T_m) * 0.95 + side * d * 0.7 - up * d * 0.3, T_m)
    for L_, base in ((key, 60), (rim_l, 110), (rim2, 60), (fill, 16)):
        L_.data.energy = base * (d / 0.45) ** 2
        L_.data.size = max(0.01, d * 0.9)


main()
