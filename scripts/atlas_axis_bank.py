"""Writes "Never Mix Them Up Again" #42 (fmt-types-102, atlas vs axis) into banks/types/atlas_axis.json: a value
video (a whole exam set on real 3D bones, something moving every 2-3 s, the closing chart as the study sheet), from
the Dec 10 research list (~/virality-research/anatomy-value-videos-dec2026.md, item 13: "Atlas vs axis: the 'yes'
and 'no' joints").

    python scripts/atlas_axis_bank.py

6 parts: the atlas (C1) holding up the skull, the axis (C2) with the alphabet trick, the "yes" joint (the skull nods
on the atlas), the "no" joint (the skull and atlas turn together on the axis), the dens (C2's peg; the exam trap: it
belongs to C2, and the atlas is a ring with no body), and C7, the bump you can feel at the base of your neck.

Model "neck" (the skull, C1-T6, the right girdle and trapezius), in body coordinates: x more negative toward the
right side, y more negative toward the front, z up. Points were read from the meshes (Blender, Dec 13, under the
studio lock; /tmp/wr42/measure.py): COND, the middle of the two occipital condyles (where the skull sits on the
atlas); DENS, the middle of the dens's top 12 mm, and the axis's turning line runs straight up through it; C67, the
top front of C7's body (the neck bends forward above it in the C7 beat).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study_b_bank import PH, study as _study  # noqa: E402
from value_b_bank import compact, xyz  # noqa: E402
from writer_bank import BANK, pt, ty  # noqa: E402

PH.update({42: "fˈɔːɹɾi tˈuː", 43: "fˈɔːɹɾi θɹˈiː"})
SEND = "Send this to the lab partner who mixes up atlas and axis 📚"


def study(*args, **kw):
    file, q = _study(*args, **kw)
    return file, {**q, "goal": "study", "value": True}


# --- measured points (Blender, Dec 13) ------------------------------------------------------------------------------
COND = [0.0, 0.0265, 1.556]   # the two condyles' lowest points: (0.0192, 0.0257, 1.5554), (-0.0181, 0.0272, 1.5555)
DENS = [0.0, 0.0082, 1.5456]  # tip (0, 0.0092, 1.5514); the axis box is y -0.0004 to 0.0524
C67 = [0.0, 0.012, 1.466]     # C7 box: y 0.0069 to 0.0772, z 1.4385 to 1.4655
NECK_BOX = [[-0.075, -0.09, 1.42], [0.075, 0.105, 1.71]]  # the whole skull and the neck down to T1
RING_BOX = [[-0.045, -0.005, 1.49], [0.045, 0.055, 1.556]]  # C1-C3 close

SKULL = ["Ethmoid bone", "Frontal bone", "Lacrimal bone.l", "Lacrimal bone.r", "Mandible", "Maxilla.l", "Maxilla.r",
         "Nasal bone.l", "Nasal bone.r", "Occipital bone", "Palatine bone.l", "Palatine bone.r", "Parietal bone.l",
         "Parietal bone.r", "Sphenoid bone", "Temporal bone.l", "Temporal bone.r", "Vomer", "Zygomatic bone.l",
         "Zygomatic bone.r"]
C1, C2, C7 = "Atlas (C1)", "Axis (C2)", "Vertebra C7"
LOWER = [f"Vertebra C{i}" for i in range(3, 8)] + ["Vertebra T1", "Vertebra T2"]
NECK = SKULL + [C1, C2] + LOWER
CREAM, BLUE, GOLD, WHITE = [255, 220, 120], [120, 200, 255], [255, 200, 90], [235, 235, 235]


def keys(stops, axis):
    """[(t, degrees)] about one body axis (0 x: nod, 2 z: turn) as the scene's [t, rx, ry, rz] keys."""
    out = []
    for t, a in stops:
        k = [round(t, 2), 0, 0, 0]
        k[1 + axis] = a
        out.append(k)
    return out


def lift(stops):
    """[(t, metres up)] as slide-only keys [t, 0, 0, 0, 0, 0, dz]."""
    return [[round(t, 2), 0, 0, 0, 0, 0, round(dz, 4)] for t, dz in stops]


def note(text, when, pin, place, color):
    return {"text": text, "when": list(when), "pins": [pin], "place": list(place), "color": list(color)}


def shot(parts, moves, orient, box, lit, pin, focus, zoom, notes=(), chart_t=1.6, **extra):
    s = {"model": "neck", "parts": parts, "orient": list(orient), "frame": box, "moves": moves, "lit": list(lit),
         "pin": pin, "focus": focus, "zoom": zoom, "chart_t": chart_t, **extra}
    if notes:
        s["organ"] = {"notes": list(notes)}
    return s


BACK = (0, 0, 180)        # from behind: the skull's base, the atlas's back arch and the axis's big spine
BACK_HIGH = (25, 0, 160)  # from behind and above, a little to the side
DOWN = (55, 0, 180)       # from behind and well above: down into the atlas's ring, the lit peg inside it
SIDE = (0, 0, 90)         # from the patient's left side
C1_PIN = pt(C1, [0.5, 1.0, 0.5])
C2_PIN = pt(C2, [0.5, 1.0, 0.4])
DENS_PIN = pt(C2, [0.5, 0.16, 0.95])  # the dens: the front of the axis box (y 0.16), at the top
C7_PIN = pt(C7, [0.5, 1.0, 0.5])
OCC_PIN = pt("Occipital bone", [0.5, 1.0, 0.2])

# 1. the atlas: the skull lifts off and settles back onto it (it holds the skull up)
ATLAS = shot(NECK, [{"parts": SKULL, "pivot": xyz(COND),
                     "keys": lift([(0, 0), (0.4, 0), (1.2, 0.03), (2.4, 0.03), (3.4, 0)])}],
             BACK, NECK_BOX, [C1], C1_PIN, xyz(COND), 0.8,
             [note("ATLAS = C1", ["L0+0.5", "END"], C1_PIN, [540, 1060], CREAM)])
# 2. the axis: lit below it, then the skull and atlas give a small turn on it
AXIS = shot(NECK, [{"parts": SKULL + [C1], "pivot": xyz(DENS),
                    "keys": keys([(0, 0), (1.6, 0), (2.6, 25), (3.6, 25), (4.6, 0)], 2)}],
            BACK, NECK_BOX, [C2], C2_PIN, xyz(DENS), 0.8,
            [note("AXIS = C2", ["L0+0.5", "L1"], C2_PIN, [540, 1060], BLUE),
             note("A BEFORE X: C1, C2", ["L1+0.5", "END"], C2_PIN, [540, 1060], WHITE)])
# 3. the "yes" joint: the skull nods on the atlas, twice
YES = shot(NECK, [{"parts": SKULL, "pivot": xyz(COND),
                   "keys": keys([(0, 0), (0.4, 0), (1.0, 18), (1.6, -8), (2.2, 18), (2.8, -8), (3.4, 0)], 0)}],
           SIDE, NECK_BOX, [C1, "Occipital bone"], OCC_PIN, xyz(COND), 0.85,
           [note("SKULL ON C1", ["L0+0.5", "END"], C1_PIN, [540, 1060], CREAM)])
# 4. the "no" joint: the skull and the atlas turn together on the axis, left then right
NO = shot(NECK, [{"parts": SKULL + [C1], "pivot": xyz(DENS),
                  "keys": keys([(0, 0), (0.4, 0), (1.3, 35), (2.0, 35), (3.2, -35), (3.9, -35), (5.0, 0),
                                (6.0, 0), (6.8, 30), (7.8, 0)], 2)}],
          BACK_HIGH, NECK_BOX, [C1, C2], C2_PIN, xyz(DENS), 0.85,
          [note("C1 TURNS ON C2", ["L0+0.5", "END"], C1_PIN, [540, 1060], BLUE)])
# 5. the dens: the skull gone, seen from above: the atlas's ring turning around C2's lit peg (a see-through atlas
#    didn't read as a ring in the first stills)
DENS_SHOT = shot([C1, C2, "Vertebra C3"], [{"parts": [C1], "pivot": xyz(DENS),
                                            "keys": keys([(0, 0), (0.6, 0), (1.6, 35), (2.6, -35), (3.6, 0),
                                                          (5.0, 0), (6.0, 30), (7.0, 0)], 2)}],
                 DOWN, RING_BOX, [C2], DENS_PIN, xyz(DENS), 0.55,
                 [note("DENS (C2)", ["L0+0.5", "L1"], DENS_PIN, [540, 1060], BLUE),
                  note("NO BODY: A RING", ["L1+0.5", "END"], C1_PIN, [540, 1060], CREAM)])
# 6. C7: the neck bends forward above C7 and its spine stands out at the base of the neck
C7_SHOT = shot(NECK, [{"parts": SKULL + [C1, C2] + [f"Vertebra C{i}" for i in range(3, 7)], "pivot": xyz(C67),
                       "keys": keys([(0, 0), (1.8, 0), (3.0, 30), (5.0, 30), (6.0, 0)], 0)}],
               SIDE, NECK_BOX, [C7], C7_PIN, pt(C7, [0.5, 0.8, 0.5]), 0.85,
               [note("THE BUMP: USUALLY C7", ["L0+0.5", "END"], C7_PIN, [540, 1060], GOLD)])

WHY = ("The atlas (C1) is the first cervical vertebra; it supports the skull and is named after the Titan Atlas, who "
       "held up the sky in Greek myth. The axis (C2) is the second cervical vertebra. The atlanto-occipital joint, "
       "between the occipital condyles of the skull and the atlas, mainly allows nodding (flexion and extension: the "
       "'yes' joint). The atlantoaxial joint, between the atlas and the axis, mainly allows rotation (the 'no' joint) "
       "and accounts for about half of the rotation of the neck. The dens (odontoid process) is a tooth-like peg that "
       "projects up from the body of the axis; the atlas pivots around it. The atlas has no vertebral body and no "
       "spinous process: it is a ring of two arches and two lateral masses, and the dens sits in the front of that "
       "ring. C7, the vertebra prominens, has a long spinous process that is usually the bump you can feel at the "
       "base of the neck; bending the head forward makes it stand out.")
WHO = ("A&P, nursing, PT, chiropractic and kinesiology students before a bone practical (atlas vs axis and the dens "
       "are classic practical swaps), plus anyone curious how their head nods and turns. They send it to the lab "
       "partner who mixes up atlas and axis (help: each joint is shown moving on real bones, with a trick and the "
       "exam trap), and the closing chart is a study sheet worth saving.")

ITEM = study(
    "fmt-types-102", "atlas_axis", 42, "Atlas", "Axis",
    "Atlas versus axis. You'll never mix them up again.",
    "Atlas vs axis: 6 neck facts you'll never mix up again",
    "6 neck facts, and 1 exam trap.", [
        ty("atlas", "ATLAS (C1)", ["Atlas", "C1, holds the skull"], "none",
           ["Atlas. The top bone of your neck, [C1](sˈiː wˈʌn).",
            "It holds up your skull, like the Titan Atlas held up the sky."], ATLAS),
        ty("axis", "AXIS (C2)", ["Axis", "C2, the pivot"], "none",
           ["Axis. The bone just under the atlas, [C2](sˈiː tˈuː).",
            "Memory trick: atlas comes before axis, like the alphabet."], AXIS),
        ty("yes", "YES JOINT", ["Yes joint", "skull nods on C1"], "none",
           ["Yes joint. Your skull nods on the atlas.",
            "Real name: the [atlanto-occipital](ˌætlæntoʊ ɑːksˈɪpɪɾəl) joint."], YES),
        ty("no", "NO JOINT", ["No joint", "C1 turns on C2"], "none",
           ["No joint. Your skull and atlas turn together on the axis.",
            "About half of the turning in your neck happens right here.",
            "Real name: the [atlantoaxial](ˌætlæntoʊˈæksiəl) joint."], NO),
        ty("dens", "DENS", ["Dens", "C2's peg"], "none",
           ["Dens. The peg sticking up from the axis. The atlas turns around it.",
            "Exam trap: the dens belongs to C2, not C1.",
            "The atlas is just a ring, with no body."], DENS_SHOT),
        ty("c7", "C7 BUMP", ["C7", "usually the bump"], "none",
           ["[C7](sˈiː sˈɛvən). Usually the bump you can feel at the base of your neck.",
            "Tip your head forward, and it stands out more."], C7_SHOT),
    ], ["yes", "no", "dens", "c7"], "Which one did you have backwards?",
    WHY,
    ["https://openstax.org/books/anatomy-and-physiology-2e/pages/7-3-the-vertebral-column",
     "https://teachmeanatomy.info/neck/bones/cervical-spine/",
     "https://www.kenhub.com/en/library/anatomy/atlantoaxial-joint"],
    "lofi-2",
    WHO, send=SEND, hook_title="ATLAS VS AXIS", grid_title="ATLAS VS AXIS",
    question="Atlas vs axis. Which one did you have backwards?",
    caption_first="Atlas vs axis and 4 more neck facts, shown moving on real bones, for your exam 🦴",
    line_gap=0.32, flash_close=True, caption_clear=True)

ITEMS = [ITEM]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
