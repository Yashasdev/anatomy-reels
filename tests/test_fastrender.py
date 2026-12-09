"""The fast-render switch (anatomy/fastrender.py, config.json "studio" "fast_render"): off by default, and with it off
a Types or Diagnose build runs Blender with exactly the command and spec it always did. With it on, the frame farm
hands over every frame, complete and in order, and a Blender failure still stops the build."""

import json
import os
import stat
import sys
import types as pytypes
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from anatomy import diagnose, fastrender, studio, types

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text())


class Stop(Exception):
    pass


def test_the_switch_is_off_by_default(monkeypatch):
    assert CONFIG["studio"].get("fast_render") is False
    monkeypatch.delenv("STUDIO_FAST_RENDER", raising=False)
    assert fastrender.enabled() is False
    monkeypatch.setenv("STUDIO_FAST_RENDER", "1")
    assert fastrender.enabled() is True
    monkeypatch.setenv("STUDIO_FAST_RENDER", "0")
    assert fastrender.enabled() is False


def test_the_queue_passes_its_own_switch_to_the_render(monkeypatch):
    monkeypatch.setitem(studio.CONFIG, "studio", {**studio.CONFIG.get("studio", {}), "fast_render": False})
    assert studio.render_env()["STUDIO_FAST_RENDER"] == "0"
    monkeypatch.setitem(studio.CONFIG, "studio", {**studio.CONFIG.get("studio", {}), "fast_render": True})
    assert studio.render_env()["STUDIO_FAST_RENDER"] == "1"
    assert studio.render_env()["BLENDER_THREADS"] == studio.blender_threads()


def fake_lines(n, folder):
    folder.mkdir(parents=True, exist_ok=True)
    out = []
    for i in range(n):
        p = folder / f"line{i:02d}.wav"
        sf.write(p, np.zeros(24000 + 1200 * i, np.float32), 24000)
        out.append((p, (24000 + 1200 * i) / 24000))
    return out


def capture(monkeypatch, module, tmp_path):
    """Run module.build until its Blender call, with the switch off; return (the command, the work folder)."""
    monkeypatch.delenv("STUDIO_FAST_RENDER", raising=False)
    monkeypatch.setenv("BLENDER_THREADS", "8")
    work = tmp_path / "work"
    monkeypatch.setattr(module.tempfile, "mkdtemp", lambda prefix="": (work.mkdir(), str(work))[1])
    monkeypatch.setattr(types, "speak", lambda texts, out, *a, **k: fake_lines(len(texts), out))
    seen = {}

    def run(cmd, *a, **k):
        seen["cmd"] = list(cmd)
        seen["subprocess"], seen["Image"] = module.subprocess, module.Image
        raise Stop

    monkeypatch.setattr(module.subprocess, "run", run)
    return seen, work


def test_types_with_the_switch_off_runs_blender_exactly_as_before(monkeypatch, tmp_path):
    q = next(x for x in types.items() if x["id"] == "fmt-types-81")
    q = {**q, "music": "lofi-1"}
    seen, work = capture(monkeypatch, types, tmp_path)
    with pytest.raises(Stop):
        types.build(q, tmp_path / "x.mp4", samples=32)
    lines = fake_lines(len(q["script"]), tmp_path / "again")
    segs, cues, length = types.plan(q, lines)
    script, spec = types.scene_for(q, segs, int(round(length * types.FPS)), work / "frames", 1080, 1920, 32, cues, lines)
    # the command main built before the switch existed (Dec 9, 2026)
    assert seen["cmd"] == [make_blender(), "-b", "--factory-startup", "-t", "8", "--python", str(script), "--",
                           json.dumps(spec)]
    assert seen["subprocess"] is __import__("subprocess") and seen["Image"] is __import__("PIL.Image").Image


def test_diagnose_with_the_switch_off_runs_blender_exactly_as_before(monkeypatch, tmp_path):
    q = diagnose.with_music(diagnose.item("fmt-diagnose-32"))
    seen, work = capture(monkeypatch, diagnose, tmp_path)
    with pytest.raises(Stop):
        diagnose.build(q, tmp_path / "x.mp4", samples=32)
    lines = fake_lines(len(q["script"]), tmp_path / "again")
    segs, cues, marks = diagnose.plan(q, lines)
    spec = diagnose.spec_for(q, segs, int(round(marks["end"] * diagnose.FPS)), work / "frames", 1080, 1920, 32)
    assert seen["cmd"] == ["nice", "-n", "10", make_blender(), "-b", "--factory-startup", "-t", "8", "--python",
                           str(ROOT / "render" / "types_scene.py"), "--", json.dumps(spec)]
    assert seen["subprocess"] is __import__("subprocess") and seen["Image"] is __import__("PIL.Image").Image


def make_blender():
    from anatomy.make import blender
    try:
        return blender()
    except SystemExit:  # no Blender on this machine (GitHub): build() would have failed the same way
        pytest.skip("Blender isn't installed")


# --- streaming, with a stand-in Blender ---------------------------------------------------------------------------
FAKE = r"""#!{py}
import json, os, sys, time
args = sys.argv
spec = json.loads(args[args.index("--") + 1])
out = spec["out"]
os.makedirs(out, exist_ok=True)
open(os.path.join(out, "thumb_a.png"), "wb").write(b"T")
open(os.path.join(out, "anchors.json"), "w").write(json.dumps({{"0": {{"xy": [1, 2]}}}}))
for k in range(spec["frames"]):
    if os.environ.get("FAKE_FAIL") and k == 15:
        sys.exit(3)
    with open(os.path.join(out, "%05d.png" % k), "wb") as f:  # written in two parts, like a slow save
        f.write(b"A" * 500)
        f.flush()
        time.sleep(0.01)
        f.write(b"B" * 500)
"""


def fake_blender(tmp_path):
    p = tmp_path / "bin" / "blender"
    p.parent.mkdir()
    p.write_text(FAKE.format(py=sys.executable))
    p.chmod(p.stat().st_mode | stat.S_IEXEC)
    return str(p)


class Opened:
    """What a stand-in Image.open sees: the bytes of the file at the moment it's opened."""

    @staticmethod
    def open(fp, *a, **k):
        return Path(fp).read_bytes()


def fake_module(tmp_path, frames=30):
    import subprocess
    spec = {"out": str(tmp_path / "work" / "frames"), "frames": frames, "fps": 30}
    cmd = [fake_blender(tmp_path), "-b", "--factory-startup", "-t", "8", "--python", "scene.py", "--", json.dumps(spec)]
    m = pytypes.SimpleNamespace(subprocess=subprocess, Image=Opened, coverage=lambda f, a, b: sorted(os.listdir(f)))
    return m, cmd, Path(spec["out"])


def test_frames_are_read_complete_while_blender_is_still_rendering(tmp_path):
    m, cmd, out = fake_module(tmp_path)
    with fastrender.session(m):
        r = m.subprocess.run(cmd, capture_output=True, text=True)
        assert r.returncode == 0 and (out / "anchors.json").exists() and (out / "thumb_a.png").exists()
        assert not (out / "00029.png").exists()  # returned before the last frame: the 2D pass starts now
        assert len(m.coverage(out, 0, 30)) == 32  # coverage waited for the frames it averages
        for k in range(30):
            m.Image.real = Opened
            assert m.Image.open(out / f"{k:05d}.png") == b"A" * 500 + b"B" * 500
    assert m.Image is Opened


def test_the_same_blender_command_runs(tmp_path):
    m, cmd, out = fake_module(tmp_path, frames=3)
    with fastrender.session(m) as s:
        m.subprocess.run(cmd, capture_output=True, text=True)
        assert s.render.cmd == cmd


def test_a_blender_failure_stops_the_build(tmp_path, monkeypatch):
    monkeypatch.setenv("FAKE_FAIL", "1")
    m, cmd, out = fake_module(tmp_path)
    with fastrender.session(m):
        assert m.subprocess.run(cmd).returncode == 0  # frame 0 made it; frame 15 never does
        m.Image.real = Opened
        with pytest.raises(SystemExit):
            for k in range(30):
                m.Image.open(out / f"{k:05d}.png")


def test_stills_and_previews_keep_the_normal_path():
    spec = {"out": "/tmp/x", "frames": 10, "only": [1, 2]}
    assert fastrender.full_render(["blender", "-b", "--python", "s.py", "--", json.dumps(spec)]) is None
    assert fastrender.full_render(["ffmpeg", "-i", "x"]) is None
    assert fastrender.full_render(["nice", "-n", "10", "/A/Blender", "-b", "--python", "s.py", "--",
                                   json.dumps({"out": "/tmp/x", "frames": 10})]) == {"out": "/tmp/x", "frames": 10}


def test_the_session_puts_everything_back():
    import subprocess

    from PIL import Image
    m = pytypes.SimpleNamespace(subprocess=subprocess, Image=Image, coverage=lambda f, a, b: 1)
    cov = m.coverage
    with fastrender.session(m):
        assert m.subprocess is not subprocess and m.Image is not Image and m.coverage is not cov
        assert m.Image.LANCZOS == Image.LANCZOS and m.subprocess.PIPE == subprocess.PIPE
    assert m.subprocess is subprocess and m.Image is Image and m.coverage is cov
