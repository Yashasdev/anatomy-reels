"""Writes fmt-types-189 (banks/types/chest_moves.json): "The 3 parts of your chest muscle, and what each one does".
The viewer does each move sitting down while that part of the pectoralis major lights red on a real 3D chest (model
"girdle_mm", extracted Dec 30 from the pre-2027 atlas: the major's three parts, the minor, and the back's movers for
fmt-types-190) and pulls the arm bone. fmt-types-183 and 187's format (one part per step, a numbered payoff, the study
sheet). Not a repeat of fmt-types-148 (the shoulder's six moves) or 174 (the blade's moves): this one is the chest
muscle's own parts.

    python scripts/chest_moves_bank.py

Three parts, numbered (the title promises 3), then the hidden one, unnumbered:
  1. upper, the clavicular head   lift your arm forward (it helps flex the arm, up to about shoulder height)
  2. middle, the sternocostal head arm out in front, press your hand down on a table (it pulls a raised arm back down:
                                   the opposite job, Kenhub "antagonistic"; the table gives the resistance)
  3. lower, the abdominal part     no job of its own (no source gives it one): the smallest, from the top of the abs,
                                   varies between people; all 3 pull the arm in and turn it in (the shared job)
  all 3 counted 1 2 3, then a straight cut to the hidden one under them, lit alone
  pec minor (unnumbered)           roll your shoulder forward: it moves the shoulder blade (ribs 3-5 to the
                                   coracoid), it doesn't attach to the arm bone
Sources: OpenStax A&P 2e 11.5 (the pectoralis minor depresses the scapula; the major's origins), Kenhub (the three
parts, the clavicular flexes to 90, the sternocostal pulls a flexed arm down, adduction and internal rotation as a
whole; the minor draws the scapula anteroinferiorly), TeachMeAnatomy (the pectoral region), Elsevier's anatomy
resource (the abdominal part is variable and may be absent).
Red (the 148/177 material) only on the named part, by itself in its own step (183: faded neighbours read as ghosts);
bones white. Amber only for the names in the closing grid.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from joints_shoulder_bank import TOP, arm_keys, move_show as shoulder_show, stops  # noqa: E402
from moves_sequels_bank import TAIL, span as mspan, swing_groups, types_of, view  # noqa: E402
from moves_set3_bank import BLADE_SKIN, PECMIN, girdle_swings, lifted_girdle  # noqa: E402
from value_b_bank import (AC, ARM_FRAME, GH, HAND, SC, X, Z, about, at, compact, girdle, keys_t, long_axis_moves,  # noqa: E402
                          limb, move, rot, track, xyz)
from writer_bank import BANK, CREDIT, pt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from anatomy.types import NUMBER_PH  # noqa: E402

MODEL = "girdle_mm"
UPPER, MIDDLE, LOWER = ("Clavicular head of pectoralis major muscle.r", "Sternocostal head of pectoralis major muscle.r",
                        "Abdominal part of pectoralis major muscle.r")
MAJOR = [UPPER, MIDDLE, LOWER]
HUM = "Humerus.r"
ARM = [HUM, *HAND]  # the arm bone, the forearm and the whole hand
RIBS = [f"{w} rib.{s}" for s in "rl" for w in ("First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh",
                                               "Eighth", "Ninth", "Tenth")]  # (both sides: the right half alone read as
# half a body; no floating ribs, which ran under the captions)
CART = [f"Costal cartilage of {w} rib.{s}" for s in "rl" for w in ("first", "second", "third", "fourth", "fifth", "sixth",
                                                                   "seventh", "eighth", "ninth", "tenth")]
STERNUM = ["Manubrium of sternum", "Body of sternum", "Xiphoid process"]
SPINE_T = [f"Vertebra T{i}" for i in range(4, 13)]  # (T1-T3 stood above the first rib, under the step tag)
TRUNK = [*STERNUM, *RIBS, *CART, *SPINE_T, "Clavicle.r", "Clavicle.l", "Scapula.r"]
BONES = [*TRUNK, *ARM]
_TOPN = ("first", "second", "third", "fourth", "fifth")  # (to the sixth and seventh, the bottom passed the
# caption limit and the clearance lift raised the chest under the tag, round 5)
TOP_TRUNK = [*STERNUM[:2], *[r for r in RIBS if r.split()[0].lower() in _TOPN],
             *[c for c in CART if c.split()[3] in _TOPN], "Vertebra T4", "Vertebra T5", "Vertebra T6",
             "Clavicle.r", "Clavicle.l", "Scapula.r"]  # (the upper chest only, for the close shots of the two small
# muscles: a push-in on the whole chest made the caption clearance lift it up under the tag, round 3)
TOP_BONES = [*TOP_TRUNK, *ARM]
BOX = [[-0.3, -0.14, 1.12], [0.03, 0.1, 1.44]]  # the right half of the chest with the shoulder


def nth(i, of=3):
    return f"[{i}/{of}]({NUMBER_PH[i]})"


ON = [(0, 1), (60, 1)]  # (the muscle's red at full the whole step: 183's rule)


def show(parts, orient, moves, lit, pin, trunk=TRUNK, **extra):
    s = shoulder_show(parts, orient, BOX, moves, lit, lit, ON, 1, [], pin, xyz((-0.12, -0.05, 1.3)), 0.8, 1.5,
                      clear_parts=[*trunk, *lit], **extra)
    s["model"] = MODEL
    return s


# ---------------------------------------------------------------------------------------------------- the moves
# 1. the arm lifts straight forward to 80 (Kenhub: the clavicular part flexes it up to 90; under 80, as 172's hook,
# so the keys don't gimbal-lock)
FLEX_T = stops((0, 0), (0.15, 0), (1.2, 60), (1.7, 60), (2.6, 0), (2.85, 0), (3.9, 60), (9.0, 60))  # (two reps,
# the coordinator's rule for chest and back, Dec 30; up for the name)  # (round 3: at 80 the level forearm hid the tendon on the
# arm bone, and the bigger turn slid the muscle's collarbone end off its bone, a white patch read as a tear)  # (lifted once and held, as 183's supraspinatus)
UP_O, UP_I = (-0.06, -0.035, 1.385), (-0.1946, 0.008, 1.3176)  # (the far end: the mesh's tendon tip on the arm bone,
# measured in girdle_mm, 6 mm in front (on the tip itself it ran into the bone on the lift, pointer_check); muted
# round 2: an end point well in front of the bone left the tip hovering above it) # the upper part's two ends: the inner collarbone, the arm
# bone (muted test round 1: hooked to the lifting arm with "bend", it folded into a sharp tent over the shoulder; these
# helper groups only swing it from one end to the other, as the lower part: swing_groups, fmt-types-165)


def arm_pose(t, track_):
    """The straight arm's 4x4 pose about the shoulder ball, lifted forward by track_ at time t (arm_keys' 'flex')."""
    return about(TOP, rot(X, -track(t, track_)))


def tray_arm(track_):
    """The arm bone lifted forward by track_, the elbow bent 90 - lift so the forearm stays level, pointing forward
    (muted rounds 1-2 read the straight lift from the front-left as out to the side; from the front-right the
    straight forearm swung down through the captions, pointer_check): a tray at the waist up to the arm straight out."""
    _, low, _, f = limb("arm")
    return [{"parts": [HUM], "pivot": xyz(TOP), "keys": arm_keys(lambda t: track(t, track_), "flex", 9.0)},
            {"parts": HAND, "pivot": xyz(low), "keys": keys_t(
                lambda t: arm_pose(t, track_) @ about(low, rot(f[:, 0], -(90.0 - track(t, track_)))), 9.0, low,
                np.eye(3))}]


UPPER_STEP = show([*TOP_BONES, UPPER], view(35, 0),  # (from the front-left, -20 and -40, both muted rounds read the
# forward lift as out to the side; from the front-right the arm comes forward)
                  [*tray_arm(FLEX_T), *swing_groups(UP_O, UP_I, lambda t: arm_pose(t, FLEX_T), 9.0)],
                  [UPPER], pt(UPPER, [0.5, 0.0, 0.5]), spans=[mspan(UPPER, UP_O, UP_I, 3, 4)],
                  trunk=TOP_TRUNK)

# 2. arm out in front, pushed down against a table: from 80 forward down to 25, twice (the picture does what the voice
# says: the hand goes down), held down for the name
MID_O, MID_I = (-0.04, -0.11, 1.3), (-0.1874, 0.0125, 1.3278)  # the middle part's two ends: the breastbone, the arm bone
# (muted test round 1: with "bend" its top bunched into a hump over the shoulder; swung as the upper part)
PRESS_T = stops((0, 65), (0.6, 65), (1.6, 10), (2.2, 10), (3.0, 65), (3.4, 65), (4.4, 10), (4.6, 10), (5.2, 65),
                (5.3, 65), (6.3, 10), (9.0, 10))  # (v2, the main tab's Dec 30 review: raised and pressed down once more
# at "It pulls a raised arm back down", 5.25 s after the step's event)  # (coordinator,
# round 5: the straight arm clearly raised in front and held a beat, so the step's first frame reads "arm up in front",
# then pressed down)  # (main tab, round
# 4: the arm out in FRONT first, then pressed down to the side, the extension job; from 50 seen from the front-left the
# arm hung at the side)  # (from 80 the
# stretched middle part arched over the shoulder like a strap, round 1; a hand on a table sits about 50 forward)
MIDDLE_STEP = show([*BONES, MIDDLE], view(-25, 0),  # (muted rounds 6 and 7, from level and from 15 above: the
# start read as "out to the side", the press down and in, the muscle clear; the voice carries "in front", the
# coordinator's call)
# (coordinator, round 5: from the front-left with the arm
# straight, so the muscle stays clear; muted round 5 found the level forearm from the front-right covered it and read as
# a hug)  # (from the front-right, as the upper step, so a forward arm reads
# forward; at 35 the raised arm crossed in front of the muscle and split it in two, pointer_check)  # (from the front-left, round 2:
# from the right the hand came forward across the chest and under the captions; now it goes off the left edge)
                   [{"parts": ARM, "pivot": xyz(TOP), "keys": arm_keys(lambda t: track(t, PRESS_T), "flex", 9.0)},
                    *swing_groups(MID_O, MID_I, lambda t: arm_pose(t, PRESS_T), 9.0)],
                   [MIDDLE], pt(MIDDLE, [0.5, 0.0, 0.5]),
                   spans=[mspan(MIDDLE, MID_O, MID_I, 2, 3)])  # (the forearm level, the hand pressing down from shoulder
# height: straight, the hand swept down through the captions, pointer_check)
MIDDLE_STEP["organ"]["swell"] = [{"part": MIDDLE, "by": 0.0055, "keys": [[t, round((65 - a) / 55, 3)] for t, a in
                                                                       PRESS_T]}]
# (muted round 3: "barely changes shape"; it bulges 3 mm as the hand presses down, PRESS_T's stops, and the swing
# groups shorten it as the arm bone comes back toward the ribs)

# 3. palms together in front of the belly: the elbow bent to 90 at the side, the arm bone turning in (the forearm and
# hand swing across the belly), twice, held in for the name
TURN_T = stops((0, -10), (0.15, -10), (1.1, 30), (1.9, 30), (2.8, -10), (3.1, -10), (3.9, 30), (8.2, 30),
               (8.9, -10), (9.1, -10), (10.0, 30), (12.0, 30))  # (v2: out and in once more at "All 3 parts pull your
# arm in, and turn it in", 9.08 s after the step's event)  # (55 ran
# the forearm into the ninth rib's cartilage, pointer_check)
TURN = long_axis_moves("arm", [([HUM], "top"), (HAND, "far")], 12.0, lambda t: track(t, TURN_T), lambda t: 90.0)
_TOP, _LOW, _AXIS, _ = limb("arm")
LOW_O, LOW_I = (-0.07, -0.1, 1.19), (-0.1837, 0.0147, 1.3371)  # the lower part's two ends: low by the abs, up at the arm bone
# (round 1: hooked to the turning arm bone with "bend", its middle swung in behind the ribs; these helper groups only
# swing it, keeping it pointed from one end to the other: swing_groups, as fmt-types-165)
LOW_SWING = swing_groups(LOW_O, LOW_I, lambda t: about(_TOP, rot(_AXIS, track(t, TURN_T))), 12.0)
LOWER_STEP = show([*BONES, LOWER], view(15, 0), [*TURN, *LOW_SWING], [LOWER], pt(LOWER, [0.5, 0.0, 0.4]),
                  spans=[mspan(LOWER, LOW_O, LOW_I, 3, 4)])
LOW_SWELL = [{"part": LOWER, "by": 0.002, "keys": [[0, 1.0], [60, 1.0]]}]  # (muted rounds 1-2: the thin slip read as a
# loose twisted strap; 4 mm along its normals read as a tube (round 3), so 2 mm)
LOWER_STEP["organ"]["swell"] = LOW_SWELL

# 4. all 3 counted (1 2 3, 183's count tags), then "Now look under them." and a straight cut to the next step, the pec
# minor alone on the ribs under them (muted rounds 1-5: turned back like a door, they read as shards, a glitch, then a
# swelling; round 6: cut inside this step, the pec minor sat under "ALL 3 TOGETHER", so the cut is the step change and
# the tag changes with it, the coordinator)
COUNT = {UPPER: 0.85, MIDDLE: 1.3, LOWER: 1.7}  # each name's time in the first line ("L1+x"): "upper, middle, lower"
ALL_ON = ("L1+2.0", "L1+2.2")  # all three up together once "lower" is lit
ALL3_SETTLE = 0.35  # (183 round 8b: the one being counted brightest, the ones counted before lighter than unlit)


RELAX = (0.6, 1.6)  # the forearm lowers from bent 90 to hanging between these (seconds after the step's event)


def _relax(t):
    f = min(1.0, max(0.0, (t - RELAX[0]) / (RELAX[1] - RELAX[0])))
    return 90.0 * (1 - f * f * (3 - 2 * f))


ELBOW_UP = long_axis_moves("arm", [(HAND, "far")], 9.0, lambda t: 0.0, _relax)  # (the step opens with the elbow bent,
# as the lower step ends, for the hook's last shot: hanging, the forearm ran under the hook's subtitle (pointer_check
# run 35); then it relaxes, so the arm hangs before the cut to the pec minor, whose close framing can't hold a bent
# forearm (run 38) and which jumped from bent to hanging at the cut (round 8 strip))
ALL3_STEP = show([*BONES, *MAJOR], view(15, 0), ELBOW_UP, MAJOR, pt(MIDDLE, [0.5, 0.0, 0.5]),
                 no_cell=True)
_g = ALL3_STEP["organ"]["glow"][0]
_order = list(COUNT.items())
ALL3_STEP["organ"]["glow"] = []
for _i, (_m, _t) in enumerate(_order):
    _nxt = _order[_i + 1][1] if _i + 1 < len(_order) else None
    _k = [[0, 0.9], [RELAX[0], 0.9], [round(RELAX[0] + 0.3, 2), 0.1], [f"L1+{_t:.2f}", 0.1], [f"L1+{_t + 0.3:.2f}", 0.9]]
    if _nxt is not None:
        _k += [[f"L1+{_nxt:.2f}", 0.9], [f"L1+{_nxt + 0.3:.2f}", ALL3_SETTLE]]
    _k += [[ALL_ON[0], _k[-1][1]], [ALL_ON[1], 0.9], ["L2+0.5", 0.9], ["L2+0.9", 0.1], [60, 0.1]]  # (all 3 lit once
    # counted: the hook's last shot, main tab round 6)
    ALL3_STEP["organ"]["glow"].append({**_g, "parts": [_m], "keys": _k})
ALL3_STEP["organ"]["swell"] = LOW_SWELL
ALL3_TAGS = [(UPPER, "1", [0.6, 0.0, 0.6], [8, 0], 930), (MIDDLE, "2", [0.7, 0.0, 0.5], [8, 0], 930),
             (LOWER, "3", [0.6, 0.0, 0.3], [8, 0], 930)]  # (in a column right of the chest: at x 150 the 1 sat on the
# clavicular head, round 2)  # (column tags, as 183 and 187: the number off the muscles,
# a hairline to its part; pointer_check: a tag on a lit muscle fails)
ALL3_STEP["organ"]["notes"] = [{"text": n, "when": [f"L1+{COUNT[m]:.2f}", "L2+0.3"], "pins": [pt(m, a)],
                                "place": [540, 900], "color": [255, 255, 255], "style": "tag", "offset": off,
                                **({"column": col} if col else {})}
                               for m, n, a, off, col in ALL3_TAGS]


# 5. the pec minor (unnumbered: the hidden one): the shoulder rolls forward (protraction,
# the girdle of fmt-types-86 / 174), the minor skinned between the front of ribs 3-5 and the coracoid
JOIN_LIFT = 0.045  # (174's 0.024 left the fifth rib in the blade once kept joined, pointer_check runs 32-33)


def joined_girdle(q):
    """174's lifted_girdle with the lift kept on the collarbone's reach: lifted_girdle moves the blade out along
    LIFT_DIR (mostly sideways) and only re-aims the collarbone, which can't stretch, so the acromion left its end by
    about 8 mm at 13 forward (muted rounds 6-7: "a dislocated shoulder"). Here the lifted acromion is pulled back onto
    the sphere the collarbone's outer end can reach (value_b_bank.girdle's nudge), then the collarbone re-aims."""
    g = lifted_girdle(q, lift=JOIN_LIFT)
    base = girdle(q)
    a0 = at(base["blade"], AC)
    lift = g["blade"][:3, 3] - base["blade"][:3, 3]
    reach = np.linalg.norm(a0 - SC)
    tgt = SC + reach * (a0 + lift - SC) / np.linalg.norm(a0 + lift - SC)
    t = np.eye(4)
    t[:3, 3] = tgt - a0
    u, v = (a0 - SC) / reach, (tgt - SC) / reach
    ax, c = np.cross(u, v), float(u @ v)
    k = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
    return {"clav": about(SC, np.eye(3) + k + k @ k / (1 + c)) @ base["clav"], "blade": t @ base["blade"],
            "arm": t @ base["arm"]}


def girdle_arm_moves(st):  # (the plain girdle ran the fifth rib into the blade even at 12 forward: the lift, kept
    # joined)
    return [move(["Clavicle.r"], lambda q: joined_girdle(q)["clav"], SC, st),
            move(["Scapula.r"], lambda q: joined_girdle(q)["blade"], AC, st),
            move(ARM, lambda q: joined_girdle(q)["arm"], GH, st, frame=ARM_FRAME)]  # (the forearm hangs: bent, its
    # hand sat under the step caption in this close framing, pointer_check run 38)


ST_ROLL, SC_ROLL = girdle_swings({}, {"prot": 15}, (1.4, 4.4))  # (coordinator, round 5: 12 too small to see; muted rounds
# 6-7: the collarbone parted from the blade at 18 and at 13, lifted_girdle's stretch, fixed in joined_girdle; at 18
# the fifth rib ran into the blade, pointer_check run 32)  # (main tab, round 4: forward only, no
# depression)  # (round 2 tried from a little drawn back:
# as 174's depression: muted test round 1 found 18/-6 too small to see; the collarbone seemed to come off the blade, and round 3 saw it at 18/-6 too: 12/-4 and a wider shot; prot 22-24, or starting raised, ran it into the manubrium)
_TO7 = [p for p in [*RIBS, *CART] if p.split()[0 if not p.startswith("Costal") else 3].lower() in ("sixth", "seventh")]
# (ribs 1-7 shown: cut at the fifth, the ribcage read as sliced, muted round 5; the caption clearance still measures
# ribs 1-5, or the taller chest was lifted into the hook title, pointer_check run 26)
MINOR_STEP = show([*TOP_BONES, *_TO7, "Vertebra T3", PECMIN],  # (T3: the
# first ribs' back ends read as open stubs, muted round 6; T1 and T2 stood up into the hook title, pointer_check runs 28-29)
                  view(15, 0), girdle_arm_moves(ST_ROLL), [PECMIN],
                  pt(PECMIN, [0.5, 0.0, 0.5]), trunk=TOP_TRUNK,
                  skins=[{"part": PECMIN, "bones": BLADE_SKIN[PECMIN], "soft": 0.025}])

SHOWS = {"upper": UPPER_STEP, "middle": MIDDLE_STEP, "lower": LOWER_STEP, "all3": ALL3_STEP, "minor": MINOR_STEP}
MINOR_TURN = 0  # (main tab, round 6: option b, the camera turned 50 toward the side, read as the shoulder pulled BACK
# (muted round 9, 45% sure), so back to the front view, option a, which the main tab accepts; the voice carries "forward")
CAMS = {"upper": (0.8, 0, (-0.09, -0.05, 1.3)), "middle": (0.86, 0, (-0.05, -0.05, 1.3)),
        "lower": (0.86, 0, (-0.04, -0.06, 1.3)), "all3": (0.86, 0, (-0.04, -0.06, 1.3)),
        "minor": (0.62, MINOR_TURN, (-0.11, -0.06, 1.35))}  # (upper, minor: the upper chest close, the muscle large)  # (the chest a little left of centre, so the hanging arm runs down the
# left edge beside the captions)
for _n, (_z, _t, _p) in CAMS.items():
    SHOWS[_n]["steady_cam"] = {"zoom": _z, "turn": _t, "focus": xyz(_p)}
# the closing grid's cells (main tab, Dec 30: every muscle large and about the same size, as large as its cell allows,
# no whole-ribcage cell with a small muscle in it, no cell edge through a bone; 188's cells): each cell is its step's
# held end pose, framed on the muscle, with the far bones left out and the arm bone cut off short (a "swap" at a time
# the step never reaches, so only the cell uses it: 188's quadriceps)
CELL_T = 30.0
_LOWRIB = lambda keep: [r for r in [*RIBS, *CART] if r.split()[0 if " rib." in r and not r.startswith("Costal") else 3]
                        .lower() not in keep]
_LEFT = [p for p in [*RIBS, *CART] if p.endswith(".l")] + ["Clavicle.l"]  # (the far side: at a tight crop its ribs ran
# out through the cell's edge)
_R = lambda *keep: [r for r in _LOWRIB(keep) if r.endswith(".r")]  # the right ribs and cartilages other than these
_RIBS_R = [r for r in RIBS if r.endswith(".r")]
_CART_R = lambda *keep: [c for c in CART if c.endswith(".r") and c.split()[3] not in keep]
CELLS = {  # step: (zoom, focus, hidden, arm bone cut at height z). The cell picture is cropped to what shows
    # (chart_pic), so the camera stays wide (a tight camera cut the ribs off in straight lines, run 21) and the muscle is
    # made large by leaving out the bones around it: each keeps only the bones it runs between
    "upper": (0.7, pt(UPPER, [0.5, 0.5, 0.5]), [*HAND, *_LEFT, *_RIBS_R, *_CART_R(), *STERNUM, "Scapula.r",
                                                 *SPINE_T], 1.33),  # (the collarbone and the arm bone's head only)
    "middle": (0.7, pt(MIDDLE, [0.5, 0.5, 0.5]), [*HAND, *_LEFT, *SPINE_T, *_RIBS_R, "Xiphoid process", "Scapula.r",
                                                   *_CART_R("first", "second", "third", "fourth", "fifth", "sixth",
                                                            "seventh")], 1.27),
    "lower": (0.7, pt(LOWER, [0.5, 0.5, 0.5]), [*HAND, *_LEFT, *SPINE_T, *_RIBS_R, *STERNUM, "Clavicle.r",
                                                 "Scapula.r", *_CART_R("sixth", "seventh")], 1.33),  # (the arm bone's
    # head and the two cartilages beside its low end: the thin slip as tall as its cell allows)
    "minor": (0.7, pt(PECMIN, [0.5, 0.5, 0.5]), [*HAND, *_LEFT, *SPINE_T, *STERNUM,
                                                  *_R("third", "fourth", "fifth"), *_CART_R()], 1.36),
}
for _n, (_z, _p, _hide, _cut) in CELLS.items():
    _parts = set(SHOWS[_n]["parts"])
    SHOWS[_n].update(chart_t=CELL_T, chart_cam={"zoom": _z, "focus": _p},
                     swap={"at": CELL_T - 1.0, "hide": [h for h in _hide if h in _parts], "clip": {HUM: _cut}})
FLASH_FRAME = {"upper": (1.0, 0.03), "middle": (1.25, 0.06), "lower": (1.4, 0.06), "minor": (0.65, 0.11), "all3": (1.4, 0.06)}  # (lower: the
# first ribs ran under the two-row title, round 5)
FLASH_WINDOW = {"upper": [0.8, 1.7], "middle": [0.0, 0.9], "lower": [0.6, 1.6], "minor": [1.3, 2.3], "all3": [0.0, 0.6]}  # (each while the arm is up or bent:
# hanging, the forearm ran under the hook subtitle, round 4; all 3 left out of the hook for that reason, the pec minor
# close, its arm off the left edge)
for _n, (_z, _f) in FLASH_FRAME.items():
    SHOWS[_n].update(flash_zoom=_z, flash_drop=_f, flash_window=FLASH_WINDOW[_n])
# v2 (the main tab's Dec 30 review: still from 26.1 to 33.7 s): the lower step's camera eases out a little through "The
# lowest part starts over the top of your abs" and back in through "Most anatomy books" (wider than the checked
# framing, never closer: a push-in lifted the chest under the tag, round 3)
SHOWS["lower"]["steady_cam"]["push"] = [{"t": ["L2", "L2+3.5"], "zoom": round(CAMS["lower"][0] * 1.1, 3)},
                                        {"t": ["L3", "L3+2.4"]}]

# ---------------------------------------------------------------------------------------------------- the words
PH = {"clav": "[clavicular](klæˈvɪkjʊlɚ)", "stern": "[sternocostal](stˌɜːnoʊkˈɑːstəl)",
      "pec": "[pec](pˈɛk)"}
LINES = {
    "upper": [f"{nth(1)}, put a hand on your upper chest, and lift that arm forward.",
              f"That's the upper part, the {PH['clav']} head.", "It helps lift your arm forward."],
    "middle": [f"{nth(2)}, raise your arm, then press your hand down on a table.",
               f"That's the middle part, the {PH['stern']} head.",
               "It pulls a raised arm back down.", "So two parts of one muscle do opposite jobs."],
    "lower": [f"{nth(3)}, press your palms together in front of your belly.",
              "The lowest part starts over the top of your abs. Some people don't have it.",
              "Most anatomy books don't give it a job of its own.", "All 3 parts pull your arm in, and turn it in."],
    "all3": ["All 3 together: upper, middle, lower.", "Now look under them."],
    "minor": ["Underneath: roll your shoulder forward.", f"That's your {PH['pec']} minor.",
              "It moves your shoulder blade. It doesn't even attach to your arm bone."],
}
CHART = {  # (chart_lead, as 181-187): the part big in amber, its job, where it is; the part red in each cell
    "upper": ["1/3 UPPER CHEST", "UPPER CHEST", "Lifts your arm forward", "Clavicular head (collarbone)"],
    "middle": ["2/3 MIDDLE CHEST", "MIDDLE CHEST", "Pulls a raised arm down", "Sternocostal head (breastbone)"],
    "lower": ["3/3 LOWER CHEST", "LOWER CHEST", "Helps pull your arm in", "Abdominal part (over your abs)"],
    "all3": ["ALL 3 TOGETHER", "ALL 3", "Pull your arm in"],  # ("no_cell": not in the grid)
    "minor": ["UNDERNEATH: PEC MINOR", "PEC MINOR", "Rolls your shoulder forward", "Under the major"],
}
PLACES = {k: [[150, 410], 1] for k in SHOWS}
WHY = ("Kenhub, pectoralis major: three parts (clavicular, sternocostal, abdominal, the smallest from the anterior layer "
       "of the rectus sheath); acting independently the clavicular part flexes the extended arm up to 90 degrees and the "
       "sternocostal part extends the flexed arm by pulling it downwards; as a whole it adducts and internally rotates the "
       "arm. Elsevier anatomy resource: the abdominal part arises from the external oblique aponeurosis and may be "
       "absent; arm extension via the sternocostal head. TeachMeAnatomy, the pectoral region: the pectoralis minor lies "
       "deep to the pectoralis major, runs from ribs 3-5 to the coracoid process of the scapula and draws the scapula "
       "anteroinferiorly against the thoracic wall. OpenStax A&P 2e 11.5: the pectoralis minor depresses the scapula.")
SOURCES = ["https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs",
           "https://www.kenhub.com/en/library/anatomy/major-pectoralis-muscle",
           "https://www.kenhub.com/en/library/anatomy/pectoralis-minor-muscle",
           "https://teachmeanatomy.info/upper-limb/muscles/pectoral-region/",
           "https://www.elsevier.com/resources/anatomy/muscular-system/muscles-of-upper-limb/pectoralis-major-muscle/18194"]
SEND = "Send this to the friend whose whole personality is bench press 🏋️"
ITEM = {
    "id": "fmt-types-189", "scene": "parts",
    "for": "A&P, nursing, PT and kinesiology students (and anyone who trains chest): the pectoralis major's three parts "
           "by what each one does, each move done sitting while that part lights up and pulls the arm bone, then the "
           "hidden pectoralis minor under them. fmt-types-148 went through the shoulder's moves and 174 the blade's; the "
           "closing grid is the save sheet.",
    "title": "The 3 parts of your chest muscle, what each one does, and the 4th muscle hidden under them",
    "question": "Which part could you feel the most?",
    "hook": "Your chest muscle has 3 parts. Two do opposite jobs. Try each one.",  # (the main tab's pick, Dec 30: 3
    # caption rows; their first line ran to 4, blind check TRUE)
    "hook_title": "TRY THE 3 PARTS OF YOUR CHEST", "hook_title_rows": 2,
    "hook_speed": 1.22,  # (4.5 s at 1.1: the first try-it starts by about 4 s, the main tab's rule)
    "intro": "Here are the 3 parts of your chest muscle.", "skip_intro": True,
    "flash": ["middle", "upper", "lower", "all3"], "flash_close": True, "hook_cuts": True,  # (the big red middle first;
    # the hidden one last, rolling forward)
    "flash_mystery": ["middle", "upper", "lower"], "caption_phrases": True,
    "hook_marks": False,
    "chart_lead": True, "chart_lead_fit": True, "chart_lead_even": True, "chart_low_centred": True,
    "chart_lead_rank": [6, 10], "chart_rows": [2, 2],
    "hook_caption_y": 1470, "caption_y": 1470,
    "tags_off_model": True, "no_leaders": True, "grid_title_clear_mark": True,
    "types": [{**t, **({"tail": {"all3": 0.25, "minor": 0.7}[t["name"]]} if t["name"] in ("all3", "minor") else {})}
              for t in types_of(CHART, LINES, SHOWS, PLACES)],
    "outro": [SEND.rsplit(" ", 1)[0] + "."],
    "grid_title": "YOUR CHEST MUSCLES", "why": WHY,
    "hashtags": ["#anatomy", "#anatomyandphysiology", "#chestday", "#physicaltherapy", "#nursingstudent"],
    "sources": SOURCES, "credit": CREDIT,
    "send": SEND, "music": "lofi-3",
    "caption_first": "Your chest muscle has 3 parts. Two do opposite jobs. Try each one 💪",
    "caption_second": "The clavicular head lifts your arm forward, the sternocostal head pulls a raised arm back down, and "
                      "all 3 parts pull your arm in. The pec minor underneath moves your shoulder blade. From OpenStax "
                      "A&P 11.5, Kenhub, TeachMeAnatomy and Elsevier.",
    "quick_cuts": True,
    **TAIL, "speed": 1.15, "line_gap": 0.2, "outro_seconds": 0.0, "end_seconds": 2.4}  # (46-50 s, the coordinator's rule for chest and
# back, Dec 30: at 1.1 it ran 54.7 s; the lower's no-job line is a required beat, the main tab's, so the pauses went)

if __name__ == "__main__":
    path = BANK / "chest_moves.json"
    path.write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {ITEM['id']} {ITEM['title']}")
