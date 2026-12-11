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
GOLD_NOTE = [255, 199, 56]  # GOLD for a note: note colours are 0-255 whole numbers (glow colours are 0-1)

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

# --- fmt-types-85: tricuspid vs mitral, the 4 heart valves --------------------------------------------------------
PH.update({7: "sˈɛvən"})
FIRST = {  # body coordinates: where each valve's opening is, the way blood goes through it, and its size
    "Tricuspid": dict(at=TRI, to=RV_C, r=0.013, n=3, phase=30),
    "Mitral": dict(at=MIT, to=LV_C, r=0.011, n=2, phase=20),
    "Pulmonary": dict(at=PULV, to=[0.026, -0.042, 1.348], r=0.0085, n=3, length=1.0, phase=0),
    "Aortic": dict(at=AORV, to=[0.012, -0.025, 1.338], r=0.0085, n=3, length=1.0, phase=60),
}


def _unit(v):
    d = math.sqrt(sum(x * x for x in v))
    return [x / d for x in v]


def _add(*vs):
    return [sum(c) for c in zip(*vs)]


def _mul(v, k):
    return [x * k for x in v]


def flaps(name, open_keys, **kw):
    """The cusps of one valve (the "flaps" block); `open_keys` [[t, f]]: 1 lying back, 0 shut."""
    v = dict(FIRST[name])
    return {"name": name, "at": v["at"], "axis": _unit([b - a for a, b in zip(v["at"], v.pop("to"))]),
            "open": open_keys, **v, **kw}


def cords(name, n_muscles, names, far=0.027, spread=0.0085, reach=0.0125, base_extra=0.011, phase=60):
    """Papillary muscles (a tapered tube from the chamber wall) with cords to the free edges of the shut cusps:
    returns the vessels block entries and the names of the muscles and of the cords."""
    v = dict(FIRST[name])
    ax = _unit([b - a for a, b in zip(v["at"], v["to"])])
    e1 = _unit([ax[1], -ax[0], 0.0])
    e2 = _unit([ax[1] * e1[2] - ax[2] * e1[1], ax[2] * e1[0] - ax[0] * e1[2], ax[0] * e1[1] - ax[1] * e1[0]])
    R, n = v["r"], v["n"]
    tip_c = _add(v["at"], _mul(ax, R * 1.35 * math.cos(math.asin(0.97 / 1.35))))  # where the shut cusps meet

    def ring(deg, k):
        a = math.radians(deg)
        return _add(_mul(e1, k * math.cos(a)), _mul(e2, k * math.sin(a)))

    out, muscles, cds = [], [], []
    for i in range(n_muscles):
        deg = phase + 360 * i / n_muscles
        tip = _add(v["at"], _mul(ax, far), ring(deg, spread))
        base = _add(v["at"], _mul(ax, far + base_extra), ring(deg, spread * 1.7))
        mn = names[i]
        out.append({"name": mn, "pts": [base, tip], "r": [0.0034, 0.0017], "kind": "papillary"})
        muscles.append(mn)
        for j in range(2):  # cords to the free edges of the two cusps either side
            deg2 = v.get("phase", 0) + 360 * ((i + j) % n) / n if n_muscles == n else deg + (-1 if j == 0 else 1) * 45
            edge = _add(tip_c, ring(deg2, reach * 0.35))
            cn = f"{mn} cord {j}"
            out.append({"name": cn, "pts": [tip, edge], "r": [0.0005, 0.0004], "kind": "cord"})
            cds.append(cn)
    return out, muscles, cds


def valves(parts, flap_list, glow, notes=(), cord_blocks=(), see=0.22, zoom=1.0, focus=(0.02, -0.03, 1.29), orient=(0, 0, 0),
           frame=FRAME, flows=(), **extra):
    """A heart with see-through walls and the drawn valves inside (no beat: the cusps are drawn on the heart's own spot)."""
    s = heart(orient, glow, list(flows), notes, see=see, zoom=zoom, focus=focus, frame=frame, parts=parts,
              smooth=[p for p in parts if p in CHAMBERS], **extra)
    s.setdefault("pin", {"xyz": list(focus)})
    s["organ"]["flaps"] = list(flap_list)
    s["organ"].pop("heart", None)
    if cord_blocks:
        s["organ"]["vessels"] = [x for blk in cord_blocks for x in blk]
    return s


def lit_flaps(name, n, start, gap=0.7, level=1.5, until=None):
    """A glow on each cusp of the valve in turn."""
    return [on([f"{name} flap {i}"], round(start + gap * i, 2) if not isinstance(start, str) else f"{start}+{gap * i:.1f}",
               level, until) for i in range(n)]


TRI_OFF = [[0, 0.0], [0.01, 0.0]]  # shut from the first frame
SHUT = [[0, 0.0]]
CH_R = ["Right atrium", "Right ventricle"]
CH_L = ["Left atrium", "Left ventricle"]
AV_SHOW = valves(CHAMBERS, [flaps("Tricuspid", [[0, 1.0], [1.2, 1.0], [1.8, 0.0]]),
                            flaps("Mitral", [[0, 1.0], [1.2, 1.0], [1.8, 0.0]])],
                 [on(["Tricuspid flap 0", "Tricuspid flap 1", "Tricuspid flap 2"], 1.0, 1.3),
                  on(["Mitral flap 0", "Mitral flap 1"], 1.0, 1.3)],
                 [note("ATRIUM", [0.2, "END"], [{"part": LA, "at": [0.5, 0.5, 0.9]}], [780, 560], CREAM),
                  note("VENTRICLE", [0.2, "END"], [{"part": LV, "at": [0.5, 0.5, 0.2]}], [740, 1160], CREAM),
                  note("AV VALVE", [2.0, "END"], [{"obj": "Tricuspid flap 0"}, {"obj": "Mitral flap 0"}], [270, 1160], GOLD_NOTE)],
                 zoom=0.6, orient=(0, 0, 0), focus=(0.02, -0.03, 1.29))
TRI_FLAPS = flaps("Tricuspid", SHUT)
TRI_SHOW = valves(CH_R, [TRI_FLAPS], lit_flaps("Tricuspid", 3, 0.3, 0.55),
                  [note("TRICUSPID: 3 FLAPS", [0.3, "L2"], [{"obj": "Tricuspid flap 0"}], [560, 1160], CREAM),
                   note("TRY BEFORE YOU BUY", ["L2", "END"], [{"obj": "Tricuspid flap 1"}], [560, 1160], GOLD_NOTE)],
                  zoom=0.5, focus=(0.0, -0.045, 1.282), orient=(0, 0, -54))
MIT_FLAPS = flaps("Mitral", SHUT)
MIT_SHOW = valves(CH_L, [MIT_FLAPS], lit_flaps("Mitral", 2, 0.3, 0.6),
                  [note("MITRAL: 2 FLAPS", [0.3, "L2"], [{"obj": "Mitral flap 0"}], [560, 1160], CREAM),
                   note("A BISHOP'S MITER", ["L2", "END"], [{"obj": "Mitral flap 1"}], [560, 1160], GOLD_NOTE)],
                  zoom=0.5, focus=(0.035, -0.012, 1.29), orient=(0, 0, -75))
PM_R, PM_R_NAMES, PM_R_CORDS = cords("Tricuspid", 3, ["RV papillary 0", "RV papillary 1", "RV papillary 2"])
STRINGS = valves(CH_R, [TRI_FLAPS],
                 [on(PM_R_CORDS, 0.2, 1.4, until="L2"), on(PM_R_NAMES, "L2", 1.5)],
                 [note("CHORDAE TENDINEAE", [0.3, "L2"], [{"obj": PM_R_CORDS[0]}], [560, 1160], CREAM),
                  note("PAPILLARY MUSCLES", ["L2", "END"], [{"obj": PM_R_NAMES[0]}], [560, 1160], GOLD_NOTE)],
                 cord_blocks=[PM_R], zoom=0.45, focus=(0.0, -0.05, 1.27), orient=(0, 0, 18))
SEMI_FLAPS = [flaps("Pulmonary", [[0, 1.0], [0.5, 1.0], [1.1, 0.0]]), flaps("Aortic", [[0, 1.0], [1.5, 1.0], [2.1, 0.0]])]
SEMI = valves(CHAMBERS + [TRUNK, AO], SEMI_FLAPS,
              [on([f"Pulmonary flap {i}" for i in range(3)], 0.8, 1.3, until="L2"),
               on([f"Aortic flap {i}" for i in range(3)], "L2", 1.3)],
              [note("PULMONARY: RIGHT", [0.3, "L2"], [{"obj": "Pulmonary flap 0"}], [560, 1160], CREAM),
               note("AORTIC: LEFT", ["L2", "END"], [{"obj": "Aortic flap 0"}], [560, 1160], CREAM)],
              zoom=0.6, focus=(0.02, -0.035, 1.32), orient=(55, 0, 0))
LUBDUB = valves(CHAMBERS + [TRUNK, AO],
                [flaps("Tricuspid", [[0, 1.0], [0.7, 1.0], [1.2, 0.0]]), flaps("Mitral", [[0, 1.0], [0.7, 1.0], [1.2, 0.0]]),
                 flaps("Pulmonary", [[0, 1.0], ["L2+0.3", 1.0], ["L2+0.8", 0.0]]),
                 flaps("Aortic", [[0, 1.0], ["L2+0.3", 1.0], ["L2+0.8", 0.0]])],
                [on(["Tricuspid flap 0", "Tricuspid flap 1", "Tricuspid flap 2", "Mitral flap 0", "Mitral flap 1"], 0.7, 1.6,
                    until="L2"),
                 on([f"Pulmonary flap {i}" for i in range(3)] + [f"Aortic flap {i}" for i in range(3)], "L2", 1.6)],
                [note("LUB:\nAV VALVES CLOSE", [0.5, "L2"], [{"obj": "Tricuspid flap 0"}, {"obj": "Mitral flap 0"}], [560, 1160], GOLD_NOTE),
                 note("DUB:\nSEMILUNAR VALVES CLOSE", ["L2+0.3", "END"], [{"obj": "Pulmonary flap 0"}, {"obj": "Aortic flap 0"}],
                      [560, 1160], GOLD_NOTE)], zoom=0.6, focus=(0.02, -0.03, 1.3), orient=(0, 0, -20))
TRAP = valves(CHAMBERS + [TRUNK, AO],
              [flaps(n, [[0, 1.0], [0.6, 1.0], [1.0, 0.0]]) for n in FIRST],
              [on([f"{n} flap {i}" for n in FIRST for i in range(FIRST[n]["n"])], 0.8, 1.6)],
              [note("HEART SOUNDS =\nVALVES CLOSING", [0.5, "END"], [{"obj": "Tricuspid flap 0"}], [560, 1160], GOLD_NOTE)],
              zoom=0.6, focus=(0.02, -0.03, 1.3), orient=(0, 0, 15))

VALVE_ITEM = value(study(
    "fmt-types-85", "heart_valves", 30, "Tricuspid", "Mitral",
    "Tricuspid versus mitral. You'll never mix them up again.",
    "Tricuspid vs mitral: the 4 heart valves in 7 parts you'll never mix up again",
    "4 valves and 2 heart sounds, in 7 parts.", [
        ty("av", "ATRIOVENTRICULAR", ["AV valves", "atrium \u2192 ventricle"], "none",
           ["Atrioventricular valves. One door between each atrium and its ventricle."], AV_SHOW),
        ty("tricuspid", "TRICUSPID", ["Tricuspid", "right side \u00b7 3 flaps"], "none",
           ["Tricuspid. Right side, three flaps.",
            "Trick: try before you buy. Blood meets the tricuspid first, the bicuspid second."], TRI_SHOW),
        ty("mitral", "MITRAL (BICUSPID)", ["Mitral (bicuspid)", "left side \u00b7 2 flaps"], "none",
           ["Mitral. Left side, two flaps, so it's also called bicuspid.",
            "It's named after a bishop's hat, a miter."], MIT_SHOW),
        ty("strings", "CHORDAE", ["Heart strings", "cords + muscles"], "none",
           ["Chordae tendineae. Thin cords, the heart strings.",
            "Papillary muscles pull them tight, so the flaps can't flip backward."], STRINGS),
        ty("semilunar", "SEMILUNAR VALVES", ["Semilunar", "pulmonary R \u00b7 aortic L"], "none",
           ["Semilunar valves. Half-moon cups at the two exits.",
            "Pulmonary on the right, aortic on the left. No cords here."], SEMI),
        ty("lubdub", "LUB / DUB", ["Lub = AV close", "Dub = semilunar close"], "none",
           ["Lub, the first heart sound, is the two [AV](ˌeɪvˈiː) valves closing.",
            "Dub, the second, is the two semilunar valves closing."], LUBDUB),
        ty("trap", "EXAM TRAP", ["Exam trap", "sounds = closing"], "none",
           ["Exam trap: heart sounds come from valves closing, not opening."], TRAP),
    ], ["av", "tricuspid", "mitral", "strings", "semilunar", "lubdub"], "Which valve did you mix up?",
    "The four heart valves. The two atrioventricular (AV) valves lie between each atrium and its ventricle: the "
    "tricuspid (right AV) valve has three cusps and the mitral (bicuspid, left AV) valve has two. Mnemonic: blood "
    "meets the tricuspid before the bicuspid ('you try before you buy'). Chordae tendineae are thin cords that "
    "attach the cusps of the AV valves to the papillary muscles, which contract to keep the cusps from everting "
    "(flipping back) into the atrium. The two semilunar valves guard the exits: the pulmonary valve (right "
    "ventricle to pulmonary trunk) and the aortic valve (left ventricle to aorta); each has three half-moon "
    "cusps and no chordae tendineae. The first heart sound (S1, 'lub') is the closing of the AV valves and the "
    "second (S2, 'dub') is the closing of the semilunar valves. Heart sounds come from valves closing, not "
    "opening. Mitral = 'miter' (a bishop's hat, with two points). In the video the cusps and papillary "
    "muscles are drawn to show the idea; they are not scans.",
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
    hook_title="TRICUSPID VS MITRAL", grid_title="TRICUSPID VS MITRAL", line_gap=0.25, type_tail=0.12,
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
