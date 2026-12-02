"""The 3D layer of a Healing Clock video (anatomy/healing.py): one real femur breaks, and the camera stays on the break
while it heals, stage by stage. Runs inside Blender:

    blender -b --factory-startup --python render/healing_scene.py -- '<json spec>'

Same bone, materials, lights and camera language as render/fracture_scene.py (the CT femur, the gray studio, a 70 mm
lens 4 degrees from above), so the series looks like the fracture video it follows. What's new is the callus: one
sleeve of mesh around the break, built from the bone's own outline (each height's outline pushed out along the
spindle a real callus makes), with a shape key per stage (how thick and how lumpy) and a material keyed through the
stages' colours: dark clotted blood, pale blue-white cartilage, rough new bone, then the bone's own ivory as it thins
away. At the end the broken pieces swap for the whole femur under the thinned callus (the camera is pulling back),
and the last frame is the first frame, so the video loops.

spec: {"root", "out", "fps", "width", "height", "samples", "frames", "only",
       "timeline": [{"kind": "break" | "stage" | "end" | "outro", "start", "end", "name" (a stage), "label"}],
       "break_at": seconds}
Stage names the callus knows: hematoma, soft, hard, remodel.
"""

import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Matrix, Vector, kdtree, noise

spec = json.loads(sys.argv[sys.argv.index("--") + 1])
ROOT = Path(spec["root"])
FPS = spec.get("fps", 30)
scene = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)


# --- materials (fracture_scene.py's bone and marrow) --------------------------------------------------------------
def bumped(m, scale, strength, kind="noise"):
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    tex = nt.nodes.new("ShaderNodeTexNoise" if kind == "noise" else "ShaderNodeTexVoronoi")
    tex.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], tex.inputs["Vector"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    nt.links.new(tex.outputs["Fac" if kind == "noise" else "Distance"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return tex, bump


def material(name, rgb, roughness):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = roughness
    return m


BONE_RGB = (0.74, 0.69, 0.60)
IVORY = material("bone", BONE_RGB, 0.5)
IVORY.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.12
IVORY.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value = (0.004, 0.003, 0.002)
bumped(IVORY, 260, 0.06)
MARROW = material("marrow", (0.80, 0.36, 0.30), 0.8)
vor, _ = bumped(MARROW, 650, 0.35, "voronoi")
_nt = MARROW.node_tree
mix = _nt.nodes.new("ShaderNodeMix")  # dark red pits in the pink spongy bone
mix.data_type = "RGBA"
mix.inputs["A"].default_value = (0.82, 0.38, 0.32, 1)
mix.inputs["B"].default_value = (0.45, 0.07, 0.06, 1)
ramp = _nt.nodes.new("ShaderNodeMapRange")
ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.30, 0.0
_nt.links.new(vor.outputs["Distance"], ramp.inputs["Value"])
_nt.links.new(ramp.outputs["Result"], mix.inputs["Factor"])
depth = _nt.nodes.new("ShaderNodeAttribute")  # the hard outer shell: ivory within ~2.5 mm of the surface
depth.attribute_name = "depth"
rim = _nt.nodes.new("ShaderNodeMapRange")
rim.inputs["From Min"].default_value, rim.inputs["From Max"].default_value = 0.0012, 0.0024
shell = _nt.nodes.new("ShaderNodeMix")
shell.data_type = "RGBA"
shell.inputs["A"].default_value = (0.76, 0.71, 0.62, 1)
_nt.links.new(depth.outputs["Fac"], rim.inputs["Value"])
_nt.links.new(rim.outputs["Result"], shell.inputs["Factor"])
_nt.links.new(mix.outputs["Result"], shell.inputs["B"])
_nt.links.new(shell.outputs["Result"], _nt.nodes["Principled BSDF"].inputs["Base Color"])

# the callus: one material whose colour, roughness, sheen and bumpiness are keyed through the stages
# (0 clot, 1 cartilage, 2 new bone, 3 remodelled = the bone's own ivory)
STAGE_LOOK = [  # rgb, roughness, bump strength, subsurface
    ((0.10, 0.004, 0.006), 0.18, 0.25, 0.08),  # a dark, wet clot (AgX lifts it to a deep maroon)
    ((0.50, 0.66, 0.84), 0.28, 0.07, 0.45),    # cartilage: pale blue, smooth, a little translucent
    ((0.80, 0.70, 0.50), 0.75, 0.60, 0.05),    # woven bone: rough, porous, warmer than the bone
    (BONE_RGB, 0.50, 0.06, 0.12),              # remodelled: the bone itself
]
CALLUS = material("callus", STAGE_LOOK[0][0], 0.3)
_cb = CALLUS.node_tree.nodes["Principled BSDF"]
_cb.inputs["Subsurface Radius"].default_value = (0.004, 0.003, 0.002)
_, CALLUS_BUMP = bumped(CALLUS, 420, 0.2)
# near its ends the callus fades into the bone's own colour (vertex attribute "taper": 0 at the ends, 1 at the break)
_cn = CALLUS.node_tree
_taper = _cn.nodes.new("ShaderNodeAttribute")
_taper.attribute_name = "taper"
_fade = _cn.nodes.new("ShaderNodeMapRange")
_fade.inputs["From Min"].default_value, _fade.inputs["From Max"].default_value = 0.02, 0.2
_fade.inputs["To Min"].default_value, _fade.inputs["To Max"].default_value = 1.0, 0.0
_cn.links.new(_taper.outputs["Fac"], _fade.inputs["Value"])
CALLUS_MIX = _cn.nodes.new("ShaderNodeMix")
CALLUS_MIX.data_type = "RGBA"
CALLUS_MIX.inputs["B"].default_value = (*BONE_RGB, 1)
_cn.links.new(_fade.outputs["Result"], CALLUS_MIX.inputs["Factor"])
_cn.links.new(CALLUS_MIX.outputs["Result"], _cb.inputs["Base Color"])


def key_look(stage_pos, frame):
    """Key the callus material at a fractional stage position (0..3) on a frame."""
    i = min(int(stage_pos), 2)
    u = stage_pos - i
    a, b = STAGE_LOOK[i], STAGE_LOOK[i + 1]
    lerp = lambda x, y: x + (y - x) * u  # noqa: E731
    CALLUS_MIX.inputs["A"].default_value = (*[lerp(x, y) for x, y in zip(a[0], b[0])], 1)
    _cb.inputs["Roughness"].default_value = lerp(a[1], b[1])
    CALLUS_BUMP.inputs["Strength"].default_value = lerp(a[2], b[2])
    _cb.inputs["Subsurface Weight"].default_value = lerp(a[3], b[3])
    for sock in (CALLUS_MIX.inputs["A"], _cb.inputs["Roughness"], CALLUS_BUMP.inputs["Strength"], _cb.inputs["Subsurface Weight"]):
        sock.keyframe_insert("default_value", frame=frame)


# --- the femur (fracture_scene.py's) --------------------------------------------------------------------------------
def bake(o):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    old = o.data
    o.modifiers.clear()
    o.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)


def load_femur():
    """A real femur segmented from a CT scan (NIH 3D 3DPX-000168, public domain), mirrored into a right one."""
    bpy.ops.wm.stl_import(filepath=str(ROOT / "assets" / "models" / "femur_ct.stl"))
    o = bpy.context.selected_objects[0]
    o.data.transform(Matrix.Diagonal((-0.001, 0.001, 0.001, 1)))
    o.data.flip_normals()
    o.matrix_world = Matrix()
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    zs = [v.co.z for v in bm.verts]
    c = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((-c.x, -c.y, -(min(zs) + max(zs)) / 2)))
    bm.to_mesh(o.data)
    bm.free()
    o.data.materials.clear()
    o.data.materials.append(IVORY)
    m = o.modifiers.new("smooth", "SUBSURF")
    m.levels = m.render_levels = spec.get("subdiv", 1)
    bake(o)
    for p in o.data.polygons:
        p.use_smooth = True
    o.name = "femur"
    return o


def load_atlas(model, part, flip=False, spin=0.0):
    """An atlas bone (assets/models/<model>.blend), subdivided, its long axis turned upright (the end it's held by up,
    or the other with flip), turned `spin` degrees about that axis, centred like the femur."""
    with bpy.data.libraries.load(str(ROOT / "assets" / "models" / f"{model}.blend")) as (src, dst):
        dst.objects = [n for n in src.objects if n == part or n.startswith(part + ".0")]
    srco = dst.objects[0]
    o = bpy.data.objects.new("bone", srco.data.copy())
    scene.collection.objects.link(o)
    o.data.transform(srco.matrix_world)
    vs = [v.co.copy() for v in o.data.vertices]
    c = sum(vs, Vector()) / len(vs)
    axis = Vector((0.3, 0.3, 1.0)).normalized()
    for _ in range(40):  # power iteration: the direction the bone is longest in
        nxt = Vector()
        for v in vs:
            d = v - c
            nxt += d * d.dot(axis)
        axis = nxt.normalized()
    if axis.z < 0:
        axis = -axis
    if flip:
        axis = -axis
    rot = axis.rotation_difference(Vector((0, 0, 1))).to_matrix().to_4x4()
    o.data.transform(Matrix.Rotation(math.radians(spin), 4, "Z") @ rot @ Matrix.Translation(-c))
    bm = bmesh.new()
    bm.from_mesh(o.data)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    zs = [v.co.z for v in bm.verts]
    cc = sum((v.co for v in bm.verts), Vector()) / len(bm.verts)
    bmesh.ops.translate(bm, verts=bm.verts, vec=Vector((-cc.x, -cc.y, -(min(zs) + max(zs)) / 2)))
    bm.to_mesh(o.data)
    bm.free()
    o.data.materials.clear()
    o.data.materials.append(IVORY)
    m = o.modifiers.new("smooth", "SUBSURF")
    m.levels = m.render_levels = spec.get("subdiv", 2)
    bake(o)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


BONE = spec.get("bone")  # {"model", "part", "break_at" (0 bottom .. 1 top), "flip", "spin"}; none: the CT femur
FEMUR = load_atlas(BONE["model"], BONE["part"], BONE.get("flip", False), BONE.get("spin", 0.0)) if BONE else load_femur()
VERTS = [v.co.copy() for v in FEMUR.data.vertices]
SURFACE = kdtree.KDTree(len(VERTS))
for i, v in enumerate(VERTS):
    SURFACE.insert(v, i)
SURFACE.balance()
ZMIN, ZMAX = min(v.z for v in VERTS), max(v.z for v in VERTS)
Z0 = ZMIN + (ZMAX - ZMIN) * BONE.get("break_at", 0.5) if BONE else spec.get("break_z", 0.0)


def ring(z, band=None):
    band = band or BAND
    pts = [v for v in VERTS if abs(v.z - z) < band]
    c = sum(pts, Vector()) / len(pts)
    r = max(math.hypot(p.x - c.x, p.y - c.y) for p in pts)
    return c, r, pts


BAND = 0.003
R0 = ring(Z0)[1]
S = R0 / 0.0135  # everything near the break scales with the bone's thickness there (1 for the femur)
BAND = max(0.0015, 0.003 * S)
print(f"HEALING bone length {ZMAX - ZMIN:.3f} m, radius at the break {R0 * 1000:.1f} mm, scale {S:.2f}")


def solid(name, top, bot, frame=Matrix()):
    n, m = len(top) - 1, len(top[0]) - 1
    bm = bmesh.new()
    T = [[bm.verts.new(frame @ Vector(p)) for p in row] for row in top]
    B = [[bm.verts.new(frame @ Vector(p)) for p in row] for row in bot]
    for i in range(n):
        for j in range(m):
            bm.faces.new((T[i][j], T[i + 1][j], T[i + 1][j + 1], T[i][j + 1]))
            bm.faces.new((B[i][j], B[i][j + 1], B[i + 1][j + 1], B[i + 1][j]))
    edge = [(i, 0) for i in range(n)] + [(n, j) for j in range(m)] + [(i, m) for i in range(n, 0, -1)] + \
           [(0, j) for j in range(m, 0, -1)]
    for k, a in enumerate(edge):
        b = edge[(k + 1) % len(edge)]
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


def jag(x, y, amp, seed, freq=110.0):
    v = Vector((x * freq + seed * 7.1, y * freq - seed * 3.3, seed * 1.7))
    return amp * (noise.noise(v) + 0.5 * noise.noise(v * 2.7) + 0.25 * noise.noise(v * 6.1))


def halfspace(name, height, half=0.13, n=150, below=0.6, frame=Matrix()):
    xs = [-half + 2 * half * i / n for i in range(n + 1)]
    top = [[(x, y, height(x, y)) for y in xs] for x in xs]
    bot = [[(x, y, -below) for y in xs] for x in xs]
    return solid(name, top, bot, frame)


def boolean(o, cutter, op):
    m = o.modifiers.new("cut", "BOOLEAN")
    m.object, m.operation, m.solver = cutter, op, "EXACT"
    m.material_mode = "TRANSFER"
    bake(o)
    dep = o.data.attributes.get("depth") or o.data.attributes.new("depth", "FLOAT", "POINT")
    dep.data.foreach_set("value", [SURFACE.find(v.co)[2] for v in o.data.vertices])
    return o


def copy(name, src=None):
    src = src or FEMUR
    o = bpy.data.objects.new(name, src.data.copy())
    scene.collection.objects.link(o)
    return o


def centre(o):
    vs = o.data.vertices
    return sum((v.co for v in vs), Vector()) / len(vs)


# the break: fracture_scene.py's transverse cut (same jagged plane), the ends held in line with a small gap
C0, R0, _ = ring(Z0)
cutter = halfspace("cut", lambda x, y: jag(x, y, 0.0024 * S, 2, 110.0 / S), frame=Matrix.Translation((C0.x, C0.y, Z0)))
LOW = boolean(copy("low"), cutter, "INTERSECT")
HIGH = boolean(copy("high"), cutter, "DIFFERENCE")
bpy.data.objects.remove(cutter)
GAP = Vector(spec.get("gap", (0.0, 0.0, 0.003 * S)))  # the upper piece settles this far off (in line, a small gap)


# --- the callus sleeve ------------------------------------------------------------------------------------------
H = spec.get("callus_half", min(0.042 * S, 0.85 * (Z0 - ZMIN), 0.85 * (ZMAX - Z0)))  # how far it reaches; stays on the bone near an end
NZ, NA = 56, 96                     # rows up the bone, points around it


from mathutils.bvhtree import BVHTree  # noqa: E402

TREE = BVHTree.FromPolygons(VERTS, [tuple(p.vertices) for p in FEMUR.data.polygons])


def outline(z):
    """The bone's outline at height z: its centre and, per angle, the true distance to the surface (a ray cast in
    from outside, so the sleeve meets the bone exactly where it tapers away)."""
    c, r, _ = ring(z, 0.0025 * S)
    c = Vector((c.x, c.y, z))
    rad = []
    for k in range(NA):
        a = 2 * math.pi * (k + 0.5) / NA
        d = Vector((math.cos(a), math.sin(a), 0))
        hit = TREE.ray_cast(c + d * (r * 3), -d, r * 3)
        rad.append((hit[0] - c).length if hit[0] is not None else r)
    return c, rad


ROWS = []
for i in range(NZ + 1):
    z = Z0 - H + 2 * H * i / NZ
    ROWS.append((z, *outline(z)))


def sleeve_point(i, k, thick, lump, seed):
    """Row i, angle k of the sleeve at a thickness (metres at the break) and lumpiness (0..1)."""
    z, c, rad = ROWS[i]
    u = (z - Z0) / H
    prof = max(0.0, 1 - u * u) ** 2.4          # a spindle: thickest at the break, tapering into the bone
    a = 2 * math.pi * (k + 0.5) / NA
    bumps = lump * thick * 0.35 * noise.noise(Vector((math.cos(a) * 3 + seed, math.sin(a) * 3, u * 4)))
    r = rad[k] - 0.0005 * S + (thick + 0.0005 * S + bumps) * prof   # tucked just inside the bone at its ends
    return Vector((c.x + r * math.cos(a), c.y + r * math.sin(a), z))


bm = bmesh.new()
grid = [[bm.verts.new(sleeve_point(i, k, -0.0012 * S, 0.0, 0)) for k in range(NA)] for i in range(NZ + 1)]
for i in range(NZ):
    for k in range(NA):
        bm.faces.new((grid[i][k], grid[i][(k + 1) % NA], grid[i + 1][(k + 1) % NA], grid[i + 1][k]))
bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
me = bpy.data.meshes.new("callus")
bm.to_mesh(me)
bm.free()
me.materials.append(CALLUS)
_tp = me.attributes.new("taper", "FLOAT", "POINT")
_tp.data.foreach_set("value", [max(0.0, 1 - ((ROWS[i][0] - Z0) / H) ** 2) ** 2.4 for i in range(NZ + 1) for _ in range(NA)])
SLEEVE = bpy.data.objects.new("callus", me)
scene.collection.objects.link(SLEEVE)
for p in me.polygons:
    p.use_smooth = True
SLEEVE.shape_key_add(name="Basis")
CS = spec.get("callus_scale", 1.0)  # a smaller callus where the break heals with little outside lump (a wrist)
BUMP = spec.get("bump", 0.0)  # the share of the hard callus that never goes away (a collarbone's bump); 0: none
SHAPES = {  # thickness at the break (m, femur), lumpiness: the stage's shape when it's fully there
    "hematoma": (0.0042 * S * CS, 0.9),
    "soft": (0.0062 * S * CS, 0.25),
    "hard": (0.0070 * S * CS, 1.0),
    "remodel": (max(0.0008, 0.0070 * BUMP) * S, 0.1 + 0.5 * BUMP),  # a skin over the closed crack
}
for n, (thick, lump) in SHAPES.items():
    sk = SLEEVE.shape_key_add(name=n)
    for i in range(NZ + 1):
        for k in range(NA):
            sk.data[i * NA + k].co = sleeve_point(i, k, thick, lump, len(n))
    sk.slider_min, sk.slider_max = 0.0, 1.0
sub = SLEEVE.modifiers.new("smooth", "SUBSURF")
sub.levels = sub.render_levels = 1


def pin_at(thick):
    """Where a label pins the callus: its left-hand edge at the break, on the front half."""
    z, c, rad = min(ROWS, key=lambda r: abs(r[0] - Z0))
    k = int(NA * 0.62)  # the front-left edge (-y is the front): the label sits out to the left, over the studio
    a = 2 * math.pi * (k + 0.5) / NA
    r = rad[k] + max(thick, 0.0005 * S)
    return Vector((c.x + r * math.cos(a), c.y + r * math.sin(a), z))


# --- stage: lights, render settings (fracture_scene.py's) ------------------------------------------------------------
def light(name, loc, power, size, color=(1, 1, 1)):
    lt = bpy.data.lights.new(name, "AREA")
    lt.size, lt.energy, lt.color = size, power, color
    o = bpy.data.objects.new(name, lt)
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
WIDE_D = (ZMAX - ZMIN) / 0.78 / (2 * TAN)
CLOSE_D = spec.get("close", 2.6 * H / TAN)  # the close-up shows about 2.6 callus-lengths of bone


def frame_h(d):
    return 2 * d * TAN


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def look(target, d):
    back = Vector((0, -math.cos(ELEV), math.sin(ELEV)))
    pos = Vector(target) + back * d
    rot = (-back).to_track_quat("-Z", "Y").to_matrix().to_4x4()
    return Matrix.Translation(pos) @ rot


def aim(point, d, oy=0.0, ox=0.1):
    """Where the camera looks so `point` sits oy picture-heights above and ox picture-widths right of the centre
    (right, so the stage's name has room on the left, over the studio)."""
    return Vector(point) - Vector((ox * frame_h(d) * ASPECT, 0, oy * frame_h(d)))


pivot = bpy.data.objects.new("pivot", None)
scene.collection.objects.link(pivot)
for o in (FEMUR, LOW, HIGH, SLEEVE):
    o.parent = pivot


# --- animation ------------------------------------------------------------------------------------------------
TL = spec["timeline"]
TOTAL = spec["frames"]
F = lambda t: int(round(t * FPS))  # noqa: E731
BREAK = F(spec.get("break_at", 0.1))
stages = [s for s in TL if s["kind"] == "stage"]
end = next(s for s in TL if s["kind"] == "end")
outro = next(s for s in TL if s["kind"] == "outro")
SWAP = F(end["start"]) + F(0.5)  # the broken pieces give way to the whole bone, under the thinned callus
HIDE_SLEEVE = SWAP + F(0.6)

# the pieces: a jolt apart at the break, then settled in line with a small gap
c_high = centre(HIGH)
for k, amt in ((BREAK - 1, 0.0), (BREAK, 0.0), (BREAK + 2, 1.9), (BREAK + 4, 0.8), (BREAK + 7, 1.0)):
    HIGH.matrix_basis = Matrix.Translation(GAP * amt) @ Matrix.Translation(c_high) @ \
        Matrix.Rotation(math.radians(4 * max(0.0, amt - 1.0)), 4, "Y") @ Matrix.Translation(-c_high)
    HIGH.keyframe_insert("location", frame=k)
    HIGH.keyframe_insert("rotation_euler", frame=k)

# the ends knit: under the hard callus the upper piece settles back against the lower one (hidden by then)
hard = next((x for x in TL if x["kind"] == "stage" and x["name"] == "hard"), None)
if hard:
    for k, amt in ((F(hard["start"]) + F(1.4), 1.0), (F(hard["end"]), 0.0)):
        HIGH.matrix_basis = Matrix.Translation(GAP * amt)
        HIGH.keyframe_insert("location", frame=k)
        HIGH.keyframe_insert("rotation_euler", frame=k)

# chips flying out of the break for ~0.7 s (the crack the winners open on)
rng = random.Random(9)
CHIPS = []
for i in range(22):
    cb = bmesh.new()
    bmesh.ops.create_icosphere(cb, subdivisions=1, radius=1.0)
    for v in cb.verts:
        v.co *= rng.uniform(0.6, 1.3)
    cm = bpy.data.meshes.new("chip")
    cb.to_mesh(cm)
    cb.free()
    cm.materials.append(MARROW if rng.random() < 0.55 else IVORY)
    o = bpy.data.objects.new("chip", cm)
    scene.collection.objects.link(o)
    o.parent = pivot
    a = rng.uniform(0, 2 * math.pi)
    p0 = Vector((C0.x + R0 * math.cos(a), C0.y + R0 * math.sin(a), Z0 + rng.uniform(-0.004, 0.004) * S))
    v0 = (Vector((math.cos(a), math.sin(a) - 0.5, 0)).normalized() * rng.uniform(0.05, 0.22) + Vector((0, 0, rng.uniform(-0.04, 0.08)))) * (0.5 + 0.5 * S)
    size, life = rng.uniform(0.0006, 0.0022) * S, rng.uniform(0.6, 1.1)
    spin = Vector((rng.uniform(-20, 20), rng.uniform(-20, 20), rng.uniform(-20, 20)))
    o.scale = (0, 0, 0)
    o.keyframe_insert("scale", frame=BREAK - 1)
    for k in range(0, int(life * FPS) + 2, 2):
        t = k / FPS
        o.location = p0 + v0 * (1 - math.exp(-2.2 * t)) / 2.2 + Vector((0, 0, -0.08 * t * t))
        o.rotation_euler = spin * t
        o.scale = Vector((1, 1, 1)) * size * max(0.0, 1 - (t / life) ** 2)
        for path in ("location", "rotation_euler", "scale"):
            o.keyframe_insert(path, frame=BREAK + k)
    CHIPS.append(o)

# the callus: each stage grows in over its first 1.4 s (the clot from nothing), the one before giving way
GROW = F(1.4)


def grow(s):
    """Frames a stage takes to reach its full shape: 1.4 s, but remodeling carves the lump away over most of its stage
    (the narration says "slowly carved away")."""
    return max(GROW, int(0.85 * (F(s["end"]) - F(s["start"])))) if s["name"] == "remodel" else GROW
blocks = {n: SLEEVE.data.shape_keys.key_blocks[n] for n in SHAPES}
for n, kb in blocks.items():
    kb.value = 0.0
    kb.keyframe_insert("value", frame=0)
key_look(0.0, 0)
order = [s["name"] for s in stages]
for j, s in enumerate(stages):
    a = F(s["start"])
    kb = blocks[s["name"]]
    kb.value = 0.0
    kb.keyframe_insert("value", frame=a)
    kb.value = 1.0
    kb.keyframe_insert("value", frame=a + grow(s))
    if j:
        prev = blocks[order[j - 1]]
        prev.value = 1.0
        prev.keyframe_insert("value", frame=a)
        prev.value = 0.0
        prev.keyframe_insert("value", frame=a + grow(s))
    key_look(float(max(0, j - 1)) if j else 0.0, a)
    key_look(float(j) if j < 3 else 3.0, a + grow(s))
    if j == 2:  # new bone hardens on through its stage: rough at first, a touch smoother by the end
        key_look(2.0, F(s["end"]) - 2)
key_look(3.0, F(stages[-1]["end"]))

# visibility: whole bone until the break, the two pieces (and the callus) until the swap, then the whole bone
vis = {FEMUR: [(0, BREAK), (SWAP, TOTAL)], LOW: [(BREAK, SWAP)], HIGH: [(BREAK, SWAP)],
       SLEEVE: [(F(stages[0]["start"]), HIDE_SLEEVE)]}
if BUMP:  # the healed bump stays to the last frame: no swap
    vis = {FEMUR: [(0, BREAK)], LOW: [(BREAK, TOTAL)], HIGH: [(BREAK, TOTAL)], SLEEVE: [(F(stages[0]["start"]), TOTAL)]}
for o, spans in vis.items():
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=0)
    for a, b in spans:
        o.hide_render = False
        o.keyframe_insert("hide_render", frame=a)
        o.hide_render = True
        o.keyframe_insert("hide_render", frame=b)

# the camera: wide (the fracture video's opening framing) -> pushes in to the break -> stays close, drifting, while
# the bone turns slowly under the lights -> pulls back to exactly the opening framing for the loop
PUSH_A, PUSH_B = F(spec.get("push", [0.7, 3.0])[0]), F(spec.get("push", [0.7, 3.0])[1])
BACK_A, BACK_B = F(end["start"]) + F(0.3), F(outro["start"]) + F(0.8)
wide = (Vector((0, 0, 0)), WIDE_D * 1.02)
P0 = Vector((C0.x, C0.y, Z0))
TURN = spec.get("turn", [-18, 24])  # degrees the bone turns while it heals


def close_tgt(ang, d=CLOSE_D):
    """The break, turned with the bone, framed a little above the centre."""
    return aim(Matrix.Rotation(math.radians(ang), 4, "Z") @ P0, d)


pins = {}
for k in range(TOTAL):
    if k < PUSH_A:
        tgt, d, ang = wide[0], wide[1], 0.0
    elif k < PUSH_B:
        t = smooth((k - PUSH_A) / (PUSH_B - PUSH_A))
        d = wide[1] + (CLOSE_D - wide[1]) * t
        ang = TURN[0] * t
        tgt = wide[0].lerp(close_tgt(ang), t)
    elif k < BACK_A:
        t = (k - PUSH_B) / max(1, BACK_A - PUSH_B)
        d = CLOSE_D * (1 + 0.06 * math.sin(2 * math.pi * t * 2.5))  # a slow breathe in and out
        ang = TURN[0] + (TURN[1] - TURN[0]) * smooth(t)
        tgt = close_tgt(ang)
    elif k < BACK_B:
        t = smooth((k - BACK_A) / (BACK_B - BACK_A))
        d = CLOSE_D + (wide[1] - CLOSE_D) * t
        ang = TURN[1] * (1 - t)
        tgt = close_tgt(ang).lerp(wide[0], t)
    else:
        tgt, d, ang = wide[0], wide[1], 0.0
    cam.matrix_world = look(tgt, d)
    cam.keyframe_insert("location", frame=k)
    cam.keyframe_insert("rotation_euler", frame=k)
    pivot.rotation_euler = (0, 0, math.radians(ang))
    pivot.keyframe_insert("rotation_euler", frame=k)
for o in (cam, pivot):
    for fc in o.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation = "LINEAR"

# label pins: each stage's name pinned to the callus's edge, from 0.5 s into the stage until it ends
for j, s in enumerate(stages):
    for k in range(F(s["start"]) + F(0.5), F(s["end"])):
        g = min(1.0, (k - F(s["start"])) / grow(s))
        prev = SHAPES[order[j - 1]][0] if j else 0.0
        pins[k] = {"label": s["name"], "pin": pin_at(prev + (SHAPES[s["name"]][0] - prev) * g)}

scene.render.use_motion_blur = spec.get("blur", True)
scene.render.motion_blur_shutter = 0.6
scene.frame_start, scene.frame_end = 0, TOTAL - 1

W_, H_ = scene.render.resolution_x, scene.render.resolution_y
out = Path(spec["out"])
out.mkdir(parents=True, exist_ok=True)
anchors = {}
for k in sorted(pins):
    scene.frame_set(k)
    p = world_to_camera_view(scene, cam, pivot.matrix_world @ pins[k]["pin"])
    anchors[k] = {"label": pins[k]["label"], "xy": [p.x * W_, (1 - p.y) * H_]}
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
