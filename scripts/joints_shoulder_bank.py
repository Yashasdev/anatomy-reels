"""Writes fmt-types-147 ("6 types of joints", banks/types/joints_fresh.json) and fmt-types-148 ("Every way your shoulder
moves", banks/types/shoulder_moves.json), two sets from the Dec 19 mega-outlier briefs (brief 1 and brief 2).

    python scripts/joints_shoulder_bank.py

147 rebuilds fmt-types-03 / 123 / 124 (the six synovial joints) with EVERY shot fresh, because Instagram flags look-alike
re-runs: 03 used the hip (model "thigh"), the knee, the spine's atlas and axis, the thumb, a finger knuckle and the
carpals in the hand model. Here the ball and socket is the SHOULDER (model "shoulder_mm"), the hinge the ELBOW (the
knee is a modified hinge), the pivot the head turning on the atlas with the skull see-through (model "neck"), the saddle
the thumb base from the palm side with the thumb drawing a circle, the condyloid the WRIST (not a knuckle), and the plane
the small bones of the midfoot (model "foot"). New hook, new camera on every shot, a different order of motion.

148 is new: the six shoulder movements as three opposite pairs, each with its primary mover glowing in muscle tissue
colours on a real 3D shoulder (new model "shoulder_mm", extracted from the atlas with scripts/extract_organ.py: it has
the deltoid's three parts, the cuff, pectoralis major and latissimus dorsi), the arm really moving, ending on the chart
(movement and its primary muscle). "Primary" or "main" is the wording: which muscle leads depends on arm position.

Body coordinates (z up, -y front, the right arm at -x). The ball's centre and the elbow's centre are fmt-types-87's.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp_habits_bank import CREAM, note  # noqa: E402
from value_b_bank import (HAND, about, circumduction, compact, keys_t, limb, long_axis_moves, rot, track,  # noqa: E402
                          xyz, X, Y, Z)
from writer_bank import BANK, CREDIT, pt, ty  # noqa: E402

BLUE = [120, 200, 255]
GLOW = [1.0, 0.3, 0.1]  # the working muscle's wash (0-1; notes are 0-255), as fmt-types-113
G_ON, G_REST = 0.9, 0.2
NUM = {1: "wˈʌn", 2: "tˈuː", 3: "θɹˈiː", 4: "fˈɔːɹ", 5: "fˈaɪv", 6: "sˈɪks"}  # = anatomy.types.NUMBER_PH
TOP, LOW, _, _ = limb("arm")  # the shoulder ball's centre and the arm bone's far end (the elbow)


def n(i):
    """The on-screen "i/6", voiced as the number alone."""
    return f"[{i}/6]({NUM[i]})"


def r4(v):
    return [round(float(x), 4) for x in v]


# ==================================================================================================== fmt-types-147
HUM, SCAP, CLAV = "Humerus.r", "Scapula.r", "Clavicle.r"
ARM = [HUM, "Radius.r", "Ulna.r"]
SKULL = ["Frontal bone", "Parietal bone.l", "Parietal bone.r", "Occipital bone", "Temporal bone.l", "Temporal bone.r",
         "Sphenoid bone", "Zygomatic bone.l", "Zygomatic bone.r", "Maxilla.l", "Maxilla.r", "Nasal bone.l",
         "Nasal bone.r", "Mandible", "Vomer", "Ethmoid bone", "Lacrimal bone.l", "Lacrimal bone.r",
         "Palatine bone.l", "Palatine bone.r"]
HAND_AXES = {  # the atlas hand is tilted and curled: turns about the line across the knuckles and along the hand
    "x": [{"part": "Second metacarpal bone.r", "at": [0.5, 0.5, 0.0], "snap": False},
          {"part": "Fifth metacarpal bone.r", "at": [0.5, 0.5, 0.0], "snap": False}],
    "z": [{"part": "Distal phalanx of third finger of hand.r", "at": [0.5, 0.5, 0.0], "snap": False},
          {"part": "Capitate bone.r", "at": [0.5, 0.5, 0.5], "snap": False}]}


def show(model, parts, orient, frame, moves, lit, pin, focus, zoom, chart_t=0.5, **extra):
    s = {"model": model, "parts": parts, "orient": list(orient), "frame": frame, "moves": moves, "lit": lit,
         "pin": pin, "focus": focus, "zoom": zoom, "chart_t": chart_t, **extra}
    return {k: v for k, v in s.items() if v is not None}


def swing(flex=0.0, out=0.0, spin=0.0):
    """The straight arm's pose about the shoulder ball: forward by `flex`, out to the side by `out`, turned about its
    own long axis by `spin` (positive is internal), degrees."""
    _, _, z, _ = limb("arm")
    return rot(Y, out) @ rot(X, -flex) @ rot(z, spin)


# 1. BALL AND SOCKET: the shoulder, from the front and a little above (03 was the hip, side on): the arm swings
#    forward, out to the side, turns about its own length, then draws a circle.
CIRC = circumduction(4.3, 7.0, 52)


def ball_pose(t):
    f = track(t, [(0, 0), (0.3, 0), (1.2, 85), (1.7, 85), (2.5, 0)])
    o = track(t, [(0, 0), (2.5, 0), (3.4, 74), (3.8, 74), (4.3, 0)])
    if t < 4.3:
        return about(TOP, swing(flex=f, out=o))
    return CIRC(t)


BALL_PARTS = [SCAP, CLAV, HUM, "Manubrium of sternum", "First rib.r"]
BALL = show("shoulder_mm", BALL_PARTS, (22, 0, 30), [[-0.4, -0.3, 1.12], [0.04, 0.1, 1.47]],
            [{"parts": [HUM], "pivot": xyz(TOP), "keys": keys_t(ball_pose, 7.2, TOP, np.eye(3))}],
            [HUM], pt(SCAP, [0.5, 0.5, 0.2]), xyz(TOP), 0.5, 0.5)


# 2. HINGE: the elbow from the side (03 was the knee): the forearm swings up and down in one plane, nothing else.
def hinge_flex(t):
    return track(t, [(0, 0), (0.3, 0), (1.3, 125), (2.0, 125), (3.1, 0), (3.6, 0), (4.6, 125), (5.2, 125), (6.2, 0)])


HINGE_PARTS = [HUM, "Radius.r", "Ulna.r"]
HINGE = show("forearm", HINGE_PARTS, (0, 0, 90), [[-0.3, -0.3, 0.9], [-0.12, 0.14, 1.36]],
             long_axis_moves("arm", [([HUM], "top"), (["Radius.r", "Ulna.r"], "far")], 6.4, lambda t: 0, hinge_flex),
             ["Radius.r", "Ulna.r"], {**xyz((-0.2207, 0.0235, 1.0923)), "group": 2}, xyz(LOW), 0.55, 0.5)


# 3. PIVOT: the head turning, the skull see-through so the top neck bone shows (03 was the bare atlas and axis): the
#    skull and atlas turn together about the axis's tooth.
def head_yaw(t):
    return track(t, [(0, 0), (0.3, 0), (0.9, 38), (1.5, 38), (2.4, -38), (3.0, -38), (3.7, 38), (4.3, 38), (5.1, 0)])


PIVOT_PARTS = SKULL + ["Atlas (C1)", "Axis (C2)", "Vertebra C3", "Vertebra C4", "Vertebra C5"]
PIVOT_AT = {"part": "Axis (C2)", "at": [0.5, 0.25, 1.0]}
PIVOT = show("neck", PIVOT_PARTS, (24, 0, 28), None,
             [{"parts": SKULL + ["Atlas (C1)"], "pivot": PIVOT_AT,
               "keys": [[round(t, 3), 0, 0, round(head_yaw(t), 2)] for t in np.arange(0, 5.3, 0.1)]}],
             ["Atlas (C1)"], pt("Atlas (C1)", [0.9, 0.3, 0.6]), pt("Atlas (C1)", [0.5, 0.5, 0.5]), 0.7, 0.9,
             ghost=SKULL, ghost_alpha=0.25)


# 4. SADDLE: the thumb base from the palm side, the thumb drawing a circle (03 was from the back of the hand, flex,
#    spread and touch).
def thumb_keys(end=6.0, step=0.1):
    out = []
    for t in np.arange(0, end + 1e-9, step):
        w = track(t, [(0, 0), (0.4, 0), (0.7, 1), (5.2, 1), (5.7, 0), (6.0, 0)])
        ph = 2 * np.pi * (t - 0.7) / 2.4
        out.append([round(float(t), 3), round(float(-14 * w * np.sin(ph)), 2), round(float(26 * w * (np.cos(ph) - 1) / 2), 2),
                    round(float(30 * w * (np.sin(ph + 1.2) + 0.6) / 1.6 * 1.0), 2)])
    return out


THUMB = ["First metacarpal bone.r", "Proximal phalanx of first finger of hand.r", "Distal phalanx of first finger of hand.r"]
SADDLE = show("hand", None, (-50, 18, 168), None,
              [{"parts": THUMB, "pivot": {"part": "First metacarpal bone.r", "at": [0.75, 0.5, 0.92], "snap": False},
                "keys": thumb_keys(), "axes": HAND_AXES}],
              ["First metacarpal bone.r", "Trapezium bone.r"], pt("Trapezium bone.r", [0.2, 0.3, 0.5]),
              {"part": "First metacarpal bone.r", "at": [0.5, 0.5, 0.6], "snap": False}, 0.4, 0.5)

# 5. CONDYLOID (ellipsoid): the WRIST (03 was a finger knuckle): the hand bends up and down, tips side to side and
#    circles on the forearm bones, which stay put.
WRIST_AT = {"part": "Lunate bone.r", "at": [0.5, 0.5, 0.5], "snap": False}


def wrist_keys(end=6.2, step=0.1):
    out = []
    for t in np.arange(0, end + 1e-9, step):
        flex = track(t, [(0, 0), (0.3, 0), (1.0, 45), (1.5, 45), (2.4, -45), (2.9, -45), (3.4, 0), (6.2, 0)])
        dev = track(t, [(0, 0), (3.2, 0), (3.9, 24), (4.4, 24), (5.2, -24), (5.7, -24), (6.2, 0)])
        out.append([round(float(t), 3), round(float(flex), 2), round(float(dev), 2), 0])
    return out


HANDONLY = [p for p in HAND if p not in ("Radius.r", "Ulna.r")]
CONDYLOID = show("forearm", ["Radius.r", "Ulna.r"] + HANDONLY, (-30, -20, -35), [[-0.32, -0.1, 0.7], [-0.2, 0.08, 0.93]],
                 [{"parts": HANDONLY, "pivot": WRIST_AT, "keys": wrist_keys(), "axes": HAND_AXES}],
                 ["Scaphoid bone.r", "Lunate bone.r"], {**xyz((-0.2692, -0.0215, 0.8539)), "group": 1},
                 {"part": "Lunate bone.r", "at": [0.5, 0.5, 0.5], "snap": False}, 0.4, 0.5)


# 6. PLANE: the small bones of the midfoot slide a little over the ones behind them (03 was the wrist's carpals).
FOOTB = ["Talus.r", "Calcaneus.r", "Navicular bone.r", "Cuboid bone.r", "Medial cuneiform bone.r",
         "Intermediate cuneiform bone.r", "Lateral cuneiform bone.r"]
FRONTFOOT = ["Navicular bone.r", "Cuboid bone.r", "Medial cuneiform bone.r", "Intermediate cuneiform bone.r",
             "Lateral cuneiform bone.r"] + [f"{k} metatarsal bone.r" for k in ("First", "Second", "Third", "Fourth", "Fifth")]


def glide_keys(end=5.6, step=0.1):
    out = []
    for t in np.arange(0, end + 1e-9, step):
        a = track(t, [(0, 0), (0.3, 0), (1.0, 1), (1.7, -1), (2.4, 1), (3.1, -1), (3.8, 0), (end, 0)])
        out.append([round(float(t), 3), 0, round(float(10 * a), 2), round(float(7 * a), 2), round(float(0.006 * a), 4), round(float(-0.004 * a), 4), 0])
    return out


PLANE = show("foot", FOOTB + FRONTFOOT[5:], (70, 0, 12), None,
             [{"parts": FRONTFOOT, "pivot": {"part": "Talus.r", "at": [0.5, 1.0, 0.5], "snap": False}, "keys": glide_keys()}],
             FRONTFOOT[:5], pt("Cuboid bone.r", [0.5, 0.5, 0.9]), pt("Navicular bone.r", [0.5, 0.5, 0.5]), 0.5, 0.5)



def hook_copies(q, copies, organ):
    """Hook montage copies (as fmt-types-104/113's "repin"): the label's pin sits lower and the camera pulls back and
    aims higher, so the yellow label shows under the big title instead of behind it. Nothing else in the shot changes."""
    out = {}
    for t in q["types"]:
        if t["name"] in copies:
            pin, focus, zoom = copies[t["name"]]
            show = {**t["show"], "pin": pin, "focus": xyz(focus), "zoom": zoom}
            if organ:
                show["organ"] = {"notes": []}
            out[t["name"] + "_hook"] = {"of": t["name"], "label": t["label"], "sound": t["sound"], "repin": True, "show": show}
    q["hook_shows"] = out
    q["flash"] = [n + "_hook" if n in copies else n for n in q["flash"]]


BALL["clear_parts"], HINGE["clear_parts"] = [HUM], ["Radius.r", "Ulna.r"]
PIVOT["clear_parts"], SADDLE["clear_parts"] = ["Atlas (C1)", "Axis (C2)"], THUMB
CONDYLOID["clear_parts"], PLANE["clear_parts"] = HANDONLY, FOOTB


def fresh_joints():
    """The six types, in the same pattern as the other Types sets: ty(name, label, chart, sound, lines, show)."""
    types = [
        ty("ball", "1/6 BALL & SOCKET", ["Ball and socket", "shoulder, hip", "many directions"], "none",
           [f"{n(1)}, ball and socket.",
            "A round head sits in a cup,", "so your shoulder moves in many directions."], BALL),
        ty("hinge", "2/6 HINGE", ["Hinge", "elbow", "bends one way"], "none",
           [f"{n(2)}, hinge.",
            "Your elbow bends and straightens one way, like a door."], HINGE),
        ty("pivot", "3/6 PIVOT", ["Pivot", "top of the neck", "turns, like a spinner"], "none",
           [f"{n(3)}, pivot.",
            "Your top neck bone, the atlas, spins around the bone below.", "That's how you turn your head side to side."], PIVOT),
        ty("saddle", "4/6 SADDLE", ["Saddle", "base of the thumb", "more than one way"], "none",
           [f"{n(4)}, saddle joint.",
            "Two curved surfaces fit like a rider on a saddle,", "so the base of your thumb moves in more than one direction."], SADDLE),
        ty("condyloid", "5/6 CONDYLOID", ["Condyloid", "wrist", "up, down, side to side"], "none",
           [f"{n(5)}, [condyloid](kˈɑːndɪlˌɔɪd), also called ellipsoid.",
            "An oval bump fits an oval hollow,", "so your wrist bends up and down and tips side to side."], CONDYLOID),
        ty("plane", "6/6 PLANE", ["Plane", "foot and wrist bones", "slide a little"], "none",
           [f"{n(6)}, plane, also called gliding.",
            "Flat surfaces slide a little over each other,", "like the small bones in your foot and wrist."], PLANE),
    ]
    return types


SOURCES147 = ["https://openstax.org/books/anatomy-and-physiology-2e/pages/9-4-synovial-joints",
              "https://teachmeanatomy.info/the-basics/joints-basic/classification-of-joints/",
              "https://www.kenhub.com/en/library/anatomy/trapeziometacarpal-joint"]
SEND147 = "Send this to your A&P study partner 🦴"
JOINTS = ("joints_fresh", {
    "id": "fmt-types-147", "scene": "parts",
    "for": "Anatomy, A&P and pre-med students who have to know the six synovial joint types for an exam: each type "
           "is shown moving on a real 3D joint (shoulder, elbow, the head on the atlas, thumb base, wrist, midfoot) "
           "and the closing grid (name, example, motion) is the study sheet. They send it to their A&P study partner.",
    "title": "6 types of joints, and how each one moves",
    "question": "6 types of moving joints. Which one do you use most?",
    "hook": "Your moving joints come in six types. Watch how each one moves.",
    "hook_title": "6 TYPES OF JOINTS",
    "intro": "Here are the 6 types of synovial joint.", "skip_intro": True,
    "flash": ["ball", "hinge", "pivot", "saddle", "condyloid"],
    "types": fresh_joints(),
    "outro": [SEND147.rsplit(" ", 1)[0] + "."],
    "grid_title": "6 TYPES OF JOINTS",
    "why": "Synovial (freely moving) joints come in six types. Ball and socket: a round head in a cup, moves every way "
           "(shoulder, hip). Hinge: bends one way like a door (elbow). Pivot: one bone "
           "turns around another (the atlas on the axis turns the head). Saddle: two "
           "saddle-shaped surfaces (the base of the thumb). Condyloid, also called ellipsoid: an oval bump in an oval "
           "cup, up-down and side to side (the wrist). Plane, also called gliding: flat surfaces that slide a little "
           "(the small bones of the wrist and foot).",
    "hashtags": ["#anatomy", "#joints", "#anatomyandphysiology", "#premed", "#nursingstudent"],
    "sources": SOURCES147, "credit": CREDIT, "send": SEND147, "music": "lofi-3",
    "caption_first": "The 6 types of moving (synovial) joints, shown moving on a real 3D body 🦴",
    "caption_second": "Ball and socket, hinge, pivot, saddle, condyloid (ellipsoid) and plane: screenshot the grid for your exam.",
    "caption_extra": "Follow for the next one 👀",
    "goal": "study", "value": True, "flash_close": True, "caption_clear": True,
    "speed": 1.1, "line_gap": 0.26, "type_tail": 0.2, "outro_seconds": 0.64, "end_seconds": 1.2})



# ==================================================================================================== fmt-types-148
CL_DELT, AC_DELT = "Clavicular part of deltoid muscle.r", "Acromial part of deltoid muscle.r"
SUPRA, INFRA, SUBSC = "Supraspinatus muscle.r", "Infraspinatus muscle.r", "Subscapularis muscle.r"
LAT = "Latissimus dorsi muscle.r"
PEC_S, PEC_C = "Sternocostal head of pectoralis major muscle.r", "Clavicular head of pectoralis major muscle.r"
FOREARM = ["Radius.r", "Ulna.r"]
RIBS = [f"{w} rib.r" for w in ("Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth", "Tenth")]


def tissue(parts):
    return {p: "myocardium" for p in parts}


def glow_keys(parts, pts, peak):
    """The primary mover's wash, strength following the movement's size (pts: [(t, degrees)], peak: degrees at full)."""
    ks = [[round(t, 3), round(G_REST + (G_ON - G_REST) * min(1.0, abs(v) / peak), 3)] for t, v in pts]
    return {"parts": parts, "color": GLOW, "keys": ks}


def span(part, a, b, ga, gb, bend=None, slide=False):
    """A muscle hooked between two groups: the stretch from point a (in group ga) to point b (in group gb). `bend`
    (opt-in, Dec 25, fmt-types-172; 148 doesn't use it): spread the turn along the muscle in that many steps, so a
    muscle on a big lift (the deltoid) stays one smooth piece instead of caving in (render/types_scene.py "bend")."""
    return {"part": part, "from": pt(part, a, group=ga), "to": pt(part, b, group=gb), **({"bend": bend} if bend else {}),
            **({"slide": True} if slide else {})}  # `slide` (opt-in): fibres run straight (render/types_scene.py "bend")


def move_show(parts, orient, frame, moves, muscles, working, pts, peak, notes, pin, focus, zoom, chart_t, **extra):
    s = {"model": "shoulder_mm", "parts": parts, "orient": list(orient), "frame": frame, "moves": moves,
         "pin": pin, "focus": focus, "zoom": zoom, "chart_t": chart_t,
         "organ": {"tissue": tissue(muscles), "glow": [glow_keys(working, pts, peak)], "notes": notes}, **extra}
    return s


def arm_keys(angle, kind, end):
    """The straight arm about the shoulder ball: kind 'flex' (forward), 'ext' (back), 'abd' (out to the side)."""
    def motion(t):
        a = angle(t)
        return about(TOP, rot(X, -a) if kind == "flex" else rot(X, a) if kind == "ext" else rot(Y, a))
    return keys_t(motion, end, TOP, np.eye(3))


def stops(*pts):
    return list(pts)


# 1. flexion: the arm swings forward and up (seen from the front and the right); the front of the deltoid glows
FLEX_PTS = stops((0, 0), (0.3, 0), (1.5, 90), (2.4, 90), (3.6, 0), (4.1, 0), (5.2, 90), (6.0, 90), (7.0, 0))
FLEX = move_show(
    [SCAP, CLAV, *ARM, "Manubrium of sternum", "First rib.r", CL_DELT], (12, 0, 55),
    [[-0.46, -0.4, 1.02], [0.06, 0.12, 1.48]],
    [{"parts": ARM, "pivot": xyz(TOP), "keys": arm_keys(lambda t: track(t, FLEX_PTS), "flex", 7.0)}],
    [CL_DELT], [CL_DELT], FLEX_PTS, 90,
    [note("ANTERIOR DELTOID", ["L3", "END"], pt(CL_DELT, [0.5, 0.0, 0.6]), [540, 1060], CREAM)],
    xyz((-0.1723, -0.0154, 1.3436)), xyz(TOP), 0.55, 1.8,
    spans=[span(CL_DELT, [0.5, 0.5, 0.85], [0.5, 0.5, 0.3], 0, 1)], clear_parts=ARM)

# 2. extension: the arm swings back (seen from behind and the right, the ribs ghosted); the latissimus dorsi glows
EXT_PTS = stops((0, 0), (0.3, 0), (1.4, 55), (2.3, 55), (3.4, 0), (3.9, 0), (4.9, 55), (5.7, 55), (6.8, 0))
EXT = move_show(
    [SCAP, *ARM, LAT, *RIBS], (8, 0, 118), [[-0.46, -0.2, 0.96], [0.06, 0.34, 1.48]],
    [{"parts": ARM, "pivot": xyz(TOP), "keys": arm_keys(lambda t: track(t, EXT_PTS), "ext", 6.8)}],
    [LAT], [LAT], EXT_PTS, 55,
    [note("LATISSIMUS DORSI", ["L3", "END"], pt(LAT, [0.5, 1.0, 0.5]), [540, 1060], CREAM)],
    pt(LAT, [0.5, 1.0, 0.6]), xyz((-0.15, 0.1, 1.2)), 0.65, 1.8,
    spans=[span(LAT, [0.5, 0.5, 0.92], [0.5, 0.5, 0.5], 1, 0)], ghost=RIBS, ghost_alpha=0.14, clear_parts=ARM)

# 3. abduction: the arm lifts out to the side (seen from the front); the deltoid's middle part and the supraspinatus glow
ABD_PTS = stops((0, 0), (0.3, 0), (1.6, 76), (2.5, 76), (3.7, 0), (4.2, 0), (5.4, 76), (6.2, 76), (7.2, 0))
ABD = move_show(
    [SCAP, CLAV, *ARM, "Manubrium of sternum", AC_DELT, SUPRA], (6, 0, 12),
    [[-0.54, -0.15, 1.1], [0.06, 0.15, 1.5]],
    [{"parts": ARM, "pivot": xyz(TOP), "keys": arm_keys(lambda t: track(t, ABD_PTS), "abd", 7.2)}],
    [AC_DELT, SUPRA], [AC_DELT, SUPRA], ABD_PTS, 76,
    [note("DELTOID", ["L3", "END"], pt(AC_DELT, [0.5, 0.0, 0.5]), [540, 1060], CREAM),
     note("SUPRASPINATUS", ["L4", "END"], pt(SUPRA, [0.4, 0.0, 0.6]), [560, 800], BLUE)],
    xyz((-0.2029, 0.0053, 1.3318)), xyz((-0.2, 0.03, 1.35)), 0.6, 2.0,
    spans=[span(AC_DELT, [0.5, 0.5, 0.88], [0.5, 0.5, 0.25], 0, 1), span(SUPRA, [0.1, 0.5, 0.5], [0.6, 0.5, 0.5], 1, 0)],
    clear_parts=ARM)

# 4. adduction: the raised arm comes back in to the side (seen from the front, the ribs ghosted); pectoralis major glows
ADD_PTS = stops((0, 76), (0.4, 76), (1.8, 0), (2.5, 0), (3.1, 76), (3.5, 76), (4.9, 0), (5.6, 0), (6.4, 76))
ADD = move_show(
    [SCAP, CLAV, *ARM, "Manubrium of sternum", "Body of sternum", *RIBS[:4], PEC_S, PEC_C], (6, 0, 12),
    [[-0.54, -0.2, 1.05], [0.06, 0.15, 1.5]],
    [{"parts": ARM, "pivot": xyz(TOP), "keys": arm_keys(lambda t: track(t, ADD_PTS), "abd", 6.4)}],
    [PEC_S, PEC_C], [PEC_S, PEC_C], ADD_PTS, 76,
    [note("PECTORALIS MAJOR", ["L3", "END"], pt(PEC_S, [0.5, 0.0, 0.5]), [540, 1060], CREAM)],
    xyz((-0.095, -0.1155, 1.2859)), xyz((-0.12, -0.05, 1.3)), 0.6, 0.6,
    spans=[span(PEC_S, [0.05, 0.5, 0.5], [0.6, 0.5, 0.5], 1, 0), span(PEC_C, [0.05, 0.5, 0.5], [0.6, 0.5, 0.5], 1, 0)],
    ghost=RIBS[:4], ghost_alpha=0.14, clear_parts=ARM)


# 5 and 6. rotation: the elbow bent to 90 at the side, the arm bone turns about its own length and the hand swings out
#    (external, negative) or in (internal, positive); the arm bone and the forearm are two groups
def rotation(spin_pts, end):
    flex = lambda t: 90.0  # the elbow is already bent to 90 when the shot opens
    return long_axis_moves("arm", [([HUM], "top"), (FOREARM, "far")], end, lambda t: track(t, spin_pts), flex)


ER_PTS = stops((0, 0), (0.9, 0), (1.9, -50), (2.8, -50), (3.9, 0), (4.4, 0), (5.4, -50), (6.2, -50), (7.2, 0))
ER = move_show(
    [SCAP, CLAV, HUM, *FOREARM, INFRA], (-62, 0, 155), [[-0.4, -0.3, 1.1], [0.02, 0.1, 1.46]],
    rotation(ER_PTS, 7.2), [INFRA], [INFRA], ER_PTS, 50,
    [note("INFRASPINATUS", ["L3", "END"], pt(INFRA, [0.5, 1.0, 0.5]), [540, 1060], CREAM)],
    pt(INFRA, [0.5, 1.0, 0.4]), xyz((-0.15, 0.05, 1.32)), 0.55, 2.2,
    spans=[span(INFRA, [0.1, 0.5, 0.5], [0.6, 0.5, 0.5], 1, 0)], clear_parts=[HUM, *FOREARM])

IR_PTS = stops((0, 0), (0.9, 0), (1.9, 50), (2.8, 50), (3.9, 0), (4.4, 0), (5.4, 50), (6.2, 50), (7.2, 0))
IR = move_show(
    [SCAP, CLAV, HUM, *FOREARM, SUBSC], (28, 0, -40), [[-0.4, -0.3, 1.1], [0.02, 0.1, 1.46]],
    rotation(IR_PTS, 7.2), [SUBSC], [SUBSC], IR_PTS, 50,
    [note("SUBSCAPULARIS", ["L3", "END"], pt(SUBSC, [0.5, 0.0, 0.5]), [540, 1060], CREAM)],
    pt(SUBSC, [0.5, 0.0, 0.4]), xyz((-0.12, 0.0, 1.32)), 0.55, 2.2,
    spans=[span(SUBSC, [0.1, 0.5, 0.5], [0.6, 0.5, 0.5], 1, 0)], clear_parts=[HUM, *FOREARM])


def shoulder_types():
    return [
        ty("flexion", "1/6 FLEXION", ["Flexion", "anterior deltoid"], "none",
           [f"{n(1)}, flexion.", "Your arm swings forward and up.",
            "A main mover is the front of the [deltoid](dˈɛltɔɪd)."], FLEX),
        ty("extension", "2/6 EXTENSION", ["Extension", "latissimus dorsi"], "none",
           [f"{n(2)}, extension.", "The opposite: your arm swings back.",
            "A main mover is the [latissimus dorsi](lætˈɪsɪməs dˈɔːɹsaɪ),", "the big muscle on your back."], EXT),
        ty("abduction", "3/6 ABDUCTION", ["Abduction", "deltoid, supraspinatus"], "none",
           [f"{n(3)}, abduction.", "Your arm lifts out to the side.",
            "The deltoid does most of the lifting,", "and the supraspinatus helps start it."], ABD),
        ty("adduction", "4/6 ADDUCTION", ["Adduction", "pectoralis major"], "none",
           [f"{n(4)}, adduction.", "The opposite: your arm comes back in.",
            "A main mover is the [pectoralis major](pˌɛktəɹˈeɪlɪs mˈeɪdʒɚ),", "the big muscle on your chest."], ADD),
        ty("external", "5/6 EXTERNAL", ["Ext. rotation", "infraspinatus"], "none",
           [f"{n(5)}, external rotation.", "With your elbow bent, your hand swings outward.",
            "A main mover is the [infraspinatus](ˌɪnfɹəspaɪnˈɑːtəs),", "on the back of your shoulder blade."], ER),
        ty("internal", "6/6 INTERNAL", ["Int. rotation", "subscapularis"], "none",
           [f"{n(6)}, internal rotation.", "The opposite: your hand swings in.",
            "A main mover is the subscapularis,", "on the front of your shoulder blade."], IR),
    ]


SEND148 = "Send this to your A&P study partner 💪"
SOURCES148 = ["https://www.kenhub.com/en/library/anatomy/the-shoulder-joint",
              "https://teachmeanatomy.info/upper-limb/joints/the-shoulder-joint/",
              "https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs"]
SHOULDER = ("shoulder_moves", {
    "id": "fmt-types-148", "scene": "parts",
    "for": "Gym-goers, physical-therapy, nursing and A&P students who have to name the shoulder's six movements and the "
           "muscle behind each. Three opposite pairs, each shown on a real 3D shoulder with its main mover glowing and "
           "the arm moving; the closing grid (movement and main muscle) is the study sheet. They send it to their A&P "
           "study partner.",
    "title": "6 basic movements of your shoulder, and a main muscle behind each",
    "question": "6 shoulder movements. Can you name the muscle behind each one?",
    "hook": "Six basic shoulder moves. Learn a main muscle behind each.",
    "hook_title": "6 SHOULDER MOVEMENTS",
    "intro": "Here are the 6 movements of your shoulder.", "skip_intro": True,
    "flash": ["flexion", "extension", "abduction", "adduction", "external"],
    "types": shoulder_types(),
    "outro": [SEND148.rsplit(" ", 1)[0] + "."],
    "grid_title": "SHOULDER MOVEMENTS AND THEIR MAIN MOVERS",
    "why": "Three pairs of opposite movements at the shoulder (glenohumeral) joint, with a main (prime) mover for each. "
           "Which muscle leads depends on arm position and load. Flexion: the clavicular (anterior) deltoid. Extension: "
           "the latissimus dorsi. Abduction: the deltoid's middle fibers, with the supraspinatus helping start it. "
           "Adduction: the pectoralis major. External rotation: the infraspinatus. Internal rotation: the subscapularis.",
    "hashtags": ["#anatomy", "#shoulder", "#anatomyandphysiology", "#physicaltherapy", "#gymtok"],
    "sources": SOURCES148, "credit": CREDIT, "send": SEND148, "music": "lofi-3",
    "caption_first": "Every way your shoulder moves, and the main muscle behind each one 💪",
    "caption_second": "Three pairs of opposite movements. Which muscle leads depends on arm position: these are the main movers.",
    "caption_extra": "Follow for the next one 👀",
    "goal": "study", "value": True, "flash_close": True, "caption_clear": True,
    "speed": 1.1, "line_gap": 0.26, "type_tail": 0.2, "outro_seconds": 0.64, "end_seconds": 1.2})

hook_copies(JOINTS[1], {"hinge": ({**xyz((-0.2386, 0.0131, 0.9859)), "group": 2}, (-0.22, 0.02, 1.2), 0.95),
                        "condyloid": ({**xyz((-0.2723, -0.0284, 0.8012)), "group": 1}, (-0.27, -0.01, 0.97), 0.8)}, False)
hook_copies(SHOULDER[1], {"flexion": (xyz((-0.1895, -0.0041, 1.3179)), (-0.15, -0.1, 1.6), 0.95),
                          "abduction": (xyz((-0.2086, 0.02, 1.2824)), (-0.2, 0.0, 1.62), 0.95),
                          "adduction": (xyz((-0.0892, -0.1086, 1.2213)), (-0.15, -0.05, 1.62), 0.95)}, True)

if __name__ == "__main__":
    for file, q in (JOINTS, SHOULDER):
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
