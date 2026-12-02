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
]

if __name__ == "__main__":
    for file, q in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {q['id']} {q['title']}")
