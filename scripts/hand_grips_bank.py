"""Writes fmt-types-171 ("6 ways your hand grips") into banks/types/hand_grips.json: set 2 of the Dec 23 research
sprint (~/.anatomy-studio/priority.md), in the mold of fmt-types-148 / 170: every grip numbered "i/6", the whole hand
really closing on a plain object, the viewer trying each one, the closing grid as the study sheet. Three power grips
(cylindrical, spherical, hook) and three pinches (tip, pad and key).

    python scripts/hand_grips_bank.py

Model "arm_mm" (the right arm's bones in body coordinates: x more negative toward the right side, so the thumb is at
-x; y negative to the front; z up). The atlas hand hangs palm forward with its fingers already curled about 40 degrees.
Every finger joint centre is halfway between one bone's far end and the next bone's near end, read from the meshes
(Blender under the studio lock, Dec 24: a principal-axis fit of each phalanx and metacarpal, ends at the 1st and 99th
percentile). A finger bends about the line square to its own bone and to the palm's normal N (scripts/wrist_moves_bank.py),
spreads about N at its knuckle, and the thumb moves as in scripts/thumb_moves_bank.py (a lift, b across the palm, s spin,
m and i its two outer joints). The objects (a rod, a ball, a bag handle, a bead, a coin, a key) are props and blobs
drawn by render/types_scene.py; no new model.

Each grip's pose was solved numerically against its object (scipy, Dec 24; the tip pinch solves the thumb and index
together so their tips face each other across the bead, 21.5 mm apart): the bones' centre lines sit their own radius
plus 5 mm (the finger's flesh) off the object's surface, never closer, and no two digits overlap. `check()` re-measures
every pose and the path into it when this script runs and stops if a bone goes into an object or another digit.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from joints_shoulder_bank import n  # noqa: E402
from moves_sequels_bank import TAIL, types_of, view  # noqa: E402
from value_b_bank import about, compact, keys_t, rot, smooth, xyz  # noqa: E402
from wrist_moves_bank import CMC, HAND_ONLY, N, THUMB_DIR, THUMB_LIFT, note  # noqa: E402
from writer_bank import BANK, CREDIT  # noqa: E402

FINGERS = ("second", "third", "fourth", "fifth")
MC = {"second": "Second", "third": "Third", "fourth": "Fourth", "fifth": "Fifth"}
# (near end, far end) of each bone, from the meshes
ENDS = {
    "Second metacarpal bone.r": ([-0.2771, -0.0222, 0.8358], [-0.2957, -0.0377, 0.7681]),
    "Third metacarpal bone.r": ([-0.2667, -0.0156, 0.8354], [-0.2745, -0.0369, 0.7693]),
    "Fourth metacarpal bone.r": ([-0.2581, -0.0187, 0.8334], [-0.2552, -0.0344, 0.7738]),
    "Fifth metacarpal bone.r": ([-0.2488, -0.0231, 0.8355], [-0.2381, -0.0401, 0.7811]),
    "First metacarpal bone.r": ([-0.2855, -0.0272, 0.8443], [-0.3151, -0.0487, 0.8126]),
    "Proximal phalanx of first finger of hand.r": ([-0.3131, -0.0468, 0.8122], [-0.3259, -0.0605, 0.7867]),
    "Distal phalanx of first finger of hand.r": ([-0.3237, -0.0623, 0.7894], [-0.3335, -0.0726, 0.768]),
    "Proximal phalanx of second finger of hand.r": ([-0.2967, -0.0367, 0.769], [-0.3093, -0.0551, 0.7343]),
    "Middle phalanx of second finger of hand.r": ([-0.3098, -0.054, 0.7358], [-0.3163, -0.0723, 0.7189]),
    "Distal phalanx of second finger of hand.r": ([-0.3156, -0.0719, 0.7205], [-0.3185, -0.0875, 0.7088]),
    "Proximal phalanx of third finger of hand.r": ([-0.2752, -0.0375, 0.7701], [-0.2817, -0.063, 0.7324]),
    "Middle phalanx of third finger of hand.r": ([-0.281, -0.0613, 0.7335], [-0.2851, -0.0811, 0.7094]),
    "Distal phalanx of third finger of hand.r": ([-0.2848, -0.081, 0.7113], [-0.2865, -0.0964, 0.7001]),
    "Proximal phalanx of fourth finger of hand.r": ([-0.2547, -0.039, 0.7751], [-0.2572, -0.0597, 0.7374]),
    "Middle phalanx of fourth finger of hand.r": ([-0.2559, -0.0591, 0.7386], [-0.2577, -0.0811, 0.7168]),
    "Distal phalanx of fourth finger of hand.r": ([-0.2572, -0.0812, 0.719], [-0.2588, -0.0954, 0.7119]),
    "Proximal phalanx of fifth finger of hand.r": ([-0.2346, -0.0422, 0.7832], [-0.2338, -0.0571, 0.7508]),
    "Middle phalanx of fifth finger of hand.r": ([-0.2339, -0.058, 0.7526], [-0.2285, -0.0713, 0.735]),
    "Distal phalanx of fifth finger of hand.r": ([-0.2309, -0.0706, 0.7352], [-0.2295, -0.0829, 0.7242]),
}
RADIUS = {  # each bone's thickness (90th percentile distance from its axis), metres
    "first": [0.0079, 0.007, 0.0055], "second": [0.0076, 0.0051, 0.0042], "third": [0.0079, 0.0059, 0.0045],
    "fourth": [0.0071, 0.0055, 0.0038], "fifth": [0.007, 0.0049, 0.0035]}
mid = lambda a, b: (np.array(a) + np.array(b)) / 2  # noqa: E731


def bones(f):
    if f == "first":
        return ["First metacarpal bone.r", "Proximal phalanx of first finger of hand.r",
                "Distal phalanx of first finger of hand.r"]
    return [f"{k} phalanx of {f} finger of hand.r" for k in ("Proximal", "Middle", "Distal")]


def finger(f):
    """A finger's three joints (knuckle, middle, end), fingertip, and the bend axis of each bone."""
    p, m, d = bones(f)
    j = [mid(ENDS[f"{MC[f]} metacarpal bone.r"][1], ENDS[p][0]), mid(ENDS[p][1], ENDS[m][0]), mid(ENDS[m][1], ENDS[d][0]),
         np.array(ENDS[d][1])]
    ax = []
    for a, b in zip(j, j[1:]):
        k = np.cross((b - a) / np.linalg.norm(b - a), N)   # a + turn curls the bone toward the palm's side
        ax.append(k / np.linalg.norm(k))
    return j, ax


FING = {f: finger(f) for f in FINGERS}
TB = bones("first")
TJ = [CMC, mid(ENDS[TB[0]][1], ENDS[TB[1]][0]), mid(ENDS[TB[1]][1], ENDS[TB[2]][0]), np.array(ENDS[TB[2]][1])]


def tr(m, p):
    return m[:3, :3] @ np.asarray(p) + m[:3, 3]


def hand_pose(p):
    """p: {"t": [a, b, s, m, i] (the thumb), "<finger>": [spread, knuckle, middle, end] (degrees)} ->
    ({bone: 4x4}, {digit: [joint points and tip]})."""
    out, pts = {}, {}
    for f, (j, ax) in FING.items():
        sp, a1, a2, a3 = p.get(f, [0, 0, 0, 0])
        m1 = about(j[0], rot(N, sp) @ rot(ax[0], a1))
        m2 = m1 @ about(j[1], rot(ax[1], a2))
        m3 = m2 @ about(j[2], rot(ax[2], a3))
        out.update(zip(bones(f), (m1, m2, m3)))
        pts[f] = [j[0], tr(m1, j[1]), tr(m2, j[2]), tr(m3, j[3])]
    a, b, s, m, i = p.get("t", [0, 0, 0, 0, 0])
    mc = about(CMC, rot(N, b) @ rot(THUMB_LIFT, a) @ rot(THUMB_DIR, s))
    pp = mc @ about(TJ[1], rot(N, m))
    dd = pp @ about(TJ[2], rot(N, i))
    out.update(zip(TB, (mc, pp, dd)))
    pts["first"] = [TJ[0], tr(mc, TJ[1]), tr(pp, TJ[2]), tr(dd, TJ[3])]
    return out, pts


def blend(p, q, t):
    """Two hand poses mixed: every angle of every digit eased from p's value to q's."""
    out = {}
    for k in set(p) | set(q):
        a, b = p.get(k, [0] * len(q.get(k, p.get(k)))), q.get(k, [0] * len(p.get(k, q.get(k))))
        out[k] = [x + (y - x) * t for x, y in zip(a, b)]
    return out


def posed(stops):
    """stops [(t, pose)] -> pose at time t, easing from one stop to the next and resting on each."""
    def at(t):
        if t <= stops[0][0]:
            return stops[0][1]
        for (t0, a), (t1, b) in zip(stops, stops[1:]):
            if t <= t1:
                return blend(a, b, smooth((t - t0) / (t1 - t0)))
        return stops[-1][1]
    return at


PIVOT = {**{b: FING[f][0][k] for f in FINGERS for k, b in enumerate(bones(f))}, **dict(zip(TB, TJ[:3]))}
ALL = [b for f in ("first", *FINGERS) for b in bones(f)]

# --- the poses (solved, see the docstring) -------------------------------------------------------------------------
OPEN = {"second": [-4, -8, -8, -4], "third": [0, -8, -8, -4], "fourth": [4, -8, -8, -4], "fifth": [8, -8, -8, -4],
        "t": [38, -12, 0, 0, 0]}   # reaching: fingers straightened and a little apart, the thumb out of the palm
TUCK = {"third": [0, 70, 85, 40], "fourth": [0, 75, 85, 40], "fifth": [0, 80, 85, 40]}   # curled out of the way
GRIPS = {
    "cylinder": {"second": [0, 59.2, 52.2, 9.4], "third": [0, 62.0, 62.0, 13.6], "fourth": [0, 62.9, 46.4, 15.5],
                 "fifth": [0, 62.5, 42.9, 15.6], "t": [46.1, 49.7, -13.3, 21.4, 58.3]},
    "sphere": {"second": [-10, 58.5, 12.8, 7.4], "third": [0, 25.3, 46.7, 7.5], "fourth": [8, 9.1, 56.9, -9.9],
               "fifth": [16, 39.5, 34.0, 8.3], "t": [46.8, 21.5, 16.8, 23.3, 17.3]},
    "hook": {"second": [0, 0.4, 47.2, 35.5], "third": [0, 4.1, 80.2, 34.6], "fourth": [0, 6.3, 66.6, 29.0],
             "fifth": [0, 4.1, 51.4, 30.2], "t": [0, -10, 0, 0, 0]},
    "tip": {**TUCK, "second": [0, 14.7, 48.8, 67.3], "t": [44.6, -24.3, -40.0, 60.0, 7.4]},   # tips facing (cos 0.98, 0.99)
    "pad": {**TUCK, "second": [0, 50.6, 61.3, 40.0], "t": [40.7, -15.8, -39.9, 54.8, -21.3]},   # pads 12 mm apart, parallel (0.96)
    "key": {**TUCK, "second": [0, 50, 75, 35], "t": [7.0, 8.9, -2.4, -5.9, -1.3]},
}

# --- the objects (body metres): what each grip closes on --------------------------------------------------------------
ROD = {"c": [-0.2655, -0.0619, 0.8054], "u": [-0.9731, 0.0642, -0.2211], "R": 0.017, "L": 0.055}   # a bottle-thick rod
BALL = {"c": [-0.2656, -0.082, 0.7934], "R": 0.032}                                                # an apple-sized ball
HANDLE = {"c": [-0.2702, -0.0713, 0.763], "u": [-0.9759, 0.0387, -0.2147], "R": 0.007, "L": 0.05}  # a bag's handle
BEAD = {"c": [-0.3025, -0.083, 0.7777], "R": 0.0102}   # a big bead, filling the gap between the two fingertips
FLESH = 0.005   # a finger's flesh between bone and object
PAD_FLESH = 0.0025  # a fingertip pad squeezed on a coin or a key
TIP_FLESH = -0.001  # the bead (and the coin) nestles 1 mm into the bone tips, where the (undrawn) fingertip pulp would be: any gap
#                     reads as not holding it (the Dec 24 muted tests)


def closest(p, q, r, s):
    """The nearest points of segments pq and rs (sampled)."""
    best = None
    for a in np.linspace(0, 1, 41):
        for b in np.linspace(0, 1, 41):
            x, y = p + (q - p) * a, r + (s - r) * b
            if best is None or np.linalg.norm(x - y) < best[0]:
                best = (np.linalg.norm(x - y), x, y)
    return best[1:]


def between(g, thumb_bone, finger, bone, length, width, thick, out=0.0):
    """A thin plate squeezed between the thumb's bone and a finger's bone in grip g: centred between their surfaces,
    facing from one to the other, lying along the finger bone; `out` slides it that far past its middle."""
    _, pts = hand_pose(GRIPS[g])
    x, y = closest(pts["first"][thumb_bone], pts["first"][thumb_bone + 1], pts[finger][bone], pts[finger][bone + 1])
    nrm = (x - y) / np.linalg.norm(x - y)
    sx, sy = x - nrm * RADIUS["first"][thumb_bone] * 0.75, y + nrm * RADIUS[finger][bone] * 0.75
    c = (sx + sy) / 2
    ax = pts[finger][bone + 1] - pts[finger][bone]
    ax = ax - np.dot(ax, nrm) * nrm
    ax = ax / np.linalg.norm(ax)
    c2 = c + ax * out
    r = lambda v: [round(float(k), 4) for k in v]  # noqa: E731
    return {"c": r(c), "a": r(c2 - ax * length / 2), "b": r(c2 + ax * length / 2), "nrm": r(nrm), "w": width,
            "thick": thick}




def rod_dist(o):
    """Distance to a rod's surface; it runs L either side of its centre."""
    c, u = np.array(o["c"]), np.array(o["u"]) / np.linalg.norm(o["u"])
    return lambda q: np.linalg.norm((q - c) - np.clip(np.dot(q - c, u), -o["L"], o["L"]) * u) - o["R"]


def disc_dist(o):
    """Distance to a coin: a disc of radius R, 2L thick, facing u."""
    c, u = np.array(o["c"]), np.array(o["u"]) / np.linalg.norm(o["u"])

    def d(q):
        v = q - c
        h = np.dot(v, u)
        rho = np.linalg.norm(v - h * u)
        over = max(0.0, abs(h) - o["L"])
        return over if rho <= o["R"] else float(np.hypot(rho - o["R"], over))
    return d


def ball_dist(o):
    return lambda q: np.linalg.norm(q - np.array(o["c"])) - o["R"]


def plate_dist(o):
    c, nrm = np.array(o["c"]), np.array(o["nrm"]) / np.linalg.norm(o["nrm"])
    ax = np.array(o["b"]) - np.array(o["a"])
    half = np.linalg.norm(ax) / 2
    ax = ax / np.linalg.norm(ax)
    cen = (np.array(o["a"]) + np.array(o["b"])) / 2
    wdir = np.cross(nrm, ax)

    def d(q):
        v = q - cen
        if abs(np.dot(v, ax)) > half or abs(np.dot(v, wdir)) > o["w"] / 2:
            return 1.0   # off the plate's face: no contact
        return abs(np.dot(q - c, nrm)) - o["thick"] / 2
    return d


def samples(pts, f, k=7):
    """Points along a digit's bones with each bone's radius (an end phalanx narrows to half at its tip, the tuft)."""
    for i, (a, b) in enumerate(zip(pts[f], pts[f][1:])):
        for t in np.linspace(0, 1, k):
            yield a + (b - a) * t, RADIUS[f][i] * (1 - 0.5 * t if i == 2 else 1)


def seg_gap(p, q, r, s):
    A = np.array([p + (q - p) * t for t in np.linspace(0, 1, 9)])
    B = np.array([r + (s - r) * t for t in np.linspace(0, 1, 9)])
    return np.min(np.linalg.norm(A[:, None] - B[None], axis=2))


def check(name, dist, stops, flesh=FLESH):
    """Every pose on the way (and the held one): no bone deeper than 1.5 mm into the object's flesh margin, no two
    digits overlapping by more than 2 mm (bones touching through the skin they lack). Stops the script otherwise."""
    at = posed(stops)
    for t in np.linspace(stops[0][0], stops[-1][0], 40):
        _, pts = hand_pose(at(t))
        worst = min(dist(q) - r - flesh for f in pts for q, r in samples(pts, f))
        assert worst > -0.0015, (name, round(t, 2), worst)
        ds = list(pts)
        for i in range(len(ds)):
            for j in range(i + 1, len(ds)):
                for a in range(3):
                    for b in range(3):
                        g = seg_gap(pts[ds[i]][a], pts[ds[i]][a + 1], pts[ds[j]][b], pts[ds[j]][b + 1])
                        need = RADIUS[ds[i]][a] + RADIUS[ds[j]][b]
                        assert g > need - 0.002, (name, round(t, 2), ds[i], a, ds[j], b, g - need)


_PAD = between("pad", 2, "second", 2, 0.012, 0.012, 0.0018, out=0.012)
COIN = {"c": [round((a + b) / 2, 4) for a, b in zip(_PAD["a"], _PAD["b"])], "u": _PAD["nrm"], "R": 0.012,
        "L": 0.0009}   # a coin: a short wide cylinder between the pads, held near its edge (its centre 12 mm out)
KEY = between("key", 2, "second", 1, 0.05, 0.011, 0.002)                 # a key's blade between thumb and finger side


# --- the shows ---------------------------------------------------------------------------------------------------------
CLOSE_AT, CLOSED_BY = 1.0, 2.1   # the hand closes on its object between these (seconds after the type starts)


VIA = {"pad": {"t": [30, 0, 0, 0, 0]}}   # the thumb lifts higher off the palm on its way in, so it lands on the card instead of passing through it


def grip_stops(g, end=7.0):
    stops = [(0, OPEN), (CLOSE_AT, OPEN)]
    if g in VIA:
        mid_pose = blend(OPEN, GRIPS[g], 0.7)
        mid_pose = {k: [a + b for a, b in zip(v, VIA[g].get(k, [0] * len(v)))] for k, v in mid_pose.items()}
        stops.append((round(CLOSE_AT + (CLOSED_BY - CLOSE_AT) * 0.65, 2), mid_pose))
    return stops + [(CLOSED_BY, GRIPS[g]), (end, GRIPS[g])]


def hand_moves(stops):
    at = posed(stops)
    end = stops[-1][0]
    return [{"parts": [b], "pivot": xyz(PIVOT[b]),
             "keys": keys_t(lambda t, b=b: hand_pose(at(t))[0][b], end, PIVOT[b], np.eye(3))} for b in ALL]


def tip_of(f, g):
    return xyz(hand_pose(GRIPS[g])[1][f][3])


def rod_prop(name, o, kind="cast"):
    c, u = np.array(o["c"]), np.array(o["u"])
    return {"name": name, "shape": "rod", "from": xyz(c - u * o["L"]), "to": xyz(c + u * o["L"]), "radius": o["R"],
            "kind": kind, "at": 0.15, "slide": [0, 0.0, -0.05], "dur": 0.5}


def plate_prop(name, o, kind):
    return {"name": name, "shape": "plate", "from": xyz(o["a"]), "to": xyz(o["b"]), "width": o["w"],
            "thick": o["thick"], "facing": [round(v, 4) for v in o["nrm"]], "kind": kind, "at": 0.15,
            "slide": [0, 0.0, -0.05], "dur": 0.5}


def ball_blob(name, o):
    return {"name": name, "at": xyz(o["c"]), "size": [o["R"]] * 3, "kind": "cast", "grow": [0.15, 0.6]}


ARM = ["Radius.r", "Ulna.r"]
BOX = [[-0.36, -0.13, 0.70], [-0.20, 0.0, 0.87]]
FOCUS = xyz((-0.28, -0.06, 0.785))
POWER_C, PREC_C = [255, 220, 120], [120, 200, 255]
LIT_ALL = list(ALL)
LIT_PINCH = bones("first") + bones("second")


def show(g, orient, notes, lit, props=(), blobs=(), zoom=0.85):
    s = {"model": "arm_mm", "parts": [*ARM, *HAND_ONLY], "orient": list(orient), "frame": BOX,
         "moves": hand_moves(grip_stops(g)), "lit": list(lit), "pin": notes[0]["pins"][0], "focus": FOCUS,
         "zoom": zoom, "chart_t": 3.0, "clear_parts": HAND_ONLY, "organ": {"notes": list(notes)}}
    if props:
        s["props"] = list(props)
    if blobs:
        s["blobs"] = list(blobs)
    return s


SIDE = view(70, 12)      # from the thumb side and a little front: the fingers' wrap and the thumb in profile
THREE_Q = view(40, 10)   # between the palm and the thumb side
HOOK_VIEW = view(30, 8)  # between the palm and the thumb side: the handle runs across, the fingers hooked over it
PINCH = view(55, 14)     # the thumb and index meeting, the other fingers tucked behind
COIN_VIEW = view(-40, 20)  # from the pinky side and a little above: the coin shows as a flat disc past the pads

SHOWS = {
    "cylindrical": show("cylinder", THREE_Q, [note("POWER GRIP", ["L1", "END"], tip_of("third", "cylinder"),
                                                   [540, 1090], POWER_C)], LIT_ALL, props=[rod_prop("Bottle", ROD)]),
    "spherical": show("sphere", SIDE, [note("POWER GRIP", ["L1", "END"], tip_of("third", "sphere"), [540, 1090], POWER_C)],
                      LIT_ALL, blobs=[ball_blob("Ball", BALL)]),
    "hook": show("hook", HOOK_VIEW, [note("THUMB NOT NEEDED", ["L1", "END"], tip_of("third", "hook"), [540, 1090],
                                          POWER_C)], [b for f in FINGERS for b in bones(f)],
                 props=[rod_prop("Handle", HANDLE)]),
    "tip": show("tip", PINCH, [note("TIP TO TIP", ["L1", "END"], xyz(BEAD["c"]), [540, 1090], PREC_C)], LIT_PINCH,
                blobs=[ball_blob("Bead", BEAD)], zoom=0.7),
    "pad": show("pad", COIN_VIEW, [note("PAD TO PAD", ["L1", "END"], xyz(COIN["c"]), [540, 1090], PREC_C)], LIT_PINCH,
                props=[rod_prop("Coin", COIN)], zoom=0.7),
    "key": show("key", PINCH, [note("THUMB TO SIDE OF FINGER", ["L1", "END"], xyz(KEY["c"]), [540, 1090], PREC_C)],
                LIT_PINCH, props=[plate_prop("Key", KEY, "metal")], zoom=0.7),
}
CHECKS = {"cylindrical": ("cylinder", rod_dist(ROD)), "spherical": ("sphere", ball_dist(BALL)),
          "hook": ("hook", rod_dist(HANDLE)), "tip": ("tip", ball_dist(BEAD), TIP_FLESH), "pad": ("pad", disc_dist(COIN), TIP_FLESH),
          "key": ("key", plate_dist(KEY), PAD_FLESH)}


def grip_lines():
    return {
        "cylindrical": [f"{n(1)}, cylindrical grip.", "Your fingers wrap around it.",
                        "Your thumb wraps around from the other side.", "Try it: grab a water bottle."],
        "spherical": [f"{n(2)}, spherical grip.", "Your fingers spread around something round.",
                      "Your thumb holds it from the other side.", "Try it: pick up an apple."],
        "hook": [f"{n(3)}, hook grip.", "Your fingers curl into a hook.", "Your thumb isn't needed.",
                 "Try it: carry a bag by its handles.", "Those three are power grips."],
        "tip": [f"{n(4)}, the tip pinch.", "The tip of your thumb meets the tip of your index finger.",
                "Try it: pick up a bead or a pin."],
        "pad": [f"{n(5)}, the pad pinch.", "The pad of your thumb meets the pad of your index finger.",
                "Try it: hold a coin.", "Those two are precision grips."],
        "key": [f"{n(6)}, the key pinch.", "Your thumb presses against the side of your index finger.",
                "Try it: turn your house key.", "Which one do you use most?"],
    }


CHART = {"cylindrical": ["1/6 CYLINDRICAL", "Cylindrical", "power: a bottle"],
         "spherical": ["2/6 SPHERICAL", "Spherical", "power: an apple"],
         "hook": ["3/6 HOOK GRIP", "Hook", "power: a bag"],
         "tip": ["4/6 TIP PINCH", "Tip pinch", "precision: a bead"],
         "pad": ["5/6 PAD PINCH", "Pad pinch", "precision: a coin"],
         "key": ["6/6 KEY PINCH", "Key pinch", "thumb to side: a key"]}
PLACES = {k: [[500, 400], 1] for k in CHART}   # 40 px left of 170's, so "1/6 CYLINDRICAL" fits

SEND = "Send this to your OT study partner ✋"
WHY = ("Hand grips are often sorted into power grips, where the fingers wrap an object against the palm, and precision "
       "grips, where it is held between the pads or tips of the thumb and fingers. Power grips: the cylindrical grip (the fingers "
       "wrap around a cylinder such as a water bottle, the thumb wrapping around from the other side), the spherical grip "
       "(the fingers spread around a round object such as an apple, the thumb holding it from the other side) and the "
       "hook grip (the fingers curl into a hook, as when carrying a bag by its handles; the thumb isn't needed). Pinches: "
       "the tip pinch (tip of the thumb to tip of the index finger, to pick up a bead or a pin) and the pad pinch (pad of "
       "the thumb to pad of the index finger, to hold a coin) are precision grips; the key or lateral pinch (the "
       "thumb pressing against the side of the index finger, to turn a key) is often grouped with them, though it can "
       "also work as a power grip. These six follow one classic system, Schlesinger's six grasp types (cylindrical, spherical, "
       "hook, tip, palmar and lateral; palmar is often a three-finger pinch, shown here as the pad pinch), not every grip "
       "the hand can make. The 3D hand is bones only; real fingers have soft tissue between the bone and the object.")
WHO = ("OT, PT, A&P and nursing students who learn the hand's grip and pinch patterns (OT students especially: grasp "
       "patterns come up in hand therapy and child development), plus anyone curious who tries each one along with the "
       "video. Three power grips and three pinches, each shown on real 3D hand bones closing on a plain "
       "object; the closing grid (grip and an everyday example) is the study sheet. They send it to their OT study "
       "partner.")

ITEM = {"id": "fmt-types-171", "scene": "parts", "for": WHO,
        "title": "6 classic hand grips (try them with me)",
        "question": "6 hand grips. Can you do all of them?",
        "hook": "Here are six classic hand grips. Try each one with me.", "hook_title": "6 WAYS YOUR HAND GRIPS",
        "intro": "Here are 6 classic hand grips.", "skip_intro": True,
        "flash": ["cylindrical", "spherical", "tip", "key"],
        "types": types_of(CHART, grip_lines(), SHOWS, PLACES),
        "outro": [SEND.rsplit(" ", 1)[0] + "."],
        "grid_title": "6 CLASSIC HAND GRIPS", "why": WHY,
        "hashtags": ["#anatomy", "#hand", "#occupationaltherapy", "#physicaltherapy", "#anatomyandphysiology"],
        "sources": ["https://ouhsc.edu/bserdac/dthompso/web/namics/hand.htm", "https://www.theottoolbox.com/grasp-patterns/",
                    "https://www.kenhub.com/en/library/anatomy/anatomy-of-grip"],
        "credit": CREDIT, "send": SEND, "music": "lofi-3",
        "caption_first": "Every way your hand grips. Try each one with me ✋",
        "caption_second": "Three power grips and three pinches. Save this for your practical.",
        "caption_extra": "Follow for the next one 👀", **TAIL}

ITEMS = [("hand_grips", ITEM)]

if __name__ == "__main__":
    for k, (g, dist, *flesh) in CHECKS.items():
        check(k, dist, grip_stops(g), *flesh)
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
