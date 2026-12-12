"""Writes "Never Mix Them Up Again" #35 (fmt-types-90, varus vs valgus) into banks/types/varus_valgus.json: a Dec 10
value video (a whole exam set on real 3D bones, something moving every 2-3 s, the closing chart as the study sheet).

    python scripts/value_d_bank.py

7 parts: valgus, varus, the L trick, the exam trap, hallux valgus (bunion), the carrying angle, valgus/varus stress.
Every angle is seen forming on the bones. The models are RIGHT limbs, so in body coordinates (x more negative toward the
right side, y negative to the front, z up) LATERAL is -x and MEDIAL is +x (checked on the knee model: the fibula and the
fibular collateral ligament sit at x -0.12, the tibial collateral ligament at x -0.04). A limb hanging down that turns
about the +y axis by a positive angle swings its far end toward -x, lateral: that is how fmt-types-abduction lifts the
right arm and leg out to the side with a positive ry, so a POSITIVE ry at a joint is valgus and a NEGATIVE one is varus
for the knee and the elbow. For the big toe (pointing to -y) a turn about z of +a swings the tip to +x, medial, so
hallux valgus (tip lateral) is a rotation of the toe back toward 0 from a positive start (the model's toe already
leans out: its proximal phalanx points about 24 degrees lateral of straight ahead; measured Dec 10 from the .blend).

Knock knees (and bow legs) are chained: the thigh bone turns at the hip (knee in / out) and the shin turns at the knee
relative to it, so the knee goes in while the shin points out. Joint points were read from the meshes (Blender, under
the studio lock): hip (the abduction pivot of the thigh model), knee (-0.080, 0.030, 0.440: the top of the tibia),
elbow (-0.225, 0.035, 1.095: between the humerus's lower end and the ulna and radius heads), the big toe's joint
(-0.0725, -0.082, 0.020: where the first metatarsal's head meets the proximal phalanx).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study_b_bank import PH, study as _study  # noqa: E402
from value_b_bank import X, Y, Z, about, compact, move, rot  # noqa: E402
from writer_bank import BANK, pt, ty  # noqa: E402

PH.update({36: "θˈɜːɾi sˈɪks"})
SEND = "Send this to the lab partner who always swaps them 📚"


def study(*args, **kw):
    file, q = _study(*args, **kw)
    return file, {**q, "goal": "study", "value": True}


# --- the leg (model "leg": hip to toes, front view, the right leg is on the viewer's left) ---------------------------
HIP = [-0.078, 0.006, 0.863]
KNEE = [-0.080, 0.030, 0.440]
LEG_FEMUR = ["Femur.r", "Patella.r"]
LEG_LOWER = ["Tibia.r", "Fibula.r", "Calcaneus.r", "Cuboid bone.r", "Intermediate cuneiform bone.r",
             "Lateral cuneiform bone.r", "Medial cuneiform bone.r", "Navicular bone.r", "Talus.r",
             "First metatarsal bone.r", "Second metatarsal bone.r", "Third metatarsal bone.r",
             "Fourth metatarsal bone.r", "Fifth metatarsal bone.r"] + [
    f"{w} phalanx of {n} finger of foot.r" for n in ("first", "second", "third", "fourth", "fifth")
    for w in ("Proximal", "Middle", "Distal") if not (w == "Middle" and n in ("first", "fifth"))]
LEG_ALL = LEG_FEMUR + LEG_LOWER
LEG_BOX = [[-0.24, -0.08, 0.0], [0.08, 0.1, 0.92]]
REST = {}
KNOCK = {"thigh": -6.0, "shin": 16.0}  # valgus: the knee goes in (medial), the shin turns out (lateral) from it
BOW = {"thigh": 6.0, "shin": -16.0}  # varus: the knee goes out, the shin turns in


def leg_moves(stops, stops2=None):
    """The thigh bone turns at the hip, the shin and foot turn at the knee on top of that (a chain, so the knee stays
    joined)."""
    def thigh(p):
        return about(HIP, rot(Y, p.get("thigh", 0.0)))

    def lower(p):
        return thigh(p) @ about(KNEE, rot(Y, p.get("shin", 0.0)))
    return [move(LEG_FEMUR, thigh, HIP, stops, stops2), move(LEG_LOWER, lower, KNEE, stops, stops2)]


def leg(moves, lit=("Tibia.r",), **extra):
    return {"model": "leg", "parts": LEG_ALL, "orient": [0, 0, 0], "frame": LEG_BOX, "moves": moves, "lit": list(lit),
            "pin": pt("Tibia.r", [0.5, 0.0, 0.5]), "focus": {"xyz": [-0.08, 0.03, 0.46]}, "zoom": 1.0, "chart_t": 0.0,
            **extra}


# one clean there-and-back per term (seconds after the beat starts)
VALGUS_SHOW = leg(leg_moves([(0, REST), (0.6, REST), (2.0, KNOCK), (5.5, KNOCK), (7.0, REST)]))
VARUS_SHOW = leg(leg_moves([(0, REST), (0.4, REST), (1.5, BOW), (3.6, BOW), (5.0, REST)]))
TRICK_SHOW = leg(leg_moves([(0, REST), (0.4, REST), (1.5, KNOCK), (3.7, KNOCK), (5.2, REST)]))
TRAP_SHOW = leg(
    leg_moves([(0, REST), (0.3, REST), (1.5, KNOCK), (7.2, KNOCK), (8.6, REST)]),
    lit=("Femur.r", "Tibia.r"),
    organ={"notes": [
        {"text": "KNEE: IN", "when": ["L2", "END"], "pins": [pt("Femur.r", [0.5, 1.0, 0.5])], "place": [760, 800],
         "color": [255, 220, 120]},
        {"text": "SHIN: OUT", "when": ["L2+1.2", "END"], "pins": [pt("Tibia.r", [0.5, 0.0, 0.5])], "place": [760, 1040],
         "color": [255, 125, 165]}]})

# --- the big toe (model "leg": the foot seen from above) ---------------------------------------------------------------
MTP = [-0.0725, -0.082, 0.020]
TOE = ["Proximal phalanx of first finger of foot.r", "Distal phalanx of first finger of foot.r"]
FOOT = [p for p in LEG_LOWER if p not in ("Tibia.r", "Fibula.r")]
STRAIGHT, BUNION = {"toe": 30.0}, {"toe": 0.0}  # the model's toe already leans out about 24 degrees: that is the bunion; it starts 30 turned in, i.e. 6 past straight
BUNION_SHOW = {
    "model": "leg", "parts": FOOT, "orient": [-90, 0, 180],
    "frame": [[-0.13, -0.15, 0.0], [-0.01, 0.1, 0.1]],
    "moves": [move(TOE, lambda p: about(MTP, rot(Z, p.get("toe", 0.0))), MTP,
                   [(0, STRAIGHT), (0.5, STRAIGHT), (2.2, BUNION), (5.0, BUNION), (6.5, STRAIGHT)])],
    "lit": TOE, "pin": pt(TOE[0], [0.5, 0.5, 0.5]), "focus": {"xyz": [-0.075, -0.06, 0.02]}, "zoom": 1.0,
    "chart_t": 2.5}

# --- the carrying angle (model "elbow": the humerus, radius, ulna and hand, front view) ------------------------------
ELBOW = [-0.225, 0.035, 1.095]
FOREARM = ["Radius.r", "Ulna.r"] + [f"{p} bone.r" for p in
                                     ("Scaphoid", "Lunate", "Triquetrum", "Pisiform", "Trapezium", "Trapezoid",
                                      "Capitate", "Hamate")] + [
    f"{w} metacarpal bone.r" for w in ("First", "Second", "Third", "Fourth", "Fifth")] + [
    f"{w} phalanx of {n} finger of hand.r" for n in ("first", "second", "third", "fourth", "fifth")
    for w in ("Proximal", "Middle", "Distal") if not (w == "Middle" and n == "first")]
IN_LINE, CARRY = {"fore": 0.0}, {"fore": 12.0}
CARRY_SHOW = {
    "model": "elbow", "parts": ["Humerus.r"] + FOREARM, "orient": [0, 0, 0],
    "frame": [[-0.42, -0.06, 0.58], [-0.08, 0.1, 1.42]],
    "moves": [move(FOREARM, lambda p: about(ELBOW, rot(Y, p.get("fore", 0.0))), ELBOW,
                   [(0, IN_LINE), (0.5, IN_LINE), (1.8, CARRY), (5.0, CARRY), (6.5, IN_LINE)])],
    "lit": ["Radius.r", "Ulna.r"], "pin": pt("Ulna.r", [0.5, 0.2, 0.5]), "focus": {"xyz": [-0.24, 0.03, 1.0]},
    "zoom": 0.9, "chart_t": 3.0}

# --- valgus and varus stress (model "knee": both collateral ligaments) ------------------------------------------------
KNEE_SHOW_PARTS = ["Femur.r", "Patella.r", "Tibia.r", "Fibula.r", "Medial meniscus.r", "Lateral meniscus.r",
                   "Superficial part of tibial collateral ligament.r", "Fibular collateral ligament.r"]
SHIN = ["Tibia.r", "Fibula.r", "Medial meniscus.r", "Lateral meniscus.r"]
MCL, LCL = KNEE_SHOW_PARTS[6], KNEE_SHOW_PARTS[7]
PUSH_OUT, PUSH_IN = {"shin": 8.0}, {"shin": -8.0}
STRESS_SHOW = {
    "model": "knee", "parts": KNEE_SHOW_PARTS, "orient": [0, 0, 0], "frame": [[-0.26, -0.06, 0.2], [0.1, 0.1, 0.7]],
    "moves": [move(SHIN, lambda p: about(KNEE, rot(Y, p.get("shin", 0.0))), KNEE,
                   [(0, REST), (0.4, REST), (1.2, PUSH_OUT), (3.2, PUSH_OUT), (4.0, REST), (4.4, REST), (5.2, PUSH_IN),
                    (6.9, PUSH_IN), (7.8, REST)])],
    "lit": [MCL, LCL], "pin": pt(MCL, [0.5, 0.5, 0.5]), "focus": {"xyz": [-0.08, 0.03, 0.44]}, "zoom": 0.8,
    "chart_t": 0.0,
    "organ": {"notes": [
        {"text": "MCL", "when": ["L1+2.0", "L2"], "pins": [pt(MCL, [0.5, 0.5, 0.5])], "place": [790, 1000],
         "color": [255, 220, 120]},
        {"text": "LCL", "when": ["L2+0.8", "END"], "pins": [pt(LCL, [0.5, 0.5, 0.5])], "place": [290, 1000],
         "color": [255, 125, 165]}]}}

VAL, VAR = "[valgus](vˈælɡəs)", "[varus](vˈɛɹəs)"
VAL_C, VAR_C = "[Valgus](vˈælɡəs)", "[Varus](vˈɛɹəs)"
HALLUX = "[Hallux](hˈælʌks)"

WHY = ("Varus and valgus describe an angle at a joint: in valgus the bone distal (below or beyond) the joint angles "
       "away from the midline of the body (laterally); in varus it angles toward the midline (medially). The name "
       "follows the distal segment, not the joint. At the knee, genu valgum (knock knees) brings the knees together "
       "while the shins angle outward; genu varum (bow legs) bows the knees outward with the shins angled inward. "
       "Mnemonic: valgus contains an L, for lateral. Hallux valgus (a bunion) is the big toe angling laterally, toward "
       "the other toes. The elbow has a normal small valgus angle with the arm extended and the palm forward, the "
       "carrying angle. A valgus stress at the knee loads (stretches) the medial (tibial) collateral ligament, the MCL; a "
       "varus stress loads the lateral (fibular) collateral ligament, the LCL.")

BANK_ITEM = study(
    "fmt-types-90", "varus_valgus", 35, "Varus", "Valgus",
    f"{VAR_C} versus {VAL}. You'll never mix them up again.",
    "Varus vs valgus: 7 parts you'll never mix up again",
    "2 words, 3 joints, 1 trap, 1 trick: 7 parts.", [
        ty("valgus", "VALGUS", ["Valgus", "out: knock knees"], "none",
           [f"{VAL_C}. The bone below the joint angles outward, away from your midline.",
            "At the knee, that's knock knees: knees in, shins out."], VALGUS_SHOW),
        ty("varus", "VARUS", ["Varus", "in: bow legs"], "none",
           [f"{VAR_C}. The bone below the joint angles inward.", "At the knee, that's bow legs."], VARUS_SHOW),
        ty("trick", "MEMORY TRICK", ["Trick", "L = lateral"], "none",
           [f"Memory trick: {VAL} has an L, for lateral. The lower bone points laterally."], TRICK_SHOW),
        ty("trap", "EXAM TRAP", ["Exam trap", "far bone names it"], "none",
           ["Exam trap: the name follows the far bone, not the joint.",
            "With [knock](nˈɑːk) knees the knee moves in, but the shin points out.",
            f"So it's {VAL}."], TRAP_SHOW),
        ty("bunion", "HALLUX VALGUS", ["Hallux valgus", "bunion"], "none",
           [f"{HALLUX} {VAL}. The big toe angles outward, toward your other toes.",
            "The bump it makes at the base is the [bunion](bˈʌnjən)."], BUNION_SHOW),
        ty("carrying", "YOUR ELBOW", ["Carrying angle", "normal valgus"], "none",
           [f"Your elbow has a small {VAL} angle built in.",
            "Arm straight, palm forward, it's called the carrying angle."], CARRY_SHOW),
        ty("stress", "STRESS", ["Stress", "valgus MCL, varus LCL"], "none",
           [f"Stress. A {VAL} force at the knee stretches the inner ligament, the [M C L](ˌɛmsˌiːˈɛl).",
            f"A {VAR} force stretches the outer one, the [L C L](ˌɛlsˌiːˈɛl)."], STRESS_SHOW),
    ], ["valgus", "varus", "bunion", "stress"], "Which one did you always swap?",
    WHY,
    ["https://www.ncbi.nlm.nih.gov/books/NBK559244/", "https://www.ncbi.nlm.nih.gov/books/NBK431095",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC3183177"],
    "lofi-4",
    "PT, athletic-training, nursing, A&P and pre-med students, who lose exam points swapping varus and valgus. They "
    "send it to the lab partner who always mixes the two up (help: the angle forms on real 3D bones at the knee, big "
    "toe and elbow, with an L trick and the exam trap), and the closing chart is a study sheet worth saving.",
    send=SEND, hook_title="VARUS VS VALGUS", grid_title="VARUS VS VALGUS",
    question="Varus vs valgus. Which one did you always swap?",
    caption_first="Varus vs valgus, shown moving on real bones, for your exam 🦴", line_gap=0.32, flash_close=True)

BANK_ITEM = (BANK_ITEM[0], {**BANK_ITEM[1], "caption_clear": True})  # Dec 12: the subject ends 50 px above the caption band (anatomy/types.py clear_spec)
ITEMS = [BANK_ITEM]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
