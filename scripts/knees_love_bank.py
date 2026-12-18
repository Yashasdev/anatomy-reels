"""Writes fmt-types-113, "5 moves your knees love" (banks/types/knees_love.json): the sibling of fmt-types-109 ("5
everyday habits your knees hate", scripts/exp_habits_bank.py), experiment "5 habits". Five general, widely recommended
knee-strengthening moves (OrthoInfo's knee conditioning program), each shown as the muscle it works on a real 3D leg:
the leg goes through the move and the working muscle glows with every rep, in wet muscle tissue colours.

    python scripts/knees_love_bank.py

Models "thigh" (quadriceps, gluteus medius and maximus) and "hamstring" (the hamstrings, the gastrocnemius and the
foot), both in body coordinates (z up, -y front, the right leg at -x). A muscle that crosses a moving joint is hooked
("spans") between the still group and the moving one over its end near that joint, so it bends there instead of
pulling off the bone. Pivots: the hip is the sphere fitted to the femoral head (fmt-types-43), the knee fmt-types-72's
turning point, the ankle the talus dome and the toes' line the metatarsal heads (measured in Blender, Dec 17).

Like 109, each type's number is on screen as "1/5" in its label and its caption, voiced as the bare number. Faster
pace (Yashas, Dec 17: 109 at about 1.25x): "speed", "line_gap" and a 1-2 s end screen with ONE line ("end_seconds").
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp_habits_bank import CREAM, EXPERIMENT, n, note  # noqa: E402
from value_b_bank import compact, xyz  # noqa: E402
from writer_bank import BANK, CREDIT, pt, ty  # noqa: E402

GLOW = [1.0, 0.3, 0.1]  # the working muscle's wash, a warm red so it stays muscle-coloured (0-1; notes are 0-255)
G_ON, G_REST = 0.9, 0.2  # wash strength at the top of a rep and between reps (1.6 gold washed muscle out to pastel)
BLUE = [120, 200, 255]

# ------------------------------------------------------------------------------------------------- parts and points
FEMUR, TIBIA, FIBULA, PATELLA, HIP = "Femur.r", "Tibia.r", "Fibula.r", "Patella.r", "Hip bone.r"
RF, VL, VM = "Rectus femoris muscle.r", "Vastus lateralis muscle.r", "Vastus medialis muscle.r"
QUADS = [RF, VL, VM]
GMED, GMAX = "Gluteus medius muscle.r", "Gluteus maximus muscle.r"
BF_L, BF_S = "Long head of biceps femoris muscle.r", "Short head of biceps femoris muscle.r"
ST, SM = "Semitendinosus muscle.r", "Semimembranosus muscle.r"
HAMS = [BF_L, BF_S, ST, SM]
GAS_L, GAS_M = "Lateral head of gastrocnemius muscle.r", "Medial head of gastrocnemius muscle.r"
GAS = [GAS_L, GAS_M]
FOOT = ["Talus.r", "Calcaneus.r", "Navicular bone.r", "Cuboid bone.r", "Medial cuneiform bone.r",
        "Intermediate cuneiform bone.r", "Lateral cuneiform bone.r"] + \
       [f"{k} metatarsal bone.r" for k in ("First", "Second", "Third", "Fourth", "Fifth")]
TOES = ["Proximal phalanx of first finger of foot.r", "Distal phalanx of first finger of foot.r"] + \
       [f"{p} phalanx of {f} finger of foot.r" for f in ("second", "third", "fourth")
        for p in ("Proximal", "Middle", "Distal")] + \
       ["Proximal phalanx of fifth finger of foot.r", "Middle phalanx of fifth finger of foot.r",
        "Distal phalanx of fifth finger of foot.r"]

HIP_C = {"fit": FEMUR, "at": [0.85, 0.4, 0.97], "r": 0.022}  # the femoral head's centre (fmt-types-43's hip moves)
HIP_XYZ = np.array([-0.0795, 0.0085, 0.862])                 # about where that lands (for the squat's sums only)
KNEE_C = np.array([-0.088, 0.028, 0.455])                    # the knee's turning point (fmt-types-72, 109)
ANKLE = np.array([-0.075, 0.037, 0.075])                     # the talus dome, the ankle's turning point
TOE_LINE = np.array([-0.10, -0.072, 0.019])                  # the metatarsal heads, where a calf raise pivots


def rx(deg):
    a = np.radians(deg)
    return np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]])


def r6(v):
    return [round(float(x), 4) for x in v]


def tissue(parts):
    return {p: "myocardium" for p in parts}


def reps(starts, up, hold, down):
    """(time, f) stops for a rep at each start: 0 at rest, 1 at the top of the move."""
    s = [(0.0, 0.0)]
    for t in starts:
        s += [(t, 0.0), (t + up, 1.0), (t + up + hold, 1.0), (t + up + hold + down, 0.0)]
    return s


def keys(stops, pose):
    """Move keys [t, rx, ry, rz, tx, ty, tz] from rep stops and a pose(f) -> [rx, ry, rz, tx, ty, tz]."""
    return [[round(t, 3)] + [round(float(v), 4) for v in pose(f)] for t, f in stops]


def glow(parts, stops):
    """The working muscle's wash, up with each rep (its strength follows the move)."""
    return {"parts": parts, "color": GLOW, "keys": [[round(t, 3), round(G_REST + (G_ON - G_REST) * f, 3)] for t, f in stops]}


def span(part, top, bottom, top_group=0, bottom_group=1):
    """A muscle hooked between two groups over the stretch from `top` to `bottom` (fractions of its box)."""
    return {"part": part, "from": pt(part, top, group=top_group), "to": pt(part, bottom, group=bottom_group)}


def shot(model, parts, orient, frame, focus, zoom, pin, moves, muscles, working, stops, notes, **extra):
    """One move's show: bones in the usual bone colours, every muscle in wet muscle tissue, the working ones glowing
    with the reps. The chart picture is taken near the top of the second rep."""
    s = {"model": model, "parts": parts, "orient": list(orient), "frame": frame, "moves": moves,
         "pin": pin, "focus": focus, "zoom": zoom, "chart_t": extra.pop("chart_t", 1.2),
         "organ": {"tissue": tissue(muscles), "glow": [glow(working, stops)], "notes": notes,
                   **({"alpha": extra.pop("alpha")} if "alpha" in extra else {})}, **extra}
    return s


# 1. straight-leg raise: lying on the back (seen from the outer side, head to the left), the whole leg lifts with the
#    knee locked straight and lowers again; the quadriceps on the front of the thigh glow with each lift. The rectus
#    femoris starts on the pelvis, so its top is hooked to the still hip bone.
SLR_STOPS = reps([0.3, 3.0, 5.7, 8.4], up=1.0, hold=0.6, down=1.0)
SLR_LEG = [FEMUR, PATELLA, TIBIA, FIBULA, VL, VM]
SLR = shot(
    "thigh", [HIP, FEMUR, PATELLA, TIBIA, FIBULA, RF, VL, VM], (-90, 0, 90),
    [[-0.17, -0.32, 0.36], [-0.02, 0.12, 1.0]], pt(VL, [0.5, 0.0, 0.55]), 0.5, pt(RF, [0.5, 0.0, 0.55]),
    [{"parts": SLR_LEG, "pivot": HIP_C, "keys": keys(SLR_STOPS, lambda f: [-35 * f, 0, 0, 0, 0, 0])}],
    QUADS, QUADS, SLR_STOPS,
    [note("QUADRICEPS", ["L2", "END"], pt(VL, [0.5, 0.0, 0.5]), [540, 1060], CREAM)],
    spans=[span(RF, [0.5, 0.5, 1.0], [0.5, 0.5, 0.86])], clear_parts=QUADS + [PATELLA],
    chart_frame=[[-0.17, -0.3, 0.4], [-0.02, 0.1, 1.0]])

# 2. hamstring curl: standing, seen from behind and the outer side, the knee bends until the heel comes up toward the
#    bottom, then lowers; the four hamstrings glow, each hooked to the shin over its lower end so they bend at the knee.
#    The calf's two heads ride the shin, their tops hooked to the thigh bone they start on.
CURL_PIN = [-0.0892, 0.0766, 0.65]  # the long head of biceps femoris, back surface, 60% up (its still top part)
CURL_STOPS = reps([0.3, 2.9, 5.5, 8.1], up=0.9, hold=0.5, down=0.9)
SHIN = [TIBIA, FIBULA] + FOOT + TOES
CURL = shot(
    "hamstring", [HIP, FEMUR, PATELLA] + HAMS + GAS + SHIN, (0, 0, 130),
    [[-0.16, -0.12, 0.0], [-0.0, 0.42, 0.95]], pt(BF_L, [0.5, 1.0, 0.45]), 0.6, xyz(CURL_PIN),
    [{"parts": SHIN + GAS, "pivot": xyz(KNEE_C), "keys": keys(CURL_STOPS, lambda f: [75 * f, 0, 0, 0, 0, 0])}],
    HAMS + GAS, HAMS, CURL_STOPS,
    [note("HAMSTRINGS", ["L2", "END"], pt(BF_L, [0.5, 1.0, 0.6]), [540, 1060], CREAM)],
    spans=[span(m, [0.5, 0.5, 0.4], [0.5, 0.5, 0.0]) for m in HAMS] +
          [span(g, [0.5, 0.5, 1.0], [0.5, 0.5, 0.7], 0, 1) for g in GAS],
    clear_parts=HAMS, chart_frame=[[-0.16, -0.05, 0.3], [-0.0, 0.35, 0.95]], alpha={g: 0.3 for g in GAS})

# 3. side-lying leg raise: lying on the left side (seen from behind, head to the left, the right leg on top), the
#    top leg lifts out to the side and lowers; the gluteus medius on the side of the hip glows, hooked from the
#    pelvis (its top) to the thigh bone's greater trochanter (its end), so it shortens as the leg lifts.
SIDE_STOPS = reps([0.3, 3.0, 5.7, 8.4], up=1.0, hold=0.6, down=1.0)
SIDE_LEG = [FEMUR, PATELLA, TIBIA, FIBULA]
SIDE = shot(
    "thigh", [HIP, GMED] + SIDE_LEG, (0, 90, 180),
    [[-0.22, -0.06, 0.55], [0.0, 0.1, 1.02]], pt(GMED, [0.5, 0.5, 0.5]), 0.5, pt(GMED, [0.3, 0.7, 0.7]),
    [{"parts": SIDE_LEG, "pivot": HIP_C, "keys": keys(SIDE_STOPS, lambda f: [0, 28 * f, 0, 0, 0, 0])}],
    [GMED], [GMED], SIDE_STOPS,
    [note("GLUTEUS MEDIUS", ["L2", "END"], pt(GMED, [0.3, 0.7, 0.7]), [540, 1060], CREAM)],
    spans=[span(GMED, [0.5, 0.5, 1.0], [0.05, 0.5, 0.0])], clear_parts=[GMED, HIP],
    chart_frame=[[-0.3, -0.06, 0.5], [0.0, 0.1, 1.02]])


# 4. calf raise: standing, seen from the outer side, the heel lifts as the foot turns about the ball of the foot (the
#    toes stay down) and the whole leg rides up on the ankle; both heads of the gastrocnemius glow. Their tops start on
#    the thigh bone, above the knee (the leg moves as one piece here, so nothing needs hooking).
def calf_pose(f, deg=24):
    a = ANKLE - TOE_LINE
    lift = rx(deg * f) @ a - a  # where the ankle goes as the foot turns about the toes' line
    return lift


CALF_PIN = [-0.1076, 0.1064, 0.382]  # the lateral gastrocnemius, back surface, 60% up (rides the leg, move 2)
CALF_STOPS = reps([0.3, 2.8, 5.3, 7.8], up=0.8, hold=0.6, down=1.0)
CALF_LEG = [FEMUR, PATELLA, TIBIA, FIBULA] + GAS
CALF = shot(
    "hamstring", CALF_LEG + FOOT + TOES, (0, 0, 90),
    [[-0.15, -0.16, 0.0], [-0.03, 0.12, 0.6]], pt(GAS_L, [0.5, 0.7, 0.55]), 0.8, {**xyz(CALF_PIN), "group": 2},
    [{"parts": FOOT, "pivot": xyz(TOE_LINE), "keys": keys(CALF_STOPS, lambda f: [24 * f, 0, 0, 0, 0, 0])},
     {"parts": CALF_LEG, "pivot": xyz(ANKLE), "keys": keys(CALF_STOPS, lambda f: [0, 0, 0, *calf_pose(f)])}],
    GAS, GAS, CALF_STOPS,
    [note("GASTROCNEMIUS", ["L2", "END"], pt(GAS_L, [0.5, 1.0, 0.6]), [540, 1060], CREAM),
     note("STARTS ON THE\nTHIGH BONE", ["L3", "END"], pt(FEMUR, [0.5, 1.0, 0.05]), [560, 820], BLUE)],
    clear_parts=GAS + ["Calcaneus.r"], chart_frame=[[-0.15, -0.16, 0.0], [-0.03, 0.12, 0.6]])


# 5. half squat: standing, seen from behind and the outer side (so the gluteus maximus shows its outer face), the
#    shin tips forward at the ankle, the knee bends about 53 degrees and the hips go back with the pelvis kept upright,
#    then back up. Dec 17 review: at a 57-degree hip bend (pelvis leaning forward) with only the glute's lower half
#    hooked, it ballooned off the bone as a separate ball; a 35-degree hip bend with the whole muscle blended pelvis to
#    thigh keeps it on the bone; the quadriceps and the gluteus
#    maximus glow. Three groups: shin (about the ankle), thigh (about the knee, carried to where the knee went) and
#    pelvis (about the hip, carried along). The rectus femoris and gluteus maximus are hooked pelvis to thigh; the
#    patellar tendon is a strap from the kneecap to the shin.
SQ_SHIN, SQ_THIGH, SQ_PELVIS = 18, -35, 0


def squat(f):
    """The three groups' [rx, 0, 0, tx, ty, tz] at squat depth f (0 standing, 1 at the bottom)."""
    k2 = ANKLE + rx(SQ_SHIN * f) @ (KNEE_C - ANKLE)
    h2 = k2 + rx(SQ_THIGH * f) @ (HIP_XYZ - KNEE_C)
    return ([SQ_SHIN * f, 0, 0, 0, 0, 0], [SQ_THIGH * f, 0, 0, *(k2 - KNEE_C)], [SQ_PELVIS * f, 0, 0, *(h2 - HIP_XYZ)])


SQ_STOPS = reps([0.3, 3.0, 5.7, 8.4], up=1.1, hold=0.4, down=1.0)
PATELLAR = {"name": "Patellar tendon", "from": pt(PATELLA, [0.5, 0.1, 0.05]), "to": pt(TIBIA, [0.42, 0.0, 0.86]),
            "width": 0.022, "thick": 0.0045, "kind": "ligament"}
SQ_SHIN_P, SQ_THIGH_P, SQ_PELVIS_P = [TIBIA, FIBULA], [FEMUR, PATELLA, VL, VM], [HIP]
SQUAT = shot(
    "thigh", SQ_PELVIS_P + [GMAX, RF] + SQ_THIGH_P + SQ_SHIN_P, (0, 0, 125),
    [[-0.17, -0.2, 0.25], [-0.0, 0.3, 1.02]], pt(VL, [0.5, 0.3, 0.6]), 0.75, pt(VL, [0.5, 0.0, 0.5]),
    [{"parts": SQ_SHIN_P, "pivot": xyz(ANKLE), "keys": keys(SQ_STOPS, lambda f: squat(f)[0])},
     {"parts": SQ_THIGH_P, "pivot": xyz(KNEE_C), "keys": keys(SQ_STOPS, lambda f: squat(f)[1])},
     {"parts": SQ_PELVIS_P, "pivot": xyz(HIP_XYZ), "keys": keys(SQ_STOPS, lambda f: squat(f)[2])}],
    QUADS + [GMAX], QUADS + [GMAX], SQ_STOPS,
    [note("QUADS", ["L2", "END"], pt(VL, [0.5, 0.0, 0.45]), [600, 1080], CREAM),
     note("GLUTES", ["L2", "END"], pt(HIP, [0.5, 1.0, 0.7]), [600, 700], CREAM)],
    spans=[span(RF, [0.5, 0.5, 1.0], [0.5, 0.5, 0.85], 3, 2), span(GMAX, [0.5, 0.8, 1.0], [0.4, 0.3, 0.0], 3, 2)],
    bands=[PATELLAR], clear_parts=QUADS + [GMAX, PATELLA], chart_frame=[[-0.17, -0.2, 0.06], [-0.0, 0.3, 1.02]])

QUAD_PH = "[quadriceps](kwˈɑːdɹɪsˌɛps)"
SEND = "Send this to the gym partner who skips leg day 🦵"
KNEES_LOVE = ("knees_love", {
    "id": "fmt-types-113", "scene": "parts", "experiment": EXPERIMENT,
    "for": "Gym-goers, runners, anyone whose knees ache on stairs, and PT, nursing and A&P students: five widely "
           "recommended knee-strengthening moves, each shown as the muscle it works on a real 3D leg (the quadriceps, "
           "hamstrings, gluteus medius, calf and glutes). The sibling of '5 everyday habits your knees hate'. They send "
           "it to the gym partner who skips leg day, and the closing grid of all five is the screenshot.",
    "title": "5 moves your knees love", "question": "Which one do you skip?",
    "hook": "Your knees love these 5 moves.", "hook_title": "5 MOVES YOUR KNEES LOVE",
    "intro": "5 moves, and the muscle each one works.", "skip_intro": True,
    "flash": ["slr", "curl", "side", "calf", "squat"],
    "types": [
        ty("slr", "1/5 STRAIGHT LEG", ["Straight leg", "quadriceps"], "none",
           [f"{n(1)}, straight-leg raises. The leg lifts with the knee kept straight.",
            f"That works your {QUAD_PH}, on the front of your thigh.",
            "They straighten your knee and help support it."], SLR),
        ty("curl", "2/5 LEG CURL", ["Hamstring curl", "hamstrings"], "none",
           [f"{n(2)}, hamstring curls. Your knee bends and your heel comes up behind you.",
            "That works your hamstrings, on the back of your thigh.",
            "They bend your knee and pull your shin bone back,",
            "which can reduce strain on your ACL."], CURL),
        ty("side", "3/5 SIDE LEG RAISE", ["Side leg raise", "gluteus medius"], "none",
           [f"{n(3)}, side-lying leg raises. Your top leg lifts out to the side.",
            "That works your [gluteus medius](ɡlˈuːtiəs mˈiːdiəs), on the side of your hip.",
            "It helps control your knee's position, especially on one leg.",
            "Weak hips may let the knee drift inward."], SIDE),
        ty("calf", "4/5 CALF RAISE", ["Calf raise", "gastrocnemius"], "none",
           [f"{n(4)}, calf raises. Up onto your toes, then slowly back down.",
            "That works your calf muscles, including the [gastrocnemius](ɡˌæstɹəknˈiːmiəs).",
            "It starts on your thigh bone, just above the knee,",
            "so it crosses the back of your knee too."], CALF),
        ty("squat", "5/5 HALF SQUAT", ["Half squat", "quads, glutes, hams"], "none",
           [f"{n(5)}, half squats.",
            "You lower partway, as if sitting into a chair, then stand back up.",
            "That works your quads, glutes and hamstrings."], SQUAT),
    ],
    "outro": [SEND.rsplit(" ", 1)[0] + "."],
    "grid_title": "5 MOVES YOUR KNEES LOVE",
    "why": "The muscle each move works. All five are in the AAOS (OrthoInfo) knee conditioning program, which also "
           "has leg extensions, leg presses and more. Straight-leg raises work the quadriceps on the front of the thigh, "
           "which straighten and help support the knee, with the knee kept straight. Hamstring curls work the "
           "hamstrings on the back of the thigh; they bend the knee and pull the shin bone back, which research "
           "suggests can reduce strain on the ACL. Side-lying leg raises (hip abduction) work the hip abductors, "
           "mainly the gluteus medius on the side of the hip; hip muscles help control the knee's position, especially "
           "on one leg, and weak hips may let the knee drift inward (the evidence is mixed). Calf raises work the "
           "calf muscles; the gastrocnemius starts on the thigh bone just above the knee, so it crosses the back of "
           "the knee. Half squats work the quadriceps, glutes and hamstrings. If you have knee "
           "pain, talk to a doctor or physical therapist.",
    "hashtags": ["#knees", "#kneepain", "#anatomy", "#physicaltherapy", "#legday"],
    "sources": [],  # filled from the blind fact-check (main below)
    "credit": CREDIT, "send": SEND, "music": "lofi-3",
    "caption_first": "5 moves from the AAOS knee conditioning program, and the muscles each one works 🦵",
    "caption_second": "General education, not a personal plan: if you have knee pain, talk to a doctor or physical "
                      "therapist about which exercises suit you.",
    "caption_extra": "Follow for the next one 👀",
    "goal": "study", "value": True, "flash_close": True, "caption_clear": True,
    "speed": 1.19, "line_gap": 0.26, "type_tail": 0.2, "outro_seconds": 0.64, "end_seconds": 1.0})

def hook_repins(q, pins):
    """Dec 17 review fix (as fmt-types-104, PR #163): the hook montage plays copies of the type shots ("hook_shows",
    each "of" its type, "repin") whose label pin sits lower on the muscle, so "2/5 LEG CURL" and "4/5 CALF RAISE" land
    under the big title instead of behind it. Only the pin moves (the camera aims at "focus"); the types keep theirs."""
    out = {}
    for t in q["types"]:
        if t["name"] in pins:
            out[t["name"] + "_hook"] = {"of": t["name"], "label": t["label"], "sound": t["sound"], "repin": True,
                                        "show": {**t["show"], "organ": {"notes": []},
                                                 "pin": {**t["show"]["pin"], "xyz": pins[t["name"]]}}}
    q["hook_shows"] = out
    q["flash"] = [n + "_hook" if n in pins else n for n in q["flash"]]


SOURCES = [  # what the blind fact-check opened and confirmed (~/.anatomy-studio/checks/fmt-types-113-facts.json)
    "https://www.orthoinfo.org/en/recovery/knee-conditioning-program/",
    "https://openstax.org/books/anatomy-and-physiology-2e/pages/11-6-appendicular-muscles-of-the-pelvic-girdle-and-lower-limbs",
    "https://teachmeanatomy.info/lower-limb/muscles/thigh/hamstrings/",
    "https://teachmeanatomy.info/encyclopaedia/g/gastrocnemius/",
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC9325827",
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC4556293",
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC8304771/",
]

hook_repins(KNEES_LOVE[1], {"curl": [-0.0892, 0.0766, 0.52], "calf": [-0.1076, 0.1064, 0.22]})

# fmt-types-135 (Dec 18, Yashas approved 113 and asked for a LOOK TEST): an exact copy of 113 with ONE change, the studio
# backdrop's colours ("backdrop", anatomy/types.py studio()). Same script, voice, pace, shots, labels, notes, chart and
# outro. The title names the variant (so the sample file says which look it is); "youtube_title" keeps 113's public
# title, which series.youtube_title would otherwise build from the title.
LOOK_NAME = "navy studio"
BACKDROP = {"light": [[96, 116, 156], [36, 48, 80]], "dark": [[72, 88, 124], [14, 20, 40]],
            "chart": [[42, 54, 84], [4, 6, 14]]}
LOOK = ("knees_love_look", {
    **json.loads(json.dumps(KNEES_LOVE[1])), "id": "fmt-types-135",
    "title": f"{KNEES_LOVE[1]['title']} ({LOOK_NAME} look)",
    "youtube_title": f"{KNEES_LOVE[1]['title']}: {KNEES_LOVE[1]['question']}",
    "variant": f"look test: {LOOK_NAME} backdrop", "look_test_of": "fmt-types-113", "backdrop": BACKDROP})

if __name__ == "__main__":
    for file, q in (KNEES_LOVE, LOOK):
        q["sources"] = SOURCES
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
