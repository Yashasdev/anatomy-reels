"""Writes "Never Mix Them Up Again" #23 (fmt-types-76) into banks/types/: talus vs calcaneus, all 7 tarsal bones and
the metatarsals. The sequel to the 8 wrist bones (fmt-types-63), same mold as scripts/study_b_bank.py (the confusing
pair as the big title from frame 0, each bone lit on the 3D foot with a memory trick and the exam trap, the closing
chart as a study sheet, a save line and the series follow reason before the send line).

    python scripts/study_d_bank.py

The shots use model "leg" (the right foot, toes toward -y, the lateral side toward -x) and the framings that
rendered well in fmt-types-42 (hurt_ankle_2: orient 90 is the outer side, -80 the inner side), fmt-types-38's foot
(hurt_foot: orient 55 looks down on the top of the foot) and fmt-types-60 (medial_lateral).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study_b_bank import PH, study  # noqa: E402
from writer_bank import BANK, pt, ty  # noqa: E402

PH.update({24: "twˈɛnti fˈɔːɹ"})

TARSALS = ["Talus.r", "Calcaneus.r", "Navicular bone.r", "Cuboid bone.r", "Medial cuneiform bone.r",
           "Intermediate cuneiform bone.r", "Lateral cuneiform bone.r"]
CUNEIFORMS = TARSALS[4:]
METATARSALS = [f"{w} metatarsal bone.r" for w in ("First", "Second", "Third", "Fourth", "Fifth")]
TOES = [f"{p} phalanx of {f} finger of foot.r" for f in ("first", "second", "third", "fourth", "fifth")
        for p in ("Proximal", "Middle", "Distal") if not (p == "Middle" and f in ("first", "fifth"))]
FOOT = ["Tibia.r", "Fibula.r"] + TARSALS + METATARSALS + TOES
SIDE = [[-0.15, -0.135, 0.0], [-0.03, 0.095, 0.2]]   # the ankle and whole foot from the side (fmt-types-42)
TOP = [[-0.14, -0.09, 0.0], [-0.05, 0.02, 0.08]]     # the midfoot from above (fmt-types-38's Lisfranc shot)
WHOLE = [[-0.15, -0.14, 0.0], [-0.03, 0.1, 0.12]]    # the whole foot, turned (fmt-types-57 / 60, less shin)


def foot(lit, pin_part, at, orient, frame=SIDE, zoom=0.45, ghost=("Fibula.r",)):
    """The right foot with one bone (or a group) lit and the camera closing in on it; the fibula see-through so
    the talus shows from the outer side."""
    return {"model": "leg", "parts": FOOT, "orient": list(orient), "frame": frame, "lit": list(lit),
            "ghost": [g for g in ghost if g not in lit], "pin": pt(pin_part, list(at)),
            "focus": pt(pin_part, [0.5, 0.5, 0.5]), "zoom": zoom, "chart_t": 0.0}


TALUS = foot(["Talus.r"], "Talus.r", (0.5, 0.5, 1.0), (0, 0, 90), zoom=0.4)
CALCANEUS = foot(["Calcaneus.r"], "Calcaneus.r", (0.5, 1.0, 0.5), (0, 0, 110), zoom=0.45)
NAVICULAR = foot(["Navicular bone.r"], "Navicular bone.r", (1.0, 0.5, 0.6), (0, 0, -80), zoom=0.4, ghost=())
CUNEI = foot(CUNEIFORMS, "Intermediate cuneiform bone.r", (0.5, 0.5, 1.0), (55, 0, 0), TOP, zoom=0.45, ghost=())
CUBOID = foot(["Cuboid bone.r"], "Cuboid bone.r", (0.0, 0.5, 0.5), (0, 0, 75), zoom=0.42)
ALL7 = foot(TARSALS, "Navicular bone.r", (0.5, 0.5, 1.0), (25, 0, 70), WHOLE, zoom=0.6)
META = foot(METATARSALS, "Second metatarsal bone.r", (0.5, 0.5, 1.0), (55, 0, 0), WHOLE, zoom=0.6, ghost=())

TA, CC = "[Talus](tˈeɪləs)", "[Calcaneus](kælkˈeɪniəs)"
NV = "[Navicular](nəvˈɪkjʊlɚ)"
CU, CF = "[Cuboid](kjˈuːbɔɪd)", "[Cuneiform](kjˈuːnɪəfɔːɹm)"
CNU = "[Cuneiforms](kjˈuːnɪəfɔːɹmz)"
SCU = "The [scaphoid](skˈæːfɔɪd)"

ITEMS = [
    study("fmt-types-76", "tarsals", 23, "Talus", "Calcaneus",
          f"{TA} versus [calcaneus](kˌælkˈeɪniəs). You'll never mix them up again.",
          "Talus vs calcaneus: all 7 tarsal bones you'll never mix up again",
          "All 7 tarsal bones, from your heel forward.", [
              ty("talus", "TALUS", ["Talus", "on top: shin sits on it"], "none",
                 [f"{TA}. On top, at the back of your foot. Your shin bone sits on it.",
                  "It's part of your ankle joint. Not one muscle attaches to it."], TALUS),
              ty("calcaneus", "CALCANEUS", ["Calcaneus", "the heel, the biggest"], "none",
                 [f"{CC}. Right under it: your heel bone, the biggest in your foot.",
                  "Your Achilles tendon pulls on its back.",
                  "Exam trap: the talus is on top. The calcaneus is the heel."], CALCANEUS),
              ty("navicular", "NAVICULAR", ["Navicular", "a boat, inner side"], "none",
                 [f"{NV}. In front of the talus, on the inner side. Its name means little boat.",
                  f"{SCU} in your wrist is named for a boat, too."], NAVICULAR),
              ty("cuneiforms", "CUNEIFORMS", ["3 cuneiforms", "wedges: M, I, L"], "none",
                 [f"{CNU}. Three of them: medial, intermediate and lateral.",
                  f"{CF} means wedge. They sit in a row in front of the navicular."], CUNEI),
              ty("cuboid", "CUBOID", ["Cuboid", "a cube, outer side"], "none",
                 [f"{CU}. A cube on the outer side, in front of your heel bone.",
                  "It meets the long foot bones leading to your fourth and fifth toes."], CUBOID),
              ty("tarsals", "ALL TARSALS", ["7 tarsals", "Tiger Cubs Need MILC"], "none",
                 ["All seven tarsals: Tiger Cubs Need MILC.",
                  "Exam trap: seven tarsals in your foot, but eight carpals in your wrist."], ALL7),
              ty("metatarsals", "METATARSALS", ["Metatarsals", "5, from the big toe"], "none",
                 ["Metatarsals. The five long bones in front of them.",
                  "They're numbered one to five, starting at your big toe."], META),
          ], ["talus", "calcaneus", "navicular", "cuboid", "tarsals"], "Which one did you have backwards?",
          "The tarsus has 7 tarsal bones: talus, calcaneus, navicular, cuboid and three cuneiforms (medial, "
          "intermediate, lateral). Talus: the most superior tarsal bone, at the back of the foot; the tibia (and "
          "fibula) articulate with it at the ankle (talocrural) joint, so the body's weight passes from the tibia "
          "to the talus; no muscles attach to the talus. Calcaneus: the heel bone, below the talus, the largest "
          "tarsal bone (the largest bone of the foot); the calcaneal (Achilles) tendon inserts on its posterior "
          "surface. Exam trap: talus on top, calcaneus the heel. Navicular: on the medial side of the foot, between "
          "the head of the talus and the three cuneiforms; from Latin navicula, little ship or boat (boat-shaped). "
          "The scaphoid of the wrist is also named for a boat (Greek skaphe) and was once called the carpal "
          "navicular. Cuneiforms: three wedge-shaped bones (Latin cuneus, wedge) in a row between the navicular and "
          "the first three metatarsals. Cuboid: cube-shaped, on the lateral side, in front of the calcaneus, "
          "articulating with the 4th and 5th metatarsals. Mnemonic for the 7 tarsals: 'Tiger Cubs Need MILC' "
          "(talus, calcaneus, navicular, medial, intermediate and lateral cuneiforms, cuboid). There are 7 tarsals "
          "and 8 carpals. Metatarsals: 5 long bones of the forefoot, numbered 1 to 5 from medial (big toe) to "
          "lateral.",
          ["https://openstax.org/books/anatomy-and-physiology-2e/pages/8-4-bones-of-the-lower-limb",
           "https://teachmeanatomy.info/lower-limb/bones/bones-of-the-foot-tarsals-metatarsals-and-phalanges/",
           "https://www.ncbi.nlm.nih.gov/books/NBK557447/",
           "https://www.ncbi.nlm.nih.gov/books/NBK536965/",
           "https://www.etymonline.com/word/navicular"],
          "lofi-3",
          "A&P, nursing, pre-med, PT, podiatry and athletic-training students before a bone practical, where the 7 "
          "tarsals and talus vs calcaneus are the classic foot questions (the sequel to the 8 wrist bones, #15). "
          "They send it to their lab partner before the practical (help: the Tiger Cubs Need MILC mnemonic, a "
          "trick for each bone and the 7 tarsals vs 8 carpals trap), and the closing chart is a study sheet worth "
          "saving."),
]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
