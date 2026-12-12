"""Writes "Never Mix Them Up Again" #33-#34 (fmt-types-88, 89) into banks/types/: two value videos from the Dec 10
push (~/virality-research/anatomy-value-videos-dec2026.md: a WHOLE exam set on real 3D bones, something changing every
2-3 s, the closing chart as the study sheet).

    python scripts/value_c_bank.py

fmt-types-88 (#33): ilium vs ischium vs pubis: the hip bone is really 3 bones (10 terms in 7 steps, model "pelvis").
The atlas hip bone is one mesh, so each of the three bones is painted on it with an organ "region" (render/
types_scene.py: a colour within R of a set of seed points). The seeds are the centres of spheres that cover one bone's
surface and none of the others' (a greedy cover of the surface, computed Dec 10 from the mesh read in Blender under the
studio lock). The three bones are split the way atlases draw them, by the Y of the socket seen from the side: from
the socket's centre (the fitted centre of the femur's head, [-0.0836, 0.0051, 0.8606]) the ilium takes the sector
from 38 to 172 degrees (0 = straight back, 90 = up), the pubis 172 to 250 and the ischium the rest, so the socket is
about 2/5 ilium, 2/5 ischium and 1/5 pubis, the ischial spine is ischium and the two rami meet under the foramen.
Blue = ilium, green = ischium, pink = pubis, in every shot. Landmarks are glowing dots on mesh vertices (the fmt-types-82
technique, scripts/study_f_bank.py). The ileum is a drawn tube (an organ "vessel"): the atlas has no small intestine.

fmt-types-89 (#34): the 5 types of bone (long, short, flat, irregular, sesamoid) plus the finger-bone exam trap, 6 steps,
a sequel to "6 types of joint" (banks/types/joints.json). Each step has its own model so the picture changes with the
type; the example bones glow and nudge one after another (a move group per bone or row).
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study_b_bank import PH, study as _study  # noqa: E402
from study_b_bank import CARPALS, DISTAL, HAND, PROXIMAL, WRIST  # noqa: E402
from writer_bank import BANK, pt, ty  # noqa: E402

PH.update({34: "θˈɜːɾi fˈɔːɹ", 35: "θˈɜːɾi fˈaɪv"})
SEND = "Send this to your lab partner before the practical 📚"


def study(*args, **kw):
    """study_b_bank.study() plus the Dec 10 value-video marks (the studio queue renders and posts these first)."""
    file, q = _study(*args, **kw)
    return file, {**q, "goal": "study", "value": True}


def spot(model, parts, box, at, to=None, orient=(0, 0, 0), zoom=0.55, r=0.005):
    """A glowing dot on a mesh vertex (and the label's pin), sliding to `to` on the pair's second line (study_a_bank's
    spot(), with the 5 mm dot of the Dec 10 writer note)."""
    mv = {"parts": [], "pivot": {"xyz": at}, "keys": [[0, 0, 0, 0]]}
    if to:
        mv["keys2"] = [[0, 0, 0, 0], [0.45, 0, 0, 0] + [round(b - a, 4) for a, b in zip(at, to)]]
    return {"model": model, "parts": parts, "orient": list(orient), "frame": box, "moves": [mv],
            "blobs": [{"name": "Landmark", "at": {"xyz": at, "group": 1}, "size": [r] * 3, "kind": "disc"}],
            "lit": ["Landmark"], "pin": {"xyz": at, "group": 1},
            "focus": {"xyz": [round((a + b) / 2, 4) for a, b in zip(at, to or at)]}, "zoom": zoom, "chart_t": 0.0}


# --- fmt-types-88: the hip bone (model "pelvis"; the right hip bone, x negative; front is -y) ----------------------
HIP_R, HIP_L = "Hip bone.r", "Hip bone.l"
HIPS = [HIP_R, HIP_L]
PELVIS = HIPS + ["Sacrum", "Coccyx", "Vertebra L5"]
P_BOX = [[-0.14, -0.06, 0.79], [0.14, 0.1, 1.02]]
R_BOX = [[-0.14, -0.06, 0.79], [0.0, 0.09, 1.02]]
HIP_LO, HIP_HI = [-0.1349, -0.0561, 0.7973], [-0.0029, 0.0868, 1.0119]  # the right hip bone's box
BLUE, GREEN, PINK = [0.05, 0.22, 0.9], [0.04, 0.5, 0.12], [0.9, 0.07, 0.28]  # ilium, ischium, pubis
NOTE = {"ilium": [110, 160, 255], "ischium": [110, 225, 130], "pubis": [255, 125, 165]}  # the same three, for notes
SOCKET = [-0.0836, 0.0051, 0.8606]  # the centre of the femur's head, fitted to the mesh
ILIUM_SEEDS = [[-0.0767, 0.0021, 0.8954], [-0.1127, -0.0059, 0.9714], [-0.0567, 0.0621, 0.9594],
               [-0.0847, 0.0341, 0.9834], [-0.0687, 0.0341, 0.9274], [-0.1047, -0.0139, 0.9314],
               [-0.1247, -0.0379, 0.9554], [-0.0647, -0.0139, 0.8914], [-0.1167, 0.0141, 1.0034],
               [-0.0807, 0.0221, 0.9394], [-0.0607, 0.0461, 0.9154], [-0.0527, -0.0019, 0.8914],
               [-0.1007, -0.0059, 0.8914], [-0.0847, 0.0141, 0.9034], [-0.0767, 0.0421, 0.9834],
               [-0.0487, -0.0179, 0.8914], [-0.0607, 0.0661, 0.9474], [-0.0687, 0.0101, 0.8994],
               [-0.0607, 0.0141, 0.9034], [-0.1127, 0.0181, 0.8954], [-0.0607, -0.0019, 0.8914],
               [-0.0927, -0.0059, 0.8794], [-0.1527, -0.0339, 0.9834], [-0.1407, -0.0539, 0.9234],
               [-0.0487, -0.0139, 0.8914]]
ISCHIUM_SEEDS = [[-0.0442, 0.0332, 0.8123], [-0.0562, 0.0212, 0.8513], [-0.0292, 0.0062, 0.8153],
                 [-0.0622, 0.0422, 0.8273], [-0.0562, 0.0422, 0.8663], [-0.0772, 0.0332, 0.8603],
                 [-0.0592, 0.0392, 0.8423], [-0.0592, 0.0452, 0.8123], [-0.0592, 0.0272, 0.8363],
                 [-0.0772, 0.0392, 0.8693], [-0.0412, 0.0242, 0.8123], [-0.0202, 0.0062, 0.8183],
                 [-0.0592, 0.0302, 0.8603], [-0.0622, 0.0452, 0.8723], [-0.0532, 0.0182, 0.8483],
                 [-0.0682, 0.0452, 0.8393], [-0.0862, 0.0302, 0.8603], [-0.0202, 0.0002, 0.8033],
                 [-0.0502, 0.0392, 0.8663], [-0.0772, 0.0212, 0.8573], [-0.0682, 0.0452, 0.8723],
                 [-0.0532, 0.0242, 0.8543], [-0.0922, 0.0422, 0.8693], [-0.0442, 0.0182, 0.8513],
                 [-0.0082, 0.0032, 0.8093], [-0.0592, 0.0332, 0.8633]]
PUBIS_SEEDS = [[-0.0396, -0.0273, 0.8542], [-0.0146, -0.0198, 0.8267], [-0.0171, -0.0473, 0.8467],
               [-0.0296, -0.0373, 0.8492], [-0.0096, -0.0323, 0.8367], [-0.0246, -0.0248, 0.8417],
               [-0.0596, -0.0173, 0.8542], [-0.0096, -0.0398, 0.8467], [-0.0521, -0.0098, 0.8517],
               [-0.0546, -0.0298, 0.8542], [-0.0246, -0.0173, 0.8292], [-0.0146, -0.0373, 0.8317],
               [-0.0696, -0.0223, 0.8542], [-0.0371, -0.0198, 0.8542], [-0.0171, -0.0198, 0.8217],
               [-0.0221, -0.0398, 0.8467], [-0.0121, -0.0273, 0.8317], [-0.0646, -0.0023, 0.8542],
               [-0.0371, -0.0298, 0.8567], [-0.0471, -0.0073, 0.8517], [-0.0671, -0.0323, 0.8567],
               [-0.0446, -0.0273, 0.8442], [-0.0521, -0.0348, 0.8567], [-0.0146, -0.0173, 0.8292],
               [-0.0546, -0.0198, 0.8592], [-0.0721, -0.0123, 0.8542], [-0.0246, -0.0198, 0.8217],
               [-0.0121, -0.0348, 0.8417], [-0.0721, -0.0248, 0.8542], [-0.0521, -0.0148, 0.8542],
               [-0.0471, -0.0198, 0.8542], [-0.0396, 0.0002, 0.8567], [-0.0146, -0.0473, 0.8467],
               [-0.0146, -0.0198, 0.8217]]
RADIUS = {"ilium": 0.03, "ischium": 0.018, "pubis": 0.012}
WING, CREST, ASIS = [-0.12025, -0.00377, 0.96329], [-0.09598, 0.02761, 1.01194], [-0.11794, -0.05607, 0.94513]
ISCH_BODY, TUBEROSITY = [-0.08142, 0.03114, 0.853], [-0.04638, 0.04438, 0.80067]
SUP_RAMUS, SYMPHYSIS = [-0.0377, -0.03591, 0.85906], [0.0, -0.05, 0.838]
FLOOR, FORAMEN = [-0.06305, 0.01504, 0.87229], [-0.033, 0.0, 0.838]
RIM = {"ilium": [-0.097, -0.00152, 0.88607], "ischium": [-0.08142, 0.03114, 0.853], "pubis": [-0.07183, -0.01886, 0.85595]}
RING = {"ischium": [-0.04556, 0.02193, 0.81746], "pubis": [-0.01632, -0.03087, 0.828]}  # either side of the foramen


def on_hip(xyz):
    """A body point as fractions of the right hip bone's box (a note's pin has to name a part)."""
    return pt(HIP_R, [round((v - lo) / (hi - lo), 3) for v, lo, hi in zip(xyz, HIP_LO, HIP_HI)])


def painted(show, bone, seeds, rgb, keys=None, **organ):
    """The show with one of the three bones painted on the hip bones in its colour, flooding in from the seeds; every
    bone in the organ block's bone material, the hip bones subdivided so the colour's edge is smooth."""
    hips = [p for p in show["parts"] if p in HIPS]
    both = seeds + ([[-x, y, z] for x, y, z in seeds] if HIP_L in hips else [])
    reg = {"parts": hips, "seeds": [{"xyz": s} for s in both], "keys": keys or [[0.0, 0.0], [0.6, RADIUS[bone]]],
           "dead": rgb, "soft": 0.003}
    return {**show, "smooth": hips, "organ": {"tissue": {p: "bone" for p in show["parts"]}, "regions": [reg], **organ}}


def tag(bone, when, place, pin):
    return {"text": bone.upper(), "when": when, "pins": [on_hip(pin)], "place": place, "color": NOTE[bone]}


ILIUM_SHOW = painted({"model": "pelvis", "parts": PELVIS, "orient": [12, 0, -35], "frame": P_BOX, "pin": on_hip(WING),
                      "focus": {"xyz": [-0.06, 0.0, 0.95]}, "zoom": 0.7, "chart_t": 1.5},
                     "ilium", ILIUM_SEEDS, BLUE)
CREST_SHOW = painted(spot("pelvis", PELVIS, P_BOX, CREST, ASIS, orient=(8, 0, -40), zoom=0.5),
                     "ilium", ILIUM_SEEDS, BLUE, keys=[[0.0, RADIUS["ilium"]]])
ISCHIUM_SHOW = painted({**spot("pelvis", [HIP_R], R_BOX, ISCH_BODY, TUBEROSITY, orient=(0, 0, 115), zoom=0.5),
                        "chart_t": 1.5}, "ischium", ISCHIUM_SEEDS, GREEN)
PUBIS_SHOW = painted({**spot("pelvis", PELVIS, P_BOX, SUP_RAMUS, SYMPHYSIS, orient=(5, 0, -12), zoom=0.5),
                      "chart_t": 1.5}, "pubis", PUBIS_SEEDS, PINK)
# the socket: the thigh bone see-through and swinging in it, a dot on the socket's floor, then the three bones
# named around its rim (seen from the outer side the front is on the right: ilium above, pubis front, ischium back)
ACETABULUM_SHOW = {
    "model": "thigh", "parts": [HIP_R, "Femur.r"], "orient": [0, 0, 75], "frame": [[-0.16, -0.06, 0.74], [0.0, 0.09, 0.96]],
    "moves": [{"parts": [], "pivot": {"xyz": FLOOR}, "keys": [[0, 0, 0, 0]]},
              {"parts": ["Femur.r"], "pivot": {"xyz": SOCKET},
               "keys": [[0, 0, 0, 0], [1.2, -22, 0, 0], [2.4, 0, 0, 0], [3.6, -22, 0, 0], [4.8, 0, 0, 0]]}],
    "blobs": [{"name": "Landmark", "at": {"xyz": FLOOR, "group": 1}, "size": [0.005] * 3, "kind": "disc"}],
    "lit": ["Landmark"], "ghost": ["Femur.r"], "ghost_alpha": 0.25, "pin": {"xyz": FLOOR, "group": 1},
    "focus": {"xyz": SOCKET}, "zoom": 0.5, "chart_t": 0.0,
    "organ": {"notes": [tag("ilium", ["L2", "END"], [520, 470], RIM["ilium"]),
                        tag("pubis", ["L2+0.4", "END"], [750, 1090], RIM["pubis"]),
                        tag("ischium", ["L2+0.8", "END"], [290, 1090], RIM["ischium"])]}}
OBTURATOR_SHOW = {**spot("pelvis", [HIP_R], R_BOX, FORAMEN, orient=(-20, 0, 40), zoom=0.5, r=0.006),
                  "organ": {"notes": [tag("ischium", ["L2+0.9", "END"], [290, 1090], RING["ischium"]),
                                      tag("pubis", ["L2+1.5", "END"], [750, 1090], RING["pubis"])]}}


def coil():
    """The ileum, drawn: a tube folded back and forth in front of the sacrum, between the two iliac wings, ending at
    the lower right (the right iliac fossa, where the real ileum joins the large intestine). The first point is that
    end, so the tube grows out of it."""
    rows = [(0.936, -0.058, 0.05), (0.964, 0.05, -0.05), (0.992, -0.05, 0.05), (1.02, 0.05, -0.04)]  # z, from x, to x
    pts = [[-0.074, -0.04, 0.922]]
    for i, (z, x0, x1) in enumerate(rows):
        for k in range(9):
            x = x0 + (x1 - x0) * k / 8
            pts.append([round(x, 4), round(-0.047 + 0.004 * math.sin(40 * x + i), 4), round(z + 0.003 * math.sin(55 * x), 4)])
        if i + 1 < len(rows):  # a half-circle up to the next row
            for k in range(1, 6):
                a = math.pi * k / 6
                side = 1 if x1 > x0 else -1
                pts.append([round(x1 + side * 0.014 * math.sin(a), 4), -0.047, round(z + 0.014 * (1 - math.cos(a)), 4)])
    return pts


COIL_AT = [0.0, -0.058, 0.964]  # on the front of the drawn ileum
S_BOX = [[-0.14, -0.065, 0.79], [0.14, 0.1, 1.04]]
SPELLING_SHOW = painted(
    {"model": "pelvis", "parts": PELVIS, "orient": [5, 0, -15], "frame": S_BOX,
     "moves": [{"parts": [], "pivot": {"xyz": WING}, "keys": [[0, 0, 0, 0]],
                "keys2": [[0, 0, 0, 0], [0.45, 0, 0, 0] + [round(b - a, 4) for a, b in zip(WING, COIL_AT)]]}],
     "pin": {"xyz": WING, "group": 1}, "focus": {"xyz": [-0.03, -0.02, 0.95]}, "zoom": 0.8, "chart_t": "END"},
    "ilium", ILIUM_SEEDS, BLUE, keys=[[0.0, RADIUS["ilium"]]],
    vessels=[{"name": "Ileum", "pts": coil(), "r": [0.011, 0.011], "kind": "mucosa",
              "grow": [["L2-0.2", 0.0], ["L2+0.5", 1.0]]}])

IL, ISC, ISCL = "[Ilium](ˈɪliəm)", "[Ischium](ˈɪskiəm)", "[ischial](ˈɪskiəl)"
PUB, ACE = "[Pubis](pjˈuːbɪs)", "[Acetabulum](ˌæsətˈæbjʊləm)"
OBT, FOR = "[Obturator](ˈɑːbtəɹˌeɪtɚ)", "[foramen](fɔːɹˈeɪmən)"

HIP = study(
    "fmt-types-88", "hip_bone", 33, "Ilium", "Ischium",
    f"{IL} versus [ischium](ˈɪskiəm) versus [pubis](pjˈuːbɪs). You'll never mix them up again.",
    "Ilium vs ischium vs pubis: the hip bone is 3 bones, in 7 steps you'll never mix up",
    "Your hip bone is 3 bones. 10 terms, 7 steps.", [
        ty("ilium", "ILIUM", ["Ilium", "big upper wing"], "none",
           [f"{IL}. The big upper wing of your hip bone."], ILIUM_SHOW),
        ty("crest", "ILIAC CREST", ["Iliac crest, ASIS", "top edge, front point"], "none",
           ["Iliac crest. The curved top edge, where your hands rest on your hips.",
            "[ASIS](ˌeɪˌɛsˌaɪˈɛs), the anterior superior iliac spine. The front tip of the crest."],
           CREST_SHOW) | {"label2": "ASIS"},
        ty("ischium", "ISCHIUM", ["Ischium", "rear, lower: sit bones"], "none",
           [f"{ISC}. The lower rear part of your hip bone.",
            f"Sit bones. Each {ISCL} tuberosity takes your weight when you sit."], ISCHIUM_SHOW) | {"label2": "SIT BONES"},
        ty("pubis", "PUBIS", ["Pubis", "front: 2 sides meet"], "none",
           [f"{PUB}. The lower front part of your hip bone.",
            "Pubic [symphysis](sˈɪmfəsɪs). The joint between your left and right pubic bones."],
           PUBIS_SHOW) | {"label2": "PUBIC SYMPHYSIS"},
        ty("acetabulum", "ACETABULUM", ["Acetabulum", "socket: all 3 meet"], "none",
           [f"{ACE}. The socket for the ball of your thigh bone.",
            "All three bones meet in it, and fuse in your teens."], ACETABULUM_SHOW),
        ty("obturator", "OBTURATOR", ["Obturator", "foramen: the big hole"], "none",
           [f"{OBT} {FOR}. The big hole near the bottom.",
            "[Foramen](fɔːɹˈeɪmən) means hole. Only the ischium and pubis ring it."],
           OBTURATOR_SHOW) | {"label2": "FORAMEN = HOLE"},
        ty("spelling", "ILIUM = HIP BONE", ["Ilium vs ileum", "I = hip, E = intestine"], "none",
           ["Ilium, with an I in the middle, is your hip bone.",
            "[Ileum](ˈɪliəm), with an E in the middle, is the last part of your small intestine.",
            "Trick: hip has an I. Eat has an E."],
           SPELLING_SHOW) | {"label2": "ILEUM = INTESTINE"},
    ], ["ilium", "ischium", "pubis", "acetabulum"], "Which one did you always mix up?",
    "Each hip bone (os coxae) is formed by three bones, the ilium, ischium and pubis, that fuse into one during the "
    "teenage years; all three meet in the acetabulum, the deep socket that holds the head of the femur. Ilium: the "
    "large, fan-shaped upper part, the largest of the three; it joins the sacrum at the sacroiliac joint. Iliac "
    "crest: the curved upper border of the ilium, where the hands rest on the hips. ASIS (anterior superior iliac "
    "spine): the front end of the iliac crest, a point that can be felt under the skin. Ischium: the "
    "posteroinferior part; its ischial tuberosity (the sit bone) carries the body's weight when sitting. Pubis: the "
    "anterior part; the two pubic bones join at the pubic symphysis, a cartilaginous joint in the midline. "
    "Obturator foramen: the large opening in the lower hip bone, bounded by the pubis and the ischium only "
    "(foramen is Latin for hole). Spelling trap: the ilium (with an i) is the hip bone; the ileum (with an e) is "
    "the last and longest part of the small intestine. In this video the ileum is a simplified drawing.",
    ["https://openstax.org/books/anatomy-and-physiology-2e/pages/8-3-the-pelvic-girdle-and-pelvis",
     "https://teachmeanatomy.info/pelvis/bones/hip-bone/",
     "https://openstax.org/books/anatomy-and-physiology-2e/pages/23-5-the-small-and-large-intestines"],
    "lofi-4",
    "A&P, nursing, PT and pre-med students before a bone practical, where ilium vs ischium vs pubis (and the "
    "ilium vs ileum spelling) are classic lost points. They send it to their lab partner before the practical "
    "(help: the hip bone painted as its three bones, a trick for the ischium and the one-letter spelling trap), "
    "and the closing chart is a study sheet worth saving.",
    send=SEND, hook_title="ILIUM VS ISCHIUM VS PUBIS", grid_title="THE HIP BONE IS 3 BONES",
    question="Ilium vs ischium vs pubis. Which one did you always mix up?",
    caption_first="Your hip bone is really 3 bones: ilium vs ischium vs pubis, for your practical 🦴")


# --- fmt-types-89: the 5 types of bone ------------------------------------------------------------------------------
def nudge(groups, step=0.7, start=1.0, d=(0, 0, 0)):
    """One move group per example bone (or row): each slides out and back in turn, `step` seconds apart, so the lit
    bones answer the voice one after another."""
    out = []
    for i, parts in enumerate(groups):
        t = start + i * step
        out.append({"parts": parts, "pivot": {"xyz": [0, 0, 0]},
                    "keys": [[0, 0, 0, 0, 0, 0, 0], [t, 0, 0, 0, 0, 0, 0], [t + 0.25, 0, 0, 0, *d],
                             [t + 0.6, 0, 0, 0, 0, 0, 0]]})
    return out


FINGERS = {f: [f"{p} phalanx of {f} finger of hand.r" for p in ("Proximal", "Middle", "Distal")
              if not (f == "first" and p == "Middle")] for f in ("first", "second", "third", "fourth", "fifth")}
PHALANGES = [p for ps in FINGERS.values() for p in ps]
HAND_ALL = ["Radius.r", "Ulna.r"] + list(CARPALS) + [
    f"{w} metacarpal bone.r" for w in ("First", "Second", "Third", "Fourth", "Fifth")] + PHALANGES
KNEE_PIVOT = [-0.088, 0.028, 0.455]
VERTEBRAE = [f"Vertebra {v}" for v in ["C3", "C4", "C5", "C6", "C7"] + [f"T{i}" for i in range(1, 13)] +
             [f"L{i}" for i in range(1, 6)]] + ["Atlas (C1)", "Axis (C2)"]
RIBS = [f"{w} rib.{s}" for w in ("First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth",
                                 "Tenth", "Eleventh", "Twelfth") for s in "lr"]
STERNUM = ["Manubrium of sternum", "Body of sternum", "Xiphoid process"]

LONG_SHOW = {
    "model": "thigh", "parts": ["Hip bone.r", "Femur.r", "Tibia.r", "Fibula.r"], "orient": [0, 0, 30],
    "frame": [[-0.16, -0.06, 0.42], [0.0, 0.09, 1.02]],
    "moves": [{"parts": ["Femur.r", "Tibia.r", "Fibula.r"],
               "pivot": {"fit": "Femur.r", "at": [0.85, 0.4, 0.97], "r": 0.022},
               "keys": [[0, 0, 0, 0], [0.6, -35, 0, 0], [1.4, 0, 15, 0], [2.2, 20, 0, 0], [3.0, 0, 0, 0],
                        [3.8, -35, 0, 0], [4.6, 0, 0, 0]]}],
    "lit": ["Femur.r"], "pin": pt("Femur.r", [0.5, 0.0, 0.5]), "focus": pt("Femur.r", [0.5, 0.5, 0.5]),
    "zoom": 0.6, "chart_t": 0.5}
TRAP_SHOW = {
    "model": "forearm", "parts": HAND_ALL, "orient": [0, 180, 0], "frame": [[-0.33, -0.06, 0.62], [-0.17, 0.02, 0.88]],
    "moves": nudge(list(FINGERS.values()), step=0.8, start=1.2, d=(0, -0.012, 0)),
    "lit": PHALANGES, "pin": pt(FINGERS["third"][0], [0.5, 0.0, 0.5]), "focus": pt(FINGERS["third"][0], [0.5, 0.5, 0.5]),
    "zoom": 0.6, "chart_t": 0.0}
SHORT_SHOW = {
    "model": "forearm", "parts": HAND, "orient": [0, 180, 0], "frame": WRIST,
    "moves": nudge([PROXIMAL, DISTAL], step=1.4, start=1.2, d=(0.006, 0, 0)),
    "lit": list(CARPALS), "pin": pt("Capitate bone.r", [0.5, 0.0, 0.5]), "focus": pt("Capitate bone.r", [0.5, 0.5, 0.5]),
    "zoom": 0.5, "chart_t": 0.0, "chart_frame": [[-0.3, -0.04, 0.815], [-0.235, 0.0, 0.875]]}
FLAT_SHOW = {
    "model": "chest", "parts": STERNUM + RIBS, "orient": [0, 0, 20],
    "moves": nudge([STERNUM, [r for r in RIBS if r.endswith("r")], [r for r in RIBS if r.endswith("l")]],
                   step=1.3, start=1.0, d=(0, -0.012, 0)),
    "lit": STERNUM + RIBS, "pin": pt("Fourth rib.r", [0.5, 0.0, 0.5]), "focus": pt("Body of sternum", [0.5, 0.5, 0.5]),
    "zoom": 0.9, "chart_t": 0.0}
IRREGULAR_SHOW = {
    "model": "spine", "parts": VERTEBRAE, "orient": [0, 0, 90],
    "moves": nudge([["Atlas (C1)", "Axis (C2)"] + [f"Vertebra C{i}" for i in range(3, 8)],
                    [f"Vertebra T{i}" for i in range(1, 13)], [f"Vertebra L{i}" for i in range(1, 6)]],
                   step=1.2, start=1.0, d=(0, -0.012, 0)),
    "lit": VERTEBRAE, "pin": pt("Vertebra L3", [0.5, 1.0, 0.5]), "focus": pt("Vertebra L1", [0.5, 0.5, 0.5]),
    "zoom": 0.6, "chart_t": 0.0}
SESAMOID_SHOW = {
    "model": "knee", "parts": ["Femur.r", "Tibia.r", "Fibula.r", "Patella.r"], "orient": [0, 0, 70],
    "frame": [[-0.14, -0.03, 0.26], [-0.03, 0.07, 0.62]],
    "moves": [{"parts": ["Tibia.r", "Fibula.r"], "pivot": {"xyz": KNEE_PIVOT},
               "keys": [[0, 0, 0, 0], [0.8, 85, 0, 0], [1.8, 0, 0, 0], [2.8, 85, 0, 0], [3.8, 0, 0, 0]]},
              {"parts": ["Patella.r"], "pivot": {"xyz": KNEE_PIVOT},
               "keys": [[0, 0, 0, 0], [0.8, 40, 0, 0], [1.8, 0, 0, 0], [2.8, 40, 0, 0], [3.8, 0, 0, 0]]}],
    "lit": ["Patella.r"], "pin": pt("Patella.r", [0.5, 0.0, 0.5]), "focus": pt("Patella.r", [0.5, 0.5, 0.5]),
    "zoom": 0.6, "chart_t": 0.0}

SES = "[Sesamoid](sˈɛsəmɔɪd)"
BONES = study(
    "fmt-types-89", "bone_types", 34, "Long", "Sesamoid",
    f"Long, short, flat, irregular, {'[sesamoid](sˈɛsəmɔɪd)'}. You'll never mix them up again.",
    "The 5 types of bone and 1 exam trap, in 6 steps you'll never mix up",
    "5 bone shapes and 1 exam trap, in 6 parts.", [
        ty("long", "LONG BONES", ["Long", "femur: a lever"], "none",
           ["Long bones. Longer than they are wide, like your thigh bone.",
            "They work as levers when muscles pull."], LONG_SHOW),
        ty("trap", "EXAM TRAP", ["Exam trap", "fingers are long"], "none",
           ["Exam trap: your finger bones are long bones too.",
            "The classes are about shape, not size."], TRAP_SHOW),
        ty("short", "SHORT BONES", ["Short", "cubes: wrist"], "none",
           ["Short bones. About as wide as they are long, like little cubes.",
            "Your wrist has eight, for stability and a little movement."], SHORT_SHOW),
        ty("flat", "FLAT BONES", ["Flat", "plates: sternum, ribs"], "none",
           ["Flat bones. Thin plates that shield what's underneath.",
            "Your breastbone, your ribs, the roof of your skull."], FLAT_SHOW),
        ty("irregular", "IRREGULAR BONES", ["Irregular", "fits none: vertebrae"], "none",
           ["Irregular bones. Shapes that fit no other group.", "Every vertebra is one."], IRREGULAR_SHOW),
        ty("sesamoid", "SESAMOID BONES", ["Sesamoid", "in a tendon: kneecap"], "none",
           [f"{SES} bones. Small bones that form inside a tendon.",
            "Your kneecap is the biggest one.", f"{SES} means shaped like a [sesame](sˈɛsəmi) seed."], SESAMOID_SHOW),
    ], ["long", "short", "flat", "irregular", "sesamoid"], "Which type did you always mix up?",
    "Bones are classified by shape into five main groups. Long bones are longer than they are wide, with a shaft and two "
    "ends; they act as levers (the femur, and also the bones of the fingers). Short bones are about as long as they are "
    "wide, cube-like, and add stability and some limited motion (the carpals of the wrist and the tarsals of the ankle). "
    "Flat bones are thin and often curved, and protect organs (the sternum, the ribs and the bones of the skull roof). "
    "Irregular bones have shapes that fit none of the other groups (the vertebrae). Sesamoid bones are small bones "
    "that develop within a tendon; the patella is the largest, and the name means sesame-seed-like. Exam trap: the "
    "classification is by shape, not size, so the finger bones (phalanges) are long bones.",
    ["https://openstax.org/books/anatomy-and-physiology-2e/pages/6-3-bone-structure",
     "https://www.ncbi.nlm.nih.gov/books/NBK541119/",
     "https://teachmeanatomy.info/the-basics/bones/"],
    "lofi-4",
    "A&P and nursing students in the first weeks of the skeletal unit, where the five bone classes and the "
    "finger-bone trap are early exam questions. They send it to their study group (help: one example bone lit per "
    "type on a real 3D skeleton, and the closing chart is a one-screen study sheet worth saving).",
    send=SEND.replace("lab partner before the practical", "study group before the exam"),
    hook_title="5 TYPES OF BONE", grid_title="THE 5 TYPES OF BONE",
    question="5 types of bone. Which one did you always mix up?",
    caption_first="The 5 types of bone, with the exam trap, for your A&P exam 🦴")

BONES = (BONES[0], {**BONES[1], "caption_clear": True})  # Dec 12: the subject ends 50 px above the caption band (anatomy/types.py clear_spec)
ITEMS = [HIP, BONES]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
