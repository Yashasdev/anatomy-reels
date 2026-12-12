"""Writes two Dec 10 "value videos" of the "Never Mix Them Up Again" study series into banks/types/ (the value-video
push: a whole exam topic, shown changing on the 3D body, with the closing chart as the study sheet).

    python scripts/value_a_bank.py

fmt-types-84 (#29): blood through the heart, in order: the whole path in 8 parts. Model "heart_vessels" with see-through
chambers, so the blood cells show inside: each structure glows as the blood reaches it, and a stream of cells runs
along that stretch of the path (blue while the blood is oxygen-poor, red once it is oxygen-rich: the usual diagram
colours, said on screen). The lungs shot uses model "lungs" with the heart of model "heart" inside it (both are in
the atlas's older y-up coordinates: x, height, front).

The valve sites were measured on the meshes (Blender, Dec 10, under the studio lock) as the middle of where the two
chamber meshes meet: tricuspid (right atrium / right ventricle), mitral (left atrium / left ventricle), pulmonary
(right ventricle / pulmonary trunk), aortic (left ventricle / ascending aorta). The atlas's own valve leaflets
(model "heart") sit at the origin, not in place, and are incomplete (two of the tricuspid's three, one of the
mitral's two), so a glowing dot marks each valve instead.

fmt-types-85 (#30): tricuspid vs mitral, the 4 heart valves. The atlas's valve leaflets are incomplete and sit at the
origin, so the cusps are drawn (the "flaps" block of render/types_scene.py): three around each right-sided opening and
the pulmonary and aortic valves, two for the mitral, hinged on a ring at the valve sites measured above, with a
papillary muscle (a tapered tube from the chamber wall) and cords (thin tubes) to the free edges.
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study_b_bank import CHAMBERS, HEART, PH, study, two  # noqa: E402
from writer_bank import BANK, ty  # noqa: E402

PH.update({29: "twˈɛnti nˈaɪn", 30: "θˈɜːɾi", 31: "θˈɜːɾi wˈʌn"})
RA, RV, LA, LV = CHAMBERS
AO, ARCH, TRUNK = "Ascending aorta", "Aortic arch", "Pulmonary trunk"
LPA, RPA = "Left pulmonary artery", "Right pulmonary artery"
SVC, IVC = "Superior vena cava", "Inferior vena cava (thoracic part)"
VESSELS = {AO: "aorta", ARCH: "aorta", TRUNK: "vein", LPA: "vein", RPA: "vein", SVC: "vein", IVC: "vein"}
FRAME = [[-0.05, -0.085, 1.17], [0.085, 0.04, 1.40]]  # fmt-types-65's framing of the whole heart
BLUE, RED, CREAM, GOLD = [120, 170, 255], [255, 120, 110], [240, 228, 205], [1.0, 0.78, 0.22]
GOLD_NOTE = [255, 199, 56]  # GOLD for a note: note colours are 0-255 whole numbers (glow colours are 0-1)

# valve sites and chamber middles (body coordinates: x toward the patient's left, -y front, z up)
TRI, MIT, PULV, AORV = [-0.0076, -0.039, 1.285], [0.037, -0.0105, 1.302], [0.028, -0.051, 1.327], [0.013, -0.026, 1.314]
RA_C, RV_C, LA_C, LV_C = [-0.018, -0.02, 1.298], [0.017, -0.057, 1.272], [0.015, 0.012, 1.305], [0.052, -0.024, 1.278]
def on(parts, start=0, level=1.4, until=None):
    """A warm glow on these parts from `start` (a time: seconds or "L2"), dimming again at `until`."""
    t = start if isinstance(start, str) else float(start)
    plus = (lambda x, d: f"{x}+{d}") if isinstance(t, str) else (lambda x, d: round(x + d, 2))
    keys = [[t, 0.0], [plus(t, 0.5), level]]
    if until:
        keys += [[until, level], [f"{until}+0.5", 0.25]]
    return {"parts": list(parts), "color": GOLD, "keys": keys}


def heart(orient, glow, flows, notes=(), dots=(), see=0.38, zoom=0.8, focus=(0.02, -0.03, 1.29), frame=FRAME,
          vessels=(), parts=None, **extra):
    """The beating heart with see-through chambers (so the cells inside show) and its great vessels."""
    parts = parts or CHAMBERS + list(VESSELS)
    s = {"model": "heart_vessels", "parts": parts, "orient": list(orient), "frame": frame, "smooth": CHAMBERS,
         "organ": {"tissue": {**{c: "myocardium" for c in CHAMBERS}, **{v: k for v, k in VESSELS.items() if v in parts}},
                   "alpha": {**{c: see for c in CHAMBERS}, **{v: 0.45 for v in VESSELS if v in parts}},
                   "heart": HEART, "glow": list(glow), "flows": list(flows), "notes": list(notes)},
         "focus": {"xyz": list(focus)}, "zoom": zoom, "chart_t": "END-0.6", **extra}
    if vessels:
        s["organ"]["vessels"] = list(vessels)
    if dots:
        s["blobs"] = list(dots)
        s["lit"] = [d["name"] for d in dots]
    return s


def note(text, when, pins, place, color=CREAM):
    return {"text": text, "when": list(when), "pins": pins, "place": list(place), "color": color}


# --- fmt-types-84 v2 (Yashas, Dec 11: "more detailed and a little more vibrant... translucent to show the valves...
# highlighted when they're being talked about"): "scene": "heart" (render/heart_path_scene.py), the cut-open
# translucent heart of the heartbeat One Take v2 with real leaflets, blood running the whole loop. Each named
# structure lights up (everything else dims) on its line, with its label; names are the scene's PARTS, valves, "lungs".
VC, PA3 = ["superior vena cava", "inferior vena cava"], ["pulmonary trunk", "left pulmonary artery", "right pulmonary artery"]


def lit(what, when, color="gold"):
    return {"what": list(what), "when": list(when), "color": color}


def tag(text, when, pins, place, color=CREAM):
    return {"text": text, "when": list(when), "pins": list(pins), "place": list(place), "color": color}


def show(views, lights, pin, place, notes=(), chart=None, **extra):
    return {"views": views, "lights": lights, "pin": pin, "place": place, "notes": list(notes),
            "chart": chart or {"view": "wide", "lights": [x for L in lights for x in L["what"]][:3]}, **extra}


CAVA = show([[0, "cava"], ["L2", "ra"]],
            [lit(VC, [0, "E1+0.1"]), lit(["right atrium"], ["L2", "END"])],
            [[0, "svc"], ["L2", "ra"]], [[620, 470], 1],
            [tag("SUPERIOR\nVENA CAVA", [0.35, "L2"], ["svc"], [770, 700], BLUE),
             tag("INFERIOR\nVENA CAVA", [0.35, "L2"], ["ivc"], [720, 1030], BLUE),
             tag("BLUE: OXYGEN-POOR BLOOD", ["L2+0.4", "END"], ["ra"], [540, 1080], BLUE)],
            {"view": "wide", "lights": VC + ["right atrium"]})
TRICUSPID = show([[0, "tricuspid"], ["L2", "rv"]],
                 [lit(["tricuspid valve"], [0, "E1+0.1"]), lit(["right ventricle"], ["L2", "END"])],
                 [[0, "tricuspid"], ["L2", "rv"]], [[600, 420], 1],
                 [tag("3 FLAPS (CUSPS)", ["L1@0.3", "E1+0.1"], ["tri1", "tri2", "tri3"], [560, 1080], CREAM),
                  tag("SEPTUM\nthe wall between the ventricles", ["L2@0.5", "END"], ["septum"], [560, 1050], CREAM)],
                 {"view": "wide", "lights": ["tricuspid valve", "right ventricle"]})
PULMONARY = show([[0, "pulmonary"], ["L2", "pt"]],
                 [lit(["pulmonary valve"], [0, "E1+0.1"]), lit(PA3, ["L2", "L3"]), lit(PA3, ["L3", "END"], "blue")],
                 [[0, "pulmonary"], ["L2", "pt"]], [[330, 470], -1],
                 [tag("LEFT\nPULMONARY ARTERY", ["L2@0.45", "L3"], ["lpa"], [790, 1030], CREAM),
                  tag("RIGHT\nPULMONARY ARTERY", ["L2@0.45", "L3"], ["rpa"], [290, 900], CREAM),
                  tag("ARTERIES, YET OXYGEN-POOR", ["L3+0.3", "L4"], ["lpa", "rpa"], [500, 1080], BLUE),
                  tag("ARTERY = AWAY FROM THE HEART", ["L4", "END"], ["lpa", "rpa"], [500, 1080], CREAM)],
                 {"view": "wide", "lights": ["pulmonary valve"] + PA3})
LUNGS = show([[0, "lungs"]], [lit(["lungs"], [0.1, "END"])], [[0, "lung_r"]], [[330, 430], -1],
             [tag("IN: OXYGEN-POOR", [0.4, "END"], ["rpa", "lpa"], [500, 600], BLUE),
              tag("OUT: OXYGEN-RICH", [1.0, "END"], ["pv1", "pv2"], [620, 1080], RED)],
             {"view": "lungs", "lights": ["lungs"]}, lungs=True)
VEINS = show([[0, "pvs"], ["L2", "la"]],
             [lit(["pulmonary veins"], [0, "E1+0.1"]), lit(["left atrium"], ["L2", "END"])],
             [[0, "pv1"], ["L2", "la"]], [[330, 430], -1],
             [tag("RED: OXYGEN-RICH BLOOD", [0.4, "L2"], ["pv1", "pv2"], [520, 1080], RED),
              tag("4 PULMONARY VEINS", ["L2@0.45", "END"], ["pv1", "pv2", "pv3", "pv4"], [520, 1080], RED)],
             {"view": "wide", "lights": ["pulmonary veins", "left atrium"]})
MITRAL = show([[0, "mitral"], ["L2", "lv"]],
              [lit(["mitral valve"], [0, "E1+0.1"]), lit(["left ventricle"], ["L2", "END"])],
              [[0, "mitral"], ["L2", "lv"]], [[330, 420], -1],
              [tag("2 FLAPS (CUSPS)", ["L1@0.3", "E1+0.1"], ["mit1", "mit2"], [520, 1080], CREAM),
               tag("THICKEST WALL", ["L2@0.45", "END"], ["lv_wall"], [700, 1060], CREAM)],
              {"view": "wide", "lights": ["mitral valve", "left ventricle"]})
AORTIC = show([[0, "aortic"], ["L2", "aorta"]],
              [lit(["aortic valve"], [0, "E1+0.1"]), lit(["aorta"], ["L2", "END"])],
              [[0, "aortic"], ["L2", "aorta"]], [[330, 430], -1],
              [tag("OUT TO YOUR WHOLE BODY", ["L2@0.5", "END"], ["arch"], [560, 1080], RED)],
              {"view": "wide", "lights": ["aortic valve", "aorta"]})
WORDS = [0.0, 0.27, 0.55, 0.75]  # where "Tricuspid, pulmonary, mitral, aortic" start in its line (share of it)
ORDER = show([[0, "valves"]],
             [lit([v + " valve"], [f"L2@{w}", "END"]) for v, w in zip(("tricuspid", "pulmonary", "mitral", "aortic"), WORDS)],
             [[0, "tricuspid"]] + [[f"L2@{w}", v] for v, w in zip(("tricuspid", "pulmonary", "mitral", "aortic"), WORDS)],
             [[600, 400], 1],
             [tag("T: TRICUSPID", [f"L2@{WORDS[0]}", "END"], ["tricuspid"], [250, 1000], BLUE),
              tag("P: PULMONARY", [f"L2@{WORDS[1]}", "END"], ["pulmonary"], [760, 600], BLUE),
              tag("M: MITRAL", [f"L2@{WORDS[2]}", "END"], ["mitral"], [760, 1000], RED),
              tag("A: AORTIC", [f"L2@{WORDS[3]}", "END"], ["aortic"], [260, 600], RED)],
             {"view": "valves", "lights": ["tricuspid valve", "pulmonary valve", "mitral valve", "aortic valve"]})



def value(item, **over):
    """A value video (Dec 10): the queue renders and posts these first. `over` replaces fields of study()'s dict."""
    file, q = item
    return file, {**q, "goal": "study", "value": True, **over}


BLOOD_TITLE = "BLOOD THROUGH THE HEART"
ITEMS = [
    value(study(
        "fmt-types-84", "blood_path", 29, "Blood", "Heart",
        "Blood through the heart, in order. You'll never mix it up again.",
        "Blood through the heart, in order: 8 things you'll never mix up again",
        "The whole path, plus a valve trick: 8 parts.", [
            two(ty("cava", "VENA CAVA", ["Venae cavae", "→ right atrium"], "none",
                   ["Vena cava. Two big veins bring oxygen-poor blood back.",
                    "Right atrium. Both veins empty here, on the patient's right."], CAVA), "RIGHT ATRIUM"),
            two(ty("tricuspid", "TRICUSPID VALVE", ["Tricuspid valve", "→ right ventricle"], "none",
                   ["Tricuspid valve. Three flaps. The first one-way door.",
                    "Right ventricle. This chamber pumps only to your lungs."], TRICUSPID), "RIGHT VENTRICLE"),
            two(ty("pulmonary", "PULMONARY VALVE", ["Pulmonary valve", "→ pulmonary arteries"], "none",
                   ["Pulmonary valve. Blood leaves the heart through it.",
                    "Pulmonary trunk. It splits into two pulmonary arteries.",
                    "Exam trap: these arteries carry oxygen-poor blood.",
                    "Artery just means away from the heart."], PULMONARY), "PULMONARY TRUNK"),
            ty("lungs", "LUNGS", ["Lungs", "CO2 out, oxygen in"], "none",
               ["Lungs. Blood trades carbon dioxide for oxygen."], LUNGS),
            two(ty("veins", "PULMONARY VEINS", ["Pulmonary veins", "→ left atrium"], "none",
                   ["Pulmonary veins. They bring oxygen-rich blood back.",
                    "Left atrium. All four veins empty into it."], VEINS), "LEFT ATRIUM"),
            two(ty("mitral", "MITRAL VALVE", ["Mitral valve", "→ left ventricle"], "none",
                   ["Mitral valve. Two flaps. Also called bicuspid.",
                    "Left ventricle. The thickest wall."], MITRAL), "LEFT VENTRICLE"),
            two(ty("aortic", "AORTIC VALVE", ["Aortic valve", "→ aorta → body"], "none",
                   ["Aortic valve. The last door out.",
                    "Aorta. The biggest artery, out to your whole body."], AORTIC), "AORTA"),
            ty("order", "VALVE ORDER", ["Valve order", "Try Pulling My Aorta"], "none",
               ["Valve order: Try Pulling My Aorta.",
                "Tricuspid, pulmonary, mitral, aortic."], ORDER),
        ], ["cava", "tricuspid", "pulmonary", "veins", "mitral", "aortic"], "Which step did you forget?",
        "The path of blood through the heart, in order: (1) the superior and inferior venae cavae return "
        "oxygen-poor (deoxygenated) blood from the body to (2) the right atrium; it passes through (3) the "
        "tricuspid (right atrioventricular) valve, which has three cusps, into (4) the right ventricle, which "
        "pumps it through (5) the pulmonary (semilunar) valve into the pulmonary trunk and (6) the left and right "
        "pulmonary arteries to (7) the lungs, where the blood gives up carbon dioxide and picks up oxygen in the "
        "pulmonary capillaries. Oxygen-rich blood returns through (8) the pulmonary veins (usually four) to (9) the left "
        "atrium, passes through (10) the mitral (bicuspid, left atrioventricular) valve, which has two cusps, into "
        "(11) the left ventricle, the chamber with the thickest wall, which pumps it through (12) the aortic "
        "(semilunar) valve into (13) the aorta, the largest artery, and out to the body (systemic circulation). "
        "Arteries carry blood away from the heart and veins carry it toward the heart, whatever its oxygen "
        "content: the pulmonary arteries carry oxygen-poor blood and the pulmonary veins oxygen-rich blood. The "
        "right side of the heart pumps to the lungs (pulmonary circuit) and the left side to the body (systemic "
        "circuit); left and right are the patient's. Mnemonic for the valves in the order blood passes them: 'Try "
        "Pulling My Aorta' (Tricuspid, Pulmonary, Mitral, Aortic). In the video, blue dots stand for oxygen-poor "
        "blood and red dots for oxygen-rich blood (the usual diagram colours; real blood is always red).",
        ["https://openstax.org/books/anatomy-and-physiology-2e/pages/19-1-heart-anatomy",
         "https://openstax.org/books/anatomy-and-physiology-2e/pages/20-1-structure-and-function-of-blood-vessels",
         "https://www.ncbi.nlm.nih.gov/books/NBK470256/",
         "https://www.nhlbi.nih.gov/health/heart/blood-flow",
         "https://teachmeanatomy.info/thorax/organs/heart/heart-valves/"],
        "lofi-2",
        "A&P, nursing, pre-med and EMT students before a cardiovascular exam: everyone has to recite the path of "
        "blood through the heart in order (the most-searched heart study topic). They send it to their study group "
        "before the heart exam (help: the whole path in order on one chart, the pulmonary artery trap and Try Pulling "
        "My Aorta for the valves), and the closing chart is a study sheet worth saving.",
        send="Send this to your study group before the heart exam 📚"),
        hook_title=BLOOD_TITLE, grid_title=BLOOD_TITLE, line_gap=0.25, type_tail=0.12, scene="heart",
        hook_beats=[0.29, 0.86, 1.79, 2.36, 3.29], credit="3D lungs: Z-Anatomy / BodyParts3D (CC BY-SA 4.0)",
        question="Blood through the heart, in order. Which step did you forget?",
        outro=["Which step did *you* forget?",
               f"Save this for your exam, and follow for [#30](nˈʌmbɚ {PH[30]}).",
               "Send this to your study group before the heart exam."]),
]

# --- fmt-types-85 v2 (Dec 12): tricuspid vs mitral, the 4 heart valves, on fmt-types-84 v2's cut-open translucent
# heart ("scene": "heart", render/heart_path_scene.py). Yashas's notes on the 84 review apply here too: more detailed,
# more vibrant, a visual hook, translucent so the valves show, and each valve lit up while it's named (everything else
# dims). The real leaflets open and shut with the beat; the chordae and the papillary muscles light up on their line
# ("papillary": true gives the muscles a part of their own). The hook flashes the four valves in turn on the beating
# heart, with a heartbeat under it. v1's line "Pulmonary on the right, aortic on the left" read as a place on screen,
# where the pulmonary valve actually sits to the LEFT of the aortic valve, so it now says which ventricle each guards.
PH.update({7: "sˈɛvən"})
FOUR = ["tricuspid valve", "pulmonary valve", "mitral valve", "aortic valve"]
AVV, SLV = ["tricuspid valve", "mitral valve"], ["pulmonary valve", "aortic valve"]

AV_SHOW = show([[0, "valves"]], [lit(AVV, [0, "END"])], [[0, "tricuspid"]], [[330, 430], -1],
               [tag("ATRIUM", [0.3, "END"], ["ra", "la"], [540, 560], CREAM),
                tag("VENTRICLE", [0.3, "END"], ["rv", "lv"], [540, 1060], CREAM),
                tag("AV VALVE", [0.9, "END"], ["tricuspid", "mitral"], [300, 820], GOLD_NOTE)],
               {"view": "valves", "lights": AVV})
TRI_SHOW = show([[0, "tricuspid"], ["L2", "valves"]],
                [lit(["tricuspid valve"], [0, "END"]), lit(["mitral valve"], ["L2@0.75", "END"])],
                [[0, "tricuspid"]], [[620, 430], 1],
                [tag("3 FLAPS (CUSPS)", ["L1@0.35", "L2"], ["tri1", "tri2", "tri3"], [540, 1060], CREAM),
                 tag("1ST: TRICUSPID", ["L2@0.55", "END"], ["tricuspid"], [300, 1000], GOLD_NOTE),
                 tag("2ND: BICUSPID", ["L2@0.8", "END"], ["mitral"], [740, 640], GOLD_NOTE)],
                {"view": "tricuspid", "lights": ["tricuspid valve"]})
MIT_SHOW = show([[0, "mitral"]], [lit(["mitral valve"], [0, "END"])], [[0, "mitral"]], [[330, 430], -1],
                [tag("2 FLAPS (CUSPS)", ["L1@0.3", "L2"], ["mit1", "mit2"], [540, 1060], CREAM),
                 tag("MITER: A BISHOP'S HAT", ["L2@0.3", "END"], ["mit1", "mit2"], [540, 1060], GOLD_NOTE)],
                {"view": "mitral", "lights": ["mitral valve"]})
STRINGS_SHOW = show([[0, "strings"]],
                    [lit(["chordae"], [0, "END"]), lit(["papillary muscles"], ["L2", "END"])],
                    [[0, "cords_r"], ["L2", "pap_r"]], [[330, 430], -1],
                    [tag("CHORDAE TENDINEAE", [0.3, "L2"], ["cords_r", "cords_l"], [540, 1060], CREAM),
                     tag("PAPILLARY MUSCLES", ["L2@0.2", "END"], ["pap_r", "pap_l"], [540, 1060], GOLD_NOTE)],
                    {"view": "strings", "lights": ["chordae", "papillary muscles"]})
SEMI_SHOW = show([[0, "semilunar"]],
                 [lit(SLV, [0, "L2"]), lit(["pulmonary valve"], ["L2", "L2@0.5"]), lit(["aortic valve"], ["L2@0.5", "L3"]),
                  lit(SLV, ["L3", "END"])],
                 [[0, "pulmonary"], ["L2@0.5", "aortic"]], [[620, 430], 1],
                 [tag("3 HALF-MOON CUSPS", ["L1@0.35", "L2"], ["aov1", "aov2", "aov3"], [540, 1060], CREAM),
                  tag("PULMONARY: RIGHT VENTRICLE", ["L2", "END"], ["pulmonary"], [520, 600], BLUE),
                  tag("AORTIC: LEFT VENTRICLE", ["L2@0.5", "L3"], ["aortic"], [520, 1060], RED),
                  tag("NO CHORDAE", ["L3", "END"], ["aortic"], [520, 1060], CREAM)],
                 {"view": "semilunar", "lights": SLV})
LUBDUB_SHOW = show([[0, "valves"]], [lit(AVV, [0, "E1"]), lit(SLV, ["L2", "END"])],
                   [[0, "tricuspid"], ["L2", "aortic"]], [[330, 430], -1],
                   [tag("LUB = AV VALVES CLOSE", [0.4, "E1"], ["tricuspid", "mitral"], [540, 1060], GOLD_NOTE),
                    tag("DUB = SEMILUNAR CLOSE", ["L2+0.2", "END"], ["pulmonary", "aortic"], [540, 1060], GOLD_NOTE)],
                   {"view": "valves", "lights": FOUR})
TRAP_SHOW = show([[0, "valves"]], [lit(FOUR, [0, "END"])], [[0, "mitral"]], [[620, 430], 1],
                 [tag("SOUNDS = VALVES CLOSING", [0.4, "END"], ["tricuspid", "mitral", "pulmonary", "aortic"],
                      [540, 1060], GOLD_NOTE)],
                 {"view": "valves", "lights": FOUR})

VALVE_ITEM = value(study(
    "fmt-types-85", "heart_valves", 30, "Tricuspid", "Mitral",
    "Tricuspid versus mitral. You'll never mix them up again.",
    "Tricuspid vs mitral: the 4 heart valves in 7 parts you'll never mix up again",
    "4 valves and 2 heart sounds, in 7 parts.", [
        ty("av", "ATRIOVENTRICULAR", ["AV valves", "atrium → ventricle"], "none",
           ["Atrioventricular valves. One door between each atrium and its ventricle."], AV_SHOW),
        ty("tricuspid", "TRICUSPID", ["Tricuspid", "right side · 3 flaps"], "none",
           ["Tricuspid. Right side, three flaps.",
            "Trick: try before you buy. Blood meets the tricuspid first, the bicuspid second."], TRI_SHOW),
        ty("mitral", "MITRAL (BICUSPID)", ["Mitral (bicuspid)", "left side · 2 flaps"], "none",
           ["Mitral. Left side, two flaps, so it's also called bicuspid.",
            "It's named after a bishop's hat, a miter."], MIT_SHOW),
        ty("strings", "CHORDAE", ["Heart strings", "cords + muscles"], "none",
           ["Chordae tendineae. Thin cords, the heart strings.",
            "Papillary muscles pull them tight, so the flaps can't flip backward."], STRINGS_SHOW),
        ty("semilunar", "SEMILUNAR VALVES", ["Semilunar", "exits: R pulm · L aortic"], "none",
           ["Semilunar valves. Half-moon cups at the two exits.",
            "Pulmonary is the right ventricle's exit, aortic the left's.", "No cords here."], SEMI_SHOW),
        ty("lubdub", "LUB / DUB", ["Lub = AV close", "Dub = semilunar close"], "none",
           ["Lub, the first heart sound, is the two [AV](ˌeɪvˈiː) valves closing.",
            "Dub, the second, is the two semilunar valves closing."], LUBDUB_SHOW),
        ty("trap", "EXAM TRAP", ["Exam trap", "sounds = closing"], "none",
           ["Exam trap: heart sounds come from valves closing, not opening."], TRAP_SHOW),
    ], ["av", "tricuspid", "mitral", "strings", "semilunar", "lubdub"], "Which valve did you mix up?",
    "The four heart valves. The two atrioventricular (AV) valves lie between each atrium and its ventricle: the "
    "tricuspid (right AV) valve has three cusps and the mitral (bicuspid, left AV) valve has two. Mnemonic: blood "
    "meets the tricuspid before the bicuspid ('you try before you buy'). Chordae tendineae are thin cords that "
    "attach the cusps of the AV valves to the papillary muscles, which contract to keep the cusps from everting "
    "(flipping back) into the atrium. The two semilunar valves guard the exits: the pulmonary valve (right "
    "ventricle to pulmonary trunk) and the aortic valve (left ventricle to aorta); each has three half-moon "
    "cusps and no chordae tendineae. The first heart sound (S1, 'lub') is the closing of the AV valves and the "
    "second (S2, 'dub') is the closing of the semilunar valves. Heart sounds come from valves closing, not "
    "opening. Mitral = 'miter' (a bishop's hat, with two points). The 3D heart is a drawn, cut-open model with its "
    "front wall see-through; the valves open and shut with each beat.",
    ["https://openstax.org/books/anatomy-and-physiology-2e/pages/19-1-heart-anatomy",
     "https://openstax.org/books/anatomy-and-physiology-2e/pages/19-2-cardiac-muscle-and-electrical-activity",
     "https://www.ncbi.nlm.nih.gov/books/NBK470256/",
     "https://teachmeanatomy.info/thorax/organs/heart/heart-valves/"],
    "lofi-2",
    "Nursing, A&P and pre-med students before the heart exam, who mix up the tricuspid and the mitral (which side, "
    "how many flaps) and what makes the lub and dub. They send it to the classmate who mixes the valves up (help: "
    "side and flap count for all four valves on one chart, the try-before-you-buy trick and the lub/dub rule); "
    "the closing chart is a study sheet.",
    send="Send this to the classmate who mixes up the valves \U0001F4DA"),
    hook_title="TRICUSPID VS MITRAL", grid_title="TRICUSPID VS MITRAL", line_gap=0.25, type_tail=0.12, scene="heart",
    hook_beats=[0.29, 0.86, 1.79, 2.36, 3.29], credit="3D heart: made in Blender for Anatomy Ace",
    hook_lights=[["tricuspid valve"], ["mitral valve"], ["pulmonary valve"], ["aortic valve"], FOUR],
    hook_views=["wide", "valves"],
    papillary=True, valve_glow=1.2, caption_clear=True,
    question="Tricuspid versus mitral. Which valve did you mix up?",
    outro=["Which valve did *you* mix up?",
           f"Save this for your exam, and follow for [#31](nˈʌmbɚ {PH[31]}).",
           "Send this to the classmate who mixes up the valves."])
ITEMS.append(VALVE_ITEM)

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
