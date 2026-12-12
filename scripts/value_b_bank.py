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
from study_b_bank import HAND, PH, study  # noqa: E402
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


# --- fmt-types-87: internal vs external rotation (models "forearm" and "thigh") ----------------------------------------
# A long-axis turn is the same few lines for the arm bone and the thigh bone: the bone spins about the line from the
# centre of its ball (the shoulder or the hip) to the middle of its far end (the elbow or the knee), which is nearly
# straight up and down. About that line (z, pointing up) a positive turn carries the front of a RIGHT bone toward
# the midline, which is +x: the right-hand rule takes the front (-y) to +x. That is internal (medial) rotation, and
# a negative turn is external (lateral). A bent elbow or knee is a second turn about the body's own left-right
# line (-90 at the elbow, so the forearm points to the front, +90 at the knee, so the shin points to the back),
# and the turn of the long bone carries it round. Each key is the bone's whole pose, so the forearm and shin stay
# joined to the bone above.
# Read from the atlas meshes (Blender, Dec 10, under the studio lock), body coordinates. "arm" (model "forearm", which has
# the whole right arm bone, both forearm bones and the hand): top = the centre of the sphere fitted to the arm bone's
# ball; low = the middle of its far end (the condyles), which is where the elbow bends. "leg" (model "thigh"): the same
# for the thigh bone (the hip's ball, the knee's condyles).
LIMBS = {"arm": {"top": [-0.1675, 0.027, 1.3826], "low": [-0.2212, 0.0353, 1.1]},
         "leg": {"top": [-0.0844, 0.0052, 0.8585], "low": [-0.0756, 0.0328, 0.443]}}


def ramp(t, a, b):
    return smooth((t - a) / (b - a))


def track(t, pts):
    """A value that eases from one (time, value) point to the next, resting on each."""
    if t <= pts[0][0]:
        return pts[0][1]
    for (t0, a), (t1, b) in zip(pts, pts[1:]):
        if t <= t1:
            return a + (b - a) * smooth((t - t0) / (t1 - t0))
    return pts[-1][1]


def keys_t(motion_t, end, pivot, frame, step=1 / HZ):
    """Scene keys for a bone whose pose at time t is the 4x4 motion_t(t), every 1/HZ second from 0 to `end`."""
    out, prev = [], None
    for t in sorted({round(i * step, 3) for i in range(int(end / step) + 1)} | {round(end, 3)}):
        m = motion_t(t)
        prev = euler(frame.T @ m[:3, :3] @ frame, prev)
        slide = frame.T @ (at(m, pivot) - np.asarray(pivot))
        out.append([t] + [round(v, 2) for v in prev] + [round(float(v), 4) for v in slide])
    return out


def limb(name):
    """A limb's ball centre, far-end centre, turn axis (up) and its own frame: x across the body, z up the bone."""
    top, low = np.array(LIMBS[name]["top"]), np.array(LIMBS[name]["low"])
    z = (top - low) / np.linalg.norm(top - low)
    x = X - (X @ z) * z
    return top, low, z, frame_of(x / np.linalg.norm(x), z)


def long_axis_moves(name, groups, end, spin, flex=None):
    """Moves for a limb turning about its long bone. `groups`: [(parts, where)], where "top" (turns about the ball)
    or "far" (turns about the far end, bent by flex(t) degrees about x first: -flex, so the forearm swings to the
    front). spin(t): degrees of turn (positive is internal)."""
    top, low, z, f = limb(name)
    out = []
    for parts, where in groups:
        pivot = top if where == "top" else low

        def motion_t(t, where=where, pivot=pivot):
            s = rot(z, spin(t))
            if where == "far":
                s = s @ rot(f[:, 0], -flex(t))
            return about(pivot, s)
        out.append({"parts": parts, "pivot": xyz(pivot), "axes": axes_json(pivot, f),
                    "keys": keys_t(motion_t, end, pivot, f)})
    return out


FOREARM_BONES = HAND  # the two forearm bones and every hand bone: they bend and turn as one
RIGHT_ARM = ["Humerus.r"] + HAND
RIGHT_LEG = ["Hip bone.r", "Femur.r", "Tibia.r", "Fibula.r", "Patella.r"]
LEG_BONES = ["Femur.r", "Tibia.r", "Fibula.r", "Patella.r"]


def arm_moves(spin, flex, end):
    """The right arm bone turning about its long axis, with the forearm hinged at the elbow bent by flex(t) degrees."""
    return long_axis_moves("arm", [(["Humerus.r"], "top"), (FOREARM_BONES, "far")], end, spin, flex)


def straight_leg_moves(spin, end):
    return long_axis_moves("leg", [(LEG_BONES, "top")], end, spin)


def seated_leg_moves(spin, hipflex, kneeflex, end):
    """Hip bent forward by hipflex(t) degrees, knee bent by kneeflex(t), the thigh bone turning by spin(t). The thigh
    bone turns about its own long axis first, then the whole leg swings forward at the hip; the shin and kneecap
    ride the thigh bone and bend at the knee (the kneecap half as far)."""
    top, low, z, f = limb("leg")
    out = []
    for parts, share in ((["Femur.r"], None), (["Tibia.r", "Fibula.r"], 1.0), (["Patella.r"], 0.5)):
        pivot = top if share is None else low

        def motion_t(t, share=share):
            m = about(top, rot(f[:, 0], -hipflex(t)) @ rot(z, spin(t)))
            if share:
                m = m @ about(low, rot(f[:, 0], share * kneeflex(t)))
            return m
        out.append({"parts": parts, "pivot": xyz(pivot), "axes": axes_json(pivot, f),
                    "keys": keys_t(motion_t, end, pivot, f)})
    return out


def circumduction(t0, t1, tilt):
    """Arm tilting out by `tilt` degrees and drawing one full circle (no spin about its own axis) between t0 and t1."""
    top, low, z, f = limb("arm")

    def motion_t(t):
        a = tilt * ramp(t, t0, t0 + 0.5) * (1 - ramp(t, t1 - 0.5, t1))
        phi = 360 * min(1.0, max(0.0, (t - t0) / (t1 - t0)))
        return about(top, rot(Z, phi) @ rot(X, -a) @ rot(Z, -phi))
    return motion_t


LEG_BOX = [[-0.2, -0.07, 0.05], [0.02, 0.12, 1.02]]
ARM_BOX = [[-0.52, -0.3, 0.6], [0.14, 0.35, 1.45]]
SHOULDER_BOX = [[-0.5, -0.3, 1.0], [0.08, 0.1, 1.45]]
HIP_BOX = [[-0.32, -0.5, 0.45], [0.14, 0.1, 1.02]]
SHOULDER_VIEW, HIP_VIEW = (40, 0, 0), (25, 0, 20)


def arm_moves(spin, flex, end):
    """The right arm bone turning about its long axis, with the forearm hinged at the elbow bent by flex(t) degrees."""
    return long_axis_moves("arm", [(["Humerus.r"], "top"), (FOREARM_BONES, "far")], end, spin, flex)


def straight_arm_moves(spin, end):
    """Arm hanging straight: the arm bone and the forearm turn together about the long axis."""
    return long_axis_moves("arm", [(RIGHT_ARM, "top")], end, spin)


def straight_leg_moves(spin, end):
    return long_axis_moves("leg", [(LEG_BONES, "top")], end, spin)


def seated_leg_moves(spin, hipflex, kneeflex, end):
    """Hip bent forward by hipflex(t) degrees, knee bent by kneeflex(t), the thigh bone turning by spin(t). The thigh
    bone turns about its own long axis first, then the whole leg swings forward at the hip; the shin and kneecap
    ride the thigh bone and bend at the knee (the kneecap half as far)."""
    top, low, z, f = limb("leg")
    out = []
    for parts, share in ((["Femur.r"], None), (["Tibia.r", "Fibula.r"], 1.0), (["Patella.r"], 0.5)):
        pivot = top if share is None else low

        def motion_t(t, share=share):
            m = about(top, rot(f[:, 0], -hipflex(t)) @ rot(z, spin(t)))
            if share:
                m = m @ about(low, rot(f[:, 0], share * kneeflex(t)))
            return m
        out.append({"parts": parts, "pivot": xyz(pivot), "axes": axes_json(pivot, f),
                    "keys": keys_t(motion_t, end, pivot, f)})
    return out


def circumduction(t0, t1, tilt):
    """Arm tilting out by `tilt` degrees and drawing one full circle (no spin about its own axis) between t0 and t1."""
    top, low, z, f = limb("arm")

    def motion_t(t):
        a = tilt * ramp(t, t0, t0 + 0.5) * (1 - ramp(t, t1 - 0.5, t1))
        phi = 360 * min(1.0, max(0.0, (t - t0) / (t1 - t0)))
        return about(top, rot(Z, phi) @ rot(X, -a) @ rot(Z, -phi))
    return motion_t


WHY = ("The scapula (shoulder blade) glides over the back of the rib cage. Six common scapular movements come in three pairs. "
       "Elevation moves it up and depression moves it down. Protraction moves it forward and outward around the thorax, away "
       "from the spine (also called scapular abduction); retraction moves it back toward the spine (also called scapular "
       "adduction). Upward rotation (OpenStax: superior rotation) turns the glenoid cavity (the socket) to tilt upward as the "
       "inferior angle swings outward; downward rotation (inferior rotation) is the reverse. Raising the arm overhead takes "
       "about 120 degrees at the glenohumeral joint plus about 60 degrees of upward rotation of the scapula (roughly a 2:1 "
       "average ratio, which varies with the movement). The trapezius elevates (upper fibers), retracts (middle fibers) and depresses (lower fibers) the "
       "scapula; the upper and lower fibers also help rotate it upward, along with serratus anterior.")
WHO = "A&P, nursing, PT and kinesiology students before a practical, and lifters who hear 'retract your shoulder blades'. They send it to their lab partner before the practical (help: the six scapula moves are a classic exam list, each with a trick and the trap), and the closing chart is a study sheet worth saving."
ROT_WHY = ("Internal (medial) rotation turns the anterior surface of a limb toward the midline of the body; external (lateral) "
           "rotation turns it away from the midline. With the upper arm at the side and the elbow bent to 90 degrees, internal rotation at the shoulder "
           "brings the hand toward the abdomen and external rotation takes it away from the body. At the hip, with the "
           "hip and knee bent to 90 degrees, internal rotation of the thigh swings the foot outward and external rotation swings it inward. "
           "Rotation is movement about a bone's own long axis; circumduction is circular movement of the distal end of "
           "a limb (the limb sweeps a cone). Pronation (with the elbow bent, turning the palm down) happens at the radioulnar joints, where "
           "the radius crosses over the ulna, not at the shoulder.")
ROT_WHO = ("PT, kinesiology, A&P and nursing students before a practical. They send it to the lab partner who always gets "
           "hip rotation backwards (help: the foot-swings-out trap and the front-of-the-bone trick settle it), and the "
           "closing chart is a study sheet worth saving.")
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


# --- the six shots of fmt-types-87 --------------------------------------------------------------------------------
def shot(model, parts, moves, orient, box, lit, pin, focus, zoom, chart_t, **extra):
    return {"model": model, "parts": parts, "orient": list(orient), "frame": box, "moves": moves, "lit": lit,
            "pin": pin, **({"focus": focus} if focus else {}), "zoom": zoom, "chart_t": chart_t, **extra}


# --- fmt-types-87 v2 (Dec 12): the same six moves on the WHOLE SKELETON (model "skeleton"), so the kneecap, the toes
# and the palm visibly turn in or out against the body: the midline (breastbone, spine, sacrum, the other leg) is
# always on screen. The writer's own check called v1 the weakest of the batch: thin floating bones with nothing to
# point at. The skeleton's pieces share the atlas's body coordinates, so the joint points above still hold.
def mirrored(parts):
    return [n[:-2] + ".l" if n.endswith(".r") else n for n in parts]


SK_HEAD = ["Ethmoid bone", "Frontal bone", "Lacrimal bone.l", "Lacrimal bone.r", "Mandible", "Maxilla.l", "Maxilla.r",
           "Nasal bone.l", "Nasal bone.r", "Occipital bone", "Palatine bone.l", "Palatine bone.r", "Parietal bone.l",
           "Parietal bone.r", "Sphenoid bone", "Temporal bone.l", "Temporal bone.r", "Vomer", "Zygomatic bone.l",
           "Zygomatic bone.r"]
SK_SPINE = (["Atlas (C1)", "Axis (C2)"] + [f"Vertebra C{i}" for i in range(3, 8)] + [f"Vertebra T{i}" for i in range(1, 13)]
            + [f"Vertebra L{i}" for i in range(1, 6)] + ["Sacrum", "Coccyx"])
RIBS = ["First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth", "Tenth", "Eleventh", "Twelfth"]
SK_CHEST = (["Manubrium of sternum", "Body of sternum", "Xiphoid process"]
            + [f"{r} rib.{side}" for r in RIBS for side in "lr"]
            + [f"Costal cartilage of {r.lower()} rib.{side}" for r in RIBS[:10] for side in "lr"])
SK_HIPS = ["Hip bone.r", "Hip bone.l"]
FOOT_R = ["Talus.r", "Calcaneus.r", "Navicular bone.r", "Cuboid bone.r", "Medial cuneiform bone.r",
          "Intermediate cuneiform bone.r", "Lateral cuneiform bone.r"] + [
    f"{w} metatarsal bone.r" for w in ("First", "Second", "Third", "Fourth", "Fifth")] + [
    f"{p} phalanx of {f} finger of foot.r" for f in ("first", "second", "third", "fourth", "fifth")
    for p in ("Proximal", "Middle", "Distal") if not (p == "Middle" and f in ("first", "fifth"))]
SHIN_R = ["Tibia.r", "Fibula.r"] + FOOT_R
LEG_R = ["Femur.r", "Patella.r"] + SHIN_R
ARM_R = ["Humerus.r"] + HAND
UPPER = SK_HEAD + SK_SPINE + SK_CHEST + SK_HIPS + ["Clavicle.r", "Scapula.r", "Clavicle.l", "Scapula.l"] + ARM_R + mirrored(ARM_R)
LOWER = [f"Vertebra L{i}" for i in range(3, 6)] + ["Sacrum", "Coccyx"] + SK_HIPS + LEG_R + mirrored(LEG_R)
UPPER_BOX = [[-0.36, -0.34, 0.86], [0.36, 0.2, 1.76]]  # the head to the hips, with room for a forearm held forward
LOWER_BOX = [[-0.24, -0.2, 0.0], [0.24, 0.14, 1.02]]   # the lower back and hips to the toes
SEAT_BOX = [[-0.26, -0.56, 0.0], [0.24, 0.14, 1.02]]   # the same, with the thigh lifted forward
FRONT, FRONT_R = (0, 0, 0), (0, 0, 22)                 # facing us; turned a little to show the right side
ABOVE = (20, 0, 32)                                    # a little from above and from the right: a forearm held
#                                                        forward sweeps across the belly, not toward the lens


def skel_shot(parts, moves, orient, box, lit, pin, focus, zoom, chart_t, notes=(), **extra):
    s = {"model": "skeleton", "parts": parts, "orient": list(orient), "frame": box, "moves": moves, "lit": list(lit),
         "pin": pin, "focus": focus, "zoom": zoom, "chart_t": chart_t, **extra}
    if notes:
        s["organ"] = {"notes": list(notes)}
    return s


def tag87(text, when, pin, place, color):
    return {"text": text, "when": list(when), "pins": [pin], "place": list(place), "color": list(color)}


IN_C, OUT_C = [255, 220, 120], [120, 200, 255]  # warm for "in", cool for "out", the same in every shot


def build_rotation_shots():
    """The five shots with moving bones. Times are seconds after the type's event, set to its lines (names: lines
    start at -0.1 and 4.0; shoulder -0.1, 3.5, 7.6; hip -0.1, 2.1, 6.1; trick -0.1, 1.9; rotation -0.1, 3.0; pronation
    -0.1, 3.3, 6.0)."""
    # 1. the two names: the right leg turns in (kneecap and toes to the midline), then out
    names_spin = lambda t: track(t, [(0, 0), (0.3, 0), (1.6, 38), (3.8, 38), (5.4, -38), (7.0, -38), (8.0, 0)])
    names = skel_shot(LOWER, long_axis_moves("leg", [(LEG_R, "top")], 8.0, names_spin), FRONT, LOWER_BOX,
                      ["Femur.r", "Patella.r"], pt("Patella.r", [0.5, 0.0, 0.5]), xyz((-0.06, -0.02, 0.5)), 0.95, 0.5,
                      [tag87("KNEECAP: TO THE MIDLINE", ["L1+0.8", "L2"], pt("Patella.r", [0.5, 0.0, 0.5]), [510, 1060], IN_C),
                       tag87("KNEECAP: AWAY", ["L2+0.8", "END"], pt("Patella.r", [0.5, 0.0, 0.5]), [560, 1060], OUT_C)])
    # 2. the shoulder: the elbow bends to 90 at the side, the hand swings in to the belly (internal), then out (external)
    flex = lambda t: track(t, [(0, 0), (0.4, 0), (2.4, 90)])
    sh_spin = lambda t: track(t, [(0, 0), (3.8, 0), (5.0, 40), (7.7, 40), (9.2, -40), (10.0, -40), (10.9, 0)])
    shoulder = skel_shot(UPPER, arm_moves(sh_spin, flex, 10.9), ABOVE, UPPER_BOX, ["Radius.r", "Ulna.r"],
                         pt("Ulna.r", [0.5, 0.5, 0.8]), xyz((-0.12, -0.12, 1.12)), 0.7, 0.5,
                         [tag87("HAND IN: TO YOUR BELLY", ["L2+1.0", "L3"], pt("Third metacarpal bone.r", [0.5, 0.5, 0.5]),
                                [510, 1060], IN_C),
                          tag87("HAND OUT: AWAY FROM YOU", ["L3+1.0", "END"], pt("Third metacarpal bone.r", [0.5, 0.5, 0.5]),
                                [510, 1060], OUT_C)])
    # 3. the hip trap, seated (hip and knee at 90): the thigh bone turns in and the foot swings OUT (held through the
    # trap's line), back, then in again while the line says to watch the thigh bone
    bend = lambda t: track(t, [(0, 0), (0.1, 0), (1.5, 90)])
    hp_spin = lambda t: track(t, [(0, 0), (2.3, 0), (3.5, 35), (5.4, 35), (6.2, 0), (7.0, 0), (8.2, 35), (9.4, 35)])
    hip = skel_shot(LOWER, seated_leg_moves_v2(hp_spin, bend, bend, 9.4), (20, 0, 45), SEAT_BOX, ["Femur.r"],
                    pt("Femur.r", [0.5, 0.5, 0.5]), xyz((-0.08, -0.2, 0.55)), 0.95, 0.5,
                    [tag87("FOOT: OUT", ["L2+0.8", "L3"], pt("Calcaneus.r", [0.5, 0.5, 0.5]), [300, 1060], OUT_C),
                     tag87("THIGH BONE FRONT: IN", ["L3+1.0", "END"], pt("Patella.r", [0.5, 0.0, 0.5]), [560, 1060], IN_C)])
    # 4. the trick: the kneecap is the front of the thigh bone; toward the midline is internal
    tr_spin = lambda t: track(t, [(0, 0), (1.75, 0), (3.0, 38), (4.1, 38)])
    trick = skel_shot(LOWER, long_axis_moves("leg", [(LEG_R, "top")], 4.1, tr_spin), FRONT, LOWER_BOX, ["Patella.r"],
                      pt("Patella.r", [0.5, 0.0, 0.5]), xyz((-0.05, -0.03, 0.47)), 0.8, 0.5,
                      [tag87("MIDLINE", ["L1+1.0", "END"], pt("Hip bone.r", [1.0, 0.0, 0.15]), [700, 520], [235, 235, 235])])
    # 5. rotation (the arm spins in place: watch the palm turn), then circumduction (the hand draws a circle)
    top, low, z, f = limb("arm")
    rc_spin = lambda t: track(t, [(0, 0), (0.2, 0), (0.9, 60), (1.1, 60), (2.0, -60), (2.1, -60), (2.8, 0)])
    circ = circumduction(3.05, 5.9, 30)
    motion = lambda t: about(top, rot(z, rc_spin(t))) if t < 3.0 else circ(t)
    keys = keys_t(motion, 5.95, top, np.eye(3))
    rotcirc = skel_shot(UPPER, [{"parts": ARM_R, "pivot": xyz(top), "keys": keys}], FRONT_R, UPPER_BOX, ["Humerus.r"],
                        pt("Humerus.r", [0.5, 0.5, 0.5]), xyz((-0.12, -0.04, 1.2)), 0.95, 0.5)
    return names, shoulder, hip, trick, rotcirc


def seated_leg_moves_v2(spin, hipflex, kneeflex, end):
    """seated_leg_moves with the foot riding the shin."""
    top, low, z, f = limb("leg")
    out = []
    for parts, share in ((["Femur.r"], None), (SHIN_R, 1.0), (["Patella.r"], 0.5)):
        pivot = top if share is None else low

        def motion_t(t, share=share):
            m = about(top, rot(f[:, 0], -hipflex(t)) @ rot(z, spin(t)))
            if share:
                m = m @ about(low, rot(f[:, 0], share * kneeflex(t)))
            return m
        out.append({"parts": parts, "pivot": xyz(pivot), "axes": axes_json(pivot, f),
                    "keys": keys_t(motion_t, end, pivot, f)})
    return out


def pronation_shot():
    """Elbow bent to 90 at the side (palm up), then the forearm turns palm down and back: the radius crosses the
    ulna, the arm bone stays still. The turn is about the forearm's own axis (from the radius's head to the ulna's
    far end: fmt-types-08's supination axis), carried forward by the bent elbow."""
    top, low, z, f = limb("arm")
    head, far = np.array([-0.2365, 0.0305, 1.0927]), np.array([-0.2481, -0.016, 0.8571])
    axis = (head - far) / np.linalg.norm(head - far)
    flex = lambda t: track(t, [(0, 0), (0.1, 0), (1.0, 90)])
    pron = lambda t: track(t, [(0, 0), (1.2, 0), (2.4, 85), (3.8, 85), (5.2, 0), (6.1, 0), (7.5, 85), (9.6, 85)])
    bent = lambda t: about(low, rot(f[:, 0], -flex(t)))
    ulna_m = bent
    radius_m = lambda t: bent(t) @ about(head, rot(axis, pron(t)))
    moves = [{"parts": ["Ulna.r"], "pivot": xyz(low), "axes": axes_json(low, f), "keys": keys_t(ulna_m, 9.6, low, f)},
             {"parts": [p for p in HAND if p != "Ulna.r"], "pivot": xyz(low), "axes": axes_json(low, f),
              "keys": keys_t(radius_m, 9.6, low, f)}]
    return skel_shot(UPPER, moves, ABOVE, UPPER_BOX, ["Radius.r"], pt("Radius.r", [0.4, 0.5, 0.3]),
                     xyz((-0.15, -0.14, 1.08)), 0.7, 0.75,
                     [tag87("PALM DOWN", ["L1+1.6", "L2"], pt("Third metacarpal bone.r", [0.5, 0.5, 0.5]), [600, 1060], IN_C),
                      tag87("ARM BONE: STILL", ["L3+1.0", "END"], pt("Humerus.r", [0.5, 0.5, 0.6]), [360, 600],
                            [235, 235, 235])])


NAMES, SHOULDER, HIP, TRICK, ROTCIRC = build_rotation_shots()
ITEMS.append(pair_title(study(
    "fmt-types-87", "rotation", 32, "Internal", "External",
    "Internal versus external rotation. You'll never mix them up again.",
    "Internal vs external rotation: 6 things you'll never mix up again",
    "2 joints, 6 parts, 1 big trap.", [
        {**ty("names", "INTERNAL", ["Two names", "medial / lateral"], "none",
              ["Internal rotation and medial rotation are the same move.",
               "External and lateral: also the same. Two names, one answer."], NAMES), "label2": "EXTERNAL"},
        {**ty("shoulder", "SHOULDER IN", ["Shoulder", "hand in = internal"], "none",
              ["Shoulder first: elbow at your side, bent to a right angle.",
               "Your hand swings in toward your belly. That's internal rotation.",
               "Shoulder, external: your hand swings out, away from you."], SHOULDER),
         "label2": "SHOULDER OUT", "switch_line": 2},
        ty("hip", "HIP TRAP", ["Hip trap", "foot out = internal"], "none",
           ["Hip next. Sit with your knee bent.",
            "Exam trap: your foot swings out during internal rotation.",
            "Watch the thigh bone, not the foot. Its front turns in."], HIP),
        ty("trick", "TRICK", ["Bone front", "to midline = in"], "none",
           ["Trick. Watch the front of the bone.",
            "Turning toward the midline is internal."], TRICK),
        {**ty("rotation", "ROTATION", ["Rotation", "vs circumduction"], "none",
              ["Rotation spins a bone on its own long axis.",
               "Circumduction draws a circle with its far end."], ROTCIRC), "label2": "CIRCUMDUCTION"},
        ty("pronation", "PRONATION", ["Pronation", "in the forearm"], "none",
           ["[Pronation](pɹoʊnˈeɪʃən), with your elbow bent, turns your palm down.",
            "It happens in your forearm, not your shoulder.",
            "The radius crosses over the ulna, and the arm bone stays still."], pronation_shot()),
    ], ["names", "shoulder", "hip", "rotation"], "Which one did you have backwards?",
    ROT_WHY,
    ["https://openstax.org/books/anatomy-and-physiology-2e/pages/9-5-types-of-body-movements"],
    "lofi-2",
    ROT_WHO, send="Send this to the lab partner who gets hip rotation backwards 📚", value=True, line_gap=0.32,
    caption_clear=True),
    "INTERNAL VS EXTERNAL ROTATION"))

def compact(text):
    """Each list of numbers on one line (the keys run to hundreds of rows)."""
    return re.sub(r"\[\s+(-?[\d.e-]+(?:,\s+-?[\d.e-]+)*)\s+\]",
                  lambda m: "[" + re.sub(r"\s+", " ", m.group(1)) + "]", text)


if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
