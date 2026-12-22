"""Build it (anatomy/build.py, banks/build/): items fit the screen, the timeline follows the narration, the video
stays inside the Types length, and the studio queue renders them through anatomy.types."""

import json
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from anatomy import build, series, types

ROOT = Path(__file__).resolve().parent.parent
ITEMS = build.items()
STEPS = {"carpals", "metacarpals", "phalanges", "tendons", "pulleys", "thumb", "test", "nerves", "skin"}
CORE = STEPS - {"test", "skin"}  # the ring finger test and the skin are optional (cut from #1, Dec 21)
d = ImageDraw.Draw(Image.new("RGB", (10, 10)))


def test_ids_are_unique_across_the_studio_banks():
    ids = [q["id"] for q in types.items()] + [q["id"] for q in ITEMS]
    for p in (ROOT / "banks" / "healing").glob("*.json"):
        ids += [q["id"] for q in json.loads(p.read_text())]
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize("q", ITEMS, ids=[q["id"] for q in ITEMS])
def test_item(q):
    assert q["id"].startswith("fmt-types-") and q["series_name"] == "build"
    names = {s["name"] for s in q["steps"]}
    assert CORE <= names <= STEPS, "the scene draws these steps"
    if "test" in names:
        assert len(q["steps"][[s["name"] for s in q["steps"]].index("test")]["lines"]) >= 4 and len(q["test_card"]) == 6
    for line in q["script"]:
        assert len(types.wrap(d, types.shown(line), types.CAPTION(52), types.CAPTION_W)) <= 4, line
    for s in q["steps"]:
        assert d.textlength(s["label"], font=types.BOLD(32)) < 520
    assert len(q["hashtags"]) <= 5 and q["sources"] and q["why"] and q["send"].startswith("Send this to") and q["for"]
    assert q.get("backdrop"), "the navy studio"


@pytest.mark.parametrize("q", ITEMS, ids=[q["id"] for q in ITEMS])
def test_the_timeline_follows_the_narration(q):
    lines = [(Path("x"), 0.3 + len(types.shown(x).split()) / 3.6) for x in q["script"]]
    segs, cues, length = build.plan(q, lines)
    assert [s["kind"] for s in segs] == ["hook"] + ["step"] * len(q["steps"]) + ["outro"]
    assert all(a["end"] == pytest.approx(b["start"]) for a, b in zip(segs, segs[1:]))
    assert all(c2["at"] >= c1["at"] + lines[c1["line"]][1] for c1, c2 in zip(cues, cues[1:]))
    assert 40 <= length + 0.5 <= 80, "the studio check's Types length (40 s and up from Dec 21)"


def test_the_checklist_follows_the_test_lines():
    q = {"test_card": ["a", "b", "c", "d", "e", "f"]}
    sg = {"lines": [[10, 12], [13, 16], [17, 18], [19, 21]]}
    assert build.check_rows(q, sg, 9) == []
    assert [m for _, m in build.check_rows(q, sg, 14.5)] == [None, None, "ok", None]
    assert build.check_rows(q, sg, 18.5)[-1][1] == "no"
    assert build.check_rows(q, sg, 19.5) == []


def test_the_published_json_and_caption():
    q = ITEMS[0]
    info = build.info({**q, "music": "lofi-3"}, 68.0)
    assert info["format"] == "types" and info["series_name"] == "build"
    text = series.caption({**info, "kind": "formats", "series": "formats"})
    assert text.count("#") <= 5 and "27" in text and "ring finger" not in text


def test_types_release_still_renders_types_items(monkeypatch, tmp_path):
    """Dec 21, 2026: importing anatomy.build inside types.release shadowed types.build(), so every plain Types render
    through release() failed. A Types id must reach types.build, a Build it id build.release."""
    seen = []
    monkeypatch.setattr(types, "build", lambda q, out, scale=1.0, samples=32: seen.append(("types", q["id"])) or 50.0)
    monkeypatch.setattr(build, "release", lambda folder, ids, scale=1.0: seen.append(("build", tuple(ids))))
    types.release(tmp_path, ["fmt-types-157", ITEMS[0]["id"]])
    assert ("types", "fmt-types-157") in seen and ("build", (ITEMS[0]["id"],)) in seen
