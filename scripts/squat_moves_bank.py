"""Writes fmt-types-188 (banks/types/squat_moves.json): "The squat: which muscle works when". The viewer feels the two
big movers of a squat, each with a one-second try-it, while that muscle lights red on a real 3D leg and pelvis (model
"leg_mm"): the knee straightening (the four parts of the quadriceps), the hip straightening (gluteus maximus), then both
through a full squat, and the study-sheet grid (fmt-types-181/187's pattern).

    python scripts/squat_moves_bank.py

The rig: the pelvis is the still group 0 (so the glute max and the rectus femoris can bend off it) and every pose is
built from the floor up, then seen from the pelvis ("rel"); the engine's "root_keys" carry the whole model, so the
planted foot keeps still on screen while the pelvis drops and leans. Poses are (shin tip at the ankle, knee bend, hip
bend) in degrees; the trunk lean is shin - knee + hip.
  1. knee: sitting (thigh level), the knee straightens and bends back, twice (the try-it: straighten a knee sitting)
  2. hip, standing: a small hinge forward, then tall with the hips pushed forward, twice (the try-it: hand on your
     butt, push your hips forward and squeeze; standing up from a chair uses both hinges, so it isn't step 2's)
  3. both: a full squat, down (they lengthen under control) and up (they straighten the knee and hip), twice
Muscle ends (the main tab's anatomy notes, Dec 30): the four quadriceps parts are cut at the kneecap's top edge (the
atlas has no separate patellar ligament; their tendon strands past it hung in front of and under the kneecap); the
vasti ride the thigh bone and their tendon end is pulled onto the gliding kneecap (a helper group turning with the thigh,
so the blend is a pure slide); the rectus femoris bends off the hip bone (AIIS) and follows the thigh to the kneecap (a
helper whose turn is the thigh's and whose shift is solved so the bend's far end lands on the kneecap's top edge). The
glute max is whole (round 3's cut at z 0.82 left a square end; whole, it tapers along the thigh bone as in 187) and its
slid stretch turns with the thigh bone, which keeps its lower end out of the bone in the squat.
Facts (independently verified, Dec 30): OpenStax A&P 2e 11.6 (the quadriceps straighten the knee; the gluteus maximus
straightens the hip); NASM (down: the muscles lengthen under control, eccentric; up: they shorten, concentric; the glute
max works hardest on the way up; adductor magnus helps more with depth); Straub & Powers 2024, Int J Sports Phys Ther
19(4) (the hip and knee extensors are the main groups); Worrell 2001 (the glute max's EMG peaks with the hip straight:
step 2's squeeze). Never "deeper squat = more glutes" (findings conflict).
Red (the 148/177 material) only on the named muscle; bones white; amber only for the names in the closing grid.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from moves_sequels_bank import (ANKLE, FOOT, GMAX, HIP, KNEE, LEG, LEG_F, LUMBAR, PELVIS, PH_GMAX, QUADS, SHIN,  # noqa: E402
                                TAIL, THIGH, move_show, types_of, view)
from value_b_bank import X, Z, about, compact, keys_t, rot, track, xyz  # noqa: E402
from writer_bank import BANK, CREDIT, pt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from anatomy.types import NUMBER_PH  # noqa: E402

FEMUR, PATELLA = THIGH
RF, VASTI = QUADS[0], QUADS[1:]
PH_QUADS = "[quadriceps](kwˈɑːdɹᵻsˌɛps)"
E, E4 = np.eye(3), np.eye(4)
END = 18.0  # (the moves' keys run this long after each step's event; every pose holds after its last stop. Dec 30: was
# 14.0, but the slower squat step runs 16.3 s and its last rise was cut off mid-way, frozen half up to the end)


def nth(i, of=2):
    return f"[{i}/{of}]({NUMBER_PH[i]})"


# ---------------------------------------------------------------------------------------------------- poses
STAND, SIT, BOTTOM = (0, 0, 0), (0, 90, 90), (22, 100, 100)  # (shin, knee, hip) degrees
# (the bottom: thighs about level; at a 110-degree knee the rigid thigh and shin bones ran into each other, pointer_check)
# step 2's try-it (Dec 30, the coordinator: standing up from a chair uses both hinges, so the glute max alone lit there
# misled): "a" a hip hinge, the trunk 45 degrees forward with the knees soft, and back up tall; "b" a glute lockout, a
# small hinge finishing tall with the hips pushed forward (the hip a little past straight: the squeeze)
STEP2 = "b"
HINGE_A, HINGE_B, LOCK = (2, 15, 58), (2, 12, 52), (4, 0, -12)


# the thigh bone turns on the shin about the centre of its round back end (fitted to the atlas femur's condyles), 14 mm
# above the knee move's pivot: about that pivot, the rigid bones ran into each other past 90 degrees (pointer_check)
KNEE_ROLL = KNEE + np.array([0.0, -0.0035, 0.0137])


def planted(s, k, h):
    """World 4x4s of the shin, thigh and pelvis with the foot flat on the floor (the foot is world-still)."""
    shin = about(ANKLE, rot(X, s))
    thigh = shin @ about(KNEE_ROLL, rot(LEG_F[:, 0], -k))
    return shin, thigh, thigh @ about(HIP, rot(X, h))


def kneecap_on(thigh, k):
    """The kneecap glides round the thigh bone's end three quarters as far as the knee bends, sinking 17 mm toward the
    joint (knee_show's kneecap, approved)."""
    r = rot(LEG_F[:, 0], 0.75 * k)
    return thigh @ about(KNEE, r, r @ np.array([0.0, 0.017, 0.0]) * min(1.0, k / 80))


def squat_pose(stops):
    """stops: [(t, (shin, knee, hip))] with the foot planted -> pose(t) = {"pelvis", "thigh", "shin", "foot", "kneecap"}."""
    def pose(t):
        s, k, h = (track(t, [(t_, p[i]) for t_, p in stops]) for i in range(3))
        shin, thigh, pelvis = planted(s, k, h)
        return {"pelvis": pelvis, "thigh": thigh, "shin": shin, "foot": E4, "kneecap": kneecap_on(thigh, k)}
    return pose


def kick_pose(stops):
    """Sitting (the pelvis held where SIT puts it, the thigh level): the knee straightens and bends, the foot with the
    shin (ankle at rest). stops: [(t, knee degrees)]."""
    _, thigh, pelvis = planted(*SIT)

    def pose(t):
        k = track(t, stops)
        shin = thigh @ about(KNEE, rot(LEG_F[:, 0], k))  # (SIT's shin is upright: the world shin is the thigh's turn back)
        return {"pelvis": pelvis, "thigh": thigh, "shin": shin, "foot": shin, "kneecap": kneecap_on(thigh, k)}
    return pose


# ---------------------------------------------------------------------------------------------------- the muscles
TOP = (-0.085, -0.010, 0.460)  # the kneecap's top edge (the base): the quadriceps tendon ends here
CLIP_QUADS = 0.458  # (the four parts cut just under it, inside the kneecap: below it the atlas strands are the tendon
# running on to the shin, which hung in front of and under the kneecap once it glides)
AIIS = (-0.1065, -0.0094, 0.9047)  # the rectus femoris' top (its origin on the hip bone)
VASTI_FROM = (-0.09, 0.0, 0.62)  # above here the vasti ride the thigh bone whole
GMAX_END = (-0.122, 0.034, 0.793)  # the glute max's end on the back of the thigh bone (the gluteal tuberosity)
GMAX_FROM = (-0.06, 0.085, 0.86)  # its broad top on the back of the hip bone and sacrum
# (the glute max is not clipped: round 3's cut at 0.82 left a square end beside the thigh bone; whole, it tapers along
# the bone as in 187, and pointer_check finds no poke-through in the squat now that its stretch turns with the thigh)
RF_BEND = 8


def rel(pose, part):
    return lambda t: np.linalg.inv(pose(t)["pelvis"]) @ pose(t)[part]


VASTI_LIFT = 0.33


def vasti_helper(pose):
    """A helper group (a move with no parts) for the vasti: it turns with the thigh about the hip, shifted by how far
    the kneecap's top edge has glided from where the thigh would carry it, so their ridden tendon end lands on it (the
    same turn as the thigh, so the blend between the two is a pure slide: no caving in)."""
    thigh, cap = rel(pose, "thigh"), rel(pose, "kneecap")
    top = np.array([*TOP, 1.0])

    def motion(t):
        m = thigh(t).copy()
        d = (cap(t) @ top)[:3] - (thigh(t) @ top)[:3]
        # (and out in front of the thigh bone by a third of that glide: slid straight down, the muscles' lower ends cut
        # through the bone's rounded front past 90 degrees, pointer_check)
        m[:3, 3] += d + m[:3, :3] @ np.array([0.0, -1.0, 0.0]) * VASTI_LIFT * np.linalg.norm(d)
        return m
    return motion


def moves_for(pose):
    return [{"parts": SHIN[:2], "pivot": xyz(ANKLE), "keys": keys_t(rel(pose, "shin"), END, ANKLE, E)},       # 1
            {"parts": [FEMUR], "pivot": xyz(HIP), "keys": keys_t(rel(pose, "thigh"), END, HIP, E)},           # 2
            {"parts": FOOT, "pivot": xyz(ANKLE), "keys": keys_t(rel(pose, "foot"), END, ANKLE, E)},           # 3
            {"parts": [PATELLA], "pivot": xyz(KNEE), "keys": keys_t(rel(pose, "kneecap"), END, KNEE, E)},     # 4
            {"parts": [], "pivot": xyz(HIP), "keys": keys_t(vasti_helper(pose), END, HIP, E)}]                             # 5


RF_THIGH = (-0.1142, -0.0142, 0.82)  # below here the rectus femoris rides the thigh whole
SPAN_RF = {"part": RF, "from": {**xyz(AIIS), "group": 0}, "to": {**xyz(RF_THIGH), "group": 2}, "bend": RF_BEND,
           "tip": {"from": xyz(VASTI_FROM), "to": xyz(TOP), "group": 5}}  # (engine "tip": its tendon end on the kneecap,
# riding the vasti's helper, so it stays out in front of the thigh bone with them)
SPAN_V = [{"part": v, "from": {**xyz(VASTI_FROM), "group": 2}, "to": {**xyz(TOP), "group": 5}, "ride": True}
          for v in VASTI]
GMAX_TURN = GMAX_FROM  # its whole slid stretch also turns with the thigh bone (from a lower start, its deep part
# over the bump at the thigh bone's top only slid while the bump turned back into it, pointer_check)
SPAN_GMAX = {"part": GMAX, "from": {**xyz(GMAX_FROM), "group": 0}, "to": {**xyz(GMAX_END), "group": 2}, "slide": True,
             "tip": {"from": xyz(GMAX_TURN), "to": xyz(GMAX_END), "group": 2, "turn": True}}  # (its end along the bone)
SPANS = {RF: SPAN_RF, **{v: s for v, s in zip(VASTI, SPAN_V)}, GMAX: SPAN_GMAX}
CLIPS = {q: CLIP_QUADS for q in QUADS}
# the patellar ligament, a drawn strap (the atlas has none): from the kneecap's lower tip to the bump on the front of
# the shin bone, so the quadriceps' pull reaches the shin (muted test 1: "the kneecap looks loose")
# (Dec 30, muted test 2: a thin strap in front of the shin read as a loose plate; now a thicker cord that starts
# inside the kneecap's tip and ends in the bump, so it visibly joins the two)
PATELLAR = {"name": "Patellar ligament", "from": {**xyz((-0.087, -0.009, 0.432)), "group": 4},
            "to": {**xyz((-0.085, -0.002, 0.386)), "group": 1}, "width": 0.022, "thick": 0.010, "kind": "ligament",
            "ride": True}  # (both ends move: one hook, or its middle folds into a loop)
FRAME = [[-0.2, -0.5, 0.0], [0.1, 0.25, 1.2]]
YAW, PITCH = 105, 12
ON = [(0, 1), (60, 1)]


def show(pose, muscles, floor_group, zoom, focus, lit=None, **extra):
    """One step's show: the pelvis, lower back and right leg, its muscles red (`lit`: the step's own, glowing; the
    others only there to dissolve out), the floor's contact shadow under the foot (riding the foot when it's planted;
    on the pelvis's still group when it kicks)."""
    lit = lit or muscles
    foot0 = pose(0.0)
    sole = np.array([-0.10, -0.02, 0.0090, 1.0])
    if floor_group == 3:
        at = sole[:3]
    else:  # (sitting, the pelvis held: the floor under the resting foot, seen from the pelvis)
        at = (np.linalg.inv(foot0["pelvis"]) @ foot0["foot"] @ sole)[:3]
    r = [0.13, 0.26] if floor_group == 3 else [0.06, 0.12]  # (sitting: smaller, or in the knee's close-up it ran under
    # the caption's words, pointer_check)
    floor = {"at": {"xyz": [round(float(v), 4) for v in at], "group": floor_group}, "r": r, "group": floor_group}
    s = move_show("leg_mm", [*PELVIS, *LUMBAR, *LEG, *muscles], view(YAW, PITCH), FRAME, moves_for(pose), muscles,
                  lit, ON, 1, [], pt(lit[0], [0.5, 0.5, 0.5]), xyz(focus), zoom, 1.7,
                  clear_parts=[*PELVIS, *LUMBAR, *LEG, *muscles], spans=[SPANS[m] for m in muscles],
                  root_keys=keys_t(lambda t: pose(t)["pelvis"], END, HIP, E), root_pivot=xyz(HIP), floor=floor, **extra)
    s["organ"]["clip"] = {m: CLIPS[m] for m in muscles if m in CLIPS}
    s["bands"] = [PATELLAR]
    s["steady_cam"] = {"zoom": zoom, "turn": 0, "focus": xyz(focus)}
    return s


# ---------------------------------------------------------------------------------------------------- the timing
# Each step's lines start a fixed time apart ("line_min"), so the moves, keyed in seconds after the step's event, meet
# their lines whatever the voice's exact lengths: line j starts at L0 + (j - 1) * GAP_S (L0: the first line, 0.13 s
# before the event).
L0 = -0.13
GAP_S = {"quads": 4.6, "gmax": 5.0, "both": 4.0}
# (main tab, Dec 30: the studio's types videos run 45-80 s and the 3.6/3.6/3.4 spacing made 40.0 s; "a 45 s minimum is
# met with slower moves, not a longer grid": each try-it gets one more rep, the squat one more slow rep and a longer
# hold at the bottom on "like brakes", and the lines a little more breath; the hook and every line's words unchanged)


def L(step, j, plus=0.0):
    return round(L0 + (j - 1) * GAP_S[step] + plus, 2)


# 1. the knee (sitting): the try-it (straighten, hold, bend back), then again close up for the payoff line; ends sitting
KICK = [(0, 90), (L("quads", 1, 0.55), 90), (L("quads", 1, 1.3), 8), (L("quads", 1, 2.1), 8), (L("quads", 1, 2.9), 90),
        (L("quads", 1, 3.0), 90), (L("quads", 1, 3.7), 8), (L("quads", 1, 4.2), 8), (L("quads", 1, 4.9), 90),  # (rep 2)
        (L("quads", 2, 0.45), 90), (L("quads", 2, 1.8), 8), (L("quads", 2, 3.0), 8), (L("quads", 2, 3.8), 90)]
# 2. the hip, standing (no bench): the try-it, then again close on the hip for the payoff line
if STEP2 == "a":
    TRY = [(0, STAND), (L("gmax", 1, 1.0), STAND), (L("gmax", 1, 2.0), HINGE_A), (L("gmax", 1, 2.3), HINGE_A),
           (L("gmax", 1, 3.3), STAND), (L("gmax", 2, 0.1), STAND), (L("gmax", 2, 1.0), HINGE_A),
           (L("gmax", 2, 1.2), HINGE_A), (L("gmax", 2, 2.4), STAND)]
else:
    TRY = [(0, STAND), (L("gmax", 1, 0.9), STAND), (L("gmax", 1, 1.5), HINGE_B), (L("gmax", 1, 2.4), LOCK),
           (L("gmax", 1, 3.0), LOCK), (L("gmax", 1, 3.5), STAND), (L("gmax", 1, 4.0), HINGE_B), (L("gmax", 1, 4.8), LOCK),
           (L("gmax", 1, 5.1), LOCK), (L("gmax", 2, 0.4), STAND),  # (rep 2 of the squeeze, standing again for line 2)
           (L("gmax", 2, 1.4), HINGE_B), (L("gmax", 2, 1.7), HINGE_B), (L("gmax", 2, 2.9), LOCK), (L("gmax", 2, 3.6), LOCK),
           (L("gmax", 2, 4.3), STAND)]
    # (voiced: "push your hips forward" at about 1.5-2.5 s into line 1, "straightens your hip" 1.9-2.9 s into line 2;
    # step 2 ends 7.1 s after its event, standing, as step 3 opens)
# 3. both: standing; down slowly on "going down" (they lengthen like brakes), up on "going up"; then once more, the
# glute max brightest on the way up ("works harder going up than down")
SQUAT = [(0, STAND), (L("both", 1, 0.9), STAND), (L("both", 1, 2.3), BOTTOM), (L("both", 1, 2.5), BOTTOM),
         (L("both", 1, 3.7), STAND),  # (one slow rep on "Both work in a squat")
         (L("both", 2, 0.15), STAND), (L("both", 2, 2.0), BOTTOM), (L("both", 3, 0.1), BOTTOM),
         (L("both", 3, 1.5), STAND), (L("both", 4, 0.1), STAND), (L("both", 4, 1.4), BOTTOM), (L("both", 4, 1.6), BOTTOM),
         (L("both", 4, 2.9), STAND)]
KNEE_POSE, HIP_POSE, BOTH_POSE = kick_pose(KICK), squat_pose(TRY), squat_pose(SQUAT)


# ---------------------------------------------------------------------------------------------------- the framing
def box_points(P, parts):
    """Key points of a pose (rest-body coordinates, the camera's)."""
    at = {"lumbar": P["pelvis"] @ [-0.0, 0.03, 1.10, 1], "sacrum": P["pelvis"] @ [-0.03, 0.13, 0.86, 1],
          "hip": P["pelvis"] @ [*HIP, 1], "knee": P["thigh"] @ [*KNEE, 1], "heel": P["foot"] @ [-0.075, 0.10, 0, 1],
          "toes": P["foot"] @ [-0.085, -0.18, 0, 1], "kneecap": P["kneecap"] @ [*TOP, 1],
          "thigh": P["thigh"] @ [-0.09, -0.02, 0.65, 1], "glute": P["pelvis"] @ [-0.1, 0.09, 0.80, 1],
          "shin": P["shin"] @ [-0.08, 0.0, 0.30, 1], "femur_cut": P["thigh"] @ [-0.085, 0.0, FEMUR_CUT, 1]}
    return (at[p][:3] for p in parts)


FEMUR_CUT = 0.62  # step 2's close-up: the thigh bone cut mid-shaft (187's glute steps, approved)
PX_M = 950.0  # screen pixels per metre at steady zoom 1 (these shows' frame box), measured from stills (Dec 30)
ROOM = (940.0, 790.0)  # the space for the key points between the step tag (y 480) and the captions' clearance
# (1327), less a margin for what pokes past them (the coccyx, the toes' tips), in px across and up
FOCUS_X, FOCUS_Y, ROOM_Y = 475.0, 826.0, 903.0  # where the camera's focus lands on screen (the engine's aim() puts it
# 6% of the width left of the middle and 7% of the height above it), and the room's middle (px down)
SCREEN = rot(X, PITCH) @ rot(Z, YAW)  # rows: the screen's right, its depth, its up (body coordinates)


def cam(pose, t0, t1, parts=("lumbar", "sacrum", "hip", "knee", "heel", "toes"), fill=1.0, room=None, room_y=None):
    """A steady framing (zoom, focus) that fits these key points over t0-t1 in the room, centred."""
    room, room_y = room or ROOM, room_y or ROOM_Y
    pts = []
    for t in np.linspace(t0, t1, 24):
        pts += list(box_points(pose(t), parts))
    sx, sy = np.array([SCREEN[0] @ p for p in pts]), np.array([SCREEN[2] @ p for p in pts])
    w, h = sx.max() - sx.min(), sy.max() - sy.min()
    z = PX_M * max(w / room[0], h / room[1]) / fill
    cx = (sx.max() + sx.min()) / 2 - (540.0 - FOCUS_X) * z / PX_M
    cy = (sy.max() + sy.min()) / 2 + (room_y - FOCUS_Y) * z / PX_M
    c3 = np.mean(pts, 0)
    f = c3 + SCREEN[0] * (cx - SCREEN[0] @ c3) + SCREEN[2] * (cy - SCREEN[2] @ c3)
    return round(float(z), 3), tuple(round(float(v), 4) for v in f)


C1 = cam(KNEE_POSE, 0, 6)  # sitting, the knee straightening: the whole leg
C1_CLOSE = cam(KNEE_POSE, L("quads", 2, 0.85), L("quads", 2, 3.0), ("lumbar", "sacrum", "knee", "kneecap", "shin"),
               room_y=ROOM_Y + 50)  # (50 px lower: the floor shadow under the far foot sat on the caption's corner)
# (the thigh large for its name, the knee and the top of the shin in, so the straightening still shows)
C2 = cam(HIP_POSE, 0, L("gmax", 2, -0.1))  # the try-it, the whole body large and centred
def place(p, x, y, z):
    """A framing at zoom z that puts body point p at screen (x, y) px."""
    k = PX_M / z
    f = np.array(p) - SCREEN[0] * (x - FOCUS_X) / k - SCREEN[2] * (FOCUS_Y - y) / k
    return round(float(z), 3), tuple(round(float(v), 4) for v in f)


# step 2 (round-2 review: the standing body left the glute max tiny, and the side-on close-up sat cramped at the right
# edge): the whole body for the try-it's first words, then a straight cut to a centred close-up of the hip, the lower
# back and the thigh bone cut mid-shaft (engine "swap"), the glute max large between the tag and the caption, as the
# hip goes from the slight hinge to tall, held through the payoff line
SWAP_T = L("gmax", 1, 1.2)
C2_CLOSE = cam(HIP_POSE, SWAP_T, L("gmax", 2, 4.3), ("lumbar", "sacrum", "glute", "hip", "femur_cut"))
# step 3 (the coordinator's round-1 review: one wide shot left the bottom pose small): framed per phase, standing
# tall in the room, and the bottom filling it; the camera eases between them with the body, over the same seconds
C3_STAND = cam(BOTH_POSE, 0.6, L("both", 1, 0.9), room=(940.0, 750.0), room_y=923.0)  # (L1 rose into the step tag)
C3_BOTTOM = cam(BOTH_POSE, L("both", 2, 2.0), L("both", 3, 0.1))


def push(t0, t1, c):
    return {"t": [t0, t1], "zoom": c[0], "focus": xyz(c[1])}


SHOWS = {"quads": show(KNEE_POSE, QUADS, 0, *C1), "gmax": show(HIP_POSE, [GMAX], 3, *C2),
         "both": show(BOTH_POSE, [*QUADS, GMAX], 3, *C3_STAND)}
SHOWS["gmax"]["swap"] = {"at": SWAP_T, "hide": [p for p in LEG if p != FEMUR] + ["Patellar ligament", "Floor shadow"],
                         "clip": {FEMUR: FEMUR_CUT}}
SHOWS["quads"]["steady_cam"]["push"] = [{**push(L("quads", 2, 0.85), 0, C1_CLOSE), "cut": True},
                                         {**push(L("quads", 2, 3.0), 0, C1), "cut": True}]
# (straight cuts in for the name, once the shin is up off the captions' line, and back out as it bends: a push, or
# the bent shin in the close framing, lifted the lower back through the step tag)
SHOWS["gmax"]["steady_cam"]["push"] = [{**push(SWAP_T, 0, C2_CLOSE), "cut": True}]
# (straight cuts into and out of the hip's close-up: a push swept the legs through the caption's words)
_D1, _U1 = (L("both", 1, 0.9), L("both", 1, 2.3)), (L("both", 1, 2.5), L("both", 1, 3.7))
_D2, _U3, _D4, _U4 = (L("both", 2, 0.15), L("both", 2, 2.0)), (L("both", 3, 0.1), L("both", 3, 1.5)), \
    (L("both", 4, 0.1), L("both", 4, 1.4)), (L("both", 4, 1.6), L("both", 4, 2.9))
# (step 3 opens on a straight cut to the whole body standing, the quadriceps dissolving in within that framing)
SHOWS["both"]["steady_cam"]["push"] = [push(*_D1, C3_BOTTOM), push(*_U1, C3_STAND), push(*_D2, C3_BOTTOM),
                                       push(*_U3, C3_STAND), push(*_D4, C3_BOTTOM), push(*_U4, C3_STAND)]

for _n in ("gmax", "both"):
    SHOWS[_n]["clear_parts"] = [*PELVIS, *LUMBAR, GMAX]


def seat(group, pelvis, gone=None):
    """A plain bench top under the sit bones in SIT (muted test 1: "sitting on nothing"), in the world (riding the
    planted foot's group) or seen from a held pelvis."""
    m = np.linalg.inv(pelvis)

    def at(p):
        return [round(float(v), 4) for v in (m @ [*p, 1.0])[:3]]
    b = {"name": "Bench", "shape": "plate", "kind": "metal", "from": {"xyz": at((0.0, 0.54, 0.39)), "group": group},
         "to": {"xyz": at((0.0, 0.23, 0.39)), "group": group}, "width": 0.30, "thick": 0.03,
         "facing": [round(float(v), 4) for v in m[:3, :3] @ [0.0, 0.0, 1.0]], "group": group, "at": -2.0, "dur": 0.01}
    if gone is not None:  # (gone at a straight cut: it would sit under the caption in the close framing)
        b["leave"] = [gone, 0.0]
    return b


SHOWS["quads"]["props"] = [seat(0, planted(*SIT)[2])]
SHOWS["quads"]["clear_parts"] = [*PELVIS, *LUMBAR, FEMUR, PATELLA, *QUADS]  # (in the close-up the shin runs off the right)

# the hook (the 187 standard): three shots, each big from its first frame and already moving, under the 2-row title
# (a show's own "focus"/"zoom" frame its hook shot; its step uses "steady_cam"): the knee straightening, the hip close
# as it hinges and straightens (the legs leaving the frame at the bottom right, clear of the hook's words), the whole
# squat sinking to the bottom (closer, the shins and feet sat under the hook's words)
# (round-1 review: the glute close-up ran its legs behind the hook's words; every hook shot now ends above the
# words' box, y 1373 (pointer_check's caption_box): the room between the 2-row title and that box)
HOOK_ROOM, HOOK_ROOM_Y = (980.0, 740.0), 935.0  # (the floor shadow pokes below the toes)
# (round-2 review: the standing glute shot was tall and thin, the muscle tiny; the hook is now the two wide shapes,
# the seated knee straightening and the squat sinking to the bottom with both lit, each as big as the room allows;
# the squat shot is the last of the descent and the hold at the bottom, so the fit isn't set by the standing height)
# (main tab, round 3: open on the squat, both lit, from frame 0, then the seated knee; a seated leg under a squat title
# didn't connect. The squat shot starts at the bottom and holds there, the first rise just starting at its end)
_BW = [L("both", 3, -1.45), L("both", 3, 0.35)]  # (1.55 s at the bottom, then 0.25 s of the rise, as before Dec 30's
# longer steps: the same shot)
HOOK = {"quads": (cam(KNEE_POSE, 0.4, 1.4, fill=1.0), [0.4, 1.4]),
        "both": (cam(BOTH_POSE, *_BW, room=HOOK_ROOM, room_y=HOOK_ROOM_Y), _BW)}
for _n, ((_z, _f), _w) in HOOK.items():
    SHOWS[_n].update(zoom=_z, focus=xyz(_f), flash_window=_w)
# the closing grid's cells: each muscle close (the quadriceps sitting, the glute max standing)
# (main tab, round 3: the cells must match, both muscles about the same size and as large as the cells allow, no cell
# edge through a bone) the glute max's cell is step 2's close-up at the stand-tall lockout (the thigh bone cut
# mid-shaft); the quadriceps' is the seated thigh and knee, its hip bone kept (the rectus femoris starts on it): the
# lower back, the other hip bone and the sacrum, the foot, the bench and the shadow hidden and the shin cut a hand below
# the knee. The quadriceps' cut is a "swap" long after its step has ended (at 30 s,
# a time its step never reaches), so only its cell uses it
CELL_Q, CELL_G = 30.0, L("gmax", 1, 2.7)
CELL_SHIN_CUT = 0.30  # (rest-pose height: the tibia's top is at about 0.43)
CELL_Q_TURN = -60.0  # (the seated thigh turned down the cell, the hip bone at its top: level, it was a thin strip
# half the glute max's size; turned, both muscles fill their cells' height)
SHOWS["quads"]["swap"] = {"at": CELL_Q - 1.0, "hide": [*LUMBAR, *[p for p in PELVIS if p != "Hip bone.r"], *SHIN[2:], "Floor shadow", "Bench"],
                          "clip": {SHIN[0]: CELL_SHIN_CUT, SHIN[1]: CELL_SHIN_CUT}}
SHOWS["quads"].update(chart_t=CELL_Q, chart_cam={"zoom": 0.7, "focus": xyz((KNEE_POSE(CELL_Q)["thigh"] @ [-0.1, -0.03, 0.66, 1])[:3])})

SHOWS["gmax"].update(chart_t=CELL_G, chart_cam={"zoom": 0.6, "focus": xyz((HIP_POSE(CELL_G)["pelvis"] @ [-0.1, 0.05, 0.86, 1])[:3])})
# the muscles switch with a dissolve, the pose and the camera unchanged across the cut (the main tab: a muscle simply
# switching off read as "removed"): step 3 opens on step 2's last frame, the quadriceps fading back in (engine
# "windows"); step 2 stands where step 1 sat, so it opens on a straight cut with the glute max alone
DISSOLVE = [-0.45, -0.05]
SHOWS["both"]["organ"]["windows"] = [{"parts": QUADS, "keys": [[DISSOLVE[0], 0.0], [DISSOLVE[1], 1.0], [60, 1.0]]}]

# ---------------------------------------------------------------------------------------------------- the words
LINES = {
    "quads": [f"{nth(1)}, sit and straighten one knee, a hand on your thigh.",
              f"Feel it tighten: the four parts of your {PH_QUADS} straighten your knee."],
    "gmax": [f"{nth(2)}, stand, bend forward at your hips, then stand tall, a hand on your butt.",
             f"Feel it tighten: your {PH_GMAX} straightens your hip, with help from your hamstrings."]
    if STEP2 == "a" else [f"{nth(2)}, stand, hand on your butt, push your hips forward and squeeze.",
                          f"Feel it tighten: your {PH_GMAX} straightens your hip."],
    "both": ["Both work in a squat.", "Going down, they lengthen under control, like brakes.",
             "Going up, your quads straighten your knees and your glute max your hips.", "And the glute max works harder going up than down."],
}
CHART = {
    "quads": ["1/2 QUADRICEPS", "QUADRICEPS", "Straighten your knee", "Front of your thigh, 4 parts"],
    "gmax": ["2/2 GLUTEUS MAXIMUS", "GLUTEUS MAXIMUS", "Straightens your hip", "Back of your hip"],
    "both": ["BOTH IN A SQUAT", "BOTH", "Brakes down, push up"],  # (no_cell: not in the grid)
}
SHOWS["both"]["no_cell"] = True
PLACES = {k: [[150, 410], 1] for k in SHOWS}
WHY = ("OpenStax A&P 2e 11.6: the quadriceps femoris (rectus femoris and the three vasti) extends the knee; the gluteus "
       "maximus extends the thigh at the hip (Worrell 2001: its EMG is highest with the hip straight, so step 2's try-it "
       "is a squeeze with the hips pushed forward). NASM: in the squat's lowering phase the hip and knee extensors lengthen "
       "under control (eccentric) and in the rising phase they shorten (concentric); the gluteus maximus works hardest "
       "during the ascent; the adductor magnus assists hip extension more as depth increases. Straub & Powers 2024 "
       "(Int J Sports Phys Ther 19(4)): the hip and knee extensors are the primary muscle groups of the squat.")
SOURCES = ["https://openstax.org/books/anatomy-and-physiology-2e/pages/11-6-appendicular-muscles-of-the-pelvic-girdle-and-lower-limbs",
           "https://www.nasm.org/resource-center/blog/training/biomechanics-of-the-squat",
           "https://doi.org/10.26603/001c.94600"]
SEND = "Send this to the friend who groans every time they get up from a chair 😩"  # ("stand up from a chair" wrapped to 4 rows; 3 is the limit)
ITEM = {
    "id": "fmt-types-188", "scene": "parts",
    "for": "A&P, nursing, PT and kinesiology students (and anyone who squats): the two big movers of a squat, each felt "
           "with a one-second try-it while it lights up on a real 3D leg, then both through a full squat; the closing "
           "grid is the save sheet.",
    "title": "2 big squat muscles: which one works when",
    "question": "Which one could you feel the most?",
    "hook": "Two of your biggest muscles power your squat. Feel each one.",  # (blind check: TRUE, OpenStax 11.6, Ward 2009)
    "hook_title": "TRY 2 BIG SQUAT MUSCLES", "hook_title_rows": 2,
    "intro": "Here are your squat muscles.", "skip_intro": True,
    "flash": ["both", "quads"], "flash_close": True, "hook_cuts": True, "caption_phrases": True,
    "hook_marks": False,
    "chart_lead": True, "chart_lead_fit": True, "chart_lead_even": True, "chart_low_centred": True,
    "chart_lead_rank": [6, 10], "chart_rows": [2],
    "hook_caption_y": 1470, "caption_y": 1470,
    "tags_off_model": True, "no_leaders": True, "grid_title_clear_mark": True,
    "types": [{**t, "line_min": GAP_S[t["name"]], **({"chart_rotate": CELL_Q_TURN} if t["name"] == "quads" else {})} for t in types_of(CHART, LINES, SHOWS, PLACES)],
    "outro": [SEND.rsplit(" ", 1)[0] + "."],
    "grid_title": "SQUAT MUSCLES", "why": WHY,
    "hashtags": ["#anatomy", "#anatomyandphysiology", "#squats", "#physicaltherapy", "#nursingstudent"],
    "sources": SOURCES, "credit": CREDIT,
    "send": SEND, "music": "lofi-3",
    "caption_first": "A squat bends your knees and hips. Feel what straightens each one 🦵",
    "caption_second": "The four parts of the quadriceps straighten your knee, the gluteus maximus straightens your hip, "
                      "and it works harder going up than down. The hamstrings help, and the adductor magnus is a big "
                      "hip straightener too, more so as you go deeper. From OpenStax A&P 11.6, NASM and Straub & Powers 2024.",
    "quick_cuts": True,
    **TAIL, "outro_seconds": 0.0, "end_seconds": 3.0}

if __name__ == "__main__":
    path = BANK / "squat_moves.json"
    path.write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {ITEM['id']} {ITEM['title']}")
