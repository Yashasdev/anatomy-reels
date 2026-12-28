"""Writes fmt-types-181 (banks/types/nerve_signs.json): "Rock, paper, scissors tests your nerves", the four hand
signs doctors use to check the arm's nerves (the bedside "rock, paper, scissors, OK" game after a child's elbow
fracture: Davidson, Injury 2003; BOAST and StatPearls). Each sign is made by the hand on the bones, the nerve it
checks lights along its real path (a glowing tube through the Z-Anatomy atlas's own centre line), and ONE main muscle
that nerve drives turns red:

    rock (a tight fist)                -> median nerve        -> flexor digitorum superficialis (bends the fingers)
    paper (fingers and wrist straight) -> radial nerve        -> extensor digitorum (deep branch / posterior
                                                                 interosseous nerve; straightens the fingers)
    scissors (index and middle spread) -> ulnar nerve         -> dorsal interossei (deep branch; spread the fingers)
    OK (thumb and index tips bend)     -> anterior interosseous nerve, a branch of the median -> flexor pollicis
                                          longus (bends the thumb tip), then the flexor digitorum
                                          profundus (the AIN drives its index part; the voice names it)

    python scripts/nerve_signs_bank.py

Model "hand_mm" (set 3's forearm and hand with the thumb's and fingers' movers). The nerves are the show's "nerves"
(render/types_scene.py's nerve block, fmt-types-145): their paths are the atlas curves' control points, read with
Blender from Z-Anatomy's Startup.blend on Dec 27 (the curves are not in any extracted model). Each tube stays still
(group 0): the radial nerve's deep branch ends at the back of the wrist, and the median's and ulnar's hand branches
stop in the palm, which never moves in the signs that show them, so no tube crosses a moving joint (no seam).
The long tendons are skinned to the bones (set 3's "skins"), so they bend with the fingers and the wrist.

Body coordinates (z up, -y front, the right side at -x), as fmt-types-148.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp_habits_bank import CREAM  # noqa: E402
from joints_shoulder_bank import G_ON, G_REST, GLOW, tissue  # noqa: E402
from moves_sequels_bank import TAIL, nth, types_of, view  # noqa: E402
from moves_set3_bank import ELBOW_END, FBONES, FINGERS4, FJ, FJP, PH_DIG, PH_INT, PH_SUP  # noqa: E402
from samples_dec26_bank import FIST_IN, fist_axis  # noqa: E402
from thumb_moves_bank import CMC, IP1, MCP1, PIVOTS as T_PIVOTS, THUMB, TIP1, thumb_pose  # noqa: E402
from value_b_bank import X, about, compact, keys_for, rot, xyz  # noqa: E402
from wrist_moves_bank import HAND_ONLY, MCP, N as PALM_N, WRIST  # noqa: E402
from writer_bank import BANK, CREDIT, pt  # noqa: E402

# ------------------------------------------------------------------------------------------------ the atlas nerves
# Control points of the Z-Anatomy curves (world = body coordinates), from the elbow down. Each list runs toward the
# hand, so a glow's "u" 0 is the elbow end.
MEDIAN = [(-0.1817, 0.0204, 1.1763), (-0.1925, 0.014, 1.1382), (-0.2016, 0.0137, 1.1189), (-0.2147, 0.0129, 1.0935),
          (-0.2251, 0.0132, 1.0657), (-0.2242, 0.0145, 1.0486), (-0.2219, 0.0123, 1.0339), (-0.2205, 0.0081, 1.0195),
          (-0.2231, 0.0015, 1.0024), (-0.2266, -0.0045, 0.9803), (-0.2406, -0.012, 0.9385), (-0.2567, -0.0277, 0.8674),
          (-0.2635, -0.0343, 0.836)]  # "Median nerve.r", through the carpal tunnel into the palm
MEDIAN_PALM_ATLAS = [[(-0.2635, -0.0343, 0.836), (-0.2719, -0.0359, 0.8276), (-0.2812, -0.036, 0.8199),
                (-0.2937, -0.0363, 0.8045), (-0.2994, -0.0408, 0.7892)],
               [(-0.2635, -0.0343, 0.836), (-0.2794, -0.0381, 0.8063), (-0.2855, -0.041, 0.7854)],
               [(-0.2635, -0.0343, 0.836), (-0.2653, -0.0356, 0.8037), (-0.266, -0.0442, 0.7772)]]
# ("Common palmar digital branches of median nerve.r": they end at the finger bases. Each stops 8 mm short here, so
# the knuckles' bones never close over it in a fist)


def short(path, by):
    p = [np.array(v) for v in path]
    d = p[-1] - p[-2]
    return [tuple(v) for v in p[:-1]] + [tuple(np.round(p[-1] - d / np.linalg.norm(d) * by, 4))]


MEDIAN_PALM = [short(p, 0.008) for p in MEDIAN_PALM_ATLAS]
AIN = [(-0.2147, 0.0129, 1.0935), (-0.2384, 0.0211, 1.0251), (-0.2421, 0.0128, 0.9929), (-0.2464, 0.0045, 0.9491),
       (-0.2493, -0.0039, 0.9167), (-0.2531, -0.0132, 0.8841)]  # "Anterior interosseous nerve of forearm.r"
MEDIAN_TOP = MEDIAN[:4]  # the median above the AIN's branch point (MEDIAN[3] = AIN[0])
RADIAL = [(-0.2339, 0.0369, 1.1809), (-0.2433, 0.02, 1.1386), (-0.2399, 0.0174, 1.1162), (-0.2337, 0.0165, 1.0917),
          (-0.2477, 0.022, 1.0739), (-0.2477, 0.0306, 1.063),  # "Radial nerve.r" to the elbow, its deep branch
          (-0.2427, 0.0299, 1.0434), (-0.2389, 0.0246, 1.021), (-0.2405, 0.019, 1.0045), (-0.2439, 0.0152, 0.9823),
          (-0.2469, 0.0086, 0.9493), (-0.2526, -0.007, 0.8958)]  # and "Posterior interosseous nerve of forearm.r"
ULNAR = [(-0.1786, 0.0368, 1.1828), (-0.1845, 0.0436, 1.1014), (-0.1895, 0.035, 1.048), (-0.1979, 0.0206, 0.9961),
         (-0.2146, 0.0043, 0.9444), (-0.2235, -0.0085, 0.9243), (-0.2328, -0.0141, 0.9), (-0.2369, -0.0189, 0.8831),
         (-0.2468, -0.0275, 0.8574), (-0.2484, -0.032, 0.8497),  # "Ulnar nerve.r", by the pisiform (Guyon's canal)
         (-0.2492, -0.0321, 0.8433), (-0.2516, -0.0328, 0.836), (-0.2638, -0.0278, 0.8356), (-0.2754, -0.032, 0.8374),
         (-0.2854, -0.0337, 0.8309)]  # its deep branch, arching across the palm to the interossei
NERVE_GLOW = [1.0, 0.36, 0.02]   # the lit nerve: glowing amber (red means muscle in this series)
PULSE = [1.0, 0.93, 0.7]         # a signal running down it
PALE = [0.62, 0.5, 0.3]  # unlit: a dull straw (the ivory of Dec 27 read as white plastic straws in the muted test)
R_TRUNK, R_BRANCH = 0.004, 0.003  # thicker than life (8 and 6 mm across), so it reads on a phone (as 145)


def later(spec, d):
    """A time spec moved d seconds later: "L2" + 0.35 -> "L2+0.35", "L2+0.1" + 1.1 -> "L2+1.2" (one offset, as
    anatomy.types.story_time reads it); a number stays a number."""
    if isinstance(spec, (int, float)):
        return round(spec + d, 3)
    base, _, off = spec.partition("+")
    v = round(float(off or 0) + d, 3)
    return f"{base}+{v}" if v > 0 else (f"{base}{v}" if v < 0 else base)


def taper(r):
    """A nerve that ends here thins over its last tenth, instead of stopping in a blunt knob."""
    return [[0.0, r], [0.9, r], [1.0, round(r * 0.45, 4)]]


def nerve(name, path, on, pulses=(), radius=R_TRUNK, rest=0.0, until="END"):
    """A nerve tube along `path`: pale until `on`, then lit amber; each pulse runs a bright signal down it (u 0 -> 1)."""
    pale = {"u": [0.0, 1.0], "keys": [[0.0, 1.0], [on, 1.0], [later(on, 0.35), 0.0]], "soft": 0.02, "color": PALE,
            "strength": 0.0}  # unlit: a dull straw, so the lighting up reads
    lit = {"u": [0.0, 1.0], "keys": [[0.0, 0.0], [on, 0.0], [later(on, 0.35), 1.0], [until, 1.0]], "soft": 0.02,
           "color": NERVE_GLOW, "strength": 1.0}
    runs = [{"centre": [[p, -0.15], [later(p, 1.1), 1.15]], "width": 0.1, "soft": 0.1, "color": PULSE, "strength": 6.0,
             "keys": [[0.0, 0.0], [later(p, -0.02), 0.0], [p, 1.0], [later(p, 1.1), 1.0], [later(p, 1.2), 0.0]]}
            for p in pulses]
    return {"name": name, "path": [list(v) for v in path], "radius": radius, "glow": rest, "glows": [pale, lit, *runs]}


# ------------------------------------------------------------------------------------------------ the hand's rig
# Groups: 1 the palm (carpals, metacarpals 2-5: it turns at the wrist for "paper"), 2-4 the thumb's bones, 5-16 the
# fingers' (index, middle, ring, little; three each). A pose is one flat dict: "wx" the wrist's extension (degrees),
# "t" the thumb's pose (thumb_moves_bank.thumb_pose), and per finger f its {"m", "p", "d"} bends, "w" (0 the shared
# axis, 1 its own converging one, as 179's fist) and "s" its spread (degrees about the palm's normal: - toward the thumb).
PALM = [p for p in HAND_ONLY if p not in THUMB and not any(p in FBONES[f] for f in FINGERS4)]
STRAIGHT = {"m": -8, "p": -14, "d": -8}  # (the atlas fingers rest a little curled, as set 3)
EXT_W = X  # the wrist extends about +X (fmt-types-163)


def chain(f, q):
    mcp, pip, dip = FJP[f]
    ax = fist_axis(f, q.get("w", 0))
    a = about(mcp, rot(PALM_N, q.get("s", 0)) @ rot(ax, q.get("m", 0)))
    b = a @ about(pip, rot(ax, q.get("p", 0)))
    c = b @ about(dip, rot(ax, q.get("d", 0)))
    return dict(zip(FBONES[f], (a, b, c)))


def hand_pose(p):
    """4x4 poses of every moving bone (palm, thumb, fingers) for one flat pose dict."""
    w = about(WRIST, rot(EXT_W, p.get("wx", 0)))
    out = {b: w for b in PALM}
    th = thumb_pose({k[2:]: v for k, v in p.items() if k.startswith("t_")})
    out.update({b: w @ th[b] for b in THUMB})
    for f in FINGERS4:
        out.update({b: w @ m for b, m in chain(f, {k[len(f) + 1:]: v for k, v in p.items() if k.startswith(f + "_")}).items()})
    return out


def flat(thumb=None, wx=0, **fingers):
    p = {"wx": wx, **{"t_" + k: v for k, v in (thumb or {}).items()}}
    for f, q in fingers.items():
        p.update({f"{f}_{k}": v for k, v in q.items()})
    return p


REST = flat(**{f: {"m": 8, "p": 14, "d": 6} for f in FINGERS4})  # a relaxed, half-open hand: each sign reads as a change
TIGHT = {"m": 80, "p": 95, "d": 60, "w": 1.0}  # a closed fist: the fingertips 8-15 mm from the palm's bones (FIST_IN left
# 20-27 mm, which read as a claw in the muted test)
THUMB_WRAP = {"a": 16.2, "b": -1.9, "s": 16.9, "m": 50.0, "i": 45.0}  # solved: the thumb's tip within 6 mm of a spot 12 mm in
# front of the index's and middle finger's middle bones, across them, 6 mm clear of every finger bone, its joints bent
# 50 and 45 at most (66.7 at the tip joint, or 60 at the knuckle, pushed the thumb's bones into each other; 179's
# THUMB_FIST stayed beside the fist)
ROCK = flat(THUMB_WRAP, **{f: TIGHT for f in FINGERS4[:3]}, fifth={**TIGHT, "d": 50})  # (the little finger's tip bone
# bent 60 ran into its middle bone)
PAPER = flat({"b": -10}, wx=24, **{f: STRAIGHT for f in FINGERS4})
SCISSORS = flat({"b": 5, "a": 35, "m": 40, "i": 10}, second={**STRAIGHT, "s": -13}, third={**STRAIGHT, "s": 10},
                fourth=FIST_IN, fifth=FIST_IN)
OK = flat({"a": 25.6, "b": -5.6, "m": 17.9, "i": 37.3}, second={"m": 49.3, "p": 29.3, "d": 54.4, "w": 1.0},
          third=STRAIGHT, fourth=STRAIGHT, fifth=STRAIGHT)  # solved: the tips' bones 1.2 mm apart (the circle closes), both bent


def hand_moves(stops):
    """Every moving bone keyed from the stops [(t, flat pose)]: both ends of each stretch, 20 a second while it moves."""
    palm = {"parts": PALM, "pivot": xyz(WRIST), "keys": keys_for(lambda q: hand_pose(q)[PALM[0]], stops, WRIST)}
    thumb = [{"parts": [b], "pivot": xyz(T_PIVOTS[b]), "keys": keys_for(lambda q, b=b: hand_pose(q)[b], stops, T_PIVOTS[b])}
             for b in THUMB]
    fingers = [{"parts": [b], "pivot": xyz(piv), "keys": keys_for(lambda q, b=b: hand_pose(q)[b], stops, piv)}
               for f in FINGERS4 for b, piv in zip(FBONES[f], FJP[f])]
    return [palm, *thumb, *fingers]


SKIN_BONES = ([[0, xyz(WRIST), xyz(ELBOW_END)], [1, xyz(WRIST), xyz(CMC)], *[[1, xyz(WRIST), xyz(MCP[f])] for f in FINGERS4],
               [2, xyz(CMC), xyz(MCP1)], [3, xyz(MCP1), xyz(IP1)], [4, xyz(IP1), xyz(TIP1)]]
              + [[5 + 3 * i + j, xyz(FJ[f][j]), xyz(FJ[f][j + 1])] for i, f in enumerate(FINGERS4) for j in range(3)])
FDS = ["Humero-ulnar head of flexor digitorum superficialis muscle.r", "Radial head of flexor digitorum superficialis muscle.r"]
EDC, DORSAL = "Extensor digitorum muscle.r", "Dorsal interossei muscles of hand.r"
FPL, FDP = "Flexor pollicis longus muscle.r", "Flexor digitorum profundus muscle.r"
ARM = ["Humerus.r", "Radius.r", "Ulna.r"]
SEE = 0.75  # the red muscle stays see-through enough for the lit nerve under it to show
NERVE_N, MUSCLE_N = [255, 186, 72], [255, 128, 112]  # label colours: the nerve's amber, the muscle's red


def label(text, when, pin, place, color):
    return {"text": text, "when": list(when), "pins": [pin], "place": list(place), "color": list(color)}


def muscle_glow(parts, on, until="END"):
    return {"parts": parts, "color": GLOW, "keys": [[0, G_REST], [on, G_REST], [later(on, 0.4), G_ON], [until, G_ON]]}


def sign_show(orient, box, focus, stops, muscles, nerves, notes, pin, glow_on, zoom=0.9, chart_t=2.4, clear=None):
    return {"model": "hand_mm", "parts": [*ARM, *HAND_ONLY, *muscles], "orient": list(orient), "frame": box,
            "moves": hand_moves(stops), "pin": pin, "focus": xyz(focus), "zoom": zoom, "chart_t": chart_t,
            "clear_parts": list(clear or HAND_ONLY), "nerves": nerves,
            "skins": [{"part": m, "bones": SKIN_BONES} for m in muscles],
            "organ": {"tissue": tissue(muscles), "alpha": {m: SEE for m in muscles},
                      "glow": [muscle_glow(muscles, glow_on)], "notes": list(notes)}}


# Each step: the hand makes its sign on line 1 and holds it; the nerve lights on line 2 with a signal running down it;
# on line 3 the muscle turns red as it's named, the hand lets go and makes the sign again (the muscle doing the work),
# with a second signal down the nerve.
def fingers_of(sign):
    """The sign's fingers with the thumb still at rest (a thumb that wraps the fingers moves after them, and lets go
    first, or it passes through them)."""
    return {k: v for k, v in sign.items() if not k.startswith("t_")}


def sign_stops(sign, again, thumb_last=False):
    if not thumb_last:
        return [(0, REST), (0.25, REST), (1.05, sign), (again, sign), (again + 0.45, REST), (again + 0.6, REST),
                (again + 1.3, sign)]  # (it holds after the last key)
    f = fingers_of(sign)
    return [(0, REST), (0.25, REST), (0.8, f), (1.15, sign), (again, sign), (again + 0.25, f), (again + 0.55, REST),
            (again + 0.65, REST), (again + 1.15, f), (again + 1.45, sign)]


BOX = [[-0.34, -0.1, 0.69], [-0.2, 0.05, 0.99]]  # the hand and the forearm's far half, fingers up
FOCUS = (-0.27, -0.03, 0.82)
LOW_FOCUS = (-0.27, -0.03, 0.8)  # paper and OK: the hand about 60 px lower, so the fingertips keep 20 px clear
# of the step name and its icon (the 181 review: "4/4 OK" sat on the index tip, the paper icon on the thumb tip)
PALM_SIDE = view(180, 6, 180)  # the palm side to us, fingers up (tipped over, the model shows its other side)
BACK = view(0, 6, 180)         # the back of the hand and forearm, fingers up
BACK_THUMB = view(45, 6, 180)   # the back, turned so the wrist's bend back shows
BACK_PINKY = view(-35, 6, 180)  # the back from the little finger's side: the dorsal interossei between the long bones
PALM_PINKY = view(165, 6, 180)  # the palm side, a little toward the little finger: the ulnar nerve's deep branch crosses
# the palm in front of the interossei (from the back it hid behind the long bones, in the muted test)
FIST_FRONT = view(185, 45, 180)  # the palm side from above: the knuckle row with the fingers folded under it (a fresh
# helper ranked it 2nd of 5 as a closed fist, after a straight-down view that hid the forearm's nerve and muscle;
# view(200, 6) read as a claw in the muted tests, view(240) as a side-on lump in the review)
THUMB_SIDE = view(220, 6, 180)  # the palm side turned toward the thumb: the OK circle opens to us, the fist reads
AGAIN = {"rock": 3.14, "paper": 3.99, "scissors": 4.02, "ok": 7.15}  # (seconds after the event: line 3's start, from beats)

MEDIAN_PIN = tuple(MEDIAN[11])  # above the wrist, seen through the see-through
# superficial flexor over it (from this view the folded fingers hide the nerve in the palm)
ROCK_SHOW = sign_show(FIST_FRONT, BOX, FOCUS, sign_stops(ROCK, AGAIN["rock"], thumb_last=True), FDS,
                      [nerve("Median nerve", MEDIAN, "L2", ("L2+0.1", "L3")),
                       *[nerve(f"Median nerve palm {i + 1}", p, "L2+0.9", ("L2+1.0", "L3+0.9"), taper(R_BRANCH))
                         for i, p in enumerate(MEDIAN_PALM)]],
                      [label("MEDIAN\nNERVE", ["L2", "END"], xyz(MEDIAN_PIN), [240, 610], NERVE_N),
                       label("FLEXOR\nDIGITORUM\nSUPERFICIALIS", ["L3", "END"], pt(FDS[0], [0.493, 0.375, 0.58], follow=True),
                             [740, 1130], MUSCLE_N)],
                      pt("Third metacarpal bone.r", [0.5, 0.0, 0.5]), "L3")
PAPER_SHOW = sign_show(BACK_THUMB, BOX, LOW_FOCUS, sign_stops(PAPER, AGAIN["paper"]), [EDC],
                       [nerve("Radial nerve", RADIAL, "L2", ("L2+0.1", "L3"), taper(R_TRUNK))],
                       [label("RADIAL\nNERVE", ["L2", "END"], xyz(RADIAL[11]), [262, 1172], NERVE_N),
                        label("EXTENSOR\nDIGITORUM", ["L3", "END"], pt(EDC, [0.648, 0.539, 0.372], follow=True), [262, 1040], MUSCLE_N)],
                       pt("Third metacarpal bone.r", [0.5, 1.0, 0.5]), "L3")
SCISSORS_SHOW = sign_show(PALM_PINKY, BOX, FOCUS, sign_stops(SCISSORS, AGAIN["scissors"], thumb_last=True), [DORSAL],
                          [nerve("Ulnar nerve", ULNAR, "L2", ("L2+0.1", "L3"), taper(R_TRUNK))],
                          [label("ULNAR\nNERVE", ["L2", "END"], xyz(ULNAR[8]), [255, 1000], NERVE_N),
                           label("DORSAL\nINTEROSSEI", ["L3", "END"], pt(DORSAL, [0.15, 0.4, 0.6], follow=True), [256, 430], MUSCLE_N)],
                          pt("Third metacarpal bone.r", [0.5, 1.0, 0.5]), "L3", zoom=1.15)  # (wider: room for the
# labels beside the hand)
OK_SHOW = sign_show(THUMB_SIDE, BOX, LOW_FOCUS, sign_stops(OK, AGAIN["ok"]), [FPL],
                    [nerve("Median nerve above", MEDIAN_TOP, "END+9", until="END+10"),  # never lit: the AIN alone is the nerve named
                     nerve("Anterior interosseous nerve", AIN, "L2", ("L2+0.1", "L3", "L4"),
                           taper(R_TRUNK))],
                    [label("ANTERIOR\nINTEROSSEOUS\nNERVE", ["L2", "END"], xyz(AIN[5]), [284, 420], NERVE_N),
                     label("FLEXOR\nPOLLICIS LONGUS", ["L3", "L4"], pt(FPL, [0.85, 0.768, 0.55], follow=True), [710, 1150], MUSCLE_N)],
                    pt("Second metacarpal bone.r", [0.5, 0.0, 0.5]), "L3")
# Line 4 ("and the deep flexor that bends your index tip"): the flexor digitorum profundus turns red too, with a third
# signal down the nerve (the atlas has one mesh for all four of its fingers, so the whole muscle lights; the muted test
# found an index tip with no red while the voice named its muscle).
OK_SHOW["parts"].append(FDP)
OK_SHOW["skins"].append({"part": FDP, "bones": SKIN_BONES})
OK_SHOW["organ"]["tissue"][FDP] = "myocardium"
OK_SHOW["organ"]["alpha"][FDP] = 0.5  # fainter than the others: the nerve runs behind it
OK_SHOW["organ"]["glow"].append(muscle_glow([FDP], "L4"))
OK_SHOW["organ"]["notes"].append(label("FLEXOR\nDIGITORUM\nPROFUNDUS", ["L4", "END"], pt(FDP, [0.8, 0.3, 0.45], follow=True),
                                       [720, 1110], MUSCLE_N))  # (below the flexor pollicis longus's place: it hands over)
# (No camera push: paper stays at its line-1 framing, hand and forearm filling the frame; the 181 review found the
# eased-back shot's hand too small.)
SHOWS = {"rock": ROCK_SHOW, "paper": PAPER_SHOW, "scissors": SCISSORS_SHOW, "ok": OK_SHOW}

# The hook: it opens on the finished fist (frame one reads as rock), then paper, then scissors (no wrist turn, so every
# nerve stays put), all nerves lit. The thumb lets go before the fingers open (it wraps them).
OPEN = flat(**{f: STRAIGHT for f in FINGERS4})
HOOK_STOPS = [(0, ROCK), (0.5, ROCK), (0.62, fingers_of(ROCK)), (0.85, OPEN), (1.45, OPEN), (1.65, fingers_of(SCISSORS)),
              (1.8, SCISSORS), (4.9, SCISSORS), (5.05, fingers_of(SCISSORS)), (5.5, OPEN), (6.2, OK)]  # then, on
# the intro line ("... The last one is easy to miss.", from 3.5 s), the same hand makes the OK sign (the 181 render's intro cut to
# a close-up with the scissors icon on it: the whole hook now stays in this one framing; it holds OK to the first step)
ALL_NERVES = [nerve("Median nerve", MEDIAN, 0, ()), *[nerve(f"Median nerve palm {i + 1}", p, 0, (), taper(R_BRANCH))
                                                     for i, p in enumerate(MEDIAN_PALM)],
              nerve("Anterior interosseous nerve", AIN, 0, (), taper(R_TRUNK)),
              nerve("Radial nerve", RADIAL, 0, (), taper(R_TRUNK)), nerve("Ulnar nerve", ULNAR, 0, (), taper(R_TRUNK))]
for _n in ALL_NERVES:
    _n["glows"][0]["keys"], _n["glows"][1]["keys"] = [[0.0, 0.0], [60.0, 0.0]], [[0.0, 1.0], [60.0, 1.0]]
PHALANGES = [b for f in FINGERS4 for b in FBONES[f]]  # (the thumb, low beside the palm in paper, may meet the captions)
HOOK_FOCUS = (-0.27, -0.03, 0.70)  # the fingers' middle: the hand sits under the 3-line title (the 181 review: the title
# hid paper and scissors), its palm and wrist may run behind the hook's captions
HOOK_BOX = [[-0.34, -0.1, 0.63], [-0.2, 0.05, 0.92]]  # empty room above the fingertips (for the title), less forearm
HOOK_VIEW = view(40, 20, 180)  # the back turned toward the thumb, a little from above: the fist's fingers curl in profile
# (straight from the back it read as stubby fingers or a flat "4" to fresh muted helpers), the flat hand and the V still read
HOOK = {**sign_show(HOOK_VIEW, HOOK_BOX, HOOK_FOCUS, HOOK_STOPS, [], ALL_NERVES, [], pt("Third metacarpal bone.r", [0.5, 1.0, 0.5]),
                    0, zoom=1.0, clear=PHALANGES)}  # close: the hand fills the room under the title
HOOK.pop("skins")
HOOK_ICONS = [[0, "rock", [800, 960]], [0.7, "paper", [800, 960]], [1.65, "scissors", [800, 960]], [4.9, None, None],
              [6.0, "ok", [800, 960]]]  # each sign's icon only while its sign is made (none as scissors becomes OK)
# beside the hand as the sign forms (the rock's from frame 0): the 181 review's answer to a bone fist that reads as a claw

PH_ULN = "[ulnar](ˈʌlnɚ)"
PH_IOS = "[interosseous](ˌɪntɚɹˈɑːsiəs)"
PH_POLL, PH_LONG = "[pollicis](pˈɑːlɪsɪs)", "[longus](lˈɔŋɡʌs)"


def lines():
    return {
        "rock": [f"{nth(1, 4)}, rock: a tight fist.", "That checks your median nerve,",
                 f"driving the flexor {PH_DIG} {PH_SUP},", "a main muscle that curls your fingers."],
        "paper": [f"{nth(2, 4)}. Paper: your hand flat, wrist and fingers straight.", "That checks your radial nerve.",
                  f"Its deep branch drives the extensor {PH_DIG},", "which straightens your fingers."],
        "scissors": [f"{nth(3, 4)}, scissors: spread two fingers into a V.", f"That checks your {PH_ULN} nerve.",
                     f"It drives the dorsal {PH_INT}, between your hand bones,", "which spread your fingers apart."],
        "ok": [f"{nth(4, 4)}. OK: a circle with your thumb and index tips.",
               f"That checks the anterior {PH_IOS} nerve, a branch of the median.",
               f"It drives the flexor {PH_POLL} {PH_LONG}, which bends your thumb tip,",
               "and the deep flexor that bends your index tip.",
               "It carries no skin feeling, so a touch test misses it."]}


CHART = {"rock": ["1/4 ROCK", "MEDIAN", "Rock", "flexor digitorum superficialis"],  # (the grid's cells, "chart_lead":
         "paper": ["2/4 PAPER", "RADIAL", "Paper", "extensor digitorum"],  # the nerve big in amber, the sign and its
         "scissors": ["3/4 SCISSORS", "ULNAR", "Scissors", "dorsal interossei"],  # icon, the muscle smaller; the
         "ok": ["4/4 OK", "ANTERIOR\nINTEROSSEOUS", "OK sign", "flexor pollicis longus"]}  # 181 review)
CHART_T = {"rock": "L4-0.5", "paper": "L3+1.35", "scissors": "L3+1.6", "ok": "L3-1.1"}  # each grid picture's moment:
# the sign made, its nerve fully lit and no signal running (the first render's chart_t 2.4 came before line 2 for three
# of the four, so only Rock's nerve was lit)
CHART_KEEP = {"rock": 0.64, "paper": 0.85, "scissors": 0.6, "ok": 0.9}  # the top of each grid picture kept: the
# hand bigger, enough forearm for its nerve
CHART_ROTATE = {"paper": -45, "ok": -35}  # paper's radial and the OK sign's AIN run in the forearm, well below the hand:
# turned diagonal (as the fist already is), the hand and that stretch of forearm fill the wide cell
CHART_NERVE, CHART_ALPHA = 2.0, 0.15  # the grid's nerves twice as thick (at cell size the video's 8 mm tube read as a
# hairline) and its muscles fainter, so paper's radial and the OK sign's AIN show through the muscle over them
PLACES = {"rock": [[360, 390], 1], "paper": [[120, 400], 1], "scissors": [[500, 330], 1], "ok": [[670, 340], 1]}  # in
# empty space, off the hand and its lit muscle (the 181 review: three step names sat on the fingertips), with room
# for the sign's icon after each name
WHY = ("Rock, paper, scissors (plus OK) is a quick bedside check of the arm's main nerves, used especially after a "
       "child's supracondylar (elbow) fracture, where guidelines (BOAST) ask for each nerve to be examined and recorded. "
       "Rock, a tight fist, checks the median nerve: it supplies the flexor digitorum superficialis, which bends the "
       "fingers. Paper, fingers and wrist straight out, checks the radial nerve: its deep branch (the posterior "
       "interosseous nerve) supplies the extensor digitorum, which straightens the fingers. Scissors, the index and "
       "middle fingers spread into a V, checks the ulnar nerve: its deep branch supplies the dorsal interossei, which "
       "spread the fingers. The OK sign checks the anterior interosseous nerve, a purely motor branch of the median "
       "nerve: it supplies the flexor pollicis longus (bending the thumb's tip) and the index (and middle) part of the "
       "flexor digitorum profundus (bending the fingertip), so a weak nerve gives a flat pinch instead of a round O. "
       "Because it carries no sensation, a touch test cannot pick up an injury to it. These are quick motor checks, "
       "not a full examination, and not a way to diagnose yourself.")
ITEM = {
    "id": "fmt-types-181", "scene": "parts",
    "for": "A&P, nursing, PA, PT and premed students learning the upper limb's nerves: each sign of the game doctors use "
           "after a child's elbow fracture is made on a real 3D hand while its nerve lights along its path and the muscle "
           "it drives turns red. They try the signs as they watch, keep the closing grid as the study sheet, and send it "
           "to the friend who always throws rock.",
    "title": "Rock, paper, scissors tests your nerves: the 4 hand signs doctors use",
    "question": "Which of the four signs checks your funny-bone nerve?",
    "hook": "Rock, paper, scissors can test your nerves. Try it with me.",
    "hook_title": "ROCK PAPER SCISSORS NERVE TEST", "hook_title_scale": 1.135,  # 3 lines (ROCK PAPER / SCISSORS /
    # NERVE TEST) at 118 px, the largest that keeps ROCK PAPER inside the 840 px width (at 120, 4 lines)
    "intro": "Doctors check your arm's nerves with these 4. The last one is easy to miss.",
    "intro_on_hook": True,  # (the intro line plays on over the hook's hand, which makes the OK sign: the 181 render's
    # intro shot, a close-up on step 1's fist, kept the scissors icon on the hand)
    "hook_shows": {"signs": {"label": "", "sound": "none", "own": True, "show": HOOK}},
    "flash": ["signs"], "flash_single": True, "flash_close": True,  # (the hook framed on HOOK_FOCUS at its own zoom)
    "types": [{**t, "icon": t["name"], "chart_keep": CHART_KEEP[t["name"]],  # each name ends in its sign
               **({"chart_rotate": CHART_ROTATE[t["name"]]} if t["name"] in CHART_ROTATE else {}),
               "show": {**t["show"], "chart_t": CHART_T[t["name"]], "chart_nerve_scale": CHART_NERVE,
                        "chart_alpha": CHART_ALPHA}}
              for t in types_of(CHART, lines(), SHOWS, PLACES)],
    "chart_lead": True, "hook_caption_y": 1505,  # (the hook's caption on the forearm, off the fist and thumb)
    "hook_icons": HOOK_ICONS,
    "outro": ["Send this to the friend who always throws rock."],
    "grid_title": "4 SIGNS, 4 NERVES", "why": WHY,
    "hashtags": ["#anatomy", "#nerves", "#anatomyandphysiology", "#nursingstudent", "#premed"],
    "sources": ["https://doi.org/10.1016/S0020-1383(02)00102-X",  # Davidson, Rock-paper-scissors, Injury 2003
                "https://www.medschool.umaryland.edu/em/cme/umem-educational-pearls/?id=3606",
                "https://pubmed.ncbi.nlm.nih.gov/30247831/",  # StatPearls: Anterior Interosseous Syndrome
                "https://www.ncbi.nlm.nih.gov/books/NBK536922/"],  # StatPearls: the hand's interossei
    "credit": CREDIT, "send": "Send this to the friend who always throws rock ✊", "music": "lofi-3",
    "caption_first": "Rock, paper, scissors, OK: the four hand signs doctors use to check your arm's nerves ✊✋✌️👌",
    "caption_second": "Rock: median nerve. Paper: radial nerve. Scissors: ulnar nerve. OK: the anterior interosseous "
                      "nerve, a branch of the median. A quick check used after elbow fractures in kids, not a way to "
                      "diagnose yourself.",
    **TAIL}

if __name__ == "__main__":
    path = BANK / "nerve_signs.json"
    path.write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {ITEM['id']} {ITEM['title']}")
