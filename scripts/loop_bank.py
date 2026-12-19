"""Builds banks/loops/*.json, the loop trials (anatomy/loop.py; Dec 19, 2026). Run: python scripts/loop_bank.py

Each item is one 6-7 s seamless loop: one 3D shot, one hook line, a music bed, and the whole payoff in the caption.
Every caption claim was blind fact-checked (~/.anatomy-studio/checks/<id>-facts.json).
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "banks" / "loops"
ZA = "3D model: Z-Anatomy / BodyParts3D (CC BY-SA 4.0)"
PARTS = json.loads((ROOT / "assets" / "models" / "parts.json").read_text())
SAVE = "Save this for your exam 📌"
NAVY = {"light": [[96, 116, 156], [36, 48, 80]]}  # the navy studio of fmt-types-135's look test (Dec 18)


def mirror(p):
    return [-p[0], p[1], p[2]]


# --- 1. cranial nerves: the base of the brain, the twelve pairs lighting in order ----------------------------------
# Roots and ends in the brain model's body coordinates (z up, -y front, the right side at -x), from the part boxes
# measured in Blender (Dec 19): the chiasm, the midbrain's front and side, the pons' side (V) and its lower edge (VI,
# VII, VIII at the pontomedullary junction), the medulla's front (XII, between pyramid and olive) and side (IX, X, XI).
NERVES = [  # numeral, name, [(from, to, width, thick), ...] for the right side
    ("I", "Olfactory", [((-0.0105, -0.0235, 1.6080), (-0.0095, -0.0620, 1.6082), 0.0030, 0.0022),
                        ((-0.0095, -0.0600, 1.6082), (-0.0092, -0.0700, 1.6088), 0.0060, 0.0040)]),
    ("II", "Optic", [((-0.0055, -0.0205, 1.6100), (-0.0135, -0.0370, 1.6080), 0.0048, 0.0036)]),
    ("III", "Oculomotor", [((-0.0040, -0.0060, 1.6050), (-0.0140, -0.0250, 1.6045), 0.0030, 0.0024)]),
    ("IV", "Trochlear", [((-0.0138, 0.0095, 1.6080), (-0.0175, -0.0060, 1.6070), 0.0016, 0.0014),
                         ((-0.0175, -0.0060, 1.6070), (-0.0185, -0.0220, 1.6060), 0.0016, 0.0014)]),
    ("V", "Trigeminal", [((-0.0196, 0.0120, 1.5910), (-0.0300, -0.0060, 1.5950), 0.0060, 0.0042)]),
    ("VI", "Abducens", [((-0.0040, 0.0010, 1.5785), (-0.0065, -0.0120, 1.5990), 0.0018, 0.0015)]),
    ("VII", "Facial", [((-0.0170, 0.0170, 1.5790), (-0.0300, 0.0050, 1.5805), 0.0026, 0.0022)]),
    ("VIII", "Vestibulocochlear", [((-0.0180, 0.0195, 1.5775), (-0.0310, 0.0115, 1.5770), 0.0034, 0.0026)]),
    ("IX", "Glossopharyngeal", [((-0.0125, 0.0150, 1.5730), (-0.0300, 0.0130, 1.5705), 0.0020, 0.0017)]),
    ("X", "Vagus", [((-0.0125, 0.0158, 1.5680), (-0.0300, 0.0172, 1.5645), 0.0024, 0.0020)]),
    ("XI", "Accessory", [((-0.0088, 0.0240, 1.5520), (-0.0290, 0.0215, 1.5600), 0.0021, 0.0018)]),
    ("XII", "Hypoglossal", [((-0.0042, 0.0090, 1.5660), (-0.0150, 0.0010, 1.5605), 0.0021, 0.0018)]),
]


def nerve_bands():
    bands, groups = [], []
    for num, name, segs in NERVES:
        g = []
        for side, f in (("r", lambda p: list(p)), ("l", mirror)):
            for j, (a, b, w, t) in enumerate(segs):
                n = f"{name} nerve {num}.{side}{j}"
                bands.append({"name": n, "from": {"xyz": f(a)}, "to": {"xyz": f(b)}, "width": w, "thick": t, "kind": "nerve"})
                g.append(n)
        if num == "II":
            g += ["Optic chiasm.r", "Optic chiasm.l"]
        groups.append(g)
    return bands, groups


def cranial():
    brain = PARTS["brain"]
    bands, groups = nerve_bands()
    return {
        "id": "loop-cranial-nerves",
        "for": "A&P, nursing and pre-med students before the nervous system exam; they save it for the mnemonics and "
               "send it to the study partner they quiz with.",
        "hook": "A&P students: the cranial nerve mnemonic that finally stuck ↓",
        "music": "lofi-12", "beats": 8,
        "scene": "parts",
        "show": {"model": "brain", "parts": brain, "orient": [-60, 0, 0],
                 "frame": [[-0.07, -0.085, 1.535], [0.07, 0.1, 1.70]],
                 "organ": {"tissue": {n: "brain" for n in brain}},
                 "bands": bands, "pin": {"xyz": [0, -0.02, 1.59]}, "zoom": 0.6},
        "cam": {"zoom": 0.62, "focus": [0, -0.022, 1.588], "turn": [0, 20, 1]},
        "wave": {"groups": groups, "color": [0.0, 0.6, 1.0], "strength": 1.4, "width": 0.16},
        "shift": [0, 250], "backdrop": NAVY, "stage": {"exposure": -1.1},
        "caption": {
            "opener": "The 12 cranial nerves in order, with the two mnemonics that make them stick 🧠\n\n"
                      "Order: \"Oh Oh Oh To Touch And Feel Very Good Velvet. Ah, Heaven!\"\n"
                      "Type: \"Some Say Marry Money, But My Brother Says Brains Beauty Matter More\" "
                      "(S = sensory, M = motor, B = both)",
            "lists": [{"items": [
                "Olfactory (I), S: smell",
                "Optic (II), S: vision",
                "Oculomotor (III), M: moves most eye muscles, lifts the eyelid, constricts the pupil",
                "Trochlear (IV), M: superior oblique muscle (helps turn the eye down)",
                "Trigeminal (V), B: feeling in the face, chewing muscles",
                "Abducens (VI), M: lateral rectus muscle (eye out to the side)",
                "Facial (VII), B: facial expression, taste on the front 2/3 of the tongue, tears and saliva",
                "Vestibulocochlear (VIII), S: hearing and balance",
                "Glossopharyngeal (IX), B: taste on the back 1/3 of the tongue, swallowing, the gag reflex",
                "Vagus (X), B: throat and voice box, heart, lungs and gut",
                "Accessory (XI), M: sternocleidomastoid and trapezius (turn the head, shrug)",
                "Hypoglossal (XII), M: tongue movement"]}],
            "save": SAVE,
            "send": "Send this to your A&P study partner before the nervous system exam",
            "hashtags": ["#anatomy", "#anatomyandphysiology", "#nursingstudent", "#premed", "#cranialnerves"]},
        "credit": ZA,
        "sources": ["OpenStax Anatomy and Physiology 2e, 13.4 The Peripheral Nervous System (cranial nerves, both mnemonics)",
                    "StatPearls: Neuroanatomy, Cranial Nerve (NCBI Bookshelf)", "TeachMeAnatomy: The Cranial Nerves"],
    }


# --- 2. fracture types: the CT femur breaking a different way on every beat -------------------------------------
def fractures():
    return {
        "id": "loop-fracture-types",
        "for": "Nursing, A&P and pre-PT students facing the skeletal system or ortho exam; they save the list and send it "
               "to the classmate they study with.",
        "hook": "Nursing students:\nthe fracture types to know,\nin 1 caption ↓",
        "music": "lofi-12", "beats": 8,
        "scene": "fracture",
        "fractures": ["transverse", "spiral", "comminuted", "greenstick", "oblique", "segmental", "displaced", "stress"],
        "cam": {"d": 0.85, "target": [0, 0, 0.026], "elev": 10, "turn": [-8, 28, 1]},  # the bone sits under the hook
        "shift": [0, 0], "backdrop": NAVY, "stage": {"exposure": -2.0},
        "caption": {
            "opener": "The fracture types to know for your exam, in 1 caption 🦴",
            "lists": [{"items": [
                "Transverse: a straight break across the bone",
                "Oblique: an angled (diagonal) break across the bone",
                "Spiral: a break that twists around the bone, from a twisting force",
                "Comminuted: the bone breaks into 3 or more pieces",
                "Segmental: two breaks in the same bone, leaving a separate middle piece",
                "Greenstick: an incomplete break, one side breaks and the other side bends (mostly in children)",
                "Buckle (torus): the bone buckles or bulges on one side instead of breaking through (mostly in children)",
                "Compression: a bone collapses under pressure, often a vertebra in the spine",
                "Avulsion: a tendon or ligament pulls off a piece of the bone it attaches to",
                "Impacted: the broken ends are driven into each other",
                "Stress: a small crack from repeated force over time (overuse)",
                "Pathologic: a break through bone already weakened by disease, like osteoporosis or a tumor",
                "Displaced vs nondisplaced: the broken ends move out of line vs stay lined up",
                "Open (compound) vs closed (simple): the skin is broken, often with bone poking through, vs the skin stays intact"]}],
            "save": SAVE,
            "send": "Send this to your nursing school study buddy",
            "hashtags": ["#anatomy", "#nursingstudent", "#fracture", "#orthopedics", "#premed"]},
        "credit": "3D femur: CT scan from NIH 3D (3DPX-000168), public domain",
        "sources": ["OpenStax Anatomy and Physiology 2e, 6.5 Fractures: Bone Repair (Table 6.2)",
                    "StatPearls: Fracture (NCBI Bookshelf)", "OrthoInfo (AAOS): Fractures (Broken Bones)"],
    }


# --- 3. movement terms: the forearm turning palm up, palm down ------------------------------------------------------
FOREARM = ["Radius.r", "Capitate bone.r", "Hamate bone.r", "Lunate bone.r", "Pisiform bone.r", "Scaphoid bone.r",
           "Trapezium bone.r", "Trapezoid bone.r", "Triquetrum bone.r", "First metacarpal bone.r", "Second metacarpal bone.r",
           "Third metacarpal bone.r", "Fourth metacarpal bone.r", "Fifth metacarpal bone.r",
           "Proximal phalanx of first finger of hand.r", "Distal phalanx of first finger of hand.r",
           "Proximal phalanx of second finger of hand.r", "Middle phalanx of second finger of hand.r",
           "Distal phalanx of second finger of hand.r", "Proximal phalanx of third finger of hand.r",
           "Middle phalanx of third finger of hand.r", "Distal phalanx of third finger of hand.r",
           "Proximal phalanx of fourth finger of hand.r", "Middle phalanx of fourth finger of hand.r",
           "Distal phalanx of fourth finger of hand.r", "Proximal phalanx of fifth finger of hand.r",
           "Middle phalanx of fifth finger of hand.r", "Distal phalanx of fifth finger of hand.r"]
PRONATION_AXIS = {"x": [{"xyz": [-0.2481, -0.016, 0.8571]}, {"xyz": [-0.2365, 0.0305, 1.0927]}],  # fmt-types-08's:
                  "z": [{"xyz": [-0.3, 0.0, 0.95]}, {"xyz": [-0.2, 0.0, 0.95]}]}  # ulnar head to radial head


def movements():
    return {
        "id": "loop-movement-terms",
        "for": "A&P, PT, kinesiology and nursing students learning the movement terms; they save the list and send it to "
               "their lab partner before the practical.",
        "hook": "Supination vs pronation: never mix them up again ↓",
        "music": "lofi-12", "beats": 8,
        "scene": "parts",
        "show": {"model": "forearm", "parts": FOREARM + ["Ulna.r"], "orient": [-26.34, -23.93, 50.68],
                 "frame": [[-0.29, -0.06, 0.80], [-0.17, 0.06, 1.12]], "lit": ["Radius.r"],
                 "pin": {"part": "Radius.r", "at": [0.4, 0.5, 0.3]}, "zoom": 0.7},
        "moves": [{"parts": FOREARM, "pivot": {"xyz": [-0.2365, 0.0305, 1.0927]}, "axes": PRONATION_AXIS, "cycles": 2,
                   "keys": [[0, 0, 0, 0], [0.5, 150, 0, 0], [1, 0, 0, 0]]}],
        "cam": {"zoom": 0.84, "focus": [-0.235, 0.0, 0.95], "turn": [0, 8, 1]},
        "shift": [0, 300], "backdrop": NAVY, "stage": {"exposure": -0.9},
        "caption": {
            "opener": "Key movement terms to know for your exam, plus the memory tricks 💪",
            "lists": [{"items": [
                "Flexion: bending a joint, so the angle between the bones gets smaller",
                "Extension: straightening a joint, so the angle gets bigger",
                "Abduction: moving a limb away from the body's midline (it gets taken away, like an abduction)",
                "Adduction: moving it back toward the midline (you ADD it back to your body)",
                "Medial (internal) rotation: turning a limb on its long axis toward the midline",
                "Lateral (external) rotation: turning it on its long axis away from the midline",
                "Supination: turning the palm up or forward. Trick: SUPination, you can hold a bowl of SOUP",
                "Pronation: turning the palm down or back; the radius crosses over the ulna",
                "Dorsiflexion: pulling the foot up, toes toward the shin",
                "Plantarflexion: pointing the foot and toes down, like pressing a gas pedal",
                "Inversion: turning the sole of the foot inward, toward the midline",
                "Eversion: turning the sole of the foot outward",
                "Circumduction: moving a limb in a circle, so it traces a cone",
                "Opposition: bringing the tip of the thumb to touch the tip of a finger"]}],
            "save": SAVE,
            "send": "Send this to your A&P lab partner before the practical",
            "hashtags": ["#anatomy", "#anatomyandphysiology", "#physicaltherapy", "#nursingstudent", "#kinesiology"]},
        "credit": ZA,
        "sources": ["OpenStax Anatomy and Physiology 2e, 9.5 Types of Body Movements",
                    "TeachMeAnatomy: Anatomical Terms of Movement"],
    }


# --- drafts (text only, blind fact-checked; no 3D yet): rendered once Yashas approves the format -------------------
def draft(slug, hook, opener, items, send, tags, sources, who, credit=ZA, title=None):
    return {"id": f"loop-{slug}", "status": "draft", "for": who, "hook": hook, "music": "lofi-12", "beats": 8,
            "scene": "draft",
            "caption": {"opener": opener, "lists": [{"title": title, "items": items} if title else {"items": items}],
                        "save": SAVE, "send": send, "hashtags": tags},
            "credit": credit, "sources": sources}


DRAFTS = [
    draft("carpal-bones", "A&P students: the carpal bones mnemonic that actually works ↓",
          "The 8 carpal bones in order, with the mnemonic that makes them stick ✋\n\n"
          "\"She Likes To Play, Try To Catch Her\"\n"
          "Proximal row first, then the distal row, each from the thumb side to the little-finger side.\n"
          "Trick: the trapeziUM sits under the thUMb.",
          ["Scaphoid: proximal row, thumb side; the carpal bone fractured most often",
           "Lunate: proximal row, moon-shaped",
           "Triquetrum: proximal row, three-cornered",
           "Pisiform: proximal row, pea-shaped, sitting on the front of the triquetrum",
           "Trapezium: distal row, at the base of the thumb (1st metacarpal)",
           "Trapezoid: distal row, at the base of the index finger (2nd metacarpal)",
           "Capitate: distal row, in the center; the largest carpal bone",
           "Hamate: distal row, little-finger side, with a hook (the hook of the hamate)"],
          "Send this to your A&P lab partner before the bone quiz",
          ["#anatomy", "#anatomyandphysiology", "#nursingstudent", "#premed", "#handanatomy"],
          ["OpenStax Anatomy and Physiology 2e, 8.2 Bones of the Upper Limb", "TeachMeAnatomy: The Carpal Bones"],
          "A&P, nursing and pre-PT students learning the hand; they send it to the lab partner they quiz with."),
    draft("rotator-cuff", "PT students: the rotator cuff in 1 caption ↓",
          "The 4 rotator cuff muscles: SITS 💪\n"
          "Together they hold the head of the humerus in the shallow shoulder socket.",
          ["Supraspinatus: helps lift the arm out to the side (abduction); suprascapular nerve; its tendon is the one torn most often",
           "Infraspinatus: turns the arm outward (lateral rotation); suprascapular nerve",
           "Teres minor: turns the arm outward (lateral rotation); axillary nerve",
           "Subscapularis: turns the arm inward (medial rotation); upper and lower subscapular nerves",
           "Where they attach: S, I and T on the greater tubercle of the humerus, subscapularis on the lesser tubercle",
           "Trap: teres minor is in the cuff, teres major is not"],
          "Send this to your PT school study group",
          ["#anatomy", "#physicaltherapy", "#rotatorcuff", "#kinesiology", "#anatomyandphysiology"],
          ["OpenStax Anatomy and Physiology 2e, 11.5 Muscles of the Pectoral Girdle and Upper Limbs",
           "TeachMeAnatomy: The Rotator Cuff", "StatPearls: Anatomy, Shoulder and Upper Limb, Rotator Cuff"],
          "PT, kinesiology and nursing students; they send it to the study group before the upper limb practical."),
    draft("heart-blood-flow", "Nursing students: blood through the heart, in order ↓",
          "Blood through the heart, in order ❤️\n"
          "Trick: tricuspid on the right, bicuspid (mitral) on the left. Tri comes before bi, like a tricycle before a bicycle.",
          ["Superior and inferior vena cava: oxygen-poor blood comes back from the body",
           "Right atrium",
           "Tricuspid valve",
           "Right ventricle",
           "Pulmonary valve",
           "Pulmonary arteries: carry oxygen-poor blood to the lungs",
           "Lungs: blood drops off carbon dioxide and picks up oxygen",
           "Pulmonary veins: carry oxygen-rich blood back to the heart",
           "Left atrium",
           "Mitral (bicuspid) valve",
           "Left ventricle: the thickest wall, it pumps to the whole body",
           "Aortic valve",
           "Aorta: out to the body"],
          "Send this to the friend you're studying cardio with",
          ["#anatomy", "#nursingstudent", "#nursingschool", "#cardiology", "#premed"],
          ["OpenStax Anatomy and Physiology 2e, 19.1 Heart Anatomy", "StatPearls: Physiology, Cardiac"],
          "Nursing, A&P and pre-med students before the cardiovascular exam; they send it to a cardio study partner."),
    draft("brachial-plexus", "Pre-med students: the brachial plexus, finally simple ↓",
          "The brachial plexus in order: Roots, Trunks, Divisions, Cords, Branches 🧠\n"
          "A popular mnemonic: \"Randy Travis Drinks Cold Beer\"",
          ["Roots: C5 to T1, the front (anterior) branches of those spinal nerves",
           "Trunks: superior (C5, C6), middle (C7), inferior (C8, T1)",
           "Divisions: each trunk splits into an anterior and a posterior division (6 in all)",
           "Cords: lateral, posterior and medial, named for where they sit around the axillary artery",
           "Branch: musculocutaneous nerve, elbow flexors (biceps, brachialis)",
           "Branch: axillary nerve, deltoid and teres minor",
           "Branch: radial nerve, the extensors at the back of the arm and forearm (injury: wrist drop)",
           "Branch: median nerve, most forearm flexors and the thumb muscles (squeezed in carpal tunnel syndrome)",
           "Branch: ulnar nerve, most of the small muscles of the hand (injury: claw hand)"],
          "Send this to your anatomy lab group",
          ["#anatomy", "#premed", "#medstudent", "#brachialplexus", "#anatomyandphysiology"],
          ["OpenStax Anatomy and Physiology 2e, 13.4 The Peripheral Nervous System", "TeachMeAnatomy: The Brachial Plexus",
           "StatPearls: Anatomy, Shoulder and Upper Limb, Brachial Plexus"],
          "Pre-med, med and PT students; they send it to the anatomy lab group before the upper limb exam."),
    draft("knee-ligaments", "PT students: the 4 main knee ligaments in 1 caption ↓",
          "The 4 main knee ligaments and what each one stops 🦵\n"
          "Trick: the ACL attaches at the front of the top of the shin bone, the PCL at the back.",
          ["ACL (anterior cruciate): stops the shin bone sliding forward under the thigh bone; often torn when pivoting or landing",
           "PCL (posterior cruciate): stops the shin bone sliding backward; can be torn when the shin hits a dashboard",
           "MCL (medial collateral): on the inner side, resists the knee being pushed inward (valgus)",
           "LCL (lateral collateral): on the outer side, resists the knee being pushed outward (varus)",
           "Not ligaments: the menisci are C-shaped cartilage cushions between the thigh and shin bones"],
          "Send this to your PT school study buddy",
          ["#anatomy", "#physicaltherapy", "#kneeanatomy", "#sportsmedicine", "#kinesiology"],
          ["OrthoInfo (AAOS): Knee Ligament Injuries", "TeachMeAnatomy: The Knee Joint",
           "StatPearls: Anatomy, Bony Pelvis and Lower Limb, Knee"],
          "PT, athletic training and kinesiology students; they send it to a study buddy before the lower limb practical."),
    draft("dorsi-plantar", "Dorsiflexion vs plantarflexion: never mix them up again ↓",
          "Dorsiflexion vs plantarflexion, with the tricks 🦶",
          ["Dorsiflexion: pulling the foot up, toes toward the shin. Trick: the dorsum is the top of the foot",
           "Plantarflexion: pointing the foot and toes down. Trick: plantar means the sole, like pressing a gas pedal",
           "Main dorsiflexor: tibialis anterior, at the front of the shin",
           "Main plantarflexors: the calf muscles (gastrocnemius and soleus), through the Achilles tendon",
           "Foot drop: weak dorsiflexion, often from an injury to the common fibular (peroneal) nerve",
           "In walking: the foot dorsiflexes to clear the toes in swing and plantarflexes to push off"],
          "Send this to your A&P lab partner",
          ["#anatomy", "#physicaltherapy", "#nursingstudent", "#kinesiology", "#anatomyandphysiology"],
          ["OpenStax Anatomy and Physiology 2e, 9.5 Types of Body Movements and 11.6 Muscles of the Lower Limb",
           "StatPearls: Foot Drop"],
          "A&P, PT and nursing students; they send it to the lab partner they practice movements with."),
    draft("cranial-nerve-tests", "Nursing students: how to test all 12 cranial nerves ↓",
          "How each cranial nerve is checked in a bedside neuro exam 🩺",
          ["Olfactory (I): identify a common smell, one nostril at a time",
           "Optic (II): reading an eye chart (visual acuity) and checking the visual fields",
           "Oculomotor (III): pupils constrict to light, no drooping eyelid, eyes follow a finger",
           "Trochlear (IV): eyes follow a finger in an H pattern (with III and VI)",
           "Trigeminal (V): feel touch on the forehead, cheek and jaw; clench the teeth while the examiner feels the jaw muscles",
           "Abducens (VI): eyes move out to the side as they follow the finger",
           "Facial (VII): raise the eyebrows, close the eyes tight, smile, puff out the cheeks",
           "Vestibulocochlear (VIII): hearing a whisper; Weber and Rinne tests",
           "Glossopharyngeal (IX): say \"ah\" and watch the soft palate rise; gag reflex (with X)",
           "Vagus (X): the uvula stays in the midline when saying \"ah\"; swallowing and voice",
           "Accessory (XI): shrug the shoulders and turn the head against resistance",
           "Hypoglossal (XII): stick the tongue out; it should point straight, not to one side"],
          "Send this to your clinical partner before the neuro assessment",
          ["#nursingstudent", "#nursingschool", "#anatomy", "#neuro", "#healthassessment"],
          ["OpenStax Anatomy and Physiology 2e, 16.3 The Cranial Nerve Exam", "StatPearls: Cranial Nerve Examination"],
          "Nursing and PA students before the health assessment check-off; they send it to their clinical partner."),
]


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for q in (cranial(), fractures(), movements(), *DRAFTS):
        (OUT / f"{q['id']}.json").write_text(json.dumps(q, indent=1, ensure_ascii=False) + "\n")
        print(q["id"])
