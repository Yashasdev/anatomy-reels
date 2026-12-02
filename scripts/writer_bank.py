"""Writes the studio writer's "types" videos into banks/types/ (the daily writer, docs/STUDIO.md). Nov 30, 2026:
fmt-types-31 (Every way you can hurt your foot) and fmt-types-32 (Every way you can hurt your elbow), both in the
ankle winner's mold ("Every way you can hurt your X", fmt-types-10: 84K). Shots reuse blocks that already rendered
well where they can (the Lisfranc and UCL shots of fmt-types-21, the plantar fascia and elbow shots of the Diagnose
cases 09 and 10). Edit this file and rerun it rather than the JSON.

    python scripts/writer_bank.py

fmt-types-33 (Every way you can break your leg) follows fmt-types-19 (break your wrist) in the same mold, and
fmt-types-34 (Every way you can hurt your thigh) reuses the hamstring, avulsion and groin shots of fmt-types-21 and 22.
Dec 1: fmt-types-38 (Every way you can hurt your hand) reuses the boxer's fracture shot of fmt-types-05; its
other shots are new, built on finger-joint centres measured on the atlas hand.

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
         # the cut points sit inside each shaft where the mesh has a full ring of vertices (Dec 1: the box-fraction
         # points of Nov 30 found an empty cross-section on the sparse shaft, and Blender divided by zero)
         "tears": [{"part": "Tibia.r", **jagged({"xyz": [-0.08, 0.02, 0.217]}, [0.1, 0.15, 1], 0.005, 24, 0.0024, 9)},
                   {"part": "Fibula.r", **jagged({"xyz": [-0.1037, 0.047, 0.218]}, [-0.1, 0.1, 1], 0.003, 12, 0.0016,
                                                 10, 0.2)}],
         "impacts": [0.1], "lit": ["Tibia.r", "Fibula.r"], "hurt": ["Tibia.r", "Fibula.r"],
         "pin": pt("Tibia.r", [0.5, 0.0, 0.4]), "zoom": 0.45, "chart_t": 1.0}

# --- the thigh (model "hamstring" for the back of the thigh, "thigh" for the front and the inner thigh) -----------
HAM_STRAIN = old("top_common", "hamstring")  # fmt-types-22
AVULSION = old("top_season", "avulsion")  # fmt-types-21
GROIN = old("top_common", "groin")  # fmt-types-22
RF, VL, VM, SAR = "Rectus femoris muscle.r", "Vastus lateralis muscle.r", "Vastus medialis muscle.r", "Sartorius muscle.r"
QUADS = ["Hip bone.r", "Femur.r", RF, VL, VM, SAR]
THIGH_FRAME = [[-0.15, -0.06, 0.55], [0.0, 0.09, 1.02]]  # the groin shot's framing
QUAD = {"model": "thigh", "parts": QUADS, "orient": [0, 0, 20], "frame": THIGH_FRAME,
        "tears": [{"part": RF, "at": pt(RF, [0.5, 0.3, 0.6]), "normal": [0, 0, 1], "gap": 0.005, "delay": 0.1}],
        "lit": [RF], "hurt": [RF], "ghost": [VL, VM, SAR], "pin": pt(RF, [0.5, 0.0, 0.6]), "zoom": 0.5, "chart_t": 1.0}
BRUISE = {"model": "thigh", "parts": QUADS, "orient": [0, 0, 45], "frame": THIGH_FRAME,
          "moves": [{"parts": QUADS, "pivot": pt("Femur.r", [0.5, 0.5, 0.5], snap=False), "keys": jolts([0.1], 0.006)}],
          "impacts": [0.1], "lit": [VL], "hurt": [VL], "pulse": 1.2, "ghost": [RF, VM, SAR],
          "pin": pt(VL, [0.5, 0.0, 0.55]), "zoom": 0.5, "chart_t": 1.0}

# --- the hand (model "hand", the right hand; joint centres measured on the atlas mesh, Dec 1) -----------------------
BOXER = old("causes", "boxer")  # fmt-types-05
AX = copy.deepcopy(BOXER["moves"][0]["axes"])  # a finger bends toward the palm about the line across the knuckles
HAND_FRAME = [[-0.3, -0.1, 0.7], [-0.22, -0.01, 0.86]]  # fmt-types-06's finger shot
ULNAR_FRAME = BOXER["frame"]  # the little-finger side
HAND = ["Capitate bone.r", "Hamate bone.r", "Lunate bone.r", "Pisiform bone.r", "Scaphoid bone.r", "Trapezium bone.r",
        "Trapezoid bone.r", "Triquetrum bone.r"] + [f"{o} metacarpal bone.r" for o in ("First", "Second", "Third", "Fourth", "Fifth")] + \
       [f"{k} phalanx of {f} finger of hand.r" for f in ("first", "second", "third", "fourth", "fifth")
        for k in ("Proximal", "Middle", "Distal") if not (f == "first" and k == "Middle")]
def ph(kind, finger):
    return f"{kind} phalanx of {finger} finger of hand.r"
J = {"mcp1": [-0.3141, -0.0498, 0.8138], "dip3": [-0.2851, -0.0809, 0.7099], "pip2": [-0.308, -0.0552, 0.735],
     "mcp4": [-0.2565, -0.0395, 0.7758], "dip5": [-0.2297, -0.0712, 0.7351], "tip5": [-0.2302, -0.0765, 0.7299]}

MALLET = {"model": "hand", "orient": [15, -25, -15], "frame": HAND_FRAME,
          "moves": [{"parts": [ph("Distal", "third")], "pivot": {"xyz": J["dip3"]},
                     "keys": [[0, 0, 0, 0], [0.16, -40, 0, 0], [1.6, -40, 0, 0]], "axes": AX}],
          "lit": [ph("Distal", "third")], "hurt": [ph("Distal", "third")], "pin": pt(ph("Distal", "third"), [0.5, 0.5, 0.5]),
          "focus": {"xyz": J["dip3"]}, "zoom": 0.4, "chart_t": 1.0}

INDEX = [ph("Proximal", "second"), ph("Middle", "second"), ph("Distal", "second")]
JAMMED = {"model": "hand", "orient": [15, -25, -15], "frame": HAND_FRAME,
          "moves": [{"parts": HAND, "pivot": pt("Capitate bone.r", [0.5, 0.5, 0.5], snap=False), "keys": jolts([0.1], 0.003)}],
          "blobs": [{"name": "pain", "at": {"xyz": J["pip2"]}, "size": [0.0075] * 3, "kind": "disc", "grow": [0.1, 0.35]}],
          "impacts": [0.1], "lit": INDEX, "hurt": ["pain"], "pulse": 1.4, "pin": {"xyz": J["pip2"]},
          "focus": {"xyz": J["pip2"]}, "zoom": 0.4, "chart_t": 1.0}

THUMB = [ph("Proximal", "first"), ph("Distal", "first")]
UCL_T = "Thumb ligament (UCL)"
m1 = J["mcp1"]
SKIER = {"model": "hand", "orient": [0, 0, 60], "frame": HAND_FRAME,
         "moves": [{"parts": THUMB, "pivot": {"xyz": m1}, "keys": [[0, 0, 0, 0], [0.15, 0, 35, 0], [1.3, 0, 35, 0], [2.3, 0, 12, 0]]}],
         "bands": [{"name": UCL_T, "from": {"xyz": [m1[0] + 0.0045, m1[1], m1[2] + 0.006]},
                    "to": {"xyz": [m1[0] + 0.0045, m1[1] - 0.002, m1[2] - 0.006], "group": 1}, "width": 0.004, "thick": 0.002}],
         "tears": [{"part": UCL_T, "at": pt(UCL_T, [0.5, 0.5, 0.5]), "normal": [0, -0.16, -1], "groups": [0, 1],
                    "gap": 0.0015, "delay": 0.15}],
         "lit": [UCL_T] + THUMB, "hurt": [UCL_T], "pin": pt(UCL_T, [0.5, 0.5, 0.5]), "focus": {"xyz": m1},
         "zoom": 0.4, "chart_t": 1.0}

D5 = ph("Distal", "fifth")
DOOR = {"model": "hand", "orient": [0, 0, -70], "frame": ULNAR_FRAME,
        "moves": [{"parts": HAND, "pivot": pt("Capitate bone.r", [0.5, 0.5, 0.5], snap=False), "keys": jolts([0.1], 0.004)}],
        "tears": [{"part": D5, "at": {"xyz": J["tip5"]}, "normal": [-0.07, -0.71, -0.7], "gap": 0.001, "chips": 16,
                   "delay": 0.1}],
        "impacts": [0.1], "lit": [D5], "hurt": [D5], "pin": pt(D5, [0.5, 0.5, 0.5]), "focus": {"xyz": J["tip5"]},
        "zoom": 0.35, "chart_t": 1.0}

RING = [ph("Proximal", "fourth"), ph("Middle", "fourth"), ph("Distal", "fourth")]
TRIGGER = {"model": "hand", "orient": [15, -25, -15], "frame": HAND_FRAME,
           "moves": [{"parts": RING, "pivot": {"xyz": J["mcp4"]},
                      "keys": [[0, -55, 0, 0], [1.0, -55, 0, 0], [1.12, 0, 0, 0], [2.6, 0, 0, 0]], "axes": AX}],
           "lit": RING, "pin": {"xyz": J["mcp4"]}, "focus": {"xyz": J["mcp4"]}, "zoom": 0.45, "chart_t": 1.6}

# --- Dec 1 (2nd run): sequels of the knee hit (fmt-types-17: 71K views, 1.59% shares), per priority.md ------------
# landmarks measured on the atlas meshes (Dec 1): the tibial tuberosity's front at about (-0.084, -0.005, 0.395),
# the kneecap's front at y -0.0187, the lateral femoral epicondyle at (-0.116, 0.034, 0.46), the femoral head's
# centre near (-0.078, 0.006, 0.863), the greater trochanter's outer face at (-0.1485, 0.012, 0.835)
KJ = {"xyz": [-0.088, 0.028, 0.455]}  # the knee's hinge, as fmt-types-17 bends it
KNEE_BONES = ["Femur.r", "Tibia.r", "Fibula.r", "Patella.r"]
KNEE_FRAME = [[-0.14, -0.03, 0.3], [-0.03, 0.07, 0.58]]
P_TENDON = {"name": "Patellar tendon", "from": pt("Patella.r", [0.5, 0.2, 0.0]), "to": pt("Tibia.r", [0.42, 0.0, 0.86]),
            "width": 0.022, "thick": 0.0045}


def bends(deg, n, step=0.45):
    """Keys for n bends of the knee (fmt-types-17's jumper's knee: the shin swings back deg, then straightens)."""
    keys = [[0, 0, 0, 0]]
    for i in range(n):
        keys += [[step * (2 * i + 1), deg, 0, 0], [step * (2 * i + 2), 0, 0, 0]]
    return keys


TENDON = {"model": "knee", "parts": KNEE_BONES, "orient": [0, 0, 55], "frame": KNEE_FRAME,
          "moves": [{"parts": ["Patella.r"], "pivot": pt("Patella.r", [0.5, 0.5, 0.5], snap=False),
                     "keys": [[0, 0, 0, 0], [0.15, -8, 0, 0, 0, 0.003, 0.022], [1.8, -8, 0, 0, 0, 0.003, 0.022]]}],
          "bands": [P_TENDON],
          "tears": [{"part": "Patellar tendon", "at": pt("Patellar tendon", [0.5, 0.5, 0.5]), "normal": [0, 0.25, 1],
                     "groups": [1, 0], "gap": 0.004, "delay": 0.08}],
          "lit": ["Patellar tendon", "Patella.r"], "hurt": ["Patellar tendon"],
          "pin": pt("Patellar tendon", [0.5, 0.0, 0.3]), "zoom": 0.55, "chart_t": 1.0}

PCL = old("hurt_knee", "acl")
PCL.update({"orient": [0, 0, -75], "lit": ["Posterior cruciate ligament.r"], "hurt": ["Posterior cruciate ligament.r"],
            "pin": pt("Posterior cruciate ligament.r", [0.5, 0.7, 0.5]), "chart_t": 1.0})
PCL["moves"][0]["keys"] = [[0, 0, 0, 0], [0.22, 14, 0, 0, 0, 0.009, 0], [1.4, 14, 0, 0, 0, 0.009, 0],
                           [2.4, 7, 0, 0, 0, 0.0045, 0]]
PCL["tears"] = [{"part": "Posterior cruciate ligament.r", "at": pt("Posterior cruciate ligament.r", [0.5, 0.5, 0.5]),
                 "normal": [0, 0.35, -0.94], "groups": [1, 0], "gap": 0.003, "delay": 0.1}]

RUNNERS = old("hurt_knee", "jumpers")
RUNNERS.pop("bands")
RUNNERS.update({"lit": ["Patella.r"], "hurt": ["Patella.r"], "pulse": 1.2, "pin": pt("Patella.r", [0.5, 0.0, 0.5]),
                "chart_t": 1.0})

EPI = [-0.1205, 0.033, 0.462]  # just outside the lateral femoral epicondyle
ITB = {"model": "knee", "parts": KNEE_BONES, "orient": [0, 0, 85], "frame": KNEE_FRAME,
       "moves": [{"parts": ["Tibia.r", "Fibula.r"], "pivot": KJ, "keys": bends(40, 4)},
                 {"parts": ["Patella.r"], "pivot": KJ, "keys": bends(28, 4)}],
       "bands": [{"name": "IT band", "from": {"xyz": [-0.1215, 0.03, 0.6]}, "to": {"xyz": EPI}, "width": 0.02,
                  "thick": 0.0025},
                 {"name": "IT band end", "from": {"xyz": EPI}, "to": {"xyz": [-0.1095, 0.01, 0.414], "group": 1},
                  "width": 0.016, "thick": 0.0025}],
       "blobs": [{"name": "Sore spot", "at": {"xyz": [-0.1225, 0.033, 0.462]}, "size": [0.003, 0.009, 0.009],
                  "kind": "disc", "grow": [0.1, 0.5]}],
       "lit": ["IT band", "IT band end"], "hurt": ["Sore spot"], "pulse": 1.2, "pin": {"xyz": EPI},
       "zoom": 0.55, "chart_t": 1.0}

OSGOOD = {"model": "knee", "parts": KNEE_BONES, "orient": [0, 0, 70], "frame": KNEE_FRAME,
          "moves": [{"parts": ["Tibia.r", "Fibula.r"], "pivot": KJ, "keys": bends(50, 3)},
                    {"parts": ["Patella.r"], "pivot": KJ, "keys": bends(35, 3)}],
          "bands": [{**P_TENDON, "from": pt("Patella.r", [0.5, 0.2, 0.0])}],
          "blobs": [{"name": "Bump", "at": {"xyz": [-0.0855, -0.0068, 0.392], "group": 1}, "size": [0.0065, 0.0045, 0.009],
                     "kind": "spur", "grow": [0.1, 1.4]}],
          "lit": ["Patellar tendon"], "hurt": ["Bump"], "pulse": 1.2, "pin": {"xyz": [-0.0855, -0.011, 0.392], "group": 1},
          "zoom": 0.5, "chart_t": 2.0}

BURSA = {"model": "knee", "parts": KNEE_BONES, "orient": [0, 0, 60], "frame": KNEE_FRAME,
         "moves": [{"parts": KNEE_BONES, "pivot": KJ, "keys": jolts([0.1, 0.8], 0.003)}],
         "blobs": [{"name": "Bursa", "at": {"xyz": [-0.086, -0.0215, 0.447], "group": 1}, "size": [0.016, 0.006, 0.019],
                    "kind": "disc", "grow": [0.2, 1.6]}],
         "impacts": [0.1, 0.8], "hurt": ["Bursa"], "pulse": 1.2, "pin": {"xyz": [-0.086, -0.027, 0.447]},
         "zoom": 0.5, "chart_t": 1.8}

# --- the hip (model "thigh": the hip bone, the femur and the thigh muscles) ----------------------------------------
HIP_FRAME = [[-0.16, -0.06, 0.7], [0.0, 0.1, 1.02]]
HEAD = {"xyz": [-0.078, 0.006, 0.863]}  # the femoral head's centre
DISLOC = {"model": "thigh", "parts": ["Hip bone.r", "Femur.r"], "orient": [0, 0, 90], "frame": HIP_FRAME,
          "moves": [{"parts": ["Femur.r"], "pivot": HEAD,
                     "keys": [[0, 0, 0, 0], [0.2, -20, 0, 12, 0, 0.028, 0.012], [1.8, -20, 0, 12, 0, 0.028, 0.012]]}],
          "impacts": [0.1], "lit": ["Femur.r"], "hurt": ["Femur.r"], "pin": pt("Femur.r", [0.6, 0.5, 0.97]),
          "zoom": 0.5, "chart_t": 1.2}
POINTER = {"model": "thigh", "parts": ["Hip bone.r", "Femur.r"], "orient": [0, 0, 60], "frame": HIP_FRAME,
           "moves": [{"parts": ["Hip bone.r", "Femur.r"], "pivot": HEAD, "keys": jolts([0.1], 0.006)}],
           "blobs": [{"name": "Bruise", "at": {**pt("Hip bone.r", [0.0, 0.2, 0.9]), "group": 1}, "size": [0.009] * 3,
                      "kind": "disc", "grow": [0.1, 0.4]}],
           "impacts": [0.1], "lit": ["Hip bone.r"], "hurt": ["Bruise"], "pulse": 1.2,
           "pin": pt("Hip bone.r", [0.0, 0.2, 0.9]), "zoom": 0.5, "chart_t": 1.0}
TROCH = [-0.1485, 0.012, 0.835]
HIP_BURSA = {"model": "thigh", "parts": ["Hip bone.r", "Femur.r"], "orient": [0, 0, 80], "frame": HIP_FRAME,
             "blobs": [{"name": "Hip bursa", "at": {"xyz": [TROCH[0] - 0.003, TROCH[1], TROCH[2]]},
                        "size": [0.0045, 0.011, 0.013], "kind": "disc", "grow": [0.1, 1.0]}],
             "hurt": ["Hip bursa"], "pulse": 1.2, "pin": {"xyz": [TROCH[0] - 0.006, TROCH[1], TROCH[2]]},
             "zoom": 0.5, "chart_t": 1.2}
TFL = "Tensor fasciae latae.r"
FLEXOR = {"model": "thigh", "parts": ["Hip bone.r", "Femur.r", RF, VL, VM, SAR, TFL], "orient": [0, 0, 20],
          "frame": [[-0.16, -0.07, 0.66], [0.0, 0.09, 1.02]],
          "tears": [{"part": RF, "at": pt(RF, [0.5, 0.4, 0.88]), "normal": [0, 0, 1], "gap": 0.005, "delay": 0.1}],
          "lit": [RF], "hurt": [RF], "ghost": [VL, VM, SAR, TFL], "pin": pt(RF, [0.5, 0.0, 0.88]), "zoom": 0.5,
          "chart_t": 1.0}
NECK = old("follower", "femoral")  # fmt-types-15: cracks build up, then the neck gives

# --- the lower back (model "spine"; fmt-types-11's shots, plus a compression fracture and the tailbone) -----------
BACK_STRAIN, DISC, SPONDY, SLIP = (old("back", n) for n in ("strain", "disc", "stress", "slip"))
TAILBONE = old("top_painful", "tailbone")
SPINE = BACK_STRAIN["parts"]
COMPRESS = {"model": "spine", "parts": SPINE, "orient": [0, 0, 100], "frame": [[-0.07, -0.03, 0.84], [0.07, 0.1, 1.19]],
            "moves": [{"parts": SPINE, "pivot": {"xyz": [0, 0.03, 1.0]}, "keys": jolts([0.1], 0.004)}],
            "blobs": [{**b, "at": {**b["at"], "group": 1}} for b in BACK_STRAIN["blobs"]],
            "tears": [{"part": "Vertebra L1", **jagged({"xyz": [0.0, 0.004, 1.117]}, [0, 0.25, 1], 0.003, 18, 0.0016, 12)}],
            "impacts": [0.1], "lit": ["Vertebra L1"], "hurt": ["Vertebra L1"], "pin": pt("Vertebra L1", [0.5, 0.0, 0.5]),
            "zoom": 0.45, "chart_t": 1.0, "chart_frame": [[-0.07, -0.03, 1.0], [0.07, 0.1, 1.19]]}

# --- the ankle, part 2 (model "leg"; fmt-types-10's shots and framing). Landmarks measured Dec 1: the medial
# malleolus' tip at (-0.054, 0.032, 0.075), its most medial point (-0.046, 0.038, 0.085), the talus' lateral process
# at (-0.096, 0.048, 0.059) just inside the fibula's tip, the tibia's front lip at (-0.070, 0.018, 0.096)
ANKLE_FRAME = [[-0.15, -0.135, 0.0], [-0.03, 0.095, 0.2]]
ANKLE_CHART = [[-0.15, -0.135, 0.0], [-0.03, 0.095, 0.15]]
FOOT_GROUP = ANKLE["moves"][0]["parts"]  # the talus and everything below it
TALUS_PIVOT = pt("Talus.r", [0.5, 0.5, 0.6], snap=False)
BOTH = copy.deepcopy(ANKLE)
BOTH.update({"orient": [0, 0, 5], "lit": ["Fibula.r", "Tibia.r"], "hurt": ["Fibula.r", "Tibia.r"],
             "focus": {"xyz": [-0.078, 0.04, 0.085]}, "zoom": 0.55})  # the close-up holds both bumps
BOTH["tears"].append({"part": "Tibia.r", "at": {"xyz": [-0.056, 0.035, 0.094]}, "normal": [0.6, 0, -0.8],
                      "groups": [1, 0], "gap": 0.004, "chips": 20, "delay": 0.08})
INSIDE = {"model": "leg", "parts": ANKLE["parts"], "orient": [0, 0, -80], "frame": ANKLE_FRAME,
          "moves": [{"parts": FOOT_GROUP, "pivot": TALUS_PIVOT,
                     "keys": [[0, 0, 0, 0], [0.18, 0, 24, 0], [1.4, 0, 22, 0], [2.4, 0, 9, 0]]}],
          "bands": [{"name": "Deltoid ligament", "from": {"xyz": [-0.048, 0.034, 0.083]},
                     "to": {"xyz": [-0.051, 0.04, 0.058], "group": 1}, "width": 0.012, "thick": 0.003}],
          "tears": [{"part": "Deltoid ligament", "at": pt("Deltoid ligament", [0.5, 0.5, 0.5]), "normal": [0, 0, 1],
                     "groups": [0, 1], "gap": 0.002, "delay": 0.1}],
          "lit": ["Deltoid ligament"], "hurt": ["Deltoid ligament"], "pin": pt("Deltoid ligament", [0.5, 0.5, 0.5]),
          "focus": {"xyz": [-0.05, 0.037, 0.07]}, "zoom": 0.42, "chart_t": 1.0, "chart_frame": ANKLE_CHART}
SNOW = {"model": "leg", "parts": ANKLE["parts"], "orient": [0, 0, 90], "frame": ANKLE_FRAME,
        "moves": [{"parts": FOOT_GROUP, "pivot": TALUS_PIVOT,
                   "keys": [[0, 0, 0, 0], [0.12, -14, 0, 0, 0, 0, -0.002], [0.3, -14, 0, 0], [1.6, -6, 0, 0]]}],
        "tears": [{"part": "Talus.r", "at": {"xyz": [-0.0915, 0.048, 0.059]}, "normal": [-1, 0, -0.2], "gap": 0.002,
                   "chips": 12, "delay": 0.1}],
        "impacts": [0.1], "lit": ["Talus.r"], "hurt": ["Talus.r"], "ghost": ["Fibula.r"],
        "pin": {"xyz": [-0.0965, 0.048, 0.059], "group": 1}, "focus": {"xyz": [-0.094, 0.045, 0.062]},
        "zoom": 0.4, "chart_t": 1.0, "chart_frame": ANKLE_CHART}
ACH = old("ankle", "achilles")
ACH.pop("tears")
ACH["moves"][0]["keys"] = [[0, 0, 0, 0], [0.4, 18, 0, 0], [0.8, 0, 0, 0], [1.2, 18, 0, 0], [1.6, 0, 0, 0],
                           [2.0, 18, 0, 0], [2.4, 0, 0, 0]]
ACH.update({"pulse": 1.2, "pin": pt("Achilles tendon", [0.5, 0.5, 0.3])})
SPURS = [{"name": "Shin spur", "at": {"xyz": [-0.07, 0.0165, 0.094]}, "size": [0.006, 0.003, 0.004], "kind": "spur",
          "grow": [0.1, 0.8]},
         {"name": "Talus spur", "at": {"xyz": [-0.072, 0.0135, 0.074], "group": 1}, "size": [0.006, 0.003, 0.004],
          "kind": "spur", "grow": [0.1, 0.8]}]
IMPINGE = {"model": "leg", "parts": ANKLE["parts"], "orient": [0, 0, 90], "frame": ANKLE_FRAME,
           "moves": [{"parts": FOOT_GROUP, "pivot": TALUS_PIVOT,
                      "keys": [[0, 0, 0, 0], [0.9, 0, 0, 0], [1.3, -18, 0, 0], [1.8, 0, 0, 0], [2.2, -18, 0, 0],
                               [2.7, 0, 0, 0]]}],
           "blobs": SPURS, "hurt": ["Shin spur", "Talus spur"], "pulse": 1.2, "pin": {"xyz": [-0.07, 0.012, 0.09]},
           "focus": {"xyz": [-0.071, 0.016, 0.084]}, "zoom": 0.4, "chart_t": 1.6, "chart_frame": ANKLE_CHART}
WEAK = old("ankle", "rolled")
WEAK.pop("tears")
WEAK["moves"][0]["keys"] = [[0, 0, 0, 0], [0.25, 0, -25, 0], [0.6, 0, 0, 0], [0.95, 0, -25, 0], [1.3, 0, 0, 0],
                            [1.65, 0, -25, 0], [2.0, 0, 0, 0]]
WEAK.update({"pulse": 1.2})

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
    every("fmt-types-34", "hurt_thigh", "thigh", "One rips a tendon off the bone.", [
        ty("hamstring", "HAMSTRING STRAIN", ["Hamstring strain", "a flat-out sprint"], "pop",
           ["Hamstring strain. Sprint flat out,", f"and a muscle at the back of your thigh can {TEAR}.",
            "It's one of the most common injuries in pro soccer."], HAM_STRAIN),
        ty("avulsion", "TORN OFF THE BONE", ["Avulsion", "a sudden split"], "pop",
           ["Torn off the bone. Worse than a pull:", f"the hamstring tendon {TEARS} right off your sit bone.",
            "It often takes surgery to reattach it."], AVULSION),
        ty("quad", "QUAD STRAIN", ["Quad strain", "a hard kick"], "pop",
           ["Quad strain. Kick a ball hard or sprint,", f"and a muscle at the front of your thigh can {TEAR}.",
            "The usual one is the rectus femoris."], QUAD),
        ty("bruise", "THIGH BRUISE", ["Thigh bruise", "a knee to the thigh"], "thud",
           ["Thigh bruise. A knee or a helmet slams into your thigh,",
            "and the muscle underneath bleeds, swells and stiffens."], BRUISE),
        ty("groin", "INNER THIGH", ["Groin pull", "kicking, cutting"], "pop",
           ["Inner thigh strain. Kick or cut hard,", f"and a muscle on the inside of your thigh can {TEAR}.",
            "It's common in soccer and hockey."], GROIN),
    ], ["hamstring", "quad", "groin", "avulsion"],
        ["Felt a pop, or can't put weight on it? Get it checked.", "Which one have *you* had?"],
        "Send this to your rec league teammates ⚽",
        "Hamstring strain: a tear in one of the muscles at the back of the thigh, usually during a sprint; hamstring "
        "injuries are the most common injury in men's professional soccer (UEFA Elite Club Injury Study). Hamstring "
        "avulsion: the hamstring tendon pulls away from where it attaches to the pelvis at the ischial tuberosity "
        "(the sit bone); complete avulsions often need surgery to reattach the tendon (AAOS OrthoInfo; StatPearls). "
        "Quadriceps strain: a tear of a muscle at the front of the thigh, often from kicking or sprinting; the rectus "
        "femoris, which crosses both the hip and the knee, is the one most often strained (StatPearls). Thigh bruise "
        "(quadriceps contusion): a direct blow, such as a knee or helmet in contact sports, crushes the muscle "
        "against the femur, causing bleeding, swelling and stiffness (StatPearls). Groin pull (inner thigh strain): a strain of the "
        "adductor muscles on the inner thigh (most often the adductor longus), from kicking, cutting or quick "
        "changes of direction; common in soccer and ice hockey (OrthoInfo; StatPearls). A pop, a big bruise, or a "
        "leg you can't put weight on: get it checked.",
        ["https://www.ncbi.nlm.nih.gov/books/NBK558936/",
         "https://bjsm.bmj.com/content/45/7/553",
         "https://www.orthoinfo.org/en/diseases--conditions/hamstring-muscle-injuries/",
         "https://www.ncbi.nlm.nih.gov/books/NBK541040/",
         "https://www.ncbi.nlm.nih.gov/books/NBK448111/",
         "https://www.orthoinfo.org/en/diseases--conditions/muscle-contusion-bruise/",
         "https://www.orthoinfo.org/en/diseases--conditions/groin-pull/",
         "https://www.ncbi.nlm.nih.gov/books/NBK557763/"],
        ["#hamstring", "#groinpull", "#sportsinjury", "#soccer", "#anatomy"], "ambient-4",
        "Rec league and high school soccer, football, rugby and hockey players, and runners: almost every player has "
        "pulled or bruised a thigh. They send it to their team chat (this is us: the whole team has had one of these) "
        "and comment which one they've had."),
    every("fmt-types-38", "hurt_hand", "hand", "One of them starts with a punch.", [
        ty("boxer", "BOXER'S FRACTURE", ["Boxer's fracture", "punching"], "snap",
           ["Boxer's fracture. Punch something hard with a closed fist,",
            "and the bone behind your pinky knuckle breaks at its neck."], BOXER),
        ty("mallet", "MALLET FINGER", ["Mallet finger", "a ball to the tip"], "pop",
           ["Mallet finger. A ball hits the tip of your straight finger,",
            f"the tendon that straightens your fingertip {TEARS},",
            "and the tip droops and won't straighten on its own."], MALLET),
        ty("jammed", "JAMMED FINGER", ["Jammed finger", "ball sports"], "thud",
           ["Jammed finger. A ball rams your fingertip back toward your hand,",
            "and the middle knuckle of the finger sprains, swells and stiffens."], JAMMED),
        ty("skier", "SKIER'S THUMB", ["Skier's thumb", "a fall on a ski pole"], "pop",
           ["Skier's thumb. Fall onto your hand while gripping a ski pole,",
            "and the pole bends your thumb back and away from your fingers.",
            f"A ligament at your thumb's lower knuckle {TEARS}."], SKIER),
        ty("door", "BROKEN FINGERTIP", ["Fingertip", "a car door"], "snap",
           ["Broken fingertip. Slam your finger in a car door,",
            "and the small bone in the tip of your finger can crack."], DOOR),
        ty("trigger", "TRIGGER FINGER", ["Trigger finger", "stuck, then snaps"], "pop",
           ["Trigger finger. Your finger gets stuck bent,",
            "then it snaps straight all at once, like a trigger.",
            "The tendon that bends the finger catches in a tight tunnel at its base."], TRIGGER),
    ], ["boxer", "door", "skier", "mallet", "jammed"],
        ["Finger bent wrong, or it won't straighten? Get it checked.", "Which one have *you* had?"],
        "Send this to the friend who punched a wall 👊",
        "Boxer's fracture: a break of the fifth metacarpal (the hand bone that leads to the little finger) at its "
        "neck, just behind the knuckle, usually from punching a hard object with a closed fist. Mallet finger: an "
        "injury to the extensor tendon that straightens the fingertip, often when a ball hits the tip of a straight "
        "finger; the tip droops and can't be straightened on its own (sometimes a small piece of bone pulls off "
        "with the tendon). Jammed finger: a sprain of the finger's middle joint (the PIP joint) when the tip is "
        "rammed back toward the hand, common in ball sports; it swells and stiffens. Skier's thumb: a tear of the "
        "ulnar collateral ligament at the thumb's lower knuckle (the MCP joint), on the side facing the fingers, often "
        "from falling on a hand that grips a ski pole, which bends the thumb back and away from the hand. Broken "
        "fingertip: a fracture of the distal phalanx, the small bone in the fingertip, often from crushing it, as "
        "in a car door. Trigger finger: the tendon that bends the finger catches in its sheath, a tight tunnel at "
        "the base of the finger, so the finger gets stuck bent and then snaps straight. A finger that looks "
        "deformed, or won't straighten: get it checked.",
        ["https://my.clevelandclinic.org/health/diseases/boxers-fracture",
         "https://www.orthoinfo.org/en/diseases--conditions/mallet-finger-baseball-finger",
         "https://www.orthoinfo.org/en/diseases--conditions/sprained-finger",
         "https://www.merckmanuals.com/professional/injuries-poisoning/sprains-and-other-soft-tissue-injuries/ulnar-collateral-ligament-sprains",
         "https://www.aafp.org/pubs/afp/issues/2006/0301/p827.html",
         "https://www.aafp.org/pubs/afp/issues/2001/0515/p1961.html",
         "https://www.orthoinfo.org/en/diseases--conditions/trigger-finger/"],
        ["#boxersfracture", "#handinjury", "#sportsinjury", "#triggerfinger", "#anatomy"], "ambient-1",
        "Teens and adults who play ball sports, climb, ski or lift, and anyone who has punched something in anger: "
        "nearly everyone has jammed a finger. They send it to the friend who punched a wall (a tease, with a real "
        "warning in it), and comment which one they've had."),
    every("fmt-types-39", "hurt_knee_2", "knee", "These are the ones we missed.", [
        ty("tendon", "TORN TENDON", ["Kneecap tendon", "a hard landing"], "pop",
           ["Torn tendon. Land hard from a jump,",
            f"and the thick tendon below your kneecap can {TEAR} right through.",
            "Your kneecap rides up, and you can't straighten your leg."], TENDON),
        ty("pcl", "TORN PCL", ["Torn PCL", "the dashboard injury"], "pop",
           ["Torn [PCL](pˈiː sˈiː ˈɛl). In a car crash, your bent knee slams into the dashboard,",
            "your shin is shoved backward,",
            "and the ligament behind the ACL, inside your knee, gives way."], PCL),
        ty("runners", "RUNNER'S KNEE", ["Runner's knee", "stairs and squats"], "thud",
           ["Runner's knee. A dull ache around or behind your kneecap.",
            "It gets worse on stairs, in squats,",
            "or after sitting a long time with your knees bent."], RUNNERS),
        ty("itband", "IT BAND", ["IT band", "outside of the knee"], "thud",
           ["IT band syndrome. A long band of tissue runs down the outside of your thigh.",
            "In runners and cyclists, it gets sore where it crosses the knee,",
            "so the outside of the knee hurts with every stride."], ITB),
        ty("osgood", "TEEN KNEE BUMP", ["Teen knee bump", "Osgood-Schlatter"], "thud",
           ["Teen knee bump. In kids in a growth spurt who run and jump,",
            "the kneecap tendon pulls on the growing top of the shin bone,",
            "and a sore bump forms just below the knee."], OSGOOD),
        ty("bursa", "HOUSEMAID'S KNEE", ["Knee bursitis", "lots of kneeling"], "thud",
           ["Housemaid's knee. Kneel a lot, like plumbers, roofers and gardeners do,",
            "and a small cushion of fluid in front of your kneecap swells up."], BURSA),
    ], ["tendon", "pcl", "osgood", "itband"],
        ["Can't straighten your leg, or it gives way? Get it checked.", "Which one have *you* had?"],
        "Send this to the friend whose knees hurt on the stairs 🦵",
        "Patellar tendon tear: the patellar tendon runs from the bottom of the kneecap to the top of the shinbone "
        "(the tibial tuberosity); it can tear, often completely, when landing awkwardly from a jump with the knee "
        "partly bent; with a complete tear the kneecap can move up into the thigh and the person can't straighten "
        "the knee (AAOS OrthoInfo). PCL tear: the posterior cruciate ligament, inside the knee behind the ACL, keeps "
        "the shinbone from moving too far backward; a classic cause is the bent knee hitting the dashboard in a car "
        "crash, which pushes the shinbone backward ('dashboard injury'); in sports, a fall onto a bent knee "
        "(OrthoInfo; StatPearls). Runner's knee (patellofemoral pain syndrome): a dull pain around or behind the "
        "kneecap, worse going up or down stairs, squatting, kneeling or sitting a long time with the knees bent "
        "(OrthoInfo; NHS). IT band syndrome: the iliotibial band runs along the outside of the thigh from the hip to "
        "just below the knee; in runners and cyclists it gets irritated where it crosses the outside of the knee "
        "(the lateral femoral epicondyle), causing pain there (StatPearls). Osgood-Schlatter disease: in children in "
        "a growth spurt who run and jump, the patellar tendon pulls on the growth plate at the top of the shinbone "
        "(the tibial tuberosity), causing a painful bump below the knee; it usually goes away when growth stops "
        "(OrthoInfo; NHS). Housemaid's knee (prepatellar bursitis): the bursa, a small fluid-filled sac in front of "
        "the kneecap, swells, often from kneeling a lot, as plumbers, roofers, carpet layers and gardeners do "
        "(OrthoInfo; NHS). A knee you can't straighten, or one that gives way: get it checked.",
        ["https://www.orthoinfo.org/en/diseases--conditions/patellar-tendon-tear/",
         "https://www.orthoinfo.org/en/diseases--conditions/posterior-cruciate-ligament-injuries/",
         "https://www.ncbi.nlm.nih.gov/books/NBK430726/",
         "https://www.orthoinfo.org/en/diseases--conditions/patellofemoral-pain-syndrome/",
         "https://www.ncbi.nlm.nih.gov/books/NBK542185/",
         "https://www.orthoinfo.org/en/diseases--conditions/osgood-schlatter-disease-knee-pain/",
         "https://www.nhs.uk/conditions/osgood-schlatter-disease/",
         "https://www.orthoinfo.org/en/diseases--conditions/knee-bursitis/",
         "https://www.nhs.uk/conditions/knee-pain/"],
        ["#kneepain", "#runnersknee", "#sportsinjury", "#knee", "#anatomy"], "ambient-4",
        "Runners, cyclists, teen athletes and their parents, and anyone who kneels for work: the knee hit "
        "(fmt-types-17: 71K views, 973 shares) showed nearly everyone has a knee story. They send it to the friend "
        "whose knees hurt on the stairs (a tease that's also help: runner's knee is the stairs one), parents send "
        "it about a teen's sore bump, and the chart is their own knee history (comment which one)."),
    every("fmt-types-40", "hurt_hip", "hip", "One can happen from a simple fall.", [
        ty("hip", "BROKEN HIP", ["Broken hip", "a fall, older adults"], "snap",
           ["Broken hip. It's really the top of your thigh bone.",
            "In older adults, a simple fall from standing can do it."], HIP),
        ty("disloc", "DISLOCATED HIP", ["Dislocated hip", "the dashboard"], "pop",
           ["[Dislocated](dˈɪsloʊkˌeɪɾᵻd) hip. In a car crash, your knee slams into the dashboard,",
            "and the ball of your thigh bone is shoved out the back of its socket.",
            "That's an emergency."], DISLOC),
        ty("pointer", "HIP POINTER", ["Hip pointer", "a hit to the ridge"], "thud",
           ["Hip pointer. A helmet or a hard fall hits the top ridge of your hip bone,",
            "and it bruises deep and hurts every time you move."], POINTER),
        ty("flexor", "HIP FLEXOR", ["Hip flexor strain", "sprinting, kicking"], "pop",
           ["Hip flexor strain. Sprint or kick hard,",
            f"and a muscle at the front of your hip, the one that lifts your thigh, can {TEAR}."], FLEXOR),
        ty("bursa", "HIP BURSITIS", ["Hip bursitis", "can't lie on that side"], "thud",
           ["Hip bursitis. A small fluid sac over the bony point on the outside of your hip",
            "gets irritated, so lying on that side hurts."], HIP_BURSA),
        ty("stress", "STRESS FRACTURE", ["Stress fracture", "too many miles"], "snap",
           ["Stress fracture. Add running miles too fast,",
            "and tiny cracks build up in the neck of your thigh bone, near the hip.",
            "[Groin](ɡɹˈɔɪn) pain when you run? Get it checked fast."], NECK),
    ], ["hip", "disloc", "pointer", "flexor"],
        ["Can't put weight on it after a fall? Get it checked right away.", "Which one have *you* had?"],
        "Send this to the parent who still climbs on chairs to reach things 🦴",
        "Hip fracture: a break of the upper part of the thigh bone (femur), just below the hip joint; in older adults "
        "most come from a fall, often from standing height (AAOS OrthoInfo; StatPearls). Hip dislocation: the ball "
        "of the femur is forced out of its socket; most are posterior (out the back), classically when the bent knee "
        "hits the dashboard in a car crash; it is a medical emergency (OrthoInfo; StatPearls). Hip pointer: a bruise "
        "of the iliac crest, the top ridge of the hip bone, from a direct blow such as a helmet or a fall in contact "
        "sports; it hurts to move (StatPearls). Hip flexor strain: a tear in one of the muscles at the front of the "
        "hip that lift the thigh (the iliopsoas and the rectus femoris), often from sprinting or kicking "
        "(StatPearls; Cleveland Clinic). Hip bursitis (trochanteric bursitis): the bursa, a small fluid-filled sac "
        "over the bony point of the hip (the greater trochanter), gets irritated; the pain is at the outside of the "
        "hip and is worse lying on that side (OrthoInfo). Femoral neck stress fracture: small cracks in the neck of "
        "the femur from repeated loading, often in runners who increase their training too fast; groin pain with "
        "activity; it can break all the way through, so it needs prompt care (OrthoInfo; StatPearls). Can't put "
        "weight on the leg after a fall: get it checked right away.",
        ["https://www.orthoinfo.org/en/diseases--conditions/hip-fractures/",
         "https://www.ncbi.nlm.nih.gov/books/NBK557514/",
         "https://www.orthoinfo.org/en/diseases--conditions/hip-dislocation/",
         "https://www.ncbi.nlm.nih.gov/books/NBK459319/",
         "https://www.ncbi.nlm.nih.gov/books/NBK538203/",
         "https://my.clevelandclinic.org/health/diseases/22626-hip-flexor-strain",
         "https://www.orthoinfo.org/en/diseases--conditions/hip-bursitis/",
         "https://www.orthoinfo.org/en/diseases--conditions/stress-fractures/",
         "https://www.ncbi.nlm.nih.gov/books/NBK554538/"],
        ["#hippain", "#hipinjury", "#sportsinjury", "#hip", "#anatomy"], "ambient-2",
        "Runners, football and hockey players, dancers, and anyone with an aging parent: the knee hit's audience, one "
        "joint up. Adults send it to the parent who still climbs on chairs to reach things (protect: a fall from "
        "standing is how older adults break a hip), athletes to a teammate with a hip pointer, and they comment which "
        "one they've had."),
    every("fmt-types-41", "hurt_lower_back", "lower back", "You've probably had one.", [
        ty("compress", "CRUSHED VERTEBRA", ["Compression", "thin bones"], "snap",
           ["Crushed vertebra. When bones are thin from osteoporosis,",
            "a hard fall, or even a lift, can crack a vertebra",
            "and squash it flatter. It's called a compression fracture."], COMPRESS),
        ty("strain", "MUSCLE STRAIN", ["Muscle strain", "lift or twist wrong"], "pop",
           ["Muscle strain. Lift or twist wrong,", "and a muscle in your lower back gets overstretched.",
            "It's very common, and usually gets better in a few weeks."], BACK_STRAIN),
        ty("disc", "HERNIATED DISC", ["Herniated disc", "pain down the leg"], "pop",
           ["Herniated disc. The soft center of a disc between two vertebrae pushes out",
            "and presses on a nerve. That's the top cause of sciatica:", "pain shooting down your leg."], DISC),
        ty("stress", "STRESS FRACTURE", ["Stress fracture", "arching sports"], "snap",
           ["Stress fracture. In teens whose sport arches the back,",
            "like gymnastics, a thin bridge at the back of a vertebra can crack."], SPONDY),
        ty("slip", "SLIPPED VERTEBRA", ["Slipped vertebra", "one slides forward"], "thud",
           ["Slipped vertebra. One vertebra slides forward over the one below.",
            "It's called [spondylolisthesis](spˌɑːndɪloʊlɪsθˈiːsɪs)."], SLIP),
        ty("tailbone", "BROKEN TAILBONE", ["Broken tailbone", "a fall onto it"], "snap",
           ["Broken tailbone. Slip on ice and land on your butt,",
            "and the tailbone at the bottom of your spine can crack.",
            "Then it hurts every time you sit down."], TAILBONE),
    ], ["compress", "tailbone", "disc", "strain"],
        ["Back pain with a numb [groin](ɡɹˈɔɪn), or bladder trouble? Go to the ER.",
         "Which one have *you* had?"],
        "Send this to the friend who lifts with their back 🏋️",
        "Vertebral compression fracture: a vertebra cracks and loses height; in people with osteoporosis it can "
        "happen from a minor fall or even everyday activities like lifting, bending or coughing (OrthoInfo; "
        "StatPearls). Low back muscle strain: overstretching or tearing of back muscles, often from lifting or "
        "twisting; very common, and most get better within weeks (OrthoInfo; NHS). Herniated disc: the soft centre "
        "of an intervertebral disc pushes out through its tough outer ring and can press on a nerve root; it is the "
        "most common cause of sciatica, pain that shoots down the leg (OrthoInfo; StatPearls). Spondylolysis: a "
        "stress fracture of the pars interarticularis, a thin bridge of bone at the back of a vertebra, most "
        "common in teens in sports that repeatedly arch the back, such as gymnastics (OrthoInfo). "
        "Spondylolisthesis: one vertebra slips forward over the one below it (OrthoInfo). Broken tailbone (coccyx "
        "fracture): usually from falling backward onto it, as when slipping on ice; sitting hurts (Cleveland "
        "Clinic; StatPearls). Back pain with numbness in the groin or loss of bladder control can be cauda equina "
        "syndrome: go to the ER (NHS; StatPearls).",
        ["https://www.orthoinfo.org/en/diseases--conditions/osteoporosis-and-spinal-fractures/",
         "https://www.ncbi.nlm.nih.gov/books/NBK448171/",
         "https://www.orthoinfo.org/en/diseases--conditions/low-back-pain/",
         "https://www.orthoinfo.org/en/diseases--conditions/herniated-disk-in-the-lower-back/",
         "https://www.ncbi.nlm.nih.gov/books/NBK441822/",
         "https://www.orthoinfo.org/en/diseases--conditions/spondylolysis-and-spondylolisthesis/",
         "https://my.clevelandclinic.org/health/diseases/21970-broken-tailbone",
         "https://www.nhs.uk/conditions/cauda-equina-syndrome/"],
        ["#backpain", "#lowerbackpain", "#herniateddisc", "#sciatica", "#anatomy"], "ambient-5",
        "Gym-goers, movers, nurses, warehouse workers, gymnasts and their parents, and anyone with an aging parent: "
        "most adults have hurt their lower back. They send it to the friend who lifts with their back (a tease with "
        "a real warning), and the closing chart is their own back history (comment which one). Built as an injury "
        "video (things breaking on screen), not the back-pain list that flopped (fmt-types-11)."),
    every("fmt-types-42", "hurt_ankle_2", "ankle", "You've probably had one.", [
        ty("both", "BOTH SIDES", ["Both broken", "a bad twist"], "snap",
           ["Both sides broken. A bad twist can snap",
            "the bony bumps on both sides of your ankle at once.", "Breaks like this often need surgery."], BOTH),
        ty("snow", "SNOWBOARDER'S", ["Snowboarder's", "a hard landing"], "snap",
           ["Snowboarder's ankle. A hard landing while snowboarding",
            "can break a small piece off the outside of the talus, the bone under your shin.",
            "It's often mistaken for a sprain."], SNOW),
        ty("inside", "INSIDE SPRAIN", ["Inside sprain", "foot rolls outward"], "pop",
           ["Inside sprain. Your foot rolls outward,",
            f"and the thick ligament on the inside of your ankle stretches or {TEARS}.",
            "It's much rarer than rolling it inward."], INSIDE),
        ty("achilles", "ACHILLES PAIN", ["Achilles pain", "too much, too soon"], "thud",
           ["Achilles tendinitis. Run or jump more than you're used to,",
            "and the tendon at the back of your heel gets sore and stiff,", "worst first thing in the morning."], ACH),
        ty("spurs", "FOOTBALLER'S", ["Footballer's", "bone spurs"], "thud",
           ["Footballer's ankle. Bone spurs grow on the front of your ankle,",
            "and they pinch when your foot bends all the way up, like in a deep squat."], IMPINGE),
        ty("weak", "UNSTABLE ANKLE", ["Unstable ankle", "it keeps giving way"], "thud",
           ["Unstable ankle. Roll the same ankle again and again,",
            "and the stretched ligaments stop holding it steady,", "so it keeps giving way."], WEAK),
    ], ["both", "snow", "inside", "weak"],
        ["Can't take four steps on it? Get it checked.", "Which one have *you* had?"],
        "Send this to the friend who's rolled the same ankle ten times 🏀",
        "Bimalleolar fracture: both the lateral malleolus (the end of the fibula, the bump on the outside of the "
        "ankle) and the medial malleolus (the end of the tibia, the bump on the inside) break, usually from twisting "
        "or rolling the ankle; because the ankle becomes unstable, most need surgery (AAOS OrthoInfo). Snowboarder's "
        "ankle: a fracture of the lateral process of the talus, the bone that sits under the shinbone, common in "
        "snowboarders; it is often mistaken for an ankle sprain and missed on first X-rays (StatPearls). Medial "
        "(inside) ankle sprain: the deltoid ligament on the inner side of the ankle is stretched or torn when the "
        "foot rolls outward (eversion); it is much less common than the usual outside sprain from rolling the foot "
        "inward (StatPearls). Achilles tendinitis: overuse irritation of the Achilles tendon at the back of the "
        "heel, often from a sudden increase in running or jumping; pain and stiffness are typically worst in the "
        "morning (OrthoInfo). Footballer's ankle (anterior ankle impingement): bone spurs on the front of the tibia "
        "and the talus pinch the front of the ankle when the foot bends all the way up, as in a deep squat (StatPearls). Chronic "
        "ankle instability: after repeated sprains, the stretched outer ligaments no longer hold the ankle steady, "
        "so it keeps giving way (OrthoInfo). Unable to take four steps on the ankle after an injury: get it "
        "checked (the Ottawa ankle rules).",
        ["https://www.orthoinfo.org/en/diseases--conditions/ankle-fractures-broken-ankle/",
         "https://www.ncbi.nlm.nih.gov/books/NBK542324/",
         "https://www.ncbi.nlm.nih.gov/books/NBK459212/",
         "https://www.orthoinfo.org/en/diseases--conditions/achilles-tendinitis/",
         "https://www.ncbi.nlm.nih.gov/books/NBK559293/",
         "https://www.orthoinfo.org/en/diseases--conditions/chronic-ankle-instability/",
         "https://www.ncbi.nlm.nih.gov/books/NBK537058/"],
        ["#ankleinjury", "#anklesprain", "#sportsinjury", "#snowboarding", "#anatomy"], "ambient-4",
        "Basketball, soccer and volleyball players, runners and snowboarders: the ankle winner (fmt-types-10, 84K) "
        "and the knee hit (fmt-types-17, 71K) showed nearly everyone has rolled an ankle. They send it to the friend "
        "who's rolled the same ankle ten times (a tease that's also help: the unstable ankle is that friend), and the chart "
        "is their own ankle history (comment which one)."),
]

def sequel(item, part=2):
    """A numbered sequel of an "every way" video (fmt-types-39: the knee hit's part 2): the same big title from frame 0
    with ", PART 2", "six more" instead of "the six big ones"."""
    file, q = item
    n = len(q["types"])
    words = {2: "two", 3: "three"}[part]
    base = q["title"].split(":")[0]
    q.update({"title": f"{base}, part {part}: {n} more", "hook_title": f"{q['hook_title']}, PART {part}",
              "hook": q["hook"].replace(base + ".", f"{base}, part {words}."),
              "question": q["question"].replace(f"{n} ways", f"{n} more ways"), "intro": f"Here are {n} more.",
              "grid_title": "MORE " + q["grid_title"]})
    return file, q


ITEMS = [sequel(i) if i[1]["id"] in ("fmt-types-39", "fmt-types-42") else i for i in ITEMS]

if __name__ == "__main__":
    for file, q in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {q['id']} {q['title']}")
