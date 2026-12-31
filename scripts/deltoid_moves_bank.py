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

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from joints_shoulder_bank import AC_DELT, CL_DELT, CLAV, HUM, SCAP, TOP, arm_keys, move_show  # noqa: E402
from moves_sequels_bank import TAIL, types_of, view  # noqa: E402
from value_b_bank import GH, Z, compact, rot, track, xyz  # noqa: E402
from writer_bank import BANK, CREDIT, pt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from anatomy.types import NUMBER_PH  # noqa: E402

PS_DELT = "Scapular spinal part of deltoid muscle.r"
DELTS = [CL_DELT, AC_DELT, PS_DELT]
FOREARM = ["Radius.r", "Ulna.r"]
RIBS = [f"{w} rib.r" for w in ("First", "Second", "Third", "Fourth", "Fifth", "Sixth")]
STERNUM = ["Manubrium of sternum", "Body of sternum"]
SPINE = [f"Vertebra T{i}" for i in range(3, 7)]  # (T1-T2 stood up under the step tag and the hook title,
# pointer_check run 1)
CART = [f"Costal cartilage of {w} rib.r" for w in ("first", "second", "third", "fourth", "fifth", "sixth")]  # (without
# them the breastbone floated apart from the ribs: all 3 muted helpers, round 8)
TRUNK = [*STERNUM, *CART, *RIBS, *SPINE, CLAV, SCAP]
_LOW = ("Seventh", "Eighth")
SIDE_TRUNK = [*TRUNK, "Xiphoid process", *[f"{w} rib.r" for w in _LOW], *[f"Costal cartilage of {w.lower()} rib.r" for w in _LOW]]
# (the side-view steps: down to the eighth rib (the ninth and tenth ran behind the captions), so the cartilage's arch and the breastbone show which side is the front)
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


GIRDLE = [CLAV, SCAP]
FRONT_YAW, MID_YAW, BACK_YAW, ALL3_YAW = 90, 20, 90, 66  # each step's view (0 the front, 90 the right side)
FRONT_CELL_YAW, BACK_CELL_YAW = 45, 100  # the front and back steps' body turns, which their study-sheet cells keep;
# the steps themselves turn on to the same pure side view with their steady cam's "turn" (and the hook's flash with
# "flash_turn"): the breastbone in front, the shoulder blade behind, the front lift swinging the arm forward and the
# back pull swinging it back, opposite ways in one view (coordinator's round 1 review; muted round 2: at 45 the lift
# came at the camera, and from behind the back pull read as out to the side)


def aside(p, yaw, right):
    """Body point p moved so the subject sits `right` metres further right on screen (moves_sequels_bank.slide)."""
    return tuple(np.array(p, float) - rot(Z, yaw).T @ np.array([right, 0.0, 0.0]))

BOX = [[-0.26, -0.08, 1.16], [0.0, 0.12, 1.46]]  # the shoulder: collarbone, blade, the arm bone's top half


def step(lit, orient, kind, pts, pin, moves=None, trunk=None, **extra):
    """One part's step: the arm bone alone (a whole bone, its elbow end kept; pointer_check runs 1-3: with the forearm,
    a straight arm swinging forward or back always swept the hand through the caption band at any framing that keeps
    the deltoid large, and 189's muted tests ruled out the front-left view that sends it off the edge). Only the shoulder girdle and the lit part are kept above the captions ("clear_parts", as 189
    and 190 keep the trunk and the muscle): with the arm in it, the caption-clear fit zoomed out for the hanging arm
    and back in as it rose (round 2 stills: the picture jumped between rest and peak)."""
    moves = moves or ([{"parts": [HUM], "pivot": xyz(TOP), "keys": arm_keys(lambda t: track(t, pts), kind, END)}]
                      if pts else [])
    s = move_show([*(trunk or TRUNK), HUM, *lit], orient, BOX, moves, lit, lit, ON, 1, [], pin, xyz((-0.17, 0.0, 1.3)), 0.8,
                  1.5, clear_parts=[*GIRDLE, *lit], **extra)
    s["model"] = "abduct_mm"  # (177's model: the same atlas pieces as shoulder_mm plus the rib cartilage, which
    return s                  # shoulder_mm lacks; without it the breastbone floated apart from the ribs, muted round 8)


# ---------------------------------------------------------------------------------------------------- the moves
# Each part is skinned as 177's deltoid (approved): its top on a line along the bone it starts on (still, group 0) and
# its lower part on a line down the arm bone from the ball's centre to its own tip (the arm, group 1), with a soft blend
# between. Bent about the ball instead (148/172's "bend" span), the middle part ran into the arm bone mid-lift, and swung
# between its ends (189's swing groups) it did too (pointer_check runs 1-6). Tips measured in shoulder_mm (/tmp tips.json)
DELT_SKIN = {
    CL_DELT: [[0, xyz((-0.09, 0.0, 1.42)), xyz((-0.16, 0.012, 1.42))],            # along the outer collarbone
              [1, xyz(GH), xyz((-0.2072, 0.0175, 1.2844))]],                       # down the arm bone to its tip
    AC_DELT: [[0, xyz((-0.128, 0.042, 1.424)), xyz((-0.165, 0.032, 1.418))],      # the acromion (177's line)
              [1, xyz(GH), xyz((-0.21, 0.0256, 1.2737))]],
    PS_DELT: [[0, xyz((-0.09, 0.1, 1.4)), xyz((-0.165, 0.07, 1.402))],            # along the blade's spine
              [1, xyz(GH), xyz((-0.2138, 0.0377, 1.2581))]],
}


def skins(parts):
    return [{"part": p, "bones": DELT_SKIN[p], "soft": 0.03} for p in parts]


# Line starts after each step's event (real voice, speed 1.1, line gap 0.4; tools/length.py): front -0.13, 2.01, 3.95,
# 5.63 (step ends 8.88); middle -0.13, 1.97, 4.48 (8.95); back -0.13, 2.08, 5.00 (8.49); all3 -0.13, 1.75, 5.16 (9.56).
# A rep starts on every line that names the move or what the part does (the main tab's rule, Dec 31: when the voice
# names a movement it happens then; nothing still for more than ~4 s); the "where it starts" lines push in instead
FRONT_T = reps(75, (0.1,))[:-1] + reps(75, (2.1,), hold=2.5)[1:-1] + reps(75, (6.5,), out=0.9, hold=0.5, back=0.8)[1:]  # (under 80: the keys
# gimbal-lock; the second lift held up through "It starts on your collarbone" and its push-in: hanging, the forearm ran
# behind the caption once pushed in, pointer_check run 2)
MID_T = reps(70, (0.1, 2.1))[:-1] + reps(70, (4.6,), out=1.4, hold=0.8, back=1.2)[1:]  # (76: the
# part ran into the arm bone at the top, pointer_check run 1)  # (the third lift slower:
# "a small cuff muscle helps start the lift, then this part does most of it")
BACK_T = reps(50, (0.1, 2.2, 5.0))
FRONT_STEP = step([CL_DELT], view(FRONT_CELL_YAW, 5), "flex", FRONT_T, pt(CL_DELT, [0.5, 0.0, 0.6]), skins=skins([CL_DELT]), trunk=SIDE_TRUNK)
MID_STEP = step([AC_DELT], view(MID_YAW, 5), "abd", MID_T, pt(AC_DELT, [0.5, 0.0, 0.5]), skins=skins([AC_DELT]))
BACK_STEP = step([PS_DELT], view(BACK_CELL_YAW, 5), "ext", BACK_T, pt(PS_DELT, [0.5, 1.0, 0.5]), skins=skins([PS_DELT]), trunk=SIDE_TRUNK)
# all 3, counted front, middle, back (183/189's count: the one being counted brightest, the ones before settle to 0.35),
# from the right side, where the three make the triangle the name comes from
ALL3_T = [(0, 50), (0.45, 56), (1.4, 30), (3.0, 24), (4.6, 40), (6.2, 26), (7.8, 36), (END, 36)]  # the arm held out
# to the side, rising and settling slowly the whole step (when all its fibres contract together the deltoid is the prime
# mover of abduction, Wikipedia): the hook's first shot opens mid-lift, and with the arm never hanging the shoulder can
# sit near the middle of the frame, clear of the captions
ALL3_STEP = step(DELTS, view(ALL3_YAW, 5), "abd", ALL3_T, pt(AC_DELT, [0.0, 0.5, 0.5]), skins=skins(DELTS),
                 no_cell=True)
COUNT = {CL_DELT: 0.55, AC_DELT: 0.85, PS_DELT: 1.2}  # each name's time in the line ("L1+x")
ALL3_SETTLE = 0.35  # (183/189's count, turned round: all three stay lit, and while one is named the other two settle
# lighter, so the hook's first shot (the step's opening) is all three at full)
_g = ALL3_STEP["organ"]["glow"][0]
_names = list(COUNT.items())
ALL3_STEP["organ"]["glow"] = []
for _m, _ in _names:
    _k = [[0, 0.9]]
    for _o, _t in _names:
        _v = 0.9 if _o == _m else ALL3_SETTLE
        _k += [[f"L1+{_t - 0.15:.2f}", _k[-1][1]], [f"L1+{_t + 0.1:.2f}", _v]]
    _k += [["L1+1.6", _k[-1][1]], ["L1+1.85", 0.9], [60, 0.9]]  # (all three up together once counted)
    ALL3_STEP["organ"]["glow"].append({**_g, "parts": [_m], "keys": _k})
ALL3_TAGS = [(CL_DELT, "1", [0.3, 0.3, 0.55], [14, 0], 720), (AC_DELT, "2", [0.0, 0.5, 0.97], [0, -120], 430),
             (PS_DELT, "3", [0.3, 0.6, 0.6], [-14, 0], 230)]  # each number beside the muscle with a short hairline that
# ends on its own band's outer face, seen from the side (main tab, Dec 31: the long column lines ran across the ribs;
# muted rounds 4-5: numbers without lines read as marking the bone at the muscle's edge)
ALL3_STEP["organ"]["notes"] = [{"text": n, "when": [f"L1+{COUNT[m]:.2f}", "END"], "pins": [pt(m, a)],
                                "place": [540, 900], "color": [255, 255, 255], "style": "tag", "offset": off,
                                "column": col} for m, n, a, off, col in ALL3_TAGS]

SHOWS = {"front": FRONT_STEP, "middle": MID_STEP, "back": BACK_STEP, "all3": ALL3_STEP}
CAMS = {"front": (1.0, FRONT_YAW - FRONT_CELL_YAW, (-0.17, -0.07, 1.29)),
        "middle": (1.4, 0, aside((-0.15, 0.03, 1.285), MID_YAW, 0.11)),
        "back": (1.35, BACK_YAW - BACK_CELL_YAW, (-0.17, 0.09, 1.29)),
        "all3": (1.1, 0, aside((-0.17, 0.02, 1.3), ALL3_YAW, 0.02))}  # (each hanging arm beside the captions:
# pointer_check fails a bone behind a step caption, the 182 review; the front views' arm down the left edge, the back
# view's down the right)
for _n, (_z, _t, _p) in CAMS.items():
    SHOWS[_n]["steady_cam"] = {"zoom": _z, "turn": _t, "focus": xyz(_p)}
    SHOWS[_n]["focus"] = xyz(_p)
# the hook montage repeats each step's framing (190's formula: the hook's push runs 1.08 to 0.96 of zoom 0.8)
HOOK_SMALL = 1.08 / (0.8 * 1.02)
HOOK_FIT = {"all3": (0.62, 0.14), "front": (1.0, 0.07), "middle": (1.1, 0.07), "back": (0.9, 0.07)}  # (size, drop)
FLASH_WINDOW = {"all3": [0.0, 0.45], "front": [1.0, 1.9], "middle": [0.6, 1.5], "back": [0.6, 1.5]}  # (mid-move)
for _n, (_k, _d) in HOOK_FIT.items():
    SHOWS[_n].update(flash_zoom=round(CAMS[_n][0] * HOOK_SMALL * _k, 3), flash_drop=_d, flash_window=FLASH_WINDOW[_n])
    if CAMS[_n][1]:
        SHOWS[_n]["flash_turn"] = CAMS[_n][1]  # (the hook's flash in the step's own side view)
# the "where it starts / where it ends" lines: a slow push-in on that end (the main tab's rule: a push-in or a highlight
# on lines about where a part runs), then back out for the next rep
SHOWS["front"]["steady_cam"]["push"] = [{"t": ["L3", "L3+1.0"], "zoom": round(CAMS["front"][0] * 0.78, 3),
                                         "focus": xyz(np.array(CAMS["front"][2]) + [0, 0, 0.04])},  # (in on the steady focus: aimed at
# the collarbone end, the frame slid and the forearm ran behind the caption, pointer_check run 1)
                                        {"t": ["L3+1.1", "L3+1.7"], "zoom": CAMS["front"][0], "focus": xyz(CAMS["front"][2])}]  # (back out
# before the arm comes down at 5.6 s: pushed in, the hanging arm bone reached the caption, pointer_check run 4)
ALL3_TURN = 24  # (from L1+0.2, after the hook's window, the view swings on to the side, so the back part shows when
# "back" and its 3 come in: muted round 4, all 3 helpers read the 3 as "the outer side" from 66)
SHOWS["all3"]["steady_cam"]["push"] = [{"t": ["L1+0.2", "L1+1.1"], "turn": ALL3_TURN},
                                       {"t": ["L2", "L2+1.6"], "zoom": 0.95, "focus": pt(AC_DELT, [0.5, 0.5, 0.2]),
                                        "turn": ALL3_TURN},
                                       {"t": ["L3", "L3+2.4"], "zoom": 1.1, "focus": xyz(CAMS["all3"][2]),
                                        "turn": ALL3_TURN}]  # (a turn to the side swept
# the arm through the caption, pointer_check run 1; the arm keeps moving through the line)
# the closing grid's cells (the 188-190 study sheet: every part large and about the same size in its cell, no cell edge
# through a bone): each cell is its step's view at rest (a time after every rep ends, before END), framed on the part,
# only the bone it starts on and the arm bone cut short below where the part ends (a "swap" at a time the step never
# reaches, so only the cell uses it). The picture is cropped to what shows (chart_pic), so the part is made large by
# hiding bones, not by a tight camera
CELL_T = 16.5
_TRUNKB = [n for n in SIDE_TRUNK if n not in (CLAV, SCAP)]
CELLS = {  # step: (zoom, focus, hidden, arm bone cut at height z)
    "front": (0.5, pt(CL_DELT, [0.5, 0.5, 0.5]), [*FOREARM, *_TRUNKB, SCAP], 1.25),
    "middle": (0.5, pt(AC_DELT, [0.5, 0.5, 0.5]), [*FOREARM, *_TRUNKB, CLAV], 1.22),
    "back": (0.5, pt(PS_DELT, [0.5, 0.5, 0.5]), [*FOREARM, *_TRUNKB, CLAV], 1.1),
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
               "A small cuff muscle helps start the lift, and this part does most of it."],
    "back": [f"{nth(3)}, pull your elbow back behind you.", "That's the back part, from the ridge of your shoulder blade.",
             "It helps your lats pull your arm back, like rowing."],
    "all3": ["All 3: front, middle, back.", "They all pull on one spot, about halfway down your arm bone.",
             "[Deltoid](dˈɛltɔɪd) is named for delta, the triangle-shaped Greek letter."],
}
CHART = {  # (chart_lead, as 181-190): the part big in amber, its job, where it starts
    "front": ["1/3 FRONT DELTOID", "FRONT", "Raises your arm forward", "Anterior (from the collarbone)"],
    "middle": ["2/3 MIDDLE DELTOID", "MIDDLE", "Raises your arm to the side", "Lateral (top of the shoulder)"],
    "back": ["3/3 BACK DELTOID", "BACK", "Pulls your arm back", "Posterior (blade's spine)"],
    "all3": ["ALL 3", "ALL 3", "One muscle, 3 jobs"],  # ("no_cell": not in the grid)
}
PLACES = {k: [[150, 410], 1] for k in SHOWS}
TAILS = {"front": 0.8, "middle": 0.8, "back": 1.2, "all3": 0.5}  # (each step's last rep finishes and holds before the cut)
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
           "https://www.kenhub.com/en/library/anatomy/supraspinatus-muscle",
           "https://www.cdc.gov/flu/hcp/vax-summary/vaccine-dosage-admin.html",
           "https://www.cdc.gov/pinkbook/hcp/table-of-contents/chapter-6-vaccine-administration.html"]
SEND = "Send this to the friend whose shoulder day is all front raises 🏋️"
ITEM = {
    "id": "fmt-types-195", "scene": "parts",
    "for": "A&P, nursing, PT and kinesiology students (and anyone who trains shoulders): the deltoid's three parts by "
           "what each one does, each move done on your own arm while that part lights up and moves the arm bone. "
           "fmt-types-148 went through the shoulder's moves and 177 the lift overhead; this is one muscle's parts. The "
           "closing grid is the save sheet.",
    "title": "Try the 3 parts of your shoulder muscle, and feel what each one does",
    "question": "Which part could you feel the most?",
    "hook": "The muscle your flu shot usually goes in has 3 parts. Try each one.",
    "hook_title": "TRY THE 3 PARTS OF YOUR DELTOID", "hook_title_rows": 2,
    "hook_speed": 1.22,
    "intro": "Here are the 3 parts of your deltoid.", "skip_intro": True,
    "flash": ["all3", "front", "middle", "back"], "flash_close": True, "hook_cuts": True,
    "flash_mystery": ["front", "middle", "back"], "caption_phrases": True,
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
    "caption_first": "The muscle your flu shot usually goes in has 3 parts. Try each one 💪",
    "caption_second": "The front part raises your arm forward, the middle part raises it out to the side, and the back "
                      "part helps pull it back. A small cuff muscle helps start the side lift, and the middle part does most "
                      "of it. For adults the upper arm's deltoid is the usual site for a flu shot (CDC). From the CDC, "
                      "Kenhub, OpenStax A&P 11.5 and Wikipedia.",
    "quick_cuts": True,
    **TAIL, "line_gap": 0.4, "outro_seconds": 0.0, "end_seconds": 2.6}  # (46-50 s with slower beats, not a
# longer grid: the main tab's rule)

if __name__ == "__main__":
    path = BANK / "deltoid_moves.json"
    path.write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {ITEM['id']} {ITEM['title']}")
