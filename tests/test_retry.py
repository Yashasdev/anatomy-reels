"""A post a platform failed to publish is queued again once; a second failure is reported once, never looped."""

import json
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

import pytest

from anatomy import buffer, publish, storage


def test_retry_once_then_report_once(monkeypatch, tmp_path):
    monkeypatch.setattr(publish, "HISTORY", tmp_path / "history.json")
    slot = (datetime.now(ZoneInfo("UTC")) - timedelta(hours=2)).isoformat()
    hist = [{"slot": slot, "day": 1, "id": "heart-01", "organ": "heart", "title": "The Heart",
             "video_url": "https://x/v.mp4", "video_seconds": 18.5, "buffer": {"tiktok": "old", "youtube": "ok"}}]
    monkeypatch.setattr(buffer, "post_status", lambda pid: {"status": "error" if pid in ("old", "new1") else "sent"})
    monkeypatch.setattr(buffer, "channel_for", lambda s, c, p: {"id": "c", "service": s})
    sent = []
    monkeypatch.setattr(buffer, "schedule_video", lambda ch, text, url, due, **k: sent.append((ch["service"], url)) or "new1")
    assert publish.retry_failed(hist, []) == 0 and sent == [("tiktok", "https://x/v.mp4")]
    assert hist[0]["buffer"]["tiktok"] == "new1" and hist[0]["retried"] == {"tiktok": "old"}
    assert publish.retry_failed(hist, []) == 1 and hist[0]["gave_up"] == ["tiktok"]
    assert publish.retry_failed(hist, []) == 0 and len(sent) == 1


CAP = ("Buffer refused the youtube post: You have already scheduled the maximum number of posts YouTube allows in a day "
       "(1). Please consider scheduling this post for another day.")


def test_youtube_gets_one_post_a_day_and_the_rest_every_slot():
    """Buffer's limit for this channel fell from 2 YouTube posts a day to 1 on Dec 15, 2026: the 20:00 Short was
    refused, and the run failed, every day after."""
    et = ZoneInfo("America/New_York")
    yt = [t for t in publish.CONFIG["slots"] if "youtube" in publish.platforms_for(datetime(2026, 11, 28, int(t[:2]), int(t[3:]), tzinfo=et))]
    assert yt == ["16:00"]
    for t in publish.CONFIG["slots"]:
        at = datetime(2026, 11, 28, int(t[:2]), int(t[3:]), tzinfo=et)
        assert {"instagram", "tiktok"} <= set(publish.platforms_for(at))


def test_a_full_youtube_day_is_given_up_once_without_failing(monkeypatch, tmp_path):
    monkeypatch.setattr(publish, "HISTORY", tmp_path / "history.json")
    monkeypatch.setattr(publish, "platforms_for", lambda at: ["youtube"])
    slot = (datetime.now(ZoneInfo("UTC")) - timedelta(hours=2)).isoformat()
    hist = [{"slot": slot, "day": 1, "id": "heart-01", "organ": "heart", "title": "The Heart",
             "video_url": "https://x/v.mp4", "video_seconds": 18.5, "buffer": {"youtube": "old"}}]
    monkeypatch.setattr(buffer, "post_status", lambda pid: {"status": "error"})
    monkeypatch.setattr(buffer, "channel_for", lambda s, c, p: {"id": "c", "service": s})
    tries = []

    def refuse(ch, *a, **k):
        tries.append(ch["service"])
        raise buffer.BufferError(CAP)
    monkeypatch.setattr(buffer, "schedule_video", refuse)
    for _ in range(3):
        assert publish.retry_failed(hist, []) == 0
    assert hist[0]["gave_up"] == ["youtube"] and tries == ["youtube"], "asked once, recorded once"


@pytest.mark.parametrize("service, message, code", [
    ("youtube", CAP, 0),
    ("youtube", "Buffer refused the youtube post: something else", 1),
    ("instagram", "Invalid post: This channel is disconnected.", 1)])
def test_only_a_full_youtube_day_is_quiet_when_posting(monkeypatch, tmp_path, service, message, code):
    """A full YouTube day is recorded as skipped and the run stays green; any other refusal still fails the run."""
    at = datetime.now(ZoneInfo("America/New_York")) + timedelta(days=1)
    q = {"id": "heart-01", "day": 1, "organ": "heart", "title": "The Heart"}
    (tmp_path / "out").mkdir()
    (tmp_path / "out" / f"{publish.file_name(at, q)}.mp4").write_bytes(b"x")
    (tmp_path / "out" / f"{publish.file_name(at, q)}.json").write_text('{"seconds": 18.5}')
    monkeypatch.setattr(publish, "ROOT", tmp_path)
    monkeypatch.setattr(publish, "HISTORY", tmp_path / "history.json")
    monkeypatch.setattr(publish, "plan", lambda: [(at, q)])
    monkeypatch.setattr(publish, "platforms_for", lambda at: ["instagram", "tiktok", "youtube"])
    monkeypatch.setattr(publish, "retry_failed", lambda hist, channels: 0)
    monkeypatch.setattr(storage, "upload_to_r2", lambda *a: "https://x/v.mp4")
    monkeypatch.setattr(buffer, "channels", lambda: [])
    monkeypatch.setattr(buffer, "channel_for", lambda s, c, p: {"id": "c", "service": s})

    def queue(ch, *a, **k):
        if ch["service"] == service:
            raise buffer.BufferError(message)
        return ch["service"], None
    monkeypatch.setattr(publish, "queue_post", queue)
    assert publish.post() == code
    saved = json.loads((tmp_path / "history.json").read_text())[0]
    assert set(saved["buffer"]) == {"instagram", "tiktok", "youtube"} - {service}
    assert saved.get("skipped") == (["youtube"] if code == 0 else None)


def test_youtube_text_never_has_angle_brackets(monkeypatch):
    """YouTube rejects a title or description with < or >; the other platforms keep the text as written."""
    sent = []

    def gql(query, variables=None):
        sent.append(variables["input"])
        return {"createPost": {"post": {"id": "p"}}, "editPost": {"post": {"id": "p"}}}
    monkeypatch.setattr(buffer, "_gql", gql)
    for service in ("youtube", "tiktok"):
        buffer.schedule_video({"id": "c", "service": service}, "a < b > c", "https://x/v.mp4", "2026-12-24T21:00:00Z",
                              title="1 < 2")
        buffer.replace_video("p", service, "https://x/v.mp4", 100, title="1 < 2", text="a < b > c")
    yt, tt = sent[:2], sent[2:]
    assert "<" not in str(yt) and ">" not in str(yt) and "1 \uff1c 2" in str(yt)
    assert all(i["text"] == "a < b > c" for i in tt)
