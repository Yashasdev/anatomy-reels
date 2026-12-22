"""The 3D layer of a "Build it" video (anatomy/build.py): a hand built from nothing, step by step, in one continuous
shot. Runs inside Blender:

    blender -b --factory-startup --python render/build_scene.py -- '<json spec>'

The bones are the Z-Anatomy forearm model's (radius, ulna, 8 carpals, 5 metacarpals, 14 phalanges), turned upright:
fingers up, palm to the camera, thumb on the right. Everything else is drawn here: the flexor and extensor tendons
(curves that follow the bones as fingers bend), the pulleys (rings), the tendon bands on the back of the hand, the
digital arteries and nerves, and a skin made from the bones themselves (inflated, merged, smoothed).

Every pose is computed in Python (forward kinematics: each finger is a chain of bones turning about its joints), then
written as keyframes, so the render is a plain animation. Label pins are projected here too, into anchors.json.

spec: {"root", "out", "fps", "width", "height", "samples", "frames", "only",
       "timeline": [{"kind": "hook" | "step" | "outro", "start", "end", "name" (a step), "lines": [[at, end], ...]}]}
Steps the scene knows: carpals, metacarpals, phalanges, tendons, pulleys, thumb, test, nerves, skin.
"""

import json
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Quaternion, Vector

spec = json.loads(sys.argv[sys.argv.index("--") + 1])
ROOT = Path(spec["root"])
FPS = spec.get("fps", 30)
TOTAL = spec["frames"]
scene = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)
F = lambda t: int(round(t * FPS))  # noqa: E731
T = lambda k: k / FPS  # noqa: E731


def smooth(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def back_out(u):
    """Overshoots a little and settles (a bone dropping into place)."""
    u = min(1.0, max(0.0, u))
    c = 1.6
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


# --- timeline -------------------------------------------------------------------------------------------------
TL = spec["timeline"]
STEP = {s["name"]: s for s in TL if s["kind"] == "step"}
HOOK = next(s for s in TL if s["kind"] == "hook")
OUTRO = next(s for s in TL if s["kind"] == "outro")


def line(step, i):
    """(start, end) of a step's i-th spoken line."""
    a, b = STEP[step]["lines"][min(i, len(STEP[step]["lines"]) - 1)]
    return a, b


# --- materials ------------------------------------------------------------------------------------------------
def material(name, rgb, rough, sss=0.0, emit=None):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = rough
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (0.004, 0.003, 0.002)
    b.inputs["Emission Color"].default_value = (*(emit or rgb), 1)
    b.inputs["Emission Strength"].default_value = 0.0
    return m


def bump(m, scale, strength):
    nt = m.node_tree
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexNoise")
    tex.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
    bp = nt.nodes.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = strength
    nt.links.new(tex.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], nt.nodes["Principled BSDF"].inputs["Normal"])


BONE_RGB = (0.62, 0.48, 0.28)  # warm ivory (the atlas look), darker than it reads: AgX lifts it
YELLOW = (1.0, 0.82, 0.12)
RED = (0.9, 0.08, 0.06)
GREEN = (0.25, 0.95, 0.45)
TENDON = material("tendon", (0.80, 0.86, 0.95), 0.18, 0.15, emit=YELLOW)
PULLEY = material("pulley", (0.55, 0.78, 1.0), 0.25, 0.1, emit=(0.6, 0.85, 1.0))
ARTERY = material("artery", (0.78, 0.04, 0.04), 0.32, 0.1, emit=RED)
NERVE = material("nerve", (1.0, 0.80, 0.10), 0.35, 0.0, emit=YELLOW)
BAND = material("band", (0.80, 0.86, 0.95), 0.18, 0.15, emit=YELLOW)
PENCIL = material("pencil", (0.98, 0.70, 0.08), 0.35)


# --- keyframes, written straight into f-curves (fast) -----------------------------------------------------------
def fcurve(id_data, path, index, values):
    """Keys for one channel: a value per frame (list of TOTAL floats); only the frames where it changes are kept."""
    ad = id_data.animation_data or id_data.animation_data_create()
    if not ad.action:
        ad.action = bpy.data.actions.new(f"{id_data.name}-act")
    old = ad.action.fcurves.find(path, index=index)
    if old:  # keyed again (a highlight over the landing glow): replace it
        ad.action.fcurves.remove(old)
    fc = ad.action.fcurves.new(path, index=index)
    keep = [k for k in range(len(values)) if k in (0, len(values) - 1)
            or abs(values[k] - values[k - 1]) > 1e-7 or abs(values[k] - values[k + 1]) > 1e-7]
    fc.keyframe_points.add(len(keep))
    co = []
    for k in keep:
        co += [k, values[k]]
    fc.keyframe_points.foreach_set("co", co)
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
    fc.update()


def key_matrix(obj, mats):
    """obj.matrix_basis = mats[k] on every frame."""
    loc, rot, sca = [[], [], []], [[], [], [], []], [[], [], []]
    prev = None
    for m in mats:
        lv, q, s = m.decompose()
        if prev is not None and prev.dot(q) < 0:
            q = -q
        prev = q
        for i in range(3):
            loc[i].append(lv[i])
            sca[i].append(s[i])
        for i in range(4):
            rot[i].append(q[i])
    obj.rotation_mode = "QUATERNION"
    for i in range(3):
        fcurve(obj, "location", i, loc[i])
        fcurve(obj, "scale", i, sca[i])
    for i in range(4):
        fcurve(obj, "rotation_quaternion", i, rot[i])


def key_visible(obj, vis):
    fcurve(obj, "hide_render", 0, [0.0 if v else 1.0 for v in vis])
    for fc in obj.animation_data.action.fcurves:
        if fc.data_path == "hide_render":
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def key_emission(mat, rgb_strength):
    """rgb_strength: (r, g, b, strength) per frame."""
    b = mat.node_tree.nodes["Principled BSDF"]
    vals = list(zip(*rgb_strength))
    nt = mat.node_tree
    for i in range(3):
        fcurve(nt, socket_path(b, "Emission Color"), i, list(vals[i]))
    fcurve(nt, socket_path(b, "Emission Strength"), 0, list(vals[3]))


def socket_path(node, name):
    return f'nodes["{node.name}"].inputs[{list(node.inputs).index(node.inputs[name])}].default_value'


# --- the bones, upright: fingers +z, palm toward the camera (-y), thumb +x --------------------------------------
def load():
    with bpy.data.libraries.load(str(ROOT / "assets" / "models" / "forearm.blend")) as (src, dst):
        dst.objects = src.objects
    parts = {}
    for o in dst.objects:
        if not o or o.type != "MESH" or o.name.startswith("Cross Section") or o.name.startswith("Humerus"):
            continue
        name = o.name.split(".0")[0] if o.name[-4:-3] == "." and o.name[-3:].isdigit() else o.name
        me = o.data.copy()
        me.transform(o.matrix_world)
        parts[name] = me
    # turn upright (180 degrees about y: fingers point up, the palm stays toward -y) and centre on the capitate
    flip = Matrix.Rotation(math.pi, 4, "Y")
    cap = parts["Capitate bone.r"]
    c = flip @ (sum((v.co for v in cap.vertices), Vector()) / len(cap.vertices))
    D = Matrix.Translation(-c) @ flip
    out = {}
    for name, me in parts.items():
        me.transform(D)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
        bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=1, use_grid_fill=True, smooth=0.6)
        bm.to_mesh(me)
        bm.free()
        for p in me.polygons:
            p.use_smooth = True
        out[name] = me
    return out


MESHES = load()
FINGER_BONES = {
    "thumb": ["First metacarpal bone.r", "Proximal phalanx of first finger of hand.r", "Distal phalanx of first finger of hand.r"],
}
for f, n, word in (("index", "Second", "second"), ("middle", "Third", "third"), ("ring", "Fourth", "fourth"),
                   ("little", "Fifth", "fifth")):
    FINGER_BONES[f] = [f"{n} metacarpal bone.r"] + [f"{p} phalanx of {word} finger of hand.r" for p in ("Proximal", "Middle", "Distal")]
FINGERS = ["index", "middle", "ring", "little", "thumb"]
CARPALS = ["Scaphoid bone.r", "Lunate bone.r", "Triquetrum bone.r", "Pisiform bone.r", "Trapezium bone.r",
           "Trapezoid bone.r", "Capitate bone.r", "Hamate bone.r"]
FOREARM = ["Radius.r", "Ulna.r"]
OWNER = {b: f for f, bs in FINGER_BONES.items() for b in bs}
PALM = Vector((0, -1, 0))  # the way the palm faces (and fingers bend)


class Bone:
    def __init__(self, name):
        self.name = name
        vs = [v.co.copy() for v in MESHES[name].vertices]
        self.verts = vs
        c = sum(vs, Vector()) / len(vs)
        self.c = c
        axis = Vector((0.1, 0.1, 1.0)).normalized()
        for _ in range(30):
            nxt = Vector()
            for v in vs:
                nxt += (v - c) * (v - c).dot(axis)
            axis = nxt.normalized()
        ps = [(v - c).dot(axis) for v in vs]
        a, b = c + axis * min(ps), c + axis * max(ps)
        # proximal end: the one nearer the wrist (the capitate is the origin)
        self.prox, self.dist = (a, b) if a.length < b.length else (b, a)
        self.dir = (self.dist - self.prox).normalized()
        self.length = (self.dist - self.prox).length

    def at(self, u):
        return self.prox.lerp(self.dist, u)

    def surface(self, u, n, extra=0.0):
        """The point on the bone's surface at fraction u along it, on the side facing n, plus `extra` metres."""
        p0 = self.at(u)
        band = 0.12 * self.length
        best = 0.0
        for v in self.verts:
            if abs((v - p0).dot(self.dir)) < band:
                best = max(best, (v - p0).dot(n))
        return p0 + n * (best + extra)


BONES = {n: Bone(n) for n in MESHES}


def side_normal(f, j):
    """The palm side of a finger bone, square to its length."""
    d = BONES[FINGER_BONES[f][j]].dir
    n = THUMB_PALM if f == "thumb" else PALM
    return (n - d * n.dot(d)).normalized()


THUMB_PALM = (Vector((-1.0, -0.8, 0.0))).normalized()  # the thumb's pad faces across the palm
JOINTS = {}  # finger -> [(pivot, axis)] for joint j between bone j-1 and j (j >= 1); joint 0 = the base (CMC)
for f, names in FINGER_BONES.items():
    js = [(BONES[names[0]].prox, None)]
    for j in range(1, len(names)):
        a, b = BONES[names[j - 1]], BONES[names[j]]
        pivot = (a.dist + b.prox) / 2
        n = side_normal(f, j)
        axis = b.dir.cross(n).normalized()  # turning about it by +angle bends the finger toward its palm side
        js.append((pivot, axis))
    JOINTS[f] = js


def turn(pivot, axis, deg):
    return Matrix.Translation(pivot) @ Matrix.Rotation(math.radians(deg), 4, axis) @ Matrix.Translation(-pivot)


def chain(f, angles, base=None):
    """Matrices of a finger's bones: angles[j] bends joint j (j = 1..), base = the whole finger's turn (thumb)."""
    m = base or Matrix()
    out = [m]
    for j in range(1, len(FINGER_BONES[f])):
        pivot, axis = JOINTS[f][j]
        m = m @ turn(pivot, axis, angles[j - 1] if j - 1 < len(angles) else 0.0)
        out.append(m)
    return out


PAD = {f: BONES[FINGER_BONES[f][-1]].surface(0.85, side_normal(f, len(FINGER_BONES[f]) - 1)) for f in FINGER_BONES}


def tip(f, mats):
    """A finger's pad (the palm side near the end of its last bone), posed."""
    return mats[-1] @ PAD[f]


# --- the thumb's opposition: a base turn that brings its pad to the index pad (searched once) -------------------
PINCH_INDEX = [28, 38, 22]


def search_pinch():
    target = tip("index", chain("index", PINCH_INDEX))
    pivot = JOINTS["thumb"][0][0]
    best = (1e9, None)
    rng = range(-80, 81, 10)
    for ax in rng:
        for ay in rng:
            for az in rng:
                rv = Vector((ax, ay, az))
                ang = rv.length
                if ang > 85:
                    continue
                base = turn(pivot, rv.normalized() if ang else Vector((0, 0, 1)), ang)
                for mcp in (0, 15, 30):
                    for ip in (0, 15, 30):
                        d = (tip("thumb", chain("thumb", [mcp, ip], base)) - target).length
                        if d < best[0]:
                            best = (d, (rv, mcp, ip))
    rv, mcp, ip = best[1]
    for step in (4, 2):  # refine
        for dx in (-step, 0, step):
            for dy in (-step, 0, step):
                for dz in (-step, 0, step):
                    r2 = rv + Vector((dx, dy, dz))
                    base = turn(pivot, r2.normalized(), r2.length)
                    d = (tip("thumb", chain("thumb", [mcp, ip], base)) - target).length
                    if d < best[0]:
                        best, rv = (d, (r2, mcp, ip)), r2
    rv, mcp, ip = best[1]
    print(f"BUILD thumb pinch: {best[0] * 1000:.1f} mm apart, base {tuple(round(x) for x in rv)}, mcp {mcp}, ip {ip}")
    return rv, mcp, ip


PINCH_RV, PINCH_MCP, PINCH_IP = search_pinch()


def thumb_base(k01):
    """The thumb's base turn, k01 = 0 (rest) .. 1 (pinch)."""
    ang = PINCH_RV.length * k01
    return turn(JOINTS["thumb"][0][0], PINCH_RV.normalized(), ang)


# --- poses over time ------------------------------------------------------------------------------------------
def track(keys, t):
    """Smooth between (time, value-list) keys."""
    if t <= keys[0][0]:
        return keys[0][1]
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            u = smooth((t - t0) / max(1e-6, t1 - t0))
            return [a + (b - a) * u for a, b in zip(v0, v1)]
    return keys[-1][1]


Z3 = [0, 0, 0]
pu0, pu0e = line("pulleys", 0)
pu1, pu1e = line("pulleys", 1)
pu2, pu2e = line("pulleys", 2)
th0, th0e = line("thumb", 0)
th1, th1e = line("thumb", 1)
HAS_TEST, HAS_SKIN = "test" in STEP, "skin" in STEP  # both optional (Yashas, Dec 21: #1 cut them)
AFTER_THUMB = STEP["test" if HAS_TEST else "nerves"]["start"]
if HAS_TEST:
    te0, te0e = line("test", 0)
    te2, te2e = line("test", 2)
SNAP = pu2 + 0.72 * (pu2e - pu2)  # the trigger finger snaps straight
FIST = [55, 75, 45]
POSE = {
    "middle": [(0, Z3), (pu0 + 0.2, Z3), (pu0 + 1.1, FIST), (pu1 + 0.6, FIST), (pu1 + 1.0, [10, 15, 10]),
               (pu1 + 1.5, FIST), (pu2 - 0.1, FIST), (pu2 + 0.6, FIST), (SNAP - 0.25, [45, 60, 35]),
               (SNAP, [45, 60, 35]), (SNAP + 0.08, Z3)],
    "index": [(0, Z3), (th1, Z3), (th1 + 1.0, PINCH_INDEX), (AFTER_THUMB, PINCH_INDEX), (AFTER_THUMB + 0.8, Z3)],
    "ring": [(0, Z3)],
    "little": [(0, Z3)],
    "thumb": [(0, [0, 0]), (th1, [0, 0]), (th1 + 1.0, [PINCH_MCP, PINCH_IP]), (AFTER_THUMB, [PINCH_MCP, PINCH_IP]),
              (AFTER_THUMB + 0.8, [0, 0])],
}
if HAS_TEST:  # the ring finger test: middle fingers folded, the ring finger trying to lift
    POSE["middle"] += [(te0 + 0.5, Z3), (te0 + 1.4, [5, 100, 30]), (STEP["nerves"]["start"] + 0.2, [5, 100, 30]),
                       (STEP["nerves"]["start"] + 1.0, Z3)]
    POSE["ring"] += [(te0 + 0.6, Z3), (te0 + 1.5, [18, 30, 12]), (STEP["nerves"]["start"] + 0.2, [18, 30, 12]),
                     (STEP["nerves"]["start"] + 1.0, Z3)]
THUMB_K = [(0, [0.0]), (th1, [0.0]), (th1 + 1.0, [1.0]), (AFTER_THUMB, [1.0]), (AFTER_THUMB + 0.8, [0.0])]


def ring_tremble(t):
    """The ring finger trying to lift on "Now your ring fingers": a few small jerks, then it gives up."""
    if HAS_TEST and te2 <= t <= te2 + 1.3:
        u = (t - te2) / 1.3
        return -9 * math.sin(u * math.pi * 6) * (1 - u)
    return 0.0


def pose(t):
    out = {}
    for f in FINGERS:
        ang = track(POSE[f], t)
        if f == "ring":
            ang = [ang[0] + ring_tremble(t)] + ang[1:]
        base = thumb_base(track(THUMB_K, t)[0]) if f == "thumb" else None
        out[f] = chain(f, ang, base)
    return out


# --- when each bone shows up ----------------------------------------------------------------------------------
DROP = 0.42
appear = {n: 0.0 for n in FOREARM}
ca = STEP["carpals"]
for i, n in enumerate(CARPALS):
    appear[n] = ca["lines"][0][0] + 0.12 * i
me0, me0e = line("metacarpals", 0)
for i, f in enumerate(["thumb", "index", "middle", "ring", "little"]):
    appear[FINGER_BONES[f][0]] = me0 + 0.18 + 0.22 * i
ph0, ph0e = line("phalanges", 0)
order = []
for f in ["thumb", "index", "middle", "ring", "little"]:
    order += FINGER_BONES[f][1:]
for i, n in enumerate(order):
    appear[n] = ph0 + 0.1 + (ph0e - ph0 - 0.4) * i / len(order)
SCATTER = (0.35, 1.0)  # the hook: the finished hand bursts apart, then it's built again


def place(name, t):
    """(extra matrix applied before the pose, visible?) for a bone at time t: the hook burst, then its drop in."""
    if name in FOREARM:
        return Matrix(), True
    if t < SCATTER[0]:
        return Matrix(), True
    if t < SCATTER[1]:
        u = (t - SCATTER[0]) / (SCATTER[1] - SCATTER[0])
        c = BONES[name].c
        away = (c - Vector((0, 0, -0.03))).normalized() if c.length > 1e-6 else Vector((0, 0, 1))
        off = (away * 0.16 + Vector((0, -0.05, 0.06))) * (u ** 1.4)
        s = max(0.02, 1 - u ** 2)
        return Matrix.Translation(off) @ Matrix.Translation(c) @ Matrix.Rotation(u * 2.5, 4, away.orthogonal().normalized()) \
            @ Matrix.Diagonal((s, s, s, 1)) @ Matrix.Translation(-c), True
    a = appear[name]
    if t < a:
        return Matrix(), False
    u = (t - a) / DROP
    if u >= 1:
        return Matrix(), True
    c = BONES[name].c
    k = back_out(u)
    off = Vector((0, -0.02, 0.09)) * (1 - k)
    s = 0.75 + 0.25 * min(1.0, u * 1.6)
    return Matrix.Translation(off) @ Matrix.Translation(c) @ Matrix.Diagonal((s, s, s, 1)) @ Matrix.Translation(-c), True


# --- objects ------------------------------------------------------------------------------------------------
ROOTOBJ = bpy.data.objects.new("root", None)
scene.collection.objects.link(ROOTOBJ)
BONE_OBJ, BONE_MAT = {}, {}
for name, me in MESHES.items():
    m = material(f"bone:{name}", BONE_RGB, 0.48, 0.12, emit=YELLOW)
    bump(m, 260, 0.05)
    me.materials.clear()  # drop the atlas's own materials (its cartilage caps showed white and pink)
    me.materials.append(m)
    for p in me.polygons:
        p.material_index = 0
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    o.parent = ROOTOBJ
    BONE_OBJ[name], BONE_MAT[name] = o, m


def bone_matrix(name, P, t):
    pre, vis = place(name, t)
    f = OWNER.get(name)
    m = P[f][FINGER_BONES[f].index(name)] if f else Matrix()
    return pre @ m, vis


# root: the step's turn about the vertical axis, plus a slow sway so the picture never stops moving
def step_turn(t):
    keys = [(0, 0.0)]
    for name, deg in (("pulleys", -78.0), ("thumb", -12.0), ("test", 180.0), ("nerves", 8.0), ("skin", 0.0)):
        if name not in STEP:
            continue
        s = STEP[name]["start"]
        keys += [(s, keys[-1][1]), (s + 0.9, deg)]
    return track([(a, [b]) for a, b in keys], t)[0]


def root_matrix(t):
    sway = 7.0 * math.sin(2 * math.pi * t / 7.0)
    return Matrix.Rotation(math.radians(step_turn(t) + sway), 4, "Z")


# --- curves (tendons, bands, arteries, nerves) ---------------------------------------------------------------
def curve(name, n, radius, mat):
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions = "3D"
    cu.bevel_depth = radius
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    cu.bevel_factor_mapping_end = "SPLINE"
    sp = cu.splines.new("NURBS")
    sp.points.add(n - 1)
    sp.order_u = 3
    sp.use_endpoint_u = True
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    scene.collection.objects.link(o)
    o.parent = ROOTOBJ
    return o


def key_points(o, per_frame):
    """per_frame[k] = list of Vectors (one per point)."""
    n = len(per_frame[0])
    for i in range(n):
        for c in range(3):
            fcurve(o.data, f"splines[0].points[{i}].co", c, [pts[i][c] for pts in per_frame])
        fcurve(o.data, f"splines[0].points[{i}].co", 3, [1.0] * len(per_frame))


def key_grow(o, start, dur):
    fcurve(o.data, "bevel_factor_end", 0, [smooth((T(k) - start) / dur) for k in range(TOTAL)])


# flexor tendons: forearm -> carpal tunnel -> along the palm side of each finger -> its last bone
def flexor_path(f):
    """[(bone index or None, rest point)] for finger f's flexor tendon, from the forearm to its insertion."""
    names = FINGER_BONES[f]
    meta = BONES[names[0]]
    n = side_normal(f, 0)
    start_x = meta.prox.x * 0.5
    pts = [(None, Vector((start_x * 0.6, -0.012, -0.11))), (None, Vector((start_x * 0.8, -0.016, -0.045))),
           (None, Vector((start_x, -0.019, -0.005)))]
    pts += [(0, meta.surface(u, n, 0.0014)) for u in (0.35, 0.7, 0.95)]
    for j in range(1, len(names)):
        b = BONES[names[j]]
        nj = side_normal(f, j)
        us = (0.15, 0.5, 0.85) if j < len(names) - 1 else (0.2,)
        pts += [(j, b.surface(u, nj, 0.0013)) for u in us]
    return pts


def extensor_path(f):
    names = FINGER_BONES[f]
    meta = BONES[names[0]]
    n = -side_normal(f, 0)
    start_x = meta.prox.x * 0.5
    pts = [(None, Vector((start_x * 0.7, 0.014, -0.11))), (None, Vector((start_x * 0.85, 0.016, -0.04))),
           (None, Vector((start_x, 0.016, -0.004)))]
    pts += [(0, meta.surface(u, n, 0.0012)) for u in (0.35, 0.7, 0.95)]
    pts += [(1, BONES[names[1]].surface(u, -side_normal(f, 1), 0.0012)) for u in (0.2, 0.6, 0.95)]
    pts += [(2, BONES[names[2]].surface(0.15, -side_normal(f, 2), 0.0012))]
    return pts


def posed(f, path, P, held=1.0):
    """The path's points with the finger posed; held < 1 lets the finger part pull straight (a bowstring)."""
    mats = P[f]
    pts = [mats[j] @ p if j is not None else p.copy() for j, p in path]
    if held < 1.0:
        i0 = next(i for i, (j, _) in enumerate(path) if j == 0) + 2  # the knuckle point
        a, b = pts[i0], pts[-1]
        n = len(pts) - 1 - i0
        for i in range(i0 + 1, len(pts) - 1):
            chord = a.lerp(b, (i - i0) / n)
            pts[i] = chord.lerp(pts[i], held)
    return pts


def held_middle(t):
    """The middle finger's tendon: held by its pulleys, except while the bowstring is shown."""
    if pu0 + 0.15 <= t < pu1 + 0.55:
        return 1.0 - smooth((t - pu0 - 0.15) / 0.3)
    if pu1 + 0.55 <= t < pu1 + 0.9:
        return smooth((t - pu1 - 0.55) / 0.35)
    return 1.0


# --- the poses for every frame ------------------------------------------------------------------------------
POSES = [pose(T(k)) for k in range(TOTAL)]
for name, o in BONE_OBJ.items():
    mats, vis = [], []
    for k in range(TOTAL):
        m, v = bone_matrix(name, POSES[k], T(k))
        mats.append(m)
        vis.append(v)
    key_matrix(o, mats)
    key_visible(o, vis)
key_matrix(ROOTOBJ, [root_matrix(T(k)) for k in range(TOTAL)])


def glow(name, t):
    """(r, g, b, strength) for a bone: a flash as it lands, and the steps' highlights."""
    a = appear.get(name, 0.0)
    out = (*YELLOW, 0.0)
    if name not in FOREARM and a <= t < a + 0.9 and t > SCATTER[1]:
        out = (*YELLOW, 1.4 * (1 - (t - a) / 0.9))
    if name in CARPALS and ca["lines"][0][0] + 1.0 <= t < ca["end"]:
        out = (*YELLOW, 0.5 + 0.25 * math.sin(t * 6))
    b0, b0e = line("phalanges", 1)
    if name == "Fifth metacarpal bone.r" and b0 + 0.3 <= t < b0e + 0.3:
        out = (*RED, 1.6)
    if name in ("Trapezium bone.r", "First metacarpal bone.r") and th0 + 0.3 <= t < th1 + 1.0:
        out = (*YELLOW, 0.9)
    return out


for name, m in BONE_MAT.items():
    key_emission(m, [glow(name, T(k)) for k in range(TOTAL)])

def palm_hidden(t):
    """The palm side's tendons and rings hide while the back of the hand is shown (the test)."""
    return HAS_TEST and STEP["test"]["start"] + 0.5 <= t < STEP["nerves"]["start"]


# flexor tendons
tn = STEP["tendons"]
tn1, tn1e = line("tendons", 1)
FLEX = {}
for i, f in enumerate(FINGERS):
    path = flexor_path(f)
    o = curve(f"flexor:{f}", len(path), 0.0012 if f != "thumb" else 0.0013, TENDON)
    key_points(o, [posed(f, path, POSES[k], held_middle(T(k)) if f == "middle" else 1.0) for k in range(TOTAL)])
    key_grow(o, tn1 + 0.15 * i, 1.4)
    key_visible(o, [tn1 <= T(k) and not palm_hidden(T(k)) for k in range(TOTAL)])
    FLEX[f] = (o, path)
key_emission(TENDON, [(*YELLOW, 0.7 * max(0.0, 1 - abs(T(k) - tn1 - 1.0) / 1.2)) for k in range(TOTAL)])

# pulleys: five rings on each finger (A1 at the knuckle .. A5 at the last joint), on the middle finger first
RING_AT = [(0, 0.93), (1, 0.4), (1, 0.97), (2, 0.5), (2, 0.97)]
PULL = []
for fi, f in enumerate(["middle", "index", "ring", "little"]):
    path = flexor_path(f)
    for r, (j, u) in enumerate(RING_AT):
        b = BONES[FINGER_BONES[f][j]]
        n = side_normal(f, j)
        centre = b.surface(u, n, 0.0013)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.0024, minor_radius=0.00062, major_segments=32, minor_segments=10)
        o = bpy.context.active_object
        o.name = f"pulley:{f}:{r}"
        o.data.materials.append(PULLEY if not (f == "middle" and r == 0) else material("a1", (0.55, 0.78, 1.0), 0.25, 0.1, emit=RED))
        for p in o.data.polygons:
            p.use_smooth = True
        rest = Matrix.Translation(centre) @ b.dir.to_track_quat("Z", "Y").to_matrix().to_4x4()
        o.parent = BONE_OBJ[FINGER_BONES[f][j]]
        at = pu1 + 0.5 + 0.13 * r + (0 if f == "middle" else 0.75 + 0.1 * fi)
        scales = []
        for k in range(TOTAL):
            t = T(k)
            s = back_out((t - at) / 0.3) if t >= at else 0.0
            if f == "middle" and r == 0 and pu2 + 0.2 <= t < SNAP + 0.6:  # trigger finger: the first ring thickens
                s *= 1 + 0.9 * smooth((t - pu2 - 0.2) / 0.5)
            scales.append(rest @ Matrix.Diagonal((s, s, s if s else 0.0, 1)) if s > 0 else Matrix.Translation(centre) @ Matrix.Diagonal((1e-4, 1e-4, 1e-4, 1)))
        key_matrix(o, scales)
        key_visible(o, [T(k) >= at and not palm_hidden(T(k)) for k in range(TOTAL)])
        PULL.append((f, r, o, centre, j))
A1MAT = bpy.data.materials["a1"]
key_emission(A1MAT, [(*RED, 2.0 * smooth((T(k) - pu2 - 0.2) / 0.5)) if pu2 + 0.2 <= T(k) < SNAP + 0.6 else (*RED, 0.0)
                     for k in range(TOTAL)])

# the pencil, pinched between thumb and index
PEN_AT = th1 + 0.55 * (th1e - th1)
pin = tip("index", chain("index", PINCH_INDEX))
bpy.ops.mesh.primitive_cylinder_add(vertices=6, radius=0.0042, depth=0.15)
PEN = bpy.context.active_object
PEN.data.materials.append(PENCIL)
PEN.parent = ROOTOBJ
pen_dir = Vector((0.55, 0.5, 0.67)).normalized()
pen_rest = Matrix.Translation(pin + Vector((0.004, -0.009, -0.004))) @ pen_dir.to_track_quat("Z", "Y").to_matrix().to_4x4()
key_matrix(PEN, [pen_rest @ Matrix.Diagonal((1, 1, max(1e-3, back_out((T(k) - PEN_AT) / 0.35)), 1)) for k in range(TOTAL)])
key_visible(PEN, [PEN_AT <= T(k) < AFTER_THUMB for k in range(TOTAL)])

if HAS_TEST:
    # extensor tendons and the tendon bands on the back of the hand
    EXT = {}
    for i, f in enumerate(["index", "middle", "ring", "little"]):
        path = extensor_path(f)
        o = curve(f"extensor:{f}", len(path), 0.0011, TENDON)
        key_points(o, [posed(f, path, POSES[k]) for k in range(TOTAL)])
        key_grow(o, te0 + 0.1 * i, 1.0)
        key_visible(o, [STEP["test"]["start"] <= T(k) < STEP["nerves"]["start"] + 0.6 for k in range(TOTAL)])
        EXT[f] = path
    te3, te3e = line("test", 3)
    te4, te4e = line("test", 4)
    BANDS = []
    for a, b, ua, ub in (("ring", "middle", 0.72, 0.85), ("ring", "little", 0.72, 0.86)):
        pa = BONES[FINGER_BONES[a][0]].surface(ua, -side_normal(a, 0), 0.0016)
        pb = BONES[FINGER_BONES[b][0]].surface(ub, -side_normal(b, 0), 0.0016)
        mid = (pa + pb) / 2 + Vector((0, 0.0012, 0))
        o = curve(f"band:{a}-{b}", 3, 0.0009, BAND)
        seq = []
        for k in range(TOTAL):
            P = POSES[k]
            seq.append([P[a][0] @ pa, (P[a][0] @ mid + P[b][0] @ mid) / 2, P[b][0] @ pb])
        key_points(o, seq)
        key_grow(o, te0 + 0.8, 0.6)
        key_visible(o, [STEP["test"]["start"] <= T(k) < STEP["nerves"]["start"] + 0.6 for k in range(TOTAL)])
        BANDS.append((a, b, mid))
    key_emission(BAND, [(*YELLOW, 2.2 * (0.6 + 0.4 * math.sin(T(k) * 9))) if te2 + 0.3 <= T(k) < STEP["nerves"]["start"]
                        else (*YELLOW, 0.0) for k in range(TOTAL)])
    # the fingers the viewer pulls apart light up green as they're named (thumbs, index, pinkies), the ring finger red
    te1, te1e = line("test", 1)
    for f, frac in (("thumb", 0.05), ("index", 0.35), ("little", 0.66)):
        at = te1 + frac * (te1e - te1)
        for n in FINGER_BONES[f][1:]:
            m = BONE_MAT[n]
            old = [glow(n, T(k)) for k in range(TOTAL)]
            key_emission(m, [(*GREEN, 1.2 * (1 - (T(k) - at) / 1.0)) if at <= T(k) < at + 1.0 else old[k] for k in range(TOTAL)])
    ring_old = {n: [glow(n, T(k)) for k in range(TOTAL)] for n in FINGER_BONES["ring"][1:]}
    for n, old in ring_old.items():
        key_emission(BONE_MAT[n], [(*RED, 1.3) if te2 <= T(k) < te2 + 1.5 else old[k] for k in range(TOTAL)])

# digital arteries and nerves: down both sides of every finger, on the palm side
nv = STEP["nerves"]
nv1, nv1e = line("nerves", 1)
nv2, nv2e = line("nerves", 2)
NUMB = None
for fi, f in enumerate(["index", "middle", "ring", "little", "thumb"]):
    names = FINGER_BONES[f]
    for sgn in (1, -1):
        for kind, mat, rad, depth in (("artery", ARTERY, 0.00075, 0.35), ("nerve", NERVE, 0.00058, 0.6)):
            pts = []
            for j in range(len(names)):
                b = BONES[names[j]]
                n = side_normal(f, j)
                s = b.dir.cross(n).normalized() * sgn
                us = (0.55, 0.85) if j == 0 else (0.2, 0.55, 0.9) if j < len(names) - 1 else (0.25, 0.65)
                for u in us:
                    p0 = b.at(u)
                    w = max((v - p0).dot(s) for v in b.verts if abs((v - p0).dot(b.dir)) < 0.12 * b.length)
                    h = max((v - p0).dot(n) for v in b.verts if abs((v - p0).dot(b.dir)) < 0.12 * b.length)
                    off = 0.0011 if kind == "artery" else 0.0022
                    pts.append((j, p0 + s * (w + off) + n * (h * depth)))
            o = curve(f"{kind}:{f}:{sgn}", len(pts), rad, mat if not (f == "index" and sgn == 1 and kind == "nerve")
                      else material("numb", (1.0, 0.8, 0.1), 0.35, emit=YELLOW))
            key_points(o, [[POSES[k][f][j] @ p for j, p in pts] for k in range(TOTAL)])
            key_grow(o, nv1 + 0.08 * fi + (0.25 if kind == "nerve" else 0.0), 1.1)
            key_visible(o, [T(k) >= nv1 for k in range(TOTAL)])
            if f == "index" and sgn == 1 and kind == "nerve":
                NUMB = (o, pts)
key_emission(ARTERY, [(*RED, 0.6 * max(0.0, 1 - abs(T(k) - nv1 - 1.2) / 1.2)) for k in range(TOTAL)])
key_emission(NERVE, [(*YELLOW, 0.8 * max(0.0, 1 - abs(T(k) - nv1 - 1.4) / 1.2)) for k in range(TOTAL)])
key_emission(bpy.data.materials["numb"], [(*YELLOW, 2.4 * (0.6 + 0.4 * math.sin(T(k) * 10))) if nv2 + 0.2 <= T(k) < nv2e + 0.3
                                          else (*YELLOW, 0.8 * max(0.0, 1 - abs(T(k) - nv1 - 1.4) / 1.2)) for k in range(TOTAL)])

if HAS_SKIN:
    # skin: the bones (in their rest pose) inflated, merged into one surface and smoothed
    sk = STEP["skin"]
    bm = bmesh.new()
    for name, me in MESHES.items():
        t = bmesh.new()
        t.from_mesh(me)
        bmesh.ops.recalc_face_normals(t, faces=t.faces)
        grow = 0.0125 if name in FOREARM else 0.0068 if name in CARPALS else 0.0048
        for v in t.verts:
            v.co += v.normal * grow
        tmp = bpy.data.meshes.new("tmp")
        t.to_mesh(tmp)
        t.free()
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
    # cut the forearm off below the frame
    skin_me = bpy.data.meshes.new("skin")
    bm.to_mesh(skin_me)
    bm.free()
    SKIN = bpy.data.objects.new("skin", skin_me)
    scene.collection.objects.link(SKIN)
    SKIN.parent = ROOTOBJ
    rm = SKIN.modifiers.new("remesh", "REMESH")
    rm.mode, rm.voxel_size, rm.use_smooth_shade = "VOXEL", spec.get("skin_voxel", 0.0024), True
    sm = SKIN.modifiers.new("smooth", "CORRECTIVE_SMOOTH")
    sm.iterations, sm.factor, sm.use_only_smooth = 12, 0.6, True
    SKINMAT = material("skin", (0.50, 0.28, 0.19), 0.5, 0.2)
    SKINMAT.surface_render_method = "BLENDED"
    skin_me.materials.append(SKINMAT)
    sb = SKINMAT.node_tree.nodes["Principled BSDF"]
    sk0 = sk["lines"][0][0]
    fcurve(SKINMAT.node_tree, socket_path(sb, "Alpha"), 0,
           [smooth((T(k) - sk0 - 0.2) / 1.4) for k in range(TOTAL)])
    key_visible(SKIN, [T(k) >= sk0 for k in range(TOTAL)])
    SOLID = sk0 + 1.7  # the skin is opaque by now: tendons, rings, vessels and nerves inside it are hidden
    for o in bpy.data.objects:
        if o.name.split(":")[0] in ("flexor", "extensor", "band", "artery", "nerve", "pulley") and o.animation_data:
            for fc in o.animation_data.action.fcurves:
                if fc.data_path == "hide_render":
                    for kp in fc.keyframe_points:
                        if kp.co[0] >= F(SOLID):
                            kp.co[1] = 1.0
                    n = len(fc.keyframe_points)
                    fc.keyframe_points.add(1)
                    fc.keyframe_points[n].co = (F(SOLID), 1.0)
                    fc.keyframe_points[n].interpolation = "CONSTANT"
                    fc.update()


# --- stage: lights, camera ----------------------------------------------------------------------------------
def light(name, loc, power, size, color=(1, 1, 1)):
    lt = bpy.data.lights.new(name, "AREA")
    lt.size, lt.energy, lt.color = size, power, color
    o = bpy.data.objects.new(name, lt)
    scene.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector((0, 0, 0)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    return o


light("key", (-0.9, -1.1, 0.8), spec.get("key", 150), 1.0)
light("fill", (1.1, -0.9, 0.2), spec.get("fill", 30), 1.8, (0.85, 0.9, 1.0))
light("rim", (0.4, 1.2, 0.8), spec.get("rim", 260), 0.6, (0.8, 0.88, 1.0))
scene.world = bpy.data.worlds.new("world")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.20, 0.25, 0.38, 1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.18
scene.render.engine = "BLENDER_EEVEE_NEXT"
scene.render.film_transparent = True
scene.render.resolution_x, scene.render.resolution_y = spec.get("width", 1080), spec.get("height", 1920)
scene.render.fps = FPS
scene.eevee.taa_render_samples = spec.get("samples", 32)
scene.view_settings.view_transform = "AgX"
scene.view_settings.look = "AgX - Medium High Contrast"
scene.view_settings.exposure = spec.get("exposure", -0.95)
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam"))
scene.collection.objects.link(cam)
scene.camera = cam
cam.data.lens = 70
cam.data.sensor_fit = "VERTICAL"
cam.data.clip_start = 0.01
TAN = 12 / 70
ASPECT = scene.render.resolution_x / scene.render.resolution_y
ELEV = math.radians(5)


def mid_finger(j, u):
    return BONES[FINGER_BONES["middle"][j]].at(u)


def shot(t):
    """(target, picture height in metres) for each step; moves ease over 0.9 s from a step's start."""
    keys = [(0.0, [0, 0, 0.035, 0.40]), (SCATTER[1] + 0.2, [0, 0, 0.0, 0.42])]
    plan = {"carpals": [0, 0, -0.01, 0.30], "metacarpals": [0, 0, 0.015, 0.34], "phalanges": [0, 0, 0.04, 0.38],
            "tendons": [0, 0, 0.0, 0.42], "pulleys": [*Matrix.Rotation(math.radians(-78), 3, "Z") @ mid_finger(1, 0.6), 0.17],
            "thumb": [*(Matrix.Rotation(math.radians(-12), 3, "Z") @ Vector((0.02, 0, 0.03))), 0.27],
            "test": [0, 0, 0.035, 0.36], "nerves": [0, 0, 0.065, 0.25], "skin": [0, 0, 0.03, 0.40]}
    for name, v in plan.items():
        if name not in STEP:
            continue
        s = STEP[name]["start"]
        keys += [(s, keys[-1][1]), (s + 0.9, v)]
    if "pulleys" in STEP:  # the trigger finger: in on the first ring
        a1 = Matrix.Rotation(math.radians(-78), 3, "Z") @ mid_finger(0, 0.92)
        keys = sorted(keys + [(pu2 - 0.1, plan["pulleys"]), (pu2 + 0.5, [*a1, 0.13]), (SNAP + 0.5, [*a1, 0.13]),
                              (pu2e + 0.2, plan["pulleys"])], key=lambda x: x[0])
    keys.append((OUTRO["start"] + 0.6, [0, 0, 0.035, 0.40]))
    keys.sort(key=lambda x: x[0])
    v = track(keys, t)
    return Vector(v[:3]), v[3]


def cam_matrix(t):
    tgt, h = shot(t)
    d = h / (2 * TAN)
    back = Vector((0, -math.cos(ELEV), math.sin(ELEV)))
    rot = (-back).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    return Matrix.Translation(tgt + back * d) @ rot


CAMS = [cam_matrix(T(k)) for k in range(TOTAL)]
key_matrix(cam, CAMS)


# --- label pins (projected here) ----------------------------------------------------------------------------
def project(k, world):
    p = CAMS[k].inverted() @ world
    if p.z >= -1e-6:
        return None
    x = (p.x / -p.z) / (TAN * ASPECT)
    y = (p.y / -p.z) / TAN
    return [(0.5 + x / 2) * scene.render.resolution_x, (0.5 - y / 2) * scene.render.resolution_y]


def bone_point(name, u, n_side, k):
    f = OWNER.get(name)
    m = POSES[k][f][FINGER_BONES[f].index(name)] if f else Matrix()
    b = BONES[name]
    return root_matrix(T(k)) @ m @ b.surface(u, n_side, 0.001)


PINS = {  # label key -> (from, to, point at frame k)
    "carpals": (ca["lines"][0][0] + 0.9, ca["end"], lambda k: bone_point("Capitate bone.r", 0.5, PALM, k)),
    "metacarpals": (me0 + 1.3, STEP["metacarpals"]["end"], lambda k: bone_point("Third metacarpal bone.r", 0.5, PALM, k)),
    "phalanges": (ph0 + 1.0, line("phalanges", 1)[0], lambda k: bone_point(FINGER_BONES["middle"][1], 0.5, PALM, k)),
    "boxer": (line("phalanges", 1)[0] + 0.4, STEP["phalanges"]["end"],
              lambda k: bone_point("Fifth metacarpal bone.r", 0.8, PALM, k)),
    "tendons": (tn1 + 1.0, STEP["tendons"]["end"],
                lambda k: root_matrix(T(k)) @ posed("middle", FLEX["middle"][1], POSES[k])[4]),
    "pulleys": (pu1 + 1.1, pu2,
                lambda k: root_matrix(T(k)) @ POSES[k]["middle"][1] @ PULL[1][3]),
    "trigger": (pu2 + 0.4, STEP["pulleys"]["end"], lambda k: root_matrix(T(k)) @ POSES[k]["middle"][0] @ PULL[0][3]),
    "thumb": (th0 + 0.5, STEP["thumb"]["end"], lambda k: bone_point("Trapezium bone.r", 0.5, PALM, k)),
    "nerves": (nv1 + 1.2, STEP["nerves"]["end"],
               lambda k: root_matrix(T(k)) @ POSES[k]["index"][NUMB[1][3][0]] @ NUMB[1][3][1]),
}
if HAS_TEST:
    PINS["test"] = (te4, STEP["test"]["end"], lambda k: root_matrix(T(k)) @ POSES[k]["ring"][0] @ BANDS[0][2])
anchors = {}
for key, (a, b, fn) in PINS.items():
    for k in range(max(0, F(a)), min(TOTAL, F(b))):
        xy = project(k, fn(k))
        if xy:
            anchors[k] = {"label": key, "xy": xy}

scene.render.use_motion_blur = spec.get("blur", True)
scene.render.motion_blur_shutter = 0.5
scene.frame_start, scene.frame_end = 0, TOTAL - 1
out = Path(spec["out"])
out.mkdir(parents=True, exist_ok=True)
(out / "anchors.json").write_text(json.dumps(anchors))
(out / "events.json").write_text(json.dumps({  # for the sound (anatomy/build.py)
    "landings": sorted(a for n, a in appear.items() if n not in FOREARM), "scatter": SCATTER[0], "snap": SNAP,
    "rings": sorted(pu1 + 0.5 + 0.13 * r + (0 if f == "middle" else 0.75 + 0.1 * fi)
                    for fi, f in enumerate(["middle", "index", "ring", "little"]) for r in range(5)),
    "pen": PEN_AT, "counts": sorted(appear[n] for n in appear if n not in FOREARM)}))
print(f"BUILD scene ready: {TOTAL} frames, {len(anchors)} pinned frames")
if spec.get("only"):
    for k in spec["only"]:
        scene.frame_set(k)
        scene.render.filepath = str(out / f"{k:05d}.png")
        bpy.ops.render.render(write_still=True)
else:
    scene.render.filepath = str(out / "#####")
    bpy.ops.render.render(animation=True)
