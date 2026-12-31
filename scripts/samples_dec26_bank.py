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
from moves_sequels_bank import (CHEST, FLEX, LEFT, NECK_JOINTS, NECK_ROWS, NECK_TURN, NECK_BEND, SKULL, TAIL,  # noqa: E402
                                TRUNK_BEND, TRUNK_JOINTS, TRUNK_ROWS, TRUNK_TURN, both, chain, glow_keys, move_show, nth,
                                swings as scalar_swings, tissue, types_of, view)
from moves_set3_bank import (BACK_BONES, BLADE_SKIN, BLADE_SOFT, LTRAP, PH_SERR, PH_TRAP, SERR, SPINE, UTRAP,  # noqa: E402
                             on)
from thumb_moves_bank import swings  # noqa: E402
from value_b_bank import ARM_FRAME, GH, N, SC, AC, about, compact, girdle, keys_t, move, rot, track, xyz  # noqa: E402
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
              pin=None, gold=(), cam=None, clear=None):
    """The arm lifting out to the side (one continuous girdle motion), the named muscles lit."""
    shown = [*lit, *faded]
    s = {"model": "abduct_mm", "parts": [*bones, *GIRDLE, *[m for m in shown if m not in GIRDLE]],
         "orient": list(orient), "frame": box, "moves": lift_moves(stops),
         "pin": pin or pt("Humerus.r", [0.5, 0.5, 0.55]), "focus": xyz(focus), "zoom": zoom, "chart_t": chart_t,
         "clear_parts": clear or GIRDLE,  # (v3 blade: the blade alone, so the hanging arm doesn't pull the camera back)
         "organ": {"tissue": {**tissue(shown), **{g: "amber" for g in gold}}, "notes": list(notes),
                   "glow": ([glow_keys(list(lit), scalar, 100)] if lit else []) +
                           ([{**glow_keys(list(gold), scalar, 100), "color": AMBER}] if gold else [])}}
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
# step 3 (v3, Dec 26): the whole lift on line 1, again on the 2:1 line, then the arm held DOWN for the try-it while
# the blade's bottom tip (INFERIOR ANGLE) is found, and raised slowly on "Now slowly raise that arm out to the side"
# (lines from the voice: L1 0-2.8, L2 3.0-6.3, L3 6.5 try-it, L4 9.4 the bottom tip, L5 11.9 raise, L6 14.1)
ST_FULL = [(0, REST_A), (0.4, REST_A), (2.4, arm_up(170)), (2.7, arm_up(170)), (3.4, REST_A), (3.5, REST_A),
           (5.7, arm_up(170)), (6.0, arm_up(170)), (6.8, REST_A), (11.95, REST_A), (14.3, arm_up(170))]
SC_FULL = [(0, 100), (60, 100)]  # the blade glows amber the whole step
AMBER = [1.0, 0.55, 0.08]  # a BONE being taught: strong amber (red means muscle in this series)
B_BOX = [[-0.26, -0.04, 1.12], [0.0, 0.14, 1.5]]  # the blade and the shoulder, as big as steps 1 and 2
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
    "blade": lift_show(ST_FULL, SC_FULL, view(180, 8), [],
                       [note("INFERIOR\nANGLE", ["L4", "END"], pt("Scapula.r", [0.62, 0.8, 0.12]), [330, 1150], BLUE)],
                       B_BOX, (-0.12, 0.06, 1.32), zoom=0.85, clear=["Scapula.r", "Clavicle.r"],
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
        "blade": [f"{nth(3, 4)}, your shoulder blade starts turning well before shoulder height.",
                  "On average: 2 degrees at the joint for each degree of blade.",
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
               "overhead": [[580, 400], 1]}  # (v3: right of the arm, off the skull in the close-up)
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
           "They send it to a friend for the closing joke.",
    "title": "How your arm gets overhead, in 4 steps",
    "question": "Which muscle helps start lifting your arm out to the side?",
    "hook": "Four main muscles work together to lift your arm. Here's who does what.",
    "hook_title": "WHO LIFTS YOUR ARM?", "hook_title_scale": 1.22,  # v4 (Dec 27): bigger, as 178 and 179, at the
    # largest size that keeps it to two lines inside x 120-960 (WHO LIFTS / YOUR ARM?): at 1.3 "YOUR ARM?" is 879 px
    "intro": "Here's how your arm gets overhead.", "skip_intro": True,
    "flash": ["start", "deltoid", "blade", "overhead"],
    "types": types_of(LIFT_CHART, lift_lines(), LIFT_SHOWS, LIFT_PLACES),
    "outro": ["Send this to someone who skips shoulder day."],
    "grid_title": "HOW YOUR ARM GETS OVERHEAD", "why": LIFT_WHY,
    "hashtags": ["#anatomy", "#shoulder", "#anatomyandphysiology", "#physicaltherapy", "#gymtok"],
    "sources": ["https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs",
                "https://www.ncbi.nlm.nih.gov/books/NBK537015/",
                "https://www.kenhub.com/en/library/anatomy/scapulothoracic-joint"],
    "credit": CREDIT, "send": "Send this to someone who skips shoulder day 💪", "music": "lofi-3",
    "caption_first": "How your arm gets overhead: 4 main muscles, working as a team 💪",
    "caption_second": "The supraspinatus helps start it, the deltoid lifts, and your shoulder blade turns along with it, "
                      "so you can get all the way up. These are main movers, not the only muscles involved.",
    **TAIL}

# the hook montage plays step 2 with the arm already up at the big title: its copy aims higher and pulls back, so the
# shoulder (and the yellow "2/4 TO 90°") sits under the title (joints_shoulder_bank.hook_copies, as fmt-types-104/113)
# v4 (Dec 27): the bigger title covered the shoulder in all four shots (v3's blade and overhead shots had the blade and
# skull right behind it), so every shot gets a copy whose caption framing keeps only the shoulder girdle clear (the
# arm may run on behind the hook's caption), which brings the shoulder and its yellow tag down under the title
hook_copies(LIFT_ITEM, {"start": (pt("Humerus.r", [0.5, 0.5, 0.4]), (-0.15, 0.05, 1.55), 1.0),
                        "deltoid": (pt("Humerus.r", [0.5, 0.5, 0.15]), (-0.18, 0.05, 1.55), 1.0),
                        "blade": (pt("Scapula.r", [0.45, 1.0, 0.3]), (-0.12, 0.06, 1.54), 1.0),
                        "overhead": (pt("Humerus.r", [0.5, 0.5, 0.36]), (-0.17, 0.03, 1.75), 1.0)}, True)
for _n in ("start_hook", "deltoid_hook", "overhead_hook"):
    LIFT_ITEM["hook_shows"][_n]["show"]["clear_parts"] = ["Clavicle.r", "Scapula.r"]


# ==================================================================================================== fmt-types-178
# The spine's 5 regions on "spine_mm" (scripts/extract_organ.py, Dec 26: skull, C1-L5 as separate bones, sacrum,
# coccyx, ribs, sternum, hip bones; bones only). The neck and trunk chains are fmt-types-164/167's
# (moves_sequels_bank.chain); here the whole body above a joint rides it, skull included.
NECK_C = ["Atlas (C1)", "Axis (C2)", *[f"Vertebra C{i}" for i in range(3, 8)]]
THORACIC = [f"Vertebra T{i}" for i in range(1, 13)]
LUMBAR = [f"Vertebra L{i}" for i in range(1, 6)]
PELVIS = ["Sacrum", "Coccyx", *both("Hip bone")]
ALL_BONES = [*SKULL, *NECK_C, *CHEST, "Vertebra T11", "Vertebra T12", *both("Eleventh rib"), *both("Twelfth rib"),
             *LUMBAR, *PELVIS]
BODY_ROWS = [*TRUNK_ROWS[:-1], [*TRUNK_ROWS[-1], *NECK_C, *SKULL]]  # the top row: the ribcage, neck and skull as one
NOD = [0, 0, 0, 0, 0, 0, 0, 1.0]  # "yes": the skull rocks on the atlas (the last joint of the neck chain)
PH_PROM = "[vertebra prominens](vˈɜːɾᵻbɹə pɹˈɑːmᵻnənz)"
PH_COCCYX = "[coccyx](kˈɑːksɪks)"
PH_SACRUM = "[sacrum](sˈeɪkɹəm)"
PH_THOR = "[thoracic](θɚɹˈæsɪk)"


def rows_moves(rows, joints, motions, end):
    return [{"parts": parts, "pivot": xyz(j), "keys": keys_t(m, end, j, np.eye(3))}
            for parts, j, m in zip(rows, joints, motions)]


def neck_motions(nod_pts, turn_pts):
    """The neck chain turning (NECK_TURN: half of it between the atlas and the axis) and the skull nodding on the atlas,
    both at once: one 4x4 per joint, for the bones above it."""
    def above(k):
        def motion(t):
            m = np.eye(4)
            for j, turn, nod in zip(NECK_JOINTS[:k + 1], NECK_TURN, NOD):
                m = m @ about(j, rot(LEFT, turn * track(t, turn_pts)) @ rot(FLEX, nod * track(t, nod_pts)))
            return m
        return motion
    return [above(k) for k in range(len(NECK_JOINTS))]


def spine_show(orient, box, moves, lit, notes, pin, focus, zoom=0.85, chart_t=2.6, glow=None, clear=None, later=None):
    """A spine shot: every bone shown, the bones being taught tinted amber (plaque-yellow base, amber glow) from the
    event; `later` {part: seconds} tints more bones when their line comes."""
    glow = glow or [(0, 0), (0.6, 1), (60, 1)]
    later = later or {}
    s = move_show("spine_mm", ALL_BONES, orient, box, moves, lit + list(later), lit, glow, 1, notes, pin, focus, zoom,
                  chart_t, clear_parts=clear or lit)
    s["organ"]["tissue"] = {p: "amber" for p in [*lit, *later]}
    s["organ"]["glow"][0]["color"] = AMBER
    for p_, t0 in later.items():
        s["organ"]["glow"].append({**glow_keys([p_], [(0, 0), (t0, 0), (t0 + 0.5, 1), (60, 1)], 1), "color": AMBER})
    return s


def trunk_motions(bend_pts, twist_pts, twist_shares):
    """The trunk chain bending forward/back (TRUNK_BEND) and twisting (twist_shares) at once: one 4x4 per joint."""
    def above(k):
        def motion(t):
            m = np.eye(4)
            for j, bend, tw in zip(TRUNK_JOINTS[:k + 1], TRUNK_BEND, twist_shares):
                m = m @ about(j, rot(FLEX, bend * track(t, bend_pts)) @ rot(LEFT, tw * track(t, twist_pts)))
            return m
        return motion
    return [above(k) for k in range(len(TRUNK_JOINTS))]


LUMBAR_ONLY = [0.2, 0.2, 0.2, 0.2, 0.2, 0, 0, 0]  # the lower back's own small turn (the chest rides it, rigid)


def counted(parts, names, at, t0, step, offset, total, total_place, until="END", column=None):
    """fmt-types-178's count (Dec 26 review: "each region is counted, 7, 12, 5"): a small number tag beside each
    vertebra, popping in one after another from line 1 + t0 (every `step` s) and staying for the step, then the
    region's big total. Tags pin to a point of their own vertebra (`at`, part-box fractions) and sit `offset` px
    from it, off the bone (pointer_check casts rays over every tag's words); with `column` their words stay at that
    x, a hairline to the pin (a twisting spine swings its pins sideways, a ruler of numbers stays put)."""
    tags = [{"text": n, "when": [f"L1+{round(t0 + i * step, 2)}", until], "pins": [pt(p, at)], "place": [540, 900],
             "color": [255, 255, 255], "style": "tag", "offset": list(offset), **({"column": column} if column else {})}
            for i, (p, n) in enumerate(zip(parts, names))]
    big = {"text": total, "when": [f"L1+{round(t0 + len(parts) * step + 0.2, 2)}", until], "pins": [pt(parts[0], at)],
           "place": list(total_place), "color": list(YELLOW_N), "style": "count"}
    return tags + [big]


YELLOW_N = [246, 222, 64]
NECK_BOX = [[-0.05, 0.0, 1.4], [0.05, 0.09, 1.64]]  # C1-C7 fill the frame (the skull's base stays in)
BUMP_BOX = [[-0.06, 0.0, 1.3], [0.06, 0.12, 1.62]]
BUMP_FLEX = [(0, 0), (0.5, 0), (1.6, 30)]
BUMP = spine_show(view(150, 10), BUMP_BOX, rows_moves(NECK_ROWS, NECK_JOINTS, chain(NECK_JOINTS, NECK_BEND, FLEX, BUMP_FLEX), 4.0),
                  ["Vertebra C7"], [], pt("Vertebra C7", [0.5, 1.0, 0.5]), xyz((0, 0.06, 1.46)), zoom=0.8,
                  clear=["Vertebra C7", *NECK_C, *SKULL])

NECK_NOD = [(0, 0), (5.7, 0), (6.2, 16), (6.7, 0), (7.2, 16), (7.7, 0), (13.85, 0), (14.15, 16), (14.45, 0)]  # v3 lines: L3 5.6, L6 13.8
NECK_SHAKE = [(0, 0), (8.4, 0), (9.4, 55), (11.4, 55), (12.4, 0), (14.5, 0), (14.85, 45), (15.3, -45), (15.7, 0)]
NECK = spine_show(view(115, 6), NECK_BOX,
                  rows_moves(NECK_ROWS, NECK_JOINTS, neck_motions(NECK_NOD, NECK_SHAKE), 16.0), NECK_C,
                  [note("ATLAS (C1)", ["L3", "END"], pt("Atlas (C1)", [0.395, 0.302, 0.352]), [300, 500], CREAM),
                   note("AXIS (C2)", ["L4", "END"], pt("Axis (C2)", [0.311, 0.523, 0.282]), [250, 760], BLUE),
                   *counted(NECK_C, [f"C{i}" for i in range(1, 8)], [0.5, 0.0, 0.5], 0.3, 0.22, (24, 0),
                            "7\nVERTEBRAE", (280, 1010), column=885)],  # (pins on the bodies' front: they turn least)
                  pt("Vertebra C5", [0.5, 0.5, 0.5]), xyz((0, 0.02, 1.5)), zoom=0.85, clear=[*NECK_C, *SKULL])

TRUNK_BOX = [[-0.09, 0.0, 1.08], [0.09, 0.09, 1.48]]  # the ribcage and T1-T12 fill the frame
# lines (Dec 26): L2 2.4 s ribs, L3 5.2 "twists well", L4 7.7 the try-it
CHEST_TWIST = [(0, 0), (5.1, 0), (6.2, 30), (7.0, 30), (7.7, 0), (8.0, 0), (9.0, 30), (10.2, 30), (11.0, 0)]
CHEST_SHOW = spine_show(view(165, 14), TRUNK_BOX,
                        rows_moves(BODY_ROWS, TRUNK_JOINTS, chain(TRUNK_JOINTS, TRUNK_TURN, LEFT, CHEST_TWIST), 11.0),
                        THORACIC, [note("RIBS", ["L2", "END"], pt("Seventh rib.r", [0.651, 0.96, 0.855]), [760, 885], BLUE),
                                   *counted(THORACIC, [f"T{i}" for i in range(1, 13)], [1.0, 0.7, 0.5], 0.3, 0.15,
                                            (-14, 0), "12\nVERTEBRAE", (850, 480), column=330)],
                        pt("Vertebra T7", [0.5, 1.0, 0.5]), xyz((0, 0.05, 1.29)), zoom=0.88, clear=[*THORACIC, *CHEST])

# L2 2.5 s "bend forward and back", L3 5.5 "turn very little" (a small turn of the lower back alone), L4 8.4 try-it
LOW_BEND = [(0, 0), (2.5, 0), (3.5, 32), (4.0, 32), (4.8, -18), (5.2, -18), (5.6, 0), (8.4, 0), (9.3, 30), (9.8, 30),
            (10.5, -15), (10.9, -15), (11.5, 0)]
LOW_TWIST = [(0, 0), (5.8, 0), (6.6, 12), (7.2, 12), (7.9, 0)]
LOW_SHOW = spine_show(view(125, 4), [[-0.06, -0.02, 0.92], [0.06, 0.1, 1.2]],  # back-side: ribs and hips off L1-L5
                      rows_moves(BODY_ROWS, TRUNK_JOINTS, trunk_motions(LOW_BEND, LOW_TWIST, LUMBAR_ONLY), 11.5),
                      LUMBAR, counted(LUMBAR, [f"L{i}" for i in range(1, 6)], [0.5, 1.0, 0.5], 0.3, 0.25, (-16, 0),
                                      "5\nVERTEBRAE", (820, 600), column=200),
                      pt("Vertebra L3", [0.5, 1.0, 0.5]), xyz((0, 0.02, 1.05)), zoom=0.85)

# L1 the sacrum, L2 (~3.4 s) the coccyx lights as it's named, L4 the try-it
BASE_SHOW = spine_show(view(140, 6), [[-0.05, 0.02, 0.82], [0.05, 0.1, 0.99]], [], ["Sacrum"],
                       [note("COCCYX\nUSUALLY 4", ["L2", "END"], pt("Coccyx", [0.5, 0.788, 0.603]), [252, 1100], BLUE),
                        {"text": "5\nFUSED", "when": ["L1+1.6", "END"], "pins": [pt("Sacrum", [0.5, 1.0, 0.6])],
                         "place": [820, 620], "color": YELLOW_N, "style": "count"}],
                       pt("Sacrum", [0.5, 1.0, 0.6]), xyz((0, 0.06, 0.9)), zoom=0.85, later={"Coccyx": 3.4},
                       clear=["Sacrum", "Coccyx"])

SPINE_SHOWS = {"neck": NECK, "chest": CHEST_SHOW, "low": LOW_SHOW, "base": BASE_SHOW}

# The hook (Dec 26 review, v3): "Twist around": from behind, the ribcage and T1-T12 turning well while the amber lower
# back barely turns, already moving in the first frame. Each lumbar joint takes 1.9 degrees of a 55-degree swing
# (under 10 in all), the three thoracic joints the rest (45): realistic shares (Fujii 2007: 1-2 per lumbar level).
HOOK_TWIST_SHARES = [0.035] * 5 + [0.40, 0.30, 0.125]
HOOK_SWING, HOOK_PERIOD, HOOK_END = 55, 2.6, 3.9  # keys end inside the 4 s hook: no speed-up


def hook_twist(t):
    """The swing in degrees: a sine already a third of the way out at t 0 (moving, not starting from rest)."""
    return HOOK_SWING * np.sin(2 * np.pi * t / HOOK_PERIOD + 0.35)


def twist_motions(shares, angle_t):
    """The trunk chain twisting by angle_t(t) degrees, each joint its share: one 4x4 per joint, for the bones above."""
    def above(k):
        def motion(t):
            m = np.eye(4)
            for j, sh in zip(TRUNK_JOINTS[:k + 1], shares):
                m = m @ about(j, rot(LEFT, sh * angle_t(t)))
            return m
        return motion
    return [above(k) for k in range(len(TRUNK_JOINTS))]


assert abs(sum(HOOK_TWIST_SHARES) - 1) < 1e-9
TWIST_HOOK = spine_show(view(165, 18), [[-0.27, -0.05, 0.56], [0.27, 0.15, 1.52]],
                        rows_moves(BODY_ROWS, TRUNK_JOINTS, twist_motions(HOOK_TWIST_SHARES, hook_twist), HOOK_END),
                        LUMBAR, [], pt("Vertebra L3", [0.5, 1.0, 0.5]), xyz((0, 0.05, 1.11)), zoom=0.5, clear=LUMBAR)


def spine_lines():
    return {
        "neck": [f"{nth(1, 4)}, your neck, from C1 down to C7.", "C7 is usually the bump at the base of your neck.",
                 "Your skull nods yes on C1, the atlas.", "And on C2, the axis, C1 pivots to shake no.",
                 "About half of your head's turning happens there.", "Try it: nod yes, then shake no."],
        "chest": [f"{nth(2, 4)}, your upper back: T1 to T12.", f"Each {PH_THOR} vertebra carries a pair of ribs.",
                  "The ribs limit its bending, but it twists well.", "Try it sitting: cross your arms and gently turn your chest."],
        "low": [f"{nth(3, 4)}, the lower back: L1 to L5.", "The biggest vertebrae, built to bend forward and back.",
                "Their joints limit twisting, so they turn very little.", "Try it: gently round your lower back. Now arch it."],
        "base": [f"{nth(4, 4)}, the {PH_SACRUM}: 5 vertebrae fused into one bone.",
                 f"Below it, your tailbone, the {PH_COCCYX}:",
                 "usually 4 tiny fused vertebrae, but 3 to 5 is normal.",
                 "Try it: press the hard bone just above the crease between your buttocks."],
    }


SPINE_CHART = {"neck": ["1/4 C1-C7", "7 cervical", "nod at skull-C1,", "turn at C1-C2"],
               "chest": ["2/4 T1-T12", "12 thoracic", "twists well,", "ribs limit bending"],
               "low": ["3/4 L1-L5", "5 lumbar", "bends well,", "barely twists"],
               "base": ["4/4 BASE OF SPINE", "5 fused + ~4", "sacrum, then", "coccyx (3 to 5)"]}
SPINE_PLACES = {"neck": [[560, 360], 1], "chest": [[600, 340], 1], "low": [[600, 400], 1], "base": [[480, 400], 1]}
SPINE_WHY = ("Your spine has 5 regions. The 7 cervical vertebrae (C1-C7) are in the neck; the bump at its base is "
             "usually C7, the vertebra prominens (sometimes C6 or T1). The skull nods on C1, the atlas (the atlanto-occipital "
             "joint), and C1 turns on C2, the axis (the atlanto-axial joint), where about half of the neck's rotation "
             "happens. The 12 thoracic vertebrae (T1-T12) each carry a pair of ribs; the ribcage limits bending, and "
             "the thoracic spine allows more twisting than the lower back. The 5 lumbar vertebrae (L1-L5) are the "
             "largest and bend forward and back well; the orientation of their facet joints limits twisting. The sacrum "
             "is 5 fused vertebrae joined to the hip bones, and the coccyx is usually 4 fused vertebrae (3 to 5).")
SPINE_ITEM = {
    "id": "fmt-types-178", "scene": "parts",
    "for": "A&P, nursing, PT and massage students who memorise C1-C7, T1-T12, L1-L5 as a list. Here each region is "
           "found on their own body (the C7 bump first) and shown doing what it does best on a real 3D spine, with a "
           "try-it for each. The closing grid is the study sheet. They send it to a friend for the closing joke.",
    "title": "Your spine in 4 steps, and what each part does best",
    "question": "Which part of your spine turns the most?",
    "hook": "Twist around. Most of that isn't your low back. Here's what each part does.", "hook_speed": 1.2,
    "hook_title": "LOW BACK BARELY TWISTS", "hook_title_scale": 1.3,  # 3 lines at 135 px (YOUR LOWER BACK can't fit)
    "intro": "Here's what each part of your spine does.", "skip_intro": True,
    "hook_shows": {"twist": {"label": "L1-L5", "sound": "none", "own": True, "show": TWIST_HOOK}},
    "flash": ["twist"], "flash_single": True,
    "types": types_of(SPINE_CHART, spine_lines(), SPINE_SHOWS, SPINE_PLACES),
    "outro": ["Send this to someone who sits like a shrimp."],
    "grid_title": "YOUR SPINE, COUNTED", "why": SPINE_WHY, "chart_gap": 64,
    "hashtags": ["#anatomy", "#spine", "#anatomyandphysiology", "#nursingstudent", "#physicaltherapy"],
    "sources": ["https://openstax.org/books/anatomy-and-physiology-2e/pages/7-3-the-vertebral-column",
                "https://www.ncbi.nlm.nih.gov/books/NBK557616/",
                "https://teachmeanatomy.info/back/bones/vertebral-column/"],
    "credit": CREDIT, "send": "Send this to someone who sits like a shrimp 🦐", "music": "lofi-3",
    "caption_first": "Twist around: most of that turn isn't your lower back 🦴",
    "caption_second": "C1-C7 turn your head (about half of it between C1 and C2), T1-T12 carry your ribs and twist, L1-L5 "
                      "bend, then the sacrum (5 fused) and the coccyx (usually 4 fused, 3 to 5). The bump at the base "
                      "of your neck is usually C7 (sometimes C6 or T1).",
    **TAIL}

# ==================================================================================================== fmt-types-179
# Your hand's 27 bones, found on your own hand (model "hand_mm": the right arm bone, radius, ulna and every hand bone).
# Each group is counted as it is named: its bones turn amber one by one (tissue "amber_late": bone white until its
# glow comes on) while a big running count ticks up (8 carpals, 5 metacarpals numbered from the thumb, 14 phalanges),
# then the forearm turns the palm down (the radius rolling over the ulna) and all 27 light for the total.
from moves_set3_bank import FINGERS4, FJP, FBONES, FIST, STRAIGHT, PALM_N, FX as FX_F, SPREAD as SPREAD_F, FJ as FJ_F  # noqa: E402
from moves_sequels_bank import F_AXIS, forearm_moves  # noqa: E402
from value_b_bank import about, rot  # noqa: E402
from thumb_moves_bank import P1 as THUMB_P, D1 as THUMB_D, PIVOTS as T_PIVOTS, THUMB, posed, thumb_moves, thumb_pose  # noqa: E402
from value_b_bank import keys_for  # noqa: E402
from wrist_moves_bank import HAND_ONLY  # noqa: E402

CARPALS = [f"{b} bone.r" for b in ("Scaphoid", "Lunate", "Triquetrum", "Pisiform", "Trapezium", "Trapezoid", "Capitate",
                                   "Hamate")]
METACARPALS = [f"{k} metacarpal bone.r" for k in ("First", "Second", "Third", "Fourth", "Fifth")]
PHALANGES = [THUMB_P, THUMB_D, *[b for f in FINGERS4 for b in FBONES[f]]]  # counted thumb first, then each finger
HAND_BONES = ["Humerus.r", "Radius.r", "Ulna.r", *HAND_ONLY]
assert len(CARPALS) + len(METACARPALS) + len(PHALANGES) == 27 and set(CARPALS + METACARPALS + PHALANGES) == set(HAND_ONLY)


def lights(parts, t0, step, ramp=0.15):
    """Glows that turn each part amber in turn: part i from t0 + i * step (seconds after the event)."""
    return [{"parts": [p_], "color": AMBER, "keys": [[0, 0.0], [round(t0 + i * step, 3), 0.0],
                                                      [round(t0 + i * step + ramp, 3), G_FULL], [60, G_FULL]]}
            for i, p_ in enumerate(parts)]


G_FULL = 0.9


def ticks(word, n, t0, step, place, until="END"):
    """A running count at `place`: "1", "2" ... each for `step` s from t0 (s after line 1's start), then "n / word"."""
    out = [{"text": str(i + 1), "when": [f"L1+{round(t0 + i * step, 2)}", f"L1+{round(t0 + (i + 1) * step, 2)}"],
            "pins": [xyz((-0.27, -0.02, 0.8))], "place": list(place), "color": YELLOW_N, "style": "count", "tick": True}
           for i in range(n - 1)]
    return out + [{"text": f"{n}\n{word}", "when": [f"L1+{round(t0 + (n - 1) * step, 2)}", until],
                   "pins": [xyz((-0.27, -0.02, 0.8))], "place": list(place), "color": YELLOW_N, "style": "count"}]


def hand_show(orient, box, moves, glows, notes, pin, focus, zoom=0.85, chart_t=2.4, clear=None):
    """A hand shot: every bone shown, each part in `glows` amber while its glow is on (tissue "amber_late")."""
    taught = list(dict.fromkeys(p_ for g in glows for p_ in g["parts"]))
    return {"model": "hand_mm", "parts": HAND_BONES, "orient": list(orient), "frame": box, "moves": moves,
            "pin": pin, "focus": focus, "zoom": zoom, "chart_t": chart_t, "clear_parts": list(clear or taught),
            "organ": {"tissue": {p_: "amber_late" for p_ in taught}, "glow": list(glows), "notes": list(notes)}}


def finger_chain(f, q):
    """One finger's three bones for {"m", "p", "d"} degrees at its knuckles (as moves_set3_bank.finger_pose)."""
    mcp, pip, dip = FJP[f]
    a = about(mcp, rot(PALM_N, SPREAD_F[f] * q.get("s", 0)) @ rot(FX_F, q.get("m", 0)))
    b_ = a @ about(pip, rot(FX_F, q.get("p", 0)))
    c = b_ @ about(dip, rot(FX_F, q.get("d", 0)))
    return dict(zip(FBONES[f], (a, b_, c)))


def fingers_each(stops_of):
    """Every finger bone keyed by its OWN finger's stops ({finger: [(t, pose)]}), so they can bend one at a time."""
    return [{"parts": [bone], "pivot": xyz(piv),
             "keys": keys_for(lambda q, f=f, bone=bone: finger_chain(f, q)[bone], stops_of[f], piv)}
            for f in FINGERS4 for bone, piv in zip(FBONES[f], FJP[f])]


HAND_PALM = view(0, 6)        # the palm toward us: the thumb on our left, as you see someone else's right hand
HAND_BACK = view(180, 8)      # the back of the hand
# 1. the wrist: the 8 carpals light one by one on line 1, then the three you can feel are named as the voice finds them
TURN_W = [(0, 0), (3.0, 0), (4.0, 95), (8.5, 95), (9.3, 0), (60, 0)]  # thumb side to us on "pull your thumb back"
THUMB_W = [(0, {}), (3.0, {}), (4.0, {"b": -24, "i": -8}), (8.5, {"b": -24, "i": -8}), (9.3, {}), (60, {})]  # EXT: no deeper, or MC1 runs into the trapezium


W_PIVOT = np.array([-0.265, -0.02, 0.845])  # the capitate's centre: the wrist turns in place, so it stays in the shot


def turned_thumb(turn, stops):
    """The forearm and hand turning by `turn` degrees about the forearm's axis through the wrist (+: the thumb side
    toward us), with the thumb pulled back on top of it: the thumb's own keys carry both, since a part follows one group."""
    at = posed(stops)
    spin = lambda t: about(W_PIVOT, rot(F_AXIS, track(t, turn)))  # noqa: E731
    arm = {"parts": ["Radius.r", "Ulna.r", *[p_ for p_ in HAND_ONLY if p_ not in THUMB]], "pivot": xyz(W_PIVOT),
           "keys": keys_t(spin, turn[-1][0], W_PIVOT, np.eye(3))}
    return [arm, *[{"parts": [b], "pivot": xyz(T_PIVOTS[b]),
                    "keys": keys_t(lambda t, b=b: spin(t) @ thumb_pose(at(t))[b], turn[-1][0], T_PIVOTS[b], np.eye(3))}
                   for b in THUMB]]


WRIST_SHOW = hand_show(HAND_PALM, [[-0.296, -0.04, 0.822], [-0.234, -0.005, 0.872]], turned_thumb(TURN_W, THUMB_W),
                       lights(CARPALS, 0.3, 0.22),
                       [note("SCAPHOID", ["L3", "END"], pt("Scaphoid bone.r", [0.4, 0.0, 0.5]), [300, 1000], CREAM),
                        note("PISIFORM", ["L4", "END"], pt("Pisiform bone.r", [0.714, 0.146, 0.293]), [760, 560], BLUE),
                        note("HOOK OF\nHAMATE", ["L5", "END"], pt("Hamate bone.r", [0.457, 0.018, 0.46]), [580, 1040], CREAM),
                        *ticks("CARPALS", 8, 0.3, 0.22, (250, 620))],
                       pt("Capitate bone.r", [0.5, 0.0, 0.5]), xyz((-0.265, -0.022, 0.847)))
# 2. the palm: the metacarpals numbered 1 to 5 from the thumb as the voice says it, then a fist (the knuckles)
# The fist (Dec 27 review: the little finger curled out past metacarpal 5 and stood up beside the hand, the index a
# little the other way): each finger bends about its OWN axis across it, in the palm's plane, turned a few degrees so
# the four converge toward the scaphoid as in a real fist, and folds in front of the palm; "w" eases the axis over
# from the shared one (STRAIGHT keeps w 0, so the frames before the fist are unchanged).
FIST_IN = {"m": 68, "p": 84, "d": 46, "w": 1.0}
CONVERGE = {"second": 4, "third": 2, "fourth": 2, "fifth": 6}  # degrees about the palm's normal (+: toward the thumb side)
THUMB_FIST = {"b": 5, "a": 35, "m": 40, "i": 10}  # across the index's and middle finger's middle bones, 2 cm clear of them


def fist_axis(f, w):
    d = FJ_F[f][1] - FJ_F[f][0]
    own = rot(PALM_N, CONVERGE[f]) @ (np.cross(d, PALM_N) / np.linalg.norm(np.cross(d, PALM_N)))
    a = (1 - w) * np.array(FX_F) + w * own
    return a / np.linalg.norm(a)


def fist_chain(f, q):
    """One finger's three bones for {"m", "p", "d"} degrees and "w" (0 the shared axis, 1 its own converging one)."""
    mcp, pip, dip = FJP[f]
    ax = fist_axis(f, q.get("w", 0))
    a = about(mcp, rot(ax, q.get("m", 0)))
    b_ = a @ about(pip, rot(ax, q.get("p", 0)))
    c = b_ @ about(dip, rot(ax, q.get("d", 0)))
    return dict(zip(FBONES[f], (a, b_, c)))


def fingers_fist(stops_of):
    return [{"parts": [bone], "pivot": xyz(piv),
             "keys": keys_for(lambda q, f=f, bone=bone: fist_chain(f, q)[bone], stops_of[f], piv)}
            for f in FINGERS4 for bone, piv in zip(FBONES[f], FJP[f])]


META_FIST = {f: [(0, STRAIGHT), (4.5, STRAIGHT), (5.4, FIST_IN), (60, FIST_IN)] for f in FINGERS4}  # on 'make a fist'
THUMB_META = [(0, {}), (4.5, {}), (5.4, THUMB_FIST), (60, THUMB_FIST)]
META_SHOW = hand_show(HAND_BACK, [[-0.325, -0.06, 0.76], [-0.228, 0.0, 0.85]],
                      [*fingers_fist(META_FIST), *thumb_moves(THUMB_META)],
                      lights(METACARPALS, 2.6, 0.35),
                      [*[{"text": str(i + 1), "when": [f"L1+{round(2.6 + i * 0.35, 2)}", "END"],
                          "pins": [pt(m, [0.5, 1.0, 0.08])], "place": [540, 900], "color": [255, 255, 255],
                          "style": "tag", **({"offset": [16, 0], "column": 930} if i == 0 else {"offset": [0, 110]})}
                        for i, m in enumerate(METACARPALS)],  # the thumb's 1 off to the side: below its head it sits on the bone,
                       {"text": "5\nMETACARPALS", "when": ["L1+4.2", "END"], "pins": [pt("Third metacarpal bone.r", [0.5, 1.0, 0.5])],
                        "place": [815, 1060], "color": YELLOW_N, "style": "count"}],
                      pt("Third metacarpal bone.r", [0.5, 1.0, 0.6]), xyz((-0.275, -0.03, 0.805)),
                      chart_t=4.4)  # the grid: all 5 lit, before the fist (Dec 27 review)
# 3. the fingers: the thumb's 2 phalanges, then each finger's 3, light as it bends, the count ticking to 14
T_BEND = 4.4  # (seconds after the event: the try-it line)
ORDER = [("thumb", 2)] + [(f, 3) for f in FINGERS4]
STEP_P = 0.3
STARTS = {}
_i = 0
for f, k in ORDER:
    STARTS[f] = T_BEND + _i * STEP_P
    _i += k
BENT = FIST
FINGER_SEQ = {f: [(0, STRAIGHT), (STARTS[f], STRAIGHT), (STARTS[f] + 0.8, BENT), (60, BENT)] for f in FINGERS4}
THUMB_SEQ = [(0, {}), (STARTS["thumb"], {}), (STARTS["thumb"] + 0.7, {"a": 25, "m": 15, "i": 35}), (60, {"a": 25, "m": 15, "i": 35})]  # lifted off the palm, clear of the index
def phalanx_lights(ramp=0.15):
    """Step 3's glows (Dec 27 review: the picture does what the voice says): the middle finger's 3 bones light on
    "3 bones each" and go out before the count, the thumb's 2 on "but only 2 in your thumb" and stay (it is counted
    first); then the count lights each phalanx in turn, as before."""
    preview = {b: (1.0 + 0.25 * i, 4.0) for i, b in enumerate(FBONES["third"])}
    preview |= {THUMB_P: (3.1, None), THUMB_D: (3.35, None)}
    out = []
    for i, b in enumerate(PHALANGES):
        at = round(T_BEND + i * STEP_P, 3)
        if b in preview:
            on, off = preview[b]
            keys = [[0, 0.0], [on, 0.0], [round(on + ramp, 3), G_FULL]]
            keys += [[off, G_FULL], [off + 0.2, 0.0], [at, 0.0], [round(at + ramp, 3), G_FULL]] if off else []
        else:
            keys = [[0, 0.0], [at, 0.0], [round(at + ramp, 3), G_FULL]]
        out.append({"parts": [b], "color": AMBER, "keys": keys + [[60, G_FULL]]})
    return out


FINGERS_SHOW = hand_show(view(40, 10, 180), [[-0.34, -0.1, 0.69], [-0.22, 0.0, 0.83]],  # fingers up, clear of the captions
                         [*thumb_moves(THUMB_SEQ, [THUMB_P, THUMB_D]), *fingers_each(FINGER_SEQ)],
                         phalanx_lights(),
                         ticks("PHALANGES", 14, T_BEND, STEP_P, (800, 760)),
                         pt(FBONES["third"][1], [0.5, 0.5, 0.5]), xyz((-0.28, -0.05, 0.76)), chart_t=8.8)  # (the grid: all lit)
# 4. the forearm: the radius rolls over the ulna as the palm turns down, then all 27 light for the total
# Dec 27 review: the turn stopped edge-on (110), so the total played on a hand whose bones hid each other. Now the palm
# turns all the way down (180: the back of the hand to us, the radius across the ulna), then the camera eases in on the
# flat, open hand, the labels fade, and all 27 light for the total.
PRO = [(0, 0), (2.9, 0), (5.1, 180), (60, 180)]  # on 'turn your palm down'
HAND_DOWN = xyz((-0.229, -0.022, 0.765))  # the hand's middle once turned 180 about the ulna's head
FOREARM_SHOW = hand_show(view(0, 6, 180), [[-0.34, -0.1, 0.64], [-0.2, 0.06, 0.98]],  # the hand and the forearm's far half, fingers up
                         forearm_moves(PRO, bend=0, upper=("Humerus.r",)),
                         [{"parts": ["Radius.r"], "color": AMBER, "keys": [[0, 0.0], [0.5, G_FULL], [5.5, G_FULL], [6.0, 0.0]]},
                          *lights(HAND_ONLY, 6.3, 0.0, ramp=0.6)],
                         # the radius's thumb-side tip starts left of the ulna and rolls to its right, so both labels swap
                         # sides in the half second the ulna passes in front of it: the leaders never cross (Dec 27 review)
                         [note("RADIUS", ["L1+0.8", "L2+1.45"], pt("Radius.r", [0.039, 0.11, 0.036]), [270, 640], CREAM),
                          note("ULNA", ["L1+1.6", "L2+1.45"], pt("Ulna.r", [0.286, 0.083, 0.054]), [800, 790], BLUE),
                          note("RADIUS", ["L2+2.0", "L3-0.3"], pt("Radius.r", [0.039, 0.11, 0.036]), [780, 640], CREAM),
                          note("ULNA", ["L2+2.0", "L3-0.3"], pt("Ulna.r", [0.286, 0.083, 0.054]), [270, 790], BLUE),
                          {"text": "27\nBONES", "when": ["L3+0.4", "END"], "pins": [pt("Capitate bone.r", [0.5, 0.0, 0.5])],
                           "place": [840, 1000], "color": YELLOW_N, "style": "count"}],  # under the thumb, after RADIUS has gone
                         pt("Radius.r", [0.5, 0.0, 0.5]), xyz((-0.265, -0.02, 0.80)), zoom=1.0,  # the whole lit hand in frame
                         clear=HAND_ONLY)  # the long bones run on under the captions
FOREARM_SHOW["push"] = {"t": [5.2, 6.4], "zoom": 0.55, "focus": HAND_DOWN}  # in on the turned hand for the total

HAND_SHOWS = {"wrist": WRIST_SHOW, "palm": META_SHOW, "fingers": FINGERS_SHOW, "forearm": FOREARM_SHOW}

# The hook (Dec 26 review, v2): all 27 amber from the first frame, the fingers already curling in a wave (the little
# finger leading, as when you drum them) and the thumb tucking in, the palm toward us, fingers down: the moving
# fingers sit between the 3-line title and the captions (the palm runs up under the title).
WAVE_PERIOD, WAVE_END = 1.6, 3.5  # the keys end inside the 3.6 s hook, so it plays at its own pace
WAVE_PHASE = {"fifth": 0.0, "fourth": 0.7, "third": 1.4, "second": 2.1, "thumb": 2.8}


def curl(f, t):
    """How far finger f is curled at t (0 straight, 1 a fist): a wave already under way at t 0."""
    return 0.5 - 0.5 * np.cos(2 * np.pi * t / WAVE_PERIOD - WAVE_PHASE[f])


def wave_moves():
    fingers = [{"parts": [bone], "pivot": xyz(piv),
                "keys": keys_t(lambda t, f=f, bone=bone: finger_chain(f, {k: v * curl(f, t) for k, v in FIST.items()})[bone],
                               WAVE_END, piv, np.eye(3))}
               for f in FINGERS4 for bone, piv in zip(FBONES[f], FJP[f])]
    thumb = [{"parts": [b], "pivot": xyz(T_PIVOTS[b]),
              "keys": keys_t(lambda t, b=b: thumb_pose({"a": 25 * curl("thumb", t), "m": 15 * curl("thumb", t),
                                                         "i": 35 * curl("thumb", t)})[b], WAVE_END, T_PIVOTS[b], np.eye(3))}
             for b in THUMB]
    return fingers + thumb


WAVE_HOOK = hand_show(HAND_PALM, [[-0.403, -0.1, 0.4975], [-0.133, 0.05, 0.9775]], wave_moves(),
                      [{"parts": list(HAND_ONLY), "color": AMBER, "keys": [[0, G_FULL], [60, G_FULL]]}], [],
                      pt("Capitate bone.r", [0.5, 0.0, 0.5]), xyz((-0.268, -0.03, 0.77)), zoom=0.72)
PH_SCAPH, PH_PISI, PH_HAM = ("[scaphoid](skˈæfˌɔɪd)", "[pisiform](pˈaɪsᵻfɔːɹm)", "[hamate](hˈeɪmeɪt)")
PH_META, PH_PHAL = "[metacarpals](mˌɛɾəkˈɑːɹpəlz)", "[phalanges](fəlˈændʒiːz)"


def hand_lines():
    return {
        "wrist": [f"{nth(1, 4)}, your wrist: 8 small carpal bones.",
                  "Try it: pull your thumb back hard and press the hollow at its base.",
                  f"Under it is the {PH_SCAPH} bone, the most often broken of the eight.",
                  f"The palm-side bump at the pinky end of your wrist crease: the {PH_PISI}.",
                  f"A finger-width toward your ring finger, deep in, is the hook of the {PH_HAM}."],
        "palm": [f"{nth(2, 4)}, the palm: 5 {PH_META},", "numbered 1 to 5, starting at your thumb.",
                 "Try it: make a fist.", "Your knuckles are the heads of metacarpals 2 to 5."],
        "fingers": [f"{nth(3, 4)}, your fingers: 3 bones each, the {PH_PHAL},", "but only 2 in your thumb.",
                    "Try it: bend each finger as you count.", "Thumb first, each finger next: that's 14."],
        "forearm": [f"{nth(4, 4)}, your forearm: the radius and the ulna.",
                    "Try it: turn your palm down. The radius rolls over the ulna.",
                    "8, 5 and 14: that's 27 bones in each hand."]}


HAND_CHART = {"wrist": ["1/4 CARPALS", "8 carpals", "feel: scaphoid,", "pisiform, hamate hook"],
              "palm": ["2/4 METACARPALS", "5 metacarpals", "1 to 5 from", "the thumb"],
              "fingers": ["3/4 PHALANGES", "14 phalanges", "2 in the thumb,", "3 per finger"],
              "forearm": ["4/4 FOREARM", "Radius + ulna", "not in the 27:", "radius rolls over"]}
HAND_PLACES = {"wrist": [[480, 400], 1], "palm": [[480, 400], 1], "fingers": [[300, 400], 1], "forearm": [[480, 400], 1]}
HAND_WHY = ("Each hand has 27 bones: 8 carpals in the wrist, 5 metacarpals in the palm and 14 phalanges in the fingers "
            "(2 in the thumb, 3 in each finger); small sesamoid bones, usually two at the thumb's base, are not "
            "counted. The scaphoid lies in the floor of the anatomical snuffbox, the hollow on the thumb side of the wrist "
            "that shows when the thumb is pulled back, and is the most commonly fractured carpal bone. The pisiform is the bump at the little-finger side of the "
            "wrist crease, and the hook of the hamate can be felt deep in the palm, about a finger-width "
            "from it toward the base of the ring finger. The metacarpals are numbered 1 to 5 from the thumb; their heads are the knuckles of a fist. When "
            "the palm turns down (pronation), the radius rotates over the ulna.")
HAND_ITEM = {
    "id": "fmt-types-179", "scene": "parts",
    "for": "A&P, nursing, PT and OT students who memorise the hand's bones as a list. Here every group is counted on "
           "a real 3D hand while they find it on their own (the scaphoid in the hollow at the thumb's base, the "
           "pisiform, the hook of the hamate, the knuckles of a fist, each finger's bones as it bends). The closing "
           "grid is the study sheet. They send it to a friend for the closing joke.",
    "title": "Your hand's 27 bones in 4 steps, found on your own hand",
    "question": "Which of your 8 carpal bones breaks most often?",  # (one answer: "wrist bone" lets the radius in)
    "hook": "Your hand has 27 bones. Let's find them on your own hand.",
    "hook_title": "27 BONES IN EACH HAND", "hook_title_scale": 1.3,
    "intro": "Let's find them on your own hand.", "skip_intro": True,
    "hook_shows": {"wave": {"label": "", "sound": "none", "own": True, "show": WAVE_HOOK}},
    "flash": ["wave"], "flash_single": True,
    "types": [{**t, "label_until": {"forearm": "L3-0.3", "wrist": "L2-0.1"}[t["name"]]} if t["name"] in ("forearm", "wrist")
              else t  # 4/4 gone before the total; 1/4 before the hand turns (its dot slid onto the thumb's metacarpal)
              for t in types_of(HAND_CHART, hand_lines(), HAND_SHOWS, HAND_PLACES)],
    "outro": ["Send this to someone with 27 bones in each hand who still can't text back."],
    "grid_title": "YOUR HAND: 27 BONES", "why": HAND_WHY,
    "chart_bottom": 1364,  # (Dec 27 review: the bottom row's lines clear the send line by 20 px)
    "chart_gap": 64,  # (and the top row's lines clear the pictures under them, as 178)
    "hashtags": ["#anatomy", "#hand", "#anatomyandphysiology", "#nursingstudent", "#physicaltherapy"],
    "sources": ["https://openstax.org/books/anatomy-and-physiology-2e/pages/8-2-bones-of-the-upper-limb",
                "https://teachmeanatomy.info/upper-limb/bones/hand-carpal-bones/",
                "https://www.ncbi.nlm.nih.gov/books/NBK525996/"],
    "credit": CREDIT, "send": "Send this to someone with 27 bones in each hand who still can't text back 📱", "music": "lofi-3",
    "caption_first": "27 bones in each hand, and you can find them on your own 🖐️",
    "caption_second": "8 carpals (three you can feel: the scaphoid, pisiform and hook of the hamate), 5 metacarpals "
                      "numbered from the thumb, 14 phalanges. Not counting the small sesamoid bones near the thumb.",
    **TAIL}

ITEMS = [("arm_overhead", LIFT_ITEM), ("spine_regions", SPINE_ITEM), ("hand_bones", HAND_ITEM)]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
