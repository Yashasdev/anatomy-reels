"""config.json "never_post" (rejected videos) and "not_hot" (hits that don't earn sequels), Dec 24, 2026."""

from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

from anatomy import cleared, hits, publish, series, studio

NY = ZoneInfo("America/New_York")
CPR = {"id": "fmt-types-169", "format": "types", "title": "CPR", "goal": "study"}  # not even on hold
TRIAL = {"id": "fmt-types-172", "format": "types", "trial": True, "goal": "study"}
OK = {"id": "fmt-types-71", "format": "types", "title": "ok", "goal": "study"}


def test_the_rejected_and_replaced_videos_are_on_the_list():
    assert {"fmt-types-169", "fmt-types-170"} <= series.never_post()  # the first CPR and thumb videos


def test_the_plan_never_picks_a_rejected_video_or_a_trial_even_when_their_series_is_hot(monkeypatch):
    monkeypatch.setattr(series, "index", lambda name: [CPR, TRIAL, OK])
    at = datetime(2030, 1, 2, 9, 30, tzinfo=NY)
    for hot in ((), ("types",)):
        assert series.next_video("formats", at, [], (), hot)["id"] == "fmt-types-71"
        assert series.next_video("formats", at, ["fmt-types-71"], (), hot) is None


def test_a_rejected_video_stays_out_even_when_pinned_and_approved(monkeypatch):
    slot = "2030-01-03T12:30:00-05:00"
    hist = [{"slot": slot, "id": "arm-12", "day": 1, "buffer": {"instagram": "p"}}]
    idx = {"formats": [CPR, TRIAL, OK], "deepdive": []}
    monkeypatch.setattr(studio.stock, "remote_history", lambda: hist)
    monkeypatch.setattr(studio.stock, "remote_index", lambda n: idx[n])
    monkeypatch.setattr(studio, "decisions", lambda: {"pins": {slot: ["fmt-types-169", "fmt-types-172"]},
                                                      "approved": ["fmt-types-169", "fmt-types-172"]})
    monkeypatch.setattr(studio, "jobs", lambda: [])
    monkeypatch.setattr(studio, "ledger_lines", lambda: [])
    monkeypatch.setattr(studio, "hit_watch", lambda *a, **k: None)
    monkeypatch.setattr(cleared, "ids", lambda: {"fmt-types-169", "fmt-types-172", "fmt-types-71", "dd-lego-vessels"})
    monkeypatch.setattr(studio, "hot_series", lambda now: frozenset({"types"}))
    sent = []
    monkeypatch.setattr(studio, "dispatch", lambda pairs: (sent.extend(pairs), False)[1])
    studio.promote_pass({}, now=datetime(2030, 1, 1, tzinfo=timezone.utc))
    assert sent == [(slot, "fmt-types-71")]


def test_a_promote_by_hand_refuses_a_rejected_video(monkeypatch, tmp_path):
    slot = "2030-01-03T12:30:00-05:00"
    path = tmp_path / "history.json"
    path.write_text('[{"slot": "%s", "id": "arm-12", "day": 1, "buffer": {"instagram": "p"}}]' % slot)
    monkeypatch.setattr(publish, "HISTORY", path)
    monkeypatch.setattr(series, "index", lambda name: [CPR] if name == "formats" else [])
    monkeypatch.setattr(publish, "render", lambda *a: (_ for _ in ()).throw(AssertionError("rendered")))
    assert publish.promote("2030-01-03 12:30=fmt-types-169", datetime(2030, 1, 1, tzinfo=timezone.utc)) == 1
    assert "arm-12" in path.read_text()


def test_a_not_hot_series_is_recorded_but_never_goes_first(monkeypatch):
    hit = {"post": "dd-words-vessels", "kind": "deepdive", "series": "words", "views": 2880, "baseline": 1255,
           "date": "2030-01-01", "until": "2030-01-05"}
    monkeypatch.setattr(hits, "series_of", lambda h: h["series"])
    monkeypatch.setitem(series.CONFIG, "not_hot", {"series": []})
    assert hits.hot("deepdive", date(2030, 1, 2), {"hits": [hit]}) == ("words",)
    monkeypatch.setitem(series.CONFIG, "not_hot", {"series": ["words"]})
    assert hits.hot("deepdive", date(2030, 1, 2), {"hits": [hit]}) == ()
