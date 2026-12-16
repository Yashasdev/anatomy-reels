"""Writes the "This is how doctors fix it" test videos (Dec 16, 2026) into banks/types/: ONE procedure, start to finish,
in 3D (the format behind a 9.8M-view knee replacement animation and a 27M-view heart stent Short).
Edit this file and rerun it rather than the JSON.

    python scripts/exp_fix_bank.py

fmt-types-103: how doctors rebuild a torn ACL (banks/types/fix_acl.json), on the knee model: the torn ligament, a graft
taken from the tendon below the kneecap, two tunnels drilled, the graft pulled through, fixed at both ends, healing.
fmt-types-104: how doctors fix a broken thigh bone (banks/types/fix_femur.json), added after 103 shipped.

The procedure's metal and graft are the opt-in "props" block of render/types_scene.py (rods that slide into place,
plates). Nothing in the renderer changes, so no earlier video's frames change.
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
T_MOUTH = add(ACL_T, mul(T_DIR, 0.047))  # where the shin tunnel opens on the bone
F_MOUTH = add(ACL_F, mul(F_DIR, 0.034))  # where the thigh tunnel opens on the bone
FOCUS = xyz(-0.078, 0.034, 0.43)
JOINT = ["Femur.r", "Tibia.r", "Fibula.r", "Medial meniscus.r", "Lateral meniscus.r"]
KNEE = {"model": "knee", "orient": [0, 0, -25], "frame": [[-0.14, -0.03, 0.34], [-0.03, 0.07, 0.53]],
        "smooth": ["Medial meniscus.r", "Lateral meniscus.r"]}
MENISCI = ["Medial meniscus.r", "Lateral meniscus.r"]
XRAY = {"ghost": ["Femur.r", "Tibia.r"], "ghost_alpha": 0.35}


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

# 2. the graft: a strip taken from the patellar tendon, below the kneecap, and laid aside
TENDON = {"name": "Patellar tendon", "from": xyz(-0.0871, -0.0085, 0.4238), "to": xyz(-0.0822, -0.0078, 0.3890),
          "width": 0.022, "thick": 0.0042, "kind": "ligament"}
G_ON = (-0.0868, -0.0112, 0.4225), (-0.0832, -0.0105, 0.3935)   # the strip, lying along the tendon's middle
G_OFF = tuple(mul((0.075, -0.05, 0.03), 1))                        # where it ends up: lifted away to the side
GRAFT_OUT = {"name": "Graft strip", "shape": "rod", "kind": "ligament", "radius": 0.0034, "head": 0.0, "at": 1.4, "dur": 1.2,
             "from": xyz(*add(G_ON[0], G_OFF)), "to": xyz(*add(G_ON[1], G_OFF)), "slide": [round(-v, 4) for v in G_OFF]}
GRAFT = knee_show(["Femur.r", "Tibia.r", "Fibula.r", "Patella.r", "Medial meniscus.r", "Lateral meniscus.r"], [GRAFT_OUT],
                  bands=[TENDON], lit=["Graft strip"], pin=add(G_ON[0], G_OFF), ghost=False, chart_t=3.4,
                  frame=[[-0.14, -0.04, 0.34], [-0.0, 0.07, 0.5]])

# 3. two small tunnels, drilled where the old ligament was attached (a thin drill pin goes in, then backs out)
DRILL_T = rod("Shin drill", T_OUT, ACL_T, 0.0022, 0.7, 1.0, mul(T_DIR, 0.05), squash=[3.2, 0.03])
DRILL_F = rod("Thigh drill", F_OUT, ACL_F, 0.0022, 1.9, 1.0, mul(F_DIR, 0.05), squash=[4.3, 0.03])
TUNNELS = knee_show(JOINT, [DRILL_T, DRILL_F], lit=["Shin drill", "Thigh drill"], pin=add(ACL_T, mul(T_DIR, 0.02)),
                    chart_t=2.8)

# 4. the graft is pulled up through the shin tunnel, across the joint, and into the thigh tunnel
GRAFT_A = rod("Graft", T_OUT, ACL_F, 0.0034, 0.6, 1.5, mul(unit(add(ACL_F, mul(T_OUT, -1))), -0.06), kind="ligament")
GRAFT_B = rod("Graft end", ACL_F, add(F_MOUTH, mul(F_DIR, -0.002)), 0.0034, 2.2, 0.6, mul(F_DIR, 0.03), kind="ligament")
PULL = knee_show(JOINT, [GRAFT_A, GRAFT_B], lit=["Graft", "Graft end"], pin=add(ACL_T, mul(T_DIR, 0.0)), chart_t=3.4)

# 5. fixed at both ends: a screw in the shin tunnel, a small button on the outside of the thigh bone
SCREW = rod("Shin screw", T_MOUTH, add(T_MOUTH, mul(T_DIR, -0.014)), 0.0036, 0.5, 0.8, mul(T_DIR, 0.04), head=0.0058)
BUTTON = {"name": "Thigh button", "shape": "plate", "kind": "metal", "from": xyz(*add(F_MOUTH, (0.002, -0.0045, 0.0))),
          "to": xyz(*add(F_MOUTH, (0.002, 0.0045, 0.0))), "width": 0.0095, "thick": 0.0032, "screws": 0,
          "facing": [round(v, 3) for v in F_DIR], "at": 1.8, "dur": 0.7, "slide": [round(v, 4) for v in mul(F_DIR, 0.04)]}
FIXED = knee_show(JOINT, [GRAFT_A | {"at": 0.0, "dur": 0.01, "slide": [0, 0, 0]},
                          GRAFT_B | {"at": 0.0, "dur": 0.01, "slide": [0, 0, 0]}, SCREW, BUTTON],
                  lit=["Shin screw", "Thigh button"], pin=T_MOUTH, chart_t=3.0)

# 6. months later: the graft remodels into living ligament, the knee closed up and whole
HEAL = knee_show(JOINT + ["Patella.r"], [GRAFT_A | {"at": 0.0, "dur": 0.01, "slide": [0, 0, 0]},
                                         GRAFT_B | {"at": 0.0, "dur": 0.01, "slide": [0, 0, 0]},
                                         SCREW | {"at": 0.0, "dur": 0.01, "slide": [0, 0, 0]},
                                         BUTTON | {"at": 0.0, "dur": 0.01, "slide": [0, 0, 0]}],
                 lit=["Graft", "Graft end", "Shin screw", "Thigh button"], pin=ACL_T, chart_t=5.0,
                 tint=[{"parts": ["Graft", "Graft end"], "to": [0.78, 0.50, 0.46], "at": [0.8, 6.0]}])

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
        ty("tunnels", "TUNNELS", ["Drill tunnels", "thigh bone and shin"],
           ["Tunnels. Small ones are drilled into the thigh bone and the shin bone,",
            "at the spot where the old ligament attached."], TUNNELS),
        ty("pull", "PULL IT THROUGH", ["Pull it through", "where the old one ran"],
           ["Pull it through. The graft is threaded up the shin tunnel,",
            "across the joint, and into the thigh tunnel."], PULL),
        ty("fixed", "FIXED", ["Fix both ends", "often screw or button"],
           ["Fixed. Each end is held in place, often by a screw or a small button."], FIXED),
        ty("heal", "HEALING", ["Months to heal", "living ligament"],
           ["Healing. Over the months, the body turns the graft into living ligament.",
            "That's why getting back to sport usually takes six to twelve months."], HEAL),
    ],
    "flash": ["torn", "graft", "tunnels", "pull", "fixed"],
    "outro": ["Have you or a teammate had this done?",
              "Save this for your ortho unit, and follow for the next one.",
              "Send this to the friend who tore their ACL."],
    "grid_title": "REBUILDING AN ACL",
    "send": "Send this to the friend who tore their ACL 🦵",
    "credit": CREDIT, "hashtags": ["#acl", "#aclsurgery", "#anatomy", "#kneeinjury", "#orthopedics"],
    "music": "ambient-2",
    "for": "Athletes, PT and pre-med students and anyone whose friend or teammate tore an ACL: it is the knee surgery "
           "everyone knows by name and nobody has seen. They send it to the friend facing or recovering from the "
           "surgery (here is what they did to your knee), and the closing chart is a six-step study sheet.",
    "why": "A full ACL tear usually can't heal on its own, so it is usually replaced with a graft instead of being stitched. "
           "The surgeon takes a graft: a strip of the patient's own patellar tendon (below the kneecap) or a hamstring "
           "tendon. Tunnels are drilled in the thigh bone and the shin bone where the old ligament was attached, the "
           "graft is pulled through them across the joint, and each end is held in place, often by a screw or a small button. Over "
           "the following months the graft remodels into living ligament, which is why getting back to sport usually takes six to twelve "
           "months. This video shows what doctors do; it is not medical advice.",
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/anterior-cruciate-ligament-acl-injuries/", "https://www.orthoinfo.org/en/treatment/acl-injury-does-it-require-surgery/", "https://pubmed.ncbi.nlm.nih.gov/38296430/"],
    "caption_extra": "Follow for the next one 👀", "experiment": EXPERIMENT, "value": True, "goal": "study",
    "scene": "parts", "flash_close": True, "line_gap": 0.32, "caption_clear": True,
}

# =================================================================== fmt-types-104: a broken thigh bone, nailed
R_TOP, R_BOT = (-0.1120, 0.0080, 0.8600), (-0.0795, 0.0125, 0.4800)  # the rod's axis, down the middle of the shaft
UP = unit(tuple(a - b for a, b in zip(R_TOP, R_BOT)))
FOCUS_F = xyz(-0.095, 0.010, 0.68)
FEMUR = ["Femur.r"]


def femur_show(props=(), tears=True, gap=0.005, lit=(), hurt=True, pin=(-0.095, 0.010, 0.70), zoom=0.5, chart_t=3.0,
               ghost=True, arrows=None, **kw):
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
        s.update({"ghost": ["Femur.r"], "ghost_alpha": 0.35})
    if arrows:
        s["arrows"] = arrows
    s.update(kw)
    return s


ROD = rod("Rod", R_TOP, R_BOT, 0.0052, 0.6, 1.8, mul(UP, 0.30))
ROD_IN = ROD | {"at": 0.0, "dur": 0.01, "slide": [0, 0, 0]}
SCREWS = [rod(f"Lock screw {i + 1}", (-0.1140, 0.0115, z), (-0.0560, 0.0115, z), 0.0019, at, 0.5, (-0.035, 0, 0), head=0.0036)
          for i, (z, at) in enumerate(((0.76, 0.5), (0.565, 1.5), (0.525, 2.3)))]
SCREWS_IN = [x | {"at": 0.0, "dur": 0.01, "slide": [0, 0, 0]} for x in SCREWS]
LOCK_NAMES = [x["name"] for x in SCREWS]

B_BROKEN = femur_show(gap=0.014, chart_t=1.0, ghost=False)
B_ALIGN = femur_show(gap=0.0012, chart_t=1.0, ghost=False)
B_ROD = femur_show([ROD], gap=0.0012, hurt=False, lit=["Rod"], pin=(-0.1, 0.01, 0.80), chart_t=3.0)
B_LOCK = femur_show([ROD_IN] + SCREWS, gap=0.0012, hurt=False, lit=LOCK_NAMES, pin=(-0.1, 0.0115, 0.76), chart_t=3.2)
B_LOAD = femur_show([ROD_IN] + SCREWS_IN, gap=0.0012, lit=["Rod"], pin=(-0.1, 0.01, 0.80), chart_t=1.8, hurt=False)
B_HEAL = femur_show([ROD_IN] + SCREWS_IN, tears=False, lit=[], pin=(-0.1, 0.01, 0.80), chart_t=4.0, hurt=False)

FEMUR_ITEM = {
    "id": "fmt-types-104",
    "title": "How doctors fix a broken thigh bone in 6 steps",
    "question": "Do you know anyone with a rod in their leg?",
    "hook": "This is how doctors fix a broken thigh bone.",
    "hook_title": "HOW DOCTORS FIX A BROKEN FEMUR",
    "intro": "6 steps.",
    "types": [
        ty("broken", "BROKEN FEMUR", ["Broken femur", "strongest bone"],
           ["Broken thigh bone. The femur is your strongest bone,", "so a break through its shaft is a big injury."],
           B_BROKEN, "snap"),
        ty("align", "LINE IT UP", ["Line it up", "ends realigned"],
           ["Line it up. The surgeon lines the two broken ends back up."], B_ALIGN),
        ty("rod", "SLIDE IN A ROD", ["Slide in a rod", "down the middle"],
           ["Slide in a rod. A long metal rod goes down the hollow middle of the bone,", "across the break."], B_ROD),
        ty("lock", "LOCK IT", ["Lock it", "above and below"],
           ["Lock it. Screws above and below hold the rod,", "which helps stop the bone twisting or shortening."], B_LOCK),
        ty("load", "LOAD IT", ["Load it", "rod shares the weight"],
           ["Load it. The rod shares the weight with the bone,", "so people can often start putting weight on the leg early."], B_LOAD),
        ty("heal", "HEALING", ["Healing", "bone grows around it"],
           ["Healing. New bone grows around the break over the months,", "and the rod is often left in place."], B_HEAL),
    ],
    "flash": ["broken", "align", "rod", "lock", "load"],
    "outro": ["Do you know anyone with a rod in their leg?",
              "Save this for your ortho unit, and follow for the next one.",
              "Send this to the friend who keeps breaking things."],
    "grid_title": "FIXING A BROKEN FEMUR",
    "send": "Send this to the friend who keeps breaking things 🦴",
    "credit": CREDIT, "hashtags": ["#femur", "#brokenbone", "#anatomy", "#orthopedics", "#surgery"],
    "music": "ambient-3",
    "for": "Ortho, PT, EMT and pre-med students, and anyone who knows someone with metal in their leg: the thigh bone "
           "rod is the best-known fracture surgery. They send it to the friend who is always injured or has a rod "
           "(here is what is inside it), and the closing chart is a six-step study sheet.",
    "why": "The femur is the strongest bone in the body, so a break through its shaft is a serious injury. Surgeons "
           "line the broken ends up, slide a long metal rod (an intramedullary nail) down the hollow marrow canal "
           "across the break, and lock it with screws above and below which helps stop the bone twisting or shortening. The rod "
           "shares the load with the bone, so people can often begin putting weight on the leg early. New bone grows "
           "around the break over the months, and the rod is often left in place. This video shows what doctors do; it is "
           "not medical advice.",
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/femur-shaft-fractures-broken-thighbone/"],
    "caption_extra": "Follow for the next one 👀", "experiment": EXPERIMENT, "value": True, "goal": "study",
    "scene": "parts", "flash_close": True, "line_gap": 0.32, "caption_clear": True,
    "skip_intro": True,  # Dec 16: opens straight on the claim (103 keeps its intro as the baseline; docs/EXPERIMENTS.md)
}

ITEMS = {"fix_acl": ACL, "fix_femur": FEMUR_ITEM}


def main():
    out = {}
    for name, item in ITEMS.items():
        item = {k: item[k] for k in ("id", "scene", "for", "experiment", "title", "question", "hook", "hook_title", "intro",
                                     "flash", "flash_close", "types", "outro", "grid_title", "why", "hashtags", "sources",
                                     "credit", "send", "music", "caption_extra", "goal", "value", "line_gap", "caption_clear",
                                     "skip_intro") if k in item}
        item["hook_shows"] = ITEMS[name].get("hook_shows", {})
        if not item["hook_shows"]:
            del item["hook_shows"]
        (BANK / f"{name}.json").write_text(json.dumps([item], indent=1, ensure_ascii=False) + "\n")
        out[name] = item["id"]
    print(out)


if __name__ == "__main__":
    main()
