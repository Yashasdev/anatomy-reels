"""Writes fmt-types-149, "How surgeons fix a broken forearm bone in 7 steps" (Dec 19, 2026), into
banks/types/fix_radius.json: the "how doctors fix it" format (fmt-types-103 ACL, 104 thigh bone; scripts/exp_fix_bank.py)
on a broken radius: the cut and the muscle moved aside, the pieces lined up, a plate laid along the bone, screws driven
through its holes, then the bone's own healing. Edit this file and rerun it rather than the JSON.

    python scripts/plate_bank.py

Everything here uses the opt-in blocks of render/types_scene.py that 103/104 already use (props with the "surgery" shapes
chrome / titanium, threaded screws, a spinning drill, "grow", "leave", the dark X-ray "ghost_tint" bone). The atlas has no
forearm muscles or skin, so the tissue that is moved aside is two thin slabs (skin, muscle) per side that part.
Measured in Blender on assets/models/forearm.blend (Radius.r, ray-cast / sliced, Dec 19): the radius shaft's centre line
runs (-0.2661, 0.0000, 0.909) -> (-0.2442, 0.0203, 1.042) (tilted 9.4 degrees in x, 8.5 in y: the atlas arm is not
upright); its front (palm side, -y) surface at z 0.93 / 0.95 / 0.97 / 0.99 / 1.01 / 1.03 is y 0.0004 / 0.0047 / 0.0095 /
0.0121 / 0.0135 / 0.0127 along x = -0.2626 ... -0.2462; the shaft is about 16 mm wide and 9 mm thick there.
"""
import copy
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp_fix_bank import add, mul, rod, seg, still, ty, unit, xyz  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "banks" / "types"
CREDIT = "3D model: Z-Anatomy / BodyParts3D (CC BY-SA 4.0)"
EXPERIMENT = "how doctors fix it"
BONES = ["Radius.r", "Ulna.r"]
RADIUS = ["Radius.r"]


def lerp(a, b, f):
    return tuple(x + (y - x) * f for x, y in zip(a, b))


def sub(a, b):
    return tuple(x - y for x, y in zip(a, b))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


# ---- the bone: the front (palm side) surface of the shaft, and the break in its middle ------------------------------
V = [(0.93, -0.2626, 0.0004), (0.95, -0.2594, 0.0047), (0.97, -0.2561, 0.0095), (0.99, -0.2528, 0.0121),
     (1.01, -0.2495, 0.0135), (1.03, -0.2462, 0.0127)]


def front(z):
    """The middle of the shaft's front surface at height z (interpolated from the ray-cast table)."""
    pairs = list(zip(V, V[1:]))
    for k, ((z0, x0, y0), (z1, x1, y1)) in enumerate(pairs):
        if z0 <= z <= z1 or (k == 0 and z < z0) or (k == len(pairs) - 1 and z > z1):  # past the table: extend the end
            f = (z - z0) / (z1 - z0)
            return (x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, z)
    raise ValueError(z)


def centre(z):
    """The shaft's centre line (slice centres, Dec 19)."""
    return (-0.2661 + (z - 0.909) * 0.1646, 0.0157 + (z - 0.98) * 0.0285 - ((z - 0.98) ** 2) * 1.6, z)


BREAK = centre(0.98)                       # the break, mid-shaft
BREAK_N = [0.35, 0.0, 1.0]                 # an oblique break: the pieces can overlap
PA, PB = front(0.945), front(1.015)        # the plate's two ends, on the front surface
CHORD = unit(sub(PB, PA))
FACE = unit(add((0, -1, 0), mul(CHORD, CHORD[1])))  # the plate's outward side (perpendicular to the bone, toward us)
LIFT = 0.0022                              # the bone bows under the straight plate: lift it a little off the surface
SHIFT = mul(FACE, LIFT)
PLATE_THICK, PLATE_W, HOLES = 0.0030, 0.0110, 6


def hole(i):
    f = (i + 0.5) / HOLES
    return add(lerp(PA, PB, f), SHIFT), f


PLATE = {"name": "Plate", "shape": "plate", "kind": "chrome", "from": xyz(*PA), "to": xyz(*PB), "width": PLATE_W,
         "thick": PLATE_THICK, "facing": [0, -1, 0], "screws": 0, "shift": [round(v, 5) for v in SHIFT], "at": 0.3,
         "dur": 1.1, "slide": [0.0, -0.05, 0.0], "glow": 1.8}


def screw(i, at, dur=0.55, spin=2.4):
    p, f = hole(i)
    top = add(p, mul(FACE, PLATE_THICK + 0.0004))
    length = 0.0118 + 0.0022 * abs(2 * (f - 0.5))
    bot = add(p, mul(FACE, -(length - PLATE_THICK - 0.0004)))
    x = rod(f"Screw {i + 1}", top, bot, 0.0016, at, dur, mul(FACE, 0.034), head=0.0034, kind="titanium", spin=spin,
            glow=1.4)
    x["shape"], x["thread"], x["pitch"] = "screw", 0.0008, 0.0026
    return x


def hole_bottom(i):
    p, f = hole(i)
    length = 0.0118 + 0.0022 * abs(2 * (f - 0.5))
    return add(p, mul(FACE, -(length - PLATE_THICK - 0.0004)))


def drill_bit(i, at, dur=0.5):
    p, f = hole(i)
    top = add(p, mul(FACE, PLATE_THICK))
    tip = hole_bottom(i)
    start = add(top, mul(FACE, 0.0007))
    d = rod(f"Drill {i + 1}", add(start, mul(FACE, 0.060)), tip, 0.0014, at, dur, mul(FACE, 0.040), kind="chrome",
            spin=6.0, leave=[at + dur + 0.05, 0.35], glow=1.4)
    d["shape"], d["shank"], d["turns"], d["shank_r"] = "drill", 0.7, 3.0, 0.6
    return d


def hole_in_bone(i, at, dur=0.5):
    """The drilled hole (dark red, raw bone) growing behind the bit; it stays."""
    p, f = hole(i)
    return seg(f"Hole {i + 1}", add(p, mul(FACE, PLATE_THICK)), hole_bottom(i), 0.0010, "tunnel", at + 0.05, at + dur)


# ---- the broken bone ------------------------------------------------------------------------------------------------
# the upper piece slips: overlapped (shorter), shifted sideways, angled (about the break; keys are
# [t, rx, ry, rz, tx, ty, tz] degrees and metres)
DISP = [0, 14, 0, 0.0075, 0, -0.0105]
ORIENT = [0, -9.4, 0]
FRAME = [[-0.30, -0.06, 0.87], [-0.20, 0.08, 1.09]]
FOCUS = xyz(*BREAK)
XRAY = {"ghost_tint": [0.08, 0.10, 0.15], "ghost": BONES, "ghost_alpha": 0.45}


def arm_show(props=(), disp=False, gap=0.0012, tears=True, ghost=False, hurt=True, pin=None, zoom=0.5, chart_t=3.0,
             settle=None, focus=None, **kw):
    """One shot of the forearm. disp: the upper piece is displaced (settle = [t0, t1]: it moves back into line)."""
    s = {"model": "forearm", "parts": BONES, "orient": ORIENT, "frame": FRAME, "props": list(props),
         "pin": pin or xyz(*add(BREAK, (0.012, -0.012, 0.0))), "focus": focus or FOCUS, "zoom": zoom, "chart_t": chart_t,
         "clear_parts": RADIUS, "lit": []}
    if tears:
        keys = [[0] + DISP, [0.2] + DISP, [1.0] + DISP]
        if settle:
            keys = [[0] + DISP, [settle[0]] + DISP, [settle[1]] + [0] * 6]
        elif not disp:
            keys = [[0] + [0] * 6, [1.0] + [0] * 6]
        s["moves"] = [{"parts": [], "pivot": xyz(*BREAK), "keys": keys}]
        s["tears"] = [{"part": "Radius.r", "at": xyz(*BREAK), "normal": BREAK_N, "jagged": 0.0016, "seed": 7,
                       "gap": gap, "delay": 0.05, "chips": 18 if gap > 0.003 else 0, "groups": [1, 0]}]
    if hurt:
        s["hurt"] = RADIUS
    if ghost:
        s.update(XRAY)
    s.update(kw)
    return s


# ---- shot 2: a cut, the muscle moved aside --------------------------------------------------------------------------
# Two layers over the bone (skin, muscle), each in two halves, a thin cut line that grows along the middle behind a
# scalpel, then the halves part. Offsets are toward the viewer (FACE) from the bone's front surface.
Z0, Z1 = 0.93, 1.03
TOP, BOT = front(Z1), front(Z0)


def layer(name, kind, off, thick, width, sign, at_leave, dur=0.9, move=0.026):
    side = (0.0 + sign * (width / 2 + 0.0004), 0, 0)
    a = add(add(BOT, side), mul(FACE, off))
    b = add(add(TOP, side), mul(FACE, off))
    return {"name": name, "shape": "plate", "kind": kind, "from": xyz(*a), "to": xyz(*b), "width": width,
            "thick": thick, "facing": [0, -1, 0], "screws": 0, "at": 0.0, "dur": 0.01,
            "slide": [sign * move, 0.0, 0.0], "leave": [at_leave, dur, True]}


CUT_A, CUT_B = add(TOP, mul(FACE, 0.0169)), add(BOT, mul(FACE, 0.0169))
CUT = rod("Cut", CUT_A, CUT_B, 0.0006, 0.3, 0.01, (0, -0.003, 0), kind="tunnel", grow=[0.3, 1.5], leave=[1.9, 0.2])
# the scalpel's tip rides the growing cut from the top down (it comes in from the top end, "slide")
HANDLE = unit((0.0, -0.8, 0.55))
KNIFE = rod("Scalpel", add(CUT_B, mul(HANDLE, 0.040)), CUT_B, 0.0016, 0.3, 1.2, sub(CUT_A, CUT_B), kind="chrome",
            leave=[1.7, 0.4], glow=1.4)
SKIN = [layer("Skin L", "epidermis", 0.0135, 0.0030, 0.030, -1, 1.9, move=0.030), layer("Skin R", "epidermis", 0.0135, 0.0030, 0.030, 1, 1.9, move=0.030)]
MUSCLE = [layer("Muscle L", "flesh", 0.0070, 0.0058, 0.030, -1, 2.7, move=0.046), layer("Muscle R", "flesh", 0.0070, 0.0058, 0.030, 1, 2.7, move=0.046)]

B_BROKEN = arm_show(disp=True, gap=0.006, chart_t=1.6, zoom=0.55)
B_REACH = arm_show(MUSCLE + SKIN + [CUT, KNIFE], disp=True, gap=0.006, chart_t=4.0, zoom=0.55)
B_ALIGN = arm_show(disp=True, gap=0.0012, chart_t=2.4, zoom=0.55, settle=[0.5, 2.0])
B_PLATE = arm_show([PLATE], gap=0.0012, hurt=False, ghost=True, chart_t=2.4, zoom=0.5)
PLATE_IN = still(PLATE)
DRILLS = [drill_bit(i, 0.3 + 0.55 * i) for i in range(HOLES)]
HOLES_IN = [hole_in_bone(i, 0.3 + 0.55 * i) for i in range(HOLES)]
B_DRILL = arm_show([PLATE_IN] + HOLES_IN + DRILLS, gap=0.0012, hurt=False, ghost=True, chart_t=3.8, zoom=0.5)
SCREWS = [screw(i, 0.4 + 0.5 * i) for i in range(HOLES)]
B_SCREW = arm_show([PLATE_IN] + [still(h) for h in HOLES_IN] + SCREWS, gap=0.0012, hurt=False, ghost=True, chart_t=3.8,
                   zoom=0.5)
SCREWS_IN = [still(x) for x in SCREWS]

# healing: new bone (a pale collar) grows out from the break in both directions, around the bone beside the plate
CALLUS_R = 0.0088
CAL_UP = rod("New bone up", BREAK, add(BREAK, mul(unit(sub(centre(1.0), centre(0.98))), 0.0230)), CALLUS_R, 0.3, 0.01,
             (0, 0, 0), kind="ligament", alpha=0.8, grow=[0.3, 3.0])
CAL_DN = rod("New bone down", BREAK, add(BREAK, mul(unit(sub(centre(0.96), centre(0.98))), 0.0230)), CALLUS_R, 0.3,
             0.01, (0, 0, 0), kind="ligament", alpha=0.8, grow=[0.3, 3.0])
B_HEAL = arm_show([PLATE_IN] + SCREWS_IN + [CAL_UP, CAL_DN], gap=0.0012, hurt=False, ghost=True, chart_t=4.6, zoom=0.5)

ITEM = {
    "id": "fmt-types-149",
    "title": "One way surgeons fix a broken forearm bone in 7 steps",
    "question": "Have you ever had a plate or screws put in a bone?",
    "hook": "Here's how a surgeon holds a broken bone together from the inside.",
    "hook_title": "ONE WAY SURGEONS FIX A BROKEN FOREARM",
    "intro": "7 steps.",
    "types": [
        ty("broken", "BROKEN RADIUS", ["Broken radius", "thumb-side bone"],
           ["Broken radius. That's the forearm bone on the thumb side,", "and when it breaks, the pieces can slip out of line."],
           B_BROKEN, "snap"),
        ty("reach", "REACH THE BONE", ["Reach the bone", "muscle moved aside"],
           ["Reach the bone. One common way: the surgeon makes a cut,", "then moves the muscle aside."], B_REACH),
        ty("align", "LINE IT UP", ["Line it up", "pieces realigned"],
           ["Line it up. The surgeon moves the pieces back into position,", "and holds them while the plate goes on."], B_ALIGN),
        ty("plate", "LAY A PLATE", ["Lay a plate", "along the bone"],
           ["Lay a plate. A metal plate goes along the bone,", "across the break."], B_PLATE),
        ty("drill", "DRILL THE HOLES", ["Drill the holes", "through the plate"],
           ["Drill the holes. A drill goes through the plate's holes", "and into the bone."], B_DRILL),
        ty("screws", "SCREW IT DOWN", ["Screw it down", "into the bone"],
           ["Screw it down. Screws go through the plate and into the bone,", "on both sides of the break."], B_SCREW),
        ty("heal", "HEALING", ["Healing", "new bone forms"],
           ["Healing. New bone grows across the break over the months,", "and the plate helps hold it steady while it does."],
           B_HEAL),
    ],
    "flash": ["broken", "reach", "align", "plate", "drill"],
    "flash_close": True,
    "outro": ["Send this to a friend who wants to be a bone surgeon."],
    "end_seconds": 1.2,
    "grid_title": "FIXING A BROKEN RADIUS",
    "send": "Send this to a friend who wants to be a bone surgeon 🦴",
    "credit": CREDIT, "hashtags": ["#orthopedics", "#brokenbone", "#anatomy", "#surgery", "#premed"],
    "music": "ambient-3",
    "for": "Pre-med, PT, EMT and ortho-curious students, and anyone who has seen an X-ray of a plate and screws and "
           "wondered how they got there: the plate-and-screws operation shown step by step on the forearm. They send it "
           "to the friend who wants to be a bone surgeon, and the closing chart is a seven-step study sheet.",
    "why": "A broken forearm bone (the radius is the one on the thumb side) can slip out of line. One common method of "
           "fixing it is plate-and-screw fixation, called internal fixation because the hardware stays inside the arm. "
           "The surgeon makes a cut and moves the muscle aside to reach the bone, lines the pieces up and holds them in "
           "position, lays a metal plate along the bone across the break, and puts screws through the plate's holes into "
           "the bone on both sides of the break. New bone then grows across the break over the months, and the plate "
           "helps hold it steady while it does. Real operations differ (the approach, the plate and what is done "
           "afterwards depend on the break and the surgeon), and the video simplifies: it skips steps like "
           "checking the position with X-ray imaging during the operation and closing the cut. This video shows one common method; it is not medical advice.",
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/adult-forearm-fractures/",
                "https://surgeryreference.aofoundation.org/orthopedic-trauma/adult-trauma/forearm-shaft/further-reading/principles-underlying-forearm-shaft-fracture-treatment"],
    "caption_extra": "Save this for your ortho exam, and follow for the next one 👀", "experiment": EXPERIMENT,
    "value": True, "goal": "study",
    "scene": "parts", "line_gap": 0.30, "caption_clear": True, "skip_intro": True,
    "speed": 1.1, "type_tail": 0.22, "outro_seconds": 0.7,
}


def hook_copies(q, repin):
    """The hook montage plays copies of the type shots ("hook_shows", each "of" its type) whose label pin sits lower
    on the bone, so the yellow labels land below the big title (as fmt-types-104)."""
    out = {}
    for t in q["types"]:
        if t["name"] in q["flash"] and t["name"] in repin:
            pin, zoom, focus = repin[t["name"]]
            out[t["name"] + "_hook"] = {"of": t["name"], "label": t["label"], "sound": t["sound"], "repin": True,
                                        "show": {**t["show"], "pin": xyz(*pin), "zoom": zoom, "focus": xyz(*focus)}}
    q["hook_shows"] = out
    q["flash"] = [n + "_hook" if n in repin else n for n in q["flash"]]


HOOK_FOCUS = add(BREAK, (0.0, 0.0, 0.085))   # aimed above the break, so the bones sit low on screen, under the big title
HOOK_PIN = add(BREAK, (0.012, -0.012, -0.012))
REPIN = {n: (HOOK_PIN, 1.35, HOOK_FOCUS) for n in ITEM["flash"]}
if REPIN:
    hook_copies(ITEM, REPIN)


def main():
    keys = ("id", "scene", "for", "experiment", "title", "question", "hook", "hook_title", "intro", "flash", "flash_close",
            "types", "outro", "grid_title", "why", "hashtags", "sources", "credit", "send", "music", "caption_extra",
            "goal", "value", "line_gap", "caption_clear", "skip_intro", "end_seconds", "speed", "type_tail",
            "outro_seconds", "hook_shows")
    item = {k: copy.deepcopy(ITEM[k]) for k in keys if k in ITEM}
    (BANK / "fix_radius.json").write_text(json.dumps([item], indent=1, ensure_ascii=False) + "\n")
    print(item["id"])


if __name__ == "__main__":
    main()
