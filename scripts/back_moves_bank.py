"""Writes fmt-types-190 (banks/types/back_moves.json): "Try 3 of your back muscles", the ones a mirror never shows.
The viewer does each move sitting down while that muscle lights red on a real 3D back (model "girdle_mm", the chest
video's model, fmt-types-189: it has the lats, the trapezius's three parts and the rhomboids) and the shoulder girdle
really moves. fmt-types-183, 187 and 189's format (one muscle per step, numbered, the study sheet). Not a repeat of
fmt-types-174 (the blade's six moves, a name for each move): this one names three back muscles by a move to feel each.

    python scripts/back_moves_bank.py

Three muscles, numbered (the title promises 3), the lats with the most time:
  1. the lats (latissimus dorsi)   reach up, pull your elbow down to your side, twice (they pull the arm down and back,
                                   adduction and extension; "latissimus" is Latin for widest; from the lower back to
                                   the arm bone)
  2. the upper traps (trapezius)    shrug your shoulders up to your ears, twice (it lifts the shoulder blades)
  3. the rhomboids                  squeeze your shoulder blades together, twice (they pull the blades in toward the
                                   spine; they lie under the trapezius)
Sources: OpenStax A&P 2e 11.5 (the latissimus dorsi extends, adducts and medially rotates the arm; the trapezius
elevates, the rhomboids retract the scapula), Kenhub (latissimus dorsi: origin on the lower thoracic and lumbar spine
through the thoracolumbar fascia, insertion on the humerus; the broadest muscle of the back), TeachMeAnatomy (the
superficial back muscles: trapezius over the rhomboids).
Red only on the named muscle; bones white; amber only for the names in the closing grid. The model has no pelvis, so
nothing on screen claims the lats' hip origin.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chest_moves_bank import joined_girdle  # noqa: E402
from joints_shoulder_bank import move_show as shoulder_show  # noqa: E402
from moves_sequels_bank import TAIL, types_of, view  # noqa: E402
from moves_set3_bank import BLADE_SKIN, BLADE_SOFT, RMAJ, RMIN, SPINE, UTRAP, girdle_swings  # noqa: E402
from value_b_bank import AC, ARM_FRAME, GH, HAND, SC, compact, move, xyz  # noqa: E402
from writer_bank import BANK, CREDIT, pt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from anatomy.types import NUMBER_PH  # noqa: E402

MODEL = "girdle_mm"
LAT = "Latissimus dorsi muscle.r"
RHOMB = [RMAJ, RMIN]
HUM = "Humerus.r"
ARM = [HUM, *HAND]
RIBS = [f"{w} rib.{s}" for s in "rl" for w in ("First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh",
                                               "Eighth", "Ninth", "Tenth", "Eleventh", "Twelfth")]
SPINE_B = ([f"Vertebra C{i}" for i in range(3, 8)] + [f"Vertebra T{i}" for i in range(1, 13)]
           + [f"Vertebra L{i}" for i in range(1, 6)])
SKULL = ["Occipital bone", "Parietal bone.l", "Parietal bone.r", "Temporal bone.l", "Temporal bone.r", "Atlas (C1)",
         "Axis (C2)"]
TRUNK = [*SKULL, *SPINE_B, *RIBS, "Clavicle.r", "Clavicle.l", "Scapula.r"]
BONES = [*TRUNK, *ARM]
# each step keeps only the bones around its muscle (189's pec minor: TOP_TRUNK), so the model sits between the yellow
# label and the captions with the muscle large: no skull (the traps run up the neck bones, "neck to shoulder")
_NECK = ["Atlas (C1)", "Axis (C2)", *[f"Vertebra C{i}" for i in range(3, 8)]]
_T = lambda a, b: [f"Vertebra T{i}" for i in range(a, b + 1)]
_LUMB = [f"Vertebra L{i}" for i in range(1, 6)]
_RIBN = ("First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth", "Tenth", "Eleventh",
         "Twelfth")
_RIBS_TO = lambda n: [r for r in RIBS if r.split()[0] in _RIBN[:n]]
_GIRDLE = ["Clavicle.r", "Clavicle.l", "Scapula.r"]
LAT_TRUNK = ["Vertebra C7", *_T(1, 12), *_LUMB, *RIBS, *_GIRDLE]
TRAP_TRUNK = [*_NECK, *_T(1, 5), *_RIBS_TO(4), *_GIRDLE]
RHOMB_TRUNK = ["Vertebra C7", *_T(1, 6), *_RIBS_TO(5), *_GIRDLE]
ALL3_TRUNK = [*_NECK, *_T(1, 12), *_LUMB, *RIBS, *_GIRDLE]
BOX = [[-0.3, -0.05, 0.95], [0.08, 0.16, 1.62]]  # the right half of the back with the neck and shoulder


def nth(i, of=3):
    return f"[{i}/{of}]({NUMBER_PH[i]})"


ON = [(0, 1), (60, 1)]  # (the muscle's red at full the whole step: 183's rule)


def show(parts, orient, moves, lit, pin, trunk=TRUNK, **extra):
    s = shoulder_show(parts, orient, BOX, moves, lit, lit, ON, 1, [], pin, xyz((-0.1, 0.08, 1.3)), 0.8, 1.5,
                      clear_parts=[*trunk, *lit], **extra)
    s["model"] = MODEL
    return s


def girdle_moves(st):
    """The collarbone, blade and whole arm on the chest video's joined girdle (groups 1, 2, 3: BLADE_SKIN's)."""
    return [move(["Clavicle.r"], lambda q: joined_girdle(q)["clav"], SC, st),
            move(["Scapula.r"], lambda q: joined_girdle(q)["blade"], AC, st),
            move(ARM, lambda q: joined_girdle(q)["arm"], GH, st, frame=ARM_FRAME)]


def skins(muscles):
    return [{"part": m, "bones": BLADE_SKIN[m], "soft": BLADE_SOFT.get(m, 0.025)} for m in muscles]


# ---------------------------------------------------------------------------------------------------- the moves
# 1. the lats: the arm raised up and out (the blade turned up under it, 174's TIPPED pose), pulled down to the side,
# twice, held down for the name. The lat is skinned: still along the spine and the lower ribs, its armpit end riding the
# arm bone (group 3), with a long soft blend so the sheet stretches instead of folding
HIGH = {"up": 26, "arm": 56}  # (174's tipped pose: past it the arm bone met the acromion)
LAT_ST, _ = girdle_swings(HIGH, {}, (0.6, 3.6), out=1.0, back=0.8)  # held up 0.6 s, down, up, down (the second
# pull held through "Feel it tighten")
# v2 (the main tab's Dec 30 review: the lats step stood still from 7.3 s to 23.2 s): the pull again at "It pulls your arm
# down and back" and at "Pull-ups, rows and swimming" (seconds after the step's event, from the real voice: those lines
# start at 15.07 and 17.65), each raised out 0.8 s, then pulled down 1.0 s
for _up in (14.6, 17.35):
    LAT_ST += [(_up, {}), (round(_up + 0.8, 2), HIGH), (round(_up + 0.9, 2), HIGH), (round(_up + 1.9, 2), {})]
LAT_SKIN = [[0, xyz((0.0, 0.08, 0.93)), xyz((0.0, 0.075, 1.27))],   # its inner edge on the spine, z 0.93-1.27
            SPINE,                                                   # 174's spine line, up to the neck
            [0, xyz((-0.11, 0.06, 1.0)), xyz((-0.14, 0.04, 1.12))],   # the lower ribs at the side
            [3, xyz((-0.183, 0.022, 1.33)), xyz((-0.19, 0.025, 1.25))]]  # the arm bone at its tendon tip (measured in
# girdle_mm: the lat's outer tip (-0.183, 0.022, 1.317), the arm bone's axis (-0.175, 0.025, 1.40) to (-0.208, 0.033, 1.09))
LATS_STEP = show([*LAT_TRUNK, *ARM, LAT], view(180, 5), girdle_moves(LAT_ST), [LAT], pt(LAT, [0.5, 1.0, 0.5]),
                 trunk=LAT_TRUNK, skins=[{"part": LAT, "bones": LAT_SKIN, "soft": 0.06}])

# 2. the upper traps: a shrug, twice (174's elevation, seen from behind)
def reps(rest, peak, starts=(1.0, 3.5), out=0.8, hold=0.6, back=0.8):
    """Up (or together), hold, back, at each start: the coordinator's round 9 note (the shrug and squeeze read as a
    clear move only with a held peak and a return)."""
    pts = [(0, rest)]
    for t in starts:
        pts += [(t, rest), (round(t + out, 2), peak), (round(t + out + hold, 2), peak),
                (round(t + out + hold + back, 2), rest)]
    return pts


SHRUG = {"elev": 18}  # (174's; 21, 24 and 30 ran the collarbone into the blade, so the shrug reads by its held peak)
TRAP_ST = reps({}, SHRUG)
TRAPS_STEP = show([*TRAP_TRUNK, *ARM, UTRAP], view(165, 8), girdle_moves(TRAP_ST), [UTRAP],
                  pt(UTRAP, [0.5, 1.0, 0.5]), trunk=TRAP_TRUNK, skins=skins([UTRAP]))

# 3. the rhomboids: the blades squeezed together, twice (174's retraction, from behind and above)
RHOMB_ST = reps({}, {"prot": -6})  # (-10 pushed the first rib into the collarbone, -8
# the rhomboid minor into the blade)
RHOMB_STEP = show([*RHOMB_TRUNK, *ARM, *RHOMB], view(180, 25), girdle_moves(RHOMB_ST), RHOMB, pt(RMAJ, [0.5, 1.0, 0.5]),
                  trunk=RHOMB_TRUNK, skins=skins(RHOMB))

# 4. all 3 together, counted 1 2 3 (189's payoff), the arm hanging: the hook's last shot, all three lit (the title
# promises 3); no grid cell
MUSCLES = [LAT, UTRAP, *RHOMB]
COUNT = {LAT: 0.85, UTRAP: 1.3, RMAJ: 1.85}  # each name's time in the line ("L1+x"): "lats, traps, rhomboids"
ALL3_SETTLE = 0.35  # (183 round 8b: the one being counted brightest, the ones counted before lighter)
ALL3_STEP = show([*ALL3_TRUNK, *ARM, *MUSCLES], view(180, 5), [], MUSCLES, pt(LAT, [0.5, 1.0, 0.5]),
                 trunk=ALL3_TRUNK, no_cell=True)
_g = ALL3_STEP["organ"]["glow"][0]
_order = [([LAT], COUNT[LAT]), ([UTRAP], COUNT[UTRAP]), (RHOMB, COUNT[RMAJ])]
ALL3_STEP["organ"]["glow"] = []
for _i, (_m, _t) in enumerate(_order):
    _nxt = _order[_i + 1][1] if _i + 1 < len(_order) else None
    _k = [[0, 0.9], [0.5, 0.9], [0.8, 0.1], [f"L1+{_t:.2f}", 0.1], [f"L1+{_t + 0.3:.2f}", 0.9]]  # (all lit at the
    # opening: the hook plays it)
    if _nxt is not None:
        _k += [[f"L1+{_nxt:.2f}", 0.9], [f"L1+{_nxt + 0.3:.2f}", ALL3_SETTLE]]
    _k += [["L1+2.4", _k[-1][1]], ["L1+2.6", 0.9], [60, 0.9]]  # (all three up together once counted)
    ALL3_STEP["organ"]["glow"].append({**_g, "parts": _m, "keys": _k})
ALL3_TAGS = [(LAT, "1", [0.3, 1.0, 0.4], [8, 0], 930), (UTRAP, "2", [0.3, 1.0, 0.5], [8, 0], 930),
             (RMAJ, "3", [0.5, 1.0, 0.5], [8, 0], 930)]  # (column tags, as 183, 187 and 189)
ALL3_STEP["organ"]["notes"] = [{"text": n, "when": [f"L1+{COUNT[m]:.2f}", "END"], "pins": [pt(m, a)],
                                "place": [540, 900], "color": [255, 255, 255], "style": "tag", "offset": off,
                                "column": col} for m, n, a, off, col in ALL3_TAGS]

SHOWS = {"lats": LATS_STEP, "traps": TRAPS_STEP, "rhomboids": RHOMB_STEP, "all3": ALL3_STEP}
CAMS = {"lats": (1.245, 0, (0.095, 0.08, 1.327)), "traps": (0.65, 0, (0.07, 0.07, 1.494)),
        "rhomboids": (0.635, 0, (0.03, 0.09, 1.413)), "all3": (1.3, 0, (0.098, 0.08, 1.374))}
# (each step's model between its yellow label and the captions, y 0.24-0.69 of the frame, the spine right of centre
# so the hanging hand passes right of the captions). The show's own focus is the steady cam's, so the hook (which
# frames on the show's focus and zoom 0.8) can repeat the step's framing a little smaller, under the big title
for _n, (_z, _t, _p) in CAMS.items():
    SHOWS[_n]["steady_cam"] = {"zoom": _z, "turn": _t, "focus": xyz(_p)}
    SHOWS[_n]["focus"] = xyz(_p)
# v2: the camera eases out a little through "That's your lat" and "Latissimus means widest" (the whole width), then
# pushes back in along "It runs from your lower back all the way to your arm bone" (to the checked framing; wider
# than it stays clear of the label and the captions)
SHOWS["lats"]["steady_cam"]["push"] = [{"t": ["L3", "L4+3.3"], "zoom": round(CAMS["lats"][0] * 1.12, 3)},
                                       {"t": ["L5", "L5+2.5"]}]
# the closing grid's cells (the 188/189 study sheet: every muscle large and about the same size in its cell, no cell
# edge through a bone): each cell is its step's held end pose, the far bones left out and the arm bone cut short (a
# "swap" at a time the step never reaches, so only the cell uses it). The cell picture is cropped to what shows
# (chart_pic), so the camera stays wide and the muscle is made large by hiding the bones around it
CELL_T = 30.0
_LEFT = [r for r in RIBS if r.endswith(".l")] + ["Clavicle.l"]
_CERV = [f"Vertebra C{i}" for i in range(3, 8)]
_TH = lambda *keep: [f"Vertebra T{i}" for i in range(1, 13) if i not in keep]
_LUM = [f"Vertebra L{i}" for i in range(1, 6)]
_RIBS_R = lambda *keep: [r for r in RIBS if r.endswith(".r") and r.split()[0] not in keep]
CELLS = {  # step: (zoom, focus, hidden, arm bone cut at height z; None: the arm bone left out)
    "lats": (0.7, pt(LAT, [0.5, 0.5, 0.5]), [*HAND, *_LEFT, *_CERV, "Clavicle.r", *_TH(7, 8, 9, 10, 11, 12),
                                             *_RIBS_R("Ninth", "Tenth", "Eleventh", "Twelfth")], 1.24),
    "traps": (0.7, pt(UTRAP, [0.5, 0.5, 0.5]), [*HAND, HUM, *_LEFT, *_TH(1, 2, 3), *_RIBS_R("First"), "Scapula.r"],
              None),  # (down to T3: run 5's traps had 1.3x the lats' red, run 6's with the blade 0.46x)
    "rhomboids": (0.7, pt(RMAJ, [0.5, 0.5, 0.5]), [*HAND, HUM, *_LEFT, *SKULL, *_CERV[:-1], "Clavicle.r",
                                                   *_TH(1, 2, 3, 4, 5), *_LUM, *_RIBS_R()], None),  # (spine to
    # blade only, so the thin muscle is as large as the other two: run 5 had it at 58% of the traps' red)
}
for _n, (_z, _p, _hide, _cut) in CELLS.items():
    _parts = set(SHOWS[_n]["parts"])
    SHOWS[_n].update(chart_t=CELL_T, chart_cam={"zoom": _z, "focus": _p},
                     swap={"at": CELL_T - 1.0, "hide": [h for h in _hide if h in _parts],
                           "clip": {HUM: _cut} if _cut else {}})
HOOK_SMALL = 1.08 / (0.8 * 1.02)  # (the hook's push runs 1.08 to 0.96 of zoom 0.8: its middle, 8% smaller)
HOOK_FIT = {"lats": (1.04, 0.03), "traps": (1.04, 0.03), "rhomboids": (1.08, 0.07), "all3": (1.16, 0.075)}  # (each
# shot's top clear of the title: smaller still, and lower by this much of the frame)
FLASH_FRAME = {n: (round(CAMS[n][0] * HOOK_SMALL * k, 3), d) for n, (k, d) in HOOK_FIT.items()}
FLASH_WINDOW = {"lats": [0.9, 1.8], "traps": [1.0, 1.9], "rhomboids": [1.0, 1.9], "all3": [0.0, 0.5]}
for _n, (_z, _f) in FLASH_FRAME.items():
    SHOWS[_n].update(flash_zoom=_z, flash_drop=_f, flash_window=FLASH_WINDOW[_n])

# ---------------------------------------------------------------------------------------------------- the words
PH = {"lat": "[latissimus dorsi](lætˈɪsɪməs dˈɔːɹsaɪ)", "trap": "[trapezius](tɹəpˈiːziəs)",
      "rhomb": "[rhomboids](ɹˈɑːmbɔɪdz)"}
LINES = {
    "lats": [f"{nth(1)}, raise an arm out to the side, then pull your elbow down hard to your side.",
             "Feel it tighten at the back of your armpit.", f"That's your lat, the {PH['lat']}.", "[Latissimus](lætˈɪsɪməs) means [widest](wˈaɪdəst). It's the widest muscle in your back.",
             "It runs from your lower back all the way to your arm bone.",
             "It pulls your arm down and back, like a pull-up.", "Pull-ups, rows and swimming all lean on it."],
    "traps": [f"{nth(2)}, shrug your shoulders up to your ears.", f"That's your upper traps, part of the {PH['trap']}.",
              "They lift your shoulder blades."],
    "rhomboids": [f"{nth(3)}, squeeze your shoulder blades together.", f"That's your {PH['rhomb']}, under your traps.",
                  "They help pull your shoulder blades in toward your spine."],
    "all3": ["All 3 of them: lats, traps, rhomboids."],  # (blind round 3: "together" ARGUABLE,
    # the shrug works against the lats' pull)
}
CHART = {  # (chart_lead, as 181-189): the muscle big in amber, its job, where it is
    "lats": ["1/3 LATS", "LATS", "Pull your arm down and back", "Latissimus dorsi (low back to arm)"],
    "traps": ["2/3 UPPER TRAPS", "UPPER TRAPS", "Shrug your shoulders up", "Trapezius (neck to shoulder)"],
    "rhomboids": ["3/3 RHOMBOIDS", "RHOMBOIDS", "Help squeeze your blades together", "Under the traps (spine to blade)"],
    "all3": ["ALL 3", "ALL 3", "Your 3 back muscles"],  # ("no_cell": not in the grid)
}
PLACES = {k: [[150, 410], 1] for k in SHOWS}
WHY = ("OpenStax A&P 2e 11.5: the latissimus dorsi extends, adducts and medially rotates the humerus; the trapezius "
       "elevates the scapula (upper fibers) and the rhomboids retract it. Kenhub, latissimus dorsi: from the spinous "
       "processes of the lower thoracic and lumbar vertebrae (via the thoracolumbar fascia), the iliac crest and the "
       "lower ribs to the intertubercular sulcus of the humerus; the broadest muscle of the back (Latin latissimus, "
       "broadest). TeachMeAnatomy, the superficial back muscles: the rhomboids lie deep to the trapezius.")
SOURCES = ["https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs",
           "https://www.kenhub.com/en/library/anatomy/latissimus-dorsi-muscle",
           "https://www.kenhub.com/en/library/anatomy/trapezius-muscle",
           "https://teachmeanatomy.info/back/muscles/superficial/"]
SEND = "Send this to the friend who skips back day 'cause the mirror can't see it 🪞"  # ("because": 4 caption rows)
ITEM = {
    "id": "fmt-types-190", "scene": "parts",
    "for": "A&P, nursing, PT and kinesiology students (and anyone who trains back): three back muscles a mirror never "
           "shows, each felt with a seated move while it lights up and the shoulder girdle moves; fmt-types-174 named "
           "the blade's moves, this names the muscles. The closing grid is the save sheet.",
    "title": "Try 3 of your back muscles, the ones a mirror never shows",
    "question": "Which one could you feel the most?",
    "hook": "Your back has muscles you rarely see. Try 3 of them.",  # (blind round 1: "you can't see these 3
    # in a mirror" FALSE, the upper traps show from the front)
    "hook_title": "TRY 3 OF YOUR BACK MUSCLES", "hook_title_rows": 2,
    "hook_speed": 1.22,
    "intro": "Here are 3 of your back muscles.", "skip_intro": True,
    "flash": ["lats", "traps", "rhomboids", "all3"], "flash_close": True, "hook_cuts": True,
    "flash_mystery": ["lats", "traps", "rhomboids"], "caption_phrases": True,
    "hook_marks": False,
    "chart_lead": True, "chart_lead_fit": True, "chart_lead_even": True, "chart_low_centred": True,
    "chart_lead_rank": [6, 10], "chart_rows": [2, 1],
    "hook_caption_y": 1470, "caption_y": 1470,
    "tags_off_model": True, "no_leaders": True, "grid_title_clear_mark": True,
    "types": [{**t, **({"tail": 0.9} if t["name"] == "all3" else {})} for t in types_of(CHART, LINES, SHOWS, PLACES)],
    "outro": [SEND.rsplit(" ", 1)[0] + "."],
    "grid_title": "YOUR BACK MUSCLES", "why": WHY,
    "hashtags": ["#anatomy", "#anatomyandphysiology", "#backday", "#physicaltherapy", "#nursingstudent"],
    "sources": SOURCES, "credit": CREDIT,
    "send": SEND, "music": "lofi-3",
    "caption_first": "Your back has muscles you rarely see. Try 3 of them 💪",
    "caption_second": "The lats pull your arm down and back, the upper traps shrug your shoulders, and the rhomboids help squeeze "
                      "your shoulder blades together. From OpenStax A&P 11.5, Kenhub and TeachMeAnatomy.",
    "quick_cuts": True,
    **TAIL, "outro_seconds": 0.0, "end_seconds": 2.6}

if __name__ == "__main__":
    path = BANK / "back_moves.json"
    path.write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {ITEM['id']} {ITEM['title']}")
