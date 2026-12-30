"""Writes fmt-types-187 (banks/types/glute_moves.json): "Your 3 glute muscles (maximus, medius, minimus) and what each
one does". The viewer does each move standing by a chair while the muscle doing it lights red on a real 3D hip (model
"leg_mm", fmt-types-162's rig) and pulls the thigh bone. fmt-types-183's format (one muscle per step, a numbered
payoff, the study-sheet grid). Not a repeat of fmt-types-162, which went through the hip's six MOVES: this one goes
through the three MUSCLES.

    python scripts/glute_moves_bank.py

Three muscles, two moves (honest: two of them share a job):
  1. gluteus maximus  swing a straight leg back (extension; it's also what gets you up out of a chair and up stairs)
  2. gluteus medius   lift the leg out to the side (abduction)
  3. gluteus minimus  the same move: it lifts the leg out too (the same actions as the medius, TeachMeAnatomy)
The payoff (OpenStax A&P 2e 11.6): they stack, the maximus on top, the medius deep to it, the minimus deepest. Each
layer lifts off the hip in turn, counted 1 2 3 (fmt-types-178's count tags), so the smallest isn't hidden.
Sources: OpenStax 11.6 (the order of the layers, the largest and the smallest); TeachMeAnatomy, the gluteal region
(actions: the maximus the main extensor of the thigh, used when force is needed, as in climbing; the medius and the
minimus abduct and medially rotate, and keep the pelvis level when walking); Kenhub, gluteus maximus (the main
extensor of the hip, active when climbing).
Red (the 148/177 material) only on the named muscle, by itself in its own step (183: faded neighbours read as
ghosts); bones white. Amber only for the names in the closing grid.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from moves_sequels_bank import (GMAX, GMED, GMIN, PELVIS, PH_GMAX, PH_GMED, TAIL, THIGH, hip_moves,  # noqa: E402
                                move_show, span, swings, types_of, view)
from value_b_bank import Z, about, compact, keys_t, rot, xyz  # noqa: E402
from writer_bank import BANK, CREDIT, pt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from anatomy.types import NUMBER_PH  # noqa: E402

PH_GMIN = "[gluteus minimus](ɡlˈuːtiəs mˈɪnɪməs)"


def nth(i, of=3):
    return f"[{i}/{of}]({NUMBER_PH[i]})"


ON = [(0, 1), (60, 1)]  # (the muscle's red at full the whole step: 183's rule)


FEMUR = THIGH[0]
CLIP_Z = 0.62  # the thigh bone cut mid-shaft (the engine's "clip", as the oesophagus): whole, it filled the height
# between the tag and the captions and left each muscle ~150 px (the main tab, Dec 29: "taught part large in frame")
BONES = [*PELVIS, FEMUR]  # (no kneecap: with the femur cut it floated by itself)


def show(muscle, orient, moves, pin, **extra):
    s = move_show("leg_mm", [*BONES, muscle], orient, [[-0.2, -0.16, 0.42], [0.1, 0.2, 1.02]], moves, [muscle],
                  [muscle], ON, 1, [], pin, xyz((-0.1, 0.04, 0.84)), 0.9, 1.7, clear_parts=[*BONES, muscle], **extra)
    s["organ"]["clip"] = {FEMUR: CLIP_Z}
    return s


# ---------------------------------------------------------------------------------------------------- the moves
# 1. extension: from 30 degrees forward to 25 back, twice, seen from the right side and a little behind (the main tab,
# round 1: from behind (162's view) the swing was foreshortened and barely read)
H_EXT = swings(30, -25, (0.6, 3.6))
SPAN_GMAX = span(GMAX, (-0.06, 0.06, 0.86), (-0.118, 0.022, 0.77), 0, 1)
GMAX_STEP = show(GMAX, view(105, 10), hip_moves("flex", H_EXT, parts=[FEMUR]), pt(GMAX, [0.4, 0.6, 0.5]),
                 spans=[SPAN_GMAX])

# 2-3. abduction: the leg lifts 40 degrees out to the side, twice (162's), seen from behind and above, where the
# medius sits on the hip bone's outer face; 3 the same camera and the same move (183: "same move again" looks the same)
H_ABD = swings(0, 40, (0.6, 3.6))
SPAN_GMED = span(GMED, (-0.115, 0.025, 0.885), (-0.138, 0.03, 0.852), 0, 1)
SPAN_GMIN = span(GMIN, (-0.12, 0.005, 0.88), (-0.14, 0.016, 0.86), 0, 1)
ABD_VIEW = view(160, 30)
GMED_STEP = show(GMED, ABD_VIEW, hip_moves("out", H_ABD, parts=[FEMUR]), pt(GMED, [0.4, 0.6, 0.6]), spans=[SPAN_GMED])

# 4. the payoff: all 3 in place on the still hip; as each is named it lights, is numbered and peels back a little
# about its fixed edge, like a page (the main tab: lifted far off, as an exploded diagram, a stranger loses where they
# sit), so the one under it shows: the maximus about its inner edge by the sacrum, the medius up like a lid about the
# hip bone's crest, seen from the side and a little below, so the minimus shows on the bone under it (Dec 29 stills:
# from behind, or lifted less, the medius still hid it)
GLUTES = [GMAX, GMED, GMIN]
L2_AT = 1.96  # the payoff's second line ("Maximus on top...") starts this long after its event (the real voice, Dec 29)
ALL3_COUNT = {GMAX: 0.0, GMED: 1.0, GMIN: 2.0}  # each name's time in that line ("L2+x"), when it lights and is numbered
PEEL = {GMAX: ((-0.02, 0.1, 0.86), Z, -25), GMED: ((-0.12, 0.03, 0.99), np.array([0.0, 1.0, 0.0]), 60)}
# (pivot, axis, degrees)
PEEL_DELAY, PEEL_DUR, ALL3_END = 0.25, 0.6, 9.0
ALL3_SETTLE = 0.35  # (183 round 8b: the one being counted brightest, the ones counted before lighter than unlit)


def peeled(part, pivot, axis, deg, at=None, end=ALL3_END):
    a = L2_AT + ALL3_COUNT[part] + PEEL_DELAY if at is None else at

    def motion(t):
        f = min(1.0, max(0.0, (t - a) / PEEL_DUR))
        return about(np.array(pivot), rot(axis, deg * f * f * (3 - 2 * f)))  # (eased: smoothstep)
    return {"parts": [part], "pivot": xyz(pivot), "keys": keys_t(motion, end, np.array(pivot), np.eye(3))}


def all3_show(orient, peel, tags, parts=BONES):
    s = move_show("leg_mm", [*parts, *GLUTES], orient, [[-0.2, -0.16, 0.42], [0.1, 0.2, 1.08]],
                  [peeled(m, *peel[m]) for m in peel], GLUTES, GLUTES, ON, 1, [], pt(GMED, [0.5, 0.5, 0.5]),
                  xyz((-0.1, 0.06, 0.88)), 0.7, 1.0, clear_parts=[*parts, *GLUTES], no_cell=True)
    s["organ"]["clip"] = {FEMUR: CLIP_Z}
    glow, order = s["organ"]["glow"][0], list(ALL3_COUNT.items())
    s["organ"]["glow"] = []
    for i, (m, t) in enumerate(order):
        nxt = order[i + 1][1] if i + 1 < len(order) else None
        keys = [[0, 0.1], [f"L2+{t:.2f}", 0.1], [f"L2+{t + 0.3:.2f}", 0.9]]
        if nxt is not None:
            keys += [[f"L2+{nxt:.2f}", 0.9], [f"L2+{nxt + 0.3:.2f}", ALL3_SETTLE]]
        s["organ"]["glow"].append({**glow, "parts": [m], "keys": keys + [[60, keys[-1][1]]]})
    s["organ"]["notes"] = [{"text": n, "when": [f"L2+{ALL3_COUNT[m]:.2f}", "END"], "pins": [pt(m, at)],
                            "place": [540, 900], "color": [255, 255, 255], "style": "tag", "offset": off,
                            **({"column": col} if col else {})}
                           for m, n, at, off, col in tags]
    return s


ALL3_TAGS = [(GMAX, "1", [0.5, 0.9, 0.6], [-8, 0], 150), (GMED, "2", [0.5, 0.5, 0.9], [8, 0], 830),
             (GMIN, "3", [0.2, 0.5, 0.5], [8, 0], 830)]  # (column tags, as 183: the number off the muscles, a
# hairline to its muscle; pointer_check: a tag on a lit muscle fails)
ALL3_STEP = all3_show(view(95, -10), PEEL, ALL3_TAGS)

# 3. (after the payoff's peel, which it borrows) the minimus: the step opens on the medius in place, lit, which lifts
# like a lid about the crest (the payoff's peel) and goes dark, so the minimus shows under it and lights; then 2's
# move, a little later (the main tab, round 1: 2/3 and 3/3 were the same red oval in the same spot, so a stranger saw
# the same muscle twice; now the picture says "under the medius")
H_ABD3 = swings(0, 40, (1.0, 3.4))  # (the second lift done (4.5 s) before the push at its place line)
GMIN_LID = ((-0.12, 0.03, 0.99), np.array([1.0, 0.0, 0.0]), -35)  # (up and back about the crest: from 2's camera the
# payoff's sideways lid stuck out over the minimus; this one lifts above it, Dec 29 stills)
GMIN_STEP = move_show(
    "leg_mm", [*BONES, GMIN, GMED], ABD_VIEW, [[-0.2, -0.16, 0.42], [0.1, 0.2, 1.02]],
    [*hip_moves("out", H_ABD3, parts=[FEMUR]), peeled(GMED, *GMIN_LID, at=0.15, end=9.0)], [GMIN, GMED], [GMIN],
    ON, 1, [], pt(GMIN, [0.4, 0.6, 0.6]), xyz((-0.1, 0.04, 0.84)), 0.9, 1.7, spans=[SPAN_GMIN],
    clear_parts=[*PELVIS, GMIN])  # (only the hip and the muscle count for the caption clearance: see the push below)
GMIN_STEP["organ"]["clip"] = {FEMUR: CLIP_Z}
# (round 2 review: left on screen, the dark lifted medius was bigger and stronger than the minimus and read as "it")
# once lifted, the medius fades out completely by 1.2 s (the organ "window" alpha), so only the minimus is on the bone
GMIN_STEP["organ"]["window"] = {"parts": [GMED], "keys": [[0, 1.0], [0.8, 1.0], [1.2, 0.0], [60, 0.0]]}
_g = GMIN_STEP["organ"]["glow"][0]
GMIN_STEP["organ"]["glow"] = [{**_g, "parts": [GMED], "keys": [[0, 0.9], [0.75, 0.9], [0.95, 0.1], [60, 0.1]]},
                              {**_g, "parts": [GMIN], "keys": [[0, 0.1], [0.6, 0.1], [0.9, 0.9], [60, 0.9]]}]

SHOWS = {"gmax": GMAX_STEP, "gmed": GMED_STEP, "gmin": GMIN_STEP, "all3": ALL3_STEP}
# One framing per step ("steady_cam", as 183): [zoom, turn, body point]
def aim(p, yaw, right):
    """A body point to centre the camera on, so the subject sits `right` metres right of p on screen (- left)."""
    return tuple(np.array(p) - rot(Z, yaw).T @ np.array((right, 0.0, 0.0)))


CAMS = {"gmax": (0.86, 0, (-0.08, 0.06, 0.851)), "gmed": (0.79, 0, aim((-0.11, 0.03, 0.884), 160, 0.038)),
        "gmin": (0.79, 0, aim((-0.11, 0.03, 0.884), 160, 0.038)), "all3": (0.903, 0, (-0.1, 0.05, 0.842))}
# (each whole model between its tag (y 422) and the caption clearance limit (1327), measured: anatomy.types clearance)
for _n, (_z, _t, _p) in CAMS.items():
    SHOWS[_n]["steady_cam"] = {"zoom": _z, "turn": _t, "focus": xyz(_p)}
# the minimus pushed in for its place line (183's supraspinatus: the small one close up), once the second lift has
# finished and holds: the thigh bone then runs off the right edge above the captions (only the hip and the muscle
# count for the caption clearance; pointer_check's caption boxes guard the bone)
SHOWS["gmin"]["steady_cam"]["push"] = [{"t": ["L3-0.2", "L3+0.4"], "zoom": 0.66, "focus": xyz(aim((-0.109, 0.0095, 0.888), 160, 0.05))}]  # (moved right: the sacrum was sliced by the left edge)
for _n, (_z, _p) in {"gmax": (0.6, pt(GMAX, [0.5, 0.5, 0.5])), "gmed": (0.6, pt(GMED, [0.5, 0.5, 0.5])),
                     "gmin": (0.6, pt(GMIN, [0.5, 0.5, 0.5]))}.items():
    SHOWS[_n]["chart_cam"] = {"zoom": _z, "focus": _p}
# (the main tab, round 1: the cell edge sliced the sacrum in 2's and 3's cells, like a clipping error) those cells show
# the right hip bone only, and 3's without the lifted medius
SHOWS["gmed"]["chart_hide"] = ["Sacrum", "Coccyx", "Hip bone.l"]
SHOWS["gmin"]["chart_hide"] = ["Sacrum", "Coccyx", "Hip bone.l", GMED]
FLASH_FRAME = {"gmax": (1.069, 0.0513), "gmed": (1.03, 0.083), "gmin": (1.1, 0.096), "all3": (1.443, -0.0182)}
FLASH_WINDOW = {"gmax": [0.6, 1.6], "gmed": [0.6, 1.6], "gmin": [1.6, 2.6], "all3": [4.2, 5.2]}  # (3: the lid open)
for _n, (_z, _f) in FLASH_FRAME.items():  # (all3 last, its layers peeled back)
    SHOWS[_n].update(flash_zoom=_z, flash_drop=_f, flash_window=FLASH_WINDOW[_n])

# ---------------------------------------------------------------------------------------------------- the words
LINES = {
    "gmax": [f"{nth(1)}, hold a chair and swing one leg straight back.", "Squeeze as it goes back.",
             f"That's your {PH_GMAX}, the biggest.", "It also helps get you up out of a chair and up the stairs."],
    "gmed": [f"{nth(2)}, lift that leg out to the side.", "Put a hand on the side of your hip: it tightens.",
             f"That's your {PH_GMED}, partly under the maximus.", "It keeps your hips level when you walk."],
    "gmin": [f"{nth(3)}, the same move again.",
             f"Your {PH_GMIN}, the deepest and smallest, does it too.", "It sits right under the medius, on the hip bone.",
             "So those two share the same jobs."],
    "all3": ["All 3 are stacked in layers on your hip.", "Maximus on top, medius under it, minimus deepest."],
}
CHART = {  # (chart_lead, as 181-183): the muscle big in amber, its job, where it sits; the muscle red in each cell
    "gmax": ["1/3 GLUTEUS MAXIMUS", "GLUTEUS MAXIMUS", "Swings your leg back", "Top layer, the biggest"],
    "gmed": ["2/3 GLUTEUS MEDIUS", "GLUTEUS MEDIUS", "Lifts your leg out", "Partly under the maximus"],
    "gmin": ["3/3 GLUTEUS MINIMUS", "GLUTEUS MINIMUS", "Lifts it out too", "Deepest, the smallest"],
    "all3": ["ALL 3 TOGETHER", "ALL 3", "Stacked in layers"],  # ("no_cell": not in the grid)
}
PLACES = {k: [[150, 410], 1] for k in SHOWS}
WHY = ("OpenStax A&P 2e 11.6: the gluteus maximus is the largest; deep to it is the gluteus medius, and deep to the "
       "gluteus medius is the gluteus minimus, the smallest of the trio. TeachMeAnatomy, the gluteal region: the "
       "gluteus maximus is the main extensor of the thigh and assists with lateral rotation, used when force is "
       "required, such as running or climbing; the gluteus medius and minimus both abduct and medially rotate the "
       "lower limb and stabilise the pelvis during walking. Kenhub, gluteus maximus: the main extensor of the hip "
       "joint, active when climbing.")
SOURCES = ["https://openstax.org/books/anatomy-and-physiology-2e/pages/11-6-appendicular-muscles-of-the-pelvic-girdle-and-lower-limbs",
           "https://teachmeanatomy.info/lower-limb/muscles/gluteal-region/",
           "https://www.kenhub.com/en/library/anatomy/gluteus-maximus-muscle"]
SEND = "Send this to the friend who's been sitting on all 3 of these all day 🪑"
ITEM = {
    "id": "fmt-types-187", "scene": "parts",
    "for": "A&P, nursing, PT and kinesiology students (and anyone who trains glutes): the three gluteal muscles by what "
           "each one does, each move done standing by a chair while that muscle lights up and pulls the thigh bone, "
           "then the three layers lifting off one by one. fmt-types-162 went through the hip's moves; the closing "
           "grid is the save sheet.",
    "title": "Your 3 glute muscles (maximus, medius, minimus) and what each one does",
    "question": "Which of the 3 could you feel the most?",
    "hook": "Your butt has 3 big glute muscles, stacked in layers. Try each one.",
    "hook_title": "TRY YOUR 3 GLUTE MUSCLES", "hook_title_rows": 2,  # (2 rows, the main tab: the model twice as big)
    "intro": "Here are your 3 glute muscles.", "skip_intro": True,
    "flash": ["gmax", "gmed", "gmin", "all3"], "flash_close": True, "hook_cuts": True,  # (all3 last: the layers apart)
    "flash_mystery": ["gmax", "gmed", "gmin"], "caption_phrases": True,
    "hook_marks": False,
    "chart_lead": True, "chart_lead_fit": True, "chart_lead_even": True, "chart_low_centred": True,
    "chart_lead_rank": [6, 10], "chart_rows": [2, 1],  # (three across left each name a third of the width)
    "hook_caption_y": 1470, "caption_y": 1470,
    "tags_off_model": True, "no_leaders": True, "grid_title_clear_mark": True,
    "types": [{**t, **({"tail": 1.2} if t["name"] == "all3" else {})} for t in types_of(CHART, LINES, SHOWS, PLACES)],
    "outro": [SEND.rsplit(" ", 1)[0] + "."],
    "grid_title": "3 GLUTE MUSCLES", "why": WHY,
    "hashtags": ["#anatomy", "#anatomyandphysiology", "#glutes", "#physicaltherapy", "#nursingstudent"],
    "sources": SOURCES, "credit": CREDIT,
    "send": SEND, "music": "lofi-3",
    "caption_first": "Your butt has 3 big glute muscles, stacked in layers. Try each one 💪",
    "caption_second": "Gluteus maximus swings your leg back (and helps get you out of a chair), gluteus medius and minimus "
                      "both lift it out to the side. From OpenStax A&P 11.6, TeachMeAnatomy and Kenhub.",
    "quick_cuts": True,
    **TAIL, "outro_seconds": 0.0, "end_seconds": 3.0}

if __name__ == "__main__":
    path = BANK / "glute_moves.json"
    path.write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {ITEM['id']} {ITEM['title']}")
