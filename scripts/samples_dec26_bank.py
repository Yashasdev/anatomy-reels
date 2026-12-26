"""Writes three depth SAMPLES for Yashas (Dec 26, 2026), in fmt-types-148's look: the body part really moving, the
muscle (or bone) that matters lit red and named on screen and in the voice, numbered "i/N", the whole set on one
closing grid. Each name comes with something the viewer can do or feel (movement videos earned ~16 follows per 1K
views; bone-naming lists ~1).

    python scripts/samples_dec26_bank.py

fmt-types-177 (banks/types/arm_overhead.json): ONE movement in depth, lifting the arm out to the side and overhead.
    Model "abduct_mm" (scripts/extract_organ.py, Dec 26: the right girdle and arm with the deltoid, supraspinatus,
    trapezius and serratus anterior in one file). The girdle rig is value_b_bank.girdle (fmt-types-86/174) with the
    arm bone turning outward as it rises (lift() below), so the whole lift is one continuous motion: about 2 degrees at
    the shoulder joint for every 1 degree the blade turns, from the start (scapulohumeral rhythm).

Body coordinates (z up, -y front, the right side at -x), as fmt-types-148.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp_habits_bank import CREAM, note  # noqa: E402
from joints_shoulder_bank import BLUE, hook_copies  # noqa: E402
from moves_sequels_bank import TAIL, glow_keys, nth, swings as scalar_swings, tissue, types_of, view  # noqa: E402
from moves_set3_bank import (BACK_BONES, BLADE_SKIN, BLADE_SOFT, LTRAP, PH_SERR, PH_TRAP, SERR, SPINE, UTRAP,  # noqa: E402
                             on)
from thumb_moves_bank import swings  # noqa: E402
from value_b_bank import ARM_FRAME, GH, N, SC, AC, about, compact, girdle, move, rot, xyz  # noqa: E402
from writer_bank import BANK, CREDIT, pt  # noqa: E402

# ==================================================================================================== fmt-types-177
SUPRA, DELT = "Supraspinatus muscle.r", "Acromial part of deltoid muscle.r"
ARM_BONES = ["Humerus.r", "Radius.r", "Ulna.r"]
PH_SUPRA = "[supraspinatus](sˌuːpɹəspaɪnˈeɪɾəs)"
PH_DELT = "[deltoid](dˈɛltɔɪd)"
ELBOW = np.array([-0.235, 0.02, 1.08])        # the elbow's centre (hand_mm, Dec 25): the arm bone's long axis
LONG_AXIS = (ELBOW - GH) / np.linalg.norm(ELBOW - GH)  # turning +about it (down the arm) turns the right arm OUTWARD


def lift(p):
    """value_b_bank.girdle plus "out" (degrees): the arm bone turns outward about its own long axis (in the resting
    pose, before it lifts), so the bump at its top (the greater tubercle) clears the acromion overhead."""
    g = girdle(p)
    out = p.get("out", 0.0)
    if out:
        g["arm"] = g["arm"] @ about(GH, rot(LONG_AXIS, out))
    return g


def arm_up(total):
    """The pose for the arm `total` degrees out from the side: 2 at the shoulder joint for 1 of the blade's turn, the
    collarbone rising a little, the arm turning outward as it passes shoulder height."""
    return {"arm": total * 2 / 3, "up": total / 3, "elev": total * 0.05, "out": max(0.0, total - 60) * 0.3}


def lift_moves(stops):
    return [move(["Clavicle.r"], lambda q: lift(q)["clav"], SC, stops),
            move(["Scapula.r"], lambda q: lift(q)["blade"], AC, stops),
            move(ARM_BONES, lambda q: lift(q)["arm"], GH, stops, frame=ARM_FRAME)]


# The girdle's groups: 1 the collarbone, 2 the blade, 3 the arm (0 is still). The deltoid and supraspinatus run from
# the blade to the arm, both moving (the "bend" block needs one end still), so they are skinned like the trapezius:
# a blade bone where they start and an arm bone where they end (render/types_scene.py skin block).
ACROMION = [2, xyz((-0.128, 0.042, 1.424)), xyz((-0.165, 0.032, 1.418))]
DELT_TUB = [3, xyz(GH), xyz((-0.196, 0.024, 1.24))]           # down the arm bone to the deltoid's bump
FOSSA = [2, xyz((-0.08, 0.082, 1.412)), xyz((-0.148, 0.042, 1.424))]  # above the blade's spine, out under the acromion
TUBERCLE = [3, xyz(GH), xyz((-0.192, 0.012, 1.392))]          # over the ball to the greater tubercle
SPINE_ROOT = [2, xyz((-0.072, 0.09, 1.388)), xyz((-0.096, 0.084, 1.392))]  # where the lower trapezius meets the blade
LIFT_SKIN = {**BLADE_SKIN, DELT: [ACROMION, DELT_TUB], SUPRA: [FOSSA, TUBERCLE],
             LTRAP: [SPINE, SPINE_ROOT]}  # (on 174's whole-spine bone the sheet folded at 57 degrees of turn)
LIFT_SOFT = {**BLADE_SOFT, DELT: 0.03, SUPRA: 0.02, LTRAP: 0.06}
GIRDLE = ["Clavicle.r", "Scapula.r", *ARM_BONES]
A_BOX = [[-0.34, -0.06, 0.9], [0.02, 0.16, 1.5]]  # the resting arm and the blade
A_OVER = [[-0.36, -0.06, 0.92], [0.06, 0.16, 2.14]]      # room above for the arm overhead, to the fingertips
A_TOP = [[-0.26, -0.04, 1.26], [0.0, 0.14, 1.5]]       # the shoulder: the first few degrees


GOLD = [1.0, 0.72, 0.25]  # a BONE that matters (the shoulder blade) glows pale gold: in this series red means muscle


def lift_show(stops, scalar, orient, lit, notes, box, focus, zoom=0.85, chart_t=2.4, faded=(), bones=BACK_BONES,
              pin=None, gold=(), cam=None):
    """The arm lifting out to the side (one continuous girdle motion), the named muscles lit."""
    shown = [*lit, *faded]
    s = {"model": "abduct_mm", "parts": [*bones, *GIRDLE, *[m for m in shown if m not in GIRDLE]],
         "orient": list(orient), "frame": box, "moves": lift_moves(stops),
         "pin": pin or pt("Humerus.r", [0.5, 0.5, 0.55]), "focus": xyz(focus), "zoom": zoom, "chart_t": chart_t,
         "clear_parts": GIRDLE,
         "organ": {"tissue": {**tissue(shown), **{g: "bone" for g in gold}}, "notes": list(notes),
                   "glow": ([glow_keys(list(lit), scalar, 100)] if lit else []) +
                           ([{**glow_keys(list(gold), scalar, 100), "color": GOLD}] if gold else [])}}
    if cam:  # (render/types_scene.py "cam path": replaces the push-in for the whole shot)
        s["cam"] = cam
    skins = [{"part": m, "bones": LIFT_SKIN[m], "soft": LIFT_SOFT.get(m, 0.025)} for m in shown if m in LIFT_SKIN]
    if skins:
        s["skins"] = skins
    if faded:
        s["organ"]["alpha"] = {m: 0.22 for m in faded}
    return s


REST_A = {}
T_A = (1.0, 4.4)
ST_START, SC_START = swings(REST_A, arm_up(15), T_A, 1.2), scalar_swings(0, 100, T_A, 1.2)
ST_90, SC_90 = swings(REST_A, arm_up(90), T_A, 1.6), scalar_swings(0, 100, T_A, 1.6)
T_FULL = (1.0, 5.4, 14.2)  # (the whole lift takes longer: its second go starts later; the third rides the try-it)
ST_FULL, SC_FULL = swings(REST_A, arm_up(170), T_FULL, 2.2), scalar_swings(0, 100, T_FULL, 2.2)
# step 4 (line times from the voice, Dec 26: L1 0-1.3 s, L4 6.0, L5 7.8, end 10.1): the arm reaches overhead while
# "all the way overhead" is said, holds while the trapezius and serratus are named, then (the camera pushed in on the
# shoulder from the side by now) drops to shoulder height and lifts again, so the arm bone's outward roll carries the
# greater tubercle under the acromion on screen.
ST_TOP = [(0, arm_up(90)), (0.05, arm_up(90)), (1.3, arm_up(170)), (5.6, arm_up(170)), (6.6, arm_up(90)),
          (6.9, arm_up(90)), (9.0, arm_up(170))]
SC_TOP = [(0, 60), (1.3, 100), (5.6, 100), (6.6, 60), (9.0, 100)]

LIFT_SHOWS = {
    "start": lift_show(ST_START, SC_START, view(150, 30), [SUPRA],
                       [note("SUPRASPINATUS", ["L2", "END"], on(SUPRA, [0.55, 0.6, 0.5]), [423, 345], CREAM)],
                       A_TOP, (-0.15, 0.05, 1.4)),
    "deltoid": lift_show(ST_90, SC_90, view(140, 14), [DELT],
                         [note("MIDDLE\nDELTOID", ["L2", "END"], on(DELT, [0.354, 0.615, 0.752]), [367, 467], CREAM)],
                         A_BOX, (-0.18, 0.05, 1.32), pin=pt("Humerus.r", [0.5, 0.5, 0.3])),  # low: under the hook title
    "blade": lift_show(ST_FULL, SC_FULL, view(180, 8), [], [], A_OVER, (-0.14, 0.06, 1.5), zoom=1.0,
                       pin=pt("Scapula.r", [0.45, 1.0, 0.45]), gold=["Scapula.r"]),
    "overhead": lift_show(ST_TOP, SC_TOP, view(115, 8), [UTRAP, LTRAP, SERR],
                          [note("UPPER\nTRAPEZIUS", ["L2", "L4"], on(UTRAP, [0.826, 0.636, 0.388]), [756, 747], CREAM),
                           note("LOWER\nTRAPEZIUS", ["L2+0.8", "L4"], on(LTRAP, [0.707, 0.72, 0.725]), [746, 887], BLUE),
                           note("SERRATUS\nANTERIOR", ["L3", "L4"], on(SERR, [0.039, 0.371, 0.491]), [726, 1047],
                                CREAM),
                           note("GREATER\nTUBERCLE", ["L5", "END"], pt("Humerus.r", [0.4, 0.3, 0.93]), [743, 607],
                                CREAM),
                           note("ACROMION", ["L5+0.5", "END"], pt("Scapula.r", [0.08, 0.55, 0.97]), [264, 485], BLUE)],
                          A_OVER, (-0.17, 0.03, 1.4), zoom=0.6, pin=pt("Humerus.r", [0.5, 0.5, 0.4])),
}


def lift_lines():
    return {
        "start": [f"{nth(1, 4)}, the first few degrees.", f"Your {PH_SUPRA} helps start the lift,",
                  f"and your {PH_DELT} is already working too."],
        "deltoid": [f"{nth(2, 4)}, up to shoulder height.", f"The middle of your {PH_DELT} does most of this lifting."],
        "blade": [f"{nth(3, 4)}, your shoulder blade turns.", "It joins in well before shoulder height.", "On average, your shoulder joint moves",
                  "about 2 degrees for each degree the blade turns.",
                  "Try it: reach across your chest, under your other arm,",
                  "and feel for the bottom tip of that shoulder blade.",
                  "Now slowly raise that arm out to the side,",
                  "and feel the tip glide forward around your side."],
        "overhead": [f"{nth(4, 4)}, all the way overhead.",
                     f"Your upper and lower {PH_TRAP}", f"and your {PH_SERR} turn the socket up.",
                     "And your arm bone rolls outward,", "so its outer bump clears the bone above."],
    }


LIFT_CHART = {"start": ["1/4 FIRST 15°", "First 15°", "supraspinatus helps start"],
              "deltoid": ["2/4 TO 90°", "To 90°", "middle deltoid"],
              "blade": ["3/4 BLADE TURNS", "Blade turns", "~2° joint : 1° blade"],
              "overhead": ["4/4 OVERHEAD", "Overhead", "trapezius, serratus anterior"]}
# pointer_check layout: no line crosses a label
LIFT_PLACES = {"start": [[460, 580], 1], "deltoid": [[860, 940], -1], "blade": [[860, 340], -1],
               "overhead": [[620, 400], -1]}
LIFT_WHY = ("Lifting the arm out to the side and overhead (abduction) takes the shoulder joint and the "
            "shoulder blade together. The supraspinatus helps start it, working with the deltoid, which is active from "
            "the start; the middle (acromial) deltoid does most of the lifting to about shoulder height. The shoulder "
            "blade turns upward from early on, on average roughly 2 degrees at the shoulder joint for every 1 degree of the blade "
            "(the scapulohumeral rhythm), driven by the upper and lower trapezius and the serratus anterior. To get "
            "fully overhead, the arm bone also turns outward (lateral rotation), so its greater tubercle clears the "
            "acromion. These are main movers, not the only muscles involved.")
LIFT_ITEM = {
    "id": "fmt-types-177", "scene": "parts",
    "for": "Gym-goers, physical-therapy, nursing and A&P students who learn the shoulder muscles by name but not how "
           "they share one movement. One lift, rest to overhead, on a real 3D shoulder: each phase's muscle glows as it "
           "works, the blade turns with the arm, and a try-it lets them feel it. The closing grid is the study sheet. "
           "They send it to their A&P study partner.",
    "title": "How your arm gets overhead, in 4 steps",
    "question": "Which muscle helps start lifting your arm out to the side?",
    "hook": "Four main muscles work together to lift your arm. Here's who does what.",
    "hook_title": "WHO LIFTS YOUR ARM?",
    "intro": "Here's how your arm gets overhead.", "skip_intro": True,
    "flash": ["start", "deltoid", "blade", "overhead"],
    "types": types_of(LIFT_CHART, lift_lines(), LIFT_SHOWS, LIFT_PLACES),
    "outro": ["Send this to your A&P study partner."],
    "grid_title": "HOW YOUR ARM GETS OVERHEAD", "why": LIFT_WHY,
    "hashtags": ["#anatomy", "#shoulder", "#anatomyandphysiology", "#physicaltherapy", "#gymtok"],
    "sources": ["https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs",
                "https://www.ncbi.nlm.nih.gov/books/NBK537015/",
                "https://www.kenhub.com/en/library/anatomy/scapulothoracic-joint"],
    "credit": CREDIT, "send": "Send this to your A&P study partner 💪", "music": "lofi-3",
    "caption_first": "How your arm gets overhead: 4 main muscles, working as a team 💪",
    "caption_second": "The supraspinatus helps start it, the deltoid lifts, and your shoulder blade turns along with it, "
                      "so you can get all the way up. These are main movers, not the only muscles involved.",
    **TAIL}

# the hook montage plays step 2 with the arm already up at the big title: its copy aims higher and pulls back, so the
# shoulder (and the yellow "2/4 TO 90°") sits under the title (joints_shoulder_bank.hook_copies, as fmt-types-104/113)
hook_copies(LIFT_ITEM, {"deltoid": (pt("Humerus.r", [0.5, 0.5, 0.15]), (-0.18, 0.05, 1.62), 1.0)}, True)

ITEMS = [("arm_overhead", LIFT_ITEM)]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
