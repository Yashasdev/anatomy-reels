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
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study_b_bank import CHAMBERS, HEART, PH, PV, flow, study, two  # noqa: E402
from writer_bank import BANK, ty  # noqa: E402

PH.update({29: "twˈɛnti nˈaɪn", 30: "θˈɜːɾi", 31: "θˈɜːɾi wˈʌn"})
RA, RV, LA, LV = CHAMBERS
AO, ARCH, TRUNK = "Ascending aorta", "Aortic arch", "Pulmonary trunk"
LPA, RPA = "Left pulmonary artery", "Right pulmonary artery"
SVC, IVC = "Superior vena cava", "Inferior vena cava (thoracic part)"
VESSELS = {AO: "aorta", ARCH: "aorta", TRUNK: "vein", LPA: "vein", RPA: "vein", SVC: "vein", IVC: "vein"}
FRAME = [[-0.05, -0.085, 1.17], [0.085, 0.04, 1.40]]  # fmt-types-65's framing of the whole heart
BLUE, RED, CREAM, GOLD = [120, 170, 255], [255, 120, 110], [240, 228, 205], [1.0, 0.78, 0.22]

# valve sites and chamber middles (body coordinates: x toward the patient's left, -y front, z up)
TRI, MIT, PULV, AORV = [-0.0076, -0.039, 1.285], [0.037, -0.0105, 1.302], [0.028, -0.051, 1.327], [0.013, -0.026, 1.314]
RA_C, RV_C, LA_C, LV_C = [-0.018, -0.02, 1.298], [0.017, -0.057, 1.272], [0.015, 0.012, 1.305], [0.052, -0.024, 1.278]
SVC_PTS = [[-0.0144, -0.023, 1.3742], [-0.0166, -0.0178, 1.3408], [-0.017, -0.02, 1.312], RA_C]
IVC_PTS = [[-0.0095, -0.0145, 1.1721], [-0.0102, -0.009, 1.2217], [-0.0146, -0.0218, 1.2627], [-0.017, -0.02, 1.283]]
RA_RV = [[-0.017, -0.02, 1.312], RA_C, TRI, RV_C, [0.022, -0.053, 1.252]]
RV_PA = [[0.02, -0.055, 1.258], [0.019, -0.058, 1.29], PULV, [0.026, -0.042, 1.348], [0.024, -0.02, 1.352],
         [0.0339, 0.0043, 1.3466], [0.06, 0.016, 1.31], [0.0862, 0.028, 1.2687]]
RPA_PTS = [[0.024, -0.02, 1.352], [0.0098, -0.0014, 1.341], [-0.012, 0.003, 1.336], [-0.0335, 0.007, 1.3309]]
LA_LV = [[0.012, 0.016, 1.3], LA_C, MIT, LV_C, [0.052, -0.026, 1.252]]
LV_AO = [[0.052, -0.026, 1.256], [0.045, -0.023, 1.292], [0.03, -0.024, 1.306], AORV, [0.012, -0.025, 1.338],
         [0.0058, -0.0286, 1.3602], [0.009, -0.012, 1.382], [0.014, 0.012, 1.384], [0.0193, 0.0333, 1.3604]]
PV_IN = {n: p + [LA_C] for n, p in PV.items()}  # each drawn pulmonary vein, on into the left atrium


def on(parts, start=0, level=1.4, until=None):
    """A warm glow on these parts from `start` (a time: seconds or "L2"), dimming again at `until`."""
    t = start if isinstance(start, str) else float(start)
    plus = (lambda x, d: f"{x}+{d}") if isinstance(t, str) else (lambda x, d: round(x + d, 2))
    keys = [[t, 0.0], [plus(t, 0.5), level]]
    if until:
        keys += [[until, level], [f"{until}+0.5", 0.25]]
    return {"parts": list(parts), "color": GOLD, "keys": keys}


def slide(a, b):
    """The label's pin rides an empty move: at `a`, then (on the pair's second line) at `b`."""
    return {"moves": [{"parts": [], "pivot": {"xyz": a}, "keys": [[0, 0, 0, 0]],
                       "keys2": [[0, 0, 0, 0], [0.45, 0, 0, 0] + [round(q - p, 4) for p, q in zip(a, b)]]}],
            "pin": {"xyz": a, "group": 1}}


def dot(name, at, r=0.0045):
    return {"name": name, "at": {"xyz": at}, "size": [r] * 3, "kind": "disc"}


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


def poor(name, pts, n=22, v=0.03, size=0.0021, **kw):
    """Oxygen-poor blood: blue cells (the emission kept low, so they read blue, not white)."""
    return flow(name, pts, n, v, size=size, kind="air", spread=0.0025, strength=0.85, **kw)


def rich(name, pts, n=22, v=0.03, size=0.0021, **kw):
    """Oxygen-rich blood: red cells."""
    return flow(name, pts, n, v, size=size, spread=0.0025, strength=1.2, **kw)


def note(text, when, pins, place, color=CREAM):
    return {"text": text, "when": list(when), "pins": pins, "place": list(place), "color": color}


CAVA = heart((0, 0, 28), [on([SVC, IVC], 0, until="L2"), on([RA], "L2")],
             [poor("SVC flow", SVC_PTS, 16, 0.025), poor("IVC flow", IVC_PTS, 26, 0.03)],
             [note("SUPERIOR\nVENA CAVA", [0.3, "L2"], [{"part": SVC, "at": [0.5, 0.0, 0.8]}], [290, 440], BLUE),
              note("INFERIOR\nVENA CAVA", [0.3, "L2"], [{"part": IVC, "at": [0.5, 0.0, 0.3]}], [680, 1160], BLUE),
              note("BLUE: OXYGEN-POOR BLOOD", ["L2+0.3", "END"], [{"part": RA, "at": [0.4, 0.0, 0.5]}], [510, 1180], BLUE)],
             zoom=0.9, focus=(-0.005, -0.03, 1.28), **slide([-0.0155, -0.03, 1.357], [-0.03, -0.045, 1.3]))
TRICUSPID = heart((0, 0, 18), [on([RA], 0, 0.5, until="L2"), on([RV], "L2")],
                  [poor("RA to RV", RA_RV, 26, 0.03)], dots=[dot("Tricuspid valve", TRI)], zoom=0.75,
                  focus=(0.0, -0.045, 1.282), **slide(TRI, [0.02, -0.075, 1.268]))
PULMONARY = heart((0, 0, -35), [on([RV], 0, 0.5, until="L2"), on([TRUNK, LPA, RPA], "L2")],
                  [poor("RV to lungs", RV_PA, 38, 0.035), poor("Right branch", RPA_PTS, 12, 0.03)],
                  [note("TO THE RIGHT LUNG", ["L2+0.4", "END"], [{"part": RPA, "at": [0.1, 0.5, 0.5]}], [360, 600], BLUE),
                   note("TO THE LEFT LUNG", ["L2+0.4", "END"], [{"part": LPA, "at": [0.9, 0.5, 0.3]}], [670, 1150], BLUE)],
                  dots=[dot("Pulmonary valve", PULV)], zoom=0.7, focus=(0.03, -0.03, 1.325),
                  frame=[[-0.05, -0.085, 1.22], [0.1, 0.05, 1.40]], **slide(PULV, [0.03, -0.03, 1.352]))


def yup(p):
    """Body coordinates to the older models' y-up ones (x, height, front)."""
    return [p[0], p[2], round(-p[1], 4)]


LOBES = ["Superior lobe of right lung", "Middle lobe of right lung", "Inferior lobe of right lung",
         "Superior lobe of left lung", "Inferior lobe of left lung"]
LUNG_IN_R = [[0.026, -0.042, 1.348], [0.0098, -0.0014, 1.341], [-0.0335, 0.007, 1.331], [-0.07, 0.0, 1.335], [-0.095, -0.01, 1.3]]
LUNG_OUT_R = [[-0.095, -0.01, 1.27], [-0.075, 0.02, 1.285], [-0.05, 0.04, 1.3], [-0.01, 0.03, 1.305]]
LUNG_IN_L = [[0.026, -0.042, 1.348], [0.034, 0.004, 1.347], [0.06, 0.028, 1.335], [0.09, 0.01, 1.33], [0.108, -0.01, 1.3]]
LUNG_OUT_L = [[0.108, -0.01, 1.27], [0.09, 0.02, 1.285], [0.075, 0.04, 1.3], [0.04, 0.03, 1.305]]
LUNGS = {
    "model": "lungs", "parts": LOBES, "orient": [90, 0, 0], "frame": [[-0.135, 1.16, -0.09], [0.135, 1.435, 0.105]],
    "smooth": LOBES,
    "organ": {"tissue": {p: "mucosa" for p in LOBES}, "alpha": {p: 0.42 for p in LOBES},
              "also": [{"model": "heart", "parts": CHAMBERS, "kind": "myocardium", "smooth": True}],
              "glow": [on(LOBES, 0.2, 0.5)],
              "flows": [poor("In right", [yup(p) for p in LUNG_IN_R], 18, 0.035, 0.003),
                        rich("Out right", [yup(p) for p in LUNG_OUT_R], 14, 0.035, 0.003),
                        poor("In left", [yup(p) for p in LUNG_IN_L], 18, 0.035, 0.003),
                        rich("Out left", [yup(p) for p in LUNG_OUT_L], 14, 0.035, 0.003)],
              "notes": [note("IN: OXYGEN-POOR", [0.4, "END"], [{"part": LOBES[0], "at": [0.6, 0.3, 1.0]}], [345, 560], BLUE),
                        note("OUT: OXYGEN-RICH", [1.2, "END"], [{"part": LOBES[4], "at": [0.4, 0.6, 0.6]}], [665, 1180], RED)]},
    "pin": {"part": "Superior lobe of right lung", "at": [0.4, 0.9, 1.0]}, "zoom": 0.85, "chart_t": "END-0.6"}

BACK = [[-0.06, -0.085, 1.22], [0.1, 0.05, 1.40]]  # fmt-types-65's view of the back of the heart
VEINS = heart((0, 0, 160), [on([LA], "L2")], [rich(f"{n} flow", p, 10, 0.02) for n, p in PV_IN.items()],
              [note("RED: OXYGEN-RICH BLOOD", [0.4, "L2"], [{"obj": "LPV sup"}, {"obj": "RPV sup"}], [540, 1180], RED)],
              vessels=[{"name": n, "pts": p, "r": [0.0045, 0.0045], "kind": "aorta", "alpha": 0.5} for n, p in PV.items()],
              parts=CHAMBERS + [TRUNK, LPA, RPA, ARCH], frame=BACK, focus=(0.02, 0.01, 1.31), zoom=0.8,
              **slide([0.075, 0.04, 1.322], [0.02, 0.03, 1.3]))
MITRAL = heart((0, 0, -75), [on([LA], 0, 0.5, until="L2"), on([LV], "L2")],
               [rich("LA to LV", LA_LV, 26, 0.03)], dots=[dot("Mitral valve", MIT)], zoom=0.75,
               focus=(0.035, -0.012, 1.29), **slide(MIT, [0.07, -0.03, 1.27]))
AORTIC = heart((0, 0, -28), [on([LV], 0, 0.5, until="L2"), on([AO, ARCH], "L2")],
               [rich("LV to aorta", LV_AO, 40, 0.04)],
               [note("OUT TO YOUR BODY", ["L2+0.5", "END"], [{"part": ARCH, "at": [0.5, 0.9, 0.6]}], [640, 470], RED)],
               dots=[dot("Aortic valve", AORV)], zoom=0.75, focus=(0.02, -0.025, 1.325),
               **slide(AORV, [0.008, -0.036, 1.352]))
ORDER = heart((0, 0, 0), [], [poor("RA to RV", RA_RV, 18, 0.03), poor("RV to lungs", RV_PA[:5], 16, 0.03),
                              rich("LA to LV", LA_LV, 18, 0.03), rich("LV to aorta", LV_AO, 26, 0.035)],
              [note("TRY: TRICUSPID", ["L1+1.0", "END"], [{"part": RA, "at": [0.65, 0.37, 0.39]}], [330, 1160], BLUE),
               note("PULLING: PULMONARY", ["L1+1.3", "END"], [{"part": TRUNK, "at": [0.51, 0.32, 0.08]}], [630, 560], BLUE),
               note("MY: MITRAL", ["L1+1.6", "END"], [{"part": LV, "at": [0.43, 0.7, 0.72]}], [730, 1160], RED),
               note("AORTA: AORTIC", ["L1+1.9", "END"], [{"part": AO, "at": [0.54, 0.46, 0.11]}], [340, 470], RED)],
              dots=[dot("Tricuspid valve", TRI), dot("Pulmonary valve", PULV), dot("Mitral valve", MIT),
                    dot("Aortic valve", AORV)], see=0.3, zoom=0.75, focus=(0.02, -0.03, 1.305),
              pin={"xyz": TRI})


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
        "pulmonary capillaries. Oxygen-rich blood returns through (8) the four pulmonary veins to (9) the left "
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
        hook_title=BLOOD_TITLE, grid_title=BLOOD_TITLE, line_gap=0.25, type_tail=0.12,
        question="Blood through the heart, in order. Which step did you forget?",
        outro=["Which step did *you* forget?",
               f"Save this for your exam, and follow for [#30](nˈʌmbɚ {PH[30]}).",
               "Send this to your study group before the heart exam."]),
]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
