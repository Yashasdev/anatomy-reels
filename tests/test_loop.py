"""Loop trials (anatomy/loop.py): the hook fits the phone, the caption obeys the hashtag rules, the motion is cyclic,
the length is 6-7 s, and the loop's renderer still finds what it needs in render/fracture_scene.py."""

import json
import math
import re
from pathlib import Path

import numpy as np
import pytest

from anatomy import loop

ROOT = Path(__file__).resolve().parent.parent
ITEMS = loop.items()
IDS = [q["id"] for q in ITEMS]
SHOTS = [q for q in ITEMS if q.get("status") != "draft"]  # drafts are text only, no 3D yet


def test_there_are_loops_and_ids_match_files():
    assert ITEMS
    for p in sorted(loop.BANK.glob("*.json")):
        assert json.loads(p.read_text())["id"] == p.stem, p.name
    assert len(set(IDS)) == len(IDS)


def test_the_bank_is_what_its_script_writes():
    import runpy
    before = {p.name: p.read_text() for p in loop.BANK.glob("*.json")}
    runpy.run_path(str(ROOT / "scripts" / "loop_bank.py"), run_name="__main__")
    runpy.run_path(str(ROOT / "scripts" / "body_why_bank.py"), run_name="__main__")  # the loop-why-* trials (Dec 19)
    assert {p.name: p.read_text() for p in loop.BANK.glob("*.json")} == before, "rerun scripts/loop_bank.py"


@pytest.mark.parametrize("q", ITEMS, ids=IDS)
def test_length_is_6_to_7_seconds_of_whole_beats(q):
    assert loop.LENGTH[0] <= loop.seconds(q) <= loop.LENGTH[1]
    assert loop.frames(q) == round(q["beats"] * 60 / loop.bpm(q["music"]) * loop.FPS)
    assert q["music"].split("-")[0] in loop.music.SETTINGS  # our own generator, never a file


@pytest.mark.parametrize("q", ITEMS, ids=IDS)
def test_hook_fits_the_safe_area(q):
    assert q["hook"].rstrip().endswith("↓"), "the hook points at the caption"
    L = loop.hook_layout(q["hook"])
    assert len(L["rows"]) <= 4 and L["size"] >= 70, "big text"
    for x0, y0, x1, y1 in L["boxes"]:
        assert y0 >= 245 and y1 <= loop.HOOK_BOTTOM, (y0, y1)
        assert loop.HOOK_X[0] <= x0 and x1 <= loop.HOOK_X[1], (x0, x1)


@pytest.mark.parametrize("q", ITEMS, ids=IDS)
def test_caption_rules(q):
    c = loop.caption(q)
    assert len(re.findall(r"#\w+", c)) <= 5
    assert not re.search(r"#\d", c), "a number written #3 counts as a hashtag"
    assert len(re.findall(r"^Save this", c, re.M)) == 1 and "Save this for your exam \U0001F4CC" in c.splitlines()
    assert len(re.findall(r"^Send this", c, re.M)) == 1, "one CTA"
    assert loop.MEDICAL in c and q["credit"].rstrip(".") in c
    assert re.match(r"loop-why-", q["id"]) is None or "why" in q["hook"].lower(), "the series answers a why"
    assert "↓" not in c


@pytest.mark.parametrize("q", ITEMS, ids=IDS)
def test_caption_order_and_cta(q):
    """Hook line; mnemonics; numbered list; save; one send line naming a person; the CTA as the last line before the
    hashtags; at most 5 hashtags; then the medical line and the credit (Yashas, Dec 20)."""
    lines = loop.caption(q).splitlines()
    pos = {k: next(i for i, x in enumerate(lines) if k(x)) for k in (
        lambda x: x == loop.hook_text(q), lambda x: x.startswith("1. "), lambda x: x == loop.SAVE,
        lambda x: x.startswith("Send this to "), lambda x: x == loop.CTA, lambda x: x.startswith("#"),
        lambda x: x == loop.MEDICAL)}
    order = list(pos.values())
    assert order == sorted(order) and order[0] == 0, order
    tag = order[5]
    assert lines[tag - 2] == loop.CTA and lines[tag - 1] == "", "the CTA is the last line before the hashtags"
    assert lines[order[3] + 1] == loop.CTA and order[2] + 1 == order[3], "save, send, CTA on consecutive lines"
    assert lines[-2] == loop.MEDICAL and lines[-1].startswith("3D") and lines[-1].endswith(".")
    for m in q["caption"].get("mnemonics", []):
        assert 0 < lines.index(m) < order[1], "mnemonics sit between the hook and the list"
    assert len(re.findall(r"#\w+", "\n".join(lines[tag:]))) <= 5 and not re.search(r"#\w+", "\n".join(lines[:tag]))
    assert lines[tag].count("#") <= 5 and "@the.anatomy.ace" in loop.CTA


@pytest.mark.parametrize("q", SHOTS, ids=lambda q: q["id"])
def test_list_lines_are_short(q):
    for line in loop.caption(q).splitlines():
        if re.match(r"\d+\. ", line):
            assert len(line) <= 80, (len(line), line)


@pytest.mark.parametrize("q", ITEMS, ids=IDS)
def test_every_list_item_is_filled_in(q):
    for lst in q["caption"]["lists"]:
        assert lst["items"]
        for x in lst["items"]:
            assert x.strip() and (":" not in x or x.split(":", 1)[1].strip()), x
    numbered = [line for line in loop.caption(q).splitlines() if re.match(r"\d+\. ", line)]
    assert len(numbered) == sum(len(lst["items"]) for lst in q["caption"]["lists"])
    assert all(line.split(". ", 1)[1].strip() for line in numbered)


@pytest.mark.parametrize("q", SHOTS, ids=lambda q: q["id"])
def test_motion_is_cyclic(q):
    """Every motion's last pose is its first pose one period later, so the last frame flows into the first."""
    n, length = loop.frames(q), loop.seconds(q)
    for mv in q.get("moves", []):
        assert loop.cyclic(mv["keys"]), mv["keys"]
        tiled = loop.tile(mv["keys"], mv.get("cycles", 1), length)
        assert tiled[0][1:] == tiled[-1][1:] and math.isclose(tiled[-1][0] - tiled[0][0], length)
    cam = loop.camera(q)
    wrap = (loop.turn_at(cam, 1.0) - loop.turn_at(cam, 0.0)) % 360
    assert loop.push_at(cam, 1.0) == pytest.approx(loop.push_at(cam, 0.0))
    assert min(wrap, 360 - wrap) == pytest.approx(0, abs=1e-9), "the turn ends where it starts (or a whole spin on)"
    if cam.get("turn"):
        assert float(cam["turn"][2] if len(cam["turn"]) > 2 else 1).is_integer()
    if q.get("wave"):
        for i in range(len(q["wave"]["groups"])):
            assert loop.wave_at(q["wave"], i, 0.0) == pytest.approx(loop.wave_at(q["wave"], i, 1.0))
    if q["scene"] == "fracture":  # one break per beat, every shot the same length
        assert len(q["fractures"]) == q["beats"] and n % len(q["fractures"]) == 0


@pytest.mark.parametrize("q", SHOTS, ids=lambda q: q["id"])
def test_the_camera_moves_on_every_frame(q):
    """Constant motion (Yashas, Dec 20), part (a): the camera orbits at least 20 degrees and back (or spins) and pushes
    in, out of phase, so it never stops: every frame step changes its angle or its distance."""
    cam = loop.camera(q)
    assert 2 * abs(cam["turn"][1]) >= 20 or abs(cam.get("spin", 0)) >= 20, cam["turn"]
    assert cam["push"] >= 0.05, "a push-in and pull-out"
    n = loop.frames(q)
    for k in range(n):
        dturn = abs(loop.turn_at(cam, (k + 1) / n) - loop.turn_at(cam, k / n))
        dpush = abs(loop.push_at(cam, (k + 1) / n) - loop.push_at(cam, k / n))
        assert dturn > 0.02 or dpush > 2e-4, (k, dturn, dpush)


@pytest.mark.parametrize("q", SHOTS, ids=lambda q: q["id"])
def test_the_subject_moves_with_no_still_stretch(q):
    """Constant motion, part (b): something keyed on the subject itself (a move, a travelling glow, flowing
    particles, a squeezing wall) changes in every stretch of 0.5 s, the loop point included."""
    still = loop.longest_still(loop.action(q))
    assert still / loop.FPS <= loop.MAX_STILL, f"{still} frames with only the camera moving"


def test_still_stretches_are_counted_round_the_loop():
    assert loop.longest_still([True, False, False, True, False]) == 2
    assert loop.longest_still([False, True, True, False, False]) == 3  # the wrap joins the ends
    assert loop.longest_still([False] * 4) == 4 and loop.longest_still([True] * 4) == 0
    assert loop._changes([[0, 0.0], [1, 1.0]], 0.5, 0.6) and not loop._changes([[0, 1.0], [1, 1.0]], 0.5, 0.6)
    assert not loop._changes([[0, 0.0], [1, 1.0]], 1.2, 1.3), "held after the last key"


def test_the_motion_helper_measures_moving_pixels(tmp_path):
    """python -m anatomy.loop motion: the share of pixels changing by more than 6 levels per frame (135 x 240 gray),
    the loop point included; a still frame is one under 0.5%."""
    import subprocess
    n, out = 12, tmp_path / "x.mkv"
    frames = np.full((n, 240, 136), 60, np.uint8)
    for k in range(n):
        frames[k, 100:140, 10 + 8 * k: 40 + 8 * k] = 220  # a bar sliding right, then still for the last frames
    frames[9:] = frames[8]
    subprocess.run([loop.ffmpeg(), "-v", "error", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "136x240", "-r", "30",
                    "-i", "-", "-c:v", "ffv1", str(out)], input=frames.tobytes(), check=True)
    m = loop.motion(out, top=0)
    assert m["frames"] == n and m["still_frames"] == 3 and not m["pass"]  # 8->9, 9->10, 10->11 still; the wrap moves
    assert m["longest_still_s"] == round(3 / loop.FPS, 2) and m["min"] == 0 and m["loop_point"] > 1


@pytest.mark.parametrize("q", ITEMS, ids=IDS)
def test_caption_pointer_under_the_hook(q):
    """A smaller line under the hook pointing at the caption, inside the safe area, on every loop (Dec 20)."""
    L, P = loop.hook_layout(q["hook"]), loop.pointer_layout(q)
    x0, y0, x1, y1 = P["box"]
    assert P["size"] < L["size"] * 0.7
    assert y0 >= L["boxes"][-1][3] and y1 <= loop.HOOK_BOTTOM - 200, (y0, y1)
    assert loop.HOOK_X[0] <= x0 and x1 <= loop.HOOK_X[1], (x0, x1)
    words = loop.pointer_text(q)
    assert words == q.get("pointer", loop.POINTER_Q if loop.hook_text(q).endswith("?") else loop.POINTER_LIST)
    assert words.endswith("caption") and len(words) <= 28


def test_the_pointer_is_drawn():
    q = next(q for q in SHOTS if q["scene"] == "parts")
    img = loop.overlay(q, 540, 960)
    x0, y0, x1, y1 = (int(v / 2) for v in loop.pointer_layout(q)["box"])
    box = np.asarray(img.crop((x0, y0, x1, y1)))
    assert (box[..., 3] > 100).mean() > 0.6, "the pill"
    right = box[:, -int((y1 - y0) * 1.4):]  # the emoji (or the drawn arrow without the emoji font)
    assert (right[..., :3].max(axis=2) > 200).mean() > 0.1


@pytest.mark.parametrize("q", [q for q in SHOTS if q["scene"] == "parts"], ids=lambda q: q["id"])
def test_parts_spec_is_one_shot_with_cyclic_keys(q):
    script, spec = loop.parts_spec(q, Path("/tmp/x"), 540, 960, 8)
    assert script.name == "types_scene.py" and spec["blur"] is False, "motion blur would differ at the loop point"
    sh = spec["shows"]["loop"]
    n = loop.frames(q)
    first, last = sh["cam"][0], sh["cam"][-1]
    assert len(sh["cam"]) == n + 1 and math.isclose(last[0], loop.seconds(q))
    assert len({round(c[1], 4) for c in sh["cam"]}) > n // 4, "the camera pushes in and pulls out"
    d = (first[2] - last[2]) % 360
    assert first[1] == last[1] and first[3] == last[3] and min(d, 360 - d) < 1e-6
    for fl in sh.get("flares", []):
        assert fl["keys"][0][1] == fl["keys"][-1][1]


def test_fracture_scene_still_has_the_lines_the_loop_splits_at():
    """render/loop_scene.py runs render/fracture_scene.py up to its anchors and reseeds each break's chips."""
    text = (ROOT / "render" / "fracture_scene.py").read_text()
    assert text.count("rng = random.Random(9)\n") == 1
    assert text.count("# where each label pin lands on screen, per frame\n") == 1
    assert "def burst(f, at, rng, n=26):" in text


@pytest.mark.parametrize("q", ITEMS[:1], ids=IDS[:1])
def test_music_bed_loops(q):
    """Whole bars, the loop point crossfaded: the jump from the last sample to the first is an ordinary step."""
    a = loop.bed(q)
    assert len(a) == round(loop.seconds(q) * loop.SR) and a.shape[1] == 2
    steps = np.abs(np.diff(a[:, 0]))
    assert abs(a[-1, 0] - a[0, 0]) <= np.percentile(steps, 99.9)


def test_drafts_are_text_only():
    for q in ITEMS:
        assert (q.get("status") == "draft") == (q["scene"] == "draft"), q["id"]
    draft = {**next(q for q in SHOTS if q["scene"] == "parts"), "status": "draft", "scene": "draft"}  # the renderer refuses one
    with pytest.raises(SystemExit):
        loop.render_3d(draft, Path("/tmp/x"), 0.5, 8)


@pytest.mark.parametrize("q", [q for q in SHOTS if q["scene"] == "parts"], ids=lambda q: q["id"])
def test_focus_track_and_push_loop(q):
    """cam "track" ends where it starts; the push runs as often as the orbit unless pinned ("push_cycles")."""
    cam = loop.camera(q)
    assert loop.focus_at(cam, 0.0) == loop.focus_at(cam, 1.0)
    if cam.get("track"):
        tr = cam["track"]
        assert tr[0][0] == 0 and tr[-1][0] == 1 and tr[0][1:] == tr[-1][1:]
    turn_cycles = cam["turn"][2] if len(cam["turn"]) > 2 else 1
    assert loop.push_cycles(cam) == cam.get("push_cycles", turn_cycles)
    if q.get("wave"):
        assert 0 <= q["wave"].get("offset", 0) < 1


FULL_WHY = {"fmt-types-150", "fmt-types-151", "fmt-types-152"}  # scripts/why_full_bank.py


def test_loop_motion_block_only_for_shows_that_use_it():
    """render/types_scene.py's "loop motion" block stays out of every other video's 3D cache key."""
    from anatomy import types
    why = [q["show"] for q in SHOTS if q["id"].startswith("loop-why-")]
    assert all(types.uses_loop_motion([sh]) for sh in why)
    for q in types.items() if hasattr(types, "items") else []:
        for t in q.get("types", []):
            if q["id"] in FULL_WHY:  # Dec 21: the full versions of the why-loops reuse the loops' 3D on purpose
                continue
            assert not types.uses_loop_motion([t.get("show", {})]), q["id"]
