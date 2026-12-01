"""Healing Clock (anatomy/healing.py, banks/healing/): the items fit the screen, the clock only climbs, and a hit
releases the held sequels (series.next_video, studio.promotable, studio.hit_watch) while a miss leaves them held."""

import json
from datetime import datetime, timedelta
from pathlib import Path

import pytest
from PIL import Image, ImageDraw

from anatomy import healing, series, studio, types

ROOT = Path(__file__).resolve().parent.parent
ITEMS = healing.items()
d = ImageDraw.Draw(Image.new("RGB", (10, 10)))


def all_ids():
    ids = [q["id"] for q in types.items()] + [q["id"] for q in ITEMS]
    for p in (ROOT / "banks" / "diagnose").glob("*.json"):
        ids += [q["id"] for q in json.loads(p.read_text())]
    return ids


def test_ids_are_unique_across_the_studio_banks():
    ids = all_ids()
    assert len(ids) == len(set(ids))


@pytest.mark.parametrize("q", ITEMS, ids=[q["id"] for q in ITEMS])
def test_item(q):
    assert q["id"].startswith("fmt-types-") and q["series_name"] == "healing"
    assert 3 <= len(q["stages"]) <= 5
    for line in q["script"]:
        assert len(types.wrap(d, types.shown(line), types.CAPTION(52), types.CAPTION_W)) <= 3, line
        assert not set("*[]()") & set(types.shown(line))
    for s in q["stages"]:
        assert d.textlength(s["label"], font=types.LABEL(74)) < 480, "the yellow name fits beside its pin"
        assert s["clock"][0] < s["clock"][1]
    clocks = [s["clock"] for s in q["stages"]]
    assert all(a[1] == b[0] for a, b in zip(clocks, clocks[1:])), "each stage picks up where the last one stopped"
    assert d.textlength(q["note"], font=types.BOLD(24)) <= 840 and d.textlength(q["headline"], font=types.font("Montserrat.ttf", 44, 900)) <= 820
    assert len(q["hashtags"]) <= 5 and q["sources"] and q["send"].startswith("Send this to") and q["for"]
    if q.get("release_on_hit"):
        assert q["release_on_hit"] == q["series_name"] and not q.get("experiment"), "a sequel isn't an experiment"
    else:
        assert q.get("experiment"), "the first of a run is an experiment, judged on its own day"


@pytest.mark.parametrize("q", ITEMS, ids=[q["id"] for q in ITEMS])
def test_the_timeline_follows_the_narration_and_the_clock_only_climbs(q):
    # about how long Kokoro takes (measured: 3.2 words a second plus a breath); the real check is the studio's
    lines = [(Path("x"), 0.3 + len(types.shown(x).split()) / 3.2) for x in q["script"]]
    segs, cues, length = healing.plan(q, lines)
    assert [s["kind"] for s in segs] == ["break"] + ["stage"] * len(q["stages"]) + ["end", "outro"]
    assert all(a["end"] == pytest.approx(b["start"]) for a, b in zip(segs, segs[1:]))
    assert all(c2["at"] >= c1["at"] + lines[c1["line"]][1] for c1, c2 in zip(cues, cues[1:])), "lines never overlap"
    assert 45 <= length + 0.5 <= 80, "the studio check's Types length"
    days = [healing.clock_at(segs, k / 30)[0] for k in range(int(length * 30))]
    assert days[0] == 0 and days[-1] == 365 and all(b >= a for a, b in zip(days, days[1:]))
    shown = [healing.clock_text(*healing.clock_at(segs, k / 30)) for k in range(int(length * 30))]
    assert shown[0] == ("0", "DAYS") and shown[-1] == ("1", "YEAR+")


def test_the_clock_reads_like_a_person_would_say_it():
    assert [healing.clock_text(x) for x in (0, 1, 2, 20, 21, 83, 84, 300, 365)] == [
        ("0", "DAYS"), ("1", "DAY"), ("2", "DAYS"), ("20", "DAYS"), ("3", "WEEKS"), ("11", "WEEKS"), ("3", "MONTHS"),
        ("9", "MONTHS"), ("1", "YEAR+")]


def test_the_published_json_names_its_run():
    q = ITEMS[0]
    info = healing.info({**q, "music": "ambient-4"}, 50.0)
    assert info["format"] == "types" and info["series_name"] == "healing"
    assert series.series_name("formats", info, []) == "healing"
    assert series.caption({**info, "kind": "formats", "series": "formats"})  # the caption builds
    assert series.series_name("formats", {"id": "fmt-types-02", "format": "types"}, []) == "types", "others unchanged"


# --- a hit releases the sequels --------------------------------------------------------------------------------
FIRST = {"id": "fmt-types-35", "format": "types", "series_name": "healing", "title": "How a broken bone heals",
         "experiment": {"variable": "C"}}
SEQ = [{"id": f"fmt-types-3{k}", "format": "types", "series_name": "healing", "hold": True, "release_on_hit": "healing"}
       for k in (6, 7)]
OTHER = {"id": "fmt-types-31", "format": "types"}
INDEXES = {"formats": [OTHER, FIRST] + SEQ, "deepdive": []}
NOW = datetime.fromisoformat("2026-12-03T15:00:00+00:00")


def quiz(slot, id_):
    return {"slot": slot, "id": id_, "day": 1, "buffer": {"instagram": "p"}}


HIST = [{"slot": "2026-12-01T16:00:00-05:00", "id": "fmt-types-35", "kind": "formats", "format": "types", "buffer": {}},
        quiz("2026-12-03T16:00:00-05:00", "hand-09"), quiz("2026-12-03T20:00:00-05:00", "skull-12"),
        quiz("2026-12-04T12:30:00-05:00", "leg-09")]


def test_held_sequels_wait_until_their_series_is_hot():
    cold = studio.promotable(INDEXES, HIST, set(), {})
    assert [v["id"] for v in cold] == ["fmt-types-31"], "sequels stay held; the posted first one is used"
    hot = studio.promotable(INDEXES, HIST, set(), {}, frozenset({"healing"}))
    assert [v["id"] for v in hot] == ["fmt-types-36", "fmt-types-37", "fmt-types-31"], "the hot run goes first"
    pairs = studio.pick_slots(hot, HIST, NOW, {}, deepdive_coming=False)
    assert pairs[0] == ("2026-12-03T16:00:00-05:00", "fmt-types-36")


def test_the_plan_posts_a_held_sequel_only_while_hot(monkeypatch):
    monkeypatch.setattr(series, "_INDEX", {"formats": INDEXES["formats"], "deepdive": []})
    monkeypatch.setitem(series.CONFIG, "formats", {"slots": ["12:30", "16:00"], "from": "2026-11-08", "cycle": ["types"]})
    at = datetime(2026, 12, 3, 16)
    used = ["fmt-types-35"]
    assert series.next_video("formats", at, used)["id"] == "fmt-types-31"
    pick = series.next_video("formats", at, used, hot=("healing",))
    assert pick["id"] == "fmt-types-36" and pick["hot"] == "healing"
    assert series.next_video("formats", at, used + ["fmt-types-31"]) is None, "held sequels never post cold"


def test_hit_watch_texts_once_on_a_hit_and_once_on_a_miss(monkeypatch):
    texts = []
    monkeypatch.setattr(studio, "alert", lambda state, key, text, **kw: texts.append((key, text)))
    monkeypatch.setattr(studio, "ledger", lambda *a, **k: None)
    state = {}
    assert studio.hit_watch(state, INDEXES, HIST, frozenset({"healing"}), NOW) == ["hit:healing"]
    assert "is a hit" in texts[0][1] and "fmt-types-36" in texts[0][1]
    assert studio.hit_watch(state, INDEXES, HIST, frozenset({"healing"}), NOW) == [], "said once"
    state = {}
    early = datetime.fromisoformat("2026-12-03T23:00:00+00:00")  # the first post is 50 h old: still being judged
    assert studio.hit_watch(state, INDEXES, HIST, frozenset(), early) == []
    late = datetime.fromisoformat("2026-12-05T06:00:00+00:00")  # 81 h: past the check's window
    assert studio.hit_watch(state, INDEXES, HIST, frozenset(), late) == ["nohit:healing"]
    assert "stay on hold" in texts[-1][1]
    assert studio.hit_watch(state, INDEXES, HIST, frozenset(), late + timedelta(days=1)) == []
    assert studio.hit_watch({}, INDEXES, HIST[1:], frozenset(), late) == [], "not posted yet: nothing to say"


def test_a_sequel_is_published_on_hold(monkeypatch, tmp_path):
    meta = tmp_path / "fmt-types-36.json"
    meta.write_text(json.dumps({"id": "fmt-types-36", "release_on_hit": "healing"}))
    (tmp_path / "fmt-types-36.mp4").write_bytes(b"x")
    seen = {}

    def fake_run(cmd, **kw):
        folder = Path(cmd[-1])
        seen.update(json.loads((folder / "fmt-types-36.json").read_text()))
        return type("R", (), {"returncode": 0, "stdout": "", "stderr": ""})()

    monkeypatch.setattr(studio.subprocess, "run", fake_run)
    monkeypatch.setattr(studio, "checkout", lambda c: tmp_path)
    monkeypatch.setattr(studio, "drop_checkout", lambda p: None)
    job = {"id": "fmt-types-36", "kind": "types", "commit": "abc", "fact_check": "f.json", "whisper": "w.json"}
    assert studio.publish_job(job, tmp_path / "fmt-types-36.mp4", meta)
    assert seen["hold"] is True and seen["release_on_hit"] == "healing"
