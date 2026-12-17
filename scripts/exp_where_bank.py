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
    # Dec 17 review: the hook says why to watch, with more energy (v6 of the measured variants in ~/Anatomy Ace
    # samples/Experiments/hook-variants/, hook_speed 1.15). v2's "You've been pointing wrong" and v5's "Most people
    # miss at least one" were overclaims per the blind check (Weinman 2009: only 46.5% placed the heart right; 68.6%
    # misplaced the lungs). It was "Your stomach is not where you point."
    "hook": "Learn where your organs really are! Many people miss at least one.", "hook_speed": 1.15,
    "hook_title": "NOT WHERE YOU THINK",
    "intro": "5 organs, and where they really are.", "skip_intro": True,  # Dec 16: opens straight on the claim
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
    "outro": [SEND.rsplit(" ", 1)[0] + "."],  # Dec 17 review: one closing line, a 1.5 s end screen
    "grid_title": "NOT WHERE YOU THINK", "why": WHY, "hashtags": TAGS,
    "sources": ["https://openstax.org/books/anatomy-and-physiology-2e/pages/23-1-overview-of-the-digestive-system",
                "https://www.ncbi.nlm.nih.gov/books/NBK470578/",
                "https://openstax.org/books/anatomy-and-physiology-2e/pages/19-1-heart-anatomy",
                "https://openstax.org/books/anatomy-and-physiology-2e/pages/22-1-organs-and-structures-of-the-respiratory-system",
                "https://www.ncbi.nlm.nih.gov/books/NBK537307/"],
    "credit": CREDIT, "send": SEND, "music": "lofi-2",
    "caption_extra": "Follow for the next one 👀",
    "goal": "study", "value": True, "caption_first": "5 organs, and where they really are on the 3D body 🫀",
    "line_gap": 0.32, "flash_close": True, "caption_clear": True, "end_seconds": 1.0})

# --- fmt-types-108: 5 bones that are not what you think -----------------------------------------------------------------
# Each reveal on its own model (knee, airway, shoulder, skeleton, pelvis), the bone lit, the camera closing in. Boxes
# measured in Blender on Dec 16 (/tmp/wr107/measure.py).
from value_b_bank import xyz  # noqa: E402


def bone_shot(model, parts, orient, frame, lit, pin, focus, zoom, notes, moves=(), bands=(), chart_t=1.6, **extra):
    s = {"model": model, "parts": parts, "orient": list(orient), "frame": frame, "moves": list(moves),
         "lit": list(lit), "pin": pin, "focus": focus, "zoom": zoom, "chart_t": chart_t,
         "organ": {"notes": list(notes)}, **extra}
    if bands:
        s["bands"] = list(bands)
    return s


# 1. kneecap: inside the thigh tendon (quadriceps tendon above, patellar tendon below); the knee bends and it rides along
KNEE_AXIS = xyz([-0.088, 0.028, 0.455])
KNEE_PARTS = ["Femur.r", "Tibia.r", "Fibula.r", "Patella.r"]
QUAD = {"name": "Thigh tendon", "from": pt("Patella.r", [0.5, 0.1, 0.95]), "to": pt("Femur.r", [0.5, 0.0, 0.24]),
        "width": 0.022, "thick": 0.0045, "kind": "ligament"}
PATELLAR = {"name": "Patellar tendon", "from": pt("Patella.r", [0.5, 0.1, 0.05]), "to": pt("Tibia.r", [0.42, 0.0, 0.86]),
            "width": 0.022, "thick": 0.0045, "kind": "ligament"}
KNEECAP = bone_shot(
    "knee", KNEE_PARTS, (0, 0, 25), [[-0.14, -0.02, 0.32], [-0.03, 0.07, 0.57]], ["Patella.r"],
    pt("Patella.r", [0.5, 0.0, 0.5]), pt("Patella.r", [0.5, 0.5, 0.5]), 0.55,
    [note("INSIDE THE QUAD TENDON", ["L1+0.4", "END"], pt("Patella.r", [0.5, 0.0, 0.5]), CREAM)],
    moves=[{"parts": ["Tibia.r", "Fibula.r"], "pivot": KNEE_AXIS,
            "keys": [[0, 0, 0, 0], [1.0, 0, 0, 0], [2.4, 50, 0, 0], [3.6, 0, 0, 0], [4.8, 50, 0, 0], [6.0, 0, 0, 0]]},
           {"parts": ["Patella.r"], "pivot": KNEE_AXIS,
            "keys": [[0, 0, 0, 0], [1.0, 0, 0, 0], [2.4, 35, 0, 0], [3.6, 0, 0, 0], [4.8, 35, 0, 0], [6.0, 0, 0, 0]]}],
    bands=[QUAD, PATELLAR])
# 2. hyoid: the U-shaped bone floating in the neck; it lifts with the voice box when you swallow
HY = "Hyoid bone"
NECKB = ["Mandible", HY, "Thyroid cartilage", "Cricoid cartilage", "Trachea", "Vertebra C3", "Vertebra C4", "Vertebra C5",
         "Vertebra C6", "Vertebra C7"]
HYOID = bone_shot(
    "airway", NECKB, (0, 0, 90), [[-0.06, -0.09, 1.40], [0.06, 0.04, 1.60]], [HY],
    pt(HY, [0.5, 0.0, 0.5]), pt(HY, [0.5, 0.5, 0.5]), 0.6,
    [note("JOINS NO OTHER BONE", ["L1+0.4", "END"], pt(HY, [0.5, 0.0, 0.5]), BLUE)],
    moves=[{"parts": [HY, "Thyroid cartilage", "Cricoid cartilage", "Trachea"], "pivot": xyz([0, -0.02, 1.5]),
            "keys": [[0, 0, 0, 0, 0, 0, 0], [2.0, 0, 0, 0, 0, 0, 0], [2.6, 0, 0, 0, 0, 0, 0.012],
                     [3.6, 0, 0, 0, 0, 0, 0.012], [4.2, 0, 0, 0, 0, 0, 0]]}])
# 3. collarbone: S-shaped from above, the only bony link between the arm and the trunk (the arm swings on it)
SC = xyz([-0.022, -0.03, 1.41])
COLLAR = bone_shot(
    "shoulder", ["Clavicle.r", "Manubrium of sternum", "First rib.r", "Scapula.r", "Humerus.r"], (-90, 0, 0),
    [[-0.26, -0.12, 1.28], [0.04, 0.12, 1.46]], ["Clavicle.r"],
    pt("Clavicle.r", [0.5, 0.5, 0.9]), pt("Clavicle.r", [0.5, 0.5, 0.5]), 0.6,
    [note("S-SHAPED, NOT STRAIGHT", ["L1+0.4", "END"], pt("Clavicle.r", [0.5, 0.5, 0.9]), GOLD)],
    moves=[{"parts": ["Clavicle.r", "Scapula.r", "Humerus.r"], "pivot": SC,
            "keys": [[0, 0, 0, 0], [1.0, 0, 0, 0], [2.2, 0, 0, 10], [3.4, 0, 0, -8], [4.6, 0, 0, 0]]}])
# 4. shoulder blade: seen from behind on the ribs; it glides up and down on muscle, no bony joint
SKEL_BACK = [f"{n} rib.r" for n in ("First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth")] + [
    f"Vertebra T{i}" for i in range(1, 10)] + ["Scapula.r", "Clavicle.r", "Humerus.r"]
BLADE = bone_shot(
    "skeleton", SKEL_BACK, (0, 0, 180), [[-0.2, -0.02, 1.15], [0.04, 0.14, 1.46]], ["Scapula.r"],
    pt("Scapula.r", [0.5, 0.5, 0.5]), pt("Scapula.r", [0.5, 0.5, 0.5]), 0.6,
    [note("GLIDES ON MUSCLE", ["L1+0.4", "END"], pt("Scapula.r", [0.5, 0.5, 0.5]), CREAM)],
    moves=[{"parts": ["Scapula.r", "Clavicle.r", "Humerus.r"], "pivot": xyz([-0.11, 0.06, 1.33]),
            "keys": [[0, 0, 0, 0, 0, 0, 0], [1.2, 0, 0, 0, 0, 0, 0], [2.2, 0, 0, 0, -0.01, 0.006, 0.03],
                     [3.4, 0, 0, 0, 0, 0, 0], [4.4, 0, 0, 0, -0.01, 0.006, -0.02], [5.6, 0, 0, 0, 0, 0, 0]]}])
# 5. tailbone: several small vertebrae fused (the coccyx), seen from the side, joined to the sacrum
TAIL = bone_shot(
    "pelvis", ["Coccyx", "Sacrum", "Vertebra L5"], (0, 0, 90),
    [[-0.08, -0.02, 0.78], [0.08, 0.12, 1.0]], ["Coccyx"],
    pt("Coccyx", [0.5, 0.5, 0.5]), pt("Coccyx", [0.5, 0.5, 0.5]), 0.85,
    [note("USUALLY 4 TINY VERTEBRAE", ["L1+0.4", "END"], pt("Coccyx", [0.5, 0.5, 0.5]), BLUE)])

SEND108 = "Send this to the friend who points at their kneecap 🦴"
WHY108 = ("The patella (kneecap) is a sesamoid bone: it develops inside the quadriceps tendon and articulates with the "
          "femur, but no other bone holds it in place. The hyoid bone, in the neck below the mandible, is the only bone "
          "that does not articulate with any other bone; it is suspended by muscles and ligaments and rises when you "
          "swallow. The clavicle is S-shaped and is the only bony link (the only bone connection) between the upper "
          "limb and the axial skeleton. The scapula has no bony articulation with the ribs; it glides over the rib "
          "cage on muscle. The coccyx is usually four (three to five) small vertebrae, often fused, a remnant of the tail of our ancestors.")
WHO108 = ("Anyone who assumes every bone is joined to another bone, plus A&P and nursing students who are tested on "
          "these exceptions. They send it to the friend who points at their kneecap (help: each bone shown on "
          "the 3D body with its surprise), and the closing grid is a screenshot of all five.")

ITEM_108 = ("not_what_bones", {
    "id": "fmt-types-108", "scene": "parts", "for": WHO108, "experiment": "not where you think",
    "title": "5 bones that are not what you think", "question": "Which bone surprised you most?",
    # Dec 17 review: the hook says why to watch, with more energy (v6 of the measured variants in ~/Anatomy Ace
    # samples/Experiments/hook-variants/, hook_speed 1.2; v4's "Wrong about your bones?" measured close but a hook
    # with "?" must hide the montage's names, and "you've been wrong" overclaims). It was "Your kneecap isn't attached
    # to any other bone."
    "hook": "Here are 5 bones that aren't what you think! First, your kneecap.", "hook_speed": 1.2,
    "hook_title": "NOT WHAT YOU THINK",
    "intro": "5 bones, and what they really are.", "skip_intro": True,  # Dec 16: opens straight on the claim
    "flash": ["kneecap", "hyoid", "collarbone", "blade"],
    "types": [
        ty("kneecap", "KNEECAP", ["Kneecap", "inside a tendon"], "none",
           # Dec 17 blind check: it forms a joint with the thigh bone and the patellar ligament ties it to the shin, so
           # not "attached"/"fixed" (was "People think it's attached to the knee bones." / "No bone attaches to it.")
           ["Kneecap. It looks like part of the knee bones.", "But it isn't fused to any bone.",
            "It sits inside the tendon of your front thigh muscle.",
            "A bone embedded in a tendon is called a sesamoid."], KNEECAP),
        ty("hyoid", "HYOID", ["Hyoid", "joins no bone"], "none",
           ["[Hyoid](hˈaɪˌɔɪd). Most people think every bone joins another.", "This one forms no joint. Muscles and ligaments hang it in your neck.",
            "It lifts when you swallow."], HYOID),
        ty("collarbone", "COLLARBONE", ["Collarbone", "S-shaped"], "none",
           ["Collarbone. People think it's straight.", "It's curved like an S.",
            "It's the only bony link between your arm and your body."], COLLAR),
        ty("blade", "SHOULDER BLADE", ["Shoulder blade", "glides on muscle"], "none",
           ["Shoulder blade. People think it's attached to the ribs.", "It has no bony joint with them.",
            "It glides over your ribs on muscle."], BLADE),
        ty("tailbone", "TAILBONE", ["Tailbone", "usually 4 vertebrae"], "none",
           ["Tailbone. People think it's one solid bone.", "It's a stack of small vertebrae, usually four, often fused.",
            "It's a remnant of the [tail](tˈeɪl) our ancestors had."], TAIL),
    ],
    "outro": [SEND108.rsplit(" ", 1)[0] + "."],  # Dec 17 review: one closing line, a 1.5 s end screen
    "grid_title": "NOT WHAT YOU THINK", "why": WHY108, "hashtags": TAGS,
    "sources": ["https://www.ncbi.nlm.nih.gov/books/NBK513242/",
                "https://teachmeanatomy.info/neck/bones/hyoid-bone/",
                "https://openstax.org/books/anatomy-and-physiology-2e/pages/8-1-the-pectoral-girdle",
                "https://teachmeanatomy.info/upper-limb/bones/scapula/",
                "https://teachmeanatomy.info/pelvis/bones/coccyx/"],
    "credit": CREDIT, "send": SEND108, "music": "lofi-2",
    "caption_extra": "Follow for the next one 👀",
    "goal": "study", "value": True, "caption_first": "5 bones, and what they really are on the 3D body 🦴",
    "line_gap": 0.32, "flash_close": True, "caption_clear": True, "end_seconds": 1.0})



def hook_copies(q, still):
    """Dec 17 review fix (fmt-types-108, as PR #148 did for 110): the hook montage plays copies of the type shots
    ("hook_shows", each "of" its type) that count only the lit bone as what must clear the captions. With every shown
    bone counted (the whole leg, neck or rib cage), the "clear" framing pushed each picture up until the pin, and its
    yellow label, sat behind the big title. The types themselves keep their framing. `still`: shots whose glide, played
    fast in the montage, lifts the bone (and its label) toward the title, so their hook copy stays at rest a bit wider."""
    out = {}
    for t in q["types"]:
        if t["name"] not in q["flash"]:
            continue
        s = t["show"]
        show = {**s, "clear_parts": list(s["lit"]), "organ": {"notes": []}}
        out[t["name"] + "_hook"] = {"of": t["name"], "label": t["label"], "sound": t["sound"], "show": show}
        if t["name"] in still:
            show.update(moves=[], zoom=still[t["name"]])
            out[t["name"] + "_hook"]["still"] = True
    q["hook_shows"] = out
    q["flash"] = [n + "_hook" for n in q["flash"]]


hook_copies(ITEM_108[1], {"blade": 0.75})  # the shoulder blade glides up 3 cm by 2.2 s
ITEMS = [ITEM_107, ITEM_108]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
