"""Nothing posts before its labels were checked, on that very file (anatomy/cleared.py)."""

import json
import subprocess
from datetime import datetime, timezone
from types import SimpleNamespace

import pytest

from anatomy import cleared, stock, studio

NOW = datetime(2030, 1, 1, tzinfo=timezone.utc)
SLOT, LATER = "2030-01-03T12:30:00-05:00", "2030-01-05T12:30:00-05:00"


@pytest.fixture
def mac(tmp_path, monkeypatch):
    m = SimpleNamespace(shas={"fmt-types-1": "a1", "fmt-types-2": "a2", "dd-x": "ax"}, settings={"pins": {}, "approved": []}, sent=[], uploads={},
                        hist=[{"slot": SLOT, "id": "arm-12", "kind": None, "buffer": {"instagram": "p"}}], runs=[], power=True, out=("pass\n", 0),
                        index={"formats": [{"id": "fmt-types-1", "format": "types"}, {"id": "fmt-types-2", "format": "types"}], "deepdive": [{"id": "dd-x"}]})
    monkeypatch.setattr(studio, "HOME", tmp_path)
    monkeypatch.setattr(studio, "LEDGER", tmp_path / "ledger.jsonl")
    monkeypatch.setattr(studio, "LOCK", tmp_path / "lock")
    monkeypatch.setattr(studio, "decisions", lambda: m.settings)
    monkeypatch.setattr(studio, "jobs", lambda: [])
    monkeypatch.setattr(studio, "hit_watch", lambda *a, **k: None)
    monkeypatch.setattr(studio, "hot_series", lambda now: frozenset())
    monkeypatch.setattr(studio, "busy", lambda: None)
    monkeypatch.setattr(studio, "dispatch", lambda pairs: (m.sent.extend(pairs), False)[1])
    monkeypatch.setattr(stock, "remote_history", lambda: m.hist)
    monkeypatch.setattr(stock, "remote_index", lambda n: m.index[n])
    monkeypatch.setattr(stock, "per_day", lambda: {"types": 1, "deepdive": 1})
    monkeypatch.setattr(cleared, "files", lambda: m.shas)
    monkeypatch.setattr(cleared, "power_ok", lambda: m.power)

    def blender(cmd, **k):
        m.runs.append(cmd[3])
        return SimpleNamespace(stdout=m.out[0], stderr="", returncode=m.out[1])
    monkeypatch.setattr(cleared.subprocess, "run", blender)

    def gh(*a, **k):
        if a[1] == "download":
            name = a[a.index("-p") + 1]
            return json.dumps(m.index["formats"] if name == "index.json" else next(v for v in m.index["formats"] if v["id"] == name[:-5]))
        for f in a[a.index("--clobber") + 1:]:
            m.uploads[f.rsplit("/", 1)[1]] = json.loads(open(f).read())
    monkeypatch.setattr(stock, "gh", gh)
    return m


def check(mac, *vids):
    studio.write_json(cleared.path(), {i: {"ok": True, "sha": mac.shas[i], "note": "x"} for i in vids})


def test_an_unchecked_video_never_fills_a_slot_pinned_or_not(mac):
    studio.promote_pass({}, now=NOW)
    mac.settings = {"pins": {SLOT: ["fmt-types-1"]}, "approved": ["fmt-types-1"]}
    studio.promote_pass({}, now=NOW)
    assert mac.sent == []
    check(mac, "fmt-types-2")  # the pinned one still isn't: a checked one takes the slot
    studio.promote_pass({}, now=NOW)
    assert mac.sent == [(SLOT, "fmt-types-2")]
    mac.sent.clear()
    check(mac, "fmt-types-1", "fmt-types-2")
    studio.promote_pass({}, now=NOW)
    assert mac.sent == [(SLOT, "fmt-types-1")]


def test_a_new_render_has_to_be_checked_again(mac):
    check(mac, "fmt-types-1")
    assert cleared.ids() == {"fmt-types-1"}
    mac.shas["fmt-types-1"] = "b1"
    assert cleared.ids() == set()


def test_a_blocked_video_isnt_clear_and_isnt_on_the_list(mac):
    assert cleared.mark("fmt-types-1", False, "the dot is above the notch") == 0
    assert cleared.ids() == set() and [i for _, i in cleared.todo(mac.shas, mac.hist, mac.index, NOW)] == ["dd-x", "fmt-types-2"]
    assert cleared.mark("fmt-types-9", True, "x") == 1


def test_the_list_is_soonest_first_and_skips_what_cant_post(mac):
    mac.index["formats"] += [{"id": "fmt-types-3", "format": "types", "hold": True}, {"id": "fmt-types-4", "format": "types", "hold": True, "hold_why": "unchecked"},
                             {"id": "fmt-myth-1", "format": "myth"}, {"id": "fmt-types-5", "format": "types"}]
    mac.settings = {"pins": {LATER: ["fmt-types-2"]}, "dont_post": ["fmt-types-5"]}
    mac.hist.append({"slot": SLOT, "id": "dd-x", "kind": "deepdive"})
    check(mac, "fmt-types-1")
    assert cleared.todo(mac.shas, mac.hist, mac.index, NOW) == [(SLOT, "dd-x"), (LATER, "fmt-types-2"), (None, "fmt-types-4")]


def test_clearing_lifts_only_the_hold_that_waited_for_the_check(mac):
    mac.index["formats"][0].update(hold=True, hold_why="unchecked")
    mac.index["formats"][1].update(hold=True)
    cleared.mark("fmt-types-2", True, "ok")
    assert mac.uploads == {}
    cleared.mark("fmt-types-1", True, "ok")
    assert mac.uploads["fmt-types-1.json"] == {"id": "fmt-types-1", "format": "types"}
    assert [v.get("hold") for v in mac.uploads["index.json"]] == [None, True]


def test_blender_checks_run_once_per_file_with_enough_power_pinned_first(mac):
    mac.power = False
    cleared.pointer_checks()
    assert mac.runs == []
    mac.power, mac.settings["pins"] = True, {LATER: ["fmt-types-2"]}
    mac.settings["approved"] = ["fmt-types-2"]
    mac.out = ("FAIL fmt-types-2 x\n1 failed\n", 1)
    real = studio.now_utc
    studio.now_utc = lambda: NOW
    try:
        cleared.pointer_checks()
        cleared.pointer_checks()
        assert mac.runs == ["fmt-types-2", "fmt-types-1"]  # the deep dive has no such check
        mac.shas["fmt-types-1"] = "b1"
        cleared.pointer_checks()
        assert mac.runs[2:] == ["fmt-types-1"]
    finally:
        studio.now_utc = real
    assert cleared.report("fmt-types-2").read_text().startswith("a2 ") and cleared.ids() == set()  # a report alone clears nothing


def test_a_video_cleared_by_eye_still_gets_the_blender_check_and_its_flags_come_back(mac, monkeypatch):
    monkeypatch.setattr(studio, "now_utc", lambda: NOW)
    cleared.mark("fmt-types-1", True, "by eye")
    cleared.mark("fmt-types-2", True, "by eye")
    monkeypatch.setattr(studio, "now_utc", lambda: NOW.replace(hour=2))
    cleared.pointer_checks()
    assert sorted(mac.runs) == ["fmt-types-1", "fmt-types-2"] and cleared.look_again(mac.shas) == []
    for i, text in (("fmt-types-1", "FAIL the dot misses"), ("fmt-types-2", "all fine")):
        cleared.report(i).write_text(cleared.report(i).read_text().split("\n")[0] + "\n" + text)
    assert cleared.look_again(mac.shas) == ["fmt-types-1"] and cleared.ids() == {"fmt-types-1", "fmt-types-2"}
    monkeypatch.setattr(studio, "now_utc", lambda: NOW.replace(hour=3))
    cleared.mark("fmt-types-1", True, "read the report: a graze")
    assert cleared.look_again(mac.shas) == []


def test_how_much_power_is_enough(monkeypatch):
    battery = "Now drawing from 'Battery Power'\n -InternalBattery-0\t{}%; discharging"
    assert not cleared.power_ok(battery.format(49)) and cleared.power_ok(battery.format(50))
    ac = "Now drawing from 'AC Power'\n -InternalBattery-0\t{}%; charging"
    assert not cleared.power_ok(ac.format(39)) and cleared.power_ok(ac.format(40))
    assert cleared.power_ok("Now drawing from 'AC Power'")  # a Mac without a battery


def test_a_new_render_is_published_on_hold_until_checked_and_still_counts_as_stock(mac, tmp_path, monkeypatch):
    mp4, meta, seen = tmp_path / "v.mp4", tmp_path / "v.json", []
    mp4.write_bytes(b"x")
    meta.write_text('{"id": "v"}')

    def publish(cmd, **k):
        seen.append(json.loads(open(f"{cmd[-1]}/v.json").read()))
        return SimpleNamespace(stdout="", stderr="", returncode=0)
    monkeypatch.setattr(studio.subprocess, "run", publish)
    job = {"kind": "types", "fact_check": "f", "whisper": "w"}
    assert studio.publish_job(job, mp4, meta) and studio.publish_job({**job, "keep_hold": True}, mp4, meta)
    assert (seen[0]["hold"], seen[0]["hold_why"]) == (True, "unchecked") and "hold_why" not in seen[1] and seen[1]["hold"]
    monkeypatch.undo()
    got = stock.count([], {"formats": [{"id": "a", "format": "types", "hold": True, "hold_why": "unchecked"}, {"id": "b", "format": "types", "hold": True}]})
    assert got["types"]["ready"] == ["a"] and got["types"]["held"] == ["b"]


def test_a_check_that_never_ends_is_reported_once_and_checks_can_be_paused(mac, monkeypatch):
    monkeypatch.setattr(studio, "now_utc", lambda: NOW)
    mac.settings["label_checks_paused_until"] = NOW.replace(minute=59).isoformat()
    cleared.pointer_checks()
    assert mac.runs == []
    mac.settings["label_checks_paused_until"] = NOW.isoformat()
    real, tried, killed = subprocess.run, [], []

    def slow(cmd, **kw):
        if "anatomy.pointer_check" in cmd:
            tried.append(cmd[3])
            raise subprocess.TimeoutExpired(cmd, kw["timeout"])
        if cmd[0] == "pkill":
            return killed.append(cmd)
        return real(cmd, **kw)

    monkeypatch.setattr(subprocess, "run", slow)
    cleared.pointer_checks()
    cleared.pointer_checks()
    assert tried == ["fmt-types-1", "fmt-types-2"] and len(killed) == 2
    assert "didn't run to the end" in cleared.report("fmt-types-1").read_text()


def test_the_look_is_at_full_size_and_asks_for_the_exact_spot(mac, monkeypatch, capsys):
    cmds = []
    monkeypatch.setattr(cleared, "download", lambda vid, folder: "v.mp4")
    monkeypatch.setattr(studio, "ffmpeg", lambda: "ffmpeg")
    monkeypatch.setattr(cleared.subprocess, "run", lambda cmd, **k: cmds.append(cmd))
    assert cleared.main(["zoom", "fmt-types-1", "19.5:700:900", "20:1070:10"]) == 0
    assert [c[c.index("-vf") + 1].split(",")[0] for c in cmds] == ["crop=480:480:460:660", "crop=480:480:600:0"]  # never past an edge
    assert "exact spot" in capsys.readouterr().out
    assert cleared.main(["sheet", "fmt-types-1"]) == 0 and "scale=540" in " ".join(cmds[-1])
    assert "exact spot" in capsys.readouterr().out
