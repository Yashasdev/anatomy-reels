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

NECK_NOD = [(0, 0), (4.3, 0), (4.8, 16), (5.3, 0), (5.8, 16), (6.3, 0), (12.2, 0), (12.5, 16), (12.8, 0)]
NECK_SHAKE = [(0, 0), (7.0, 0), (8.0, 55), (10.0, 55), (11.0, 0), (12.9, 0), (13.3, 45), (13.8, -45), (14.2, 0)]
NECK = spine_show(view(115, 6), NECK_BOX,
                  rows_moves(NECK_ROWS, NECK_JOINTS, neck_motions(NECK_NOD, NECK_SHAKE), 15.0), NECK_C,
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


def spine_lines():
    return {
        "neck": [f"{nth(1, 4)}, your neck, from C1 down to C7,", "usually the bump you felt.",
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
           "try-it for each. The closing grid is the study sheet. They send it to their A&P study partner.",
    "title": "Your spine in 4 steps, and what each part does best",
    "question": "Which part of your spine does most of the twisting?",
    "hook": "That bump at the base of your neck is usually C7. Here's your whole spine.",
    "hook_title": "FIND YOUR C7",
    "intro": "Here's your whole spine.", "skip_intro": True,
    "hook_shows": {"bump": {"label": "C7", "sound": "none", "own": True, "show": BUMP}},
    "flash": ["bump"], "flash_single": True,
    "types": types_of(SPINE_CHART, spine_lines(), SPINE_SHOWS, SPINE_PLACES),
    "outro": ["Send this to your A&P study partner."],
    "grid_title": "YOUR SPINE, COUNTED", "why": SPINE_WHY,
    "hashtags": ["#anatomy", "#spine", "#anatomyandphysiology", "#nursingstudent", "#physicaltherapy"],
    "sources": ["https://openstax.org/books/anatomy-and-physiology-2e/pages/7-3-the-vertebral-column",
                "https://www.ncbi.nlm.nih.gov/books/NBK557616/",
                "https://teachmeanatomy.info/back/bones/vertebral-column/"],
    "credit": CREDIT, "send": "Send this to your A&P study partner 💪", "music": "lofi-3",
    "caption_first": "That bump at the base of your neck? Usually C7, the vertebra prominens (sometimes C6 or T1) 🦴",
    "caption_second": "C1-C7 turn your head (about half of it between C1 and C2), T1-T12 carry your ribs and twist, L1-L5 "
                      "bend, then the sacrum (5 fused) and the coccyx (usually 4 fused, 3 to 5).",
    **TAIL}

ITEMS = [("arm_overhead", LIFT_ITEM), ("spine_regions", SPINE_ITEM)]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
