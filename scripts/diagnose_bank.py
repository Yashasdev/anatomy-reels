"""Writes banks/diagnose/studio.json (the gray-studio "Diagnose this" cases, fmt-diagnose-09 on). The shows repeat
long part lists, so they're assembled here; edit this file and rerun it rather than the JSON.

    python scripts/diagnose_bank.py
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PARTS = json.loads((ROOT / "assets" / "models" / "parts.json").read_text())
CREDIT = "3D model: Z-Anatomy / BodyParts3D (CC BY-SA 4.0)"


def show(model, **kw):
    return {"model": model, **kw}


def pt(part, at, **kw):
    return {"part": part, "at": at, **kw}


def pain(at, size=0.011):
    """The pulsing red spot where it hurts (the case shot): grows in, then throbs."""
    return {"blobs": [{"name": "pain", "at": at, "size": [size] * 3, "kind": "disc", "grow": [0.0, 0.25]}],
            "hurt": ["pain"], "pulse": 1.4}


# --- 09: tennis elbow in someone who has never played tennis -------------------------------------------------------
ECRB, ECRL = "Extensor carpi radialis brevis muscle.r", "Extensor carpi radialis longus muscle.r"
FCR, BR = "Flexor carpi radialis muscle.r", "Brachioradialis muscle.r"
ELBOW_FRAME = [[-0.30, -0.04, 0.96], [-0.14, 0.07, 1.26]]
ELBOW_WIDE = [[-0.31, -0.05, 0.84], [-0.13, 0.08, 1.34]]  # the hook: the whole elbow, the joint in sight
LATERAL = pt(ECRB, [0.2, 0.6, 1.0])  # its origin, on the lateral epicondyle
MEDIAL = pt(FCR, [0.9, 0.5, 1.0])  # its origin, on the medial epicondyle
tennis = {
    "id": "fmt-diagnose-09",
    "subtitle": "Tennis elbow, no tennis",
    "for": "Anyone who lifts, types, paints or carries kids; they send it to the friend who says they have tennis "
           "elbow but has never held a racket (a tease, and a real answer for that friend).",
    "hook_title": "ELBOW PAIN EVERY TIME YOU LIFT A MUG",
    "lines": {
        "case": ["It hurts on the outside of your elbow every time you lift a mug.", "And you've never played tennis."],
        "ask": ["Which muscle's tendon is it?", "Comment your answer."],
        "reveal": ["It's C, the extensor [carpi](kˈɑːɹpaɪ) [radialis](ɹˌeɪdiˈælɪs) brevis.",
                   "Its tendon starts on the outer elbow bump, and every grip tugs on it."],
        "trap": ["Flexor [carpi](kˈɑːɹpaɪ) [radialis](ɹˌeɪdiˈælɪs) is the trap.", "That one starts on the inside bump: golfer's elbow."],
        "send": ["Send this to the friend with tennis elbow who's never held a racket."],
    },
    "question": "Which muscle's tendon is it?",
    "choices": ["Brachioradialis", "Biceps brachii", "Extensor carpi radialis brevis", "Flexor carpi radialis"],
    "answer": "C", "trap": "D",
    "symptom_label": "OUTSIDE OF ELBOW",
    "answer_label": "EXTENSOR CARPI RADIALIS BREVIS",
    "trap_label": "TRAP: FLEXOR CARPI RADIALIS",
    "shows": {
        "case": show("elbow", orient=[0, 0, 75], frame=ELBOW_WIDE, pin={"part": "pain", "at": [0.5, 0.5, 0.5]},
                     focus=LATERAL, zoom=0.95, **pain(LATERAL, 0.008)),
        "question": show("elbow", orient=[0, 0, 40], frame=ELBOW_WIDE, pin=LATERAL, zoom=0.9),
        "answer": show("elbow", orient=[0, 0, 90], frame=ELBOW_FRAME, lit=[ECRB], ghost=[ECRL, BR, FCR], pin=LATERAL,
                       zoom=0.62),
        "trap": show("elbow", orient=[0, 0, -90], frame=ELBOW_FRAME, hurt=[FCR], ghost=[ECRB, ECRL, BR], pin=MEDIAL,
                     zoom=0.62),
        "send": show("elbow", orient=[0, 0, 70], frame=ELBOW_FRAME, lit=[ECRB], ghost=[ECRL, BR, FCR], pin=LATERAL,
                     zoom=0.95),
    },
    "why": "Pain on the outside of the elbow with gripping and lifting is lateral epicondylitis (\"tennis elbow\"): the "
           "tendon of the extensor carpi radialis brevis, where it starts on the lateral epicondyle, is the one most "
           "often involved. Most people who get it don't play tennis; repeated gripping and wrist work cause it. Flexor "
           "carpi radialis (D) is the trap: it starts on the medial epicondyle, the inside bump, and that is medial "
           "epicondylitis (\"golfer's elbow\").",
    "hashtags": ["#tenniselbow", "#anatomy", "#physicaltherapy", "#premed", "#nursingstudent"],
    "sources": ["https://www.ncbi.nlm.nih.gov/books/NBK431092/",
                "https://www.orthoinfo.org/en/diseases--conditions/tennis-elbow-lateral-epicondylitis/",
                "https://www.ncbi.nlm.nih.gov/books/NBK519000/",
                "https://www.hss.edu/condition-list_tennis-elbow.asp"],
    "send": "Send this to the friend with tennis elbow who's never held a racket 🎾",
}

# --- 10: plantar fasciitis, the first steps of the morning ---------------------------------------------------------
FOOT_BONES = [n for n in PARTS["foot"] if n not in ("Plantar aponeurosis ligament.r", "Calcaneal tendon.r")]
PF, ACH = "Plantar aponeurosis ligament.r", "Calcaneal tendon.r"
FOOT_FRAME = [[-0.13, -0.13, -0.02], [-0.03, 0.10, 0.12]]
HEEL = pt("Calcaneus.r", [0.7, 0.8, 0.0])  # under the heel, the medial tubercle side
PF_HEEL = pt(PF, [0.6, 0.85, 0.2])
heel = {
    "id": "fmt-diagnose-10",
    "subtitle": "The first steps hurt",
    "for": "Adults on their feet all day, runners, new parents; they send it to the person who limps to the kettle "
           "every morning (help: it puts a name to their pain).",
    "hook_title": "HEEL PAIN ON YOUR FIRST STEPS OUT OF BED",
    "lines": {
        "case": ["Your first steps out of bed feel like a nail in the bottom of your heel.",
                 "After a few minutes of walking, it eases up."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's A, the plantar [fascia](fˈæʃiə).",
                   "This thick band runs from your heel to your toes, and it's sorest at the heel."],
        "trap": ["The Achilles tendon is the trap.", "It hurts at the back of the heel or just above it, not underneath."],
        "send": ["Send this to the friend who limps to the coffee machine every morning."],
    },
    "question": "Which structure is it?",
    "choices": ["Plantar fascia", "Tibial nerve", "Achilles tendon", "Calcaneus (heel bone)"],
    "answer": "A", "trap": "C",
    "symptom_label": "BOTTOM OF HEEL",
    "answer_label": "PLANTAR FASCIA",
    "trap_label": "TRAP: ACHILLES TENDON",
    "shows": {
        "case": show("foot", parts=FOOT_BONES + [PF], orient=[-35, 0, -70], frame=FOOT_FRAME,
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=HEEL, zoom=0.5, **pain(HEEL, 0.009)),
        "question": show("foot", parts=FOOT_BONES + [PF], orient=[-25, 0, -60], frame=FOOT_FRAME, pin=PF_HEEL, zoom=0.8),
        "answer": show("foot", parts=FOOT_BONES + [PF], orient=[-45, 0, -75], frame=FOOT_FRAME, lit=[PF], pin=PF_HEEL,
                       focus=pt(PF, [0.5, 0.6, 0.0]), zoom=0.55),
        "trap": show("foot", orient=[0, 0, -140], frame=FOOT_FRAME, hurt=[ACH], ghost=[PF], pin=pt(ACH, [0.5, 0.6, 0.25]),
                     zoom=0.62),
        "send": show("foot", parts=FOOT_BONES + [PF], orient=[-40, 0, -70], frame=FOOT_FRAME, lit=[PF], pin=PF_HEEL,
                     zoom=0.85),
    },
    "why": "Stabbing pain under the heel with the first steps after sleep or rest, easing as you walk, is the classic "
           "sign of plantar fasciitis: the plantar fascia is the thick band under the foot from the heel bone to the "
           "toes, and it is sorest where it attaches to the heel. The Achilles tendon (C) is the trap: its pain is at "
           "the back of the heel or along the tendon above it, not underneath.",
    "hashtags": ["#plantarfasciitis", "#heelpain", "#anatomy", "#physicaltherapy", "#nursingstudent"],
    "sources": ["https://www.ncbi.nlm.nih.gov/books/NBK431073/",
                "https://www.orthoinfo.org/en/diseases--conditions/plantar-fasciitis-and-bone-spurs/",
                "https://www.orthoinfo.org/en/diseases--conditions/achilles-tendinitis/"],
    "send": "Send this to the friend who limps to the coffee machine every morning ☕",
}

# --- 11: the sprinter's hamstring ---------------------------------------------------------------------------------
BFL, BFS = "Long head of biceps femoris muscle.r", "Short head of biceps femoris muscle.r"
ST, SM = "Semitendinosus muscle.r", "Semimembranosus muscle.r"
THIGH_FRAME = [[-0.16, -0.06, 0.40], [0.0, 0.10, 0.92]]
BACK_OF_THIGH = {"xyz": [-0.075, 0.085, 0.63]}
OTHER_MUSCLES = lambda keep: [n for n in PARTS["hamstring"] if "muscle" in n and n != keep]  # noqa: E731
hamstring = {
    "id": "fmt-diagnose-11",
    "subtitle": "The sprint that ends it",
    "for": "Anyone who plays a sport or runs; they send it to the friend who still sprints like they're 17 (a tease "
           "with a real warning in it).",
    "hook_title": "SHARP PAIN MID-SPRINT",
    "lines": {
        "case": ["Mid-sprint, a runner feels a sharp pain in the back of the thigh.",
                 "Everyone says hamstring. But which one?"],
        "ask": ["Which muscle did they most likely strain?", "Comment your answer."],
        "reveal": ["It's D, the biceps femoris, long head.",
                   "It's the one sprinters strain most, as the leg swings forward."],
        "trap": ["[Semitendinosus](sˌɛmitˌɛndɪnˈoʊsəs) is the trap.", "It's an inner hamstring, and it's strained much less often."],
        "send": ["Send this to your friend who still sprints like they're seventeen."],
    },
    "question": "Which muscle did they most likely strain?",
    "choices": ["Semitendinosus", "Rectus femoris", "Gastrocnemius", "Biceps femoris"],
    "answer": "D", "trap": "A",
    "symptom_label": "BACK OF THIGH",
    "answer_label": "BICEPS FEMORIS (LONG HEAD)",
    "trap_label": "TRAP: SEMITENDINOSUS",
    "shows": {
        "case": show("hamstring", orient=[0, 0, 180], frame=THIGH_FRAME, pin={"part": "pain", "at": [0.5, 0.5, 0.5]},
                     focus=BACK_OF_THIGH, zoom=0.85, **pain(BACK_OF_THIGH, 0.012)),
        "question": show("hamstring", orient=[0, 0, 155], frame=THIGH_FRAME, pin=pt(BFL, [0.5, 1.0, 0.6]), zoom=0.9),
        "answer": show("hamstring", orient=[0, 0, 200], frame=THIGH_FRAME, lit=[BFL], ghost=OTHER_MUSCLES(BFL),
                       pin=pt(BFL, [0.5, 1.0, 0.6]), zoom=0.62),
        "trap": show("hamstring", orient=[0, 0, 160], frame=THIGH_FRAME, hurt=[ST], ghost=OTHER_MUSCLES(ST),
                     pin=pt(ST, [0.5, 1.0, 0.6]), zoom=0.62),
        "send": show("hamstring", orient=[0, 0, 190], frame=THIGH_FRAME, lit=[BFL], ghost=OTHER_MUSCLES(BFL),
                     pin=pt(BFL, [0.5, 1.0, 0.6]), zoom=0.95),
    },
    "why": "A sudden sharp pain in the back of the thigh while sprinting is a hamstring strain, and the long head of the "
           "biceps femoris (on the outer side of the back of the thigh) is the hamstring most often strained in "
           "sprinting, typically as the leg swings forward late in the stride. Semitendinosus (A) is the trap: it's a "
           "hamstring too, one of the two inner hamstrings, but it's involved much less often.",
    "hashtags": ["#hamstring", "#sportsinjury", "#anatomy", "#physicaltherapy", "#premed"],
    "sources": ["https://www.ncbi.nlm.nih.gov/books/NBK558936/",
                "https://www.orthoinfo.org/en/diseases--conditions/hamstring-muscle-injuries/",
                "https://www.ncbi.nlm.nih.gov/books/NBK546688/"],
    "send": "Send this to your friend who still sprints like they're 17 🏃",
}

# --- 12: looking down at a phone ------------------------------------------------------------------------------------
TRAP_M, SUPRA = "Upper trapezius muscle.r", "Supraspinatus muscle.r"
TRAPEZIUS = [TRAP_M, "Middle trapezius muscle.r", "Lower trapezius muscle.r"]
HEAD = [n for n in PARTS["neck"] if not n.endswith(".r") and not n.startswith(("Vertebra", "Atlas", "Axis", "Manubrium"))]
HEAD += [n for n in PARTS["neck"] if n.endswith(".r") and n.split(".")[0] in {
    "Lacrimal bone", "Maxilla", "Nasal bone", "Palatine bone", "Parietal bone", "Temporal bone", "Zygomatic bone",
    "Inferior nasal concha bone"}]
NECK_FRAME = [[-0.24, -0.10, 1.22], [0.08, 0.14, 1.72]]
NOD = [{"parts": HEAD + ["Atlas (C1)", "Axis (C2)", "Vertebra C3"],
        "pivot": pt("Vertebra C5", [0.5, 0.5, 0.5], snap=False),
        "keys": [[0, 0, 0, 0], [0.8, 32, 0, 0], [60, 32, 0, 0]]}]
SPAN = [{"part": TRAP_M, "from": pt("Occipital bone", [0.35, 0.85, 0.15]), "to": pt("Clavicle.r", [0.15, 0.6, 0.5])}]
NECK_PIN = pt(TRAP_M, [0.4, 0.9, 0.5])
phone = {
    "id": "fmt-diagnose-12",
    "subtitle": "Phone neck",
    "for": "Everyone with a phone; they send it to the friend who's always looking down at theirs ('this is you').",
    "hook_title": "NECK ACHE AFTER HOURS ON YOUR PHONE",
    "lines": {
        "case": ["Hours of looking down at your phone.", "Now the side of your neck and the top of your shoulder ache."],
        "ask": ["Which muscle is most likely overworked?", "Comment your answer."],
        "reveal": ["It's B, the upper trapezius.",
                   "It runs from your skull to your shoulder, and helps hold your head as it tips."],
        "trap": ["[Supraspinatus](sˌuːpɹəspaɪnˈeɪtəs) is the trap.", "It's a rotator cuff muscle.",
                 "It hurts on the outer shoulder when you lift your arm."],
        "send": ["Send this to the friend reading this with their head tipped down."],
    },
    "question": "Which muscle is most likely overworked?",
    "choices": ["Deltoid", "Upper trapezius", "Supraspinatus", "Pectoralis major"],
    "answer": "B", "trap": "C",
    "symptom_label": "ACHES HERE",
    "answer_label": "UPPER TRAPEZIUS",
    "trap_label": "TRAP: SUPRASPINATUS",
    "shows": {
        "case": show("neck", orient=[0, 0, 140], frame=NECK_FRAME, moves=NOD, spans=SPAN,
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=NECK_PIN, zoom=0.7, **pain(NECK_PIN, 0.013)),
        "question": show("neck", orient=[0, 0, 150], frame=NECK_FRAME, moves=NOD, spans=SPAN, pin=NECK_PIN, zoom=0.92),
        "answer": show("neck", orient=[0, 0, 145], frame=NECK_FRAME, moves=NOD, spans=SPAN, lit=[TRAP_M], pin=NECK_PIN,
                       zoom=0.7),
        "trap": show("neck", orient=[20, 0, 160], frame=NECK_FRAME, moves=NOD, spans=SPAN, hurt=[SUPRA],
                     ghost=TRAPEZIUS + [n for n in PARTS["neck"] if "deltoid" in n] + ["Clavicle.r"],
                     pin=pt(SUPRA, [0.4, 0.6, 1.0]), focus=pt(SUPRA, [0.5, 0.5, 1.0]), zoom=0.45),
        "send": show("neck", orient=[0, 0, 145], frame=NECK_FRAME, moves=NOD, spans=SPAN, lit=[TRAP_M], pin=NECK_PIN,
                     zoom=0.95),
    },
    "why": "Hours of looking down at a phone tip the head forward, and the muscles at the back of the neck work harder "
           "to hold it; an aching side of the neck and top of the shoulder points to the upper trapezius, which runs "
           "from the base of the skull and the neck to the collarbone and shoulder blade (the levator scapulae often "
           "joins in). Supraspinatus (C) is the trap: it's part of the rotator cuff, and its pain is usually felt on "
           "the outside of the shoulder and upper arm, worse when lifting the arm, not up the neck.",
    "hashtags": ["#textneck", "#neckpain", "#anatomy", "#physicaltherapy", "#posture"],
    "sources": ["https://www.ncbi.nlm.nih.gov/books/NBK518994/",
                "https://www.ncbi.nlm.nih.gov/books/NBK551702/",
                "https://www.orthoinfo.org/en/diseases--conditions/rotator-cuff-tears/"],
    "send": "Send this to the friend reading this with their head tipped down 📱",
}

# --- 13: the new parent's wrist (De Quervain's), carpal tunnel the trap -------------------------------------------
WRIST_PARTS = PARTS["forearm"]
WRIST_FRAME = [[-0.33, -0.06, 0.76], [-0.22, 0.06, 1.0]]
APL, EPB, MEDIAN = "Thumb tendon (abductor pollicis longus)", "Thumb tendon (extensor pollicis brevis)", "Median nerve"
THUMB_TENDONS = [  # the first dorsal compartment: past the radial styloid to the thumb's metacarpal and first phalanx
    {"name": APL, "from": {"xyz": [-0.294, 0.0, 0.94]}, "to": pt("First metacarpal bone.r", [0.7, 0.5, 0.95]),
     "width": 0.005, "thick": 0.003},
    {"name": EPB, "from": {"xyz": [-0.293, 0.009, 0.94]}, "to": pt("Proximal phalanx of first finger of hand.r", [0.5, 0.6, 0.9]),
     "width": 0.004, "thick": 0.003}]
NERVE = [{"name": MEDIAN, "from": {"xyz": [-0.262, -0.033, 0.97]}, "to": {"xyz": [-0.268, -0.037, 0.815]},
          "width": 0.006, "thick": 0.004}]
STYLOID = {"xyz": [-0.293, 0.004, 0.872]}  # the thumb-side bump of the wrist, where the two tendons rub
TENDON_PIN = pt(APL, [0.5, 0.5, 0.5])
wrist = {
    "id": "fmt-diagnose-13",
    "subtitle": "The new parent's wrist",
    "for": "New parents (and anyone who lifts, texts or games with the thumb spread); they send it to the new mom or "
           "dad who keeps rubbing their wrist after lifting the baby (help: it puts a name to the pain, and it can be "
           "treated).",
    "hook_title": "WRIST PAIN EVERY TIME YOU LIFT THE BABY",
    "lines": {
        "case": ["You lift your new baby all day.",
                 "Now the thumb side of your wrist hurts every time you pick them up."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's A, the thumb tendons.",
                   "Two tendons that move your thumb run along this edge of the wrist,",
                   "and lifting with your thumb spread wide irritates them."],
        "trap": ["Carpal tunnel is the trap.", "It squeezes a nerve in the middle of your wrist,",
                 "and makes your fingers numb and tingly, often at night."],
        "send": ["Send this to the new parent who's lifting the baby all day."],
    },
    "question": "Which structure is it?",
    "choices": ["Thumb tendons", "Carpal tunnel", "Scaphoid", "Ulnar nerve"],
    "answer": "A", "trap": "B",
    "symptom_label": "THUMB SIDE OF WRIST",
    "answer_label": "THUMB TENDONS",
    "trap_label": "TRAP: CARPAL TUNNEL",
    "shows": {
        "case": show("forearm", orient=[0, 0, 80], frame=WRIST_FRAME, bands=THUMB_TENDONS,
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=STYLOID, zoom=0.7, **pain(STYLOID, 0.008)),
        "question": show("forearm", orient=[0, 0, 60], frame=WRIST_FRAME, bands=THUMB_TENDONS, pin=TENDON_PIN, zoom=0.9),
        "answer": show("forearm", orient=[0, 0, 85], frame=WRIST_FRAME, bands=THUMB_TENDONS, lit=[APL, EPB],
                       pin=TENDON_PIN, focus=STYLOID, zoom=0.6),
        "trap": show("forearm", orient=[0, 0, 10], frame=WRIST_FRAME, bands=NERVE, hurt=[MEDIAN],
                     pin=pt(MEDIAN, [0.5, 0.5, 0.5]), focus=pt(MEDIAN, [0.5, 0.5, 0.5]), zoom=0.6),
        "send": show("forearm", orient=[0, 0, 75], frame=WRIST_FRAME, bands=THUMB_TENDONS, lit=[APL, EPB],
                     pin=TENDON_PIN, zoom=0.95),
    },
    "why": "Pain on the thumb side of the wrist, worse when lifting or gripping with the thumb spread, in a new parent "
           "who lifts a baby all day, is the classic picture of De Quervain's tenosynovitis: irritation of the two "
           "tendons that move the thumb (abductor pollicis longus and extensor pollicis brevis) where they run along "
           "the thumb side of the wrist, past the bony bump of the radius (the radial styloid). It's common in new "
           "parents. Carpal tunnel (B) is the trap: carpal tunnel syndrome squeezes the median nerve in the middle "
           "of the wrist, on the palm side; it mainly causes numbness and tingling in the thumb, index, middle and "
           "part of the ring finger, often at night, not pain pinned to the thumb-side edge of the wrist that comes on "
           "with lifting.",
    "hashtags": ["#newmom", "#wristpain", "#anatomy", "#physicaltherapy", "#nursingstudent"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/de-quervains-tendinosis/",
                "https://www.ncbi.nlm.nih.gov/books/NBK442005/",
                "https://www2.hse.ie/conditions/thumb-wrist-pain-after-baby/",
                "https://www.orthoinfo.org/en/diseases--conditions/carpal-tunnel-syndrome/",
                "https://www.nhs.uk/conditions/carpal-tunnel-syndrome/"],
    "send": "Send this to the new parent who's lifting the baby all day 👶",
}

# --- 14: numb fingers at night (carpal tunnel: the median nerve), the ulnar nerve the trap; a sequel to 13 --------
ULNAR = "Ulnar nerve"
ULNAR_BAND = [{"name": ULNAR, "from": pt("Ulna.r", [0.5, 0.0, 0.08]), "to": pt("Hamate bone.r", [0.5, 0.0, 0.2]),
               "width": 0.0042, "thick": 0.003, "kind": "nerve"}]
FINGERS = ["Distal phalanx of first finger of hand.r", "Middle phalanx of second finger of hand.r",
           "Middle phalanx of third finger of hand.r"]
NUMB = {"blobs": [{"name": f"numb{i}", "at": pt(f, [0.5, 0.0, 0.5]), "size": [0.006] * 3, "kind": "disc",
                   "grow": [0.0, 0.25]} for i, f in enumerate(FINGERS)],
        "hurt": [f"numb{i}" for i in range(3)], "pulse": 1.4}
NERVE_PIN = pt(MEDIAN, [0.5, 0.5, 0.5])
# Dec 1 (Yashas: "a bone just running in the front"): the median nerve is drawn as a nerve (thin, yellow), goes under
# the carpal ligament (the tunnel's roof, see-through) and branches to the thumb, index and middle fingers
NERVE14 = [{"name": MEDIAN, "from": {"xyz": [-0.262, -0.034, 0.97]}, "to": {"xyz": [-0.267, -0.038, 0.826]},
            "width": 0.0038, "thick": 0.0028, "kind": "nerve"},
           {"name": "Median branch thumb", "from": {"xyz": [-0.267, -0.038, 0.826]},
            "to": pt("First metacarpal bone.r", [0.5, 0.0, 0.45]), "width": 0.002, "thick": 0.0016, "kind": "nerve"},
           {"name": "Median branch index", "from": {"xyz": [-0.267, -0.038, 0.826]},
            "to": pt("Second metacarpal bone.r", [0.5, 0.0, 0.2]), "width": 0.002, "thick": 0.0016, "kind": "nerve"},
           {"name": "Median branch middle", "from": {"xyz": [-0.267, -0.038, 0.826]},
            "to": pt("Third metacarpal bone.r", [0.5, 0.0, 0.2]), "width": 0.002, "thick": 0.0016, "kind": "nerve"}]
MEDIAN_ALL = [MEDIAN, "Median branch thumb", "Median branch index", "Median branch middle"]
night = {
    "id": "fmt-diagnose-14",
    "subtitle": "Numb hands at night",
    "for": "People who type, text, game, work with their hands, or are pregnant, and wake up with numb, tingling "
           "fingers; they send it to the partner or friend who wakes up shaking their hand out (help: it puts a name "
           "to it, and it can be treated).",
    "hook_title": "NUMB FINGERS THAT WAKE YOU UP AT NIGHT",
    "lines": {
        "case": ["Numb, tingling thumb and first two fingers wake you up at night.",
                 "Shaking out your hand makes it better."],
        "ask": ["Which structure is being squeezed?", "Comment your answer."],
        "reveal": ["It's C, the median nerve.",
                   "This nerve runs through a narrow tunnel in your wrist: the carpal tunnel.",
                   "Squeeze the nerve there, and your thumb and first two fingers go numb."],
        "trap": ["The ulnar nerve is the trap.", "Squeeze the ulnar nerve, and your ring and little fingers tingle instead."],
        "send": ["Send this to the friend who wakes up with numb hands."],
    },
    "question": "Which structure is being squeezed?",
    "choices": ["Ulnar nerve", "Thumb tendons", "Median nerve", "Scaphoid"],
    "answer": "C", "trap": "A",
    "symptom_label": "NUMB, TINGLING FINGERS",
    "answer_label": "MEDIAN NERVE",
    "trap_label": "TRAP: ULNAR NERVE",
    "shows": {
        "case": show("forearm", orient=[0, 0, 10], frame=WRIST_FRAME,
                     pin={"part": "numb1", "at": [0.5, 0.5, 0.5]}, focus=pt(FINGERS[1], [0.5, 0.5, 0.5]), zoom=0.8,
                     **NUMB),
        "question": show("forearm", orient=[0, 0, 20], frame=WRIST_FRAME, pin=pt(FINGERS[1], [0.5, 0.0, 0.5]), zoom=0.9),
        "answer": show("forearm", orient=[0, 0, 10], frame=WRIST_FRAME, bands=NERVE14, lit=MEDIAN_ALL, hurt=MEDIAN_ALL, pin=NERVE_PIN,
                       focus=NERVE_PIN, zoom=0.6),
        "trap": show("forearm", orient=[0, 0, -15], frame=WRIST_FRAME, bands=ULNAR_BAND, hurt=[ULNAR],
                     pin=pt(ULNAR, [0.5, 0.5, 0.5]), focus=pt(ULNAR, [0.5, 0.5, 0.5]), zoom=0.6),
        "send": show("forearm", orient=[0, 0, 15], frame=WRIST_FRAME, bands=NERVE14, lit=MEDIAN_ALL, hurt=MEDIAN_ALL, pin=NERVE_PIN,
                     zoom=0.95),
    },
    "why": "Numbness and tingling in the thumb, index and middle fingers (and half of the ring finger) that wake you "
           "at night, eased by shaking the hand out, is the classic picture of carpal tunnel syndrome: the median "
           "nerve is squeezed where it passes through the carpal tunnel, a narrow passage on the palm side of the "
           "wrist formed by the wrist bones and a ligament across them. Symptoms are often worst at night, and many "
           "people shake their hands to relieve them. The ulnar nerve (A) is the trap: when it's compressed (at the "
           "elbow, or at the wrist in Guyon's canal), the numbness and tingling are in the ring and little fingers.",
    "hashtags": ["#carpaltunnel", "#numbhands", "#anatomy", "#physicaltherapy", "#nursingstudent"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/carpal-tunnel-syndrome/",
                "https://www.nhs.uk/conditions/carpal-tunnel-syndrome/",
                "https://www.ncbi.nlm.nih.gov/books/NBK448179/",
                "https://www.orthoinfo.org/en/diseases--conditions/ulnar-nerve-entrapment-at-the-elbow-cubital-tunnel-syndrome/",
                "https://www.ncbi.nlm.nih.gov/books/NBK541103/"],
    "send": "Send this to the friend who wakes up with numb hands 🖐️",
}

# --- 15: the stressed jaw clencher (the jaw joint, TMJ), the middle ear the trap; the "this is you" mold of 12 ------
CONDYLE = {"xyz": [-0.0414, -0.0074, 1.577]}  # the top of the right condyle, in its socket on the temporal bone
EAR = {"xyz": [-0.052, 0.006, 1.575]}  # just behind it: where the ear canal opens
HEAD_FRAME = [[-0.08, -0.10, 1.47], [0.06, 0.07, 1.68]]
CHEW = [{"parts": ["Mandible"], "pivot": CONDYLE,
         "keys": [[0, 0, 0, 0]] + [[0.3 * k, 9 if k % 2 else 0, 0, 0] for k in range(1, 13)]}]
JAW_PIN = {"xyz": [-0.044, -0.008, 1.572]}
jaw = {
    "id": "fmt-diagnose-15",
    "subtitle": "The stressed jaw",
    "for": "Students, anyone stressed, and anyone who grinds their teeth at night; they send it to the friend who "
           "clenches their jaw when stressed ('this is you'), and it puts a name to a jaw that aches and clicks.",
    "hook_title": "JAW ACHES AND CLICKS WHEN YOU CHEW",
    "lines": {
        "case": ["Your jaw aches when you wake up, and it clicks when you chew.",
                 "You clench your teeth when you're stressed."],
        "ask": ["Where is the pain coming from?", "Comment your answer."],
        "reveal": ["It's D, the jaw joint, called the [TMJ](tˈiː ˈɛm dʒˈeɪ).",
                   "It's the hinge in front of your ear, where your jaw meets your skull.",
                   "Clenching and grinding can overwork the joint and its muscles."],
        "trap": ["The middle ear is the trap.",
                 "The jaw joint sits right in front of your ear,",
                 "so its pain often feels like an earache."],
        "send": ["Send this to the friend who clenches their jaw when stressed."],
    },
    "question": "Where is the pain coming from?",
    "choices": ["Upper molars", "Middle ear", "Cheekbone", "Jaw joint (TMJ)"],
    "answer": "D", "trap": "B",
    "symptom_label": "ACHES AND CLICKS",
    "answer_label": "JAW JOINT (TMJ)",
    "trap_label": "TRAP: MIDDLE EAR",
    "shows": {
        "case": show("head", orient=[0, 0, 80], frame=HEAD_FRAME, moves=CHEW,
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=CONDYLE, zoom=0.75, **pain(CONDYLE, 0.013)),
        "question": show("head", orient=[0, 0, 60], frame=HEAD_FRAME, moves=CHEW, pin=JAW_PIN, zoom=0.95),
        "answer": show("head", orient=[0, 0, 85], frame=HEAD_FRAME, lit=["Mandible"], pin=JAW_PIN, focus=CONDYLE,
                       zoom=0.55, **pain(CONDYLE, 0.012)),  # the joint itself glows red, not just the jawbone
        "trap": show("head", orient=[0, 0, 95], frame=HEAD_FRAME, hurt=["Temporal bone.r"], ghost=["Mandible"],
                     pin=EAR, focus=EAR, zoom=0.55),
        "send": show("head", orient=[0, 0, 75], frame=HEAD_FRAME, moves=CHEW, lit=["Mandible"], pin=JAW_PIN,
                     zoom=0.95),
    },
    "why": "The temporomandibular joint (TMJ) is the jaw joint: the rounded top of the lower jaw (the condyle of the "
           "mandible) sits in a socket of the temporal bone, just in front of the ear. Temporomandibular disorders "
           "(TMD) cause pain in the jaw joint and the chewing muscles, often with clicking or popping when chewing "
           "or opening the mouth; clenching or grinding the teeth (often with stress, and often at night, so the jaw "
           "aches on waking) can contribute. The middle ear (B) is the trap: because the joint sits right in front "
           "of the ear, TMD pain is often felt as an earache even when the ear itself is healthy. A click with no "
           "pain is common and usually harmless.",
    "hashtags": ["#tmj", "#jawpain", "#anatomy", "#teethgrinding", "#stress"],
    "sources": ["https://www.nidcr.nih.gov/health-info/tmd",
                "https://my.clevelandclinic.org/health/diseases/15066-temporomandibular-disorders-tmd-overview",
                "https://www.nhs.uk/conditions/temporomandibular-disorder-tmd/",
                "https://www.nhs.uk/conditions/teeth-grinding/",
                "https://my.clevelandclinic.org/health/diseases/10955-teeth-grinding-bruxism"],
    "send": "Send this to the friend who clenches their jaw when stressed 😬",
}

# --- 16: chest pain after a week of coughing (the rib cartilage: costochondritis), the heart the trap ---------------
CHEST = PARTS["chest"]
CC = [f"Costal cartilage of {n} rib.l" for n in ("second", "third", "fourth", "fifth")]
CC_PIN = pt("Costal cartilage of fourth rib.l", [0.0, 0.0, 0.5])
STERNUM_SIDE = pt("Costal cartilage of fourth rib.l", [0.0, 0.0, 0.5])
# the atlas heart is stored y-up (its valves sit at the origin), so only the four chambers, turned upright
HEART = ["Right atrium", "Right ventricle", "Left atrium", "Left ventricle"]
cough = {
    "id": "fmt-diagnose-16",
    "subtitle": "The cough that hurts",
    "for": "Anyone who's had a bad cold or chest infection and a sore chest after it; they send it to the friend who's "
           "been coughing for a week and now holds their chest (help: it names a common, usually harmless pain, and "
           "it says plainly that new chest pain still gets checked).",
    "hook_title": "CHEST PAIN AFTER A WEEK OF COUGHING",
    "lines": {
        "case": ["After a week of coughing, a sharp pain next to your breastbone appears.",
                 "Pressing on the spot, or taking a deep breath, makes it worse."],
        "ask": ["Where is the pain coming from?", "Comment your answer."],
        "reveal": ["It's A, the rib cartilage.",
                   "Cartilage joins your upper ribs to your breastbone,",
                   "and it can get inflamed and sore."],
        "trap": ["The heart is the trap.",
                 "Rib cartilage pain can feel like a heart attack.",
                 "So never guess. Get new chest pain checked right away,",
                 "and if it might be a heart attack, call [911](nˈaɪn wˈʌn wˈʌn)."],
        "send": ["Send this to the friend who's been coughing for a week."],
    },
    "question": "Where is the pain coming from?",
    "choices": ["Rib cartilage", "Lung", "Breastbone", "Heart"],
    "answer": "A", "trap": "D",
    "symptom_label": "NEXT TO THE BREASTBONE",
    "answer_label": "RIB CARTILAGE",
    "trap_label": "TRAP: HEART",
    "shows": {
        "case": show("chest", orient=[0, 0, 15], pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=STERNUM_SIDE,
                     zoom=0.6, **pain(STERNUM_SIDE, 0.016)),
        "question": show("chest", orient=[0, 0, 10], pin=CC_PIN, zoom=0.9),
        "answer": show("chest", orient=[0, 0, 20], lit=CC, hurt=CC, pin=CC_PIN, focus=CC_PIN, zoom=0.55),
        "trap": show("heart", parts=HEART, orient=[90, 0, 0], frame=[[-0.037, 1.237, -0.032], [0.082, 1.346, 0.081]],
                     hurt=HEART, pin=pt("Left ventricle", [0.7, 0.4, 0.9]), focus={"xyz": [0.016, 1.29, 0.04]},
                     zoom=1.25),
        "send": show("chest", orient=[0, 0, 15], lit=CC, pin=CC_PIN, zoom=0.95),
    },
    "why": "Costochondritis is inflammation of the costal cartilage, the cartilage that joins the upper ribs to the "
           "breastbone (sternum). It causes sharp chest pain next to the breastbone that gets worse when "
           "you press on the spot, breathe deeply or cough; it can follow a chest infection or a lot of coughing, and "
           "it usually gets better on its own. The heart (D) is the trap: costochondritis pain can feel like a heart "
           "attack, and the two can't be told apart safely at home, so new chest pain should be checked by a doctor right "
           "away. Chest pain or discomfort that could be a heart attack (even if it starts mild), or chest pain with "
           "shortness of breath, a cold sweat, or pain spreading to the arm or jaw, means calling 911.",
    "hashtags": ["#chestpain", "#costochondritis", "#anatomy", "#nursingstudent", "#premed"],
    "sources": ["https://www.nhs.uk/conditions/costochondritis/",
                "https://www.ncbi.nlm.nih.gov/books/NBK532931/",
                "https://my.clevelandclinic.org/health/diseases/15977-costochondritis",
                "https://www.heart.org/en/health-topics/heart-attack/warning-signs-of-a-heart-attack"],
    "send": "Send this to the friend who's been coughing for a week 🤧",
}

# --- 17: the pebble in your shoe (Morton's neuroma: the nerve between the 3rd and 4th toes), a metatarsal the trap --
M3, M4 = "Third metatarsal bone.r", "Fourth metatarsal bone.r"
NEURO = "Interdigital nerve"
# under the sole, in the gap between the third and fourth metatarsals, out to the web between the third and fourth toes
TOES_NERVE = [{"name": NEURO, "from": {"xyz": [-0.103, -0.035, 0.011]}, "to": {"xyz": [-0.116, -0.094, 0.008]},
               "width": 0.0032, "thick": 0.0026, "kind": "nerve"}]
NEURO_AT = {"xyz": [-0.1095, -0.071, 0.0095]}  # the thickening: between the metatarsal heads
NEUROMA = {"blobs": [{"name": "Neuroma", "at": NEURO_AT, "size": [0.0042, 0.0075, 0.0034], "kind": "nerve"}]}
NEURO_PIN = {"part": "Neuroma", "at": [0.5, 0.5, 0.5]}
BALL = NEURO_AT
pebble = {
    "id": "fmt-diagnose-17",
    "subtitle": "The pebble in your shoe",
    "for": "People who walk or stand all day, runners, and anyone who wears tight or high-heeled shoes; they send it to "
           "the friend who keeps checking their shoe for a stone that isn't there (help: it names the pain, and the "
           "fix often starts with roomier shoes).",
    "hook_title": "FEELS LIKE A PEBBLE IN YOUR SHOE",
    "lines": {
        "case": ["It feels like you're standing on a pebble, but your shoe is empty.",
                 "The ball of your foot burns, and it's worst in tight shoes."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's D, the interdigital nerve.",
                   "A nerve, usually between your third and fourth toes, gets squeezed,",
                   "and the tissue around it thickens.",
                   "That's called a Morton's [neuroma](nʊɹˈoʊmə)."],
        "trap": ["Metatarsal bone is the trap.",
                 "A stress fracture there usually comes from too much running or walking,",
                 "and the bone itself is sore when you press on it."],
        "send": ["Send this to the friend who keeps checking their shoe for a stone."],
    },
    "question": "Which structure is it?",
    "choices": ["Plantar fascia", "Metatarsal bone", "Big toe joint", "Interdigital nerve"],
    "answer": "D", "trap": "B",
    "symptom_label": "BALL OF THE FOOT",
    "answer_label": "NERVE BETWEEN THE TOES",
    "trap_label": "TRAP: METATARSAL BONE",
    "shows": {
        "case": show("foot", parts=FOOT_BONES, orient=[-50, 0, -40], frame=FOOT_FRAME,
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=BALL, zoom=0.55, **pain(BALL, 0.008)),
        "question": show("foot", parts=FOOT_BONES, orient=[-40, 0, -30], frame=FOOT_FRAME, pin=pt(M3, [0.0, 0.1, 0.1]),
                         zoom=0.8),
        "answer": show("foot", parts=FOOT_BONES, orient=[-55, 0, -40], frame=FOOT_FRAME, bands=TOES_NERVE, **NEUROMA,
                       lit=[NEURO, "Neuroma"], hurt=["Neuroma"], pin=NEURO_PIN, focus=NEURO_AT, zoom=0.5),
        "trap": show("foot", parts=FOOT_BONES, orient=[-55, 0, -40], frame=FOOT_FRAME, hurt=["Second metatarsal bone.r"],
                     pin=pt("Second metatarsal bone.r", [0.5, 0.5, 1.0]), focus=pt("Second metatarsal bone.r", [0.5, 0.5, 1.0]),
                     zoom=0.55),
        "send": show("foot", parts=FOOT_BONES, orient=[-50, 0, -40], frame=FOOT_FRAME, bands=TOES_NERVE, **NEUROMA,
                     lit=[NEURO, "Neuroma"], pin=NEURO_PIN, focus=NEURO_AT, zoom=0.85),
    },
    "why": "A Morton's neuroma is a thickening of the tissue around one of the nerves leading to the toes (an "
           "interdigital nerve), most often between the third and fourth toes. It causes a burning pain in the ball of "
           "the foot, often with the feeling of standing on a pebble or a fold in the sock, and sometimes numbness or "
           "tingling in the toes; tight, narrow shoes and high heels make it worse. A metatarsal stress fracture (B) is "
           "the trap: it's a small crack in a long bone of the foot (the second metatarsal is a common one), usually from "
           "repeated stress such as running or a lot of walking, and the bone itself is tender to touch.",
    "hashtags": ["#footpain", "#mortonsneuroma", "#anatomy", "#podiatry", "#physicaltherapy"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/mortons-neuroma/",
                "https://www.nhs.uk/conditions/mortons-neuroma/",
                "https://www.ncbi.nlm.nih.gov/books/NBK470249/",
                "https://www.orthoinfo.org/en/diseases--conditions/stress-fractures-of-the-foot-and-ankle/"],
    "send": "Send this to the friend who keeps checking their shoe for a stone 👟",
}

# --- 18: the big toe that wakes you at night (gout), a bunion the trap --------------------------------------------
MT1, PP1 = "First metatarsal bone.r", "Proximal phalanx of first finger of foot.r"
TOE_JOINT = pt(MT1, [0.8, 0.0, 0.7])  # the big toe's knuckle (first metatarsophalangeal joint), top and inner side
gout = {
    "id": "fmt-diagnose-18",
    "subtitle": "The big toe at night",
    "for": "Adults, especially men over 40 and anyone with a parent who's had it; they send it to the dad or uncle whose "
           "big toe flares up after a big dinner (help and a gentle tease: it names the cause, and it's treatable).",
    "hook_title": "YOUR BIG TOE WAKES YOU UP AT NIGHT",
    "lines": {
        "case": ["Your big toe wakes you up at night: red, hot and swollen.",
                 "Even the weight of a bed sheet on it hurts."],
        "ask": ["What's causing it?", "Comment your answer."],
        "reveal": ["It's C, the uric acid crystals.",
                   "That's gout. When there's too much uric acid in your blood,",
                   "it can form sharp crystals in a joint, most often the big toe."],
        "trap": ["A [bunion](bˈʌnjən) is the trap.", "It's a bony bump on that same joint,",
                 "but it forms slowly over time. It doesn't appear overnight."],
        "send": ["Send this to the uncle whose big toe flares up after a big dinner."],
    },
    "question": "What's causing it?",
    "choices": ["A bunion", "Stress fracture", "Uric acid crystals", "Ingrown toenail"],
    "answer": "C", "trap": "A",
    "symptom_label": "BIG TOE JOINT",
    "answer_label": "URIC ACID CRYSTALS (GOUT)",
    "trap_label": "TRAP: A BUNION",
    "shows": {
        "case": show("foot", parts=FOOT_BONES, orient=[-30, 0, -110], frame=FOOT_FRAME,
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=TOE_JOINT, zoom=0.55, **pain(TOE_JOINT, 0.009)),
        "question": show("foot", parts=FOOT_BONES, orient=[-25, 0, -100], frame=FOOT_FRAME, pin=TOE_JOINT, zoom=0.85),
        "answer": show("foot", parts=FOOT_BONES, orient=[-30, 0, -115], frame=FOOT_FRAME, lit=[MT1, PP1], pin=TOE_JOINT,
                       focus=TOE_JOINT, zoom=0.5, **pain(TOE_JOINT, 0.009)),
        "trap": show("foot", parts=FOOT_BONES, orient=[-20, 0, -120], frame=FOOT_FRAME, hurt=[MT1],
                     pin=pt(MT1, [1.0, 0.1, 0.5]), focus=pt(MT1, [1.0, 0.1, 0.5]), zoom=0.55),
        "send": show("foot", parts=FOOT_BONES, orient=[-30, 0, -110], frame=FOOT_FRAME, lit=[MT1, PP1], pin=TOE_JOINT,
                     zoom=0.9),
    },
    "why": "Gout is a type of arthritis caused by too much uric acid in the blood, which can form sharp, needle-like "
           "crystals in a joint. An attack comes on suddenly, often at night, and most often hits the big toe joint "
           "(the first metatarsophalangeal joint): it turns red, hot and swollen, and is so tender that even the weight "
           "of a bedsheet can hurt. Alcohol, red meat, some seafood (especially shellfish) and sugary drinks raise the risk of attacks, and it's treatable. "
           "A bunion (A) is the trap: it's a bony bump on the inside of the same joint, but it forms slowly over time; it "
           "doesn't appear overnight like a gout attack.",
    "hashtags": ["#gout", "#footpain", "#anatomy", "#nursingstudent", "#premed"],
    "sources": ["https://www.nhs.uk/conditions/gout/",
                "https://www.niams.nih.gov/health-topics/gout",
                "https://www.mayoclinic.org/diseases-conditions/gout/symptoms-causes/syc-20372897",
                "https://www.ncbi.nlm.nih.gov/books/NBK546606/",
                "https://www.orthoinfo.org/en/diseases--conditions/bunions/"],
    "send": "Send this to the uncle whose big toe flares up after a big dinner 🦶",
}

# --- 19: the runner's heel (Achilles tendinitis), the plantar fascia the trap. A viewer request (Dec 3) -------------
ACH_LOW = pt(ACH, [0.5, 0.6, 0.25])  # the lower tendon, just above where it joins the back of the heel bone
achilles = {
    "id": "fmt-diagnose-19",
    "subtitle": "The runner's heel",
    "for": "Runners and anyone who just started running more (and the curious who mix up heel pains); they send it to "
           "the running friend whose heel is stiff every morning (help: it names the pain and where it really is). "
           "A viewer request from Instagram, so the asker shares it too.",
    "hook_title": "THE BACK OF YOUR HEEL HURTS AFTER YOU RUN MORE",
    "lines": {
        "case": ["You started running more. Now the back of your heel hurts.",
                 "It's stiff and sore on your first steps in the morning."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's D, the Achilles tendon.",
                   "This thick cord joins your calf muscles to your heel bone.",
                   "Too much running, too soon, can irritate it. That's Achilles [tendinitis](tˌɛndənˈaɪɾɪs)."],
        "trap": ["The [plantar](plˈæntɑɹ) [fascia](fˈæʃiə) is the trap.", "It hurts on the bottom of the heel, not the back."],
        "send": ["Send this to the runner whose heel is stiff every morning."],
    },
    "question": "Which structure is it?",
    "choices": ["Plantar fascia", "Tibial nerve", "Calcaneus (heel bone)", "Achilles tendon"],
    "answer": "D", "trap": "A",
    "symptom_label": "BACK OF HEEL",
    "answer_label": "ACHILLES TENDON",
    "trap_label": "TRAP: PLANTAR FASCIA",
    "shows": {
        "case": show("foot", orient=[0, 0, -140], frame=FOOT_FRAME, ghost=[PF],
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=ACH_LOW, zoom=0.5, **pain(ACH_LOW, 0.009)),
        "question": show("foot", orient=[0, 0, -125], frame=FOOT_FRAME, ghost=[PF], pin=ACH_LOW, zoom=0.85),
        "answer": show("foot", orient=[0, 0, -140], frame=FOOT_FRAME, lit=[ACH], ghost=[PF], pin=ACH_LOW,
                       focus=pt(ACH, [0.5, 0.5, 0.4]), zoom=0.6),
        "trap": show("foot", parts=FOOT_BONES + [PF], orient=[-45, 0, -75], frame=FOOT_FRAME, hurt=[PF], pin=PF_HEEL,
                     focus=pt(PF, [0.5, 0.6, 0.0]), zoom=0.55),
        "send": show("foot", orient=[0, 0, -130], frame=FOOT_FRAME, lit=[ACH], ghost=[PF], pin=ACH_LOW, zoom=0.9),
    },
    "why": "Achilles tendinitis is irritation and inflammation of the Achilles tendon, the strong cord at the back of the "
           "lower leg that joins the calf muscles to the heel bone. It is common in runners who suddenly increase how "
           "much or how hard they run. The pain is at the back of the heel or along the tendon just above it, and the "
           "tendon is often stiff and sore in the morning. The plantar fascia (A) is the trap: plantar fasciitis also "
           "hurts most with the first steps of the morning, but under the heel, not at the back.",
    "hashtags": ["#achillestendinitis", "#runner", "#anatomy", "#physicaltherapy", "#nursingstudent"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/achilles-tendinitis/",
                "https://www.nhs.uk/conditions/achilles-tendinopathy/",
                "https://www.ncbi.nlm.nih.gov/books/NBK538149/",
                "https://www.ncbi.nlm.nih.gov/books/NBK431073/"],
    "send": "Send this to the runner whose heel is stiff every morning 🏃",
    "caption_extra": "You asked for it: @edward_wilson_12 🙌",
}

# --- 20: runner's knee (patellofemoral pain), the patellar tendon (jumper's knee) the trap. Dec 5 -------------------
# Shots from the knee hit (fmt-types-17): its kneecap framing, and its jumper's knee band and bending knee.
KNEE_FRAME = [[-0.14, -0.02, 0.32], [-0.03, 0.07, 0.57]]
KNEE_PARTS = ["Femur.r", "Tibia.r", "Fibula.r", "Patella.r"]
PT = "Patellar tendon"
PT_BAND = [{"name": PT, "from": pt("Patella.r", [0.5, 0.2, 0.0]), "to": pt("Tibia.r", [0.42, 0.0, 0.86]),
            "width": 0.022, "thick": 0.0045}]
KNEE_AXIS = {"xyz": [-0.088, 0.028, 0.455]}


def bends(deg, n=4, step=0.8):
    """The knee bending and straightening n times (stairs, a squat): the shin and the kneecap, which rides along."""
    shin = [[0, 0, 0, 0]] + [[step * (i + 1), deg if i % 2 == 0 else 0, 0, 0] for i in range(n)]
    cap = [[t, a * 0.7, b, c] for t, a, b, c in shin]
    return [{"parts": ["Tibia.r", "Fibula.r"], "pivot": KNEE_AXIS, "keys": shin},
            {"parts": ["Patella.r"], "pivot": KNEE_AXIS, "keys": cap}]


CAP_FRONT = pt("Patella.r", [0.5, 0.0, 0.5])
runners_knee = {
    "id": "fmt-diagnose-20",
    "subtitle": "The stairs knee",
    "for": "Runners, gym-goers and anyone whose knees ache on stairs or after a long movie (it's one of the most "
           "common knee complaints, so almost everyone knows someone); they send it to the friend who groans on "
           "every staircase (help and a light tease: it names the pain and shows it's around the kneecap, not "
           "the tendon below it).",
    "hook_title": "YOUR KNEE ACHES ON THE STAIRS AND AFTER A MOVIE",
    "lines": {
        "case": ["Your knee aches around the kneecap on stairs and squats.",
                 "It even aches after sitting through a long movie."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's C, the joint behind your kneecap.",
                   "The kneecap glides on the thigh bone, and that joint gets irritated.",
                   "That's runner's knee."],
        "trap": ["The [patellar](pətˈɛlɚ) tendon is the trap.",
                 "Jumper's knee hurts just below the kneecap, not around it."],
        "send": ["Send this to the friend whose knees ache on every staircase."],
    },
    "question": "Which structure is it?",
    "choices": ["Meniscus", "ACL", "Kneecap (patella)", "Patellar tendon"],
    "answer": "C", "trap": "D",
    "symptom_label": "AROUND THE KNEECAP",
    "answer_label": "KNEECAP (PATELLA)",
    "trap_label": "TRAP: PATELLAR TENDON",
    "shows": {
        "case": show("knee", parts=KNEE_PARTS, orient=[0, 0, 20], frame=KNEE_FRAME,
                     moves=bends(40), pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=CAP_FRONT, zoom=0.5,
                     **pain(CAP_FRONT, 0.014)),
        "question": show("knee", parts=KNEE_PARTS, orient=[0, 0, 30], frame=KNEE_FRAME,
                         pin=CAP_FRONT, zoom=0.75),
        "answer": show("knee", parts=KNEE_PARTS, orient=[0, 0, 55], frame=KNEE_FRAME,
                       moves=bends(55, n=6), lit=["Patella.r"], pin=pt("Patella.r", [0.5, 0.0, 0.8]), zoom=0.55),
        "trap": show("knee", parts=KNEE_PARTS, orient=[0, 0, 55], frame=KNEE_FRAME, bands=PT_BAND,
                     moves=bends(55), lit=[PT], hurt=[PT], pin=pt(PT, [0.5, 0.0, 0.8]), zoom=0.55),
        "send": show("knee", parts=KNEE_PARTS, orient=[0, 0, 20], frame=KNEE_FRAME,
                     lit=["Patella.r"], pin=CAP_FRONT, zoom=0.8),
    },
    "why": "Runner's knee (patellofemoral pain syndrome) is a dull ache around or behind the kneecap, where the back "
           "of the kneecap glides in a groove at the end of the thigh bone. It is one of the most common causes of "
           "knee pain in runners and active people. It typically hurts with running, squatting, kneeling, going up "
           "or down stairs, and after sitting for a long time with the knees bent (as in a movie theater). The "
           "patellar tendon (D) is the trap: patellar tendinitis, jumper's knee, hurts just below the kneecap, "
           "where the tendon runs down to the shin bone.",
    "hashtags": ["#runnersknee", "#kneepain", "#runner", "#anatomy", "#physicaltherapy"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/patellofemoral-pain-syndrome/",
                "https://www.ncbi.nlm.nih.gov/books/NBK557657/",
                "https://www.nhs.uk/conditions/knee-pain/",
                "https://www.orthoinfo.org/en/diseases--conditions/patellar-tendon-tear/"],
    "send": "Send this to the friend whose knees ache on every staircase 🦵",
}

# --- 21: shin splints in a new runner, the fibula the trap. Dec 5 (evening) ----------------------------------------
# Shots from the shin splints type in fmt-types-22 (top_common.json). On the right leg the medial side is +x.
SHIN_PARTS = ["Femur.r", "Patella.r", "Tibia.r", "Fibula.r", "Talus.r", "Calcaneus.r"]
SHIN_EDGE = [pt("Tibia.r", [0.95, 0.35, z]) for z in (0.16, 0.22, 0.28, 0.34, 0.40, 0.46)]  # a strip down the inner edge, lower half
SHIN_MID = pt("Tibia.r", [0.9, 0.4, 0.32])


def strip(points, size=0.009):
    """The case shot's pain along a strip of bone, not one spot: discs that grow in one after another, then throb."""
    names = [f"pain{i}" for i in range(len(points))]
    return {"blobs": [{"name": n, "at": at, "size": [size] * 3, "kind": "disc", "grow": [0.08 * i, 0.25 + 0.08 * i]}
                      for i, (n, at) in enumerate(zip(names, points))], "hurt": names, "pulse": 1.4}


shin = {
    "id": "fmt-diagnose-21",
    "subtitle": "The new runner's shins",
    "for": "New runners (a first 5K, couch-to-5K, a new team season) and the curious who don't know which shin bone "
           "is which; they send it to the friend who just started running and won't stop complaining about their "
           "shins (help: it names the pain and the bone, and when to get a sore spot checked).",
    "hook_title": "YOUR SHINS ACHE SINCE YOU STARTED RUNNING",
    "lines": {
        "case": ["You just started running more. Now your shin aches.",
                 "It hurts along the inner edge, not just in one spot."],
        "ask": ["Which bone is it?", "Comment your answer."],
        "reveal": ["It's D, the tibia, your shin bone.",
                   "Running more, too soon, overloads its inner edge.",
                   "That's shin splints."],
        "trap": ["The [fibula](fˈɪbjʊlə) is the trap.", "It's the thin bone on the outer side of your leg.",
                 "Shin splints hurt along the inner edge of the tibia."],
        "send": ["Send this to the friend who just signed up for their first 5K."],
    },
    "question": "Which bone is it?",
    "choices": ["Fibula", "Talus (ankle bone)", "Femur (thigh bone)", "Tibia (shin bone)"],
    "answer": "D", "trap": "A",
    "symptom_label": "INNER EDGE OF THE SHIN",
    "answer_label": "TIBIA (SHIN BONE)",
    "trap_label": "TRAP: FIBULA",
    "shows": {
        "case": show("leg", parts=SHIN_PARTS, orient=[0, 0, -40], pin={"part": "pain2", "at": [0.5, 0.5, 0.5]},
                     focus=SHIN_MID, zoom=0.42, **strip(SHIN_EDGE)),
        "question": show("leg", parts=SHIN_PARTS, orient=[0, 0, -30], pin=SHIN_MID, focus=SHIN_MID, zoom=0.5),
        "answer": show("leg", parts=SHIN_PARTS, orient=[0, 0, -40], lit=["Tibia.r"], pin=SHIN_MID,
                       focus=SHIN_MID, zoom=0.45),
        "trap": show("leg", parts=SHIN_PARTS, orient=[0, 0, 60], lit=["Fibula.r"], hurt=["Fibula.r"],
                     pin=pt("Fibula.r", [0.0, 0.5, 0.4]), focus=pt("Fibula.r", [0.3, 0.5, 0.4]), zoom=0.45),
        "send": show("leg", parts=SHIN_PARTS, orient=[0, 0, -35], lit=["Tibia.r"], pin=SHIN_MID, focus=SHIN_MID,
                     zoom=0.55),
    },
    "why": "Shin splints (medial tibial stress syndrome) is pain along the inner edge of the tibia, the shin bone, "
           "usually in the lower part of the leg. It is common in runners, dancers and military recruits, and most "
           "often comes from running or training more, or harder, too quickly, which overloads the bone and the "
           "tissue attached to it. The pain runs along a stretch of the bone rather than one point. The fibula (A) "
           "is the trap: it's the thinner bone on the outer side of the lower leg. Pain in one small spot that is "
           "tender to touch can be a stress fracture instead, which is worth getting checked.",
    "hashtags": ["#shinsplints", "#runner", "#running", "#anatomy", "#physicaltherapy"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/shin-splints/",
                "https://www.ncbi.nlm.nih.gov/books/NBK538479/",
                "https://www.nhs.uk/conditions/shin-splints/",
                "https://teachmeanatomy.info/lower-limb/bones/tibia/"],
    "send": "Send this to the friend who just signed up for their first 5K 🏃",
}

# --- 22: shoulder impingement in a gym-goer, the AC joint the trap. Dec 5 (evening) --------------------------------
# Shots from fmt-types-18 (hurt_shoulder.json): its impingement lift and its AC ligament band.
SH_PARTS = ["Clavicle.r", "Scapula.r", "Humerus.r", "Supraspinatus muscle.r", "Infraspinatus muscle.r",
            "Teres minor muscle.r", "Subscapularis muscle.r"]
SH_CUFF_GHOST = ["Infraspinatus muscle.r", "Teres minor muscle.r", "Subscapularis muscle.r"]
SH_FRAME = [[-0.21, 0.0, 1.3], [-0.06, 0.11, 1.43]]
SH_WIDE = [[-0.26, -0.06, 1.18], [-0.01, 0.12, 1.45]]
SUPRA = pt("Supraspinatus muscle.r", [0.15, 0.5, 0.8])
SH_SORE = pt("Humerus.r", [0.0, 0.35, 0.86])  # the front and outer side of the top of the arm bone
LIFTS = [{"parts": ["Humerus.r"], "pivot": {"fit": "Humerus.r", "at": [0.9, 0.5, 0.92], "r": 0.02},
          "keys": [[0, 0, 0, 0], [0.5, 0, 70, 0], [1.0, 0, 15, 0], [1.5, 0, 70, 0], [2.0, 0, 15, 0],
                   [2.5, 0, 70, 0], [3.2, 0, 25, 0]]}]
AC_BAND = [{"name": "AC joint", "from": pt("Clavicle.r", [0.02, 0.6, 0.8]), "to": pt("Scapula.r", [0.05, 0.4, 0.98]),
            "width": 0.014, "thick": 0.004}]
impingement = {
    "id": "fmt-diagnose-22",
    "subtitle": "The overhead shoulder",
    "for": "Gym-goers, swimmers, volleyball and tennis players, painters, and anyone over 40 who reaches overhead "
           "(shoulder pain is one of the most common joint complaints); they send it to the gym friend who groans on "
           "every overhead press (help and a light tease: it names the tendon and shows why lifting pinches it).",
    "hook_title": "YOUR SHOULDER HURTS WHEN YOU LIFT YOUR ARM",
    "lines": {
        "case": ["Your shoulder hurts when you lift your arm out to the side.",
                 "It hurts more reaching overhead, and lying on it at night."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's A, the [supraspinatus](sˌupɹəspaɪnˈeɪtəs) tendon.",
                   "It runs under the bony tip of your shoulder.",
                   "Lift your arm, and it can get pinched there. That's impingement."],
        "trap": ["The AC joint is the trap.", "It hurts right on the top of your shoulder,",
                 "where your collarbone meets your shoulder blade."],
        "send": ["Send this to the gym friend who groans on every overhead press."],
    },
    "question": "Which structure is it?",
    "choices": ["Supraspinatus tendon", "AC joint", "Labrum", "Biceps muscle"],
    "answer": "A", "trap": "B",
    "symptom_label": "LIFTING THE ARM",
    "answer_label": "SUPRASPINATUS TENDON",
    "trap_label": "TRAP: AC JOINT",
    "shows": {
        "case": show("shoulder", parts=SH_PARTS, ghost=SH_CUFF_GHOST, orient=[0, 0, -20], frame=SH_WIDE, moves=LIFTS,
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=SH_SORE, zoom=0.6, **pain(SH_SORE, 0.012)),
        "question": show("shoulder", parts=SH_PARTS, ghost=SH_CUFF_GHOST, orient=[10, 0, -30], frame=SH_WIDE,
                         pin=SH_SORE, focus=SH_SORE, zoom=0.6),
        "answer": show("shoulder", parts=SH_PARTS, ghost=SH_CUFF_GHOST, orient=[60, 0, 180], frame=SH_FRAME,
                       moves=LIFTS, lit=["Supraspinatus muscle.r"], hurt=["Supraspinatus muscle.r"], pulse=1.2,
                       pin=SUPRA, focus=pt("Supraspinatus muscle.r", [0.3, 0.5, 0.7]), zoom=0.6),
        "trap": show("shoulder", parts=["Clavicle.r", "Scapula.r", "Humerus.r"], orient=[0, 0, -20], frame=SH_WIDE,
                     bands=AC_BAND, lit=["AC joint"], hurt=["AC joint"], pin=pt("AC joint", [0.5, 0.5, 0.5]),
                     focus=pt("AC joint", [0.5, 0.5, 0.5]), zoom=0.35),
        "send": show("shoulder", parts=SH_PARTS, ghost=SH_CUFF_GHOST, orient=[60, 0, 170], frame=SH_FRAME,
                     lit=["Supraspinatus muscle.r"], pin=SUPRA, zoom=0.85),
    },
    "why": "Shoulder impingement is a common cause of shoulder pain: the supraspinatus tendon, one of the four rotator "
           "cuff tendons, runs through the narrow space under the acromion (the bony tip of the shoulder), and lifting "
           "the arm out to the side or overhead can pinch and irritate it. It typically hurts at the front and outer "
           "side of the shoulder when raising the arm, reaching overhead or behind the back, and at night when lying "
           "on that side. It is common in people who repeatedly reach overhead: swimmers, tennis and volleyball "
           "players, painters and gym-goers. The AC joint (B) is the trap: it's where the collarbone meets the "
           "acromion, on the very top of the shoulder, and pain there sits right on that point.",
    "hashtags": ["#shoulderpain", "#rotatorcuff", "#gym", "#anatomy", "#physicaltherapy"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/shoulder-impingementrotator-cuff-tendinitis/",
                "https://www.ncbi.nlm.nih.gov/books/NBK554518/",
                "https://www.nhs.uk/conditions/shoulder-impingement-syndrome/",
                "https://www.orthoinfo.org/en/diseases--conditions/arthritis-of-the-shoulder/"],
    "send": "Send this to the gym friend who groans on every overhead press 🏋️",
}

# --- 23: the knee pop (ACL tear), the meniscus the trap. Dec 6 ------------------------------------------------------
# Shots from the knee hit (fmt-types-17): its ACL tear (the twist) and meniscus tear blocks, both rendered well there.
ACL, MM, LM, PCL = ("Anterior cruciate ligament.r", "Medial meniscus.r", "Lateral meniscus.r",
                    "Posterior cruciate ligament.r")
ACL_PARTS = ["Femur.r", "Tibia.r", "Fibula.r", MM, LM, ACL, PCL]
ACL_FRAME = [[-0.14, -0.02, 0.35], [-0.03, 0.07, 0.53]]
TWIST = [{"parts": ["Tibia.r", "Fibula.r", MM, LM], "pivot": KNEE_AXIS,
          "keys": [[0, 0, 0, 0], [0.22, 6, 6, 16, 0, -0.008, 0], [1.4, 6, 6, 16, 0, -0.008, 0],
                   [2.4, 3, 3, 8, 0, -0.004, 0]]}]
ACL_SPANS = [{"part": ACL, "from": pt(ACL, [0.2, 0.9, 1.0]), "to": pt(ACL, [0.6, 0.1, 0.0], group=1)},
             {"part": PCL, "from": pt(PCL, [0.7, 0.2, 1.0]), "to": pt(PCL, [0.4, 0.9, 0.0], group=1)}]
ACL_TEAR = [{"part": ACL, "at": pt(ACL, [0.5, 0.5, 0.5]), "normal": [0, -0.6, -0.8], "groups": [1, 0], "gap": 0.003,
             "delay": 0.1}]
ACL_PIN = pt(ACL, [0.5, 0.3, 0.6])
KNEE_CORE = {"xyz": [-0.088, 0.028, 0.455]}  # the middle of the joint, where the ACL sits
pop = {
    "id": "fmt-diagnose-23",
    "subtitle": "The pop",
    "for": "Soccer, basketball, football and netball players, skiers, and parents of teen athletes (the knee is the "
           "injury nearly everyone fears); they send it to the teammate who heard a pop in their knee and wants to "
           "keep playing (protect: a pop with fast swelling needs a doctor, and the trap shows it isn't always the "
           "meniscus).",
    "hook_title": "YOU TWISTED YOUR KNEE AND HEARD A POP",
    "lines": {
        "case": ["You plant your foot, twist, and feel a pop inside your knee.",
                 "Within a few hours, the knee swells and feels like it could give way."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's B, the [ACL](ˌeɪsˌiːˈɛl), a ligament in the middle of your knee.",
                   "A pop, fast swelling and a wobbly knee are the classic signs.",
                   "Get a knee like that checked by a doctor."],
        "trap": ["The [meniscus](mənˈɪskəs) is the trap.", "A twist can tear it too,",
                 "but its swelling usually builds slowly, over two or three days."],
        "send": ["Send this to the teammate who heard a pop and kept playing."],
    },
    "question": "Which structure is it?",
    "choices": ["MCL", "ACL", "Meniscus", "Kneecap (patella)"],
    "answer": "B", "trap": "C",
    "symptom_label": "A POP, THEN FAST SWELLING",
    "answer_label": "ACL (ANTERIOR CRUCIATE LIGAMENT)",
    "trap_label": "TRAP: MENISCUS",
    "shows": {
        "case": show("knee", parts=["Femur.r", "Tibia.r", "Fibula.r"], ghost=["Femur.r"], orient=[0, 0, -25], frame=ACL_FRAME,
                     moves=[{**TWIST[0], "parts": ["Tibia.r", "Fibula.r"]}], pin={"part": "pain", "at": [0.5, 0.5, 0.5]},
                     focus=KNEE_CORE, zoom=0.5, **pain(KNEE_CORE, 0.009)),
        "question": show("knee", parts=["Femur.r", "Tibia.r", "Fibula.r"], ghost=["Femur.r"], orient=[0, 0, -10],
                         frame=ACL_FRAME,
                         pin=pt("Tibia.r", [0.5, 0.5, 1.0]), focus=KNEE_CORE, zoom=0.55),
        "answer": show("knee", parts=ACL_PARTS, smooth=[MM, LM], ghost=["Femur.r"], orient=[0, 0, -25],
                       frame=ACL_FRAME, moves=TWIST, spans=ACL_SPANS, tears=ACL_TEAR, lit=[ACL], hurt=[ACL],
                       pin=ACL_PIN, zoom=0.4),
        "trap": show("knee", parts=["Tibia.r", "Fibula.r", MM, LM], smooth=[MM, LM], orient=[62, 0, 0],
                     frame=[[-0.125, 0.0, 0.4], [-0.03, 0.07, 0.445]],
                     moves=[{"parts": ["Tibia.r", "Fibula.r", MM, LM], "pivot": {"xyz": [-0.078, 0.035, 0.43]},
                             "keys": [[0, 0, 0, 0], [0.12, 0, 0, -10], [0.5, 0, 0, 0]]}],
                     tears=[{"part": MM, "at": {"xyz": [-0.05, 0.05, 0.43]}, "normal": [0.3, 1, 0], "gap": 0.003,
                             "delay": 0.08}],
                     lit=[MM], hurt=[MM], pin=pt(MM, [1.0, 0.5, 0.8]), zoom=0.7),
        "send": show("knee", parts=ACL_PARTS, smooth=[MM, LM], ghost=["Femur.r"], orient=[0, 0, -20],
                     frame=ACL_FRAME, lit=[ACL], pin=ACL_PIN, zoom=0.5),
    },
    "why": "A non-contact twist (planting the foot and pivoting, landing or stopping suddenly) is the classic way the "
           "anterior cruciate ligament (ACL), in the middle of the knee, tears. People often feel or hear a pop, the "
           "knee swells within a few hours (bleeding into the joint), and it feels unstable or gives way. A knee "
           "that pops and swells quickly should be checked by a doctor. The meniscus (C) is the trap: a twisting "
           "injury can tear it too, and the two often happen together, but with a meniscus tear alone the swelling "
           "and stiffness usually build gradually over two to three days.",
    "hashtags": ["#acl", "#acltear", "#kneeinjury", "#anatomy", "#physicaltherapy"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/anterior-cruciate-ligament-acl-injuries/",
                "https://www.ncbi.nlm.nih.gov/books/NBK499848/",
                "https://www.orthoinfo.org/en/diseases--conditions/meniscus-tears/",
                "https://www.nhs.uk/conditions/knee-ligament-injuries/"],
    "send": "Send this to the teammate who heard a pop and kept playing ⚽",
}

# --- 24: the groin pull (adductor longus strain), the gracilis the trap. Dec 6 ---------------------------------------
# Shots from the groin pull type in scripts/experiments_bank.py (GROIN), which rendered well there.
ADL, GRA, SAR, RF = "Adductor longus.r", "Gracilis muscle.r", "Sartorius muscle.r", "Rectus femoris muscle.r"
GROIN_PARTS = ["Hip bone.r", "Femur.r", ADL, GRA, SAR, RF]
GROIN_FRAME = [[-0.15, -0.06, 0.55], [0.0, 0.09, 1.02]]
GROIN_SPOT = pt(ADL, [0.6, 0.3, 0.75])  # high on the inner thigh, near where it starts on the pubic bone
GROIN_PIN = pt(ADL, [0.6, 0.2, 0.75])
groin = {
    "id": "fmt-diagnose-24",
    "subtitle": "The groin pull",
    "for": "Soccer and hockey players, runners who do sprints and cuts, and anyone who tried the splits at a party; "
           "they send it to the teammate who pulled something on a quick cut "
           "(a tease and help: it names the exact muscle).",
    "hook_title": "SHARP GROIN PAIN AS YOU CHANGE DIRECTION",
    "lines": {
        "case": ["You cut hard to change direction, and something pulls.",
                 "Now it hurts high on your inner thigh, near the groin."],
        "ask": ["Which muscle is it?", "Comment your answer."],
        "reveal": ["It's C, the [adductor](ædˈʌktɚ) longus.",
                   "It pulls your leg in toward the other one.",
                   "It's the inner thigh muscle people strain most often."],
        "trap": ["The [gracilis](ɡɹəsˈɪlɪs) muscle is the trap.", "It's a thin muscle on the inner thigh too,",
                 "but people strain it much less often."],
        "send": ["Send this to the teammate who pulled something on a quick cut."],
    },
    "question": "Which muscle is it?",
    "choices": ["Rectus femoris", "Sartorius", "Adductor longus", "Gracilis"],
    "answer": "C", "trap": "D",
    "symptom_label": "HIGH ON THE INNER THIGH",
    "answer_label": "ADDUCTOR LONGUS",
    "trap_label": "TRAP: GRACILIS",
    "shows": {
        "case": show("thigh", parts=GROIN_PARTS, ghost=[SAR, RF], orient=[0, 0, -35], frame=GROIN_FRAME,
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=GROIN_SPOT, zoom=0.55,
                     **pain(GROIN_PIN, 0.009)),
        "question": show("thigh", parts=GROIN_PARTS, ghost=[SAR, RF], orient=[0, 0, -30], frame=GROIN_FRAME,
                         pin=GROIN_PIN, focus=GROIN_SPOT, zoom=0.6),
        "answer": show("thigh", parts=["Hip bone.r", "Femur.r", ADL, GRA], ghost=[GRA], orient=[0, 0, -35],
                       frame=GROIN_FRAME, tears=[{"part": ADL, "at": GROIN_SPOT, "normal": [0.26, 0, 0.97],
                                                  "gap": 0.005, "delay": 0.1}],
                       lit=[ADL], hurt=[ADL], pin=GROIN_PIN, zoom=0.5),
        "trap": show("thigh", parts=["Hip bone.r", "Femur.r", ADL, GRA], ghost=[ADL], orient=[0, 0, -35],
                     frame=GROIN_FRAME, lit=[GRA], hurt=[GRA], pin=pt(GRA, [0.5, 0.5, 0.5]),
                     focus=pt(GRA, [0.5, 0.5, 0.5]), zoom=0.6),
        "send": show("thigh", parts=["Hip bone.r", "Femur.r", ADL, GRA], ghost=[GRA], orient=[0, 0, -30],
                     frame=GROIN_FRAME, lit=[ADL], pin=GROIN_PIN, zoom=0.6),
    },
    "why": "A groin pull is a strain of the adductor muscles of the inner thigh, which pull the leg in toward the "
           "other one. It usually happens with a quick change of direction, a sprint or a kick, and is common in "
           "soccer, ice hockey and other sports with cutting and skating. It hurts high on the inner thigh, near the "
           "groin. The adductor longus is the adductor injured most often. The gracilis (D) is the trap: it's a thin "
           "muscle that also runs down the inner thigh and also adducts the hip, but it is strained much less often.",
    "hashtags": ["#groinstrain", "#soccer", "#hockey", "#anatomy", "#physicaltherapy"],
    "sources": ["https://www.ncbi.nlm.nih.gov/books/NBK557707/",
                "https://www.orthoinfo.org/en/diseases--conditions/groin-strain/",
                "https://teachmeanatomy.info/lower-limb/muscles/thigh/medial-compartment/",
                "https://www.nhs.uk/conditions/sprains-and-strains/"],
    "send": "Send this to the teammate who pulled something on a quick cut ⚽",
}

# --- 25: the rolled ankle (ATFL sprain), the fibula the trap. Dec 6 ------------------------------------------------
# Shots from the rolled and broken ankle types in fmt-types-10 (banks/types/ankle.json), which rendered well there.
import copy  # noqa: E402


def type_shot(bank, name, **extra):
    """A type's show block from an earlier Types video, as it rendered there (minus its chart-only keys)."""
    q = json.loads((ROOT / "banks" / "types" / f"{bank}.json").read_text())[0]
    s = copy.deepcopy(next(t["show"] for t in q["types"] if t["name"] == name))
    for k in ("chart_t", "chart_frame"):
        s.pop(k, None)
    return {**s, **extra}


ROLLED = type_shot("ankle", "rolled")
BROKEN = type_shot("ankle", "broken")
ANKLE_PARTS = ROLLED["parts"]
ANKLE_FRAME = ROLLED["frame"]
ATFL = "ATFL"
ATFL_BAND = copy.deepcopy(ROLLED["bands"])
ROLL = copy.deepcopy(ROLLED["moves"])
ATFL_SPOT = pt("Fibula.r", [0.2, 0.1, 0.03])  # the front of the outer ankle bump, where the ATFL starts
rolled = {
    "id": "fmt-diagnose-25",
    "subtitle": "The curb",
    "for": "Everyone: a rolled ankle is the injury nearly everyone has had (runners, basketball and soccer players, "
           "anyone in heels or on a curb); they send it to the friend who rolled their ankle and swears it's broken "
           "(help and a light tease: most rolled ankles are sprained ligaments, and it says when to get it checked).",
    "hook_title": "YOU ROLLED YOUR ANKLE STEPPING OFF A CURB",
    "lines": {
        "case": ["You step off a curb, and your foot rolls in under you.",
                 "Now the outside of your ankle swells and bruises."],
        "ask": ["Which structure did you hurt?", "Comment your answer."],
        "reveal": ["It's B, the [ATFL](ˈeɪ tˈi ˈɛf ˈɛl), a ligament on the outside of your ankle.",
                   "When your foot rolls in, it stretches or [tears](tˈɛɹz) first.",
                   "It's the ligament people sprain most."],
        "trap": ["The fibula is the trap.", "Its bump is right there, and it can break,",
                 "but most rolled ankles are sprains.",
                 "Can't take four steps on it? Get it checked."],
        "send": ["Send this to the friend who rolled their ankle and swears it's broken."],
    },
    "question": "Which structure did you hurt?",
    "choices": ["Achilles tendon", "ATFL (outer ankle ligament)", "Deltoid ligament", "Fibula (outer ankle bone)"],
    "answer": "B", "trap": "D",
    "symptom_label": "OUTSIDE OF THE ANKLE",
    "answer_label": "ATFL (ANTERIOR TALOFIBULAR LIGAMENT)",
    "trap_label": "TRAP: FIBULA",
    "shows": {
        "case": show("leg", parts=ANKLE_PARTS, orient=[0, 0, 40], frame=ANKLE_FRAME, moves=ROLL,
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=ATFL_SPOT, zoom=0.5,
                     **pain(ATFL_SPOT, 0.01)),
        "question": show("leg", parts=ANKLE_PARTS, orient=[0, 0, 30], frame=ANKLE_FRAME, pin=ATFL_SPOT,
                         focus=ATFL_SPOT, zoom=0.55),
        "answer": ROLLED,
        "trap": BROKEN,
        "send": show("leg", parts=ANKLE_PARTS, orient=[0, 0, 40], frame=ANKLE_FRAME, bands=ATFL_BAND, lit=[ATFL],
                     pin=pt(ATFL, [0.5, 0.5, 0.5]), zoom=0.5),
    },
    "why": "Most ankle sprains happen when the foot rolls inward (an inversion injury), as when stepping off a curb "
           "or landing on someone's foot. That stretches or tears the ligaments on the outside of the ankle, and the "
           "anterior talofibular ligament (ATFL), which runs from the front of the fibula's outer ankle bump to the "
           "talus, is the one injured first and most often. The outside of the ankle swells and bruises. The fibula "
           "(D) is the trap: its lower end, the lateral malleolus, is the bump right there and can break in the same "
           "kind of twist, but most rolled ankles are sprains, not fractures. Under the Ottawa ankle rules, an X-ray "
           "is advised if you can't take four steps on it, or the back edge or tip of an ankle bone is tender.",
    "hashtags": ["#anklesprain", "#rolledankle", "#sportsinjury", "#anatomy", "#physicaltherapy"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/sprained-ankle/",
                "https://www.ncbi.nlm.nih.gov/books/NBK459212/",
                "https://www.nhs.uk/conditions/sprains-and-strains/",
                "https://www.ncbi.nlm.nih.gov/books/NBK537058/"],
    "send": "Send this to the friend who rolled their ankle and swears it's broken 🦶",
}

# --- 26: the funny bone (ulnar nerve), the humerus the trap. Dec 6 --------------------------------------------------
# The nerve band from the funny bone type in fmt-types-32 (banks/types/hurt_elbow.json).
FUNNY = type_shot("hurt_elbow", "funny")
ARM_FRAME = FUNNY["frame"]
NERVE_BAND = copy.deepcopy(FUNNY["bands"])
for b in NERVE_BAND:
    b["kind"] = "nerve"
ELBOW_BUMP = pt("Humerus.r", [0.9, 0.9, 0.18])  # the inner bump (medial epicondyle), where the nerve passes behind
funny = {
    "id": "fmt-diagnose-26",
    "subtitle": "The funny bone",
    "for": "Everyone: everyone has hit their funny bone, and most people think it's a bone; anatomy students get the "
           "ulnar nerve from it. They send it to the friend who just banged their elbow on a table (a light tease "
           "with a real answer: it's not a bone at all).",
    "hook_title": "YOU HIT YOUR ELBOW AND YOUR PINKY BUZZED",
    "lines": {
        "case": ["You bang the inside of your elbow on a table.",
                 "A zing shoots down to your ring and little fingers."],
        "ask": ["What did you actually hit?", "Comment your answer."],
        "reveal": ["It's A, the ulnar nerve.",
                   "It runs behind the bony bump on the inside of your elbow,",
                   "with very little padding over it, so a knock presses it against the bone."],
        "trap": ["The humerus is the trap.", "The bump you hit is the end of the humerus,",
                 "but the zing comes from the nerve, not the bone."],
        "send": ["Send this to the friend who just hit their funny bone."],
    },
    "question": "What did you actually hit?",
    "choices": ["Ulnar nerve", "Humerus (upper arm bone)", "Radial nerve", "Ulna (forearm bone)"],
    "answer": "A", "trap": "B",
    "symptom_label": "A ZING TO THE LITTLE FINGER",
    "answer_label": "ULNAR NERVE",
    "trap_label": "TRAP: HUMERUS",
    "shows": {
        "case": show("forearm", orient=[0, 0, -130], frame=ARM_FRAME, moves=FUNNY["moves"], impacts=[0.1],
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=ELBOW_BUMP, zoom=0.5,
                     **pain(ELBOW_BUMP, 0.008)),
        "question": show("forearm", orient=[0, 0, -120], frame=ARM_FRAME, pin=ELBOW_BUMP, focus=ELBOW_BUMP,
                         zoom=0.55),
        "answer": FUNNY,
        "trap": show("forearm", orient=[0, 0, -130], frame=ARM_FRAME, bands=NERVE_BAND, ghost=["Ulnar nerve"],
                     lit=["Humerus.r"], hurt=["Humerus.r"], pin=pt("Humerus.r", [0.5, 0.5, 0.3]), zoom=0.5),
        "send": show("forearm", orient=[0, 0, -130], frame=ARM_FRAME, bands=NERVE_BAND, lit=["Ulnar nerve"],
                     pin=pt("Ulnar nerve", [0.5, 0.5, 0.5]), zoom=0.5),
    },
    "why": "The 'funny bone' isn't a bone: it's the ulnar nerve, where it passes behind the medial epicondyle (the "
           "bony bump on the inside of the elbow) at the end of the humerus. There it has little padding over it "
           "(mostly skin and fat), so a knock presses the nerve against the bone and sends a tingling, electric "
           "feeling down to the ring and little fingers, the area the ulnar nerve supplies. The humerus (B) is the "
           "trap: you do hit the end of the humerus, but the zing comes from the nerve.",
    "hashtags": ["#funnybone", "#ulnarnerve", "#anatomy", "#nursingstudent", "#physicaltherapy"],
    "sources": ["https://my.clevelandclinic.org/health/body/22432-funny-bone",
                "https://www.ncbi.nlm.nih.gov/books/NBK482515/",
                "https://www.orthoinfo.org/en/diseases--conditions/ulnar-nerve-entrapment-at-the-elbow-cubital-tunnel-syndrome/",
                "https://teachmeanatomy.info/upper-limb/nerves/ulnar-nerve/"],
    "send": "Send this to the friend who just hit their funny bone 💥",
}

# --- 27: the runner's outer knee (IT band syndrome), the LCL the trap. Dec 6 ---------------------------------------
# The IT band bands from the IT band type in banks/types/hurt_knee_2.json.
ITB = type_shot("hurt_knee_2", "itband")
LCL = "Fibular collateral ligament.r"
ITB_STILL = copy.deepcopy(ITB["bands"])  # the band on a knee that isn't bending: no moving-bone group to ride on
for b in ITB_STILL:
    for end in ("from", "to"):
        b[end].pop("group", None)
EPI_SPOT = {"xyz": [-0.1225, 0.033, 0.462]}  # just outside the lateral femoral epicondyle (the bump at the side)
itband = {
    "id": "fmt-diagnose-27",
    "subtitle": "The runner's outer knee",
    "for": "Runners and cyclists, especially anyone training for a first half marathon or marathon; they send it to "
           "the running buddy whose knee hurts on every long run (help: it names the pain and shows it's a band "
           "on the outside of the thigh, not a knee ligament).",
    "hook_title": "THE OUTSIDE OF YOUR KNEE HURTS ON LONG RUNS",
    "lines": {
        "case": ["A few miles into every run, the outside of your knee starts to hurt.",
                 "Running downhill makes it worse."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's D, the IT band.",
                   "This thick band of tissue runs down the outside of your thigh.",
                   "On long runs, it gets irritated",
                   "where it crosses the bony bump at the side of your knee."],
        "trap": ["The [LCL](ˌɛlsˌiːˈɛl) is the trap.", "It's on the outside of the knee too,",
                 "but it's usually hurt by a blow or a twist, not by miles of running."],
        "send": ["Send this to the running buddy whose knee hurts on every long run."],
    },
    "question": "Which structure is it?",
    "choices": ["Meniscus", "LCL (outer knee ligament)", "Patellar tendon", "IT band"],
    "answer": "D", "trap": "B",
    "symptom_label": "OUTSIDE OF THE KNEE",
    "answer_label": "IT BAND (ILIOTIBIAL BAND)",
    "trap_label": "TRAP: LCL",
    "shows": {
        "case": show("knee", parts=KNEE_PARTS, orient=[0, 0, 80], frame=KNEE_FRAME, moves=bends(40),
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=EPI_SPOT, zoom=0.5,
                     **pain(EPI_SPOT, 0.011)),
        "question": show("knee", parts=KNEE_PARTS, orient=[0, 0, 70], frame=KNEE_FRAME, pin=EPI_SPOT,
                         focus=EPI_SPOT, zoom=0.6),
        "answer": ITB,
        "trap": show("knee", parts=KNEE_PARTS + [LCL], orient=[0, 0, 85], frame=KNEE_FRAME, lit=[LCL], hurt=[LCL],
                     pin=pt(LCL, [0.5, 0.5, 0.5]), zoom=0.55),
        "send": show("knee", parts=KNEE_PARTS, orient=[0, 0, 80], frame=KNEE_FRAME, bands=ITB_STILL,
                     lit=["IT band", "IT band end"], pin=EPI_SPOT, focus=EPI_SPOT, zoom=0.6),
    },
    "why": "Iliotibial band syndrome is one of the most common causes of pain on the outside of the knee in "
           "runners (and cyclists). The iliotibial (IT) band is a thick band of fibrous tissue running down the "
           "outside of the thigh from the hip to just below the knee. Pain usually starts after a set distance "
           "into a run, is felt over the outer side of the knee where the band crosses the lateral femoral "
           "epicondyle (the bony bump at the side of the knee), and is often worse running downhill. The lateral "
           "collateral ligament (LCL, B) is the trap: it's also on the outside of the knee, but it's usually "
           "injured by a blow to the inside of the knee or a twist, not by repetitive running.",
    "hashtags": ["#itband", "#runnerslife", "#kneepain", "#anatomy", "#physicaltherapy"],
    "sources": ["https://www.ncbi.nlm.nih.gov/books/NBK542185/",
                "https://www.orthoinfo.org/en/diseases--conditions/collateral-ligament-injuries/",
                "https://my.clevelandclinic.org/health/diseases/17892-iliotibial-band-syndrome",
                "https://teachmeanatomy.info/lower-limb/misc/iliotibial-tract/"],
    "send": "Send this to the running buddy whose knee hurts on every long run 🏃",
}

# --- Dec 7: the study cases (fmt-diagnose-28 to 32) -------------------------------------------------------------------
# Textbook vignettes students meet in A&P, nursing, PT and pre-med (the mold of the arm abduction case, fmt-diagnose-04:
# 4.7 follows per 1K views): one classic sign, one classic mix-up as the trap. Each ends with a save line and a follow
# reason ("close"), said after the send line, and is a study video ("goal").
CLOSE = ["Save this for your clinicals.", "Follow for tomorrow's case."]
STUDY = {"goal": "study", "caption_extra": "Save this for your clinicals 📌 Follow for tomorrow's case 👀"}

# --- 28: the fall on an outstretched hand with a normal X-ray (scaphoid fracture), the radius the trap ---------------
# Shots from fmt-types-19 (break_wrist.json): its scaphoid and Colles' fracture blocks, which rendered well there.
SCAPHOID, RADIUS = "Scaphoid bone.r", "Radius.r"
SC_BREAK = type_shot("break_wrist", "scaphoid")
COLLES = type_shot("break_wrist", "colles")
SC_PARTS = SC_BREAK["parts"]
SNUFF = pt(SCAPHOID, [0.3, 0.2, 0.5])  # the scaphoid under the hollow at the base of the thumb (the snuffbox)
scaphoid = {
    "id": "fmt-diagnose-28",
    "subtitle": "The normal X-ray",
    "for": "Nursing, PT, pre-med and A&P students (the anatomical snuffbox and the scaphoid are on every upper-limb "
           "exam); they send it to the classmate who calls every fall on the hand a sprain (help and a light tease: "
           "the classic sign, and why a normal first X-ray doesn't rule it out).",
    "hook_title": "A FALL ON THE HAND, AND A NORMAL X-RAY",
    "lines": {
        "case": ["A patient falls on an outstretched hand. The wrist X-ray looks normal.",
                 "But pressing the hollow at the base of the thumb really hurts."],
        "ask": ["Which bone is most likely broken?", "Comment your answer."],
        "reveal": ["It's B, the [scaphoid](skˈæːfɔɪd), a small bone in the wrist.",
                   "Pain in that hollow, the anatomical snuffbox, is the classic sign.",
                   "This break can hide on the first X-ray, so it needs a follow-up check."],
        "trap": ["The radius is the trap.", "It's the bone people break most when they fall on a hand,",
                 "but that break is usually easy to see on an X-ray."],
        "send": ["Send this to the classmate who calls every fall a sprain."],
        "close": CLOSE,
    },
    "question": "Which bone is most likely broken?",
    "choices": ["Radius (forearm bone)", "Scaphoid", "Lunate", "Hamate"],
    "answer": "B", "trap": "A",
    "symptom_label": "HOLLOW AT THE BASE OF THE THUMB",
    "answer_label": "SCAPHOID (WRIST BONE)",
    "trap_label": "TRAP: RADIUS",
    "shows": {
        "case": show("forearm", parts=SC_PARTS, orient=[0, 0, 80], frame=WRIST_FRAME,
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=SNUFF, zoom=0.45, **pain(SNUFF, 0.01)),
        "question": show("forearm", parts=SC_PARTS, orient=[0, 0, 60], frame=WRIST_FRAME, pin=SNUFF, focus=SNUFF,
                         zoom=0.55),
        "answer": {**SC_BREAK, "hurt": []},  # the answer stays yellow (lit and hurt turns red at the break)
        "trap": COLLES,
        "send": show("forearm", parts=SC_PARTS, orient=[15, 0, 20], frame=SC_BREAK["frame"], lit=[SCAPHOID],
                     pin=SC_BREAK["pin"], zoom=0.6),
    },
    "why": "A fall on an outstretched hand followed by tenderness in the anatomical snuffbox (the hollow on the thumb "
           "side of the wrist, seen when the thumb is stretched out) is the classic sign of a scaphoid fracture. The "
           "scaphoid is the carpal bone broken most often. Its fracture may not show on the first X-ray (up to about 1 "
           "in 4 don't), so a suspected one is usually splinted and checked again with repeat X-rays or an MRI; missed, it can heal "
           "poorly because of the bone's blood supply. The radius (A) is the trap: a distal radius fracture is the "
           "most common fracture after a fall on an outstretched hand, but it is usually seen on the first X-ray.",
    "hashtags": ["#scaphoid", "#wristfracture", "#anatomy", "#nursingstudent", "#physicaltherapy"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/scaphoid-fracture-of-the-wrist/",
                "https://www.ncbi.nlm.nih.gov/books/NBK536907/",
                "https://www.nhs.uk/conditions/broken-wrist/",
                "https://www.orthoinfo.org/en/diseases--conditions/distal-radius-fractures-broken-wrist/"],
    "send": "Send this to the classmate who calls every fall a sprain 🖐️",
    **STUDY,
}

# --- 29: the knee that swells slowly and locks (meniscus tear), the ACL the trap; the reverse of 23 ------------------
# Shots from the knee hit (fmt-types-17): its meniscus tear and ACL tear blocks (as in fmt-diagnose-23).
MEN_TEAR = type_shot("hurt_knee", "meniscus")
ACL_TORN = type_shot("hurt_knee", "acl")
JOINT_LINE = pt(MM, [1.0, 0.5, 0.5])  # the inner edge of the knee joint, over the medial meniscus (+x is medial)
STUCK = [{"parts": ["Tibia.r", "Fibula.r", MM, LM], "pivot": KNEE_AXIS,  # bends, then stops short of straight
          "keys": [[0, 0, 0, 0], [0.8, 50, 0, 0], [1.6, 18, 0, 0], [1.9, 20, 0, 0], [2.2, 18, 0, 0],
                   [2.5, 20, 0, 0], [2.8, 18, 0, 0]]}]
locking = {
    "id": "fmt-diagnose-29",
    "subtitle": "The knee that locks",
    "for": "Nursing, PT and pre-med students and athletes (ACL vs meniscus is the classic knee mix-up on exams and "
           "sidelines); they send it to the teammate whose knee keeps catching after a twist (help: slow swelling "
           "and locking point to the meniscus, and a locked knee needs a doctor).",
    "hook_title": "THE KNEE SWELLED SLOWLY, AND NOW IT LOCKS",
    "lines": {
        "case": ["A soccer player twists a knee. It swells slowly over the next day or two.",
                 "Now it catches, and sometimes locks so it won't straighten."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's D, the [meniscus](mənˈɪskəs), a rubbery cushion inside your knee.",
                   "A torn flap can catch between the bones and lock the knee.",
                   "A knee that locks should be checked by a doctor."],
        "trap": ["The [ACL](ˌeɪsˌiːˈɛl) is the trap.", "It usually tears with a pop, and swells within hours.",
                 "Slow swelling and locking point to the [meniscus](mənˈɪskəs)."],
        "send": ["Send this to the teammate whose knee keeps catching."],
        "close": CLOSE,
    },
    "question": "Which structure is it?",
    "choices": ["ACL", "MCL", "Kneecap (patella)", "Meniscus"],
    "answer": "D", "trap": "A",
    "symptom_label": "SLOW SWELLING, THEN LOCKING",
    "answer_label": "MENISCUS (KNEE CUSHION)",
    "trap_label": "TRAP: ACL",
    "shows": {
        "case": show("knee", parts=ACL_PARTS, smooth=[MM, LM], ghost=["Femur.r", ACL, PCL], orient=[0, 0, 40],
                     frame=ACL_FRAME, moves=STUCK, pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=JOINT_LINE,
                     zoom=0.5, **pain(JOINT_LINE, 0.009)),
        "question": show("knee", parts=ACL_PARTS, smooth=[MM, LM], ghost=["Femur.r", ACL, PCL], orient=[0, 0, 30],
                         frame=ACL_FRAME, pin=JOINT_LINE, focus=JOINT_LINE, zoom=0.55),
        "answer": {**MEN_TEAR, "hurt": []},
        "trap": ACL_TORN,
        "send": show("knee", parts=["Tibia.r", "Fibula.r", MM, LM], smooth=[MM, LM], orient=[62, 0, 0],
                     frame=MEN_TEAR["frame"], lit=[MM], pin=MEN_TEAR["pin"], zoom=0.8),
    },
    "why": "A meniscus tear often follows a twist on a bent knee. The pain may be mild at first, and the swelling and "
           "stiffness usually build gradually over two to three days. A torn piece can catch in the joint, so the "
           "knee clicks, catches or locks and may not straighten fully; a knee that locks should be checked by a "
           "doctor. The ACL (A) is the trap: an ACL tear typically comes with a pop, quick swelling within a few "
           "hours (bleeding into the joint) and a knee that gives way.",
    "hashtags": ["#meniscus", "#kneeinjury", "#anatomy", "#physicaltherapy", "#nursingstudent"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/meniscus-tears/",
                "https://www.ncbi.nlm.nih.gov/books/NBK430695/",
                "https://www.orthoinfo.org/en/diseases--conditions/anterior-cruciate-ligament-acl-injuries/",
                "https://www.nhs.uk/conditions/knee-pain/"],
    "send": "Send this to the teammate whose knee keeps catching ⚽",
    **STUDY,
}

# --- 30: inner elbow pain in someone who doesn't golf (golfer's elbow: the wrist flexors), the extensors the trap --
# The mirror of 09 (tennis elbow); the golfer's elbow block from fmt-types-32 (hurt_elbow.json).
GOLFER = type_shot("hurt_elbow", "golfer")
golfer = {
    "id": "fmt-diagnose-30",
    "subtitle": "Golfer's elbow, no golf",
    "for": "Nursing, PT, pre-med and A&P students (medial vs lateral epicondyle, flexors vs extensors, is a classic "
           "exam pair), plus lifters and climbers; they send it to their lab partner before the upper-limb practical "
           "(help: one picture settles which bump is which).",
    "hook_title": "INNER ELBOW PAIN, AND THEY'VE NEVER GOLFED",
    "lines": {
        "case": ["A patient's inner elbow hurts every time they grip something.",
                 "They've never played golf."],
        "ask": ["Which tendons are irritated?", "Comment your answer."],
        "reveal": ["It's A, the wrist flexor tendons.",
                   "The muscles that bend your wrist start on the inner elbow bump.",
                   "That's golfer's elbow, and anyone who grips a lot can get it."],
        "trap": ["The wrist extensor tendons are the trap.",
                 "They start on the outer bump. That's tennis elbow."],
        "send": ["Send this to your lab partner before the elbow practical."],
        "close": CLOSE,
    },
    "question": "Which tendons are irritated?",
    "choices": ["Wrist flexor tendons", "Wrist extensor tendons", "Biceps tendon", "Triceps tendon"],
    "answer": "A", "trap": "B",
    "symptom_label": "INSIDE OF THE ELBOW",
    "answer_label": "WRIST FLEXORS (INNER BUMP)",
    "trap_label": "TRAP: WRIST EXTENSORS",
    "shows": {
        "case": show("elbow", orient=[0, 0, -75], frame=ELBOW_WIDE, pin={"part": "pain", "at": [0.5, 0.5, 0.5]},
                     focus=MEDIAL, zoom=0.75, **pain(MEDIAL, 0.01)),
        "question": show("elbow", orient=[0, 0, -40], frame=ELBOW_WIDE, pin=MEDIAL, focus=MEDIAL, zoom=0.8),
        "answer": {**GOLFER, "hurt": []},
        "trap": show("elbow", orient=[0, 0, 90], frame=ELBOW_FRAME, lit=[ECRB, ECRL], hurt=[ECRB, ECRL],
                     ghost=[BR, FCR], pin=LATERAL, zoom=0.62),
        "send": show("elbow", orient=[0, 0, -70], frame=ELBOW_FRAME, lit=[FCR], ghost=[ECRB, ECRL, BR], pin=MEDIAL,
                     zoom=0.95),
    },
    "why": "Pain on the inner side of the elbow, worse with gripping, is medial epicondylitis (\"golfer's elbow\"): "
           "the tendons of the forearm muscles that bend the wrist (the wrist flexors, with pronator teres) start "
           "together on the medial epicondyle, the bony bump on the inside of the elbow, and overuse irritates them "
           "there. Despite the name, it isn't limited to golfers; repeated gripping, throwing and "
           "lifting can cause it. The wrist extensor tendons (B) are the trap: they start on the lateral "
           "epicondyle, the outer bump, and that is lateral epicondylitis (\"tennis elbow\").",
    "hashtags": ["#golferselbow", "#elbowpain", "#anatomy", "#physicaltherapy", "#nursingstudent"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/golfers-elbow-medial-epicondylitis/",
                "https://www.ncbi.nlm.nih.gov/books/NBK557471/",
                "https://www.orthoinfo.org/en/diseases--conditions/tennis-elbow-lateral-epicondylitis/",
                "https://teachmeanatomy.info/upper-limb/muscles/anterior-forearm/"],
    "send": "Send this to your lab partner before the elbow practical 💪",
    **STUDY,
}

# --- 31: the teen's sore bump below the knee (Osgood-Schlatter), the patellar tendon (jumper's knee) the trap -------
# The teen knee bump block from fmt-types-39 (hurt_knee_2.json), its bump lit as the answer.
OSG = type_shot("hurt_knee_2", "osgood")
BUMP = {"xyz": [-0.0855, -0.011, 0.392]}  # the tibial tuberosity, the bump on the front of the shin under the kneecap
OSG_STILL = copy.deepcopy(OSG)
OSG_STILL.pop("moves")
for b in OSG_STILL["blobs"]:
    b["at"].pop("group", None)
OSG_STILL["pin"] = BUMP
OSG_BAND = OSG["bands"]
PT_TOP = pt(PT, [0.5, 0.0, 0.85])  # the top of the tendon, at the bottom of the kneecap: where jumper's knee hurts
osgood = {
    "id": "fmt-diagnose-31",
    "subtitle": "The teen knee bump",
    "for": "Nursing, PT, pre-med and A&P students (Osgood-Schlatter vs jumper's knee is a classic pediatric "
           "exam pair), and parents of teen athletes; they send it to their study group, or to the parent of a "
           "kid in a growth spurt who rubs a bump below the knee (help: it names it, and shows why the bump forms).",
    "hook_title": "A 13-YEAR-OLD WITH A SORE BUMP BELOW THE KNEE",
    "lines": {
        "case": ["A thirteen-year-old in a growth spurt plays basketball every day.",
                 "Now a bump at the top of the shin, just below the knee, hurts after jumping."],
        "ask": ["Where is the problem?", "Comment your answer."],
        "reveal": ["It's C, the shin bone growth plate, at the bump below the knee.",
                   "The kneecap tendon pulls on it with every jump, and it gets sore.",
                   "That's [Osgood-Schlatter](ˈɑzɡʊd ʃlˈæɾɚ) disease."],
        "trap": ["The [patellar](pətˈɛlɚ) tendon is the trap.",
                 "Jumper's knee hurts higher up, at the bottom of the kneecap."],
        "send": ["Send this to your study group before the peds exam."],
        "close": CLOSE,
    },
    "question": "Where is the problem?",
    "choices": ["Kneecap (patella)", "Meniscus", "Shin bone growth plate", "Patellar tendon"],
    "answer": "C", "trap": "D",
    "symptom_label": "SORE BUMP AT THE TOP OF THE SHIN",
    "answer_label": "TIBIAL TUBEROSITY (GROWTH PLATE)",
    "trap_label": "TRAP: PATELLAR TENDON",
    "shows": {
        "case": show("knee", parts=KNEE_PARTS, orient=[0, 0, 70], frame=OSG["frame"], moves=bends(50, n=3),
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=BUMP, zoom=0.5, **pain(BUMP, 0.009)),
        "question": show("knee", parts=KNEE_PARTS, orient=[0, 0, 60], frame=OSG["frame"], pin=BUMP, focus=BUMP,
                         zoom=0.55),
        "answer": {**OSG_STILL, "orient": [0, 0, 55], "lit": ["Bump"], "hurt": []},  # the tendon (unlit) and its bump
        "trap": show("knee", parts=KNEE_PARTS, orient=[0, 0, 60], frame=OSG["frame"], bands=OSG_BAND,
                     lit=[PT], hurt=[PT], pin=PT_TOP, zoom=0.5),
        "send": {**OSG_STILL, "orient": [0, 0, 60], "lit": ["Bump"], "hurt": [], "zoom": 0.6},
    },
    "why": "A painful, tender bump at the top of the shin, just below the knee, in a growing child or teen who runs "
           "and jumps is the classic picture of Osgood-Schlatter disease: during growth spurts the patellar tendon pulls on the "
           "growth plate at the tibial tuberosity (the bump at the top of the shin bone), which gets irritated, "
           "sore and sometimes swollen; it hurts with running, jumping and kneeling, and usually settles once "
           "growth ends. The patellar tendon (D) is the trap: patellar tendinitis (jumper's knee) hurts higher up, "
           "where the tendon attaches to the bottom of the kneecap.",
    "hashtags": ["#osgoodschlatter", "#kneepain", "#anatomy", "#physicaltherapy", "#nursingstudent"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/osgood-schlatter-disease-knee-pain/",
                "https://www.ncbi.nlm.nih.gov/books/NBK441941/",
                "https://www.nhs.uk/conditions/osgood-schlatter-disease/",
                "https://www.ncbi.nlm.nih.gov/books/NBK532969/"],
    "send": "Send this to your study group before the peds exam 🏀",
    **STUDY,
}

# --- 32: one sore spot on a runner's shin, even at rest (tibial stress fracture), shin splints the trap; after 21 ---
# The stress fracture block from fmt-types-33 (break_leg.json), without its final break; 21's shin-splints strip.
STRESS = type_shot("break_leg", "stress")
STRESS.pop("tears")
SPOT = {"xyz": [-0.079, 0.015, 0.1945]}  # the crack, on the lower shin bone
STRESS_PARTS = SHIN_PARTS
spot = {
    "id": "fmt-diagnose-32",
    "subtitle": "One spot on the shin",
    "for": "Runners, new military recruits, dancers, and nursing, PT and pre-med students (shin splints vs stress "
           "fracture is the classic overuse mix-up); they send it to the running friend who keeps running on a sore "
           "shin (protect: one sore spot, even at rest, needs a doctor).",
    "hook_title": "A RUNNER'S SHIN HURTS IN ONE TINY SPOT",
    "lines": {
        "case": ["A runner's shin hurts in one spot you can cover with a fingertip.",
                 "Now it aches even at rest, and at night."],
        "ask": ["What's the most likely cause?", "Comment your answer."],
        "reveal": ["It's B, the stress fracture: a tiny crack in the shin bone.",
                   "Pain in one spot you can press, even at rest, is the warning sign.",
                   "Get a spot like that checked by a doctor."],
        "trap": ["Shin splints are the trap.", "They hurt along a longer stretch of the inner shin,",
                 "and the pain usually eases with rest."],
        "send": ["Send this to the friend who keeps running through shin pain."],
        "close": CLOSE,
    },
    "question": "What's the most likely cause?",
    "choices": ["Calf strain", "Stress fracture", "Shin splints", "Compartment syndrome"],
    "answer": "B", "trap": "C",
    "symptom_label": "ONE SPOT ON THE SHIN",
    "answer_label": "STRESS FRACTURE (TIBIA)",
    "trap_label": "TRAP: SHIN SPLINTS",
    "shows": {
        "case": show("leg", parts=SHIN_PARTS, orient=[0, 0, -40], pin={"part": "pain", "at": [0.5, 0.5, 0.5]},
                     focus=SPOT, zoom=0.42, **pain(SPOT, 0.007)),
        "question": show("leg", parts=SHIN_PARTS, orient=[0, 0, -30], pin=SPOT, focus=SPOT, zoom=0.5),
        "answer": STRESS,
        "trap": show("leg", parts=SHIN_PARTS, orient=[0, 0, -40], pin={"part": "pain2", "at": [0.5, 0.5, 0.5]},
                     focus=SHIN_MID, zoom=0.42, **strip(SHIN_EDGE)),
        "send": show("leg", parts=["Tibia.r", "Fibula.r", "Talus.r"], orient=[0, 0, 30], cracks=STRESS["cracks"],
                     lit=["Tibia.r"], pin=SPOT, focus=SPOT, zoom=0.4),
    },
    "why": "A stress fracture is a tiny crack in a bone from repeated force, common in the shin bone (tibia) of "
           "runners who increase their training too quickly. The pain is in one spot that is tender to press, gets "
           "worse with activity, and can come to ache even at rest or at night; a spot like that should be checked "
           "by a doctor. Shin splints (C) are the trap: medial tibial stress syndrome hurts along a longer stretch "
           "of the inner edge of the tibia, and usually eases with rest.",
    "hashtags": ["#stressfracture", "#shinsplints", "#runner", "#anatomy", "#physicaltherapy"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/stress-fractures/",
                "https://www.orthoinfo.org/en/diseases--conditions/shin-splints/",
                "https://www.ncbi.nlm.nih.gov/books/NBK554538/",
                "https://www.nhs.uk/conditions/stress-fracture/"],
    "send": "Send this to the friend who keeps running through shin pain 🏃",
    **STUDY,
}

# --- 34: pain shooting from the lower back down one leg (a herniated disc on a nerve root: sciatica), a hamstring
# strain the trap. Dec 12, a study partner to "Top 5 sports hardest on your lower back" (fmt-types-100). The answer and
# send shots are the herniated disc of fmt-types-11 (back.json), which rendered well there.
DISC_SHOT = type_shot("back", "disc")
LEG_BACK = [[-0.19, -0.08, 0.0], [0.02, 0.13, 1.0]]  # the right leg from the hip bone to the heel, from behind
GASTRO = "Lateral head of gastrocnemius muscle.r"
SCIATIC_PATH = [pt("Hip bone.r", [0.45, 1.0, 0.3]), pt(BFL, [0.5, 1.0, 0.85]), pt(BFL, [0.5, 1.0, 0.55]),
                pt(BFL, [0.5, 1.0, 0.25]), pt(GASTRO, [0.5, 1.0, 0.7]), pt(GASTRO, [0.5, 1.0, 0.3]),
                pt("Calcaneus.r", [0.0, 0.8, 0.5])]  # buttock, back of the thigh, calf, outer heel
sciatica = {
    "id": "fmt-diagnose-34",
    "subtitle": "Back pain that runs down the leg",
    "for": "Adults with back pain (very common), lifters and desk workers, and nursing, PT and pre-med students "
           "(sciatica from a herniated disc vs a hamstring strain is a classic case); they send it to the friend or "
           "parent whose back pain shoots down their leg (help: it names where the problem really is, and the "
           "warning signs that mean the ER).",
    "hook_title": "PAIN SHOOTS FROM YOUR BACK DOWN YOUR LEG",
    "lines": {
        "case": ["Pain shoots from your lower back down the back of one leg, past the knee.",
                 "Your foot tingles, and it's worse when you sit or bend."],
        "ask": ["Where is the problem?", "Comment your answer."],
        "reveal": ["It's D, the spinal disc. One in your lower back has herniated.",
                   "It presses on a nerve root, and pain runs down the sciatic nerve.",
                   "Numb around your bottom, or bladder trouble? Go to the ER."],
        "trap": ["The hamstring muscle is the trap.",
                 "A strain hurts in the back of the thigh, often after a sprint,",
                 "and it usually won't make your foot tingle."],
        "send": ["Send this to the friend whose back pain shoots down their leg."],
        "close": CLOSE,
    },
    "question": "Where is the problem?",
    "choices": ["Hamstring muscle", "Hip joint", "Sacroiliac joint", "Spinal disc"],
    "answer": "D", "trap": "A",
    "symptom_label": "PAIN DOWN THE BACK OF THE LEG",
    "answer_label": "HERNIATED DISC ON A NERVE ROOT",
    "trap_label": "TRAP: HAMSTRING STRAIN",
    "shows": {
        "case": show("hamstring", orient=[0, 0, 180], frame=LEG_BACK, pin={"part": "pain3", "at": [0.5, 0.5, 0.5]},
                     focus=pt(BFL, [0.5, 1.0, 0.4]), zoom=0.95, **strip(SCIATIC_PATH, 0.011)),
        "question": show("hamstring", orient=[0, 0, 160], frame=LEG_BACK, pin=pt(BFL, [0.5, 1.0, 0.6]), zoom=0.95),
        "answer": DISC_SHOT,
        "trap": show("hamstring", orient=[0, 0, 160], frame=THIGH_FRAME, lit=[BFL], hurt=[BFL],
                     ghost=OTHER_MUSCLES(BFL), pin=pt(BFL, [0.5, 1.0, 0.6]), zoom=0.62),
        "send": {**DISC_SHOT, "zoom": DISC_SHOT.get("zoom", 0.5) * 1.15},
    },
    "why": "Sciatica is pain along the path of the sciatic nerve: from the lower back through the buttock and down "
           "the back of the leg, often below the knee, sometimes with numbness or tingling in the leg or foot. The "
           "most common cause is a herniated disc in the lower back: the soft center of a disc pushes out through "
           "its tough outer ring and presses on a nerve root that helps form the sciatic nerve. The pain is often "
           "worse with sitting, bending or coughing. Numbness in the groin or around the buttocks, or new bladder or "
           "bowel trouble, is an emergency (cauda equina syndrome): go to the ER. A hamstring strain (A) is the trap: "
           "it hurts in the back of the thigh, often after a sprint or a sudden stretch, and usually doesn't "
           "cause tingling in the foot.",
    "hashtags": ["#sciatica", "#backpain", "#herniateddisc", "#anatomy", "#physicaltherapy"],
    "sources": ["https://www.nhs.uk/conditions/sciatica/",
                "https://www.orthoinfo.org/en/diseases--conditions/herniated-disk-in-the-lower-back/",
                "https://www.ncbi.nlm.nih.gov/books/NBK507908/",
                "https://www.orthoinfo.org/en/diseases--conditions/hamstring-muscle-injuries/"],
    "send": "Send this to the friend whose back pain shoots down their leg ⚡",
    **STUDY,
}

# --- 35: the kneecap that slid out (lateral patellar dislocation), the ACL the trap. Dec 13 --------------------------
# A sequel to fmt-diagnose-23 ("The pop", the ACL), a hit on TikTok: the same twist and pop, a different answer.
# Shots: the slipped kneecap from the knee hit (fmt-types-17, banks/types/hurt_knee.json), plus a drawn MPFL (the
# ligament on the kneecap's inner side, which the atlas lacks) that tears as the kneecap slides out to the lateral
# side (-x on this right knee; +x is medial). The trap shot is fmt-diagnose-23's torn ACL.
SLIP = type_shot("hurt_knee", "dislocation")
MPFL = "MPFL"
MPFL_BAND = {"name": MPFL, "from": {"xyz": [-0.064, -0.02, 0.452]}, "to": {"xyz": [-0.043, 0.012, 0.468]},
             "width": 0.016, "thick": 0.004}  # forward of the trochlea (the first try, at y -0.006, was buried in it)
# torn near the thigh bone, so the long stub rides out with the kneecap and shows beside it (the first stills had
# the tear in the middle: the kneecap's stub hid behind the kneecap)
MPFL_TEAR = {"part": MPFL, "at": pt(MPFL, [0.7, 0.5, 0.5]), "normal": [1, 0.4, 0], "groups": [1, 0], "gap": 0.006,
             "delay": 0.18}
SLIP_TORN = {**SLIP, "bands": SLIP["bands"] + [MPFL_BAND], "tears": [MPFL_TEAR], "lit": ["Patella.r"],
             "hurt": [MPFL], "pin": pt("Patella.r", [0.0, 0.0, 0.5]), "orient": [0, 0, 10], "zoom": 0.6}
CAP_SIDE = pt("Patella.r", [0.0, 0.2, 0.5])  # the kneecap's outer edge, where it ends up
kneecap = {
    "id": "fmt-diagnose-35",
    "subtitle": "The kneecap that slid out",
    "for": "Teen athletes (basketball, soccer, dance, gymnastics), their parents and coaches (a dislocated kneecap is "
           "most common in teens), and PT, athletic-training and nursing students (patellar dislocation vs an ACL "
           "tear is a classic twist-and-pop case); they send it to the teammate whose kneecap slipped out and back "
           "(protect: it still needs a doctor after it slides back, and the trap shows why it isn't the ACL).",
    "hook_title": "YOU TWISTED AND YOUR KNEE LOOKED WRONG",
    "lines": {
        "case": ["You twist on a bent knee and feel a pop.",
                 "Your knee looks out of shape, then clunks back as you straighten it."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's C, the kneecap, pushed out of its groove on the thigh bone.",
                   "It almost always goes outward, tearing a ligament on its inner side.",
                   "Get it checked by a doctor, even after it slides back."],
        "trap": ["The [ACL](ˌeɪsˌiːˈɛl) is the trap.", "A twist and a pop fit it too,",
                 "but an ACL tear is deep inside the knee, and the kneecap stays in place."],
        "send": ["Send this to the teammate whose kneecap slipped out and back."],
        "close": CLOSE,
    },
    "question": "Which structure is it?",
    "choices": ["MCL", "ACL", "Kneecap (patella)", "Meniscus"],
    "answer": "C", "trap": "B",
    "symptom_label": "A POP, THEN A KNEE OUT OF SHAPE",
    "answer_label": "KNEECAP (PATELLA) DISLOCATED",
    "trap_label": "TRAP: ACL",
    "shows": {
        # the twist only (the kneecap stays put until the answer, so the case doesn't give it away)
        "case": show("knee", parts=KNEE_PARTS, orient=[0, 0, 10], frame=KNEE_FRAME,
                     moves=[{**TWIST[0], "parts": ["Tibia.r", "Fibula.r"]}],
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=CAP_FRONT, zoom=0.6,
                     **pain(CAP_FRONT, 0.014)),
        "question": show("knee", parts=KNEE_PARTS, orient=[0, 0, 25], frame=KNEE_FRAME, bands=SLIP["bands"],
                         pin=CAP_FRONT, zoom=0.75),
        "answer": SLIP_TORN,
        "trap": show("knee", parts=ACL_PARTS, smooth=[MM, LM], ghost=["Femur.r"], orient=[0, 0, -25],
                     frame=ACL_FRAME, moves=TWIST, spans=ACL_SPANS, tears=ACL_TEAR, lit=[ACL], hurt=[ACL],
                     pin=ACL_PIN, zoom=0.4),
        "send": {**SLIP_TORN, "orient": [0, 0, 25], "zoom": 0.7},
    },
    "why": "A twist on a bent knee (often with the foot planted) can push the kneecap (patella) out of its groove at "
           "the end of the thigh bone (femur). A dislocated kneecap almost always slides to the outside (laterally), "
           "and the knee looks deformed; it often slips back into place by itself as the leg is straightened. In "
           "most first-time dislocations the medial patellofemoral ligament (MPFL), on the kneecap's inner side, "
           "tears. It is most common in teenagers and young adults. Even if it goes back in, it should be checked by a doctor (the "
           "joint surfaces can be damaged). The ACL (B) is the trap: a non-contact twist with a pop is also the "
           "classic ACL story, but the ACL is a ligament deep inside the knee joint, and the kneecap stays in its "
           "groove.",
    "hashtags": ["#kneecap", "#patellardislocation", "#kneeinjury", "#anatomy", "#physicaltherapy"],
    "sources": ["https://www.msdmanuals.com/professional/injuries-poisoning/dislocations/patellar-dislocations",
                "https://www.nhs.uk/conditions/dislocated-kneecap/",
                "https://www.orthoinfo.org/diseases--conditions/unstable-kneecap/",
                "https://pmc.ncbi.nlm.nih.gov/articles/PMC7747126"],
    "send": "Send this to the teammate whose kneecap slipped out and back 🦵",
    **STUDY,
}

# --- 36: the fall onto the point of the shoulder (a separated shoulder: the AC joint), a dislocated shoulder the trap.
# Dec 17. The reverse of 22 (where the AC joint was the trap). Shots from fmt-types-18 (hurt_shoulder.json): its
# separation (the shoulder blade and arm drop, the AC ligament band tears) and dislocation blocks.
SEP = type_shot("hurt_shoulder", "separation")
DISL = type_shot("hurt_shoulder", "dislocation")
AC_SPOT = pt("Clavicle.r", [0.02, 0.6, 0.8])  # the outer end of the collarbone, where the AC ligament starts
separated = {
    "id": "fmt-diagnose-36",
    "subtitle": "The bump on top of the shoulder",
    "for": "Hockey, football and rugby players, cyclists and mountain bikers, anyone who has fallen onto a shoulder, "
           "and PT, athletic-training and nursing students (separated vs dislocated shoulder is a classic mix-up); "
           "they send it to the teammate who calls every shoulder injury dislocated (help and a light tease: "
           "it shows they're two different joints).",
    "hook_title": "YOU FELL ON YOUR SHOULDER. NOW THERE'S A BUMP",
    "lines": {
        "case": ["You fall straight onto the point of your shoulder.",
                 "Now there's a painful bump on top of your shoulder."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's B, the [AC](ˈeɪ sˈi) joint, on top of your shoulder.",
                   "That's where your collarbone meets your shoulder blade.",
                   "The fall stretches or [tears](tˈɛɹz) the ligaments holding your collarbone.",
                   "That's a separated shoulder.",
                   "The end of the collarbone can stick up as a bump."],
        "trap": ["The shoulder socket is the trap.",
                 "A dislocation pops the ball of your arm bone out of that socket,",
                 "usually out the front."],
        "send": ["Send this to the teammate who calls every shoulder injury dislocated."],
        "close": CLOSE,
    },
    "question": "Which structure is it?",
    "choices": ["Rotator cuff", "AC joint", "Labrum", "Shoulder socket (dislocation)"],
    "answer": "B", "trap": "D",
    "symptom_label": "A BUMP ON TOP AFTER A FALL",
    "answer_label": "AC JOINT (SEPARATED SHOULDER)",
    "trap_label": "TRAP: DISLOCATED SHOULDER",
    "shows": {
        # the drop only (no ligament drawn yet, so the case doesn't give the answer away)
        "case": show("shoulder", parts=["Clavicle.r", "Scapula.r", "Humerus.r"], orient=[0, 0, -20], frame=SH_WIDE,
                     moves=copy.deepcopy(SEP["moves"]), pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=AC_SPOT,
                     zoom=0.55, **pain(AC_SPOT, 0.012)),
        "question": show("shoulder", parts=["Clavicle.r", "Scapula.r", "Humerus.r"], orient=[10, 0, -30],
                         frame=SH_WIDE, pin=AC_SPOT, focus=AC_SPOT, zoom=0.6),
        "answer": SEP,
        "trap": {**DISL, "hurt": ["Humerus.r"]},
        "send": {**SEP, "orient": [0, 0, -10], "zoom": 0.7},
    },
    "why": "A fall straight onto the point of the shoulder (common in contact sports such as hockey, football and rugby, "
           "and in falls from a bike) drives the "
           "shoulder blade's acromion down and can injure the acromioclavicular (AC) joint, where the collarbone "
           "(clavicle) meets the acromion of the shoulder blade (scapula). The ligaments that hold the collarbone "
           "to the shoulder blade stretch or tear: this is a shoulder separation, or separated shoulder. In more "
           "severe ones the shoulder drops and the outer end of the collarbone looks like it sticks up as a bump on top. The "
           "shoulder socket, a dislocated shoulder (D), is the trap: it's a different joint, the glenohumeral (ball-and-socket) joint, "
           "where the ball at the top of the arm bone (humerus) comes out of the shoulder blade's socket, usually "
           "out the front.",
    "hashtags": ["#separatedshoulder", "#shoulderinjury", "#sportsinjury", "#anatomy", "#physicaltherapy"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/shoulder-separation/",
                "https://www.orthoinfo.org/diseases--conditions/dislocated-shoulder",
                "https://www.healthline.com/health/arthritis/acromioclavicular-joint-separation"],
    "send": "Send this to the teammate who calls every shoulder injury dislocated 💪",
    **STUDY,
}

# --- 37: the ski fall that yanks the thumb outward (skier's thumb: the thumb's UCL), the scaphoid the trap. Dec 17.
# Ski season (and the same fall on any hand). Shots: the skier's thumb block from fmt-types-38 (hurt_hand.json: the
# thumb bends out, the UCL band tears) and 28's scaphoid break (fmt-types-19) as the trap.
SKIER = type_shot("hurt_hand", "skier")
UCL_SPOT = {"xyz": [-0.3096, -0.0508, 0.8138]}  # the middle of SKIER's UCL band, on the thumb's base knuckle
skier = {
    "id": "fmt-diagnose-37",
    "subtitle": "The ski fall thumb",
    "for": "Skiers and snowboarders heading out this winter (and anyone who falls on a hand while gripping something), "
           "plus PT, athletic-training and nursing students (skier's thumb vs a scaphoid fracture is a classic fall-"
           "on-the-hand case); they send it to the friend going skiing this winter (protect: it shows the injury "
           "people shrug off as a sprained thumb, and to get it checked).",
    "hook_title": "YOU FELL SKIING AND YOUR THUMB WENT SIDEWAYS",
    "lines": {
        "case": ["You fall on your hand while gripping a ski pole.",
                 "Your thumb gets yanked out to the side.",
                 "Now its base is swollen, and pinching feels weak."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's D, the thumb ligament called the [UCL](jˈu sˈi ˈɛl).",
                   "It steadies the knuckle at the base of your thumb,",
                   "on the side facing your index finger.",
                   "This injury is called skier's thumb.", "Get it checked by a doctor."],
        "trap": ["The [scaphoid](skˈæːfɔɪd) is the trap.", "A fall on your hand can break it too,",
                 "but it's a wrist bone, below the thumb, not in the thumb's knuckle."],
        "send": ["Send this to the friend going skiing this winter."],
        "close": CLOSE,
    },
    "question": "Which structure is it?",
    "choices": ["Scaphoid", "Thumb tendons", "Median nerve", "Thumb ligament (UCL)"],
    "answer": "D", "trap": "A",
    "symptom_label": "SWOLLEN THUMB BASE, WEAK PINCH",
    "answer_label": "THUMB UCL (SKIER'S THUMB)",
    "trap_label": "TRAP: SCAPHOID",
    "shows": {
        # the thumb yanked out only (no ligament drawn yet, so the case doesn't give the answer away)
        "case": show("hand", orient=SKIER["orient"], frame=SKIER["frame"], moves=copy.deepcopy(SKIER["moves"]),
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=UCL_SPOT, zoom=0.45,
                     **pain(UCL_SPOT, 0.006)),
        "question": show("hand", orient=[0, 0, 45], frame=SKIER["frame"], pin=UCL_SPOT, focus=UCL_SPOT, zoom=0.5),
        "answer": SKIER,
        "trap": SC_BREAK,
        "send": {**SKIER, "orient": [0, 0, 45], "zoom": 0.55},
    },
    "why": "Skier's thumb is an injury to the ulnar collateral ligament (UCL) of the thumb's metacarpophalangeal joint, "
           "the knuckle at the base of the thumb. The UCL sits on the side of that joint facing the index finger, and "
           "it stretches or tears when the thumb is forced outward, away from the hand, as in a fall while gripping a "
           "ski pole. The base of the thumb swells and hurts, and pinching or gripping is weak. It should be checked "
           "by a doctor, because a complete tear may not heal well on its own. The scaphoid (A) is the trap: a fall "
           "on the hand can also break this wrist bone, but its tender spot is in the wrist, in the hollow below the "
           "thumb (the anatomical snuffbox), not at the thumb's base knuckle.",
    "hashtags": ["#skiersthumb", "#skiing", "#thumbinjury", "#anatomy", "#physicaltherapy"],
    "sources": ["https://www.msdmanuals.com/professional/injuries-poisoning/sprains-and-other-soft-tissue-injuries/ulnar-collateral-ligament-sprains",
                "https://www.merckmanuals.com/en-ca/professional/injuries-poisoning/fractures/scaphoid-navicular-fractures",
                "https://www.gloshospitals.nhs.uk/our-services/services-we-offer/trauma-orthopaedics/hand-clinic/hand-trauma/ulnar-collateral-ligament-ucl-injury-of-thumb/"],
    "send": "Send this to the friend going skiing this winter ⛷️",
    **STUDY,
}

# --- 40: the lunge that pops the calf (tennis leg: the inner head of the gastrocnemius), the Achilles tendon the trap.
# Dec 18. A leg case after the broken-leg hit (fmt-types-33), for racquet and pickleball players. The calf shots are on
# the hamstring model (it has both gastrocnemius heads with the leg bones); the trap is 19's Achilles on the foot model.
MG, LG = "Medial head of gastrocnemius muscle.r", "Lateral head of gastrocnemius muscle.r"
CALF_FRAME = [[-0.16, -0.06, 0.12], [0.0, 0.1, 0.5]]
MG_LOW = pt(MG, [0.5, 1.0, 0.1])  # the bottom of the inner head, where the muscle blends into its tendon
CALF_GHOST = [n for n in PARTS["hamstring"] if "muscle" in n and n != MG]
tennis_leg = {
    "id": "fmt-diagnose-40",
    "subtitle": "The lunge that pops your calf",
    "for": "Tennis, pickleball, squash and badminton players (often 30s to 50s, the age it hits most), weekend "
           "athletes, and PT, athletic-training and nursing students (tennis leg vs an Achilles rupture is a classic "
           "calf-pop case); they send it to their tennis or pickleball partner (a tease and a heads-up: it names the "
           "'someone kicked me' pop and says where it really is).",
    "hook_title": "YOU LUNGED, AND YOUR CALF POPPED",
    "lines": {
        "case": ["A tennis player lunges for a ball and feels a pop,",
                 "like a kick to the back of the calf.",
                 "Now the inner calf hurts and swells, and they limp."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's C, the calf muscle: the inner head of the [gastrocnemius](ɡˌæstɹɑknˈimiəs).",
                   "It [tears](tˈɛɹz) where the muscle blends into its tendon,", "in the calf, above the Achilles.",
                   "This injury is called tennis leg.", "Get it checked by a doctor."],
        "trap": ["The Achilles tendon is the trap.", "It can snap with the same kick-like pop,",
                 "but lower down, just above the heel."],
        "send": ["Send this to your tennis or pickleball partner."],
        "close": CLOSE,
    },
    "question": "Which structure is it?",
    "choices": ["Achilles tendon", "Hamstring", "Calf muscle (gastrocnemius)", "Shin bone (tibia)"],
    "answer": "C", "trap": "A",
    "symptom_label": "A POP IN THE CALF, THEN A LIMP",
    "answer_label": "INNER CALF MUSCLE (TENNIS LEG)",
    "trap_label": "TRAP: ACHILLES TENDON",
    "shows": {
        "case": show("hamstring", orient=[0, 0, 160], frame=CALF_FRAME, ghost=[n for n in CALF_GHOST if n != LG],
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=MG_LOW, zoom=0.6, **pain(MG_LOW, 0.011)),
        "question": show("hamstring", orient=[0, 0, 170], frame=CALF_FRAME, pin=MG_LOW, focus=MG_LOW, zoom=0.75),
        "answer": show("hamstring", orient=[0, 0, 160], frame=CALF_FRAME, lit=[MG], ghost=CALF_GHOST,
                       pin=MG_LOW, focus=pt(MG, [0.5, 0.5, 0.35]), zoom=0.6),
        "trap": show("foot", orient=[0, 0, -140], frame=FOOT_FRAME, hurt=[ACH], ghost=[PF], pin=ACH_LOW,
                     focus=pt(ACH, [0.5, 0.5, 0.4]), zoom=0.6),
        "send": show("hamstring", orient=[0, 0, 170], frame=CALF_FRAME, lit=[MG], ghost=CALF_GHOST, pin=MG_LOW,
                     zoom=0.85),
    },
    "why": "Tennis leg is a tear of the calf muscle, most often the inner (medial) head of the gastrocnemius where it "
           "joins its tendon (the musculotendinous junction, or the aponeurosis between it and the soleus), from a sudden push-off or lunge with the knee straight and the "
           "ankle bent up, as in tennis and other racquet sports; it is most common in middle-aged players. People "
           "often feel a sudden pop or a feeling of being kicked or hit in the calf, then pain, swelling and bruising "
           "in the inner calf and trouble walking. The Achilles tendon (A) is the trap: an Achilles rupture can also "
           "feel like a kick, but lower, at the back of the leg just above the heel, not in the calf muscle. Both "
           "should be checked by a doctor.",
    "hashtags": ["#tennisleg", "#calfstrain", "#pickleball", "#anatomy", "#physicaltherapy"],
    "sources": ["https://radiopaedia.org/articles/tennis-leg",
                "https://www.ncbi.nlm.nih.gov/books/NBK534766/",
                "https://pubmed.ncbi.nlm.nih.gov/9514167/",
                "https://www.orthoinfo.org/en/diseases--conditions/achilles-tendon-rupture-torn-achilles-tendon/"],
    "send": "Send this to your tennis or pickleball partner 🎾",
    **STUDY,
}

# --- 41: pain at the bottom edge of the kneecap in a jumper (patellar tendinopathy, jumper's knee), the kneecap
# (runner's knee) the trap. Dec 19. The reverse of 31: the same rendered knee blocks (fmt-types-39's tendon band), the
# tendon's top lit as the answer, the kneecap lit as the trap.
PATELLA_FRONT = pt("Patella.r", [0.5, 0.0, 0.5])
jumpers = {
    "id": "fmt-diagnose-41",
    "subtitle": "The jumper's sore spot",
    "for": "Volleyball and basketball players (and the people who play with them), plus nursing, PT, athletic-training "
           "and A&P students (jumper's knee vs runner's knee is a classic exam pair). Players send it to the teammate "
           "who rubs the bottom of their kneecap after every game (help: it names the spot), and students send it to "
           "their study group before the musculoskeletal exam.",
    "hook_title": "A VOLLEYBALL PLAYER WITH PAIN JUST BELOW THE KNEECAP",
    "lines": {
        "case": ["A college volleyball player jumps hundreds of times a week.",
                 "Now the bottom edge of the kneecap hurts after landing."],
        "ask": ["Where is the problem?", "Comment your answer."],
        "reveal": ["It's B, the [patellar](pətˈɛlɚ) tendon, where it starts at the bottom of the kneecap.",
                   "All those jumps and landings overload it, and it gets sore.",
                   "That's jumper's knee."],
        "trap": ["The kneecap is the trap.",
                 "Runner's knee aches around or under the kneecap,",
                 "not at the tendon below it."],
        "send": ["Send this to the teammate who rubs their knee after every game."],
        "close": CLOSE,
    },
    "question": "Where is the problem?",
    "choices": ["Meniscus", "Patellar tendon", "Kneecap (patella)", "Shin bone growth plate"],
    "answer": "B", "trap": "C",
    "symptom_label": "PAIN AT THE BOTTOM OF THE KNEECAP",
    "answer_label": "PATELLAR TENDON",
    "trap_label": "TRAP: KNEECAP (RUNNER'S KNEE)",
    "shows": {
        "case": show("knee", parts=KNEE_PARTS, orient=[0, 0, 70], frame=OSG["frame"], moves=bends(50, n=3),
                     bands=OSG_BAND, pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=PT_TOP, zoom=0.5,
                     **pain(PT_TOP, 0.009)),
        "question": show("knee", parts=KNEE_PARTS, orient=[0, 0, 60], frame=OSG["frame"], bands=OSG_BAND, pin=PT_TOP,
                         focus=PT_TOP, zoom=0.55),
        "answer": show("knee", parts=KNEE_PARTS, orient=[0, 0, 60], frame=OSG["frame"], bands=OSG_BAND,
                       lit=[PT], hurt=[PT], pin=PT_TOP, zoom=0.5),
        "trap": show("knee", parts=KNEE_PARTS, orient=[0, 0, 40], frame=OSG["frame"], bands=OSG_BAND,
                     lit=["Patella.r"], hurt=["Patella.r"], pin=PATELLA_FRONT, zoom=0.5),
        "send": show("knee", parts=KNEE_PARTS, orient=[0, 0, 70], frame=OSG["frame"], bands=OSG_BAND, lit=[PT],
                     pin=PT_TOP, zoom=0.6),
    },
    "why": "Pain at the bottom edge of the kneecap, where the patellar tendon starts, brought on by jumping and "
           "landing, is the classic picture of patellar tendinopathy (\"jumper's knee\"): repeated loading of the "
           "tendon, as in volleyball and basketball, overloads it; it is common in jumping sports. The "
           "kneecap (C) is the trap: patellofemoral pain syndrome (\"runner's knee\") is a duller ache around or "
           "under the kneecap, not focal tenderness at the tendon just below it.",
    "hashtags": ["#jumpersknee", "#kneepain", "#volleyball", "#anatomy", "#physicaltherapy"],
    "sources": ["https://www.ncbi.nlm.nih.gov/books/NBK532969/",
                "https://www.orthoinfo.org/en/diseases--conditions/patellar-tendinitis/",
                "https://www.orthoinfo.org/en/diseases--conditions/patellofemoral-pain-syndrome/"],
    "send": "Send this to the teammate who rubs their knee after every game 🏐",
    **STUDY,
}

# --- 42: an 11-year-old's sore heel after games (Sever's disease, the heel growth plate), the Achilles the trap. Dec 22.
# The heel sibling of 31 (Osgood-Schlatter); the foot shots of 19 (Achilles), with a thin disc at the back of the heel
# bone for the growth plate where the tendon attaches.
SEV = pt("Calcaneus.r", [0.5, 0.97, 0.5])  # the back of the heel bone, where the Achilles tendon attaches
ACH_MID = pt(ACH, [0.5, 0.6, 0.45])  # the tendon itself, above the heel
PLATE = {"blobs": [{"name": "Growth plate", "at": SEV, "size": [0.012, 0.0035, 0.013], "kind": "disc"}]}
severs = {
    "id": "fmt-diagnose-42",
    "subtitle": "The kid's sore heel",
    "for": "Parents of kids who play soccer, basketball and other running sports (ages about 8 to 14), coaches, plus "
           "nursing, PT, pre-med and A&P students (Sever's vs Achilles tendinitis is a classic pediatric pair, the heel "
           "sibling of Osgood-Schlatter). Parents send it to the parent whose kid limps after running (help: it names "
           "the pain and says it's the growth plate), and students send it to their study group before the peds exam.",
    "hook_title": "AN 11-YEAR-OLD WITH HEEL PAIN AFTER EVERY GAME",
    "lines": {
        "case": ["An eleven-year-old plays soccer four days a week.",
                 "Now the back of the heel hurts after games, and they limp."],
        "ask": ["Where is the problem?", "Comment your answer."],
        "reveal": ["It's A, the heel growth plate.",
                   "In a growth spurt, the Achilles tendon pulls on it, and it gets sore.",
                   "This is called [Sever's](sˈivɚz) disease."],
        "trap": ["The Achilles tendon is the trap.",
                 "It does the pulling, but the sore spot is the growth plate."],
        "send": ["Send this to the parent whose kid limps after running."],
        "close": CLOSE,
    },
    "question": "Where is the problem?",
    "choices": ["Heel growth plate", "Achilles tendon", "Plantar fascia", "Ankle ligament"],
    "answer": "A", "trap": "B",
    "symptom_label": "BACK OF THE HEEL HURTS AFTER GAMES",
    "answer_label": "HEEL GROWTH PLATE (SEVER'S)",
    "trap_label": "TRAP: ACHILLES TENDON",
    "shows": {
        "case": show("foot", orient=[0, 0, -140], frame=FOOT_FRAME, ghost=[PF],
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=SEV, zoom=0.5, **pain(SEV, 0.009)),
        "question": show("foot", orient=[0, 0, -125], frame=FOOT_FRAME, ghost=[PF], pin=SEV, zoom=0.85),
        "answer": show("foot", orient=[0, 0, -140], frame=FOOT_FRAME, ghost=[PF], lit=["Growth plate"],
                       hurt=["Growth plate"], pin=SEV, focus=SEV, zoom=0.55, **PLATE),
        "trap": show("foot", orient=[0, 0, -140], frame=FOOT_FRAME, ghost=[PF], lit=[ACH], hurt=[ACH], pin=ACH_MID,
                     focus=pt(ACH, [0.5, 0.5, 0.4]), zoom=0.6),
        "send": show("foot", orient=[0, 0, -130], frame=FOOT_FRAME, ghost=[PF], lit=["Growth plate"], pin=SEV, zoom=0.9,
                     **PLATE),
    },
    "why": "Sever's disease (calcaneal apophysitis) is irritation of the growth plate at the back of the heel bone, where "
           "the Achilles tendon attaches, in active, growing children, most often around ages 8 to 14. During growth "
           "spurts the Achilles tendon pulls on the growth plate, which gets sore; running and jumping sports such as soccer make "
           "it worse, it can cause limping, and it usually goes away once the growth plate closes. The Achilles tendon "
           "(B) is the trap: it does the pulling, but in a growing child heel pain at that spot usually comes from the "
           "growth plate.",
    "hashtags": ["#seversdisease", "#heelpain", "#youthsoccer", "#anatomy", "#physicaltherapy"],
    "sources": ["https://www.orthoinfo.org/diseases--conditions/severs-disease/",
                "https://my.clevelandclinic.org/health/diseases/21176-severs-disease-calcaneal-apophysitis",
                "https://www.msdmanuals.com/home/children-s-health-issues/bone-disorders-in-children/sever-disease",
                "https://www.nemours.org/kidshealth/parents/articles/severs-disease.html"],
    "send": "Send this to the parent whose kid limps after running ⚽",
    **STUDY,
}

# --- 43: the shoulder that won't lift, even when someone else lifts it (frozen shoulder: the joint capsule), a torn
# rotator cuff the trap. Dec 24. A movement case (Dec 23 priority: movements beat names): the arm lifts and stops short
# twice; the teaching point is active vs passive motion (a cuff tear usually lets someone else lift the arm; a frozen
# shoulder doesn't). The capsule is four wide straps from the socket's rim to the arm bone's neck, a sleeve over the ball (the atlas has no capsule); the trap is
# fmt-types-18's cuff tear.
STUCK = [{"parts": ["Humerus.r"], "pivot": {"fit": "Humerus.r", "at": [0.9, 0.5, 0.92], "r": 0.02},
          "keys": [[0, 0, 0, 0], [0.4, 0, 0, 0], [1.2, 0, 26, 0], [1.4, 0, 23, 0], [1.6, 0, 26, 0], [2.3, 0, 0, 0],
                   [2.8, 0, 0, 0], [3.6, 0, 26, 0], [3.8, 0, 23, 0], [4.0, 0, 26, 0], [4.8, 0, 0, 0]]}]
JOINT = pt("Humerus.r", [0.85, 0.5, 0.93])  # the ball of the arm bone, against the socket
# Box corners read from the meshes (Blender under the studio lock, Dec 24): the ball's centre (-0.1678, 0.0267, 1.3826),
# radius 0.0223; the socket faces it from about x -0.147.
HUM_BOX = [[-0.2488, 0.0013, 1.087], [-0.1446, 0.0536, 1.4046]]
SCAP_BOX = [[-0.1736, -0.0013, 1.2543], [-0.0606, 0.1128, 1.4178]]


def at_xyz(part, box, p):
    """A point given in body metres, as fractions of the part's box (so it snaps to the part and rides its group)."""
    return pt(part, [round((v - lo) / (hi - lo), 3) for v, lo, hi in zip(p, *box)])


RIM = {"top": (-0.148, 0.032, 1.405), "bottom": (-0.148, 0.032, 1.362), "front": (-0.148, 0.013, 1.385),
       "back": (-0.148, 0.051, 1.385)}  # the socket's rim
NECK = {"top": (-0.181, 0.027, 1.399), "bottom": (-0.178, 0.027, 1.354), "front": (-0.181, 0.005, 1.376),
        "back": (-0.181, 0.049, 1.376)}  # the arm bone's neck, just past the ball
CAPS = [f"Joint capsule {k}" for k in RIM]
CAPSULE = {"bands": [{"name": f"Joint capsule {k}", "from": at_xyz("Scapula.r", SCAP_BOX, RIM[k]),
                      "to": at_xyz("Humerus.r", HUM_BOX, NECK[k]), "width": 0.03, "thick": 0.003, "kind": "ligament"}
                     for k in RIM]}
SH_BONES = ["Clavicle.r", "Scapula.r", "Humerus.r"]
frozen = {
    "id": "fmt-diagnose-43",
    "subtitle": "The shoulder that won't lift",
    "for": "Adults in their 40s to 60s and their families, plus PT, OT, nursing and A&P students (active vs passive "
           "range of motion, frozen shoulder vs a torn rotator cuff, is a classic exam and clinic distinction). They "
           "send it to the friend or parent who has had a stiff, painful shoulder for months (help: it names the "
           "difference and the try-it test), and students send it to their study partner.",
    "hook_title": "YOUR ARM WON'T GO ALL THE WAY UP, EVEN WITH HELP",
    "lines": {
        "case": ["Over a few months, your shoulder got painful and stiff.",
                 "Now it's hard to lift your arm out to the side.",
                 "Even when a friend lifts it for you, it won't go all the way up."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's D, the joint capsule.",
                   "The capsule wrapped around your shoulder joint thickens and tightens.",
                   "This is called frozen shoulder."],
        "trap": ["A torn rotator cuff is the trap.",
                 "With a tear, lifting the arm yourself can be hard,",
                 "but someone else can usually still lift it for you."],
        "send": ["Send this to the friend whose shoulder has been stiff for months."],
        "close": CLOSE,
    },
    "question": "Which structure is it?",
    "choices": ["Rotator cuff", "Labrum", "AC joint", "Joint capsule"],
    "answer": "D", "trap": "A",
    "symptom_label": "STIFF, EVEN WHEN SOMEONE LIFTS IT",
    "answer_label": "JOINT CAPSULE (FROZEN SHOULDER)",
    "trap_label": "TRAP: TORN ROTATOR CUFF",
    "shows": {
        "case": show("shoulder", parts=SH_BONES, orient=[0, 0, -20], frame=SH_WIDE, moves=copy.deepcopy(STUCK),
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=JOINT, zoom=0.55, **pain(JOINT, 0.012)),
        "question": show("shoulder", parts=SH_BONES, orient=[10, 0, -30], frame=SH_WIDE, pin=JOINT, focus=JOINT,
                         zoom=0.6),
        "answer": show("shoulder", parts=SH_BONES, orient=[0, 0, -20], frame=SH_WIDE, moves=copy.deepcopy(STUCK),
                       lit=CAPS, hurt=CAPS, pin=JOINT, focus=JOINT, zoom=0.6, **CAPSULE),
        "trap": {**type_shot("hurt_shoulder", "cuff"), "hurt": ["Supraspinatus muscle.r"]},
        "send": show("shoulder", parts=SH_BONES, orient=[0, 0, -10], frame=SH_WIDE, lit=CAPS, pin=JOINT,
                     focus=JOINT, zoom=0.7, **CAPSULE),
    },
    "why": "Frozen shoulder (adhesive capsulitis) is pain and stiffness in the shoulder joint that comes on gradually: "
           "the connective-tissue capsule around the ball-and-socket (glenohumeral) joint thickens and tightens, so "
           "the arm can't move fully, not even when someone else moves it for you. It is most common between about "
           "40 and 60, more often in women and in people with diabetes. A torn rotator cuff (A) is the trap: a tear "
           "can make lifting the arm yourself weak and painful, because a tendon is torn, but someone else can usually "
           "still move it for you. Not medical advice: a shoulder that stays stiff and "
           "painful should be checked by a doctor or physical therapist.",
    "hashtags": ["#frozenshoulder", "#shoulderpain", "#physicaltherapy", "#anatomy", "#nursingstudent"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/frozen-shoulder/",
                "https://my.clevelandclinic.org/health/diseases/15359-frozen-shoulder",
                "https://www.ncbi.nlm.nih.gov/books/NBK532955/",
                "https://www.orthoinfo.org/en/diseases--conditions/rotator-cuff-tears/"],
    "send": "Send this to the friend whose shoulder has been stiff for months 💪",
    **STUDY,
}

# --- 44: a pop near the shoulder, then a low bulge in the arm (long head of biceps tendon tear: the "Popeye" sign),
# the distal biceps tendon the trap. Dec 25. Model arm_mm. Both shots tear the atlas biceps itself: the answer at the
# shoulder (the tendon's top stays, the lower piece slides down), the trap at the elbow (the muscle lifts only by the tear's
# gap and the stubs drop: a bigger lift arched the shoulder tendons over the collarbone, flagged by the muted test). Boxes read from arm_mm.blend under the studio lock (Dec 25).
LHB, SHB, BRA = "Long head of biceps brachii muscle.r", "Short head of biceps brachii muscle.r", "Brachialis muscle.r"
LHB_BOX = [[-0.2375, -0.0084, 1.0508], [-0.1423, 0.0413, 1.4079]]
ARM_PARTS = ["Clavicle.r", "Scapula.r", "Humerus.r", "Radius.r", "Ulna.r", LHB, SHB, BRA]
ARM_FRAME = [[-0.27, -0.03, 1.0], [-0.1, 0.06, 1.44]]
GROOVE = at_xyz(LHB, LHB_BOX, (-0.172, 0.01, 1.345))  # the tendon at the front of the shoulder, just above the tear
LOW_END = at_xyz(LHB, LHB_BOX, (-0.234, 0.017, 1.075))  # the tendon's elbow end
DROP = [{"parts": [], "pivot": {"xyz": [-0.2, 0.01, 1.2]},  # the torn muscle sliding down toward the elbow
         "keys": [[0, 0, 0, 0], [0.3, 0, 0, 0], [0.9, 0, 0, 0, 0, -0.005, -0.028], [4.0, 0, 0, 0, 0, -0.005, -0.028]]}]
SAG = [{"parts": [], "pivot": {"xyz": [-0.23, 0.015, 1.07]},  # torn at the elbow: the stubs drop back from the muscle
        "keys": [[0, 0, 0, 0], [0.3, 0, 0, 0], [0.9, 0, 0, 0, 0, 0, -0.02], [4.0, 0, 0, 0, 0, 0, -0.02]]}]
TOP_TEAR = {"tears": [{"part": LHB, "at": {"xyz": [-0.18, 0.005, 1.33]}, "normal": [0, 0, 1], "groups": [0, 1],
                       "gap": 0.006, "delay": 0.3}]}
LOW_TEARS = {"tears": [{"part": LHB, "at": {"xyz": [-0.23, 0.015, 1.09]}, "normal": [0, 0, 1], "groups": [0, 1],
                        "gap": 0.005, "delay": 0.3},
                       {"part": SHB, "at": {"xyz": [-0.21, 0.015, 1.135]}, "normal": [0, 0, 1], "groups": [0, 1],
                        "gap": 0.005, "delay": 0.3}]}
popeye = {
    "id": "fmt-diagnose-44",
    "subtitle": "The pop and the low bulge",
    "for": "Gym-goers and adults over 40 who lift, move furniture or do manual work, plus PT, nursing, pre-med and A&P "
           "students (a tear at the shoulder vs at the elbow, and which way the muscle bunches, is a classic exam "
           "point). They send it to the gym friend who lifts too heavy (a tease, and a real answer for what that bulge "
           "means), and students send it to their study partner.",
    "hook_title": "A POP IN YOUR SHOULDER, THEN A BULGE IN YOUR ARM",
    "lines": {
        "case": ["You lift something heavy and feel a pop near your shoulder.",
                 "Now there's a bulge in your arm, just above your elbow."],
        "ask": ["Which tendon tore?", "Comment your answer."],
        "reveal": ["It's C, the long head of biceps tendon.",
                   "It tore at your shoulder, so the biceps slid down and bunched up.",
                   "That bulge is called the Popeye sign."],
        "trap": ["The distal biceps tendon is the trap.",
                 "If it tears all the way at the elbow,", "the muscle can bunch up toward the shoulder."],
        "send": ["Send this to the gym friend who lifts too heavy."],
        "close": CLOSE,
    },
    "question": "Which tendon tore?",
    "choices": ["Rotator cuff", "Distal biceps tendon", "Long head of biceps", "Triceps tendon"],
    "answer": "C", "trap": "B",
    "symptom_label": "A POP, THEN A LOW BULGE",
    "answer_label": "LONG HEAD OF BICEPS (POPEYE SIGN)",
    "trap_label": "TRAP: DISTAL BICEPS TENDON",
    "shows": {
        "case": show("arm_mm", parts=ARM_PARTS, orient=[0, 0, 25], frame=ARM_FRAME,
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=GROOVE, zoom=0.6, **pain(GROOVE, 0.009)),
        "question": show("arm_mm", parts=ARM_PARTS, orient=[0, 0, 15], frame=ARM_FRAME, pin=GROOVE, zoom=0.9),
        "answer": show("arm_mm", parts=ARM_PARTS, orient=[0, 0, 25], frame=ARM_FRAME, moves=copy.deepcopy(DROP),
                       lit=[LHB], hurt=[LHB], ghost=[SHB], ghost_alpha=0.6, pin=GROOVE, zoom=0.85, **copy.deepcopy(TOP_TEAR)),
        "trap": show("arm_mm", parts=ARM_PARTS, orient=[0, 0, 25], frame=ARM_FRAME, moves=copy.deepcopy(SAG),
                     lit=[LHB, SHB], hurt=[LHB, SHB], ghost=[BRA], pin=LOW_END, focus={"xyz": [-0.225, 0.015, 1.12]}, zoom=0.75,
                     **copy.deepcopy(LOW_TEARS)),
        "send": show("arm_mm", parts=ARM_PARTS, orient=[0, 0, 20], frame=ARM_FRAME, moves=copy.deepcopy(DROP),
                     lit=[LHB], ghost=[SHB], ghost_alpha=0.6, pin=GROOVE, zoom=0.95, **copy.deepcopy(TOP_TEAR)),
    },
    "why": "A tear of the long head of the biceps tendon at the shoulder (a proximal biceps tendon tear) is the most "
           "common kind of biceps tendon tear. It can happen suddenly, when lifting something too heavy, or over time "
           "from wear, and may cause sudden, sharp pain in the upper arm, sometimes with a pop or snap, and bruising "
           "down the upper arm. The loose muscle can slide down and bunch up, a bulge in the upper arm above the elbow "
           "called the \"Popeye\" muscle or deformity. Because the short head still attaches the biceps at the shoulder, "
           "most people can still use the muscle, though some strength can be lost. The distal biceps tendon (B) is "
           "the trap: if it tears completely at the elbow, the muscle can bunch up toward the shoulder instead. Not "
           "medical advice: a sudden pop with a new bulge should be checked by a doctor.",
    "hashtags": ["#biceps", "#popeye", "#gym", "#anatomy", "#physicaltherapy"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/biceps-tendon-tear-at-the-shoulder",
                "https://www.orthoinfo.org/en/diseases--conditions/biceps-tendon-tear-at-the-elbow/",
                "https://my.clevelandclinic.org/health/diseases/biceps-tendon-rupture",
                "https://www.msdmanuals.com/professional/injuries-poisoning/sprains-and-other-soft-tissue-injuries/biceps-tendon-tears"],
    "send": "Send this to the gym friend who lifts too heavy 💪",
    **STUDY,
}

# --- 45: inner knee pain on the stairs, a little below the joint (pes anserine bursitis), the medial meniscus the trap.
# Dec 25. Model leg_mm for the three tendons (sartorius, gracilis, semitendinosus) and a bursa disc on the tibia under
# their insertion; the trap is 29's meniscus tear block (knee). Boxes read from leg_mm.blend under the studio lock.
SAR, GRA, SEMT = "Sartorius muscle.r", "Gracilis muscle.r", "Semitendinosus muscle.r"
TIB_BOX = [[-0.1158, -0.0051, 0.0752], [-0.0373, 0.063, 0.4332]]
PES_TENDONS = [SAR, GRA, SEMT]
KNEE_PARTS = ["Femur.r", "Tibia.r", "Fibula.r", "Patella.r", *PES_TENDONS]
KNEE_SIDE = [[-0.125, -0.045, 0.27], [-0.005, 0.075, 0.53]]
PES_SPOT = at_xyz("Tibia.r", TIB_BOX, (-0.052, 0.014, 0.37))  # the upper inner shin, under the three tendons
BURSA = {"blobs": [{"name": "Bursa", "at": PES_SPOT, "size": [0.005, 0.014, 0.018], "kind": "disc"}]}
pes = {
    "id": "fmt-diagnose-45",
    "subtitle": "The inner knee on the stairs",
    "for": "Runners and people in their 40s to 60s with achy knees (and their families), plus PT, nursing and A&P "
           "students (the pes anserinus mnemonic and joint-line vs below-the-joint pain are exam classics). They "
           "send it to the friend whose inner knee hurts on the stairs (help: it names the spot), and students send "
           "it to their study group for the mnemonic.",
    "hook_title": "THE INSIDE OF YOUR KNEE HURTS ON THE STAIRS",
    "lines": {
        "case": ["The inside of your knee hurts on the stairs.",
                 "But the sore spot is a little below the joint, on your upper inner shin."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's B, the [pes](pˈɛs) [anserine](ˈænsəɹˌaɪn) [bursa](bˈɜːɹsə).",
                   "It's a small cushion under three tendons that join on your inner shin.",
                   "To remember them: Say Grace before Tea.",
                   "[Sartorius](sɑːɹtˈɔːɹiəs), gracilis, semitendinosus."],
        "trap": ["The medial meniscus is the trap.",
                 "It often causes tenderness along the joint line."],
        "send": ["Send this to the friend whose inner knee hurts on the stairs."],
        "close": CLOSE,
    },
    "question": "Which structure is it?",
    "choices": ["Medial meniscus", "Pes anserine bursa", "MCL", "Patellar tendon"],
    "answer": "B", "trap": "A",
    "symptom_label": "INNER KNEE, BELOW THE JOINT",
    "answer_label": "PES ANSERINE BURSA",
    "trap_label": "TRAP: MEDIAL MENISCUS",
    "shows": {
        "case": show("leg_mm", parts=KNEE_PARTS, orient=[0, 0, -60], frame=KNEE_SIDE,
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=PES_SPOT, zoom=0.6, **pain(PES_SPOT, 0.009)),
        "question": show("leg_mm", parts=KNEE_PARTS, orient=[0, 0, -70], frame=KNEE_SIDE, pin=PES_SPOT,
                         focus=PES_SPOT, zoom=0.9),
        "answer": show("leg_mm", parts=KNEE_PARTS, orient=[0, 0, -75], frame=KNEE_SIDE, lit=[*PES_TENDONS, "Bursa"],
                       ghost=PES_TENDONS, ghost_alpha=0.45, hurt=["Bursa"], pin=PES_SPOT, focus=PES_SPOT, zoom=0.7,
                       **BURSA),  # the tendons see-through, so the bursa reads as under them
        "trap": MEN_TEAR,
        "send": show("leg_mm", parts=KNEE_PARTS, orient=[0, 0, -65], frame=KNEE_SIDE, lit=[*PES_TENDONS, "Bursa"],
                     pin=PES_SPOT, focus=PES_SPOT, zoom=0.95, **BURSA),
    },
    "why": "Pes anserine bursitis is irritation of the bursa, a small fluid-filled sac, between the shinbone (tibia) and "
           "the tendons of three muscles, the sartorius, gracilis and semitendinosus, which join and attach on the "
           "inner side of the shin just below the knee (the pes anserinus, Latin for \"goose's foot\"). It causes pain "
           "and tenderness on the inner knee a few centimetres below the joint (patient guides say about 2 to 3 inches), "
           "often worse climbing stairs; it is common in runners and in people with knee osteoarthritis. A medial "
           "meniscus tear (A) is the trap: it often causes tenderness along the inner joint line. To remember "
           "the three tendons: \"Say Grace before Tea\" (Sartorius, Gracilis, semiTendinosus). Not medical advice: "
           "knee pain that doesn't settle should be checked by a doctor or physical therapist.",
    "hashtags": ["#kneepain", "#pesanserine", "#anatomy", "#physicaltherapy", "#nursingstudent"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/pes-anserine-knee-tendon-bursitis",
                "https://my.clevelandclinic.org/health/diseases/pes-anserine-bursitis",
                "https://pmc.ncbi.nlm.nih.gov/articles/PMC4968491",
                "https://pmc.ncbi.nlm.nih.gov/articles/PMC4515488/"],
    "send": "Send this to the friend whose inner knee hurts on the stairs 🦵",
    **STUDY,
}

# --- 46: a ball hits a straight fingertip and the tip droops (mallet finger: the extensor tendon at the fingertip), the
# flexor tendon (jersey finger) the trap. Dec 26. Model hand_mm, the middle finger. The atlas extensor digitorum stops at
# the middle knuckle, so the tendon's last stretch, along the back of the middle bone to the base of the fingertip bone,
# is a drawn band that tears as the tip drops (move group 1). The back of the finger is +y/-z here (the extensor sits
# about 5 mm that way from the bone at the middle knuckle). Points read from hand_mm.blend under the studio lock, Dec 26.
M_DIST = "Distal phalanx of third finger of hand.r"
M_EDC, M_FDP = "Extensor digitorum muscle.r", "Flexor digitorum profundus muscle.r"
M_BONES = ["Radius.r", "Ulna.r", "Capitate bone.r", "Hamate bone.r", "Lunate bone.r", "Pisiform bone.r",
           "Scaphoid bone.r", "Trapezium bone.r", "Trapezoid bone.r", "Triquetrum bone.r",
           *[f"{n} metacarpal bone.r" for n in ("First", "Second", "Third", "Fourth", "Fifth")],
           "Proximal phalanx of first finger of hand.r", "Distal phalanx of first finger of hand.r",
           *[f"{k} phalanx of {f} finger of hand.r" for f in ("second", "third", "fourth", "fifth")
             for k in ("Proximal", "Middle", "Distal")]]
M_ONE = [b for b in M_BONES if "phalanx" not in b or "third finger" in b]  # only the middle finger's bones,
# so no other finger hides it (seen from the side, the ring and little fingers covered it in the first stills)
M_FRAME = [[-0.3, -0.1, 0.69], [-0.26, -0.04, 0.75]]  # the middle finger from its middle knuckle to the tip
M_TIP_SPOT = {"xyz": [-0.2851, -0.0780, 0.7078]}       # the back of the fingertip's knuckle (DIP)
FDP_BOX = [[-0.317, -0.0881, 0.7115], [-0.2105, 0.034, 1.0765]]
M_FDP_END = at_xyz(M_FDP, FDP_BOX, (-0.2848, -0.0835, 0.7135))  # the flexor's end, palm side of that knuckle
M_DROOP = [{"parts": [M_DIST], "pivot": {"xyz": [-0.2851, -0.0809, 0.7099]},
            "keys": [[0, 0, 0, 0], [0.3, 0, 0, 0], [0.46, -40, 0, 0], [4.0, -40, 0, 0]],
            "axes": {"x": [{"part": "Second metacarpal bone.r", "at": [0.5, 0.5, 0.0], "snap": False},
                           {"part": "Fifth metacarpal bone.r", "at": [0.5, 0.5, 0.0], "snap": False}],
                     "z": [{"part": M_DIST, "at": [0.5, 0.5, 0.0], "snap": False},
                           {"part": "Capitate bone.r", "at": [0.5, 0.5, 0.5], "snap": False}]}}]
M_HELD = copy.deepcopy(M_DROOP)
M_HELD[0]["keys"] = [[0, -40, 0, 0], [4.0, -40, 0, 0]]  # already drooping (the question)
M_BAND = "Extensor tendon"
# the band 6.5 mm (middle knuckle) and 5.5 mm (fingertip bone's base) out from the bones' axis: closer in, it sank
# into the middle bone's back in the first stills
M_TENDON = {"bands": [{"name": M_BAND, "from": {"xyz": [-0.2809, -0.0567, 0.7280]},
                       "to": {"xyz": [-0.2853, -0.0790, 0.7054], "group": 1}, "width": 0.0045, "thick": 0.0024}],
            "tears": [{"part": M_BAND, "at": {"xyz": [-0.2851, -0.0766, 0.7066]}, "normal": [-0.13, -0.69, -0.71],
                       "groups": [1, 0], "gap": 0.0015, "delay": 0.4}]}  # the normal points at the tip: that half rides the tip (group 1)
# view(-90, 10, 131.7): the finger in profile, swung about the left-right line so its back faces up and the tip droops
# down (the hand hangs palm forward, so the bare side view had the palm up); M_SIDE2 is view(-70, 15, 131.7)
M_SIDE, M_SIDE2 = [131.7, 10.0, -90.0], [136.94, 14.08, -69.35]
M_PALM = [10.0, 0.0, 0.0]
M_PALM_BOX = [[-0.35, -0.12, 0.69], [-0.21, 0.0, 0.86]]  # the hand, thumb to fingertips


def xyz_pt(p):
    return {"xyz": list(p)}
  # view(0, 10): the palm, all four flexor tendons
mallet = {
    "id": "fmt-diagnose-46",
    "subtitle": "The fingertip that droops",
    "for": "Anyone who plays basketball, volleyball or catch (and their parents), plus PT, athletic-training and "
           "nursing students (mallet vs jersey finger, which tendon fails by what the tip can't do, is a classic). "
           "They send it to the friend who jams their fingers playing ball (help: a drooping tip needs a splint, "
           "not tape and waiting), and students send it to their study group.",
    "hook_title": "A BALL HIT YOUR FINGERTIP. NOW IT DROOPS",
    "lines": {
        "case": ["A ball hits the tip of your straight finger.",
                 "Now the tip droops,", "and you can't straighten it on your own."],
        "ask": ["Which structure is it?", "Comment your answer."],
        "reveal": ["It's D, the extensor tendon at your fingertip.",
                   "It runs along the back of your finger and straightens the tip.",
                   "When it tears, the tip droops.",
                   "This is called mallet finger.", "Get it checked by a doctor right away."],
        "trap": ["The flexor tendon is the trap.", "It's on the palm side, and it bends the tip.",
                 "If it tears, the tip won't bend on its own."],
        "send": ["Send this to the friend who jams their fingers playing ball."],
        "close": CLOSE,
    },
    "question": "Which structure is it?",
    "choices": ["Flexor tendon", "Middle knuckle ligament", "Finger nerve", "Extensor tendon"],
    "answer": "D", "trap": "A",
    "symptom_label": "THE TIP DROOPS, WON'T STRAIGHTEN",
    "answer_label": "EXTENSOR TENDON (MALLET FINGER)",
    "trap_label": "TRAP: FLEXOR TENDON",
    "shows": {
        # the bones only: the tip drops, with no tendon drawn yet (the case doesn't give the answer away)
        "case": show("hand_mm", parts=M_ONE, orient=M_SIDE, frame=M_FRAME, moves=copy.deepcopy(M_DROOP),
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=M_TIP_SPOT, zoom=0.5,
                     **pain(M_TIP_SPOT, 0.004)),
        "question": show("hand_mm", parts=M_ONE, orient=M_SIDE2, frame=M_FRAME, moves=copy.deepcopy(M_HELD),
                         pin=M_TIP_SPOT, focus=M_TIP_SPOT, zoom=0.55),
        "answer": show("hand_mm", parts=M_ONE, orient=M_SIDE, frame=M_FRAME, moves=copy.deepcopy(M_DROOP),
                       lit=[M_BAND], hurt=[M_BAND], pin=M_TIP_SPOT, focus=M_TIP_SPOT, zoom=0.5,
                       **copy.deepcopy(M_TENDON)),
        "trap": show("hand_mm", parts=[*M_BONES, M_FDP], orient=M_PALM, frame=M_PALM_BOX, lit=[M_FDP], hurt=[M_FDP],
                     pin=M_FDP_END, focus=xyz_pt((-0.28, -0.06, 0.765)), zoom=0.9),  # the whole palm and thumb (muted test:
        # the close-up read as two cut tendons on an unknown side of the hand)  # zoom: close/wide distance (bigger is wider)
        "send": show("hand_mm", parts=M_ONE, orient=M_SIDE2, frame=M_FRAME, moves=copy.deepcopy(M_DROOP),
                     lit=[M_BAND], pin=M_TIP_SPOT, focus=M_TIP_SPOT, zoom=0.65, **copy.deepcopy(M_TENDON)),
    },
    "why": "Mallet finger is an injury to the extensor tendon at the fingertip, the thin tendon on the back of the finger "
           "that straightens the last joint (the DIP joint). It often happens when a ball or another object hits the "
           "tip of a straight finger and forces it to bend; the tendon tears, or pulls off a small piece of bone. The "
           "fingertip droops and can't be straightened on its own, though it can be pushed straight. It should be "
           "checked by a doctor right away (urgently if there is blood under the nail or the nail has come off): it is usually treated by keeping the tip straight in a splint for several weeks. The "
           "flexor tendon (A) is the trap: the flexor digitorum profundus runs on the palm side and bends the "
           "fingertip, and when it tears (jersey finger) the tip can't bend. Not medical advice.",
    "hashtags": ["#malletfinger", "#fingerinjury", "#anatomy", "#physicaltherapy", "#basketball"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/mallet-finger-baseball-finger/",
                "https://www.merckmanuals.com/en-ca/professional/injuries-poisoning/sprains-and-other-soft-tissue-injuries/mallet-finger",
                "https://www.nhs.uk/conditions/mallet-finger/",
                "https://www.merckmanuals.com/professional/injuries-poisoning/sports-injury/flexor-digitorum-profundus-fdp-avulsion"],
    "send": "Send this to the friend who jams their fingers playing ball 🏀",
    **STUDY,
}

# --- 47: a toddler swung by the arms won't use one arm (pulled elbow: the head of the radius slips in its ring-shaped
# ligament), a broken lower humerus (supracondylar fracture, fmt-types-180's shot) the trap. Dec 29. Model "forearm"
# (the arm bone, radius, ulna and hand). The case: a pull on the hand (an arrow down) jerks the forearm, a pain spot on
# the outer elbow; the answer: the radius (with the hand) slides 4 mm down past the ulna, so a gap opens at its head.
PE_HAND = [p for p in PARTS["forearm"] if p not in ("Humerus.r", "Radius.r", "Ulna.r")]
PE_ALL = PARTS["forearm"]
PE_HEAD = pt("Radius.r", [0.5, 0.5, 0.985])       # the top of the radius, its head, on the outer elbow
PE_FRAME = [[-0.31, -0.08, 0.96], [-0.15, 0.08, 1.2]]
PE_WIDE = [[-0.33, -0.1, 0.7], [-0.13, 0.1, 1.25]]  # the elbow down to the fingertips (the pull on the hand in sight)
PE_JERK = [{"parts": ["Radius.r", "Ulna.r", *PE_HAND], "pivot": {"xyz": [-0.235, 0.02, 1.08]},
            "keys": [[0, 0, 0, 0, 0, 0, 0], [0.1, 0, 0, 0, 0, 0, 0], [0.22, 0, 0, 0, 0, 0, -0.008],
                     [0.5, 0, 0, 0, 0, 0, -0.002], [4.0, 0, 0, 0, 0, 0, -0.002]]}]
PE_SLIP = [{"parts": ["Radius.r", *PE_HAND], "pivot": {"xyz": [-0.235, 0.02, 1.08]},
            "keys": [[0, 0, 0, 0, 0, 0, 0], [0.3, 0, 0, 0, 0, 0, 0], [0.6, 0, 0, 0, 0, 0, -0.004],
                     [6.0, 0, 0, 0, 0, 0, -0.004]]}]
PE_PULL = {"arrows": [{"name": "pull", "to": pt("Capitate bone.r", [0.5, 0.5, 0.0]), "dir": [0, 0, -1], "len": 0.07,
                       "r": 0.005, "at": [0.1]}]}
SUPRA = {k: v for k, v in type_shot("break_arm", "supra").items() if not k.startswith("flash_")}  # (not 180's hook framing)
pulled = {
    "id": "fmt-diagnose-47",
    "subtitle": "The toddler who won't use one arm",
    "for": "Parents, grandparents, aunts and uncles of toddlers, babysitters, and nursing, PT, EMT and pre-med students "
           "(pulled elbow vs a supracondylar fracture is a classic pediatric case). They send it to the uncle or "
           "parent who swings the kids around by their arms (a tease that protects: a sudden pull on the hand is "
           "exactly how it happens), and students send it to their study group.",
    "hook_title": "SWUNG BY THE ARMS, NOW WON'T USE ONE",
    "lines": {
        "case": ["Your toddler was swung around by the arms.",
                 "Now they cry, and won't use one arm.", "They hold it close, slightly bent."],
        "ask": ["Which bone slipped?", "Comment your answer."],
        "reveal": ["It's A, the radius head, at the elbow.",
                   "A sudden pull can slip it partly out of the ring of ligament around it.",
                   "This is called pulled elbow, or nursemaid's elbow.",
                   "It's common in kids under five.", "A doctor can usually put it back quickly."],
        "trap": ["A broken lower humerus is the trap.",
                 "That usually comes from a fall on an outstretched arm, and the elbow swells."],
        "send": ["Send this to the uncle who swings the kids by their arms."],
        "close": CLOSE,
    },
    "question": "Which bone slipped?",
    "choices": ["Radius head", "Lower humerus", "Ulna", "Collarbone"],
    "answer": "A", "trap": "B",
    "symptom_label": "WON'T USE THE ARM",
    "answer_label": "RADIUS HEAD (PULLED ELBOW)",
    "trap_label": "TRAP: BROKEN LOWER HUMERUS",
    "shows": {
        "case": show("forearm", parts=PE_ALL, orient=[0, 0, 30], frame=PE_WIDE, moves=copy.deepcopy(PE_JERK),
                     pin={"part": "pain", "at": [0.5, 0.5, 0.5]}, focus=PE_HEAD, zoom=0.8,
                     **{**pain(PE_HEAD, 0.008), **PE_PULL}),
        "question": show("forearm", parts=PE_ALL, orient=[0, 0, 45], frame=PE_FRAME, pin=PE_HEAD, zoom=0.8),
        "answer": show("forearm", parts=PE_ALL, orient=[0, 0, 30], frame=PE_FRAME, moves=copy.deepcopy(PE_SLIP),
                       lit=["Radius.r"], pin=PE_HEAD, focus=PE_HEAD, zoom=0.5),
        "trap": SUPRA,
        "send": show("forearm", parts=PE_ALL, orient=[0, 0, 40], frame=PE_FRAME, moves=copy.deepcopy(PE_SLIP),
                     lit=["Radius.r"], pin=PE_HEAD, focus=PE_HEAD, zoom=0.7),
    },
    "why": "Pulled elbow (nursemaid's elbow, radial head subluxation) is common in young children, mostly ages 1 to 4. "
           "A sudden pull on the hand or forearm, such as lifting or swinging a child by the arms, lets the head of "
           "the radius slip partly out of the annular ligament, the ring of ligament that holds it against the ulna. "
           "The child cries, then won't use the arm and holds it close to the body, slightly bent; there is usually "
           "little or no swelling. A doctor can usually put it back with a quick, gentle movement. A broken lower "
           "humerus just above the elbow (supracondylar fracture, B) is the trap: it usually comes from a fall onto an "
           "outstretched arm, and the elbow swells and hurts a lot. Not medical advice: a child who won't use an arm "
           "should be seen by a doctor.",
    "hashtags": ["#nursemaidselbow", "#pediatrics", "#anatomy", "#nursingstudent", "#parenting"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/nursemaids-elbow/",
                "https://www.healthychildren.org/English/health-issues/conditions/orthopedic/Pages/Nursemaids-Elbow.aspx",
                "https://www.gloshospitals.nhs.uk/your-visit/patient-information-leaflets/pulled-elbow-radial-head-subluxation/",
                "https://www.rch.org.au/kidsinfo/fact_sheets/Pulled_elbow/",
                "https://www.rch.org.au/clinicalguide/guideline_index/Fractures/Supracondylar_fracture_of_the_humerus_Emergency_Department/"],
    "send": "Send this to the uncle who swings the kids by their arms 🧸",
    **STUDY,
}

items = [tennis, heel, hamstring, phone, wrist, night, jaw, cough, pebble, gout, achilles, runners_knee, shin,
         impingement, pop, groin, rolled, funny, itband,
         scaphoid, locking, golfer, osgood, spot, sciatica, kneecap, separated, skier, tennis_leg, jumpers, severs, frozen, popeye, pes, mallet, pulled]
for q in items:
    q.setdefault("title", "Diagnose this")
    q.setdefault("credit", CREDIT)
(ROOT / "banks" / "diagnose" / "studio.json").write_text(json.dumps(items, indent=1, ensure_ascii=False) + "\n")
print("wrote", len(items), "items")
