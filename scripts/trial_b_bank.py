"""Writes the Instagram TRIAL variants fmt-types-117/118 (of fmt-types-01, 11 types of fracture) and
fmt-types-125/126 (of fmt-types-44, radius vs ulna) into banks/types/trial_fractures.json and trial_radius.json
(Dec 17 trial-variants brief). Each copies its source item and changes the first 3 s (new spoken hook, new on-screen
hook_title, a different first shot) plus one more thing; the teaching lines, labels and facts are the source's.

    python scripts/trial_b_bank.py

117: hook + first shot avulsion + voice speed 1.2 (tighter gaps, 1.2 s end screen), outro = the send line.
118: hook + first shot greenstick + the types re-ordered (bends and cracks first), outro = the send line.
125: hook + first shot fibula + voice speed 1.2, outro = the send line.
126: hook + first shot femur + re-ordered (one-above-two-below plan first, then the pairs), outro = the send line.
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from value_b_bank import compact  # noqa: E402
from writer_bank import BANK  # noqa: E402


def source(file, id_):
    return next(q for q in json.loads((BANK / file).read_text()) if q["id"] == id_)


def variant(src, id_, note, **kw):
    q = copy.deepcopy(src)
    q.update(kw)
    for t in q["types"]:  # Kokoro says [Avulsion](əvˈʌlʃən) as "Evulsion" at these speeds; fmt-types-52's mark is heard right
        t["lines"] = [x.replace("[Avulsion](əvˈʌlʃən)", "[Avulsion](ɑːvˈʌlʃən)").replace("It carries most", "This bone carries most") for x in t["lines"]]
    if q.get("scene") == "parts":  # older sources have no caption_clear: without it the subject overlaps the captions
        q["caption_clear"] = True
    q["id"], q["trial"], q["trial_of"], q["variant"] = id_, True, src["id"], note
    return q


def reorder(q, names):
    by = {t["name"]: t for t in q["types"]}
    assert sorted(names) == sorted(by), "same types, new order"
    q["types"] = [by[n] for n in names]


FR, RU = source("fractures.json", "fmt-types-01"), source("radius_ulna.json", "fmt-types-44")
FAST = {"speed": 1.2, "line_gap": 0.3, "type_tail": 0.18, "outro_seconds": 0.7, "end_seconds": 1.2}

v117 = variant(FR, "fmt-types-117", "hook + first shot avulsion + voice speed 1.2 with tighter gaps",
               hook="Learn how doctors name breaks, from tiny overuse cracks to shattered bones.",
               hook_title="NAME THAT BREAK", question="11 types of fracture. Which one have you had?",
               flash=["avulsion", "spiral", "comminuted", "segmental", "oblique", "transverse"],
               outro=["Send this to the friend who's always breaking something."], **FAST)
v118 = variant(FR, "fmt-types-118", "hook + first shot greenstick + types re-ordered (bends and cracks first)",
               hook="Learn which breaks bend, which crack, and which shatter.",
               hook_title="BEND, CRACK, SHATTER", end_seconds=1.2,
               flash=["greenstick", "buckle", "stress", "comminuted", "oblique", "avulsion"],
               outro=["Send this to the friend who's always breaking something."])
reorder(v118, ["greenstick", "buckle", "stress", "transverse", "oblique", "spiral", "displaced", "impacted",
               "avulsion", "segmental", "comminuted"])
v125 = variant(RU, "fmt-types-125", "hook + first shot fibula + voice speed 1.2 with tighter gaps",
               hook="Learn the 6 long bones of your arms and legs, with one trick for each.",
               hook_title="6 BONES, 6 TRICKS", flash=["fibula", "tibia", "ulna", "radius", "femur"],
               outro=["Send this to your lab partner before the bone practical."], **FAST)
v126 = variant(RU, "fmt-types-126", "hook + first shot femur + types re-ordered (the arm-leg plan first, then the pairs)",
               hook="Learn the one plan behind the long bones of your arms and legs.",
               hook_title="ONE PLAN, 6 BONES", end_seconds=1.2, flash=["femur", "humerus", "radius", "tibia", "fibula"],
               outro=["Send this to your lab partner before the bone practical."])
reorder(v126, ["humerus", "femur", "radius", "ulna", "tibia", "fibula"])

FILES = {"trial_fractures.json": [v117, v118], "trial_radius.json": [v125, v126]}

if __name__ == "__main__":
    for name, qs in FILES.items():
        (BANK / name).write_text("[" + ",\n".join(compact(json.dumps(q, indent=1, ensure_ascii=False)) for q in qs) + "]\n")
        print(name, [q["id"] for q in qs])
