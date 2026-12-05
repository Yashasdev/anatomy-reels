"""Writes the "Minutes to Act" series (Yashas's idea, priority.md Dec 2, 2026) into banks/types/: #1 is a ranked
TOP 5 in the mold of fmt-types-22 ("Top 5 most common sports injuries", 56K), counting 5 to 1 with #1 kept out of the
hook; each emergency shows what is happening on the 3D body and the ONE first thing to do. The step-by-step videos
(one per emergency, from #1 down) follow. Rules for the series: steps worded as the American Heart Association,
American Red Cross, NHS or CDC word them, with the guideline year in the caption; "call 911" in every one; no drug
doses; the caption says "Learn hands-on CPR: a Red Cross or AHA class."; every job is keep_hold until Yashas has
seen #1.

    python scripts/emergency_bank.py

Models (rebuilt Dec 5, 2026 after Yashas's review: the windpipe read as bone and every emergency was one small
blob): real organs from the Z-Anatomy atlas, extracted by scripts/extract_organ.py ("airway": the trachea with its
cartilage rings, larynx, epiglottis, tongue, oesophagus; "brain_arteries": the left hemisphere with its middle cerebral
artery tree; "heart_vessels": the heart with its coronary arteries and great vessels), in living-tissue materials,
each emergency acted out by render/types_scene.py's "organ" block.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from experiments_bank import BANK, CREDIT, pt, ty  # noqa: E402

PARTS = json.loads((Path(__file__).resolve().parent.parent / "assets" / "models" / "parts.json").read_text())
CALL = "[911](nˈaɪn wˈʌn wˈʌn)"
# the countdown says the bare number ("Five, choking"): whisper hears "number five" as different words from "#5",
# and a plain "two" as "to", so #2 drops its article ("Two, heart attack")
N1, N2, N3, N4, N5 = "[#1](wˈʌn)", "[#2](tˈuː)", "[#3](θɹˈiː)", "[#4](fˈɔːɹ)", "[#5](fˈaɪv)"

# --- Dec 5, 2026 rebuild (Yashas: "the trachea looks like a bone ... each of the animations just have a small node"):
# real organs from the Z-Anatomy atlas (scripts/extract_organ.py: airway, brain_arteries, heart_vessels) in living-tissue
# materials, each emergency acted out on them (render/types_scene.py's "organ" block). Times are seconds after the
# type's event or its narration lines ("L2" = line 2 starts, "E2" = it ends, "END" = the whip out).
AIR_PARTS = ["Trachea", "Thyroid cartilage", "Cricoid cartilage", "Epiglottis", "Hyoid bone", "Tongue",
             "Arytenoid cartilage.l", "Arytenoid cartilage.r", "Median thyrohyoid ligament", "Soft palate",
             "Uvula of palate", "Oesophagus", "Mandible", "Axis (C2)", "Vertebra C3", "Vertebra C4", "Vertebra C5",
             "Vertebra C6", "Vertebra C7"]
AIR_TISSUE = {"Trachea": "trachea", "Thyroid cartilage": "cartilage", "Cricoid cartilage": "cartilage",
              "Epiglottis": "mucosa", "Hyoid bone": "bone", "Tongue": "tongue", "Arytenoid cartilage.l": "cartilage",
              "Arytenoid cartilage.r": "cartilage", "Median thyrohyoid ligament": "cartilage", "Soft palate": "mucosa",
              "Uvula of palate": "mucosa", "Oesophagus": "esophagus", "Mandible": "bone", "Axis (C2)": "bone",
              "Vertebra C3": "bone", "Vertebra C4": "bone", "Vertebra C5": "bone", "Vertebra C6": "bone",
              "Vertebra C7": "bone"}
# see-through where the air and the food go, so they show inside; the bones are only a faint guide
AIR_ALPHA = {"Trachea": 0.5, "Thyroid cartilage": 0.45, "Cricoid cartilage": 0.5, "Median thyrohyoid ligament": 0.4,
             "Mandible": 0.16, "Axis (C2)": 0.14, "Vertebra C3": 0.14, "Vertebra C4": 0.14, "Vertebra C5": 0.14,
             "Vertebra C6": 0.14, "Vertebra C7": 0.14, "Hyoid bone": 0.5}
AIR_FRAME = [[-0.03, -0.085, 1.355], [0.03, 0.02, 1.565]]
# the way air goes: over the tongue, down behind it, past the epiglottis into the larynx, down the windpipe
AIRWAY = [{"xyz": [0, -0.074, 1.549]}, {"xyz": [0, -0.05, 1.551]}, {"xyz": [0, -0.026, 1.546]},
          {"xyz": [0, -0.012, 1.533]}, {"xyz": [0, -0.011, 1.514]}, {"xyz": [0, -0.013, 1.496]},
          {"xyz": [0, -0.016, 1.479]}, {"xyz": [0, -0.012, 1.466]}, {"centre": "Trachea", "z": [1.455, 1.37], "n": 8}]
GLOTTIS = 0.147  # metres along AIRWAY: the top of the windpipe, just under the voice box, where the food wedges
BREATH = {"hz": 0.6, "spread": 0.0028, "n": 46, "size": 0.0011, "kind": "air", "path": AIRWAY, "open_end": True}

choking = {"model": "airway", "parts": AIR_PARTS, "orient": [0, 0, 62], "frame": AIR_FRAME, "smooth": ["Tongue"],
           "organ": {
               "tissue": AIR_TISSUE, "alpha": AIR_ALPHA, "clip": {"Oesophagus": 1.36},
               "flows": [{**BREATH, "name": "Air",
                          "osc": [[0.9, 0.11], [1.25, 0.0], ["E3-0.5", 0.0], ["E3", 0.11]],
                          "show": [[1.2, 1.0], [1.9, 0.35], ["E3-0.5", 0.35], ["E3", 1.0]]}],
               "lumps": [{"name": "Food", "kind": "food", "size": [0.0072, 0.0068, 0.0088], "path": AIRWAY,
                          "at": [[-0.3, 0.0], [0.15, 0.03], [0.75, 0.1], [1.25, GLOTTIS], ["L3+1.6", GLOTTIS],
                                 ["L3+2.5", GLOTTIS - 0.012], ["E3-0.55", GLOTTIS - 0.02], ["E3-0.25", 0.02]],
                          "grow": [[-0.3, 1.0], ["E3-0.35", 1.0], ["E3-0.1", 0.0]],
                          "jolts": [["L3+0.3", 0.0016], ["L3+0.6", 0.0016], ["L3+0.9", 0.0016], ["L3+1.2", 0.0016],
                                    ["L3+1.5", 0.0016], ["L3+1.8", 0.003], ["L3+2.1", 0.003], ["L3+2.4", 0.003],
                                    ["L3+2.7", 0.003]],
                          "glow": [1.0, 0.18, 0.1], "glow_keys": [[1.2, 0.0], [1.5, 1.2], ["E3-0.6", 1.2], ["E3-0.4", 0.0]]}],
               "glow": [{"parts": ["Trachea"], "color": [1.0, 0.12, 0.08],
                         "keys": [[1.2, 0.0], [1.6, 0.5], ["E3-0.5", 0.5], ["E3", 0.0]]}]},
           "pin": {"obj": "Food"}, "focus": {"xyz": [0.0, -0.016, 1.482]}, "zoom": 0.62,
           "flash_window": [0.2, 1.4], "chart_t": "L2+0.5"}

allergy = {"model": "airway", "parts": [n for n in AIR_PARTS if not n.startswith(("Axis", "Vertebra"))], "orient": [0, 0, 48], "frame": AIR_FRAME, "smooth": ["Tongue"],
           "organ": {
               "tissue": AIR_TISSUE, "alpha": AIR_ALPHA, "clip": {"Oesophagus": 1.36},
               "swell": [{"part": "Tongue", "by": 0.0042, "keys": [[0.7, 0.0], ["E2", 1.0], ["L3+1.9", 1.0], ["E3", 0.25]]},
                         {"part": "Epiglottis", "by": 0.0024, "keys": [[0.9, 0.0], ["E2", 1.0], ["L3+2.0", 1.0], ["E3", 0.3]]},
                         {"part": "Uvula of palate", "by": 0.0018, "keys": [[0.9, 0.0], ["E2", 1.0], ["L3+2.0", 1.0], ["E3", 0.3]]},
                         {"part": "Soft palate", "by": 0.0012, "keys": [[0.9, 0.0], ["E2", 1.0], ["L3+2.0", 1.0], ["E3", 0.3]]}],
               "glow": [{"parts": ["Tongue", "Epiglottis", "Uvula of palate", "Soft palate"], "color": [1.0, 0.16, 0.1],
                         "keys": [[0.7, 0.0], ["E2", 1.6], ["L3+1.8", 1.6], ["L3+2.4", 0.0]]},
                        {"parts": ["Trachea", "Thyroid cartilage", "Cricoid cartilage"], "color": [1.0, 0.75, 0.2],
                         "keys": [["L3+1.6", 0.0], ["L3+2.1", 1.2], ["E3", 0.0]]}],
               "flows": [{**BREATH, "name": "Air",
                          "osc": [[0.7, 0.11], ["E2", 0.025], ["L3+2.0", 0.025], ["E3", 0.1]],
                          "show": [[0.7, 1.0], ["E2", 0.45], ["L3+2.0", 0.45], ["E3", 1.0]]}],
               "section": {"at": [0.024, -0.036, 1.452], "r": 0.014,
                           "open": [[0.7, 1.0], ["E2", 0.12], ["L3+2.0", 0.12], ["E3", 0.85]],
                           "glow": [[0.7, 0.0], ["E2", 0.8], ["L3+2.0", 0.8], ["E3", 0.0]]}},
           "pin": {"part": "Tongue", "at": [0.5, 0.75, 0.9]}, "focus": {"xyz": [0.0, -0.03, 1.49]}, "zoom": 0.7,
           "flash_window": [0.7, "E2"], "chart_t": "E2"}

# --- the brain: the left middle cerebral artery's real branches; a clot rides up the carotid and lodges where the
# upper branches leave (the frontal and central ones: face, arm and speech areas), so they empty and the cortex they
# feed greys out from them, wider every minute
MCA = "Middle cerebral artery (M1-segment).l path"
BRAIN_PARTS = [n for n in PARTS["brain_arteries"] if n.endswith(".l") and "artery" not in n.lower()]
UPPER = ["Prefrontal artery.l path", "Artery of precentral sulcus.l path", "Artery of central sulcus.l path"]
LOWER = ["Middle cerebral artery (M3 segment).l path", "Parietal branches of middle cerebral artery.l path",
         "Posterior parietal artery.l path", "Temporal branches of middle cerebral artery.l path"]
TUBES = [{"name": "ICA", "path": "Internal carotid artery.l path", "r": [0.0021, 0.0019]},
         {"name": "M1", "path": MCA, "r": [0.0017, 0.0015]},
         {"name": "M2", "path": "Insular branches of middle cerebral artery (M2-segment).l path", "r": [0.0014, 0.0012]}] + \
        [{"name": p.split(".l")[0].replace(" path", ""), "path": p, "r": [0.0012, 0.0006], "branch_r": [0.0008, 0.0005]}
         for p in UPPER + LOWER]
# the temporal lobe and the lid of the lateral fissure turn see-through while the clot rides up, so it shows
WINDOW = ["Temporal pole.l", "Superior temporal gyrus (Lateral part).l", "Middle temporal gyrus.l",
          "Inferior temporal gyrus.l", "Transverse temporal gyri.l", "Opercular part of inferior frontal gyrus.l",
          "Triangular part of inferior frontal gyrus.l", "Orbital part of  inferior frontal gyrus.l"]
CLOT_PATH = [{"xyz": [0.0312, 0.0001, 1.4861]}, {"xyz": [0.0249, 0.0011, 1.5604]}, {"xyz": [0.0105, -0.0218, 1.6032]},
             {"xyz": [0.0181, -0.0243, 1.6083]}, {"xyz": [0.0374, -0.0183, 1.6162]}, {"xyz": [0.0444, -0.0162, 1.6196]},
             {"xyz": [0.0466, -0.0178, 1.6250]}]
CLOT_STOP = 0.165
BLOOD = {"kind": "blood", "size": 0.0011, "v": [[0, 0.03]], "hz": 1.2, "osc": [[0, 0.01]]}
brain_flows = [{**BLOOD, "name": "Carotid", "path": CLOT_PATH, "n": 34, "block": [CLOT_STOP - 0.004, 2.8]}]
for p in UPPER:
    for c in range({"Prefrontal artery.l path": 2, "Artery of precentral sulcus.l path": 2}.get(p, 1)):
        brain_flows.append({**BLOOD, "name": f"Up {p[:12]} {c}", "path": {"path": p, "chain": [0, 5][c] if "precentral" in p else c},
                            "n": 14, "drain": 2.8})
for p in LOWER:
    brain_flows.append({**BLOOD, "name": f"Low {p[:12]}", "path": {"path": p, "chain": 0}, "n": 14})
stroke = {"model": "brain_arteries", "parts": BRAIN_PARTS, "orient": [0, 0, -90],
          "frame": [[-0.07, -0.09, 1.50], [0.07, 0.11, 1.70]],
          "organ": {
              "tissue": {n: "brain" for n in BRAIN_PARTS},
              "tubes": TUBES,
              "flows": brain_flows,
              "lumps": [{"name": "Clot", "kind": "clot", "size": [0.0032, 0.0032, 0.0046], "path": CLOT_PATH,
                         "at": [[0.2, 0.0], [2.8, CLOT_STOP]], "grow": [[0.1, 0.0], [0.3, 1.0]],
                         "glow": [0.7, 0.03, 0.02], "glow_keys": [[0, 1.2]]}],
              "window": {"parts": WINDOW, "keys": [[0.1, 1.0], [0.5, 0.28], [3.2, 0.28], [4.2, 0.5]]},
              "regions": [{"parts": BRAIN_PARTS, "tubes": [t["name"] for t in TUBES[3:6]], "dead": [0.12, 0.12, 0.13],
                           "soft": 0.005, "seeds": [{"path": p} for p in UPPER],
                           "keys": [[2.9, -0.004], ["E2", 0.004], ["E3", 0.008], ["END", 0.012]]}]},
          "pin": {"obj": "Clot"}, "focus": {"xyz": [0.055, -0.01, 1.64]}, "zoom": 0.85,
          "flash_window": [2.0, 3.4], "chart_t": "L4"}

# --- the heart: its own coronary arteries; a plaque narrows the front one (the LAD), a clot closes it, the muscle it
# feeds darkens out from it
HEART = ["Right atrium", "Right ventricle", "Left atrium", "Left ventricle"]
VESSELS = ["Pulmonary trunk", "Ascending aorta", "Aortic arch", "Superior vena cava"]
HEART_TISSUE = {**{n: "myocardium" for n in HEART}, "Pulmonary trunk": "vein", "Ascending aorta": "aorta",
                "Aortic arch": "aorta", "Superior vena cava": "vein"}
LAD = "Anterior interventricular artery path"
CX = "Circumflex artery of heart path"
RCA = "Right coronary artery path"
CORONARY = [{"name": "LCA", "path": "Left coronary artery path", "r": [0.0021, 0.002]},
            {"name": "LAD", "path": LAD, "r": [0.0019, 0.0009], "branch_r": [0.0011, 0.0006]},
            {"name": "Cx", "path": CX, "r": [0.0019, 0.0009], "branch_r": [0.0011, 0.0006]},
            {"name": "RCA", "path": RCA, "chains": [0, 1, 4, 9], "r": [0.0019, 0.0009], "branch_r": [0.0011, 0.0006]}]
HEART_AXIS = [[0.012, -0.02, 1.33], [0.06, -0.065, 1.245]]
HEART_FRAME = [[-0.04, -0.085, 1.235], [0.085, 0.03, 1.40]]
PLAQUE_S = 0.042  # metres down the LAD from where it leaves the left main artery: on the front of the heart
LAD0 = {"path": LAD, "chain": 0}
HBLOOD = {"kind": "blood", "size": 0.0015, "hz": 1.2}
attack = {"model": "heart_vessels", "parts": HEART + VESSELS, "orient": [0, 0, -32], "frame": HEART_FRAME,
          "smooth": HEART,
          "organ": {
              "tissue": HEART_TISSUE, "alpha": {"Ascending aorta": 0.55, "Aortic arch": 0.55},
              "tubes": CORONARY,
              "heart": {"parts": HEART, "pivot": {"xyz": [0.025, -0.03, 1.29]}, "axis": HEART_AXIS,
                        "ride": [f"{c['name']} {i}" for c in CORONARY for i in (c.get("chains") or range({"LCA": 1, "LAD": 6, "Cx": 6}[c["name"]]))],
                        "rhythm": [[-9, 99, "beat"]], "glow_parts": []},
              "flows": [{**HBLOOD, "name": "LCA flow", "path": {"path": "Left coronary artery path"}, "n": 5,
                         "v": [[0, 0.03]], "osc": [[0, 0.015]], "open_end": True},
                        {**HBLOOD, "name": "LAD flow", "path": LAD0, "n": 26, "v": [[0, 0.03]], "osc": [[0, 0.015]],
                         "block": [PLAQUE_S - 0.002, 1.75]}] +
                       [{**HBLOOD, "name": f"LAD{c}", "path": {"path": LAD, "chain": c}, "n": 10, "v": [[0, 0.03]],
                         "osc": [[0, 0.015]], "drain": 1.75} for c in (2, 4, 5)] +
                       [{**HBLOOD, "name": f"Cx{c}", "path": {"path": CX, "chain": c}, "n": 14, "v": [[0, 0.03]],
                         "osc": [[0, 0.015]]} for c in (0, 3)] +
                       [{**HBLOOD, "name": "RCA0", "path": {"path": RCA, "chain": 0}, "n": 20, "v": [[0, 0.03]],
                         "osc": [[0, 0.015]]}],
              "lumps": [{"name": "Plaque", "kind": "plaque", "size": [0.0036, 0.0036, 0.0052], "path": LAD0,
                         "at": [[0, PLAQUE_S]], "grow": [[-0.2, 0.35], [1.1, 1.0]]},
                        {"name": "Clot", "kind": "clot", "size": [0.0034, 0.0034, 0.0046], "path": LAD0,
                         "at": [[0, PLAQUE_S + 0.001]], "grow": [[1.1, 0.0], [1.75, 1.0]],
                         "glow": [0.7, 0.03, 0.02], "glow_keys": [[0, 1.0]]}],
              "regions": [{"parts": HEART, "tubes": [], "dead": [0.09, 0.05, 0.08], "soft": 0.006,
                           "seeds": [{"path": LAD, "chains": [0], "from": 0.4}, {"path": LAD, "chains": [1, 2, 3]}],
                           "keys": [[1.8, -0.004], ["E1", 0.006], ["E2", 0.012], ["END", 0.017]]}]},
          "pin": {"obj": "Clot"}, "focus": {"xyz": [0.05, -0.06, 1.29]}, "zoom": 0.85,
          "flash_window": [0.6, 2.4], "chart_t": "L3"}

# --- cardiac arrest (redone Dec 5 after Yashas's review: "i cant tell what some of the things at the end on the heart
# are and there are two boxes that just appear"; every visual element now gets a label or a reason in the narration):
# a normal beat (its electric wave running top to bottom), then ventricular fibrillation (thin cyan squiggles flickering
# over the ventricles, the heart trembling, the blood stopping: "CHAOTIC SIGNALS, NO PUMPING"); the breastbone fades
# in, two hands press its lower half about twice a second (the heart squeezes front to back and blood spurts out); the
# AED unit, its wires and the pads (upper right, lower left of the chest); hands off, a pulse runs pad to pad across
# the heart ("SHOCK"); the pushes start again at once ("KEEP PUSHING AFTER THE SHOCK"), then a normal beat can return.
# One label at a time, in one place under the heart.
CHEST = ["Body of sternum", "Xiphoid process", "Manubrium of sternum"]
CPR_AT, SHOCK_AT = "L3+2.0", "L4+1.45"
FLOW_ARREST = [[-9, 0.03], [1.0, 0.03], [1.4, 0.0], ["L4+3.25", 0.0], ["L4+3.6", 0.03]]
CYAN, IVORY, ORANGE, LIME = [80, 215, 255], [240, 228, 205], [255, 170, 70], [140, 235, 120]
NOTE_AT = [540, 1165]  # under the heart, above the captions, inside the safe area
LV_PIN = {"part": "Left ventricle", "at": [0.6, 0.2, 0.35]}
arrest = {"model": "heart_vessels", "parts": HEART + VESSELS, "orient": [0, 0, -38],
          "frame": [[-0.06, -0.13, 1.22], [0.10, 0.03, 1.40]], "smooth": HEART,
          "organ": {
              "tissue": HEART_TISSUE, "alpha": {"Ascending aorta": 0.55, "Aortic arch": 0.55},
              "also": [{"model": "chest", "parts": CHEST, "kind": "bone", "alpha": 1.0,
                        "fade": [["L3-0.3", 0.0], ["L3+0.3", 1.0]]}],
              "tubes": CORONARY,
              "heart": {"parts": HEART, "pivot": {"xyz": [0.025, -0.03, 1.29]}, "axis": HEART_AXIS,
                        "ride": [f"{c['name']} {i}" for c in CORONARY for i in (c.get("chains") or range({"LCA": 1, "LAD": 6, "Cx": 6}[c["name"]]))],
                        "rhythm": [[-9, 1.0, "beat"], [1.0, CPR_AT, "vf"], [CPR_AT, "L4+1.0", "cpr"],
                                   ["L4+1.0", SHOCK_AT, "vf"], [SHOCK_AT, "L4+2.15", "still"],
                                   ["L4+2.15", "L4+3.25", "cpr_after"], ["L4+3.25", 99, "beat"]],
                        "push": {"parts": CHEST, "by": [0, 0.02, 0]}, "vf_by": 0.0008, "vf_shake": 0.0007,
                        "vf_parts": ["Right ventricle", "Left ventricle"], "vf_rgb": [0.0, 0.6, 1.0],
                        "wave_rgb": [0.0, 0.6, 1.0], "wave_glow": 1.4, "wave_width": 0.035, "vf_scale_tex": 30.0,
                        "vf_width": 0.02, "vf_mask": [9.0, 0.44], "vf_glow": 4.0, "cpr_glow": 3.0},
              "flows": [{**HBLOOD, "name": "Aorta", "path": {"path": "Ascending aorta path"}, "n": 10, "v": FLOW_ARREST,
                         "cpr_v": 0.08, "open_end": True, "ride": False},
                        {**HBLOOD, "name": "Arch", "path": {"path": "Aortic arch path"}, "n": 16, "v": FLOW_ARREST,
                         "cpr_v": 0.08, "open_end": True, "ride": False}] +
                       [{**HBLOOD, "name": f"LAD{c}", "path": {"path": LAD, "chain": c}, "n": 14, "v": FLOW_ARREST,
                         "cpr_v": 0.05} for c in (0, 2)] +
                       [{**HBLOOD, "name": "Cx0", "path": {"path": CX, "chain": 0}, "n": 16, "v": FLOW_ARREST, "cpr_v": 0.05},
                        {**HBLOOD, "name": "RCA0", "path": {"path": RCA, "chain": 0}, "n": 20, "v": FLOW_ARREST, "cpr_v": 0.05}],
              "hands": {"at": {"part": "Body of sternum", "at": [0.5, 0.0, 0.3]}, "rot": [0, 180, 0], "size": 0.6,
                        "lift": [0, -0.05, 0.02],
                        "on": [["L3+1.4", 0.0], ["L3+1.9", 1.0], ["L4+0.85", 1.0], ["L4+1.1", 0.0], ["L4+1.9", 0.0],
                               ["L4+2.12", 1.0], ["L4+3.2", 1.0], ["L4+3.45", 0.0]]},
              "shock": {"on": "L4+0.0", "t": SHOCK_AT, "dur": 0.6, "head": 0.007, "bead": 0.003, "trail": 0.09,
                        "strength": 12.0, "rgb": [0.2, 0.8, 1.0], "pad": [0.034, 0.046],
                        "box": {"at": {"xyz": [-0.02, -0.137, 1.19]}, "size": [0.05, 0.016, 0.038], "tilt": [0, 0, 15]},
                        "pads": [{"at": {"xyz": [-0.072, -0.105, 1.37]}, "on": "L4+0.1", "tilt": [0, 0, 20],
                                  "sag": [-0.012, 0, 0]},
                                 {"at": {"xyz": [0.118, -0.03, 1.225]}, "on": "L4+0.3", "tilt": [0, 0, -25],
                                  "sag": [0, 0, -0.02]}],
                        "path": [{"xyz": [-0.072, -0.11, 1.37]}, {"xyz": [-0.025, -0.145, 1.335]},
                                 {"xyz": [0.035, -0.10, 1.29]}, {"xyz": [0.075, -0.075, 1.255]},
                                 {"xyz": [0.118, -0.036, 1.225]}]},
              "notes": [{"text": "CHAOTIC SIGNALS\nNO PUMPING", "when": [1.3, "L3+0.1"], "pins": [LV_PIN],
                         "place": NOTE_AT, "color": CYAN},
                        {"text": "BREASTBONE", "when": ["L3+0.1", "L3+1.9"],
                         "pins": [{"part": "Body of sternum", "at": [0.5, 0.0, 0.75]}], "place": NOTE_AT, "color": IVORY},
                        {"text": "CPR\nPUSH HARD AND FAST", "when": ["L3+1.9", "L4+0.2"], "pins": [{"obj": "Hands"}],
                         "place": NOTE_AT, "color": ORANGE},
                        {"text": "AED PADS", "when": ["L4+0.2", "L4+1.3"], "pins": [{"obj": "Pad 0"}, {"obj": "Pad 1"}],
                         "place": NOTE_AT, "color": LIME},
                        {"text": "SHOCK", "when": ["L4+1.3", "L4+2.1"], "pins": [{"obj": "Spark"}], "place": NOTE_AT,
                         "color": CYAN},
                        {"text": "KEEP PUSHING\nAFTER THE SHOCK", "when": ["L4+2.1", "L4+3.3"], "pins": [{"obj": "Hands"}],
                         "place": NOTE_AT, "color": ORANGE},
                        {"text": "A NORMAL BEAT\nCAN RETURN", "when": ["L4+3.3", "END"], "pins": [LV_PIN],
                         "place": NOTE_AT, "color": LIME}]},
          "pin": {"part": "Left ventricle", "at": [0.7, 0.3, 0.4]}, "focus": {"xyz": [0.02, -0.05, 1.295]}, "zoom": 1.25,
          "chart_t": "L2+0.5"}

TYPES = [
    ty("choking", "#5 CHOKING", ["#5 Choking", "back blows, thrusts"], "thud",
       [f"{N5}, choking. Food can block the windpipe.",
        f"If they can't cough, speak or breathe, call {CALL},",
        "then give five back blows and five abdominal thrusts."], choking),
    ty("allergy", "#4 ANAPHYLAXIS", ["#4 Anaphylaxis", "epinephrine, now"], "thud",
       [f"{N4}, [anaphylaxis](ˌænəfɪlˈæksɪs), a severe allergic reaction.",
        "The throat can swell until breathing gets hard.",
        f"Call {CALL} now, and help them use their epinephrine auto-injector."], allergy),
    ty("stroke", "#3 STROKE", ["#3 Stroke", "BE FAST, call 911"], "thud",
       [f"{N3}, a stroke. Most often, a clot blocks a blood vessel in the brain,",
        "and brain cells start dying within minutes.",
        "Face drooping, arm weakness or trouble speaking?", f"Call {CALL} now, and note when symptoms started."], stroke),
    ty("attack", "#2 HEART ATTACK", ["#2 Heart attack", "call 911, don't drive"], "thud",
       [f"{N2}, heart attack. A blocked artery starves part of the heart.",
        f"Chest pain or pressure? Call {CALL}.",
        "Don't drive yourself to the hospital."], attack),
    {**ty("arrest", "#1 CARDIAC ARREST", ["#1 Cardiac arrest", "CPR + AED"], "thud",
       [f"{N1}, cardiac arrest. The heart suddenly stops pumping blood.",
        "Without CPR, survival drops every minute.",
        f"Unresponsive, not breathing normally? Call {CALL}, push hard and fast.",
        "Use an AED fast: its shock can reset the rhythm."], arrest),
     "tail": 1.3},  # holds after the last line: the pushes after the shock, then a normal beat can return
]

WHY = (
    "Our ranking (our judgment, not an official list). In all five, every minute counts: cardiac arrest, severe "
    "choking and anaphylaxis can kill within minutes; a stroke or heart attack does damage every minute, and a heart "
    "attack can suddenly become cardiac arrest. We put cardiac arrest at #1 because the heart has already stopped "
    "pumping blood, so every second counts. "
    "#5 Choking: if an adult can't cough, speak or breathe, call 911 (or have someone call) and give 5 back blows, "
    "then 5 abdominal thrusts, and repeat; use chest thrusts for a pregnant person or someone you can't reach around "
    "(American Red Cross; the AHA 2025 Guidelines use the same 5-and-5 cycle, and chest thrusts in late pregnancy). "
    "#4 Anaphylaxis, a severe allergic reaction: the throat and tongue can swell and make breathing hard; do both "
    "right away: call 911 and help them use their epinephrine auto-injector (have someone else call while you help; if you're alone, "
    "give the epinephrine first, then call) (American Red Cross; NHS; AHA and Red Cross 2024 First Aid Guidelines). "
    "#3 Stroke: most strokes are ischemic, a clot blocking a blood vessel in the brain, and brain cells begin to die "
    "within minutes; BE FAST: Balance loss, Eye (vision) changes, Face drooping, Arm weakness, Speech difficulty, Time to call 911, and "
    "note when symptoms started (American Stroke Association; CDC). "
    "#2 Heart attack: a blocked coronary artery cuts off blood flow to part of the heart muscle; call 911 at the first "
    "warning signs (chest pain or pressure, pain spreading to an arm, the back, neck or jaw, shortness of breath, a cold "
    "sweat, nausea), and don't drive yourself (AHA). "
    "#1 Cardiac arrest: the heart suddenly stops pumping, often because of a chaotic quivering rhythm (ventricular "
    "fibrillation); the chance of survival drops every minute without CPR; if someone is unresponsive and not breathing "
    "normally, call 911, start CPR (push hard and fast in the center of the chest) and use an AED as soon as one is "
    "available, then keep pushing right after its shock (AHA 2025 Guidelines; American Red Cross). "
    "Each one gets its own step-by-step video in this series.")

ITEM = {
    "id": "fmt-types-50", "scene": "parts",
    "for": "Everyone: parents, babysitters, coaches, partners, adult children of aging parents, students in health "
           "classes. They send it to the person they'd want next to them in an emergency, or the one they'd be next to "
           "(protect: five emergencies, one first move each, and a series that teaches each one properly).",
    "experiment": {"variable": "Minutes to Act #1: the ranked Top 5 mold on a protect-someone topic",
                   "compare_with": ["fmt-types-22 (Top 5 most common sports injuries: 56K)",
                                    "fmt-types-20 (Top 5 most painful injuries)"],
                   "hypothesis": "The ranked countdown held attention best (22-27 s watched); a topic everyone wants to "
                                 "know for someone they love should get sent more, and the series promise should get "
                                 "follows.",
                   "judge": "Instagram at 1 and 3 days: shares per person reached first, then follows per 1,000 views, "
                            "then % watched."},
    "hold": True,
    "title": "Top 5 emergencies where you have minutes to act (our ranking)",
    "question": "Which one would you know what to do for?",
    "hook": "Top 5 emergencies where you have minutes to act, and what to do first.",
    "hook_title": "TOP 5 EMERGENCIES: MINUTES TO ACT",
    "intro": "Our top 5.",
    "flash": ["choking", "allergy", "stroke", "attack"], "flash_seconds": 2.0, "flash_close": True, "flash_hit": "thud",
    "types": TYPES,
    "outro": ["Which one would *you* know what to do for?",
              "Send this to someone you'd want next to you in an emergency."],
    "grid_title": "MINUTES TO ACT",
    "why": WHY,
    "hashtags": ["#cpr", "#firstaid", "#emergency", "#anatomy", "#nursingstudent"],
    "sources": ["https://cpr.heart.org/en/resuscitation-science/cpr-and-ecc-guidelines",
                "https://www.redcross.org/take-a-class/resources/learn-first-aid/adult-child-choking",
                "https://newsroom.heart.org/news/updated-cpr-guidelines-tackle-choking-response-opioid-related-emergencies-and-a-revised-chain-of-survival",
                "https://www.redcross.org/take-a-class/resources/learn-first-aid/allergic-reaction-anaphylaxis",
                "https://www.nhs.uk/conditions/anaphylaxis/",
                "https://www.stroke.org/en/about-stroke/stroke-symptoms",
                "https://www.cdc.gov/stroke/signs-symptoms/index.html",
                "https://www.heart.org/en/health-topics/heart-attack/warning-signs-of-a-heart-attack",
                "https://www.heart.org/en/health-topics/cardiac-arrest/about-cardiac-arrest",
                "https://cpr.heart.org/en/resources/what-is-cpr"],
    "credit": CREDIT,
    "send": "Send this to someone you'd want next to you in an emergency 🚑",
    "music": "ambient-3",
    "caption_second": "Learn hands-on CPR: a Red Cross or AHA class.",
    "caption_extra": "Minutes to Act #1. Follow for #2 👀",
    "goal": "reach",
}

if __name__ == "__main__":
    (BANK / "minutes_top5.json").write_text(json.dumps([ITEM], indent=1, ensure_ascii=False) + "\n")
    print("wrote", ITEM["id"])
