"""Ask the Ace episodes the studio writer builds from viewers' public Instagram comments (priority.md, Dec 3, 2026).
Each one credits the asker through the item's "ask" (config.json "ask_the_ace" fills in the opener, sign-off, credit
card and caption lines) and quotes the request word for word. Edit this file and rerun it rather than the JSON.

    python scripts/ask_bank.py

fmt-types-51 (Ask the Ace #2, nilscepo "What about meniscus?"): every way you can tear your meniscus, in the knee
hit's "every way" mold (fmt-types-17), plus why some tears heal and some don't (the red and white zones). Each tear
is one cut plane through the medial meniscus of the atlas knee, placed on slices measured on the model (Dec 5):
the body runs y 0.029-0.045 (inner edge x ~-0.050, outer rim x ~-0.0415, z 0.421-0.432), the front horn sits at
y ~0.02 and the back horn at y ~0.056, ending near x -0.068 (+x is medial, +y is the back of the knee).
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from writer_bank import BANK, TEAR, TEARS, every, jagged, old, ty  # noqa: E402

MM, LM = "Medial meniscus.r", "Lateral meniscus.r"
MEN = "[Meniscus](mənˈɪskəs)"
BASE = old("hurt_knee", "meniscus")  # the top-down plateau shot of the knee hit, menisci smoothed, a twist at 0.12 s
SIDE = [20, 0, -90]  # from the inner (medial) side, a little from above: shows a split between the top and bottom


def shot(tear, pin, orient=None, zoom=0.75, moves=True, **extra):
    s = copy.deepcopy(BASE)
    s.update({"tears": [{"part": MM, **tear}] if tear else [], "lit": [MM], "hurt": [MM] if tear else [],
              "pin": {"part": MM, "at": pin}, "focus": {"xyz": tear["at"]["xyz"]} if tear else {"part": MM, "at": pin},
              "zoom": zoom, "chart_t": 1.0, **extra})
    if orient:
        s["orient"] = orient
    if not moves:
        s.pop("moves", None)
    return s


def cut(xyz, normal, gap=0.003, delay=0.08):
    return {"at": {"xyz": xyz}, "normal": normal, "gap": gap, "delay": delay}


# red dots along the outer rim of the medial meniscus: the blood vessels that reach only its outer edge
RIM = [[-0.0447, 0.0256], [-0.0426, 0.0294], [-0.0413, 0.0332], [-0.0410, 0.0370], [-0.0409, 0.0408],
       [-0.0412, 0.0447], [-0.0430, 0.0490]]
VESSELS = [{"name": f"vessel{i}", "at": {"xyz": [x, y, 0.4285]}, "size": [0.0016, 0.0016, 0.0016], "kind": "disc",
            "grow": [0.15 + 0.12 * i, 0.5 + 0.12 * i]} for i, (x, y) in enumerate(RIM)]

TYPES = [
    ty("radial", "RADIAL TEAR", ["Radial", "straight across"], "pop",
       ["Radial [tear](tˈɛɹ). It cuts straight across the pad, from the inner edge outward."],
       shot(cut([-0.046, 0.038, 0.427], [0, 1, 0]), [0.9, 0.45, 0.8])),
    ty("horizontal", "HORIZONTAL TEAR", ["Horizontal", "top from bottom"], "pop",
       ["Horizontal [tear](tˈɛɹ). It splits the pad into a top and a bottom layer."],
       shot(cut([-0.046, 0.038, 0.4265], [0, 0.19, 1], gap=0.0022), [1.0, 0.5, 0.6], orient=SIDE, zoom=0.7)),
    ty("flap", "FLAP TEAR", ["Flap", "a loose slanted flap"], "pop",
       ["Flap [tear](tˈɛɹ). It runs at a slant, leaving a loose flap",
        "that can catch inside the joint."],
       shot(cut([-0.046, 0.044, 0.427], [0.6, -0.6, 0.5]), [0.9, 0.6, 0.8])),
    ty("bucket", "BUCKET HANDLE", ["Bucket-handle", "can lock the knee"], "pop",
       ["Bucket-handle [tear](tˈɛɹ). A long split runs along its length,",
        "and the inner strip flips into the middle of the knee,",
        "like the handle of a bucket. It can lock your knee."],
       shot(cut([-0.0465, 0.038, 0.427], [1, 0, 0], gap=0.005), [0.2, 0.5, 0.8])),
    ty("root", "ROOT TEAR", ["Root", "torn from its anchor"], "pop",
       ["Root [tear](tˈɛɹ). The pad rips off its anchor on the shin bone,",
        "and it can get squeezed out toward the edge of the joint."],
       shot(cut([-0.063, 0.0585, 0.424], [-0.894, 0.447, 0], gap=0.004), [0.1, 0.95, 0.6])),
    ty("degenerative", "DEGENERATIVE", ["Degenerative", "wear with age"], "thud",
       ["Degenerative [tear](tˈɛɹ). No injury needed:",
        "with age, the cartilage weakens and frays until it splits."],
       shot({"part": MM, **jagged({"xyz": [-0.048, 0.047, 0.426]}, [0, 0.35, 1], gap=0.002, chips=6, amp=0.0012)},
            [0.6, 0.8, 0.8], moves=False)),
    ty("zones", "RED VS WHITE ZONE", ["Red vs white", "edge can heal"], "thud",
       ["Red zone, white zone. Here's why some heal.",
        f"The outer edge, the red zone, has blood vessels, so {TEARS} there can heal.",
        f"The inner part, the white zone, has almost none, so {TEARS} there usually don't."],
       shot(None, [1.0, 0.5, 0.8], moves=False, zoom=0.7, blobs=VESSELS, hurt=[v["name"] for v in VESSELS])),
]

file, q = every(
    "fmt-types-51", "ask_meniscus", "meniscus", "And why some heal and some don't.", TYPES,
    ["radial", "horizontal", "bucket", "root"],
    ["Knee locking, catching, or giving way? Get it checked.", "Which one did you have?"],
    "Send this to the friend who tore their meniscus 🦵",
    "Each knee has two menisci, C-shaped pads of fibrocartilage between the thigh bone and the shin bone that spread "
    "load and steady the joint (StatPearls). Tears are named by their pattern: radial tears run from the inner edge "
    "outward, and a complete one disrupts the hoop fibres that let the meniscus carry load; horizontal (cleavage) "
    "tears split it into upper and lower parts and are typical of older, degenerative menisci; flap (oblique) tears "
    "leave a loose flap that can catch; a bucket-handle tear is a long vertical tear whose inner fragment flips into "
    "the middle of the joint and can lock the knee; a root tear detaches the meniscus from its bony attachment "
    "(usually the back, or posterior, root) and lets it extrude; degenerative tears come from age-related wear, often "
    "without an injury (OrthoInfo, StatPearls, Radiopaedia). Blood vessels reach only the outer part of the adult "
    "meniscus (the red zone, roughly the outer 10-30%); the inner part (the white zone) has almost none, so tears "
    "there rarely heal on their own (Arnoczky and Warren; StatPearls). Anatomy only, not medical advice.",
    ["https://www.ncbi.nlm.nih.gov/books/NBK430844/",
     "https://www.orthoinfo.org/en/diseases--conditions/meniscus-tears/",
     "https://radiopaedia.org/articles/meniscal-tear",
     "https://pubmed.ncbi.nlm.nih.gov/7102531/"],
    ["#meniscus", "#meniscustear", "#kneeinjury", "#physicaltherapy", "#anatomy"], "ambient-4",
    "Anyone who's torn a meniscus or fears it (athletes, runners, and adults over 40 whose knee started catching), "
    "plus PT, kinesiology and nursing students who learn the tear patterns and the red and white zones. A viewer "
    "request (Ask the Ace #2: nilscepo, 'What about meniscus?'), so the asker shares it too. They send it to the "
    "friend who tore theirs, because it shows which tear they had and why their surgeon said it can or can't heal.",
    verb="tear")
q["hook"] = f"6 ways to {TEAR} your {MEN.lower()}. And which ones can heal."
q["hook_title"] = "6 WAYS TO TEAR YOUR MENISCUS"
q["title"] = "Ask the Ace #2: 6 ways to tear your meniscus, and 7: which ones can heal"
q["question"] = "6 ways to tear a meniscus. Which one did you have?"
q["intro"] = "Here are 7 things to know."
q["grid_title"] = "MENISCUS TEARS"
q["outro"][-1] = f"Send this to the friend who tore their {MEN.lower()}."
q["series"] = "ask the ace"
q["goal"] = "study"
q["ask"] = {"episode": 2, "handle": "@nilscepo", "request": "What about meniscus?",
            "topic": "6 ways to tear your meniscus"}
ITEMS = [(file, q)]

if __name__ == "__main__":
    for file, q in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {q['id']} {q['title']}")
