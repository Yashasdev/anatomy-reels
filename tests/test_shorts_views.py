"""How the direct Shorts are doing: read on the Mac (anatomy/shorts.py `views`), merged into metrics.json by GitHub's
Tracker (anatomy/track.py `add_shorts`), the only writer of that file."""

import json
from datetime import datetime, timedelta, timezone

import pytest

from anatomy import shorts, studio, track

SLOT = "2027-01-05T09:30:00-05:00"
DAY1 = datetime.fromisoformat("2027-01-06T14:35:00-05:00")  # 29.1 hours after it


class YouTube:
    def __init__(self):
        self.stats = {"yt1": {"viewCount": "50", "likeCount": "3", "commentCount": "1", "favoriteCount": "0"}}
        self.watch, self.privacy, self.calls, self.fail = {"yt1": [40, 21, 47.5]}, "public", [], {}

    def call(self, action, **b):
        self.calls.append(action)
        if action in self.fail:
            raise self.fail[action]
        if action == "videos":
            assert b["ids"] == ["yt1"]  # not the one still to come, the parked one, or one past its last snapshot
            return [{"id": i, "snippet": {"publishedAt": "2027-01-05T14:30:12Z"}, "status": {"privacyStatus": self.privacy},
                     "statistics": self.stats[i]} for i in b["ids"] if i in self.stats]
        assert action == "analytics" and set(b["filters"].removeprefix("video==").split(",")) <= set(self.stats)
        return {"columnHeaders": [{"name": n} for n in ("video", *b["metrics"].split(","))],
                "rows": [[i, *w] for i, w in self.watch.items()]}


@pytest.fixture
def mac(tmp_path, monkeypatch):
    class M:
        yt, state, sent, gh_fails = YouTube(), {}, [], False

        def read(self, now=DAY1):
            shorts.views(self.state, now)

        def saved(self):
            return json.loads((tmp_path / "shorts" / "views.json").read_text())

        def problems(self):
            return [x["key"] for x in studio.ledger_lines() if x["event"] == "attention"]

    m = M()
    m.yt, m.state, m.sent = YouTube(), {}, []

    def gh(cmd, **k):
        assert cmd[:3] == ["gh", "release", "upload"] and cmd[-1].endswith("shorts.json")
        if m.gh_fails:
            raise RuntimeError("no network")
        m.sent.append(json.loads(open(cmd[-1]).read()))
    monkeypatch.setattr(studio, "HOME", tmp_path)
    monkeypatch.setattr(studio, "LEDGER", tmp_path / "ledger.jsonl")
    monkeypatch.setitem(studio.CONFIG, "youtube_direct", {"enabled": True, "read_after": "14:30"})
    monkeypatch.setattr(shorts, "bridge", lambda: m.yt)
    monkeypatch.setattr(shorts.subprocess, "run", gh)
    shorts.save({"a": {"at": SLOT, "title": "A", "youtube_id": "yt1"}, "_limit": {"day": "2027-01-01"},
                 "next": {"at": "2027-01-08T09:30:00-05:00", "youtube_id": "yt2"},
                 "gone": {"at": SLOT, "youtube_id": "yt3", "parked": "2027-01-04T00:00:00+00:00"},
                 "open": {"at": SLOT, "session": "s"},
                 "old": {"at": "2026-11-01T09:30:00-05:00", "youtube_id": "yt4"}})
    return m


def test_once_a_day_and_watch_time_stays_on_the_mac(mac):
    mac.read(DAY1 - timedelta(minutes=10))
    assert mac.yt.calls == []  # before 14:30
    for _ in range(3):
        mac.read()
    assert mac.yt.calls == ["videos", "analytics"] and len(mac.sent) == 1 and not mac.problems()
    counts = {"checked_at": "2027-01-06T19:35:00Z", "views": 50, "reactions": 3, "comments": 1}
    watch = {"views": 40, "averageViewDuration": 21, "averageViewPercentage": 47.5}
    assert mac.saved()["shorts"]["yt1"]["readings"] == [{**counts, "watch": watch}]
    assert mac.sent[0]["shorts"] == [{"youtube_id": "yt1", "id": "a", "slot": SLOT, "sent_at": "2027-01-05T14:30:12Z", "readings": [counts]}]
    mac.read(DAY1 + timedelta(days=1))
    assert len(mac.sent[1]["shorts"][0]["readings"]) == 2


def test_a_missing_number_is_left_out_never_0(mac):
    mac.yt.stats["yt1"] = {"viewCount": "9"}
    mac.yt.watch = {}
    mac.read()
    assert mac.saved()["shorts"]["yt1"]["readings"] == [{"checked_at": "2027-01-06T19:35:00Z", "views": 9}]


def test_failed_reads_try_again_and_never_raise(mac):
    mac.yt.fail["videos"] = SystemExit("no bridge")
    mac.read()
    assert mac.problems() == ["shorts:views"] and not mac.sent
    mac.yt.fail = {"analytics": RuntimeError("down")}
    mac.read()
    assert "shorts:watch" in mac.problems() and "watch" not in mac.saved()["shorts"]["yt1"]["readings"][0] and len(mac.sent) == 1


def test_no_answer_about_a_public_short_is_a_failure_not_a_quiet_gap(mac):
    mac.yt.stats = {}
    mac.read()
    assert mac.problems() == ["shorts:views"] and not mac.sent


def test_a_failed_publish_is_repeated_without_reading_again(mac):
    mac.gh_fails = True
    mac.read()
    mac.gh_fails = False
    mac.read()
    assert mac.yt.calls.count("videos") == 1 and len(mac.sent) == 1 and len(mac.saved()["shorts"]["yt1"]["readings"]) == 1


# --- the Tracker's side ---
HIST = [{"slot": SLOT, "day": 7, "id": "a", "kind": "formats", "format": "types", "title": "A", "video_seconds": 47.0, "buffer": {"instagram": "p1"}}]


def reading(hours, **n):
    at = datetime(2027, 1, 5, 14, 30, tzinfo=timezone.utc) + timedelta(hours=hours)
    return {"checked_at": at.strftime("%Y-%m-%dT%H:%M:%SZ"), **n}


def info(*readings, vid="a"):
    return {"shorts": [{"youtube_id": "yt1", "id": vid, "slot": "2027-01-05T14:30:00+00:00", "sent_at": "2027-01-05T14:30:00Z", "readings": list(readings)}]}


def test_the_tracker_files_each_reading_at_its_own_age_like_buffers():
    data = {"posts": {}}
    n = lambda v: {"views": v, "reactions": 3, "comments": 1}  # noqa: E731
    given = info(reading(5, **n(10)), reading(29, **n(50)), reading(53, **n(60)), reading(77, **n(80)))
    for _ in range(2):  # merging the same file again changes nothing
        assert track.add_shorts(HIST, data, given) == []
    rec = data["posts"]["yt-yt1"]
    assert list(data["posts"]) == ["yt-yt1"] and rec["platform"] == "youtube" and rec["type"] == "types" and rec["slot"] == SLOT
    assert rec["link"] == "https://www.youtube.com/shorts/yt1" and "done" not in rec
    assert rec["snapshots"] == {"1d": {"age_hours": 29.0, "checked_at": "2027-01-06T19:30:00Z", "views": 50, "reactions": 3, "comments": 1, "engagementRate": 8.0},
                                "3d": rec["latest"]} and rec["latest"]["views"] == 80
    assert "At 1d old" in track.scorecard({"posts": data["posts"], "updated_at": "x"})


def test_a_reading_without_views_makes_no_snapshot():
    data = {"posts": {}}
    track.add_shorts(HIST, data, info(reading(29, reactions=2)))
    assert data["posts"] == {}
    track.add_shorts(HIST, data, info(reading(29, reactions=2), reading(53, views=7)))
    assert data["posts"]["yt-yt1"]["snapshots"]["1d"] == {"age_hours": 53.0, "checked_at": reading(53)["checked_at"], "views": 7}


def test_an_older_file_never_replaces_newer_numbers():
    data = {"posts": {}}
    track.add_shorts(HIST, data, info(reading(29, views=50), reading(53, views=60)))
    track.add_shorts(HIST, data, info(reading(29, views=50)))
    assert data["posts"]["yt-yt1"]["latest"]["views"] == 60


def test_the_other_posts_are_saved_whatever_happens_to_the_shorts(tmp_path, monkeypatch):
    monkeypatch.setattr(track, "ROOT", tmp_path)
    (tmp_path / "history.json").write_text(json.dumps(HIST))
    before = {"yt-yt1": {"platform": "youtube", "day": 7, "title": "A", "type": "types", "sent_at": "2027-01-05T14:30:00Z", "snapshots": {}, "latest": {"views": 5, "checked_at": "2027-01-06T00:00:00Z"}}}
    (tmp_path / "metrics.json").write_text(json.dumps({"posts": before}))
    fetch = lambda ids: {"p1": {"status": "sent", "sentAt": "2027-01-05T14:30:00Z", "metrics": [{"type": "views", "value": 9}]}}  # noqa: E731

    def broken():
        raise OSError("404")
    notes = track.run(DAY1, fetch, shorts=broken)
    posts = json.loads((tmp_path / "metrics.json").read_text())["posts"]
    assert "404" in notes[0] and posts["yt-yt1"] == before["yt-yt1"] and posts["p1"]["latest"]["views"] == 9
    assert track.run(DAY1, fetch, shorts=lambda: info(reading(29, views=50))) == []
    posts = json.loads((tmp_path / "metrics.json").read_text())["posts"]
    assert set(posts) == {"yt-yt1", "p1"} and posts["yt-yt1"]["latest"]["views"] == 50


def test_a_short_that_is_not_in_history_is_noted_not_filed():
    data = {"posts": {}}
    assert "no zzz at" in track.add_shorts(HIST, data, info(reading(29, views=1), vid="zzz"))[0] and not data["posts"]
