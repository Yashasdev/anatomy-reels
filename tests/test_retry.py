"""A post a platform failed to publish is queued again once; a second failure is reported once, never looped."""

from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from anatomy import buffer, publish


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


def test_buffer_never_gets_a_youtube_post_and_the_rest_get_every_slot():
    """Shorts go straight to YouTube from the Mac (anatomy/shorts.py, Dec 30, 2026): a Buffer post too would be a double."""
    from zoneinfo import ZoneInfo
    et = ZoneInfo("America/New_York")
    yt = [t for t in publish.CONFIG["slots"] if "youtube" in publish.platforms_for(datetime(2026, 11, 28, int(t[:2]), int(t[3:]), tzinfo=et))]
    assert yt == [] and publish.CONFIG["youtube_direct"]["enabled"] and publish.CONFIG["youtube_direct"]["slot"] == "09:30"
    for t in publish.CONFIG["slots"]:
        at = datetime(2026, 11, 28, int(t[:2]), int(t[3:]), tzinfo=et)
        assert {"instagram", "tiktok"} <= set(publish.platforms_for(at))


def test_a_failed_youtube_post_left_in_buffer_is_not_retried(monkeypatch, tmp_path):
    """fmt-types-167's Short failed in Buffer on Dec 29, 2026, the day before Shorts moved to the direct route."""
    monkeypatch.setattr(publish, "HISTORY", tmp_path / "history.json")
    at = (datetime.now(ZoneInfo("America/New_York")) - timedelta(days=1)).replace(hour=9, minute=30, second=0, microsecond=0)
    hist = [{"slot": at.isoformat(), "day": 1, "id": "heart-01", "organ": "heart", "title": "The Heart",
             "video_url": "https://x/v.mp4", "video_seconds": 18.5, "buffer": {"youtube": "old"}}]
    monkeypatch.setattr(buffer, "post_status", lambda pid: {"status": "error"})
    monkeypatch.setattr(buffer, "schedule_video", lambda *a, **k: 1 / 0)
    assert publish.retry_failed(hist, []) == 0 and hist[0]["buffer"] == {"youtube": "old"} and "retried" not in hist[0]


def test_youtube_titles_are_never_cut_off_mid_question():
    """Until Dec 26, 2026 a long title and question were cut at 91 characters ("4 knee movements. Can you na #shorts")."""
    from anatomy import series
    knee = {"title": "4 basic movements of your knee, and a main muscle behind each",
            "question": "4 knee movements. Can you name the muscle behind each one?"}
    assert series.youtube_title(knee) == f"{knee['title']} #shorts"
    assert series.youtube_title({"title": "Diagnose this", "question": "Which nerve?"}) == "Diagnose this: Which nerve? #shorts"
    long = series.youtube_title({"title": "word " * 30, "question": "Why?"})
    assert len(long) <= 100 and long.endswith("word #shorts")
