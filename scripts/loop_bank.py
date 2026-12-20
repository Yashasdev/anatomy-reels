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
SAVE = "Save this for your exam 📌"  # the loop code adds the same line by default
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
        "hook": "12 cranial nerves,\n2 mnemonics ↓",  # Dec 20 v3 (was "A&P students: the cranial nerve mnemonic that finally stuck")
        "music": "lofi-12", "beats": 8,
        "scene": "parts",
        "show": {"model": "brain", "parts": brain, "orient": [-60, 90, 0],
                 "frame": [[-0.07, -0.085, 1.535], [0.07, 0.1, 1.70]],
                 "organ": {"tissue": {n: "brain" for n in brain}},
                 "bands": bands, "pin": {"xyz": [0, -0.02, 1.59]}, "zoom": 0.6},
        "cam": {"zoom": 0.7, "focus": [0, -0.022, 1.588], "turn": [30, 18, 2], "push": 0.2},  # v3: opens turned 30 degrees
        "wave": {"groups": groups, "color": [0.0, 0.6, 1.0], "strength": 1.4, "width": 0.16, "offset": 0.5},
        "shift": [20, 400], "backdrop": NAVY, "stage": {"exposure": -1.1},
        "caption": {
            "mnemonics": [
                "Order: \"Oh Oh Oh To Touch And Feel Very Good Velvet. Ah, Heaven!\"",
                "Type: \"Some Say Marry Money, But My Brother Says Brains Beauty Matter More\" (S = sensory, M = motor, B = both)",
            ],
            "lists": [{"items": [
                "Olfactory (I), S: smell",
                "Optic (II), S: vision",
                "Oculomotor (III), M: most eye muscles, eyelid, pupil",
                "Trochlear (IV), M: superior oblique (turns eye down)",
                "Trigeminal (V), B: face feeling, chewing muscles",
                "Abducens (VI), M: lateral rectus (eye out to the side)",
                "Facial (VII), B: expression, taste (front 2/3), tears, saliva",
                "Vestibulocochlear (VIII), S: hearing, balance",
                "Glossopharyngeal (IX), B: taste (back 1/3), swallowing, gag reflex",
                "Vagus (X), B: throat, voice box, heart, lungs, gut",
                "Accessory (XI), M: sternocleidomastoid, trapezius (turn, shrug)",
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
        "hook": "Name all 8 breaks before the loop ends ↓",  # Dec 20 v3 (was "Nursing students: the fracture types to know, in 1 caption")
        "music": "lofi-12", "beats": 8,
        "scene": "fracture",
        "fractures": ["segmental", "displaced", "stress", "transverse", "spiral", "comminuted", "greenstick", "oblique"],  # v3: opens on another break
        "cam": {"d": 2.15, "target": [0, 0, 0.026], "elev": 10, "turn": [20, 20, 2], "push": 0.2, "push_cycles": 1, "sway": 24, "roll": 38,  # v3: the other diagonal
                "marrow": {"a": [0.95, 0.12, 0.08, 1], "b": [0.55, 0.02, 0.02, 1], "emit": 0.8}},
        "shift": [0, 420], "backdrop": NAVY, "stage": {"exposure": -2.0},
        "caption": {
            "lists": [{"items": [
                "Transverse: a straight break across the bone",
                "Oblique: an angled (diagonal) break across the bone",
                "Spiral: twists around the bone, from a twisting force",
                "Comminuted: the bone breaks into 3 or more pieces",
                "Segmental: two breaks, leaving a separate middle piece",
                "Greenstick: incomplete, one side breaks, one bends (mostly kids)",
                "Buckle (torus): bulges, no break through (mostly kids)",
                "Compression: collapse under pressure, often a vertebra",
                "Avulsion: tendon or ligament pulls off a bone piece",
                "Impacted: the broken ends are driven into each other",
                "Stress: a small crack from repeated force (overuse)",
                "Pathologic: bone weakened by disease, e.g. osteoporosis, tumor",
                "Displaced vs nondisplaced: ends out of line vs lined up",
                "Open (compound): skin broken, bone often pokes through",
                "Closed (simple): the skin stays intact"]}],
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
        "hook": "Supination vs pronation: palm up = soup ↓",  # Dec 20 redo (was "...: never mix them up again"; already posted as a trial)
        "music": "lofi-12", "beats": 8,
        "scene": "parts",
        "show": {"model": "forearm", "parts": FOREARM + ["Ulna.r"], "orient": [-26.34, -23.93, 50.68],
                 "frame": [[-0.29, -0.06, 0.80], [-0.17, 0.06, 1.12]], "lit": ["Radius.r"],
                 "pin": {"part": "Radius.r", "at": [0.4, 0.5, 0.3]}, "zoom": 0.7},
        "moves": [{"parts": FOREARM, "pivot": {"xyz": [-0.2365, 0.0305, 1.0927]}, "axes": PRONATION_AXIS, "cycles": 2,
                   "keys": [[0, 75, 0, 0], [0.25, 150, 0, 0], [0.5, 75, 0, 0], [0.75, 0, 0, 0], [1, 75, 0, 0]]}],  # redo: opens half-turned
        "cam": {"zoom": 0.9, "focus": [-0.235, 0.0, 0.95], "turn": [-30, 18, 2], "push": 0.2},  # redo: opens turned -30 degrees
        "shift": [0, 300], "backdrop": NAVY, "stage": {"exposure": -0.9},
        "caption": {
            "lists": [{"items": [
                "Flexion: bending a joint, angle gets smaller",
                "Extension: straightening a joint, angle gets bigger",
                "Abduction: away from the midline (taken away)",
                "Adduction: back toward the midline (ADD it back)",
                "Medial (internal) rotation: turn toward midline on long axis",
                "Lateral (external) rotation: turn away from midline on long axis",
                "Supination: palm up or forward. SUPination = hold SOUP",
                "Pronation: palm down or back; radius crosses over ulna",
                "Dorsiflexion: foot up, toes toward the shin",
                "Plantarflexion: point foot and toes down, like a gas pedal",
                "Inversion: sole turns inward, toward the midline",
                "Eversion: sole turns outward",
                "Circumduction: limb moves in a circle (traces a cone)",
                "Opposition: thumb tip touches a fingertip"]}],
            "save": SAVE,
            "send": "Send this to your A&P lab partner before the practical",
            "hashtags": ["#anatomy", "#anatomyandphysiology", "#physicaltherapy", "#nursingstudent", "#kinesiology"]},
        "credit": ZA,
        "sources": ["OpenStax Anatomy and Physiology 2e, 9.5 Types of Body Movements",
                    "TeachMeAnatomy: Anatomical Terms of Movement"],
    }


# --- drafts (text only, blind fact-checked; no 3D yet): rendered once Yashas approves the format -------------------
def mnemonics(opener):
    """A draft's mnemonic lines: its opener minus the title line (a one-line opener only when it holds the mnemonic)."""
    lines = [x for x in opener.split("\n") if x.strip()]
    return lines[1:] if len(lines) > 1 else (lines if ":" in opener else [])


def draft(slug, hook, opener, items, send, tags, sources, who, credit=ZA, title=None):
    """A loop's text and, once it has a 3D shot in SHOTS (Dec 20: the format is approved), the shot as well; without
    one it stays a text-only draft that the renderer refuses."""
    q = {"id": f"loop-{slug}", "for": who, "hook": hook, "music": "lofi-12", "beats": 8,
         "caption": {"mnemonics": opener if isinstance(opener, list) else mnemonics(opener),
                     "lists": [{"title": title, "items": items} if title else {"items": items}],
                     "save": SAVE, "send": send, "hashtags": tags},
         "credit": credit, "sources": sources}
    shot = SHOTS.get(slug)
    if shot is None:
        return {**{"id": q["id"], "status": "draft"}, **{k: v for k, v in q.items() if k != "id"}, "scene": "draft"}
    return {"id": q["id"], "for": who, "hook": hook, "music": "lofi-12", "beats": 8, **shot,
            **{k: q[k] for k in ("caption", "credit", "sources")}}


# --- the 7 loops of Dec 20 (Yashas approved the format): 3D shots ------------------------------------------------------
def pulse(groups, color, strength=1.6, width=0.15):
    return {"groups": groups, "color": color, "strength": strength, "width": width}


GOLDW = [1.0, 0.4, 0.0]
CARPALS = ["Scaphoid bone.r", "Lunate bone.r", "Triquetrum bone.r", "Pisiform bone.r", "Trapezium bone.r",
           "Trapezoid bone.r", "Capitate bone.r", "Hamate bone.r"]  # the mnemonic's order
HAND_BONES = ["Radius.r", "Ulna.r"] + CARPALS + [f"{w} metacarpal bone.r" for w in ("First", "Second", "Third", "Fourth", "Fifth")] + [
    f"{p} phalanx of {f} finger of hand.r" for f in ("first", "second", "third", "fourth", "fifth")
    for p in ("Proximal", "Middle", "Distal") if not (f == "first" and p == "Middle")]

CUFF = ["Supraspinatus muscle.r", "Infraspinatus muscle.r", "Teres minor muscle.r", "Subscapularis muscle.r"]
# the heart, 12 steps (the vessel model of fmt-types-65/84): venae cavae, right atrium, tricuspid valve, right ventricle,
# pulmonary valve, pulmonary arteries, (the lungs are not in the model), pulmonary veins (drawn: the atlas lacks them),
# left atrium, mitral valve, left ventricle, aortic valve, aorta. Valve sites measured for fmt-types-85.
CH = ["Right atrium", "Right ventricle", "Left atrium", "Left ventricle"]
RA, RV, LA, LV = CH
VES = {"Ascending aorta": "aorta", "Aortic arch": "aorta", "Pulmonary trunk": "vein", "Left pulmonary artery": "vein",
       "Right pulmonary artery": "vein", "Superior vena cava": "vein", "Inferior vena cava (thoracic part)": "vein"}
PV = {"RPV sup": [[-0.05, 0.045, 1.326], [-0.03, 0.04, 1.322], [-0.01, 0.03, 1.317]],
      "RPV inf": [[-0.05, 0.045, 1.284], [-0.03, 0.04, 1.288], [-0.01, 0.03, 1.293]],
      "LPV sup": [[0.095, 0.045, 1.326], [0.075, 0.04, 1.322], [0.055, 0.03, 1.317]],
      "LPV inf": [[0.095, 0.045, 1.284], [0.075, 0.04, 1.288], [0.055, 0.03, 1.293]]}
VALVES = {"Tricuspid valve": [-0.0076, -0.039, 1.285], "Pulmonary valve": [0.028, -0.051, 1.327],
          "Mitral valve": [0.037, -0.0105, 1.302], "Aortic valve": [0.013, -0.026, 1.314]}
HEART_GROUPS = [["Superior vena cava", "Inferior vena cava (thoracic part)"], [RA], ["Tricuspid valve"], [RV],
                ["Pulmonary valve"], ["Pulmonary trunk", "Left pulmonary artery", "Right pulmonary artery"], list(PV),
                [LA], ["Mitral valve"], [LV], ["Aortic valve"], ["Ascending aorta", "Aortic arch"]]
HEART_SHOW = {
    "model": "heart_vessels", "parts": CH + list(VES), "orient": [0, 0, -25], "frame": [[-0.05, -0.085, 1.17], [0.085, 0.04, 1.40]],
    "smooth": CH, "pin": {"xyz": [0.02, -0.03, 1.29]}, "zoom": 0.62,
    "organ": {"tissue": {**{c: "myocardium" for c in CH}, **VES}, "alpha": {**{c: 0.45 for c in CH}, **{v: 0.55 for v in VES}},
              "vessels": [{"name": n, "pts": q, "r": [0.0042, 0.0042], "kind": "aorta", "alpha": 0.55} for n, q in PV.items()],
              "rings": [{"name": n, "at": a, "r": 0.012, "wall": 0.6, "kind": "cusp"} for n, a in VALVES.items()]}}

# the brachial plexus drawn on the neck model's bones (the atlas has no plexus): five stages, roots to branches. Points are
# body coordinates measured from the vertebrae, clavicle and humerus boxes (Blender, Dec 20); the layout is schematic.
def _plexus():
    ZR = {"C5": 1.480, "C6": 1.466, "C7": 1.452, "C8": 1.438, "T1": 1.426}
    TJ = {"S": (-0.078, 0.012, 1.420), "M": (-0.080, 0.012, 1.408), "I": (-0.078, 0.012, 1.396)}  # trunks start
    TE = {"S": (-0.115, 0.010, 1.405), "M": (-0.115, 0.010, 1.390), "I": (-0.115, 0.010, 1.376)}  # trunks end
    CH = {"L": (-0.145, -0.002, 1.372), "M": (-0.145, 0.004, 1.352), "P": (-0.145, 0.026, 1.362)}  # cords start
    CT = {"L": (-0.160, -0.004, 1.325), "M": (-0.158, 0.004, 1.318), "P": (-0.165, 0.028, 1.322)}  # cords end
    segs = {"roots": [], "trunks": [], "divisions": [], "cords": [], "branches": []}
    tr = {"C5": "S", "C6": "S", "C7": "M", "C8": "I", "T1": "I"}
    for r, z in ZR.items():
        segs["roots"].append((f"Root {r}", (-0.030, 0.030, z), TJ[tr[r]], 0.0034))
    for k, nm in (("S", "superior"), ("M", "middle"), ("I", "inferior")):
        segs["trunks"].append((f"Trunk {nm}", TJ[k], TE[k], 0.0048))
    for k, c, pos in (("S", "L", "anterior"), ("M", "L", "anterior"), ("I", "M", "anterior"),
                      ("S", "P", "posterior"), ("M", "P", "posterior"), ("I", "P", "posterior")):
        segs["divisions"].append((f"Division {k} {pos}", TE[k], CH[c], 0.0030))
    for k, nm in (("L", "lateral"), ("M", "medial"), ("P", "posterior")):
        segs["cords"].append((f"Cord {nm}", CH[k], CT[k], 0.0046))
    for nm, a, b in (("Musculocutaneous", CT["L"], (-0.195, -0.010, 1.200)), ("Median", CT["M"], (-0.178, 0.000, 1.150)),
                     ("Ulnar", CT["M"], (-0.160, 0.012, 1.140)), ("Radial", CT["P"], (-0.205, 0.040, 1.180)),
                     ("Axillary", CT["P"], (-0.192, 0.030, 1.352))):
        segs["branches"].append((f"{nm} nerve", a, b, 0.0040))
    bands, groups = [], []
    for stage in segs.values():
        g = []
        for n, a, b, w in stage:
            bands.append({"name": n, "from": {"xyz": list(a)}, "to": {"xyz": list(b)}, "width": w * 1.5, "thick": w * 1.2, "kind": "nerve"})
            g.append(n)
        groups.append(g)
    return bands, groups


PLEX_BANDS, PLEX_GROUPS = _plexus()
PLEX_BONES = ["Vertebra C5", "Vertebra C6", "Vertebra C7", "Vertebra T1", "Vertebra T2", "Vertebra T3",
              "Clavicle.r", "Scapula.r", "Humerus.r", "First rib.r", "Manubrium of sternum"]

KNEE_PARTS = ["Femur.r", "Tibia.r", "Fibula.r", "Medial meniscus.r", "Lateral meniscus.r", "Anterior cruciate ligament.r",
              "Posterior cruciate ligament.r", "Superficial part of tibial collateral ligament.r", "Fibular collateral ligament.r"]
FOOT_FIXED = ["Tibia.r", "Fibula.r"]
FOOT_MOVING = [n for n in PARTS["foot"] if n not in FOOT_FIXED and "tendon" not in n and "aponeurosis" not in n]
# cranial nerve tests: the right eye following a finger in an H (III, IV, VI): the globe turns about its centre, and the
# muscle doing the pull glows (abducted: lateral rectus, up = superior rectus, down = inferior rectus; adducted: medial
# rectus, up = inferior oblique, down = superior oblique). The loop is 6.4 s (lofi-12, 8 beats = 192 frames).
EYE_C = [-0.0305, -0.0633, 1.5907]
EYE_ALL = ["Cornea.r", "Inferior oblique muscle.r", "Inferior rectus muscle.r", "Iris.r", "Lateral rectus muscle.r", "Lens.r",
           "Medial rectus muscle.r", "Sclera.r", "Superior oblique muscle.r", "Superior rectus muscle.r"]
GLOBE = ["Cornea.r", "Iris.r", "Lens.r", "Sclera.r"]
LOOP_S = 6.4


def eye_glow(part, up, peak, hold=0.04, ramp=0.05):
    """A muscle glow, in loop phases: up from `peak - hold - ramp`, full through `peak + hold`, back down by + ramp."""
    k = [[0.0, 0.0]]
    k += [[peak - hold - ramp, 0.0], [peak - hold, 1.0], [peak + hold, 1.0], [peak + hold + ramp, 0.0], [1.0, 0.0]]
    return {"parts": [part], "color": [1.0, 0.5, 0.05], "strength": 6.0, "keys": [[round(a * LOOP_S, 4), b] for a, b in k]}

SHOTS = {
    "carpal-bones": {
        "scene": "parts",
        "show": {"model": "forearm", "parts": ["Radius.r", "Ulna.r"] + CARPALS, "orient": [0, 180, 0], "frame": [[-0.305, -0.05, 0.80], [-0.225, 0.0, 0.905]],
                 "pin": {"xyz": [-0.265, -0.02, 0.85]}, "zoom": 0.6},
        "cam": {"zoom": 0.62, "focus": [-0.265, -0.02, 0.855], "turn": [-30, 18, 2], "push": 0.2, "push_cycles": 1},  # v3: opens turned -30 degrees
        "wave": {**pulse([[c] for c in CARPALS], GOLDW, 4.0), "offset": 0.5},
        "shift": [0, 300], "backdrop": NAVY, "stage": {"exposure": -0.9},
    },
    "rotator-cuff": {
        "scene": "parts",
        "show": {"model": "shoulder_mm", "parts": CUFF + ["Scapula.r", "Humerus.r", "Clavicle.r"], "orient": [0, 0, 180],
                 "ghost": ["Scapula.r"], "ghost_alpha": 0.3, "pin": {"part": "Scapula.r", "at": [0.5, 0.5, 0.5]}, "zoom": 0.6},
        "cam": {"zoom": 0.88, "focus": [-0.15, 0.05, 1.31], "turn": [0, 22, 2], "push": 0.22, "push_cycles": 1},
        "wave": pulse([[m] for m in CUFF], [1.0, 0.5, 0.05], 4.0, 0.2),
        "shift": [110, 520], "backdrop": NAVY, "stage": {"exposure": -0.9},
    },
    "heart-blood-flow": {
        "scene": "parts", "show": HEART_SHOW,
        "cam": {"zoom": 0.9, "focus": [0.02, -0.02, 1.29], "turn": [35, 18, 2], "push": 0.2},  # v3: opens turned 35 degrees
        "wave": {**pulse(HEART_GROUPS, [1.0, 0.4, 0.0], 5.0, 0.1), "offset": 0.4},
        "shift": [0, 680], "backdrop": NAVY, "stage": {"exposure": -0.9},
    },
    "brachial-plexus": {
        "scene": "parts",
        "show": {"model": "neck", "parts": PLEX_BONES, "orient": [0, 0, 0], "bands": PLEX_BANDS,
                 "frame": [[-0.25, -0.06, 1.12], [0.03, 0.09, 1.50]], "pin": {"xyz": [-0.1, 0.01, 1.35]}, "zoom": 0.6},
        "cam": {"zoom": 0.86, "focus": [-0.1, 0.01, 1.35], "turn": [0, 20, 2], "push": 0.22, "push_cycles": 1},
        "wave": pulse(PLEX_GROUPS, [1.0, 0.5, 0.0], 6.0, 0.2),
        "shift": [0, 530], "backdrop": NAVY, "stage": {"exposure": -0.9},
    },
    "knee-ligaments": {
        "scene": "parts",
        "show": {"model": "knee", "parts": KNEE_PARTS, "orient": [0, 0, 0], "frame": [[-0.14, -0.03, 0.34], [-0.03, 0.07, 0.53]],
                 "smooth": ["Medial meniscus.r", "Lateral meniscus.r"], "ghost": ["Femur.r", "Tibia.r", "Fibula.r"], "ghost_alpha": 0.14,
                 "pin": {"xyz": [-0.078, 0.034, 0.43]}, "zoom": 0.8},
        "cam": {"zoom": 0.66, "focus": [-0.078, 0.034, 0.435], "turn": [-10, 22, 2], "push": 0.22},
        "wave": pulse([["Anterior cruciate ligament.r"], ["Posterior cruciate ligament.r"],
                       ["Superficial part of tibial collateral ligament.r"], ["Fibular collateral ligament.r"]],
                      [1.0, 0.45, 0.0], 5.0, 0.2),
        "shift": [0, 390], "backdrop": NAVY, "stage": {"exposure": -0.9},
    },
    "dorsi-plantar": {
        "scene": "parts",
        "show": {"model": "foot", "parts": FOOT_FIXED + FOOT_MOVING, "orient": [68, 0, 90],
                 "frame": [[-0.13, -0.15, 0.0], [-0.04, 0.10, 0.25]], "pin": {"xyz": [-0.075, 0.037, 0.072]}, "zoom": 0.6},
        "moves": [{"parts": FOOT_MOVING, "pivot": {"xyz": [-0.075, 0.037, 0.072]}, "cycles": 2,
                   "keys": [[0, 0, 0, 0], [0.25, -22, 0, 0], [0.5, 0, 0, 0], [0.75, 38, 0, 0], [1, 0, 0, 0]]}],
        "cam": {"zoom": 0.7, "focus": [-0.075, 0.0, 0.11]},
        "shift": [0, 380], "backdrop": NAVY, "stage": {"exposure": -0.9},
    },
    "cranial-nerve-tests": {
        "scene": "parts",
        "show": {"model": "eye", "parts": EYE_ALL, "orient": [-25, 0, -40], "frame": [[-0.05, -0.09, 1.56], [-0.01, -0.02, 1.62]],
                 "pin": {"xyz": EYE_C}, "zoom": 0.5,
                 "flares": [eye_glow("Lateral rectus muscle.r", 0, 0.1, 0.05), eye_glow("Superior rectus muscle.r", 0, 0.2),
                            eye_glow("Inferior rectus muscle.r", 0, 0.3), eye_glow("Medial rectus muscle.r", 0, 0.62, 0.06),
                            eye_glow("Inferior oblique muscle.r", 0, 0.7), eye_glow("Superior oblique muscle.r", 0, 0.8)]},
        "moves": [{"parts": GLOBE, "pivot": {"xyz": EYE_C}, "cycles": 1,
                   "keys": [[0, 0, 0, 0], [0.1, 0, 0, -25], [0.2, -18, 0, -25], [0.3, 18, 0, -25], [0.4, 0, 0, -25],
                            [0.5, 0, 0, 0], [0.6, 0, 0, 20], [0.7, -18, 0, 20], [0.8, 18, 0, 20], [0.9, 0, 0, 20], [1, 0, 0, 0]]}],
        "cam": {"zoom": 0.48, "focus": EYE_C, "turn": [0, 18, 2], "push": 0.2, "push_cycles": 1},
        "shift": [-110, 480], "backdrop": NAVY, "stage": {"exposure": -0.9},
    },
}


DRAFTS = [
    draft("carpal-bones", "8 wrist bones,\n1 sentence ↓",  # Dec 20 v3 (was "A&P students: the carpal bones mnemonic that actually works")
          ["\"She Likes To Play, Try To Catch Her\"",
           "Proximal row first, then distal, thumb side to little-finger side.",
           "Trick: the trapeziUM sits under the thUMb."],
          ["Scaphoid: proximal, thumb side; most often fractured",
           "Lunate: proximal, moon-shaped",
           "Triquetrum: proximal, three-cornered",
           "Pisiform: proximal, pea-shaped, on the triquetrum's front",
           "Trapezium: distal, base of the thumb (1st metacarpal)",
           "Trapezoid: distal, base of the index finger (2nd metacarpal)",
           "Capitate: distal, in the center; the largest carpal bone",
           "Hamate: distal, little-finger side, with a hook"],
          "Send this to your A&P lab partner before the bone quiz",
          ["#anatomy", "#anatomyandphysiology", "#nursingstudent", "#premed", "#handanatomy"],
          ["OpenStax Anatomy and Physiology 2e, 8.2 Bones of the Upper Limb", "TeachMeAnatomy: The Carpal Bones"],
          "A&P, nursing and pre-PT students learning the hand; they send it to the lab partner they quiz with."),
    draft("rotator-cuff", "PT students: the rotator cuff in 1 caption ↓",
          ["SITS: Supraspinatus, Infraspinatus, Teres minor, Subscapularis",
           "Together they hold the humerus head in the shallow shoulder socket."],
          ["Supraspinatus: helps abduct the arm; suprascapular nerve",
           "Infraspinatus: lateral rotation; suprascapular nerve",
           "Teres minor: lateral rotation; axillary nerve",
           "Subscapularis: medial rotation; upper/lower subscapular nerves",
           "Greater tubercle: S, I, T. Lesser tubercle: subscapularis",
           "Trap: teres minor is in the cuff, teres major is not"],
          "Send this to your PT school study group",
          ["#anatomy", "#physicaltherapy", "#rotatorcuff", "#kinesiology", "#anatomyandphysiology"],
          ["OpenStax Anatomy and Physiology 2e, 11.5 Muscles of the Pectoral Girdle and Upper Limbs",
           "TeachMeAnatomy: The Rotator Cuff", "StatPearls: Anatomy, Shoulder and Upper Limb, Rotator Cuff"],
          "PT, kinesiology and nursing students; they send it to the study group before the upper limb practical."),
    draft("heart-blood-flow", "Trace one drop of blood through your heart ↓",  # Dec 20 v3 (was "Nursing students: blood through the heart, in order")
          ["Trick: tricuspid on the right, bicuspid (mitral) on the left.",
           "Tri comes before bi, like a tricycle before a bicycle."],
          ["Vena cavae (superior, inferior): oxygen-poor blood from body",
           "Right atrium",
           "Tricuspid valve",
           "Right ventricle",
           "Pulmonary valve",
           "Pulmonary arteries: oxygen-poor blood to the lungs",
           "Lungs: drop off carbon dioxide, pick up oxygen",
           "Pulmonary veins: oxygen-rich blood back to the heart",
           "Left atrium",
           "Mitral (bicuspid) valve",
           "Left ventricle: thickest wall, pumps to the whole body",
           "Aortic valve",
           "Aorta: out to the body"],
          "Send this to the friend you're studying cardio with",
          ["#anatomy", "#nursingstudent", "#nursingschool", "#cardiology", "#premed"],
          ["OpenStax Anatomy and Physiology 2e, 19.1 Heart Anatomy", "StatPearls: Physiology, Cardiac"],
          "Nursing, A&P and pre-med students before the cardiovascular exam; they send it to a cardio study partner."),
    draft("brachial-plexus", "Pre-med students: the brachial plexus, finally simple ↓",
          ["Order: Roots, Trunks, Divisions, Cords, Branches \U0001F9E0"],
          ["Roots: C5 to T1 (front branches of spinal nerves)",
           "Trunks: superior (C5, C6), middle (C7), inferior (C8, T1)",
           "Divisions: each trunk splits anterior/posterior (6 in all)",
           "Cords: named lateral, posterior, medial by the axillary artery",
           "Musculocutaneous nerve: biceps, brachialis (elbow flexors)",
           "Axillary nerve: deltoid and teres minor",
           "Radial nerve: arm/forearm extensors; injury: wrist drop",
           "Median: most forearm flexors, thumb; squeezed in carpal tunnel",
           "Ulnar nerve: most small hand muscles; injury: claw hand"],
          "Send this to your anatomy lab group",
          ["#anatomy", "#premed", "#medstudent", "#brachialplexus", "#anatomyandphysiology"],
          ["OpenStax Anatomy and Physiology 2e, 13.4 The Peripheral Nervous System", "TeachMeAnatomy: The Brachial Plexus",
           "StatPearls: Anatomy, Shoulder and Upper Limb, Brachial Plexus"],
          "Pre-med, med and PT students; they send it to the anatomy lab group before the upper limb exam."),
    draft("knee-ligaments", "PT students: the 4 main knee ligaments in 1 caption ↓",
          ["ACL = anterior cruciate, PCL = posterior cruciate, MCL = medial collateral, LCL = lateral collateral.",
           "Trick: the ACL attaches at the front of the top of the shin bone, the PCL at the back."],
          ["ACL: stops shin sliding forward; often torn pivoting or landing",
           "PCL: stops shin sliding back; can tear if shin hits dashboard",
           "MCL: inner side, resists the knee pushed inward (valgus)",
           "LCL: outer side, resists the knee pushed outward (varus)",
           "Not ligaments: menisci, C-shaped cushions between the bones"],
          "Send this to your PT school study buddy",
          ["#anatomy", "#physicaltherapy", "#kneeanatomy", "#sportsmedicine", "#kinesiology"],
          ["OrthoInfo (AAOS): Knee Ligament Injuries", "TeachMeAnatomy: The Knee Joint",
           "StatPearls: Anatomy, Bony Pelvis and Lower Limb, Knee"],
          "PT, athletic training and kinesiology students; they send it to a study buddy before the lower limb practical."),
    draft("dorsi-plantar", "Dorsiflexion vs plantarflexion: never mix them up again ↓",
          ["Dorsiflexion: the dorsum (top of the foot) moves toward the shin.",
           "Plantarflexion: plantar means the sole, like pressing a gas pedal."],
          ["Dorsiflexion: pull the foot up, toes toward the shin",
           "Plantarflexion: point the foot and toes down",
           "Dorsiflexor: tibialis anterior, front of the shin",
           "Plantarflexors: calf (gastrocnemius, soleus) via Achilles",
           "Foot drop: weak dorsiflexion; often common fibular nerve injury",
           "Walking: dorsiflex to clear the toes, plantarflex to push off"],
          "Send this to your A&P lab partner",
          ["#anatomy", "#physicaltherapy", "#nursingstudent", "#kinesiology", "#anatomyandphysiology"],
          ["OpenStax Anatomy and Physiology 2e, 9.5 Types of Body Movements and 11.6 Muscles of the Lower Limb",
           "StatPearls: Foot Drop"],
          "A&P, PT and nursing students; they send it to the lab partner they practice movements with."),
    draft("cranial-nerve-tests", "Nursing students: how to test all 12 cranial nerves ↓",
          [],
          ["Olfactory (I): name a common smell, one nostril at a time",
           "Optic (II): eye chart (acuity) and visual fields",
           "Oculomotor (III): pupil light response, eyelid, follow finger",
           "Trochlear (IV): follow a finger in an H (with III, VI)",
           "Trigeminal (V): face touch (forehead, cheek, jaw); jaw clench",
           "Abducens (VI): eye moves out to the side",
           "Facial (VII): raise brows, shut eyes tight, smile, puff cheeks",
           "Vestibulocochlear (VIII): hear a whisper; Weber and Rinne",
           "Glossopharyngeal (IX): say \"ah\", soft palate rises; gag (with X)",
           "Vagus (X): uvula stays midline on \"ah\"; swallowing, voice",
           "Accessory (XI): shrug and turn the head against resistance",
           "Hypoglossal (XII): stick out the tongue; it should point straight"],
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
