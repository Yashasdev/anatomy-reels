"""Writes two movement videos of the "Never Mix Them Up Again" study series into banks/types/: direct sequels of the
channel's best study video, "8 body movement terms, shown on real bones" (fmt-types-08). Same mold as
scripts/study_b_bank.py (the confusing pair as the big title from frame 0, each term on the 3D body with a memory
trick and the exam trap, the closing chart as a study sheet), and every term is shown moving.

    python scripts/value_b_bank.py

fmt-types-86 (#31): protraction vs retraction, the 6 moves of the shoulder blade (model "neck": the right girdle,
    first rib, breastbone top and upper back vertebrae).
fmt-types-87 (#32): internal vs external rotation (model "neck").

How the moves are made. A "moves" group can only turn and slide about one pivot, and groups don't nest, but a shoulder
blade rides the end of the collarbone and the arm bone rides the blade. So each bone's path is worked out here as a
chain (girdle() below) and written as closely spaced keys (20 a second), each key the bone's whole pose: its turn in
the group's own axes and the slide of its pivot. The scene eases between neighbouring keys, which at this spacing is
the same curve.

Points were read from the atlas meshes (Blender, Dec 10, under the studio lock), in body coordinates: x more negative
toward the right side, y more negative toward the front, z up. SC: the collarbone's inner end at the breastbone. AC:
its outer end at the tip of the shoulder. GH: the centre of the arm bone's ball. N: the way the blade's flat face
points (back and out), so a turn about N is the blade turning in its own plane.
"""
import json
import math
import re
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study_b_bank import PH, study  # noqa: E402
from study_e_bank import pair_title  # noqa: E402
from writer_bank import BANK, pt, ty  # noqa: E402

PH.update({32: "θˈɜːɾi tˈuː", 33: "θˈɜːɾi θɹˈiː"})
HZ = 20  # keys a second while a bone is moving
X, Y, Z = np.eye(3)


# --- rigid motion ---------------------------------------------------------------------------------------------
def rot(axis, deg):
    a = np.asarray(axis, float)
    a = a / np.linalg.norm(a)
    t = math.radians(deg)
    k = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(t) * k + (1 - math.cos(t)) * k @ k


def about(p, r, shift=(0, 0, 0)):
    """x -> p + shift + r (x - p), as a 4x4."""
    m = np.eye(4)
    m[:3, :3] = r
    m[:3, 3] = np.asarray(p) + np.asarray(shift) - r @ np.asarray(p)
    return m


def at(m, p):
    return m[:3, :3] @ np.asarray(p) + m[:3, 3]


def mirror(m):
    """The same motion on the left side."""
    s = np.diag([-1.0, 1, 1, 1])
    return s @ m @ s


def euler(r, prev=None):
    """Degrees (a, b, c) with Rz(c) Ry(b) Rx(a) = r (the scene's Euler XYZ), continuous with the key before."""
    assert abs(r[2, 0]) < 0.985, "too close to gimbal lock: give this move its own axes"
    e = [math.degrees(v) for v in (math.atan2(r[2, 1], r[2, 2]), -math.asin(r[2, 0]), math.atan2(r[1, 0], r[0, 0]))]
    return e if prev is None else [v + 360 * round((p - v) / 360) for v, p in zip(e, prev)]


def smooth(t):
    t = min(1.0, max(0.0, t))
    return t * t * (3 - 2 * t)


def times(stops):
    """Key times for stops [(t, pose)]: both ends of every stretch, and HZ a second inside the ones that move."""
    out = [stops[0][0]]
    for (t0, a), (t1, b) in zip(stops, stops[1:]):
        n = max(1, round((t1 - t0) * HZ)) if a != b else 1
        out += [t0 + (t1 - t0) * (i + 1) / n for i in range(n)]
    return out


def blend(stops, t):
    """The pose (a dict of numbers) at time t: eased from one stop to the next."""
    if t <= stops[0][0]:
        return stops[0][1]
    for (t0, a), (t1, b) in zip(stops, stops[1:]):
        if t <= t1:
            f = smooth((t - t0) / (t1 - t0))
            return {k: a.get(k, 0.0) + (b.get(k, 0.0) - a.get(k, 0.0)) * f for k in set(a) | set(b)}
    return stops[-1][1]


def keys_for(motion, stops, pivot, frame=None):
    """Scene keys [t, rx, ry, rz, tx, ty, tz] for a bone whose pose at time t is the 4x4 motion(blend(stops, t)),
    turning about `pivot` in the axes `frame` (columns x, y, z; default the body's)."""
    f = np.eye(3) if frame is None else frame
    out, prev = [], None
    for t in times(stops):
        m = motion(blend(stops, t))
        prev = euler(f.T @ m[:3, :3] @ f, prev)
        slide = f.T @ (at(m, pivot) - np.asarray(pivot))
        out.append([round(t, 3)] + [round(v, 2) for v in prev] + [round(float(v), 4) for v in slide])
    return out


def xyz(p):
    return {"xyz": [round(float(v), 4) for v in p]}


def frame_of(x, z):
    """A move's own axes: x along `x`, z as near `z` as a square frame allows (what the scene's axes() builds)."""
    x = np.asarray(x, float) / np.linalg.norm(x)
    y = np.cross(z, x)
    y = y / np.linalg.norm(y)
    return np.column_stack([x, y, np.cross(x, y)])


def axes_json(pivot, f):
    p = np.asarray(pivot)
    return {"x": [xyz(p), xyz(p + f[:, 0])], "z": [xyz(p), xyz(p + f[:, 2])]}


def move(parts, motion, pivot, stops, stops2=None, frame=None):
    mv = {"parts": parts, "pivot": xyz(pivot), "keys": keys_for(motion, stops, pivot, frame)}
    if frame is not None:
        mv["axes"] = axes_json(pivot, frame)
    if stops2:
        mv["keys2"] = keys_for(motion, stops2, pivot, frame)
    return mv


# --- the shoulder girdle (fmt-types-86) -------------------------------------------------------------------------
SC, AC = np.array([-0.0167, -0.0347, 1.4011]), np.array([-0.1496, 0.0357, 1.4172])
GH = np.array([-0.168, 0.0228, 1.3836])
N = np.array([-0.6178, 0.7705, 0.1568])
BLADE_MID = np.array([-0.105, 0.08, 1.36])  # the middle of the blade, just under its spine: it turns about here
ARM_FRAME = frame_of(N, Z)                  # the arm bone lifts about N, so that's its x: no gimbal lock on the way up


def girdle(p):
    """The right collarbone, shoulder blade and arm bone for a pose {"elev", "prot", "up", "arm"} (degrees). elev:
    the collarbone's outer end rises (it turns at the breastbone) and the blade rides up with it, staying upright.
    prot: the outer end swings forward and the blade follows the ribs round (it turns 0.6 of the way with it).
    up: the blade turns in its own plane about its middle, socket up; the collarbone then aims at the blade's tip,
    and the blade is nudged (under 11 mm) so the two stay joined. arm: the arm bone lifts in the blade's plane."""
    elev, prot, up, arm = (p.get(k, 0.0) for k in ("elev", "prot", "up", "arm"))
    c1 = about(SC, rot(Z, prot) @ rot(Y, elev))
    a1 = at(c1, AC)
    follow = rot(Z, prot * 0.6)
    s1 = about(AC, follow, a1 - AC)
    s2 = about(at(s1, BLADE_MID), rot(follow @ N, up)) @ s1
    a2 = at(s2, AC)
    reach = np.linalg.norm(AC - SC)
    u, d = (a1 - SC) / reach, (a2 - SC) / np.linalg.norm(a2 - SC)
    axis = np.cross(u, d)
    turn = math.degrees(math.atan2(np.linalg.norm(axis), u @ d))
    clav = about(SC, rot(axis, turn)) @ c1 if turn > 1e-6 else c1
    nudge = np.eye(4)
    nudge[:3, 3] = SC + reach * d - a2
    blade = nudge @ s2
    return {"clav": clav, "blade": blade, "arm": blade @ about(GH, rot(N, arm))}


def girdle_moves(stops, stops2=None, left=False, arm_parts=("Humerus",), blade_parts=("Scapula",)):
    """The moves for the shoulder girdle following pose stops [(t, pose)] (and stops2 from a pair's second line);
    the left side mirrors the right when `left`."""
    out = []
    for side, flip in ((".r", False), (".l", True)) if left else ((".r", False),):
        for bone, parts, pivot, frame in (("clav", ("Clavicle",), SC, None), ("blade", blade_parts, AC, None),
                                          ("arm", arm_parts, GH, ARM_FRAME)):
            def motion(p, bone=bone):
                m = girdle(p)[bone]
                return mirror(m) if flip else m
            piv = pivot * [-1, 1, 1] if flip else pivot
            fr = None if frame is None else (np.diag([-1.0, 1, 1]) @ frame @ np.diag([-1.0, 1, 1]) if flip else frame)
            out.append(move([n + side for n in parts], motion, piv, stops, stops2, fr))
    return out


REST = {}
# the "neck" model has the right girdle, the first rib, the breastbone's top and the upper back vertebrae (no left
# side, no lower ribs), so every shot is the right side only
TORSO = (["Scapula.r", "Clavicle.r", "Humerus.r", "First rib.r", "Manubrium of sternum", "Atlas (C1)", "Axis (C2)"]
         + [f"Vertebra C{i}" for i in range(3, 8)] + [f"Vertebra T{i}" for i in range(1, 7)])
TORSO_BOX = [[-0.2, 0.0, 1.1], [0.04, 0.13, 1.6]]
OVER_BOX = [[-0.26, 0.0, 1.1], [0.04, 0.13, 1.78]]  # room above for the raised arm
BLADES = ["Scapula.r"]


def torso(moves, orient, focus, zoom, chart_t, lit=BLADES, pin=(0.45, 1.0, 0.45), box=TORSO_BOX, **extra):
    """The rib cage, spine, collarbones, shoulder blades and arm bones, the blades lit; seen from behind by default."""
    return {"model": "neck", "parts": TORSO, "orient": list(orient), "frame": box, "moves": moves, "lit": list(lit),
            "pin": pt("Scapula.r", list(pin)), "focus": xyz(focus), "zoom": zoom, "chart_t": chart_t, **extra}


BACK = (0, 0, 180)
# one clean there-and-back per term, timed to the lines (seconds after the type's event; see the plan-length check)
UP, DOWN = {"elev": 18}, {"elev": -9}
ELEVATION = torso(girdle_moves([(0, REST), (1.1, UP), (2.5, UP), (3.6, REST)],
                               [(0, REST), (1.0, DOWN), (2.0, DOWN), (3.0, REST)]),
                  BACK, (-0.1, 0.08, 1.39), 0.55, 1.8, flash_window=[0.0, 1.1])
FWD, BACKWARD = {"prot": 24}, {"prot": -15}
PROTRACTION = torso(girdle_moves([(0, REST), (0.4, REST), (1.6, FWD), (3.0, FWD), (4.1, REST), (4.5, REST),
                                  (5.2, FWD), (6.0, FWD), (6.9, REST)]),
                    (-8, 0, 128), (-0.12, 0.05, 1.37), 0.55, 2.3, flash_window=[0.4, 1.6])
# back to the spine twice (the squeeze, the pencil), then the trap's two names: forward (abduction), back (adduction)
RETRACTION = torso(girdle_moves([(0, REST), (0.2, REST), (1.3, BACKWARD), (2.2, BACKWARD), (3.1, REST), (3.3, REST),
                                 (4.3, BACKWARD), (5.0, BACKWARD), (5.8, REST), (6.4, REST), (7.4, FWD), (8.4, FWD),
                                 (9.3, REST), (9.5, REST), (10.4, BACKWARD), (11.2, BACKWARD), (12.0, REST)]),
                   BACK, (-0.06, 0.09, 1.36), 0.55, 1.7)
TIPPED = {"up": 45, "arm": 55}
UPWARD = torso(girdle_moves([(0, REST), (0.2, REST), (1.7, TIPPED)], [(0, TIPPED), (1.4, REST)]),
               (0, 0, 172), (-0.17, 0.06, 1.42), 0.62, 2.4, lit=["Scapula.r"], flash_window=[0.2, 1.7])
# the trap, cause then effect: the arm lifts at the ball and socket alone and stops short (about 120 degrees, all
# that joint gives); then the blade turns up 60 degrees under it and the arm finishes the reach
STUCK, FULL = {"arm": 108}, {"up": 60, "arm": 108}
OVERHEAD = torso(girdle_moves([(0, REST), (0.8, REST), (2.4, STUCK), (5.6, STUCK), (7.2, FULL)]),
                 (0, 0, 172), (-0.15, 0.06, 1.47), 0.8, 8.2, lit=["Scapula.r"], box=OVER_BOX,
                 flash_window=[5.6, 7.2])

# the trapezius (model "neck": the right girdle, the neck and upper back vertebrae and the muscle's three parts).
# Each part is hooked between the spine (still) and the blade's group, so it shortens as the blade moves its way:
# up for the upper fibers, back for the middle, down for the lower.
TRAPS = [f"{w} trapezius muscle.r" for w in ("Upper", "Middle", "Lower")]
NECK = TORSO + TRAPS
TRAP_JOBS = [(0, REST), (2.8, REST), (3.5, UP), (3.9, UP), (4.4, REST), (5.1, BACKWARD), (5.4, BACKWARD), (5.9, REST),
             (6.5, DOWN), (6.9, DOWN), (7.4, REST)]
TRAPEZIUS = {"model": "neck", "parts": NECK, "orient": [0, 0, 180], "frame": [[-0.2, 0.0, 1.1], [0.04, 0.13, 1.6]],
             "moves": girdle_moves(TRAP_JOBS),
             "spans": [{"part": TRAPS[0], "from": {"xyz": [0.0, 0.085, 1.56]}, "to": {"xyz": [-0.125, 0.02, 1.42], "group": 2}},
                       {"part": TRAPS[1], "from": {"xyz": [0.0, 0.1, 1.41]}, "to": {"xyz": [-0.16, 0.05, 1.4], "group": 2}},
                       {"part": TRAPS[2], "from": {"xyz": [0.0, 0.12, 1.15]}, "to": {"xyz": [-0.1, 0.09, 1.39], "group": 2}}],
             "lit": TRAPS, "pin": pt(TRAPS[1], [0.5, 1.0, 0.5]), "focus": xyz((-0.07, 0.1, 1.38)), "zoom": 0.8,
             "chart_t": 0.0}

WHY = ("The scapula (shoulder blade) glides over the back of the rib cage. Six common scapular movements come in three pairs. "
       "Elevation moves it up and depression moves it down. Protraction moves it forward and outward around the thorax, away "
       "from the spine (also called scapular abduction); retraction moves it back toward the spine (also called scapular "
       "adduction). Upward rotation (OpenStax: superior rotation) turns the glenoid cavity (the socket) to tilt upward as the "
       "inferior angle swings outward; downward rotation (inferior rotation) is the reverse. Raising the arm overhead takes "
       "about 120 degrees at the glenohumeral joint plus about 60 degrees of upward rotation of the scapula (roughly a 2:1 "
       "average ratio, which varies with the movement). The trapezius elevates (upper fibers), retracts (middle fibers) and depresses (lower fibers) the "
       "scapula; the upper and lower fibers also help rotate it upward, along with serratus anterior.")
WHO = "A&P, nursing, PT and kinesiology students before a practical, and lifters who hear 'retract your shoulder blades'. They send it to their lab partner before the practical (help: the six scapula moves are a classic exam list, each with a trick and the trap), and the closing chart is a study sheet worth saving."
PRO = "[Protraction](pɹoʊtɹˈækʃən)"

ITEMS = [
    pair_title(study(
        "fmt-types-86", "scapula_moves", 31, "Protraction", "Retraction",
        f"{PRO} versus retraction. You'll never mix them up again.",
        "Protraction vs retraction: 6 shoulder blade moves you'll never mix up again",
        "6 shoulder blade moves, in 3 pairs.", [
            {**ty("elevation", "ELEVATION", ["Elevation", "up; depression down"], "none",
                  ["Elevation. Think elevator: your shoulder blade slides up, like a shrug.",
                   "Depression slides it back down, away from your ears."], ELEVATION), "label2": "DEPRESSION"},
            ty("protraction", "PROTRACTION", ["Protraction", "forward: a punch"], "none",
               [f"{PRO}. Pro means forward: it slides forward around your ribs,",
                "like throwing a punch, or a long reach."], PROTRACTION),
            ty("retraction", "RETRACTION", ["Retraction", "back: a squeeze"], "none",
               ["Retraction squeezes it back toward your spine,",
                "like pinching a pencil between your shoulder blades.",
                 "Exam trap: protraction is also called scapular abduction.",
                "Retraction is scapular adduction."],
               RETRACTION),
            {**ty("upward", "UPWARD ROTATION", ["Upward rotation", "socket tips up"], "none",
                  ["Upward rotation tips the socket up, as the bottom corner swings out.",
                   "Downward rotation tips it back down."], UPWARD), "label2": "DOWNWARD"},
            ty("overhead", "OVERHEAD", ["Arm overhead", "blade must rotate up"], "none",
               ["Overhead. Exam trap: the ball and socket alone can't raise your arm all the way.",
                "Your shoulder blade has to rotate upward to finish the reach."], OVERHEAD),
            ty("trapezius", "TRAPEZIUS", ["Trapezius", "up, back and down"], "none",
               ["Trapezius. One muscle, three jobs.",
                "Upper fibers elevate, middle fibers retract, and lower fibers depress."], TRAPEZIUS),
        ], ["protraction", "elevation", "upward", "overhead"], "Which one did you have backwards?",
        WHY,
        ["https://openstax.org/books/anatomy-and-physiology-2e/pages/9-5-types-of-body-movements"],
        "lofi-2",
        WHO, value=True, line_gap=0.32, flash_close=True), "PROTRACTION VS RETRACTION"),
]


def compact(text):
    """Each list of numbers on one line (the keys run to hundreds of rows)."""
    return re.sub(r"\[\s+(-?[\d.e-]+(?:,\s+-?[\d.e-]+)*)\s+\]",
                  lambda m: "[" + re.sub(r"\s+", " ", m.group(1)) + "]", text)


if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
