"""Writes the studio writer's STUDY "types" videos into banks/types/: the "Never Mix Them Up Again" series (Yashas, Dec 1,
2026). They copy the supination video's mold (fmt-types-08, banks/types/movements.json: 8.6 follows per 1,000 views,
3.6% saved) and the joints classification (fmt-types-03): the one confusing pair as the big title from frame 0, the
hook "<X> versus <Y>. You'll never mix them up again.", each term shown on real bones with a one-line memory trick,
then related pairs shown the same way, ending on the chart (the cover). The series number is in the caption only.

    python scripts/study_bank.py

Dec 1 (late run): fmt-types-43 (abduction vs adduction, #2), 44 (radius vs ulna and every long-bone pair, #3),
45 (sprain vs strain and the injury words, #4), 46 (ligament vs tendon and the parts people mix up, #5). Save-worthy
bar (priority.md, Dec 1): every term gets a plain definition on the 3D body, a memory trick and the exam trap, and
the closing chart (the cover) reads as a study sheet: each row is the term plus its trick. Shots reuse blocks that
already rendered well (scripts/writer_bank.py's old()); the new ones are the hip swinging out (43), the whole-shin
fibula (44) and the rib cartilage (46).
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from writer_bank import ACH, BANK, BURSA, CREDIT, FASCIA, FEMUR, FUNNY, KJ, PULLED, TENDON, bends, old, pt, ty  # noqa: E402

AB, ABS = "[Abduction](æbdˈʌkʃən)", "[abduction](æbdˈʌkʃən)"
AD, ADS = "[Adduction](ædˈʌkʃən)", "[adduction](ædˈʌkʃən)"
SEND_STUDY = "Send this to your lab partner before the practical 📚"
TAGS = ["#anatomy", "#anatomyandphysiology", "#nursingstudent", "#premed", "#physicaltherapy"]


def study(id_, file, a, b, a_said, b_said, title, intro, types, flash, ask, send, why, sources, tags, music, who, n,
          **extra):
    """One "Never Mix Them Up Again" video: the pair as the title from frame 0, the series number in the caption."""
    return file, {
        "id": id_, "scene": "parts", "for": who,
        "title": title, "question": f"{a} vs {b}. {ask}",
        "hook": f"{a_said} versus {b_said}. You'll never mix them up again.",
        "hook_title": f"{a.upper()} VS {b.upper()}",
        "intro": intro, "flash": flash, "types": types,
        "outro": [ask.replace("you", "*you*", 1), send.rsplit(" ", 1)[0] + "."],
        "grid_title": f"{a.upper()} VS {b.upper()}",
        "why": why, "hashtags": tags, "sources": sources, "credit": CREDIT, "send": send, "music": music,
        "caption_extra": f"Never Mix Them Up Again #{n}. Follow for #{n + 1} 👀",
        "goal": "study", **extra}  # the queue posts 3 reach + 2 study videos a day (priority.md, Dec 2)


def two(t, label2):
    """A pair (fmt-types-08): the second line names the second term, switches the label and plays the moves' keys2."""
    return {**t, "label2": label2}


def bare(show, keep_lit=None, **extra):
    """An old shot without its injury (no tear, no red), for naming a part rather than hurting it."""
    s = copy.deepcopy(show)
    for k in ("tears", "hurt", "pulse", "impacts"):
        s.pop(k, None)
    if keep_lit is not None:
        s["lit"] = keep_lit
    return {**s, **extra}


# --- fmt-types-43: abduction vs adduction (shoulder, hip, elbow, thigh, arm) --------------------------------------
SHOULDER_AB = old("movements", "abduction")  # the arm out to 80 degrees and back (fmt-types-08)
HEAD = {"xyz": [-0.078, 0.006, 0.863]}  # the femoral head's centre (writer_bank.py's hip shots)
LEG_BONES = ["Femur.r", "Tibia.r", "Fibula.r", "Patella.r"]
HIP_AB = {"model": "thigh", "parts": ["Hip bone.r"] + LEG_BONES, "orient": [0, 0, 0],
          "frame": [[-0.6, -0.1, 0.0], [0.06, 0.12, 1.06]],
          # turned about the front-to-back axis at the hip, as the shoulder's abduction turns the arm (+ is outward)
          "moves": [{"parts": LEG_BONES, "pivot": HEAD, "keys": [[0, 0, 0, 0], [0.8, 0, 35, 0]],
                     "keys2": [[0, 0, 35, 0], [0.9, 0, 0, 0]]}],
          "lit": ["Femur.r"], "pin": pt("Femur.r", [0.5, 0.5, 0.45]), "zoom": 1.0, "chart_t": 0.6}
FLEX = old("movements", "flexion")
ROT = old("movements", "rotation")
CIRC = old("movements", "circumduction")

# --- fmt-types-44: radius vs ulna, tibia vs fibula, humerus, scaphoid ---------------------------------------------
PRON = old("movements", "pronation")  # the forearm: 0 = palm forward (bones side by side), 85 = palm back (crossed)
RADIUS = copy.deepcopy(PRON)
RADIUS["moves"][0].pop("keys2")
RADIUS["moves"][0]["keys"] = [[0, 85, 0, 0], [0.8, 0, 0, 0], [3.0, 0, 0, 0], [3.9, 85, 0, 0]]
ULNA = {**copy.deepcopy(FLEX), "lit": ["Ulna.r"], "pin": pt("Ulna.r", [0.5, 0.5, 0.95])}
ULNA["moves"][0].pop("keys2")
ULNA["moves"][0]["keys"] = [[0, 0, 0, 0], [0.8, -100, 0, 0], [1.8, -100, 0, 0], [2.6, 0, 0, 0]]
HINGE = old("joints", "hinge")  # the knee bending (fmt-types-03)
TIBIA = {**HINGE, "lit": ["Tibia.r"], "pin": pt("Tibia.r", [0.5, 0.0, 0.9])}
SHIN_FOOT = ["Tibia.r", "Fibula.r", "Talus.r", "Calcaneus.r"]
FIBULA = {"model": "leg", "parts": ["Femur.r", "Patella.r"] + SHIN_FOOT, "orient": [0, 0, 110],
          "frame": [[-0.17, -0.08, 0.0], [0.0, 0.1, 0.62]],
          "moves": [{"parts": SHIN_FOOT, "pivot": KJ, "keys": bends(50, 2, 0.6)}],
          "lit": ["Fibula.r"], "pin": pt("Fibula.r", [0.5, 0.5, 0.55]), "zoom": 1.0, "chart_t": 0.0}
HUMERUS = {**copy.deepcopy(FUNNY), "lit": ["Humerus.r", "Ulnar nerve"], "pin": pt("Humerus.r", [0.5, 0.5, 0.2])}
THIGH_BONE = bare(FEMUR, chart_t=0.0)  # the femur of fmt-types-20, whole (no break)

# --- fmt-types-45: sprain vs strain, tendinitis vs bursitis, dislocation vs subluxation, fracture = break ---------
SPRAIN = old("ankle", "rolled")  # the ATFL tearing as the foot rolls in (fmt-types-10)
STRAIN = old("top_common", "hamstring")  # the biceps femoris tearing (fmt-types-22)
DISLOC = old("hurt_shoulder", "dislocation")
FRACTURE = old("common", "wrist")  # the wrist snapping (fmt-types-06)

# --- fmt-types-46: ligament vs tendon, the patellar "tendon", cartilage, meniscus, bursa, fascia -------------------
ACL = bare(old("hurt_knee", "acl"), chart_t=1.0)  # the shin twisting, the ACL stretching between the bones
ACHILLES = bare(ACH, chart_t=1.0)  # the foot pointing and the Achilles tendon pulling (fmt-types-42)
PATELLAR = bare(TENDON, ["Patellar tendon", "Patella.r"], moves=[])  # the band and the kneecap lit, the shin white
MENISCUS = bare(old("hurt_knee", "meniscus"), ["Medial meniscus.r", "Lateral meniscus.r"],
                pin=pt("Lateral meniscus.r", [0.0, 0.5, 0.8]), chart_t=0.3)
CARTILAGE_PARTS = [f"Costal cartilage of {n} rib.{s}" for n in ("first", "second", "third", "fourth", "fifth",
                                                                "sixth", "seventh") for s in "lr"]
CARTILAGE = {"model": "chest", "orient": [0, 0, 20], "lit": CARTILAGE_PARTS,
             "pin": pt("Costal cartilage of fifth rib.r", [0.5, 0.2, 0.5]),
             "focus": pt("Costal cartilage of fifth rib.r", [0.5, 0.5, 0.5]), "zoom": 0.6, "chart_t": 0.0}

# --- fmt-types-47: cervical, thoracic, lumbar, the atlas and axis, sacrum, coccyx (model "spine", "pelvis") ---------
C_SPINE = ["Atlas (C1)", "Axis (C2)"] + [f"Vertebra C{i}" for i in range(3, 8)]
T_SPINE = [f"Vertebra T{i}" for i in range(1, 13)]
L_SPINE = [f"Vertebra L{i}" for i in range(1, 6)]


def group(lit, at, zoom):
    """The whole spine from the side (its curves show), one group lit and the camera closing in on it."""
    return {"model": "spine", "orient": [0, 0, 90], "lit": lit, "pin": pt(at, [0.5, 1.0, 0.5]),
            "focus": pt(at, [0.5, 0.5, 0.5]), "zoom": zoom, "chart_t": 0.0}


CERVICAL = group(C_SPINE, "Vertebra C4", 0.45)
THORACIC = group(T_SPINE, "Vertebra T7", 0.7)
LUMBAR = group(L_SPINE, "Vertebra L3", 0.5)
ATLAS = bare(old("joints", "pivot"), moves=[], chart_t=0.0)  # C1 to C3 from above and in front, the atlas lit
AXIS = {**old("joints", "pivot"), "lit": ["Axis (C2)"], "pin": pt("Axis (C2)", [0.5, 0.25, 0.6])}  # C1 turning on C2
SACRUM = {"model": "pelvis", "orient": [0, 0, 180], "lit": ["Sacrum"], "pin": pt("Sacrum", [0.5, 1.0, 0.6]),
          "focus": pt("Sacrum", [0.5, 0.5, 0.5]), "zoom": 0.55, "chart_t": 0.0}
COCCYX = bare(old("top_painful", "tailbone"), chart_t=0.0)  # fmt-types-20's tailbone, whole

# --- fmt-types-48: the rotator cuff (SITS) and the labrum (model "shoulder") ---------------------------------------
CUFF = old("hurt_shoulder", "impinge")  # from behind and above, the arm lifting out (fmt-types-18)
CUFF_M = ["Supraspinatus muscle.r", "Infraspinatus muscle.r", "Teres minor muscle.r", "Subscapularis muscle.r"]
SUPRA = bare(CUFF, ghost=[], chart_t=0.5)
SUPRA["moves"][0]["keys"] = [[0, 0, 0, 0], [0.9, 0, 45, 0], [1.9, 0, 45, 0], [2.7, 0, 0, 0]]


def cuff(muscle, at, orient=(60, 0, 180), zoom=0.6):
    """The four cuff muscles on the bones, one lit, the camera closing in on it."""
    return {"model": "shoulder", "parts": CUFF["parts"], "orient": list(orient), "frame": CUFF["frame"],
            "lit": [muscle], "pin": pt(muscle, at), "focus": pt(muscle, [0.5, 0.5, 0.5]), "zoom": zoom,
            "chart_t": 0.0}


INFRA = cuff("Infraspinatus muscle.r", [0.5, 1.0, 0.6], (20, 0, 180))
TERES = cuff("Teres minor muscle.r", [0.5, 1.0, 0.5], (20, 0, 180))
SUBSCAP = cuff("Subscapularis muscle.r", [0.5, 0.0, 0.5], (0, 0, 25), 0.7)
SITS = {**cuff("Supraspinatus muscle.r", [0.15, 0.5, 0.8], (30, 0, 150), 0.9), "lit": CUFF_M}
LABRUM = bare(old("hurt_shoulder", "labrum"), chart_t=0.0)  # the rim around the socket, the arm bone see-through


# --- fmt-types-49: true, false and floating ribs, costal cartilage, the sternum's three parts (model "chest") -------
NUM = ["first", "second", "third", "fourth", "fifth", "sixth", "seventh", "eighth", "ninth", "tenth", "eleventh",
       "twelfth"]


def ribs(a, b, cart=False):
    """Ribs a to b (1-based), both sides; with their costal cartilages if asked."""
    out = [f"{NUM[i].capitalize()} rib.{s}" for i in range(a - 1, b) for s in "lr"]
    return out + ([f"Costal cartilage of {NUM[i]} rib.{s}" for i in range(a - 1, b) for s in "lr"] if cart else [])


def chest(lit, at, orient=(0, 0, 20), zoom=0.9, focus=None):
    return {"model": "chest", "orient": list(orient), "lit": lit, "pin": pt(at, [0.5, 0.0, 0.5]),
            "focus": pt(focus or at, [0.5, 0.5, 0.5]), "zoom": zoom, "chart_t": 0.0}


TRUE_RIBS = chest(ribs(1, 7), "Fourth rib.r", focus="Body of sternum")
FALSE_RIBS = chest(ribs(8, 10, cart=True), "Ninth rib.r", zoom=0.8)
FLOATING = chest(ribs(11, 12), "Eleventh rib.r", orient=(0, 0, 120), zoom=0.75)
MANUBRIUM = chest(["Manubrium of sternum"], "Manubrium of sternum", orient=(0, 0, 10), zoom=0.4)
STERNUM_BODY = chest(["Body of sternum"], "Body of sternum", orient=(0, 0, 10), zoom=0.5)
XIPHOID = chest(["Xiphoid process"], "Xiphoid process", orient=(0, 0, 10), zoom=0.35)


# --- fmt-types-57: dorsiflexion vs plantar flexion, the ankle vs subtalar joint, inversion vs eversion, the rolled
# ankle, and pronation's two meanings (forearm vs foot). Dec 5 (late run). Shots from fmt-types-08 (movements.json):
# its dorsiflexion turns the foot with the talus (the ankle joint), its inversion keeps the talus still and turns the
# bones below it (the subtalar joint), so each joint's shot is that move with the joint's bones lit.
DORSI = old("movements", "dorsiflexion")
ANKLE_J = copy.deepcopy(DORSI)
ANKLE_J["moves"][0].pop("keys2")
ANKLE_J["moves"][0]["keys"] = [[0, 0, 0, 0], [0.6, -20, 0, 0], [1.4, 30, 0, 0], [2.2, -20, 0, 0], [3.0, 0, 0, 0]]
ANKLE_J.update({"lit": ["Talus.r", "Tibia.r", "Fibula.r"], "pin": pt("Talus.r", [0.5, 0.5, 0.9]),
                "focus": pt("Talus.r", [0.5, 0.5, 0.7]), "zoom": 0.45, "chart_t": 0.6})
INV = old("movements", "inversion")
SUBTALAR = copy.deepcopy(INV)
SUBTALAR["moves"][0].pop("keys2")
SUBTALAR["moves"][0]["keys"] = [[0, 0, 0, 0], [0.6, 0, -22, 0], [1.4, 0, 12, 0], [2.2, 0, -22, 0], [3.0, 0, 0, 0]]
SUBTALAR.update({"lit": ["Talus.r", "Calcaneus.r"], "pin": pt("Calcaneus.r", [0.5, 0.5, 1.0]),
                 "focus": pt("Talus.r", [0.5, 0.5, 0.2]), "zoom": 0.45, "chart_t": 0.6})
ROLLED = old("ankle", "rolled")  # the ATFL tearing as the foot rolls in (fmt-types-10)
FOREARM_PRON = copy.deepcopy(PRON)
FOREARM_PRON["moves"][0].pop("keys2")
FOREARM_PRON["moves"][0]["keys"] = [[0, 0, 0, 0], [0.9, 85, 0, 0]]
FOOT_PRON = copy.deepcopy(INV)  # the sole turning out (the arch rolling in), then in (foot supination)
FOOT_PRON["moves"][0]["keys"] = [[0, 0, 0, 0], [0.7, 0, 15, 0]]
FOOT_PRON["moves"][0]["keys2"] = [[0, 0, 15, 0], [0.9, 0, -22, 0]]
FOOT_PRON.update({"pin": pt("Navicular bone.r", [1.0, 0.5, 0.3])})


ITEMS = [
    study("fmt-types-43", "abduction", "Abduction", "Adduction", AB, ADS,
          "Abduction vs adduction: 5 moves you'll never mix up again", "5 moves, all from anatomical position.", [
              two(ty("abduction", "ABDUCTION", ["Abduction", "away; adduction adds"], "none",
                 [f"{AB} takes your arm away from your body, like an alien abduction.",
                  f"{AD} *adds* it back to your body.",
                  "They sound almost the same, so on a test, read the second letter: b or d."],
                 {**SHOULDER_AB, "chart_t": 0.6}), "ADDUCTION"),
              two(ty("hip", "HIP ABDUCTION", ["Hip abduction", "leg out; adduction in"], "none",
                 [f"Hip {ABS} swings your leg out to the side, like a jumping jack.",
                  f"Hip {ADS} brings it back in, using your inner thigh muscles.",
                  "At the gym, knees out works the [abductors](æbdˈʌktɚz). Knees in, the [adductors](ədˈʌktɚz)."],
                 HIP_AB), "HIP ADDUCTION"),
              two(ty("flexion", "FLEXION", ["Flexion", "fold; extension opens"], "none",
                 ["Flexion bends a joint and closes the angle. Flex, like fold.",
                  "Extension straightens it and opens the angle.",
                  "Exam trap: raising your arm forward is flexion of the shoulder."], FLEX), "EXTENSION"),
              two(ty("rotation", "MEDIAL ROTATION", ["Medial rotation", "in; lateral is out"], "none",
                 ["Medial rotation turns the front of your thigh in, toward the middle.",
                  "Lateral rotation turns it out, away from the middle.",
                  "Same moves, two names: internal and external rotation."], ROT), "LATERAL ROTATION"),
              ty("circumduction", "CIRCUMDUCTION", ["Circumduction", "circum = a circle"], "none",
                 ["Circumduction. Circum, like circumference: your hand draws a circle.",
                  "It isn't rotation. The arm sweeps out a cone instead of spinning."], CIRC),
          ], ["abduction", "hip", "flexion", "rotation", "circumduction"], "Which pair still trips you up?",
          SEND_STUDY,
          "Movement terms are described from anatomical position (standing, facing forward, arms at the sides, palms "
          "forward). Abduction: movement away from the midline of the body (raising the arm or the leg out to the "
          "side); from the Latin ab-, away, and ducere, to lead, the same root as 'abduct'. Adduction: movement "
          "toward the midline (Latin ad-, toward). The two words sound nearly alike when spoken. At the hip, "
          "abduction swings the leg out to the side (as in a jumping jack) and adduction brings it back; the muscles "
          "of the inner (medial) thigh, such as adductor longus, brevis and magnus, are the adductors, and the hip "
          "abductors are mainly gluteus medius and minimus. On the seated gym machines, pushing the knees apart works "
          "the abductors and squeezing them together works the adductors. Flexion: bending that decreases the angle "
          "between the bones (bending the elbow); extension: straightening that increases it. Raising the arm forward "
          "and up in the sagittal plane is flexion of the shoulder. Medial rotation turns the front (anterior "
          "surface) of the limb toward the midline; lateral rotation turns it away; medial and lateral rotation are "
          "also called internal and external rotation. Circumduction: the end of a limb moves in a circle while the "
          "joint stays in place, so the limb sweeps out a cone; it combines flexion, abduction, extension and "
          "adduction and is not rotation (the bone does not spin about its own long axis). 'Circum' means around, as "
          "in circumference.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/9-5-types-of-body-movements",
           "https://teachmeanatomy.info/the-basics/anatomical-terminology/terms-of-movement/",
           "https://www.ncbi.nlm.nih.gov/books/NBK545195/",
           "https://www.etymonline.com/word/abduction",
           "https://teachmeanatomy.info/lower-limb/muscles/thigh/medial-compartment/"],
          TAGS, "lofi-4",
          "A&P, nursing, pre-med, PT and kinesiology students before a practical, and the gym-curious who use the "
          "hip abductor and adductor machines. They send it to their lab partner before the practical (help: the "
          "classic swap on movement-term questions, with a trick and the exam trap for each), and the closing chart "
          "is a study sheet worth saving.",
          2),
    study("fmt-types-44", "radius_ulna", "Radius", "Ulna", "The radius", "the ulna",
          "Radius vs ulna: 6 arm and leg bones you'll never mix up again", "6 bones, and how to tell them apart.", [
              ty("radius", "RADIUS", ["Radius", "thumbs up, rad"], "none",
                 ["Radius. The forearm bone on your thumb side. Thumbs up, rad.",
                  "Turn your palm down, and the radius rolls over the ulna."], RADIUS),
              ty("ulna", "ULNA", ["Ulna", "pinky side, elbow tip"], "none",
                 ["Ulna. The forearm bone on your pinky side.",
                  "Its tip is the bony point of your elbow.",
                  "Exam trap: at the elbow the ulna is bigger. At the wrist, the radius is."], ULNA),
              ty("humerus", "UPPER ARM", ["Humerus", "upper arm, one bone"], "none",
                 ["Upper arm: the humerus, one bone from shoulder to elbow.",
                  "Your funny bone isn't a bone. It's a nerve crossing the humerus at the elbow."], HUMERUS),
              ty("femur", "FEMUR", ["Femur", "thigh, longest bone"], "none",
                 ["Femur. Your thigh bone, the longest bone in your body.",
                  "Arm and leg share a plan: one bone above the elbow or knee, two below."], THIGH_BONE),
              ty("tibia", "TIBIA", ["Tibia", "shin, bears weight"], "none",
                 ["Tibia. The thick shin bone, on the inside of your leg.",
                  "It carries most of your weight. Its front edge is right under your skin."], TIBIA),
              ty("fibula", "FIBULA", ["Fibula", "thin, outside: a fib"], "none",
                 ["Fibula. The thin bone on the outside of your leg.",
                  "Think little fib: it carries only a small share of your weight.",
                  "Exam trap: the outer ankle bump is the fibula. The inner one is the tibia."], FIBULA),
          ], ["radius", "ulna", "femur", "tibia", "fibula"], "Which one do you always swap?",
          "Send this to your lab partner before the bone practical 📚",
          "Radius: the forearm bone on the lateral (thumb) side in anatomical position. Ulna: the forearm bone on the "
          "medial (little finger) side; its olecranon process is the bony point of the elbow. In pronation (palm "
          "turned down or back), the radius rotates and crosses over the ulna, which stays largely in place. The "
          "ulna is the larger bone at the elbow (proximally), and the radius is the larger bone at the wrist "
          "(distally). Humerus: the upper arm bone, from shoulder to elbow. The 'funny bone' is the ulnar nerve, "
          "which runs behind the medial epicondyle of the humerus at the elbow. Femur: the thigh bone, the longest "
          "bone in the body. Both limbs follow one plan: one bone in the proximal segment, above "
          "the elbow or knee (humerus, femur), and two in the distal segment, below it (radius and ulna, tibia and "
          "fibula). Tibia: the shin bone, the larger, medial "
          "bone of the leg, which bears most of the body's weight; its anterior border (the shin) lies just under "
          "the skin. Fibula: the thin bone on the lateral side of the leg, which carries only a small share of the "
          "weight (roughly a sixth or less) and mainly anchors muscles and helps form the ankle. The outer ankle bump "
          "is the fibula's lateral malleolus; the inner ankle bump is the tibia's medial malleolus. Memory tricks: "
          "'thumbs up, rad' (radius on the thumb side); 'a little fib' for the thin fibula (a memory aid only, not "
          "the word's origin).",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/8-2-bones-of-the-upper-limb",
           "https://openstax.org/books/anatomy-and-physiology-2e/pages/8-4-bones-of-the-lower-limb",
           "https://teachmeanatomy.info/upper-limb/bones/ulna/",
           "https://teachmeanatomy.info/lower-limb/bones/fibula/",
           "https://teachmeanatomy.info/lower-limb/bones/femur/",
           "https://my.clevelandclinic.org/health/body/22432-funny-bone"],
          TAGS, "lofi-2",
          "A&P, nursing, pre-med and PT students before a bone practical, where radius vs ulna and tibia vs fibula "
          "are classic mix-ups. They send it to their lab partner before the bone practical (help: a trick and the "
          "exam trap for each bone), and the closing chart is a study sheet worth saving.",
          3),
    study("fmt-types-45", "sprain_strain", "Sprain", "Strain", "A sprain", "a strain",
          "Sprain vs strain: 7 injury words you'll never mix up again", "7 injury words, and what each one means.", [
              ty("sprain", "SPRAIN", ["Sprain", "ligament: rolled ankle"], "pop",
                 ["Sprain. A stretched or torn ligament, the band holding bone to bone.",
                  "A rolled ankle is a classic sprain."], SPRAIN),
              ty("strain", "STRAIN", ["Strain", "muscle or Tendon (T)"], "pop",
                 ["Strain. A stretched or torn muscle or tendon.",
                  "Strain has a T, for tendon. A pulled hamstring is a strain."], STRAIN),
              ty("tendinitis", "TENDINITIS", ["Tendinitis", "an irritated tendon"], "thud",
                 ["[Tendinitis](tˌɛndɪnˈaɪɾɪs). An irritated, inflamed tendon, usually from overuse.",
                  "Itis on the end of a word means inflammation."], ACH),
              ty("bursitis", "BURSITIS", ["Bursitis", "an inflamed fluid sac"], "thud",
                 ["Bursitis. That's a bursa, a small fluid cushion by a joint, that gets inflamed.",
                  "Bursa is Latin for purse: a small purse of fluid."], BURSA),
              ty("dislocation", "DISLOCATION", ["Dislocation", "all the way out"], "pop",
                 ["[Dislocation](dˌɪsloʊkˈeɪʃən). A joint's bones are pushed all the way out of place."],
                 DISLOC),
              ty("subluxation", "SUBLUXATION", ["Subluxation", "partly out"], "pop",
                 ["Subluxation means only partly out, like a toddler's pulled elbow.",
                  "Sub means less than: a partial dislocation."], PULLED),
              two(ty("fracture", "FRACTURE", ["Fracture", "= a break, cracks too"], "snap",
                 ["Fracture. The medical word for a broken bone.",
                  "Break. The exact same thing. Even a crack counts."], FRACTURE), "BREAK"),
          ], ["sprain", "strain", "dislocation", "fracture"], "Which one did you get wrong?",
          "Send this to the friend who says they sprained their hamstring 🦵",
          "Sprain: a stretch or tear of a ligament, the tough band of tissue that connects bone to bone at a joint; "
          "the ankle is the most common place, often when the foot rolls inward. Strain: a stretch or tear of a "
          "muscle or a tendon (the cord that attaches muscle to bone), as in a hamstring strain; a 'pulled muscle' "
          "is a strain; the T in strain for tendon is a common memory aid. Tendinitis: inflammation or irritation of "
          "a tendon, usually from overuse. Bursitis: inflammation of a bursa, a small fluid-filled sac that cushions "
          "bones, tendons and muscles near a joint; 'bursa' is Medieval Latin for a purse or pouch. The "
          "suffix -itis means inflammation. Dislocation: the bones of a joint are forced completely out of their "
          "normal position. Subluxation: a partial dislocation (sub-, less than or partly; luxation, dislocation); "
          "nursemaid's (pulled) elbow in toddlers is a subluxation of the radial head. Fracture: the medical term "
          "for a broken bone; a fracture and a break are the same thing, and a crack (an incomplete or hairline "
          "fracture) is a fracture too.",
          ["https://www.niams.nih.gov/health-topics/sprains-and-strains",
           "https://www.orthoinfo.org/en/diseases--conditions/sprains-strains-and-other-soft-tissue-injuries/",
           "https://www.orthoinfo.org/en/diseases--conditions/fractures-broken-bones/",
           "https://www.ncbi.nlm.nih.gov/books/NBK557576/",
           "https://www.ncbi.nlm.nih.gov/books/NBK525995/",
           "https://www.etymonline.com/word/bursa",
           "https://www.orthoinfo.org/en/diseases--conditions/nursemaids-elbow/"],
          ["#anatomy", "#sprain", "#sportsinjury", "#nursingstudent", "#physicaltherapy"], "lofi-1",
          "Students (A&P, nursing, PT, athletic training) and athletes who use these words loosely. They send it to "
          "the friend who says they sprained their hamstring (a tease that teaches: hamstrings strain, ankles "
          "sprain), and the chart is a study sheet worth saving before an exam. Bridges the injury videos' reach "
          "with study value.",
          4, flash_hit="pop"),
    study("fmt-types-46", "ligament_tendon", "Ligament", "Tendon", "A ligament", "a tendon",
          "Ligament vs tendon: 7 body parts you'll never mix up again", "7 parts, and how to tell them apart.", [
              ty("ligament", "LIGAMENT", ["Ligament", "links bone to bone"], "none",
                 ["Ligament. Ligaments link bone to bone, like the ACL inside your knee.",
                  "A torn ligament is a sprain."], ACL),
              ty("tendon", "TENDON", ["Tendon", "ties muscle to bone"], "none",
                 ["Tendon. Tendons tie muscle to bone, like your Achilles tendon.",
                  "Your calf pulls on it, and it lifts your heel."], ACHILLES),
              two(ty("patellar", "PATELLAR TENDON", ["Patellar tendon", "really a ligament!"], "none",
                 ["[Patellar](pətˈɛlɚ) tendon. The usual name for the band below your kneecap.",
                  "Ligament is its textbook name: it runs kneecap to shin, bone to bone."],
                 {**PATELLAR, "chart_t": 0.0}), "LIGAMENT"),
              ty("cartilage", "CARTILAGE", ["Cartilage", "no blood supply"], "none",
                 ["Cartilage. Smooth, bendy tissue that caps the ends of your bones,",
                  "and links your upper ribs to your breastbone.",
                  "It has no blood vessels, so it heals slowly."], CARTILAGE),
              ty("meniscus", "MENISCUS", ["Meniscus", "crescent knee pad"], "none",
                 ["[Meniscus](mənˈɪskəs). A crescent of cartilage that cushions your knee.",
                  "Each knee has two. A torn one is cartilage, not a ligament."], MENISCUS),
              ty("bursa", "BURSA", ["Bursa", "a little sac of fluid"], "thud",
                 ["Bursa. A small pouch of fluid that lets tissues glide over bone.",
                  "When one swells up, that's [bursitis](bɚsˈaɪɾɪs)."], BURSA),
              ty("fascia", "FASCIA", ["Fascia", "a wrapping sheet"], "none",
                 ["[Fascia](fˈæʃə). Sheets of connective tissue that wrap your muscles,",
                  "like the tough plantar fascia along the sole of your foot."], FASCIA),
          ], ["ligament", "tendon", "patellar", "meniscus", "bursa"], "Which one did you have backwards?",
          "Send this to the friend who calls everything a tendon 🦵",
          "Ligament: a band of dense connective tissue that connects bone to bone and stabilizes a joint, such as the "
          "anterior cruciate ligament (ACL) inside the knee; a sprain is a stretch or tear of a ligament. Tendon: a "
          "cord of dense connective tissue that connects muscle to bone, such as the Achilles (calcaneal) tendon, "
          "which joins the calf muscles (gastrocnemius and soleus) to the heel bone (calcaneus); when the calf "
          "contracts it pulls the heel up. The patellar tendon, the band below the kneecap, runs from the patella "
          "(kneecap) to the tibial tuberosity (shin), bone to bone, so anatomy texts name it the patellar ligament; "
          "it continues the quadriceps tendon. Cartilage: a smooth, flexible connective tissue; articular (hyaline) "
          "cartilage caps the ends of bones in joints, and costal cartilage links the upper ribs to "
          "the sternum (breastbone); cartilage has no blood vessels (avascular), so it heals slowly. Meniscus: a crescent-shaped pad of "
          "fibrocartilage between the thigh bone and shin bone; each knee has two (medial and lateral); a torn "
          "meniscus is a cartilage injury, not a ligament injury. Bursa: a small fluid-filled sac that reduces "
          "friction where tendons, muscles or skin glide over bone; inflammation of a bursa is bursitis. Fascia: "
          "sheets of connective tissue that wrap muscles; the deep fascia is a dense layer that wraps and separates them; the plantar fascia (plantar "
          "aponeurosis) runs along the sole of the foot from the heel to the toes.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/9-4-synovial-joints",
           "https://my.clevelandclinic.org/health/body/21604-ligament",
           "https://my.clevelandclinic.org/health/body/21675-tendons",
           "https://teachmeanatomy.info/lower-limb/joints/knee-joint/",
           "https://www.ncbi.nlm.nih.gov/books/NBK513273/",
           "https://www.ncbi.nlm.nih.gov/books/NBK499848/",
           "https://my.clevelandclinic.org/health/body/21695-fascia"],
          TAGS, "lofi-3",
          "A&P, nursing, PT and kinesiology students, and gym-goers and athletes who say 'tendon' for everything. "
          "They send it to the friend who calls everything a tendon (a tease that teaches), and to their lab partner "
          "before the practical: the patellar 'tendon' that's really a ligament is a classic exam trick. The chart "
          "is a study sheet of the 7 parts.",
          5),
    study("fmt-types-47", "spine", "Cervical", "Lumbar", "Cervical", "lumbar",
          "Cervical, thoracic, lumbar: 7 spine parts you'll never mix up again",
          "7 parts of your spine, top to bottom.", [
              ty("cervical", "CERVICAL", ["Cervical", "7: breakfast at 7"], "none",
                 ["Cervical. The seven vertebrae of your neck. Breakfast at seven.",
                  "Exam trap: seven neck vertebrae, but eight cervical nerves."], CERVICAL),
              ty("atlas", "ATLAS (C1)", ["Atlas (C1)", "holds up your head"], "none",
                 ["Atlas. Your top vertebra holds up your skull, like Atlas held up the sky.",
                  "Exam trap: the atlas has no body, just a ring of bone."], ATLAS),
              ty("axis", "AXIS (C2)", ["Axis (C2)", "shake no: a pivot"], "none",
                 ["Axis. The second vertebra has a peg that the atlas turns around.",
                  "Shake your head no, and the atlas pivots on the axis."], AXIS),
              ty("thoracic", "THORACIC", ["Thoracic", "12: lunch at 12"], "none",
                 ["Thoracic. Twelve vertebrae in your upper back. Lunch at twelve.",
                  "They're the only vertebrae that your ribs attach to."], THORACIC),
              ty("lumbar", "LUMBAR", ["Lumbar", "5: dinner at 5"], "none",
                 ["Lumbar. Five big vertebrae in your lower back. Dinner at five.",
                  "Exam trap: the spinal cord ends near the top of them, so spinal taps go lower."],
                 LUMBAR),
              ty("sacrum", "SACRUM", ["Sacrum", "5 fused: sacred bone"], "none",
                 ["Sacrum. Five vertebrae fused into one bone, at the back of your pelvis.",
                  "Its name comes from the Latin for sacred bone."], SACRUM),
              ty("coccyx", "TAILBONE", ["Coccyx", "tailbone, cuckoo beak"], "none",
                 ["Tailbone. Its real name is [coccyx](kˈɑksɪks), usually four tiny vertebrae, mostly fused.",
                  "Its name is Greek for cuckoo, for its shape like a cuckoo's beak."], COCCYX),
          ], ["cervical", "atlas", "thoracic", "lumbar", "coccyx"], "Which one did you forget?",
          "Send this to your lab partner before the spine practical 📚",
          "The vertebral column has five regions. Cervical (neck): 7 vertebrae, C1-C7. Thoracic (upper and middle "
          "back): 12 vertebrae, T1-T12. Lumbar (lower back): 5 vertebrae, L1-L5. The common mnemonic is 'breakfast "
          "at 7, lunch at 12, dinner at 5'. There are 8 pairs of cervical spinal nerves (C1-C8) but only 7 "
          "cervical vertebrae: C1-C7 exit above their vertebrae and C8 exits below C7. The atlas (C1) is the top "
          "vertebra and supports the skull; it is named after Atlas, the Titan of Greek myth who held up the sky. "
          "Nodding 'yes' happens mainly at the atlanto-occipital joint, between the skull's occipital condyles and "
          "the atlas. The atlas has no vertebral body and no spinous process: it is a ring of bone (anterior and "
          "posterior arches with lateral masses). The axis (C2) has the dens (odontoid process), a peg that projects "
          "up into the ring of the atlas; the atlanto-axial joint is a pivot joint, and turning the head side to "
          "side ('no') happens mainly there. The thoracic vertebrae are the ones the ribs attach to: each of the "
          "12 pairs of ribs articulates with the thoracic vertebrae (costal facets). The lumbar vertebrae have the "
          "largest bodies because they bear the most body weight. In adults the spinal cord ends around L1-L2 (the "
          "conus medullaris), so a lumbar puncture (spinal tap) is done lower, usually at L3-L4 or L4-L5. Sacrum: 5 "
          "vertebrae that fuse into one triangular bone forming the back wall of the pelvis; the name is from the "
          "Latin os sacrum, 'sacred bone'. Coccyx: the tailbone, usually 4 (3 to 5) small fused vertebrae; from the "
          "Greek kokkyx, 'cuckoo', because its shape resembles a cuckoo's beak.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/7-3-the-vertebral-column",
           "https://teachmeanatomy.info/neck/bones/cervical-spine/",
           "https://teachmeanatomy.info/back/bones/thoracic-spine/",
           "https://teachmeanatomy.info/back/bones/lumbar-spine/",
           "https://www.ncbi.nlm.nih.gov/books/NBK557711/",
           "https://www.etymonline.com/word/coccyx",
           "https://www.etymonline.com/word/sacrum"],
          TAGS, "lofi-5",
          "A&P, nursing, pre-med, PT and kinesiology students before a spine or bone practical (counting C, T and L "
          "vertebrae is a classic exam question), and anyone who's heard 'L4-L5' or 'C-spine' and wondered. They "
          "send it to their lab partner before the spine practical (help: the breakfast-lunch-dinner trick plus an "
          "exam trap for each part), and the closing chart is a study sheet worth saving.",
          6, hook="Cervical, thoracic, lumbar. You'll never mix them up again.",
          hook_title="CERVICAL, THORACIC, LUMBAR", grid_title="YOUR SPINE, TOP TO BOTTOM",
          question="Cervical, thoracic, lumbar. Which one did you forget?"),
    study("fmt-types-48", "rotator_cuff", "Supraspinatus", "Infraspinatus", "Supraspinatus", "infraspinatus",
          "Supraspinatus vs infraspinatus: 6 shoulder parts you'll never mix up again",
          "Your rotator cuff, in 6 parts.", [
              ty("supra", "SUPRASPINATUS", ["Supraspinatus", "above the ridge"], "none",
                 ["Supraspinatus. Supra means above.",
                  "It sits above the bony ridge on your shoulder blade.",
                  "It helps lift your arm out to the side, and it's the cuff muscle that [tears](tˈɛɹz) most.",
                  "Its check is called the empty can: thumb down, like emptying a can."], SUPRA),
              ty("infra", "INFRASPINATUS", ["Infraspinatus", "below it: turns out"], "none",
                 ["[Infraspinatus](ˌɪnfɹəspaɪnˈeɪtəs). It sits below that ridge: [infra](ˈɪnfɹɑ) means below.",
                  "It rotates your arm outward."], INFRA),
              ty("teres", "THE TERES MINOR", ["Teres minor", "turns out; not major"], "none",
                 ["The [teres](tˈɛɹiːz) minor muscle sits just below it.",
                  "It rotates your arm outward too.",
                  "Exam trap: the [teres](tˈɛɹiːz) major muscle, right under it, isn't part of the cuff."], TERES),
              ty("subscap", "SUBSCAPULARIS", ["Subscapularis", "under, front: turns in"], "none",
                 ["Subscapularis. Sub means under: it lies under your shoulder blade.",
                  "The only cuff muscle on the front, it rotates your arm inward."], SUBSCAP),
              ty("sits", "SITS", ["SITS", "the 4 cuff muscles"], "none",
                 ["[SITS](sˈɪts). Supraspinatus is on top, and infraspinatus is behind,",
                  "the [teres](tˈɛɹiːz) minor muscle behind it, and subscapularis in front.",
                  "Together, they hold your arm bone in its socket."], SITS),
              ty("labrum", "LABRUM", ["Labrum", "cartilage, not muscle"], "none",
                 ["Labrum. Not a muscle: a rim of cartilage deepening the socket.",
                  "Exam trap: a labral [tear](tˈɛɹ) is not a rotator cuff [tear](tˈɛɹ)."], LABRUM),
          ], ["supra", "infra", "subscap", "sits", "labrum"], "Which one did you have backwards?",
          "Send this to your lab partner before the shoulder practical 📚",
          "The rotator cuff is four muscles whose tendons blend into the shoulder (glenohumeral) joint capsule and "
          "hold the head of the humerus in the shallow glenoid fossa; the mnemonic is SITS: supraspinatus, "
          "infraspinatus, teres minor, subscapularis. Supraspinatus lies above the spine of the scapula (the bony "
          "ridge across the back of the shoulder blade) in the supraspinous fossa; 'supra' is Latin for above; it "
          "helps start abduction (lifting the arm out to the side) with the deltoid, and it is the most commonly "
          "torn rotator cuff tendon. The empty can (Jobe) test checks it: the arm is raised to shoulder height "
          "slightly forward of the side, thumb pointing down, and the patient pushes up against resistance. "
          "Infraspinatus lies below the spine of the scapula ('infra', below) in the infraspinous fossa and "
          "laterally (externally) rotates the arm. Teres minor lies just below infraspinatus and also laterally "
          "rotates the arm. Teres major, just below teres minor, is not part of the rotator cuff. Subscapularis lies "
          "on the front (costal surface) of the scapula, in the subscapular fossa ('sub', under); it is the only "
          "cuff muscle on the front and medially (internally) rotates the arm; it is the largest and strongest of "
          "the four. Gerber's lift-off test checks it: the back of the hand rests on the lower back and the patient "
          "lifts it away. The glenoid labrum is a ring of fibrocartilage around the rim of the glenoid that deepens "
          "the socket; it is not a muscle, and a labral tear (such as a SLAP or Bankart lesion) is a different "
          "injury from a rotator cuff tear.",
          ["https://teachmeanatomy.info/upper-limb/muscles/rotator-cuff/",
           "https://www.ncbi.nlm.nih.gov/books/NBK441844/",
           "https://www.ncbi.nlm.nih.gov/books/NBK547664/",
           "https://www.orthoinfo.org/en/diseases--conditions/rotator-cuff-tears/",
           "https://www.orthoinfo.org/en/diseases--conditions/slap-tears/",
           "https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs"],
          ["#anatomy", "#rotatorcuff", "#nursingstudent", "#physicaltherapy", "#premed"], "lofi-6",
          "A&P, PT, kinesiology and nursing students before a muscle practical (SITS and supra vs infra are classic "
          "exam swaps), plus gym-goers and throwers with a cranky shoulder. They send it to their lab partner before "
          "the shoulder practical (help: each muscle's job, a trick, the test that checks it and the exam trap), and "
          "the closing chart is a study sheet worth saving.",
          7),
    study("fmt-types-49", "ribs", "True ribs", "False ribs", "True ribs", "false ribs",
          "True vs false ribs: 7 rib cage parts you'll never mix up again", "7 parts of your rib cage.", [
              ty("true", "TRUE RIBS", ["True ribs", "1-7: own cartilage"], "none",
                 ["True ribs. Ribs one to seven connect straight to your sternum.",
                  "Count them: seven true, three false, two floating."], TRUE_RIBS),
              ty("false", "FALSE RIBS", ["False ribs", "8-10 via rib above"], "none",
                 ["False ribs. Ribs eight to ten join the cartilage of the rib above.",
                  "Exam trap: in many textbooks, floating ribs count as false ribs too."], FALSE_RIBS),
              ty("floating", "FLOATING RIBS", ["Floating ribs", "11-12: free tips"], "none",
                 ["Floating ribs. Ribs eleven and twelve never reach the front.",
                  "Their tips end free, in the muscles of your side."], FLOATING),
              ty("cartilage", "COSTAL CARTILAGE", ["Costal cartilage", "bendy links: breathing"], "none",
                 ["Costal cartilage. Bendy bars that join your ribs to your sternum.",
                  "They flex, so your chest can expand when you breathe in."], CARTILAGE),
              ty("manubrium", "MANUBRIUM", ["Manubrium", "the handle"], "none",
                 ["Manubrium. The top of your sternum. It's Latin for handle.",
                  "Exam trap: the ridge where it meets the body marks the second rib."], MANUBRIUM),
              ty("body", "BODY", ["Body of sternum", "the blade"], "none",
                 ["Body. The long middle of your sternum: the blade."], STERNUM_BODY),
              ty("xiphoid", "XIPHOID", ["Xiphoid process", "the sword's tip"], "none",
                 ["[Xiphoid](zˈaɪfɔɪd) process. The small tip at the bottom. It means sword-shaped.",
                  "Handle, blade, tip: your sternum, the breastbone, is shaped like a sword."], XIPHOID),
          ], ["true", "false", "floating", "manubrium", "xiphoid"], "Which one did you get wrong?",
          "Send this to your lab partner before the bone practical 📚",
          "There are 12 pairs of ribs. True ribs (vertebrosternal ribs), 1-7, attach directly to the sternum by "
          "their own costal cartilage. False ribs, 8-12 in many textbooks (some count only 8-10), do not attach directly: the costal cartilages of ribs 8-10 "
          "join the costal cartilage of the rib above (vertebrochondral ribs). Floating ribs, 11-12, are the last "
          "two false ribs; their short ends do not attach to the sternum or other cartilage and end free in the "
          "muscles of the posterolateral abdominal wall. A common way to remember the count is 7, 3, 2 (7 true, 3 "
          "false that join the cartilage above, 2 floating). Costal cartilage is hyaline cartilage joining the ribs "
          "to the sternum; its flexibility lets the rib cage expand during breathing. The sternum (breastbone) has "
          "three parts: the manubrium at the top ('manubrium' is Latin for handle), the body in the middle and the "
          "small xiphoid process at the bottom ('xiphoid' is from Greek xiphos, sword, so 'sword-shaped'); the whole "
          "sternum is often likened to a sword, with the manubrium as the handle, the body as the blade and the "
          "xiphoid as the tip. The sternal angle (angle of Louis), the ridge where the manubrium meets the body, "
          "lies at the level of the second rib's costal cartilage, so clinicians use it to find the second rib and "
          "count ribs from there.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/7-4-the-thoracic-cage",
           "https://teachmeanatomy.info/thorax/bones/ribs/",
           "https://teachmeanatomy.info/thorax/bones/sternum/",
           "https://www.ncbi.nlm.nih.gov/books/NBK541104/",
           "https://www.etymonline.com/word/xiphoid",
           "https://www.etymonline.com/word/manubrium"],
          TAGS, "lofi-7",
          "A&P, nursing, pre-med and PT students before a bone practical (true vs false vs floating ribs and the "
          "sternum's parts are classic exam questions; nurses find the sternal angle to count ribs). They send it "
          "to their lab partner before the bone practical (help: a count trick, a sword trick and the exam traps), "
          "and the closing chart is a study sheet worth saving.",
          8),
    study("fmt-types-57", "foot_moves", "Dorsiflexion", "Plantarflexion", "[Dorsiflexion](dˌɔːɹsᵻflˈɛkʃən)",
          "[plantarflexion](plˈæntɑːɹ flˈɛkʃən)",
          "Foot and ankle moves: 7 ideas you'll never mix up again", "7 key ideas, and one big trap.", [
              two(ty("dorsi", "DORSIFLEXION", ["Dorsiflexion", "top of foot up"], "none",
                 ["[Dorsiflexion](dˌɔːɹsᵻflˈɛkʃən) lifts the top of your foot toward your shin.",
                  "[Plantarflexion](plˈæntɑːɹ flˈɛkʃən) points your toes down, like pressing a gas pedal.",
                  "[Plantar](plˈæntɑːɹ) means the bottom of your foot, and dorsal means the top."], DORSI), "PLANTARFLEXION"),
              ty("ankle", "ANKLE JOINT", ["Ankle joint", "up and down"], "none",
                 ["Ankle joint. Both happen here, where the talus sits under your shin bones.",
                  "Exam trap: no muscle attaches to the talus at all."], ANKLE_J),
              two(ty("inversion", "INVERSION", ["Inversion", "sole turns in"], "none",
                 ["Inversion tilts the bottom of your foot in, to face your other foot.",
                  "Eversion turns it out, away from your other foot."], INV), "EVERSION"),
              ty("subtalar", "UNDER THE TALUS", ["Subtalar joint", "sole tilts in or out"], "none",
                 ["Under the talus is where most side to side tilting happens.",
                  "That joint sits between the talus and your heel bone."], SUBTALAR),
              ty("sprain", "ROLLED ANKLE", ["Rolled ankle", "usually inversion"], "pop",
                 ["Rolled ankle. Why it matters: most are inversion sprains.",
                  "Your foot tips in, and a ligament on the outside can stretch or [tear](tˈɛɹ)."], ROLLED),
              ty("forearm", "PRONATION", ["Pronation", "forearm: palm down"], "none",
                 ["[Pronation](pɹoʊnˈeɪʃən), in your forearm, turns your palm down.",
                  "Prone means face down. But here's the trap."], FOREARM_PRON),
              two(ty("foot", "PRONATION (FOOT)", ["Pronation", "foot: rolls in"], "none",
                 ["[Pronation](pɹoʊnˈeɪʃən), in your foot, means it rolls in and the arch lowers as you land.",
                  "Foot supination is the reverse: the arch rises and the foot rolls out.",
                  "Exam trap: the sole tilts out, and it's usually taught as three moves in one."], FOOT_PRON),
                  "FOOT SUPINATION"),
          ], ["dorsi", "inversion", "sprain", "foot"], "Which one did you get wrong?",
          "Send this to your lab partner before the practical 📚",
          "Dorsiflexion lifts the top (dorsum) of the foot toward the shin; plantar flexion points the toes down, "
          "toward the sole (plantar surface), as when pressing a gas pedal. Both happen mainly at the ankle joint, "
          "the talocrural joint, where the talus sits in the mortise formed by the tibia and fibula. Inversion turns "
          "the sole inward, toward the midline (the other foot); eversion turns it outward. These happen mainly at "
          "the subtalar joint, between the talus and the calcaneus (heel bone), below the ankle joint ('sub' means "
          "under). About 90% of ankle sprains are inversion injuries (OrthoInfo): the sole rolls in and the lateral ligaments, most "
          "often the anterior talofibular ligament (ATFL), stretch or tear. Pronation means two different things: "
          "in the forearm, it turns the palm to face down (or back, in anatomical position), the radius crossing "
          "over the ulna ('prone' means lying face down). In the foot, pronation is usually taught as a combined (triplanar) "
          "movement, eversion with abduction and dorsiflexion, in which the foot normally rolls in and the arch lowers "
          "as the foot takes weight; foot supination is the reverse (inversion, adduction and plantar flexion): "
          "the arch rises and the foot rolls out. Sources differ on whether inversion and eversion are themselves "
          "single-plane or triplanar terms.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/9-5-types-of-body-movements",
           "https://teachmeanatomy.info/lower-limb/joints/ankle-joint/",
           "https://teachmeanatomy.info/lower-limb/joints/subtalar/",
           "https://www.ncbi.nlm.nih.gov/books/NBK459212/",
           "https://www.orthoinfo.org/en/diseases--conditions/sprained-ankle/"],
          TAGS, "lofi-3",
          "A&P, nursing, pre-med, PT and kinesiology students before a practical (dorsiflexion vs plantar flexion, "
          "inversion vs eversion and the two meanings of pronation are classic exam mix-ups), plus runners who hear "
          "'overpronation' at the shoe store. They send it to their lab partner before the practical (help: a trick "
          "for each term and the exam traps), and the closing chart is a study sheet worth saving.",
          9),
]

if __name__ == "__main__":
    for file, q in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {q['id']} {q['title']}")
