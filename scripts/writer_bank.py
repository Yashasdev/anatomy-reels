"""Writes the studio writer's "types" videos into banks/types/ (the daily writer, docs/STUDIO.md). Nov 30, 2026:
fmt-types-31 (Every way you can hurt your foot) and fmt-types-32 (Every way you can hurt your elbow), both in the
ankle winner's mold ("Every way you can hurt your X", fmt-types-10: 84K). Shots reuse blocks that already rendered
well where they can (the Lisfranc and UCL shots of fmt-types-21, the plantar fascia and elbow shots of the Diagnose
cases 09 and 10). Edit this file and rerun it rather than the JSON.

    python scripts/writer_bank.py

fmt-types-33 (Every way you can break your leg) follows fmt-types-19 (break your wrist) in the same mold.

Every item copies what the winners do: something breaking in the first frame (a snap with chips), the big title from
frame 0, a change every 2-3 s, a send line naming a person. Published without hold once the queue's checks pass.
"""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "banks" / "types"
CREDIT = "3D model: Z-Anatomy / BodyParts3D (CC BY-SA 4.0)"
TEAR, TEARS = "[tear](tˈɛɹ)", "[tears](tˈɛɹz)"
DIAGNOSE = {q["id"]: q for q in json.loads((ROOT / "banks" / "diagnose" / "studio.json").read_text())}


def old(file: str, name: str) -> dict:
    """A type's show block from an earlier video, as it rendered there."""
    q = json.loads((BANK / f"{file}.json").read_text())[0]
    return copy.deepcopy(next(t["show"] for t in q["types"] if t["name"] == name))


def case_shot(id_: str, shot: str, **extra) -> dict:
    """A Diagnose case's shot, as it rendered there, plus what a type needs (a red turn at the event, a chart t)."""
    s = copy.deepcopy(DIAGNOSE[id_]["shows"][shot])
    return {**s, "chart_t": 1.0, **extra}


def pt(part, at, **kw):
    return {"part": part, "at": at, **kw}


def jolts(times, drop=0.0035):
    """Keys for a short downward jolt at each time (an impact), as fmt-types-15 does."""
    keys = [[0, 0, 0, 0, 0, 0, 0]]
    for t in times:
        keys += [[t - 0.05, 0, 0, 0, 0, 0, 0], [t, 0, 0, 0, 0, 0, -drop], [t + 0.14, 0, 0, 0, 0, 0, 0]]
    return keys


def jagged(at, normal, gap=0.004, chips=22, amp=0.0024, seed=4, delay=0.05):
    """A break drawn the way the fracture video breaks its femur (types_scene.py's breaks block)."""
    return {"at": at, "normal": normal, "jagged": amp, "seed": seed, "gap": gap, "delay": delay, "chips": chips}


def ty(name, label, chart, sound, lines, show):
    return {"name": name, "label": label, "chart": chart, "sound": sound, "lines": lines, "show": show}


def every(id_, file, part, hook2, types, flash, outro, send, why, sources, tags, music, who, verb="hurt"):
    title = f"Every way you can {verb} your {part}"
    return file, {
        "id": id_, "scene": "parts", "for": who,
        "title": f"{title}: the {len(types)} big ones",
        "question": f"{len(types)} ways people {verb} their {part}. Which one have you had?",
        "hook": f"{title}. {hook2}", "hook_title": title.upper(),
        "intro": f"Here are the {len(types)} big ones.",
        "flash": flash, "flash_seconds": 2.0, "flash_close": True, "flash_hit": "snap",
        "types": types, "outro": outro + [send.rsplit(" ", 1)[0] + "."],
        "grid_title": f"WAYS TO {verb.upper()} YOUR {part.upper()}",
        "why": why, "hashtags": tags, "sources": sources, "credit": CREDIT, "send": send, "music": music}


# --- the foot (model "leg": the foot bones; "foot" for the plantar fascia) ---------------------------------------
LEG = old("ankle", "rolled")["parts"]
FOOT = [p for p in LEG if p not in ("Tibia.r", "Fibula.r")]
TOE5 = "Proximal phalanx of fifth finger of foot.r"
TOE1 = ["Proximal phalanx of first finger of foot.r", "Distal phalanx of first finger of foot.r"]
MT1, MT5 = "First metatarsal bone.r", "Fifth metatarsal bone.r"

TOE = {"model": "leg", "parts": FOOT, "orient": [35, 0, 45], "frame": [[-0.155, -0.12, 0.0], [-0.06, -0.01, 0.06]],
       "moves": [{"parts": FOOT, "pivot": pt("Calcaneus.r", [0.5, 0.5, 0.5], snap=False), "keys": jolts([0.1], 0.003)}],
       "tears": [{"part": TOE5, **jagged(pt(TOE5, [0.5, 0.5, 0.5]), [0.3, 1, 0], 0.0015, 10, 0.0008, 3)}],
       "impacts": [0.1], "lit": [TOE5], "hurt": [TOE5], "pin": pt(TOE5, [0.3, 0.5, 0.9]),
       "focus": pt(TOE5, [0.5, 0.5, 0.5]), "zoom": 0.32, "chart_t": 1.0}

TURF = {"model": "leg", "parts": FOOT, "orient": [0, 0, -80], "frame": [[-0.1, -0.14, 0.0], [-0.04, -0.03, 0.07]],
        "moves": [{"parts": TOE1, "pivot": {"xyz": [-0.073, -0.082, 0.022]},
                   "keys": [[0, 0, 0, 0], [0.15, -50, 0, 0], [1.3, -50, 0, 0], [2.3, -12, 0, 0]]}],
        "bands": [{"name": "Plantar plate", "from": pt(MT1, [0.5, 0.03, 0.08]), "to": pt(TOE1[0], [0.5, 0.92, 0.08]),
                   "width": 0.012, "thick": 0.003}],
        "tears": [{"part": "Plantar plate", "at": pt("Plantar plate", [0.5, 0.5, 0.5]), "normal": [0, 1, 0],
                   "groups": [0, 1], "gap": 0.002, "delay": 0.15}],
        "lit": ["Plantar plate"] + TOE1, "hurt": ["Plantar plate"], "pin": pt("Plantar plate", [0.5, 0.5, 0.5]),
        "focus": {"xyz": [-0.073, -0.085, 0.02]}, "zoom": 0.4, "chart_t": 1.0}

JONES = {"model": "leg", "parts": FOOT, "orient": [0, 0, 75], "frame": [[-0.15, -0.09, 0.0], [-0.05, 0.06, 0.07]],
         "tears": [{"part": MT5, **jagged(pt(MT5, [0.4, 0.72, 0.5]), [0.35, 1, 0.1], 0.0018, 14, 0.0012, 5)}],
         "lit": [MT5], "hurt": [MT5], "pin": pt(MT5, [0.2, 0.72, 0.7]), "zoom": 0.4, "chart_t": 1.0}

HEEL = {"model": "leg", "parts": FOOT, "orient": [0, 0, 80], "frame": [[-0.13, -0.03, 0.0], [-0.04, 0.1, 0.1]],
        "moves": [{"parts": FOOT, "pivot": pt("Calcaneus.r", [0.5, 0.5, 0.5], snap=False), "keys": jolts([0.1], 0.006)}],
        "tears": [{"part": "Calcaneus.r", **jagged(pt("Calcaneus.r", [0.5, 0.55, 0.55]), [0, 0.6, 0.8], 0.003, 22,
                                                   0.002, 6)}],
        "impacts": [0.1], "lit": ["Calcaneus.r"], "hurt": ["Calcaneus.r"], "pin": pt("Calcaneus.r", [0.0, 0.6, 0.6]),
        "zoom": 0.45, "chart_t": 1.0}

PF = "Plantar aponeurosis ligament.r"
FASCIA = case_shot("fmt-diagnose-10", "answer", hurt=[PF], pulse=1.2)

LISFRANC = old("top_season", "lisfranc")

# --- the elbow (model "forearm": the arm bones and the hand; "elbow" for the forearm muscles) --------------------
ARM_FRAME = [[-0.31, -0.08, 0.98], [-0.16, 0.07, 1.22]]  # the UCL shot's framing (fmt-types-14)
RADIAL = {"model": "forearm", "orient": [0, 0, 70], "frame": ARM_FRAME,
          "tears": [{"part": "Radius.r", **jagged(pt("Radius.r", [0.5, 0.5, 0.94]), [0, 0.2, 1], 0.003, 16, 0.0015, 7)}],
          "lit": ["Radius.r"], "hurt": ["Radius.r"], "pin": pt("Radius.r", [0.0, 0.5, 0.94]),
          "focus": pt("Radius.r", [0.5, 0.5, 0.94]), "zoom": 0.42, "chart_t": 1.0}

FOREARM = old("common", "wrist")["parts"]  # the radius, ulna and the whole hand
FUNNY = {"model": "forearm", "orient": [0, 0, -130], "frame": ARM_FRAME,
         "moves": [{"parts": FOREARM + ["Humerus.r"], "pivot": pt("Ulna.r", [0.5, 0.5, 0.9], snap=False),
                    "keys": jolts([0.1], 0.003)}],
         "bands": [{"name": "Ulnar nerve", "from": pt("Humerus.r", [0.9, 0.9, 0.18]), "to": pt("Ulna.r", [0.95, 0.85, 0.72]),
                    "width": 0.006, "thick": 0.004}],
         "impacts": [0.1], "lit": ["Ulnar nerve"], "hurt": ["Ulnar nerve"], "pulse": 1.0,
         "pin": pt("Ulnar nerve", [0.5, 0.5, 0.5]), "zoom": 0.45, "chart_t": 1.0}

TENNIS = case_shot("fmt-diagnose-09", "answer", hurt=["Extensor carpi radialis brevis muscle.r"], pulse=1.2)
GOLFER = case_shot("fmt-diagnose-09", "trap", lit=["Flexor carpi radialis muscle.r"], pulse=1.2)

PULLED = {"model": "forearm", "orient": [0, 0, 70], "frame": ARM_FRAME,
          "moves": [{"parts": ["Radius.r"], "pivot": pt("Radius.r", [0.5, 0.5, 0.95], snap=False),
                     "keys": [[0, 0, 0, 0], [0.15, 0, 0, 0, 0, 0, -0.004], [1.6, 0, 0, 0, 0, 0, -0.004],
                              [2.6, 0, 0, 0, 0, 0, -0.0025]]}],
          "lit": ["Radius.r"], "hurt": ["Radius.r"], "pin": pt("Radius.r", [0.0, 0.5, 0.97]),
          "focus": pt("Radius.r", [0.5, 0.5, 0.95]), "zoom": 0.42, "chart_t": 1.0}

UCL = old("top_season", "ucl")

# --- the leg (model "thigh" for the femur and hip, "knee" for the kneecap, "leg" for the shin and ankle) -----------
FEMUR = old("top_painful", "femur")  # #1 of the painful-bones ranking (fmt-types-20)
HIP = old("common", "hip")  # fmt-types-06
KNEECAP = old("hurt_knee", "broken")  # fmt-types-17
ANKLE = old("ankle", "broken")  # fmt-types-10
STRESS = old("follower", "tibia")  # fmt-types-15: cracks build up, then it gives
SHIN = old("follower", "tibia")["parts"]  # the tibia, fibula and talus
TIBIA = {"model": "leg", "parts": SHIN, "orient": [0, 0, 30],
         "moves": [{"parts": SHIN, "pivot": pt("Tibia.r", [0.5, 0.5, 0.5], snap=False), "keys": jolts([0.1], 0.004)}],
         "tears": [{"part": "Tibia.r", **jagged(pt("Tibia.r", [0.5, 0.5, 0.45]), [0.2, 0.3, 1], 0.005, 24, 0.0024, 9)},
                   {"part": "Fibula.r", **jagged(pt("Fibula.r", [0.5, 0.5, 0.4]), [-0.2, 0.2, 1], 0.003, 12, 0.0016, 10,
                                                 0.2)}],
         "impacts": [0.1], "lit": ["Tibia.r", "Fibula.r"], "hurt": ["Tibia.r", "Fibula.r"],
         "pin": pt("Tibia.r", [0.5, 0.0, 0.45]), "zoom": 0.45, "chart_t": 1.0}

ITEMS = [
    every("fmt-types-31", "hurt_foot", "foot", "One of them happens in the dark.", [
        ty("toe", "BROKEN TOE", ["Broken toe", "stub it hard"], "snap",
           ["Broken toe. Stub your little toe hard on the bed in the dark,",
            "and the small bone inside it can crack."], TOE),
        ty("turf", "TURF TOE", ["Turf toe", "bent back too far"], "pop",
           ["Turf toe. Your big toe gets bent back too far,",
            f"and the tissue under its joint stretches or {TEARS}.",
            "It's named for artificial turf, where football players often get it."], TURF),
        ty("jones", "JONES FRACTURE", ["Jones fracture", "slow to heal"], "snap",
           ["Jones fracture. A break near the base of the long bone",
            "on the outside of your foot, behind your little toe.",
            "The blood supply there is poor, so it can be slow to heal."], JONES),
        ty("lisfranc", "MIDFOOT INJURY", ["Lisfranc", "the midfoot"], "pop",
           ["Midfoot injury. Twist or crush the middle of your foot,",
            f"and the ligaments holding its bones together {TEAR}.",
            "It can look like a simple sprain, so it gets missed."], LISFRANC),
        ty("heel", "BROKEN HEEL", ["Broken heel", "a fall from a height"], "snap",
           ["Broken heel. Land on your feet from a height, like a ladder,",
            "and your heel bone can break, often into several pieces."], HEEL),
        ty("fascia", "PLANTAR FASCIITIS", ["Plantar fasciitis", "first steps hurt"], "thud",
           ["[Plantar fasciitis](plˈæntɚ fˌæʃiˈaɪɾɪs). The thick band under your foot gets irritated,",
            "so walking first thing in the morning hurts at the heel."], FASCIA),
    ], ["heel", "toe", "jones", "lisfranc", "turf"],
        ["Can't walk on it, or your foot looks bent wrong? Get it checked.", "Which one have *you* had?"],
        "Send this to the friend who stubs their toe on everything 🦶",
        "Broken toe: most toe fractures come from stubbing the toe hard or dropping something heavy on it (AAOS "
        "OrthoInfo). Turf toe: a sprain of the main joint of the big toe, when the toe is bent up too far and the "
        "tissues on the underside of the joint (the plantar plate) stretch or tear; it's named for artificial turf, "
        "where American football players often get it (OrthoInfo). Jones fracture: a break of the fifth metatarsal "
        "(the long bone on the outside of the foot that leads to the little toe) near its base, in an area with a "
        "poor blood supply, so it can be slow to heal (OrthoInfo; StatPearls). Lisfranc injury: torn ligaments, "
        "sometimes with fractures, in the midfoot, where the metatarsals meet the tarsal bones; it's often mistaken "
        "for a simple sprain (OrthoInfo). Broken heel (calcaneus fracture): usually from a high-energy injury such "
        "as a fall from a height, like a ladder, or a car crash; most are intra-articular and many are broken into "
        "several pieces (OrthoInfo; StatPearls). Plantar fasciitis: irritation of the plantar fascia, the thick band "
        "of tissue along the bottom of the foot from the heel to the toes; the classic sign is heel pain with the "
        "first steps in the morning (OrthoInfo; StatPearls). Can't walk on it, or the foot looks deformed: get it "
        "checked.",
        ["https://www.orthoinfo.org/en/diseases--conditions/toe-and-forefoot-fractures/",
         "https://www.nhs.uk/conditions/broken-toe/",
         "https://www.orthoinfo.org/en/diseases--conditions/turf-toe/",
         "https://www.orthoinfo.org/en/diseases--conditions/lisfranc-midfoot-injury/",
         "https://www.ncbi.nlm.nih.gov/books/NBK448147/",
         "https://www.orthoinfo.org/en/diseases--conditions/calcaneus-heel-bone-fractures/",
         "https://www.orthoinfo.org/en/diseases--conditions/plantar-fasciitis-and-bone-spurs/",
         "https://www.nhs.uk/conditions/plantar-fasciitis/"],
        ["#footpain", "#brokentoe", "#plantarfasciitis", "#sportsinjury", "#anatomy"], "ambient-3",
        "Anyone who has stubbed a toe in the dark, runs, plays a sport or stands all day: nearly everyone has hurt a "
        "foot. They send it to the friend who stubs their toe on everything (a tease), and the chart is their own "
        "foot history (comment which one)."),
    every("fmt-types-32", "hurt_elbow", "elbow", "One of them isn't even a bone.", [
        ty("radial", "RADIAL HEAD", ["Radial head", "fall on your hand"], "snap",
           ["Radial head fracture. Fall onto an outstretched hand,",
            "and the top of your forearm bone cracks at the elbow.",
            "It's the most common elbow break in adults."], RADIAL),
        ty("funny", "FUNNY BONE", ["Funny bone", "it's a nerve"], "thud",
           ["Funny bone. It's not a bone at all.",
            "It's the ulnar nerve, lying close to the skin on the inside of your elbow.",
            "Hit it, and your ring and little fingers tingle."], FUNNY),
        ty("tennis", "TENNIS ELBOW", ["Tennis elbow", "the outer bump"], "thud",
           ["Tennis elbow. Gripping again and again strains a tendon",
            "where it attaches to the outer bump of your elbow.",
            "Most people who get it don't play tennis."], TENNIS),
        ty("golfer", "GOLFER'S ELBOW", ["Golfer's elbow", "the inner bump"], "thud",
           ["Golfer's elbow. The same kind of strain, but on the inner bump.",
            "That's where the muscles that bend your wrist start."], GOLFER),
        ty("pulled", "PULLED ELBOW", ["Pulled elbow", "toddlers"], "pop",
           ["[Pulled](pʰˈʊld) elbow, in toddlers.", "Lift a little kid by the hand, or swing them by the arms,",
            "and the top of a forearm bone can slip partly out of place.",
            "A doctor can usually put it back in minutes."], PULLED),
        ty("ucl", "TORN UCL", ["Torn UCL", "throwing"], "pop",
           ["Torn [UCL](jˈuː sˈiː ˈɛl). Throw hard again and again,",
            "and the ligament on the inner side of your elbow can give way.",
            "For a baseball pitcher with a full [tear](tˈɛɹ), the usual fix is [Tommy John surgery](tˈɑːmi dʒˈɑːn, sˈɜːdʒɚɹi)."], UCL),
    ], ["radial", "ucl", "pulled", "tennis", "golfer"],
        ["Elbow looks bent wrong, or a toddler won't use their arm? Get it checked.", "Which one have *you* had?"],
        "Send this to the parent who swings their toddler by the arms 💪",
        "Radial head fracture: the radial head is the top of the radius at the elbow; these breaks usually come from "
        "a fall onto an outstretched hand, and they are the most common elbow fractures in adults (StatPearls; AAOS "
        "OrthoInfo). Funny bone: not a bone; it's the ulnar nerve, which runs close to the skin behind the bony bump "
        "on the inside of the elbow (the medial epicondyle); hitting it causes tingling in the ring and little "
        "fingers (OrthoInfo). Tennis elbow (lateral epicondylitis): overuse of the forearm muscles that straighten "
        "the wrist, which irritates their tendon where it attaches to the bony bump on the outside of the elbow (the "
        "lateral epicondyle); most people who get it don't play tennis (OrthoInfo; StatPearls). Golfer's elbow "
        "(medial epicondylitis): the same kind of overuse injury on the inside of the elbow, where the muscles that "
        "bend the wrist attach (the medial epicondyle) (OrthoInfo). Pulled elbow (nursemaid's elbow, radial head "
        "subluxation): common in toddlers; a pull on the hand or arm lets the top of the radius slip partly out of "
        "the ring-shaped annular ligament; a doctor can usually put it back quickly (StatPearls; OrthoInfo). UCL "
        "tear: the ulnar collateral ligament on the inner side of the elbow can be damaged by repeated hard "
        "throwing; rest and rehab come first, and for a full tear in a pitcher who wants to keep pitching, the "
        "usual fix is reconstruction, Tommy John surgery (OrthoInfo). An elbow that looks deformed, or a child who won't use their arm: get it checked.",
        ["https://www.orthoinfo.org/en/diseases--conditions/radial-head-fractures-of-the-elbow/",
         "https://www.statpearls.com/point-of-care/28166",
         "https://www.orthoinfo.org/diseases--conditions/ulnar-nerve-entrapment-at-the-elbow",
         "https://my.clevelandclinic.org/health/body/21664-ulnar-nerve",
         "https://www.orthoinfo.org/en/diseases--conditions/tennis-elbow-lateral-epicondylitis/",
         "https://www.ncbi.nlm.nih.gov/books/NBK431092/",
         "https://www.ncbi.nlm.nih.gov/books/NBK557869/",
         "https://www.orthoinfo.org/en/diseases--conditions/nursemaids-elbow/",
         "https://www.ncbi.nlm.nih.gov/books/NBK430777/",
         "https://www.orthoinfo.org/diseases--conditions/ulnar-collateral-ligament-ucl-injury/"],
        ["#elbowpain", "#tenniselbow", "#funnybone", "#sportsinjury", "#anatomy"], "ambient-5",
        "Lifters, climbers, pitchers, desk workers and parents of toddlers: everyone has hit their funny bone. Parents "
        "send it to the partner or grandparent who swings the toddler by the arms (protect), and everyone else to the "
        "friend with 'tennis elbow' who has never held a racket."),
    every("fmt-types-33", "break_leg", "leg", "One of them needs no fall at all.", [
        ty("femur", "BROKEN FEMUR", ["Femur", "a huge force"], "snap",
           ["Broken thigh bone. Your femur is the strongest bone in your body.",
            "Snapping it usually takes a huge force, like a car crash."], FEMUR),
        ty("hip", "BROKEN HIP", ["Hip", "a fall, older adults"], "snap",
           ["Broken hip. It's really the top of your thigh bone.",
            "In older adults, a simple fall from standing can do it."], HIP),
        ty("kneecap", "BROKEN KNEECAP", ["Kneecap", "a fall onto it"], "snap",
           ["Broken kneecap. Fall hard onto a bent knee,", "and your kneecap can crack, sometimes into pieces."],
           KNEECAP),
        ty("tibia", "BROKEN SHIN", ["Shin bone", "a crash or a tackle"], "snap",
           ["Broken shin bone. A car crash, a ski fall or a hard tackle can snap your tibia,",
            "and the thin bone beside it often breaks too."], TIBIA),
        ty("ankle", "BROKEN ANKLE", ["Ankle", "end of the fibula"], "snap",
           ["Broken ankle. Most breaks are the end of your fibula,",
            "the bump on the outside: the lateral malleolus."], ANKLE),
        ty("stress", "STRESS FRACTURE", ["Stress fracture", "too much, too fast"], "thud",
           ["Stress fracture. No fall at all.", "Run too much, too fast, and tiny cracks build up in your shin bone",
            "until it hurts more and more, even when you walk."], STRESS),
    ], ["femur", "tibia", "kneecap", "ankle"],
        ["Can't stand on it, or your leg looks bent wrong? Get it checked right away.", "Which one have *you* had?"],
        "Send this to the friend who jumps off everything 🦵",
        "Femur: the thigh bone, the longest and strongest bone in the body; a break of its shaft usually takes a "
        "high-energy force such as a car or motorcycle crash (AAOS OrthoInfo). Hip fracture: a break of the upper "
        "part of the femur, just below the hip joint; in older adults most come from a fall, often from standing "
        "height (OrthoInfo; StatPearls). Kneecap (patella) fracture: usually from a fall directly onto the knee or a "
        "blow to it; it can break into two or more pieces (OrthoInfo). Tibia (shinbone) shaft fracture: causes "
        "include car and motorcycle crashes, falls and sports such "
        "as skiing and football, and the fibula, the thinner bone beside it, is often broken too (OrthoInfo). Ankle "
        "fracture: the most common is a break of the lateral malleolus, the lower end of the fibula, the bump on "
        "the outside of the ankle (OrthoInfo; StatPearls). Stress fracture: small cracks from repeated force rather "
        "than a single injury, often from increasing running or training too fast; the tibia is one of the most "
        "common sites, and the pain builds with activity (OrthoInfo; StatPearls). A leg that looks deformed, or one "
        "you can't stand on: get it checked right away.",
        ["https://www.orthoinfo.org/en/diseases--conditions/femur-shaft-fractures-broken-thighbone/",
         "https://www.orthoinfo.org/en/diseases--conditions/hip-fractures/",
         "https://www.ncbi.nlm.nih.gov/books/NBK557514/",
         "https://www.orthoinfo.org/en/diseases--conditions/patellar-kneecap-fractures/",
         "https://www.orthoinfo.org/en/diseases--conditions/tibial-shaft-fractures/",
         "https://www.orthoinfo.org/en/diseases--conditions/ankle-fractures-broken-ankle/",
         "https://www.orthoinfo.org/en/diseases--conditions/stress-fractures/",
         "https://www.ncbi.nlm.nih.gov/books/NBK554538/"],
        ["#brokenleg", "#fracture", "#anatomy", "#sportsinjury", "#xray"], "ambient-2",
        "Skiers, snowboarders, football and soccer players, runners, and anyone with an older parent: everyone knows "
        "someone who has broken a leg. They send it to the friend who jumps off everything (a tease, and a warning), "
        "and comment which one they've had.", verb="break"),
]

if __name__ == "__main__":
    for file, q in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {q['id']} {q['title']}")
