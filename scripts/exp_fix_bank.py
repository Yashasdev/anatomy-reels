"""Writes the "This is how doctors fix it" test videos (Dec 16, 2026) into banks/types/: ONE procedure, start to finish,
in 3D (the format behind a 9.8M-view knee replacement animation and a 27M-view heart stent Short).
Edit this file and rerun it rather than the JSON.

    python scripts/exp_fix_bank.py

fmt-types-103: how doctors rebuild a torn ACL (banks/types/fix_acl.json), on the knee model: the torn ligament, a graft
taken from the tendon below the kneecap, two tunnels drilled, the graft pulled through, fixed at both ends, healing.
fmt-types-104: how orthopedic surgeons fix a broken thigh bone (banks/types/fix_femur.json), added after 103 shipped.

The procedure's metal and graft are the opt-in "props" block of render/types_scene.py (rods that slide into place,
plates). Dec 17 (Yashas's review fixes): the instruments and implants use the opt-in "surgery" block there (fluted drill
bits and a reamer that spin, threaded screws, tunnels and a graft that grow, props that back out, polished chrome and
titanium, a light sweep); it is in no other video's 3D cache key, so no earlier video's frames change. Each video ends
on ONE closing line with a 1.5 s end screen ("end_seconds", anatomy/types.py).
"""
import copy
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "banks" / "types"
CREDIT = "3D model: Z-Anatomy / BodyParts3D (CC BY-SA 4.0)"
EXPERIMENT = "how doctors fix it"


def old(file: str, name: str) -> dict:
    q = json.loads((BANK / f"{file}.json").read_text())[0]
    return copy.deepcopy(next(t["show"] for t in q["types"] if t["name"] == name))


def xyz(x, y, z, **kw):
    return {"xyz": [round(x, 4), round(y, 4), round(z, 4)], **kw}


def ty(name, label, chart, lines, show, sound="none"):
    return {"name": name, "label": label, "chart": chart, "sound": sound, "lines": lines, "show": show}


def add(a, b):
    return tuple(x + y for x, y in zip(a, b))


def mul(a, k):
    return tuple(x * k for x in a)


def unit(a):
    n = math.sqrt(sum(x * x for x in a))
    return tuple(x / n for x in a)


# =================================================================== fmt-types-103: a torn ACL, rebuilt
ACL_F = (-0.0839, 0.0438, 0.4566)   # where the ACL leaves the femur (back of the notch)
ACL_T = (-0.0754, 0.0242, 0.4268)   # where it lands on the shin bone (front of the plateau)
T_OUT = (-0.0580, -0.0120, 0.3500)  # the shin tunnel's outer end, on the front-inner shin (a point on the line below)
T_DIR = unit((T_OUT[0] - ACL_T[0], T_OUT[1] - ACL_T[1], T_OUT[2] - ACL_T[2]))
F_OUT = (-0.1360, 0.0400, 0.4985)   # the thigh tunnel's outer end, off the outer side of the femur
F_DIR = unit((F_OUT[0] - ACL_F[0], F_OUT[1] - ACL_F[1], F_OUT[2] - ACL_F[2]))
T_MOUTH = add(ACL_T, mul(T_DIR, 0.0400))  # where the shin tunnel opens on the bone (ray-cast on Tibia.r: 0.0406)
F_MOUTH = add(ACL_F, mul(F_DIR, 0.0268))  # where the thigh tunnel opens on the bone (ray-cast on Femur.r: 0.0273)
FOCUS = xyz(-0.078, 0.034, 0.43)
JOINT = ["Femur.r", "Tibia.r", "Fibula.r", "Medial meniscus.r", "Lateral meniscus.r"]
KNEE = {"model": "knee", "orient": [0, 0, -25], "frame": [[-0.14, -0.03, 0.34], [-0.03, 0.07, 0.53]],
        "smooth": ["Medial meniscus.r", "Lateral meniscus.r"]}
MENISCI = ["Medial meniscus.r", "Lateral meniscus.r"]
XRAY = {"ghost": ["Femur.r", "Tibia.r"], "ghost_alpha": 0.24}


def rod(name, a, b, radius, at, dur, slide, kind="metal", head=0.0, **kw):
    return {"name": name, "shape": "rod", "kind": kind, "from": xyz(*a), "to": xyz(*b), "radius": radius, "head": head,
            "at": at, "dur": dur, "slide": [round(v, 4) for v in slide], **kw}


def knee_show(parts, props, bands=(), lit=(), pin=(0, 0, 0), zoom=0.42, chart_t=3.0, ghost=True, **kw):
    s = {**KNEE, "parts": parts, "props": list(props), "lit": list(lit), "pin": xyz(*pin), "focus": FOCUS,
         "zoom": zoom, "chart_t": chart_t, "clear_parts": MENISCI, **(XRAY if ghost else {})}
    if bands:
        s["bands"] = list(bands)
    s.update(kw)
    return s


# 1. the torn ACL (the basketball shot of fmt-types-55, which rendered well: the tear, the shin sliding forward)
TORN = old("top_knees", "basketball")
TORN.update({"orient": [0, 0, -25], "chart_t": 1.4, "clear_parts": ["Anterior cruciate ligament.r"]})
TORN.pop("impacts", None)

# Dec 17 (Yashas's review): the surgery must read at phone size, as one procedure with a visible change every 2-4 s:
# a fluted chrome drill bit that spins (render/types_scene.py "surgery" block), the tunnels growing behind its point
# inside see-through bones (dark red: raw bone), a blue stitch that leads the graft through, then the pink graft
# filling the tunnels, and a spinning threaded screw wedged into each tunnel.
R_TUN, R_GRAFT, R_BIT = 0.0045, 0.0049, 0.0042  # tunnel, graft (a touch wider, so it covers the tunnel it fills), bit
SPIN = 4.0


def still(p, **kw):
    """A prop already in place for the whole shot."""
    q = {k: v for k, v in p.items() if k not in ("grow", "leave", "sweep", "spin")}
    return q | {"at": 0.0, "dur": 0.01, "slide": [0, 0, 0]} | kw


def seg(name, a, b, radius, kind, t0, t1, **kw):
    """A piece that grows from a to b between t0 and t1 (a tunnel being drilled, a stitch or graft pulled along)."""
    return rod(name, a, b, radius, t0, 0.01, (0, 0, 0), kind=kind, grow=[t0, t1], **kw)


# 2. the graft: the middle third of the patellar tendon, below the kneecap, lifts out; the two side strips stay
TEN_TOP, TEN_BOT = (-0.0871, -0.0085, 0.4238), (-0.0822, -0.0078, 0.3890)
SIDE = 0.0074
SIDES = [{"name": f"Patellar tendon {k}", "from": xyz(*add(TEN_TOP, (dx, 0, 0))), "to": xyz(*add(TEN_BOT, (dx, 0, 0))),
          "width": 0.0072, "thick": 0.0042, "kind": "ligament"} for k, dx in (("inner", SIDE), ("outer", -SIDE))]
LIFT = (0.034, -0.022, 0.006)  # to the side and toward the camera: the strip comes away from the knee
STRIP = {"name": "Graft strip", "shape": "plate", "kind": "graft", "from": xyz(*add(TEN_TOP, (0, -0.0022, -0.001))),
         "to": xyz(*add(TEN_BOT, (0, -0.0022, 0.001))), "width": 0.0072, "thick": 0.0036, "screws": 0,
         "facing": [0, -1, 0], "at": 0.0, "dur": 0.01, "slide": list(LIFT), "leave": [2.2, 1.6, True]}
GRAFT = knee_show(["Femur.r", "Tibia.r", "Fibula.r", "Patella.r", "Medial meniscus.r", "Lateral meniscus.r"], [STRIP],
                  bands=SIDES, pin=add(TEN_TOP, (0, -0.004, -0.012)), ghost=False, chart_t=4.2, zoom=0.36,
                  focus=xyz(-0.085, -0.008, 0.41), frame=[[-0.14, -0.04, 0.34], [-0.0, 0.07, 0.5]])

# 3. two tunnels: a spinning bit bores up through the shin bone to where the ACL attached, backs out; another bores
# into the thigh bone from its outer side to the ACL's other attachment (an outside-in femoral tunnel), backs out
T_TUN = seg("Shin tunnel", T_MOUTH, ACL_T, R_TUN, "tunnel", 0.4, 2.4)
F_TUN = seg("Thigh tunnel", F_MOUTH, ACL_F, R_TUN, "tunnel", 3.4, 5.2)
BIT_T = rod("Shin drill", add(T_MOUTH, mul(T_DIR, 0.075)), ACL_T, R_BIT, 0.4, 2.0, mul(T_DIR, 0.040), kind="chrome",
            spin=SPIN, leave=[2.7, 0.7])
BIT_F = rod("Thigh drill", add(F_MOUTH, mul(F_DIR, 0.075)), ACL_F, R_BIT, 3.4, 1.8, mul(F_DIR, 0.0268), kind="chrome",
            spin=SPIN, leave=[5.5, 0.7])
for b in (BIT_T, BIT_F):
    b["shape"], b["shank"], b["turns"] = "drill", 0.22, 4.5
TUNNELS = knee_show(JOINT, [T_TUN, BIT_T, F_TUN, BIT_F], pin=add(ACL_T, mul(T_DIR, 0.02)), chart_t=6.4, zoom=0.36)

# 4. a blue stitch is passed up the shin tunnel, across the joint and out through the thigh tunnel; it pulls the graft
# in behind it until the graft fills both tunnels and runs where the old ACL ran
TUN_SEE = {"alpha": 0.55}  # the tunnels stay, see-through, so the stitch inside them shows
S1 = seg("Stitch 1", T_OUT, ACL_T, 0.0009, "suture", 0.3, 1.1)
S2 = seg("Stitch 2", ACL_T, ACL_F, 0.0009, "suture", 1.1, 1.6)
S3 = seg("Stitch 3", ACL_F, F_OUT, 0.0009, "suture", 1.6, 2.3)
G_LOW = add(T_MOUTH, mul(T_DIR, 0.004))  # the graft's lower end, at the shin tunnel's mouth
G1 = seg("Graft", G_LOW, ACL_T, R_GRAFT, "graft", 2.4, 3.4)
G2 = seg("Graft across", ACL_T, ACL_F, R_GRAFT, "graft", 3.4, 4.2)
G3 = seg("Graft top", ACL_F, add(F_MOUTH, mul(F_DIR, -0.002)), R_GRAFT, "graft", 4.2, 5.0)
TUNS = [still(T_TUN, **TUN_SEE), still(F_TUN, **TUN_SEE)]
PULL = knee_show(JOINT, TUNS + [S1, S2, S3, G1, G2, G3], pin=mul(add(ACL_T, ACL_F), 0.5), chart_t=6.0, zoom=0.36)
GRAFTS = [still(G1), still(G2), still(G3)]

# 5. fixed at both ends: a threaded screw is turned into each tunnel at its joint end, beside the graft, wedging it tight
# (interference screws, the usual fixation for a kneecap-tendon graft, put in from inside the joint; Dec 17 blind
# check: a femoral button is less typical with this graft, and a femoral screw goes in at the tunnel's joint end)
def wedge(name, aperture, into, at):
    """An interference screw turned into a tunnel from its opening in the joint, beside the graft."""
    nudge = unit((into[2], 0.0, -into[0]))  # across the tunnel
    x = rod(name, add(add(aperture, mul(into, -0.003)), mul(nudge, 0.0050)),
            add(add(aperture, mul(into, 0.024)), mul(nudge, 0.0050)), 0.0024, at, 1.5, mul(into, -0.03),
            kind="titanium", spin=2.5)
    x["shape"], x["thread"], x["pitch"] = "screw", 0.0012, 0.0030
    return x


F_SCREW = wedge("Thigh screw", ACL_F, F_DIR, 0.5)
SCREW = wedge("Shin screw", ACL_T, T_DIR, 2.2)
FIXED = knee_show(JOINT, TUNS + GRAFTS + [F_SCREW, SCREW], pin=mul(add(ACL_T, ACL_F), 0.5), chart_t=4.0, zoom=0.36)

# 6. months later: the graft remodels into living ligament, the knee whole again
HEAL = knee_show(JOINT + ["Patella.r"], TUNS + GRAFTS + [still(F_SCREW), still(SCREW)], pin=ACL_T, chart_t=5.0,
                 tint=[{"parts": ["Graft", "Graft across", "Graft top"], "to": [0.86, 0.80, 0.66], "at": [0.8, 5.0]}])

ACL = {
    "id": "fmt-types-103",
    "title": "How doctors rebuild a torn ACL in 6 steps",
    "question": "Have you or a teammate had this done?",
    "hook": "This is how doctors rebuild a torn [ACL](ˌeɪsˌiːˈɛl).",
    "hook_title": "HOW DOCTORS REBUILD AN ACL",
    "intro": "6 steps.",
    "types": [
        ty("torn", "TORN ACL", ["Torn ACL", "rarely heals alone"],
           ["Torn [ACL](ˌeɪsˌiːˈɛl). A full [tear](tˈɛɹ) usually can't knit back together.",
            "So doctors usually don't stitch it. They replace it."], TORN),
        ty("graft", "TAKE A GRAFT", ["Take a graft", "your own tendon"],
           ["Take a graft. The surgeon removes a strip of the patient's own tendon,",
            "often from just below the kneecap, or from the hamstring."], GRAFT),
        ty("tunnels", "DRILL TUNNELS", ["Drill tunnels", "shin and thigh bone"],
           ["Drill tunnels. One goes up through the shin bone,", "another into the thigh bone,",
            "right where the old ligament attached."], TUNNELS),
        ty("pull", "PULL IT THROUGH", ["Pull it through", "where the old one ran"],
           ["Pull it through. A stitch pulls the graft up the shin tunnel,",
            "across the joint, and into the thigh tunnel."], PULL),
        ty("fixed", "FIX BOTH ENDS", ["Fix both ends", "often a screw each"],
           ["Fix both ends. Often, a screw wedges each end tight in the tunnel."], FIXED),  # "its" at 1.1x: heard "To fix"
        ty("heal", "HEALING", ["Months to heal", "living ligament"],
           ["Healing. Over the months, the body turns the graft into living ligament.",
            "That's why getting back to sport usually takes six to twelve months."], HEAL),
    ],
    "flash": ["torn", "graft", "tunnels", "pull", "fixed"],
    "outro": ["Send this to the friend who tore their ACL."],
    "end_seconds": 1.5,
    "grid_title": "REBUILDING AN ACL",
    "send": "Send this to the friend who tore their ACL 🦵",
    "credit": CREDIT, "hashtags": ["#acl", "#aclsurgery", "#anatomy", "#kneeinjury", "#orthopedics"],
    "music": "ambient-2",
    "for": "Athletes, PT and pre-med students and anyone whose friend or teammate tore an ACL: it is the knee surgery "
           "everyone knows by name and nobody has seen. They send it to the friend facing or recovering from the "
           "surgery (here is what they did to your knee), and the closing chart is a six-step study sheet.",
    "why": "A full ACL tear usually can't heal on its own, so it is usually replaced with a graft instead of being stitched. "
           "The surgeon takes a graft: a strip of the patient's own patellar tendon (below the kneecap) or a hamstring "
           "tendon. Tunnels are drilled in the shin bone and the thigh bone where the old ligament was attached, a stitch "
           "pulls the graft through them across the joint, and each end is held in place, often by a screw wedged into "
           "its tunnel. Over the following months the graft remodels into living ligament, which is why getting back to sport "
           "usually takes six to twelve months. This video shows what doctors do; it is not medical advice.",
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/anterior-cruciate-ligament-acl-injuries/", "https://www.orthoinfo.org/en/treatment/acl-injury-does-it-require-surgery/", "https://pubmed.ncbi.nlm.nih.gov/38296430/"],
    "caption_extra": "Save this for your ortho unit, and follow for the next one 👀", "experiment": EXPERIMENT,
    "value": True, "goal": "study",
    "scene": "parts", "flash_close": True, "line_gap": 0.28, "caption_clear": True,
    # Dec 18 (Yashas's approval note): about 1.15x faster, voice AND pacing, as fmt-types-109 did (PR #151)
    "speed": 1.1, "type_tail": 0.22, "outro_seconds": 0.7,
}

# =================================================================== fmt-types-104: a broken thigh bone, nailed
# Dec 17 (Yashas's review): the rod must POP: polished chrome with its own studio reflection, a cool rim and a light
# sweep (render/types_scene.py "surgery" block) against the see-through bone, never the flat yellow "lit"; a reaming
# step with a spinning fluted reamer; an orthopedic-surgeon hook; ONE closing line and a short end screen.
R_TOP, R_BOT = (-0.1120, 0.0080, 0.8600), (-0.0795, 0.0125, 0.4800)  # the rod's axis, down the middle of the shaft
UP = unit(tuple(a - b for a, b in zip(R_TOP, R_BOT)))
R_LEN = math.dist(R_TOP, R_BOT)
FOCUS_F = xyz(-0.095, 0.010, 0.68)
FEMUR = ["Femur.r"]


def femur_show(props=(), tears=True, gap=0.005, lit=(), hurt=True, pin=(-0.095, 0.010, 0.70), zoom=0.5, chart_t=3.0,
               ghost=True, alpha=0.22, **kw):
    s = old("break_leg", "femur")
    s.pop("hurt", None)
    s.update({"parts": FEMUR, "orient": [0, 0, 25], "frame": [[-0.16, -0.06, 0.42], [0.0, 0.09, 1.02]],
              "lit": list(lit), "pin": xyz(*pin), "focus": FOCUS_F, "zoom": zoom, "chart_t": chart_t,
              "props": list(props), "clear_parts": FEMUR})
    if tears:
        s["tears"][0]["gap"] = gap
        if hurt:
            s["hurt"] = ["Femur.r"]
    else:
        s.pop("tears")
    if ghost:
        s.update({"ghost": ["Femur.r"], "ghost_alpha": alpha})
    s.update(kw)
    return s


# the reamer: a long smooth shaft with a fluted head, spinning down the canal from the top of the bone; the widened
# canal (dark red) grows behind its head; then it backs out
REAM_TIP = add(R_BOT, mul(UP, 0.03))
REAM_LEN = R_LEN - 0.03
REAMER = rod("Reamer", add(R_TOP, mul(UP, 0.16)), REAM_TIP, 0.0068, 0.3, 3.2, mul(UP, REAM_LEN), kind="chrome",
             spin=3.5, leave=[4.6, 1.0])
REAMER["shape"], REAMER["shank"], REAMER["turns"], REAMER["shank_r"] = "drill", 0.84, 3.0, 0.35
CANAL = rod("Canal", R_TOP, REAM_TIP, 0.0052, 0.3, 0.01, (0, 0, 0), kind="tunnel", grow=[0.3, 3.5])
CANAL["dur"] = 3.2  # grows with the reamer's head (the same ease as its slide)

ROD = rod("Rod", R_TOP, R_BOT, 0.0060, 0.5, 2.2, mul(UP, 0.30), kind="chrome", sweep=[2.9, 1.3], glow=2.4)
ROD_IN = still(ROD) | {"sweep": [1.2, 1.3]}
SCREWS = [rod(f"Lock screw {i + 1}", (-0.1150, 0.0115, z), (-0.0560, 0.0115, z), 0.0019, at, 0.6, (-0.035, 0, 0),
              head=0.0040, kind="titanium", spin=2.0, glow=1.4)
          for i, (z, at) in enumerate(((0.76, 0.5), (0.565, 1.6), (0.525, 2.4)))]
for x in SCREWS:
    x["shape"], x["thread"], x["pitch"] = "screw", 0.0009, 0.0028
SCREWS_IN = [still(x) for x in SCREWS]
LOCK_NAMES = [x["name"] for x in SCREWS]

XRAY_F = {"ghost_tint": [0.08, 0.10, 0.15]}  # Dec 17 (review of the render): a dark X-ray bone (alpha 0.45) behind the metal, so the
# chrome rod is the brightest thing on screen (light-gray see-through bone made gray chrome low-contrast on a phone)
B_BROKEN = femur_show(gap=0.014, chart_t=1.0, ghost=False)
B_ALIGN = femur_show(gap=0.0012, chart_t=1.0, ghost=False)
B_REAM = femur_show([CANAL, REAMER], gap=0.0012, hurt=False, pin=(-0.1, 0.01, 0.80), chart_t=2.6, alpha=0.45, **XRAY_F)
B_ROD = femur_show([ROD], gap=0.0012, hurt=False, pin=(-0.1, 0.01, 0.80), chart_t=3.0, alpha=0.45, **XRAY_F)
B_LOCK = femur_show([ROD_IN | {"sweep": [3.2, 1.2]}] + SCREWS, gap=0.0012, hurt=False, pin=(-0.1, 0.0115, 0.76), chart_t=3.2, alpha=0.45, **XRAY_F)
B_LOAD = femur_show([ROD_IN] + SCREWS_IN, gap=0.0012, pin=(-0.1, 0.01, 0.80), chart_t=1.8, hurt=False, alpha=0.45, **XRAY_F)
B_HEAL = femur_show([ROD_IN] + SCREWS_IN, tears=False, pin=(-0.1, 0.01, 0.80), chart_t=4.0, hurt=False, alpha=0.45, **XRAY_F)

FEMUR_ITEM = {
    "id": "fmt-types-104",
    "title": "How orthopedic surgeons fix a snapped thigh bone in 7 steps",
    "question": "Do you know anyone with a rod in their leg?",
    "hook": "This is how [orthopedic](ˌɔːɹθəpˈiːdɪk) surgeons fix a snapped thigh bone.",
    "hook_title": "HOW SURGEONS FIX A SNAPPED FEMUR",
    "intro": "7 steps.",
    "types": [
        ty("broken", "BROKEN FEMUR", ["Broken femur", "strongest bone"],
           ["Broken thigh bone. The femur is your strongest bone,", "so a break through its shaft is a big injury."],
           B_BROKEN, "snap"),
        ty("align", "LINE IT UP", ["Line it up", "ends realigned"],
           ["Line it up. The surgeon lines the two broken ends back up."], B_ALIGN),
        ty("ream", "REAM IT OUT", ["Ream it out", "widen the canal"],  # "Ream it." is heard "Remit"
           ["Ream it out. A spinning reamer often widens", "the hollow middle of the bone, so the rod fits."], B_REAM),
        ty("rod", "SLIDE IN A ROD", ["Slide in a rod", "down the middle"],
           ["Slide in a rod. A long metal rod goes down the hollow middle of the bone,", "across the break."], B_ROD),
        ty("lock", "LOCK IT", ["Lock it", "above and below"],
           ["Lock it. Screws above and below hold the rod,", "which helps stop the bone twisting or shortening."], B_LOCK),
        ty("load", "LOAD IT", ["Load it", "rod shares weight"],
           ["Load it. The rod shares the weight with the bone,", "so people can often start putting weight on the leg early."], B_LOAD),
        ty("heal", "HEALING", ["Healing", "bone grows around it"],
           ["Healing. New bone grows around the break over the months,", "and the rod is often left in place."], B_HEAL),
    ],
    "flash": ["broken", "ream", "rod", "lock", "load"],
    "outro": ["Send this to a friend who wants to be a bone surgeon."],
    "end_seconds": 1.5,
    "grid_title": "FIXING A BROKEN FEMUR",
    "send": "Send this to a friend who wants to be a bone surgeon 🦴",
    "credit": CREDIT, "hashtags": ["#femur", "#orthopedics", "#anatomy", "#brokenbone", "#surgery"],
    "music": "ambient-3",
    "for": "Pre-med, PT, EMT and ortho-curious students, and anyone who knows someone with metal in their leg: the "
           "thigh-bone rod is the best-known fracture surgery, shown the way an orthopedic surgeon does it. They send it "
           "to the friend who wants to be a bone surgeon (or the one with a rod in their leg), and the closing chart is "
           "a seven-step study sheet.",
    "why": "The femur is the strongest bone in the body, so a break through its shaft is a serious injury. Orthopedic "
           "surgeons line the broken ends up, often widen the hollow marrow canal with a spinning reamer, slide a long "
           "metal rod (an intramedullary nail) down the canal across the break, and lock it with screws above and below, "
           "which helps stop the bone twisting or shortening. The rod shares the load with the bone, so people can often "
           "begin putting weight on the leg early. New bone grows around the break over the months, and the rod is often "
           "left in place. This video shows what surgeons do; it is not medical advice.",
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/femur-shaft-fractures-broken-thighbone/"],
    "caption_extra": "Save this for your ortho exam, and follow for the next one 👀", "experiment": EXPERIMENT,
    "value": True, "goal": "study",
    "scene": "parts", "flash_close": True, "line_gap": 0.32, "caption_clear": True,
    "skip_intro": True,  # Dec 16: opens straight on the claim (103 keeps its intro as the baseline; docs/EXPERIMENTS.md)
}



def hook_copies(q, pin, zoom, focus):
    """Dec 17-18 review fixes (fmt-types-104): the hook montage plays copies of its type shots ("hook_shows", each "of"
    its type, "repin") framed for the first second: the label pin lower on the bone, so the yellow labels land below
    the big title, and the camera pulled back ("zoom") and aimed ("focus") at where that shot's action happens (the
    break; the reamer, rod and screws coming in near the top of the shaft), so the whole action is on screen under the
    title instead of running off the top and bottom of the phone. The types themselves keep their framing and pins."""
    out = {}
    for t in q["types"]:
        if t["name"] in q["flash"]:
            out[t["name"] + "_hook"] = {"of": t["name"], "label": t["label"], "sound": t["sound"], "repin": True,
                                        "show": {**t["show"], "pin": xyz(*pin), "zoom": zoom,
                                                 "focus": xyz(*focus[t["name"]])}}
    q["hook_shows"] = out
    q["flash"] = [n + "_hook" for n in q["flash"]]


ON_ROD = lambda z: (R_TOP[0] + (R_BOT[0] - R_TOP[0]) * (R_TOP[2] - z) / (R_TOP[2] - R_BOT[2]),  # noqa: E731
                    R_TOP[1] + (R_BOT[1] - R_TOP[1]) * (R_TOP[2] - z) / (R_TOP[2] - R_BOT[2]), z)  # a point on the rod's line
# the whole shaft from the knee (at the caption limit) up to where the reamer and rod go in, under the title (preview
# check Dec 18: at zoom 0.95 the entry ran behind the title; the "clear" framing keeps the femur between y 245 and 1192)
hook_copies(FEMUR_ITEM, ON_ROD(0.55), 1.65, {n: ON_ROD(0.76) for n in ("broken", "ream", "rod", "lock", "load")})
ITEMS = {"fix_acl": ACL, "fix_femur": FEMUR_ITEM}


def main():
    out = {}
    for name, item in ITEMS.items():
        item = {k: item[k] for k in ("id", "scene", "for", "experiment", "title", "question", "hook", "hook_title", "intro",
                                     "flash", "flash_close", "types", "outro", "grid_title", "why", "hashtags", "sources",
                                     "credit", "send", "music", "caption_extra", "goal", "value", "line_gap", "caption_clear",
                                     "skip_intro", "end_seconds", "end_on_shot", "speed", "hook_speed", "type_tail",
                                     "outro_seconds") if k in item}
        item["hook_shows"] = ITEMS[name].get("hook_shows", {})
        if not item["hook_shows"]:
            del item["hook_shows"]
        (BANK / f"{name}.json").write_text(json.dumps([item], indent=1, ensure_ascii=False) + "\n")
        out[name] = item["id"]
    print(out)


if __name__ == "__main__":
    main()
