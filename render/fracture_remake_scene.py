"""The 3D layer of fmt-types-52 ("9 ways a bone breaks"), a remake of the "Types of fracture" video with its own
breaks, camera and story: every type shows its CAUSE first (a force arrow, a tendon pulling, a weak spot eaten into
the bone, repeated loads), then the EFFECT (the break), step by step. Runs inside Blender:

    blender -b --factory-startup --python render/fracture_remake_scene.py -- '<json spec>'

The CT femur, materials and boolean cutters are render/fracture_scene.py's (that file stays byte-for-byte as it was,
so the published fmt-types-01 still rebuilds). What's new here:
  - two breaks the original never showed: butterfly (a wedge knocked out by a bending blow) and pathologic (a lesion
    grows in three steps, then a small bump breaks the bone through it), and stress (the hairline grows with each
    load), avulsion (a tendon on the bone, pulling the chip off) and greenstick (the bone visibly bends) told as stages
  - force arrows: per type a list of 3D polylines in the bone's frame; their screen points and how far each has grown
    are written per frame into anchors.json ("arrows"), and anatomy/types.py draws them with their word
  - the timeline carries "cause" and "crack" (seconds into the shot, from the narration: anatomy.types.plan) and, for
    repeated loads, "hits"; each shot's camera comes from its "cam" block (turn and elevation ranges, how near at the
    start, the break and the end, which way it whips in)
  - the hook is close-ups at changing angles, the intro rises from the knee to the whole bone, and the chart is 3 x 3

spec: as fracture_scene.py, plus "types": the names to build.
"""

import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Euler, Matrix, Vector, kdtree, noise

spec = json.loads(sys.argv[sys.argv.index("--") + 1])
ROOT = Path(spec["root"])
FPS = spec.get("fps", 30)
scene = bpy.context.scene
for o in list(bpy.data.objects):
    bpy.data.objects.remove(o)


# --- materials ----------------------------------------------------------------------------------------------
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
    return tex


def material(name, rgb, roughness):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*rgb, 1)
    b.inputs["Roughness"].default_value = roughness
    return m


IVORY = material("bone", (0.74, 0.69, 0.60), 0.5)
IVORY.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.12
IVORY.node_tree.nodes["Principled BSDF"].inputs["Subsurface Radius"].default_value = (0.004, 0.003, 0.002)
bumped(IVORY, 260, 0.06)
MARROW = material("marrow", (0.80, 0.36, 0.30), 0.8)
vor = bumped(MARROW, 650, 0.35, "voronoi")
_nt = MARROW.node_tree
mix = _nt.nodes.new("ShaderNodeMix")  # dark red pits in the pink spongy bone
mix.data_type = "RGBA"
mix.inputs["A"].default_value = (0.82, 0.38, 0.32, 1)
mix.inputs["B"].default_value = (0.45, 0.07, 0.06, 1)
ramp = _nt.nodes.new("ShaderNodeMapRange")
ramp.inputs["From Min"].default_value, ramp.inputs["From Max"].default_value = 0.30, 0.0
_nt.links.new(vor.outputs["Distance"], ramp.inputs["Value"])
_nt.links.new(ramp.outputs["Result"], mix.inputs["Factor"])
# the hard outer shell: within ~2.5 mm of the bone's surface the cut face is ivory, not pink
depth = _nt.nodes.new("ShaderNodeAttribute")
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


# --- the femur ----------------------------------------------------------------------------------------------
def bake(o):
    """Apply o's modifiers into its mesh."""
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    old = o.data
    o.modifiers.clear()
    o.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)


def load_femur():
    """A real femur segmented from a CT scan (NIH 3D 3DPX-000168, public domain), in millimetres and a left
    femur: scaled to metres and mirrored into a right one, so the head points right as in the reference."""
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


FEMUR = load_femur()
VERTS = [v.co.copy() for v in FEMUR.data.vertices]
SURFACE = kdtree.KDTree(len(VERTS))
for i, v in enumerate(VERTS):
    SURFACE.insert(v, i)
SURFACE.balance()
ZMIN, ZMAX = min(v.z for v in VERTS), max(v.z for v in VERTS)


def ring(z, band=0.003):
    pts = [v for v in VERTS if abs(v.z - z) < band]
    c = sum(pts, Vector()) / len(pts)
    r = max(math.hypot(p.x - c.x, p.y - c.y) for p in pts)
    return c, r, pts


def right_edge(z):
    """Where a label pins a break at height z: the right-hand edge of the bone's front half."""
    c, r, pts = ring(z, 0.004)
    front = [p for p in pts if p.y < c.y - 0.2 * r] or pts
    return max(front, key=lambda p: p.x).copy()


# --- cutters ------------------------------------------------------------------------------------------------
def solid(name, top, bot, frame=Matrix()):
    """A closed mesh between two height grids (lists of rows of points), moved by `frame`, with marrow on it."""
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
    """Everything under the surface z = height(x, y) (local coordinates, then `frame`)."""
    xs = [-half + 2 * half * i / n for i in range(n + 1)]
    top = [[(x, y, height(x, y)) for y in xs] for x in xs]
    bot = [[(x, y, -below) for y in xs] for x in xs]
    return solid(name, top, bot, frame)


def plane_cut(name, z0, tilt=0.0, amp=0.0024, seed=1, about="y"):
    """Under a jagged plane through the shaft at height z0, tilted `tilt` degrees (rising to +x, or +y)."""
    c, _, _ = ring(z0)
    t = math.tan(math.radians(tilt))
    return halfspace(name, lambda x, y: (t * x if about == "y" else t * y) + jag(x, y, amp, seed),
                     frame=Matrix.Translation((c.x, c.y, z0)))


def boolean(o, cutter, op):
    m = o.modifiers.new("cut", "BOOLEAN")
    m.object, m.operation, m.solver = cutter, op, "EXACT"
    m.material_mode = "TRANSFER"
    bake(o)
    depth = o.data.attributes.get("depth") or o.data.attributes.new("depth", "FLOAT", "POINT")
    depth.data.foreach_set("value", [SURFACE.find(v.co)[2] for v in o.data.vertices])  # how far inside the bone
    return o


def copy(name, src=None):
    src = src or FEMUR
    o = bpy.data.objects.new(name, src.data.copy())
    scene.collection.objects.link(o)
    return o


def split(name, cutters):
    """Cut the femur with half-spaces into every non-empty piece (inside/outside each cutter)."""
    pieces = [copy(name)]
    for k, cut in enumerate(cutters):
        nxt = []
        for p in pieces:
            a = boolean(copy(p.name + "a", p), cut, "INTERSECT")
            b = boolean(copy(p.name + "b", p), cut, "DIFFERENCE")
            bpy.data.objects.remove(p)
            nxt += [x for x in (a, b) if len(x.data.vertices) > 60 or bpy.data.objects.remove(x)]
        pieces = nxt
    return pieces


def centre(o):
    vs = o.data.vertices
    return sum((v.co for v in vs), Vector()) / len(vs)

def surface(origin, direction):
    """Where a ray from outside hits the femur (its mesh, before any move), with the surface normal."""
    ok, loc, nrm, _ = FEMUR.ray_cast(Vector(origin), Vector(direction).normalized())
    return (loc, nrm) if ok else (None, None)


def crack_tube(name, samples, closed=False, depth=0.0026):
    """A thin solid along the surface, for hairline cracks: samples are (point, outward normal, side, half width)."""
    bm = bmesh.new()
    rings = []
    for p, out, side, w in samples:
        rings.append([bm.verts.new(p + side * a + out * b) for a, b in ((-w, 0.0015), (w, 0.0015), (w, -depth), (-w, -depth))])
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for a, b in pairs:
        for i in range(4):
            bm.faces.new((a[i], a[(i + 1) % 4], b[(i + 1) % 4], b[i]))
    if not closed:
        bm.faces.new(rings[0][::-1])
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(MARROW)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    o.hide_render = True
    return o


def bulge(o, zb, height, half, ridges=0.0):
    """Push the surface out in a band around zb (a buckle), denser mesh there first."""
    bm = bmesh.new()
    bm.from_mesh(o.data)
    near = [e for e in bm.edges if any(abs(v.co.z - zb) < half + 0.003 for v in e.verts)]
    bmesh.ops.subdivide_edges(bm, edges=near, cuts=2, use_grid_fill=True)
    c, _, _ = ring(zb)
    for v in bm.verts:
        d = v.co.z - zb
        if abs(d) < half:
            w = math.cos(math.pi * d / (2 * half)) ** 2
            ridge = 1.0 if not ridges else 0.55 + 0.45 * math.cos(2 * math.pi * d / ridges)
            out = Vector((v.co.x - c.x, v.co.y - c.y, 0))
            if out.length > 1e-6:
                v.co += out.normalized() * height * w * ridge * (1 + 0.35 * noise.noise(v.co * 300))
    bm.to_mesh(o.data)
    bm.free()
    for p in o.data.polygons:
        p.use_smooth = True
    return o


TENDON = material("tendon", (0.86, 0.83, 0.76), 0.32)  # the glossy white cord in the avulsion shot
TENDON.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.2
bumped(TENDON, 900, 0.05)


def split_from(src, name, cut):
    """src cut by one half-space: (the part under it, the part over it)."""
    low = boolean(copy(name + "_low", src), cut, "INTERSECT")
    high = boolean(copy(name + "_high", src), cut, "DIFFERENCE")
    return low, high


def lumpy(name, radius, seed, at):
    """An irregular ball (a cutter): a lesion, a chip's outline."""
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=5, radius=radius)
    for v in bm.verts:
        v.co += v.co.normalized() * jag(v.co.x, v.co.y + v.co.z, radius * 0.22, seed, 160)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    me.materials.append(MARROW)
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    o.location = at
    o.hide_render = True
    return o


def arc(c, radius, z, a0, a1, n=18):
    """Points round the shaft at height z, from angle a0 to a1 (degrees; 270 is the front, facing the camera)."""
    return [Vector((c.x + radius * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
                    c.y + radius * math.sin(math.radians(a0 + (a1 - a0) * i / n)), z)) for i in range(n + 1)]


def bend(o, z0, amount, width=0.11):
    """Bow the bone toward +x around height z0 (a child's bone giving way before it cracks)."""
    for v in o.data.vertices:
        v.co.x += amount * math.exp(-((v.co.z - z0) / width) ** 2)
    o.data.update()
    return o


# --- the nine breaks: cause, then effect --------------------------------------------------------------------
# Each returns its pieces (with their final move), the label's pin, the camera's focus, its force "arrows" (3D
# polylines in the bone's frame: the last point is the tip; "late": shown only that many seconds before the break;
# "pulse": slams in at every hit; "curve": sweeps round instead of pushing in), and "stages": meshes that replace
# the whole bone one after another during the cause (a lesion growing, a crack lengthening, the bone bending).
def spiral():
    z0 = 0.0
    c, r, _ = ring(z0)
    pitch = 0.085

    def h(x, y):
        a = math.atan2(y, x) % (2 * math.pi)
        return -pitch / 2 + pitch * a / (2 * math.pi) + jag(x, y, 0.0009, 5)
    cut = halfspace("sp", h, half=0.09, n=260, frame=Matrix.Translation((c.x, c.y, z0)))
    low, high = split_from(FEMUR, "spiral", cut)
    c2, r2, _ = ring(0.034)
    return dict(pieces=[(high, (0, -0.002, 0.009), (4, 0, 18)), (low, (0, 0, 0), (0, 0, 0))], z=0.0, pin_z=0.022,
                burst=True, arrows=[{"pts": arc(c2, r2 + 0.007, 0.034, 205, 330), "word": "TWIST", "curve": True}])


def butterfly():
    """A bending blow from the side (-x): the far side snaps straight across, and a wedge (the butterfly fragment)
    breaks loose on the side that was hit, its base on that surface and its point toward the far side."""
    z0 = 0.0
    c, r, _ = ring(z0)
    apex, t = 0.3 * r, math.tan(math.radians(36))
    fr = Matrix.Translation((c.x, c.y, z0))
    upper = halfspace("bf1", lambda x, y: max(0.0, (apex - x) * t) + jag(x, y, 0.0018, 41), half=0.09, n=200, frame=fr)
    lower = halfspace("bf2", lambda x, y: (x - apex) * t + jag(x, y, 0.0018, 43), half=0.09, n=200, frame=fr)
    bottom, top = split_from(FEMUR, "butterfly", upper)
    rest, wedge = split_from(bottom, "butterfly_w", lower)
    bpy.data.objects.remove(bottom)
    side = Vector((c.x - r - 0.003, c.y - 0.006, z0))
    return dict(pieces=[(top, (0.003, 0, 0.006), (0, 4, 0)), (rest, (0, 0, 0), (0, 0, 0)),
                        (wedge, (-0.011, -0.006, 0.0), (0, -10, -14))], z=z0, burst=True,
                pin=centre(wedge) + Vector((-0.006, -0.008, 0)),
                arrows=[{"pts": [side + Vector((-0.07, -0.004, 0)), side], "word": "HIT"}])


def avulsion():
    """A tendon on the inner side of the knee end pulls hard: the chip it's attached to comes away with it."""
    band = [v for v in VERTS if ZMIN + 0.03 < v.z < ZMIN + 0.06]
    tip = max(band, key=lambda v: v.x)
    blob = lumpy("av", 0.022, 31, tip + Vector((0.004, -0.002, 0.004)))
    chip = boolean(copy("avulsion_chip"), blob, "INTERSECT")
    rest = boolean(copy("avulsion"), blob, "DIFFERENCE")
    u = Vector((0.32, -0.05, 1.0)).normalized()  # up the inner thigh
    start = centre(chip) - u * 0.002
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=28, radius1=0.0042, radius2=0.0036, depth=0.13)
    me = bpy.data.meshes.new("tendon")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(TENDON)
    for p in me.polygons:
        p.use_smooth = True
    cord = bpy.data.objects.new("tendon", me)
    scene.collection.objects.link(cord)
    cord.data.transform(Matrix.Translation(start + u * 0.065) @ u.to_track_quat("Z", "Y").to_matrix().to_4x4())
    pull = tuple(u * 0.018 + Vector((0.004, -0.002, 0)))
    return dict(pieces=[(rest, (0, 0, 0), (0, 0, 0)), (chip, pull, (6, 12, -8)), (cord, pull, (0, 0, 0))],
                always=[cord], z=tip.z, pin=tip + Vector((0.004, -0.004, 0.0)), focus=tip + Vector((-0.012, 0, 0.03)),
                arrows=[{"pts": [start + u * 0.05 + Vector((0.012, -0.012, 0)), start + u * 0.088 + Vector((0.012, -0.012, 0))],
                         "word": "PULL"}])


def stress_tube(name, z1, z2, frac):
    """A hairline down the front of the shaft between z1 and z2, the middle `frac` of it."""
    c, _, _ = ring((z1 + z2) / 2)
    K = 90
    lo, hi = int(K * (0.5 - frac / 2)), int(K * (0.5 + frac / 2))
    samples = []
    for k in range(lo, hi + 1):
        z = z1 + (z2 - z1) * k / K
        x = c.x - 0.002 + 0.0006 * math.sin(k * 0.45) + 0.0009 * noise.noise(Vector((k * 0.12, 1.3, 2.1)))
        hit, nrm = surface((x, -0.3, z), (0, 1, 0))
        side = nrm.cross(Vector((0, 0, 1))).normalized()
        samples.append((hit, nrm, side, 0.0011 * math.sin(math.pi * (k - lo) / max(1, hi - lo)) ** 0.5 + 0.00006))
    return boolean(copy(name), crack_tube(name + "_t", samples), "DIFFERENCE"), samples


def stress():
    """Load after load: the hairline grows with each one (stages), and is complete at the last."""
    z1, z2 = 0.015, 0.075
    c, r, _ = ring((z1 + z2) / 2)
    stages = [stress_tube(f"stress{k}", z1, z2, f)[0] for k, f in enumerate((0.3, 0.62))]
    bone, samples = stress_tube("stress", z1, z2, 1.0)
    x, y = c.x - r - 0.006, c.y - 0.004
    return dict(pieces=[(bone, (0, 0, 0), (0, 0, 0))], z=(z1 + z2) / 2, pin=samples[int(len(samples) * 0.62)][0] + Vector((0.0008, 0, 0)),
                stages=stages, small=True,
                arrows=[{"pts": [Vector((x, y, z2 + 0.034)), Vector((x, y, z2 + 0.006))], "word": "EVERY STEP", "pulse": True},
                        {"pts": [Vector((x, y, z1 - 0.034)), Vector((x, y, z1 - 0.006))], "word": "", "pulse": True}])


def pathologic():
    """A lesion eats into the front of the upper shaft in three steps; then a small bump breaks the bone through it."""
    zl = 0.07
    c, r, _ = ring(zl)
    hit, nrm = surface((c.x - 0.3 * r, -0.3, zl), (0, 1, 0))
    stages = []
    for k, R in enumerate((0.0045, 0.0075, 0.0105)):
        stages.append(boolean(copy(f"patho{k}"), lumpy(f"pl{k}", R, 51, hit - nrm * R * 0.42), "DIFFERENCE"))
    low, high = split_from(stages[-1], "pathologic", plane_cut("pt", zl, 8, amp=0.0022, seed=47))
    side = Vector((c.x - r - 0.002, c.y - 0.004, zl + 0.004))
    return dict(pieces=[(high, (0.001, -0.001, 0.005), (5, 0, -4)), (low, (0, 0, 0), (0, 0, 0))], z=zl, stages=stages,
                pin=hit + Vector((0.004, -0.002, -0.006)), focus=Vector((c.x, c.y, zl)),
                arrows=[{"pts": [side + Vector((-0.028, -0.004, 0.004)), side], "word": "SMALL BUMP", "late": 0.75}])


def greenstick():
    """A bend from the side: the bone bows (a stage), then cracks on the stretched side and stays bent on the other."""
    z0 = 0.03
    c, r, _ = ring(z0)
    n, half, apex = 180, 0.08, -0.45 * r
    xs = [apex + (half - apex) * i / n for i in range(n + 1)]
    ys = [-half + 2 * half * i / n for i in range(n + 1)]

    def open_(x):
        return 0.0006 + ((x - apex) / (r - apex)) ** 0.85 * 0.018

    top = [[(x, y, open_(x) / 2 + jag(x, y, 0.004, 7)) for y in ys] for x in xs]
    bot = [[(x, y, -open_(x) / 2 + jag(x, y, 0.004, 7) + jag(x, y, 0.0015, 8, 300)) for y in ys] for x in xs]
    wedge = solid("gs", top, bot, Matrix.Translation((c.x, c.y, z0)))
    bone = bend(boolean(copy("greenstick"), wedge, "DIFFERENCE"), z0, 0.015, 0.09)
    bowing = bend(copy("greenstick_bow"), z0, 0.0075, 0.09)
    side = Vector((c.x - r - 0.004, c.y - 0.004, z0))
    return dict(pieces=[(bone, (0, 0, 0), (0, 0, 0))], z=z0, stages=[bowing], pin=right_edge(z0) + Vector((0.015, 0, 0.004)),
                arrows=[{"pts": [side + Vector((-0.06, 0, 0)), side], "word": "BEND"}])


def impacted():
    """Pushed from both ends at once: the ends drive into each other, a seam with the bone bulging under it."""
    z0 = ZMIN + 0.11
    c, r, _ = ring(z0)
    n, half = 170, 0.09
    xs = [-half + 2 * half * i / n for i in range(n + 1)]
    seam = solid("im", [[(x, y, jag(x, y, 0.003, 37) + 0.0011) for y in xs] for x in xs],
                 [[(x, y, jag(x, y, 0.003, 37) - 0.0011) for y in xs] for x in xs], Matrix.Translation((c.x, c.y, z0)))
    bone = boolean(copy("impacted"), seam, "DIFFERENCE")
    bone = bulge(bone, z0 - 0.0045, 0.0018, 0.005)
    x, y = c.x - 0.2 * r, c.y - r - 0.012
    return dict(pieces=[(bone, (0, 0, -0.0015), (0, 0, 0))], z=z0,
                arrows=[{"pts": [Vector((x, y, z0 + 0.058)), Vector((x, y, z0 + 0.016))], "word": "PUSH"},
                        {"pts": [Vector((x, y, z0 - 0.058)), Vector((x, y, z0 - 0.016))], "word": ""}])


def oblique():
    low, high = split_from(FEMUR, "oblique", plane_cut("ob", 0.0, 34, seed=3))
    c, r, _ = ring(0.0)
    side = Vector((c.x - r - 0.003, c.y - 0.006, -0.004))
    return dict(pieces=[(high, (0.004, -0.001, 0.006), (4, -3, 0)), (low, (0, 0, 0), (0, 0, 0))], z=0.01, burst=True,
                arrows=[{"pts": [side + Vector((-0.05, -0.004, 0.04)), side], "word": "ANGLED FORCE"}])


def comminuted():
    z1, z2 = -0.03, 0.03
    c, r, _ = ring(0.0)
    cuts = [plane_cut("cm1", z1, -14, amp=0.0034, seed=13), plane_cut("cm2", z2, 12, amp=0.0034, seed=17, about="x")]
    pieces = [FEMUR]
    for k, cut in enumerate(cuts):
        nxt = []
        for p in pieces:
            lo, hi = split_from(p, f"cm{k}{len(nxt)}", cut)
            nxt += [x for x in (lo, hi) if len(x.data.vertices) > 60 or bpy.data.objects.remove(x)]
        pieces = nxt
    mid = [p for p in pieces if z1 + 0.004 < centre(p).z < z2 - 0.004]
    ends = [p for p in pieces if p not in mid]
    splits = []
    for k, (ang, tilt) in enumerate([(20, 24), (115, 32), (65, 58)]):
        fr = Matrix.Translation((c.x, c.y, 0.0)) @ Matrix.Rotation(math.radians(ang), 4, "Z") @ \
            Matrix.Rotation(math.radians(90 - tilt), 4, "Y")
        splits.append(halfspace(f"cs{k}", lambda x, y, k=k: jag(x, y, 0.0034, 20 + k), half=0.08, n=110, frame=fr))
    frags = []
    for p in mid:
        part = [p]
        for cut in splits:
            nxt = []
            for q in part:
                a = boolean(copy(q.name + "a", q), cut, "INTERSECT")
                b = boolean(copy(q.name + "b", q), cut, "DIFFERENCE")
                bpy.data.objects.remove(q)
                nxt += [x for x in (a, b) if len(x.data.vertices) > 60 or bpy.data.objects.remove(x)]
            part = nxt
        frags += part
    rng = random.Random(4)
    moves = []
    for f in frags:
        d = centre(f) - Vector((c.x, c.y, centre(f).z))
        d = d.normalized() if d.length > 1e-6 else Vector((1, 0, 0))
        moves.append((f, tuple(d * rng.uniform(0.005, 0.009) + Vector((0, -0.002, 0))),
                      (rng.uniform(-12, 12), rng.uniform(-12, 12), rng.uniform(-14, 14))))
    top = max(ends, key=lambda p: centre(p).z)
    moves += [(top, (0, 0, 0.006), (3, 0, 0)), (min(ends, key=lambda p: centre(p).z), (0, 0, -0.003), (-2, 0, 0))]
    side = Vector((c.x - r - 0.004, c.y - 0.01, 0.004))
    return dict(pieces=moves, z=0.0, pin_z=0.012, burst=True,
                arrows=[{"pts": [side + Vector((-0.052, -0.016, 0.014)), side], "word": "CRASH", "big": True}])


BUILDERS = {"spiral": spiral, "butterfly": butterfly, "avulsion": avulsion, "stress": stress,
            "pathologic": pathologic, "greenstick": greenstick, "impacted": impacted, "oblique": oblique,
            "comminuted": comminuted}
FRACTURES = {}
for name in spec.get("types", list(BUILDERS)):
    f = BUILDERS[name]()
    f.setdefault("pin", right_edge(f.get("pin_z", f["z"])))
    f.setdefault("focus", Vector((ring(f["z"])[0].x, ring(f["z"])[0].y, f["z"])))
    f.setdefault("stages", [])
    f.setdefault("always", [])
    f.setdefault("arrows", [])
    FRACTURES[name] = f
    print(f"{name}: pieces", [len(p.data.vertices) for p, _, _ in f["pieces"]], "stages", len(f["stages"]), flush=True)
KEEP = {FEMUR} | {o for f in FRACTURES.values() for o in [p for p, _, _ in f["pieces"]] + f["stages"]}
for o in list(bpy.data.objects):  # the cutters, and anything a builder left behind
    if o not in KEEP:
        bpy.data.objects.remove(o)


def moved(piece, offset, rot, k=1.0):
    """The piece's matrix after k (0..1) of its final move."""
    c = centre(piece)
    r = Euler(tuple(math.radians(a) * k for a in rot)).to_matrix().to_4x4()
    return Matrix.Translation(Vector(offset) * k) @ Matrix.Translation(c) @ r @ Matrix.Translation(-c)


# --- stage: lights, render settings (as fracture_scene.py) ---------------------------------------------------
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


# --- camera ---------------------------------------------------------------------------------------------------
TAN = 12 / cam.data.lens
ASPECT = scene.render.resolution_x / scene.render.resolution_y
WIDE_D, CLOSE_D = (ZMAX - ZMIN) / 0.78 / (2 * TAN), 0.31


def frame_h(d):
    return 2 * d * TAN


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def near(f):
    """Camera distance for a nearness f: 0 shows the whole femur, 1 the original close-up; past 1 is closer still."""
    return WIDE_D * (CLOSE_D / WIDE_D) ** f


def axes(elev):
    back = Vector((0, -math.cos(elev), math.sin(elev)))
    rot = (-back).to_track_quat("-Z", "Y").to_matrix()
    return back, rot.col[0], rot.col[1], rot.to_4x4()


def look(target, d, elev, slide=0.0, lift=0.0):
    """Camera matrix: looking at target from distance d, from `elev` radians above; slide/lift move it sideways or
    up by that many picture widths/heights (the whips)."""
    back, right, up, rot = axes(elev)
    pos = Vector(target) + back * d + right * slide * frame_h(d) * ASPECT + up * lift * frame_h(d)
    return Matrix.Translation(pos) @ rot


def aim(point, d, elev, ox=-0.06, oy=0.07):
    """Where the camera looks so `point` lands ox picture-widths right and oy picture-heights above the centre."""
    _, right, up, _ = axes(elev)
    return Vector(point) - right * ox * frame_h(d) * ASPECT - up * oy * frame_h(d)


pivot = bpy.data.objects.new("pivot", None)
scene.collection.objects.link(pivot)
FEMUR.parent = pivot
for f in FRACTURES.values():
    for piece, _, _ in f["pieces"]:
        piece.parent = pivot
    for s in f["stages"]:
        s.parent = pivot

ALL = [FEMUR] + list({o for f in FRACTURES.values() for o in [p for p, _, _ in f["pieces"]] + f["stages"]})
TL = spec.get("timeline", [])
TOTAL = spec.get("frames", 1)
F = lambda t: int(round(t * FPS))  # noqa: E731
shown: dict[int, set] = {}


def show(objs, a, b):
    for k in range(a, b):
        shown.setdefault(k, set()).update(objs)


def key_piece(piece, off, rot, at, until=None):
    steps = ((at - 1, 0.0), (at, 0.0), (at + 2, 1.15), (at + 4, 0.95), (at + 6, 1.0))
    if until:
        steps = ((at - 1, 0.0), (at, 0.0), (at + 2, 0.6), (at + 4, 0.5), (until, 1.0))
    for k, amt in steps:
        piece.matrix_basis = moved(piece, off, rot, amt)
        piece.keyframe_insert("location", frame=k)
        piece.keyframe_insert("rotation_euler", frame=k)


CHIPS = []


def burst(f, at, rng, n=22):
    """Bone chips flying out of the break at frame `at` for ~0.7 s (only the breaks that snap with force)."""
    c, r, _ = ring(f["z"])
    for i in range(n):
        bm = bmesh.new()
        bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
        for v in bm.verts:
            v.co *= rng.uniform(0.6, 1.3)
        me = bpy.data.meshes.new("chip")
        bm.to_mesh(me)
        bm.free()
        me.materials.append(MARROW if rng.random() < 0.55 else IVORY)
        o = bpy.data.objects.new("chip", me)
        scene.collection.objects.link(o)
        o.parent = pivot
        a = rng.uniform(0, 2 * math.pi)
        p0 = Vector((c.x + r * math.cos(a), c.y + r * math.sin(a), f["z"] + rng.uniform(-0.004, 0.004)))
        v0 = Vector((math.cos(a), math.sin(a) - 0.5, 0)).normalized() * rng.uniform(0.05, 0.2) + Vector((0, 0, rng.uniform(-0.04, 0.08)))
        size = rng.uniform(0.0006, 0.002)
        spin = Vector((rng.uniform(-20, 20), rng.uniform(-20, 20), rng.uniform(-20, 20)))
        life = rng.uniform(0.6, 1.0)
        for k in range(0, int(life * FPS) + 2, 2):
            t = k / FPS
            o.location = p0 + v0 * (1 - math.exp(-2.2 * t)) / 2.2 + Vector((0, 0, -0.08 * t * t))
            o.rotation_euler = spin * t
            o.scale = Vector((1, 1, 1)) * size * max(0.0, 1 - (t / life) ** 2)
            o.keyframe_insert("location", frame=at + k)
            o.keyframe_insert("rotation_euler", frame=at + k)
            o.keyframe_insert("scale", frame=at + k)
        CHIPS.append(o)
        show([o], at, at + int(life * FPS) + 2)


def arrow_state(ar, k, cause, crack, hits):
    """(grow 0-1, shift in arrow lengths, alpha) of a force arrow at frame k, or None while it's hidden."""
    start = crack - F(ar["late"]) if ar.get("late") else cause
    if k < start or k > crack + F(0.5):
        return None
    if k >= crack:  # the break: the arrow follows through a little and fades
        u = (k - crack) / F(0.5)
        return 1.0, 0.12 * smooth(u * 2), 1.0 - smooth(u)
    grow = smooth((k - start) / F(0.3))
    if ar.get("curve"):  # a twist: the arc sweeps round from the cause to the break
        return 0.15 + 0.85 * smooth((k - start) / max(1, crack - start)), 0.0, 1.0
    if ar.get("pulse") and hits:  # repeated loads: back off, then slam in for each hit
        nxt = next((h for h in hits if h >= k), crack)
        u = 1 - (nxt - k) / F(0.32)
        return grow, -0.45 * (1 - max(0.0, u) ** 2), 0.75 + 0.25 * max(0.0, u)
    return grow, -0.3 * (1 - ((k - start) / max(1, crack - start)) ** 2), 1.0


rng = random.Random(9)
cams, pivots, pins, arrows_at = {}, {}, {}, {}
ELEV = math.radians(4)
FLASH_ANGLES = [(-32, 14), (28, -10), (-14, 20), (36, -6), (-24, 8), (18, -14)]  # (turn, elevation) per hook cut
for seg in TL:
    a, b = F(seg["start"]), F(seg["end"])
    if seg["kind"] == "flash":  # the hook: close-ups, each break from a new angle, half a second each
        names = seg["types"]
        step = (b - a) / len(names)
        for i, n in enumerate(names):
            fa, fb = a + int(i * step), a + int((i + 1) * step)
            f = FRACTURES[n]
            for piece, off, rot in f["pieces"]:
                key_piece(piece, off, rot, fa + 1)
            show([p for p, _, _ in f["pieces"]], fa, fb)
            if f.get("burst"):
                burst(f, fa + 1, rng, 16)
            turn, el = FLASH_ANGLES[i % len(FLASH_ANGLES)]
            for k in range(fa, fb):
                u = (k - fa) / max(1, fb - fa)
                d = near(0.62 + 0.12 * u)
                e = math.radians(el)
                rotz = Matrix.Rotation(math.radians(turn), 4, "Z")
                cams[k] = look(aim(rotz @ Vector(f["focus"]), d, e, 0.0, 0.04), d, e)
                pivots[k] = math.radians(turn)
                pins[k] = {"pin": f["pin"], "label": n, "small": True}
    elif seg["kind"] == "intro":  # rise from low by the knee to the whole bone, turning to face it
        show([FEMUR], a, b)
        low = Vector((0, 0, ZMIN + 0.07))
        for k in range(a, b):
            t = smooth((k - a) / max(1, b - a - 6))
            d = near(0.85 * (1 - t))
            e = math.radians(-24 + 28 * t)
            cams[k] = look(low.lerp(Vector((0, 0, 0)), t), d, e)
            pivots[k] = math.radians(70 * (1 - t))
    elif seg["kind"] == "type":
        f = FRACTURES[seg["name"]]
        cm = {"turn": [-10, 12], "elev": [4, 4], "near": [0.0, 0.6, 1.0], "whip": "right", "oy": 0.07, **seg.get("cam", {})}
        crack = a + F(seg.get("crack", 0.45))
        cause = a + F(seg.get("cause", 0.45))
        hits = [a + F(h) for h in seg.get("hits", [])]
        # the whole bone until the cause has stages to show; each stage takes over in turn; the pieces at the break
        stages = f["stages"]
        if stages:
            times = hits[: len(stages)] if len(hits) > len(stages) else \
                [cause + int((crack - F(0.85 if f["arrows"] and f["arrows"][0].get("late") else 0.2) - cause) * (j + 1) / (len(stages) + 1))
                 for j in range(len(stages))]
            show([FEMUR], a, times[0])
            for j, s in enumerate(stages):
                show([s], times[j], times[j + 1] if j + 1 < len(stages) else crack)
        else:
            show([FEMUR], a, crack)
        show(f["always"], a, crack)
        show([p for p, _, _ in f["pieces"]], crack, b)
        for piece, off, rot in f["pieces"]:
            key_piece(piece, off, rot, crack, b - F(0.3))
        if f.get("burst"):
            burst(f, crack, rng)
        whip = F(0.27)
        shake = random.Random(len(seg["name"]))
        for k in range(a, b):
            u = (k - a) / max(1, b - a)
            ang = math.radians(cm["turn"][0] + (cm["turn"][1] - cm["turn"][0]) * u)
            e = math.radians(cm["elev"][0] + (cm["elev"][1] - cm["elev"][0]) * smooth(u))
            n0, nc, ne = cm["near"]
            nr = n0 + (nc - n0) * smooth((k - a) / max(1, crack - a)) if k < crack else \
                nc + (ne - nc) * smooth((k - crack) / max(1, b - crack - F(0.3)))
            d = near(nr) * (0.75 if f.get("small") and k >= crack else 1.0)
            tgt = aim(Matrix.Rotation(ang, 4, "Z") @ Vector(f["focus"]), d, e, oy=cm["oy"])
            slide = lift = 0.0
            if seg.get("whip_in", True) and k < a + whip:
                amt = 1.3 * (1 - smooth((k - a) / whip)) ** 2
                slide, lift = {"right": (-amt, 0), "left": (amt, 0), "up": (0, -amt * 0.8), "down": (0, amt * 0.8)}[cm["whip"]]
            if k >= b - whip:
                amt = 1.3 * smooth((k - (b - whip)) / whip) ** 2
                slide, lift = {"right": (amt, 0), "left": (-amt, 0), "up": (0, amt * 0.8), "down": (0, -amt * 0.8)}[cm["whip"]]
            if crack <= k < crack + 7:  # the impact jolts the camera
                j = (1 - (k - crack) / 7) * 0.012
                slide += shake.uniform(-j, j)
                lift += shake.uniform(-j, j)
            cams[k] = look(tgt, d, e, slide, lift)
            pivots[k] = ang
            if k >= a + F(0.45):
                pins[k] = {"pin": f["pin"], "label": seg["name"]}
            states = [(ar, arrow_state(ar, k, cause, crack, hits)) for ar in f["arrows"]]
            if any(s for _, s in states):
                arrows_at[k] = [(ar, s) for ar, s in states if s]
    elif seg["kind"] == "outro":  # pull back and rise over the last bone
        last = cams.get(a - 1, look(Vector(), WIDE_D, ELEV))
        lastp = pivots.get(a - 1, 0.0)
        name = TL[TL.index(seg) - 1].get("name")
        show([p for p, _, _ in FRACTURES[name]["pieces"]] if name else [FEMUR], a, b)
        for k in range(a, b):
            t = smooth((k - a) / max(1, b - a))
            cams[k] = look(Vector((0, 0, 0)), WIDE_D * (1 + 3.5 * t), ELEV + math.radians(22) * t) if t > 0 else last
            pivots[k] = lastp

# the closing chart: every break, small, three to a row
grid = next((s for s in TL if s["kind"] == "grid"), None)
GRID_D = 9.5
if grid:
    a, b = F(grid["start"]), F(grid["end"])
    names = list(FRACTURES)
    per = 3 if len(names) <= 9 else 4
    gap_x, gap_z = 0.3 if per == 3 else 0.24, 0.55
    for i, n in enumerate(names):
        row, col = divmod(i, per)
        k_row = min(per, len(names) - row * per)
        pos = Vector(((col - (k_row - 1) / 2) * gap_x, 0, (1 - row) * gap_z + 0.08))
        objs = []
        for piece, off, rot in FRACTURES[n]["pieces"]:
            o = bpy.data.objects.new(piece.name + "_grid", piece.data)
            scene.collection.objects.link(o)
            o.matrix_basis = Matrix.Translation(pos) @ moved(piece, off, rot)
            objs.append(o)
        show(objs, a, b)
        for k in range(a, b):
            pins.setdefault(k, {"grid": []})["grid"].append({"label": n, "at": list(pos + Vector((0, 0, ZMIN - 0.035)))})
    for k in range(a, b):
        d = GRID_D * (1.04 - 0.04 * smooth((k - a) / FPS))
        cams[k] = look(Vector((0, 0, 0.08 - 0.0625 * frame_h(d))), d, ELEV)
        pivots[k] = 0.0

for o in ALL + CHIPS + [x for x in bpy.data.objects if x.name.endswith("_grid")]:
    o.hide_render = True
    o.keyframe_insert("hide_render", frame=0)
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
for o in [cam, pivot]:
    if o.animation_data:
        for fc in o.animation_data.action.fcurves:
            for kp in fc.keyframe_points:
                kp.interpolation = "LINEAR"

scene.render.use_motion_blur = spec.get("blur", True)
scene.render.motion_blur_shutter = 0.6
scene.frame_start, scene.frame_end = 0, TOTAL - 1

# where each label pin and force arrow lands on screen, per frame
W_, H_ = scene.render.resolution_x, scene.render.resolution_y
out = Path(spec["out"])
out.mkdir(parents=True, exist_ok=True)


def on_screen(p):
    v = world_to_camera_view(scene, cam, pivot.matrix_world @ Vector(p))
    return [round(v.x * W_, 1), round((1 - v.y) * H_, 1)]


anchors = {}
for k in sorted(set(pins) | set(arrows_at)):
    scene.frame_set(k)
    item = pins.get(k, {})
    if "grid" in item:
        anchors[k] = {"grid": [{"label": g["label"], "xy": [world_to_camera_view(scene, cam, Vector(g["at"])).x * W_,
                                (1 - world_to_camera_view(scene, cam, Vector(g["at"])).y) * H_]} for g in item["grid"]]}
        continue
    a = {}
    if item:
        a = {"label": item["label"], "xy": on_screen(item["pin"]), "small": item.get("small", False)}
    if k in arrows_at:
        a["arrows"] = [{"pts": [on_screen(p) for p in ar["pts"]], "word": ar["word"], "grow": round(g, 3),
                        "shift": round(sh, 3), "alpha": round(al, 3), "curve": bool(ar.get("curve")), "big": bool(ar.get("big"))}
                       for ar, (g, sh, al) in arrows_at[k]]
    anchors[k] = a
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
