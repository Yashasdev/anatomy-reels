"""The studio stock check (anatomy/stock.py) and the Mac render queue's rules (anatomy/studio.py)."""

import json
from datetime import datetime, timezone

import pytest

from anatomy import cleared, series, stock, studio


@pytest.fixture(autouse=True)
def no_live_mac_state(tmp_path, monkeypatch):
    """Never read the Mac's live ~/.anatomy-studio (reserved.json, settings.json): a test that passed in CI failed on
    the Mac on Dec 18 because a live reservation note made a trial look like a value video."""
    monkeypatch.setattr(studio, "HOME", tmp_path)
    monkeypatch.setattr(studio, "SETTINGS", tmp_path / "settings.json")

NOW = datetime.fromisoformat("2026-12-01T13:00:00+00:00")  # 8 AM Eastern


def quiz(slot, id_):
    return {"slot": slot, "id": id_, "day": 1, "buffer": {"instagram": "p"}}


def vid(slot, id_, kind="formats", fmt="types"):
    return {"slot": slot, "id": id_, "kind": kind, "format": fmt if kind == "formats" else None, "buffer": {}}


HIST = [
    quiz("2026-11-30T09:30:00-05:00", "leg-08"),                       # posted already
    quiz("2026-12-01T09:30:00-05:00", "spine-10"),                     # 1.5 h away: too close to promote
    vid("2026-12-01T12:30:00-05:00", "fmt-types-17"),
    quiz("2026-12-01T16:00:00-05:00", "hand-09"),
    quiz("2026-12-01T18:00:00-05:00", "arm-12"),
    quiz("2026-12-01T20:00:00-05:00", "skull-12"),
    quiz("2026-12-02T18:00:00-05:00", "leg-09"),
]
INDEXES = {
    "formats": [{"id": "fmt-types-17", "format": "types"}, {"id": "fmt-types-23", "format": "types"},
                {"id": "fmt-types-24", "format": "types", "hold": True}, {"id": "fmt-myth-03", "format": "myth"},
                {"id": "fmt-diagnose-13", "format": "diagnose"}],
    "deepdive": [{"id": "dd-knuckle-crack"}, {"id": "dd-onetake-water", "hold": True}],
}


def test_stock_counts_ready_videos_in_days():
    s = stock.count(HIST, INDEXES, [{"id": "fmt-types-25", "kind": "types", "status": "waiting"}], NOW)
    assert s["types"]["ready"] == ["fmt-types-23"] and s["types"]["held"] == ["fmt-types-24"]
    need = stock.per_day()["types"]  # Types need 3.5 a day from Dec 7, 2026
    assert s["types"]["days"] == round(1 / need, 1) and s["types"]["days_with_renders"] == round(2 / need, 1)
    assert s["types"]["queued_posts"] == ["fmt-types-17"]
    assert s["deepdive"]["ready"] == ["dd-knuckle-crack"] and s["deepdive"]["days"] == round(1 / stock.per_day()["deepdive"], 1)
    assert "myth" not in s  # dropped formats aren't stock
    assert "diagnose" not in s and stock.low(s, 3) == ["types", "deepdive"]  # switched off Dec 30, 2026: never "low"
    # a held video Yashas's rule approved counts
    assert "fmt-types-24" in stock.count(HIST, INDEXES, [], NOW, approved={"fmt-types-24"})["types"]["ready"]


def test_a_format_switched_off_is_a_backup_only(monkeypatch):
    """Diagnose, from Dec 30, 2026: no new jobs, no alert, finished ones only where nothing else is ready."""
    monkeypatch.setitem(stock.CONFIG["studio"], "per_day", {"types": 4.5, "diagnose": 0, "deepdive": 0.5})
    job = {"id": "fmt-diagnose-99", "kind": "diagnose", "commit": "a"}
    assert any("switched off" in b for b in studio.validate(job))
    idx = {"formats": [{"id": "fmt-diagnose-13", "format": "diagnose"}, {"id": "fmt-types-23", "format": "types"}], "deepdive": []}
    vids = studio.promotable(idx, HIST, set(), {}, frozenset({"diagnose"}))  # last even while its series is hot
    assert [v["id"] for v in vids] == ["fmt-types-23", "fmt-diagnose-13"]
    one = [quiz("2026-12-02T20:00:00-05:00", "arm-13")]
    assert studio.pick_slots(vids, one, NOW, {}, False) == [("2026-12-02T20:00:00-05:00", "fmt-types-23")]
    # switched back on, it counts again
    monkeypatch.setitem(stock.CONFIG["studio"], "per_day", {"types": 3.5, "diagnose": 1, "deepdive": 0.5})
    assert "diagnose" in stock.count(HIST, INDEXES, [], NOW)
    assert not any("switched off" in b for b in studio.validate(job))


def test_the_daily_plan_uses_a_backup_format_only_when_the_cycle_is_empty(monkeypatch):
    at = datetime.fromisoformat("2027-01-02T18:00:00-05:00")
    monkeypatch.setitem(series.CONFIG, "formats", {"slots": ["12:30", "16:00"], "from": "2026-11-08", "cycle": ["types"],
                                                   "backup": ["diagnose"]})
    monkeypatch.setitem(series._INDEX, "formats", [{"id": "fmt-diagnose-47", "format": "diagnose"},
                                                   {"id": "fmt-types-75", "format": "types"}])
    assert series.next_video("formats", at, [], ("types",))["id"] == "fmt-types-75"  # even a second Types that day
    assert series.next_video("formats", at, [], (), ("diagnose",))["id"] == "fmt-types-75"  # or while Diagnose is hot
    assert series.next_video("formats", at, ["fmt-types-75"])["id"] == "fmt-diagnose-47"


def test_promotions_fill_quiz_slots_never_studio_ones():
    vids = studio.promotable(INDEXES, HIST, set(), {})
    assert [v["id"] for v in vids] == ["dd-knuckle-crack", "fmt-types-23", "fmt-diagnose-13"]
    pairs = dict((v, s) for s, v in studio.pick_slots(vids, HIST, NOW, {}, deepdive_coming=False))
    assert pairs["dd-knuckle-crack"] == "2026-12-01T18:00:00-05:00"   # deep dives take 18:00 first
    assert pairs["fmt-types-23"] == "2026-12-01T16:00:00-05:00"       # the earliest quiz slot 2+ hours away
    assert pairs["fmt-diagnose-13"] == "2026-12-01T20:00:00-05:00"
    taken = set(pairs.values())
    assert "2026-12-01T12:30:00-05:00" not in taken and "2026-12-01T09:30:00-05:00" not in taken


def test_an_18_00_slot_waits_for_a_deep_dive_that_is_rendering():
    hist = [vid("2026-11-29T16:00:00-05:00", "fmt-types-17"),
            quiz("2026-12-02T18:00:00-05:00", "leg-09"), quiz("2026-12-02T20:00:00-05:00", "arm-13")]
    vids = studio.promotable(INDEXES, hist, set(), {})
    vids = [v for v in vids if v["_fmt"] == "types"]
    assert studio.pick_slots(vids, hist, NOW, {}, deepdive_coming=True) == [("2026-12-02T20:00:00-05:00", "fmt-types-23")]
    assert studio.pick_slots(vids, hist, NOW, {}, deepdive_coming=False) == [("2026-12-02T18:00:00-05:00", "fmt-types-23")]


def test_pending_promotions_are_not_dispatched_twice():
    lines = [{"at": "2026-12-01T12:40:00+00:00", "event": "promote_dispatched", "slot": "2026-12-01T16:00:00-05:00",
              "id": "fmt-types-23"}]
    pending = studio.pending_promotions(lines, HIST, NOW)
    assert pending == {"2026-12-01T16:00:00-05:00": "fmt-types-23"}
    vids = studio.promotable(INDEXES, HIST, set(), pending)
    assert "fmt-types-23" not in [v["id"] for v in vids]
    assert all(s != "2026-12-01T16:00:00-05:00" for s, _ in studio.pick_slots(vids, HIST, NOW, pending, False))
    # after the wait it no longer counts as pending (the pass reports it as missing instead)
    assert studio.pending_promotions(lines, HIST, datetime.fromisoformat("2026-12-01T14:00:00+00:00")) == {}


def test_a_job_needs_passing_fact_and_whisper_reports(tmp_path):
    job = {"id": "fmt-types-23", "kind": "types", "commit": "abc123"}
    assert len(studio.validate(job)) == 2
    for key in ("fact_check", "whisper"):
        p = tmp_path / f"{key}.json"
        p.write_text(json.dumps({"id": "fmt-types-23", "verdict": "pass"}))
        job[key] = str(p)
    assert studio.validate(job) == []
    (tmp_path / "whisper.json").write_text(json.dumps({"id": "fmt-types-23", "verdict": "fix"}))
    assert len(studio.validate(job)) == 1
    assert studio.validate({**job, "kind": "deepdive", "id": "dd-knuckle-crack"})  # deep dives need steps and output


def test_config_has_the_studio_block():
    s = stock.settings()
    assert set(s["per_day"]) == {"types", "diagnose", "deepdive"}
    assert s["alert_below_days"] < s["write_below_days"]


def test_one_experiment_a_day_and_avoided_slots():
    hist = [quiz("2026-12-01T20:00:00-05:00", "arm-12"), quiz("2026-12-02T09:30:00-05:00", "leg-09"),
            quiz("2026-12-02T12:30:00-05:00", "hand-10"), quiz("2026-12-03T09:30:00-05:00", "skull-12"),
            {**quiz("2026-12-03T16:00:00-05:00", "thigh-10"), "notify": "instagram"}]
    idx = {"formats": [{"id": "fmt-types-19", "format": "types", "hold": True, "experiment": {"variable": "A"}},
                       {"id": "fmt-types-20", "format": "types", "hold": True, "experiment": {"variable": "B"}}], "deepdive": []}
    vids = studio.promotable(idx, hist, {"fmt-types-19", "fmt-types-20"}, {})
    pairs = studio.pick_slots(vids, hist, NOW, {}, False, avoid={"2026-12-01T20:00:00-05:00"})
    assert pairs == [("2026-12-02T09:30:00-05:00", "fmt-types-19"), ("2026-12-03T09:30:00-05:00", "fmt-types-20")]
    assert studio.promotable(idx, hist, set(), {}) == []  # held and not approved: never promoted


def test_busy_goes_by_the_program_not_a_prompt_that_mentions_blender():
    ps = """  101 /opt/homebrew/bin/timeout /opt/homebrew/bin/timeout 18000 claude -p Run Blender only through the lock
  102 claude claude -p Low formats. Blender, Remotion or Manim outside anatomy.studio lock
  103 /bin/zsh /bin/zsh -c ~/.venvs/explain/bin/python -m anatomy.studio lock -- python -m anatomy.types stills x y"""
    assert studio.busy(ps) is None
    assert studio.busy(ps + "\n  104 /Applications/Blender.app/Contents/MacOS/Blender /Applications/Blender.app/Contents/MacOS/Blender -b -t 4")
    assert studio.busy("  105 /bin/bash /bin/bash scripts/render_experiments.sh")  # between its videos too
    assert studio.busy("  106 node node /x/node_modules/.bin/remotion render onetake-x out/v.mp4")


def test_a_lock_someone_else_holds_is_left_cleanly(tmp_path, monkeypatch):
    monkeypatch.setattr(studio, "HOME", tmp_path)
    monkeypatch.setattr(studio, "LOCK", tmp_path / "blender.lock")
    with studio.Lock(wait=False) as first:
        assert first is not None
        with studio.Lock(wait=False) as second:  # used to raise "I/O operation on closed file" on the way out
            assert second is None
    with studio.Lock(wait=False) as again:
        assert again is not None


def test_pins_and_the_daily_mix():
    hist = [quiz("2026-12-02T16:00:00-05:00", "leg-09"), quiz("2026-12-03T09:30:00-05:00", "a"),
            quiz("2026-12-03T12:30:00-05:00", "b"), quiz("2026-12-03T16:00:00-05:00", "c"),
            quiz("2026-12-03T18:00:00-05:00", "d"), quiz("2026-12-03T20:00:00-05:00", "e")]
    vids = [{"id": f"fmt-types-{n}", "format": "types", "_fmt": "types"} for n in (40, 41, 33, 38, 39)] + \
           [{"id": "fmt-types-24", "format": "types", "_fmt": "types"}, {"id": "fmt-types-29", "format": "types", "_fmt": "types"},
            {"id": "fmt-types-50", "format": "types", "_fmt": "types", "goal": "study"}]
    study = {"fmt-types-24", "fmt-types-29"}
    for v in vids:
        v["_goal"] = studio.goal_of(v, study)
    state = {"pins": {"2026-12-02T16:00:00-05:00": ["fmt-types-39", "fmt-types-40"]}}
    pinned = studio.pin_pairs(state, vids, hist, NOW, {})
    assert pinned == [("2026-12-02T16:00:00-05:00", "fmt-types-39")]
    rest = [v for v in vids if v["id"] != "fmt-types-39"]
    pairs = studio.pick_slots(rest, hist, NOW, dict((s, i) for s, i in pinned), False,
                              mix={"from": "2026-12-03", "reach": 3, "study": 2})
    on_dec3 = [i for s, i in pairs if s.startswith("2026-12-03")]
    goals = [studio.goal_of(next(v for v in vids if v["id"] == i), study) for i in on_dec3]
    assert goals.count("reach") == 3 and goals.count("study") == 2


def test_approve_after_a_rerender():
    lines = [{"event": "published", "id": "fmt-types-27", "at": "2026-12-01T02:05:00+00:00"}]
    state = {"approve_after": {"fmt-types-27": "2026-12-02T00:00:00+00:00"}}
    assert studio.approved_after(state, lines) == set()
    lines.append({"event": "published", "id": "fmt-types-27", "at": "2026-12-02T09:00:00+00:00"})
    assert studio.approved_after(state, lines) == {"fmt-types-27"}


def test_decisions_survive_a_long_pass(tmp_path, monkeypatch):
    monkeypatch.setattr(studio, "STATE", tmp_path / "state.json")
    monkeypatch.setattr(studio, "SETTINGS", tmp_path / "settings.json")
    old = {"texted": {}, "approved": ["x"]}           # what a pass read when it started
    (tmp_path / "state.json").write_text(json.dumps({"texted": {}, "new_key": 1}))  # changed while it ran
    studio.save_state(old)
    saved = json.loads((tmp_path / "state.json").read_text())
    assert saved["new_key"] == 1 and "approved" not in saved
    (tmp_path / "settings.json").write_text(json.dumps({"approved": ["fmt-types-24"]}))
    assert studio.decisions()["approved"] == ["fmt-types-24"]


def test_only_wins_and_blockers_text(tmp_path, monkeypatch):
    monkeypatch.setattr(studio, "LEDGER", tmp_path / "ledger.jsonl")
    monkeypatch.setattr(studio, "HOME", tmp_path)
    monkeypatch.setenv("STUDIO_NO_TEXT", "1")
    texted = []
    monkeypatch.setattr(studio, "log", lambda m: texted.append(m))
    monkeypatch.setattr(studio, "QUIET", (24, 0))
    state = {}
    studio.alert(state, "stock", "low")
    studio.alert(state, "fail:fmt-types-50", "failed", force=True)
    assert texted == [] and len(studio.ledger_lines()) == 2
    studio.alert(state, "hit:knee", "a hit")
    studio.alert(state, "disk", "full")
    assert len(texted) == 2


def test_external_jobs_wait_while_anatomy_is_short():
    waiting = [{"id": "ball-1", "kind": "external"}, {"id": "fmt-types-50", "kind": "types"}]
    assert studio.next_job(waiting, 1.5)["id"] == "fmt-types-50"
    assert studio.next_job(waiting, 4.0)["id"] == "ball-1"
    assert studio.next_job([waiting[0]], 1.0)["id"] == "ball-1"
    assert studio.validate({"id": "ball-1", "kind": "external", "brand": "ball", "project": "~/x", "steps": [["true"]]}) == []


def test_deep_dives_jump_the_queue_and_refill_early():
    waiting = [{"id": "fmt-types-50", "kind": "types"}, {"id": "dd-onetake-osmosis", "kind": "deepdive"}]
    assert studio.next_job(waiting, 2.0, {"deepdive": 1.0, "types": 4.5})["id"] == "dd-onetake-osmosis"
    assert studio.next_job(waiting, 2.0, {"deepdive": 4.0, "types": 4.5})["id"] == "fmt-types-50"
    s = {"types": {"days_with_renders": 12.0}, "deepdive": {"days_with_renders": 8.0}, "diagnose": {"days_with_renders": 6.0}}
    assert stock.to_write(s) == ["deepdive", "diagnose"]  # every format refills under 10 days from Dec 7


def test_labelout_only_fails_when_a_label_cannot_fit():
    ok = '[Tab 0] LABELOUT 637 "binding site" 87-259 (limit 90-990)'
    bad = '[Tab 0] LABELOUT 12 "a very long label" 80-1000 (limit 90-900)'
    assert not studio.label_out(ok) and studio.label_out(ok + "\n" + bad)


def test_a_shell_loop_that_mentions_blender_is_not_a_render():
    loop = "  17351 /bin/zsh /bin/zsh -c until grep -q 'Blender failed' log; do sleep 30; done"
    assert studio.busy(loop) is None
    assert studio.busy("  105 /bin/bash /bin/bash scripts/render_experiments.sh")


def test_at_most_one_sports_ranking_a_day():
    hist = [quiz(f"2026-12-08T{t}:00-05:00", f"q{i}") for i, t in enumerate(["09:30", "12:30", "16:00", "18:00", "20:00"])]
    vids = [{"id": "fmt-types-55", "title": "Top 5 sports hardest on your knees", "_fmt": "types", "_goal": "reach"},
            {"id": "fmt-types-56", "title": "Top 5 sports that build the strongest bones", "_fmt": "types", "_goal": "reach"},
            {"id": "fmt-types-17", "title": "Every way you can hurt your knee", "_fmt": "types", "_goal": "reach"}]
    pairs = studio.pick_slots(vids, hist, NOW, {}, False, mix={"from": "2026-12-08", "study": 3, "reach": 2, "sports": 1})
    picked = [i for _, i in pairs]
    assert "fmt-types-17" in picked and sum(i in ("fmt-types-55", "fmt-types-56") for i in picked) == 1


def test_deep_dives_every_other_day_from_dec_8(monkeypatch):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from anatomy import series
    tz = ZoneInfo("America/New_York")
    got = [series.series_for(datetime(2026, 12, d, 18, 0, tzinfo=tz)) for d in (7, 8, 9, 10)]
    assert got == ["deepdive", "deepdive", None, "deepdive"]


def test_pins_replace_studio_videos_too():
    hist = [vid("2026-12-09T12:30:00-05:00", "fmt-types-56")]
    vids = [{"id": "fmt-types-58", "_fmt": "types"}]
    assert studio.pin_pairs({"pins": {"2026-12-09T12:30:00-05:00": ["fmt-types-58"]}}, vids, hist, NOW, {}) == \
        [("2026-12-09T12:30:00-05:00", "fmt-types-58")]
    hist = [vid("2026-12-09T12:30:00-05:00", "fmt-types-58")]  # already there: nothing to do
    assert studio.pin_pairs({"pins": {"2026-12-09T12:30:00-05:00": ["fmt-types-58"]}}, vids, hist, NOW, {}) == []


def test_a_second_sports_ranking_in_a_day_is_swapped():
    hist = [{**vid("2026-12-09T12:30:00-05:00", "fmt-types-56"), "title": "Top 5 sports that build the strongest bones"},
            {**vid("2026-12-09T20:00:00-05:00", "fmt-types-78"), "title": "You asked: 6 sports you said we missed", "sports": True}]
    vids = [{"id": "fmt-types-60", "title": "Medial vs lateral", "_fmt": "types"}]
    state = {"mix": {"from": "2026-12-08", "sports": 1}}
    assert studio.sports_cap_pairs(state, vids, hist, NOW, {}, set()) == [("2026-12-09T20:00:00-05:00", "fmt-types-60")]


def test_value_videos_render_and_post_first(monkeypatch):
    monkeypatch.setattr(studio, "decisions", lambda: {"value_ids": ["fmt-types-90"]})
    waiting = [{"id": "fmt-types-80", "kind": "types"}, {"id": "fmt-types-91", "kind": "types", "value": True}]
    assert studio.next_job(waiting, 5.0, {"deepdive": 9.0})["id"] == "fmt-types-91"
    idx = {"formats": [{"id": "fmt-types-80", "format": "types"}, {"id": "fmt-types-90", "format": "types"}], "deepdive": []}
    assert [v["id"] for v in studio.promotable(idx, [], set(), {})] == ["fmt-types-90", "fmt-types-80"]


def test_a_promotion_that_fails_twice_is_not_retried():
    d = lambda h: {"at": f"2026-12-01T{h}:00:00+00:00", "event": "promote_dispatched", "slot": "S", "id": "fmt-types-77"}
    assert studio.gave_up_pairs([d("08")], [], NOW) == set()
    assert studio.gave_up_pairs([d("08"), d("10")], [], NOW) == {("S", "fmt-types-77")}
    assert studio.gave_up_pairs([d("08"), d("10")], [{"slot": "S", "id": "fmt-types-77"}], NOW) == set()


def test_value_order_sets_render_and_post_order(monkeypatch):
    monkeypatch.setattr(studio, "decisions", lambda: {"value_order": ["fmt-types-105", "fmt-types-103"]})
    waiting = [{"id": f"fmt-types-{n}", "kind": "types", "value": True} for n in (103, 104, 105)]
    assert studio.next_job(waiting, 5.0, {"deepdive": 9.0})["id"] == "fmt-types-105"
    idx = {"formats": [{"id": f"fmt-types-{n}", "format": "types", "value": True} for n in (103, 104, 105)], "deepdive": []}
    assert [v["id"] for v in studio.promotable(idx, [], set(), {})] == ["fmt-types-105", "fmt-types-103", "fmt-types-104"]


def test_trial_reels_never_take_a_slot_or_count_as_stock(monkeypatch):
    from anatomy import series
    idx = {"formats": [{"id": "fmt-types-114", "format": "types", "trial": True, "trial_of": "fmt-types-08"},
                       {"id": "fmt-types-60", "format": "types"}], "deepdive": []}
    assert [v["id"] for v in studio.promotable(idx, [], {"fmt-types-114"}, {})] == ["fmt-types-60"]
    assert stock.count([], idx, [], NOW, approved={"fmt-types-114"})["types"]["ready"] == ["fmt-types-60"]
    monkeypatch.setattr(series, "index", lambda name: idx["formats"] if name == "formats" else [])
    assert series.left("formats", []) == {"types": 1}


def test_no_quiz_is_left_while_studio_videos_are_ready():
    hist = [quiz("2026-12-16T20:00:00-05:00", "arm-12"), vid("2026-12-16T16:00:00-05:00", "fmt-types-49")]
    vids = [{"id": "fmt-types-59", "_fmt": "types", "_goal": "study"}]
    # the mix allows no more study videos that day, but a quiz must still be replaced
    assert studio.pick_slots(vids, hist, NOW, {}, False, mix={"from": "2026-12-01", "study": 1, "reach": 2},
                             goals={"fmt-types-49": "study"}) == []
    assert studio.quiz_fallback(vids, hist, NOW, set()) == [("2026-12-16T20:00:00-05:00", "fmt-types-59")]
    assert studio.quiz_fallback(vids, hist, NOW, {"2026-12-16T20:00:00-05:00"}) == []


def test_render_order_lets_later_jobs_jump_ahead(monkeypatch):
    monkeypatch.setattr(studio, "decisions", lambda: {"render_order": ["fmt-types-133", "fmt-types-128"]})
    waiting = [{"id": "fmt-types-128", "kind": "types"}, {"id": "fmt-types-130", "kind": "types"},
               {"id": "fmt-types-133", "kind": "types"}]
    assert studio.next_job(waiting, 5.0, {"deepdive": 9.0})["id"] == "fmt-types-133"
    assert studio.next_job(waiting[:2], 5.0, {"deepdive": 9.0})["id"] == "fmt-types-128"
    value = {"id": "fmt-types-134", "kind": "types", "value": True}
    assert studio.next_job([value, *waiting], 5.0, {"deepdive": 9.0})["id"] == "fmt-types-133"  # the list beats value videos


def test_the_3_a_day_test_is_one_switch(monkeypatch):
    from datetime import datetime
    from zoneinfo import ZoneInfo
    from anatomy import publish
    tz = ZoneInfo("America/New_York")
    on = {"enabled": True, "from": "2026-12-22", "until": "2026-12-30", "instagram_slots": ["09:30", "12:30", "20:00"],
          "goals": {"09:30": "study", "12:30": "study", "20:00": "sports"}}
    for cfg in (publish.CONFIG, studio.CONFIG):
        monkeypatch.setitem(cfg, "test_3_a_day_sports", on)
    hist = [quiz("2026-12-22T20:00:00-05:00", "foot-01")]
    vids = [{"id": "a", "_fmt": "types", "_goal": "reach", "title": "Every way you can hurt your knee"},
            {"id": "b", "_fmt": "types", "_goal": "study", "sports": True, "title": "Guess the sport from the injury"}]
    assert studio.quiz_fallback(vids, hist, NOW, set()) == [("2026-12-22T20:00:00-05:00", "b")]
    assert "instagram" not in publish.platforms_for(datetime(2026, 12, 23, 16, 0, tzinfo=tz))
    assert "tiktok" in publish.platforms_for(datetime(2026, 12, 23, 16, 0, tzinfo=tz))
    assert "instagram" in publish.platforms_for(datetime(2026, 12, 31, 16, 0, tzinfo=tz))
    for cfg in (publish.CONFIG, studio.CONFIG):  # switched off: everything is as before the test
        monkeypatch.setitem(cfg, "test_3_a_day_sports", {**on, "enabled": False})
    assert "instagram" in publish.platforms_for(datetime(2026, 12, 23, 16, 0, tzinfo=tz))
    assert studio.slot_goal("2026-12-22T20:00:00-05:00") is None


def test_a_reach_slot_takes_injury_and_sports_videos_but_not_study_ones(monkeypatch):
    monkeypatch.setitem(studio.CONFIG, "test_3_a_day_sports", {"enabled": True, "from": "2030-01-01",
                                                               "until": "2030-02-28", "goals": {"20:00": "reach"}})
    h = {"slot": "2030-01-03T20:00:00-05:00"}
    assert studio.goal_fits(h, {"id": "a", "_goal": "reach", "title": "6 ways you can break your arm"})
    assert studio.goal_fits(h, {"id": "b", "_goal": "study", "sports": True, "title": "Guess the sport"})
    assert not studio.goal_fits(h, {"id": "c", "_goal": "study", "title": "Talus vs calcaneus"})


def test_a_pin_never_posts_a_video_under_review_and_its_slot_gets_a_study_video(monkeypatch):
    """Dec 23, 2026: Build a heart 157 was pinned to Dec 26 12:30 (a study slot in the 3-a-day test), then rejected."""
    monkeypatch.setattr(studio, "jobs", lambda: [{"id": "fmt-types-157", "kind": "types", "status": "done",
                                                  "keep_hold": True}])
    monkeypatch.setitem(studio.series.CONFIG, "never_post", {})  # the live list is tested in test_never_post.py
    state = {"approved": ["fmt-types-156"], "yashas_reviews": ["fmt-types-157", "fmt-types-50"]}
    review = studio.under_review(state, set(state["approved"]))
    assert review == {"fmt-types-157", "fmt-types-50"}
    assert studio.under_review({**state, "approved": ["fmt-types-50"]}, {"fmt-types-50"}) == {"fmt-types-157"}
    slot = "2030-01-03T12:30:00-05:00"
    monkeypatch.setitem(studio.CONFIG, "test_3_a_day_sports", {"enabled": True, "from": "2030-01-01",
                                                               "until": "2030-01-09",
                                                               "goals": {"09:30": "study", "12:30": "study",
                                                                         "20:00": "sports"}})
    left = [{"id": "fmt-types-70", "_goal": "reach"}, {"id": "fmt-types-140", "_goal": "study", "sports": True},
            {"id": "fmt-types-71", "_goal": "study"}]
    goals = {"fmt-types-60": "reach", "fmt-types-61": "study"}
    now = datetime(2030, 1, 1, tzinfo=timezone.utc)
    # the plan put a reach video in the dead pin's study slot: swapped for a study one
    hist = [vid(slot, "fmt-types-60")]
    assert studio.dead_pin_pairs({slot}, left, hist, now, set(), goals, review) == [(slot, "fmt-types-71")]
    # it already holds a study video: left alone
    assert studio.dead_pin_pairs({slot}, left, [vid(slot, "fmt-types-61")], now, set(), goals, review) == []
    # a quiz there, and no study video ready: any studio video beats the quiz (a sports one tagged study isn't study)
    assert studio.dead_pin_pairs({slot}, left[:1], [quiz(slot, "arm-12")], now, set(), goals, review) == \
        [(slot, "fmt-types-70")]
    # the rejected video itself landed there: swapped out
    assert studio.dead_pin_pairs({slot}, left, [vid(slot, "fmt-types-157")], now, set(), goals, review) == \
        [(slot, "fmt-types-71")]


def test_a_pinned_video_that_landed_is_never_swapped_back_out(monkeypatch):
    """Once a pin's video is in its slot it counts as used, so the pin looked dead and dead_pin_pairs could swap it
    for a better-fitting one (Dec 23, 2026: the LEGO video pinned to 12:30). A landed pin is done, not dead."""
    slot = "2030-01-03T12:30:00-05:00"
    hist = [{**vid(slot, "dd-lego-vessels", kind="deepdive"), "buffer": {"instagram": "p"}},
            quiz("2030-01-03T20:00:00-05:00", "arm-12")]
    idx = {"formats": [{"id": "fmt-types-71", "format": "types", "goal": "study"}],
           "deepdive": [{"id": "dd-lego-vessels", "goal": "reach"}]}
    monkeypatch.setattr(studio.stock, "remote_history", lambda: hist)
    monkeypatch.setattr(studio.stock, "remote_index", lambda n: idx.get(n, []))
    monkeypatch.setattr(studio, "decisions", lambda: {"pins": {slot: ["dd-lego-vessels"]}, "approved": []})
    monkeypatch.setattr(studio, "jobs", lambda: [])
    monkeypatch.setattr(studio, "ledger_lines", lambda: [])
    monkeypatch.setattr(studio, "hit_watch", lambda *a, **k: None)
    monkeypatch.setattr(cleared, "ids", lambda: {"fmt-types-169", "fmt-types-172", "fmt-types-71", "dd-lego-vessels"})
    monkeypatch.setattr(studio, "hot_series", lambda now: {})
    monkeypatch.setattr(studio, "ledger", lambda *a, **k: None)
    monkeypatch.setattr(studio, "alert", lambda *a, **k: None)
    monkeypatch.setitem(studio.CONFIG, "test_3_a_day_sports", {"enabled": True, "from": "2030-01-01",
                                                               "until": "2030-01-09", "goals": {"12:30": "study"}})
    sent = []
    monkeypatch.setattr(studio, "dispatch", lambda pairs: (sent.extend(pairs), False)[1])
    studio.promote_pass({}, now=datetime(2030, 1, 1, tzinfo=timezone.utc))
    assert slot not in {s for s, _ in sent}, sent


def test_a_render_waits_for_enough_power(monkeypatch):
    """Dec 31, 2026: the Mac was unplugged at 21% with a job waiting; the queue would have run it flat."""
    def at(unplugged, level):
        monkeypatch.setattr(studio, "on_battery", lambda: unplugged)
        monkeypatch.setattr(studio, "charge", lambda: level)
        return bool(studio.power_wait()), bool(studio.power_wait(running=True))
    assert [at(True, n) for n in (60, 59, 40, 39)] == [(False, False), (True, False), (True, False), (True, True)]
    assert [at(False, n) for n in (40, 39, 2)] == [(False, False), (True, False), (True, False)]  # plugged in: never pauses
    assert at(False, None) == (False, False)  # no battery at all


def test_a_low_battery_pauses_a_running_render_and_lets_the_mac_sleep(monkeypatch, tmp_path):
    calls, waits = [], iter(["on battery at 39%", None])

    class P:
        pid, returncode, n = 7, 0, 0

        def __init__(self, cmd, **k):
            self.name = cmd[0]
            calls.append(f"start {self.name}")

        def poll(self):
            self.n += 1
            return None if self.n <= 2 else 0

        def terminate(self):
            calls.append(f"end {self.name}")

        def wait(self, timeout=None):
            return 0
    monkeypatch.setattr(studio.subprocess, "Popen", P)
    monkeypatch.setattr(studio.os, "killpg", lambda pid, sig: calls.append(sig.name))
    monkeypatch.setattr(studio.time, "sleep", lambda s: None)
    monkeypatch.setattr(studio, "power_wait", lambda running=False: next(waits))
    assert studio.run_paused_on_battery(["render"], tmp_path, {}, None) == 0
    assert calls == ["start render", "start caffeinate", "SIGSTOP", "end caffeinate", "SIGCONT", "start caffeinate"]
