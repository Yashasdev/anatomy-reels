"""Writes fmt-types-191 (banks/types/calf_moves.json): "Your 2 big calf muscles: which one works when". The viewer
does a heel raise with straight knees (the gastrocnemius lit) and one sitting with bent knees (the soleus lit) while
the muscle lights red on a real 3D lower leg (model "leg_mm"), the heel visibly rising off a floor; then both together
and the study-sheet grid (fmt-types-187/188's pattern). Not the calf pump / "second heart" video (blood flow): this one
is which muscle works when.

    python scripts/calf_moves_bank.py

The rig: the shin is the still group 0 (the soleus and the Achilles tendon slide off it) and the engine's "root_keys"
carry the whole model, so the toes stay flat on the floor while the heel rises: the foot turns about the line through
the ball of the foot (the metatarsal heads) and the leg rides up with it. Groups: 1 the thigh bone (cut mid-shaft,
organ "clip_above"), 2 the kneecap (gliding round the thigh bone's end as the knee bends, 188's), 3 the foot, 4 the
toes (still in the world: the floor shadow rides them). Sitting, the shin stays upright and the thigh tips about the
hip (off screen) as the knee rises with the heel.
  1. gastrocnemius: standing, knees straight, two heel raises, then a third on the payoff line
  2. soleus: sitting, knees bent 90 degrees, two heel raises, then a third on the payoff line
  3. both: standing, a slow raise, both lit, the Achilles tendon close on the payoff line
Facts: OpenStax A&P 2e 11.6 (the gastrocnemius is the most superficial calf muscle, from the femur's condyles; the soleus
deep to it; both insert on the calcaneal tendon); Signorile et al. 2002, J Strength Cond Res 16(3) (knee angle shifts the
work between them: the soleus targeted most with the knee bent 90 degrees); Kenhub, soleus (with the knee bent the
gastrocnemius's plantar flexion is very limited); Kenhub, gastrocnemius (propulsion in walking, running, jumping).
Red (the 148/177 material) only on the named muscle; bones white; the tendon cream; amber only in the closing grid.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from moves_sequels_bank import (ACHILLES, FOOT, GASTROC, KNEE, LEG_F, PH_SOL, SHIN, SOLEUS, TAIL,  # noqa: E402
                                THIGH, TROCH, move_show, types_of, view)
from value_b_bank import X, Z, about, compact, keys_t, rot, track, xyz  # noqa: E402
from writer_bank import BANK, CREDIT, pt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from anatomy.types import NUMBER_PH  # noqa: E402

FEMUR, PATELLA = THIGH
TIBIA, FIBULA = SHIN[:2]
TOE_NAMES = ("first", "second", "third", "fourth", "fifth")
TOE_GROUPS = [[p for p in FOOT if f"of {k} finger" in p] for k in TOE_NAMES]
TOES = [p for g in TOE_GROUPS for p in g]
FOOT_B = [p for p in FOOT if p not in TOES]
PH_GAS = "[gastrocnemius](ɡˌæstɹɑːknˈiːmiəs)"  # gas-trok-NEE-mee-us
E, E4 = np.eye(3), np.eye(4)
CELL_T = 16.5  # the closing grid's cells are posed at this time (after every step has ended, about 13.9 s, and inside
# END: past the last key a show holds its last pose)
END = 18.0  # (the moves' keys run this long after each step's event; every pose holds after its last stop)


def nth(i, of=2):
    return f"[{i}/{of}]({NUMBER_PH[i]})"


# ---------------------------------------------------------------------------------------------------- the rig
STAND_TOP, SIT_TOP = 0.55, 0.72  # the thigh bone cut above the knee (rest-pose heights; the knee is at 0.44, the
# gastrocnemius starts at 0.51): standing just above the gastrocnemius's start (the leg is tall: every cm shrinks the calf),
# sitting longer, so the level thigh reads as a bent knee and the shape is wide for the hook
ACH_SIT_TOP = 0.17  # (sitting, the soleus alone: the tendon's top part, the gastrocnemius's share, stuck out beside it)
# the ball of the foot: the line fitted through the five toe joints (each the middle of the metatarsal's head and its toe's
# base, measured on the atlas meshes); the foot turns about it. Each toe stays flat and only follows its own joint, which
# lies up to 6 mm off the line (turned with the foot about one line, the toes' bases ran into the metatarsals' heads,
# pointer_check)
BALL = np.array([-0.1041, -0.0725, 0.019])
BALL_AX = np.array([0.92, -0.381, 0.095])
TOE_JOINTS = [np.array(j) + [0.0, 0.003, 0.002]  # (each metatarsal head's centre: the centroid of its front 12 mm, 3 mm
              # further back; at the joint's surface the turning head pushed into the toe's base)
              for j in ((-0.0706, -0.0788, 0.0222), (-0.0924, -0.0795, 0.0225), (-0.1062, -0.0751, 0.0215),
                        (-0.1156, -0.0664, 0.0192), (-0.1286, -0.0536, 0.0164))]
KNEE_ROLL = KNEE + np.array([0.0, -0.0035, 0.0137])  # (188's: the thigh bone turns about its condyles' centre)
THIGH_LEN = 0.416  # hip to knee (limb("leg"))
UP, SIT_K = 38.0, 90.0  # (muted test 1: at 32 the heel lift read as subtle)  # the heel raise's foot turn (degrees), the sitting knee bend


def raised(a, k=0.0, sit=False):
    """World 4x4s with the ball of the foot on the floor and the heel up `a` degrees: the foot turns about the ball, the
    shin rides up upright with the ankle, the thigh is bent k degrees at the knee (sitting: tipped about the hip, which
    stays put, so the knee rises with the heel)."""
    r = rot(BALL_AX, a)
    foot = about(BALL, r)
    shin = foot @ np.linalg.inv(about(TROCH, r))  # (a pure lift: foot = shin @ the turn about the ankle)
    kk = k
    if sit:
        kk = k + math.degrees(math.asin(min(1.0, shin[2, 3] / THIGH_LEN)))
    thigh = shin @ about(KNEE_ROLL, rot(LEG_F[:, 0], -kk))
    toes = []
    for j in TOE_JOINTS:
        m = np.eye(4)
        m[:3, 3] = (foot @ [*j, 1.0])[:3] - j
        toes.append(m)
    return {"shin": shin, "thigh": thigh, "foot": foot, "toes": toes, "kneecap": kneecap_on(thigh, kk), "world": E4}


def kneecap_on(thigh, k):
    """The kneecap glides round the thigh bone's end three quarters as far as the knee bends, sinking 17 mm toward the
    joint (188's, approved)."""
    r = rot(LEG_F[:, 0], 0.75 * k)
    return thigh @ about(KNEE, r, r @ np.array([0.0, 0.017, 0.0]) * min(1.0, k / 80))


def raise_pose(stops, k=0.0, sit=False, top=STAND_TOP):
    """stops: [(t, heel degrees)] -> pose(t). After CELL_T - 1 (a time no step reaches) every pose stands, heel down,
    for the closing grid's cell."""
    def pose(t):
        if t >= CELL_T - 1.0:
            return {**raised(0.0), "top": STAND_TOP}
        return {**raised(track(t, stops), k, sit), "top": top}
    return pose


def rel(pose, part, i=None):
    if i is not None:
        return lambda t: np.linalg.inv(pose(t)["shin"]) @ pose(t)[part][i]
    return lambda t: np.linalg.inv(pose(t)["shin"]) @ pose(t)[part]


def moves_for(pose):
    return [{"parts": [FEMUR], "pivot": xyz(KNEE), "keys": keys_t(rel(pose, "thigh"), END, KNEE, E)},        # 1
            {"parts": [PATELLA], "pivot": xyz(KNEE), "keys": keys_t(rel(pose, "kneecap"), END, KNEE, E)},    # 2
            {"parts": FOOT_B, "pivot": xyz(TROCH), "keys": keys_t(rel(pose, "foot"), END, TROCH, E)},        # 3
            *[{"parts": g, "pivot": xyz(j), "keys": keys_t(rel(pose, "toes", i), END, j, E)}                # 4-8
              for i, (g, j) in enumerate(zip(TOE_GROUPS, TOE_JOINTS))],
            {"parts": [], "pivot": xyz(BALL), "keys": keys_t(rel(pose, "world"), END, BALL, E)}]            # 9 (still)


# ---------------------------------------------------------------------------------------------------- the muscles
CALF_TOP = (-0.075, 0.06, 0.50)  # above here the calf muscles keep still with the shin
HEEL = (-0.071, 0.088, 0.035)  # the Achilles tendon's end on the back of the heel bone (166's CALF_ENDS)
SPANS = {m: {"part": m, "from": {**xyz(CALF_TOP), "group": 0}, "to": {**xyz(HEEL), "group": 3}, "slide": True}
         for m in [*GASTROC, SOLEUS, ACHILLES]}
SPANS[ACHILLES]["tip"] = {"from": xyz((-0.075, 0.08, 0.14)), "to": xyz(HEEL), "group": 3, "turn": True}
# (engine "tip" + "turn", 188's glute max: the tendon's lower stretch also turns with the heel bone; only slid, the
# turning heel bone pushed into it at a 38-degree raise, pointer_check)
# the patellar ligament, a drawn strap (188's: the atlas has none), from the kneecap's lower tip to the shin bone's bump
PATELLAR = {"name": "Patellar ligament", "from": {**xyz((-0.087, -0.009, 0.432)), "group": 2},
            "to": {**xyz((-0.085, -0.002, 0.386)), "group": 0}, "width": 0.022, "thick": 0.010, "kind": "ligament",
            "ride": True}
FRAME = [[-0.2, -0.5, 0.0], [0.1, 0.25, 1.2]]  # (188's frame box: PX_M below is measured for it)
YAW, PITCH = -128, 10  # from the inner side and behind (both heads of the gastrocnemius show; the heel rise
# still reads; -112 showed one head, -138 hid the heel rise), a little above: the floor
ON = [(0, 1), (60, 1)]
BONES = [FEMUR, PATELLA, *SHIN]


def show(pose, muscles, lit, zoom, focus, femur_top=STAND_TOP, yaw=None, **extra):
    """One step's show: the lower leg and the knee (the thigh bone cut mid-shaft), its muscles red, the Achilles
    tendon cream, the floor's contact shadow under the foot."""
    floor = {"at": {"xyz": [-0.09, -0.05, 0.009], "group": 9}, "r": [0.07, 0.12], "group": 9}
    # (ending just behind the heel: from behind, a longer shadow ran under the step caption, pointer_check)
    s = move_show("leg_mm", [*BONES, *muscles, ACHILLES], view(yaw or YAW, PITCH), FRAME, moves_for(pose), muscles,
                  lit, ON, 1, [], pt(lit[0], [0.5, 0.5, 0.5]), xyz(focus), zoom, 1.7,
                  clear_parts=[*BONES, *muscles, ACHILLES], spans=[SPANS[m] for m in [*muscles, ACHILLES]],
                  root_keys=keys_t(lambda t: pose(t)["shin"], END, TROCH, E), root_pivot=xyz(TROCH), floor=floor,
                  **extra)
    s["organ"]["clip_above"] = {FEMUR: femur_top}
    s["bands"] = [PATELLAR]
    s["steady_cam"] = {"zoom": zoom, "turn": 0, "focus": xyz(focus)}
    return s


# ---------------------------------------------------------------------------------------------------- the timing
# Each step's lines start a fixed time apart ("line_min"), so the moves, keyed in seconds after the step's event, meet
# their lines whatever the voice's exact lengths: line j starts at L0 + (j - 1) * GAP_S (L0: 0.13 s before the event).
# Planned for 46-50 s from the start, two reps of each try-it (main tab, Dec 30)
L0 = -0.13
GAP_S = {"gastroc": 4.6, "soleus": 4.6, "both": 4.6}


def L(step, j, plus=0.0):
    return round(L0 + (j - 1) * GAP_S[step] + plus, 2)


def reps(step, starts, up=0.9, hold=0.5, down=0.9):
    """Heel raises: up over `up` seconds from each start (line j, plus[, its own hold]), held, then down."""
    out = [(0, 0.0)]
    for j, plus, *own in starts:
        t, hold_ = L(step, j, plus), (own[0] if own else hold)
        hold = hold_
        out += [(t, 0.0), (round(t + up, 2), UP), (round(t + up + hold, 2), UP), (round(t + up + hold + down, 2), 0.0)]
    return out


# 1 and 2: rep 1 and rep 2 on the try-it line (the first by about 4 s into the video), a third held up while the
# muscle is named, a fourth on the payoff line
G_STOPS = reps("gastroc", [(1, 0.25), (1, 2.6), (2, 0.4, 2.6), (3, 0.5, 1.0)])
S_STOPS = reps("soleus", [(1, 0.5), (1, 2.8), (2, 0.3, 1.6), (3, 0.5, 2.0)])
B_STOPS = reps("both", [(1, 0.4), (2, 0.4)], up=1.2, hold=1.0, down=1.2)
G_POSE, S_POSE, B_POSE = raise_pose(G_STOPS), raise_pose(S_STOPS, SIT_K, True, SIT_TOP), raise_pose(B_STOPS)

# ---------------------------------------------------------------------------------------------------- the framing
PX_M = 950.0  # screen pixels per metre at steady zoom 1 (188's frame box)
ROOM = (940.0, 830.0)  # between the step tag (y 480) and the captions' clearance (1327), in px across and up
FOCUS_X, FOCUS_Y, ROOM_Y = 475.0, 826.0, 903.0


def key_points(P, which):
    at = {"femur": P["thigh"] @ [-0.09, 0.02, P.get("top", STAND_TOP), 1], "knee": P["thigh"] @ [*KNEE, 1],
          "kneecap": P["kneecap"] @ [-0.085, -0.015, 0.445, 1], "calf": P["shin"] @ [-0.08, 0.105, 0.36, 1],
          "heel": P["foot"] @ [-0.075, 0.095, 0.012, 1], "toes": P["toes"][0] @ [-0.075, -0.118, 0.012, 1],
          "toes5": P["toes"][4] @ [-0.13, -0.075, 0.012, 1], "calftop": P["shin"] @ [-0.08, 0.10, 0.50, 1],
          "soleus": P["shin"] @ [-0.08, 0.08, 0.14, 1],
          "shadow_f": P["world"] @ [-0.09, -0.17, 0.009, 1], "shadow_b": P["world"] @ [-0.09, 0.07, 0.009, 1],
          "shadow_l": P["world"] @ [-0.16, -0.05, 0.009, 1], "shadow_m": P["world"] @ [-0.02, -0.05, 0.009, 1]}
    return (at[p][:3] for p in which)


ALL = ("femur", "knee", "kneecap", "calf", "heel", "toes", "toes5", "shadow_f", "shadow_b", "shadow_l", "shadow_m")
# (the floor shadow's edges too: from behind its near edge ran under the step caption, pointer_check)


def cam(pose, t0, t1, parts=ALL, fill=1.0, room=None, room_y=None, yaw=None):
    """A steady framing (zoom, focus) that fits these key points over t0-t1 in the room, centred."""
    room, room_y = room or ROOM, room_y or ROOM_Y
    SCREEN = rot(X, PITCH) @ rot(Z, yaw or YAW)
    pts = []
    for t in np.linspace(t0, t1, 24):
        pts += list(key_points(pose(t), parts))
    sx, sy = np.array([SCREEN[0] @ p for p in pts]), np.array([SCREEN[2] @ p for p in pts])
    w, h = sx.max() - sx.min(), sy.max() - sy.min()
    z = PX_M * max(w / room[0], h / room[1]) / fill
    cx = (sx.max() + sx.min()) / 2 - (540.0 - FOCUS_X) * z / PX_M
    cy = (sy.max() + sy.min()) / 2 + (room_y - FOCUS_Y) * z / PX_M
    c3 = np.mean(pts, 0)
    f = c3 + SCREEN[0] * (cx - SCREEN[0] @ c3) + SCREEN[2] * (cy - SCREEN[2] @ c3)
    return round(float(z), 3), tuple(round(float(v), 4) for v in f)


C_G = cam(G_POSE, 0, 14)
C_S = cam(S_POSE, 0, 14)
B_YAW = 135  # step 3 from behind and the outer side (coordinator, round 1: from straight behind the soleus showed only as
# edges; 45 deg toward the outside shows its long band under and beside the gastrocnemius, more than the inner side)
C_B = cam(B_POSE, 0, 9, yaw=B_YAW, room=(940.0, 760.0), room_y=945.0)  # (the full room put the thigh bone on
# the step tag, pointer_check)
SHOWS = {"gastroc": show(G_POSE, GASTROC, GASTROC, *C_G),
         "soleus": show(S_POSE, [SOLEUS], [SOLEUS], *C_S, femur_top=SIT_TOP),
         "both": show(B_POSE, [*GASTROC, SOLEUS], [*GASTROC, SOLEUS], *C_B, yaw=B_YAW, no_cell=True)}

# the hook (the 187 standard): two shots, each big from its first frame and already moving, under the 2-row title.
# First a hook-only shot (engine "hook_shows") of the sitting raise from the side with a longer thigh bone, so the shape
# is wide (the 187 standard: about 55% of the frame's width from frame 0; a standing lower leg is tall and thin, so it
# can't be); then the standing raise as big as the room's height allows
HOOK_ROOM, HOOK_ROOM_Y = (980.0, 740.0), 975.0  # (820 put the rising thigh bone on the title, pointer_check)
HOOK_TOP, HOOK_YAW = 0.70, -128  # (-128: 24% more calf at frame 0 than -100; -150 put the thigh on the title) (coordinator, round 1: at 0.86 the long thigh across the top kept the calf small
# and ran close to the title)
HOOK_POSE = raise_pose(S_STOPS, SIT_K, True, HOOK_TOP)
HOOK = {"sit_hook": (HOOK_POSE, [L("soleus", 1, 0.5), L("soleus", 1, 1.5)], HOOK_YAW),
        "gastroc": (G_POSE, [L("gastroc", 1, 0.5), L("gastroc", 1, 1.5)], YAW)}
SIT_HOOK = show(HOOK_POSE, [SOLEUS], [SOLEUS], *C_S, femur_top=HOOK_TOP, yaw=HOOK_YAW)
SIT_HOOK["organ"]["clip_above"][ACHILLES] = ACH_SIT_TOP
del SIT_HOOK["steady_cam"]
for _n, (_pose, _w, _y) in HOOK.items():
    _z, _f = cam(_pose, *_w, room=HOOK_ROOM, room_y=HOOK_ROOM_Y, yaw=_y)
    (SIT_HOOK if _n == "sit_hook" else SHOWS[_n]).update(zoom=_z, focus=xyz(_f), flash_window=_w)
# (no flash_zoom: tried 0.93-0.95 for a bigger frame 0, but the caption clearance pins the bottom and the push's end then
# ran the rising knee into the title; at the fit the end gap to the title measures 15 px)

# (no bench: tried under the thigh, from the steps' view it sat in front of the calf and hid the soleus; both muted
# helpers read the seated raise without it)
# the closing grid's cells: each muscle large, the same zoom in both (both muscles the same size), cut to the calf by
# hiding the foot and cutting the shin bones and the tendon (show "swap" at a time the step never reaches)
CELL_CUT = 0.15
for _n in ("gastroc", "soleus"):  # (both stand there, heel down: raise_pose; the soleus's longer thigh bone cut to match)
    SHOWS[_n]["swap"] = {"at": CELL_T - 1.0, "hide": [*FOOT, "Floor shadow"],
                         "clip": {TIBIA: CELL_CUT, FIBULA: CELL_CUT, ACHILLES: CELL_CUT}}
SHOWS["soleus"]["swap"]["clip_above"] = {FEMUR: STAND_TOP}
SOL_CUT = 0.20  # (coordinator, round 2: at 0.15 the cut shin-bone ends showed as a flat white block under the belly;
# at 0.20 they end hidden behind it)
SHOWS["soleus"]["swap"]["clip"] = {TIBIA: SOL_CUT, FIBULA: SOL_CUT}
SHOWS["soleus"]["swap"]["hide"].append(ACHILLES)  # (coordinator, round 1: its clipped start was a flat white block
# under the belly in the cell)
SHOWS["soleus"]["organ"]["clip_above"][ACHILLES] = ACH_SIT_TOP
for _n in ("gastroc", "soleus"):
    SHOWS[_n].update(chart_t=CELL_T, chart_cam={"zoom": 0.45, "focus": xyz((-0.08, 0.06, 0.33))})

# ---------------------------------------------------------------------------------------------------- the words
LINES = {
    "gastroc": [f"{nth(1)}, stand and rise up on your toes, knees straight.",
                f"The big muscle at the top of your calf works hard here: your {PH_GAS}.",
                "It crosses both your knee and your ankle."],
    "soleus": [f"{nth(2)}, sit and lift your heels, knees bent.",
               f"Under the {PH_GAS} sits your {PH_SOL}.",
               f"Bent knees favor the {PH_SOL}; the {PH_GAS} still helps a little."],
    "both": ["Both work with straight knees, and both pull on your Achilles tendon.",
             "That lifts your heel every time you walk, run or jump."],
}
CHART = {
    "gastroc": ["1/2 GASTROCNEMIUS", "GASTROCNEMIUS", "Works harder, knees straight", "Crosses knee and ankle"],
    "soleus": ["2/2 SOLEUS", "SOLEUS", "Bigger share, knees bent", "Under the gastrocnemius"],  # (blind rounds 2-3: "Heel raise,
    # knees bent" read as soleus-only; "share": both work)
    "both": ["BOTH TOGETHER", "BOTH", "Into the Achilles tendon"],  # (no_cell: not in the grid)
}
PLACES = {k: [[150, 410], 1] for k in SHOWS}
WHY = ("OpenStax A&P 2e 11.6: the most superficial and visible muscle of the calf is the gastrocnemius, from the "
       "medial and lateral condyles of the femur; deep to it is the wide, flat soleus; the superficial posterior "
       "muscles all insert onto the calcaneal (Achilles) tendon. Signorile et al. 2002 (J Strength Cond Res 16(3)): "
       "selective targeting of the soleus and medial gastrocnemius is possible through knee angle, the soleus most "
       "with the knee flexed 90 degrees. Kenhub, soleus: with the knee flexed the gastrocnemius's plantar flexion is "
       "very limited. Kenhub, gastrocnemius: the force behind propulsion for walking, running and jumping.")
SOURCES = ["https://openstax.org/books/anatomy-and-physiology-2e/pages/11-6-appendicular-muscles-of-the-pelvic-girdle-and-lower-limbs",
           "https://pubmed.ncbi.nlm.nih.gov/12173959/",
           "https://www.kenhub.com/en/library/anatomy/soleus-muscle",
           "https://www.kenhub.com/en/library/anatomy/gastrocnemius-muscle"]
SEND = "Send this to the friend who blames their calves on genetics 🧬"
HOOK_VOICE = "Your knees change how your 2 big calf muscles share the work."  # (blind round 2: "decide" arguable)
ITEM = {
    "id": "fmt-types-191", "scene": "parts",
    "for": "A&P, nursing, PT and kinesiology students (and anyone who trains calves): the two big calf muscles, each "
           "felt with a heel raise (knees straight, then knees bent) while it lights up on a real 3D lower leg, then "
           "both together; the closing grid is the save sheet.",
    "title": "Your 2 big calf muscles: which one works when",
    "question": "Which one could you feel the most?",
    "hook": HOOK_VOICE,
    "hook_title": "TRY YOUR 2 BIG CALF MUSCLES", "hook_title_rows": 2,
    "intro": "Here are your calf muscles.", "skip_intro": True,
    "flash": ["sit_hook", "gastroc"], "flash_close": True, "hook_cuts": True, "caption_phrases": True,
    "hook_marks": False,
    "chart_lead": True, "chart_lead_fit": True, "chart_lead_even": True, "chart_low_centred": True,
    "chart_lead_rank": [6, 10], "chart_rows": [2],
    "hook_caption_y": 1470, "caption_y": 1470,
    "tags_off_model": True, "no_leaders": True, "grid_title_clear_mark": True,
    "types": [{**t, "line_min": GAP_S[t["name"]]} for t in types_of(CHART, LINES, SHOWS, PLACES)],
    "outro": [SEND.rsplit(" ", 1)[0] + "."],
    "grid_title": "2 BIG CALF MUSCLES", "why": WHY,
    "hashtags": ["#anatomy", "#anatomyandphysiology", "#calves", "#physicaltherapy", "#nursingstudent"],
    "sources": SOURCES, "credit": CREDIT,
    "send": SEND, "music": "lofi-3",
    "caption_first": HOOK_VOICE[:-1] + " 🦵",
    "caption_second": "The gastrocnemius crosses your knee and ankle; bend your knees and the work shifts toward the "
                      "soleus, though the gastrocnemius still helps a little. Both pull on your heel through the "
                      "Achilles tendon. From OpenStax A&P 11.6, Signorile et al. 2002 and Kenhub.",
    "chart_turn": -30,  # (the cells from behind: both gastrocnemius heads and the broad soleus; from the steps' side view the soleus was a thin strip)
    "quick_cuts": True,
    **TAIL, "outro_seconds": 0.0, "end_seconds": 3.0}

ITEM["hook_shows"] = {"sit_hook": {"label": "2/2 SOLEUS", "show": SIT_HOOK, "sound": "none", "own": True}}

if __name__ == "__main__":
    path = BANK / "calf_moves.json"
    path.write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {ITEM['id']} {ITEM['title']}")
