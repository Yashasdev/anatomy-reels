"""Renders the CPR video's shots and puts it together (fmt-types-169 v2).

    PY=~/.venvs/explain/bin/python
    $PY -m anatomy.cpr_video cloth [SHOT ...]                          the T-shirts, one Blender run a shot
    $PY -m anatomy.cpr_video render WIDTH SAMPLES EVERY [SHOT ...]     out/cpr/v<WIDTH>/<shot>/NNN.png, every EVERYth frame
    $PY -m anatomy.cpr_video build WIDTH OUT.mp4 [EVERY]               labels, captions, voice, sounds

Blender only runs through the studio's lock, one short run at a time, so the queue can get in between.
Run a stopped command again and it carries on: finished T-shirts and frames are kept (delete a shot's after changing it).
On battery it renders down to LOW %, then waits for the charger without holding the lock (Yashas, Dec 23).
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .cpr_act import ACTS, FPS
from .cpr_pose import OUT, ROOT

BLENDER = "/Applications/Blender.app/Contents/MacOS/Blender"
RUN = 40                                   # frames in one Blender run
LOW, WAIT = 20, 75                         # battery %, and the exit code of a run that didn't start because of it


def low():
    """Unplugged and under LOW %."""
    r = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout
    p = re.search(r"(\d+)%", r)
    return "Battery Power" in r and bool(p) and int(p[1]) < LOW


def locked(cmd):
    """What runs once the lock is ours: Blender, keeping the Mac awake. The battery may have run down while we waited."""
    return WAIT if low() else subprocess.call(["caffeinate", "-i", *cmd])


def blender(script, spec):
    """One Blender run, holding the studio's lock."""
    cmd = [sys.executable, "-m", "anatomy.studio", "lock", "--", sys.executable, "-m", "anatomy.cpr_video", "locked", BLENDER, "-b", "--factory-startup", "-noaudio", "-t", "8", "--python", f"render/{script}", "--", str(spec)]
    while True:
        while low():
            time.sleep(60)
        r = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
        if r.returncode != WAIT:
            break
    log = Path(spec).with_suffix(".log")
    log.write_text(r.stdout + r.stderr)
    bad = [x for x in r.stdout.splitlines() + r.stderr.splitlines() if "Error" in x]
    print(Path(spec).stem, *[x for x in r.stdout.splitlines() if x.startswith(("CLOTH", "SHOT"))][-1:], *bad[:4], flush=True)
    return not bad


def me(*a):
    r = subprocess.run(["caffeinate", "-i", sys.executable, "-m", "anatomy.cpr_act", *map(str, a)], cwd=ROOT, capture_output=True, text=True)
    if r.returncode:
        print(r.stderr[-1500:], flush=True)
        raise SystemExit(f"cpr_act {a} failed")


def cloth(*names):
    work = OUT / "work"
    work.mkdir(exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        jobs = {n: ex.submit(me, "cloth", n, work) for n in names or ACTS if not (work / f"cloth_{n}.json").exists()}
        for n in names or ACTS:
            if n in jobs:
                jobs[n].result()
            for _ in range(4):
                if all(Path(j["out"]).exists() for j in json.loads((work / f"cloth_{n}.json").read_text())):
                    break
                blender("cpr_cloth.py", work / f"cloth_{n}.json")
            else:
                raise SystemExit(f"cloth {n} failed three times, see {work}/cloth_{n}.log")


GLASS = ("3a", "3", "4b")                       # the see-through shots: slow, and soft anyway, so 3/4 size when it's the full 1080


def render(width, samples, every, *names):
    folder = OUT / f"v{width}"
    folder.mkdir(exist_ok=True)
    ex = ThreadPoolExecutor(6)
    jobs = {n: [ex.submit(me, "export", n, folder, every, i, 3) for i in range(3)] for n in names or ACTS}
    for n, js in jobs.items():
        [j.result() for j in js]
        fails = 0
        while True:
            todo = [f for f in sorted((folder / n).glob("[0-9][0-9][0-9].npz")) if not f.with_suffix(".png").exists()]
            if not todo:
                break
            spec = folder / f"{n}_{todo[0].stem}.json"
            w = 810 if width == 1080 and n in GLASS else width
            spec.write_text(json.dumps(dict(people=str(OUT / "people.blend"), info=str(OUT / "people.json"), width=w, height=w * 16 // 9, samples=samples, noise=0.03,
                                            shots=[dict(npz=str(f), out=str(f.with_suffix(".png"))) for f in todo[:RUN]])))
            blender("cpr_scene.py", spec)
            if not todo[0].with_suffix(".png").exists():
                fails += 1
                if fails > 2:
                    raise SystemExit(f"{n} {todo[0].stem} failed three times, see {spec.with_suffix('.log')}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "locked":
        sys.exit(locked(a[1:]))
    elif a[0] == "cloth":
        cloth(*a[1:])
    elif a[0] == "render":
        render(int(a[1]), int(a[2]), int(a[3]), *a[4:])
    elif a[0] == "build":
        from .cpr_edit import build
        build(int(a[1]), a[2], int(a[3]) if len(a) > 3 else 1)
