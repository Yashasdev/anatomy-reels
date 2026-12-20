"""The 3D layer of a fracture loop trial (anatomy/loop.py, "scene": "fracture"). Runs inside Blender:

    blender -b --factory-startup --python render/loop_scene.py -- '<json spec>'

render/fracture_scene.py runs unchanged up to its anchors (its femur, its fracture builders, its hook montage of one
break per shot, its lights and render settings); then this replaces its camera with a cyclic one and renders the
second of the two loops in the spec's timeline, so the chips of the loop's last break are still flying in its first
frames, as they are on every replay. Each break's chips are seeded by its frame within the loop, so both loops' breaks
are identical. Frames are written as 00000.png on, counted from the loop's start.

spec: render/fracture_scene.py's (types, timeline: one "flash" over two loops, frames = 2 x period) plus
  "period": frames per loop, "only": [frame in the loop, ...] (optional),
  "cam": {"d": distance (m), "target": [x, y, z] (body), "elev": degrees above level, "turn": [centre, amplitude,
          cycles] degrees of sway (a sine, `cycles` times a loop), "lens": mm, "roll": degrees the picture is turned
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
cam.matrix_world = Matrix.Translation(target + back * d) @ (-back).to_track_quat("-Z", "Y").to_matrix().to_4x4() \
    @ Matrix.Rotation(math.radians(c.get("roll", 0)), 4, "Z")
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
    scene.render.filepath = str(out / f"{k:05d}.png")
    bpy.ops.render.render(write_still=True)
