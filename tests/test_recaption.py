"""`publish recaption`: a new caption on posts already in Buffer, with their time and video left alone."""

import json
from datetime import datetime, timedelta, timezone

import pytest

from anatomy import buffer, publish, series

DUE = (datetime.now(timezone.utc) + timedelta(hours=9)).replace(microsecond=0)


@pytest.fixture
def rig(monkeypatch, tmp_path):
    class R:
        posts = {p: {"status": "scheduled", "text": "old", "dueAt": DUE.strftime("%Y-%m-%dT%H:%M:%S.000Z"), "assets": [{"source": "v.mp4"}]}
                 for p in ("ig", "tt", "other")}
        edits, reads, breaks = [], 0, None
    R.edits, R.reads = [], 0
    hist = [{"slot": DUE.isoformat(), "day": 5, "id": "dd-a", "kind": "deepdive", "title": "A", "video_url": "https://r2/a.mp4",
             "video_seconds": 24.3, "buffer": {"instagram": "ig", "tiktok": "tt"}},
            {"slot": (DUE + timedelta(hours=3)).isoformat(), "day": 6, "id": "dd-b", "kind": "deepdive", "title": "B", "video_url": "https://r2/b.mp4",
             "video_seconds": 20, "buffer": {"instagram": "other"}}]
    monkeypatch.setattr(publish, "HISTORY", tmp_path / "history.json")
    publish.HISTORY.write_text(json.dumps(hist))
    monkeypatch.setattr(series, "_INDEX", {"formats": [], "deepdive": [
        {"id": "dd-a", "title": "A", "question": "?", "hook": "h", "why": "w", "seconds": 24.3, "caption_text": "new line", "youtube_title": "T"}]})
    monkeypatch.setenv("ONLY", "dd-a")

    def read(ids):
        R.reads += 1
        return {i: dict(R.posts[i]) for i in ids}

    def edit(pid, service, url, ms, title="", text=None):
        R.edits.append((pid, url, ms))
        R.posts[pid]["text"] = text
        if R.breaks == pid:
            R.posts[pid]["dueAt"] = "2031-01-01T00:00:00.000Z"
    monkeypatch.setattr(buffer, "read_posts", read)
    monkeypatch.setattr(buffer, "replace_video", edit)
    return R


def test_both_posts_get_the_text_and_nothing_else_changes(rig):
    before = publish.HISTORY.read_text()
    assert publish.recaption() == 0
    assert rig.edits == [("ig", "https://r2/a.mp4", 24050), ("tt", "https://r2/a.mp4", 24050)] and rig.reads == 2
    assert rig.posts["ig"]["text"] == "new line" and rig.posts["other"]["text"] == "old" and publish.HISTORY.read_text() == before
    assert publish.recaption() == 1 and len(rig.edits) == 2  # nothing left to change (or an old copy of the index)


@pytest.mark.parametrize("wrong", [{"status": "sent"}, {"dueAt": "2031-01-01T00:00:00.000Z"}, {"dueAt": None}])
def test_a_post_that_is_not_as_recorded_stops_it_before_any_edit(rig, wrong):
    rig.posts["tt"].update(wrong)
    assert publish.recaption() == 1 and rig.edits == []


def test_a_moved_post_is_reported(rig, capsys):
    rig.breaks = "tt"
    assert publish.recaption() == 1 and "check this post: dd-a tiktok" in capsys.readouterr().out


def test_it_needs_the_ids(rig, monkeypatch):
    monkeypatch.setenv("ONLY", " ")
    assert publish.recaption() == 1 and rig.reads == 0
    monkeypatch.setenv("ONLY", "dd-zzz")
    assert publish.recaption() == 1 and rig.reads == 0


def test_read_queued_checks_time_video_and_caption_and_edits_nothing(rig, capsys, monkeypatch):
    for p in ("ig", "tt"):
        rig.posts[p].update(text="new line", assets=[{"source": "https://r2/a.mp4"}])
    assert publish.read_queued() == 0 and rig.reads == 1 and rig.edits == []
    for wrong in ({"text": "old"}, {"assets": [{"source": "https://r2/x.mp4"}]}, {"dueAt": None}, {"status": "error"}):
        keep = dict(rig.posts["tt"])
        rig.posts["tt"].update(wrong)
        assert publish.read_queued() == 1 and "check this post: dd-a tiktok" in capsys.readouterr().out
        rig.posts["tt"] = keep
    monkeypatch.setenv("ONLY", "")
    assert publish.read_queued() == 1
