"""Sequels after a hit: a queued post becomes a series video in place (same Buffer posts, time and day number)."""

import json
from datetime import datetime
from zoneinfo import ZoneInfo

from anatomy import buffer, publish, series, storage


def test_promote_swaps_a_queued_post_for_a_series_video(monkeypatch, tmp_path):
    monkeypatch.setattr(publish, "HISTORY", tmp_path / "history.json")
    monkeypatch.setattr(publish, "ROOT", tmp_path)
    slot = "2026-11-14T12:30:00-05:00"
    old = {"slot": slot, "day": 71, "id": "fmt-missing-03", "title": "Which bone is missing?", "kind": "formats",
           "format": "missing", "video_url": "https://x/old.mp4", "video_seconds": 20, "buffer": {"instagram": "p1", "youtube": "p2"}}
    (tmp_path / "history.json").write_text(json.dumps([old]))
    video = {"id": "fmt-types-02", "format": "types", "title": "5 knee injuries athletes get", "hook": "Most ACL tears happen with nobody touching you.",
             "question": "5 knee injuries athletes get. Which one have you had?", "choices": [], "answer": "",
             "why": "ACL tear.", "seconds": 54.07, "music": "pop-2", "hashtags": ["#acl"], "send": "Send this."}
    monkeypatch.setattr(series, "index", lambda name: [video] if name == "formats" else [])
    monkeypatch.setattr(publish, "render", lambda q, out: 54.07)
    monkeypatch.setattr(storage, "upload_to_r2", lambda path, name, r2: f"https://r2/{name}")
    edits = []
    monkeypatch.setattr(buffer, "replace_video", lambda pid, service, url, ms, title="", text=None, **k: edits.append((pid, url, text)) or pid)
    now = datetime(2026, 11, 14, 1, 0, tzinfo=ZoneInfo("UTC"))
    assert publish.promote("2026-11-14 12:30=fmt-types-02", now) == 0
    assert [e[0] for e in edits] == ["p1", "p2"] and all(e[2] for e in edits)
    h = json.loads((tmp_path / "history.json").read_text())[0]
    assert (h["id"], h["day"], h["slot"], h["buffer"], h["replaced"], h["kind"], h["format"]) == \
        ("fmt-types-02", 71, slot, old["buffer"], "fmt-missing-03", "formats", "types")
    # the same video again, or a slot that isn't queued, changes nothing
    assert publish.promote("2026-11-14 12:30=fmt-types-02", now) == 1
    assert publish.promote("2026-11-14 18:00=fmt-types-02", now) == 1


def test_captions_drop_pronunciation_marks():
    q = {"format": "types", "hook": "Hook.", "question": "Q?", "why": "a ligament [tears](tˈɛɹz) here", "hashtags": ["#a"]}
    assert "[tears]" not in series.caption(q) and "ligament tears here" in series.caption(q)


def test_a_cloned_voice_is_credited_in_the_caption():
    q = {"format": "diagnose", "hook": "Numb at night.", "question": "Which nerve?", "choices": ["Median", "Radial", "Ulnar", "Axillary"],
         "answer": "A", "why": "Carpal tunnel.", "hashtags": ["#a"], "credit_voice": "AI voice: a clone of my voice (OmniVoice)."}
    assert series.caption(q).endswith("Educational, not medical advice.\nAI voice: a clone of my voice (OmniVoice).")


def test_a_held_video_is_never_picked(monkeypatch):
    from datetime import datetime
    held = {"id": "fmt-types-08", "format": "types", "hold": True}
    monkeypatch.setattr(series, "index", lambda name: [held])
    assert series.next_video("formats", datetime(2026, 11, 16, 12, 30), [], (), ("types",)) is None


def test_the_8pm_quiz_uses_the_hit_track_from_nov_17(monkeypatch):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    start = datetime(2026, 11, 17, 12, 0, tzinfo=ZoneInfo("UTC"))
    past = [h for h in publish.history() if datetime.fromisoformat(h["slot"]) < start]  # history as it was then:
    monkeypatch.setattr(publish, "history", lambda: past)  # once Nov 17 is posted, its slots are no longer planned
    plan = dict((at.isoformat(), q) for at, q in publish.plan(datetime(2026, 11, 17, 12, 0, tzinfo=ZoneInfo("UTC"))))
    eight = [q for at, q in plan.items() if at.startswith("2026-11-17T20:00")]
    assert eight and eight[0].get("music") == "ambient-2" and eight[0].get("kind") not in ("deepdive",)


def test_a_strong_video_promoted_to_16_00_also_goes_to_instagram_and_filler_never_does(monkeypatch, tmp_path):
    """Dec 27, 2026: Instagram has 3 slots a day plus 16:00 for the videos named in "instagram_extra"."""
    monkeypatch.setattr(publish, "HISTORY", tmp_path / "history.json")
    monkeypatch.setattr(publish, "ROOT", tmp_path)
    monkeypatch.setitem(publish.CONFIG, "platforms", ["instagram", "tiktok"])
    monkeypatch.setitem(publish.CONFIG, "platform_slots", {})
    monkeypatch.setitem(publish.CONFIG, "test_3_a_day_sports", {
        "enabled": True, "from": "2030-01-01", "until": "2030-02-28", "instagram_slots": ["09:30", "12:30", "20:00"],
        "instagram_extra": {"16:00": ["strong"]}})
    ny = ZoneInfo("America/New_York")
    assert publish.platforms_for(datetime(2030, 1, 2, 16, 0, tzinfo=ny), "strong") == ["instagram", "tiktok"]
    assert publish.platforms_for(datetime(2030, 1, 2, 16, 0, tzinfo=ny), "filler") == ["tiktok"]
    assert publish.platforms_for(datetime(2030, 1, 2, 18, 0, tzinfo=ny), "strong") == ["tiktok"]
    slot = "2030-01-02T16:00:00-05:00"
    base = {"day": 9, "title": "t", "kind": "formats", "format": "types", "video_url": "https://x/o.mp4", "video_seconds": 20}
    other = {**base, "slot": "2030-01-02T18:00:00-05:00", "id": "other", "buffer": {"tiktok": "t2"}}
    (tmp_path / "history.json").write_text(json.dumps([{**base, "slot": slot, "id": "old", "buffer": {"tiktok": "t1"}}, other]))
    vids = [{"id": i, "format": "types", "title": "T", "hook": "H.", "question": "Q?", "choices": [], "answer": "", "why": "W.",
             "seconds": 50.0, "music": "pop-2", "hashtags": ["#a"], "send": "Send this."} for i in ("strong", "filler")]
    monkeypatch.setattr(series, "index", lambda name: vids if name == "formats" else [])
    monkeypatch.setattr(series, "never_post", lambda: set())
    monkeypatch.setattr(publish, "render", lambda q, out: 50.0)
    monkeypatch.setattr(storage, "upload_to_r2", lambda path, name, r2: f"https://r2/{name}")
    monkeypatch.setattr(buffer, "replace_video", lambda pid, *a, **k: pid)
    monkeypatch.setattr(buffer, "channels", lambda: [])
    monkeypatch.setattr(buffer, "channel_for", lambda s, c, p: {"id": "c", "service": s})
    queued, deleted = [], []
    monkeypatch.setattr(publish, "queue_post", lambda ch, q, url, *a, **k: queued.append((ch["service"], q["id"], url)) or ("ig-new", None))
    monkeypatch.setattr(buffer, "delete_post", deleted.append)
    now = datetime(2030, 1, 1, tzinfo=ZoneInfo("UTC"))
    assert publish.promote("2030-01-02 16:00=strong", now) == 0
    after = json.loads((tmp_path / "history.json").read_text())
    assert after[0]["buffer"] == {"tiktok": "t1", "instagram": "ig-new"} and after[0]["id"] == "strong"
    assert [q[:2] for q in queued] == [("instagram", "strong")] and queued[0][2] == after[0]["video_url"]
    assert after[1] == other, "only the promoted slot is touched"
    assert publish.promote("2030-01-02 16:00=filler", now) == 0  # swapped back out: Instagram comes off again
    after = json.loads((tmp_path / "history.json").read_text())
    assert deleted == ["ig-new"] and after[0]["buffer"] == {"tiktok": "t1"}
