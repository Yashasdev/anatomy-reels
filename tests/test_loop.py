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
    assert re.match(r"loop-why-", q["id"]) is None or q["hook"].startswith("Why"), "the series asks its question"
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
    cam = q.get("cam", {})
    wrap = (loop.turn_at(cam, 1.0) - loop.turn_at(cam, 0.0)) % 360
    assert min(wrap, 360 - wrap) == pytest.approx(0, abs=1e-9), "the turn ends where it starts (or a whole spin on)"
    if cam.get("turn"):
        assert float(cam["turn"][2] if len(cam["turn"]) > 2 else 1).is_integer()
    if q.get("wave"):
        for i in range(len(q["wave"]["groups"])):
            assert loop.wave_at(q["wave"], i, 0.0) == pytest.approx(loop.wave_at(q["wave"], i, 1.0))
    if q["scene"] == "fracture":  # one break per beat, every shot the same length
        assert len(q["fractures"]) == q["beats"] and n % len(q["fractures"]) == 0


@pytest.mark.parametrize("q", [q for q in SHOTS if q["scene"] == "parts"], ids=lambda q: q["id"])
def test_parts_spec_is_one_shot_with_cyclic_keys(q):
    script, spec = loop.parts_spec(q, Path("/tmp/x"), 540, 960, 8)
    assert script.name == "types_scene.py" and spec["blur"] is False, "motion blur would differ at the loop point"
    sh = spec["shows"]["loop"]
    n = loop.frames(q)
    first, last = sh["cam"][0], sh["cam"][-1]
    assert len(sh["cam"]) == n + 1 and math.isclose(last[0], loop.seconds(q))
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
