"""Renders the CPR video's shots and puts it together (fmt-types-169 v2).

    PY=~/.venvs/explain/bin/python
    $PY -m anatomy.cpr_video cloth [SHOT ...]                          the T-shirts, one Blender run a shot
    $PY -m anatomy.cpr_video render WIDTH SAMPLES EVERY [SHOT ...]     out/cpr/v<WIDTH>/<shot>/NNN.png, every EVERYth frame
    $PY -m anatomy.cpr_video build WIDTH OUT.mp4                       labels, captions, voice, sounds

Blender only runs through the studio's lock, one short run at a time, so the queue can get in between.
"""

from __future__ import annotations

import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .cpr_act import ACTS, FPS
from .cpr_pose import OUT, ROOT

BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
RUN = 40                                   # frames in one Blender run


def blender(script, spec):
    """One Blender run, holding the studio's lock."""
    cmd = [sys.executable, "-m", "anatomy.studio", "lock", "--", BLENDER, "-b", "--factory-startup", "-noaudio", "-t", "4", "--python", f"render/{script}", "--", str(spec)]
    r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
    log = Path(spec).with_suffix(".log")
    log.write_text(r.stdout + r.stderr)
    bad = [x for x in r.stdout.splitlines() + r.stderr.splitlines() if "Error" in x]
    print(Path(spec).stem, *[x for x in r.stdout.splitlines() if x.startswith(("CLOTH", "SHOT"))][-1:], *bad[:4], flush=True)
    return not bad


def me(*a):
    r = subprocess.run([sys.executable, "-m", "anatomy.cpr_act", *map(str, a)], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-1500:], flush=True)
        raise SystemExit(f"cpr_act {a} failed")


def cloth(*names):
    work = OUT / "work"
    work.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        jobs = {n: ex.submit(me, "cloth", n, work) for n in names or ACTS}
        for n, j in jobs.items():
            j.result()
            blender("cpr_cloth.py", work / f"cloth_{n}.json")



def render(width, samples, every, *names):
    folder = OUT / f"v{width}"
    folder.mkdir(exist_ok=True)
    ex = ThreadPoolExecutor(6)
    jobs = {n: [ex.submit(me, "export", n, folder, every, i, 3) for i in range(3)] for n in names or ACTS}
    for n, js in jobs.items():
        [j.result() for j in js]
        todo = [f for f in sorted((folder / n).glob("*.npz")) if not f.with_suffix(".png").exists()]
        for i in range(0, len(todo), RUN):
            spec = folder / f"{n}_{i:03d}.json"
            spec.write_text(json.dumps(dict(people=str(OUT / "people.blend"), info=str(OUT / "people.json"), width=width, height=width * 16 // 9, samples=samples,
                                            shots=[dict(npz=str(f), out=str(f.with_suffix(".png"))) for f in todo[i:i + RUN]])))
            blender("cpr_scene.py", spec)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "cloth":
        cloth(*a[1:])
    elif a[0] == "render":
        render(int(a[1]), int(a[2]), int(a[3]), *a[4:])
    elif a[0] == "build":
        from .cpr_edit import build
        build(int(a[1]), a[2])
