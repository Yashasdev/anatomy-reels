"""The "types" format (anatomy/types.py, banks/types/): every type is one Blender can draw, lines fit on screen, and
the published fracture video still renders to exactly what it did."""

import hashlib
import inspect
import math
import json
import re
import sys
from pathlib import Path

import numpy as np
import PIL
import pytest
from PIL import Image, ImageDraw

from anatomy import make, pointer_check, publish, series, types

ROOT = Path(__file__).resolve().parent.parent
BUILT = set(re.findall(r'"(\w+)": \w+', re.search(r"BUILDERS = \{(.*?)\}", (ROOT / "render" / "fracture_scene.py")
                                                             .read_text(), re.S).group(1)))
REMAKE_BUILT = set(re.findall(r'"(\w+)": \w+', re.search(r"BUILDERS = \{(.*?)\}", (ROOT / "render" / "fracture_remake_scene.py")
                                                                  .read_text(), re.S).group(1)))
PARTS = json.loads((ROOT / "assets" / "models" / "parts.json").read_text())
PARTS.update({f"{m}@world": p for m, p in list(PARTS.items())})  # "abdomen@world": the same parts, placed by their own transforms
ITEMS = types.items()
FRACTURE = next(q for q in ITEMS if q["id"] == "fmt-types-01")
PARTS_ITEMS = [q for q in ITEMS if q.get("scene") == "parts"]
CELL_TYPES = re.search(r"CELL_TYPES = (\{.*?\})", (ROOT / "render" / "types_scene.py").read_text()).group(1)
LONGBONE = list(eval(re.search(r"DP_BONE_PARTS = (\(.*?\))", (ROOT / "render" / "types_scene.py").read_text(), re.S).group(1)))  # noqa: S307
PARTS["longbone"] = LONGBONE  # Dec 22 (fmt-types-158): no atlas file, render/types_scene.py's "deep" block builds them
SKIN = [n for layer in ("Epidermis", "Dermis", "Fat", "Muscle", "Bone") for n in (layer, layer + " burn")] + ["Nerve", "Gland"] + \
    [n for k in ("Hair", "Follicle", "Artery", "Vein") for n in (k, k + " burn")]
CELLS = [f"{t} {k}{m}" for t, marks in eval(CELL_TYPES).items() for k in range(1, 5)  # noqa: S307
         for m in [""] + [" " + x for x in marks.split()]]
# the joined skeleton (fmt-types-12 on): the bones of these models, right-side parts mirrored to make the left
SKELETON_MODELS = eval(re.search(r"SKELETON = (\(.*?\))", (ROOT / "render" / "types_scene.py").read_text()).group(1))  # noqa: S307
SKELETON = {n for m in SKELETON_MODELS for n in PARTS[m]
            if not any(w in n.lower() for w in ("muscle", "ligament", "tendon", "menisc", "labrum", "tensor"))}
SKELETON |= {n[:-2] + ".l" for n in SKELETON if n.endswith(".r")}
d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
Vector3 = lambda v: len(v) == 3 and any(v)  # noqa: E731  a direction: three numbers, not all zero


def is_story(q: dict) -> bool:
    """A one-shot story (Dec 17, fmt-types-105 and 106): a type whose show has any of types.STORY_KEYS."""
    return any(k in t.get("show", {}) for t in q["types"] for k in types.STORY_KEYS)


@pytest.mark.parametrize("q", ITEMS, ids=[q["id"] for q in ITEMS])
def test_item(q):
    names = [t["name"] for t in q["types"]]
    assert len(set(names)) == len(names), "each type once"
    if q.get("scene") == "remake":
        assert set(names) <= REMAKE_BUILT, "a type the remake's script builds"
    elif q.get("scene") not in types.PARTS_LIKE:
        assert set(names) <= BUILT, "a type the fracture script builds"
    assert set(q["flash"]) <= set(names) | set(q.get("hook_shows", {})) and 4 <= len(q["flash"]) <= 6 or \
        q["id"] == "fmt-types-12" and len(q["flash"]) == 3 or \
        q["id"] == "fmt-types-155" and q["flash"] == ["h_football"] and q.get("flash_single") or \
        q["id"] in ("fmt-types-188", "fmt-types-191") and len(q["flash"]) == 2 or \
        q.get("flash_single") and len(q["flash"]) == 1 and q["flash"][0] in names or \
        q.get("flash_single") and len(q["flash"]) == 1 and q.get("hook_shows", {}).get(q["flash"][0], {}).get("own")  # one shot (fmt-types-15, 172)
    assert len(names) <= 11, "the closing chart has 11 places (rows of 4, 4 and 3)"
    story = is_story(q)  # a one-shot story (Dec 17): one type, no count to name, no yellow name to say first
    counted = [t for t in q["types"] if not t.get("show", {}).get("no_cell")]  # (a "no_cell" payoff step isn't one of them)
    assert story or str(len(counted)) in q["title"]
    if not q.get("skip_intro"):  # "skip_intro" items open straight on the hook: no intro line to name the count
        assert str(len(names)) in q["intro"]
    for t in q["types"]:
        assert story or types.shown(t["lines"][0]).split(".")[0].split(",")[0].upper().startswith(t["label"].split()[0]), \
            "say the name first"
        for label in (t["label"], t.get("label2", "")):  # parts items' labels are placed inside x 120-960 (840 wide)
            lp = t.get("label_place")  # (187's "1/3 GLUTEUS MAXIMUS", 527 px: wider, but its fixed place at x 150, running
            # right, still ends inside the safe area's x 960)
            assert d.textlength(label, font=types.LABEL(70)) < (490 if q.get("scene") in types.PARTS_LIKE else 400) or \
                q.get("scene") in types.PARTS_LIKE and lp and lp[1] > 0 and \
                lp[0][0] + d.textlength(label, font=types.LABEL(74)) + 34 <= 960  # (490: 183's "4/4 SUBSCAPULARIS", 482 px, fits the 840 easily)
        if t.get("label2"):  # a pair: its second line names the second term, and starts its moves' "keys2"
            assert types.shown(t["lines"][t.get("switch_line", 1)]).upper().startswith(t["label2"].split()[0])
    for line in q["script"]:
        rows = 4 if line == q["hook"] and q.get("series_tag") else 3  # a series hook names the series first
        assert len(types.wrap(d, types.shown(line), types.CAPTION(52), types.CAPTION_W)) <= rows, line
        assert not set("*[]()") & set(types.shown(line)), "markup must be well formed"
    assert len(q["hashtags"]) <= 5 and q["sources"]
    assert q["send"].startswith("Send this to")
    if q.get("credit_card"):  # the follower series ends on how to design the next one, the card on screen
        card = q["credit_card"]
        assert card["handle"].startswith("@") and "comment" in types.shown(q["outro"][card["from_line"]]).lower()
    elif story:  # Dec 17 (Yashas): a story ends on ONE line, its call to action or comment question
        assert len(q["outro"]) == 1
    else:
        assert types.shown(q["outro"][-1]).startswith("Send this to")
    assert re.fullmatch(r"fmt-types-\d{2,3}", q["id"])  # ids passed 99 on Dec 12
    assert set(q.get("flash_mystery", [])) <= set(q["flash"])
    if "?" in types.shown(q["hook"]) or "guess" in q["hook"].lower():  # a hook that asks never shows the answer
        assert q.get("flash_mystery"), "name the asked-about type in flash_mystery so the montage shows '?'"


MACRO_EYE = {"Sclera", "Cornea", "Iris", "Iris back", "Lens", "Inside"}  # render/types_scene.py's mx_eye


def macro_built(show: dict) -> set:
    """The objects a show's "macro" block (Dec 21, fmt-types-144) draws by itself, so a note or clear_parts may name them."""
    mc = show.get("macro") or {}
    return (MACRO_EYE if mc.get("eye") else set()) | ({"Lashes"} if mc.get("lashes") else set()) | \
        ({"Face skin"} if mc.get("face") else set()) | \
        {x["name"] for k in ("lumens", "drops", "bumps", "menisci") for x in mc.get(k, [])} | deep_built(show)


def deep_built(show: dict) -> set:
    """The objects a show's "deep" block (Dec 22, fmt-types-158 and 159) draws: the long bone's parts, the ACL's fibres
    and the graft."""
    dp = show.get("deep") or {}
    return (set(LONGBONE) if dp.get("bone") else set()) | ({"ACL fibres"} if dp.get("acl") else set()) | \
        ({"PCL fibres"} if dp.get("pcl") else set()) | \
        ({"Graft"} if (dp.get("acl") or {}).get("graft") else set())


def story_shows(q: dict) -> dict:
    """A story item's shows as the scene gets them (types.timed), with each line voiced at about 0.3 s a word."""
    if not is_story(q):
        return {}
    lines = [(Path("x"), 0.3 + 0.3 * len(types.shown(x).split())) for x in q["script"]]
    segs, cues, length = types.plan(q, lines)
    _, spec = types.scene_for(q, segs, int(round(length * types.FPS)), Path("/tmp/x"), 1080, 1920, 32, cues, lines)
    return spec["shows"]


def points(show: dict):
    """Every point spec in a show block."""
    for key in ("pin", "focus"):
        if key in show:
            yield show[key]
    for mv in show.get("moves", []):
        yield mv["pivot"]
    for b in show.get("bands", []) + show.get("spans", []):
        yield b["from"]
        yield b["to"]
    for t in show.get("tears", []):
        yield t["at"]
    for p in show.get("props", []):
        yield p["from"]
        yield p["to"]
    for c in show.get("cuts", []):
        for pl in c["planes"]:
            yield pl["at"]
            if pl.get("only"):
                yield pl["only"]
        for p in c.get("pieces", []):
            yield p["near"]
    for b in show.get("blobs", []):
        yield b["at"]
    for a in show.get("arrows", []):  # force arrows (fmt-types-55 on)
        yield a["to"]


@pytest.mark.parametrize("q", PARTS_ITEMS, ids=[q["id"] for q in PARTS_ITEMS])
def test_parts_items_name_real_parts(q):
    """Every part a show uses is in its model (assets/models/parts.json) or is one of its own straps."""
    for t in q["types"]:
        s = t["show"]
        model = {"cells": CELLS, "skeleton": SKELETON, "skin": SKIN, "longbone": LONGBONE}.get(s["model"]) or PARTS[s["model"]]  # built in the scene
        assert s["model"] in ("cells", "skeleton", "skin", "longbone") or (ROOT / "assets" / "models" / f"{s['model'].removesuffix('@world')}.blend").exists()
        parts = set(s.get("parts") or model)
        assert parts <= set(model), t["name"]
        bands = {b["name"] for b in s.get("bands", [])} | {b["name"] for b in s.get("blobs", [])}
        bands |= {p["name"] for p in s.get("props", [])} | {p["name"] for c in s.get("cuts", []) for p in c["pieces"] if p.get("name")}
        known = parts | bands | ({"Floor shadow"} if s.get("floor") else set())  # (the root keys block's contact shadow)
        for key in ("smooth", "lit", "hurt", "ghost", "chart_hide"):
            assert set(s.get(key, [])) <= known, (t["name"], key)
        for x in s.get("tint", []):
            assert set(x["parts"]) <= known and len(x["to"]) == 3, (t["name"], "tint")
        for x in s.get("props", []):
            assert x["shape"] in ("rod", "plate", "tube") + types.SURGERY_SHAPES
            assert x.get("kind", "metal") in ("metal", "cast", "cartilage", "ligament", "epidermis", "flesh", "bone") + types.SURGERY_KINDS
            assert_surgery_keys(x, t["name"])
        if "ghost_tint" in s:  # the surgery block's dark X-ray bone (Dec 17, fmt-types-104): a 0-1 colour on ghost parts
            assert s.get("ghost") and len(s["ghost_tint"]) == 3 and all(0 <= c <= 1 for c in s["ghost_tint"]), t["name"]
        for x in s.get("cuts", []):
            assert x["part"] in parts and x["planes"]
        timed = story_shows(q).get(t["name"], s)  # a story's "L3"-style times, in seconds (estimated lines)
        for mv, mt in zip(s.get("moves", []), timed.get("moves", [])):
            assert set(mv["parts"]) <= parts and all(len(k) in (4, 7) for k in mv["keys"])
            assert [k[0] for k in mt["keys"]] == sorted(k[0] for k in mt["keys"]), "keys in time order"
        for x in s.get("spans", []):
            assert x["part"] in parts
        assert set(s.get("fill", {}).get("parts", [])) <= parts, t["name"]
        assert not set(s.get("fill", {}).get("parts", [])) & (set(s.get("lit", [])) | set(s.get("hurt", []))), \
            "a filling bone has its own gold; it isn't lit or hurt too"
        for a in s.get("arrows", []):
            assert sorted(a["at"]) == a["at"] and Vector3(a["dir"]), t["name"]
        for x in s.get("tears", []):  # a drawn strap can tear too (fmt-types-10's ankle ligaments)
            assert x["part"] in known
        organ = s.get("organ", {})
        built = {lp["name"] for lp in organ.get("lumps", [])}  # objects the organ block builds (fmt-types-50 on)
        for p in points(s):
            if "xyz" in p:
                continue
            if "obj" in p:
                assert p["obj"] in built, (t["name"], p)
                continue
            assert p.get("part", p.get("fit")) in known and len(p["at"]) == 3 and all(0 <= f <= 1 for f in p["at"])
        assert t.get("sound", "thud") in ("pop", "thud", "snap", "none")
        # fits under its picture: 270 (3 across), or a 2-across chart's narrowest cell less 16 (CI fonts are wider)
        # (a "no_cell" step has no cell: fmt-types-183's "all 4" payoff)
        room = max(270, min(c[2] for c in types.cells(sum(not x.get("show", {}).get("no_cell") for x in q["types"]), 0, 78,
                                                       rows=q.get("chart_rows"))) - 16)
        for j, row in enumerate([] if t.get("show", {}).get("no_cell") else t.get("chart") or [t["label"].title()]):
            for part in row.split("\n"):  # (a "chart_lead" headline may break in two)
                assert d.textlength(part, font=types.BOLD(30) if j == 0 else types.CAPTION(23)) < room, row
    assert q["credit"] == ("3D red blood cells: made in Blender for Anatomy Ace" if s["model"] == "cells"
                           else "3D skin layers: made in Blender for Anatomy Ace" if s["model"] == "skin"
                           else "3D bone: made in Blender for Anatomy Ace" if s["model"] == "longbone"
                           else "3D model: Z-Anatomy / BodyParts3D (CC BY-SA 4.0)")


def test_parts_items_use_the_generic_scene_and_the_fracture_keeps_its_own():
    script, spec = types.scene_for(FRACTURE, [], 10, Path("/tmp/x"), 1080, 1920, 32)
    assert script.name == "fracture_scene.py"
    assert spec == {"root": str(ROOT), "out": "/tmp/x", "fps": 30, "width": 1080, "height": 1920, "samples": 32,
                    "frames": 10, "timeline": []}, "exactly the spec the published video was rendered with"
    for q in PARTS_ITEMS:
        script, spec = types.scene_for(q, [], 10, Path("/tmp/x"), 1080, 1920, 32)
        assert script.name == "types_scene.py" and list(spec["shows"]) == [t["name"] for t in q["types"]] + list(q.get("hook_shows", {}))


def test_the_fracture_video_is_unchanged():
    """Golden values from before the engine was generalized (Nov 11, 2026): its timeline, its Blender script and
    the 2D layer drawn over it. If one of these changes, the published fracture video would no longer rebuild."""
    lines = [(Path("x"), 1.0 + 0.137 * (i % 7)) for i in range(len(FRACTURE["script"]))]
    segs, cues, length = types.plan(FRACTURE, lines)
    assert hashlib.sha256(json.dumps([segs, cues, length]).encode()).hexdigest() == \
        "2786b1a5732effe0f558ec3ddc3b90423fe5ceb60bb6ff1522d323e0ef7c3954"
    assert hashlib.sha256((ROOT / "render" / "fracture_scene.py").read_bytes()).hexdigest() == \
        "d3dd3dec43a10f80fbeea2dcf1be538029d22c0b3d5fc0a48e760663ce665e9c"
    s = 0.5
    img = types.studio(540, 960, True)
    types.callout(img, (300, 700), "TRANSVERSE", 0.5, 1.0, s)
    types.caption(img, "Transverse. A straight break, right across the bone.", s)
    types.watermark(img, s)
    types.small_label(img, (200, 400), "OBLIQUE", s)
    # The 2D layer is checked where the videos are made: on the Mac. Text pixels differ between FreeType builds (CI's
    # Linux Pillow 13 gave two different hashes on Nov 14, 2026 with the same code), so CI checks everything else.
    if sys.platform == "darwin":
        golden = {"12": "af1cca278d84f6674b2fecd66833ed2e2c0bbfb79c773cff064bf67084d240cb"}
        major = PIL.__version__.split(".")[0]
        assert major in golden, f"no golden 2D layer for Pillow {PIL.__version__}: add one after checking a frame by eye"
        assert hashlib.sha256(img.tobytes()).hexdigest() == golden[major]
    assert hashlib.sha256(types.snap(3).tobytes()).hexdigest() == \
        "04672fe431fa9505760730903b9be5aee3b99fbe7d0953e3de5fe52c37ca7cc0"
    assert hashlib.sha256(types.whoosh().tobytes()).hexdigest() == \
        "d9c47636b31d4bec3344369b77b3d313bf18becb305a0c7f13e4d9e502eec636"


@pytest.mark.parametrize("q", PARTS_ITEMS, ids=[q["id"] for q in PARTS_ITEMS])
def test_the_chart_rows_stay_clear_of_the_closing_caption(q):
    """fmt-types-91 (Dec 11): its bottom chart row had four small lines under the name, and the closing caption was
    drawn over the last two. A cell holds its name and one or two lines; a chart with more sets "chart_bottom"
    lower, and the bottom row's last line must still end above the three caption rows."""
    rows = [t.get("chart") or [t["label"].title()] for t in q["types"]]
    assert max(len(r) for r in rows) <= 5, "a chart cell holds its name and at most four small lines"
    if q.get("chart_lead"):
        return  # its own layout: test_chart_lead_is_opt_in_and_reads_as_a_study_sheet
    bottom = types.CREDIT_TOP if q.get("credit_card") else q.get("chart_bottom", types.CHART_BOTTOM)
    assert types.CHART_TOP + 500 <= bottom <= types.CHART_BOTTOM
    cells = types.cells(len(rows), 0 if bottom == types.CHART_BOTTOM else bottom)
    last_y = max(y for _, y, _, _ in cells)
    caption_top = types.CHART_CAPTION_Y - 62 * 3 / 2
    for row, (cx, y, w, h) in zip(rows, cells):
        if y != last_y or q.get("credit_card"):
            continue  # upper rows run into the gap above the next row's picture; a credit card has its own check
        end = y + h + 12 + 38 + 29 * (len(row) - 2) + 23 if len(row) > 1 else y + h + 12 + 30
        assert end <= caption_top + 4, (row, end, caption_top)


def _chart_text_bottom(q: dict) -> float:
    """The lowest pixel of any chart cell's name or lines, measured with chart_label's own fonts, sizes and steps."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    rows = [t.get("chart") or [t["label"].title()] for t in q["types"] if not t.get("show", {}).get("no_cell")]
    if q.get("chart_lead"):  # drawn by chart_lead_label itself, measured on the pixels
        low = 0
        boxes = types.cells(len(rows), q.get("chart_bottom", 0), types.lead_rooms(rows, q.get("chart_rows")),
                            q.get("chart_gap", 26), bool(q.get("chart_low_centred")), q.get("chart_rows"))
        fit = bool(q.get("chart_lead_fit"))
        heads = types.lead_heads(rows, boxes) if fit else [None] * len(rows)
        for row, t, hd, (cx, y, w, h) in zip(rows, [x for x in q["types"] if not x.get("show", {}).get("no_cell")], heads, boxes):
            img = Image.new("RGB", (1080, 1920))
            types.chart_lead_label(img, (cx, y + h + 12), row, t.get("icon"), 1.0, 1.0, w, hd, fit)
            low = max(low, np.nonzero(np.asarray(img).sum(axis=(1, 2)))[0].max())
        return low
    big = bool(q.get("chart_big"))
    cells = types.cells(len(rows), q.get("chart_bottom", 0), types.big_label_h(rows) if big else 78,
                        q.get("chart_gap", 26))
    low = 0
    for row, (cx, y, w, h) in zip(rows, cells):
        yy = y + h + 12
        for j, text in enumerate(row):
            size = types.CHART_BIG["sizes"][min(j, 1)] if big else (30 if j == 0 else 23)
            f = types.BOLD if big or j == 0 else types.CAPTION
            while size > 16 and d.textlength(text, font=f(size)) > w - 8:
                size -= 1
            box = d.textbbox((cx, yy), text, font=f(size), anchor="mt",
                             stroke_width=types.CHART_BIG["stroke"] if big else 0)
            low = max(low, box[3])
            yy += types.CHART_BIG["steps"][min(j, 1)] if big else (38 if j == 0 else 29)
    return low


def _send_line_top(q: dict) -> float:
    """The top pixel of the closing caption (the send line) over the chart, outline included, as caption() draws it."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    tops = []
    for line in q["outro"]:
        rows = types.wrap(d, types.shown(line), types.CAPTION(52), types.CAPTION_W)
        y0 = types.CHART_CAPTION_Y - 62 * len(rows) // 2
        tops.append(d.textbbox((540, y0), rows[0], font=types.CAPTION(52), anchor="mt", stroke_width=4)[1])
    return min(tops)


@pytest.mark.parametrize("q", [q for q in PARTS_ITEMS if q.get("outro") and not q.get("credit_card")],
                         ids=lambda q: q["id"])
def test_the_send_line_never_touches_the_chart_text(q):
    """Dec 27 review of fmt-types-179: its bottom row's third lines ("3 per finger") ran 6 px into the send line.
    Measured box to box (real fonts, outline included), the send line starts at least 4 px below every chart line;
    an item whose rows carry more lines sets "chart_bottom" higher."""
    assert _send_line_top(q) - _chart_text_bottom(q) >= 4, (_chart_text_bottom(q), _send_line_top(q))


@pytest.mark.parametrize("n", range(1, 10))
def test_the_chart_stays_in_the_phone_safe_area(n):
    for cx, y, w, h in types.cells(n):
        assert make.SAFE_TOP <= y and y + h + 78 <= types.CHART_BOTTOM + 1
        assert types.CHART_BOTTOM + 2 < types.CHART_CAPTION_Y - 62 * 3 / 2, "the closing caption clears the chart"
        assert types.CHART_CAPTION_Y + 62 * 3 / 2 <= make.SAFE_BOTTOM
        lo, hi = cx - w / 2, cx + w / 2
        assert lo >= make.SAFE_LEFT and hi <= 1020
        if y + h + 78 > 1100:
            assert hi <= make.SAFE_RIGHT_LOW, "clear of the like/comment column"


def test_the_caption_has_no_answer_key_and_credits_the_model():
    for q, credit in [(FRACTURE, "NIH 3D")] + [(x, "made in Blender" if x["id"] == "fmt-types-09" or x["types"][0]["show"]["model"] in ("skin", "longbone") else "Z-Anatomy")
                                               for x in PARTS_ITEMS]:
        info = types.info({**q, "music": "lofi-1"}, 64.0)
        text = publish.caption({**info, "kind": "formats", "series": "formats"})
        first = re.sub(r"#(\d+)\b", r"No. \1", q.get("caption_first") or types.shown(q["hook"]))  # "#2" -> "No. 2"
        assert text.startswith(first) and "Comment below" in text
        extra ="" if q.get("trial") else re.sub(r"#(\d+)\b", r"No. \1", q.get("caption_extra") or "")  # Dec 17
        assert "Answer:" not in text and extra in text
        assert credit in text and "not medical advice" in text and "Send this to" in text
        assert series.youtube_title(info).endswith("#shorts") and len(series.youtube_title(info)) <= 100


@pytest.mark.parametrize("q", ITEMS, ids=[q["id"] for q in ITEMS])
def test_the_timeline_follows_the_narration(q):
    lines = [(Path("x"), 2.0)] * len(q["script"])
    segs, cues, length = types.plan(q, lines)
    lead = ["flash", "type"] if q.get("skip_intro") else ["flash", "intro"]
    last = "type" if q.get("end_on_shot") else "grid"  # "end_on_shot": the outro is said over the last type's shot
    assert [s["kind"] for s in segs[:2]] == lead and segs[-1]["kind"] == last
    assert [s["name"] for s in segs if s["kind"] == "type"] == [t["name"] for t in q["types"]]
    assert all(a["end"] == b["start"] for a, b in zip(segs, segs[1:])), "no gaps between shots"
    for c, nxt in zip(cues, cues[1:]):
        assert c["at"] + 2.0 <= nxt["at"], "lines never overlap"
    assert length == segs[-1]["end"] and 30 < length < 90


# Kokoro says these wrong on its own (checked Nov 10-11, 2026: AV-ulsion, co-MIN-uted, IM-pacted, "wind" as in weather,
# trans-VUSS, MEN-iscus, PAY-tellar, dislo-CAY-ted, "tear" as in crying), so any line using them must give the phonemes.
MISSAID = ("comminuted", "avulsion", "impacted", "transverse", "wind around", "meniscus", "patellar", "dislocated")


def test_words_kokoro_gets_wrong_carry_their_phonemes():
    for q in ITEMS:
        for line in q["script"]:
            plain = types.MARKUP.sub("", line).lower()
            for word in MISSAID:
                assert word.split()[0] not in re.findall(r"[a-z']+", plain), f"{word!r} needs [word](phonemes) in: {line}"
            # Kokoro reads "tear(s)" as crying almost everywhere (Nov 11: "ACL tear", "stretches or tears",
            # "on top tears"), so every one carries its phonemes: [tear](tˈɛɹ), [tears](tˈɛɹz)
            assert not re.search(r"\btears?\b", plain), f"say 'tear' (a rip) with phonemes: {line}"


def test_markup():
    assert types.shown("Which one have *you* had? [Avulsion](əvˈʌlʃən). Not every") == \
        "Which one have you had? Avulsion. Not every"
    assert types.stressed("juː") == "ˈjuː" and types.stressed("ˌæŋɡəl") == "ˈæŋɡəl"
    assert "ː" * 2 not in "".join(FRACTURE["script"]), "never stretch vowels: it sounds wrong"


@pytest.mark.parametrize("label", ["TOE", "SCAPHOID", "FOREARM (KIDS)", "NIGHTSTICK"])
def test_new_labels_stay_clear_of_tall_phone_crops(label):
    """Tall phones crop about 100 px off each side, so the new items' names stay within LABEL_X wherever they go."""
    import numpy as np
    w = d.textlength(label, font=types.LABEL(74))
    for seed in range(6):
        cover = np.random.default_rng(seed).random((240, 135)).astype(np.float32)
        for pin in [(40, 600), (540, 900), (1040, 400)]:
            (ex, ey), side = types.place_label(cover, pin, w, 1.0)
            t0, t1 = (ex + 6, ex + 6 + w) if side > 0 else (ex - 6 - w, ex - 6)
            assert types.LABEL_X[0] <= t0 and t1 <= types.LABEL_X[1]


def test_hook_shows_are_pills_with_labels_that_fit():
    """fmt-types-16's hook: two plain pharmacy bottles with their pills (built in types_scene.py), named in the montage;
    the bottles' own labels name them, so the shot's yellow label can stay empty."""
    for q in ITEMS:
        for n, h in q.get("hook_shows", {}).items():
            assert n in q["flash"] and n not in {t["name"] for t in q["types"]}
            if "of" in h:
                continue  # a copy of a type's shot (test_hook_copies_only_change_what_clears_the_captions)
            if h.get("trim"):  # Dec 28 (182 review: the forearm ran up behind the hook title): a type's shot with some
                t = next(x for x in q["types"] if x["name"] == h["trim"])  # of its parts left out, framed for the hook
                own = ("parts", "flash_zoom", "flash_drop", "steady_cam", "chart_t", "hook_q")
                assert set(h["show"]["parts"]) < set(t["show"]["parts"]) and set(h["show"]["clear_parts"]) <= set(h["show"]["parts"])
                assert {k: v for k, v in h["show"].items() if k not in own} == {k: v for k, v in t["show"].items() if k not in own}
                assert h["label"] == t["label"] and n in q.get("flash_mystery", [n])
                continue
            if h.get("own"):  # fmt-types-172 (Dec 24): the single opening shot, its own camera on the types' model
                # (Dec 31, fmt-types-191's calves: or the first of a two-shot hook, the seated raise from its own side)
                assert q.get("flash_single") and q["flash"] == [n] or \
                    q["id"] == "fmt-types-191" and len(q["flash"]) == 2 and q["flash"][0] == n
                assert h["show"]["model"] in {t["show"]["model"] for t in q["types"]}
                assert d.textlength(h["label"], font=types.LABEL(70)) < 480
                continue
            assert h["show"]["model"] == "pills" and h["show"]["pin"]["part"] in ("Bottle I", "Bottle A")
            assert d.textlength(h["label"], font=types.LABEL(70)) < 480


def test_fixed_label_places_fit_the_phone_and_clear_the_notes():
    """Dec 16 (fmt-types-112's weaver): a type's "label_place" fixes its yellow label's elbow for the shot. Both names
    (label, label2) must sit inside the safe area place_label itself keeps to (x LABEL_X, elbow y 330 to CAPTION_Y -
    150) and clear every note box of the shot. Types without the key keep place_label's pick (the build() code path
    only changes when it is set)."""
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    used = 0
    for q in ITEMS:
        for t in q["types"]:
            if not t.get("label_place"):
                continue
            used += 1
            (ex, ey), side = t["label_place"]
            assert side in (1, -1) and 330 <= ey <= types.CAPTION_Y - 150
            for text in filter(None, (t["label"], t.get("label2"))):
                w = d.textlength(text, font=types.LABEL(74))
                x0 = ex + 6 if side > 0 else ex - 6 - w
                assert types.LABEL_X[0] <= x0 and x0 + w <= types.LABEL_X[1], (t["name"], text)
                wm = pointer_check.WATERMARK  # off the ANATOMY ACE mark (Dec 26 review of 178: "3/4 L1-L5" sat on it)
                assert x0 > wm[2] or x0 + w < wm[0] or ey - 78 > wm[3], (q["id"], t["name"], text, "ANATOMY ACE mark")
                for n in (t["show"].get("organ") or {}).get("notes", []):
                    if n.get("style") == "tag":  # (a count tag sits beside its moving pin: pointer_check lays it out)
                        continue
                    if n.get("style") == "count":
                        bx = types.count_box(n, d)
                        apart = x0 + w < bx[0] or x0 > bx[2] or ey - 6 < bx[1] or ey - 80 > bx[3]
                        assert apart, (t["name"], text, n["text"])
                        continue
                    rows = n["text"].split("\n")
                    nw = max(d.textlength(r, font=types.BOLD(40 if i == 0 else 34)) for i, r in enumerate(rows)) + 44
                    nh = 52 + 44 * (len(rows) - 1) + 26
                    nx, ny = n["place"]
                    apart = x0 + w < nx - nw / 2 or x0 > nx + nw / 2 or ey - 6 < ny - nh / 2 or ey - 80 > ny + nh / 2
                    assert apart, (t["name"], text, n["text"])
    assert used >= 1
    src = (ROOT / "anatomy" / "types.py").read_text()
    assert 'if i not in places and fixed:' in src


def test_sign_icons_are_our_own_glyphs_and_sit_in_empty_space():
    """Dec 28 (181 review): each step's name ends in its hand sign's icon (a type's "icon"), and the hook shows each
    sign's icon beside the hand as the sign forms ("hook_icons", the rock's from frame 0). The glyphs are drawn here
    (SIGN_PARTS), not emoji artwork. An icon follows a fixed label ("label_place") inside the label's safe area and off
    the ANATOMY ACE mark and the notes; the hook's sit under the title and above the captions. pointer_check's boxes rule
    keeps them all off the part being shown."""
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    assert {q["id"] for q in ITEMS if q.get("hook_icons") or any(t.get("icon") for t in q["types"])} == {"fmt-types-181"}
    for q in ITEMS:
        for t in q["types"]:
            if not t.get("icon"):
                continue
            assert t["icon"] in types.SIGN_PARTS and t.get("label_place"), t["name"]
            x0, y0, x1, y1 = types.step_icon_box(t)
            assert types.LABEL_X[0] <= x0 and x1 <= types.LABEL_X[1] and y0 >= 250, (t["name"], x1)
            wm = pointer_check.WATERMARK
            assert x0 > wm[2] or x1 < wm[0] or y0 > wm[3], t["name"]
            for n in (t["show"].get("organ") or {}).get("notes", []):
                rows = n["text"].split("\n")
                nw = max(d.textlength(r, font=types.BOLD(40 if i == 0 else 34)) for i, r in enumerate(rows)) + 44
                nh = 52 + 44 * (len(rows) - 1) + 26
                nx, ny = n["place"]
                assert x1 < nx - nw / 2 or x0 > nx + nw / 2 or y1 < ny - nh / 2 or y0 > ny + nh / 2, (t["name"], n["text"])
        icons = q.get("hook_icons") or []
        if icons:
            assert icons[0][0] == 0 and [a for a, *_ in icons] == sorted({a for a, *_ in icons})
            for at, name, xy in icons:
                if name is None:  # (no icon between two signs)
                    continue
                assert name in types.SIGN_PARTS
                g = types.sign_icon(name, types.HOOK_ICON_PX)
                x0, y0 = xy[0] - g.width / 2, xy[1] - g.height / 2
                assert 120 <= x0 and x0 + g.width <= 900 and 700 <= y0 and y0 + g.height <= types.CAPTION_Y - 60, name
    src = (ROOT / "anatomy" / "types.py").read_text()  # the hook's own shot only (181's first render: the scissors
    assert 'if q.get("hook_icons") and (sg["kind"] == "flash" or sg.get("hook")):' in src  # icon stayed on the intro's)
    # "intro_on_hook" (opt-in, 181): the intro line plays over the hook's single shot, in its framing, at real time
    users = [q for q in ITEMS if q.get("intro_on_hook")]
    assert [q["id"] for q in users] == ["fmt-types-181"]
    for q in users:
        assert q.get("flash_single") and q.get("flash_close") and not q.get("skip_intro")
        segs, _, _ = types.plan(q, [(Path("x"), 2.2)] * len(q["script"]))
        assert [sg.get("hook") for sg in segs if sg["kind"] == "intro"] == [True]
    assert 'if q.get("intro_on_hook"):' in src  # (the intro seg's "hook" is set only then)
    scene = (ROOT / "render" / "types_scene.py").read_text()
    assert 'elif seg["kind"] == "intro" and seg.get("hook") and HOOK_RUN:' in scene
    g = types.sign_icon("rock", 84)
    assert g.height == 84 and g.mode == "RGBA" and g.getchannel("A").getextrema() == (0, 255)


def test_hook_copies_only_change_what_clears_the_captions():
    """Dec 16 (fmt-types-110): a hook show "of" a type is that type's shot, label and sound, except its "clear_parts"
    (what the caption framing keeps clear: the lumbar spine, not the sacrum below it, so the montage's pins and yellow
    labels sit under the big title) and no notes (the montage draws none). The type itself is untouched. Dec 17
    (fmt-types-108's shoulder blade): a copy marked "still" may also hold still ("moves": []) and pull back ("zoom" at
    least the type's), because its glide, played fast in the montage, lifted the bone and its label behind the title.
    Dec 17-18 (fmt-types-104's femur): a copy marked "repin" moves its label's pin lower on the bone and may pull the
    camera back ("zoom") and aim it ("focus") at the shot's action, because the close-ups put the pins behind the title
    and ran the bone off the top and bottom of the phone."""
    for q in ITEMS:
        by = {t["name"]: t for t in q["types"]}
        for n, h in q.get("hook_shows", {}).items():
            if "of" not in h:
                continue
            t = by[h["of"]]
            assert h["label"] == t["label"] and h["sound"] == t["sound"]
            # no notes in the montage; a copy of a type without an organ block stays without one (fmt-types-104's
            # femur: an empty organ block would still run the organ code on the bone)
            assert h["show"].get("organ") == {"notes": []} or ("organ" not in h["show"] and "organ" not in t["show"])
            if "parts" in h["show"]:  # (a show without "parts" draws its model's own, which clear_parts may name)
                assert set(h["show"]["clear_parts"]) <= set(h["show"]["parts"]) | {b["name"] for b in h["show"].get("blobs", [])}
            own = ("clear_parts", "organ") + (("moves", "zoom") if h.get("still") else ()) + \
                (("pin", "focus", "zoom") if h.get("repin") else ()) + \
                (("moves", "zoom", "focus", "impacts", "steady_cam", "chart_t", "flash_drop") if h.get("close") else ())
            if h.get("repin"):  # Dec 17-18 (fmt-types-104): the label's pin moves lower on the subject, under the title,
                # and the camera may pull back (zoom) and aim (focus) at the shot's action; nothing in the scene changes
                # (Dec 26, fmt-types-177: or a pin on the same moving part, lower on it, so it still rides the arm)
                hp, tp = h["show"]["pin"], t["show"]["pin"]
                assert "focus" in t["show"] and h["show"]["zoom"] >= t["show"]["zoom"]
                assert ("xyz" in hp and "xyz" in tp and hp["xyz"][2] < tp["xyz"][2]) or \
                    ("part" in hp and hp.get("part") == tp.get("part") and hp["at"][2] < tp["at"][2])
            if h.get("still"):
                assert h["show"]["moves"] == [] and h["show"]["zoom"] >= t["show"]["zoom"]
            if h.get("close"):  # Dec 31 (fmt-types-155's hook, Main's review): #1's own shot as the hook's one shot,
                # framed close on the elbow by the hook camera (zoom, focus: #1's steady framing), the same moves on a
                # 5 s clock (the slide at the same seconds), a thud as the bones slide (impacts), caption framing on
                assert q["id"] == "fmt-types-155" and q.get("flash_single") and q["flash"] == [n]
                hm, tm = h["show"]["moves"], t["show"]["moves"]
                assert [{k: v for k, v in m.items() if k != "keys"} for m in hm] == \
                    [{k: v for k, v in m.items() if k != "keys"} for m in tm]
                assert [m["keys"][:-1] for m in hm] == [m["keys"][:-1] for m in tm]
                assert all(m["keys"][-1][1:] == m2["keys"][-1][1:] and m["keys"][-1][0] <= 5.5 for m, m2 in zip(hm, tm))
                assert h["show"]["focus"] == t["show"]["steady_cam"]["focus"]
                assert all(2.4 <= x <= 3.5 for x in h["show"]["impacts"])
            same = {k: v for k, v in h["show"].items() if k not in own}
            assert same == {k: v for k, v in t["show"].items() if k not in own}
            assert "clear_parts" not in t["show"] or t["show"]["clear_parts"] != h["show"]["clear_parts"] or h.get("repin") or h.get("close")
    assert {q["id"] for q in ITEMS for h in q.get("hook_shows", {}).values() if h.get("close")} <= {"fmt-types-155"}


def test_new_scene_blocks_stay_out_of_older_videos_keys():
    text = (ROOT / "render" / "types_scene.py").read_text()
    for block in ("pills", "calm", "props", "surgery", "organs", "loads", "vessels", "sacs", "nerves", "cam path", "loop motion", "push",
                  "stage colours", "steady cam"):
        assert re.search(rf"# --- {block} .*?# --- end {block}\n\n", text, re.S)


def assert_surgery_keys(x: dict, where: str) -> None:
    """The "surgery" block's prop keys (Dec 17, render/types_scene.py) are well formed: a spin is turns a second, grow,
    leave and sweep are times in order, a drill or screw is a rod-like prop with a radius."""
    if "spin" in x:
        assert isinstance(x["spin"], (int, float)) and 0 < x["spin"] <= 10, where
    if "grow" in x:
        t0, t1 = x["grow"]
        assert 0 <= t0 < t1 and x.get("at", 0.0) <= t0, (where, "a growing prop shows from its start")
    if "leave" in x:
        assert len(x["leave"]) in (2, 3) and x["leave"][0] >= x.get("at", 0.0) and x["leave"][1] > 0, where
        assert x["leave"][2:] in ([], [True]) and any(x.get("slide", [0])), (where, "it backs out the way it came")
    if "sweep" in x:
        assert x["shape"] != "plate" and x["sweep"][1] > 0, where
    if x["shape"] in types.SURGERY_SHAPES:
        assert x.get("radius", 0) > 0, where
    if "glow" in x:
        assert x.get("kind") in ("chrome", "titanium") and 0 < x["glow"] <= 3, where


SURGERY_ITEMS = {"fmt-types-103", "fmt-types-104", "fmt-types-149"}


def test_only_the_surgery_videos_use_the_surgery_block():
    """render/types_scene.py's "surgery" block (drills, threaded screws, spin, grow, leave, sweep, polished metal) is in
    the 3D cache key only of the videos that use it, and build() strips it from every other video's key, so no earlier
    video re-renders or changes."""
    for q in PARTS_ITEMS:
        shows = [t["show"] for t in q["types"]] + [h["show"] for h in q.get("hook_shows", {}).values()]
        assert types.uses_surgery(shows) == (q["id"] in SURGERY_ITEMS), q["id"]
    text = (ROOT / "render" / "types_scene.py").read_text()
    stripped = re.sub(r"# --- surgery .*?# --- end surgery\n\n", "", text, flags=re.S)
    assert "SURGERY_SHAPES" in text and "SURGERY_SHAPES" not in stripped and "_surgery_" not in stripped
    src = (ROOT / "anatomy" / "types.py").read_text()
    assert 'if not uses_surgery(shows):\n        text = re.sub(r"# --- surgery .*?# --- end surgery' in src
    # the block's names match the engine's list
    assert re.search(r'SURGERY_SHAPES, SURGERY_KEYS = \("drill", "screw"\), \("spin", "grow", "leave", "sweep", "glow"\)', text)
    assert tuple(types.SURGERY_KEYS) == ("spin", "grow", "leave", "sweep", "glow")
    for k in types.SURGERY_KINDS:
        assert f'"{k}": ((' in re.search(r"# --- surgery .*?# --- end surgery", text, re.S).group(0), k


def test_plate_glow_is_opt_in_and_only_fmt_149_uses_it():
    """A polished plate ("glow" on a "plate" prop, Dec 19, fmt-types-149) is part of the surgery block: no other video
    has a plate with it, and every one that does is a chrome or titanium plate."""
    users = set()
    for q in PARTS_ITEMS:
        shows = [t["show"] for t in q["types"]] + [h["show"] for h in q.get("hook_shows", {}).values()]
        for sh in shows:
            for p in sh.get("props", []):
                if p.get("shape") == "plate" and "glow" in p:
                    assert p.get("kind") in ("chrome", "titanium"), q["id"]
                    users.add(q["id"])
    assert users == {"fmt-types-149"}
    text = (ROOT / "render" / "types_scene.py").read_text()
    assert 'pr["shape"] == "plate" and pr.get("glow")' in re.search(r"# --- surgery .*?# --- end surgery", text, re.S).group(0)


def test_ask_the_ace_episodes_share_the_series_look():
    """An episode sets only its "ask"; the opener, sign-off, card and caption lines come from config.json."""
    cfg = types.CONFIG["ask_the_ace"]
    eps = [q for q in ITEMS if q.get("ask")]
    assert eps, "fmt-types-15 is episode 1"
    for q in eps:
        n = q["ask"]["episode"]
        assert q["script"][0] == q["opener"] and types.shown(q["opener"]).startswith(f"Ask the Ace, #{n}.")
        assert q["outro"][-2:] == [x.format(next=n + 1, next_ph=types.NUMBER_PH[n + 1]) for x in cfg["signoff"]]
        assert q["caption_first"].startswith(f"ASK THE ACE #{n}") and q["ask"]["handle"] in q["caption_second"]
        assert not q.get("first_comment"), "Buffer's free plan refuses first comments"
        img = Image.new("RGB", (1080, 1920))
        types.ace_card(img, q["ask"], 1.0, 1.0)
        import numpy as np
        ys, xs = np.nonzero(np.array(img).sum(2))
        assert xs.min() >= 120 and xs.max() <= 960 and ys.min() >= 300 and ys.max() <= 800
    assert 0.4 < len(types.ace_sting()) / types.SR < 0.7


ORGAN_ITEMS = [q for q in PARTS_ITEMS if any(t["show"].get("organ") for t in q["types"])]
TIME = re.compile(r"(L|E)\d+([+-]\d+(\.\d+)?)?|END([+-]\d+(\.\d+)?)?")


@pytest.mark.parametrize("q", ORGAN_ITEMS, ids=[q["id"] for q in ORGAN_ITEMS])
def test_organ_shows_use_real_parts_and_well_formed_times(q):
    """fmt-types-50's organ shows: every part they colour, swell or starve is in the show; every time is a number or
    a line reference ("L2", "E3-0.4", "END"); each type has a line for every line it refers to; the narration's line
    times reach the scene (types.beats) and only organ shows get them."""
    for t in q["types"]:
        s = t["show"]
        o = s.get("organ")
        if not o:
            continue
        model = {"cells": CELLS, "skeleton": SKELETON, "skin": SKIN, "longbone": LONGBONE}.get(s["model"]) or PARTS[s["model"]]  # built in the scene
        parts = set(s.get("parts") or model)
        assert set(o.get("tissue", {})) <= set(model) and set(o.get("alpha", {})) <= set(o.get("tissue", {}))
        for sw in o.get("swell", []):
            assert sw["part"] in parts or sw["part"] in {v["name"] for v in o.get("vessels", [])}  # a drawn vessel can swell
        for r in o.get("regions", []):
            assert set(r["parts"]) <= parts and r["seeds"]
        for a in o.get("also", []):
            assert set(a["parts"]) <= set(PARTS[a["model"]])
        refs = []

        def times(x):
            if isinstance(x, dict):
                for k, v in x.items():
                    if k in ("at", "keys", "grow", "jolts", "glow_keys", "v", "osc", "show", "open", "glow", "fade", "on") and isinstance(v, list):
                        refs.extend(kv[0] for kv in v if isinstance(kv, list) and kv and not isinstance(kv[0], list))
                    if k in ("block",):
                        refs.append(v[1])
                    if k in ("when",):
                        refs.extend(v)
                    if k in ("drain", "t", "on") and not isinstance(v, list):
                        refs.append(v)
                    times(v)
            elif isinstance(x, list):
                for v in x:
                    times(v)
        times(o)
        for k in ("flash_window",):
            refs.extend(s.get(k, []))
        if "chart_t" in s:
            refs.append(s["chart_t"])
        if o.get("heart"):
            refs.extend(x for r in o["heart"]["rhythm"] for x in r[:2])
        for x in refs:
            if isinstance(x, str):
                assert TIME.fullmatch(x), (t["name"], x)
                m = re.match(r"[LE](\d+)", x)
                assert not m or int(m.group(1)) <= len(t["lines"]), (t["name"], x)
            else:
                assert isinstance(x, (int, float)), (t["name"], x)
    lines = [(Path("x"), 1.0 + 0.1 * (i % 5)) for i in range(len(q["script"]))]
    segs, cues, _ = types.plan(q, lines)
    _, spec = types.scene_for(q, segs, 10, Path("/tmp/x"), 1080, 1920, 32, cues, lines)
    for t in q["types"]:
        got = spec["shows"][t["name"]]
        if t["show"].get("organ"):
            assert len(got["organ"]["beats"]) == len(t["lines"]) and got["organ"]["end"] > got["organ"]["beats"][-1][1]
            assert got["organ"]["beats"][0][0] < 0.5, "the first line starts with the event"
        else:
            assert "organ" not in got


@pytest.mark.parametrize("q", ORGAN_ITEMS, ids=[q["id"] for q in ORGAN_ITEMS])
def test_organ_notes_fit_the_phone_and_pin_real_things(q):
    """fmt-types-50's #1 (Dec 5, "every visual element that appears gets a label"): each note's box stays inside the
    phone's safe area (below the top bar, above the captions, clear of the right-hand buttons and the side crop) and
    pins a part of the show or an object the organ block builds."""
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    for t in q["types"]:
        o = t["show"].get("organ") or {}
        built = {"Hands"} if o.get("hands") else set()
        if o.get("shock"):
            built |= {"AED", "Spark"} | {f"Pad {i}" for i in range(len(o["shock"]["pads"]))}
        built |= {v["name"] for k in ("vessels", "rings") for v in o.get(k, [])}  # drawn vessels (fmt-types-65 on)
        built |= {f"{v['name']} {i}" for v in o.get("valves", []) for i in (0, 1)}
        built |= {f"{v['name']} flap {i}" for v in o.get("flaps", []) for i in range(v.get("n", 3))}  # fmt-types-85's cusps
        built |= {"Section"} if o.get("section") else set()  # the airway slice (fmt-types-66 labels it)
        bc = o.get("bone_cells") or {}  # fmt-types-67's bone cells
        built |= ({"Bone", "Osteoclast", "Osteoid", "New bone"} | {f"Osteoblast {i}" for i in range(9)}
                  | {f"Osteocyte {i}" for i in range(9)}) if bc else set()
        built |= macro_built(t["show"])  # Dec 21: what a "macro" block draws (fmt-types-144's eye, drain and drops)
        parts = set(t["show"].get("parts") or PARTS[t["show"]["model"]]) | {n for a in o.get("also", []) for n in a["parts"]}
        for n in o.get("notes", []):
            rows = n["text"].split("\n")
            w = max(d.textlength(r, font=types.BOLD(40 if i == 0 else 34)) for i, r in enumerate(rows)) + 44
            h = 52 + 44 * (len(rows) - 1) + 26
            x, y = n["place"]
            if n.get("style") == "tag":  # a count tag (fmt-types-178): close beside its pin, on one side, or (179's
                dx, dy = n["offset"]  # metacarpals, side by side) straight under its bone's end, a row of numbers
                assert (8 <= abs(dx) <= 80 and abs(dy) <= 40 or dx == 0 and 40 < abs(dy) <= 120) and len(n["text"]) <= 4, \
                    n["text"]
                if "column" in n:  # (its words stay at this x, a hairline to the pin): inside the safe area
                    tw = d.textlength(n["text"], font=types.BOLD(types.TAG_SIZE))
                    x0 = n["column"] - tw if dx < 0 else n["column"]
                    assert types.LABEL_X[0] <= x0 and x0 + tw <= types.LABEL_X[1], n["text"]
            elif n.get("style") == "count":  # a region's big total: inside the safe area, above the captions
                bx = types.count_box(n, d)
                assert bx[0] >= types.LABEL_X[0] and bx[2] <= types.LABEL_X[1], n["text"]
                assert 318 <= bx[1] and bx[3] <= types.CAPTION_Y - 3 * 62 / 2 - 8, n["text"]
            else:
                assert x - w / 2 >= types.LABEL_X[0] and x + w / 2 <= 900, n["text"]
                assert 245 <= y - h / 2 and y + h / 2 <= types.CAPTION_Y - 3 * 62 / 2 - 8, n["text"]  # above 3 caption rows
            # a note's colour is drawn by Pillow: three whole numbers 0-255 (a 0-1 glow colour here crashed
            # fmt-types-85's render after 50 minutes of Blender, twice)
            assert all(isinstance(c, int) and 0 <= c <= 255 for c in n.get("color", (255, 255, 255))), n["text"]
            for p in n["pins"]:
                if "xyz" in p:  # a body point (Dec 17's stories: the joint's centre, the nerve's groove)
                    assert len(p["xyz"]) == 3, (n["text"], p)
                    continue
                assert p["obj"] in built if "obj" in p else p["part"] in parts, (n["text"], p)


def test_older_parts_items_get_no_line_times():
    """Line times go only to organ shows, so every earlier video's spec (its 3D cache key) is unchanged."""
    for q in PARTS_ITEMS:
        if q in ORGAN_ITEMS:
            continue
        lines = [(Path("x"), 1.5)] * len(q["script"])
        segs, cues, _ = types.plan(q, lines)
        assert types.scene_for(q, segs, 10, Path("/tmp/x"), 1080, 1920, 32, cues, lines)[1] == \
            types.scene_for(q, segs, 10, Path("/tmp/x"), 1080, 1920, 32)[1]


REMAKES = [q for q in ITEMS if q.get("scene") == "remake"]


@pytest.mark.parametrize("q", REMAKES, ids=[q["id"] for q in REMAKES])
def test_a_remake_is_new_and_shows_cause_then_effect(q):
    """fmt-types-52 (Dec 5, 2026): a remake of the fracture video for an Instagram trial reel must be new content,
    not a re-cut (new hook, order and types), and every break shows its cause before the break itself."""
    old = [t["name"] for t in FRACTURE["types"]]
    names = [t["name"] for t in q["types"]]
    assert types.shown(q["hook"]) != types.shown(FRACTURE["hook"]) and q["flash"][0] != FRACTURE["flash"][0]
    assert 1 <= len(set(names) - set(old)) <= 3, "swap in one to three breaks the original never showed"
    assert [n for n in names if n in old] != [n for n in old if n in names], "a different order"
    assert q["music"] != "ambient-2" and q["send"] != FRACTURE["send"]
    assert q.get("trial_reel") and q.get("hold") and q.get("series_name")
    lines = [(Path("x"), 2.4)] * len(q["script"])
    segs, _, length = types.plan(q, lines)
    for sg in (s for s in segs if s["kind"] == "type"):
        assert 0.45 < sg["cause"] < sg["crack"] - 0.8 < sg["end"] - sg["start"] - 1.5, sg["name"]
        assert set(sg["cam"]) <= {"turn", "elev", "near", "whip", "oy"} and sg["cam"]["whip"] in ("left", "right", "up", "down")
        assert not sg.get("hits") or sg["hits"][-1] == sg["crack"]
    script, spec = types.scene_for(q, segs, 10, Path("/tmp/x"), 1080, 1920, 32)
    assert script.name == "fracture_remake_scene.py" and spec["types"] == names
    info = types.info(q, length)
    assert info["series_name"] == q["series_name"] and info["trial_reel"] and info["hold"]


HEART_ITEMS = [q for q in ITEMS if q.get("scene") == "heart"]
HEART_SCENE = (ROOT / "render" / "heart_path_scene.py").read_text()
HEART_VIEWS = set(re.findall(r'^    "(\w+)": ', HEART_SCENE.split("VIEWS = {")[1].split("\n}")[0], re.M))
HEART_ANCHORS = set(re.findall(r'"(\w+)": ', HEART_SCENE.split("ANCH = {")[1].split("\n    }")[0]))
HEART_ANCHORS |= {f"{v}{i}" for v, n in (("tri", 3), ("mit", 2), ("pulv", 3), ("aov", 3)) for i in range(1, n + 1)}
BUILD_ANCHORS = {"pacemaker"}  # build mode only (spec "build", Dec 21, 2026)
BUILD_NAMES = {"blood", "pacemaker"}
HEART_PARTS = json.loads((ROOT / "assets" / "models" / "heart_cutaway.json").read_text())["parts"]
HEART_NAMES = set(HEART_PARTS) | {"tricuspid valve", "pulmonary valve", "mitral valve", "aortic valve", "lungs"}
OPT_IN_NAMES = {"chordae", "papillary muscles"}  # lit only with the item's "papillary": true (fmt-types-85 v2)
HEART_TIME = re.compile(r"(END|[LE]\d+(@[\d.]+)?)([+-][\d.]+)?")


def heart_time(x, n_lines):
    if isinstance(x, (int, float)):
        return True
    m = HEART_TIME.fullmatch(x)
    return bool(m) and (x.startswith("END") or 1 <= int(re.match(r"[LE](\d+)", x).group(1)) <= n_lines)


@pytest.mark.parametrize("q", HEART_ITEMS, ids=[q["id"] for q in HEART_ITEMS])
def test_heart_shows_name_what_the_scene_draws_and_fit_the_phone(q):
    """fmt-types-84 v2 (render/heart_path_scene.py): every lit structure, pin, view and time is one the scene knows,
    and every label and note sits in the phone's safe area."""
    assert (ROOT / "assets" / "models" / "heart_cutaway.npz").exists()
    assert set(q.get("hook_views", [])) <= HEART_VIEWS and len(q.get("hook_views", [0, 0])) == 2
    for t in q["types"]:
        s, n = t["show"], len(t["lines"])
        assert {v for _, v in s["views"]} <= HEART_VIEWS and s["views"][0][0] == 0
        for L in s["lights"]:
            assert set(L["what"]) <= HEART_NAMES | (OPT_IN_NAMES if q.get("papillary") else set())
            assert L.get("color", "gold") in ("gold", "blue", "red")
            assert all(heart_time(x, n) for x in L["when"])
        assert all(a in HEART_ANCHORS | (BUILD_ANCHORS if q.get("build") else set()) and heart_time(tm, n) for tm, a in s["pin"])
        if q.get("build"):  # build mode: what appears is something the scene can show, at a time it knows
            for tm, names in s.get("appear", []):
                assert set(names) <= HEART_NAMES - {"lungs"} | BUILD_NAMES and heart_time(tm, n)
            assert "beat" not in s or heart_time(s["beat"], n)
        else:
            assert "appear" not in s and "beat" not in s, "appear and beat need the item's \"build\": true"
        assert set(s["chart"]["lights"]) <= HEART_NAMES | (OPT_IN_NAMES if q.get("papillary") else set())
        assert s["chart"]["view"] in HEART_VIEWS
        (x, y), side = s["place"]
        assert side in (1, -1) and types.LABEL_X[0] <= x <= types.LABEL_X[1] and 330 <= y <= 1100
        for nt in s["notes"]:
            assert set(nt["pins"]) <= HEART_ANCHORS | (BUILD_ANCHORS if q.get("build") else set()) and all(heart_time(x, n) for x in nt["when"])
            rows = nt["text"].split("\n")
            w = max(d.textlength(r, font=types.BOLD(40 if i == 0 else 34)) for i, r in enumerate(rows)) + 44
            h = 52 + 44 * (len(rows) - 1) + 26
            cx, cy = nt["place"]
            assert make.SAFE_TOP <= cy - h / 2 and cy + h / 2 <= types.CAPTION_Y - 62 * 1.5, nt["text"]
            assert cx - w / 2 >= make.SAFE_LEFT and cx + w / 2 <= (make.SAFE_RIGHT_LOW if cy + h / 2 > 1100 else 1020), nt["text"]


@pytest.mark.parametrize("q", HEART_ITEMS, ids=[q["id"] for q in HEART_ITEMS])
def test_heart_items_get_the_heart_scene_with_every_lines_times(q):
    lines = [(Path("x"), 2.0)] * len(q["script"])
    segs, cues, length = types.plan(q, lines)
    script, spec = types.scene_for(q, segs, 10, Path("/tmp/x"), 1080, 1920, 32, cues, lines)
    assert script.name == "heart_path_scene.py" and list(spec["shows"]) == [t["name"] for t in q["types"]]
    for t in q["types"]:
        assert len(spec["shows"][t["name"]]["beats"]) == len(t["lines"]) and spec["shows"][t["name"]]["end"] > 0


def test_the_heart_cutaway_asset_matches_its_builder():
    """assets/models/heart_cutaway.* come from scripts/build_heart_cutaway.py: the same part ids, every part used."""
    import numpy as np
    src = (ROOT / "scripts" / "build_heart_cutaway.py").read_text()
    ids = eval(re.search(r"PARTS = (\{.*?\})", src, re.S).group(1))  # noqa: S307
    assert ids == HEART_PARTS
    z = np.load(ROOT / "assets" / "models" / "heart_cutaway.npz")
    assert set(np.unique(z["part"]).tolist()) == set(ids.values())
    assert len(z["verts"]) == len(z["dA"]) == len(z["dV"]) == len(z["part"])
    assert len(z["shell_verts"]) == len(z["shell_dA"]) == len(z["shell_part"])


# Dec 12: value videos keep the 3D subject clear of the caption band (its lowest pixel at least types.CLEAR_GAP above
# the band's top). The value items posted or in another agent's hands before the fix keep their framing.
CLEAR_EXEMPT = {"fmt-types-84": "redone by another agent (heart scene)", "fmt-types-86": "posted before the fix",
                "fmt-types-88": "posted before the fix"}
VALUE_ITEMS = [q for q in ITEMS if q.get("value")]


@pytest.mark.parametrize("q", VALUE_ITEMS, ids=[q["id"] for q in VALUE_ITEMS])
def test_value_videos_keep_the_subject_clear_of_the_captions(q):
    """Every value video opts in to the "clear" framing, and its last measurement (python -m anatomy.types clearance
    ID record: Blender projects every visible mesh, frame by frame, without rendering) is of the item as it is now and
    found the subject's lowest pixel at or above the limit in every frame of the hook, intro, types and outro."""
    if q["id"] in CLEAR_EXEMPT:
        return
    assert q.get("caption_clear"), "value videos keep the subject clear of the captions"
    lines = [(Path("x"), 2.0)] * len(q["script"])
    segs, cues, length = types.plan(q, lines)
    _, spec = types.scene_for(q, segs, 10, Path("/tmp/x"), 1080, 1920, 32, cues, lines)
    assert spec["clear"] == types.clear_spec(q)
    assert spec["clear"]["bottom"] * 1920 == pytest.approx(types.caption_top(q) - types.CLEAR_GAP, abs=0.05)
    rec = json.loads(types.CLEAR_RECORD.read_text()).get(q["id"])
    assert rec, f"measure it: python -m anatomy.types clearance {q['id']} record"
    assert rec["key"] == types.clear_key(q), f"the item changed since it was measured: clearance {q['id']} record"
    assert rec["limit"] == types.caption_top(q) - types.CLEAR_GAP and rec["frames"] > 100
    assert rec["lowest"] <= rec["limit"] + 0.5 and rec["overlapping"] == 0, rec


def test_drafts_are_held_stories_with_a_planned_length():
    """Dec 21 (fmt-types-150 to 152): a written-not-rendered draft carries "hold" (series.py and stock.py skip held
    videos; nothing renders a bank item that isn't named in a studio job), and is a one-shot story with one closing line
    (the planned length is checked with real voice lengths before it is queued, see ~/.anatomy-studio/writer-notes.md)."""
    drafts = [q for q in ITEMS if q["id"] in ("fmt-types-150", "fmt-types-151", "fmt-types-152")]
    assert {q["id"] for q in drafts} >= {"fmt-types-150", "fmt-types-151", "fmt-types-152"}
    for q in drafts:
        assert q["hold"] is True and q["value"] is True and q["goal"] == "study" and len(q["outro"]) == 1
        assert q["series_name"] == "Why does your body do that?" and len(q["types"]) == 1 and q["end_on_shot"]


def test_older_videos_render_without_the_clear_framing():
    """Items that don't opt in get no "clear" in their spec, and build() leaves the block out of their cache key, so
    every earlier video renders exactly as before."""
    for q in PARTS_ITEMS + HEART_ITEMS:
        if q.get("caption_clear"):
            continue
        lines = [(Path("x"), 2.0)] * len(q["script"])
        segs, cues, length = types.plan(q, lines)
        _, spec = types.scene_for(q, segs, 10, Path("/tmp/x"), 1080, 1920, 32, cues, lines)
        assert "clear" not in spec and "measure" not in spec
    src = (ROOT / "anatomy" / "types.py").read_text()
    assert 'if not spec.get("clear"):\n        text = re.sub(r"# --- clear .*?# --- end clear' in src


def test_world_models_only_rename_a_real_model():
    """"X@world" (render/types_scene.py) is the model X with its own placement; nothing else may use the suffix."""
    for q in PARTS_ITEMS:
        for t in q["types"]:
            for m in [t["show"]["model"]] + [a["model"] for a in t["show"].get("organ", {}).get("also", [])]:
                if m.endswith("@world"):
                    assert m.removesuffix("@world") in ("abdomen", "heart", "lungs")


TIMELINES = ROOT / "tests" / "fixtures" / "types_timelines.json"  # recorded Dec 16, 2026, before "skip_intro" existed


def digests(q: dict) -> dict:
    """What a video's render is made from, short of the voice and Blender: its script, timeline, narration cues and
    Blender spec (at uneven made-up line lengths), the studio behind each segment and when the hook's title fades;
    and the item itself (minus the script items() builds from it)."""
    lines = [(Path("x"), 1.0 + 0.137 * (i % 7)) for i in range(len(q["script"]))]
    segs, cues, length = types.plan(q, lines)
    _, spec = types.scene_for(q, segs, int(round(length * types.FPS)), Path("/tmp/x"), 1080, 1920, 32, cues, lines)
    spec = {k: v for k, v in spec.items() if k not in ("root", "out")}  # the checkout's path
    body = [q["script"], segs, cues, length, spec, types.backdrops(segs), types.hook_end(segs)]
    item = {k: v for k, v in q.items() if k != "script"}
    return {"item": hashlib.sha256(json.dumps(item, sort_keys=True).encode()).hexdigest()[:16],
            "timeline": hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:16]}


def test_items_without_skip_intro_render_as_before():
    """Every item recorded before "skip_intro" existed (93 of them), still as it was then and without the key, gets
    exactly the script, timeline, Blender spec, backdrops and title fade it got before the option was added. (An item
    edited since then is no longer compared: its own content changed, not the engine.)"""
    rec = json.loads(TIMELINES.read_text())
    compared = 0
    for q in ITEMS:
        if q.get("skip_intro") or q["id"] not in rec:
            continue
        got = digests(q)
        if got["item"] != rec[q["id"]]["item"]:
            continue
        assert got["timeline"] == rec[q["id"]]["timeline"], f"{q['id']} would render differently"
        compared += 1
    assert compared >= 80, "the recording should still cover most items"


SKIPPED = [q for q in ITEMS if q.get("skip_intro") and not q.get("hook_lines")]


def test_skip_intro_with_a_phrased_hook():
    """Dec 30 (fmt-types-155's fix): no intro, and the hook said phrase by phrase (all of it was 4 caption rows), one
    montage shot per phrase, the big title up from frame 0; the first type follows the last phrase and its beat."""
    users = [q for q in ITEMS if q.get("skip_intro") and q.get("hook_lines")]
    assert {q["id"] for q in users} == {"fmt-types-155", "fmt-types-196", "fmt-types-199", "fmt-types-194"}  # (196: the hips ranking, same opening)
    for q in users:
        assert q.get("hook_title") and (len(q["hook_lines"]) == len(q["flash"]) or q.get("flash_single"))
        assert q["script"] == q["hook_lines"] + [x for t in q["types"] for x in t["lines"]] + q["outro"]
        assert " ".join(types.shown(x) for x in q["hook_lines"]) == types.shown(q["hook"])
        lines = [(Path("x"), 1.0 + 0.137 * (i % 7)) for i in range(len(q["script"]))]
        segs, cues, _ = types.plan(q, lines)
        assert "intro" not in [s["kind"] for s in segs] and segs[1]["kind"] == "type"
        said = cues[len(q["hook_lines"]) - 1]["at"] + lines[len(q["hook_lines"]) - 1][1]
        snap = 0.5 / types.FPS if q.get("quick_cuts") else 1e-6  # (fmt-types-194's "quick_cuts" puts cuts on whole frames)
        assert segs[0]["kind"] == "flash" and segs[0]["end"] == pytest.approx(said + types.HOOK_BEAT, abs=snap)
        if q.get("flash_single"):  # Dec 31: one shot under every phrase, no cuts, framed close
            assert segs[0].get("single") and "cuts" not in segs[0] and segs[0].get("close") == bool(q.get("flash_close"))
        else:
            assert segs[0]["cuts"] == [0.0] + [round(c["at"] - 0.05, 3) for c in cues[1:len(q["hook_lines"])]]
        assert cues[len(q["hook_lines"])]["at"] == pytest.approx(segs[1]["start"] + types.SAY_AT, abs=snap)


@pytest.mark.parametrize("q", SKIPPED, ids=[q["id"] for q in SKIPPED])
def test_skip_intro_opens_straight_on_the_hook(q):
    """No intro line or shot: the hook is said from 0 s over the montage, which lasts until it's said, the first type
    follows the montage, and the title is up from frame 0. Everything after the hook is what the item would get with
    its intro, shifted earlier by the intro's length."""
    assert q.get("hook_title") and not q.get("hook_lines")
    assert q["script"] == [q["hook"]] + [x for t in q["types"] for x in t["lines"]] + q["outro"]
    lines = [(Path("x"), 1.0 + 0.137 * (i % 7)) for i in range(len(q["script"]))]
    segs, cues, length = types.plan(q, lines)
    assert "intro" not in [s["kind"] for s in segs]
    assert cues[0] == {"line": 0, "at": 0.0, "text": types.shown(q["hook"])}
    assert segs[0]["kind"] == "flash" and segs[0]["end"] >= lines[0][1] + 0.25 and segs[1]["kind"] == "type"
    assert types.hook_end(segs) == segs[0]["end"] and types.backdrops(segs)[1] == "light"
    with_intro = {k: v for k, v in q.items() if k != "skip_intro"}
    with_intro["script"] = [q["hook"], q["intro"]] + q["script"][1:]
    lines2 = lines[:1] + [(Path("x"), 2.0)] + lines[1:]
    segs2, cues2, length2 = types.plan(with_intro, lines2)
    shift = segs2[2]["start"] - segs[1]["start"]
    assert shift > 2.5, "the intro took about 3 s"
    assert [{k: v for k, v in s.items() if k not in ("start", "end")} for s in segs[1:]] == \
        [{k: v for k, v in s.items() if k not in ("start", "end")} for s in segs2[2:]]
    for a, b in zip(segs[1:], segs2[2:]):
        assert a["start"] == pytest.approx(b["start"] - shift) and a["end"] == pytest.approx(b["end"] - shift)
    for a, b in zip(cues[1:], cues2[2:]):
        assert a["text"] == b["text"] and a["at"] == pytest.approx(b["at"] - shift)
    assert length == pytest.approx(length2 - shift)
    assert types.backdrops(segs)[1:] == types.backdrops(segs2)[2:], "the types keep their light and dark studios"


GUESSED = [q for q in ITEMS if any(t.get("guess_pause") for t in q["types"])]


@pytest.mark.parametrize("q", GUESSED, ids=[q["id"] for q in GUESSED])
def test_guess_pause_only_delays_the_answer(q):
    """"guess_pause" (fmt-types-111, a "guess the cause" round): the same timeline as without the key, except that
    from each round's answer line (its "switch_line", where label2 shows) everything starts that much later. The answer
    is never said before its line, nor named in the hook or the montage. (Items without the key are covered by
    test_items_without_skip_intro_render_as_before: plan() is unchanged for them.)"""
    lines = [(Path("x"), 1.0 + 0.137 * (i % 7)) for i in range(len(q["script"]))]
    segs, cues, length = types.plan(q, lines)
    plain = {**q, "types": [{k: v for k, v in t.items() if k != "guess_pause"} for t in q["types"]]}
    segs2, cues2, length2 = types.plan(plain, lines)
    first = len(q["script"]) - sum(len(t["lines"]) for t in q["types"]) - len(q["outro"])
    answer_at, shift, k = {}, [0.0] * len(q["script"]), first
    for t in q["types"]:
        if t.get("guess_pause"):
            assert t.get("label2") and 0 < t["guess_pause"] <= 2.0
            answer_at[t["name"]] = k + t.get("switch_line", 1)
            for i in range(answer_at[t["name"]], len(shift)):
                shift[i] += t["guess_pause"]
        k += len(t["lines"])
    for a, b in zip(cues, cues2):
        assert a["text"] == b["text"] and a["at"] == pytest.approx(b["at"] + shift[a["line"]])
    assert length == pytest.approx(length2 + sum(t.get("guess_pause", 0) for t in q["types"]))
    for t in q["types"]:
        if t["name"] in answer_at:
            sg = next(s for s in segs if s.get("name") == t["name"])
            said = next(c["at"] for c in cues if c["line"] == answer_at[t["name"]])
            asked = next(c for c in cues if c["line"] == answer_at[t["name"]] - 1)
            assert sg["start"] + 0.45 + sg["switch"] == pytest.approx(said, abs=1e-3), "label2 shows as the answer is said"
            assert said - (asked["at"] + lines[asked["line"]][1]) >= t["guess_pause"], "a quiet beat to guess in"
            word = t["label2"].split()[0].lower().replace("'s", "")
            before = [types.shown(x).lower() for x in q["script"][:answer_at[t["name"]]]] + [q["title"].lower(),
                                                                                              q["hook_title"].lower()]
            assert not any(word in x for x in before), f"{word} is named before its reveal"
            assert t["name"] not in q["flash"] or t["name"] in q.get("flash_mystery", []), "the montage shows '?'"


# --- Dec 17, 2026: the opt-in voice and ending keys ("speed", "hook_speed", "end_seconds", "end_on_shot") ----------
BASE = next(q for q in ITEMS if q["id"] == "fmt-types-109")  # a parts item with "skip_intro" (the keys' first user)


def _plain(q: dict) -> dict:
    return {k: v for k, v in q.items() if k not in ("speed", "hook_speed", "end_seconds", "end_on_shot")}


def _lines(q: dict) -> list:
    return [(Path("x"), 1.0 + 0.137 * (i % 7)) for i in range(len(q["script"]))]


def test_line_speeds():
    """Every line at SPEED without the keys; "speed" for every line; "hook_speed" for the hook line(s) only (each
    "hook_lines" phrase; not an Ask the Ace opener)."""
    q = _plain(BASE)
    n = len(q["script"])
    assert types.line_speeds(q) == [types.SPEED] * n
    assert types.line_speeds({**q, "speed": 1.19}) == [1.19] * n
    assert types.line_speeds({**q, "hook_speed": 1.1}) == [1.1] + [types.SPEED] * (n - 1)
    assert types.line_speeds({**q, "speed": 1.2, "hook_speed": 1.1}) == [1.1] + [1.2] * (n - 1)
    phrased = next(x for x in ITEMS if x.get("hook_lines"))
    m = len(phrased["hook_lines"])
    assert types.line_speeds({**phrased, "hook_speed": 1.1}) == [1.1] * m + [types.SPEED] * (len(phrased["script"]) - m)
    ace = next((x for x in ITEMS if x.get("opener") and not x.get("hook_lines") and "speed" not in x), None)
    if ace:
        assert types.line_speeds({**ace, "hook_speed": 1.1})[:3] == [types.SPEED, 1.1, types.SPEED]


def test_items_without_the_keys_keep_speed():
    """No item uses a speed it didn't ask for (the default stays the Deep Dives pace)."""
    assert types.SPEED == 0.95
    for q in ITEMS:
        if "speed" not in q and "hook_speed" not in q:
            assert set(types.line_speeds(q)) == {types.SPEED}, q["id"]


def test_speak_uses_each_lines_speed(monkeypatch, tmp_path):
    """speak() hands Kokoro each line's own speed (a list), or the one speed for every line."""
    got = []

    class Fake:
        tokenizer = None

        def __init__(self, *a):
            pass

        def create(self, ph, voice, speed, lang, is_phonemes):
            got.append(speed)
            return np.ones(2400, np.float32) * 0.5, 24000

    import numpy as np
    monkeypatch.setitem(sys.modules, "kokoro_onnx", type(sys)("kokoro_onnx"))
    sys.modules["kokoro_onnx"].Kokoro = Fake
    monkeypatch.setattr(types, "KOKORO", tmp_path)
    for name in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        (tmp_path / name).write_bytes(b"")
    monkeypatch.setattr(types, "phonemes", lambda k, t: t)
    monkeypatch.setattr(types, "respell", lambda *a, **kw: None)
    types.speak(["a", "b", "c"], tmp_path / "v", speed=[1.1, 1.2, 1.3])
    types.speak(["a", "b"], tmp_path / "v")
    assert got == [1.1, 1.2, 1.3, types.SPEED, types.SPEED]


class _Stop(Exception):
    pass


def test_build_and_say_voice_at_the_items_speeds(monkeypatch, tmp_path):
    """The render (build, so `preview` and `release`) and the whisper check (`say`) voice the same speeds."""
    seen = []

    def fake(texts, out, voice=types.VOICE, speed=types.SPEED):
        seen.append(speed)
        raise _Stop

    monkeypatch.setattr(types, "speak", fake)
    q = {**BASE, "speed": 1.19, "hook_speed": 1.1}
    for run in (lambda: types.build(q, tmp_path / "x.mp4"), lambda: types.word_check(q)):
        with pytest.raises(_Stop):
            run()
    assert seen == [types.line_speeds(q)] * 2 and seen[0][:2] == [1.1, 1.19]


def test_end_seconds_sets_the_end_screen():
    """"end_seconds": the closing chart ends that long after the outro's last line (no 4 s minimum, no 1.6 s pad);
    everything before the chart's end is timed as without the key."""
    q = _plain(BASE)
    lines = _lines(q)
    segs, cues, length = types.plan(q, lines)
    segs2, cues2, length2 = types.plan({**q, "end_seconds": 1.2}, lines)
    assert cues2 == cues and segs2[:-1] == segs[:-1]
    said = cues[-1]["at"] + lines[cues[-1]["line"]][1]
    assert segs2[-1]["kind"] == "grid" and segs2[-1]["end"] == pytest.approx(said + 1.2) and length2 == segs2[-1]["end"]
    assert length == max(segs[-1]["start"] + 4.0, said + 1.6)


def test_end_on_shot_ends_on_the_last_shot(tmp_path):
    """"end_on_shot": no pull back and no chart: the outro is said over the last type's shot (gap after its own lines),
    which holds without a whip out until "end_seconds" after the last line, so the last frame (the cover and the cover
    tail) is that shot. Every earlier segment and cue is as without the key."""
    q = {**_plain(BASE), "end_on_shot": True, "end_seconds": 1.1}
    lines = _lines(q)
    segs, cues, length = types.plan(q, lines)
    segs0, cues0, _ = types.plan(_plain(BASE), lines)
    kinds = [s["kind"] for s in segs]
    assert "grid" not in kinds and "outro" not in kinds and "black" not in types.backdrops(segs)
    last = segs[-1]
    assert last["kind"] == "type" and last["hold"] and last["name"] == q["types"][-1]["name"]
    assert segs[:-1] == segs0[:len(segs) - 1] and not any(s.get("hold") for s in segs[:-1])
    n_out = len(q["outro"])
    assert cues[:-n_out] == cues0[:-n_out]
    gap = q.get("line_gap", 0.42)
    prev = cues[-n_out - 1]
    assert cues[-n_out]["at"] == pytest.approx(prev["at"] + lines[prev["line"]][1] + gap)
    said = cues[-1]["at"] + lines[cues[-1]["line"]][1]
    assert last["start"] < cues[-n_out]["at"] and length == last["end"] == pytest.approx(said + 1.1)
    assert [c["text"] for c in cues[-n_out:]] == [types.shown(x) for x in q["outro"]]
    # the Blender scene gets the held shot (and the hold block), nothing for a chart; other scenes refuse the key
    _, spec = types.scene_for(q, segs, int(round(length * types.FPS)), tmp_path, 1080, 1920, 8, cues, lines)
    assert spec["timeline"][-1].get("hold")
    scene = (ROOT / "render" / "types_scene.py").read_text()
    assert re.search(r"# --- hold .*?# --- end hold\n\n", scene, re.S), "build() strips the block when nothing holds"
    with pytest.raises(ValueError):
        types.scene_for({**FRACTURE, "end_on_shot": True}, segs, 10, tmp_path, 1080, 1920, 8, cues, lines)


def test_clear_key_only_changes_with_end_on_shot():
    q = _plain(BASE)
    assert types.clear_key({**q, "speed": 1.2, "hook_speed": 1.1, "end_seconds": 1.0}) == types.clear_key(q)
    assert types.clear_key({**q, "end_on_shot": True}) != types.clear_key(q)


STORIES = [q for q in ITEMS if is_story(q)]


def test_story_times_read_like_the_organ_blocks():
    """types.story_time (Dec 17) reads a time the way render/types_scene.py's Organ.T does: line starts and ends,
    the shot's end, an offset; with no line times, line i spans 2(i-1) to 2i seconds."""
    beat = {"beats": [[0.32, 2.5], [2.8, 5.0]], "end": 7.25}
    assert types.story_time(1.5, beat) == 1.5
    assert types.story_time("L2", beat) == 2.8 and types.story_time("E1+0.25", beat) == 2.75
    assert types.story_time("L2-0.3", beat) == 2.5 and types.story_time("END+4", beat) == 11.25
    assert types.story_time("L3", beat) == 2.8, "past the last line: the last line's times, as Organ.T"
    assert types.story_time("L3", None) == 4.0 and types.story_time("E3", None) == 6.0
    with pytest.raises(ValueError):
        types.story_time("L2+", beat)


@pytest.mark.parametrize("q", STORIES, ids=[q["id"] for q in STORIES])
def test_a_story_is_one_shot_with_well_formed_keys(q):
    """A one-shot story (fmt-types-105, 106): one type, its label empty (notes name things instead), opening straight
    on the hook with the same shot's key moment; every time is a number or a line reference to one of its own lines,
    and in seconds (in order) once the scene gets it; the camera keys hold a zoom, a turn and a body point; the sacs
    and flares are things the renderer draws, on parts the show has."""
    assert len(q["types"]) == 1 and q["skip_intro"] and q["flash_single"] and q["flash"] == [q["types"][0]["name"]]
    t = q["types"][0]
    s, got = t["show"], story_shows(q)[t["name"]]
    assert t["label"] == "" and t["sound"] == "none"
    n = len(t["lines"])
    refs = [k[0] for mv in s.get("moves", []) for k in mv["keys"]] + [k[0] for k in s.get("cam", [])] + \
        [k[0] for x in s.get("sacs", []) + s.get("flares", []) for k in x["keys"]] + \
        [w[0] for x in s.get("sacs", []) for w in x.get("wobble", [])] + [k[0] for k in s.get("sounds", [])] + \
        s.get("flash_window", [])
    for x in refs:
        if isinstance(x, str):
            assert TIME.fullmatch(x), x
            m = re.match(r"[LE](\d+)", x)
            assert not m or 1 <= int(m.group(1)) <= n, x
        else:
            assert isinstance(x, (int, float)), x
    for key in ("cam", "sounds"):
        ts = [k[0] for k in got.get(key, [])]
        assert all(isinstance(x, float) for x in ts) and ts == sorted(ts), key
    for x in got.get("sacs", []) + got.get("flares", []):
        ts = [k[0] for k in x["keys"]]
        assert ts == sorted(ts), x.get("name", x.get("parts"))
    assert got["flash_window"][0] < got["flash_window"][1]
    for k in s["cam"]:
        assert len(k) == 4 and 0.1 <= k[1] <= 1.5 and -45 <= k[2] <= 45 and len(k[3]) == 3
    known = set(s.get("parts") or PARTS[s["model"]]) | {b["name"] for b in s.get("bands", [])}
    for x in s.get("sacs", []):
        assert x["kind"] in ("capsule", "fluid", "gas") and len(x["size"]) == 3 and "xyz" in x["at"]
        assert all(len(k) in (2, 4) for k in x["keys"])
    for x in s.get("flares", []):
        assert set(x["parts"]) <= known and all(0 <= c <= 1 for c in x["color"]), x["parts"]
    assert all(k[1] in ("pop", "thud", "snap") for k in s.get("sounds", []))
    lumps = {x["name"] for x in s.get("organ", {}).get("lumps", [])}  # a ride's subject may be the drop it follows (144)
    assert set(s["clear_parts"]) <= known | {x["name"] for x in s.get("sacs", [])} | lumps | macro_built(s)


def test_only_stories_get_story_keys_and_empty_labels():
    """The opt-in keys stay off every other video: no other show carries STORY_KEYS or an empty label, and the scene
    gets exactly what it got before for them (tests/fixtures/types_timelines.json covers the specs)."""
    for q in ITEMS:
        if is_story(q):
            continue
        for t in q["types"]:
            assert t["label"], (q["id"], t["name"])
    src = (ROOT / "anatomy" / "types.py").read_text()
    assert 'text = re.sub(r"# --- sacs .*?# --- end sacs' in src and 'text = re.sub(r"# --- cam path .*?# --- end cam path' in src


# --- Dec 17, 2026: Instagram trial variants of proven hits (scripts/trial_b_bank.py) ----------------------------
TRIALS_B = [q for q in ITEMS if q.get("trial_of") in ("fmt-types-01", "fmt-types-44")]


@pytest.mark.parametrize("q", TRIALS_B, ids=[q["id"] for q in TRIALS_B])
def test_trial_variants_keep_the_teaching_and_change_the_opening(q):
    """A trial variant teaches exactly what its source teaches (same types, same lines), but has its own hook, title,
    first shot, ONE closing line and one more change (the voice speed or the order), and no ending screen over 2 s."""
    src = next(s for s in ITEMS if s["id"] == q["trial_of"])
    assert q["trial"] is True and q["variant"]
    swap = lambda x: x.replace("This bone carries most", "It carries most")  # noqa: E731  (whisper drops a line's first "It")
    assert {t["name"]: (t["label"], [swap(types.shown(x)) for x in t["lines"]]) for t in q["types"]} == \
        {t["name"]: (t["label"], [types.shown(x) for x in t["lines"]]) for t in src["types"]}
    assert q["hook"] != src["hook"] and q["hook_title"] != src.get("hook_title") and q["flash"][0] != src["flash"][0]
    assert all(n in {t["name"] for t in q["types"]} for n in q["flash"])
    assert len(q["outro"]) == 1 and 1 <= q["end_seconds"] <= 1.5
    assert q.get("speed", types.SPEED) > types.SPEED or [t["name"] for t in q["types"]] != [t["name"] for t in src["types"]]


# --- Dec 17, 2026: trial variants, batch D (scripts/trial_d_bank.py): the ankle hit with the six types re-ordered ----
TRIALS_D = [q for q in ITEMS if q.get("trial_of") == "fmt-types-10"]


@pytest.mark.parametrize("q", TRIALS_D, ids=[q["id"] for q in TRIALS_D])
def test_ankle_trial_variants_reorder_the_body_and_keep_the_teaching(q):
    """Instagram may flag a re-run as a duplicate, so besides a new hook, title and first shot each variant re-orders
    the six types (the body changes, not only the opening); the words of every type are the source's (the "fifth" line
    is split differently so whisper hears it), and "peroneal" follows "broken" ("that bump") and "fifth" follows
    "rolled" ("Roll your ankle")."""
    src = next(s for s in ITEMS if s["id"] == "fmt-types-10")
    words = lambda t: (t["label"], " ".join(types.shown(x) for x in t["lines"]))  # noqa: E731
    assert {t["name"]: words(t) for t in q["types"]} == {t["name"]: words(t) for t in src["types"]}
    names = [t["name"] for t in q["types"]]
    assert names != [t["name"] for t in src["types"]]
    assert names.index("broken") + 1 == names.index("peroneal") and names.index("rolled") < names.index("fifth")
    assert q["trial"] is True and q["variant"] and q["caption_clear"]
    assert q["hook"] != src["hook"] and q["hook_title"] != src.get("hook_title") and q["flash"][0] != src["flash"][0]
    assert q["flash"][0] != names[0] and len(q["outro"]) == 1 and 1 <= q["end_seconds"] <= 1.5
    assert q["outro"][0].startswith("Send this to")


def test_ankle_trial_siblings_differ_in_voice_speed_and_order():
    a, b = TRIALS_D
    assert [t["name"] for t in a["types"]] != [t["name"] for t in b["types"]]
    assert a.get("speed", types.SPEED) != b.get("speed", types.SPEED) and a["flash"][0] != b["flash"][0]


def test_backdrop_is_opt_in():
    """Dec 18 (fmt-types-135's look test): an item's "backdrop" swaps the studio's colours. Without it every shade is
    the gray studio as before: the same centre and corner colours, pixel for pixel."""
    assert types.BACKDROP == {"light": [[150, 154, 162], [86, 90, 98]], "dark": [[112, 116, 124], [34, 36, 42]],
                              "chart": [[62, 64, 68], [4, 4, 6]]}
    for light, black in ((True, False), (False, False), (False, True)):
        a = np.asarray(types.studio(108, 192, light, black))
        assert (a == np.asarray(types.studio(108, 192, light, black, backdrop=None))).all()
        assert (a == np.asarray(types.studio(108, 192, light, black, backdrop={}))).all()
        shade = "chart" if black else "light" if light else "dark"
        other = {shade: [[200, 120, 60], [20, 10, 5]]}
        assert not (a == np.asarray(types.studio(108, 192, light, black, backdrop=other))).all()
    for q in ITEMS:
        if "backdrop" not in q:
            continue
        assert set(q["backdrop"]) <= {"light", "dark", "chart"}
        for pair in q["backdrop"].values():
            assert len(pair) == 2 and all(len(c) == 3 and all(isinstance(v, int) and 0 <= v <= 255 for v in c) for c in pair)


def test_look_tests_change_only_the_look():
    """A look test ("look_test_of") is its original video with one change, the backdrop: same script, shots, labels,
    chart and outro; only its id, title (naming the look), youtube_title (the original's public title) and variant
    notes differ."""
    by = {q["id"]: q for q in ITEMS}
    for q in ITEMS:
        if "look_test_of" not in q:
            continue
        o = by[q["look_test_of"]]
        assert "backdrop" in q and "backdrop" not in o and q["variant"].startswith("look test")
        own = {"id", "title", "youtube_title", "variant", "look_test_of", "backdrop"}
        assert {k: v for k, v in q.items() if k not in own} == {k: v for k, v in o.items() if k not in own}
        assert q["title"].startswith(o["title"]) and q["youtube_title"] == f"{o['title']}: {o['question']}"


def test_nerve_tubes_are_opt_in_and_well_formed():
    """Dec 20 (fmt-types-145): the "nerves" block (thick glowing tubes with a squeeze and travelling glows) stays out of
    every other video's 3D key, and the foot-asleep story's nerves have times in order, glows inside the nerve, and a
    squeeze that is part of the nerve."""
    src = (ROOT / "anatomy" / "types.py").read_text()
    assert 'text = re.sub(r"# --- nerves .*?# --- end nerves' in src
    users = [q["id"] for q in ITEMS for t in q["types"] if t.get("show", {}).get("nerves")]
    assert sorted(set(users)) == ["fmt-types-145", "fmt-types-181"]  # (Dec 27: 181's arm nerves, from the atlas)
    q = next(x for x in ITEMS if x["id"] == "fmt-types-181")
    lines = [(Path("x"), 0.3 + 0.3 * len(types.shown(x).split())) for x in q["script"]]
    segs, cues, length = types.plan(q, lines)
    _, spec = types.scene_for(q, segs, int(round(length * types.FPS)), Path("/tmp/x"), 1080, 1920, 32, cues, lines)
    assert spec["shows"]
    for name, sh in spec["shows"].items():  # every tube still (no group: no tube crosses a moving joint), lit in order
        for n in sh["nerves"]:
            rs = [r for _, r in n["radius"]] if isinstance(n["radius"], list) else [n["radius"]]
            assert "group" not in n and len(n["path"]) >= 3 and max(rs) >= 0.003, (name, n["name"])
            for g in n["glows"]:
                for key in ("keys", "centre"):
                    ts = [k[0] for k in g.get(key, [])]
                    assert all(isinstance(x, float) for x in ts) and ts == sorted(ts), (name, n["name"], key)
    q = next(x for x in ITEMS if x["id"] == "fmt-types-145")
    t = q["types"][0]
    got = story_shows(q)[t["name"]]
    assert [n["name"] for n in got["nerves"]] == ["Sciatic nerve", "Tibial nerve", "Common fibular nerve"]
    for n in got["nerves"]:
        assert len(n["path"]) >= 4 and all(len(p) == 3 for p in n["path"])
        assert all(r[1] >= 0.004 for r in n["radius"]), "thick enough to read at phone size"
        for g in n["glows"] + ([n["squeeze"]] if n.get("squeeze") else []):
            for key in ("keys", "centre"):
                ts = [k[0] for k in g.get(key, [])]
                assert all(isinstance(x, float) for x in ts) and ts == sorted(ts), (n["name"], key)
            assert all(0 <= c <= 1 for c in g.get("color", [0])), n["name"]
            lo, hi = g.get("u", [0.0, 1.0])
            assert 0 <= lo < hi <= 1.0, n["name"]
        assert all(0 <= u <= 1 for u in n.get("squeeze", {}).get("u", [0, 1]))


def test_stage_is_opt_in(tmp_path):
    """Dec 20 (fmt-types-144's warm look): an item's "stage" passes the 3D studio's light strengths and colours to
    render/types_scene.py. Without it the Blender spec is exactly what it was; unknown keys are refused; build() keeps
    the "stage colours" block out of the 3D cache key unless a colour is set; items use only the known keys."""
    q = _plain(BASE)
    lines = [(Path("x"), 2.0)] * len(q["script"])
    segs, cues, length = types.plan(q, lines)
    _, spec0 = types.scene_for(q, segs, 10, tmp_path, 1080, 1920, 8, cues, lines)
    assert not set(types.STAGE_KEYS) & set(spec0)
    stage = {"key": 150, "key_rgb": [1.0, 0.85, 0.7], "world_rgb": [0.4, 0.33, 0.3]}
    _, spec = types.scene_for({**q, "stage": stage}, segs, 10, tmp_path, 1080, 1920, 8, cues, lines)
    assert {k: v for k, v in spec.items() if k not in stage} == spec0 and all(spec[k] == v for k, v in stage.items())
    with pytest.raises(ValueError):
        types.scene_for({**q, "stage": {"sun": 3}}, segs, 10, tmp_path, 1080, 1920, 8, cues, lines)
    src = (ROOT / "anatomy" / "types.py").read_text()
    assert 'text = re.sub(r"# --- stage colours .*?# --- end stage colours' in src
    block = re.search(r"# --- stage colours .*?# --- end stage colours", (ROOT / "render" / "types_scene.py").read_text(), re.S)
    assert all(f'"{k}"' in block.group(0) or k[:-4] in block.group(0) for k in types.STAGE_RGB)
    for x in ITEMS:
        if "stage" in x:
            assert x.get("scene") == "parts" and set(x["stage"]) <= set(types.STAGE_KEYS), x["id"]
            for k in types.STAGE_RGB:
                assert k not in x["stage"] or (len(x["stage"][k]) == 3 and all(0 <= v <= 1 for v in x["stage"][k]))


MACRO_ITEMS = {"fmt-types-144", "fmt-types-158", "fmt-types-159"}  # 158, 159: with "deep" (Dec 22)
MACRO_KEYS = {"eye", "face", "skin", "blink", "lashes", "tissue", "bumps", "paths", "lumens", "menisci", "fades", "glows", "drops", "trains", "lights",
              "cam", "hook_cam", "rides", "cam_light", "fstop"}


def test_only_fmt_144_uses_the_macro_blocks_and_others_keep_their_keys():
    """Dec 21 (fmt-types-144 rebuilt in detail): render/types_scene.py's "macro", "flycam" and "flylens" blocks run only
    for a show with "macro"; build() strips all three from every other video's 3D cache key, and the script with them
    stripped is exactly the script before they existed (so no earlier video re-renders or changes)."""
    users = {q["id"] for q in PARTS_ITEMS for t in q["types"] if t["show"].get("macro")}
    users |= {q["id"] for q in PARTS_ITEMS for h in q.get("hook_shows", {}).values() if h["show"].get("macro")}
    assert users == MACRO_ITEMS
    text = (ROOT / "render" / "types_scene.py").read_text()
    for block in types.MACRO_BLOCKS:
        assert len(re.findall(rf"# --- {block} .*?# --- end {block}\n\n", text, re.S)) == 1, block
    stripped = text
    for block in types.MACRO_BLOCKS + types.DEEP_BLOCKS:  # the deep block (Dec 22) builds on the macro helpers
        stripped = re.sub(rf"# --- {block} .*?# --- end {block}\n\n", "", stripped, flags=re.S)
    assert "mx_" not in stripped and "FLY" not in stripped and '"macro"' not in stripped
    src = (ROOT / "anatomy" / "types.py").read_text()
    assert 'if not any(sh.get("macro") for sh in shows):' in src and "for block in MACRO_BLOCKS:" in src


@pytest.mark.parametrize("qid", sorted(MACRO_ITEMS))
def test_macro_keys_are_well_formed(qid):
    """A "macro" block uses only the keys the renderer reads; its times are line references of its own lines or
    numbers; every path it names exists and has at least two points; positions along a path are fractions in order;
    camera keys carry a camera point, a target and a lens; rides stay inside their window."""
    q = next(x for x in ITEMS if x["id"] == qid)
    t = q["types"][0]
    mc, n = t["show"]["macro"], len(t["lines"])
    assert set(mc) <= MACRO_KEYS, set(mc) - MACRO_KEYS
    paths = mc.get("paths", {})
    assert all(len(p) >= 2 and all(len(x) == 3 for x in p) for p in paths.values())
    lines = [(Path("x"), 0.3 + 0.3 * len(types.shown(x).split())) for x in q["script"]]  # as story_shows voices them
    beat = types.beats(q, *types.plan(q, lines)[:2], lines, every=True)[t["name"]]

    def secs(x):
        if isinstance(x, str):
            assert TIME.fullmatch(x), x
            m = re.match(r"[LE](\d+)", x)
            assert not m or 1 <= int(m.group(1)) <= n, x
        return types.story_time(x, beat)

    for d in mc.get("drops", []):
        assert d["path"] in paths and d.get("frac")
        ts, vs = [secs(k[0]) for k in d["at"]], [k[1] for k in d["at"]]
        assert ts == sorted(ts) and vs == sorted(vs) and 0 <= vs[0] and vs[-1] <= 1.0, d["name"]
        assert [secs(k[0]) for k in d["grow"]] == sorted(secs(k[0]) for k in d["grow"])
    for x in mc.get("trains", []) + mc.get("lumens", []):
        assert x["path"] in paths, x["name"]
    for lu in mc.get("lumens", []):
        assert len(lu["r"]) == len(paths[lu["path"]]) and all(0 < r < 0.008 for r in lu["r"])
    for f in mc.get("fades", []):
        ts = [secs(k[0]) for k in f["keys"]]
        assert ts == sorted(ts) and all(0 <= k[1] <= 1 for k in f["keys"])
    for key in ("cam", "hook_cam"):
        ks = mc.get(key, [])
        ts = [secs(k[0]) if key == "cam" else k[0] for k in ks]
        assert ts == sorted(ts) and len(set(ts)) == len(ts), key
        for k in ks:
            assert len(k) in (4, 5) and len(k[1]) == 3 and len(k[2]) == 3 and 10 <= k[3] <= 200, k
            assert math.dist(k[1], k[2]) > 0.003, k  # the camera isn't on top of what it looks at
    for r in mc.get("rides", []):
        t0, t1 = secs(r["t"][0]), secs(r["t"][1])
        ss = [(secs(k[0]), k[1]) for k in r["s"]]
        assert r["path"] in paths and t0 < t1 and all(t0 - 1e-6 <= a <= t1 + 1e-6 for a, _ in ss)
        assert [v for _, v in ss] == sorted(v for _, v in ss) and all(0 <= v <= 1 for _, v in ss)
    if mc.get("blink"):
        assert set(mc["blink"]["parts"]) <= set(t["show"]["parts"]) | macro_built(t["show"]) and 0 < mc["blink"]["angle"] <= 60
    assert set(mc.get("tissue", {})) <= set(t["show"]["parts"])
    assert set(mc.get("skin", {}).get("parts", [])) <= set(t["show"]["parts"]) | macro_built(t["show"])


def test_macro_show_without_macro_is_unchanged(tmp_path):
    """The engine passes a "macro" block through untouched (the scene resolves its times), so a show without one gets
    exactly the spec it got before (covered for every recorded item by test_items_without_skip_intro_render_as_before)
    and one with it differs only by that key."""
    q = next(x for x in ITEMS if x["id"] == "fmt-types-144")
    lines = [(Path("x"), 2.0)] * len(q["script"])
    segs, cues, length = types.plan(q, lines)
    _, spec = types.scene_for(q, segs, 10, tmp_path, 1080, 1920, 8, cues, lines)
    bare = {**q, "types": [{**q["types"][0], "show": {k: v for k, v in q["types"][0]["show"].items() if k != "macro"}}]}
    _, spec0 = types.scene_for(bare, segs, 10, tmp_path, 1080, 1920, 8, cues, lines)
    name = q["types"][0]["name"]
    assert {k: v for k, v in spec["shows"][name].items() if k != "macro"} == spec0["shows"][name]
    assert spec["shows"][name]["macro"] == q["types"][0]["show"]["macro"]


DEEP_ITEMS = {"fmt-types-158", "fmt-types-159"}


def test_only_the_premium_videos_use_the_deep_block_and_others_keep_their_keys():
    """Dec 22 (fmt-types-158 and 159, the premium immersive look): render/types_scene.py's "deep" block (the procedural
    long bone, the ACL's fibres, detailed atlas bones) runs only for a show with "deep"; build() strips it from every
    other video's 3D cache key, and with it stripped the script is exactly the one before it existed (no "dp_" code or
    "longbone" model left), so no earlier video (fmt-types-144's eye included) re-renders or changes."""
    users = {q["id"] for q in PARTS_ITEMS for t in q["types"] if t["show"].get("deep")}
    users |= {q["id"] for q in PARTS_ITEMS for h in q.get("hook_shows", {}).values() if h["show"].get("deep")}
    assert users == DEEP_ITEMS
    text = (ROOT / "render" / "types_scene.py").read_text()
    for block in types.DEEP_BLOCKS:
        assert len(re.findall(rf"# --- {block} .*?# --- end {block}\n\n", text, re.S)) == 1, block
    stripped = text
    for block in types.DEEP_BLOCKS:
        stripped = re.sub(rf"# --- {block} .*?# --- end {block}\n\n", "", stripped, flags=re.S)
    assert "dp_" not in stripped and "longbone" not in stripped and '"deep"' not in stripped
    stripped = re.sub(r"# --- chart nerves .*?# --- end chart nerves\n\n", "", stripped, flags=re.S)  # (Dec 28, 181)
    stripped = re.sub(r"# --- chart tissue .*?# --- end chart tissue\n\n", "", stripped, flags=re.S)  # (Dec 31, 194)
    assert "# --- end nerves\n\n# --- macro" in stripped  # it sits whole between two blocks
    src = (ROOT / "anatomy" / "types.py").read_text()
    assert 'if not any(sh.get("deep") for sh in shows):' in src and "for block in DEEP_BLOCKS:" in src
    for q in PARTS_ITEMS:  # the procedural long bone belongs to the deep block
        if q["id"] not in DEEP_ITEMS:
            assert all(t["show"]["model"] != "longbone" for t in q["types"]), q["id"]


DEEP_KEYS = {"bone", "acl", "pcl", "bones", "soft"}
BONE_KEYS = {"crack", "crack_glow", "grow", "stage", "remodel", "show", "bleed"}
ACL_KEYS = {"part", "femur", "tibia", "fascicles", "per", "r", "twist", "crimp", "tear", "load", "show", "graft", "seed"}


@pytest.mark.parametrize("qid", sorted(DEEP_ITEMS))
def test_deep_keys_are_well_formed(qid):
    """A "deep" block uses only the keys the renderer reads; every time is a number or a line reference to one of its
    own lines and the keys run in time order; values stay in range (crack and grow 0-1, the callus's stage 0-3); the
    parts it names exist (the long bone's own, or the atlas model's); the ACL's tear groups snap in order."""
    q = next(x for x in ITEMS if x["id"] == qid)
    t = q["types"][0]
    s, dp, n = t["show"], t["show"]["deep"], len(t["lines"])
    assert set(dp) <= DEEP_KEYS, set(dp) - DEEP_KEYS
    lines = [(Path("x"), 0.3 + 0.3 * len(types.shown(x).split())) for x in q["script"]]
    beat = types.beats(q, *types.plan(q, lines)[:2], lines, every=True)[t["name"]]

    def secs(x):
        if isinstance(x, str):
            assert TIME.fullmatch(x), x
            m = re.match(r"[LE](\d+)", x)
            assert not m or 1 <= int(m.group(1)) <= n, x
        return types.story_time(x, beat)

    def ordered(ks, lo=0.0, hi=1.0):
        ts = [secs(k[0]) for k in ks]
        assert ts == sorted(ts) and all(lo <= k[1] <= hi for k in ks), ks

    parts = set(s.get("parts") or (LONGBONE if s["model"] == "longbone" else PARTS[s["model"]]))
    if dp.get("bone"):
        b = dp["bone"]
        assert s["model"] == "longbone" and set(b) <= BONE_KEYS, set(b) - BONE_KEYS
        for k in ("crack", "grow", "remodel"):
            ordered(b.get(k, []))
        ordered(b.get("stage", []), 0.0, 3.0)
        ordered(b.get("crack_glow", []), 0.0, 20.0)
        ordered(b.get("bleed", []), 0.0, 10.0)
        assert set(b.get("show", {})) <= set(LONGBONE)
        for ks in b.get("show", {}).values():
            ordered(ks)
        for mv in s.get("moves", []):
            assert set(mv["parts"]) <= set(LONGBONE)
    if dp.get("pcl"):  # never torn: the same fibres without a tear
        assert set(dp["pcl"]) <= ACL_KEYS - {"tear", "load", "graft", "show"} and dp["pcl"]["part"] in parts
    if dp.get("acl"):
        a = dp["acl"]
        assert set(a) <= ACL_KEYS, set(a) - ACL_KEYS
        assert {a["part"], a["femur"], a["tibia"]} <= parts
        gs = [secs(x) for x in a["tear"]["groups"]]
        assert gs == sorted(gs) and len(set(gs)) == len(gs) and 0 < a["tear"]["at"][0] < a["tear"]["at"][1] < 1
        ordered(a.get("load", []))
        ordered(a.get("show", []))
        if a.get("graft"):
            ordered(a["graft"]["show"])
            ordered(a["graft"].get("glow", []), 0.0, 3.0)
        assert 0 < a["r"] < 0.001 and 0 <= a["twist"] <= 180
    for n_, facing in dp.get("bones", {}).items():
        assert n_ in parts and set(facing) <= parts
    assert set(dp.get("soft", {})) <= parts and set(dp.get("soft", {}).values()) <= {"meniscus", "ligament"}


def test_riding_spans_are_opt_in():
    """Dec 23 (fmt-types-168's brachioradialis): "ride" on a span blends its two ends exactly, for a muscle that swings
    far. Only the movement videos from 168 on use it, so every earlier video's muscles stay as they rendered."""
    used = {q["id"] for q in ITEMS for t in q["types"] for s in t.get("show", {}).get("spans", []) if "ride" in s}
    # (Dec 28: fmt-types-185's whiplash shot reuses 164's neck chain and its riding muscles)
    assert used and used <= {"fmt-types-168", "fmt-types-164", "fmt-types-167", "fmt-types-185", "fmt-types-188", "fmt-types-194"}


# --- Dec 24, 2026: fmt-types-172, the trial reel of 148 with a new opening (scripts/shoulder_trial_bank.py) ---------
def _looks_from(show):
    """Where the camera sits, as a unit vector in body coordinates (the scene turns the body by "orient", Euler XYZ, and
    looks at it from the front, 4 degrees up: render/types_scene.py look())."""
    a, b, c = (math.radians(v) for v in show["orient"])
    rx = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]])
    ry = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]])
    rz = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]])
    e = math.radians(4)
    return (rz @ ry @ rx).T @ np.array([0, -math.cos(e), math.sin(e)])


def test_shoulder_trial_is_fresh_footage_with_the_same_teaching():
    """fmt-types-172 rebuilds 148 for an Instagram trial (Yashas, Dec 24): the trials that re-cut posted footage (114,
    123, 125) reached almost nobody, so every camera is new (at least 25 degrees from 148's for the same movement, and
    from every other shot of 148), the order is new (abduction first, the hook's question), there is no montage (one
    opening shot of its own), and it teaches the same six movements and main movers with one closing line."""
    q = next(x for x in ITEMS if x["id"] == "fmt-types-172")
    src = next(x for x in ITEMS if x["id"] == "fmt-types-148")
    assert q["trial"] is True and q["trial_of"] == src["id"] and q["variant"] and q.get("value") is None
    assert sorted(t["name"] for t in q["types"]) == sorted(t["name"] for t in src["types"])
    assert [t["name"] for t in q["types"]] != [t["name"] for t in src["types"]] and q["types"][0]["name"] == "abduction"
    assert {t["name"]: t["chart"][1:] for t in q["types"]}["adduction"] == ["pectoralis major"]
    for t in q["types"]:
        s = next(x for x in src["types"] if x["name"] == t["name"])
        assert t["show"]["model"] == s["show"]["model"] == "shoulder_mm"
        assert set(t["show"]["organ"]["glow"][0]["parts"]) == set(s["show"]["organ"]["glow"][0]["parts"])
        if t["name"] != "abduction":  # abduction answers the hook first: the same two facts, the other way round
            assert t["lines"][1:] == s["lines"][1:]
    shots148 = [_looks_from(t["show"]) for t in src["types"]]
    for name, show in [(t["name"], t["show"]) for t in q["types"]] + [("lift", q["hook_shows"]["lift"]["show"])]:
        v = _looks_from(show)
        near = min(math.degrees(math.acos(min(1.0, float(v @ w)))) for w in shots148)
        assert near >= 25, (name, near)
    assert q["flash"] == ["lift"] and q["flash_single"] and q["hook_shows"]["lift"]["own"]
    assert q["hook"] != src["hook"] and q["hook_title"] != src["hook_title"] and len(q["outro"]) == 1
    assert q["backdrop"] == {"chart": types.BACKDROP["light"]} and q["chart_big"]
    cap = series.caption(types.info({**q, "music": "x"}, 55))
    head = cap.split("\n\n#")[0].splitlines()
    assert head[-1] == "More every day → @the.anatomy.ace" and "Follow for" not in cap
    assert len(re.findall(r"#\w+", cap)) <= 5 and not re.search(r"#\d", cap)


def test_chart_big_and_caption_follow_are_opt_in():
    """Dec 24 (fmt-types-172): "chart_big" (bigger, bold chart names and lines) and "caption_follow" (the caption's last
    line before the hashtags) change only the items that set them."""
    assert types.cells(6) == types.cells(6, 0, 78)
    users = {q["id"] for q in ITEMS if q.get("chart_big") or q.get("caption_follow")}
    assert users == {"fmt-types-172"}
    rows = [["Abduction", "deltoid", "supraspinatus"], ["Adduction", "pectoralis major"]]
    for big in (False, True):
        img = Image.new("RGB", (1080, 1920))
        types.chart_label(ImageDraw.Draw(img), (540, 900), rows[0], 1.0, 1.0, 300, big)
        ys = np.nonzero(np.asarray(img).sum(axis=(1, 2)))[0]
        if big:  # all three rows fit the room big_label_h leaves, below the 12 px gap
            assert ys.max() - 900 <= types.big_label_h(rows) - 12
        else:  # exactly the old drawing
            ref = Image.new("RGB", (1080, 1920))
            types.chart_label(ImageDraw.Draw(ref), (540, 900), rows[0], 1.0, 1.0, 300)
            assert (np.asarray(img) == np.asarray(ref)).all()
    # the big chart's bottom row still ends above the closing caption, every cell inside the safe area
    q = next(x for x in ITEMS if x["id"] == "fmt-types-172")
    room = types.big_label_h([t["chart"] for t in q["types"]])
    for cx, y, w, h in types.cells(len(q["types"]), 0, room):
        assert y + h + room <= types.CHART_CAPTION_Y - 62 * 3 / 2 and cx - w / 2 >= make.SAFE_LEFT
        if y + h + room > 1100:
            assert cx + w / 2 <= make.SAFE_RIGHT_LOW
    base = {"id": "x", "format": "types", "hook": "h", "question": "q?", "why": "w", "send": "s", "credit": "c"}
    assert series.caption(base).split("\n\n#")[0].splitlines()[-1] == series.FOLLOW["formats"]
    assert series.caption({**base, "caption_follow": "More every day"}).split("\n\n#")[0].splitlines()[-1] == "More every day"


def _banner_before_dec26(img, text, fade, s):
    """types.banner as it drew every hook title before "hook_title_scale" (Dec 26): the reference for items without it."""
    d = ImageDraw.Draw(img)
    for size in range(104, 40, -2):
        f = types.font("Montserrat.ttf", int(size * s), 900)
        rows = types.wrap(d, text, f, int(840 * s))
        if len(rows) <= 3 and max(d.textlength(r, font=f) for r in rows) <= 840 * s:
            break
    col = tuple(int(255 * fade) for _ in range(3))
    for j, row in enumerate(rows):
        d.text((img.width / 2, (318 + j * size * 1.08) * s), row, font=f, fill=col, anchor="mt",
               stroke_width=max(1, int(7 * s)), stroke_fill=(14, 14, 18))


def test_hook_title_scale_and_chart_gap_are_opt_in():
    """Dec 26 (Yashas's review of 178): "hook_title_scale" (a hook title 30%+ bigger) and "chart_gap" (more room
    between a chart row's lines and the pictures under it) change only the items that set them: every other item's
    hook title draws pixel for pixel as before, and its chart cells are the old ones."""
    users = {q["id"] for q in ITEMS if "hook_title_scale" in q or "chart_gap" in q}
    assert users == {"fmt-types-177", "fmt-types-178", "fmt-types-179", "fmt-types-181", "fmt-types-182"}
    for q in ITEMS:
        if q.get("hook_title") and "hook_title_scale" not in q:
            a, b = Image.new("RGB", (540, 960)), Image.new("RGB", (540, 960))
            types.banner(a, q["hook_title"], 1.0, 0.5, q.get("hook_title_scale", 1.0))
            _banner_before_dec26(b, q["hook_title"], 1.0, 0.5)
            assert (np.asarray(a) == np.asarray(b)).all(), q["id"]
    assert types.cells(4) == types.cells(4, 0, 78, 26) and types.cells(6, 0, 78) == types.cells(6, 0, 78, 26)
    for q in ITEMS:  # the bigger title: at least 30% taller than the old largest size, still inside x 120-960
        if "hook_title_scale" in q:
            two = types.font("Montserrat.ttf", int(round(104 * q["hook_title_scale"])), 900)
            rows2 = types.wrap(ImageDraw.Draw(Image.new("RGB", (8, 8))), q["hook_title"], two, 840)
            # 30% bigger, or (Dec 27, 177 v4: "WHO LIFTS / YOUR ARM?") at least 20% bigger when that keeps it to two
            # lines and 1.3 would break it into three
            # or (Dec 28, 181: "ROCK PAPER / SCISSORS / NERVE TEST") above the usual size and the largest that keeps its
            # three rows inside 840 px: 2 px bigger takes a fourth row
            d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
            size = int(round(104 * q["hook_title_scale"]))
            rows_at = lambda z: types.wrap(d, q["hook_title"], types.font("Montserrat.ttf", z, 900), 840)  # noqa: E731
            largest = q["hook_title_scale"] > 1.1 and len(rows_at(size)) == 3 and len(rows_at(size + 2)) > 3
            # or (Dec 28, 182 review: "7 MOVES YOU / DO EVERY DAY" on 2 lines, as big as fits) the largest size that keeps
            # it to two rows: 2 px bigger takes a third (the usual 104 would already break it into three)
            two_max = len(rows_at(size)) == 2 and len(rows_at(size + 2)) > 2 and len(rows_at(104)) > 2
            assert q["hook_title_scale"] >= 1.3 or (q["hook_title_scale"] >= 1.2 and len(rows2) == 2) or largest or two_max, q["id"]
            img = Image.new("RGB", (1080, 1920))
            types.banner(img, q["hook_title"], 1.0, 1.0, q["hook_title_scale"])
            px = np.nonzero(np.asarray(img).sum(axis=(0, 2)))[0]
            py = np.nonzero(np.asarray(img).sum(axis=(1, 2)))[0]
            assert px.min() >= 120 - 8 and px.max() <= 960 + 8 and py.min() >= 300, q["id"]
            f = types.font("Montserrat.ttf", 135 if not (largest or two_max) else size, 900)
            assert all(ImageDraw.Draw(img).textlength(r, font=f) <= 840 for r in
                       types.wrap(ImageDraw.Draw(img), q["hook_title"], f, 840)), q["id"]  # it fits at 135 (104 x 1.3)
            assert len(types.wrap(ImageDraw.Draw(img), q["hook_title"], f, 840)) <= 3, q["id"]


def test_chart_lead_is_opt_in_and_reads_as_a_study_sheet():
    """Dec 28 (the 181 review: the end grid said "4 SIGNS, 4 NERVES" but showed one nerve lit and the names small):
    "chart_lead" draws each cell's nerve as a big amber headline, the sign's name with its icon, the muscle smaller;
    "chart_keep" crops a picture's arm shorter so the hand is bigger; "hook_caption_y" lowers the hook's captions off
    the hand. Only 181 uses them; every other chart and caption draws as before."""
    users = {q["id"] for q in ITEMS if q.get("chart_lead") or q.get("hook_caption_y")
             or any("chart_keep" in t or "chart_rotate" in t for t in q.get("types", []))}
    assert users == {"fmt-types-181", "fmt-types-182", "fmt-types-183", "fmt-types-184", "fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-194"}  # (182, 183, 184: the same layout)
    assert {q["id"] for q in ITEMS if q.get("chart_lead_fit")} == {"fmt-types-182", "fmt-types-183", "fmt-types-184", "fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-194"}
    for q in [x for x in ITEMS if x.get("hook_caption_y")]:  # the hook's subtitle, however many rows, in the safe area
        for said in q.get("hook_lines") or [q["hook"]]:  # (a phrased hook shows one phrase at a time: fmt-types-194)
            rows = types.wrap(ImageDraw.Draw(Image.new("RGB", (8, 8))), types.shown(said), types.CAPTION(52), types.CAPTION_W)
            assert q["hook_caption_y"] + 62 * len(rows) / 2 <= make.SAFE_BOTTOM, q["id"]
    q = next(x for x in ITEMS if x["id"] == "fmt-types-181")
    assert q["chart_lead"] and all(t.get("icon") and 0.4 <= t["chart_keep"] <= 1 for t in q["types"])
    assert types.CHART_CAPTION_Y - 62 * 3 / 2 >= 1400
    rows = [t["chart"] for t in q["types"]]
    assert [r[0] for r in rows] == ["MEDIAN", "RADIAL", "ULNAR", "ANTERIOR\nINTEROSSEOUS"]  # the nerve, big
    assert [r[1] for r in rows] == ["Rock", "Paper", "Scissors", "OK sign"]
    cells = types.cells(len(rows), 0, types.lead_rooms(rows))
    assert len({round(h, 3) for *_, h in cells}) == 1 and all(h >= 280 for *_, h in cells)
    for row, t, (cx, y, w, h) in zip(rows, q["types"], cells):
        img = Image.new("RGB", (1080, 1920))
        types.chart_lead_label(img, (cx, y + h + 12), row, t["icon"], 1.0, 1.0, w)
        a = np.asarray(img)
        ys, xs = np.nonzero(a.sum(axis=2))
        assert ys.min() >= y + h + 12 - types.CHART_LEAD["stroke"] - 1 and ys.max() <= y + h + types.lead_label_h(row), t["name"]
        assert xs.min() >= cx - w / 2 and xs.max() <= cx + w / 2, t["name"]
        assert ys.max() <= 1100 or xs.max() <= make.SAFE_RIGHT_LOW, t["name"]  # clear of the like/comment column
        amber = (a[..., 0] > 200) & (a[..., 1] > 130) & (a[..., 1] < 210) & (a[..., 2] < 120)
        assert amber[int(y + h + 12):int(y + h + 12 + 64)].sum() > 800, t["name"]  # the headline is amber and big
        f = types.BOLD(types.CHART_LEAD["sizes"][0])
        size = types.CHART_LEAD["sizes"][0]
        while ImageDraw.Draw(img).textlength(max(row[0].split("\n"), key=len), font=types.BOLD(size)) > w - 8:
            size -= 1
        assert size >= 44 and f, t["name"]  # readable on a phone without zooming
    assert y + h + types.lead_label_h(rows[-1]) <= types.CHART_CAPTION_Y - 62 * 3 / 2
    pic = Image.new("RGBA", (100, 200), (255, 255, 255, 255))
    assert types.keep_top(pic, None) is pic
    kept = types.keep_top(pic, 0.6)
    assert kept.size == (100, 120) and kept.getpixel((50, 10))[3] == 255 and kept.getpixel((50, 119))[3] < 30
    src = inspect.getsource(types.build)
    assert 'low = q.get("hook_caption_y") if sg["kind"] == "flash" or sg.get("hook") else None' in src
    assert 'if q.get("chart_lead") else None' in src and 'chart_pic(Image.open(' in src
    assert types.chart_pic(pic, {}).size == pic.size and types.chart_pic(pic, {"chart_rotate": 90}).size == (200, 100)
    assert all(abs(t.get("chart_rotate", 0)) <= 60 for t in q["types"])
    # 182 (Dec 28): the same words share one headline across the jaw's and the shoulder blade's cells; each cell's pair
    # in amber, readable, the move and the bone under it, and every headline line sized together
    q2 = next(x for x in ITEMS if x["id"] == "fmt-types-182")
    rows2 = [t["chart"] for t in q2["types"]]
    boxes2 = types.cells(len(rows2), q2.get("chart_bottom", 0), types.lead_rooms(rows2))
    heads = types.lead_heads(rows2, boxes2)
    assert [h is not None for h in heads] == [True, True, True, True, False, False, False]
    assert all(len(r) == 3 for r in rows2) and len({round(h, 3) for *_, h in boxes2}) == 1
    d2 = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    for row, h, (cx, y, w, hh) in zip(rows2, heads, boxes2):
        hw = h[1] if h else w
        size = types.CHART_LEAD["sizes"][0]
        while max(d2.textlength(x, font=types.BOLD(size)) for x in row[0].split("\n")) > hw - 8:
            size -= 1
        assert size >= 34, row  # the pair readable on a phone (4 across, the shared headline spans two cells)
    assert _send_line_top(q2) - _chart_text_bottom(q2) >= 4
    # the grid-only thicker nerves and fainter muscles (render/types_scene.py "chart nerves"): 181 only, and the block is
    # left out of every other 3D cache key
    assert {x["id"] for x in PARTS_ITEMS for t in x["types"]
            if t["show"].get("chart_nerve_scale") or t["show"].get("chart_alpha")} == {"fmt-types-181"}
    text = (ROOT / "render" / "types_scene.py").read_text()
    assert len(re.findall(r"# --- chart nerves .*?# --- end chart nerves\n\n", text, re.S)) == 1
    assert 'text = re.sub(r"# --- chart nerves .*?# --- end chart nerves' in inspect.getsource(types)


@pytest.mark.parametrize("q", [q for q in PARTS_ITEMS if int(q["id"].rsplit("-", 1)[1]) >= 182
                               and any(mv.get("keys2") for t in q["types"] for mv in t["show"].get("moves", []))],
                         ids=lambda q: q["id"])
def test_a_pair_plays_its_second_move_after_its_first(q):
    """Dec 28 (182's muted test: the second move of every pair never played): paired() appends each move's "keys2"
    at the switch, so the first move's keys must all end before it, or the keys run out of order (Blender sorts them
    by frame, and a late hold key pulls the bone back). Checked at the stills' timing (2.2 s a line) and at a fast
    1.5 s a line, for items from 182 on (older posted items, 60 to 140, are left as they rendered)."""
    for secs in (2.2, 1.5):
        segs, _, _ = types.plan(q, [(Path("x"), secs)] * len(q["script"]))
        for t in q["types"]:
            sw = next((sg.get("switch") for sg in segs if sg.get("name") == t["name"]), None)
            for mv in types.paired(t["show"], sw)["moves"]:
                times = [k[0] for k in mv["keys"]]
                assert times == sorted(times), (t["name"], secs)


def test_pointer_check_fails_a_dot_under_the_subtitle():
    """Dec 28 (the 181 check: at 0:44 the subtitle covered the FLEXOR POLLICIS LONGUS dot): pointer_check fails a
    label's or note's dot, or its leader's last 20 px, inside the subtitle's text box; a dot well above passes."""
    from anatomy import pointer_check as P
    q = next(x for x in PARTS_ITEMS if x["id"] == "fmt-types-182")
    lines = [(Path("x"), 2.2)] * len(q["script"])
    segs, cues, _ = types.plan(q, lines)
    sg = next(s for s in segs if s["kind"] == "type")
    cue = next(c for c in cues if sg["start"] <= c["at"] < sg["end"])
    k = str(int((cue["at"] + 0.5) * types.FPS))
    box = P.caption_box(cue["text"], q.get("caption_y", types.CAPTION_Y))
    low = {k: {"label": sg["name"], "xy": [540, (box[1] + box[3]) / 2]}}
    high = {k: {"label": sg["name"], "xy": [540, box[1] - 80]}}
    assert not P.caption_dot_checks(q, low, segs, cues, lines), "182's step tags have no dot (no_leaders)"
    q = {k: v for k, v in q.items() if k != "no_leaders"}
    assert P.caption_dot_checks(q, low, segs, cues, lines) and not P.caption_dot_checks(q, high, segs, cues, lines)
    assert box[0] < 540 < box[2] and P.CAP_MARGIN >= 4 and P.CAP_LEAD >= 20
    assert "LAST_CAPDOTS[:] = caption_dot_checks(" in inspect.getsource(P.check)


def test_flash_zoom_and_drop_are_opt_in_and_used_only_by_182():
    """Dec 28 (182's first stills: the big hook title sat on the clavicle, the spine and the hand): in a "flash_close"
    hook montage a show's "flash_zoom" widens its shot and "flash_drop" lowers its focus, so the moving bone clears the
    title; the step shots and every other video's hook are framed as before (aim()'s default oy is 0.07). (183's
    supraspinatus, its arm lifted out to the side, sits a little higher: a small negative drop.)"""
    users = {q["id"] for q in PARTS_ITEMS for t in q["types"] if "flash_zoom" in t["show"] or "flash_drop" in t["show"]}
    assert users == {"fmt-types-180", "fmt-types-182", "fmt-types-183", "fmt-types-184", "fmt-types-187", "fmt-types-189", "fmt-types-190", "fmt-types-195"}  # (183, 184: the same hook layout)
    for q in [x for x in PARTS_ITEMS if x["id"] in {"fmt-types-182", "fmt-types-183"}]:  # (184 frames its own, as on main)
        assert q["flash_close"]
        for t in q["types"]:
            if "flash_zoom" in t["show"]:
                assert t["name"] in q["flash"] and 1.0 <= t["show"]["flash_zoom"] <= 2.0 and -0.05 <= t["show"]["flash_drop"] <= 0.2
    src = (ROOT / "render" / "types_scene.py").read_text()
    assert 'd = WIDE_D * sh.zoom * sh.s.get("flash_zoom", 1.0) * (1.08 - 0.12 * (k - fa) / max(1, fb - fa))' in src
    assert 'cams[k] = look(aim(fp, d, oy=0.07 - sh.s.get("flash_drop", 0.0)), d)' in src
    assert 'fp = Matrix.Rotation(ft, 4, "Z") @ world_focus(sh) if ft else world_focus(sh)' in src
    assert "def aim(point, d, ox=-0.06, oy=0.07):" in src


def test_flash_turn_is_opt_in_and_used_only_by_195():
    """Dec 31 (195's round 1 review): in a "flash_close" hook montage a show's "flash_turn" turns the assembly about the
    vertical, as its steady cam's "turn" turns the step, so the hook's flash shows the step's own side view. Unset, the
    pivot stays 0 and the focus unturned, so every other video's hook is as before."""
    users = {q["id"] for q in PARTS_ITEMS for t in q["types"] if "flash_turn" in t["show"]}
    assert users == {"fmt-types-195"}
    for q in [x for x in PARTS_ITEMS if x["id"] in users]:
        assert q["flash_close"]
        for t in q["types"]:
            if "flash_turn" in t["show"]:  # the same turn as its step's steady cam
                assert t["show"]["flash_turn"] == t["show"]["steady_cam"]["turn"] and t["name"] in q["flash"]
    src = (ROOT / "render" / "types_scene.py").read_text()
    assert 'ft = math.radians(sh.s.get("flash_turn", 0.0)) if seg.get("close") else 0.0' in src
    assert "                pivots[k] = ft\n" in src


def test_steady_cam_caption_y_and_tags_off_model_are_opt_in_and_used_only_by_182():
    """Dec 28 (182 review): "steady_cam" holds one framing for a whole step (the push-in shrank the second move),
    "caption_y" lowers the step captions so the model can sit lower with its tag above it (the clearance limit moves
    with them), and "tags_off_model" fails a step tag over any of the model in pointer_check's boxes rule. Only 182
    uses them (and 183 and 184, the same layout); every other video's scene key, captions and checks are as before."""
    assert {q["id"] for q in PARTS_ITEMS for t in q["types"] if "steady_cam" in t["show"]} == {"fmt-types-180", "fmt-types-182", "fmt-types-183", "fmt-types-184", "fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191",
                                                                                                    "fmt-types-195", "fmt-types-155", "fmt-types-196", "fmt-types-199", "fmt-types-194"}
    assert {q["id"] for q in ITEMS if "caption_y" in q} == {"fmt-types-182", "fmt-types-183", "fmt-types-184", "fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-194"}
    assert {q["id"] for q in ITEMS if q.get("tags_off_model")} == {"fmt-types-182", "fmt-types-183", "fmt-types-184", "fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-194"}
    assert {q["id"] for q in ITEMS if q.get("no_leaders")} == {"fmt-types-182", "fmt-types-183", "fmt-types-184", "fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-194"}
    assert {q["id"] for q in ITEMS if q.get("grid_title_clear_mark")} == {"fmt-types-182", "fmt-types-183", "fmt-types-184", "fmt-types-185", "fmt-types-186", "fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-196", "fmt-types-199", "fmt-types-194"}
    q = next(x for x in PARTS_ITEMS if x["id"] == "fmt-types-182")
    for t in q["types"]:
        sc = t["show"]["steady_cam"]
        assert 0.5 <= sc["zoom"] <= 2.0 and -30 <= sc["turn"] <= 30 and len(sc["focus"]["xyz"]) == 3, t["name"]
        assert not any(k in t["show"] for k in types.STORY_KEYS), "not a one-shot story"
    assert q["caption_y"] + 62 * types.caption_rows(q) / 2 <= make.SAFE_BOTTOM
    assert types.caption_top(q) == q["caption_y"] - 62 * types.caption_rows(q) // 2
    assert types.caption_top({k: v for k, v in q.items() if k != "caption_y"}) == types.CAPTION_Y - 62 * types.caption_rows(q) // 2
    text = (ROOT / "render" / "types_scene.py").read_text()
    stripped = re.sub(r"# --- steady cam .*?# --- end steady cam\n\n", "", text, flags=re.S)
    assert 'get("steady_cam")' not in stripped and "# --- end push\n\n" in stripped
    assert 'if not any(sh.get("steady_cam") for sh in shows):' in (ROOT / "anatomy" / "types.py").read_text()
    from anatomy import pointer_check as P
    segs, _, _ = types.plan(q, [(Path("x"), 2.2)] * len(q["script"]))
    bx = P.box_spec(q, segs)
    assert bx["labels_any"] and not P.box_spec({k: v for k, v in q.items() if k != "tags_off_model"}, segs)["labels_any"]
    cap = bx["captions"][0]  # the hook subtitle's box (+ CAP_MARGIN) counts too, on every hook frame
    assert cap["text"] == "hook subtitle" and cap["frames"][0] == 0 and cap["box"][1] < q["hook_caption_y"] < cap["box"][3]
    assert "captions" not in P.box_spec({k: v for k, v in q.items() if k != "tags_off_model"}, segs)
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    for t in q["types"]:  # the tag's box covers the wider of its two names
        b = bx["labels"][t["name"]]["box"]
        assert b[2] - b[0] >= max(d.textlength(x, font=types.LABEL(74)) for x in (t["label"], t["label2"])), t["name"]


def test_pointer_check_hook_lines_subtitle_boxes_are_per_phrase():
    """A "hook_lines" hook draws one phrase at a time (types.build's cues), so the boxes check casts over each
    phrase's own box while it shows (fmt-types-194); a one-line hook keeps the whole hook's box on every hook frame."""
    from anatomy import pointer_check as P
    q = next(x for x in ITEMS if x["id"] == "fmt-types-194")
    lines = [(Path("x"), 2.2)] * len(q["script"])
    segs, cues, _ = types.plan(q, lines)
    caps = [c for c in P.box_spec(q, segs, cues, lines)["captions"] if c["text"] == "hook subtitle"]
    assert len(caps) == len(q["hook_lines"])
    for c, text in zip(caps, q["hook_lines"]):
        b = P.caption_box(types.shown(text), q["hook_caption_y"], bool(q.get("caption_phrases")))
        assert c["box"] == [b[0] - P.CAP_MARGIN, b[1] - P.CAP_MARGIN, b[2] + P.CAP_MARGIN, b[3] + P.CAP_MARGIN]
        assert c["frames"][1] <= int(types.hook_end(segs) * types.FPS) + 1
    joined = P.caption_box(types.shown(q["hook"]), q["hook_caption_y"], bool(q.get("caption_phrases")))
    assert all(c["box"][1] > joined[1] for c in caps)  # (the whole hook's box is taller than any phrase's)
    one = {k: v for k, v in q.items() if k != "hook_lines"}  # without hook_lines (or without cues): the whole hook
    for spec in (P.box_spec(one, segs, cues, lines), P.box_spec(q, segs)):
        cap = [c for c in spec["captions"] if c["text"] == "hook subtitle"]
        assert len(cap) == 1 and cap[0]["frames"][0] == 0 and cap[0]["box"][1] == joined[1] - P.CAP_MARGIN


def test_quick_cuts_are_opt_in_and_leave_no_blank_between_shots(tmp_path):
    """Dec 28 (the 182 render review: a whip showed an empty gray screen between shots, the hand sat without its
    caption, and the last hand flew off into a speck before the grid): "quick_cuts" cuts straight from step to step
    (no whip, so no time for one), each step's first caption up from the cut, and "outro_seconds": 0 cuts the last shot
    straight into the grid. Only 182 and 183 use it; every other item's timeline and captions are as before. The render
    fails a quick-cut video whose 3D layer is (almost) empty for over 0.15 s outside the grid (empty_runs)."""
    users = {q["id"] for q in ITEMS if q.get("quick_cuts")}
    assert users == {"fmt-types-182", "fmt-types-183", "fmt-types-184", "fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-194"}  # (183, 184: the same rule)
    for q in [x for x in PARTS_ITEMS if x["id"] in users]:
        assert all("steady_cam" in t["show"] for t in q["types"]), "a cut is made in the steady cam block"
        assert q["outro_seconds"] == 0.0
        lines = [(Path("x"), 2.2)] * len(q["script"])
        segs, cues, _ = types.plan(q, lines)
        old, old_cues, _ = types.plan({k: v for k, v in q.items() if k != "quick_cuts"}, lines)
        no_min = {**q, "types": [{k: v for k, v in t.items() if k != "line_min"} for t in q["types"]]}
        assert types.plan({k: v for k, v in no_min.items() if k != "quick_cuts"}, lines)[:2] == (old, old_cues)
        steps = [g for g in segs if g["kind"] == "type"]
        assert all(g["cut"] for g in steps) and not any(g.get("cut") for g in old)
        bare = [g for g in types.plan(no_min, lines)[0] if g["kind"] == "type"]
        for i, (g, o) in enumerate(zip(bare, [g for g in old if g["kind"] == "type"])):  # each step loses the whip
            assert g["end"] - g["start"] == pytest.approx(max(types.TYPE_MIN, o["end"] - o["start"] - types.WHIP),
                                                          abs=1.01 / types.FPS)  # (each cut on a whole frame)
        for g, t in zip(steps, q["types"]):  # "line_min" (the 182 review: slower moves, each finished pose held): each
            at = [c["at"] for c in cues if g["start"] <= c["at"] < g["end"]]  # line that long after the one before,
            assert len(at) == len(t["lines"])                                 # the cut that long after the last
            m = t.get("line_min", 0.0)  # (183's moves run on their own clock, so it has none)
            assert all(b - a >= m - 1e-9 for a, b in zip(at, at[1:])) and g["end"] >= at[-1] + m - 1e-9
        assert cues[-1]["until"] > segs[-1]["end"], "the send line stays up to the last frame"
        firsts = [c for c in cues if "from" in c]
        assert [c["from"] for c in firsts] == [g["start"] for g in steps] and not any("from" in c for c in old_cues)
        assert all(c["from"] < c["at"] for c in firsts)
        assert all(a["end"] == b["start"] for a, b in zip(segs, segs[1:])), "back to back, the hook's end too"
        for g in steps:  # every cut on a whole frame, so the 3D shot and the 2D layer change together
            assert all(round(v * types.FPS) / types.FPS == v for v in (g["start"], g["end"]))
            k = round(g["start"] * types.FPS)  # the frame the 3D shot starts on is the 2D layer's first frame of it
            assert g["start"] <= k / types.FPS < g["end"] and not g["start"] <= (k - 1) / types.FPS
        for g in steps:  # no step's caption outlasts it (the last one ran on over the grid)
            assert all(types.cue_window(c, lines)[1] <= g["end"] for c in cues if g["start"] <= c["at"] < g["end"])
        grid = next(g for g in segs if g["kind"] == "grid")
        assert grid["start"] == steps[-1]["end"], "the last shot cuts straight into the grid"
        from anatomy import pointer_check as P
        caps = [c for c in P.box_spec(q, segs, cues, lines)["captions"] if c["text"] == "step caption"]
        assert len(caps) == sum(len(t["lines"]) for t in q["types"])  # every step caption counted in the boxes rule
        logo = [c for c in P.box_spec(q, segs, cues, lines)["captions"] if c["text"] == "logo"]  # and the mark, over
        assert [c["frames"] for c in logo] == [[round(g["start"] * types.FPS), round(g["end"] * types.FPS)] for g in steps]
    for q in ITEMS:
        if q["id"] not in users and q.get("scene") in types.PARTS_LIKE:
            segs, cues, _ = types.plan(q, [(Path("x"), 2.2)] * len(q["script"]))
            assert not any(g.get("cut") for g in segs) and not any("from" in c or "until" in c for c in cues), q["id"]
            assert not any("line_min" in t for t in q["types"]), q["id"]
            if q.get("tags_off_model"):
                from anatomy import pointer_check as P
                assert not any(c["text"] == "logo" for c in P.box_spec(q, segs, cues, [(Path("x"), 2.2)] * len(q["script"]))
                               .get("captions", [])), q["id"]
    src = (ROOT / "anatomy" / "types.py").read_text()
    assert "cue_window(c, lines)[0] <= t < cue_window(c, lines)[1]" in src and 'and not sg.get("cut"):' in src
    block = re.search(r"# --- steady cam .*?# --- end steady cam\n", (ROOT / "render" / "types_scene.py").read_text(), re.S)
    assert block.group(0).count('not seg.get("cut")') == 2
    blur = re.search(r"# --- cut blur .*?# --- end cut blur\n", (ROOT / "render" / "types_scene.py").read_text(), re.S)
    assert "if CUT_AT:" in blur.group(0)  # (the block runs in every render; only a cut changes the blur)
    frames = tmp_path / "frames"  # empty_runs: a 6-frame blank (0.2 s) is caught, a 4-frame one (0.13 s) isn't
    frames.mkdir()
    for k in range(40):
        img = Image.new("RGBA", (108, 192), (0, 0, 0, 0))
        if not (10 <= k < 16 or 25 <= k < 29):
            ImageDraw.Draw(img).rectangle([30, 60, 70, 120], fill=(255, 255, 255, 255))
        img.save(frames / f"{k:05d}.png")
    segs = [{"kind": "type", "start": 0.0, "end": 40 / types.FPS + 0.5}]
    assert types.empty_runs(frames, segs) == [(round(10 / types.FPS, 2), round(16 / types.FPS, 2))]
    assert types.empty_runs(frames, [{"kind": "grid", "start": 0.0, "end": 2.0}]) == []


def test_new_grid_titles_clear_the_anatomy_ace_mark():
    """Dec 28 (182 review: the grid title's "7" touched "ACE"): from 182 on, the closing chart's title keeps off the
    ANATOMY ACE mark's box (pointer_check.WATERMARK); older items' titles draw exactly as before."""
    wm = pointer_check.WATERMARK
    for q in ITEMS:
        if not q.get("grid_title") or int(q["id"].split("-")[-1]) < 182:
            continue
        img = Image.new("RGB", (1080, 1920))
        types.title(img, q["grid_title"], 1.0, 1.0, clear_mark=bool(q.get("grid_title_clear_mark")))
        a = np.asarray(img)
        assert not a[wm[1]:wm[3] + 1, wm[0]:wm[2] + 1].any(), q["id"]
        assert a[280:320].any(), q["id"]  # (still drawn, on its line)
    a, b = Image.new("RGB", (1080, 1920)), Image.new("RGB", (1080, 1920))
    types.title(a, "THE 11 TYPES OF FRACTURE YOU NEED TO KNOW", 1.0, 1.0)
    types.title(b, "THE 11 TYPES OF FRACTURE YOU NEED TO KNOW", 1.0, 1.0, clear_mark=False)
    assert (np.asarray(a) == np.asarray(b)).all()


def test_push_and_label_until_are_opt_in_and_used_only_by_179():
    """Dec 27 (179 review): after the palm turns down, the camera eases in on the hand for the total (a show's "push",
    render/types_scene.py's push block) and the step's yellow label fades before the total line ("label_until"). Only
    179 uses them; build() strips the push block from every other video's 3D cache key, and the label draws as before
    for every type without the key."""
    users = {q["id"] for q in PARTS_ITEMS for t in q["types"] if t["show"].get("push")}
    assert users == {"fmt-types-179", "fmt-types-155"}  # (Dec 30, 155's #2: in on the radial head for its line)
    assert {q["id"] for q in PARTS_ITEMS for t in q["types"] if "label_until" in t} == {"fmt-types-179"}
    text = (ROOT / "render" / "types_scene.py").read_text()
    assert len(re.findall(r"# --- push .*?# --- end push\n\n", text, re.S)) == 1
    stripped = re.sub(r"# --- push .*?# --- end push\n\n", "", text, flags=re.S)
    assert 's.get("push")' not in stripped and "# --- end hold\n\n" in stripped
    assert 'if not any(sh.get("push") for sh in shows):' in (ROOT / "anatomy" / "types.py").read_text()
    q = next(x for x in ITEMS if x["id"] == "fmt-types-179")
    for t in q["types"]:
        p = t["show"].get("push")
        if p:
            assert 0 <= p["t"][0] < p["t"][1] and 0.3 <= p["zoom"] <= t["show"]["zoom"] and "xyz" in p["focus"]
    for t in next(x for x in ITEMS if x["id"] == "fmt-types-155")["types"]:
        p = t["show"].get("push")
        if p:
            assert 0 <= p["t"][0] < p["t"][1] and 0.15 <= p["zoom"] <= t["show"]["zoom"] and "part" in p["focus"]
        if "label_until" in t:
            want = {"forearm": 5.9, "wrist": 2.4}[t["name"]]  # (wrist, Dec 30: gone before the thumb turns under its dot)
            assert types.story_time(t["label_until"], {"beats": [[0, 2], [2.5, 6], [6.2, 9]], "end": 10}) == want


def test_hook_cuts_and_steady_push_are_opt_in():
    """Dec 28 (183 review): "hook_cuts" (with "quick_cuts") cuts the hook montage's shots straight on whole frames, so
    the camera's jump between shots no longer smears a frame either side (the cut blur block gets each shot's first
    and last frame), and a "steady_cam" "push" eases a quick-cut step's one framing in to a close-up for a line and back
    (the steady cam block ran after the type "push" block, so a push did nothing on a steady step). Every item without
    them plans and renders as before: build() strips the steady push block when no show uses it."""
    assert {q["id"] for q in ITEMS if q.get("hook_cuts")} <= {"fmt-types-183", "fmt-types-184", "fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-155", "fmt-types-196", "fmt-types-199", "fmt-types-194"}
    assert all(q.get("quick_cuts") for q in ITEMS if q.get("hook_cuts") and q["id"] not in ("fmt-types-155", "fmt-types-196", "fmt-types-199")), \
        "hook cuts go with quick cuts (155's fix: a sharp frame 0 and sharp hook cuts, its types still whip)"
    pushers = {q["id"] for q in PARTS_ITEMS for t in q["types"] if (t["show"].get("steady_cam") or {}).get("push")}
    assert pushers <= {"fmt-types-180", "fmt-types-183", "fmt-types-184", "fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-195", "fmt-types-155", "fmt-types-196", "fmt-types-199", "fmt-types-194"}
    for q in PARTS_ITEMS:
        lines = [(Path("x"), 2.2)] * len(q["script"])
        segs, cues, _ = types.plan(q, lines)
        flash = [g for g in segs if g["kind"] == "flash"]
        assert all(bool(g.get("hook_cut")) == bool(q.get("hook_cuts")) for g in flash), q["id"]
        if q.get("hook_cuts"):  # the key adds the flag and changes nothing else in the plan
            bare, bare_cues, _ = types.plan({k: v for k, v in q.items() if k != "hook_cuts"}, lines)
            assert [{k: v for k, v in g.items() if k != "hook_cut"} for g in segs] == bare and cues == bare_cues
    q = next(x for x in PARTS_ITEMS if x["id"] == "fmt-types-182")
    hc = {**q, "hook_cuts": True}
    lines = [(Path("x"), 2.2)] * len(q["script"])
    assert next(g for g in types.plan(hc, lines)[0] if g["kind"] == "flash")["hook_cut"]
    show = {"steady_cam": {"zoom": 1.0, "turn": 0, "focus": {"xyz": [0, 0, 1]},
                           "push": [{"t": ["L2-0.2", "L2+0.4"], "zoom": 0.5, "focus": {"xyz": [0, 0, 1.2]}},
                                    {"t": ["E3", 4.5]}]}, "moves": []}
    out = types.timed(show, {"beats": [[0, 2], [2.5, 4], [4.2, 6]], "end": 7})
    assert [p["t"] for p in out["steady_cam"]["push"]] == [[2.3, 2.9], [6.0, 4.5]]
    assert show["steady_cam"]["push"][0]["t"] == ["L2-0.2", "L2+0.4"], "timed() copies"
    text = (ROOT / "render" / "types_scene.py").read_text()
    assert len(re.findall(r"# --- steady push .*?# --- end steady push\n\n", text, re.S)) == 1
    assert text.index("# --- end steady cam") < text.index("# --- steady push"), "it runs after the steady cam block"
    stripped = re.sub(r"# --- steady push .*?# --- end steady push\n\n", "", text, flags=re.S)
    assert 'get("push")' not in stripped.split("# --- end push")[1].split("# --- cam path")[0]
    src = (ROOT / "anatomy" / "types.py").read_text()
    assert 'if not any((sh.get("steady_cam") or {}).get("push") for sh in shows):' in src
    blur = re.search(r"# --- cut blur .*?# --- end cut blur\n", text, re.S).group(0)
    assert 'get("hook_cut")' in blur and "shot(" in blur
    # a push step's "cut" (Dec 28, 183's "all 4": behind, then a straight cut to the front) jumps at t0, unsmeared
    cutters = {q["id"] for q in PARTS_ITEMS for t in q["types"]
               if any(p.get("cut") for p in (t["show"].get("steady_cam") or {}).get("push", []))}
    assert cutters <= {"fmt-types-183", "fmt-types-184", "fmt-types-187", "fmt-types-188"}
    push = re.search(r"# --- steady push .*?# --- end steady push\n", text, re.S).group(0)
    assert "STEADY_CUTS = set()" in push and "STEADY_CUTS.add(k)" in push
    assert 'CUT_AT |= globals().get("STEADY_CUTS", set())' in blur
    assert "push_cut = any(" in src
    out = types.timed({**show, "steady_cam": {**show["steady_cam"], "push": [{"t": ["L2+0.5", "L2+0.5"], "turn": 180,
                                                                              "cut": True}]}},
                      {"beats": [[0, 2], [2.5, 4], [4.2, 6]], "end": 7})
    assert out["steady_cam"]["push"] == [{"t": [3.0, 3.0], "turn": 180, "cut": True}]


def test_chart_cam_and_no_cell_are_opt_in():
    """Dec 28 (183 review: the grid's muscles were small next to whole arms; the "all 4" close-up is a step with no
    cell): a show's "chart_cam" frames its closing-chart picture on one point, and "no_cell" leaves its step out of
    the chart (the 3D thumbnails and the 2D cells, names and icons alike). Every other item's chart is as before."""
    users = {q["id"] for q in PARTS_ITEMS for t in q["types"] if "chart_cam" in t["show"] or "no_cell" in t["show"]}
    assert users <= {"fmt-types-183", "fmt-types-184", "fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-194"}
    for q in PARTS_ITEMS:
        for t in q["types"]:
            cc = t["show"].get("chart_cam")
            if cc:
                assert 0.2 <= cc["zoom"] <= 2.0 and set(cc) == {"zoom", "focus"}, (q["id"], t["name"])
        if any(t["show"].get("no_cell") for t in q["types"]):
            assert sum(not t["show"].get("no_cell") for t in q["types"]) >= 2, q["id"]
    text = (ROOT / "render" / "types_scene.py").read_text()
    assert 'for n in SHOWS if not SHOWS[n].get("no_cell")]' in text and 'cc = SHOWS[g.name].get("chart_cam")' in text
    src = inspect.getsource(types.build)
    assert 'cells_of = [t for t in q["types"] if not t["show"].get("no_cell")]' in src
    assert src.count("cells_of") == 4, "the pictures, the names and the icons all skip a no_cell step"


def test_caption_phrases_break_at_phrases_and_keep_the_row_count():
    """Dec 28 (183 review: "…subscapularis muscle does / it." left one word alone, "turn it / in, toward your belly"
    broke a phrase): an item's "caption_phrases" re-breaks each caption's rows after punctuation where one fits, never
    leaves one word alone on the last row when another break avoids it, and keeps wrap()'s row count, so the caption
    band (caption_rows, the clearance limit) is unchanged. Each of its captions starts a phrase (a capital or a
    digit). Items without it wrap as before; pointer_check's caption boxes follow the same rows."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    f = types.CAPTION(52)
    w = types.CAPTION_W
    def ends(rows):  # how many row breaks fall after punctuation
        return sum(r.endswith(types.PHRASE_END) for r in rows[:-1])
    for text in ("4/4, from the front: turn your forearm in, toward your belly.",  # (wrap: "turn / your forearm in")
                 "Your supraspinatus, on top of the blade, helps start it.",
                 "Of the 4, only your subscapularis muscle does this."):  # (the exact rows depend on the font: CI's differ)
        rows, greedy = types.phrase_wrap(d, text, f, w), types.wrap(d, text, f, w)
        assert len(rows) == len(greedy) and ends(rows) >= ends(greedy), (rows, greedy)
        assert len(rows) == 1 or " " in rows[-1], rows
    assert types.phrase_wrap(d, "That's your infraspinatus.", f, w) == ["That's your infraspinatus."]
    assert types.caption_rows_of(d, "Your supraspinatus, on top of the blade, helps start it.", f, w) == \
        types.wrap(d, "Your supraspinatus, on top of the blade, helps start it.", f, w)
    for q in ITEMS:
        for x in q["script"]:
            text = types.shown(x)
            rows = types.caption_rows_of(d, text, f, w, bool(q.get("caption_phrases")))
            assert len(rows) == len(types.wrap(d, text, f, w)) and " ".join(rows) == " ".join(text.split()), q["id"]
            assert all(d.textlength(r, font=f) <= w for r in rows if " " in r), (q["id"], text)
            if q.get("caption_phrases"):
                assert text[:1].isupper() or text[:1].isdigit(), (q["id"], text)
                assert len(rows) == 1 or " " in rows[-1], (q["id"], rows)
    from anatomy import pointer_check as P
    a = P.caption_box("4/4, from the front: turn your forearm in, toward your belly.", 1470, True)
    b = P.caption_box("4/4, from the front: turn your forearm in, toward your belly.", 1470)
    assert a[1] == b[1] and a[3] == b[3], "same rows, same height"


SET3 = {"fmt-types-173", "fmt-types-174", "fmt-types-175", "fmt-types-176"}  # scripts/moves_set3_bank.py


def test_bend_and_follow_are_opt_in_and_used_only_by_172():
    """Dec 25 (fmt-types-172 review): the deltoid caved in two on the lift (148's two-hook blend pulls a muscle's middle
    in toward the pivot on a big turn) and label pins sat where the muscle was at rest. render/types_scene.py's "bend"
    block (span "bend": n steps; point "follow": a pin that rides the bent surface) runs only for the shows that use it;
    build() strips it from every other video's 3D cache key, and with it stripped the script is the one before it
    existed, so 148 and every other posted video keep their key and render."""
    def follows(p):
        return isinstance(p, dict) and bool(p.get("follow"))

    def shows(q):
        return [t["show"] for t in q["types"]] + [h["show"] for h in q.get("hook_shows", {}).values()]
    users = {q["id"] for q in PARTS_ITEMS if types.uses_bend(shows(q))}
    assert "fmt-types-172" in users and users <= {"fmt-types-172", "fmt-types-165", "fmt-types-166", "fmt-types-167", "fmt-types-168", "fmt-types-177", "fmt-types-181", "fmt-types-183", "fmt-types-188", "fmt-types-191", "fmt-types-194", *SET3}  # set 3, the 165-168 dot fixes (Dec 25) and the 177, 181, 183 and 188 samples pin labels on muscles too
    text = (ROOT / "render" / "types_scene.py").read_text()
    assert len(re.findall(r"# --- bend .*?# --- end bend\n\n", text, re.S)) == 1
    stripped = re.sub(r"# --- bend .*?# --- end bend\n\n", "", text, flags=re.S)
    stripped = re.sub(r"# --- tip and windows .*?# --- end tip and windows\n\n", "", stripped, flags=re.S)  # (188's tip builds on bend and slide)
    assert "_bend_" not in stripped and "_FOLLOW" not in stripped and 'p.get("follow")' not in stripped
    assert "_slide_" not in stripped and 'sp.get("slide")' not in stripped
    stripped = re.sub(r"# --- skin .*?# --- end skin\n\n", "", stripped, flags=re.S)  # (the skin block follows it)
    stripped = re.sub(r"# --- root keys .*?# --- end root keys\n\n", "", stripped, flags=re.S)  # (and then root keys)
    stripped = re.sub(r"# --- clip above .*?# --- end clip above\n\n", "", stripped, flags=re.S)  # (191's clip above follows)
    assert "# --- end macro\n\nSHOWN = {" in stripped  # it sits whole between the macro block and the shows
    src = (ROOT / "anatomy" / "types.py").read_text()
    assert 'if not uses_bend(shows):' in src
    q = next(x for x in ITEMS if x["id"] == "fmt-types-172")
    for sh in shows(q):
        assert sh["spans"] and all(sp.get("bend") == 32 or sp.get("slide") is True for sp in sh["spans"])
        for sp in sh["spans"]:  # one end still (group 0), the other on the arm: what the block supports
            assert (sp["from"]["group"] == 0) != (sp["to"]["group"] == 0)
        assert all(follows(p) for n in sh["organ"]["notes"] for p in n["pins"])
    by = {t["name"]: t["show"] for t in q["types"]}
    for name in ("abduction", "flexion"):  # the movement's label rides the arm bone, not a fixed point under the arm
        assert by[name]["pin"]["part"] == "Humerus.r"
    old = next(x for x in ITEMS if x["id"] == "fmt-types-148")
    assert not types.uses_bend(shows(old))


def test_skin_is_opt_in_and_used_only_by_set3():
    """Dec 25 (fmt-types-173 on): tendons that cross several moving joints (the thumb's, the fingers') are skinned to a
    chain of bones ("skins", render/types_scene.py's skin block). Only set 3 uses it; build() strips the block from
    every other video's 3D cache key, and with it stripped the script is the one before it existed."""
    def shows(q):
        return [t["show"] for t in q["types"]] + [h["show"] for h in q.get("hook_shows", {}).values()]
    users = {q["id"] for q in PARTS_ITEMS if types.uses_skin(shows(q))}
    assert users and users <= {*SET3, "fmt-types-177", "fmt-types-181", "fmt-types-189", "fmt-types-190", "fmt-types-195"}  # the Dec 26 arm-overhead sample and 181 skin theirs too
    text = (ROOT / "render" / "types_scene.py").read_text()
    assert len(re.findall(r"# --- skin .*?# --- end skin\n\n", text, re.S)) == 1
    stripped = re.sub(r"# --- skin .*?# --- end skin\n\n", "", text, flags=re.S)
    assert "_skin_init" not in stripped and "_skin_pose" not in stripped and "ARMATURE" not in stripped
    stripped = re.sub(r"# --- root keys .*?# --- end root keys\n\n", "", stripped, flags=re.S)  # (root keys follow it)
    stripped = re.sub(r"# --- tip and windows .*?# --- end tip and windows\n\n", "", stripped, flags=re.S)  # (and then tip and windows)
    stripped = re.sub(r"# --- clip above .*?# --- end clip above\n\n", "", stripped, flags=re.S)  # (191's clip above follows)
    assert "# --- end bend\n\nSHOWN = {" in stripped
    assert 'if not uses_skin(shows):' in (ROOT / "anatomy" / "types.py").read_text()


def test_root_keys_and_floor_are_opt_in_and_unused_on_main():
    """Dec 30 (fmt-types-188's squat draft): a show's "root_keys" carry the whole model (the pelvis drops and leans while
    it stays the still group the glute max bends off, the planted foot still on screen) and "floor" lays a soft contact
    shadow under a foot. Both live in render/types_scene.py's "root keys" block, which build() strips from the 3D cache
    key of every video that doesn't use them, and which does nothing for a show without them, so every existing video
    keeps its key and its render. Only the squat (fmt-types-188) uses them."""
    def shows(q):
        return [t["show"] for t in q["types"]] + [h["show"] for h in q.get("hook_shows", {}).values()]
    users = {q["id"] for q in PARTS_ITEMS if any(sh.get("root_keys") or sh.get("floor") for sh in shows(q))}
    assert users == {"fmt-types-188", "fmt-types-191", "fmt-types-194"}
    text = (ROOT / "render" / "types_scene.py").read_text()
    blocks = re.findall(r"# --- root keys .*?# --- end root keys\n\n", text, re.S)
    assert len(blocks) == 1
    block = blocks[0]
    assert '    if self.root_keys:' in block and '    if s.get("floor"):' in block  # (off unless a show asks)
    stripped = text.replace(block, "")
    assert "_root_" not in stripped and "root_keys" not in stripped and "Floor shadow" not in stripped
    stripped = re.sub(r"# --- tip and windows .*?# --- end tip and windows\n\n", "", stripped, flags=re.S)  # (it follows)
    stripped = re.sub(r"# --- clip above .*?# --- end clip above\n\n", "", stripped, flags=re.S)  # (191's clip above follows)
    assert "# --- end skin\n\nSHOWN = {" in stripped  # it sits whole between the skin block and the shows
    src = (ROOT / "anatomy" / "types.py").read_text()
    assert 'if not any(sh.get("root_keys") or sh.get("floor") for sh in shows):' in src
    assert 'text = re.sub(r"# --- root keys .*?# --- end root keys\\n\\n", "", text, flags=re.S)' in src
    for q in PARTS_ITEMS:
        if q["id"] not in users:
            continue
        for sh in shows(q):
            parts = set(sh.get("parts") or PARTS[sh["model"]])
            moving = {p for mv in sh.get("moves", []) for p in mv["parts"]}
            spanned = {sp["part"] for sp in sh.get("spans", [])}
            for sk in sh.get("skins", []):
                assert sk["part"] in parts and sk["part"] not in moving | spanned  # a skinned part is still and unhooked
                groups = {b[0] for b in sk["bones"]}
                # set 3 anchors one end on the still body; 177's muscles ride the blade (2) and the arm (3) only
                assert (0 in groups or q["id"] == "fmt-types-177") and groups <= set(range(len(sh.get("moves", [])) + 1))


def test_tip_windows_ride_and_swap_are_opt_in_and_used_only_by_188():
    """Dec 30 (fmt-types-188, the squat): span "tip" pulls a muscle's end onto a moving bone (the quads onto the
    kneecap), organ "windows" dissolves muscles in and out, band "ride" carries a ligament between two moving bones
    without folding it, and show "swap" cuts a step from the whole body to a close-up (parts hidden, a bone cut through).
    All four live in render/types_scene.py's "tip and windows" block, which build() strips from the 3D cache key of
    every video that uses none of them, and with it stripped the script is the one before it existed."""
    def shows(q):
        return [t["show"] for t in q["types"]] + [h["show"] for h in q.get("hook_shows", {}).values()]

    def uses(sh):
        return (any(sp.get("tip") for sp in sh.get("spans", [])) or sh.get("organ", {}).get("windows")
                or any(b.get("ride") for b in sh.get("bands", [])) or sh.get("swap"))
    users = {q["id"] for q in PARTS_ITEMS if any(uses(sh) for sh in shows(q))}
    assert users == {"fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-194"}
    text = (ROOT / "render" / "types_scene.py").read_text()
    blocks = re.findall(r"# --- tip and windows .*?# --- end tip and windows\n\n", text, re.S)
    assert len(blocks) == 1
    stripped = text.replace(blocks[0], "")
    for word in ("_tip_", "_win_", "_swap_", 'get("swap")', 'b.get("ride")', 'get("windows")', 'get("tip")'):
        assert word not in stripped
    stripped = re.sub(r"# --- clip above .*?# --- end clip above\n\n", "", stripped, flags=re.S)  # (191's clip above follows)
    assert "# --- end root keys\n\nSHOWN = {" in stripped  # it sits whole between the root keys block and the shows
    src = (ROOT / "anatomy" / "types.py").read_text()
    assert 'text = re.sub(r"# --- tip and windows .*?# --- end tip and windows\\n\\n", "", text, flags=re.S)' in src
    q = next(x for x in ITEMS if x["id"] == "fmt-types-188")
    sw = next(t["show"]["swap"] for t in q["types"] if t["show"].get("swap"))
    assert sw["at"] > 0 and sw["clip"] and set(sw["clip"]) <= set(sw["hide"]) | set(PARTS["leg_mm"]) - set(sw["hide"])


def test_clip_above_and_chart_turn_are_opt_in_and_used_only_by_191():
    """Dec 31 (fmt-types-191, the calves): organ "clip_above" cuts a part off above a height (the thigh bone ends just
    above the knee, so the lower leg fills the frame), and a show's "swap" may cut a part above a height too (the
    soleus's grid cell), both capped like organ "clip". They live in render/types_scene.py's "clip above" block, which
    build() strips from the 3D cache key of every video that uses neither, and with it stripped the script is the one
    before it existed. Item "chart_turn" turns the closing grid's cells about the vertical (default 8 degrees, as
    before); only items that set it pass it to the scene."""
    def shows(q):
        return [t["show"] for t in q["types"]] + [h["show"] for h in q.get("hook_shows", {}).values()]
    users = {q["id"] for q in PARTS_ITEMS
             if any(sh.get("organ", {}).get("clip_above") or sh.get("swap", {}).get("clip_above") for sh in shows(q))}
    assert users == {"fmt-types-191"}  # (194: the hook's knee close-up, Dec 30)
    text = (ROOT / "render" / "types_scene.py").read_text()
    blocks = re.findall(r"# --- clip above .*?# --- end clip above\n\n", text, re.S)
    assert len(blocks) == 1
    stripped = text.replace(blocks[0], "")
    for word in ("_clipa_", "clip_above"):
        assert word not in stripped
    assert "# --- end tip and windows\n\nSHOWN = {" in stripped  # it sits whole between tip and windows and the shows
    src = (ROOT / "anatomy" / "types.py").read_text()
    assert 'text = re.sub(r"# --- clip above .*?# --- end clip above\\n\\n", "", text, flags=re.S)' in src
    q = next(x for x in ITEMS if x["id"] == "fmt-types-191")
    for sh in shows(q):  # a cut height inside the model, and only on parts the show draws
        for n, z in {**sh.get("organ", {}).get("clip_above", {}), **sh.get("swap", {}).get("clip_above", {})}.items():
            assert n in sh["parts"] and 0.0 < z < 1.0
    # chart_turn: only 191 sets it; the scene's default stays 8 degrees for every other grid
    assert {x["id"] for x in ITEMS if "chart_turn" in x} == {"fmt-types-191"}
    assert 'math.radians(spec.get("chart_turn", 8))' in text
    assert 'if q.get("chart_turn") is not None:' in src
    lines = [(Path("x"), 2.0)] * len(q["script"])
    segs, cues, length = types.plan(q, lines)
    _, spec = types.scene_for(q, segs, 10, Path("/tmp/x"), 1080, 1920, 32, cues, lines)
    assert spec["chart_turn"] == q["chart_turn"]
    other = next(x for x in ITEMS if x["id"] == "fmt-types-188")
    lines = [(Path("x"), 2.0)] * len(other["script"])
    segs, cues, length = types.plan(other, lines)
    _, spec = types.scene_for(other, segs, 10, Path("/tmp/x"), 1080, 1920, 32, cues, lines)
    assert "chart_turn" not in spec


def test_chart_tissue_is_opt_in_grid_only_and_used_only_by_194():
    """Dec 31 (fmt-types-194): a show's "chart_tissue" redraws parts in another organ tissue in the closing chart's
    picture only (4/4's rectus femoris is red in the step, a pale see-through shape in the intermedius cell). It lives in
    render/types_scene.py's "chart tissue" block, which build() strips from the 3D cache key of every video without it,
    and with it stripped the script is the one before it existed."""
    def shows(q):
        return [t["show"] for t in q["types"]] + [h["show"] for h in q.get("hook_shows", {}).values()]
    users = {q["id"] for q in PARTS_ITEMS if any(sh.get("chart_tissue") for sh in shows(q))}
    assert users == {"fmt-types-194"}
    text = (ROOT / "render" / "types_scene.py").read_text()
    blocks = re.findall(r"# --- chart tissue .*?# --- end chart tissue\n\n", text, re.S)
    assert len(blocks) == 1 and 'tag.endswith("_grid") and s.get("chart_tissue")' in blocks[0]
    stripped = text.replace(blocks[0], "")
    assert "chart_tissue" not in stripped and "_ctinit" not in stripped
    assert "Show.__init__ = _cninit\n# --- end chart nerves\n\n# --- deep" in stripped  # whole, after chart nerves
    src = (ROOT / "anatomy" / "types.py").read_text()
    assert 'text = re.sub(r"# --- chart tissue .*?# --- end chart tissue\\n\\n", "", text, flags=re.S)' in src
    q = next(x for x in ITEMS if x["id"] == "fmt-types-194")
    for t in q["types"]:  # only parts the show draws in its organ tissue, only known tissue kinds
        for n, kind in t["show"].get("chart_tissue", {}).items():
            assert n in t["show"]["organ"]["tissue"] and kind in ("white", "myocardium")


def test_shoulder_trial_opening_lights_only_the_supraspinatus():
    """Dec 25 review of fmt-types-172: in the opening the supraspinatus is the one bright muscle, the deltoid fades
    back (see-through), and the "?" sits on the supraspinatus itself, riding it as the arm lifts."""
    q = next(x for x in ITEMS if x["id"] == "fmt-types-172")
    hook = q["hook_shows"]["lift"]["show"]
    supra = "Supraspinatus muscle.r"
    delt = next(p for p in hook["organ"]["tissue"] if p != supra)
    assert hook["organ"]["glow"][0]["parts"] == [supra]
    assert hook["organ"]["alpha"] == {delt: 0.22}
    assert hook["pin"]["part"] == supra and hook["pin"]["follow"] is True


def test_shoulder_trial_adduction_stays_low_and_its_pectoralis_slides():
    """Dec 25 second review of fmt-types-172: with the arm up the pectoralis sagged under it like a bag. The adduction
    now starts 42 degrees out (148: 76) and never goes higher, the pectoralis's fibres run straight from the breastbone
    to the arm ("slide"), and the chart's picture has the arm in. Only this shot changed: 148 keeps its own."""
    q = next(x for x in ITEMS if x["id"] == "fmt-types-172")
    add = next(t for t in q["types"] if t["name"] == "adduction")["show"]
    turn = max(max(abs(x) for x in k[1:4]) for k in add["moves"][0]["keys"])
    assert 40 <= turn <= 42 + 1e-6  # the arm's furthest out: about 40-45 degrees, held below that on every repeat
    assert all(sp.get("slide") is True for sp in add["spans"]) and not any(sp.get("bend") for sp in add["spans"])
    assert add["chart_t"] == 2.1
    assert max(v for _, v in add["organ"]["glow"][0]["keys"]) <= 1.0
    old = next(t for t in next(x for x in ITEMS if x["id"] == "fmt-types-148")["types"] if t["name"] == "adduction")["show"]
    assert not any(sp.get("slide") or sp.get("bend") for sp in old["spans"]) and old["chart_t"] != 2.1


def test_pointer_check_keeps_step_labels_and_count_tags_off_the_mark_and_each_other():
    """Dec 26 review of 178: a step label sat on the ANATOMY ACE mark in a step with no notes (the layout check only
    looked at frames with notes), and count tags need the same 2D rules as notes: off the mark, off the step label,
    off each other and off every leader."""
    q = {"types": [{"name": "low", "label": "3/4 L1-L5", "label_place": [[180, 340], 1]},
                   {"name": "neck", "label": "1/4 C1-C7", "label_place": [[600, 400], 1]}]}
    bad = pointer_check.layout_checks(q, {"10": {"label": "low", "xy": [540, 900]}})
    assert [c["crosses"] for c in bad] == ["the ANATOMY ACE mark"]
    tag = lambda text, xy: {"text": text, "xy": [xy], "style": "tag", "offset": [-16, 0], "age": 1, "left": 1,
                            "place": [540, 900]}
    ok = {"20": {"label": "neck", "xy": [540, 900], "notes": [tag("C1", [500, 700]), tag("C2", [500, 780])]}}
    assert pointer_check.layout_checks(q, ok) == []
    clash = {"20": {"label": "neck", "xy": [540, 900], "notes": [tag("C1", [500, 700]), tag("C2", [505, 715])]}}
    assert [(c["line"], c["crosses"]) for c in pointer_check.layout_checks(q, clash)] == [("C1", "C2")]
    under = {"20": {"label": "neck", "xy": [540, 900], "notes": [tag("C1", [700, 370])]}}
    assert [c["crosses"] for c in pointer_check.layout_checks(q, under)] == ["1/4 C1-C7"]
    # Dec 27 review of 179: two notes' leaders must not cross (RADIUS on the right pointing left, ULNA the reverse)
    box = lambda text, place, xy: {"text": text, "place": place, "xy": [xy], "age": 1, "left": 1}
    crossed = {"20": {"label": "neck", "xy": [540, 1500], "notes": [box("RADIUS", [800, 900], [400, 1100]),
                                                                     box("ULNA", [260, 900], [650, 1120])]}}
    assert [(c["line"], c["crosses"]) for c in pointer_check.layout_checks(q, crossed)] == [("RADIUS", "ULNA's line")]
    apart = {"20": {"label": "neck", "xy": [540, 1500], "notes": [box("RADIUS", [260, 900], [400, 1100]),
                                                                   box("ULNA", [800, 900], [650, 1120])]}}
    assert pointer_check.layout_checks(q, apart) == []


def test_hook_marks_are_checked_on_any_mesh_and_can_be_turned_off():
    """Dec 28 (the 182 review: the hook's yellow "?" sat on the chin from 0 to ~0.5 s and on the shoulder blade from
    ~1.0 to 1.4 s, and pointer_check passed it: no box covered the hook's small names at all). Now every hook mark
    is a "hook mark" box in the boxes check, placed as types.small_label draws it and failing on ANY of the show's
    meshes; "hook_marks": false (182 only) draws none, and every other item draws its marks as before."""
    users = {q["id"] for q in ITEMS if "hook_marks" in q}
    assert users == {"fmt-types-180", "fmt-types-182", "fmt-types-183", "fmt-types-184", "fmt-types-185", "fmt-types-186", "fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-155", "fmt-types-196", "fmt-types-199", "fmt-types-194"} and all(q["hook_marks"] is False for q in ITEMS if q["id"] in users)
    src = inspect.getsource(types.build)
    assert 'elif a and a.get("small") and q.get("hook_marks") is False:' in src
    for q in PARTS_ITEMS:
        if not q.get("flash"):
            continue
        marks = pointer_check.hook_marks(q)
        if q["id"] in users:
            assert marks == {}
            continue
        labels = {t["name"]: t["label"] for t in q["types"]} | {n: h["label"] for n, h in q.get("hook_shows", {}).items()}
        want = {n for n in q["flash"] if n in q.get("flash_mystery", []) or labels.get(n)}
        assert set(marks) == want, q["id"]
    q182 = {**next(q for q in ITEMS if q["id"] == "fmt-types-182")}
    q182.pop("hook_marks")  # 182 as it rendered with its "?": its chin and blade marks are both checked now
    assert {"jaw_open", "blade_up"} <= set(pointer_check.hook_marks(q182))
    segs, cues, _ = types.plan(q182, [(Path("x"), 2.2)] * len(q182["script"]))
    assert set(pointer_check.box_spec(q182, segs, cues, [(Path("x"), 2.2)] * len(q182["script"]))["marks"]) >= {"jaw_open", "blade_up"}
    assert '(_text == "hook mark" and _h in _by_obj)' in pointer_check.CHECK  # any mesh, not only the lit part
    # the box sits where small_label draws: the drawn ink inside it, for both kinds and a "hook_q" place
    for big, at in ((True, None), (True, (400.0, 700.0)), (False, None)):
        img = Image.new("RGB", (1080, 1920))
        pin = (500.0, 800.0)
        types.small_label(img, pin, "?", 1.0, big=big, at=at)
        ink = np.argwhere(np.asarray(img.convert("L")) > 0)
        (y0, x0), (y1, x1) = ink.min(0), ink.max(0)
        m = types.small_label_box("?", big)
        if big:
            x = pin[0] + 40 if at is None else at[0] - m["w"] / 2
            x, y = min(max(x, 120), 960 - m["w"]), min(max(pin[1] if at is None else at[1], 300), 1200)
        else:
            x, y = pin[0] + 40, pin[1] - 4
        box = [x + m["ink"][0], y + m["ink"][1], x + m["ink"][2], y + m["ink"][3]]
        assert box[0] - 1 <= x0 and x1 <= box[2] + 1 and box[1] - 1 <= y0 and y1 <= box[3] + 1, (big, at, box, (x0, y0, x1, y1))
        assert (box[2] - box[0]) * (box[3] - box[1]) <= 2.5 * (x1 - x0 + 1) * (y1 - y0 + 1)  # and not much bigger


def test_chart_lead_even_is_opt_in_and_sets_every_headline_to_one_size():
    """Dec 28 (the 183 muted test: SUBSCAPULARIS came out smaller than the other three names, and SUPRASPINATUS and
    INFRASPINATUS almost touched): "chart_lead_even" draws every headline at one size, with LEAD_EVEN_PAD px clear
    each side of the widest. Only 183 uses it; every other chart is drawn as before."""
    users = {q["id"] for q in ITEMS if q.get("chart_lead_even")}
    assert users == {"fmt-types-183", "fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-194"} and all(q.get("chart_lead_fit") for q in ITEMS if q["id"] in users)
    src = inspect.getsource(types.build)
    assert ('bool(q.get("chart_lead_fit")),\n                      bool(q.get("chart_lead_even")), '
            'bool(q.get("chart_low_centred")), q.get("chart_lead_rank"),') in src
    rows = [["SUPRASPINATUS", "x"], ["INFRASPINATUS", "x"], ["TERES MINOR", "x"], ["SUBSCAPULARIS", "x"]]
    thumbs = [Image.new("RGBA", (40, 40), (255, 255, 255, 255))] * 4
    sizes = {}
    orig = types.chart_lead_label
    try:
        for even in (False, True):
            got = []
            types.chart_lead_label = lambda *a, **k: got.append(a[9] if len(a) > 9 else k.get("even"))  # noqa: E731
            types.chart(Image.new("RGB", (1080, 1920)), thumbs, rows, 9.0, 1.0, icons=[None] * 4, fit=True, even=even)
            sizes[even] = got
    finally:
        types.chart_lead_label = orig
    assert sizes[False] == [None] * 4  # without it: each cell sizes its own headline, as before
    one = sizes[True][0]
    assert one and len(set(sizes[True])) == 1
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    boxes = types.cells(4, 0, types.lead_rooms(rows), 26)
    for r, (_, _, w, _) in zip(rows, boxes):
        assert d.textlength(r[0], font=types.BOLD(one)) <= w - 8 - 2 * types.LEAD_EVEN_PAD


def test_chart_low_centred_is_opt_in_and_centres_the_low_rows():
    """Dec 28 (the 183 review: "bottom row centred"; round 8: "a bit bigger, inside the safe area"): "chart_low_centred"
    sets a chart's low rows in x 120-900, from the safe area's left edge (LABEL_X) to the like/comment column (x > 900),
    wider than the default low cells; every other chart's cells are as before."""
    assert {q["id"] for q in ITEMS if q.get("chart_low_centred")} <= {"fmt-types-183", "fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-194"}
    for n in (3, 4, 5, 6, 8):
        assert types.cells(n) == types.cells(n, 0, 78, 26, False)
    rows = [["SUPRASPINATUS", "x"], ["INFRASPINATUS", "x"], ["TERES MINOR", "x"], ["SUBSCAPULARIS", "x"]]
    for room in (78, types.lead_rooms(rows)):
        plain, cen = types.cells(4, 0, room, 26), types.cells(4, 0, room, 26, True)
        assert plain[:2] == cen[:2], "the top row is unchanged"
        low = cen[2:]
        left, right = low[0][0] - low[0][2] / 2, low[-1][0] + low[-1][2] / 2
        assert left >= types.LABEL_X[0] - 1 and right <= 900 and low[0][2] == (900 - types.LABEL_X[0]) / 2 - 16


def test_chart_lead_rank_keeps_the_name_the_biggest_line():
    """Dec 28 (the 183 round 8 review: the long muscle names came out smaller than the move line; "181's hierarchy: the
    NAME biggest, then the move, then the place"): "chart_lead_rank" [a, b] caps a chart_lead cell's second row at a px
    under its headline's size and the rest at b px under. Only 183 uses it; other charts draw as before."""
    assert {q["id"] for q in ITEMS if q.get("chart_lead_rank")} <= {"fmt-types-183", "fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-194"}
    row = ["SUBSCAPULARIS", "Turns your arm in", "Front of the blade"]
    drawn = {}
    orig = ImageDraw.ImageDraw.text
    for rank in (None, [6, 10]):
        got = []
        ImageDraw.ImageDraw.text = lambda self, xy, text, *a, **k: (got.append((text, k["font"].size)),  # noqa: E731
                                                                       orig(self, xy, text, *a, **k))[1]
        try:
            types.chart_lead_label(Image.new("RGB", (1080, 1920)), (300, 900), row, None, 1.0, 1.0, 344, None, True, 34,
                                   rank)
        finally:
            ImageDraw.ImageDraw.text = orig
        drawn[str(rank)] = dict(got)
    assert drawn["[6, 10]"] == {row[0]: 34, row[1]: 28, row[2]: 24}
    assert drawn["None"][row[1]] > 34, "without it the move line outgrows the long name, as 183's grid did"


def test_hook_title_rows_is_opt_in_and_keeps_the_title_to_its_rows():
    """Dec 29 (fmt-types-187 review: under a 3-row title the hook's models came out tiny): "hook_title_rows" caps the
    hook title's lines (banner shrinks it until it fits them); pointer_check's title box uses the same rows. Only 187
    uses it; every other title draws as before (test_hook_title_scale_and_chart_gap_are_opt_in's pixel check)."""
    users = {q["id"] for q in ITEMS if "hook_title_rows" in q}
    assert users <= {"fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-194"}
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    for q in [x for x in ITEMS if x["id"] in users]:
        img = Image.new("RGB", (1080, 1920))
        types.banner(img, q["hook_title"], 1.0, 1.0, q.get("hook_title_scale", 1.0), q["hook_title_rows"])
        ys = np.nonzero(np.asarray(img).sum(axis=(1, 2)))[0]
        segs, _, _ = types.plan(q, [(Path("x"), 2.2)] * len(q["script"]))
        box = pointer_check.box_spec(q, segs)["title"]
        assert ys.max() <= box[3], (ys.max(), box)  # the drawn title stays inside the box the checker casts over
        assert box[3] - 318 < 2 * 104 * 1.08 + 8, "two rows, not three"
    a, b = Image.new("RGB", (540, 960)), Image.new("RGB", (540, 960))
    types.banner(a, "TRY YOUR 3 GLUTE MUSCLES", 1.0, 0.5)
    types.banner(b, "TRY YOUR 3 GLUTE MUSCLES", 1.0, 0.5, 1.0, 3)
    assert (np.asarray(a) == np.asarray(b)).all()  # the default is 3 rows, as before


def test_chart_rows_is_opt_in_and_gives_three_cells_half_the_width():
    """Dec 29 (fmt-types-187, 3 glute muscles: three cells in one row left GLUTEUS MAXIMUS a third of the width, too
    small for a study sheet): "chart_rows" sets the chart's pictures per row, [2, 1] for three. Only 187 uses it;
    every other chart keeps ROWS, so it draws exactly as before."""
    users = {q["id"] for q in ITEMS if q.get("chart_rows")}
    assert users <= {"fmt-types-187", "fmt-types-188", "fmt-types-189", "fmt-types-190", "fmt-types-191", "fmt-types-195", "fmt-types-194"}
    for n in range(1, 10):
        assert types.grid_rows(n) == types.ROWS[n] and types.cells(n) == types.cells(n, rows=None)
    rows = [["GLUTEUS MAXIMUS", "Swings your leg back", "Top layer, the biggest"],
            ["GLUTEUS MEDIUS", "Lifts your leg out", "Partly under the maximus"],
            ["GLUTEUS MINIMUS", "Lifts it out too", "Deepest, the smallest"]]
    assert types.lead_rooms(rows) == types.lead_rooms(rows, None) and len(types.lead_rooms(rows, [2, 1])) == 2
    three = types.cells(3, 0, types.lead_rooms(rows), 26, True)
    two_one = types.cells(3, 0, types.lead_rooms(rows, [2, 1]), 26, True, [2, 1])
    assert len({y for _, y, _, _ in two_one}) == 2 and two_one[0][1] == two_one[1][1] < two_one[2][1]
    assert min(w for _, _, w, _ in two_one) > 1.4 * max(w for _, _, w, _ in three)
    for row, (cx, y, w, h) in zip(rows, two_one):  # inside the safe area, the low row clear of the like column
        assert cx - w / 2 >= make.SAFE_LEFT and y + h + types.lead_label_h(row) <= types.CHART_CAPTION_Y - 62 * 3 / 2
        if y + h + types.lead_label_h(row) > 1100:
            assert cx + w / 2 <= make.SAFE_RIGHT_LOW
    with pytest.raises(AssertionError):
        types.grid_rows(3, [2, 2])
    src = inspect.getsource(types.build)
    assert 'q.get("chart_rows"))' in src

def test_pointer_check_boxes_find_each_step_tag():
    """Dec 28 (the 184 build): the boxes rule looked a frame's step tag up by its pin's "label", which types_scene's
    type pins never carry (they carry "show"), so no step tag was ever box-checked: 184's tags sat on bone and passed.
    The lookup now takes the pin's "show", the type name box_spec keys "labels" by."""
    from anatomy import pointer_check as P
    src = re.search(r"\ndef _tag_of\(.*?\n\n", P.CHECK, re.S).group(0)
    env: dict = {}
    exec(src, env)
    q = next(x for x in PARTS_ITEMS if any(t.get("label_place") for t in x["types"]))
    segs, _, _ = types.plan(q, [(Path("x"), 2.2)] * len(q["script"]))
    labels = P.box_spec(q, segs)["labels"]
    t = next(t for t in q["types"] if t.get("label_place"))
    tag = labels[t["name"]]
    assert env["_tag_of"]({"show": t["name"]}, labels) is tag, "a type pin finds its step's tag (so a tag on bone fails)"
    assert env["_tag_of"]({"show": "no-such-step"}, labels) is None
    assert env["_tag_of"]({"grid": []}, labels) is None
    assert "_lb = _tag_of(_it, " in P.CHECK
    text = (ROOT / "render" / "types_scene.py").read_text()
    assert 'pins[k] = {"show": seg["name"]}' in text, "type pins carry the step's name as \"show\""


def test_pointer_check_known_tags_are_old_and_exact():
    """Dec 28 (the main tab, after the tag check's fix): the step tags the older approved videos sat on the model with
    report as KNOWN, exactly those (id, step, tag); any other tag hit fails, on those videos too, and nothing from
    fmt-types-182 on may be listed, so the check stays strict for every new video."""
    from anatomy import pointer_check as P
    by_id = {q["id"]: q for q in ITEMS}
    for qid, step, tag in P.KNOWN_TAGS:
        assert int(qid.rsplit("-", 1)[1]) < 182, qid
        t = next(t for t in by_id[qid]["types"] if t["name"] == step)
        assert t["label"] == tag, (qid, step)
    hit = lambda show, box: {"frame": 90, "show": show, "box": box, "points": 12, "on": ["Scapula.r"]}  # noqa: E731
    lines, bad = P.box_lines("fmt-types-178", [hit("neck", "1/4 C1-C7"), hit("neck", "1/4 C1-C7")])
    assert bad == 0 and len(lines) == 1 and lines[0].startswith("KNOWN")
    lines, bad = P.box_lines("fmt-types-178", [hit("neck", "hook title"), hit("chest", "step caption")])
    assert bad == 2 and all(x.startswith("FAIL") for x in lines), "a new hit on a listed video still fails"
    lines, bad = P.box_lines("fmt-types-183", [hit("supra", "1/4 SUPRASPINATUS")])
    assert bad == 1 and lines[0].startswith("FAIL"), "182 on: every tag hit fails"
    lines, bad = P.box_lines("fmt-types-182", [hit("neck", "1/4 C1-C7")])
    assert bad == 1, "the list is per video"


def test_tear_hurt_at_and_show_from_are_opt_in_and_used_only_by_155():
    """Dec 30 (fmt-types-155's #2: the voice says the radial head breaks, but the whole radius was lit): a jagged
    tear's "hurt_at" keeps the red on the piece nearest that point only (the other piece is plain bone), and its
    "show_from" shows the two pieces, still touching, from that time, so the head is red before the break opens at
    "delay". Both live in render/types_scene.py's "breaks" block (build() strips it when no tear is jagged), and with
    neither key every tear builds, colours and shows exactly as before."""
    def shows(q):
        return [t["show"] for t in q["types"]] + [h["show"] for h in q.get("hook_shows", {}).values()]
    tears = [(q["id"], x) for q in PARTS_ITEMS for sh in shows(q) for x in sh.get("tears", [])
             if x.get("hurt_at") or x.get("show_from") is not None]
    assert {i for i, _ in tears} == {"fmt-types-155", "fmt-types-196", "fmt-types-199"}  # (196: the femoral neck, Dec 31)
    assert all(x.get("jagged") and x["show_from"] < x["delay"] for _, x in tears)
    text = (ROOT / "render" / "types_scene.py").read_text()
    block = re.search(r"# --- breaks .*?# --- end breaks\n\n", text, re.S).group(0)
    outside = text.replace(block, "")
    assert 'hurt_at' in block and 'show_from' in block and 'hurt_at' not in outside and 'show_from' not in outside
    assert 'if t.get("hurt_at"):' in block and 'if t.get("show_from") is not None and' in block


def test_short_whip_and_clear_pieces_are_opt_in_and_used_only_by_155():
    """Dec 31 (fmt-types-155, Main's review): an item's "whip" (seconds) plays the whips between shots faster, and a
    show's "clear_pieces" keeps a torn part's halves clear of the caption. Both live in their own blocks, which every
    other item's 3D cache key and clearance key leave out, so no other video's frames or measurements change."""
    assert {q["id"] for q in ITEMS if q.get("whip")} == {"fmt-types-155", "fmt-types-196", "fmt-types-199"}  # (196: the hips ranking, 155's opening)
    assert {(q["id"], t["name"]) for q in ITEMS for t in q["types"] if t.get("show", {}).get("clear_pieces")} == \
        {("fmt-types-155", "lifting")}
    q = next(x for x in ITEMS if x["id"] == "fmt-types-155")
    assert 0.1 <= q["whip"] < 0.27
    text = (ROOT / "render" / "types_scene.py").read_text()
    whip = re.search(r"# --- short whip .*?# --- end short whip\n\n", text, re.S).group(0)
    pieces = re.search(r" *# --- clear pieces .*?# --- end clear pieces\n\n", text, re.S).group(0)
    assert 'spec.get("whip")' in whip and 'spec.get("whip")' not in text.replace(whip, "")
    assert 'clear_pieces' in pieces and 'clear_pieces' not in text.replace(pieces, "")
    other = next(x for x in ITEMS if x.get("caption_clear") and x["id"] != "fmt-types-155")
    lines = [(Path("x"), 1.0)] * len(other["script"])
    segs, _, length = types.plan(other, lines)
    _, spec = types.scene_for(other, segs, int(length * types.FPS), Path("/tmp/x"), 540, 960, 1)
    assert "whip" not in spec
