"""Writes five more "Never Mix Them Up Again" study videos (#10 to #14) into banks/types/ (studio chat, Dec 7, 2026:
the follower push, ~/.anatomy-studio/briefs/dec7-common.md). Same mold and helpers as scripts/study_bank.py (the
pair as the big title from frame 0, "<X> versus <Y>. You'll never mix them up again.", each term on real bones with
a memory trick and the exam trap, the closing chart as a study sheet), series number in the caption.

    python scripts/study_a_bank.py

fmt-types-58 (#10) meniscus vs ACL and the knee's ligaments (a viewer asked "What about meniscus?"), 59 (#11) flexion
vs extension at each joint, 60 (#12) medial vs lateral and the direction traps (a sharper, trap-first sequel of
fmt-types-13), 61 (#13) sagittal vs coronal: the planes with the skull sutures they're named after and the axis trap
(a sequel of fmt-types-12), 62 (#14) surgical vs anatomical neck: six humerus landmarks (dots on the atlas humerus). Shots reuse blocks that already rendered well (writer_bank.old()); the new ones are the knee ligaments
at rest, the skeleton's shoulder, hip and neck moving in the sagittal plane, and the skull sutures.
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study_bank import bare, two  # noqa: E402
from study_bank import study as _study  # noqa: E402
from writer_bank import BANK, DIAGNOSE, old, pt, ty  # noqa: E402

SAVE = "Save this for your practical."


def study(*args, **extra):
    """study_bank.study() plus the save line for students (dec7-common.md) in the caption under the series line, and
    a slightly tighter pace (0.32 s between lines, as fmt-types-16 allows) so each stays under the queue's 80 s."""
    file, q = _study(*args, **extra)
    q["caption_extra"] += f"\n{SAVE} 📌"
    q["line_gap"] = 0.32
    return file, q

TAGS = ["#anatomy", "#anatomyandphysiology", "#nursingstudent", "#premed", "#physicaltherapy"]
MEN, MENS = "[Meniscus](mənˈɪskəs)", "[meniscus](mənˈɪskəs)"
CRU = "[cruciate](kɹˈuːʃiːˌeɪt)"
TEARS = "[tears](tˈɛɹz)"

# --- fmt-types-58: meniscus vs ACL, the PCL, MCL, LCL and the unhappy triad (model "knee") -------------------------
KNEE_ACL = old("hurt_knee", "acl")  # the shin twisting, the cruciates hooked between the bones, the femur see-through
SLIDE = [[0, 0, 0, 0], [0.6, 0, 0, 0], [1.3, 0, 0, 0, 0, -0.006, 0], [2.3, 0, 0, 0, 0, -0.006, 0], [3.0, 0, 0, 0]]
MENISCI = bare(old("hurt_knee", "meniscus"), ["Medial meniscus.r", "Lateral meniscus.r"], moves=[],
               pin=pt("Medial meniscus.r", [1.0, 0.5, 0.8]), chart_t=0.0)
ACL_REST = bare(KNEE_ACL, chart_t=0.6)  # the shin sliding forward a little, the ACL tightening
ACL_REST["moves"][0]["keys"] = SLIDE
PCL_REST = bare(old("hurt_knee_2", "pcl"), chart_t=0.6)  # the shin pushed back a little, the PCL tightening
PCL_REST["moves"][0]["keys"] = [k[:5] + [-k[5]] + k[6:] if len(k) == 7 else k for k in SLIDE]
MCL_REST = bare(old("hurt_knee", "mcl"), chart_t=0.6)  # the knee caving in a little, the inside band tightening
MCL_REST["moves"][0]["keys"] = [[0, 0, 0, 0], [0.6, 0, 0, 0], [1.2, 0, 8, 0], [2.2, 0, 8, 0], [2.9, 0, 0, 0]]
LCL_REST = bare(copy.deepcopy(DIAGNOSE["fmt-diagnose-27"]["shows"]["trap"]), chart_t=0.0)  # the outside, the LCL lit
TRIAD = copy.deepcopy(KNEE_ACL)
for k in ("tears", "hurt"):
    TRIAD.pop(k)
TRIAD.update({"orient": [0, 0, 10], "bands": copy.deepcopy(old("hurt_knee", "mcl")["bands"]),
              "lit": ["Anterior cruciate ligament.r", "MCL", "Medial meniscus.r"],
              "pin": pt("Anterior cruciate ligament.r", [0.5, 0.3, 0.6]), "chart_t": 0.6})
TRIAD["moves"][0]["keys"] = [[0, 0, 0, 0], [0.6, 0, 0, 0], [1.2, 0, 8, 0], [2.4, 0, 8, 0], [3.1, 0, 0, 0]]

# --- fmt-types-59: flexion vs extension at the elbow, shoulder, hip, knee and neck (models "forearm", "skeleton",
# "knee"). The skeleton's groups are the ones fmt-types-12 (planes.json) moved; turning about the body's x axis, a
# negative angle swings a limb that hangs down forward (the elbow's flexion in fmt-types-08 is -115), a positive one
# tips the head forward (fmt-types-12's nod).
PLANES_FRONTAL = old("planes", "frontal")
R_ARM = PLANES_FRONTAL["moves"][1]["parts"]
R_LEG = PLANES_FRONTAL["moves"][3]["parts"]
R_HAND = [p for p in R_ARM if p not in ("Humerus.r", "Radius.r", "Ulna.r")]
HEAD_PARTS = old("planes", "sagittal")["moves"][1]["parts"]
BODY = [[-0.42, -0.2, 0.0], [0.42, 0.2, 1.72]]
SHOULDER_J, HIP_J, NECK_J = {"xyz": [-0.17, 0.028, 1.38]}, {"xyz": [-0.085, 0.02, 0.87]}, {"xyz": [0, 0.02, 1.55]}


def skel(moves, lit, pin, focus, zoom, orient=(0, 0, 75), **extra):
    """The whole skeleton seen from its right side (so a move in the sagittal plane reads), one group moving."""
    return {"model": "skeleton", "orient": list(orient), "frame": BODY, "moves": moves, "lit": lit, "pin": pin,
            "focus": {"xyz": focus}, "zoom": zoom, "chart_t": 0.6, **extra}


ELBOW_FLEX = old("movements", "flexion")  # the forearm folding up and straightening (fmt-types-08)
SHOULDER_FLEX = skel([{"parts": R_ARM, "pivot": SHOULDER_J, "keys": [[0, 0, 0, 0], [0.9, -90, 0, 0]],
                       "keys2": [[0, -90, 0, 0], [0.9, 0, 0, 0]]}],
                     ["Humerus.r"], pt("Humerus.r", [0.5, 0.5, 0.5]), [-0.17, -0.12, 1.3], 0.7)
HIP_FLEX = skel([{"parts": R_LEG, "pivot": HIP_J, "keys": [[0, 0, 0, 0], [0.9, -70, 0, 0]],
                  "keys2": [[0, -70, 0, 0], [0.9, 0, 0, 0]]}],
                ["Femur.r"], pt("Femur.r", [0.5, 0.5, 0.5]), [-0.09, -0.15, 0.8], 0.85)
KNEE_FLEX = old("joints", "hinge")  # the shin bending back and straightening (fmt-types-03)
NECK_FLEX = skel([{"parts": HEAD_PARTS, "pivot": NECK_J, "keys": [[0, 0, 0, 0], [0.8, 28, 0, 0]],
                   "keys2": [[0, 28, 0, 0], [0.8, 0, 0, 0]]}],
                 HEAD_PARTS, pt("Mandible", [0.5, 0.0, 0.2]), [0, -0.02, 1.45], 0.4)
SIDE_BEND = skel([{"parts": HEAD_PARTS, "pivot": NECK_J,
                   "keys": [[0, 0, 0, 0], [0.8, 0, 25, 0], [1.6, 0, 0, 0], [2.4, 0, -25, 0], [3.2, 0, 0, 0]]}],
                 HEAD_PARTS, pt("Parietal bone.r", [0.0, 0.5, 0.5]), [0, -0.02, 1.45], 0.45, orient=(0, 0, 10))
HYPER = skel([{"parts": HEAD_PARTS, "pivot": NECK_J,
               "keys": [[0, 0, 0, 0], [0.9, -35, 0, 0], [2.6, -35, 0, 0], [3.4, 0, 0, 0]]}],
             HEAD_PARTS, pt("Mandible", [0.5, 0.0, 0.2]), [0, -0.02, 1.45], 0.4)

# --- fmt-types-60: medial vs lateral and the direction traps (fmt-types-13's shots, model "skeleton", "leg") ------
MEDIAL = old("directions", "medial")  # the pin slides from the breastbone out to the thumb
PROXIMAL = old("directions", "proximal")  # the pin slides from the elbow down to the fingertips
SUPERIOR = old("directions", "superior")  # the pin slides from the top of the skull down to the pelvis
DORSUM = bare(old("movements", "dorsiflexion"), moves=[], orient=[25, 0, 70],
              pin=pt("Second metatarsal bone.r", [0.5, 0.5, 1.0]), chart_t=0.0)  # the top of the foot lit
R_FOOT = {"xyz": [-0.09, -0.07, 0.05]}
SAME_SIDE = {"model": "skeleton", "orient": [0, 0, 10], "frame": BODY,
             "moves": [{"parts": [], "pivot": R_FOOT, "keys": [[0, 0, 0, 0]],
                        "keys2": [[0, 0, 0, 0], [0.45, 0, 0, 0, 0.18, 0, 0]]}],
             "lit": R_HAND, "pin": {**R_FOOT, "group": 1}, "focus": {"xyz": [0, -0.05, 0.6]}, "zoom": 0.95,
             "chart_t": 0.0}
THEIR_RIGHT = {"model": "skeleton", "orient": [0, 0, 0], "frame": BODY, "lit": R_ARM,
               "pin": pt("Humerus.r", [0.5, 0.5, 0.5]), "focus": {"xyz": [0, -0.05, 1.1]}, "zoom": 0.9,
               "chart_t": 0.0}

# --- fmt-types-61: sagittal vs coronal: the planes (fmt-types-12's panes), the skull sutures, the axis trap --------
SAGITTAL = old("planes", "sagittal")  # a pane down the middle, sliding off-centre at "parasagittal"; the head nods
FRONTAL = old("planes", "frontal")  # a pane front from back; jumping jacks
TRANSVERSE = old("planes", "transverse")  # a pane top from bottom (its head shake left out: no line names it now)
TRANSVERSE["moves"] = TRANSVERSE["moves"][:1]
HEAD_BOX = [[-0.1, -0.12, 1.45], [0.1, 0.1, 1.75]]
SAG_SUTURE = {"model": "skeleton", "parts": HEAD_PARTS, "orient": [55, 0, 15], "frame": HEAD_BOX, "lit": ["Parietal bone.l", "Parietal bone.r"],
              "pin": pt("Parietal bone.r", [1.0, 0.5, 1.0]), "focus": pt("Parietal bone.r", [1.0, 0.5, 0.9]),
              "zoom": 0.5, "chart_t": 0.0}  # the skeleton's head from above and in front (body coordinates, z up)
COR_SUTURE = {"model": "skeleton", "parts": HEAD_PARTS, "orient": [35, 0, 65], "frame": HEAD_BOX, "lit": ["Frontal bone"],
              "pin": pt("Frontal bone", [0.2, 1.0, 0.85]), "focus": pt("Frontal bone", [0.3, 0.9, 0.8]),
              "zoom": 0.5, "chart_t": 0.0}
AXIS = copy.deepcopy(SAGITTAL)  # the same nod, with a rod from ear to ear instead of the pane
AXIS["moves"][0].pop("keys2")
AXIS.update({"orient": [0, 0, 35], "blobs": [{"name": "Axis", "at": {"xyz": [0, 0.02, 1.55], "group": 1},
                                               "size": [0.1, 0.008, 0.008], "kind": "disc", "shape": "box"}],
             "lit": ["Axis"],
             "pin": {"xyz": [-0.1, 0.02, 1.55], "group": 1}, "focus": {"xyz": [0, 0, 1.5]}, "zoom": 0.35})

# --- fmt-types-62: surgical vs anatomical neck and the humerus landmarks (models "shoulder" and "forearm") -------
# The atlas humerus is one piece, so each landmark is a glowing dot on a surface vertex picked from the mesh (body
# coordinates: x is more negative laterally on the right arm, y more negative anteriorly): the ball's front, the
# anterior head margin (anatomical neck) and the narrow shaft below the tubercles (surgical neck), the most lateral
# (greater) and most anterior (lesser) points of the upper end, the lateral shaft at mid-length (deltoid tuberosity),
# the most medial and lateral points above the elbow (epicondyles), and the front of the lateral and medial halves of
# the articular surface (capitulum, trochlea). On a pair the dot and the label slide from the first spot to the second.
ARM_UP = ["Clavicle.r", "Scapula.r", "Humerus.r"]
ARM_DOWN = ["Humerus.r", "Radius.r", "Ulna.r"]
UP_BOX = [[-0.23, -0.02, 1.28], [-0.11, 0.08, 1.43]]
DOWN_BOX = [[-0.27, -0.02, 0.98], [-0.16, 0.08, 1.2]]


def spot(model, parts, box, at, to=None, orient=(0, 0, 0), zoom=0.55):
    """A dot on the humerus at `at` (and the label's pin), sliding to `to` at the pair's second line; the camera
    closes in between the two, so both stay in the shot."""
    mv = {"parts": [], "pivot": {"xyz": at}, "keys": [[0, 0, 0, 0]]}
    if to:
        mv["keys2"] = [[0, 0, 0, 0], [0.45, 0, 0, 0] + [round(b - a, 4) for a, b in zip(at, to)]]
    return {"model": model, "parts": parts, "orient": list(orient), "frame": box, "moves": [mv],
            "blobs": [{"name": "Landmark", "at": {"xyz": at, "group": 1}, "size": [0.0035] * 3, "kind": "disc"}],
            "lit": ["Landmark"], "pin": {"xyz": at, "group": 1},
            "focus": {"xyz": [round((a + b) / 2, 4) for a, b in zip(at, to or at)]}, "zoom": zoom, "chart_t": 0.0}


HEAD_BALL, ANAT_NECK, SURG_NECK = [-0.1576, 0.0076, 1.3858], [-0.1648, 0.016, 1.3659], [-0.1922, 0.0153, 1.3377]
GREATER, LESSER, DELTOID = [-0.1952, 0.022, 1.3795], [-0.1705, 0.0013, 1.3816], [-0.2143, 0.0312, 1.2358]
MED_EPI, LAT_EPI = [-0.1835, 0.0355, 1.107], [-0.2488, 0.0433, 1.1128]
CAPITULUM, TROCHLEA = [-0.2249, 0.0252, 1.1044], [-0.2049, 0.0199, 1.1011]
H_HEAD = spot("shoulder", ARM_UP, UP_BOX, HEAD_BALL, orient=(0, 0, -20))
H_NECKS = spot("shoulder", ARM_UP, UP_BOX, ANAT_NECK, SURG_NECK)
H_TUBERCLES = spot("shoulder", ARM_UP, UP_BOX, GREATER, LESSER, orient=(0, 0, 20))
H_DELTOID = spot("shoulder", ARM_UP, [[-0.26, -0.02, 1.08], [-0.12, 0.08, 1.42]], DELTOID, orient=(0, 0, 70), zoom=0.5)
H_EPICONDYLES = spot("forearm", ARM_DOWN, DOWN_BOX, MED_EPI, LAT_EPI)
H_CONDYLES = spot("forearm", ARM_DOWN, DOWN_BOX, CAPITULUM, TROCHLEA)


ITEMS = [
    study("fmt-types-58", "meniscus_acl", "Meniscus", "ACL", MEN, "the ACL",
          "Meniscus vs ACL: 6 knee terms you'll never mix up again", "6 knee terms.", [
              ty("meniscus", "MENISCUS", ["Meniscus", "cushion pad"], "none",
                 [f"{MEN}. Two rubbery pads of cartilage that cushion each knee.",
                  f"The medial one {TEARS} more often: it's anchored to a ligament and slides less."], MENISCI),
              ty("acl", "ACL", ["ACL", "blocks shin forward"], "none",
                 [f"[ACL](ˌeɪsˌiːˈɛl), the anterior {CRU} ligament, keeps your shin bone from sliding forward.",
                  f"So the {MENS} is a cushion. The ACL is a ligament: bone to bone."], ACL_REST),
              ty("pcl", "PCL", ["PCL", "blocks shin backward"], "none",
                 [f"[PCL](pˈiː sˈiː ˈɛl), the posterior {CRU} ligament, stops your shin sliding backward.",
                  f"{CRU.replace('cruciate', 'Cruciate')} means cross: together they make an X.",
                  "The trick: the [A](ˈeɪ) and [P](pˈiː) tell you where each one attaches on your shin."], PCL_REST),
              ty("mcl", "MCL", ["MCL", "inside: stops caving in"], "none",
                 ["MCL, the medial collateral ligament, runs down the inside of your knee.",
                  "Collateral means at the side. It stops your knee from caving inward."], MCL_REST),
              ty("lcl", "LCL", ["LCL", "outside, to the fibula"], "none",
                 ["LCL, the lateral collateral ligament, runs down the outside to your fibula.",
                  f"Exam trap: [cruciates](kɹˈuːʃiːˌeɪts) cross inside the joint. Collaterals run along its sides."], LCL_REST),
              ty("triad", "UNHAPPY TRIAD", ["Unhappy triad", "ACL+MCL+meniscus"], "none",
                 ["Unhappy triad. A hard hit to the outside of a planted knee",
                  f"can hurt three at once: the ACL, the MCL and the medial {MENS}."], TRIAD),
          ], ["acl", "meniscus", "pcl", "triad"], "Which part of the knee trips you up?",
          "Send this to the friend who thinks the meniscus is a ligament 🦵",
          "The menisci (singular meniscus; from the Greek for crescent) are two crescent-shaped pads of fibrocartilage "
          "on top of the tibia, one medial and one lateral, that cushion the knee and spread load between the femur "
          "and tibia. The medial meniscus is injured more often than the lateral: it is firmly attached to the joint "
          "capsule and the tibial (medial) collateral ligament, so it is less mobile. Ligaments join bone to bone. The "
          "anterior cruciate ligament (ACL) prevents the tibia sliding forward (anterior translation) on the femur; the "
          "posterior cruciate ligament (PCL) prevents it sliding backward. Cruciate means cross-shaped: the two cross "
          "inside the joint, and each is named for where it attaches on the tibia (anterior or posterior intercondylar "
          "area). The medial collateral ligament (MCL) on the inner side resists valgus stress (the knee caving in); the "
          "lateral collateral ligament (LCL), from the femur to the head of the fibula, resists varus stress (bowing "
          "out). The 'unhappy triad' (O'Donoghue's triad) is the classic teaching for a blow to the outside of the knee "
          "with the foot planted: ACL, MCL and medial meniscus injured together.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/9-6-anatomy-of-selected-synovial-joints",
           "https://teachmeanatomy.info/lower-limb/joints/knee-joint/",
           "https://www.ncbi.nlm.nih.gov/books/NBK499848/",
           "https://www.orthoinfo.org/en/diseases--conditions/meniscus-tears/",
           "https://www.orthoinfo.org/en/diseases--conditions/collateral-ligament-injuries/"],
          ["#anatomy", "#acl", "#meniscus", "#physicaltherapy", "#nursingstudent"], "lofi-1",
          "A&P, nursing, PT, kinesiology and athletic-training students before a knee practical, and anyone who has "
          "heard 'torn ACL' and 'torn meniscus' and wondered which is which (a viewer asked 'What about meniscus?'). "
          "They send it to the friend who thinks the meniscus is a ligament (tease and help: a trick for each part, "
          "the cruciate vs collateral trap and the unhappy triad), and the closing chart is a study sheet worth saving.",
          10, outro=["Which part of the knee trips *you* up?",
                     f"Send this to the friend who thinks the {MENS} is a ligament."]),
    study("fmt-types-59", "flexion_extension", "Flexion", "Extension", "Flexion", "extension",
          "Flexion vs extension: 7 moves you'll never mix up again", "7 moves, all from anatomical position.", [
              two(ty("flexion", "FLEXION", ["Flexion", "angle closes"], "none",
                     ["Flexion bends a joint and makes its angle smaller, like your elbow in a curl.",
                      "Extension straightens it and makes the angle bigger again."], ELBOW_FLEX), "EXTENSION"),
              two(ty("shoulder", "SHOULDER FLEXION", ["Shoulder flexion", "arm raised forward"], "none",
                     ["Shoulder flexion raises your arm forward, in front of you.",
                      "Extension brings it back down to your side.",
                      "Exam trap: nothing bends, but raising your arm forward is still flexion."], SHOULDER_FLEX),
                  "EXTENSION"),
              two(ty("hip", "HIP FLEXION", ["Hip flexion", "thigh toward chest"], "none",
                     ["Hip flexion lifts your thigh forward and up, toward your chest.",
                      "Hip extension swings it back down."], HIP_FLEX), "HIP EXTENSION"),
              two(ty("knee", "KNEE FLEXION", ["Knee flexion", "heel toward butt"], "none",
                     ["Knee flexion bends your knee, bringing your heel toward your butt.",
                      "Knee extension straightens it, like kicking a ball.",
                      "Trap: your knee flexes backward, but your elbow and hip flex forward."], KNEE_FLEX),
                  "KNEE EXTENSION"),
              two(ty("neck", "NECK FLEXION", ["Neck flexion", "chin to chest"], "none",
                     ["Neck flexion tips your chin down to your chest, like nodding yes.",
                      "Neck extension lifts your head back up."], NECK_FLEX), "NECK EXTENSION"),
              ty("lateral", "LATERAL FLEXION", ["Lateral flexion", "side bend"], "none",
                 ["Lateral flexion bends your neck or trunk to the side, ear toward shoulder."], SIDE_BEND),
              ty("hyper", "HYPEREXTENSION", ["Hyperextension", "past straight"], "none",
                 ["Hyperextension is extension past straight.",
                  "Like tipping your head back to see the sky.",
                  "Careful: some textbooks save it for an injury, a joint bent too far."], HYPER),
          ], ["flexion", "shoulder", "knee", "hyper"], "Which one did you get wrong?",
          "Send this to your study group before the practical 📚",
          "All from anatomical position. Flexion decreases the angle between the bones of a joint (bending the elbow in "
          "a curl); extension increases it (straightening). Most flexion and extension happen in the sagittal plane. "
          "At the shoulder, flexion raises the arm forward (anteriorly) and extension brings it back. At the hip, "
          "flexion brings the thigh forward and up toward the chest and extension returns it. At the knee, flexion "
          "bends the knee and moves the leg backward (the heel toward the buttock), while flexion at the elbow, "
          "shoulder and hip moves the limb forward; extension straightens the knee. Neck flexion brings the chin "
          "toward the chest (as in nodding); extension lifts the head back. Lateral flexion is bending the neck or "
          "trunk to the right or left side. Hyperextension: some textbooks (Tortora) define it as extension beyond "
          "the anatomical position (bending the head back); others (OpenStax) use it for abnormal or excessive "
          "extension beyond the normal range of motion, causing injury.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/9-5-types-of-body-movements",
           "https://teachmeanatomy.info/the-basics/anatomical-terminology/terms-of-movement/",
           "https://www.ncbi.nlm.nih.gov/books/NBK545260/"],
          TAGS, "lofi-2",
          "A&P, nursing, PT, kinesiology and personal-training students before a practical (shoulder flexion, the "
          "knee bending the other way and hyperextension's two meanings are classic exam traps), plus the gym "
          "crowd who hear 'hip flexors' every day. They send it to their study group (help: one trick and trap per "
          "joint), and the closing chart is a study sheet worth saving.",
          11),
    study("fmt-types-60", "medial_lateral", "Medial", "Lateral", "Medial", "lateral",
          "Medial vs lateral: 6 direction traps you'll never fall for again", "6 pairs, all from anatomical position.",
          [
              two(ty("medial", "MEDIAL", ["Medial", "toward the midline"], "none",
                     ["Medial means toward the midline of your body.",
                      "Lateral means away from it, out to the side.",
                      "Trap: palms forward, your thumb is lateral and your pinky is medial."], MEDIAL), "LATERAL"),
              two(ty("proximal", "PROXIMAL", ["Proximal", "closer to the trunk"], "none",
                     ["Proximal means closer to where a limb attaches to your trunk.",
                      "[Distal](dˈɪstəl) means farther away, toward your fingers or toes.",
                      "Trap: it's relative. Your elbow is [distal](dˈɪstəl) to your shoulder,",
                      "but proximal to your wrist."], PROXIMAL), "DISTAL"),
              two(ty("superior", "SUPERIOR", ["Superior", "toward the head"], "none",
                     ["Superior, or cranial, means toward your head.",
                      "Inferior, or caudal, means toward your feet.",
                      "Trap: that stays true even when someone is lying down."], SUPERIOR), "INFERIOR"),
              ty("dorsal", "DORSAL", ["Dorsal", "back, or top of foot"], "none",
                 ["Dorsal usually means the back, like the back of your hand.",
                  "Trap: on your foot, dorsal is the top, where you tie your laces.",
                  "The other side is the palm of your hand, palmar,",
                  "and the sole of your foot, plantar."], DORSUM),
              two(ty("ipsilateral", "IPSILATERAL", ["Ipsilateral", "same side"], "none",
                     ["[Ipsilateral](ˌɪpsᵻlˈæɾɚɹəl) means on the same side: your right hand and right foot.",
                      "[Contralateral](kˌɑːntɹəlˈæɾɚɹəl) means the opposite side: your right hand and left foot."],
                     SAME_SIDE), "CONTRALATERAL"),
              ty("right", "RIGHT & LEFT", ["Right & left", "the body's own"], "none",
                 ["Right and left always mean the body's own sides.",
                  "So facing a skeleton, its right arm is on your left."], THEIR_RIGHT),
          ], ["medial", "proximal", "dorsal", "right"], "Which trap got you?",
          "Send this to your lab partner before the practical 📚",
          "All directional terms are used from anatomical position (standing, facing forward, palms forward). "
          "Medial: toward the midline; lateral: away from it, to the side (in anatomical position the thumb is lateral "
          "and the little finger medial). Proximal: in a limb, nearer the trunk or the point of attachment; distal: "
          "farther from it. They are relative: the elbow is distal to the shoulder but proximal to the wrist. "
          "Superior (cranial): toward the head; inferior (caudal): toward the feet or tail end; the terms keep these "
          "meanings whatever the body's actual position, because they refer to anatomical position. Dorsal usually "
          "means the back (posterior) in humans, but the dorsum of the foot is its top (superior) surface and the "
          "dorsum of the hand is its back; the opposite surfaces are plantar (the sole) and palmar. Ipsilateral: on "
          "the same side; contralateral: on the opposite side. Right and left always refer to the body's (the "
          "patient's) own right and left, not the observer's, so facing someone, their right is on your left.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/1-6-anatomical-terminology",
           "https://teachmeanatomy.info/the-basics/anatomical-terminology/terms-of-location/",
           "https://www.ncbi.nlm.nih.gov/books/NBK538286/"],
          TAGS, "lofi-5",
          "A&P, nursing, pre-med and PT students before a practical (the thumb being lateral, dorsal meaning the top "
          "of the foot and left-right on a facing diagram are classic exam traps). A sharper, trap-first sequel of "
          "fmt-types-13 (3.3K views). They send it to their lab partner before the practical (help: one trap per "
          "pair), and the closing chart is a study sheet worth saving.",
          12),
    study("fmt-types-61", "planes_traps", "Sagittal", "Coronal", "Sagittal", "coronal",
          "Sagittal vs coronal: 6 plane tricks you'll never mix up again", "6 tricks for the 3 body planes.", [
              {**ty("sagittal", "SAGITTAL", ["Sagittal", "left & right"], "none",
                    ["Sagittal plane. It splits you into left and right.",
                     "Down the exact middle, it's the [midsagittal](mˌɪdsˈædʒɪɾəl) plane.",
                     "[Parasagittal](pˌæɹəsˈædʒɪɾəl) is off-center, making two unequal sides."], SAGITTAL),
               "label2": "PARASAGITTAL", "switch_line": 2},
              two(ty("frontal", "FRONTAL", ["Frontal", "coronal: front & back"], "none",
                     ["Frontal plane. It splits you into front and back.",
                      "Coronal is its other name. Corona is Latin for crown.",
                      "Jumping jacks happen in this plane: abduction and adduction."], FRONTAL), "CORONAL"),
              two(ty("transverse", "TRANSVERSE", ["Transverse", "axial: top & bottom"], "none",
                     ["[Transverse](tɹænzvˈɜːɹs) plane. It splits you into top and bottom.",
                      "Axial is its other name: the standard slices on a CT scan."], TRANSVERSE), "AXIAL"),
              ty("sag_suture", "SAGITTAL SUTURE", ["Sagittal suture", "front to back"], "none",
                 ["Sagittal suture. This seam on top of your skull runs front to back.",
                  "Sagitta is Latin for arrow: picture one flying along it, front to back."], SAG_SUTURE),
              ty("cor_suture", "CORONAL SUTURE", ["Coronal suture", "side to side"], "none",
                 ["Coronal suture. This seam runs across your skull, side to side, like a headband.",
                  "The coronal plane runs the same way, so it splits you front from back."], COR_SUTURE),
              ty("axis", "AXIS", ["Axis", "at right angles"], "none",
                 ["Axis trap. Every basic move happens in a plane,",
                  "but turns around an axis at right angles to it.",
                  "A yes nod is in the sagittal plane, turning around an axis from ear to ear."], AXIS),
          ], ["sagittal", "frontal", "transverse", "cor_suture"], "Which plane trips you up?",
          "Send this to your study partner before the practical 📚",
          "All from anatomical position. Sagittal plane: a vertical plane dividing the body into right and left parts "
          "(sagitta is Latin for arrow); the midsagittal (median) plane runs down the exact midline into equal halves, "
          "a parasagittal plane is off-center, giving unequal parts. Flexion and extension (nodding yes) happen in the "
          "sagittal plane. Frontal (coronal) plane: divides the body into front (anterior) and back (posterior) parts; "
          "corona is Latin for crown. Abduction and adduction (jumping jacks) happen in the frontal plane. Transverse "
          "(axial, horizontal) plane: divides the body into upper (superior) and lower (inferior) parts; CT and MRI "
          "axial images are transverse slices. Rotation (shaking the head no) happens in the transverse plane. The "
          "sagittal suture, between the two parietal bones, runs front to back along the top of the skull; the coronal "
          "suture, between the frontal and parietal bones, runs across the skull from side to side, and the coronal "
          "(frontal) plane is named for it. A movement occurs in a plane and about an axis perpendicular to that plane: "
          "flexion and extension of the head turn about a side-to-side (mediolateral, frontal) axis.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/1-6-anatomical-terminology",
           "https://openstax.org/books/anatomy-and-physiology-2e/pages/7-2-the-skull",
           "https://teachmeanatomy.info/the-basics/anatomical-terminology/planes/",
           "https://www.ncbi.nlm.nih.gov/books/NBK538286/",
           "https://www.merriam-webster.com/dictionary/sagittal"],
          ["#anatomy", "#physicaltherapy", "#nursingstudent", "#kinesiology", "#premed"], "ambient-3",
          "Anatomy, PT, nursing, kinesiology and radiography students who mix up sagittal and coronal (the skull "
          "sutures the planes are named after make it stick, and the axis trap is a classic exam question). A trap-"
          "first sequel of fmt-types-12. They send it to their study partner before the practical (help: a trick for "
          "each plane), and the closing chart is a study sheet worth saving.",
          13),
    study("fmt-types-62", "humerus", "Surgical neck", "Anatomical neck", "Surgical neck", "anatomical neck",
          "Surgical vs anatomical neck: 10 arm bone landmarks in 6 steps you'll never mix up",
          "10 landmarks on your arm bone, the humerus, in 6 steps.", [
              ty("head", "HEAD", ["Head", "ball in the socket"], "none",
                 ["Head of the humerus. The smooth ball at the top of your arm bone.",
                  "It fits into the shallow socket of your shoulder blade."], H_HEAD),
              two(ty("necks", "ANATOMICAL NECK", ["Surgical neck", "below bumps; breaks"], "none",
                     ["Anatomical neck. The narrow groove right around the head.",
                      "Surgical neck. Lower down, where the bone narrows below the bumps.",
                      "Why surgical? It's a common fracture spot, so surgeons see it a lot."],
                     H_NECKS), "SURGICAL NECK"),
              two(ty("tubercles", "GREATER TUBERCLE", ["Greater tubercle", "big bump, outer side"], "none",
                     ["Greater tubercle. The big bump on the outer side, beside the head.",
                      "Lesser tubercle. The smaller bump on the front."],
                     H_TUBERCLES), "LESSER TUBERCLE"),
              ty("deltoid", "TUBEROSITY", ["Deltoid", "tuberosity, mid-shaft"], "none",
                 ["Tuberosity means a rough patch of bone.",
                  "The deltoid tuberosity, halfway down the outer side, anchors your deltoid."], H_DELTOID),
              two(ty("epicondyles", "MEDIAL EPICONDYLE", ["Epicondyles", "medial = funny bone"], "none",
                     ["Medial epicondyle. The bump on the inside of your elbow.",
                      "Lateral: the bump on the outside, the lateral epicondyle.",
                      "Your funny bone is a nerve running behind the medial one."], H_EPICONDYLES),
                  "LATERAL"),
              two(ty("condyles", "CAPITULUM", ["Capitulum", "for the radius"], "none",
                     ["Capitulum, meaning little head: the round knob for your radius.",
                      "Trochlea, meaning pulley: the spool your ulna hooks onto.",
                      "Trick: capitulum and radius are both on the thumb side."], H_CONDYLES), "TROCHLEA"),
          ], ["necks", "tubercles", "epicondyles", "condyles"], "Which one did you always mix up?",
          "Send this to your study group before the bone practical 📚",
          "The humerus is the bone of the upper arm. Its head is the smooth, rounded upper end that articulates with "
          "the shallow glenoid cavity of the scapula at the shoulder joint. The anatomical neck is the narrow groove "
          "just around the margin of the head; the surgical neck is the narrowing of the shaft just below the greater "
          "and lesser tubercles, and is a common site of fracture (hence its name). The greater tubercle is the large "
          "projection on the lateral side of the upper end; the lesser tubercle is smaller and on the anterior side. "
          "Supraspinatus, infraspinatus and teres minor attach to the greater tubercle; subscapularis attaches to the "
          "lesser tubercle. The deltoid tuberosity is a roughened area on the lateral side of the shaft, about halfway "
          "down, where the deltoid muscle attaches. At the elbow, the medial epicondyle is the bony projection on the "
          "medial side (the ulnar nerve, the 'funny bone', passes behind it) and the lateral epicondyle the one on the "
          "lateral side. The capitulum (Latin, little head) is the rounded knob on the lateral side of the distal end "
          "that articulates with the head of the radius; the trochlea (Latin, pulley) is the spool-shaped medial part "
          "that articulates with the ulna. In anatomical position the radius is on the thumb (lateral) side.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/8-2-bones-of-the-upper-limb",
           "https://teachmeanatomy.info/upper-limb/bones/humerus/",
           "https://www.kenhub.com/en/library/anatomy/humerus"],
          ["#anatomy", "#humerus", "#anatomyandphysiology", "#nursingstudent", "#physicaltherapy"], "lofi-4",
          "A&P, nursing, pre-med, PT and OT students learning the humerus for a bone practical (surgical vs anatomical "
          "neck, greater vs lesser tubercle and capitulum vs trochlea are classic mix-ups). They send it to their "
          "study group before the practical (help: a trick and the trap for each pair), and the closing chart is a "
          "study sheet worth saving.",
          14, hook_title="SURGICAL VS ANATOMICAL NECK", grid_title="HUMERUS LANDMARKS"),
]

if __name__ == "__main__":
    for file, q in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {q['id']} {q['title']}")
