"""Instagram allows 5 hashtags, and Buffer's composer counts every "#token" in a caption, numbers included
("Never Mix Them Up Again #3" counted "#3"), so fmt-types-125's trial caption was blocked (Dec 17, 2026)."""
import json
import re

from anatomy import diagnose, series, studio, types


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


def test_a_video_can_carry_its_whole_caption():
    """dd-words-vessels (Dec 23, 2026): the caption is written line by line, so it's used as is (still with no
    "#3"-style numbers and no pronunciation marks)."""
    q = {"id": "dd-x", "kind": "deepdive", "series": "deepdive", "hook": "h", "question": "q?", "why": "w",
         "caption_text": "Line one\n#3 is [Vaso](vˈeɪzoʊ)\n\n#anatomy\n"}
    assert series.caption(q) == "Line one\nNo. 3 is Vaso\n\n#anatomy"


def test_captions_fit_before_a_render_is_spent():
    """Instagram and TikTok allow 2,200 characters. fmt-types-169 rendered for 40 minutes on Dec 23, 2026 and was then
    skipped for a 2,560-character caption, so an unposted video that's too long fails here first."""
    posted = {h["id"] for h in json.loads((series.ROOT / "history.json").read_text())}
    long = {i: len(c) for i, c in _captions() if i not in posted and len(c) > studio.CAPTION_MAX}
    assert not long, long
