"""Writes the "what you think vs what it is" experiment (Dec 16, docs: ~/.anatomy-studio/briefs/outlier-dec16.md) into
banks/types/: a set of five quick reveals, each saying where people think a thing is and then showing where it really
is on the 3D body, ending on a grid of all five (the screenshot frame).

    python scripts/exp_where_bank.py

fmt-types-107: 5 organs that are not where you point (stomach, liver, heart, lungs, spleen). Organs from the abdomen,
heart and lungs models with the rib cage (model "chest") ghosted over them. Body coordinates: the patient's left is +x,
the front is -y, z is up. Boxes were measured in Blender on Dec 16 (under the studio lock; /tmp/wr107/measure.py).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study_b_bank import TAGS  # noqa: E402
from value_b_bank import compact  # noqa: E402
from writer_bank import BANK, CREDIT, pt, ty  # noqa: E402

CREAM, BLUE, GOLD, WHITE = [255, 220, 120], [120, 200, 255], [255, 200, 90], [235, 235, 235]
GLOW = [1.0, 0.8, 0.25]
NOTE_AT = [540, 1060]

# the rib cage, ghosted over the organs (every chest-model part: ribs, costal cartilages, the breastbone)
RIBS = [f"{n} rib.{s}" for n in ("First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth",
                                 "Tenth", "Eleventh") for s in "lr"]
STERNUM = ["Body of sternum", "Manubrium of sternum", "Xiphoid process"]
CART = [f"Costal cartilage of {n} rib.{s}" for n in ("first", "second", "third", "fourth", "fifth", "sixth", "seventh",
                                                       "eighth", "ninth", "tenth") for s in "lr"]
CAGE = RIBS + STERNUM + CART
TORSO = [[-0.17, -0.14, 1.02], [0.17, 0.10, 1.47]]


def ghost(alpha=0.3, parts=None):
    return {"model": "chest", "parts": parts or CAGE, "kind": "bone", "alpha": alpha}


def note(text, when, pin, color, place=NOTE_AT):
    return {"text": text, "when": list(when), "pins": [pin], "place": list(place), "color": list(color)}


def organ_shot(model, parts, tissue, lit, pin, focus, zoom, notes, also=None, orient=(0, 0, 0), frame=TORSO,
               alpha=None, chart_t=1.6):
    organ = {"tissue": tissue, "also": also if also is not None else [ghost()],
             "glow": [{"parts": lit, "color": GLOW, "keys": [["L1", 0.0], ["L1+0.6", 0.9], ["END", 0.9]]}],
             "notes": notes}
    if alpha:
        organ["alpha"] = alpha
    return {"model": model, "parts": parts, "orient": list(orient), "frame": frame, "moves": [], "pin": pin,
            "focus": focus, "zoom": zoom, "chart_t": chart_t, "organ": organ}


# 1. stomach: high, under the left ribs (not at the belly button)
STOMACH = organ_shot(
    "abdomen@world", ["Stomach"], {"Stomach": "tongue"}, ["Stomach"],
    pt("Stomach", [0.5, 0.1, 0.5]), pt("Stomach", [0.5, 0.5, 0.5]), 0.8,
    [note("UNDER THE LEFT RIBS", ["L1+0.4", "END"], pt("Stomach", [0.5, 0.1, 0.5]), CREAM)])
# 2. liver: big, mostly on the right, under the ribs
LIVER = organ_shot(
    "abdomen@world", ["Liver"], {"Liver": "myocardium"}, ["Liver"],
    pt("Liver", [0.3, 0.1, 0.6]), pt("Liver", [0.5, 0.5, 0.5]), 0.85,
    [note("MOSTLY ON THE RIGHT", ["L1+0.4", "END"], pt("Liver", [0.3, 0.1, 0.6]), BLUE)])
# 3. heart: middle of the chest behind the breastbone, the tip pointing left
HEART_PARTS = ["Left ventricle", "Right ventricle", "Left atrium", "Right atrium"]
HEART = organ_shot(
    "heart@world", HEART_PARTS, {p: "myocardium" for p in HEART_PARTS}, HEART_PARTS,
    pt("Left ventricle", [0.8, 0.1, 0.2]), pt("Left ventricle", [0.0, 0.5, 0.5]), 0.8,
    [note("MIDDLE, TIP POINTS LEFT", ["L1+0.4", "END"], pt("Left ventricle", [0.8, 0.1, 0.2]), GOLD)])
# 4. lungs: the tops reach up to the base of the neck
LUNG_PARTS = ["Superior lobe of right lung", "Superior lobe of left lung", "Middle lobe of right lung",
              "Inferior lobe of right lung", "Inferior lobe of left lung"]
LUNGS = organ_shot(
    "lungs@world", LUNG_PARTS, {p: "cartilage" for p in LUNG_PARTS}, LUNG_PARTS[:2],
    pt("Superior lobe of right lung", [0.4, 0.2, 0.98]), pt("Superior lobe of right lung", [0.5, 0.5, 0.9]), 0.8,
    [note("TOPS PAST THE FIRST RIB", ["L1+0.4", "END"],
          pt("Superior lobe of right lung", [0.4, 0.2, 0.98]), BLUE)])
# 5. spleen: at the back on the left, behind the stomach, under ribs nine to eleven
SPLEEN = organ_shot(
    "abdomen@world", ["Stomach", "Spleen"], {"Stomach": "tongue", "Spleen": "artery"}, ["Spleen"],
    pt("Spleen", [0.5, 0.5, 0.5]), pt("Spleen", [0.5, 0.5, 0.5]), 0.8,
    [note("BACK VIEW: BEHIND STOMACH", ["L1+0.4", "END"], pt("Spleen", [0.5, 0.5, 0.5]), CREAM)],
    orient=(0, 0, 180), alpha={"Stomach": 0.35})

SEND = "Send this to the friend who points at their belly button 😂"
WHY = ("The stomach lies in the left upper quadrant of the abdomen, under the left ribs, not down at the belly button. "
       "The liver is the largest internal organ; most of it sits in the right upper quadrant, under the right ribs and "
       "diaphragm. The heart lies in the middle of the chest, a bit left of center (the mediastinum), behind the breastbone, with its pointed "
       "tip (apex) directed toward the left. The apex of each lung rises above the first rib, into the root of the "
       "neck. The spleen lies in the upper left abdomen, behind the stomach, protected by the "
       "ninth to eleventh ribs.")
WHO = ("Anyone who has pointed at the wrong place for an organ (nearly everyone), plus A&P and nursing students who "
       "need real positions for an exam. They send it to the friend who points at their belly button when you say "
       "stomach (help: each organ shown in place on the 3D body with the rib cage over it), and the closing grid is a "
       "screenshot of all five.")

ITEM_107 = ("where_organs", {
    "id": "fmt-types-107", "scene": "parts", "for": WHO, "experiment": "not where you think",
    "title": "5 organs that are not where you point", "question": "Which organ did you point to wrong?",
    "hook": "Your stomach is not where you point.", "hook_title": "NOT WHERE YOU THINK",
    "intro": "5 organs, and where they really are.",
    "flash": ["stomach", "liver", "heart", "lungs"],
    "types": [
        ty("stomach", "STOMACH", ["Stomach", "high, under left ribs"], "none",
           ["Stomach. People point at the belly button.", "It's really higher up, on your left, under your ribs.", "It stretches to hold a quart or more."], STOMACH),
        ty("liver", "LIVER", ["Liver", "big, mostly right"], "none",
           ["Liver. Much bigger than people think.", "Most of it sits on your right, under your ribs.", "It's the biggest organ inside your body."], LIVER),
        ty("heart", "HEART", ["Heart", "middle, tip left"], "none",
           ["Heart. People say it's on the left.", "It's in the middle, a bit left of center, behind your breastbone.", "The tip points left. It's about the size of your fist."],
           HEART),
        ty("lungs", "LUNGS", ["Lungs", "tops reach neck"], "none",
           ["Lungs. People think they sit low in the chest.", "Their tops rise right past your first rib, into the base of your neck.", "Their bottoms rest on your diaphragm."], LUNGS),
        ty("spleen", "SPLEEN", ["Spleen", "behind stomach"], "none",
           ["Spleen. Most people can't point to it.", "It's at the back on your left, behind the stomach.", "Ribs nine to eleven protect it."], SPLEEN),
    ],
    "outro": ["Which one did *you* point to wrong?", "Save this for your anatomy exam, and follow for the next one.",
              SEND.rsplit(" ", 1)[0] + "."],
    "grid_title": "NOT WHERE YOU THINK", "why": WHY, "hashtags": TAGS,
    "sources": ["https://openstax.org/books/anatomy-and-physiology-2e/pages/23-1-overview-of-the-digestive-system",
                "https://www.ncbi.nlm.nih.gov/books/NBK470578/",
                "https://openstax.org/books/anatomy-and-physiology-2e/pages/19-1-heart-anatomy",
                "https://openstax.org/books/anatomy-and-physiology-2e/pages/22-1-organs-and-structures-of-the-respiratory-system",
                "https://www.ncbi.nlm.nih.gov/books/NBK537307/"],
    "credit": CREDIT, "send": SEND, "music": "lofi-2",
    "caption_extra": "Follow for the next one 👀",
    "goal": "study", "value": True, "caption_first": "5 organs, and where they really are on the 3D body 🫀",
    "line_gap": 0.32, "flash_close": True, "caption_clear": True})

ITEMS = [ITEM_107]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
