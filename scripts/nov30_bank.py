"""Writes the Nov 30, 2026 batch of "types" videos (fmt-types-23 to 30) into banks/types/: the sequels Yashas picked
after "11 types of fracture" passed a million views. Edit this file and rerun it rather than the JSON.

    python scripts/nov30_bank.py

Every script was checked by a separate blind fact-check (out/nov30/factcheck/) and fixed where it disagreed. All eight
copy the winners: something breaking, tearing or moving out of place from the first frame, the big title from frame 0,
"Every way you can ..." framing where it fits, and a send line naming a person. All stay on hold until Yashas approves.
"""
import copy
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "banks" / "types"
CREDIT = "3D model: Z-Anatomy / BodyParts3D (CC BY-SA 4.0)"
TEAR, TEARS = "[tear](tˈɛɹ)", "[tears](tˈɛɹz)"
DISLOCATE = "[dislocate](dˈɪsloʊkˌeɪt)"
JUDGE = ("Instagram, at 1 day and 3 days old: % of the video watched first (the hits reached 29-36%, the flops 11-17%), "
         "then views, then shares per person reached.")


def old(file: str, name: str) -> dict:
    """A type's show block from an earlier video, as it rendered there."""
    q = json.loads((BANK / f"{file}.json").read_text())[0]
    return copy.deepcopy(next(t["show"] for t in q["types"] if t["name"] == name))


def pt(part, at, **kw):
    return {"part": part, "at": at, **kw}


def xyz(x, y, z, **kw):
    return {"xyz": [round(x, 4), round(y, 4), round(z, 4)], **kw}


def jagged(at, normal, gap=0.004, chips=22, amp=0.0024, seed=4, delay=0.05, groups=None):
    t = {"at": at, "normal": normal, "jagged": amp, "seed": seed, "gap": gap, "delay": delay, "chips": chips}
    return t | ({"groups": groups} if groups else {})


def ty(name, label, chart, sound, lines, show):
    return {"name": name, "label": label, "chart": chart, "sound": sound, "lines": lines, "show": show}


def item(id_, file, title, hook, hook_title, intro, question, types, flash, outro, send, grid, why, sources, tags,
         music, who, experiment, credit=CREDIT):
    return file, {
        "id": id_, "scene": "parts", "for": who, "experiment": experiment, "hold": True, "title": title,
        "question": question, "hook": hook, "hook_title": hook_title, "intro": intro,
        "flash": flash, "flash_seconds": 2.0, "flash_close": True, "flash_hit": "snap",
        "types": types, "outro": outro + [send.rstrip(" 🦴🦵💪✋🦷🔥🧒🪑")], "grid_title": grid,
        "why": why, "hashtags": tags, "sources": sources, "credit": credit, "send": send, "music": music}


def exp(variable, compare, hypothesis):
    return {"variable": variable, "compare_with": compare, "hypothesis": hypothesis, "judge": JUDGE}


# --- fmt-types-23: how doctors fix a broken bone -----------------------------------------------------------------
# The lower leg (tibia + fibula) from the shin shot's angle; the femur from the Top 5 femur shot's angle.
SHIN_PARTS = ["Tibia.r", "Fibula.r"]
SHIN_FRAME = [[-0.135, -0.03, 0.06], [-0.03, 0.08, 0.44]]
TIB_AXIS = ((-0.0705, 0.0332, 0.12), (-0.0786, 0.0301, 0.40))  # tibia shaft centre at the bottom and top of the shot


def tib(z, dx=0.0, dy=0.0):
    """A point on the tibia's centreline at height z (body metres), moved by dx, dy."""
    (x0, y0, z0), (x1, y1, z1) = TIB_AXIS
    f = (z - z0) / (z1 - z0)
    return [x0 + (x1 - x0) * f + dx, y0 + (y1 - y0) * f + dy, z]


def leg_break(normal, gap, seed, groups=None, z=0.25):
    return {"part": "Tibia.r", **jagged(xyz(*tib(z)), normal, gap, 22, 0.0026, seed, groups=groups)}


CAST = {"model": "leg", "parts": SHIN_PARTS, "orient": [0, 0, -40], "frame": SHIN_FRAME,
        "tears": [leg_break([0.1, 0, 1], 0.0012, 31)],
        "props": [{"name": "Cast", "shape": "tube", "kind": "cast", "from": xyz(-0.085, 0.036, 0.41),
                   "to": xyz(-0.082, 0.038, 0.09), "radius": 0.03, "alpha": 0.5, "at": 1.0, "dur": 0.6,
                   "slide": [0, 0, 0.2]}],
        "lit": ["Tibia.r"], "hurt": ["Tibia.r"], "pin": xyz(*tib(0.25, 0.012, -0.01)), "focus": xyz(*tib(0.25)),
        "zoom": 0.6, "chart_t": 2.4}

# A plate on the tibia's front-inner face (+x is toward the body's midline for the right leg; -y is the front).
PLATE_FACE = [0.55, -0.83, 0.0]
PLATE = {"model": "leg", "parts": SHIN_PARTS, "orient": [0, 0, -40], "frame": SHIN_FRAME,
         "tears": [leg_break([0.5, 0, 1], 0.0045, 37)],
         "props": [{"name": "Plate", "shape": "plate", "kind": "metal", "from": xyz(*tib(0.33, 0.009, -0.016)),
                    "to": xyz(*tib(0.17, 0.007, -0.013)), "width": 0.012, "thick": 0.0028, "facing": PLATE_FACE,
                    "screws": 6, "screw_len": 0.026, "at": 0.9, "dur": 0.5, "slide": [0.04, -0.07, 0]}],
         "hurt": ["Tibia.r"], "pin": xyz(*tib(0.29, 0.016, -0.02)), "focus": xyz(*tib(0.25)),
         "zoom": 0.62, "chart_t": 2.4}
FEMUR_ROD = old("top_painful", "femur")
FEMUR_ROD.update({
    "tears": [{"part": "Femur.r", **jagged(pt("Femur.r", [0.5, 0.5, 0.5]), [0.2, 0.3, 1], 0.004, 24, 0.0024, 11)}],
    "moves": [],
    "ghost": ["Femur.r"], "ghost_alpha": 0.4,
    "props": [{"name": "Rod", "shape": "rod", "kind": "metal", "from": xyz(-0.118, 0.012, 0.86),
               "to": xyz(-0.074, 0.026, 0.5), "radius": 0.0052, "head": 0.0, "at": 0.8, "dur": 1.1,
               "slide": [0.044, 0.014, -0.36]},
              {"name": "Rod screw", "shape": "rod", "kind": "metal", "from": xyz(-0.052, 0.024, 0.53),
               "to": xyz(-0.098, 0.024, 0.53), "radius": 0.0018, "head": 0.0035, "at": 2.0, "dur": 0.35,
               "slide": [0.03, 0, 0]}],
    "lit": [], "hurt": [], "pin": xyz(-0.09, 0.02, 0.69), "focus": xyz(-0.09, 0.02, 0.66),
    "zoom": 0.55, "chart_t": 2.6})
FEMUR_ROD.pop("moves")
SIDE_OUT = (0.06 * 0.766, 0.06 * 0.643)
EXFIX_PINS = []
for i, z in enumerate((0.36, 0.32, 0.18, 0.14)):  # two pins above the break, two below, from the front-inner side
    out = tib(z, *SIDE_OUT)  # out to the side the camera sees square-on (the shot is turned 40 degrees)
    EXFIX_PINS.append({"name": f"Pin {i + 1}", "shape": "rod", "kind": "metal", "from": xyz(*out), "to": xyz(*tib(z, 0.004, 0.003)),
                       "radius": 0.003, "at": 0.8 + 0.2 * i, "dur": 0.35, "slide": [0.03, 0.025, 0]})
EXFIX = {"model": "leg", "parts": SHIN_PARTS, "orient": [0, 0, -40], "frame": [[-0.135, -0.03, 0.06], [-0.02, 0.1, 0.44]],
         "tears": [leg_break([0.3, 0, 1], 0.006, 43)],
         "props": EXFIX_PINS + [
             {"name": "Frame", "shape": "rod", "kind": "metal", "from": xyz(*tib(0.40, *SIDE_OUT)),
              "to": xyz(*tib(0.10, *SIDE_OUT)), "radius": 0.0055, "at": 1.8, "dur": 0.5, "slide": [0.06, 0.05, 0]}],
         "hurt": ["Tibia.r"], "pin": xyz(*tib(0.255, 0.012, 0.0)), "focus": xyz(*tib(0.25, 0.02, 0.015)),
         "zoom": 0.7, "chart_t": 2.8}
WIRES = old("break_wrist", "colles")
WIRES["moves"][0]["keys"] = [[0, 0, 0, 0], [0.16, 20, 0, 0, 0, 0.004, 0], [0.9, 20, 0, 0, 0, 0.004, 0],
                             [1.4, 0, 0, 0, 0, 0, 0], [4, 0, 0, 0, 0, 0, 0]]
WIRES["props"] = [
    {"name": "Wire 1", "shape": "rod", "kind": "metal", "from": xyz(-0.297, -0.012, 0.853), "to": xyz(-0.252, 0.004, 0.925),
     "radius": 0.0009, "at": 1.7, "dur": 0.4, "slide": [-0.03, -0.008, -0.045], "group": 0},
    {"name": "Wire 2", "shape": "rod", "kind": "metal", "from": xyz(-0.276, 0.012, 0.852), "to": xyz(-0.262, -0.022, 0.93),
     "radius": 0.0009, "at": 2.1, "dur": 0.4, "slide": [-0.01, 0.02, -0.05], "group": 0}]
WIRES["lit"] = []
WIRES["chart_t"] = 2.8
WIRES["pin"] = xyz(-0.283, -0.004, 0.873)

FIX = item(
    "fmt-types-23", "fix_bone", "How doctors fix a broken bone: 5 ways",
    "How doctors fix a broken bone. Some of this metal stays in for life.", "HOW DOCTORS FIX A BROKEN BONE",
    "Here are 5 ways.", "5 ways doctors fix a broken bone. Which one have you had?",
    [ty("cast", "CAST", ["Cast", "holds it still"], "snap",
        ["Cast. If the bone lines up, or can be pushed back in line,", "a hard cast holds it still while it heals."], CAST),
     ty("plate", "PLATE & SCREWS", ["Plate & screws", "screwed to the bone"], "snap",
        ["Plate and screws. A metal plate is screwed across the break", "to hold the pieces in line.",
         "Many plates are never taken out."], PLATE),
     ty("rod", "ROD", ["Rod", "down the middle"], "snap",
        ["Rod. For a break in the thigh bone's shaft,", "a metal rod goes down the marrow canal in the middle."], FEMUR_ROD),
     ty("exfix", "EXTERNAL FIXATOR", ["External fixator", "a frame outside"], "snap",
        ["External fixator. Pins go through the skin into the bone,", "and clamp to a frame outside the body.",
         "It's often used when the skin and muscle are badly hurt too."], EXFIX),
     ty("wires", "PINS", ["Pins", "small pieces"], "snap",
        ["Pins. Thin wires hold small pieces of bone in place,", "like in the wrist or fingers.",
         "They usually come out after a few weeks."], WIRES)],
    ["cast", "plate", "rod", "exfix"], ["Which one have *you* had?"],
    "Send this to the friend with metal in their body 🦴", "HOW DOCTORS FIX A BROKEN BONE",
    "Cast: a break that lines up, or can be put back in line without surgery (closed reduction), is held in a cast "
    "while it heals (AAOS OrthoInfo). Plate and screws: open reduction and internal fixation (ORIF) puts the pieces "
    "back in line and holds them with a metal plate screwed to the bone; plates and screws are often left in "
    "permanently unless they cause problems (OrthoInfo). Rod: a break in the femur's shaft is most often fixed with "
    "an intramedullary nail, a metal rod passed down the marrow canal and locked with screws, and it is often left in after healing "
    "(OrthoInfo). External fixator: pins or screws through the skin into the bone, clamped to a bar or frame outside "
    "the body, often used for open fractures and badly hurt soft tissue (OrthoInfo; StatPearls). Pins: smooth "
    "Kirschner wires (K-wires) hold small fragments, as in wrist and finger breaks, and are usually removed after a "
    "few weeks, for example at 3 to 4 weeks after a wrist break (StatPearls).",
    ["https://www.orthoinfo.org/en/diseases--conditions/fractures-broken-bones/",
     "https://www.orthoinfo.org/en/treatment/internal-fixation-for-fractures/",
     "https://www.orthoinfo.org/en/diseases--conditions/femur-shaft-fractures-broken-thighbone/",
     "https://www.ncbi.nlm.nih.gov/books/NBK547694/",
     "https://www.ncbi.nlm.nih.gov/books/NBK536916/"],
    ["#brokenbone", "#orthopedics", "#surgery", "#anatomy", "#fracture"], "ambient-2",
    "Anyone who has had a cast, a plate or a rod, or knows someone with metal in their body. They comment their own "
    "hardware and send it to the friend who sets off airport metal detectors.",
    exp("C: the fracture hit's sequel (fixing instead of breaking)",
        ["fmt-types-01 (11 types of fracture: 1.1M, 34% watched)", "fmt-types-05 (6 fractures and how you get them)"],
        "The same bones breaking on screen, then something satisfying happens to them (metal sliding into place). If "
        "repair is as watchable as breaking, it lands near the fracture hit's 34% watched."))

# --- fmt-types-24: every way your spine can curve -----------------------------------------------------------------
# The whole spine with the skull and hips ("skeleton" model). Each vertebra is its own rigid group; a curve is joint
# angles added up from the sacrum, so every vertebra turns by the sum below it and rides the bent chain.
BOX = json.loads((ROOT / "out" / "nov30" / "boxes.json").read_text()) if (ROOT / "out" / "nov30" / "boxes.json").exists() else None
CHAIN = ["Vertebra L5", "Vertebra L4", "Vertebra L3", "Vertebra L2", "Vertebra L1", "Vertebra T12", "Vertebra T11",
         "Vertebra T10", "Vertebra T9", "Vertebra T8", "Vertebra T7", "Vertebra T6", "Vertebra T5", "Vertebra T4",
         "Vertebra T3", "Vertebra T2", "Vertebra T1", "Vertebra C7", "Vertebra C6", "Vertebra C5", "Vertebra C4",
         "Vertebra C3", "Axis (C2)", "Atlas (C1)"]
SPINE_C = {  # centroids (body metres), measured from the spine model (out/nov30/boxes.json, Nov 30)
    "Sacrum": (0.0, 0.0591, 0.927), "Coccyx": (0.0, 0.077, 0.8456), "Vertebra L5": (0.0, 0.0322, 0.9859),
    "Vertebra L4": (0.0, 0.0284, 1.015), "Vertebra L3": (0.0, 0.0298, 1.0451), "Vertebra L2": (0.0, 0.0309, 1.0756),
    "Vertebra L1": (0.0, 0.0364, 1.1062), "Vertebra T12": (0.0, 0.0425, 1.1424), "Vertebra T11": (0.0, 0.0531, 1.1744),
    "Vertebra T10": (0.0, 0.0603, 1.2027), "Vertebra T9": (0.0, 0.0657, 1.2341), "Vertebra T8": (0.0, 0.0718, 1.2609),
    "Vertebra T7": (0.0, 0.0746, 1.2922), "Vertebra T6": (0.0, 0.0735, 1.3224), "Vertebra T5": (0.0, 0.0691, 1.3507),
    "Vertebra T4": (0.0, 0.0661, 1.3753), "Vertebra T3": (0.0, 0.0589, 1.3997), "Vertebra T2": (0.0, 0.0472, 1.4219),
    "Vertebra T1": (0.0, 0.0377, 1.438), "Vertebra C7": (0.0, 0.0313, 1.4514), "Vertebra C6": (0.0, 0.0236, 1.4644),
    "Vertebra C5": (0.0, 0.022, 1.479), "Vertebra C4": (0.0, 0.019, 1.4939), "Vertebra C3": (0.0, 0.0183, 1.5089),
    "Axis (C2)": (0.0, 0.0198, 1.5255), "Atlas (C1)": (0.0, 0.0185, 1.5425)}
SKULL = ["Ethmoid bone", "Frontal bone", "Lacrimal bone.l", "Lacrimal bone.r", "Mandible", "Maxilla.l", "Maxilla.r",
         "Nasal bone.l", "Nasal bone.r", "Occipital bone", "Palatine bone.l", "Palatine bone.r", "Parietal bone.l",
         "Parietal bone.r", "Sphenoid bone", "Temporal bone.l", "Temporal bone.r", "Vomer", "Zygomatic bone.l",
         "Zygomatic bone.r"]
HIPS = ["Hip bone.r", "Hip bone.l"]
SPINE_PARTS = ["Sacrum", "Coccyx"] + CHAIN + SKULL + HIPS
SPINE_FRAME = [[-0.16, -0.11, 0.80], [0.16, 0.14, 1.72]]


def rot(axis, deg, v):
    a = math.radians(deg)
    c, s_ = math.cos(a), math.sin(a)
    x, y, z = v
    if axis == "x":
        return (x, y * c - z * s_, y * s_ + z * c)
    if axis == "y":
        return (x * c + z * s_, y, -x * s_ + z * c)
    return (x * c - y * s_, x * s_ + y * c, z)


def curve(bends, axis, pelvis=0.0, twist=None):
    """Moves for a bent spine: bends[name] = degrees added at the joint below that vertebra (about the body's x axis:
    + bends forward; about y: + bends toward +x). pelvis turns the sacrum, coccyx and hips about the L5-S1 joint.
    twist[name] = degrees of turn about the spine's own long axis (scoliosis rotates the vertebrae too)."""
    base = SPINE_C["Vertebra L5"]
    sac = (0.0, 0.045, 0.97)  # the L5-S1 joint
    moves = [{"parts": ["Sacrum", "Coccyx"] + HIPS, "pivot": xyz(*sac), "rot": [pelvis if axis == "x" else 0, pelvis if axis == "y" else 0, 0], "slide": [0, 0, 0]}]
    total, prev_new, prev_old = pelvis, sac, sac
    for name in CHAIN:
        c = SPINE_C[name]
        total += bends.get(name, 0.0)
        d = tuple(c[i] - prev_old[i] for i in range(3))
        dn = rot(axis, total, d)
        new = tuple(prev_new[i] + dn[i] for i in range(3))
        r = [total if axis == "x" else 0, total if axis == "y" else 0, (twist or {}).get(name, 0.0)]
        moves.append({"parts": [name] + (SKULL if name == "Atlas (C1)" else []), "pivot": xyz(*c), "rot": r,
                      "slide": [new[i] - c[i] for i in range(3)]})
        prev_new, prev_old = new, c
    return moves


def pose_keys(moves, t_in=0.25, t_full=1.4, back=None):
    """Each move eases from upright into its curve between t_in and t_full (and, with back, straightens again)."""
    out = []
    for mv in moves:
        r, sl = mv["rot"], [round(v, 5) for v in mv["slide"]]
        full = [round(r[0], 3), round(r[1], 3), round(r[2], 3)] + sl
        keys = [[0, 0, 0, 0, 0, 0, 0], [t_in, 0, 0, 0, 0, 0, 0], [t_full] + full]
        if back:
            keys += [[back[0]] + full, [back[1], 0, 0, 0, 0, 0, 0]]
        out.append({"parts": mv["parts"], "pivot": mv["pivot"], "keys": keys})
    return out


def spine_show(moves, lit, orient, pin, focus, zoom=0.62, chart_t=2.6, frame=SPINE_FRAME):
    return {"model": "skeleton", "parts": SPINE_PARTS, "orient": orient, "frame": frame, "moves": moves, "lit": lit,
            "pin": pin, "focus": focus, "zoom": zoom, "chart_t": chart_t}


CERV = ["Vertebra C7", "Vertebra C6", "Vertebra C5", "Vertebra C4", "Vertebra C3", "Axis (C2)", "Atlas (C1)"]
THOR = [f"Vertebra T{i}" for i in range(12, 0, -1)]
LUMB = [f"Vertebra L{i}" for i in range(5, 0, -1)]
SIDE = [0, 0, -90]  # the left side faces the camera: the front of the body is on the screen's left
HEAD_FWD = spine_show(pose_keys(curve({"Vertebra C7": 9, "Vertebra C6": 9, "Vertebra C5": 8, "Vertebra C4": 6, "Vertebra C3": 4,
                                        "Axis (C2)": -10, "Atlas (C1)": -16}, "x")),
                      CERV, SIDE, xyz(0.0, 0.03, 1.49), xyz(0.0, 0.0, 1.5), 0.55)
KYPHOSIS = spine_show(pose_keys(curve({n: 3.4 for n in THOR} | {"Vertebra C7": -6, "Vertebra C5": -6, "Vertebra C3": -6, "Atlas (C1)": -8},
                                      "x"), back=(3.6, 4.6)),
                      THOR, SIDE, xyz(0.0, 0.08, 1.30), xyz(0.0, 0.05, 1.28), 0.62)
LORDOSIS = spine_show(pose_keys(curve({n: -5.0 for n in LUMB} | {"Vertebra T12": 3, "Vertebra T10": 3, "Vertebra T8": 3, "Vertebra T6": 3},
                                      "x", pelvis=12)),
                      LUMB, SIDE, xyz(0.0, 0.035, 1.04), xyz(0.0, 0.03, 1.0), 0.6)
FLAT = spine_show(pose_keys(curve({n: 4.0 for n in LUMB} | {"Vertebra T12": -3, "Vertebra T10": -3, "Vertebra T8": -3, "Vertebra T6": -2},
                                  "x", pelvis=-9)),
                  LUMB, SIDE, xyz(0.0, 0.035, 1.04), xyz(0.0, 0.03, 1.0), 0.6)
SCOLI_B = {"Vertebra L5": -2, "Vertebra L4": -4, "Vertebra L3": -4, "Vertebra L2": -3, "Vertebra L1": 1,
           "Vertebra T12": 4, "Vertebra T11": 5, "Vertebra T10": 5, "Vertebra T9": 5, "Vertebra T8": 4, "Vertebra T7": 3,
           "Vertebra T6": 1, "Vertebra T5": -2, "Vertebra T4": -4, "Vertebra T3": -5, "Vertebra T2": -5, "Vertebra T1": -4,
           "Vertebra C7": -2}
SCOLI_T = {"Vertebra L3": -6, "Vertebra L2": -6, "Vertebra T9": 9, "Vertebra T8": 10, "Vertebra T7": 9}
SCOLIOSIS = spine_show(pose_keys(curve({k: -v for k, v in SCOLI_B.items()}, "y", twist=SCOLI_T)),
                       THOR + LUMB, [0, 0, 180], xyz(0.0, 0.07, 1.22), xyz(0.0, 0.05, 1.18), 0.75)

SPINE = item(
    "fmt-types-24", "spine_curves", "Every way your spine can curve: the 5 big ones",
    "Every way your spine can curve. Not all of them come from bad posture.", "EVERY WAY YOUR SPINE CAN CURVE",
    "Here are the 5 big ones.", "5 ways a spine can curve. Which one have you got?",
    [ty("head", "FORWARD HEAD", ["Forward head", "phone posture"], "thud",
        ["Forward head posture. Hours of looking down at a phone", "can pull the head forward of the shoulders."], HEAD_FWD),
     ty("kyphosis", "KYPHOSIS", ["Kyphosis", "rounded upper back"], "thud",
        ["[Kyphosis](kaɪfˈoʊsɪs). The upper back curves forward.", "Slouching causes the postural kind,",
         "and it usually straightens out when you stand up tall."], KYPHOSIS),
     ty("lordosis", "HYPERLORDOSIS", ["Hyperlordosis", "swayback"], "thud",
        ["[Hyperlordosis](hˌaɪpɚlɔːɹdˈoʊsɪs), or swayback.", "The lower back curves in too far,",
         "and the belly and backside push out."], LORDOSIS),
     ty("flat", "HYPOLORDOSIS", ["Hypolordosis", "flat back"], "thud",
        ["[Hypolordosis](hˌaɪpoʊlɔːɹdˈoʊsɪs), or flat back.", "The lower back loses its normal inward curve,",
         "so it looks straight and the hips tuck under."], FLAT),
     ty("scoliosis", "SCOLIOSIS", ["Scoliosis", "sideways S"], "thud",
        ["[Scoliosis](skˌoʊliˈoʊsɪs). The spine curves sideways, into a C or an S shape.",
         "Bad posture doesn't cause it.", "Most cases start around puberty, and the cause isn't known."], SCOLIOSIS)],
    ["head", "kyphosis", "lordosis", "scoliosis"],
    ["Which one have *you* got?"],
    "Send this to a loved one with bad posture 🪑", "WAYS YOUR SPINE CAN CURVE",
    "Forward head posture: the head held forward of the shoulders; long periods looking down at phones and screens "
    "are linked to it (Cleveland Clinic). Postural kyphosis: a rounded upper back from slouching; it is flexible and "
    "corrects when the person stands up straight, unlike Scheuermann's kyphosis (AAOS OrthoInfo). Hyperlordosis "
    "(swayback): an exaggerated inward curve of the lower back, with the pelvis tipped forward (Cleveland Clinic). "
    "Hypolordosis (flat back): loss of the normal lumbar lordosis; as flatback syndrome it usually follows disc degeneration, "
    "compression fractures or earlier spine surgery rather than posture (StatPearls). Scoliosis: a sideways curve of "
    "the spine, often with the vertebrae rotated; most cases are idiopathic (no known cause), most often starting "
    "around puberty; poor posture does not cause it (OrthoInfo). Back pain that won't go away: get it checked.",
    ["https://www.orthoinfo.org/en/diseases--conditions/kyphosis-roundback-of-the-spine/",
     "https://www.orthoinfo.org/en/diseases--conditions/idiopathic-scoliosis-in-children-and-adolescents/",
     "https://my.clevelandclinic.org/health/diseases/23908-lordosis",
     "https://www.ncbi.nlm.nih.gov/books/NBK534858/",
     "https://health.clevelandclinic.org/tech-neck",
     "https://www.ncbi.nlm.nih.gov/books/NBK499908/"],
    ["#posture", "#spine", "#scoliosis", "#anatomy", "#backpain"], "ambient-3",
    "Anyone who sits at a desk or looks at a phone all day, which is nearly everyone; a calm, everyday warning with "
    "a myth busted (scoliosis isn't from posture). They send it to the friend who slouches.",
    exp("D: an everyday-posture topic in the winners' mold (the whole spine bending on screen)",
        ["fmt-types-11 (types of back pain: a flop)", "fmt-types-10 (every way you can hurt your ankle: 84K, 29%)"],
        "Back pain flopped as conditions with no visible change; here the spine itself bends into each shape. If the "
        "visible change is what matters, it lands near the ankle's 29% watched."))

# --- fmt-types-25: every way you can hurt your hand -----------------------------------------------------------------
HAND = json.loads((ROOT / "assets" / "models" / "parts.json").read_text())["hand"]
HAND_FRAME = [[-0.335, -0.1, 0.69], [-0.215, 0.0, 0.86]]
FINGER_AXES = old("common", "finger")["moves"][0]["axes"]  # x across the knuckles, z along the fingers
F3 = ["Proximal phalanx of third finger of hand.r", "Middle phalanx of third finger of hand.r", "Distal phalanx of third finger of hand.r"]
F2 = ["Proximal phalanx of second finger of hand.r", "Middle phalanx of second finger of hand.r", "Distal phalanx of second finger of hand.r"]
F4 = ["Proximal phalanx of fourth finger of hand.r", "Middle phalanx of fourth finger of hand.r", "Distal phalanx of fourth finger of hand.r"]
THUMB = ["Proximal phalanx of first finger of hand.r", "Distal phalanx of first finger of hand.r"]
HAND_VIEW = [15, -25, -15]

BOXER = old("causes", "boxer")
BENNETT = {"model": "hand", "parts": HAND, "orient": [30, -25, -10], "frame": HAND_FRAME,
           "moves": [{"parts": THUMB, "pivot": pt("First metacarpal bone.r", [0.5, 0.5, 0.75], snap=False),
                      "keys": [[0, 0, 0, 0], [0.16, 0, 0, -14, -0.004, 0, 0.005], [2, 0, 0, -14, -0.004, 0, 0.005]]}],
           "tears": [{"part": "First metacarpal bone.r",
                      **jagged(pt("First metacarpal bone.r", [0.55, 0.5, 0.78], snap=False), [0.5, 0, 1], 0.0012, 18, 0.0016, 21, groups=[0, 1])}],
           "lit": ["First metacarpal bone.r"], "hurt": ["First metacarpal bone.r"],
           "pin": pt("First metacarpal bone.r", [0.5, 0.5, 0.8]), "focus": pt("First metacarpal bone.r", [0.5, 0.5, 0.6]),
           "zoom": 0.5, "chart_t": 1.0}
MALLET = {"model": "hand", "parts": HAND, "orient": [0, 0, 90], "frame": HAND_FRAME,
          "moves": [{"parts": [F2[2]], "pivot": pt(F2[1], [0.5, 0.5, 0.0], snap=False), "axes": FINGER_AXES,
                     "keys": [[0, 0, 0, 0], [0.2, 0, 0, 0], [0.6, -45, 0, 0], [3, -45, 0, 0]]}],
          "bands": [{"name": "Extensor tendon", "from": pt(F2[1], [0.5, 1.0, 0.5]), "to": pt(F2[2], [0.5, 1.0, 0.9]),
                     "width": 0.004, "thick": 0.0012}],
          "tears": [{"part": "Extensor tendon", "at": pt("Extensor tendon", [0.5, 0.5, 0.4]), "normal": [0, 0, 1],
                     "groups": [0, 1], "gap": 0.002, "delay": 0.2}],
          "lit": ["Extensor tendon"], "hurt": ["Extensor tendon"], "pin": pt(F2[2], [0.5, 1.0, 0.8]),
          "focus": pt(F2[1], [0.5, 0.5, 0.2]), "zoom": 0.36, "chart_t": 1.2}
JERSEY = {"model": "hand", "parts": HAND, "orient": [0, 0, -90], "frame": HAND_FRAME,
          "ghost": ["Fifth metacarpal bone.r", "Proximal phalanx of fifth finger of hand.r", "Middle phalanx of fifth finger of hand.r",
                    "Distal phalanx of fifth finger of hand.r"],
          "moves": [{"parts": F4[1:], "pivot": pt(F4[0], [0.5, 0.5, 0.0], snap=False), "axes": FINGER_AXES,
                     "keys": [[0, -30, 0, 0], [0.15, -30, 0, 0], [0.45, 10, 0, 0], [3, 10, 0, 0]]}],
          "bands": [{"name": "Flexor tendon", "from": pt(F4[1], [0.5, 0.0, 0.7]), "to": pt(F4[2], [0.5, 0.0, 0.9]),
                     "width": 0.0045, "thick": 0.0014}],
          "tears": [{"part": "Flexor tendon", "at": pt("Flexor tendon", [0.5, 0.5, 0.15]), "normal": [0, 0, 1],
                     "groups": [0, 1], "gap": 0.004, "delay": 0.3}],
          "lit": ["Flexor tendon"], "hurt": ["Flexor tendon"], "pin": pt(F4[2], [0.5, 0.0, 0.8]),
          "focus": pt(F4[1], [0.5, 0.5, 0.3]), "zoom": 0.42, "chart_t": 1.2}
SKIER = {"model": "hand", "parts": HAND, "orient": [30, -25, -10], "frame": HAND_FRAME,
         "moves": [{"parts": THUMB, "pivot": pt("First metacarpal bone.r", [0.5, 0.5, 0.0], snap=False), "axes": FINGER_AXES,
                    "keys": [[0, 0, 0, 0], [0.15, 0, 0, 0], [0.45, 0, 0, 38], [3, 0, 0, 38]]}],
         "bands": [{"name": "Thumb ligament", "from": pt("First metacarpal bone.r", [1.0, 0.5, 0.08]),
                    "to": pt(THUMB[0], [1.0, 0.5, 0.92]), "width": 0.004, "thick": 0.0015}],
         "tears": [{"part": "Thumb ligament", "at": pt("Thumb ligament", [0.5, 0.5, 0.5]), "normal": [0, 0, 1],
                    "groups": [0, 1], "gap": 0.003, "delay": 0.3}],
         "lit": ["Thumb ligament"], "hurt": ["Thumb ligament"], "pin": pt("Thumb ligament", [0.5, 0.5, 0.5]),
         "focus": pt("First metacarpal bone.r", [0.5, 0.5, 0.1]), "zoom": 0.36, "chart_t": 1.2}
JAMMED = {"model": "hand", "parts": HAND, "orient": HAND_VIEW, "frame": HAND_FRAME,
          "moves": [{"parts": F4[1:], "pivot": pt(F4[0], [0.5, 0.5, 0.0], snap=False), "axes": FINGER_AXES,
                     "keys": [[0, 0, 0, 0, 0, 0, -0.008], [0.1, 0, 0, 0, 0, 0, 0.0015], [0.3, 0, 0, 0, 0, 0, 0], [3, 0, 0, 0]]}],
          "lit": [F4[0], F4[1]], "hurt": [F4[0], F4[1]], "pulse": 1.1,
          "pin": pt(F4[1], [0.5, 0.5, 1.0]), "zoom": 0.36, "chart_t": 1.0}

HANDS = item(
    "fmt-types-25", "hurt_hand", "Every way you can hurt your hand: the 6 big ones",
    "Every way you can hurt your hand. One is named after boxers.", "EVERY WAY YOU CAN HURT YOUR HAND",
    "Here are the 6 big ones.", "6 ways people hurt their hand. Which one have you had?",
    [ty("boxer", "BOXER'S", ["Boxer's fracture", "punching"], "snap",
        ["Boxer's fracture. Punch something hard,", "and the bone behind the pinky knuckle breaks and tips toward the palm."], BOXER),
     ty("bennett", "BENNETT'S", ["Bennett's", "base of the thumb"], "snap",
        ["[Bennett's](bˈɛnɪts) fracture. A break at the base of the thumb", "that runs into the joint."], BENNETT),
     ty("mallet", "MALLET FINGER", ["Mallet finger", "the tip droops"], "pop",
        ["Mallet finger. A ball jams the fingertip,", f"the tendon that straightens it {TEARS},", "and the tip droops."], MALLET),
     ty("jersey", "JERSEY FINGER", ["Jersey finger", "can't bend the tip"], "pop",
        ["Jersey finger. Grab someone's jersey,", "the finger gets pulled straight,",
         "and the tendon that bends the tip rips off.", "It's usually the ring finger."], JERSEY),
     ty("skier", "SKIER'S THUMB", ["Skier's thumb", "bent back"], "pop",
        ["Skier's thumb. A fall bends the thumb back,", f"and the ligament on the side facing your pointer finger {TEARS}."], SKIER),
     ty("jammed", "JAMMED FINGER", ["Jammed finger", "a sprain"], "thud",
        ["Jammed finger. The ball hits the fingertip,", "and the middle knuckle gets sprained."], JAMMED)],
    ["boxer", "bennett", "mallet", "skier"],
    ["Which one have *you* had?"],
    "Send this to the friend who punches walls ✋", "WAYS TO HURT YOUR HAND",
    "Boxer's fracture: a break of the neck of the fifth metacarpal, the bone behind the little-finger knuckle, usually "
    "from punching with a closed fist; the knuckle tips toward the palm and can look sunken (StatPearls). Bennett's "
    "fracture: a break at the base of the thumb's metacarpal that extends into the joint at the base of the thumb "
    "(StatPearls). Mallet finger: the tendon that straightens the fingertip is torn (or pulls off a chip of bone), "
    "often when a ball jams the fingertip, so the tip droops (AAOS OrthoInfo). Jersey finger: the deep flexor tendon "
    "that bends the fingertip is pulled off the bone when the finger is forced straight while gripping, as when "
    "grabbing a jersey; the ring finger is involved in about three quarters of cases (StatPearls). Skier's thumb: the "
    "ulnar collateral ligament on the index-finger side of the thumb's knuckle is torn when the thumb is bent back, "
    "classically by a fall holding a ski pole (StatPearls). Jammed finger: a sprain of the middle knuckle (PIP joint) "
    "when the fingertip is hit (OrthoInfo). A finger that won't straighten, or a knuckle that looks sunken: get it checked.",
    ["https://www.ncbi.nlm.nih.gov/books/NBK470428/",
     "https://www.ncbi.nlm.nih.gov/books/NBK500035/",
     "https://www.orthoinfo.org/en/diseases--conditions/mallet-finger-baseball-finger/",
     "https://www.ncbi.nlm.nih.gov/books/NBK545291/",
     "https://www.ncbi.nlm.nih.gov/books/NBK482383/",
     "https://www.orthoinfo.org/diseases--conditions/sprained-finger/"],
    ["#hand", "#sportsinjury", "#anatomy", "#boxing", "#basketball"], "ambient-4",
    "Anyone who plays ball sports, boxes, or has punched a wall in anger. They send it to the friend who punches walls "
    "and comment the one they've had.",
    exp("A: title framing ('Every way you can hurt your X') on a new body part",
        ["fmt-types-10 (every way you can hurt your ankle: 84K, 29%)", "fmt-types-19 (every way you can break your wrist)"],
        "The ankle winner's framing and on-screen injuries on the hand, with a teasing send line. If the framing carries, "
        "it lands near 29% watched."))

# --- fmt-types-26: every way you can crack a tooth ------------------------------------------------------------------
MOLAR = "Lower first molar tooth.r"
TOOTH = {"model": "teeth", "parts": [MOLAR], "orient": [8, 0, 90], "frame": [[-0.0315, -0.068, 1.511], [-0.0135, -0.0465, 1.5355]]}


def tooth(**kw):
    return {**copy.deepcopy(TOOTH), **kw}


def crack(frm, to, steps, width=0.00006, jag=0.00003, seed=3):
    return {"part": MOLAR, "from": pt(MOLAR, frm), "to": pt(MOLAR, to), "steps": steps, "width": width, "jag": jag, "seed": seed}


CRAZE = tooth(cracks=[crack([0.0, 0.3, 1.0], [0.0, 0.32, 0.72], [0.0], seed=4), crack([0.0, 0.55, 1.0], [0.0, 0.52, 0.68], [0.35], seed=5),
                      crack([0.0, 0.78, 0.98], [0.0, 0.8, 0.74], [0.7], seed=6)],
              pin=pt(MOLAR, [0.0, 0.55, 0.85]), zoom=0.55, chart_t=1.5)
CUSP = tooth(moves=[{"parts": [], "pivot": pt(MOLAR, [0.2, 0.8, 0.85], snap=False),
                     "keys": [[0, 0, 0, 0], [0.2, 0, 0, 0], [0.45, 14, 0, 10, -0.0009, 0.0007, 0.0009], [3, 14, 0, 10, -0.0009, 0.0007, 0.0009]]}],
             tears=[{"part": MOLAR, **jagged(pt(MOLAR, [0.25, 0.75, 0.82], snap=False), [-0.6, 0.5, 0.65], 0.0002, 8, 0.0008, 13, delay=0.2, groups=[1, 0])}],
             pin=pt(MOLAR, [0.1, 0.85, 0.95]), zoom=0.5, chart_t=1.5)
CRACKED = tooth(cracks=[crack([0.0, 0.5, 1.0], [0.0, 0.5, 0.42], [0.0, 0.6, 1.2, 1.8], 0.00008, 0.00004, 7)],
                pin=pt(MOLAR, [0.0, 0.5, 0.7]), zoom=0.55, chart_t=2.4)
SPLIT = tooth(moves=[{"parts": [], "pivot": pt(MOLAR, [0.5, 0.5, 0.5], snap=False),
                      "keys": [[0, 0, 0, 0], [0.2, 0, 0, 0], [0.5, 0, 9, 0, 0, 0.0012, 0.0002], [3, 0, 9, 0, 0, 0.0012, 0.0002]]}],
              tears=[{"part": MOLAR, **jagged(pt(MOLAR, [0.5, 0.5, 0.5], snap=False), [0, 1, 0.05], 0.0003, 10, 0.0026, 17, delay=0.2, groups=[1, 0])}],
              pin=pt(MOLAR, [0.0, 0.5, 0.9]), zoom=0.6, chart_t=1.5)
ROOT_FX = tooth(cracks=[crack([0.0, 0.42, 0.02], [0.0, 0.45, 0.45], [0.0, 0.6, 1.2], 0.00007, 0.00004, 9)],
                pin=pt(MOLAR, [0.0, 0.45, 0.25]), focus=pt(MOLAR, [0.0, 0.45, 0.3]), zoom=0.55, chart_t=2.0)

TEETH = item(
    "fmt-types-26", "crack_tooth", "Every way you can crack a tooth: the 5 kinds",
    "Every way you can crack a tooth. One of them doesn't hurt at all.", "EVERY WAY YOU CAN CRACK A TOOTH",
    "Here are the 5 kinds.", "5 ways a tooth cracks. Which one have you had?",
    [ty("craze", "CRAZE LINES", ["Craze lines", "harmless"], "snap",
        ["Craze lines. Tiny cracks in the outer enamel.", "Most adults have them, and they don't hurt."], CRAZE),
     ty("cusp", "FRACTURED CUSP", ["Fractured cusp", "a corner breaks"], "snap",
        ["Fractured cusp. A pointed corner of a back tooth breaks off,", "often next to a filling."], CUSP),
     ty("cracked", "CRACKED TOOTH", ["Cracked tooth", "top to root"], "snap",
        ["Cracked tooth. A crack runs from the chewing surface", "down toward the root.",
         "It can hurt when you bite, or when you drink something cold."], CRACKED),
     ty("split", "SPLIT TOOTH", ["Split tooth", "two pieces"], "snap",
        ["Split tooth. Leave a cracked tooth alone,", "and it can split into two pieces."], SPLIT),
     ty("root", "VERTICAL ROOT", ["Root fracture", "hidden by the gum"], "snap",
        ["Vertical root fracture. The crack starts in the root, below the gum,", "so you might not see it at all."], ROOT_FX)],
    ["cusp", "split", "cracked", "craze"],
    ["Pain when you bite down? See a dentist.", "Which one have *you* had?"],
    "Send this to the friend who chews ice 🦷", "WAYS TO CRACK A TOOTH",
    "The American Association of Endodontists names five kinds of cracked teeth. Craze lines: tiny cracks in the outer "
    "enamel only; common in adult teeth, painless, and usually need no treatment. Fractured cusp: a pointed chewing "
    "corner breaks off, often around a filling; it seldom damages the pulp, so it usually isn't very painful. Cracked "
    "tooth: a crack from the chewing surface toward the root; pain on biting, and sensitivity to heat and cold. Split "
    "tooth: often the result of a cracked tooth left untreated, the tooth separates into segments. Vertical root "
    "fracture: a crack that begins in the root and extends toward the chewing surface; there may be few signs, and "
    "it may only be found when the gum or bone around it gets infected (AAE). Chewing ice and hard foods is a known "
    "cause (AAE; Cleveland Clinic).",
    ["https://www.aae.org/patients/dental-symptoms/cracked-teeth/",
     "https://my.clevelandclinic.org/health/diseases/21628-fractured-tooth-cracked-tooth",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC4606573"],
    ["#teeth", "#dentist", "#dental", "#anatomy", "#tooth"], "ambient-1",
    "Everyone has teeth; most adults have craze lines and many know the bite-down pain. They send it to the friend "
    "who chews ice and comment the one they've had.",
    exp("E: the fracture format on something that isn't bone (a tooth cracking)",
        ["fmt-types-01 (11 types of fracture: 1.1M, 34% watched)", "fmt-types-19 (every way you can break your wrist)"],
        "The same cracking-on-screen mechanic on an object everyone owns. If the mechanic travels, it lands near 29-34% "
        "watched."))

# --- fmt-types-27: every degree of burn -------------------------------------------------------------------------------
SKIN = ["Epidermis", "Epidermis burn", "Dermis", "Dermis burn", "Fat", "Fat burn", "Muscle", "Muscle burn", "Bone",
        "Bone burn", "Nerve", "Hair", "Hair burn", "Follicle", "Follicle burn", "Gland", "Artery", "Artery burn", "Vein",
        "Vein burn"]
RED, CHAR, WAXY = [0.80, 0.16, 0.12], [0.07, 0.045, 0.035], [0.88, 0.84, 0.74]
SCORCHED = ["Hair burn", "Follicle burn"]


def skin(tint, blobs=None, pin=None, chart_t=2.2):
    s = {"model": "skin", "parts": SKIN, "orient": [30, 0, 22], "frame": [[-0.042, -0.03, -0.05], [0.042, 0.03, 0.004]],
         "tint": tint, "pin": pin or xyz(0.0, -0.03, -0.001), "focus": xyz(0.0, -0.02, -0.012), "zoom": 0.6,
         "chart_t": chart_t}
    if blobs:
        s["blobs"] = blobs
    return s


BLISTERS = [{"name": f"Blister {i + 1}", "at": xyz(x, y, 0.0), "size": [r, r * 0.8, r * 0.5], "kind": "blister",
             "grow": [0.5 + 0.25 * i, 1.1 + 0.25 * i]}
            for i, (x, y, r) in enumerate([(-0.006, -0.008, 0.0075), (0.008, 0.003, 0.006), (-0.001, 0.013, 0.005)])]
BURN1 = skin([{"parts": ["Epidermis burn"], "to": RED, "at": [0.0, 0.8]}], pin=xyz(0.0, -0.03, -0.0015))
BURN2 = skin([{"parts": ["Epidermis burn"], "to": [0.76, 0.13, 0.10], "at": [0.0, 0.6]},
              {"parts": ["Dermis burn"], "to": [0.70, 0.10, 0.09], "at": [0.2, 1.0]}], BLISTERS, xyz(0.0, -0.03, -0.006), 2.4)
BURN3 = skin([{"parts": ["Epidermis burn"], "to": CHAR, "at": [0.0, 0.6]},
              {"parts": ["Dermis burn"], "to": WAXY, "at": [0.2, 1.0]},
              {"parts": SCORCHED + ["Artery burn", "Vein burn"], "to": CHAR, "at": [0.3, 1.0]},
              {"parts": ["Nerve"], "to": [0.25, 0.2, 0.16], "at": [0.6, 1.4]}], pin=xyz(0.0, -0.03, -0.008))
BURN4 = skin([{"parts": ["Epidermis burn", "Dermis burn"] + SCORCHED, "to": CHAR, "at": [0.0, 0.6]},
              {"parts": ["Artery burn", "Vein burn"], "to": CHAR, "at": [0.2, 0.8]},
              {"parts": ["Fat burn"], "to": [0.22, 0.12, 0.05], "at": [0.4, 1.0]},
              {"parts": ["Muscle burn"], "to": [0.14, 0.05, 0.035], "at": [0.8, 1.4]},
              {"parts": ["Bone burn"], "to": [0.32, 0.28, 0.24], "at": [1.2, 1.8]},
              {"parts": ["Nerve"], "to": [0.25, 0.2, 0.16], "at": [0.3, 1.0]}], pin=xyz(0.0, -0.03, -0.03), chart_t=2.4)

BURNS = item(
    "fmt-types-27", "burns", "Every degree of burn: the 4 depths",
    "Every degree of burn. You've almost definitely had the first one.", "EVERY DEGREE OF BURN",
    "Here's how deep each of the 4 goes.", "4 degrees of burn. Which one have you had?",
    [ty("first", "FIRST DEGREE", ["First degree", "top layer only"], "none",
        ["First degree. Only the top layer of skin.", "It's red and sore, like most sunburns.",
         "It usually heals in about a week."], BURN1),
     ty("second", "SECOND DEGREE", ["Second degree", "blisters"], "none",
        ["Second degree. Into the layer below, so the skin blisters.", "These are often the most painful."], BURN2),
     ty("third", "THIRD DEGREE", ["Third degree", "every skin layer"], "none",
        ["Third degree. Through every layer of skin.", "It can look white or charred.",
         "It may not hurt much, because the nerves there are burned."], BURN3),
     ty("fourth", "FOURTH DEGREE", ["Fourth degree", "fat, muscle, bone"], "none",
        ["Fourth degree. Past the skin,", "into the fat, the muscle, or even the bone."], BURN4)],
    ["first", "second", "third", "fourth"],
    ["Burned? Cool it under running water for 20 minutes.", "No ice, and no butter.",
     "A big burn, a deep one, or one on the face? Go to the ER.", "Which one have *you* had?"],
    "Send this to the friend who never wears sunscreen 🔥", "THE 4 DEGREES OF BURN",
    "First degree (superficial): only the epidermis; red, painful, no blisters; most sunburns; heals in about a week. "
    "Second degree (partial thickness): into the dermis, with blisters; superficial ones are often the most painful. "
    "Third degree (full thickness): through the whole dermis; the skin can look white, leathery or charred, and may "
    "feel numb because the nerve endings are destroyed. Fourth degree: through the skin into the fat, muscle or bone "
    "(Cleveland Clinic; StatPearls). First aid: hold the burn under cool running water for 20 minutes, and don't put "
    "creams, oils or butter on it (NHS); don't use ice (Cleveland Clinic). Get emergency care for large or deep burns, "
    "burns on the face, hands, feet or genitals, and chemical or electrical burns (NHS; Mayo Clinic). Not medical advice.",
    ["https://www.nhs.uk/conditions/burns-and-scalds/",
     "https://my.clevelandclinic.org/health/diseases/12063-burns",
     "https://www.ncbi.nlm.nih.gov/books/NBK430730/",
     "https://www.mayoclinic.org/first-aid/first-aid-burns/basics/art-20056649"],
    ["#burns", "#firstaid", "#skin", "#anatomy", "#sunburn"], "ambient-4",
    "Everyone has had a sunburn or touched a hot pan; the first-aid line (water, no ice, no butter) is the thing worth "
    "passing on. They send it to the friend who never wears sunscreen, or the one who puts butter on burns.",
    exp("F: a calm first-aid warning in the studio look (skin layers darkening, no gore)",
        ["fmt-types-01 (11 types of fracture: 1.1M, 34% watched)", "fmt-types-11 (types of back pain: a flop)"],
        "Depth you can see happening layer by layer, plus a first-aid line people pass on. If an action line drives "
        "sends, shares per reach beat the Types average (1.25%)."),
    credit="3D skin layers: made in Blender for Anatomy Ace")

# --- fmt-types-28: every muscle and tendon you can tear ----------------------------------------------------------------
HAM = old("top_common", "hamstring")
CALF = {"model": "hamstring", "parts": ["Femur.r", "Tibia.r", "Fibula.r", "Patella.r", "Calcaneus.r", "Talus.r",
                                         "Medial head of gastrocnemius muscle.r", "Lateral head of gastrocnemius muscle.r"],
        "orient": [0, 0, 200], "frame": [[-0.15, -0.02, 0.0], [-0.02, 0.11, 0.55]],
        "tears": [{"part": "Medial head of gastrocnemius muscle.r", "at": pt("Medial head of gastrocnemius muscle.r", [0.5, 0.6, 0.18]),
                   "normal": [0.1, 0, 1], "gap": 0.006, "delay": 0.1}],
        "lit": ["Medial head of gastrocnemius muscle.r"], "hurt": ["Medial head of gastrocnemius muscle.r"],
        "ghost": ["Lateral head of gastrocnemius muscle.r"],
        "pin": pt("Medial head of gastrocnemius muscle.r", [0.5, 1.0, 0.2]), "zoom": 0.55, "chart_t": 1.0}
ACHILLES = old("ankle", "achilles")
QUAD = {"model": "hamstring", "parts": ["Hip bone.r", "Femur.r", "Tibia.r", "Fibula.r", "Patella.r", "Rectus femoris muscle.r"],
        "orient": [0, 0, 15], "frame": [[-0.16, -0.07, 0.36], [-0.02, 0.09, 0.95]],
        "tears": [{"part": "Rectus femoris muscle.r", "at": pt("Rectus femoris muscle.r", [0.5, 0.3, 0.45]),
                   "normal": [0.1, -0.2, 1], "gap": 0.007, "delay": 0.1}],
        "lit": ["Rectus femoris muscle.r"], "hurt": ["Rectus femoris muscle.r"],
        "pin": pt("Rectus femoris muscle.r", [0.0, 0.0, 0.5]), "zoom": 0.55, "chart_t": 1.0}
CUFF = old("hurt_shoulder", "cuff")

MUSCLES = item(
    "fmt-types-28", "tear_muscle", "Every muscle and tendon you can tear: the 5 big ones",
    f"Every way you can {TEAR} a muscle or tendon. One feels like getting kicked.", "EVERY WAY YOU CAN TEAR A MUSCLE",
    "Here are the 5 big ones.", "5 muscles and tendons people tear. Which one have you had?",
    [ty("hamstring", "PULLED HAMSTRING", ["Hamstring", "sprinting"], "pop",
        [f"Pulled hamstring. Sprinting stretches the back of the thigh,", f"and the muscle {TEARS}.",
         "It's one of the most common sports injuries."], HAM),
     ty("calf", "CALF TEAR", ["Calf tear", "tennis leg"], "pop",
        [f"Calf {TEAR}. Push off hard, and the inner calf muscle {TEARS}.", "It's called tennis leg."], CALF),
     ty("achilles", "ACHILLES RUPTURE", ["Achilles", "like a kick"], "snap",
        ["Achilles rupture. The tendon at the back of the heel snaps.", "People say it feels like being kicked."], ACHILLES),
     ty("quad", "QUAD STRAIN", ["Quad strain", "kicking, sprinting"], "pop",
        [f"Quad strain. A hard kick or a sprint {TEARS}", "the muscle at the front of the thigh."], QUAD),
     ty("cuff", "ROTATOR CUFF", ["Rotator cuff", "wear over time"], "pop",
        [f"Rotator cuff {TEAR}. A tendon of the four muscles that steady the shoulder {TEARS},",
         "from a fall, or from wear over the years."], CUFF)],
    ["achilles", "hamstring", "calf", "cuff"],
    ["Which one have *you* had?"],
    "Send this to the friend who skips the warm-up 💪", "MUSCLES AND TENDONS YOU CAN TEAR",
    "Hamstring strain: a tear in the muscles at the back of the thigh, usually while sprinting; one of the most common "
    "sports injuries (AAOS OrthoInfo; StatPearls). Calf tear (tennis leg): a tear of the medial head of the gastrocnemius, the "
    "inner calf muscle, usually pushing off (StatPearls). Achilles rupture: the tendon at the back of the heel tears, "
    "often with a pop and a feeling of being kicked in the calf (Mayo Clinic). Quadriceps strain: a tear in the front "
    "thigh muscles, common in sprinting and kicking sports (OrthoInfo). Rotator cuff tear: a tear "
    "in one of the tendons of the four muscles that hold the ball of the shoulder in its socket, from a fall, or, most "
    "often, wear of the tendon with age, which repeated overhead use speeds up (OrthoInfo). Warming up before sport is "
    "recommended to help prevent muscle strains (OrthoInfo). Felt a pop, or can't put weight on it: get it checked.",
    ["https://www.orthoinfo.org/en/diseases--conditions/hamstring-muscle-injuries/",
     "https://www.ncbi.nlm.nih.gov/books/NBK534766/",
     "https://www.ncbi.nlm.nih.gov/books/NBK558936/",
     "https://www.mayoclinic.org/diseases-conditions/achilles-tendon-rupture/symptoms-causes/syc-20353234",
     "https://www.orthoinfo.org/en/diseases--conditions/rotator-cuff-tears/",
     "https://www.orthoinfo.org/en/diseases--conditions/muscle-strains-in-the-thigh/"],
    ["#sportsinjury", "#muscle", "#anatomy", "#physicaltherapy", "#gym"], "ambient-5",
    "Anyone who plays a sport or lifts; most have pulled something. They send it to the friend who skips the warm-up "
    "and comment the one they've had.",
    exp("A: title framing ('Every way you can tear a...') on muscle and tendon tears",
        ["fmt-types-22 (top 5 most common sports injuries)", "fmt-types-10 (every way you can hurt your ankle: 84K, 29%)"],
        "Tears happening on screen under the winners' framing. If it carries, it lands near 29% watched."))

# --- fmt-types-29: growth-plate fractures (Salter-Harris) -------------------------------------------------------------
# The end of the radius at the wrist, joint at the bottom (so "up" is the shaft). The bone is cut across twice to make
# the growth plate: a thin slice coloured as cartilage. Each type adds its own cuts and moves the broken piece.
FOREARM = old("common", "wrist")["parts"]  # the radius, ulna and the whole hand
HAND_BONES = [p for p in FOREARM if p not in ("Radius.r", "Ulna.r")]
RX, RY = -0.2735, -0.012  # the radius' end, roughly its centre (out/nov30/slices.json)
PLATE_Z, PLATE_H = 0.8745, 0.0032
TOP, BOT = PLATE_Z + PLATE_H / 2, PLATE_Z - PLATE_H / 2
UP = [0, 0, 1]
GROWTH = [{"near": xyz(RX, RY, PLATE_Z), "name": "Growth plate", "kind": "cartilage"}]


def plate_cuts(extra=(), pieces=(), delay=0.0, plate_group=None):
    planes = [{"at": xyz(RX, RY, TOP), "normal": UP}, {"at": xyz(RX, RY, BOT), "normal": UP, "only": xyz(RX, RY, 0.866)}]
    growth = copy.deepcopy(GROWTH)
    if plate_group is not None:  # the plate slips off with the end of the bone
        growth[0]["group"] = plate_group
    return [{"part": "Radius.r", "planes": planes + list(extra), "pieces": growth + list(pieces), "always": True, "delay": delay}]


def kid(cuts, moves, hurt=(), pin=None, chart_t=1.6, extra=None):
    """The growth plate stays cartilage blue; the piece that breaks away turns red as it moves."""
    s = {"model": "forearm", "parts": FOREARM, "orient": [0, 0, 70], "frame": [[-0.3, -0.045, 0.835], [-0.235, 0.05, 0.935]],
         "cuts": cuts, "moves": moves, "hurt": list(hurt),
         "pin": pin or xyz(RX - 0.012, RY, PLATE_Z), "focus": xyz(RX, RY, PLATE_Z - 0.004), "zoom": 0.6, "chart_t": chart_t}
    return s | (extra or {})


def slide(dx, dy, dz, deg=0.0, at=0.15):
    return [[0, 0, 0, 0], [at, 0, 0, 0], [at + 0.35, 0, deg, 0, dx, dy, dz], [4, 0, deg, 0, dx, dy, dz]]


def piece(x, z, name=None):
    p = {"near": xyz(x, RY, z), "group": 1}
    return p | ({"name": name} if name else {})


# the lateral (thumb-side, -x) piece of the end of the bone breaks away in types 3 and 4
SPLIT_X = [-1, 0, 0]
END = "Broken end"
SH1 = kid(plate_cuts(pieces=[piece(RX, 0.866, END)], plate_group=1),
          [{"parts": HAND_BONES, "pivot": xyz(RX, RY, PLATE_Z), "keys": slide(-0.014, 0, -0.004)}], hurt=(END,))
SH2 = kid(plate_cuts(extra=[{"at": xyz(RX - 0.008, RY, TOP + 0.004), "normal": [-0.75, 0, -0.66], "only": xyz(RX, RY, 0.9)}],
                     pieces=[piece(RX, 0.866, END), piece(RX - 0.013, TOP + 0.002, "Shaft corner")], plate_group=1),
          [{"parts": HAND_BONES, "pivot": xyz(RX, RY, PLATE_Z), "keys": slide(-0.015, 0, -0.004, 8)}], hurt=(END, "Shaft corner"))
SH3 = kid(plate_cuts(extra=[{"at": xyz(RX - 0.004, RY, 0.868), "normal": SPLIT_X, "only": xyz(RX, RY, 0.866)},
                            {"at": xyz(RX - 0.004, RY, PLATE_Z), "normal": SPLIT_X, "only": xyz(RX, RY, PLATE_Z)}],
                     pieces=[piece(RX - 0.012, 0.864, END), piece(RX - 0.012, PLATE_Z)]),
          [{"parts": [], "pivot": xyz(RX - 0.006, RY, PLATE_Z), "keys": slide(-0.011, 0, -0.008, -14)}], hurt=(END,))
SH4 = kid(plate_cuts(extra=[{"at": xyz(RX, RY, 0.896), "normal": UP, "only": xyz(RX, RY, 0.886)},
                            {"at": xyz(RX - 0.004, RY, 0.885), "normal": SPLIT_X, "only": xyz(RX, RY, 0.886)},
                            {"at": xyz(RX - 0.004, RY, 0.868), "normal": SPLIT_X, "only": xyz(RX, RY, 0.866)},
                            {"at": xyz(RX - 0.004, RY, PLATE_Z), "normal": SPLIT_X, "only": xyz(RX, RY, PLATE_Z)}],
                     pieces=[piece(RX - 0.013, 0.886, "Shaft piece"), piece(RX - 0.012, 0.864, END), piece(RX - 0.012, PLATE_Z)]),
          [{"parts": [], "pivot": xyz(RX - 0.006, RY, PLATE_Z), "keys": slide(-0.011, 0, -0.009, -12)}], hurt=(END, "Shaft piece"))
SH5 = kid(plate_cuts(pieces=[piece(RX, 0.866)]),
          [{"parts": HAND_BONES, "pivot": xyz(RX, RY, PLATE_Z),
            "keys": [[0, 0, 0, 0], [0.15, 0, 0, 0], [0.3, 0, 0, 0, 0, 0, 0.0024], [4, 0, 0, 0, 0, 0, 0.0024]]}],
          hurt=("Growth plate",), extra={"pulse": 1.1})

GROWTH_ITEM = item(
    "fmt-types-29", "growth_plate", "5 ways a kid's bone can break at the growth plate",
    "Kids have a weak spot in their bones that adults don't.", "KIDS HAVE A WEAK SPOT ADULTS DON'T",
    "It's the growth plate, where bones grow. It breaks 5 ways.",
    "5 types of growth plate fracture. Did you know about this weak spot?",
    [ty("type1", "TYPE 1", ["Type 1", "slipped"], "snap",
        ["Type 1.", "The break runs straight along the growth plate,", "and the end of the bone slips off."], SH1),
     ty("type2", "TYPE 2", ["Type 2", "above"], "snap",
        ["Type 2. Along the plate, then up through the shaft.", "It's the most common."], SH2),
     ty("type3", "TYPE 3", ["Type 3", "lower"], "snap",
        ["Type 3. Along the plate,", "then down through the end of the bone, into the joint."], SH3),
     ty("type4", "TYPE 4", ["Type 4", "through"], "snap",
        ["Type 4. Straight through the shaft,", "the plate, and the end of the bone."], SH4),
     ty("type5", "TYPE 5", ["Type 5", "rammed"], "thud",
        ["Type 5. The growth plate gets crushed.", "It's rare, but it can stop the bone from growing."], SH5)],
    ["type1", "type2", "type3", "type4"],
    ["Medical students remember them as SALTR:", "slipped, above, lower, through, rammed.",
     "Kid hurt near a joint, and it swells or won't stop hurting?", "See a doctor soon."],
    "Send this to the parent of a kid who plays sports 🧒", "GROWTH PLATE FRACTURES",
    "Growth plates (physes) are layers of cartilage near the ends of children's long bones where the bone grows; they "
    "are weaker than the bone and ligaments around them, so children's injuries near joints often break through them "
    "(AAOS OrthoInfo; StatPearls). The Salter-Harris types: 1, a break straight through the growth plate; 2, through the plate and "
    "up through the metaphysis (the shaft side), the most common type, about three quarters of cases; 3, through the "
    "plate and down through the epiphysis into the joint; 4, through the metaphysis, the plate and the epiphysis; 5, "
    "a crush injury of the plate, rare, with a high risk of stopping growth (OrthoInfo; StatPearls). Mnemonic SALTR: "
    "slipped, above, lower, through, rammed. A child with pain near a joint after an injury, or pain that doesn't go "
    "away, should be seen promptly; some of these breaks don't show on X-ray (OrthoInfo). The bone shown is an adult "
    "radius with the growth plate drawn in. Not medical advice.",
    ["https://www.orthoinfo.org/en/diseases--conditions/growth-plate-fractures/",
     "https://www.ncbi.nlm.nih.gov/books/NBK430688/",
     "https://radiopaedia.org/articles/salter-harris-classification"],
    ["#growthplate", "#pediatrics", "#fracture", "#premed", "#anatomy"], "ambient-3",
    "Parents of kids who play sports (the protective send) and nursing and pre-med students (the SALTR mnemonic, a "
    "save). They send it to a parent friend whose kid plays sports.",
    exp("G: a classification students save (numbered types and a mnemonic) plus a parent send",
        ["fmt-types-01 (11 types of fracture: 1.1M, 34% watched)", "fmt-types-08 (8 movement terms: 47K, 3% shares)"],
        "A textbook classification shown on a breaking bone, with a memory trick. If students save and parents send, "
        "saves and shares per reach beat the Types averages (2.18% and 1.25%)."))

# --- fmt-types-30: every joint you can dislocate ----------------------------------------------------------------------
SHOULDER = old("hurt_shoulder", "dislocation")
KNEECAP = old("hurt_knee", "dislocation")
F3_PIP = pt(F3[0], [0.5, 0.5, 0.0], snap=False)
FINGER = {"model": "hand", "parts": HAND, "orient": [0, 0, -100], "frame": HAND_FRAME,
          "moves": [{"parts": F3[1:], "pivot": F3_PIP, "axes": FINGER_AXES,
                     "keys": [[0, 0, 0, 0], [0.18, 0, 0, 0], [0.45, 40, 0, 0, 0, 0.002, 0.003], [3, 40, 0, 0, 0, 0.002, 0.003]]}],
          "lit": [F3[1]], "pin": pt(F3[1], [0.5, 1.0, 0.9]), "zoom": 0.34, "chart_t": 1.2}
ELBOW = {"model": "elbow", "parts": ["Humerus.r", "Ulna.r", "Radius.r"], "orient": [0, 0, -80],
         "frame": [[-0.27, -0.03, 0.96], [-0.17, 0.08, 1.24]],
         "moves": [{"parts": ["Ulna.r", "Radius.r"], "pivot": xyz(-0.225, 0.03, 1.095),
                    "keys": [[0, 0, 0, 0], [0.18, 0, 0, 0], [0.5, -12, 0, 0, 0, 0.026, 0.016], [3, -12, 0, 0, 0, 0.026, 0.016]]}],
         "lit": ["Ulna.r", "Radius.r"], "pin": xyz(-0.225, 0.055, 1.105), "zoom": 0.5, "chart_t": 1.2}
JAW = {"model": "head", "orient": [0, 0, -75], "frame": [[-0.08, -0.1, 1.48], [0.08, 0.11, 1.72]],
       "moves": [{"parts": ["Mandible"], "pivot": xyz(0.0, -0.004, 1.566),
                  "keys": [[0, 0, 0, 0], [0.15, 0, 0, 0], [0.5, 24, 0, 0, 0, -0.01, -0.006], [3, 24, 0, 0, 0, -0.01, -0.006]]}],
       "lit": ["Mandible"], "pin": xyz(-0.05, -0.006, 1.56), "zoom": 0.6, "chart_t": 1.2}
HIP = {"model": "hamstring", "parts": ["Hip bone.r", "Femur.r"], "orient": [0, 0, 70], "frame": [[-0.16, -0.08, 0.42], [0.02, 0.12, 1.03]],
       "moves": [{"parts": ["Femur.r"], "pivot": {"fit": "Femur.r", "at": [0.85, 0.5, 0.95], "r": 0.02},
                  "keys": [[0, 0, 0, 0], [0.15, 0, 0, 0], [0.5, -25, 0, 18, 0.004, 0.032, 0.018], [3, -25, 0, 18, 0.004, 0.032, 0.018]]}],
       "lit": ["Femur.r"], "pin": pt("Femur.r", [0.85, 0.5, 0.95]), "zoom": 0.5, "chart_t": 1.2}

DISLOCATE = item(
    "fmt-types-30", "dislocations", "Every joint you can dislocate: the 6 big ones",
    f"Every [joint](dʒˈɔɪnt) you can {DISLOCATE}. Shoulders go most.", "EVERY JOINT YOU CAN DISLOCATE",
    "Here are the 6 big ones.", "6 joints people dislocate. Which one have you had?",
    [ty("shoulder", "SHOULDER", ["Shoulder", "out the front"], "pop",
        ["Shoulder. The ball usually pops out the front of the socket."], SHOULDER),
     ty("kneecap", "KNEECAP", ["Kneecap", "to the outside"], "pop",
        ["Kneecap. It slips out of its groove,", "almost always toward the outside."], KNEECAP),
     ty("finger", "FINGER", ["Finger", "bent backward"], "pop",
        ["Finger. The middle knuckle gets bent backward, out of place."], FINGER),
     ty("elbow", "ELBOW", ["Elbow", "pushed behind"], "pop",
        ["Elbow. Fall on an outstretched hand,", "and the forearm bones get pushed behind the upper arm bone."], ELBOW),
     ty("jaw", "JAW", ["Jaw", "a huge yawn"], "pop",
        ["Jaw. A really big yawn can slide the jaw forward out of its joint,", "so the mouth won't close."], JAW),
     ty("hip", "HIP", ["Hip", "an emergency"], "pop",
        ["Hip. A healthy hip takes a huge force, like a car crash.", "It's an emergency."], HIP)],
    ["shoulder", "kneecap", "elbow", "jaw"],
    ["Never pop a joint back in yourself. Get it checked.", "Which one have *you* had?"],
    "Send this to the friend whose shoulder keeps popping out 💪", "JOINTS YOU CAN DISLOCATE",
    "Shoulder: the most commonly dislocated major joint; about 95% go out the front (anterior) (AAOS OrthoInfo; "
    "StatPearls). Kneecap: the patella slips out of its groove, almost always toward the outside (StatPearls). Finger: "
    "the middle knuckle (PIP joint) most often dislocates backward (dorsally) (AAFP). Elbow: most are posterior, "
    "the forearm bones pushed behind the humerus, after a fall on an outstretched hand (OrthoInfo; StatPearls). Jaw: the "
    "mandible's condyle slides forward out of the joint, often during a big yawn, and the mouth can't close "
    "(StatPearls). Hip: a dislocation of a healthy hip takes great force, most often a car crash, and is a medical "
    "emergency (OrthoInfo). Don't try to put a joint back in yourself; get medical help (NHS). Not medical advice.",
    ["https://www.orthoinfo.org/en/diseases--conditions/dislocated-shoulder/",
     "https://www.orthoinfo.org/en/diseases--conditions/unstable-kneecap/",
     "https://www.orthoinfo.org/en/diseases--conditions/elbow-dislocation/",
     "https://www.orthoinfo.org/en/diseases--conditions/hip-dislocation/",
     "https://www.ncbi.nlm.nih.gov/books/NBK549809/",
     "https://www.nhs.uk/conditions/dislocated-shoulder/",
     "https://www.ncbi.nlm.nih.gov/books/NBK557862/",
     "https://www.ncbi.nlm.nih.gov/books/NBK538288/",
     "https://www.ncbi.nlm.nih.gov/books/NBK470574/",
     "https://www.aafp.org/pubs/afp/issues/2012/0415/p805.html"],
    ["#dislocation", "#sportsinjury", "#anatomy", "#shoulder", "#orthopedics"], "ambient-2",
    "Anyone who plays a contact sport, or knows the friend whose shoulder keeps popping out. They comment the one "
    "they've had, and send it to that friend.",
    exp("A: title framing ('Every joint you can ...') with joints visibly popping out",
        ["fmt-types-18 (every way you can hurt your shoulder)", "fmt-types-10 (every way you can hurt your ankle: 84K, 29%)"],
        "Six joints visibly coming apart under the winners' framing. If it carries, it lands near 29% watched."))

ITEMS = [FIX, SPINE, HANDS, TEETH, BURNS, MUSCLES, GROWTH_ITEM, DISLOCATE]

if __name__ == "__main__":
    for file, q in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {q['id']} {q['title']}")
