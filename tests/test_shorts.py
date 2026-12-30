"""The daily Short uploaded straight to YouTube (anatomy/shorts.py): never twice, never the wrong video, and a YouTube
problem never stops the queue."""

import hashlib
import json
from datetime import datetime

import pytest

from anatomy import shorts, studio

SLOT, NEXT = "2027-01-05T09:30:00-05:00", "2027-01-06T09:30:00-05:00"  # a Tuesday and a Wednesday
EVENING = datetime.fromisoformat("2027-01-05T19:00:00-05:00")  # Tuesday: the evening before NEXT
CFG = {"enabled": True, "slot": "09:30", "from": "2026-12-31", "upload_after": "18:00", "monday_after": "21:00", "monday_latest": "23:00",
       "after_full_monday": "03:15"}


class YouTube:
    """The bridge, with a channel behind it. `fail`: action -> errors to raise, in turn. `lose`: the upload finishes but
    its answer never arrives."""

    def __init__(self):
        self.videos, self.sessions, self.calls, self.assets, self.fail, self.lose = {}, {}, [], [], {}, False

    def asset_url(self, name):
        return f"https://github.com/r/{name}"

    def upload_assets(self, paths):
        self.assets += [p.name for p in paths]

    def call(self, action, **b):
        self.calls.append(action)
        if self.fail.get(action):
            raise self.fail[action].pop(0)
        if action == "uploads":
            return [{"id": i, "title": v["title"]} for i, v in self.videos.items()]
        if action == "upload":
            s = f"s{len(self.sessions) + 1}"
            self.sessions[s] = b
            return {"session": s, "sent": 0, "size": 9}
        if action == "resume":
            b2 = self.sessions[b["session"]]
            if "id" not in b2:
                b2["id"] = f"yt{len(self.videos) + 1}"
                self.videos[b2["id"]] = {"title": b2["title"], "at": b2["publishAt"], "privacy": b2["privacyStatus"]}
            if self.lose:
                self.lose = False
                raise TimeoutError("no answer")
            return {"video": {"id": b2["id"]}}
        v = self.videos[b.get("videoId") or b["ids"][0]]
        if action == "reschedule":
            v["at"] = b["publishAt"]
        if action == "unschedule":
            v["at"] = None
        if action == "videos":
            return [{"status": {"privacyStatus": v["privacy"], "publishAt": v["at"]}, "processingDetails": {"processingStatus": "succeeded"}}]
        return {}

    def dated(self):
        return {i: v["at"] for i, v in self.videos.items() if v["at"]}


@pytest.fixture
def rig(tmp_path, monkeypatch):
    """hist: what's queued; files: link -> bytes; yt: the fake channel."""
    class R:
        yt, hist, files, state = YouTube(), [], {}, {}

        def queue(self, slot, vid, cut="1"):
            url = f"https://r2/{vid}-{cut}-{len(self.files)}.mp4"
            self.files[url] = f"{vid}-{cut}".encode()
            self.hist[:] = [h for h in self.hist if h["slot"] != slot]
            self.hist.append({"slot": slot, "id": vid, "video_url": url, "kind": "formats", "day": 1})

        def run(self, now=EVENING):
            shorts.daily(self.state, now)

        def led(self):
            return json.loads((tmp_path / "shorts" / "ledger.json").read_text())

        def problems(self):
            return [x["key"] for x in studio.ledger_lines() if x["event"] == "attention"]

    r = R()
    r.yt, r.hist, r.files, r.state = YouTube(), [], {}, {}
    monkeypatch.setattr(studio, "HOME", tmp_path)
    monkeypatch.setattr(studio, "LEDGER", tmp_path / "ledger.jsonl")
    monkeypatch.setattr(shorts, "LONGFORM", tmp_path / "longform")
    monkeypatch.setitem(studio.CONFIG, "youtube_direct", dict(CFG))
    monkeypatch.setattr(shorts, "bridge", lambda: r.yt)
    monkeypatch.setattr(shorts.stock, "remote_history", lambda: r.hist)
    monkeypatch.setattr(shorts, "fetch", lambda url, out: (out.write_bytes(r.files[url]), hashlib.sha256(r.files[url]).hexdigest())[1])
    monkeypatch.setattr(shorts.publish, "queued_question", lambda h: {"id": h["id"], "hashtags": ["#a", "#b"]})
    monkeypatch.setattr(shorts.publish, "youtube_title", lambda q: f"About {q['id']} #shorts")
    monkeypatch.setattr(shorts.publish, "caption", lambda q: "Pain < 3 days")
    return r


def test_the_next_0930_video_goes_up_once_private_and_dated(rig):
    rig.queue(SLOT, "old")
    rig.queue(NEXT, "a")
    rig.queue("2027-01-06T12:30:00-05:00", "b")
    for _ in range(4):
        rig.run()
    assert rig.yt.calls.count("upload") == 1 and rig.yt.dated() == {"yt1": "2027-01-06T14:30:00.000Z"}
    s = rig.yt.sessions["s1"]
    assert s["title"] == "About a #shorts" and s["privacyStatus"] == "private" and s["tags"] == ["a", "b"] and "<" not in s["description"]
    row = rig.led()["a"]
    assert row["youtube_id"] == "yt1" and row["at"] == NEXT and row["checked"] and "session" not in row and not rig.problems()
    # once it's out, it's marked public and never looked at or sent again
    rig.yt.videos["yt1"]["privacy"] = "public"
    after = datetime.fromisoformat("2027-01-06T10:00:00-05:00")
    rig.run(after)
    n = len(rig.yt.calls)
    rig.run(after)
    assert rig.led()["a"]["public"] is True and len(rig.yt.calls) == n


@pytest.mark.parametrize("now, goes", [("2027-01-05T17:30:00-05:00", False), ("2027-01-05T18:01:00-05:00", True),
                                       ("2027-01-06T08:30:00-05:00", True), ("2027-01-06T09:00:00-05:00", False)])
def test_only_from_the_evening_before_until_45_minutes_before(rig, now, goes):
    rig.queue(NEXT, "a")
    rig.run(datetime.fromisoformat(now))
    assert ("upload" in rig.yt.calls) == goes


def test_it_waits_for_a_swap_that_has_not_landed(rig):
    rig.queue(NEXT, "a")
    studio.ledger("promote_dispatched", slot=NEXT, id="b")
    now = datetime.fromisoformat(studio.ledger_lines()[0]["at"])
    lines = [{**studio.ledger_lines()[0], "at": EVENING.isoformat()}]
    studio.LEDGER.write_text(json.dumps(lines[0]) + "\n")
    rig.run()
    assert now and rig.yt.sessions == {}


def test_an_interrupted_upload_is_resumed_not_repeated(rig):
    rig.queue(NEXT, "a")
    rig.yt.fail["resume"] = [TimeoutError("network")]
    rig.run()
    assert rig.led()["a"]["session"] == "s1" and "shorts:failed:a" in rig.problems()
    rig.run()
    assert rig.yt.calls.count("upload") == 1 and list(rig.yt.videos) == ["yt1"] and rig.led()["a"]["youtube_id"] == "yt1"


def test_a_lost_answer_does_not_upload_again(rig):
    rig.queue(NEXT, "a")
    rig.yt.lose = True
    rig.run()
    assert "youtube_id" not in rig.led()["a"]
    rig.yt.fail["resume"] = [RuntimeError("resume: status 404 gone")]  # and by then the session is closed
    rig.run()
    assert rig.yt.calls.count("upload") == 1 and rig.led()["a"]["youtube_id"] == "yt1"


def test_a_title_already_on_the_channel_is_refused(rig):
    rig.queue(NEXT, "a")
    rig.yt.videos["old"] = {"title": "About a #shorts", "at": None, "privacy": "public"}
    rig.run()
    assert rig.yt.sessions == {} and rig.problems() == ["shorts:refused:a"]


def test_a_video_that_already_went_out_is_never_sent_again(rig):
    (studio.HOME / "shorts").mkdir()
    (studio.HOME / "shorts" / "ledger.json").write_text(json.dumps({"a": {"at": "2026-12-30T09:30:00-05:00", "title": "A", "youtube_id": "VK"}}))
    rig.queue(NEXT, "a")
    rig.run()
    assert rig.yt.calls == [] and rig.problems() == ["shorts:refused:a"]


def test_a_changed_slot_parks_the_old_one_first_and_a_parked_one_comes_back(rig):
    rig.queue(NEXT, "a")
    rig.run()
    rig.queue(NEXT, "b")
    rig.run()
    assert rig.yt.dated() == {"yt2": "2027-01-06T14:30:00.000Z"} and rig.led()["a"]["parked"]
    assert rig.yt.calls.index("unschedule") < len(rig.yt.calls) - 1 - rig.yt.calls[::-1].index("upload")
    later = "2027-01-07T09:30:00-05:00"
    rig.yt.videos["yt2"]["privacy"] = "public"
    rig.queue(later, "a", cut="1")  # the same file under a new link
    rig.run(datetime.fromisoformat("2027-01-06T19:00:00-05:00"))
    assert rig.yt.calls.count("upload") == 2 and rig.yt.videos["yt1"]["at"] == "2027-01-07T14:30:00.000Z"
    assert "parked" not in rig.led()["a"] and rig.led()["a"]["at"] == later


def test_a_late_change_still_parks_the_old_one(rig):
    """Too late to upload the new pick: no Short that day beats the wrong one."""
    rig.queue(NEXT, "a")
    rig.run()
    rig.queue(NEXT, "b")
    rig.run(datetime.fromisoformat("2027-01-06T09:10:00-05:00"))
    assert rig.yt.dated() == {} and rig.yt.calls.count("upload") == 1


def test_a_new_cut_replaces_the_old_one_and_a_new_link_does_not(rig):
    rig.queue(NEXT, "a")
    rig.run()
    rig.queue(NEXT, "a")  # the same file, queued again under a new link
    rig.run()
    assert rig.yt.calls.count("upload") == 1 and "unschedule" not in rig.yt.calls
    rig.queue(NEXT, "a", cut="2")
    rig.run()
    assert list(rig.yt.dated()) == ["yt2"] and rig.led()["a"]["youtube_id"] == "yt2" and rig.led()["a"]["earlier"][0]["youtube_id"] == "yt1"
    assert len(set(rig.yt.assets)) == 2, "each cut gets its own file name"


def test_if_parking_fails_nothing_new_goes_up(rig):
    rig.queue(NEXT, "a")
    rig.run()
    rig.queue(NEXT, "b")
    rig.yt.fail["unschedule"] = [RuntimeError("down")]
    rig.run()
    assert rig.yt.calls.count("upload") == 1 and "shorts:pass" in rig.problems()
    rig.run()
    assert list(rig.yt.dated()) == ["yt2"]


def test_a_daily_limit_stops_until_tomorrow(rig):
    rig.queue(NEXT, "a")
    rig.yt.fail["upload"] = [RuntimeError("upload: init 400 uploadLimitExceeded")]
    rig.run()
    rig.run()
    assert rig.yt.calls.count("upload") == 1 and rig.problems() == ["shorts:limit"]
    rig.run(datetime.fromisoformat("2027-01-06T07:00:00-05:00"))
    assert rig.led()["a"]["youtube_id"] == "yt1"


def test_it_gives_up_after_five_failed_uploads(rig):
    rig.queue(NEXT, "a")
    rig.yt.fail["upload"] = [RuntimeError("init 500")] * 20
    for _ in range(9):
        rig.run()
    assert rig.yt.calls.count("upload") == shorts.MAX_TRIES and rig.led()["a"]["gave_up"] == NEXT and rig.yt.videos == {}


@pytest.mark.parametrize("broken", ["bridge", "history", "ledger", "exit"])
def test_no_youtube_problem_ever_raises_or_uploads(rig, monkeypatch, broken):
    rig.queue(NEXT, "a")
    if broken == "ledger":  # unreadable isn't empty: treating it as empty could upload everything again
        (studio.HOME / "shorts").mkdir()
        (studio.HOME / "shorts" / "ledger.json").write_text("{oops")
    elif broken == "history":
        monkeypatch.setattr(shorts.stock, "remote_history", lambda: 1 / 0)
    elif broken == "bridge":
        monkeypatch.setattr(shorts, "bridge", lambda: 1 / 0)
    else:
        rig.yt.fail["uploads"] = [SystemExit("no bridge_url")]
    rig.run()
    assert rig.yt.sessions == {} and len(rig.problems()) == 1


def test_mondays_the_long_form_goes_first(rig):
    """At most two uploads on a Monday: after two long ones, Tuesday's Short goes up early on Tuesday."""
    data = shorts.LONGFORM / "data" / "videos.json"
    data.parent.mkdir(parents=True)

    def waits(day, t, uploads, sessions=()):
        data.write_text(json.dumps({"_upload_days": ["2027-01-04"] * uploads, "_sessions": {s: {} for s in sessions}}))
        return bool(shorts.longform_first(datetime.fromisoformat(f"2027-01-0{day}T{t}:00-05:00")))

    assert waits(4, "19:00", 0) and waits(4, "19:00", 1) and not waits(4, "21:00", 1)
    assert waits(4, "21:30", 1, ["x"]) and not waits(4, "23:00", 1, ["x"])
    assert waits(4, "23:30", 2) and waits(5, "03:00", 2) and not waits(5, "03:15", 2) and not waits(5, "01:00", 1)
    assert not waits(5, "19:00", 2) and not waits(6, "01:00", 2)
    rig.queue(SLOT, "a")
    waits(4, "19:00", 2)
    rig.run(datetime.fromisoformat("2027-01-04T22:00:00-05:00"))
    assert rig.yt.sessions == {}
    rig.run(datetime.fromisoformat("2027-01-05T03:20:00-05:00"))
    assert len(rig.yt.sessions) == 1


def test_a_short_that_did_not_go_public_is_reported_once(rig):
    rig.queue(NEXT, "a")
    rig.run()
    for t in ("09:40", "10:45", "11:15"):
        rig.run(datetime.fromisoformat(f"2027-01-06T{t}:00-05:00"))
    assert rig.problems() == ["shorts:private:a"] and rig.led()["a"]["public"] is False


def test_the_config_switch_turns_it_off(rig, monkeypatch):
    rig.queue(NEXT, "a")
    monkeypatch.setitem(studio.CONFIG, "youtube_direct", {**CFG, "enabled": False})
    rig.run()
    assert rig.yt.calls == []
