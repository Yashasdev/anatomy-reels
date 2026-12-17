"""Writes the "5 habits" test videos (Dec 16 Instagram outlier brief, Format A) into banks/types/: a numbered list of
five everyday habits, each shown as the load it puts on the 3D joint (the moving bones, the structure that takes the
load lit or squeezed) with the one reason in a line or two. Not a Never Mix episode; "experiment": "5 habits".

    python scripts/exp_habits_bank.py

fmt-types-109: 5 everyday habits your knees hate (banks/types/habits_knees.json), model "knee" (right knee: lateral is
-x, the front -y; the tibia turned +ry is valgus, the knee caving in, as fmt-types-90's stress shot keys it).
fmt-types-110: 5 everyday habits your lower back hates (banks/types/habits_back.json), model "spine" with the discs,
disc jelly and back muscles drawn as fmt-types-11's back shots draw them (blobs and bands). The lumbar spine bends as
a chain: each vertebra's pose is the product of a turn at every disc below it (value_b_bank.keys_for), so a bend is
shared out over the levels instead of hinging at one disc.

Each type's number is on screen as "1/5" in its label and its caption, and is voiced as the bare number
("[1/5](wˈʌn)"; anatomy/types.py's whisper check reads it as "one").
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from value_b_bank import X, Y, Z, about, compact, keys_for, rot, xyz  # noqa: E402
from writer_bank import BANK, CREDIT, pt, ty  # noqa: E402

EXPERIMENT = "5 habits"
NUM = {1: "wˈʌn", 2: "tˈuː", 3: "θɹˈiː", 4: "fˈɔːɹ", 5: "fˈaɪv"}
CREAM, BLUE, GOLD, PINK = [255, 220, 120], [120, 200, 255], [255, 200, 90], [255, 150, 170]


def n(i: int) -> str:
    """The on-screen "i/5", voiced as the number alone."""
    return f"[{i}/5]({NUM[i]})"


def note(text, when, pin, place, color=CREAM):
    return {"text": text, "when": list(when), "pins": [pin], "place": list(place), "color": list(color)}


# ===================================================================================== fmt-types-109: the knee
FEMUR, TIBIA, FIBULA, PATELLA = "Femur.r", "Tibia.r", "Fibula.r", "Patella.r"
MED_M, LAT_M = "Medial meniscus.r", "Lateral meniscus.r"
MCL, ACL = "Superficial part of tibial collateral ligament.r", "Anterior cruciate ligament.r"
MENISCI = [MED_M, LAT_M]
KNEE_C = [-0.088, 0.028, 0.455]     # the knee's turning point (fmt-types-72's runner's knee, fmt-types-108's kneecap)
PLATEAU = [-0.078, 0.035, 0.43]     # the middle of the shin bone's top, between the menisci (fmt-types-17)
KNEE_CHART = [[-0.13, -0.02, 0.38], [-0.03, 0.07, 0.5]]  # the closing chart's picture: the joint, not the whole shin


def knee(parts, orient, frame, lit, pin, focus, zoom, notes, moves=(), chart_t=1.2, **extra):
    s = {"model": "knee", "parts": parts, "orient": list(orient), "frame": frame, "moves": list(moves),
         "lit": list(lit), "pin": pin, "focus": focus, "zoom": zoom, "chart_t": chart_t,
         "organ": {"notes": list(notes)}, "chart_frame": KNEE_CHART, **extra}
    if any(m in parts for m in MENISCI):
        s["smooth"] = [m for m in MENISCI if m in parts]
    return s


def cycle(peak, starts, up=0.45, hold=0.7, down=0.55):
    """Keys that go to `peak` ([rx, ry, rz, tx, ty, tz]) and back at each start time, resting at zero between."""
    k = [[0, 0, 0, 0, 0, 0, 0]]
    for t in starts:
        k += [[t, 0, 0, 0, 0, 0, 0], [t + up] + list(peak), [t + up + hold] + list(peak), [t + up + hold + down, 0, 0, 0, 0, 0, 0]]
    return k


# 1. knees caving in: a landing, the shin swung into valgus (and a little bent), twice; the MCL stretched, the ACL lit
#    through the see-through thigh bone. Both ligaments are hooked between thigh and shin ("spans") so they stretch.
CAVE = knee(
    [FEMUR, TIBIA, FIBULA, MED_M, LAT_M, MCL, ACL], (0, 0, -15), [[-0.15, -0.03, 0.33], [-0.02, 0.08, 0.55]],
    [MCL, ACL], pt(MCL, [0.5, 0.5, 0.5]), xyz(KNEE_C), 0.55,
    [note("MCL STRETCHED", ["L2", "END"], pt(MCL, [0.5, 0.5, 0.5]), [540, 1040], CREAM),
     note("ACL UNDER STRAIN", ["L3", "END"], pt(ACL, [0.5, 0.5, 0.5]), [380, 1150], BLUE)],
    moves=[{"parts": [TIBIA, FIBULA, MED_M, LAT_M], "pivot": xyz(KNEE_C),
            "keys": cycle([12, 9, 0, 0, 0, 0], [0.2, 2.6, 5.0, 7.4, 9.8])}],
    spans=[{"part": MCL, "from": pt(MCL, [0.5, 0.5, 1.0]), "to": pt(MCL, [0.5, 0.5, 0.0], group=1)},
           {"part": ACL, "from": pt(ACL, [0.2, 0.9, 1.0]), "to": pt(ACL, [0.6, 0.1, 0.0], group=1)}],
    ghost=[FEMUR], ghost_alpha=0.35, impacts=[0.2], clear_parts=[MCL, ACL, MED_M, LAT_M],
    chart_frame=[[-0.155, -0.02, 0.38], [-0.055, 0.07, 0.5]])  # its chart picture sat left of centre with KNEE_CHART

# 2. twisting on a planted foot: the shin bone stays put, the thigh bone turns on it and presses down; the menisci
#    between them lit and throbbing red at each turn
TWIST = knee(
    [FEMUR, TIBIA, FIBULA, MED_M, LAT_M], (28, 0, -25), [[-0.14, -0.02, 0.36], [-0.02, 0.08, 0.52]],
    MENISCI, pt(MED_M, [1.0, 0.5, 0.8]), xyz(PLATEAU), 0.5,
    [note("MENISCUS SQUEEZED", ["L2", "END"], pt(MED_M, [0.8, 0.3, 0.8]), [560, 1080], CREAM)],
    moves=[{"parts": [FEMUR], "pivot": xyz(PLATEAU),
            "keys": cycle([0, 0, 16, 0, 0, -0.0015], [0.3, 2.4, 4.5, 6.6, 8.7], up=0.5, hold=0.6, down=0.6)}],
    ghost=[FEMUR], ghost_alpha=0.3, hurt=MENISCI, pulse=0.9, clear_parts=MENISCI)

# 3. going down stairs: seen from the outer side, the knee bends slowly under load and straightens, step after step;
#    the thigh bone see-through so the menisci between it and the shin bone (where the measured force goes) show lit
QUAD = {"name": "Thigh tendon", "from": pt(PATELLA, [0.5, 0.1, 0.95]), "to": pt(FEMUR, [0.5, 0.0, 0.24]),
        "width": 0.022, "thick": 0.0045, "kind": "ligament"}
PATELLAR = {"name": "Patellar tendon", "from": pt(PATELLA, [0.5, 0.1, 0.05]), "to": pt(TIBIA, [0.42, 0.0, 0.86]),
            "width": 0.022, "thick": 0.0045, "kind": "ligament"}
STEPS = [0.2, 1.8, 3.4, 5.0, 6.6, 8.2]
STAIRS = knee(
    [FEMUR, TIBIA, FIBULA, PATELLA, MED_M, LAT_M], (0, 0, 70), [[-0.14, -0.03, 0.32], [-0.03, 0.08, 0.57]],
    MENISCI, pt(LAT_M, [0.1, 0.5, 0.5]), xyz(PLATEAU), 0.5,
    [note("KNEE FORCE UP", ["L2", "END"], pt(LAT_M, [0.1, 0.5, 0.5]), [560, 1080], CREAM)],
    moves=[{"parts": [TIBIA, FIBULA, MED_M, LAT_M], "pivot": xyz(KNEE_C),
            "keys": cycle([45, 0, 0, 0, 0, 0], STEPS, up=0.9, hold=0.1, down=0.45)},
           {"parts": [PATELLA], "pivot": xyz(KNEE_C), "keys": cycle([32, 0, 0, 0, 0, 0], STEPS, up=0.9, hold=0.1, down=0.45)}],
    bands=[QUAD, PATELLAR], hurt=MENISCI, pulse=1.2, ghost=[FEMUR], ghost_alpha=0.35, clear_parts=MENISCI + [PATELLA])

# 4. high heels: front and inner side, the knee a little bent and tipped so the inner side takes more of the load; the
#    inner (medial) meniscus lit, throbbing; the outer one plain
HEELS = knee(
    [FEMUR, TIBIA, FIBULA, PATELLA, MED_M, LAT_M], (0, 0, -40), [[-0.14, -0.03, 0.34], [-0.02, 0.08, 0.54]],
    [MED_M], pt(MED_M, [0.9, 0.5, 0.5]), pt(MED_M, [0.7, 0.5, 0.5]), 0.4,
    [note("INNER SIDE: MORE LOAD", ["L1+1.0", "END"], pt(MED_M, [0.9, 0.5, 0.5]), [540, 1080], CREAM)],
    moves=[{"parts": [TIBIA, FIBULA, MED_M, LAT_M], "pivot": xyz(KNEE_C),
            "keys": [[0, 0, 0, 0], [0.3, 0, 0, 0], [1.3, 10, -3, 0], [9, 10, -3, 0]]}],
    hurt=[MED_M], pulse=1.0, clear_parts=MENISCI)

# 5. extra body weight: from the front, the thigh bone pushes down on the shin bone at every step (a short jolt), the
#    menisci between them lit
WEIGHT_STEPS = [round(0.3 + 0.7 * i, 2) for i in range(15)]
WEIGHT = knee(
    [FEMUR, TIBIA, FIBULA, PATELLA, MED_M, LAT_M], (0, 0, -10), [[-0.15, -0.03, 0.32], [-0.02, 0.08, 0.56]],
    MENISCI, pt(MED_M, [0.9, 0.2, 0.5]), xyz(PLATEAU), 0.6,
    [note("EACH POUND LOST:\n~4 LB LESS PER STEP", ["L2", "END"], pt(LAT_M, [0.2, 0.2, 0.5]), [540, 1060], GOLD)],
    moves=[{"parts": [FEMUR, PATELLA], "pivot": xyz(KNEE_C),
            "keys": [[0, 0, 0, 0, 0, 0, 0]] + [k for t in WEIGHT_STEPS for k in
                                              ([t - 0.05, 0, 0, 0, 0, 0, 0], [t + 0.08, 0, 0, 0, 0, 0, -0.0025],
                                               [t + 0.3, 0, 0, 0, 0, 0, 0])]}],
    impacts=WEIGHT_STEPS[:1], ghost=[FEMUR], ghost_alpha=0.35, clear_parts=MENISCI)

KNEE_SEND = "Send this to the gym partner whose knees cave in on squats 🦵"
KNEES = ("habits_knees", {
    "id": "fmt-types-109", "scene": "parts", "experiment": EXPERIMENT,
    "for": "Gym-goers, athletes, people in heels and PT, nursing and A&P students: five things nearly everyone does, "
           "each shown as the load it puts on a real 3D knee (the MCL and ACL, the meniscus, the kneecap, the inner "
           "side). They send it to the gym partner whose knees cave in on squats (here is what that does), and the "
           "closing grid of all five is the screenshot.",
    "title": "5 everyday habits your knees hate", "question": "Which one do you do every day?",
    "hook": "Your knees hate these 5 everyday habits.", "hook_title": "5 HABITS YOUR KNEES HATE",
    "intro": "5 habits, and what each one loads.", "skip_intro": True,
    "flash": ["cave", "twist", "stairs", "heels", "weight"],
    "types": [
        ty("cave", "1/5 CAVING IN", ["Knees caving in", "MCL and ACL"], "thud",
           [f"{n(1)}, caving in. When you land or squat, your knees drop inward.",
            "That stretches the MCL, the ligament on the inner side.",
            "And it can put extra strain on the ACL inside the knee."], CAVE),
        ty("twist", "2/5 PLANTED TWIST", ["Planted twist", "the meniscus"], "none",
           [f"{n(2)}, twisting on a planted foot. Your foot stays put, your body turns.",
            "The [meniscus](mənˈɪskəs), the knee's cushion, gets squeezed and twisted.",
            "Pivoting like this is a common way it [tears](tˈɛɹz)."], TWIST),
        ty("stairs", "3/5 DOWN STAIRS", ["Down stairs", "more knee force"], "none",
           [f"{n(3)}, going downstairs. Your thigh muscle works hard to control each step.",
            "Knee forces are higher going downstairs than walking on flat ground."], STAIRS),
        ty("heels", "4/5 HIGH HEELS", ["High heels", "inner knee load"], "none",
           [f"{n(4)}, high heels.", "In one study, they put more force on the inner side of the knee.",
            "That's the side where arthritis in the knee most often shows up."], HEELS),
        ty("weight", "5/5 EXTRA WEIGHT", ["Extra weight", "1 lb lost = ~4 lb"], "none",
           [f"{n(5)}, extra body weight. It loads your knee with every step.",
            "In one study of people with arthritis in the knee,",
            "each pound lost took about four pounds of load off the knee per step."], WEIGHT),
    ],
    # Dec 17 review (Yashas): one closing line, the send line (the caption keeps the save/follow lines)
    "outro": [KNEE_SEND.rsplit(" ", 1)[0] + "."],
    "grid_title": "5 HABITS YOUR KNEES HATE",
    "why": "What each habit loads. Knees caving in (knee valgus) when landing or squatting stretches the medial "
           "collateral ligament (MCL) on the inner side and can put extra strain on the ACL. Twisting on a planted foot "
           "squeezes and twists the meniscus between the thigh bone and the shin bone; pivoting is a common way it "
           "tears. Going downstairs, the thigh muscles work hard to control each step, and knee forces measured with "
           "instrumented knee implants are higher than in level walking. In one study (Kerrigan 1998), high-heeled "
           "shoes put more force on the inner (medial) side of the knee, the side where knee osteoarthritis most "
           "often shows up. In one study of older adults with knee osteoarthritis (Messier 2005), each pound of "
           "weight lost went with about four pounds less load on the knee per step.",
    "hashtags": ["#knees", "#kneepain", "#anatomy", "#physicaltherapy", "#acl"],
    "sources": [],  # filled from the blind fact-check (main below)
    "credit": CREDIT, "send": KNEE_SEND, "music": "lofi-3",
    "caption_first": "5 everyday habits your knees hate, and what each one loads inside the knee 🦵",
    "caption_extra": "Follow for the next one 👀",
    "goal": "study", "value": True, "flash_close": True, "caption_clear": True,
    # Dec 17 review: about 1.25x faster through a faster voice and tighter pacing (not a sped-up video): speed 1.19 vs
    # 0.95, line_gap 0.26 vs 0.32, type_tail 0.2 vs 0.25, outro_seconds 0.64 vs 0.8; a 1.5 s end screen (1.0 + the tail)
    "speed": 1.19, "line_gap": 0.26, "type_tail": 0.2, "outro_seconds": 0.64, "end_seconds": 1.0})


# ===================================================================================== fmt-types-110: the lower back
DISCS = [  # (name, centre) bottom to top, as fmt-types-11 drew them
    ("Disc L5-S1", [0, 0.011, 0.9605]), ("Disc L4-L5", [0, 0.0, 0.9958]), ("Disc L3-L4", [0, -0.004, 1.0308]),
    ("Disc L2-L3", [0, -0.0035, 1.066]), ("Disc L1-L2", [0, 0.0, 1.1007]), ("Disc T12-L1", [0, 0.007, 1.135])]
# the vertebra(e) above each disc, bottom to top: they turn with every disc below them
ABOVE = [["Vertebra L5"], ["Vertebra L4"], ["Vertebra L3"], ["Vertebra L2"], ["Vertebra L1"], ["Vertebra T12", "Vertebra T11"]]
SPINE_PARTS = ["Vertebra T11", "Vertebra T12", "Vertebra L1", "Vertebra L2", "Vertebra L3", "Vertebra L4", "Vertebra L5",
               "Sacrum", "Coccyx"]
SHARE = {"f": [0.17, 0.22, 0.2, 0.17, 0.14, 0.1],   # how a forward bend is shared over the six discs (most low down)
         "t": [0.1, 0.15, 0.18, 0.19, 0.19, 0.19],  # a twist: mostly higher up
         "s": [0.12, 0.18, 0.2, 0.19, 0.17, 0.14]}  # a side bend
SPINE_BOX = [[-0.07, -0.03, 0.84], [0.07, 0.1, 1.19]]


def chain_motion(level):
    """The 4x4 pose of the vertebrae above disc `level` for a pose {"f": forward bend, "t": twist, "s": side bend}
    (total degrees, + f is forward, + t turns the front to the left, + s bends toward the left) and "c": how many
    millimetres each disc is squeezed thinner (the vertebrae above sink by that much per disc)."""
    def motion(p):
        m = np.eye(4)
        for j in range(level + 1):
            r = rot(X, p.get("f", 0) * SHARE["f"][j]) @ rot(Z, p.get("t", 0) * SHARE["t"][j]) @ rot(Y, p.get("s", 0) * SHARE["s"][j])
            m = m @ about(DISCS[j][1], r, (0, 0, -p.get("c", 0) / 1000))
        return m
    return motion


def spine_moves(stops):
    return [{"parts": ABOVE[i], "pivot": xyz(DISCS[i][1]), "keys": keys_for(chain_motion(i), stops, DISCS[i][1])}
            for i in range(6)]


def disc_blobs(scale=1.0, grow=None, prefix=""):
    """The six discs, each riding the vertebra above it (group i + 1 is the move of ABOVE[i])."""
    out = []
    for i, (name, c) in enumerate(DISCS):
        b = {"name": prefix + name, "at": {"xyz": c, "group": i + 1}, "size": [round(0.021 * scale, 4),
             round(0.014 * scale, 4), round(0.0042 * scale, 4)], "kind": "disc", "square": 0.6}
        if grow:
            b["grow"] = grow
        out.append(b)
    return out


def muscles():
    """The two back muscle straps of fmt-types-11 (left +x, right -x), from the sacrum up to the top moving group."""
    return [{"name": f"Back muscle {s}", "from": {"xyz": [x, 0.08, 0.9]}, "to": {"xyz": [x, 0.078, 1.17], "group": 6},
             "width": 0.02, "thick": 0.011, "kind": "muscle"} for s, x in (("L", 0.027), ("R", -0.027))]


def spine(orient, stops, lit, pin, focus, zoom, notes, blobs=(), bands=(), chart_t=1.2, frame=SPINE_BOX, **extra):
    s = {"model": "spine", "parts": SPINE_PARTS, "orient": list(orient), "frame": frame, "moves": spine_moves(stops),
         "blobs": disc_blobs() + list(blobs), "lit": list(lit), "pin": pin, "focus": focus, "zoom": zoom,
         "chart_t": chart_t, "organ": {"notes": list(notes)}, "chart_frame": [[-0.07, -0.08, 0.88], [0.07, 0.1, 1.16]],
         **extra}
    if bands:
        s["bands"] = list(bands)
    return s


L45 = DISCS[1][1]
BACK_BULGE = {"name": "Disc center", "at": {"xyz": [0, 0.015, L45[2]], "group": 2}, "size": [0.012, 0.010, 0.0058],
              "kind": "nucleus", "grow": [0.5, 1.4]}

# 1. lifting with a rounded back: seen from the side, the lower back rounds forward (twice); the soft centre of the
#    L4-L5 disc bulges toward the back
LIFT = spine(
    (0, 0, 90), [(0.0, {}), (0.3, {}), (1.3, {"f": 45}), (2.6, {"f": 45}), (3.4, {}), (4.0, {}), (5.0, {"f": 45}), (9, {"f": 45})],
    ["Disc center"], {"xyz": [0, 0.014, L45[2]], "group": 2}, {"xyz": [0, 0.0, 1.0]}, 0.5,
    [note("SOFT CENTER\nPUSHED BACK", ["L2", "END"], pt("Vertebra L4", [0.5, 0.95, 0.3]), [560, 1060], CREAM)],
    blobs=[BACK_BULGE], hurt=["Disc center"])

# 2. bending and twisting at once: from behind and to one side, the lower back bends forward and turns; the L4-L5
#    disc lit and throbbing red, its jelly bulging out at the back corner
TWIST_BULGE = {"name": "Disc corner", "at": {"xyz": [-0.014, 0.012, L45[2]], "group": 2}, "size": [0.008, 0.007, 0.0046],
               "kind": "nucleus", "grow": [1.2, 2.0]}
BEND_TWIST = spine(
    (0, 0, 215), [(0.0, {}), (0.3, {}), (1.4, {"f": 30, "t": 20}), (2.8, {"f": 30, "t": 20}), (3.6, {}), (4.2, {}),
                  (5.2, {"f": 30, "t": 20}), (6.6, {"f": 30, "t": 20}), (7.4, {}), (8.0, {}),
                  (9.0, {"f": 30, "t": 20}), (10.4, {"f": 30, "t": 20}), (11.2, {}), (11.8, {}), (12.8, {"f": 30, "t": 20}),
                  (16, {"f": 30, "t": 20})],
    ["Disc L4-L5", "Disc corner"], {"xyz": [-0.015, 0.012, L45[2]], "group": 2}, {"xyz": [0, 0.02, 1.0]}, 0.5,
    [note("OUTER RINGS STRAINED", ["L2", "END"], pt("Vertebra L4", [0.2, 0.8, 0.2]), [560, 1060], CREAM)],
    blobs=[TWIST_BULGE], hurt=["Disc L4-L5"], pulse=1.0)

# 3. sitting leaned far forward: from the side, a slow, long rounding that holds; every lumbar disc lit
LEAN = spine(
    (0, 0, 75), [(0.0, {}), (0.5, {}), (3.0, {"f": 38}), (9, {"f": 38})],
    [d for d, _ in DISCS[:5]], pt("Vertebra L4", [0.5, 0.2, 0.3]), {"xyz": [0, 0.0, 1.03]}, 0.55,
    [note("DISC PRESSURE UP", ["L2", "END"], pt("Vertebra L4", [0.5, 0.1, 0.3]), [560, 1080], CREAM)],
    hurt=[d for d, _ in DISCS[:5]], pulse=0.7)

# 4. bending hard right after you wake up: the discs swell (a fuller copy grows over each one), then the back bends
SWOLLEN = disc_blobs(1.18, grow=[0.4, 2.6], prefix="Full ")
MORNING = spine(
    (0, 0, 100), [(0.0, {}), (4.2, {}), (5.2, {"f": 40}), (9, {"f": 40})],
    [b["name"] for b in SWOLLEN], {"xyz": [0, 0.0, L45[2]], "group": 2}, {"xyz": [0, 0.0, 1.03]}, 0.5,
    [note("DISCS FULLER\nOF FLUID", ["L1+1.2", "END"], pt("Vertebra L3", [0.5, 0.2, 0.2]), [560, 1060], BLUE)],
    blobs=SWOLLEN)

# 5. a heavy backpack: from the front and side, the weight presses the column down, each disc squeezed thinner (the
#    vertebra above sinks onto it), pulsing a little with each step; every lumbar disc lit
PACK_STOPS = [(0.0, {}), (0.4, {}), (1.4, {"c": 1.5})] + [x for k in range(10) for x in
                                                          ((1.9 + 0.8 * k, {"c": 1.1}), (2.3 + 0.8 * k, {"c": 1.5}))]
PACK = spine(
    (0, 0, 55), PACK_STOPS + [(12, {"c": 1.5})],
    [d for d, _ in DISCS[:5]], pt("Vertebra L3", [0.5, 0.2, 0.2]), {"xyz": [0, 0.0, 1.03]}, 0.55,
    [note("DISCS SQUEEZED", ["L2", "END"], pt("Vertebra L4", [0.5, 0.1, 0.2]), [560, 1080], CREAM)],
    hurt=[d for d, _ in DISCS[:5]], pulse=0.8)

BACK_SEND = "Send this to the friend whose backpack weighs a ton 🎒"
BACK = ("habits_back", {
    "id": "fmt-types-110", "scene": "parts", "experiment": EXPERIMENT,
    "for": "Students who sit bent over desks and phones and carry heavy backpacks, people who lift at work or "
           "the gym, and PT, nursing and A&P students: five things nearly everyone does, each shown as the load it "
           "puts on a real 3D lumbar spine (the discs, their soft center and outer rings). They send it to the "
           "friend whose backpack weighs a ton, and the closing grid is the screenshot.",
    "title": "5 everyday habits your lower back hates", "question": "Which one did you do today?",
    "hook": "Your lower back hates these 5 everyday habits.", "hook_title": "5 HABITS YOUR LOWER BACK HATES",
    "intro": "5 habits, and what each one loads.", "skip_intro": True,
    "flash": ["lift", "twist", "lean", "morning", "pack"],
    "types": [
        ty("lift", "1/5 ROUNDED BACK", ["Rounded lift", "center pushed back"], "none",
           [f"{n(1)}, lifting with a rounded back.",
            "Bending forward tends to push each disc's soft center toward the back,",
            "the direction herniated discs bulge, toward the nerves."], LIFT),
        ty("twist", "2/5 BEND + TWIST", ["Bend + twist", "outer rings"], "none",
           [f"{n(2)}, bending and twisting at once. Like grabbing a bag from the back seat.",
            "In lab studies on animal spines,",
            "twisting while bending can [tear](tˈɛɹ) the disc's tough outer rings.",
            "Lifting while bending and twisting can raise the risk of a herniated disc."], BEND_TWIST),
        ty("lean", "3/5 BENT OVER", ["Leaning forward", "disc pressure up"], "none",
           [f"{n(3)}, sitting leaned far forward. Like bending over a desk or a phone.",
            "In one small study, that raised the pressure",
            "inside a lower back disc well above standing."], LEAN),
        ty("morning", "4/5 MORNING BEND", ["Morning bend", "discs fuller"], "none",
           [f"{n(4)}, bending hard right after you wake up.",
            "Lying down all night, your discs soak up fluid.",
            "By morning they're fuller, so hard bending puts more strain on them."], MORNING),
        ty("pack", "5/5 BACKPACK", ["Backpack", "discs squeezed"], "none",
           [f"{n(5)}, a heavy backpack. Its weight presses down through your spine.",
            "In one small MRI study of kids,",
            "their lower back discs got flatter with a backpack on."], PACK),
    ],
    "outro": [BACK_SEND.rsplit(" ", 1)[0] + "."],  # Dec 17 review: one closing line, a 1.5 s end screen
    "grid_title": "5 HABITS YOUR LOWER BACK HATES",
    "why": "What each habit loads. Bending forward tends to push the soft center of each disc (the nucleus "
           "pulposus) toward the back, the direction lower back disc herniations bulge, toward the nerves (MRI study, "
           "Fennell 1996). In lab studies on animal spines, twisting while bending can tear the disc's tough outer rings "
           "(the annulus fibrosus), and lifting while bending and twisting can raise the risk of a herniated disc. In "
           "one small study that measured the pressure inside a lower back disc (Wilke 1999), sitting leaned far "
           "forward raised it well above standing. Lying down all night, the discs take up fluid, and in one lab "
           "study (Adams 1987) hard bending in the early morning put more strain on them. In one small MRI study of "
           "children (Neuschwander 2010), wearing a backpack pressed their lower back discs flatter.",
    "hashtags": ["#backpain", "#lowerback", "#anatomy", "#physicaltherapy", "#posture"],
    "sources": [],
    "credit": CREDIT, "send": BACK_SEND, "music": "lofi-1",
    "caption_first": "5 everyday habits your lower back hates, and what each one loads in the spine 🎒",
    "caption_extra": "Follow for the next one 👀",
    "goal": "study", "value": True, "line_gap": 0.32, "flash_close": True, "caption_clear": True, "end_seconds": 1.0})

SOURCES = {  # what the blind fact-check opened and confirmed (~/.anatomy-studio/checks/<id>-facts.json)
    "fmt-types-109": ["https://www.orthoinfo.org/en/diseases--conditions/collateral-ligament-injuries/",
                      "https://www.orthoinfo.org/en/diseases--conditions/anterior-cruciate-ligament-acl-injuries/",
                      "https://www.orthoinfo.org/en/diseases--conditions/meniscus-tears/",
                      "https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0086035",
                      "https://strathprints.strath.ac.uk/id/eprint/37368",
                      "https://europepmc.org/article/MED/9593411",
                      "https://pmc.ncbi.nlm.nih.gov/articles/PMC6594508",
                      "https://europepmc.org/article/MED/15986358"],
    "fmt-types-110": ["https://europepmc.org/article/MED/8979321",
                      "https://www.orthoinfo.org/en/diseases--conditions/herniated-disk-in-the-lower-back/",
                      "https://europepmc.org/article/MED/19815318",
                      "https://europepmc.org/article/MED/20437184",
                      "https://www.nhs.uk/conditions/slipped-disc/",
                      "https://europepmc.org/article/MED/10222525",
                      "https://europepmc.org/article/MED/12546302",
                      "https://europepmc.org/article/MED/3589804",
                      "https://chiro.org/Graphics_Box_PEDS/ABSTRACTS/Effect_of_Backpacks_on_the_Lumbar_Spine.shtml"],
}


def hook_copies(q, subject):
    """Dec 16 review fix (fmt-types-110): the hook montage plays copies of the type shots ("hook_shows", each "of" its
    type) that count only `subject` (and the shot's own blobs) as what must clear the captions. With the whole column
    counted, the sacrum and tailbone made the "clear" framing push each picture up until the pin, and its yellow
    "1/5 ..." label, sat behind the big title. The types themselves keep their framing."""
    out = {}
    for t in q["types"]:
        s = t["show"]
        out[t["name"] + "_hook"] = {"of": t["name"], "label": t["label"], "sound": t["sound"],
                                    "show": {**s, "clear_parts": subject + [b["name"] for b in s.get("blobs", [])],
                                             "organ": {"notes": []}}}
    q["hook_shows"] = out
    q["flash"] = [n + "_hook" for n in q["flash"]]


hook_copies(BACK[1], ["Vertebra L1", "Vertebra L2", "Vertebra L3", "Vertebra L4", "Vertebra L5"])
ITEMS = [KNEES, BACK]

if __name__ == "__main__":
    for file, q in ITEMS:
        q["sources"] = SOURCES[q["id"]]
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
