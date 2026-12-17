"""Writes the "guess the cause" test videos (Dec 16, 2026; ~/.anatomy-studio/briefs/instagram-dec16.md, Format B) into
banks/types/. Edit this file and rerun it rather than the JSON.

    python scripts/exp_guess_bank.py

The format (from a 7.7x "guess his job from his hand" reel; we copy only the pattern): a body clue, a beat to guess,
the reveal, then the anatomy behind it. Each type opens on the CLUE: the hurt structure lit or torn on the 3D body, its
"label" names what is hurt, and a note names the structure. "Which sport?" (or job), a quiet "guess_pause" (an opt-in
key of anatomy/types.py), then the answer: "label2" types itself in as the answer's line starts ("switch_line" 2, the
pair mechanism of fmt-types-08), a second note gives the mechanism, and where it helps the 3D replays the cause
("keys2"). Nothing names an answer before its reveal; the closing chart (after every reveal) is the screenshot frame.

fmt-types-111: Guess the sport from the injury (banks/types/guess_sport.json). Shots reuse what rendered well before:
the boxer's fracture and skier's thumb of fmt-types-38, jumper's knee of fmt-types-17, turf toe of fmt-types-31 and
tennis elbow of fmt-types-32.
fmt-types-112: Guess the job from the swelling (banks/types/guess_job.json): five bursae named after jobs. The knee two
reuse fmt-types-39's and fmt-types-77's bursae; the sit bone, little-toe and elbow bursae are new "blobs" placed on
landmarks measured in Blender on Dec 16 (under the studio lock, /tmp/guess/measure.py): the hip bone's lowest point,
the ischial tuberosity, at (-0.0432, 0.0343, 0.7973), its back at (-0.052, 0.0529, 0.8111); the fifth metatarsal's
head, lateral side, at (-0.138, -0.053, 0.0179); the ulna's top (olecranon) at (-0.2129, 0.0475, 1.111) and its back
near the top at (-0.2142, 0.0604, 1.0966).
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from value_b_bank import compact  # noqa: E402
from writer_bank import BANK, CREDIT, old, pt  # noqa: E402

EXPERIMENT = "guess the cause"
CLUE, ANSWER = [120, 200, 255], [255, 220, 120]  # note colours (0-255): the clue in blue, the answer in gold
NOTE_AT = [480, 1080]
PAUSE = 1.0  # seconds of quiet to guess in, after "Which sport?"
BURSA = "[bursa](bˈɜːsə)"


def note(text, when, pin, color, place=NOTE_AT):
    return {"text": text, "when": list(when), "pins": [pin], "place": list(place), "color": list(color)}


def clue_answer(show, clue, answer, pin, place=NOTE_AT, answer_place=None):
    """The clue's note from the first line until the reveal, then the answer's note from the reveal line (L3)."""
    s = copy.deepcopy(show)
    s["organ"] = {**s.get("organ", {}), "notes": [note(clue, ["L1+0.5", "L3-0.05"], pin, CLUE, place),
                                                  note(answer, ["L3+0.25", "END"], pin, ANSWER, answer_place or place)]}
    return s


def guess(name, label, label2, chart, sound, lines, show, **extra):
    """A round: lines[0] the clue (starts with the label's first word), lines[1] the question, lines[2] the answer
    (starts with label2's first word), lines[3] the mechanism."""
    return {"name": name, "label": label, "label2": label2, "switch_line": 2, "guess_pause": PAUSE, "chart": chart,
            "sound": sound, "lines": lines, "show": show, **extra}


def jolt_keys(times, d=(0, 0, -0.003), base=(0, 0, 0)):
    """Keys for a short press at each time (seconds after the reveal), holding the turn `base` (degrees)."""
    rest = [*base, 0, 0, 0]
    keys = [[0, *rest]]
    for t in times:
        keys += [[round(t - 0.05, 3), *rest], [t, *base, *d], [round(t + 0.14, 3), *rest]]
    return keys


# ====================================================================== fmt-types-111: guess the sport
# 1. boxer's fracture: the fifth metacarpal snaps at its neck (fmt-types-38's shot)
BOXER = old("hurt_hand", "boxer")
# what must clear the captions: the hand around the break, not the whole curled hand (it shrank under the title)
BOXER["clear_parts"] = ["Fourth metacarpal bone.r", "Proximal phalanx of fifth finger of hand.r"]
BOXER = clue_answer(BOXER, "5TH METACARPAL\nnear the knuckle", "CLOSED-FIST PUNCH",
                    pt("Fifth metacarpal bone.r", [0.5, 0.5, 0.2]))
# 2. skier's thumb: the thumb's ulnar collateral ligament tears; at the reveal the thumb is levered out again
SKIER = old("hurt_hand", "skier")
SKIER["clear_parts"] = ["First metacarpal bone.r", "Proximal phalanx of first finger of hand.r",
                        "Distal phalanx of first finger of hand.r"]
SKIER["moves"][0]["keys2"] = [[0, 0, 12, 0], [0.35, 0, 35, 0], [1.3, 0, 35, 0], [2.2, 0, 12, 0]]
SKIER = clue_answer(SKIER, "ULNAR COLLATERAL\nLIGAMENT", "FALL GRIPPING\nA SKI POLE",
                    pt("Proximal phalanx of first finger of hand.r", [0.5, 0.5, 0.0]))
# 3. jumper's knee: the patellar tendon lit and sore, the knee still; at the reveal the kneecap is tugged up four
#    times, as the thigh muscle pulls on each landing, and the tendon stretches between kneecap and shin. (Dec 16
#    review: fmt-types-17's landing bends, replayed here, swung the shin 55 degrees and the kneecap 38 about one point;
#    in this tight frame the shin left the picture and the tendon looked torn off the bone, lying flat.)
JUMPER = old("hurt_knee", "jumpers")
for mv in JUMPER["moves"]:
    mv["keys"] = [[0, 0, 0, 0, 0, 0, 0]]
    if mv["parts"] == ["Patella.r"]:
        mv["keys2"] = [[0, 0, 0, 0, 0, 0, 0]] + [k for t in (0.5, 1.3, 2.1, 2.9) for k in (
            [t - 0.2, 0, 0, 0, 0, 0, 0], [t, 0, 0, 0, 0, 0, 0.005], [t + 0.2, 0, 0, 0, 0, 0, 0.005],
            [t + 0.55, 0, 0, 0, 0, 0, 0])]
JUMPER.update({"frame": [[-0.13, -0.03, 0.37], [-0.04, 0.06, 0.52]], "clear_parts": ["Patella.r", "Patellar tendon"]})
JUMPER = clue_answer(JUMPER, "PATELLAR TENDON\nbelow the kneecap", "JUMP LANDINGS,\nagain and again",
                     pt("Patella.r", [0.5, 0.2, 0.0]))
# 4. turf toe: the big toe bent back, the plantar plate under its joint torn; replayed at the reveal
TURF = old("hurt_foot", "turf")
TURF["moves"][0]["keys2"] = [[0, -12, 0, 0], [0.35, -50, 0, 0], [1.3, -50, 0, 0], [2.2, -12, 0, 0]]
TURF = clue_answer(TURF, "PLANTAR PLATE\nunder the big toe joint", "TOE FORCED BACK\nfoot planted",
                   pt("First metatarsal bone.r", [0.5, 0.03, 0.08]))
# 5. tennis elbow: the tendon of the wrist extensor (ECRB) at the outer bump of the elbow
TENNIS = old("hurt_elbow", "tennis")
TENNIS["clear_parts"] = ["Humerus.r"]  # the elbow; the forearm muscles may run down behind the captions
TENNIS = clue_answer(TENNIS, "LATERAL EPICONDYLE\nouter elbow bump", "REPEATED GRIPPING\nand wrist motions",
                     pt("Humerus.r", [0.0, 0.8, 0.08]))

SEND111 = "Send this to the teammate who has had one of these 🏆"
SPORT = ("guess_sport", {
    "id": "fmt-types-111", "scene": "parts", "experiment": EXPERIMENT, "sports": True,
    "for": "Athletes, coaches and A&P, PT and athletic-training students: every round is a guessing game (comments are "
           "the point: viewers type their guess and their score), and each reveal teaches the structure and how it "
           "gets hurt on the 3D body. They send it to the teammate who has had one of these, and the closing chart is "
           "a screenshot of all five.",
    "title": "Guess the sport from the injury: 5 rounds",
    "question": "How many did you get? Comment your score.",
    "hook": "Guess the sport from the injury. Five rounds.",
    "hook_title": "GUESS THE SPORT",
    "intro": "5 injuries, 5 sports.", "skip_intro": True,
    "flash": ["boxer", "skier", "jumper", "turf"], "flash_mystery": ["boxer", "skier", "jumper", "turf"],
    "types": [
        guess("boxer", "BROKEN HAND BONE", "BOXER'S FRACTURE", ["Boxer's fracture", "5th metacarpal neck"], "snap",
              ["Broken hand bone: the one behind your pinky knuckle.",
               "Which sport?",
               "Boxer's fracture. A closed-fist punch snaps it.",
               "Despite the name, it's most often from punching a wall or something hard."], BOXER),
        guess("skier", "THUMB LIGAMENT", "SKIER'S THUMB", ["Skier's thumb", "torn thumb ligament"], "pop",
              ["Thumb ligament, torn on the side facing your index finger.",
               "Which sport?",
               "Skier's thumb. A fall while gripping a ski pole",
               "levers the thumb away from the hand."], SKIER),
        guess("jumper", "KNEE TENDON", "JUMPER'S KNEE", ["Jumper's knee", "patellar tendon"], "none",
              ["Knee tendon, aching just below your kneecap.",
               "Which sport?",
               "Jumper's knee. Common in volleyball and basketball:",
               "every landing pulls hard on that tendon."], JUMPER),
        guess("turf", "BIG TOE JOINT", "TURF TOE", ["Turf toe", "big toe bent back"], "pop",
              ["Big toe joint, bent back too far.",
               "Which sport?",
               "Turf toe, named for football on artificial turf.",
               "The foot is planted, and the big toe is forced back."], TURF),
        guess("tennis", "ELBOW TENDON", "TENNIS ELBOW", ["Tennis elbow", "outer elbow tendon"], "thud",
              ["Elbow tendon, aching at the bony bump on the outside.",
               "Which sport?",
               "Tennis elbow. Repeated gripping strains it.",
               "Twist: many people who get it have never played tennis."], TENNIS),
    ],
    "outro": [SEND111.rsplit(" ", 1)[0] + "."],  # Dec 17 review: one closing line (the caption keeps the rest)
    "grid_title": "GUESS THE SPORT",
    "why": "Boxer's fracture: a break of the neck of the fifth metacarpal (the hand bone behind the little-finger "
           "knuckle), from a closed-fist punch against something hard; despite the name it most often comes from "
           "punching a wall or something hard, not from boxing. Skier's thumb: a tear of the ulnar collateral "
           "ligament of the thumb's metacarpophalangeal joint (the side facing the index finger), classically from a "
           "fall onto an outstretched hand holding a ski pole, which forces the thumb away from the hand (its older name, "
           "gamekeeper's thumb, is for the chronic form first described in gamekeepers). Jumper's knee: patellar tendinopathy, overload of the "
           "tendon below the kneecap, common in volleyball and basketball, from repeated jumping and landing. Turf "
           "toe: a sprain of the plantar plate and capsule under the big toe's metatarsophalangeal joint from forced "
           "hyperextension, named for its rise in American football on artificial turf. Tennis elbow: lateral "
           "epicondylitis, overuse of the wrist-extensor tendon (usually extensor carpi radialis brevis) where it attaches "
           "to the lateral epicondyle, from repeated gripping and wrist motions; many people who get it have never "
           "played tennis.",
    "hashtags": ["#anatomy", "#sportsmedicine", "#physicaltherapy", "#athletictraining", "#anatomyandphysiology"],
    "sources": ["https://my.clevelandclinic.org/health/diseases/boxers-fracture",
                "https://www.cedars-sinai.org/health-topics/boxer-s-fracture",
                "https://en.wikipedia.org/wiki/Ulnar_collateral_ligament_injury_of_the_thumb",
                "https://pmc.ncbi.nlm.nih.gov/articles/PMC10541843/",
                "https://www.orthoinfo.org/en/diseases--conditions/turf-toe/",
                "https://www.orthoinfo.org/en/diseases--conditions/tennis-elbow-lateral-epicondylitis/",
                "https://www.nhs.uk/conditions/tennis-elbow/"],
    "credit": CREDIT, "send": SEND111, "music": "lofi-5",
    "caption_first": "Guess the sport from the injury: 5 rounds, each shown on the 3D body. Comment your score 🏆",
    "caption_extra": "Follow for the next one",
    "line_gap": 0.32, "flash_close": True, "caption_clear": True, "value": True, "goal": "study",
    "end_seconds": 1.0})  # Dec 17 review: a 1.5 s end screen (1.0 s after the line + the 0.5 s cover tail)

# ====================================================================== fmt-types-112: guess the job
KNEE_AXIS = {"xyz": [-0.088, 0.028, 0.455]}
KNEE4 = ["Femur.r", "Tibia.r", "Fibula.r", "Patella.r"]
KNEE_FRAME = [[-0.13, -0.03, 0.37], [-0.04, 0.06, 0.52]]  # the knee itself, not the whole shin (it sat under the title)
# 1. housemaid's knee: the bursa in front of the kneecap (fmt-types-39's), pressed from the front at the reveal
MAID = old("hurt_knee_2", "bursa")
MAID["moves"][0]["keys"] = [[0, 0, 0, 0, 0, 0, 0]]
MAID["moves"][0]["keys2"] = jolt_keys([0.4, 1.1, 1.8], d=(0, 0.003, 0))
MAID.pop("impacts", None)
MAID.update({"frame": KNEE_FRAME, "clear_parts": ["Patella.r", "Bursa"]})
MAID = clue_answer(MAID, "PREPATELLAR BURSA\nin front of the kneecap", "KNEELING\nto scrub floors",
                   pt("Patella.r", [0.5, 0.0, 0.5]))
# 2. clergyman's knee: the bursa below the kneecap (fmt-types-77's), pressed lower down at the reveal
CLERGY = old("hybrid_wrestling", "clergy")
CLERGY["blobs"][0]["at"]["group"] = 1
CLERGY.update({"frame": KNEE_FRAME, "clear_parts": ["Patella.r", "Lower bursa"]})
CLERGY["moves"] = [{"parts": KNEE4, "pivot": KNEE_AXIS, "keys": [[0, 0, 0, 0, 0, 0, 0]],
                    "keys2": jolt_keys([0.4, 1.1, 1.8], d=(0, 0.003, 0))}]
CLERGY = clue_answer(CLERGY, "INFRAPATELLAR BURSA\nbelow the kneecap", "KNEELING UPRIGHT",
                     pt("Tibia.r", [0.42, 0.0, 0.88]))
# 3. weaver's bottom: the bursa between the sit bone (ischial tuberosity) and gluteus maximus, seen from behind
SIT = [-0.047, 0.052, 0.800]
WEAVER = {"model": "thigh", "parts": ["Hip bone.r", "Femur.r", "Gluteus maximus muscle.r"], "orient": [0, 0, 150],
          "frame": [[-0.1, 0.0, 0.765], [-0.0, 0.1, 0.865]], "chart_frame": [[-0.12, -0.02, 0.76], [0.0, 0.11, 0.92]],
          "clear_parts": ["Hip bone.r", "Sit bone bursa"],
          "moves": [{"parts": ["Hip bone.r", "Femur.r"], "pivot": {"xyz": SIT}, "keys": [[0, 0, 0, 0, 0, 0, 0]],
                     "keys2": jolt_keys([0.4, 1.1, 1.8])}],
          "blobs": [{"name": "Sit bone bursa", "at": {"xyz": SIT, "group": 1}, "size": [0.013, 0.008, 0.009],
                     "kind": "disc", "grow": [0.2, 1.4]}],
          "ghost": ["Gluteus maximus muscle.r"], "ghost_alpha": 0.18,
          "hurt": ["Sit bone bursa"], "pulse": 1.2, "pin": {"xyz": SIT, "group": 1}, "focus": {"xyz": SIT},
          "zoom": 0.55, "chart_t": 1.6}
# Dec 16 review: with the notes at NOTE_AT the clue's box sat right on the swollen bursa (the caption framing puts the
# sit bone, the subject's lowest point, just above the captions), and with the whole hip framed, through a 0.25 muscle,
# it read as nothing. So the shot frames the sit bone (the chart keeps the old box) and the muscle is fainter. The
# camera's push-in moves the bursa up the screen (measured in the preview: x 440-590, y 990-1090 during the clue and
# "Which job?", x 360-602, y 760-1030 after the reveal), so the clue's note sits above-left of where it is then, the
# answer's note right of it, and the yellow label (WEAVER_LABEL, the type's "label_place") above its whole path.
WEAVER = clue_answer(WEAVER, "ISCHIAL BURSA\nover the sit bone", "HOURS ON\nA HARD SEAT",
                     pt("Hip bone.r", [0.695, 0.633, 0.0]), place=[330, 820], answer_place=[754, 880])
WEAVER_LABEL = [[600, 720], -1]  # the elbow; the name runs left of it, about x 123-594 and y 650-718
# 4. tailor's bunion: the bump at the fifth metatarsal's head, on the outer edge of the foot
FOOT = [p for p in old("ankle", "rolled")["parts"] if p not in ("Tibia.r", "Fibula.r")]
M5 = [-0.1395, -0.053, 0.0179]
TAILOR = {"model": "leg", "parts": FOOT, "orient": [0, 0, 70], "frame": [[-0.15, -0.12, 0.0], [-0.06, 0.0, 0.06]],
          "moves": [{"parts": FOOT, "pivot": {"xyz": M5}, "keys": [[0, 0, 0, 0, 0, 0, 0]],
                     "keys2": jolt_keys([0.4, 1.1, 1.8], d=(0.003, 0, 0))}],
          "blobs": [{"name": "Little toe bump", "at": {"xyz": M5, "group": 1}, "size": [0.005, 0.009, 0.007],
                     "kind": "disc", "grow": [0.2, 1.4]}],
          "lit": ["Fifth metatarsal bone.r"], "hurt": ["Little toe bump"], "pulse": 1.2,
          "pin": {"xyz": M5, "group": 1}, "focus": {"xyz": M5}, "zoom": 0.45, "chart_t": 1.6}
TAILOR = clue_answer(TAILOR, "5TH METATARSAL HEAD\nouter edge of the foot", "SITTING\nCROSS-LEGGED",
                     pt("Fifth metatarsal bone.r", [0.0, 0.09, 0.26]))
# 5. student's elbow: the bursa over the olecranon, the elbow bent as on a desk, pressed from below at the reveal
ARM = ["Humerus.r", "Ulna.r", "Radius.r"]
HAND = ["Capitate bone.r", "Hamate bone.r", "Lunate bone.r", "Pisiform bone.r", "Scaphoid bone.r", "Trapezium bone.r",
        "Trapezoid bone.r", "Triquetrum bone.r"] + [f"{o} metacarpal bone.r" for o in ("First", "Second", "Third", "Fourth", "Fifth")]
ELBOW_AXIS = {"xyz": [-0.216, 0.034, 1.097]}
OLE = [-0.2138, 0.0632, 1.094]  # just behind the ulna's back surface (0.0604 at z 1.0966), so the bursa touches it
FOREARM = ["Ulna.r", "Radius.r"] + HAND
STUDENT = {"model": "forearm", "parts": ARM + HAND, "orient": [0, 0, 90],
           "frame": [[-0.28, -0.2, 0.98], [-0.15, 0.09, 1.25]],
           "moves": [{"parts": FOREARM, "pivot": ELBOW_AXIS, "keys": [[0, -90, 0, 0, 0, 0, 0]],
                      "keys2": jolt_keys([0.4, 1.1, 1.8], d=(0, 0, 0.003), base=(-90, 0, 0))},
                     {"parts": ["Humerus.r"], "pivot": ELBOW_AXIS, "keys": [[0, 0, 0, 0, 0, 0, 0]],
                      "keys2": jolt_keys([0.4, 1.1, 1.8], d=(0, 0, 0.003))}],
           "blobs": [{"name": "Elbow bursa", "at": {"xyz": OLE, "group": 1}, "size": [0.013, 0.007, 0.016],
                      "kind": "disc", "grow": [0.2, 1.4]}],
           "hurt": ["Elbow bursa"], "pulse": 1.2, "pin": {"xyz": OLE, "group": 1}, "focus": {"xyz": OLE},
           "zoom": 0.5, "chart_t": 1.6}
STUDENT = clue_answer(STUDENT, "OLECRANON BURSA\nover the elbow's tip", "LEANING ON A DESK",
                      pt("Ulna.r", [0.5, 1.0, 1.0]))

SEND112 = "Send this to the study partner who always leans on the desk 📚"
JOB = ("guess_job", {
    "id": "fmt-types-112", "scene": "parts", "experiment": EXPERIMENT, "sports": False,
    "for": "A&P, nursing, PT and pre-med students (and anyone who kneels or leans on their elbows a lot): each round is "
           "a guessing game about a bursa, a small fluid cushion, named after a job, shown swelling on the 3D body. "
           "The last one is the student's elbow, so they send it to the study partner who always leans on the desk, "
           "and the closing chart is a screenshot of all five bursae.",
    "title": "Guess the job from the swelling: 5 rounds",
    "question": "How many did you get? Comment your score.",
    "hook": "Guess the job from the swelling. Five rounds.",
    "hook_title": "GUESS THE JOB",
    "intro": "5 swellings, 5 jobs.", "skip_intro": True,
    "flash": ["maid", "clergy", "weaver", "tailor"], "flash_mystery": ["maid", "clergy", "weaver", "tailor"],
    "types": [
        guess("maid", "FRONT OF KNEECAP", "HOUSEMAID'S KNEE", ["Housemaid's", "knee, over kneecap"], "thud",
              [f"Front of the kneecap. A {BURSA}, a small fluid cushion, has swollen.",
               "Which job?",
               "Housemaid's knee. Kneeling to scrub floors",
               "presses it between kneecap and floor."], MAID),
        guess("clergy", "BELOW KNEECAP", "CLERGYMAN'S KNEE", ["Clergyman's", "knee, below kneecap"], "none",
              [f"Below the kneecap. A different {BURSA} swells.",
               "Which job?",
               "Clergyman's knee. Kneeling upright to pray",
               "puts the pressure lower, below the kneecap."], CLERGY),
        guess("weaver", "SIT BONE", "WEAVER'S BOTTOM", ["Weaver's", "bottom, sit bone"], "none",
              [f"Sit bone. The {BURSA} over it is swollen.",
               "Which job?",
               "Weaver's bottom. Sitting for hours on hard seats",
               "presses it against the bone."], WEAVER, label_place=WEAVER_LABEL),
        guess("tailor", "LITTLE TOE BUMP", "TAILOR'S BUNION", ["Tailor's bunion", "5th metatarsal head"], "none",
              ["Little toe bump. The fifth foot bone's head juts out, and can swell.",
               "Which job?",
               "Tailor's bunion. The name comes from tailors",
               "who sat cross-legged, the outer edge of each foot on the floor."], TAILOR),
        guess("student", "POINT OF ELBOW", "STUDENT'S ELBOW", ["Student's elbow", "point of the elbow"], "none",
              [f"Point of the elbow. The {BURSA} over its tip has swollen.",
               "Last one. Which job?",
               "Student's elbow. Leaning on your elbows at a desk",
               "presses it against the bone. Sound familiar?"], STUDENT),
    ],
    "outro": [SEND112.rsplit(" ", 1)[0] + "."],  # Dec 17 review: one closing line (the caption keeps the rest)
    "grid_title": "GUESS THE JOB",
    "why": "A bursa is a small sac of fluid that lets skin, tendon or muscle glide over bone; pressure or friction "
           "again and again can make it swell (bursitis). Housemaid's knee: prepatellar bursitis, the bursa in front "
           "of the kneecap, from kneeling (housemaids scrubbing floors). Clergyman's knee: superficial "
           "infrapatellar bursitis, the bursa in front of the top of the shin below the kneecap, from kneeling "
           "more upright (as in prayer), so the pressure lands lower, below the kneecap. Weaver's bottom: ischial (ischiogluteal) bursitis, the bursa between the ischial "
           "tuberosity (sit bone) and gluteus maximus, from sitting for hours on hard seats (the name is from weavers). Tailor's "
           "bunion: a bunionette, the head of the fifth metatarsal prominent on the outer edge of the foot, which can "
           "become red and swollen; the name is said to come from tailors who sat cross-legged with the outer edge "
           "of the foot on the floor. Student's elbow: olecranon bursitis, the bursa over the tip of the elbow, from "
           "leaning on the elbows.",
    "hashtags": ["#anatomy", "#anatomyandphysiology", "#nursingstudent", "#premed", "#physicaltherapy"],
    "sources": ["https://patient.info/doctor/orthopaedics/prepatellar-bursitis",
                "https://gpnotebook.com/en-GB/pages/musculoskeletal-medicine/clergymans-knee",
                "https://my.clevelandclinic.org/health/diseases/ischial-bursitis",
                "https://www.foothealthfacts.org/conditions/tailor-s-bunion-(bunionette)",
                "https://www.orthoinfo.org/en/diseases--conditions/elbow-olecranon-bursitis/",
                "https://patient.info/bones-joints-muscles/olecranon-bursitis-students-elbow"],
    "credit": CREDIT, "send": SEND112, "music": "lofi-3",
    "caption_first": "Guess the job from the swelling: 5 rounds, each shown on the 3D body. Comment your score 📚",
    "caption_extra": "Follow for the next one",
    "line_gap": 0.32, "flash_close": True, "caption_clear": True, "value": True, "goal": "study",
    "end_seconds": 1.0})  # Dec 17 review: a 1.5 s end screen (1.0 s after the line + the 0.5 s cover tail)

ITEMS = [SPORT, JOB]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
