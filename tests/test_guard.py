"""The automatic post check (anatomy/guard.py): what it calls a problem, how often it asks Buffer, whom it texts and when."""

import json
from datetime import datetime, timedelta

import pytest

from anatomy import guard, publish, series, shorts, stock, studio

T = datetime.fromisoformat
NIGHT = T("2027-01-06T21:10:00-05:00")  # the evening before
SLOTS = {"09:30": "fmt-types-1", "12:30": "fmt-types-2", "20:00": "fmt-types-3"}
GOOD, OLD, NEW = "a" * 64, "b" * 64, "c" * 64


def post(vid, slot, services=("instagram", "tiktok"), url=None):
    return {"id": vid, "slot": slot, "kind": "formats", "title": vid.upper(), "video_url": url or f"https://r2/{slot[:10]}-{vid}.mp4",
            "buffer": {s: f"{vid}-{s}" for s in services}}


@pytest.fixture
def mac(tmp_path, monkeypatch):
    class M:
        hist = []
        settings = {}
        led = {}
        buffer = {}    # what differs from a healthy answer, by Buffer id
        asks = []      # the ids of each request
        texts = []
        swaps = []
        restored = []
        shas = {}      # by link
        release = {}
        busy = False
        ask_fails = None
        text_fails = False
        now = NIGHT

        def run(self, at=None):
            self.now = T(at) if isinstance(at, str) else at or self.now
            guard.run(self.now)
            return self.data()

        def data(self):
            return json.loads((tmp_path / "post-check.json").read_text())

        def readings(self):
            p = tmp_path / "readings.json"
            return json.loads(p.read_text()) if p.exists() else {}

        def open(self):
            return [p["text"] for p in self.data()["problems"].values() if not p.get("fixed")]

        def at(self, slot):
            return self.data()["posts"][f"2027-01-07T{slot}:00-05:00"]

        def ask(self, ids):
            if self.ask_fails:
                raise self.ask_fails
            self.asks.append(ids)
            out = {}
            for h in self.hist:
                for s, pid in h["buffer"].items():
                    if h["id"] not in ids:
                        continue
                    slot = T(h["slot"])
                    went = slot <= self.now
                    out[pid] = {"id": h["id"], "service": s, "status": "sent" if went else "scheduled", "dueAt": slot.astimezone(studio.UTC).isoformat().replace("+00:00", "Z"),
                                "sentAt": (slot + timedelta(minutes=3)).isoformat() if went else None, "externalLink": f"https://x/{pid}" if went else None,
                                "metricsUpdatedAt": (self.now - timedelta(minutes=30)).isoformat() if went else None, "video": h["video_url"],
                                "caption_ok": None if went else True, "metrics": {"views": 1000, "shares": 5} if went else {}}
                    change = self.buffer.get(pid, {})
                    out[pid] = change if change is None else {**out[pid], **change}
            return out

    m = M()
    for k in ("led", "buffer", "shas", "release"):
        setattr(m, k, {})
    for k in ("asks", "texts", "swaps", "restored"):
        setattr(m, k, [])
    day = "2027-01-07"
    m.hist = [post(v, f"{day}T{t}:00-05:00") for t, v in SLOTS.items()]
    m.settings = {"pins": {f"{day}T{t}:00-05:00": [v] for t, v in SLOTS.items()}, "approved": []}
    m.led = {"fmt-types-1": {"at": f"{day}T09:30:00-05:00", "youtube_id": "yt1", "src": "x"}}

    def gh(*a, **k):
        if a[:2] == ("release", "view"):
            return json.dumps({"assets": [{"name": n, "digest": f"sha256:{d}"} for n, d in m.release.items()]})
        if a[:2] == ("run", "list"):
            return json.dumps([{"status": "in_progress" if m.busy else "completed"}])
        assert a[:3] == ("workflow", "run", "daily.yml")
        m.swaps.append(a[-1])
    monkeypatch.setattr(studio, "HOME", tmp_path)
    monkeypatch.setattr(studio, "LEDGER", tmp_path / "ledger.jsonl")
    monkeypatch.setattr(studio, "decisions", lambda: m.settings)
    monkeypatch.setattr(studio, "jobs", lambda: [])
    monkeypatch.setitem(studio.CONFIG, "slots", list(SLOTS))
    monkeypatch.setitem(studio.CONFIG, "youtube_direct", {"enabled": True, "slot": "09:30"})
    monkeypatch.setattr(publish, "platforms_for", lambda at, vid=None: ["instagram", "tiktok"])
    monkeypatch.setattr(stock, "remote_history", lambda: m.hist)
    monkeypatch.setattr(stock, "gh", gh)
    monkeypatch.setattr(shorts, "load", lambda: m.led)
    monkeypatch.setattr(guard, "ask", lambda ids: m.ask(ids))
    monkeypatch.setattr(guard, "queued_sha", lambda url, known: {"url": url, "sha": m.shas.get(url, GOOD)})

    def text(msg):
        if m.text_fails:
            return False
        m.texts.append(msg)
        return True
    monkeypatch.setattr(guard, "text_yashas", text)
    monkeypatch.setattr(guard, "restore", lambda vid, folder, ok: m.restored.append((vid, str(folder), ok)))
    return m


def passes(m, start, hours):
    at = T(start) if isinstance(start, str) else start
    for i in range(int(hours * 2) + 1):
        m.run(at + timedelta(minutes=30 * i))


def test_a_healthy_day_asks_once_before_and_once_after_each_post_and_texts_nobody(mac):
    d = mac.run()
    assert d["all_well"] and mac.asks == [["fmt-types-1", "fmt-types-2", "fmt-types-3"]]
    assert mac.at("09:30")["buffer_ok"] and mac.at("09:30")["short_uploaded"] and mac.at("12:30")["video_ok"]
    passes(mac, "2027-01-06T21:40:00-05:00", 11.5)
    assert len(mac.asks) == 1
    mac.led["fmt-types-1"]["public"] = True
    mac.settings["pins"] = {}
    passes(mac, "2027-01-07T09:40:00-05:00", 5)
    assert mac.asks[1:] == [["fmt-types-1"], ["fmt-types-2"]]
    out = mac.at("09:30")
    assert set(out["out"]) == {"instagram", "tiktok"} and out["short_public"] is True and out["out"]["tiktok"]["link"]
    assert mac.texts == [] and mac.data()["all_well"]


def test_the_wrong_video_is_a_problem_only_if_it_lasts(mac):
    mac.hist.append(post("fmt-types-0", "2027-01-06T20:00:00-05:00"))
    mac.settings["pins"]["2027-01-07T12:30:00-05:00"] = ["fmt-types-9"]
    mac.run("2027-01-06T19:00:00-05:00")
    assert not mac.data()["all_well"] and mac.texts == []
    mac.run("2027-01-06T20:20:00-05:00")
    assert mac.texts == ["Anatomy Ace: The Jan 7, 12:30 PM post has fmt-types-2 queued instead of fmt-types-9. Open Conductor and tell the Main tab."]
    passes(mac, "2027-01-06T20:50:00-05:00", 2)
    assert len(mac.texts) == 1
    mac.hist[1] = post("fmt-types-9", "2027-01-07T12:30:00-05:00")  # swapped: checked again, and fixed
    d = mac.run("2027-01-06T23:30:00-05:00")
    assert d["all_well"] and mac.asks[-1] == ["fmt-types-9"] and len(mac.texts) == 1


def test_a_video_waiting_on_yashas_is_a_problem_even_when_pinned(mac):
    mac.settings["dont_post"] = ["fmt-types-2"]
    mac.run()
    assert mac.open() == ["The Jan 7, 12:30 PM post has a video queued that isn't approved (fmt-types-2)."]
    assert mac.at("12:30")["video_ok"] is False


def test_a_post_missed_in_the_evening_waits_for_the_morning(mac):
    mac.hist = [post("fmt-types-0", "2027-01-06T20:00:00-05:00"), *mac.hist]
    mac.buffer["fmt-types-0-tiktok"] = {"status": "error"}
    mac.run("2027-01-06T23:05:00-05:00")
    assert len(mac.open()) == 1 and mac.texts == []
    mac.run("2027-01-07T08:05:00-05:00")
    assert mac.texts == ["Anatomy Ace: The Jan 6, 8:00 PM post didn't go out on TikTok. Open Conductor and tell the Main tab."]


def test_no_text_at_night_unless_the_post_is_within_two_hours(mac):
    mac.buffer["fmt-types-1-tiktok"] = {"status": "error"}
    mac.buffer["fmt-types-3-tiktok"] = {"status": "error"}
    passes(mac, "2027-01-06T23:00:00-05:00", 8.4)
    assert mac.texts == []
    mac.run("2027-01-07T07:35:00-05:00")
    assert len(mac.texts) == 1 and "9:30 AM post isn't waiting on TikTok" in mac.texts[0]
    mac.run("2027-01-07T08:05:00-05:00")
    assert len(mac.texts) == 2 and "8:00 PM" in mac.texts[1]
    assert len(mac.asks) == 6  # and it stopped asking


def test_wrong_time_wrong_video_wrong_platforms_and_a_deleted_post(mac):
    mac.buffer["fmt-types-1-instagram"] = {"dueAt": "2027-01-07T15:30:00Z"}
    mac.buffer["fmt-types-2-instagram"] = {"video": "https://r2/other.mp4"}
    mac.buffer["fmt-types-3-instagram"] = None
    mac.hist[2]["buffer"]["youtube"] = "y"
    del mac.hist[1]["buffer"]["tiktok"]
    mac.run()
    assert sorted(mac.open()) == sorted([
        "The Jan 7, 9:30 AM post is set to another time on Instagram.", "The Jan 7, 12:30 PM post has another video on Instagram.",
        "The Jan 7, 12:30 PM post isn't queued on TikTok.", "The Jan 7, 8:00 PM post isn't waiting on Instagram any more.",
        "The Jan 7, 8:00 PM post shouldn't be on YouTube."])


def test_a_different_caption_is_noted_but_isnt_a_problem(mac):
    mac.buffer["fmt-types-1-tiktok"] = {"caption_ok": False}
    assert mac.run()["all_well"] and mac.at("09:30")["caption_ok"] is False and mac.at("12:30")["caption_ok"] is True


def test_an_empty_slot_counts_from_eight_the_evening_before(mac):
    mac.hist[1] = post("fmt-types-0", "2027-01-06T20:00:00-05:00")
    assert mac.run("2027-01-06T19:30:00-05:00")["all_well"]
    mac.run("2027-01-06T20:00:00-05:00")
    assert mac.open() == ["Nothing is queued for Jan 7, 12:30 PM."]


def test_a_post_that_didnt_go_out(mac):
    mac.led["fmt-types-1"]["public"] = True
    mac.run()
    mac.buffer["fmt-types-1-instagram"] = {"status": "scheduled", "sentAt": None}
    mac.run("2027-01-07T09:45:00-05:00")
    assert mac.open() == [] and set(mac.at("09:30")["out"]) == {"tiktok"}  # still on its way
    mac.run("2027-01-07T10:35:00-05:00")
    assert mac.texts == ["Anatomy Ace: The Jan 7, 9:30 AM post didn't go out on Instagram. Open Conductor and tell the Main tab."]
    mac.buffer.clear()
    mac.run("2027-01-07T11:05:00-05:00")
    assert mac.data()["all_well"] and set(mac.at("09:30")["out"]) == {"instagram", "tiktok"}


def test_the_short_must_be_up_two_hours_before_and_public_an_hour_after(mac):
    mac.led.clear()
    mac.run("2027-01-07T07:00:00-05:00")
    assert mac.open() == [] and mac.at("09:30")["short_uploaded"] is False
    mac.run("2027-01-07T07:35:00-05:00")
    assert mac.texts and "Short for Jan 7, 9:30 AM hasn't been uploaded" in mac.texts[0]
    mac.led["fmt-types-1"] = {"at": "2027-01-07T09:30:00-05:00", "youtube_id": "yt1", "src": "x"}
    mac.run("2027-01-07T10:00:00-05:00")
    assert mac.open() == []
    mac.run("2027-01-07T10:45:00-05:00")
    assert mac.open() == ["The Jan 7, 9:30 AM YouTube Short didn't go public."]
    del mac.led["fmt-types-1"]["src"]  # uploaded by hand: nobody asked YouTube
    mac.run("2027-01-07T11:15:00-05:00")
    assert mac.open() == []


def test_the_approved_file(mac):
    mac.settings["approved_sha"] = {"fmt-types-2": {"ok": [GOOD]}}
    assert mac.run()["all_well"] and mac.at("12:30")["file_ok"] is True and mac.at("09:30")["file_ok"] is None
    mac.shas["https://r2/2027-01-07-fmt-types-2.mp4"] = OLD
    mac.run()
    assert mac.open() == ["The video file queued for Jan 7, 12:30 PM (fmt-types-2) isn't the approved version."]
    assert mac.restored == [] and mac.swaps == []  # no saved copy named: nothing is touched


def test_the_saved_copy_goes_back_on_the_release_and_into_the_queued_post(mac):
    mac.settings["approved_sha"] = {"fmt-types-2": {"ok": [NEW, GOOD], "fallback": "/saved/2"}}
    mac.release = {"fmt-types-2.mp4": NEW}
    mac.run()
    assert mac.restored == []
    mac.release = {"fmt-types-2.mp4": OLD}
    mac.shas["https://r2/2027-01-07-fmt-types-2.mp4"] = OLD
    mac.busy = True
    mac.run(NIGHT + timedelta(minutes=30))
    assert mac.restored == [("fmt-types-2", "/saved/2", [NEW, GOOD])] and mac.swaps == []  # the daily run goes first
    mac.release, mac.busy = {"fmt-types-2.mp4": GOOD}, False
    mac.run(NIGHT + timedelta(minutes=60))
    mac.run(NIGHT + timedelta(minutes=90))
    assert mac.swaps == ["only=fmt-types-2"] and len(mac.restored) == 1
    mac.shas.clear()
    assert mac.run(NIGHT + timedelta(minutes=105))["all_well"] and mac.texts == []


def test_a_saved_copy_that_isnt_approved_is_never_used(tmp_path, monkeypatch):
    (tmp_path / "v.mp4").write_bytes(b"x")
    monkeypatch.setattr(series, "publish_dir", lambda *a: pytest.fail("published it"))
    with pytest.raises(RuntimeError, match="isn't an approved file"):
        guard.restore("v", tmp_path, [GOOD])


def test_the_saved_copy_goes_back_with_its_caption_data(tmp_path, monkeypatch):
    (tmp_path / "v.mp4").write_bytes(b"x")
    (tmp_path / "v.json").write_text("{}")
    sent = []
    monkeypatch.setattr(series, "publish_dir", lambda name, d: sent.append((name, sorted(p.name for p in d.iterdir()))))
    guard.restore("v", tmp_path, [guard.file_sha(tmp_path / "v.mp4")])
    assert sent == [("formats", ["v.json", "v.mp4"])]


def test_no_answer_is_never_all_well_and_six_hours_of_it_is_a_problem(mac):
    mac.led["fmt-types-1"]["public"] = True
    mac.run("2027-01-07T08:30:00-05:00")
    mac.hist[1] = post("fmt-types-2", "2027-01-07T12:30:00-05:00", url="https://r2/new.mp4")
    mac.ask_fails = SystemExit("GitHub is down")
    passes(mac, "2027-01-07T09:00:00-05:00", 5)
    d = mac.data()
    assert not d["all_well"] and "GitHub is down" in d["error"] and mac.texts == []
    passes(mac, "2027-01-07T14:30:00-05:00", 2)
    assert mac.texts == ["Anatomy Ace: The automatic check of the posts hasn't worked since Jan 7, 8:30 AM. Open Conductor and tell the Main tab."]
    mac.ask_fails = None
    mac.hist.append(post("fmt-types-4", "2027-01-08T09:30:00-05:00"))
    mac.hist.append(post("fmt-types-5", "2027-01-08T12:30:00-05:00"))
    mac.run("2027-01-07T17:00:00-05:00")
    assert mac.data()["all_well"] and "error" not in mac.data()


def test_a_failed_look_doesnt_call_an_open_problem_fixed(mac):
    mac.settings["pins"]["2027-01-07T12:30:00-05:00"] = ["fmt-types-9"]
    mac.run()

    def down():
        raise RuntimeError("no network")
    stock.remote_history = down  # the fixture's monkeypatch restores it
    mac.run(NIGHT + timedelta(minutes=30))
    assert len(mac.open()) == 1


def test_a_text_that_fails_is_tried_again(mac):
    mac.buffer["fmt-types-3-tiktok"], mac.text_fails = {"status": "error"}, True
    mac.run("2027-01-07T18:30:00-05:00")
    mac.text_fails = False
    mac.run("2027-01-07T19:00:00-05:00")
    assert len([t for t in mac.texts if "8:00 PM" in t]) == 1


def test_readings_at_24_and_72_hours_keep_their_real_age_and_cost_no_extra_request(mac, capsys):
    mac.hist = [post("fmt-types-7", "2027-01-04T09:30:00-05:00"), post("fmt-types-8", "2027-01-06T09:30:00-05:00"), *mac.hist]
    mac.led["fmt-types-1"]["public"] = True
    mac.run("2027-01-07T08:00:00-05:00")
    assert mac.readings() == {}
    n = len(mac.asks)
    mac.run("2027-01-07T09:45:00-05:00")
    assert mac.asks[n:] == [["fmt-types-1", "fmt-types-7", "fmt-types-8"]]
    r = mac.readings()
    assert r["fmt-types-8"]["tiktok"]["24h"]["age_hours"] == 24.2 and r["fmt-types-8"]["tiktok"]["24h"]["numbers_age_hours"] == 23.7
    assert r["fmt-types-7"]["instagram"]["72h"]["age_hours"] == 72.2 and r["fmt-types-7"]["instagram"]["72h"]["views"] == 1000
    assert "24h" not in r["fmt-types-7"]["instagram"]  # too late for it: missing, not made up
    guard.status()
    assert "fmt-types-8 tiktok, as it was at 23.7 h (read at 24.2 h): views 1000" in capsys.readouterr().out
    mac.run("2027-01-07T10:15:00-05:00")
    assert len(mac.asks) == n + 1


def test_a_reading_that_never_comes_is_asked_for_three_times(mac):
    mac.hist = [post("fmt-types-8", "2027-01-05T20:00:00-05:00")]
    mac.settings["pins"] = {}
    mac.buffer = {"fmt-types-8-tiktok": {"metrics": {}}}
    passes(mac, "2027-01-06T20:15:00-05:00", 4)
    assert len([a for a in mac.asks if "fmt-types-8" in a]) == 3
    assert set(mac.readings()["fmt-types-8"]) == {"title", "slot", "instagram"}


def test_a_queued_file_is_downloaded_again_only_when_it_changed(monkeypatch):
    head, got = {"v": 'HTTP/2 200\r\nETag: "one"\r\ncontent-length: 5\r\n'}, []
    monkeypatch.setattr(guard.subprocess, "run", lambda *a, **k: type("R", (), {"stdout": head["v"]}))
    monkeypatch.setattr(shorts, "fetch", lambda url, out: got.append(url) or GOOD)
    first = guard.queued_sha("u", {})
    assert guard.queued_sha("u", first) == first and len(got) == 1
    head["v"] = head["v"].replace("one", "two")
    guard.queued_sha("u", first)
    assert len(got) == 2


def test_ask_waits_for_its_own_answer(monkeypatch):
    calls, answers = [], ["not json", json.dumps({"token": "someone else's", "posts": {}})]

    def gh(*a, **k):
        calls.append(a)
        if a[0] == "release":
            return answers.pop(0) if answers else json.dumps({"token": calls[0][-1].removeprefix("token="), "posts": {"p": 1}})
    monkeypatch.setattr(stock, "gh", gh)
    monkeypatch.setattr(guard.time, "sleep", lambda s: None)
    assert guard.ask(["b", "a"]) == {"p": 1} and "only=a,b" in calls[0] and len(calls) == 4


def test_what_github_answers(monkeypatch, tmp_path):
    from anatomy import buffer
    h = [post("fmt-types-1", "2020-01-01T09:30:00-05:00"), post("fmt-types-2", "2099-01-01T09:30:00-05:00", ("tiktok",)),
         post("fmt-types-3", "2099-01-01T12:30:00-05:00", ("tiktok",)), post("fmt-types-4", "2099-01-01T20:00:00-05:00")]
    asked = []

    def read(ids):
        asked.append(ids)
        return {i: None if i == "fmt-types-1-tiktok" else {"status": "sent", "text": "words ", "assets": [{"source": "u"}], "metrics": [{"type": "views", "value": 3}]} for i in ids}

    def question(q):
        if q["id"] == "fmt-types-3":
            raise LookupError("gone")
        return q
    monkeypatch.setattr(buffer, "read_posts", read)
    monkeypatch.setattr(publish, "history", lambda: h)
    monkeypatch.setattr(publish, "queued_question", question)
    monkeypatch.setattr(publish, "caption", lambda q: "words")
    monkeypatch.setattr(publish, "ROOT", tmp_path)
    monkeypatch.setenv("ONLY", "fmt-types-1, fmt-types-2,fmt-types-3")
    monkeypatch.setenv("TOKEN", "t9")
    assert publish.check_posts() == 0 and len(asked) == 1
    d = json.loads((tmp_path / "out" / "post-check.json").read_text())
    assert d["token"] == "t9" and len(d["posts"]) == 4 and d["posts"]["fmt-types-1-tiktok"] is None
    assert d["posts"]["fmt-types-1-instagram"]["metrics"] == {"views": 3} and d["posts"]["fmt-types-1-instagram"]["caption_ok"] is None
    assert d["posts"]["fmt-types-2-tiktok"]["caption_ok"] is True and d["posts"]["fmt-types-3-tiktok"]["caption_ok"] is None


def test_a_deleted_post_doesnt_hide_the_others(monkeypatch):
    from anatomy import buffer

    def gql(q, *a):
        if '"gone"' in q:
            raise buffer.BufferError("Post not found")
        return {f"p{i}": {"status": "sent"} for i in range(q.count("post("))}
    monkeypatch.setattr(buffer, "_gql", gql)
    assert buffer.read_posts(["a", "gone", "b"]) == {"a": {"status": "sent"}, "gone": None, "b": {"status": "sent"}}

    def limited(q, *a):
        raise buffer.BufferError("HTTP 429")
    monkeypatch.setattr(buffer, "_gql", limited)
    with pytest.raises(buffer.BufferError):
        buffer.read_posts(["a", "b"])


def test_the_check_has_its_own_lane_on_github():
    """In the daily workflow's concurrency group a waiting daily run could be cancelled to make room for it."""
    here = publish.ROOT / ".github" / "workflows"
    assert "group: anatomy-check-posts" in (here / "check-posts.yml").read_text() and "group: anatomy-check-posts" not in (here / "daily.yml").read_text()
