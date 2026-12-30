"""Writes fmt-types-195 (banks/types/deltoid_moves.json): "Try the 3 parts of your shoulder muscle". Muscle-first: the
deltoid's three parts, each lit by itself while the arm does the move the viewer copies, on a real 3D shoulder (model
"shoulder_mm", fmt-types-148 and 183's rig: it has the deltoid's three parts). fmt-types-183, 187, 189 and 190's
format (one part per step, numbered, all 3 counted, the study sheet). Not a repeat of fmt-types-148 (the shoulder's six
moves, a main muscle behind each) or 177 (how the arm gets overhead, four muscles in turn): this one is one muscle's
three parts, a move to feel each.

    python scripts/deltoid_moves_bank.py

Three parts, numbered (the title promises 3):
  1. front, the clavicular (anterior) part   raise your arm straight forward (flexion, with the pectoralis major)
  2. middle, the acromial (lateral) part     raise your arm out to the side (abduction: the main abductor once the
                                             supraspinatus has started the lift, the first ~15 degrees, Kenhub)
  3. back, the spinal (posterior) part       swing your arm straight back (extension, assisting the latissimus dorsi;
                                             rowing uses it, Wikipedia)
  all 3 counted, front middle back; they meet on one bump about halfway down the arm bone (the deltoid tuberosity)
Sources: Kenhub, the deltoid muscle (the parts, origins, insertion, actions, the 15 degrees, the name), Wikipedia, deltoid
muscle (the posterior fibres assist the lats; rowing), OpenStax A&P 2e 11.5 (the major abductor of the arm), CDC Pink
Book ch. 6 (the deltoid is a recommended IM vaccine site, preferred in adults).
Red only on the named part, by itself in its own step (183: faded neighbours read as ghosts); bones white. The arm
moves about the shoulder ball alone, as 148 and 183 (no claim on screen about the shoulder blade).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from joints_shoulder_bank import (AC_DELT, ARM, CL_DELT, CLAV, HUM, SCAP, TOP, arm_keys, move_show,  # noqa: E402
                                  span, stops)
from moves_sequels_bank import TAIL, types_of, view  # noqa: E402
from shoulder_trial_bank import BEND  # noqa: E402
from value_b_bank import compact, track, xyz  # noqa: E402
from writer_bank import BANK, CREDIT, pt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from anatomy.types import NUMBER_PH  # noqa: E402

PS_DELT = "Scapular spinal part of deltoid muscle.r"
DELTS = [CL_DELT, AC_DELT, PS_DELT]
FOREARM = ["Radius.r", "Ulna.r"]
RIBS = [f"{w} rib.r" for w in ("First", "Second", "Third", "Fourth", "Fifth", "Sixth")]
STERNUM = ["Manubrium of sternum", "Body of sternum"]
SPINE = [f"Vertebra T{i}" for i in range(1, 7)]
TRUNK = [*STERNUM, *RIBS, *SPINE, CLAV, SCAP]
END = 18.0  # moves keyed this long after each step's event (188's lesson: past it a show holds its last key)


def nth(i, of=3):
    return f"[{i}/{of}]({NUMBER_PH[i]})"


ON = [(0, 1), (60, 1)]  # (the part's red at full the whole step: 183's rule)


def reps(peak, starts, out=1.0, hold=0.6, back=0.9, rest=0.0):
    """Up, hold, back down at each start (seconds after the step's event): 190's rule, a held peak and a return."""
    pts = [(0, rest)]
    for t in starts:
        pts += [(t, rest), (round(t + out, 2), peak), (round(t + out + hold, 2), peak),
                (round(t + out + hold + back, 2), rest)]
    return pts + [(END, rest)]


def step(lit, orient, kind, pts, pin, spans, trunk=TRUNK, **extra):
    moves = [{"parts": ARM, "pivot": xyz(TOP), "keys": arm_keys(lambda t: track(t, pts), kind, END)}] if pts else []
    return move_show([*trunk, *ARM, *lit], orient, [[-0.3, -0.12, 0.84], [0.04, 0.14, 1.5]], moves, lit, lit, ON, 1,
                     [], pin, xyz((-0.17, 0.0, 1.3)), 0.8, 1.5, spans=spans, clear_parts=[*trunk, *ARM, *lit], **extra)


# ---------------------------------------------------------------------------------------------------- the moves
# each part bends only between its still top and the ball's centre, spread over BEND steps (172's fix: 148's two-hook
# blend caved the deltoid in two on the lift); the part along the arm bone turns whole with it
# Line starts after each step's event (real voice, speed 1.1, line gap 0.4; tools/length.py): front -0.13, 2.01, 3.95,
# 5.65 (step ends 8.72); middle -0.13, 1.97, 4.47 (9.05); back -0.13, 2.30, 4.66 (8.15); all3 -0.13, 1.75, 4.90 (8.38).
# A rep starts on every line that names the move or what the part does (the main tab's rule, Dec 31: when the voice
# names a movement it happens then; nothing still for more than ~4 s); the "where it starts" lines push in instead
FRONT_T = reps(80, (0.1, 2.1, 5.7))  # (under 80: the keys gimbal-lock)
MID_T = reps(76, (0.1, 2.1)) [:-1] + reps(76, (4.6,), out=1.4, hold=0.8, back=1.2)[1:]  # (the third lift slower:
# "a small cuff muscle helps start the lift, then this part does most of it")
BACK_T = reps(50, (0.1, 2.4, 4.8))
FRONT_STEP = step([CL_DELT], view(65, 5), "flex", FRONT_T, pt(CL_DELT, [0.5, 0.0, 0.6]),
                  [span(CL_DELT, [0.5, 0.5, 1.0], [0.5, 0.5, 0.7], 0, 1, BEND)])
MID_STEP = step([AC_DELT], view(20, 5), "abd", MID_T, pt(AC_DELT, [0.5, 0.0, 0.5]),
                [span(AC_DELT, [0.5, 0.5, 1.0], [0.5, 0.5, 0.72], 0, 1, BEND)])
BACK_STEP = step([PS_DELT], view(115, 5), "ext", BACK_T, pt(PS_DELT, [0.5, 1.0, 0.5]),
                 [span(PS_DELT, [0.5, 0.5, 1.0], [0.5, 0.5, 0.72], 0, 1, BEND)])
# all 3, counted front, middle, back (183/189's count: the one being counted brightest, the ones before settle to 0.35),
# from the right side, where the three make the triangle the name comes from
ALL3_STEP = step(DELTS, view(80, 5), None, None, pt(AC_DELT, [0.5, 0.0, 0.5]), [], no_cell=True)
COUNT = {CL_DELT: 0.55, AC_DELT: 0.85, PS_DELT: 1.2}  # each name's time in the line ("L1+x")
ALL3_SETTLE = 0.35
_g = ALL3_STEP["organ"]["glow"][0]
_order = list(COUNT.items())
ALL3_STEP["organ"]["glow"] = []
for _i, (_m, _t) in enumerate(_order):
    _nxt = _order[_i + 1][1] if _i + 1 < len(_order) else None
    _k = [[0, 0.9], [0.4, 0.9], [0.6, 0.1], [f"L1+{_t:.2f}", 0.1], [f"L1+{_t + 0.3:.2f}", 0.9]]  # (all lit at the
    # opening: the hook plays it)
    if _nxt is not None:
        _k += [[f"L1+{_nxt:.2f}", 0.9], [f"L1+{_nxt + 0.3:.2f}", ALL3_SETTLE]]
    _k += [["L1+1.6", _k[-1][1]], ["L1+1.8", 0.9], [60, 0.9]]  # (all three up together once counted)
    ALL3_STEP["organ"]["glow"].append({**_g, "parts": [_m], "keys": _k})
ALL3_TAGS = [(CL_DELT, "1", [0.5, 0.0, 0.6], [8, 0], 930), (AC_DELT, "2", [0.5, 0.0, 0.5], [8, 0], 930),
             (PS_DELT, "3", [0.5, 1.0, 0.5], [8, 0], 930)]  # (column tags, as 183-190)
ALL3_STEP["organ"]["notes"] = [{"text": n, "when": [f"L1+{COUNT[m]:.2f}", "END"], "pins": [pt(m, a)],
                                "place": [540, 900], "color": [255, 255, 255], "style": "tag", "offset": off,
                                "column": col} for m, n, a, off, col in ALL3_TAGS]

SHOWS = {"front": FRONT_STEP, "middle": MID_STEP, "back": BACK_STEP, "all3": ALL3_STEP}
CAMS = {"front": (0.42, 0, (-0.17, 0.0, 1.26)), "middle": (0.42, 0, (-0.15, 0.03, 1.26)),
        "back": (0.42, 0, (-0.17, 0.04, 1.26)), "all3": (0.42, 0, (-0.17, 0.02, 1.26))}
for _n, (_z, _t, _p) in CAMS.items():
    SHOWS[_n]["steady_cam"] = {"zoom": _z, "turn": _t, "focus": xyz(_p)}
    SHOWS[_n]["focus"] = xyz(_p)
# the "where it starts / where it ends" lines: a slow push-in on that end (the main tab's rule: a push-in or a highlight
# on lines about where a part runs), then back out for the next rep
SHOWS["front"]["steady_cam"]["push"] = [{"t": ["L3", "L3+1.2"], "zoom": 0.32, "focus": pt(CL_DELT, [0.5, 0.5, 0.9])},
                                        {"t": ["L4", "L4+0.6"], "zoom": 0.42, "focus": xyz(CAMS["front"][2])}]
SHOWS["all3"]["steady_cam"]["push"] = [{"t": ["L2", "L2+1.6"], "zoom": 0.32, "focus": pt(AC_DELT, [0.5, 0.5, 0.2])},
                                       {"t": ["L3", "L3+2.4"], "zoom": 0.42, "focus": xyz(CAMS["all3"][2])}]
# the closing grid's cells (the 188-190 study sheet: every part large and about the same size in its cell, no cell edge
# through a bone): each cell is its step's view at rest (a time after every rep ends, before END), framed on the part,
# only the bone it starts on and the arm bone cut short below where the part ends (a "swap" at a time the step never
# reaches, so only the cell uses it). The picture is cropped to what shows (chart_pic), so the part is made large by
# hiding bones, not by a tight camera
CELL_T = 16.5
_TRUNKB = [*STERNUM, *RIBS, *SPINE]
CELLS = {  # step: (zoom, focus, hidden, arm bone cut at height z)
    "front": (0.5, pt(CL_DELT, [0.5, 0.5, 0.5]), [*FOREARM, *_TRUNKB, SCAP], 1.2),
    "middle": (0.5, pt(AC_DELT, [0.5, 0.5, 0.5]), [*FOREARM, *_TRUNKB, CLAV], 1.2),
    "back": (0.5, pt(PS_DELT, [0.5, 0.5, 0.5]), [*FOREARM, *_TRUNKB, CLAV], 1.2),
}
for _n, (_z, _p, _hide, _cut) in CELLS.items():
    _parts = set(SHOWS[_n]["parts"])
    SHOWS[_n].update(chart_t=CELL_T, chart_cam={"zoom": _z, "focus": _p},
                     swap={"at": CELL_T - 1.0, "hide": [h for h in _hide if h in _parts], "clip": {HUM: _cut}})

# ---------------------------------------------------------------------------------------------------- the words
PH = {"delt": "[deltoid](dˈɛltɔɪd)", "supra": "[supraspinatus](sˌuːpɹəspaɪnˈeɪɾəs)"}
LINES = {
    "front": [f"{nth(1)}, raise your arm up in front of you.", f"That's the front part of your {PH['delt']}.",
              "It starts on your collarbone.", "It lifts your arm forward, with help from your chest."],
    "middle": [f"{nth(2)}, raise your arm out to the side.", "That's the middle part, on top of your shoulder.",
               "A small cuff muscle helps start the lift. Then this part does most of it."],
    "back": [f"{nth(3)}, now swing your arm back behind you.", "That's the back part, from the ridge of your shoulder blade.",
             "It helps your lats pull your arm back, like rowing."],
    "all3": ["All 3: front, middle, back.", "They all pull on one spot, about halfway down your arm bone.",
             "[Deltoid](dˈɛltɔɪd) is named for delta, the triangle-shaped Greek letter."],
}
CHART = {  # (chart_lead, as 181-190): the part big in amber, its job, where it starts
    "front": ["1/3 FRONT DELTOID", "FRONT", "Raises your arm forward", "Anterior (from the collarbone)"],
    "middle": ["2/3 MIDDLE DELTOID", "MIDDLE", "Raises your arm to the side", "Lateral (top of the shoulder)"],
    "back": ["3/3 BACK DELTOID", "BACK", "Pulls your arm back", "Posterior (blade's ridge)"],
    "all3": ["ALL 3", "ALL 3", "One muscle, 3 jobs"],  # ("no_cell": not in the grid)
}
PLACES = {k: [[150, 410], 1] for k in SHOWS}
TAILS = {"front": 0.6, "middle": 0.8, "back": 1.2, "all3": 0.5}  # (each step's last rep finishes and holds before the cut)
WHY = ("Kenhub, the deltoid muscle: clavicular, acromial and scapular spinal parts, from the lateral third of the "
       "clavicle, the acromion and the spine of the scapula, inserting on the deltoid tuberosity about halfway down the "
       "lateral humerus; the clavicular fibres flex the arm with pectoralis major, the acromial part is the principal "
       "abductor once the arm is past about 15 degrees (the supraspinatus produces the first part), the clavicular and "
       "spinal parts steady the plane of abduction; named for the Greek letter delta. Wikipedia, deltoid muscle: the "
       "posterior fibres assist the latissimus dorsi to extend the shoulder; rowing uses the posterior fibres. OpenStax "
       "A&P 2e 11.5: the deltoid is the major abductor of the arm.")
SOURCES = ["https://www.kenhub.com/en/library/anatomy/the-deltoid-muscle",
           "https://en.wikipedia.org/wiki/Deltoid_muscle",
           "https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs",
           "https://www.kenhub.com/en/library/anatomy/supraspinatus-muscle"]
SEND = "Send this to the friend whose shoulder day is all front raises 🏋️"
ITEM = {
    "id": "fmt-types-195", "scene": "parts",
    "for": "A&P, nursing, PT and kinesiology students (and anyone who trains shoulders): the deltoid's three parts by "
           "what each one does, each move done on your own arm while that part lights up and moves the arm bone. "
           "fmt-types-148 went through the shoulder's moves and 177 the lift overhead; this is one muscle's parts. The "
           "closing grid is the save sheet.",
    "title": "Try the 3 parts of your shoulder muscle, and feel what each one does",
    "question": "Which part could you feel the most?",
    "hook": "Your deltoid has 3 parts. Each one moves your arm a different way. Try each.",
    "hook_title": "TRY THE 3 PARTS OF YOUR DELTOID", "hook_title_rows": 2,
    "hook_speed": 1.22,
    "intro": "Here are the 3 parts of your deltoid.", "skip_intro": True,
    "flash": ["middle", "front", "back", "all3"], "flash_close": True, "hook_cuts": True,
    "flash_mystery": ["middle", "front", "back"], "caption_phrases": True,
    "hook_marks": False,
    "chart_lead": True, "chart_lead_fit": True, "chart_lead_even": True, "chart_low_centred": True,
    "chart_lead_rank": [6, 10], "chart_rows": [2, 1],
    "hook_caption_y": 1470, "caption_y": 1470,
    "tags_off_model": True, "no_leaders": True, "grid_title_clear_mark": True,
    "types": [{**t, "tail": TAILS[t["name"]]} for t in types_of(CHART, LINES, SHOWS, PLACES)],
    "outro": [SEND.rsplit(" ", 1)[0] + "."],
    "grid_title": "YOUR DELTOID", "why": WHY,
    "hashtags": ["#anatomy", "#anatomyandphysiology", "#shoulderday", "#physicaltherapy", "#nursingstudent"],
    "sources": SOURCES, "credit": CREDIT,
    "send": SEND, "music": "lofi-3",
    "caption_first": "Your deltoid has 3 parts. Each one moves your arm a different way. Try each 💪",
    "caption_second": "The front part raises your arm forward, the middle part raises it out to the side, and the back "
                      "part helps pull it back. From Kenhub, OpenStax A&P 11.5 and Wikipedia.",
    "quick_cuts": True,
    **TAIL, "line_gap": 0.4, "outro_seconds": 0.0, "end_seconds": 2.6}  # (46-50 s with slower beats, not a
# longer grid: the main tab's rule)

if __name__ == "__main__":
    path = BANK / "deltoid_moves.json"
    path.write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {ITEM['id']} {ITEM['title']}")
