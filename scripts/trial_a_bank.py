"""Instagram TRIAL variants of two proven hits (Dec 17, 2026; brief trial-variants-dec17.md). Each is a copy of its
source item (same types, same teaching lines, same shots) with a new spoken hook, a new on-screen title, a new first
frame (another type's shot opens the montage) and ONE more change that tells the siblings apart:

    python scripts/trial_a_bank.py

fmt-types-114 / 115 / 116 from fmt-types-08 (8 body movement terms, banks/types/movements.json), written to
banks/types/trial_movements.json:  114 = faster voice (speed 1.12, tighter gaps), same order;  115 = re-ordered types
(the one-shot moves first), source pace;  116 = both (types re-ordered hand-from-foot) and speed 1.12.
fmt-types-123 / 124 from fmt-types-03 (6 types of joint, banks/types/joints.json), written to
banks/types/trial_joints.json:  123 = speed 1.1 (default gaps, end 1.5 s);  124 = re-ordered types (neck down), source pace.

Every variant drops the intro ("skip_intro": the hook is said from 0 s under the big title) and so says the
anatomical position in its hook, ends on ONE outro line ("end_seconds" 1.0 s), and keeps the source's lines.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from value_b_bank import compact  # noqa: E402

BANK = Path(__file__).resolve().parent.parent / "banks" / "types"
FAST = {"speed": 1.12, "line_gap": 0.26, "type_tail": 0.2, "outro_seconds": 0.64}


def source(file, id_):
    return next(q for q in json.loads((BANK / f"{file}.json").read_text()) if q["id"] == id_)


def hook_copies(q):
    """Dec 17 review fix (as fmt-types-110's, PR #148): with "caption_clear" the hook montage's shots are framed so
    the WHOLE model clears the captions, which pushed each shot's pin and yellow name up behind the big title. The
    montage plays copies of the type shots ("hook_shows", each "of" its type) that count only the lit bones as the
    subject; the types themselves keep their own framing."""
    out = {}
    for t in q["types"]:
        if t["name"] not in q["flash"]:
            continue
        s = t["show"]
        out[t["name"] + "_hook"] = {"of": t["name"], "label": t["label"], "sound": t["sound"],
                                    "show": {**s, "clear_parts": list(s["lit"]), "organ": {"notes": []}}}
    q["hook_shows"] = out
    q["flash"] = [n + "_hook" for n in q["flash"]]
    if q.get("flash_mystery"):
        q["flash_mystery"] = [n + "_hook" for n in q["flash_mystery"]]


def variant(src, id_, note, hook, title, flash, outro, send, order=None, fast=False, **extra):
    q = json.loads(json.dumps(src))
    for k in ("factcheck", "flash_mystery"):
        q.pop(k, None)
    by = {t["name"]: t for t in q["types"]}
    if order:
        assert sorted(order) == sorted(by), "same types, new order"
        q["types"] = [by[n] for n in order]
    assert set(flash) <= set(by) and flash[0] != src["flash"][0]
    q.update({"id": id_, "trial": True, "trial_of": src["id"], "variant": note, "hook": hook, "hook_title": title,
              "skip_intro": True, "caption_clear": True, "flash": flash, "flash_close": True, "outro": [outro], "send": send,
              "end_seconds": 1.0, "caption_first": hook.replace("*", "") + " 🦴", "caption_extra": "Follow for the next one 👀"})
    hook_copies(q)
    if fast:
        q.update(FAST)
    q.update(extra)
    return q


MOVES = source("movements", "fmt-types-08")
POS = "Standing, palms forward."
SRC_ORDER = [t["name"] for t in MOVES["types"]]
FOOT_UP = ["dorsiflexion", "inversion", "rotation", "abduction", "flexion", "pronation", "circumduction", "opposition"]
SINGLES_FIRST = ["opposition", "circumduction", "pronation", "flexion", "abduction", "rotation", "dorsiflexion", "inversion"]

M114 = variant(MOVES, "fmt-types-114", "new hook + title, abduction opens, voice speed 1.12 (same order)",
               f"Learn these 8 movement terms on real bones. {POS}", "LEARN 8 MOVEMENT TERMS",
               ["abduction", "dorsiflexion", "pronation", "opposition"],
               "Send this to your study partner before the practical.",
               "Send this to your study partner before the practical 📚", fast=True)
M115 = variant(MOVES, "fmt-types-115", "new hook + title, opposition opens, the one-shot moves first (source pace)",
               f"Watch your body do these 8 movement terms. {POS}", "YOUR BODY, 8 MOVES",
               ["opposition", "pronation", "dorsiflexion", "abduction"],
               "Send this to the friend who keeps mixing up these terms.",
               "Send this to the friend who keeps mixing up these terms 💪", order=SINGLES_FIRST)
M116 = variant(MOVES, "fmt-types-116", "new hook + title, dorsiflexion opens, foot-to-hand order and voice speed 1.12",
               f"Practical soon. Learn these 8 movement terms. {POS}", "FOR YOUR PRACTICAL",
               ["dorsiflexion", "abduction", "opposition", "pronation"],
               "Send this to your lab partner before the practical.",
               "Send this to your lab partner before the practical 🧪", order=FOOT_UP, fast=True)

JOINTS = source("joints", "fmt-types-03")
NECK_DOWN = ["pivot", "ball", "hinge", "saddle", "condyloid", "plane"]
J123 = variant(JOINTS, "fmt-types-123", "new hook + title, saddle opens, voice speed 1.1 (same order)",
               "Your thumb base is a saddle joint. Learn the 6 types of moving joint.", "THUMB BASE: SADDLE JOINT",
               ["saddle", "condyloid", "plane", "pivot"],
               "Send this to the friend who cracks every joint they have.",
               "Send this to the friend who cracks every joint they have 🫰", speed=1.1, end_seconds=1.5)  # 1.12 made "no" heard "now"; the default gaps keep it over 45 s
J124 = variant(JOINTS, "fmt-types-124", "new hook + title, pivot opens, neck-down order (source pace)",
               "Learn the 6 types of moving joint in your body.", "6 MOVING JOINT TYPES",
               ["pivot", "plane", "condyloid", "saddle"],
               "Send this to your study partner before the exam.",
               "Send this to your study partner before the exam 📚", order=NECK_DOWN)

if __name__ == "__main__":
    for file, items in (("trial_movements", [M114, M115, M116]), ("trial_joints", [J123, J124])):
        (BANK / f"{file}.json").write_text(compact(json.dumps(items, indent=1, ensure_ascii=False)) + "\n")
        print(f"banks/types/{file}.json:", ", ".join(q["id"] for q in items))
