"""Fast studio renders, behind a switch that is off by default (config.json "studio": {"fast_render": false};
docs/STUDIO.md "Fast renders").

With the switch off nothing here runs: anatomy/types.py and anatomy/diagnose.py build exactly as before. With it on,
their build() runs the same code with one change of order: Blender starts in the background with exactly the same
command, and the 2D pass (labels, captions, the encoder) begins as soon as the first frames exist, following Blender
frame by frame instead of waiting for the last one. Blender is the slow part (about 90% of a job, the GPU busy the whole
time), so the 2D pass and the encode, which used to run after it, now finish a few seconds after it.

A frame is handed over only once it's complete: when Blender has written the next frame (it renders in order) or has
exited. anchors.json and the chart's thumbnails are written before the first frame, so they're ready when it is.
Measured on the M5 (Dec 9, 2026; docs/reports/fast-render-2026-12-09.md): more Blender processes or uncompressed PNGs
were slower, and fewer samples changed the picture, so none of those are used.

STUDIO_FAST_RENDER=1/0 in the environment overrides the config (the studio queue sets it from the runner's own
config.json, so the switch in main applies to every job at once).
"""

from __future__ import annotations

import contextlib
import json
import os
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text())


def enabled() -> bool:
    env = os.environ.get("STUDIO_FAST_RENDER")
    if env in ("0", "1"):
        return env == "1"
    return bool(CONFIG.get("studio", {}).get("fast_render", False))


def full_render(cmd) -> dict | None:
    """The spec of a whole-video Blender render command, or None (stills, previews with "only", anything else)."""
    if not isinstance(cmd, (list, tuple)) or "--python" not in cmd or "--" not in cmd:
        return None
    if not any(os.path.basename(str(c)).lower() == "blender" for c in cmd):
        return None
    try:
        spec = json.loads(cmd[list(cmd).index("--") + 1])
    except (ValueError, IndexError, TypeError):
        return None
    if spec.get("only") or not spec.get("frames") or not spec.get("out"):
        return None
    return spec


class Render:
    """One Blender render running in the background; frames are read as soon as they're complete."""

    def __init__(self, cmd, spec: dict):
        self.cmd, self.out, self.frames = list(cmd), Path(spec["out"]), int(spec["frames"])
        self.out.mkdir(parents=True, exist_ok=True)
        self.logf = (self.out.parent / "blender.log").open("w")
        self.p = subprocess.Popen(self.cmd, stdout=self.logf, stderr=subprocess.STDOUT, text=True)

    def complete(self, k: int) -> bool:
        """Frame k is on disk in full: Blender has written the next one (it renders in order), or has finished."""
        if not (self.out / f"{k:05d}.png").exists():
            return False
        return self.p.poll() is not None or (self.out / f"{k + 1:05d}.png").exists()

    def failed(self) -> bool:
        return self.p.poll() not in (None, 0)

    def tail(self) -> str:
        self.logf.flush()
        return Path(self.logf.name).read_text(errors="replace")[-3000:]

    def started(self) -> subprocess.CompletedProcess:
        """What subprocess.run would have returned, as soon as the first frame (so anchors.json) is done."""
        while not (self.complete(0) or self.p.poll() is not None):
            time.sleep(0.05)
        ok = not self.failed() and (self.out / "anchors.json").exists()
        return subprocess.CompletedProcess(self.cmd, 0 if ok else (self.p.returncode or 1), "" if ok else self.tail(), "")

    def wait_frame(self, k: int) -> None:
        """Wait until frame k is complete. A Blender that failed stops the build, as it always did ("Blender failed");
        one that finished without making the frame leaves it missing, as before."""
        while not self.complete(k) and self.p.poll() is None:
            time.sleep(0.05)
        if self.failed():
            print(self.tail(), flush=True)
            raise SystemExit("Blender failed")

    def close(self) -> None:
        if self.p.poll() is None:
            self.p.terminate()
            try:
                self.p.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self.p.kill()
        self.logf.close()


class _Subprocess:
    """Stands in for the subprocess module inside a build: the whole-video Blender run starts in the background."""

    def __init__(self, owner: "_Session"):
        self.owner = owner

    def run(self, cmd, *a, **k):
        spec = full_render(cmd)
        if spec is None or self.owner.render is not None:
            return subprocess.run(cmd, *a, **k)
        self.owner.render = Render(cmd, spec)
        return self.owner.render.started()

    def __getattr__(self, name):
        return getattr(subprocess, name)


class _Image:
    """Stands in for PIL.Image inside a build: opening a frame Blender hasn't finished waits for it."""

    def __init__(self, owner: "_Session"):
        from PIL import Image
        self.owner, self.real = owner, Image

    def open(self, fp, *a, **k):
        r = self.owner.render
        if r is not None and isinstance(fp, (str, Path)):
            p = Path(fp)
            if p.parent == r.out and p.stem.isdigit():
                r.wait_frame(int(p.stem))
        return self.real.open(fp, *a, **k)

    def __getattr__(self, name):
        return getattr(self.real, name)


class _Session:
    def __init__(self):
        self.render: Render | None = None


@contextlib.contextmanager
def session(module):
    """Inside: the module's build() renders through a background Blender (its `subprocess` and `Image` names swapped,
    and Types' `coverage`, which averages frames still to come, made to wait for them). Everything is put back
    afterwards, and a Blender still running (the build failed) is stopped."""
    s = _Session()
    saved = [(name, getattr(module, name)) for name in ("subprocess", "Image")]
    module.subprocess, module.Image = _Subprocess(s), _Image(s)
    if hasattr(module, "coverage"):
        real = module.coverage

        def coverage(frames, a, b):
            if s.render is not None and Path(frames) == s.render.out:
                for k in range(a, min(b, s.render.frames), 3):
                    s.render.wait_frame(k)
            return real(frames, a, b)
        saved.append(("coverage", real))
        module.coverage = coverage
    try:
        yield s
    finally:
        for name, old in saved:
            setattr(module, name, old)
        if s.render is not None:
            s.render.close()
