"""The 3D layer of a fracture loop trial (anatomy/loop.py, "scene": "fracture"). Runs inside Blender:

    blender -b --factory-startup --python render/loop_scene.py -- '<json spec>'

render/fracture_scene.py runs unchanged up to its anchors (its femur, its fracture builders, its hook montage of one
break per shot, its lights and render settings); then this replaces its camera with a cyclic one and renders the
second of the two loops in the spec's timeline, so the chips of the loop's last break are still flying in its first
frames, as they are on every replay. Each break's chips are seeded by its frame within the loop, so both loops' breaks
are identical. Frames are written as 00000.png on, counted from the loop's start. Constant motion (Dec 20): each
break's pieces jump half-way apart and then keep drifting open through the rest of their shot, and the camera pushes in
and pulls out ("push") while the bone sways ("turn"), so no frame is still.

spec: render/fracture_scene.py's (types, timeline: one "flash" over two loops, frames = 2 x period) plus
  "period": frames per loop, "only": [frame in the loop, ...] (optional),
  "cam": {"d": distance (m), "target": [x, y, z] (body), "elev": degrees above level, "turn": [centre, amplitude,
          cycles] degrees of sway (a sine, `cycles` times a loop), "push": how much closer the camera is at mid-loop
          (a cosine, so it moves fastest where the sway turns round), "push_cycles", "sway": degrees the picture rocks,
          "pan": metres the target slides along the bone (the upright femur barely changes when turned), "lens": mm, "roll": degrees the picture is turned
          (the bone lies on the diagonal), "marrow": {"a": [r, g, b, 1], "b": [r, g, b, 1], "emit": strength}
          (redder breaks)}
"""

import json
import math
import random
import sys
from pathlib import Path

spec = json.loads(sys.argv[sys.argv.index("--") + 1])
SRC = Path(spec["root"]) / "render" / "fracture_scene.py"
SEEDED, ANCHORS = "rng = random.Random(9)\n", "# where each label pin lands on screen, per frame\n"
text = SRC.read_text()
head, rest = text.split(SEEDED, 1)
body = rest.split(ANCHORS, 1)[0]
G = {"__name__": "fracture_scene", "__file__": str(SRC)}
exec(compile(head, str(SRC), "exec"), G)
N = spec["period"]
_burst = G["burst"]
G["burst"] = lambda f, at, rng, n=26: _burst(f, at, random.Random(at % N), n)  # the same chips in both loops
_key_piece, SHOT = G["key_piece"], 2 * N // len(spec["timeline"][0]["types"])  # frames per break
G["key_piece"] = lambda piece, off, rot, at, until=None: _key_piece(piece, off, rot, at, until or at + SHOT - 2)
exec(compile(SEEDED + body, str(SRC), "exec"), G)

bpy, Vector, Matrix = G["bpy"], G["Vector"], G["Matrix"]
scene, cam, pivot = G["scene"], G["cam"], G["pivot"]
c = spec.get("cam", {})
cam.data.lens = c.get("lens", 70)
elev = math.radians(c.get("elev", 8))
target = Vector(c.get("target", [0, 0, 0]))
d = c.get("d", 1.8)
back = Vector((0, -math.cos(elev), math.sin(elev)))
cam.animation_data_clear()
pivot.animation_data_clear()


def place_cam(ph):
    """The camera at a phase of the loop: pushed in by "push" ("push_cycles" times a loop, default as often as the
    sway), the picture rocking by "sway" degrees and the target sliding "pan" metres along the bone (once a loop each);
    back where it started at the loop point. The femur stands upright, so turning it about the vertical ("turn")
    hardly changes it on screen: the rock and the slide are what move it (Dec 20)."""
    t = c.get("turn") or [0, 0, 1]
    n = c.get("push_cycles", t[2] if len(t) > 2 else 1)
    dd = d * (1 - c.get("push", 0.0) * (1 - math.cos(2 * math.pi * n * ph)) / 2)
    tg = target + Vector((0, 0, c.get("pan", 0.0) * math.sin(2 * math.pi * ph)))
    roll = c.get("roll", 0) + c.get("sway", 0.0) * math.sin(2 * math.pi * ph)
    cam.matrix_world = Matrix.Translation(tg + back * dd) @ (-back).to_track_quat("-Z", "Y").to_matrix().to_4x4() \
        @ Matrix.Rotation(math.radians(roll), 4, "Z")


place_cam(0.0)
if c.get("marrow"):  # redder breaks: the pink spongy bone's two colours and a little glow
    mr = c["marrow"]
    G["mix"].inputs["A"].default_value, G["mix"].inputs["B"].default_value = mr["a"], mr["b"]
    bsdf = G["MARROW"].node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Emission Color"].default_value = mr["a"]
    bsdf.inputs["Emission Strength"].default_value = mr.get("emit", 0.0)
centre, amp, cycles = (c.get("turn") or [0, 0, 1]) + [1] * (3 - len(c.get("turn") or [0, 0, 1]))
for k in range(N, 2 * N + 1):
    ph = (k - N) / N
    pivot.rotation_euler = (0, 0, math.radians(centre + amp * math.sin(2 * math.pi * cycles * ph)))
    pivot.keyframe_insert("rotation_euler", frame=k)
for fc in pivot.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = "LINEAR"
scene.render.use_motion_blur = False

out = Path(spec["out"])
out.mkdir(parents=True, exist_ok=True)
for k in spec.get("only") or range(N):
    scene.frame_set(N + k)
    place_cam(k / N)
    scene.render.filepath = str(out / f"{k:05d}.png")
    bpy.ops.render.render(write_still=True)
