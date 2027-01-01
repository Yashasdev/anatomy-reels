"""Writes fmt-types-194 (banks/types/quad_moves.json): "Try your 4 quads: what each one does". The viewer feels each
part of the quadriceps with a try-it while it lights red on a real 3D hip, thigh and leg (model "leg_mm"), sitting:
  1/4 rectus femoris     lift one knee toward your chest, twice (the only quad that crosses the hip, so it helps lift
                         the thigh; OpenStax: "it also assists in raising the knee"), from the hip bone to the kneecap
  2/4 vastus lateralis   straighten your knee, a hand on your outer thigh, twice (the biggest of the four, outer side)
  3/4 vastus medialis    straighten your leg all the way and tighten your thigh, twice (the teardrop above the inside of
                         the knee; its lowest fibres help keep the kneecap on track)
  4/4 vastus intermedius the rectus femoris fades away to show it underneath; all four straighten the knee (a kick, twice)
then the study-sheet grid (fmt-types-187/188/190/191's pattern). Not fmt-types-73 (it only named them) nor 188 (the squat:
the quadriceps as one group with the glute max); this one is what each part does, felt on yourself.

    python scripts/quad_moves_bank.py

The rig is 188's seated leg (its quadriceps spans, kneecap glide and patellar ligament, approved): the pelvis is still
group 0 and held where 188's SIT puts it ("root_keys"); seen from the pelvis the thigh bends h degrees at the hip (90 =
level on the seat) and the shin k degrees at the knee (90 = hanging, 0 = straight), the kneecap gliding with the knee.
Facts: checks/fmt-types-194-facts.json (OpenStax A&P 2e 11.6, Kenhub, TeachMeAnatomy, Ward et al. 2009, peer-reviewed
papers). Never "vastus medialis works only at the end of straightening" (disputed); never "rectus femoris lifts your
knee" alone (it helps; iliopsoas is the main hip flexor from a seated start).
Red (the 148/177 material) only on the named muscle; bones white; amber only in the closing grid.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from moves_sequels_bank import ANKLE, FOOT, HIP, KNEE, LEG, LEG_F, PELVIS, QUADS, SHIN, TAIL, THIGH, move_show, types_of, view  # noqa: E402
from squat_moves_bank import (CLIP_QUADS, KNEE_ROLL, FRAME, PATELLAR, SPAN_RF, SPAN_V, TOP, kneecap_on, planted, seat,  # noqa: E402
                              vasti_helper)
from value_b_bank import X, Z, about, compact, keys_t, rot, track, xyz  # noqa: E402
from writer_bank import BANK, CREDIT, pt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from anatomy.types import NUMBER_PH  # noqa: E402

FEMUR, PATELLA = THIGH
RF, VL, VM, VI = QUADS
E, E4 = np.eye(3), np.eye(4)
END = 18.0  # (the moves' keys run this long after each step's event; every pose holds after its last stop)
CELL_T = 16.5  # the closing grid's cells are posed at this time (past every step's last stop, inside END: past END a
# show holds its last key, 191's lesson)


def nth(i, of=4):
    return f"[{i}/{of}]({NUMBER_PH[i]})"


# ---------------------------------------------------------------------------------------------------- the rig
W = planted(0, 90, 90)[2]  # the pelvis where 188's SIT holds it (the world), still for the whole video


def rel_pose(h, k):
    """Seen from the pelvis: the thigh bent h degrees at the hip (90: level on the seat), the shin k degrees at the knee
    (90: hanging, 0: straight), turned about the thigh bone's round back end (188's KNEE_ROLL: the hook tucks the heel
    back past 90, where about KNEE the rigid bones ran into each other), the kneecap gliding with it (188's kneecap_on)."""
    thigh = about(HIP, rot(X, -h))
    w = min(1.0, max(0.0, (k - 90.0) / 10.0))  # (at 90 and straighter: about 188's KNEE, as its kick; about KNEE_ROLL the
    # drawn patellar ligament ran 3-4% into the shin bone as the knee straightened, pointer_check round 1)
    shin = thigh @ about(KNEE + w * (KNEE_ROLL - KNEE), rot(LEG_F[:, 0], k))
    return thigh, shin, kneecap_on(thigh, k)


CELL_VIEWS = {"rf": (60, 35), "vl": (95, 25), "vm": (-60, 35), "vi": (60, 35)}  # the closing grid's cells: the seated
# leg from its outer front (the outer side for the vastus lateralis, the inner front for the vastus medialis, which faces
# in), so each cell is the hip bone, the thigh, the bent knee with the kneecap and the shin hanging (stills round 1: from
# above, (60, 75), the shin pointed away and the thigh with the hip piece read as an arm; round 2, from the side, the
# muted helpers found the four too alike; numpy, checks/s194/cellprev2.py: 4-7% of each cell red)
CELL_AT = np.array([-0.09, -0.02, 0.62])  # (rest body: mid-thigh, what the cell turns about)


def sit_pose(hip=None, knee=None, view_=None, cell_view=None, slide=None):
    """hip, knee: [(t, degrees)] stops (None: 90). pose(t) = world 4x4s {"pelvis", "thigh", "shin", "foot", "kneecap"}.
    view_: the step's (yaw, pitch); from CELL_T - 1 on, the model sits at rest turned so that, through the step's own
    camera, it is seen from cell_view (193's cell_pose). slide: [(t, metres)] stops: the kneecap pulled up along the
    thigh bone that far (the hook's thigh tightened, the knee straight; the vasti's tendon ends follow it, 188's helper)."""
    turn = None
    if view_ is not None:
        r = screen(*view_).T @ screen(*cell_view)
        turn = about((W @ [*CELL_AT, 1.0])[:3], r)

    def pose(t):
        if turn is not None and t >= CELL_T - 1.0:
            thigh, shin, cap = rel_pose(90.0, 90.0)
            w = turn @ W
            return {"pelvis": w, "thigh": w @ thigh, "shin": w @ shin, "foot": w @ shin, "kneecap": w @ cap}
        thigh, shin, cap = rel_pose(track(t, hip) if hip else 90.0, track(t, knee) if knee else 90.0)
        if slide:
            cap = cap.copy()
            cap[:3, 3] += thigh[:3, :3] @ THIGH_UP * track(t, slide)
        return {"pelvis": W, "thigh": W @ thigh, "shin": W @ shin, "foot": W @ shin, "kneecap": W @ cap}
    return pose


def rel(pose, part):
    return lambda t: np.linalg.inv(pose(t)["pelvis"]) @ pose(t)[part]


def moves_for(pose):
    """188's five groups (1 shin, 2 thigh, 3 foot, 4 kneecap, 5 the vasti's helper), so its spans fit unchanged."""
    return [{"parts": SHIN[:2], "pivot": xyz(ANKLE), "keys": keys_t(rel(pose, "shin"), END, ANKLE, E)},       # 1
            {"parts": [FEMUR], "pivot": xyz(HIP), "keys": keys_t(rel(pose, "thigh"), END, HIP, E)},           # 2
            {"parts": FOOT, "pivot": xyz(ANKLE), "keys": keys_t(rel(pose, "foot"), END, ANKLE, E)},           # 3
            {"parts": [PATELLA], "pivot": xyz(KNEE), "keys": keys_t(rel(pose, "kneecap"), END, KNEE, E)},     # 4
            {"parts": [], "pivot": xyz(HIP), "keys": keys_t(vasti_helper(pose), END, HIP, E)}]               # 5


SPANS = {RF: SPAN_RF, **{v: s for v, s in zip((VL, VM, VI), SPAN_V)}}
ON = [(0, 1), (60, 1)]
BONES = [*PELVIS, *LEG]


def show(pose, muscles, lit, yaw, pitch, zoom, focus, bones=None, **extra):
    """One step's show: the pelvis and right leg sitting on a bench, its muscles red (only `lit` glows), 188's
    patellar ligament and the floor's contact shadow under the resting foot. bones: the bones shown (BONES)."""
    bones = bones or BONES
    sole = np.array([-0.10, -0.02, 0.0090, 1.0])
    at = (np.linalg.inv(W) @ pose(0.0)["foot"] @ sole)[:3]
    floor = {"at": {"xyz": [round(float(v), 4) for v in at], "group": 0}, "r": [0.06, 0.12], "group": 0}
    s = move_show("leg_mm", [*bones, *muscles], view(yaw, pitch), FRAME, moves_for(pose), muscles, lit, ON, 1, [],
                  pt(lit[0], [0.5, 0.5, 0.5]), xyz(focus), zoom, 1.7, clear_parts=[*bones, *muscles],
                  spans=[SPANS[m] for m in muscles], root_keys=keys_t(lambda t: pose(t)["pelvis"], END, HIP, E), root_pivot=xyz(HIP),
                  floor=floor, **extra)
    s["organ"]["clip"] = {m: CLIP_QUADS for m in muscles}
    s["bands"] = [PATELLAR]
    s["props"] = [seat(0, W)]
    s["steady_cam"] = {"zoom": zoom, "turn": 0, "focus": xyz(focus)}
    return s


# ---------------------------------------------------------------------------------------------------- the framing
PX_M = 950.0  # screen pixels per metre at steady zoom 1 (188's frame box)
ROOM = (940.0, 830.0)  # between the step tag (y 480) and the captions' clearance (1327), in px across and up
FOCUS_X, FOCUS_Y, ROOM_Y = 475.0, 826.0, 903.0
KEY = {"pelvis": [(-0.135, 0.0, 1.0), (-0.12, -0.05, 0.93), (-0.03, 0.09, 0.97), (-0.045, 0.04, 0.80),
                  (0.135, 0.0, 1.0), (0.12, -0.05, 0.93), (0.0, 0.095, 0.9),
                  (-0.13, -0.05, 0.97), (0.13, -0.05, 0.97), (-0.11, 0.06, 1.012), (0.11, 0.06, 1.012),
                  (-0.06, 0.085, 0.99), (0.06, 0.085, 0.99), (0.045, 0.04, 0.80)],  # (both crests' front and back:
       # pointer_check round 1 found the left hip bone's crest under the step tag and the hook title)
       "thigh": [(-0.149, 0.012, 0.835), (-0.032, 0.035, 0.465), (-0.05, 0.059, 0.453), (-0.14, 0.03, 0.46),
                 (-0.10, -0.05, 0.62)],  # (and the quadriceps' front, mid-thigh)
       "kneecap": [(-0.092, -0.019, 0.453)],
       "hip": [(-0.1065, -0.0094, 0.9047), (-0.15, 0.01, 0.83), (-0.13, -0.03, 0.97)],  # (the rectus femoris' start,
       # the bump at the thigh bone's top, the hip bone's front crest: a push-in keeps where the thigh starts)
       "shin": [(-0.08, 0.092, 0.035), (-0.083, -0.135, 0.014), (-0.143, -0.097, 0.012), (-0.054, 0.032, 0.075),
                (-0.084, -0.005, 0.399)]}


THIGH_UP = (np.array(HIP) - np.array(KNEE)) / np.linalg.norm(np.array(HIP) - np.array(KNEE))  # (rest: the thigh bone's
# long axis, knee to hip, the way the kneecap is pulled)


def screen(yaw, pitch):
    return rot(X, pitch) @ rot(Z, yaw)


def points(pose, t, parts=("pelvis", "thigh", "kneecap", "shin")):
    P = pose(t)
    on = {"hip": "pelvis", "hooktop": "thigh", "hookshin": "shin"}
    return [(P[on.get(k, k)] @ [*p, 1.0])[:3] for k in parts for p in KEY[k]]


def cam(pose, t0, t1, S, room=None, room_y=None, parts=("pelvis", "thigh", "kneecap", "shin"), fill=1.0):
    """A steady framing (zoom, focus) that fits the key points over t0-t1 in the room, centred (191/193's)."""
    room, room_y = room or ROOM, room_y or ROOM_Y
    pts = []
    for t in np.linspace(t0, t1, 24):
        pts += points(pose, t, parts)
    sx, sy = np.array([S[0] @ p for p in pts]), np.array([S[2] @ p for p in pts])
    w, h = sx.max() - sx.min(), sy.max() - sy.min()
    z = PX_M * max(w / room[0], h / room[1]) / fill
    cx = (sx.max() + sx.min()) / 2 - (540.0 - FOCUS_X) * z / PX_M
    cy = (sy.max() + sy.min()) / 2 + (room_y - FOCUS_Y) * z / PX_M
    c3 = np.mean(pts, 0)
    f = c3 + S[0] * (cx - S[0] @ c3) + S[2] * (cy - S[2] @ c3)
    return round(float(z), 3), tuple(round(float(v), 4) for v in f)


# ---------------------------------------------------------------------------------------------------- the timing
# line j of a step starts at L0 + (j - 1) * GAP_S (each step's "line_min"), so the moves meet their lines; the moves
# then sit on the real voice's word times (checks/s194/words.py)
L0 = -0.13
GAP_S = {"rf": 3.9, "vl": 3.8, "vm": 3.8, "vi": 3.9}  # (48.9 s on the real voice)


def L(step, j, plus=0.0):
    return round(L0 + (j - 1) * GAP_S[step] + plus, 2)


def reps(rest, peak, starts, go=0.6, hold=0.4, back=0.6, first=None):
    """[(t, degrees)] stops: from `rest` to `peak` over `go` s at each start (seconds after the step's event; a start
    may be (t, hold) for its own hold), held, and back; `first`: the pose before the first start (else `rest`)."""
    out = [(0, rest if first is None else first)]
    for st in starts:
        t, hd = (st if isinstance(st, tuple) else (st, hold))
        out += [(t, rest), (round(t + go, 2), peak), (round(t + go + hd, 2), peak), (round(t + go + hd + back, 2), rest)]
    assert all(a[0] <= b[0] for a, b in zip(out, out[1:])), "reps overlap"
    return out


LIFT, KNEE_BENT, KNEE_STRAIGHT = 108.0, 45.0, 8.0  # (degrees: the knee lifted 18 off the seat; resting half bent, the
# foot out in front (the teardrop redesign, Dec 31: framed close on the thigh and knee, a shin hanging straight down would
# sit under the caption; at 45 it leaves by the frame's side); straight as 188's kick:
# at 4, and 2 at the tighten's lock, the drawn patellar ligament ran 4% into the shin bone, pointer_check round 1)
SET_FROM = 22.0  # (3/4's tighten: from a little bent to straight, the kneecap gliding up as it locks)
# every move sits on the real voice's word times (checks/s194/words.py; seconds after the step's event; 49.5 s): a line that says what the muscle does gets the move, a line that says where it is or runs a
# slow push-in (PUSHES), and the next line pushes back out
#  1/4  "...sit, a hand on the front of your thigh, and lift (2.37) your knee toward your chest (3.52)": lifts at 2.35
#       and 3.75 (the second as line 2 starts) / "Your rectus femoris: from your hip bone, via your kneecap, to your
#       shin" (4.02-7.58): push in / "It's the only quad that crosses your hip (9.08-9.98), so it helps lift your
#       thigh (10.23-10.78)": lifts at 8.45 and 10.15
#  2/4  "...straighten (0.0) your knee (1.21), a hand on your outer thigh": kicks at 0.0 and 2.0 / "That's your
#       vastus lateralis (4.25-4.96), the biggest of the four (5.4-6.09)": push in, a kick at 5.35 as it eases out
#  3/4  "...straighten (0.28) your knee fully (1.02-1.13), tighten (1.51), and feel above your inner knee (2.25-3.4)":
#       straightens 0.3-1.1, tightens at 1.4 and 3.0 / "The teardrop above the inside of your knee: your vastus medialis (6.08-7.0)": push
#       in, a tighten at 6.05 / "Its lowest fibers help keep your kneecap on track (8.98-9.81)": tightens at 7.95 and
#       9.55 as it eases out
#  4/4  "4/4, too deep to feel: your vastus intermedius (1.89-2.8), under the rectus femoris (2.87-3.76)": the rectus
#       femoris over it fades away 1.5-2.4, push in / "Now straighten (4.45) your knee, all four (5.52-5.8) work
#       together (5.94-6.19)": kicks at 4.4 and 6.3, the other three fading back in on "all four" (5.45-5.85)
RF_HIP = reps(90.0, LIFT, [(2.35, 0.3), (3.75, 0.3), 8.45, 10.15], go=0.5, back=0.5)
RF_KNEE = [(0, KNEE_BENT)]
VL_KNEE = reps(KNEE_BENT, KNEE_STRAIGHT, [0.0, 2.0, 5.35], go=0.7, hold=0.5, back=0.7)


def tighten(t):
    """3/4's tighten, from straight: eased a little bent, then pulled straight and held (the kneecap glides up as it
    locks), and relaxed."""
    return [(t, KNEE_STRAIGHT), (round(t + 0.35, 2), SET_FROM), (round(t + 0.8, 2), KNEE_STRAIGHT),
            (round(t + 1.3, 2), KNEE_STRAIGHT), (round(t + 1.5, 2), KNEE_STRAIGHT)]


VM_KNEE = reps(KNEE_BENT, KNEE_STRAIGHT, [(0.2, 2.1), (4.6, 0.6)], go=0.7, back=0.7)  # (the teardrop redesign: 3/4
# names the hook's muscle: "the bulge from the start (0.19-1.5): your vastus medialis (1.62-2.62)", the knee straight
# and held, the teardrop out, as it's named; "Its lowest fibers help keep your kneecap on track (4.54-6.06)": again)
VI_KNEE = reps(KNEE_BENT, KNEE_STRAIGHT, [(4.4, 0.3), (6.45, 0.2)], go=0.8, hold=0.3, back=0.85)  # (slower than round
# 3's 0.6-0.7 s swings: the foot smeared at 41.9 s)
VIEWS = {"rf": (105, 20), "vl": (75, 15), "vm": (-70, 15), "vi": (60, 15)}  # (near eye level: muted test, stills round
# 2: from high above (pitch 60-65) all three helpers saw the seated leg as the back of a thigh lying face down, "the
# hamstrings"; round 3, at pitch 25-30 one still saw 2/4 and 4/4 from behind, and from the inner front the hanging
# foot, seen from below, read as a hand: lower, and the inner side's foot in profile)
POSES = {n: sit_pose(**({"hip": m, "knee": RF_KNEE} if n == "rf" else {"knee": m}), view_=VIEWS[n], cell_view=CELL_VIEWS[n])
         for n, m in (("rf", RF_HIP), ("vl", VL_KNEE), ("vm", VM_KNEE), ("vi", VI_KNEE))}
LIT = {"rf": [RF], "vl": [VL], "vm": [VM], "vi": [VI]}
SPANS_T = {"rf": 11.6, "vl": 7.6, "vm": 7.6, "vi": 7.6}

FRAMING = {"rf": (0.5, 930, 900), "vl": (0.36, 880, 950), "vm": (0.36, 250, 950), "vi": (0.42, 950, 1000)}
# (the teardrop redesign, Dec 31: the main tab found each lit muscle a thin strip in a wide shot; each step framed close
# on the thigh and knee, (zoom, the kneecap's x and y on screen at rest), the foot leaving by the frame's side, the hip
# bone at the edge (1/4 keeps it: the rectus femoris starts there; 2/4's side-on hip bone read as a skull, now out of
# frame); numpy previews checks/s194/steps20.py)


def place_knee(pose, S, zoom, kx, ky):
    kc = (pose(0.0)["kneecap"] @ [*KEY["kneecap"][0], 1.0])[:3]
    k = PX_M / zoom
    return kc - S[0] * (kx - FOCUS_X) / k + S[2] * (ky - FOCUS_Y) / k


STEP_BONES = ["Hip bone.r", *LEG]  # (the other hip bone, the sacrum and the coccyx left out: seen side-on, the whole
# pelvis read as a skull, round-5 muted helpers; only the right hip bone, where the thigh starts)
SHOWS = {}
for _n, (_y, _p) in VIEWS.items():
    _z = FRAMING[_n][0]
    _f = place_knee(POSES[_n], screen(_y, _p), *FRAMING[_n])
    _ms = QUADS if _n == "vi" else LIT[_n]  # (4/4 opens with the rectus femoris over it; all four join for the payoff)
    SHOWS[_n] = show(POSES[_n], _ms, _ms if _n == "vi" else LIT[_n], _y, _p, _z, _f, bones=STEP_BONES)
for _n in SHOWS:  # (the foot rests in the air now, out of frame: no contact shadow; the bench stays in every step,
    SHOWS[_n].pop("floor")  # 3/4 too, so the leg can't read as an arm: round-5 muted helpers)
# 4/4: the rectus femoris over the vastus intermedius dissolves as the line says it hides under it; on "All four" the
# other three dissolve in (188's "windows"), so all four kick together
SHOWS["vi"]["organ"]["windows"] = [
    {"parts": [VL, VM], "keys": [[0, 0.0], [5.45, 0.0], [5.85, 1.0], [60, 1.0]]}]
SHOWS["vi"]["ghost"] = [RF]  # (the coordinator, Dec 30: the rectus femoris see-through over the vastus intermedius, in 4/4
# and its grid cell, "under the rectus femoris"; round 3's muted helpers found the two cells alike. Before, it dissolved)
# (the main tab, Dec 31, on the first full render: the rectus femoris was drawn lit like the intermedius under the one
# name, so a student would take it for the intermedius; the plain "ghost" key is undone by the organ tissue materials.
# Then, on the step-4 stills: a white rectus at "all four" read as bone.) So in 4/4, while "your vastus intermedius,
# under the rectus femoris" is said, the rectus femoris is STEP4_SEE see-through and unlit; on "all four work together"
# it turns solid red and glows with the other two; before the grid it goes back to a pale see-through shape, drawn in
# the grid only in pale tissue ("chart_tissue"), so the intermedius cell shows it on top, clearly not lit
STEP4 = "A"  # "A": the red rectus femoris faint over the intermedius; "C": none until "all four"
RF_SEE = 0.3  # (how solid the grid cell's pale rectus femoris stays, as approved on the step-4 stills)
STEP4_SEE = {"A": 0.15, "C": 0.0}[STEP4]
ALL_IN, ALL_ON, CELL_OUT, CELL_PALE = 5.45, 5.85, 12.0, 12.5  # (seconds after 4/4's event: "all (5.52) four (5.8)";
# the step is over by ~8.3 s, the grid cell is posed at CELL_T)
SHOWS["vi"]["chart_tissue"] = {RF: "white"}
SHOWS["vi"]["organ"]["windows"].append(
    {"parts": [RF], "keys": [[0, STEP4_SEE], [ALL_IN, STEP4_SEE], [ALL_ON, 1.0], [CELL_OUT, 1.0], [CELL_PALE, RF_SEE],
                             [60, RF_SEE]]})
_g = SHOWS["vi"]["organ"]["glow"][0]
_on = max(v for _, v in _g["keys"])
SHOWS["vi"]["organ"]["glow"] = [
    {**_g, "parts": [VI]},
    {**_g, "parts": [RF, VL, VM], "keys": [[0, 0.0], [ALL_IN, 0.0], [ALL_ON, _on], [CELL_OUT, _on], [CELL_PALE, 0.0], [60, 0.0]]}]

# the "where it is" lines: a slow push in to the lit muscle and the knee (framed on the thigh and the kneecap alone),
# and back out on the next line, which has its move
PUSH_PARTS = {n: ("pelvis", "thigh", "kneecap", "shin") for n in ("vl", "vm", "vi")}  # (vm too: framed on the right
# hip alone, its push-in cut the pelvis at the frame edge, stills round 4)  # (from these sides the other hip
# bone sits high in the frame: framed on the right hip alone it ran under the step tag, pointer_check round 1)
PUSH_ROOM = {"vi": {"room": (940.0, 770.0), "room_y": 933.0}}  # (30 px lower at the top: the other hip bone's crest
# stood under the 4/4 tag as it pushed back out, pointer_check round 3)
PUSHES = {"rf": ((4.05, 7.2), (7.95, 8.85)), "vl": ((3.7, 5.15), (5.2, 6.1)), "vm": ((0.4, 2.9), (3.7, 4.5)),
          "vi": ((2.4, 4.2), (4.25, 5.1))}
PUSH_IN = 0.9  # (the teardrop redesign: the base framing is close now, so each "where" line pushes in 10% on it)
for _n, ((_a, _b), (_c, _d)) in PUSHES.items():
    _sc = SHOWS[_n]["steady_cam"]
    _in = 0.95 if _n == "vi" else PUSH_IN  # (4/4 less: further in, the hip bone rose under its tag, steps20)
    SHOWS[_n]["steady_cam"]["push"] = [{"t": [_a, _b], "zoom": round(_sc["zoom"] * _in, 3), "focus": _sc["focus"]},
                                       {"t": [_c, _d]}]

# the hook (the main tab's pick, Dec 31: "find the teardrop"): the seated leg seen from its inner side, the bench under
# the thigh, only the vastus medialis lit and large, the knee already swinging up from half bent at frame 0 and straight
# as "Straighten your leg and squeeze" is said, squeezed (3/4's tighten), then a second rep under "It's one of your 4
# quads"; framed close on the knee and the lower thigh, the hip bone out of frame, the shin leaving by the left edge
# (numpy preview checks/s194/hook20.py: about 4.4% of the frame red at zoom 0.33)
HOOK_VIEW = (-70, 0)
HOOK_DIP = 30.0  # (the second rep bends less than the rest pose: at 45 the shin ran under the second subtitle)
HOOK_KNEE = [(0, 55.0), (0.85, KNEE_STRAIGHT)] + tighten(0.9) + [(3.6, KNEE_STRAIGHT), (4.05, HOOK_DIP),
                                                                  (4.2, HOOK_DIP), (4.8, KNEE_STRAIGHT)]
# (on the real voice: "Straighten (0.05) your leg and squeeze (0.85-1.16)": straight by "squeeze", squeezed (3/4's
# tighten); "Feel that bulge above your inner knee (1.78-3.6)" held straight, the teardrop out; "It's one of your four
# quads (3.62-4.9)": down and straight again, held to the cut at 5.2 s)
assert all(x[0] < y[0] for x, y in zip(HOOK_KNEE, HOOK_KNEE[1:])), "the hook's stops in order"
HOOK_POSE = sit_pose(knee=HOOK_KNEE)
HOOK_FRAMING = (0.285, 430, 820)  # (zoom, the kneecap's x and y on screen when straight; round 7, Dec 31, fitted on
# real stills: the subtitles clear of the leg and the bench, the bench a dark slab at the right edge (seen at eye
# level, pitch 0: from 15 its white top read as "a glitch" to 3 of 3 helpers), the title clear; the closer 0.235
# framing of round 7 made the leg "take a moment" to read for 3 of 3)
HOOK_W = [0.0, 5.1]  # (the one hook shot, 5.2 s, plays all of it)
_hz = HOOK_FRAMING[0]
_hf = place_knee(lambda t: HOOK_POSE(1.2), screen(*HOOK_VIEW), *HOOK_FRAMING)
Q_HOOK = show(HOOK_POSE, [VM], [VM], HOOK_VIEW[0], HOOK_VIEW[1], _hz, _hf, bones=STEP_BONES)
Q_HOOK.pop("floor")
Q_HOOK["clear_parts"] = []  # (no caption-clear lens shift: round 6 found it lifting the picture ~350 px at frame 0,
# where the bent shin hangs low, the muscle into the title, and easing it back down as the knee straightened; framed
# here so the shin passes left of the subtitles instead, numpy preview checks/s194/hook22.py)
Q_HOOK["props"] = []  # (no bench in the hook: 3 rounds of helpers called it "a leftover prop" at any size the
# camera could leave; main tab, Dec 31: yes to round 7f. The bench stays in every step)
Q_HOOK["flash_window"] = HOOK_W
Q_HOOK["flash_zoom"] = round(1 / 1.08, 3)  # (the hook's push-in starts 8% wide of the framing: this starts it on the
# framing, and it ends 12% closer)
del Q_HOOK["steady_cam"]
# the closing grid's cells (the 188 standard: each muscle large and the same size, the knee in view, no whole limb):
# the seated leg at rest seen from CELL_VIEWS, the right hip bone kept whole (where the thigh starts), the shin cut a
# hand below the knee (188's cut, a little lower so the bent knee reads), the foot, the other hip bone, the sacrum, the
# bench and the shadow hidden; 4/4's cell only its muscle. Framed loose on the middle of hip bone, knee and shin cut
# (188's zoom), so no frame edge cuts a bone: the chart crops each picture to what shows
CELL_SHIN_CUT = 0.24  # (rest-pose height: the tibia's top is at about 0.43)


def cell_focus(p):
    pts = [p["pelvis"] @ [-0.12, 0.0, 0.95, 1.0], p["thigh"] @ [*KNEE, 1.0], p["shin"] @ [-0.09, 0.0, CELL_SHIN_CUT, 1.0]]
    return xyz(np.mean([q[:3] for q in pts], 0))



for _n in SHOWS:
    _hide = [*FOOT, "Bench"] + ([VL, VM] if _n == "vi" else [])
    SHOWS[_n]["swap"] = {"at": CELL_T - 1.0, "hide": _hide, "clip": {SHIN[0]: CELL_SHIN_CUT, SHIN[1]: CELL_SHIN_CUT}}
    SHOWS[_n].update(chart_t=CELL_T, chart_cam={"zoom": 0.7, "focus": cell_focus(POSES[_n](CELL_T))})

# ---------------------------------------------------------------------------------------------------- the words
PH = {"rf": "[rectus femoris](ɹˈɛktəs fˈɛmɚɹɪs)", "vl": "[vastus lateralis](vˈæstəs lˌæɾɚɹˈælɪs)",
      "vm": "[vastus medialis](vˈæstəs mˌiːdiˈælɪs)", "vi": "[vastus intermedius](vˈæstəs ˌɪntɚmˈiːdiəs)"}
LINES = {
    "rf": [f"{nth(1)}, sit, a hand on the front of your thigh, and lift your knee toward your chest.",
           f"Your {PH['rf']}: from your hip bone, via your kneecap, to your shin.",
           "It's the only quad that crosses your hip, so it helps lift your thigh."],
    "vl": [f"{nth(2)}, straighten your knee, a hand on your outer thigh.",
           f"That's your {PH['vl']}, the biggest of the four."],
    "vm": [f"{nth(3)}, the bulge from the start: your {PH['vm']}.",
           "Its lowest fibers help keep your kneecap on track."],
    "vi": [f"{nth(4)}, too deep to feel: your {PH['vi']}, under the {PH['rf']}.",
           "Now straighten your knee: all four work together."],
}
CHART = {
    "rf": ["1/4 RECTUS FEMORIS", "RECTUS FEMORIS", "Straightens knee, lifts thigh", "Crosses the hip and knee"],
    "vl": ["2/4 VASTUS LATERALIS", "VASTUS LATERALIS", "Straightens your knee", "Outer thigh, the biggest"],
    "vm": ["3/4 VASTUS MEDIALIS", "VASTUS MEDIALIS", "Straightens your knee", "Front-inner thigh, teardrop"],
    "vi": ["4/4 VASTUS INTERMEDIUS", "VASTUS INTERMEDIUS", "Straightens your knee", "Under the rectus femoris"],
}
PLACES = {k: [[150, 410], 1] for k in SHOWS}
WHY = ("OpenStax A&P 2e 11.6: the quadriceps femoris, four muscles (rectus femoris, vastus lateralis, vastus medialis "
       "and vastus intermedius), extends the knee; the rectus femoris also assists in raising the knee (hip flexion), as "
       "when kicking; the vastus lateralis is on the lateral thigh and the vastus intermedius lies deep to the rectus "
       "femoris, between the other two vasti. TeachMeAnatomy: the rectus femoris is the only quadriceps muscle to cross "
       "both the hip and the knee. Kenhub: the vastus lateralis is the largest of the four; the vastus medialis' lowest, "
       "almost horizontal fibres form the bulge above the medial side of the kneecap (the teardrop) and counter the pull "
       "of the other vasti on the kneecap. Ward et al. 2009 (Clin Orthop Relat Res 467:1074): vastus lateralis mass "
       "375.9 g, the largest of the quadriceps. Kumazaki et al. 2022 (Juntendo Med J): from a seated start the iliopsoas "
       "is the main hip flexor, so the rectus femoris 'helps'.")
SOURCES = ["https://openstax.org/books/anatomy-and-physiology-2e/pages/11-6-appendicular-muscles-of-the-pelvic-girdle-and-lower-limbs",
           "https://teachmeanatomy.info/encyclopaedia/r/rectus-femoris/",
           "https://www.kenhub.com/en/library/anatomy/the-quadriceps-femoris-muscle",
           "https://muscle2.ucsd.edu/pubs/pdf/Ward_CORR_2009.pdf"]
SEND = "Send this to the friend who skips leg day 🦵"
HOOK_LINES = ["Straighten your leg and squeeze.",
              "Feel that bulge above your inner knee? It's one of your 4 quads."]  # (the main tab, Dec 31: "the
# teardrop"; "feel", because on many people the bulge doesn't show; two captions, as fmt-types-155's elbows)
HOOK_VOICE = " ".join(HOOK_LINES)
ITEM = {
    "id": "fmt-types-194", "scene": "parts",
    "for": "A&P, nursing, PT and kinesiology students (and anyone who trains legs): the four parts of the quadriceps by "
           "what each one does, each felt with a try-it while it lights up on a real 3D hip and leg; the closing grid is "
           "the save sheet. fmt-types-73 named them and 188 used them as one group in a squat; this one is each part's "
           "job, felt on yourself.",
    "title": "Your 4 quads and what each one does",
    "question": "Which one could you feel the most?",
    "hook": HOOK_VOICE, "hook_lines": HOOK_LINES,
    "hook_title": "FEEL THE BULGE ABOVE YOUR INNER KNEE", "hook_title_rows": 2,
    "intro": "Here are your quads.", "skip_intro": True,
    "flash": ["q_hook"], "flash_single": True, "flash_close": True, "hook_cuts": True, "caption_phrases": True,
    "hook_marks": False, "flash_mystery": ["q_hook"],  # (the hook asks; no mark is drawn with hook_marks off)
    "chart_lead": True, "chart_lead_fit": True, "chart_lead_even": True, "chart_low_centred": True,
    "chart_lead_rank": [6, 10], "chart_rows": [2, 2],
    "hook_caption_y": 1515, "caption_y": 1470,  # (the hook's phrases 45 px lower, the safe area's edge: room for the knee)
    "tags_off_model": True, "no_leaders": True, "grid_title_clear_mark": True,
    "types": [{**t, "line_min": GAP_S[t["name"]]} for t in types_of(CHART, LINES, SHOWS, PLACES)],
    "outro": [SEND.rsplit(" ", 1)[0] + "."],
    "grid_title": "YOUR 4 QUADS", "why": WHY,
    "hashtags": ["#anatomy", "#anatomyandphysiology", "#quads", "#physicaltherapy", "#nursingstudent"],
    "sources": SOURCES, "credit": CREDIT,
    "send": SEND, "music": "lofi-3",
    "caption_first": "Straighten your leg and squeeze: feel the muscle just above the inside of your knee tighten 🦵",
    "caption_second": "On many people it doesn't show, but you can feel it if you press there.",  # (no names above the
    # dots: the hook asks which quad; they are in the video and in "why", below the dots)
    "quick_cuts": True,
    **TAIL, "outro_seconds": 0.0, "end_seconds": 2.7}  # (2.7: the longer hook took the
# video to 50.2 s)

ITEM["hook_shows"] = {"q_hook": {"label": "YOUR 4 QUADS", "show": Q_HOOK, "sound": "none", "own": True}}

if __name__ == "__main__":
    path = BANK / "quad_moves.json"
    path.write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {ITEM['id']} {ITEM['title']}  hook zoom {_hz}")
