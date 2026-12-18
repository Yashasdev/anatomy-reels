"""Instagram TRIAL variants fmt-types-133 / 134 of fmt-types-57 (foot and ankle moves: 7 ideas you'll never mix up
again, banks/types/foot_moves.json), written to banks/types/trial_foot.json (brief trial-variants-dec17.md):

    python scripts/trial_f_bank.py

133: hook "Point your toes. That move has a name: learn it, plus 6 more ideas." (the gas-pedal angle) opens on the ankle
     joint shot; types re-ordered (the pronation trap pair comes second: dorsi, ankle, forearm, foot, inversion,
     subtalar, sprain, ending on the rolled ankle); source voice speed.
134: hook "Rolled your ankle. Learn which way it went, plus 6 more ideas." (the injury angle) opens on the rolled ankle; types
     re-ordered (inversion, subtalar, sprain first, then the pronation pair, then dorsi + ankle last); speed 1.12.
Teaching lines are the source's; only the hook, title, outro, order, speed and pacing change. The source has no
caption_clear, so each type names the subject (clear_parts); the montage plays the type shots themselves.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from value_b_bank import compact  # noqa: E402

BANK = Path(__file__).resolve().parent.parent / "banks" / "types"
FAST = {"speed": 1.12, "line_gap": 0.26, "type_tail": 0.2, "outro_seconds": 0.64}
CLEAR = {"ankle": ["Talus.r"], "sprain": ["Talus.r", "Calcaneus.r"], "forearm": ["Radius.r"]}  # the rest: their lit bones


def source(file, id_):
    return next(q for q in json.loads((BANK / f"{file}.json").read_text()) if q["id"] == id_)


def variant(src, id_, note, hook, title, flash, outro, send, order, fast=False):
    q = json.loads(json.dumps(src))
    by = {t["name"]: t for t in q["types"]}
    assert sorted(order) == sorted(by) and order != [t["name"] for t in src["types"]], "same types, new order"
    q["types"] = [by[n] for n in order]
    assert set(flash) <= set(by) and flash[0] != src["flash"][0]
    for t in q["types"]:
        t["show"]["clear_parts"] = CLEAR.get(t["name"], list(t["show"]["lit"]))
    q.update({"id": id_, "trial": True, "trial_of": src["id"], "variant": note, "hook": hook, "hook_title": title,
              "skip_intro": True, "caption_clear": True,
              "flash": flash, "flash_close": True, "outro": [outro],
              "send": send, "end_seconds": 1.0, "caption_first": hook.replace("*", "") + " 🦶",
              "caption_extra": "Follow for the next one 👀"})
    if fast:
        q.update(FAST)
    return q


FOOT = source("foot_moves", "fmt-types-57")
V133 = variant(FOOT, "fmt-types-133", "new hook (point your toes) + title, ankle joint opens, pronation pair second, ends on the rolled ankle, source pace",
               "Point your toes. That move has a name: learn it, plus 6 more ideas.", "POINT YOUR TOES: NAME IT",
               ["ankle", "dorsi", "foot", "sprain"], "Send this to your lab partner before the practical.",
               "Send this to your lab partner before the practical 📚",
               ["dorsi", "ankle", "forearm", "foot", "inversion", "subtalar", "sprain"])
V134 = variant(FOOT, "fmt-types-134", "new hook (rolled ankle) + title, rolled ankle opens, rolled-ankle moves first and dorsi last, speed 1.12",
               "Rolled your ankle. Learn which way it went, plus 6 more ideas.", "ROLLED ANKLE: WHICH WAY?",
               ["sprain", "inversion", "subtalar", "foot"], "Send this to the friend who keeps rolling their ankle.",
               "Send this to the friend who keeps rolling their ankle 🦶",
               ["inversion", "subtalar", "sprain", "forearm", "foot", "dorsi", "ankle"], fast=True)

if __name__ == "__main__":
    (BANK / "trial_foot.json").write_text(compact(json.dumps([V133, V134], indent=1, ensure_ascii=False)) + "\n")
    print("banks/types/trial_foot.json: fmt-types-133, fmt-types-134")
