"""Writes the second Dec 7 batch of the "Never Mix Them Up Again" study series (#15-#19, fmt-types-63 to 67) into
banks/types/. Same mold as scripts/study_bank.py (fmt-types-43..49, 57: the confusing pair as the big title from
frame 0, "<X> versus <Y>. You'll never mix them up again.", each term on the 3D body with a memory trick and the exam
trap, the closing chart as a study sheet), plus a spoken save line and the series follow reason before the send line.

    python scripts/study_b_bank.py

fmt-types-63 (#15): the 8 carpal bones (trapezium vs trapezoid, "She Looks Too Pretty, Try To Catch Her").
fmt-types-64 (#16): 8 skull bones (sphenoid vs ethmoid, PEST OF 6, maxilla vs mandible).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from writer_bank import BANK, CREDIT, old, pt, ty  # noqa: E402

SEND = "Send this to your lab partner before the practical 📚"
TAGS = ["#anatomy", "#anatomyandphysiology", "#nursingstudent", "#premed", "#physicaltherapy"]
PH = {16: "sˌɪkstˈiːn", 17: "sˌɛvəntˈiːn", 18: "ˌeɪtˈiːn", 19: "nˌaɪntˈiːn", 20: "twˈɛnti"}


def study(id_, file, n, a, b, hook, title, intro, types, flash, ask, why, sources, music, who, send=SEND, **extra):
    """One "Never Mix Them Up Again" video. The outro asks, gives the save line and the series follow reason, then
    names who to send it to."""
    return file, {
        "id": id_, "scene": "parts", "for": who,
        "title": title, "question": f"{a} vs {b}. {ask}",
        "hook": hook, "hook_title": f"{a.upper()} VS {b.upper()}",
        "intro": intro, "flash": flash, "types": types,
        "outro": [ask.replace("you", "*you*", 1),
                  f"Save this for your practical, and follow for [#{n + 1}](nˈʌmbɚ {PH[n + 1]}).",
                  send.rsplit(" ", 1)[0] + "."],
        "grid_title": f"{a.upper()} VS {b.upper()}",
        "why": why, "hashtags": TAGS, "sources": sources, "credit": CREDIT, "send": send, "music": music,
        "caption_extra": f"Never Mix Them Up Again #{n}. Follow for #{n + 1} 👀",
        "goal": "study", **extra}


def two(t, label2, line=1):
    """A pair: the label switches to the second term on its line (and the pin slides, when it rides a group)."""
    return {**t, "label2": label2, **({"switch_line": line} if line != 1 else {})}


def centre(box):
    return [round((a + b) / 2, 4) for a, b in zip(*box)]


# --- fmt-types-63: the 8 carpal bones (model "forearm": radius, ulna and the hand; palm toward the camera) ----------
CARPALS = {  # body-coordinate boxes from assets/models/forearm.blend (palm faces -y, thumb at -x, fingers down -z)
    "Scaphoid bone.r": [[-0.2821, -0.026, 0.8465], [-0.2575, -0.0101, 0.8627]],
    "Lunate bone.r": [[-0.2612, -0.0264, 0.8476], [-0.2439, -0.0092, 0.8608]],
    "Triquetrum bone.r": [[-0.2508, -0.0294, 0.8389], [-0.2397, -0.0134, 0.8532]],
    "Pisiform bone.r": [[-0.2481, -0.0373, 0.8397], [-0.2394, -0.0265, 0.852]],
    "Trapezium bone.r": [[-0.2911, -0.0342, 0.8357], [-0.2734, -0.0167, 0.8565]],
    "Trapezoid bone.r": [[-0.2824, -0.0278, 0.8326], [-0.2707, -0.0123, 0.8457]],
    "Capitate bone.r": [[-0.2732, -0.0269, 0.8319], [-0.2565, -0.009, 0.8553]],
    "Hamate bone.r": [[-0.2603, -0.0335, 0.8309], [-0.2442, -0.0101, 0.8511]],
}
PROXIMAL = ["Scaphoid bone.r", "Lunate bone.r", "Triquetrum bone.r", "Pisiform bone.r"]
DISTAL = ["Trapezium bone.r", "Trapezoid bone.r", "Capitate bone.r", "Hamate bone.r"]
HAND = ["Radius.r", "Ulna.r"] + list(CARPALS) + [
    f"{w} metacarpal bone.r" for w in ("First", "Second", "Third", "Fourth", "Fifth")] + [
    f"{p} phalanx of {f} finger of hand.r" for f in ("first", "second", "third", "fourth", "fifth")
    for p in ("Proximal", "Middle", "Distal") if not (f == "first" and p == "Middle")]
WRIST = [[-0.305, -0.05, 0.80], [-0.225, 0.0, 0.905]]  # the carpals, the metacarpal bases and the forearm's end


def wrist(lit, pin_part, at=(0.5, 0.0, 0.5), orient=(0, 180, 0), zoom=0.6, focus=None):
    """The right wrist with the fingers up and the palm toward the camera (thumb on the right, as you see your own
    right palm), one bone or a row lit, the camera closing in."""
    return {"model": "forearm", "parts": HAND, "orient": list(orient), "frame": WRIST, "lit": lit,
            "pin": pt(pin_part, list(at)), "focus": pt(focus or pin_part, [0.5, 0.5, 0.5]), "zoom": zoom,
            "chart_t": 0.0, "chart_frame": [[-0.3, -0.04, 0.815], [-0.235, 0.0, 0.875]]}


SCAPHOID = wrist(["Scaphoid bone.r"], "Scaphoid bone.r", zoom=0.5)
LUNATE = wrist(["Lunate bone.r"], "Lunate bone.r", zoom=0.5)
TRIQUETRUM = wrist(["Triquetrum bone.r"], "Triquetrum bone.r", (0.0, 0.3, 0.8), (0, 180, -60), 0.45)
PISIFORM = wrist(["Pisiform bone.r"], "Pisiform bone.r", (0.5, 0.0, 0.5), (0, 180, -35), 0.5)
TRAPEZIUM = wrist(["Trapezium bone.r"], "Trapezium bone.r", (0.2, 0.0, 0.5), (0, 180, 25), 0.5)
TRAPEZOID = wrist(["Trapezoid bone.r"], "Trapezoid bone.r", zoom=0.5)
CAPITATE = wrist(["Capitate bone.r"], "Capitate bone.r", zoom=0.5)
HAMATE = wrist(["Hamate bone.r"], "Hamate bone.r", (0.5, 0.0, 0.6), (0, 180, -20), 0.5)

SC, LU = "[Scaphoid](skˈæfɔɪd)", "[Lunate](lˈuːneɪt)"
TQ, PI = "[Triquetrum](tɹaɪkwˈiːtɹəm)", "[Pisiform](pˈɪsɪfɔːɹm)"
TM, TD = "[Trapezium](tɹəpˈiːziəm)", "[Trapezoid](tɹˈæpəzɔɪd)"
CA, HA = "[Capitate](kˈæpɪteɪt)", "Hamate"


def low(w):
    return w.replace("[" + w[1], "[" + w[1].lower(), 1)


# --- fmt-types-64: 8 skull bones (model "head": the skull's bones in body coordinates; face toward -y) ---------------
FACE = ["Frontal bone", "Nasal bone.l", "Nasal bone.r", "Maxilla.l", "Maxilla.r", "Zygomatic bone.l", "Zygomatic bone.r",
        "Lacrimal bone.l", "Lacrimal bone.r"]
SKULL = [[-0.075, -0.101, 1.496], [0.075, 0.104, 1.706]]


def skull(lit, pin_part, at, orient, zoom=0.75, ghost=(), focus=None, **extra):
    return {"model": "head", "orient": list(orient), "frame": SKULL, "lit": list(lit), "ghost": list(ghost),
            "pin": pt(pin_part, list(at)), "focus": pt(focus or pin_part, [0.5, 0.5, 0.5]), "zoom": zoom,
            "chart_t": 0.0, **extra}


VAULT = ["Frontal bone", "Parietal bone.l", "Parietal bone.r"]  # see-through, so the floor shows from above
SPHENOID = skull(["Sphenoid bone"], "Sphenoid bone", [0.2, 0.5, 1.0], (62, 0, 0), 0.55, ghost=VAULT,
                 ghost_alpha=0.12)
ETHMOID = skull(["Ethmoid bone"], "Ethmoid bone", [0.5, 0.3, 1.0], (62, 0, 0), 0.45, ghost=VAULT,
                ghost_alpha=0.12)
PARIETAL = skull(["Parietal bone.l", "Parietal bone.r"], "Parietal bone.r", [0.3, 0.5, 0.9], (35, 0, 60), 0.6)
TEMPORAL = skull(["Temporal bone.l", "Temporal bone.r"], "Temporal bone.r", [0.0, 0.5, 0.5], (0, 0, 90), 0.6)
OCCIPITAL = skull(["Occipital bone"], "Occipital bone", [0.5, 1.0, 0.6], (-25, 0, 160), 0.6)
FRONTAL = skull(["Frontal bone"], "Frontal bone", [0.5, 0.0, 0.7], (0, 0, 20), 0.6)
MAXILLA = skull(["Maxilla.l", "Maxilla.r"], "Maxilla.r", [0.4, 0.0, 0.3], (0, 0, 25), 0.55)
JAW = {"xyz": [0.0, -0.004, 1.565]}  # the jaw joints' line, just in front of the ear canals
MANDIBLE = skull(["Mandible"], "Mandible", [0.5, 0.0, 0.15], (0, 0, 65), 0.6,
                 moves=[{"parts": ["Mandible"], "pivot": JAW,
                         "keys": [[0, 0, 0, 0], [0.6, 10, 0, 0], [1.2, 0, 0, 0], [1.8, 10, 0, 0], [2.4, 0, 0, 0]]}])

SP, ET = "[Sphenoid](sfˈiːnɔɪd)", "[Ethmoid](ˈɛθmɔɪd)"
PA, OC = "[Parietal](pəɹˈaɪɪɾəl)", "[Occipital](ɑːksˈɪpɪɾəl)"
MX, MD = "[Maxilla](mæksˈɪlə)", "[Mandible](mˈændɪbəl)"
PUL = "[pulmonary](pˈʊlmənˌɛɹi)"


# --- fmt-types-65: artery vs vein (model "heart_vessels"; drawn vessels, cross-sections and valves: the "vessels"
# block of render/types_scene.py). Arteries red, veins blue, as atlases draw them; the pulmonary arteries carry
# oxygen-poor blood, so they're blue, and the pulmonary veins red.
CHAMBERS = ["Right atrium", "Right ventricle", "Left atrium", "Left ventricle"]
HEART = {"parts": CHAMBERS, "pivot": {"xyz": [0.025, -0.03, 1.29]}, "axis": [[0.012, -0.02, 1.33], [0.06, -0.065, 1.245]],
         "rhythm": [[-9, 99, "beat"]], "glow_parts": []}  # fmt-types-50's beat


def flow(name, pts, n=24, v=0.03, size=0.0015, **kw):
    """Blood cells running along body points at v m/s (a number, or keys [[t, v]])."""
    return {"kind": "blood", "size": size, "name": name, "path": [{"xyz": p} for p in pts], "n": n,
            "v": v if isinstance(v, list) else [[0, v]], "ride": False, **kw}


AORTA_PTS = [[0.0195, -0.0193, 1.3164], [0.012, -0.025, 1.338], [0.0058, -0.0286, 1.3602], [0.009, -0.012, 1.382],
             [0.014, 0.012, 1.384], [0.0193, 0.0333, 1.3604]]
SVC_PTS = [[-0.0144, -0.023, 1.3742], [-0.0166, -0.0178, 1.3408], [-0.017, -0.02, 1.312]]
IVC_PTS = [[-0.0095, -0.0145, 1.1721], [-0.0146, -0.0218, 1.2627], [-0.016, -0.024, 1.282]]
ART_VEIN = {
    "model": "heart_vessels", "parts": CHAMBERS + ["Ascending aorta", "Aortic arch", "Superior vena cava",
                                                  "Inferior vena cava (thoracic part)"],
    "orient": [0, 0, -25], "frame": [[-0.05, -0.085, 1.17], [0.085, 0.04, 1.40]], "smooth": CHAMBERS,
    "organ": {"tissue": {**{c: "myocardium" for c in CHAMBERS}, "Ascending aorta": "aorta", "Aortic arch": "aorta",
                         "Superior vena cava": "vein", "Inferior vena cava (thoracic part)": "vein"},
              "alpha": {"Ascending aorta": 0.5, "Aortic arch": 0.5, "Superior vena cava": 0.5,
                        "Inferior vena cava (thoracic part)": 0.5},
              "heart": HEART,
              "flows": [flow("Aorta flow", AORTA_PTS, 30), flow("SVC flow", SVC_PTS, 14, 0.02),
                        flow("IVC flow", IVC_PTS, 22, 0.02)]},
    # the label's pin rides an empty move: on the aortic arch, then (on the second line) the superior vena cava
    "moves": [{"parts": [], "pivot": {"xyz": [0.01, -0.02, 1.384]},
               "keys": [[0, 0, 0, 0]], "keys2": [[0, 0, 0, 0], [0.45, 0, 0, 0, -0.025, -0.006, -0.03]]}],
    "pin": {"xyz": [0.01, -0.02, 1.384], "group": 1}, "focus": {"xyz": [0.005, -0.03, 1.31]}, "zoom": 0.85,
    "chart_t": 0.0}

PA_PTS = [[0.03, -0.058, 1.33], [0.026, -0.042, 1.348], [0.024, -0.02, 1.352], [0.0339, 0.0043, 1.3466],
          [0.06, 0.016, 1.31], [0.0862, 0.028, 1.2687]]
RPA_PTS = [[0.024, -0.02, 1.352], [0.0098, -0.0014, 1.341], [-0.012, 0.003, 1.336], [-0.0335, 0.007, 1.3309]]
PV = {  # the four pulmonary veins, from the lungs into the back of the left atrium (drawn: the atlas model lacks them)
    "RPV sup": [[-0.05, 0.045, 1.326], [-0.03, 0.04, 1.322], [-0.01, 0.03, 1.317]],
    "RPV inf": [[-0.05, 0.045, 1.284], [-0.03, 0.04, 1.288], [-0.01, 0.03, 1.293]],
    "LPV sup": [[0.095, 0.045, 1.326], [0.075, 0.04, 1.322], [0.055, 0.03, 1.317]],
    "LPV inf": [[0.095, 0.045, 1.284], [0.075, 0.04, 1.288], [0.055, 0.03, 1.293]],
}
PULMONARY = {
    "model": "heart_vessels", "parts": CHAMBERS + ["Pulmonary trunk", "Left pulmonary artery", "Right pulmonary artery",
                                                  "Aortic arch"],
    "orient": [0, 0, 160], "frame": [[-0.06, -0.085, 1.22], [0.1, 0.05, 1.40]], "smooth": CHAMBERS,
    "organ": {"tissue": {**{c: "myocardium" for c in CHAMBERS}, "Pulmonary trunk": "vein", "Left pulmonary artery": "vein",
                         "Right pulmonary artery": "vein", "Aortic arch": "aorta"},
              "alpha": {"Pulmonary trunk": 0.5, "Left pulmonary artery": 0.5, "Right pulmonary artery": 0.5},
              "heart": HEART,
              "vessels": [{"name": n, "pts": p, "r": [0.0042, 0.0042], "kind": "aorta", "alpha": 0.5} for n, p in PV.items()],
              "flows": [flow("PA flow", PA_PTS, 30, 0.025), flow("RPA flow", RPA_PTS, 14, 0.025)]
              + [flow(f"{n} flow", p, 8, 0.015, size=0.0013) for n, p in PV.items()],
              "notes": [{"text": "PULMONARY ARTERY\nOXYGEN-POOR", "when": [0.3, "L2"],
                         "pins": [{"part": "Left pulmonary artery", "at": [0.5, 0.5, 0.5]}], "place": [540, 1150],
                         "color": [120, 170, 255]},
                        {"text": "PULMONARY VEINS\nOXYGEN-RICH", "when": ["L2", "END"],
                         "pins": [{"obj": "LPV sup"}, {"obj": "RPV sup"}], "place": [540, 1150],
                         "color": [255, 120, 110]}]},
    "moves": [{"parts": [], "pivot": {"xyz": [0.07, 0.022, 1.29]},
               "keys": [[0, 0, 0, 0]], "keys2": [[0, 0, 0, 0], [0.45, 0, 0, 0, 0.0, 0.02, 0.03]]}],
    "pin": {"xyz": [0.07, 0.022, 1.29], "group": 1}, "focus": {"xyz": [0.02, 0.01, 1.31]}, "zoom": 0.85,
    "chart_t": 0.0}

WALLS = {
    "model": "heart_vessels", "parts": CHAMBERS + ["Ascending aorta", "Aortic arch", "Superior vena cava"],
    "orient": [0, 0, -25], "frame": [[-0.08, -0.12, 1.25], [0.09, 0.04, 1.48]], "smooth": CHAMBERS,
    "organ": {"tissue": {**{c: "myocardium" for c in CHAMBERS}, "Ascending aorta": "aorta", "Aortic arch": "aorta",
                         "Superior vena cava": "vein"},
              "alpha": {c: 0.3 for c in CHAMBERS},
              "rings": [{"name": "Artery wall", "at": [0.055, -0.1, 1.44], "r": 0.024, "wall": 0.42, "kind": "aorta",
                         "grow": [[0, 0.0], [0.5, 1.0]]},
                        {"name": "Vein wall", "at": [-0.055, -0.1, 1.44], "r": 0.026, "wall": 0.1, "kind": "vein",
                         "squash": 0.72, "grow": [["L2", 0.0], ["L2+0.5", 1.0]]}],
              "notes": [{"text": "ARTERY\nTHICK, MUSCULAR WALL", "when": [0.6, "END"], "pins": [{"obj": "Artery wall"}],
                         "place": [640, 1130], "color": [255, 120, 110]},
                        {"text": "VEIN\nTHIN WALL, WIDE INSIDE", "when": ["L2+0.5", "END"], "pins": [{"obj": "Vein wall"}],
                         "place": [400, 960], "color": [120, 170, 255]}]},
    "pin": {"xyz": [0.05, -0.1, 1.44]}, "focus": {"xyz": [0.0, -0.08, 1.41]}, "zoom": 0.7, "chart_t": "E2"}

VEIN_PTS = [[-0.07, 0.079, 0.12], [-0.07, 0.077, 0.27], [-0.07, 0.072, 0.42]]
VALVES = {
    "model": "leg", "parts": ["Tibia.r", "Fibula.r", "Femur.r", "Patella.r", "Talus.r", "Calcaneus.r"],
    "orient": [0, 0, -90], "frame": [[-0.12, -0.01, 0.15], [-0.03, 0.09, 0.40]],
    "organ": {"vessels": [{"name": "Leg vein", "pts": VEIN_PTS, "r": [0.0085, 0.0085], "kind": "vein", "alpha": 0.3}],
              "valves": [{"name": "Valve low", "at": [-0.07, 0.0785, 0.2], "axis": [0, 0, 1], "r": 0.008,
                          "open": [[0, 0.0], [0.4, 1.0], [1.6, 1.0], [2.0, 0.0], ["L2", 0.0], ["L2+0.4", 1.0],
                                   ["L2+1.4", 1.0], ["L2+1.8", 0.0]]},
                         {"name": "Valve high", "at": [-0.07, 0.0755, 0.32], "axis": [0, 0, 1], "r": 0.008,
                          "open": [[0, 0.0], [0.4, 1.0], [1.6, 1.0], [2.0, 0.0], ["L2", 0.0], ["L2+0.4", 1.0],
                                   ["L2+1.4", 1.0], ["L2+1.8", 0.0]]}],
              "flows": [flow("Leg flow", VEIN_PTS, 40, size=0.0019,
                             v=[[0, 0.0], [0.4, 0.05], [1.6, 0.05], [1.9, 0.0], ["L2", 0.0], ["L2+0.4", 0.05],
                                ["L2+1.4", 0.05], ["L2+1.7", 0.0]])],
              "notes": [{"text": "VEIN IN YOUR CALF", "when": [0.2, "L2"], "pins": [{"obj": "Leg vein"}],
                         "place": [540, 1150], "color": [120, 170, 255]},
                        {"text": "ONE-WAY VALVE", "when": ["L2", "END"], "pins": [{"obj": "Valve low 0"}],
                         "place": [540, 1150], "color": [240, 228, 205]}]},
    "pin": {"xyz": [-0.07, 0.0785, 0.21]}, "focus": {"xyz": [-0.07, 0.075, 0.25]}, "zoom": 0.45, "chart_t": "L2+1.0"}

CORONARY = {k: v for k, v in old("minutes_top5", "attack").items() if k not in ("flash_window",)}
CORONARY["organ"] = {k: v for k, v in CORONARY["organ"].items() if k not in ("lumps", "regions")}
CORONARY["organ"]["flows"] = [{k: v for k, v in f.items() if k not in ("block", "drain")}
                              for f in CORONARY["organ"]["flows"]]
CORONARY.update({"lit": [], "pin": {"xyz": [0.05, -0.065, 1.29]}, "chart_t": 0.0})

RADIAL_PTS = [[-0.255, -0.034, 1.02], [-0.263, -0.037, 0.95], [-0.27, -0.035, 0.88]]
CUBITAL_PTS = [[-0.255, -0.03, 1.06], [-0.225, -0.034, 1.085], [-0.19, -0.03, 1.11]]
PULSE = {
    "model": "forearm", "parts": ["Humerus.r", "Radius.r", "Ulna.r"] + list(CARPALS) + [
        f"{w} metacarpal bone.r" for w in ("First", "Second", "Third", "Fourth", "Fifth")],
    "orient": [0, 0, 0], "frame": [[-0.31, -0.05, 0.83], [-0.15, 0.06, 1.15]],
    "organ": {"vessels": [{"name": "Radial artery", "pts": RADIAL_PTS, "r": [0.0036, 0.0032], "kind": "aorta",
                           "alpha": 0.8},
                          {"name": "Elbow vein", "pts": CUBITAL_PTS, "r": [0.0034, 0.0034], "kind": "vein",
                           "alpha": 0.55}],
              "flows": [flow("Radial flow", RADIAL_PTS, 16, 0.02, size=0.0016, osc=[[0, 0.03]], hz=1.2),
                        flow("Vein flow", CUBITAL_PTS, 12, 0.012, size=0.0016)],
              "notes": [{"text": "RADIAL ARTERY", "when": [0.3, "L2"], "pins": [{"obj": "Radial artery"}],
                         "place": [540, 1150], "color": [255, 120, 110]},
                        {"text": "A VEIN AT THE ELBOW", "when": ["L2+0.3", "END"], "pins": [{"obj": "Elbow vein"}],
                         "place": [540, 1150], "color": [120, 170, 255]}]},
    "moves": [{"parts": [], "pivot": {"xyz": [-0.264, -0.033, 0.94]},
               "keys": [[0, 0, 0, 0]], "keys2": [[0, 0, 0, 0], [0.45, 0, 0, 0, 0.04, 0.003, 0.145]]}],
    "pin": {"xyz": [-0.264, -0.033, 0.94], "group": 1}, "focus": {"xyz": [-0.24, -0.03, 0.99]}, "zoom": 0.85,
    "chart_t": 0.0}


# --- fmt-types-66: sympathetic vs parasympathetic (adrenal glands, the eye, the beating heart, an airway slice, the
# stomach). Each organ shows the sympathetic effect on its first line and the parasympathetic one on the next.
GLANDS = ["Suprarenal gland.l", "Suprarenal gland.r"]
ADRENAL = {
    "model": "adrenal", "orient": [0, 0, 0], "frame": [[-0.09, -0.03, 1.08], [0.09, 0.06, 1.22]],
    "organ": {"tissue": {g: "plaque" for g in GLANDS},
              "also": [{"model": "spine", "parts": ["Vertebra T11", "Vertebra T12", "Vertebra L1"], "kind": "bone"}],
              "glow": [{"parts": GLANDS, "color": [1.0, 0.75, 0.2], "keys": [["L2", 0.0], ["L2+0.6", 1.8], ["E2", 1.8],
                                                                             ["L3+0.5", 0.0]]}],
              "notes": [{"text": "ADRENAL GLANDS", "when": ["L2", "E2"], "pins": [{"part": g, "at": [0.5, 0.0, 0.6]}
                                                                              for g in GLANDS],
                         "place": [540, 1120], "color": [255, 200, 90]}]},
    "moves": [{"parts": [], "pivot": {"xyz": [-0.046, 0.0, 1.15]}, "keys": [[0, 0, 0, 0]],
               "keys2": [[0, 0, 0, 0], [0.45, 0, 0, 0, 0.0, 0.0, 0.0]]}],
    "pin": {"xyz": [-0.046, 0.0, 1.15], "group": 1}, "focus": {"xyz": [0.0, 0.0, 1.15]}, "zoom": 0.8,
    "chart_t": "L2+0.8"}

EYE_C = [-0.0311, -0.0756, 1.5911]
PUPIL = {
    "model": "eye", "parts": ["Sclera.r", "Cornea.r"], "ghost": ["Cornea.r"], "orient": [0, 0, 0],
    "frame": [[-0.046, -0.08, 1.575], [-0.016, -0.05, 1.607]],
    "organ": {"rings": [{"name": "Iris", "at": EYE_C, "r": 0.0062, "wall": 0.95, "kind": "food", "lumen_r": 0.3,
                         "lumen_kind": "screen",
                         "lumen": [[0, 1.0], [0.4, 1.0], [1.4, 1.8], ["L2", 1.8], ["L2+0.9", 0.55], ["L3", 0.55],
                                   ["L3+0.6", 1.8]]}],
              "notes": [{"text": "PUPIL", "when": [0.3, "END"], "pins": [{"obj": "Iris"}], "place": [540, 1130],
                         "color": [240, 228, 205]}]},
    "pin": {"xyz": [-0.0311, -0.0762, 1.5925]}, "focus": {"xyz": EYE_C}, "zoom": 0.6, "chart_t": "L2+1.2"}

RATE = {**ART_VEIN, "organ": {**ART_VEIN["organ"], "heart": {**HEART, "rhythm": [[-9, "L2", "beat:2.3"],
                                                                                  ["L2", 99, "beat:0.9"]]}},
        "pin": {"part": "Left ventricle", "at": [0.6, 0.0, 0.4]}, "chart_t": 0.3}
RATE.pop("moves")
RATE["organ"]["notes"] = [{"text": "FAST", "when": [0.3, "L2"], "pins": [{"part": "Left ventricle", "at": [0.6, 0.0, 0.4]}],
                           "place": [540, 1130], "color": [255, 120, 110]},
                          {"text": "SLOW", "when": ["L2", "END"], "pins": [{"part": "Left ventricle", "at": [0.6, 0.0, 0.4]}],
                           "place": [540, 1130], "color": [120, 170, 255]}]

ALLERGY = old("minutes_top5", "allergy")
AIRWAY = {k: ALLERGY[k] for k in ("model", "parts", "orient", "frame", "smooth")}
AIRWAY["organ"] = {k: ALLERGY["organ"][k] for k in ("tissue", "alpha", "clip")}
AIRWAY["organ"].update({
    "flows": [{**ALLERGY["organ"]["flows"][0], "osc": [[0, 0.06], [0.6, 0.13], ["L2", 0.13], ["L2+0.8", 0.04]],
               "show": [[0, 1.0]]}],
    "section": {"at": [0.024, -0.036, 1.452], "r": 0.014,
                "open": [[0, 0.55], [0.5, 1.0], ["L2", 1.0], ["L2+0.8", 0.3]], "glow": [[0, 0.0]]},
    "notes": [{"text": "AN AIRWAY, CUT ACROSS", "when": [0.3, "END"], "pins": [{"obj": "Section"}],
               "place": [540, 1130], "color": [150, 205, 255]}]})
AIRWAY.update({"pin": {"xyz": [0.024, -0.036, 1.452]}, "focus": {"xyz": [0.012, -0.03, 1.47]}, "zoom": 0.6,
               "chart_t": "L2+0.2"})

CHURN = [[0, 0.0]] + [[f"L2+{0.2 + 0.7 * i:.1f}", 1.0 if i % 2 == 0 else 0.0] for i in range(7)]
STOMACH = {
    "model": "abdomen", "parts": ["Stomach"], "orient": [0, 0, 180],  # the atlas stomach is open in front: show its back
    "organ": {"tissue": {"Stomach": "esophagus"},
              "swell": [{"part": "Stomach", "by": 0.004, "keys": CHURN}],
              "glow": [{"parts": ["Stomach"], "color": [1.0, 0.45, 0.25], "keys": [["L2", 0.0], ["L2+0.5", 0.6]]}]},
    "pin": {"part": "Stomach", "at": [0.5, 1.0, 0.6]}, "zoom": 0.7, "chart_t": "L2+0.2"}

SY, PS = "[Sympathetic](sˌɪmpəθˈɛɾɪk)", "[Parasympathetic](pˌæɹəsˌɪmpəθˈɛɾɪk)"
SYS, PSS = "[sympathetic](sˌɪmpəθˈɛɾɪk)", "[parasympathetic](pˌæɹəsˌɪmpəθˈɛɾɪk)"


# --- fmt-types-67: osteoblast vs osteoclast vs osteocyte (a slab of bone up close and its cells: "bone_cells" in
# render/types_scene.py's vessels block). Drawn far from the pelvis model's coccyx (the show needs one atlas part),
# so only the slab is in frame.
CELLS_AT = [0.6, 0.0, 1.0]
CELLS_FRAME = [[0.54, -0.03, 0.962], [0.66, 0.03, 1.02]]


def cells(**bc):
    base = {"at": CELLS_AT, "size": [0.12, 0.05, 0.03]}
    return {"model": "pelvis", "parts": ["Coccyx"], "orient": [22, 0, 0], "frame": CELLS_FRAME,
            "organ": {"bone_cells": {**base, **bc.pop("bone_cells", {})}, **bc.pop("organ", {})}, **bc}


PIT = {"x": 0.025, "r": 0.022, "depth": 0.008}
BLASTS = {"n": 6, "x": [-0.055, -0.005]}
BLAST_SHOW = cells(bone_cells={"blasts": {**BLASTS, "grow": [[0, 0.0], [0.5, 1.0]], "glow": [[0, 0.8], ["L2", 0.8]]},
                               "osteoid": {"grow": [[0, 0.05], ["L2", 0.05], ["E2", 1.0]]}},
                   organ={"notes": [{"text": "OSTEOBLASTS", "when": [0.4, "L2"], "pins": [{"obj": "Osteoblast 2"}],
                                     "place": [540, 1120], "color": [190, 160, 255]},
                                    {"text": "FRESH BONE MATRIX", "when": ["L2+0.3", "END"], "pins": [{"obj": "Osteoid"}],
                                     "place": [540, 1120], "color": [240, 210, 200]}]},
                   pin={"xyz": [0.57, -0.006, 1.008]}, focus={"xyz": [0.575, 0.0, 0.997]}, zoom=0.45, chart_t="E2")
CLAST_SHOW = cells(bone_cells={"blasts": BLASTS, "osteoid": {"grow": [[0, 1.0]]},
                               "pits": [{**PIT, "keys": [[0, 0.0], [0.3, 0.1], ["E2", 1.0]]}],
                               "clast": {"x": 0.025, "grow": [[0, 0.0], [0.5, 1.0]], "glow": [[0, 0.6]]}},
                   organ={"flows": [{"kind": "calcium", "size": 0.0011, "name": "Calcium", "n": 18, "ride": False,
                                     "path": [{"xyz": [0.625, -0.004, 0.996]}, {"xyz": [0.627, -0.006, 1.012]},
                                              {"xyz": [0.63, -0.008, 1.03]}],
                                     "v": [[0, 0.0], ["L3", 0.0], ["L3+0.3", 0.012]],
                                     "show": [[0, 0.0], ["L3", 0.0], ["L3+0.3", 1.0]]}],
                          "notes": [{"text": "OSTEOCLAST", "when": [0.4, "L3"], "pins": [{"obj": "Osteoclast"}],
                                     "place": [540, 1120], "color": [255, 150, 190]},
                                    {"text": "CALCIUM, TO YOUR BLOOD", "when": ["L3+0.3", "END"],
                                     "pins": [{"obj": "Osteoclast"}], "place": [540, 1120], "color": [210, 235, 255]}]},
                   pin={"xyz": [0.625, -0.008, 1.006]}, focus={"xyz": [0.615, 0.0, 0.997]}, zoom=0.45, chart_t="E2")
CYTE_SHOW = cells(bone_cells={"blasts": BLASTS, "osteoid": {"grow": [[0, 1.0]]}, "pits": [{**PIT, "keys": [[0, 1.0]]}],
                              "alpha": [[0, 1.0], [0.3, 1.0], [1.0, 0.3]],
                              "cytes": {"n": 4, "glow": [[0, 0.0], [0.6, 0.9]]}},
                  organ={"notes": [{"text": "OSTEOCYTE, INSIDE THE BONE", "when": [0.8, "END"],
                                    "pins": [{"obj": "Osteocyte 1"}], "place": [540, 1120], "color": [190, 160, 255]}]},
                  pin={"xyz": [0.573, -0.01, 0.985]}, focus={"xyz": [0.6, 0.0, 0.988]}, zoom=0.5, chart_t="L2")
REMODEL_SHOW = cells(bone_cells={"blasts": {"n": 4, "x": [0.003, 0.047], "grow": [["L2", 0.0], ["L2+0.5", 1.0]],
                                            "glow": [[0, 0.6]]},
                                 "pits": [{**PIT, "keys": [[0, 0.2], [1.2, 1.0]]}],
                                 "clast": {"x": 0.025, "grow": [[0, 1.0], ["L2-0.3", 1.0], ["L2+0.2", 0.0]]},
                                 "fill": {"pit": 0, "grow": [[0, 0.0], ["L2+0.4", 0.0], ["E2", 1.0]]}},
                     organ={"notes": [{"text": "CLAST CARVES", "when": [0.3, "L2"], "pins": [{"obj": "Osteoclast"}],
                                       "place": [540, 1120], "color": [255, 150, 190]},
                                      {"text": "BLASTS REFILL", "when": ["L2+0.4", "END"], "pins": [{"obj": "New bone"}],
                                       "place": [540, 1120], "color": [190, 160, 255]}]},
                     pin={"xyz": [0.625, -0.008, 1.0]}, focus={"xyz": [0.62, 0.0, 0.997]}, zoom=0.45, chart_t="E2")
PORO_SHOW = cells(bone_cells={"pits": [{**PIT, "keys": [[0, 0.3], [1.0, 1.0]]},
                                       {"x": -0.03, "r": 0.02, "depth": 0.009, "keys": [[0, 0.0], [0.6, 0.0], [1.8, 1.0]]},
                                       {"x": -0.002, "r": 0.012, "depth": 0.007,
                                        "keys": [[0, 0.0], [1.2, 0.0], [2.4, 1.0]]}],
                              "clast": {"x": 0.025, "grow": [[0, 1.0]], "glow": [[0, 0.6]]}},
                  organ={"notes": [{"text": "MORE CARVED THAN REBUILT", "when": [0.6, "END"], "pins": [{"obj": "Bone"}],
                                    "place": [540, 1120], "color": [255, 150, 190]}]},
                  pin={"xyz": [0.57, -0.01, 0.998]}, focus={"xyz": [0.6, 0.0, 0.993]}, zoom=0.55, chart_t="E2")
OB, OCL, OCY = "Osteoblasts", "Osteoclasts", "Osteocytes"  # Kokoro says them right unmarked


ITEMS = [
    study("fmt-types-63", "carpals", 15, "Trapezium", "Trapezoid",
          f"{TM} versus {low(TD)}. You'll never mix them up again.",
          "Trapezium vs trapezoid: all 8 wrist bones you'll never mix up again", "All 8 wrist bones, in two rows of 4.", [
              ty("scaphoid", "SCAPHOID", ["Scaphoid", "boat; breaks most"], "none",
                 [f"{SC}. Thumb side of the first row. It's shaped like a boat.",
                  "Exam trap: it's the wrist bone broken most, often in a fall on an open hand.",
                  "The clue: pain in the snuffbox, the hollow on the back of your wrist."], SCAPHOID),
              ty("lunate", "LUNATE", ["Lunate", "moon; dislocates most"], "none",
                 [f"{LU}. Next to it, a crescent moon. Luna means moon.",
                  "It's the wrist bone that dislocates most often."], LUNATE),
              ty("triquetrum", "TRIQUETRUM", ["Triquetrum", "3 corners, pinky side"], "none",
                 [f"{TQ}. Three-cornered, on your pinky side."], TRIQUETRUM),
              ty("pisiform", "PISIFORM", ["Pisiform", "a pea in a tendon"], "none",
                 [f"{PI}. A pea-shaped bone sitting on it, inside a tendon.",
                  "That's the row nearest your forearm: She Looks Too Pretty."], PISIFORM),
              ty("trapezium", "TRAPEZIUM", ["Trapezium", "under the thUMb"], "none",
                 [f"{TM}. Second row, right under your thumb.",
                  "Trapezium, thumb. Both are spelled with a U and an M."], TRAPEZIUM),
              ty("trapezoid", "TRAPEZOID", ["Trapezoid", "by the index finger"], "none",
                 [f"{TD}. Its smaller neighbor, under your index finger."], TRAPEZOID),
              ty("capitate", "CAPITATE", ["Capitate", "biggest, in the middle"], "none",
                 [f"{CA}. The biggest one, in the middle, with a round head."], CAPITATE),
              ty("hamate", "HAMATE", ["Hamate", "the hook"], "none",
                 [f"{HA}. It has a hook on the palm side, near your pinky.",
                  "That's the second row: Try To Catch Her."], HAMATE),
          ], ["scaphoid", "lunate", "trapezium", "trapezoid", "hamate"], "Which one do you always swap?",
          "There are 8 carpal (wrist) bones in two rows of four. Proximal row (nearest the forearm), from lateral "
          "(thumb side) to medial (little-finger side) in anatomical position: scaphoid, lunate, triquetrum, pisiform. "
          "Distal row, lateral to medial: trapezium, trapezoid, capitate, hamate. A common mnemonic for that order is "
          "'She Looks Too Pretty, Try To Catch Her'. Scaphoid: from Greek skaphe/skaphos, boat (boat-shaped); the "
          "most commonly fractured carpal bone, usually from a fall on an outstretched hand; tenderness in the "
          "anatomical snuffbox (the hollow on the back of the wrist at the base of the thumb) is the classic sign. "
          "Lunate: from Latin luna, moon (crescent-shaped); the most commonly dislocated carpal bone. Triquetrum: "
          "Latin for three-cornered, on the medial (ulnar) side of the proximal row. Pisiform: pea-shaped (Latin "
          "pisum, pea), a sesamoid bone within the tendon of flexor carpi ulnaris, sitting on the palmar surface of "
          "the triquetrum. Trapezium: at the base of the thumb, articulating with the first metacarpal (the thumb's "
          "saddle joint); the memory aid 'trapezium, thumb: both end in -um' (trapeziUM under the thUMb). Trapezoid: "
          "smaller, between the trapezium and capitate, articulating with the second (index) metacarpal. Capitate: "
          "the largest carpal bone, in the centre of the distal row; from Latin caput, head, for its rounded head "
          "(proximal end). Hamate: from Latin hamatus, hooked; its hook (hamulus) projects on the palmar side near "
          "the little finger and can fracture in golf, baseball and racquet sports.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/8-2-bones-of-the-upper-limb",
           "https://teachmeanatomy.info/upper-limb/bones/carpal-bones/",
           "https://www.ncbi.nlm.nih.gov/books/NBK536965/",
           "https://www.ncbi.nlm.nih.gov/books/NBK536907/",
           "https://www.etymonline.com/word/scaphoid"],
          "lofi-5",
          "A&P, nursing, pre-med, PT and OT students before a bone practical, where the 8 carpals and trapezium vs "
          "trapezoid are the classic wrist questions. They send it to their lab partner before the practical "
          "(help: the order mnemonic, a trick for each bone and the scaphoid trap), and the closing chart is a "
          "study sheet worth saving."),
    study("fmt-types-64", "skull_bones", 16, "Sphenoid", "Ethmoid",
          f"{SP} versus {low(ET)}. You'll never mix them up again.",
          "Sphenoid vs ethmoid: 8 skull bone names you'll never mix up again",
          "8 skull bone names. The cranium's six spell PEST OF.", [
              ty("parietal", "PARIETAL", ["Parietal", "a pair: the walls"], "none",
                 [f"{PA}. A pair of bones, the top and sides of your skull.",
                  "Parietal comes from the Latin for wall."], PARIETAL),
              ty("ethmoid", "ETHMOID", ["Ethmoid", "a sieve, by the eyes"], "none",
                 [f"{ET}. A small, light bone between your eye sockets.",
                  "Ethmoid means sieve: your smell nerves pass through its tiny holes."], ETHMOID),
              ty("sphenoid", "SPHENOID", ["Sphenoid", "butterfly; keystone"], "none",
                 [f"{SP}. A butterfly-shaped bone behind your eyes.",
                  "Exam trap: it touches every other cranial bone. It's the keystone."], SPHENOID),
              ty("temporal", "TEMPORAL", ["Temporal", "a pair, by the ears"], "none",
                 ["Temporal. A pair at your temples, around your ears.",
                  "Each holds an ear canal, and the bump behind your ear."], TEMPORAL),
              ty("occipital", "OCCIPITAL", ["Occipital", "back, the big hole"], "none",
                 [f"{OC}. The back and base of your skull.",
                  "Its big hole is where your brainstem meets your spinal cord."], OCCIPITAL),
              ty("frontal", "FRONTAL", ["Frontal", "forehead, eye roofs"], "none",
                 ["Frontal. Your forehead, and the roofs of your eye sockets.",
                  "That's PEST OF 6: six names, eight bones."], FRONTAL),
              ty("maxilla", "MAXILLA", ["Maxilla", "upper jaw, stays put"], "none",
                 [f"{MX}. Your upper jaw. It holds your upper teeth and never moves."], MAXILLA),
              ty("mandible", "MANDIBLE", ["Mandible", "lower jaw: it moves"], "none",
                 [f"{MD}. Your lower jaw, the only skull bone that moves to chew.",
                  "Upper is [maxilla](mæksˈɪlə). Lower is [mandible](mˈændɪbəl)."], MANDIBLE),
          ], ["ethmoid", "sphenoid", "parietal", "occipital", "mandible"], "Which one did you get wrong?",
          "The cranium has 8 bones: frontal (1), parietal (2), temporal (2), occipital (1), sphenoid (1) and ethmoid "
          "(1). A common mnemonic for the six names is PEST OF 6: Parietal, Ethmoid, Sphenoid, Temporal, Occipital, "
          "Frontal (six names, eight bones because the parietal and temporal bones are pairs). Sphenoid: Greek "
          "sphenoeides, wedge-shaped; often described as butterfly- or bat-shaped; it lies in the middle of the skull "
          "base behind the eyes (forming part of the orbits) and articulates with all the other cranial bones, so it "
          "is called the keystone of the cranial floor. Ethmoid: Greek ethmos, sieve; a light, delicate bone between "
          "the orbits forming part of the nasal cavity; its cribriform plate is perforated by small holes through "
          "which the olfactory nerve fibres pass. Parietal bones: a pair forming most of the roof and sides of the "
          "cranium; Latin paries, wall. Temporal bones: a pair forming the lower sides of the skull around the ears "
          "(the temples); each contains the external acoustic meatus (ear canal) and has the mastoid process, the "
          "bump behind the ear. Occipital bone: the back and base of the skull; its foramen magnum is the large "
          "opening where the brainstem (medulla oblongata) is continuous with the spinal cord. Frontal bone: the "
          "forehead and the roofs of the orbits (eye sockets). Maxilla (a pair fused in the midline): the upper jaw, "
          "holding the upper teeth; it does not move independently of the skull. Mandible: the lower jaw, the only "
          "skull bone that moves freely (at the temporomandibular joints), as in chewing.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/7-2-the-skull",
           "https://teachmeanatomy.info/head/osteology/skull/",
           "https://teachmeanatomy.info/head/osteology/sphenoid/",
           "https://www.ncbi.nlm.nih.gov/books/NBK499834/",
           "https://www.etymonline.com/word/ethmoid",
           "https://www.etymonline.com/word/parietal"],
          "ambient-5",
          "A&P, nursing, pre-med, dental and PT students before a skull practical, where sphenoid vs ethmoid and "
          "maxilla vs mandible are the classic mix-ups. They send it to their lab partner before the practical "
          "(help: PEST OF 6, a trick for each bone and the exam traps), and the closing chart is a study sheet worth "
          "saving."),
    study("fmt-types-65", "artery_vein", 17, "Artery", "Vein",
          f"Artery versus vein. You'll never mix them up again.",
          "Artery vs vein: 6 facts you'll never mix up again", "6 facts, and one big exception.", [
              two(ty("artery", "ARTERIES", ["Arteries", "Away from the heart"], "none",
                 ["Arteries carry blood away from your heart. A, for away.",
                  "Veins carry blood back to your heart.",
                  "Diagrams paint veins blue, but your blood is always red."], ART_VEIN), "VEINS"),
              two(ty("pulmonary", "EXCEPTION", ["Pulmonary", "artery: oxygen-poor"], "none",
                 [f"Exception: {PUL} arteries carry oxygen-poor blood.",
                  f"[Pulmonary](pˈʊlmənˌɛɹi) veins bring oxygen-rich blood back from your lungs.",
                  "Direction names them, not oxygen."], PULMONARY), "PULMONARY VEINS"),
              ty("walls", "WALLS", ["Walls", "artery thick, vein thin"], "none",
                 ["Walls. An artery has a thick, muscular wall, built for high pressure.",
                  "A vein's wall is thin, and the space inside is wider."], WALLS),
              ty("valves", "VALVES", ["Valves", "in veins: one way"], "none",
                 ["Valves. Veins in your legs have one-way valves.",
                  "Muscles squeeze blood up. Valves shut so it can't slide back."], VALVES),
              ty("coronary", "CORONARY", ["Coronaries", "feed the heart itself"], "none",
                 ["Coronary arteries. Your heart's own blood supply.",
                  "When one suddenly gets blocked, that's a heart attack."], CORONARY),
              two(ty("pulse", "PULSE", ["Pulse: artery", "routine draws: vein"], "none",
                 ["Pulse. You feel it in an artery, like this one at your wrist.",
                  "Blood for routine tests is usually drawn from a vein inside your elbow."], PULSE), "BLOOD DRAW"),
          ], ["artery", "pulmonary", "walls", "valves", "pulse"], "Which one did you get wrong?",
          "Arteries carry blood away from the heart; veins carry blood toward (back to) the heart (memory aid: A for "
          "away). Most arteries carry oxygen-rich blood and most veins oxygen-poor blood, but the pulmonary arteries "
          "carry oxygen-poor blood from the right ventricle to the lungs, and the pulmonary veins carry oxygen-rich "
          "blood from the lungs to the left atrium: vessels are named by the direction of flow relative to the heart, "
          "not by oxygen content. Diagrams colour arteries red and veins blue by convention; blood is always red "
          "(bright red when oxygen-rich, darker red when oxygen-poor), and veins look bluish through skin because of "
          "how light is absorbed and scattered. Artery walls are thicker, with more smooth muscle and elastic tissue "
          "in the tunica media, to withstand the higher pressure from the heart; vein walls are thinner and their "
          "lumens are relatively larger, and they can collapse when empty. Many veins, especially in the limbs (the "
          "legs), have one-way valves; contracting calf muscles squeeze the deep veins (the skeletal muscle pump) "
          "and the valves close to stop blood flowing backward. Arteries have no such valves along their length. The "
          "coronary arteries (left and right, with branches such as the left anterior descending and circumflex) "
          "supply the heart muscle itself; a heart attack (myocardial infarction) is most often caused by a blocked "
          "coronary artery. A pulse is the pressure wave felt in an artery, commonly the radial artery at the wrist "
          "on the thumb side; blood samples (venipuncture) are usually drawn from a vein, most commonly the median "
          "cubital vein at the front (inside) of the elbow.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/20-1-structure-and-function-of-blood-vessels",
           "https://openstax.org/books/anatomy-and-physiology-2e/pages/20-5-circulatory-pathways",
           "https://www.ncbi.nlm.nih.gov/books/NBK470401/",
           "https://www.ncbi.nlm.nih.gov/books/NBK557608/",
           "https://my.clevelandclinic.org/health/body/21640-blood-vessels",
           "https://www.ncbi.nlm.nih.gov/books/NBK562136/"],
          "ambient-4",
          "A&P, nursing, pre-med and EMT students (artery vs vein, the pulmonary exception and pulse vs blood draw are "
          "first-week cardiovascular exam questions), plus anyone who was told veins are blue. They send it to their "
          "lab partner before the cardio exam (help: a trick for each difference and the pulmonary trap), and the "
          "closing chart is a study sheet worth saving.",
          send="Send this to your lab partner before the cardio exam 📚"),
    study("fmt-types-66", "autonomic", 18, "Sympathetic", "Parasympathetic",
          f"{SY} versus {PSS}. Never mix them up again.",
          "Sympathetic vs parasympathetic: 5 effects you'll never mix up again", "5 body parts, two modes.", [
              two(ty("modes", "SYMPATHETIC", ["Sympathetic", "fight or flight"], "none",
                 [f"{SY} is fight or flight. S, for stress.",
                  "In a scare, it tells your adrenal glands to release adrenaline.",
                  f"{PS} is rest and digest. It calms you back down."], ADRENAL), "PARASYMPATHETIC", 2),
              ty("pupils", "PUPILS", ["Pupils", "S: wide; P: small"], "none",
                 [f"Pupils. {SY} makes them wider, to let in more light.",
                  f"{PS} makes them smaller.",
                  "Exam trap: fear dilates them. Think of eyes wide with fear."], PUPIL),
              ty("heart", "HEART RATE", ["Heart rate", "S: faster; P: slower"], "none",
                 [f"Heart rate. {SY} speeds it up.",
                  f"{PS} slows it down, through your vagus nerve."], RATE),
              ty("airways", "AIRWAYS", ["Airways", "S: wider; P: narrower"], "none",
                 [f"Airways. {SY} widens them, so more air gets in.",
                  f"{PS} narrows them again."], AIRWAY),
              ty("digestion", "DIGESTION", ["Digestion", "S: slower; P: faster"], "none",
                 [f"Digestion. {SY} slows it down.",
                  f"{PS} speeds it back up. That's rest and digest."], STOMACH),
          ], ["modes", "pupils", "heart", "airways", "digestion"], "Which one did you get wrong?",
          "The autonomic nervous system has two main divisions. The sympathetic division drives the 'fight or flight' "
          "response (memory aid: S for stress); its signals also stimulate the adrenal medulla to release epinephrine "
          "(adrenaline) into the blood. The parasympathetic division drives 'rest and digest' and returns the body "
          "to its resting state. Sympathetic stimulation dilates the pupils (mydriasis, via the dilator pupillae), "
          "letting in more light; parasympathetic stimulation constricts them (miosis, via the sphincter pupillae). "
          "Sympathetic stimulation raises heart rate; parasympathetic stimulation, through the vagus nerve, lowers it. "
          "Sympathetic stimulation dilates the bronchioles (bronchodilation); parasympathetic stimulation constricts "
          "them. Sympathetic activity slows digestion (motility and secretion); parasympathetic activity increases "
          "it. A common exam trap: sympathetic 'speeds up' some things but dilates pupils and airways and slows "
          "digestion.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/15-1-divisions-of-the-autonomic-nervous-system",
           "https://openstax.org/books/anatomy-and-physiology-2e/pages/15-3-central-control",
           "https://www.ncbi.nlm.nih.gov/books/NBK542195/",
           "https://www.ncbi.nlm.nih.gov/books/NBK553141/",
           "https://my.clevelandclinic.org/health/body/23262-sympathetic-nervous-system-sns-fight-or-flight"],
          "ambient-2",
          "A&P, nursing, pre-med and pharmacology students (sympathetic vs parasympathetic effects are classic exam "
          "questions, and the pupil and airway directions are the usual traps). They send it to their study group "
          "before the nervous system exam (help: one picture per organ and the trap), and the closing chart is a "
          "study sheet worth saving.",
          send="Send this to your study group before the nervous system exam 📚"),
    study("fmt-types-67", "bone_cells", 19, "Osteoblast", "Osteoclast",
          "Osteoblast versus osteoclast. Never mix them up again.",
          "Osteoblast vs osteoclast: 5 bone ideas you'll never mix up again", "5 ideas about the cells in your bones.", [
              ty("blast", "OSTEOBLASTS", ["Osteoblasts", "B for build"], "none",
                 [f"{OB} build bone. B, for build.",
                  "They line the surface and lay down fresh bone matrix."], BLAST_SHOW),
              ty("clast", "OSTEOCLASTS", ["Osteoclasts", "C for carve"], "none",
                 [f"{OCL} break bone down. C, for carve.",
                  "Each one is a giant cell with many nuclei, dissolving a pit.",
                  "That frees calcium into your blood."], CLAST_SHOW),
              ty("cyte", "OSTEOCYTES", ["Osteocytes", "trapped, they sense"], "none",
                 [f"{OCY} are osteoblasts trapped in the bone they built.",
                  "Linked by tiny branches, they sense strain and signal the others."], CYTE_SHOW),
              ty("remodel", "REMODELING", ["Remodeling", "carve, then refill"], "none",
                 ["Remodeling. Osteoclasts carve out old bone.",
                  "Then osteoblasts fill the pit with new bone, all your life."], REMODEL_SHOW),
              ty("poro", "OSTEOPOROSIS", ["Osteoporosis", "carved > rebuilt"], "none",
                 ["[Osteoporosis](ˌɑːstioʊpɚɹˈoʊsɪs). Exam trap: carving outruns building.",
                  "Bone is lost faster than it's rebuilt, so it gets thin and fragile."], PORO_SHOW),
          ], ["remodel", "clast", "cyte", "blast", "poro"], "Which one did you get wrong?",
          "Osteoblasts are bone-forming cells: they line bone surfaces and secrete osteoid, the unmineralized organic "
          "matrix (mostly collagen) that then mineralizes into bone (memory aid: B for build). Osteoclasts are large, "
          "multinucleated cells that resorb (break down) bone, dissolving the mineral and matrix in a shallow pit "
          "(Howship's lacuna) and releasing calcium into the blood (memory aid: C for carve/chew). Osteocytes are "
          "mature bone cells, former osteoblasts that became trapped in the matrix they made; they sit in small "
          "spaces (lacunae) connected by tiny canals (canaliculi) through which their processes link, and they "
          "sense mechanical strain and signal osteoblasts and osteoclasts. Bone remodeling is the continuous cycle of "
          "resorption by osteoclasts and formation by osteoblasts that goes on throughout life. In osteoporosis, "
          "resorption outpaces formation, so bone mass and density fall and bones become thin, porous and fragile.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/6-3-bone-structure",
           "https://openstax.org/books/anatomy-and-physiology-2e/pages/6-4-bone-formation-and-development",
           "https://openstax.org/books/anatomy-and-physiology-2e/pages/6-7-calcium-homeostasis-interactions-of-the-skeletal-system-and-other-organ-systems",
           "https://www.ncbi.nlm.nih.gov/books/NBK441968/",
           "https://www.ncbi.nlm.nih.gov/books/NBK499878/"],
          "lofi-1",
          "A&P, nursing, pre-med and PT students (osteoblast vs osteoclast vs osteocyte is a classic bone-tissue exam "
          "question). They send it to their lab partner before the bone exam (help: B for build, C for carve, and the "
          "osteoporosis trap), and the closing chart is a study sheet worth saving.",
          send="Send this to your lab partner before the bone exam 📚"),
]

if __name__ == "__main__":
    for file, q in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {q['id']} {q['title']}")
