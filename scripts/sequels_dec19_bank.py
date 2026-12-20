"""Writes fmt-types-139/140/141 (Guess the sport from the injury, rounds 2-4) and fmt-types-142/143 (Top 5 most painful
dislocations / back injuries) into banks/types/ (Dec 19, 2026).

    python scripts/sequels_dec19_bank.py

139-141 are sequels of fmt-types-111 (6,450 views within hours on Dec 19): the same format exactly (clue, "Which sport?",
the 1 s guess_pause, the answer, the mechanism), built with scripts/exp_guess_bank.py's helpers, five new sports and
injuries each, none of 111's (boxer's fracture, skier's thumb, jumper's knee, turf toe, tennis elbow). Every round
reuses a shot that already rendered (its source is named at each round); the new shots are the dancer's fracture (the
Jones-fracture shot with the break moved down the shaft), weightlifter's shoulder (the shoulder separation shot with a
worn collarbone tip), tennis leg (the Diagnose #40 case shot) and the elbow dislocation (142).
142 and 143 are rankings in the mold of fmt-types-137/138, each with its ranking basis said in the intro.
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp_guess_bank import ANSWER, CLUE, NOTE_AT, clue_answer, guess, jolt_keys  # noqa: E402,F401
from value_b_bank import compact  # noqa: E402
from writer_bank import BANK, CREDIT, DIAGNOSE, TEAR, TEARS, old, pt, ty  # noqa: E402

EXPERIMENT = "guess the cause"
AT = lambda part, p: pt(part, p)  # noqa: E731


def shot(file, name, **upd):
    s = old(file, name)
    s.update(upd)
    return s


def guess_item(id_, n, title_n, rounds, flash, why, sources, send, music, first, who, tags):
    types = [r for r in rounds]
    return {
        "id": id_, "scene": "parts", "experiment": EXPERIMENT, "sports": True, "for": who,
        "title": f"Guess the sport from the injury, round {n}: 5 more",
        "question": "How many did you get? Comment your score.",
        "hook": f"Guess the sport from the injury. Round {title_n}: five new ones.",
        "hook_title": f"GUESS THE SPORT, ROUND {n}",
        "intro": "5 injuries, 5 sports.", "skip_intro": True,
        "flash": flash, "flash_mystery": flash,
        "types": types,
        "outro": [send.rsplit(" ", 1)[0] + "."],
        "grid_title": f"GUESS THE SPORT, ROUND {n}",
        "why": why, "hashtags": tags, "sources": sources,
        "credit": CREDIT, "send": send, "music": music,
        "caption_first": first, "caption_extra": "Follow for the next round",
        "line_gap": 0.32, "flash_close": True, "caption_clear": True, "value": True, "goal": "study",
        "end_seconds": 1.0}


# ====================================================================== fmt-types-139: round 2
# 1. golfer's elbow: the wrist-flexor tendons' bump on the inside of the elbow (fmt-types-32's shot)
GOLF = shot("hurt_elbow", "golfer", clear_parts=["Humerus.r"])
GOLF = clue_answer(GOLF, "MEDIAL EPICONDYLE\ninner elbow bump", "REPEATED SWINGS\nand gripping",
                   pt("Humerus.r", [1.0, 0.45, 0.08]))
# 2. swimmer's shoulder: the rotator cuff tendon on top pinched under the bone above it (fmt-types-18's shot)
SWIM = shot("hurt_shoulder", "impinge", clear_parts=["Humerus.r", "Supraspinatus muscle.r"])
SWIM = clue_answer(SWIM, "SUPRASPINATUS\nmuscle and tendon on top", "STROKE AFTER STROKE\narm overhead",
                   pt("Supraspinatus muscle.r", [0.15, 0.5, 0.8]))
# 3. runner's knee: the kneecap's joint with the thigh bone (fmt-types-39's shot)
RUNNER = shot("hurt_knee_2", "runners", clear_parts=["Patella.r"],
              frame=[[-0.13, -0.03, 0.37], [-0.04, 0.06, 0.52]])
RUNNER = clue_answer(RUNNER, "PATELLOFEMORAL\njoint", "STRIDE AFTER STRIDE",
                     pt("Patella.r", [0.5, 0.0, 0.5]))
# 4. snowboarder's ankle: a chip off the outside of the talus (fmt-types-42's shot)
SNOW = shot("hurt_ankle_2", "snow", clear_parts=["Talus.r"])
SNOW = clue_answer(SNOW, "LATERAL PROCESS\nof the talus", "A HARD LANDING",
                   {"xyz": [-0.0965, 0.048, 0.059], "group": 1})
# 5. hip pointer: a bruise on the iliac crest (fmt-types-40's shot)
POINTER = shot("hurt_hip", "pointer", clear_parts=["Hip bone.r"])
POINTER = clue_answer(POINTER, "ILIAC CREST\ntop ridge of the hip bone", "A HARD HIT\nto the hip",
                      pt("Hip bone.r", [0.0, 0.2, 0.9]))

SEND139 = "Send this to the teammate who has had one of these 🏆"
R2 = [
    guess("golf", "INNER ELBOW", "GOLFER'S ELBOW", ["Golfer's elbow", "inner elbow tendons"], "pop",
          ["Inner elbow tendons, aching at the bony bump on the inside.",
           "Which sport?",
           "Golfer's elbow. Swinging and gripping",
           "strain the shared tendon of your wrist-bending muscles."], GOLF),
    guess("swim", "SHOULDER TENDON", "SWIMMING", ["Swimmer's", "pinched tendon"], "thud",
          ["Shoulder tendon, pinched when your arm goes overhead.",
           "Which sport?",
           "Swimming. It's called swimmer's shoulder: stroke after stroke",
           "can pinch that tendon against the bone above it."], SWIM),
    guess("runner", "KNEECAP ACHE", "RUNNER'S KNEE", ["Runner's knee", "kneecap, thigh bone"], "none",
          ["Kneecap ache, worse on stairs and after sitting with your knees bent.",
           "Which sport?",
           "Runner's knee. Stride after stride stresses the joint",
           "between your kneecap and your thigh bone."], RUNNER),
    guess("snow", "ANKLE BONE PIECE", "SNOWBOARDING", ["Snowboarder's", "ankle, talus chip"], "snap",
          ["Ankle bone piece, broken off the outside of the talus.",
           "Which sport?",
           "Snowboarding. It's called snowboarder's ankle:",
           "a hard landing can break it off. It's often mistaken for a sprain."], SNOW),
    guess("pointer", "TOP RIDGE", "HIP POINTER", ["Hip pointer", "iliac crest bruise"], "thud",
          ["Top ridge of the pelvis, bruised deep.",
           "Which sport?",
           "Hip pointer. In football and hockey,",
           "a hard hit to the top ridge of the hip bone does it."], POINTER),
]
ROUND2 = ("guess_sport_2", guess_item(
    "fmt-types-139", 2, "two", R2, ["golf", "swim", "runner", "snow"],
    "Golfer's elbow: medial epicondylitis, overuse of the tendons of the wrist-flexor and forearm-pronator muscles "
    "where they attach to the medial epicondyle, the bony bump on the inside of the elbow; repeated swinging and "
    "gripping strain them. Swimmer's shoulder: rotator cuff tendinopathy or impingement from the repeated overhead "
    "arm motion of swimming, pinching the supraspinatus tendon under the acromion. Runner's knee: patellofemoral "
    "pain syndrome, pain around or behind the kneecap from the stress running puts on the joint between the "
    "kneecap and the femur. Snowboarder's ankle: a fracture of the lateral process of the talus, often after a "
    "hard landing, and often misdiagnosed as an ankle sprain. Hip pointer: a bruise of the iliac crest, the top "
    "ridge of the hip bone, from a direct blow in contact sports such as football and hockey.",
    ["https://www.orthoinfo.org/en/diseases--conditions/golfers-elbow-medial-epicondylitis/",
     "https://my.clevelandclinic.org/health/diseases/swimmers-shoulder",
     "https://www.orthoinfo.org/en/diseases--conditions/patellofemoral-pain-syndrome/",
     "https://www.orthoinfo.org/en/diseases--conditions/snowboarders-ankle/",
     "https://www.ncbi.nlm.nih.gov/books/NBK549935/"],
    SEND139, "lofi-5",
    "Guess the sport from the injury, round 2: 5 more, each shown on the 3D body. Comment your score 🏆",
    "Athletes, coaches and A&P, PT and athletic-training students: round 2 of the guessing game that did best on "
    "Dec 19 (fmt-types-111). Viewers type their guess and their score; each reveal teaches the structure and how it "
    "gets hurt. They send it to the teammate who has had one of these, and the closing chart is a screenshot of all five.",
    ["#anatomy", "#sportsmedicine", "#physicaltherapy", "#athletictraining", "#anatomyandphysiology"]))

# ====================================================================== fmt-types-140: round 3
# 1. pitcher's elbow: the UCL (the inner elbow ligament) torn (fmt-types-71's shot)
PITCH = shot("hybrid_elbows", "pitcher", clear_parts=["Humerus.r", "UCL"])
PITCH.pop("flash_window", None)
PITCH = clue_answer(PITCH, "ULNAR COLLATERAL\nLIGAMENT", "HARD THROWS,\nagain and again",
                    pt("Humerus.r", [1.0, 0.5, 0.04]))
# 2. shin splints: the shin bone's inner edge, loaded again and again (fmt-types-22's shot)
SHIN = shot("top_common", "shin", clear_parts=["Tibia.r"])
SHIN = clue_answer(SHIN, "TIBIA, INNER EDGE\nmedial tibial stress", "SUDDENLY MORE MILES",
                   pt("Tibia.r", [1.0, 0.3, 0.35]))
# 3. dancer's fracture: a crack along the shaft of the fifth metatarsal (fmt-types-31's Jones shot, break moved down)
DANCER = shot("hurt_foot", "jones")
DANCER["tears"][0]["at"] = {"part": "Fifth metatarsal bone.r", "at": [0.65, 0.72, 0.5]}
DANCER["tears"][0]["normal"] = [0.7, 1, 0.25]
DANCER["pin"] = {"part": "Fifth metatarsal bone.r", "at": [0.5, 0.72, 0.7]}
DANCER["clear_parts"] = ["Fifth metatarsal bone.r", "Fourth metatarsal bone.r", "Cuboid bone.r"]
DANCER = clue_answer(DANCER, "5TH METATARSAL\nalong the shaft", "LANDING FROM A JUMP\nrolling onto the outer foot",
                     pt("Fifth metatarsal bone.r", [0.5, 0.72, 0.7]))
# 4. spondylolysis: the thin bridge at the back of L5 cracks (fmt-types-81's shot)
GYM = shot("spondylo", "lysis")
GYM["clear_parts"] = ["Vertebra L5", "Vertebra L4", "Sacrum"]
GYM = clue_answer(GYM, "PARS INTERARTICULARIS\nthin bridge at the back of L5", "ARCHING THE BACK\nagain and again",
                  pt("Vertebra L5", [0.3, 0.65, 0.45]))
# 5. weightlifter's shoulder: the end of the collarbone wears away (fmt-types-18's separation shot, no tear)
LIFT = shot("hurt_shoulder", "separation", clear_parts=["Clavicle.r"])
for k in ("bands", "lit", "hurt", "pin"):
    LIFT.pop(k, None)
LIFT["moves"] = [{"parts": ["Scapula.r", "Humerus.r"], "pivot": {"xyz": [-0.15, 0.04, 1.42]},
                  "keys": [[0, 0, 0, 0, 0, 0, 0]], "keys2": jolt_keys([0.4, 1.1, 1.8], d=(0, 0, -0.004))}]
LIFT.update({"lit": ["Clavicle.r"], "hurt": ["Worn collarbone tip"], "pulse": 1.2,
             "blobs": [{"name": "Worn collarbone tip", "at": {"part": "Clavicle.r", "at": [0.03, 0.6, 0.8], "group": 0},
                        "size": [0.009, 0.009, 0.009], "kind": "disc", "grow": [0.2, 1.2]}],
             "pin": {"part": "Clavicle.r", "at": [0.03, 0.6, 0.8]}, "chart_t": 1.6,
             "focus": {"part": "Clavicle.r", "at": [0.03, 0.6, 0.8]}, "zoom": 0.7})
LIFT = clue_answer(LIFT, "DISTAL CLAVICLE\nthe collarbone's outer tip", "HEAVY PRESSES\nagain and again",
                   pt("Clavicle.r", [0.03, 0.6, 0.8]))

SEND140 = "Send this to the friend who plays through the pain 🏅"
R3 = [
    guess("pitch", "ELBOW LIGAMENT", "BASEBALL", ["Torn UCL", "baseball pitching"], "pop",
          ["Elbow ligament, on the inside, torn through.",
           "Which sport?",
           "Baseball. Hard throws, again and again,",
           f"can {TEAR} the UCL, the ligament on the inner side of the elbow."], PITCH),
    guess("shin", "LOWER LEG BONE", "SHIN SPLINTS", ["Shin splints", "inner edge of the shin"], "none",
          ["Lower leg bone, aching along its inner edge.",
           "Which sport?",
           "Shin splints. Suddenly running more",
           "can overload the inner edge of your shin bone."], SHIN),
    guess("dancer", "OUTER FOOT BONE", "DANCING", ["Dancer's", "5th metatarsal"], "snap",
          ["Outer foot bone, cracked partway along its shaft.",
           "Which sport?",
           "Dancing. Rolling over the outer foot, on tiptoe,",
           "can crack the fifth metatarsal. Some call it a dancer's fracture."], DANCER),
    guess("gym", "BACK BONE CRACK", "GYMNASTICS", ["Spondylolysis", "arching sports"], "snap",
          ["Back bone crack, low in the spine, in a thin bridge at the back of a vertebra.",
           "Which sport?",
           "Gymnastics. Arching your back again and again",
           "can crack that bridge, most often in the lowest vertebra, L5."], GYM),
    guess("lift", "COLLARBONE TIP", "WEIGHTLIFTING", ["Weightlifter's", "shoulder"], "thud",
          ["Collarbone tip, worn away at the shoulder joint.",
           "Which sport?",
           "Weightlifting. Heavy presses, again and again,",
           "may slowly wear away the end of the collarbone."], LIFT),
]
ROUND3 = ("guess_sport_3", guess_item(
    "fmt-types-140", 3, "three", R3, ["pitch", "dancer", "gym", "lift"],
    "Baseball pitching: repeated hard throwing can tear the ulnar collateral ligament (UCL), the ligament on the inner "
    "side of the elbow. Shin splints: medial tibial stress syndrome, pain along the inner edge of the "
    "tibia from overload, as when running increases too quickly. Dancing: rolling over the outer foot, on tiptoe, can crack "
    "the shaft of the fifth metatarsal, a spiral break that some sources call a dancer's fracture (others use that name for a break at the base). "
    "Spondylolysis: a stress fracture of the pars interarticularis, the thin bridge of bone at the back of a "
    "vertebra, most often L5, common in sports that arch the back repeatedly, such as gymnastics. Weightlifter's "
    "shoulder: distal clavicle osteolysis, a slow breakdown of the outer end of the collarbone at the AC joint "
    "that may come from repeated heavy loading, as in weightlifting.",
    ["https://www.orthoinfo.org/en/diseases--conditions/ulnar-collateral-ligament-injuries/",
     "https://www.orthoinfo.org/en/diseases--conditions/shin-splints/",
     "https://www.ncbi.nlm.nih.gov/books/NBK470402/",
     "https://my.clevelandclinic.org/health/diseases/spondylolysis",
     "https://www.ncbi.nlm.nih.gov/books/NBK538327/"],
    SEND140, "lofi-3",
    "Guess the sport from the injury, round 3: 5 more, each shown on the 3D body. Comment your score 🏅",
    "Athletes, coaches and A&P, PT and athletic-training students: round 3 of the guessing game that did best on "
    "Dec 19 (fmt-types-111). Viewers type their guess and their score; each reveal teaches the structure and how it "
    "gets hurt. They send it to the friend who plays through the pain, and the closing chart is a screenshot of all five.",
    ["#anatomy", "#sportsmedicine", "#physicaltherapy", "#athletictraining", "#anatomyandphysiology"]))

# ====================================================================== fmt-types-141: round 4
# 1. baseball (mallet) finger: the tendon that straightens the fingertip (fmt-types-38's shot)
MALLET = shot("hurt_hand", "mallet", clear_parts=["Distal phalanx of third finger of hand.r"])
MALLET = clue_answer(MALLET, "EXTENSOR TENDON\nof the fingertip", "A BALL JAMS\nthe fingertip",
                     pt("Distal phalanx of third finger of hand.r", [0.5, 0.5, 0.5]))
# 2. breaststroker's knee: the MCL stretched by the whip kick (fmt-types-17's MCL shot)
BREAST = shot("hurt_knee", "mcl", clear_parts=["MCL"])
BREAST = clue_answer(BREAST, "MCL\ninside of the knee", "THE WHIP KICK",
                     pt("Femur.r", [1.0, 0.45, 0.065]))
# 3. footballer's ankle: bone spurs on the front of the ankle (fmt-types-42's shot)
FOOTY = shot("hurt_ankle_2", "spurs", clear_parts=["Shin spur", "Talus spur"])
FOOTY = clue_answer(FOOTY, "ANTERIOR ANKLE\nbone spurs", "REPEATED KICKING\nfor years",
                    {"xyz": [-0.07, 0.012, 0.09]})
# 4. tennis leg: a tear in the medial head of the gastrocnemius (the Diagnose #40 case shot, with a tear)
leg = copy.deepcopy(DIAGNOSE["fmt-diagnose-40"]["shows"]["answer"])
leg.pop("lit", None)
MG = "Medial head of gastrocnemius muscle.r"
TENNISLEG = {**leg, "lit": [MG], "hurt": [MG], "pulse": 1.2, "chart_t": 1.0, "clear_parts": [MG],
             "tears": [{"part": MG, "at": {"part": MG, "at": [0.5, 0.6, 0.45]}, "normal": [0, 0, 1], "gap": 0.005,
                        "delay": 0.1}]}
TENNISLEG = clue_answer(TENNISLEG, "MEDIAL GASTROCNEMIUS\ninner calf muscle", "A SUDDEN STRETCH\nknee straight",
                        pt(MG, [0.5, 1.0, 0.1]))
# 5. hamstring tear (fmt-types-34's shot)
HAM = shot("hurt_thigh", "hamstring", clear_parts=["Long head of biceps femoris muscle.r"])
HAM = clue_answer(HAM, "HAMSTRING\nback of the thigh", "RUNNING FLAT OUT",
                  pt("Long head of biceps femoris muscle.r", [0.5, 1.0, 0.55]))

SEND141 = "Send this to the training partner who thinks they'd get all five 🥇"
R4 = [
    guess("mallet", "FINGERTIP TENDON", "BASEBALL FINGER", ["Baseball finger", "mallet finger"], "pop",
          ["Fingertip tendon, torn: the tip droops and won't straighten.",
           "Which sport?",
           "Baseball finger, also called mallet finger. A ball jams the tip of a straight finger,",
           f"and the tendon that straightens it {TEARS}."], MALLET),
    guess("breast", "INSIDE OF THE KNEE", "BREASTSTROKE", ["Breaststroke", "inner knee ligament"], "thud",
          ["Inside of the knee, pain near the ligament.",
           "Which sport?",
           "Breaststroke. The whip kick loads the inside of the knee,",
           "where the MCL is often the source of the pain."], BREAST),
    guess("footy", "FRONT OF ANKLE", "SOCCER", ["Footballer's", "ankle, bone spurs"], "none",
          ["Front of the ankle, bone spurs pinching.",
           "Which sport?",
           "Soccer. It's called footballer's ankle: spurs linked to years of kicking",
           "can pinch soft tissue when your foot bends up."], FOOTY),
    guess("tleg", "CALF MUSCLE", "TENNIS LEG", ["Tennis leg", "calf muscle tear"], "pop",
          ["Calf muscle, torn on its inner side.",
           "Which sport?",
           "Tennis leg. A sudden stretch, knee straight, foot pulled up,",
           f"can {TEAR} the inner head of the gastrocnemius."], TENNISLEG),
    guess("ham", "BACK OF THE THIGH", "SPRINTING", ["Hamstring tear", "sprinting"], "pop",
          ["Back of the thigh, a muscle torn mid-stride.",
           "Which sport?",
           "Sprinting. Running flat out",
           f"can {TEAR} a hamstring, one of the muscles at the back of your thigh."], HAM),
]
ROUND4 = ("guess_sport_4", guess_item(
    "fmt-types-141", 4, "four", R4, ["mallet", "breast", "footy", "tleg"],
    "Baseball finger (mallet finger): the extensor tendon that straightens the fingertip tears, usually when a ball "
    "strikes the tip of a straight finger; the tip droops and cannot straighten on its own. Breaststroker's knee: "
    "pain on the inside of the knee from the whip kick, which loads the inside of the knee; the medial collateral ligament (MCL) is often the source of the pain. Footballer's ankle: bone "
    "spurs on the front of the ankle (anterior ankle impingement), linked to repeated kicking, which pinch soft tissue when "
    "the foot bends up. Tennis leg: a tear of the medial head of the gastrocnemius, the calf muscle, from a "
    "sudden stretch with the knee straight and the foot pulled up. Hamstring tear: running flat out can tear a hamstring muscle at the "
    "back of the thigh; sprinting is a classic cause.",
    ["https://www.orthoinfo.org/en/diseases--conditions/mallet-finger-baseball-finger/",
     "https://www.ncbi.nlm.nih.gov/books/NBK513226/",
     "https://www.ncbi.nlm.nih.gov/books/NBK546623/",
     "https://www.ncbi.nlm.nih.gov/books/NBK430684/"],
    SEND141, "lofi-5",
    "Guess the sport from the injury, round 4: 5 more, each shown on the 3D body. Comment your score 🥇",
    "Athletes, coaches and A&P, PT and athletic-training students: round 4 of the guessing game that did best on "
    "Dec 19 (fmt-types-111). Viewers type their guess and their score; each reveal teaches the structure and how it "
    "gets hurt. They send it to the training partner who thinks they'd get all five, and the closing chart is a "
    "screenshot of all five.",
    ["#anatomy", "#sportsmedicine", "#physicaltherapy", "#athletictraining", "#anatomyandphysiology"]))

# ====================================================================== rankings
DISL = "[dislocated](dˈɪsloʊkˌeɪɾᵻd)"
N = {n: f"[#{n}](nˈʌmbɚ {ph})" for n, ph in ((1, "wˈʌn"), (2, "tˈuː"), (3, "θɹˈiː"), (4, "fˈɔːɹ"), (5, "fˈaɪv"))}


def chart1(show):
    show["chart_t"] = 1.0
    return show


def ranking(id_, title, topic, hook_title, grid_title, types, flash, intro, outro, send, why, sources, tags, who,
            compare, caption_second, music="ambient-3"):
    return {
        "id": id_, "scene": "parts", "for": who, "goal": "reach", "sports": False, "value": True,
        "experiment": {
            "variable": f"a new category for the ranking that went hot (fmt-types-96), with its ranking basis "
                        f"said in the intro; 61+ s for TikTok Creator Rewards",
            "compare_with": compare,
            "hypothesis": "The 'most painful' ranking pattern travels to new body-part categories when the order "
                          "is argued in the comments, and a stated basis keeps it honest.",
            "judge": "TikTok at 1 and 3 days: views and % watched against TikTok's own median (anatomy/hits.py per "
                     "platform), then shares; Instagram judged separately."},
        "title": title, "question": "What would you put at #1?",
        "hook": f"Top 5 most {topic}. Our {N[1]} might surprise you.",
        "hook_title": hook_title, "intro": intro,
        "flash": flash, "flash_seconds": 2.0, "flash_close": True, "flash_hit": "pop",
        "types": types, "outro": outro, "grid_title": grid_title, "why": why,
        "hashtags": tags, "sources": sources, "credit": CREDIT, "send": send,
        "music": music, "line_gap": 0.32, "type_tail": 0.15, "speed": 1.1, "end_seconds": 1.0, "caption_clear": True,
        "caption_first": f"{title} 😬", "caption_second": caption_second, "youtube_title": title}


# ---- 142: dislocations
ELBOW_AXIS = {"xyz": [-0.216, 0.034, 1.097]}
HAND = ["Capitate bone.r", "Hamate bone.r", "Lunate bone.r", "Pisiform bone.r", "Scaphoid bone.r", "Trapezium bone.r",
        "Trapezoid bone.r", "Triquetrum bone.r"] + [f"{o} metacarpal bone.r" for o in ("First", "Second", "Third", "Fourth", "Fifth")]
ELBOW = shot("hurt_elbow", "radial")
ELBOW.pop("tears", None)
ELBOW["clear_parts"] = ["Humerus.r"]
ELBOW.update({"lit": ["Ulna.r", "Radius.r"], "hurt": ["Ulna.r"], "pin": {"part": "Ulna.r", "at": [0.5, 0.95, 0.5]},
              "moves": [{"parts": old("hurt_elbow", "ucl")["moves"][0]["parts"], "pivot": ELBOW_AXIS,
                         "keys": [[0, 0, 0, 0, 0, 0, 0], [0.2, -25, 0, 0, 0, 0.022, 0.014], [1.8, -25, 0, 0, 0, 0.022, 0.014]]}]})

DISLOC = [
    ty("kneecap", "#5 KNEECAP", ["#5 Kneecap", "slips out sideways"], "pop",
       [f"{N[5]}, a slipped kneecap.",
        "It slides out of its groove, almost always to the outside.",
        "It can pop back on its own, but it's painful and often swollen."], shot("hurt_knee", "dislocation", clear_parts=["Patella.r"])),
    ty("shoulder", "#4 SHOULDER", ["#4 Shoulder", "ball out of socket"], "pop",
       [f"{N[4]}, a {DISL} shoulder.",
        "The ball of your arm bone pops out of its socket, usually out the front.",
        "It's the big joint that dislocates most often."], shot("hurt_shoulder", "dislocation", clear_parts=["Scapula.r", "Clavicle.r"])),
    ty("elbow", "#3 ELBOW", ["#3 Elbow", "forearm pushed back"], "thud",
       [f"{N[3]}, a {DISL} elbow.",
        "Fall on your hand, and the forearm bones are forced out of place,",
        "usually backward. Nerves and blood vessels run right past the joint."], ELBOW),
    ty("hip", "#2 HIP", ["#2 Hip", "out the back"], "thud",
       [f"{N[2]}, a {DISL} hip.",
        "In a car crash, your knee can slam the dashboard,",
        "and the ball of your thigh bone is usually shoved out the back of its socket.",
        "It's an emergency."], shot("hurt_hip", "disloc", clear_parts=["Hip bone.r"])),
    ty("knee", "#1 KNEE", ["#1 Knee", "an emergency"], "thud",
       [f"{N[1]}, a {DISL} knee: the shin bone is knocked off the thigh bone.",
        f"Ligaments usually {TEAR}, often more than one,",
        "and the artery behind the knee can be damaged.",
        "It's an emergency."], shot("hurt_knee_3", "dislocation", clear_parts=["Femur.r"])),
]
DISLOCATED = ("top_dislocations", ranking(
    "fmt-types-142", "Top 5 most serious dislocations (our ranking)", "serious dislocations",
    "MOST SERIOUS DISLOCATIONS", "MOST SERIOUS DISLOCATIONS", DISLOC, ["kneecap", "shoulder", "elbow", "hip"],
    "Here's our ranking, from 5 to 1, by how bad the worst case can be.",
    ["Send this to the friend who thinks they can just pop it back in."],
    "Send this to the friend who thinks they can just pop it back in 🦴",
    "Our ranking, stated in the video: how bad the worst case can be, such as a threat to nerves, blood supply or the limb (our judgment, not how often "
    "it happens; every fact is sourced; no source ranks these joints against each other, and shoulder and elbow are close, as are hip and knee: both are emergencies). Every dislocation needs medical care; the hip and knee carry the "
    "highest risk of serious complications (bone death, artery damage), so they rank highest. A dislocation is when the bones of a joint are forced out of their "
    "normal position. Kneecap dislocation: the patella slips out of its groove, almost always to the outside, and it "
    "often goes back on its own (AAOS OrthoInfo). Shoulder dislocation: the ball of the humerus comes out of the "
    "socket, most often forward, and the shoulder is the major joint that dislocates most often (AAOS OrthoInfo; "
    "StatPearls). Elbow dislocation: usually from a fall onto an outstretched hand, the forearm bones are forced "
    "out of place, most often backward, and nerves and blood vessels near the joint can be injured (AAOS OrthoInfo). "
    "Hip dislocation: usually from a high-energy force such as a car crash with the knee striking the dashboard; "
    "the ball of the femur is pushed out the back of the socket; it is an emergency (AAOS OrthoInfo). Knee "
    "dislocation: the tibia is displaced from the femur, several ligaments tear and the popliteal artery behind "
    "the knee can be damaged; it is an emergency (AAOS OrthoInfo). Never try to pop a dislocated joint back in "
    "yourself: get medical help.",
    ["https://www.orthoinfo.org/en/diseases--conditions/patellar-dislocation-kneecap-dislocation/",
     "https://www.orthoinfo.org/en/diseases--conditions/shoulder-dislocation/",
     "https://www.orthoinfo.org/en/diseases--conditions/elbow-dislocation/",
     "https://www.orthoinfo.org/en/diseases--conditions/hip-dislocation/",
     "https://www.orthoinfo.org/en/diseases--conditions/knee-dislocation/"],
    ["#dislocation", "#injury", "#anatomy", "#sportsmedicine", "#orthopedics"],
    "The TikTok audience of the painful-tendons and painful-ligaments rankings (fmt-types-96, 137, 138) and the "
    "painful-bones ranking (2.2M TikTok), plus anyone who has had a joint pop out. They argue the order in the "
    "comments and send it to the friend who thinks they can just pop it back in (a tease with a real warning: don't). "
    "Each entry names the joint, how the bones leave it and what is at risk.",
    ["fmt-types-96 (Top 5 most painful tendons to tear: hot Dec 19)",
     "fmt-types-137 / 138 (the tendons part 2 and ligaments rankings, the same week)"],
    "Five dislocations ranked by how bad the worst case can be, where each joint is and how it comes out."))

# ---- 143: back injuries
LUMBAR = [f"Vertebra L{i}" for i in range(1, 6)]
BACK = [
    ty("strain", "#5 MUSCLE STRAIN", ["#5 Muscle strain", "lift or twist wrong"], "pop",
       [f"{N[5]}, a back muscle strain.",
        "Lift or twist wrong, and a muscle in your lower back gets overstretched.",
        "It's very common, and usually gets better in a few weeks."], shot("hurt_lower_back", "strain", clear_parts=LUMBAR)),
    ty("tailbone", "#4 TAILBONE", ["#4 Tailbone", "hurts to sit"], "snap",
       [f"{N[4]}, a broken tailbone.",
        "Land hard on your butt, and the tailbone can crack.",
        "Then sitting can hurt."], shot("hurt_lower_back", "tailbone", clear_parts=["Coccyx"])),
    ty("slip", "#3 VERTEBRA SLIP", ["#3 Slipped", "vertebra"], "thud",
       [f"{N[3]}, a slipped vertebra.",
        "One vertebra usually slides forward over the one below it.",
        "It's called [spondylolisthesis](spˌɑːndɪloʊlɪsθˈiːsɪs).",
        "Small slips often cause no symptoms. Big ones may need treatment."], shot("hurt_lower_back", "slip", clear_parts=["Vertebra L4", "Vertebra L5"])),
    ty("compress", "#2 CRUSHED SPINE", ["#2 Crushed", "thin bones"], "snap",
       [f"{N[2]}, a crushed vertebra.",
        "When bones are thin from osteoporosis, a hard fall, or even a lift,",
        "can crack a vertebra and squash it flatter.",
        "It's called a compression fracture."], shot("hurt_lower_back", "compress", clear_parts=["Vertebra L1", "Vertebra L2"])),
    ty("disc", "#1 HERNIATED DISC", ["#1 Herniated", "disc, leg pain"], "pop",
       [f"{N[1]}, a herniated disc.",
        "The soft center of a disc pushes out and presses on a nerve.",
        "That's the most common cause of sciatica: pain shooting down your leg.",
        "Rarely, it presses on the nerves for your bladder and legs.",
        "That's an emergency."], shot("hurt_lower_back", "disc", clear_parts=LUMBAR[2:])),
]
BACKS = ("top_back", ranking(
    "fmt-types-143", "Top 5 most serious back injuries (our ranking)", "serious back injuries",
    "MOST SERIOUS BACK INJURIES", "MOST SERIOUS BACK INJURIES", BACK, ["strain", "tailbone", "slip", "disc_hook"],
    "Here's our ranking, from 5 to 1, by how bad the worst case can be.",
    ["Send this to the friend whose back always hurts."],
    "Send this to the friend whose back always hurts 😬",
    "Our ranking, stated in the video: how bad the worst case can be, not how often it happens or how much it hurts on "
    "average; recovery varies a lot from person to person (our judgment; every fact is sourced). Back muscle strain: a muscle in the lower back is overstretched by lifting "
    "or twisting wrong; it is very common and usually improves in a few weeks (AAOS OrthoInfo; Cleveland Clinic). "
    "Spondylolisthesis: one vertebra slips, usually forward, over the one below; small slips often cause no symptoms and big ones may need treatment (AAOS OrthoInfo; Cleveland Clinic). Broken tailbone: a fall "
    "onto the buttocks can fracture the coccyx, and sitting is painful (Cleveland Clinic). Vertebral compression "
    "fracture: a vertebra cracks and collapses, most often from osteoporosis, also from a fall (AAOS OrthoInfo). "
    "Herniated disc: the soft center of a disc pushes through its wall and can press on a nerve, the most common cause of "
    "sciatica, and rarely on the nerves for the bladder and legs (cauda equina syndrome), an emergency; pain that runs down the leg (AAOS OrthoInfo; Cleveland Clinic). Sudden severe back pain, weakness "
    "or numbness in the legs should be checked by a doctor.",
    ["https://www.orthoinfo.org/en/diseases--conditions/lower-back-pain/",
     "https://www.orthoinfo.org/en/diseases--conditions/spondylolysis-and-spondylolisthesis/",
     "https://my.clevelandclinic.org/health/diseases/tailbone-injuries",
     "https://www.orthoinfo.org/en/diseases--conditions/osteoporosis-and-spinal-fractures/",
     "https://www.orthoinfo.org/en/diseases--conditions/herniated-disk-in-the-lower-back/"],
    ["#backpain", "#sciatica", "#anatomy", "#spine", "#injury"],
    "The TikTok audience of the painful-bones, tendons and ligaments rankings (fmt-types-20, 96, 137, 138), plus "
    "anyone with a sore back (most adults). They argue the order in the comments and send it to the friend whose "
    "back always hurts. Each entry names the injury, where it is in the spine and how it happens.",
    ["fmt-types-96 (Top 5 most painful tendons to tear: hot Dec 19)",
     "fmt-types-41 (Every way you can hurt your lower back)"],
    "Five back injuries ranked by how bad the worst case can be, where each is in the spine and how it happens."))

# Dec 19 review: in the hook montage the "#2" label sat behind the big title and "#1" touched it; the montage plays a copy
# of the herniated-disc shot that aims the camera higher up the spine ("repin"), so the pin and label land lower.
_disc = next(t for t in BACK if t["name"] == "disc")
BACKS[1]["hook_shows"] = {"disc_hook": {"of": "disc", "label": _disc["label"], "sound": _disc["sound"], "repin": True, "show": {
    **_disc["show"], "organ": {"notes": []}, "pin": {**_disc["show"]["pin"], "xyz": [-0.02, 0.015, 0.97]}, "focus": {"xyz": [-0.015, 0.015, 1.05]}, "zoom": 0.6}}}

ITEMS = [ROUND2, ROUND3, ROUND4, DISLOCATED, BACKS]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
