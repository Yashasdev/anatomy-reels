"""fill-missing also removes posts on a platform their slot no longer uses (Dec 21, 2026: the 3-a-day test dropped
Instagram from 16:00 and 18:00 after those posts were queued)."""

import json
from datetime import datetime
from zoneinfo import ZoneInfo

from anatomy import buffer, publish

NY = ZoneInfo("America/New_York")


def test_a_post_on_a_dropped_platform_is_deleted_and_kept_as_dropped(tmp_path, monkeypatch):
    monkeypatch.setitem(publish.CONFIG, "platforms", ["instagram", "tiktok"])
    monkeypatch.setitem(publish.CONFIG, "platform_slots", {})
    monkeypatch.setitem(publish.CONFIG, "test_3_a_day_sports", {"enabled": True, "from": "2030-01-01",
                                                                "until": "2030-01-09",
                                                                "instagram_slots": ["09:30", "12:30", "20:00"]})
    hist = [{"slot": datetime(2030, 1, 2, 16, 0, tzinfo=NY).isoformat(), "day": 1, "id": "a",
             "buffer": {"instagram": "ig1", "tiktok": "tt1"}},
            {"slot": datetime(2030, 1, 2, 20, 0, tzinfo=NY).isoformat(), "day": 2, "id": "b",
             "buffer": {"instagram": "ig2", "tiktok": "tt2"}}]
    path = tmp_path / "history.json"
    path.write_text(json.dumps(hist))
    monkeypatch.setattr(publish, "HISTORY", path)
    deleted = []
    monkeypatch.setattr(buffer, "channels", lambda: [])
    monkeypatch.setattr(buffer, "delete_post", deleted.append)
    assert publish.fill_missing(datetime(2030, 1, 1, tzinfo=NY)) == 0
    assert deleted == ["ig1"], "only the 16:00 Instagram post is outside the test's slots"
    after = json.loads(path.read_text())
    assert after[0]["buffer"] == {"tiktok": "tt1"} and after[0]["dropped"] == {"instagram": "ig1"}
    assert after[1]["buffer"] == {"instagram": "ig2", "tiktok": "tt2"}
