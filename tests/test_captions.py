"""Instagram allows 5 hashtags, and Buffer's composer counts every "#token" in a caption, numbers included
("Never Mix Them Up Again #3" counted "#3"), so fmt-types-125's trial caption was blocked (Dec 17, 2026)."""
import re

from anatomy import diagnose, series, types


def _captions():
    for q in types.items():
        yield q["id"], series.caption(types.info({**q, "music": "x"}, 60))
    for q in diagnose.items():
        yield q["id"], series.caption(diagnose.info({**q, "music": "x"}, 40))


def test_every_caption_has_at_most_5_hashtags_counting_every_hash_token():
    bad = {i: re.findall(r"#\w+", c) for i, c in _captions() if len(re.findall(r"#\w+", c)) > 5}
    assert not bad, bad


def test_no_caption_writes_a_number_as_a_hashtag():
    bad = [i for i, c in _captions() if re.search(r"#\d", c)]
    assert not bad, bad


def test_trial_captions_drop_the_series_line():
    trials = [q for q in types.items() if q.get("trial")]
    assert trials
    for q in trials:
        cap = series.caption(types.info({**q, "music": "x"}, 60))
        assert "Never Mix Them Up" not in cap, q["id"]
    for q in [q for q in diagnose.items() if q.get("trial")]:
        assert diagnose.info({**q, "music": "x"}, 40).get("trial"), q["id"]
