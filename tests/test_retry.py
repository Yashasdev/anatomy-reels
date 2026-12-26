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


def test_youtube_gets_one_post_a_day_and_the_rest_every_slot():
    """Buffer refuses a 2nd YouTube post a day on this channel (2 were allowed until about Dec 21, 2026), and a refusal
    fails the daily run. If Buffer allows 2 again, add 20:00 back in config "platform_slots" and here."""
    from zoneinfo import ZoneInfo
    et = ZoneInfo("America/New_York")
    yt = [t for t in publish.CONFIG["slots"] if "youtube" in publish.platforms_for(datetime(2026, 11, 28, int(t[:2]), int(t[3:]), tzinfo=et))]
    assert yt == ["09:30"], "the movement videos' slot (Yashas, Dec 26, 2026)"
    for t in publish.CONFIG["slots"]:
        at = datetime(2026, 11, 28, int(t[:2]), int(t[3:]), tzinfo=et)
        assert {"instagram", "tiktok"} <= set(publish.platforms_for(at))


def test_youtube_titles_are_never_cut_off_mid_question():
    """Until Dec 26, 2026 a long title and question were cut at 91 characters ("4 knee movements. Can you na #shorts")."""
    from anatomy import series
    knee = {"title": "4 basic movements of your knee, and a main muscle behind each",
            "question": "4 knee movements. Can you name the muscle behind each one?"}
    assert series.youtube_title(knee) == f"{knee['title']} #shorts"
    assert series.youtube_title({"title": "Diagnose this", "question": "Which nerve?"}) == "Diagnose this: Which nerve? #shorts"
    long = series.youtube_title({"title": "word " * 30, "question": "Why?"})
    assert len(long) <= 100 and long.endswith("word #shorts")
