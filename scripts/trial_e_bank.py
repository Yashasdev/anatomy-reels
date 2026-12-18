"""Writes the Dec 17 Instagram TRIAL variants fmt-types-129/130 (of fmt-types-91, the 12 cranial nerves, in order) and
fmt-types-131/132 (of fmt-types-45, sprain vs strain) into banks/types/trial_cranial.json and trial_sprain.json.
Each copies its source and changes the hook (spoken, on screen, first frame), the outro (one line), the voice speed
(siblings differ), and MORE of the body than the opening (Instagram may flag re-runs as duplicates):

    python scripts/trial_e_bank.py

129: from 91. hook "Learn all 12 cranial nerves with one memory trick." + opens on nerves IX-XII + speed 1.12 + camera
     zoom changes on three shots (III-IV, rule of four, mnemonic). The nerves stay in order I to XII (never re-ordered).
130: from 91. hook "Learn the nerve for smell, the nerve for tongue movement, and 10 more." + opens on
     V-VIII + source voice speed + other zoom/turn changes. Same order.
131: from 45. hook "Learn a one-letter memory trick for sprain versus strain." + opens on strain + order
     strain, sprain, tendinitis, bursitis, fracture, dislocation, subluxation + speed 1.12.
132: from 45. hook "Learn 7 injury words, from sprain to subluxation." + opens on fracture + order fracture,
     dislocation, subluxation, bursitis, tendinitis, sprain, strain (ends on the sprain/strain pay-off) + source speed.
"""
import copy
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from value_b_bank import compact  # noqa: E402
from writer_bank import BANK  # noqa: E402


def src(file, id_):
    return next(q for q in json.loads((BANK / f"{file}.json").read_text()) if q["id"] == id_)


def variant(q, id_, hook, title, flash, note, outro, emoji, **keys):
    v = copy.deepcopy(q)
    for k in ("hold", "experiment", "line_gap", "type_tail"):
        v.pop(k, None)
    v.update({"id": id_, "trial": True, "trial_of": q["id"], "variant": note, "hook": hook, "hook_title": title,
              "flash": flash, "outro": [outro], "caption_first": re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", hook), "end_seconds": 1.0, "skip_intro": True,
              "caption_clear": True, **keys})
    v["send"] = f"{outro} {emoji}"
    return v


def reorder(v, names):
    by = {t["name"]: t for t in v["types"]}
    assert sorted(names) == sorted(by), "same types, new order"
    v["types"] = [by[n] for n in names]


def tweak(v, name, **show):
    next(t for t in v["types"] if t["name"] == name)["show"].update(show)


def build():
    c91, s45 = src("cranial_nerves", "fmt-types-91"), src("sprain_strain", "fmt-types-45")
    send91 = "Send this to your study group before the nervous system exam."
    send45 = "Send this to the friend who says they sprained their hamstring."

    v129 = variant(c91, "fmt-types-129", "Learn all 12 cranial nerves with one memory trick.", "12 NERVES, 1 TRICK",
                   ["nine", "five", "three", "one"],
                   "new hook + opens on nerves IX-XII + speed 1.12 + camera zoom changes on 3 shots + one outro line; "
                   "nerves stay in order", send91, "\U0001f4da", speed=1.12, line_gap=0.3, type_tail=0.2, outro_seconds=0.7)
    tweak(v129, "three", zoom=0.58)  # (zoom 0.7 on "one" grew the montage brain behind the title)
    tweak(v129, "rule", zoom=0.7)
    tweak(v129, "mnemonic", zoom=0.7)

    v130 = variant(c91, "fmt-types-130",
                   "Learn the nerve for smell, the nerve for tongue movement, and 10 more.",
                   "THE NERVE THAT SMELLS", ["five", "one", "nine", "three"],
                   "new hook + opens on nerves V-VIII + source voice speed + other camera zoom changes on 4 shots + "
                   "one outro line; nerves stay in order", send91, "\U0001f4da")
    tweak(v130, "one", zoom=0.52)
    tweak(v130, "five", zoom=0.42)
    tweak(v130, "nine", zoom=0.58)
    tweak(v130, "mnemonic", zoom=0.65)

    v131 = variant(s45, "fmt-types-131", "Learn a one-letter memory trick for sprain versus strain.",
                   "THE T TRICK: SPRAIN VS STRAIN", ["strain", "sprain", "fracture", "tendinitis"],
                   "new hook + opens on strain + types re-ordered (strain first, bones last) + speed 1.12 + one outro line",
                   send45, "\U0001f9b5", speed=1.12, line_gap=0.3, type_tail=0.2, outro_seconds=0.7)
    reorder(v131, ["strain", "sprain", "tendinitis", "bursitis", "fracture", "dislocation", "subluxation"])
    v132 = variant(s45, "fmt-types-132", "Learn 7 injury words, from sprain to [subluxation](sˌʌblʌksˈeɪʃən).", "7 INJURY WORDS",
                   ["fracture", "sprain", "strain", "tendinitis"],
                   "new hook + opens on fracture + types re-ordered (bones first, sprain and strain last) + source voice speed + one outro line",
                   send45, "\U0001f9b5")
    reorder(v132, ["fracture", "dislocation", "subluxation", "bursitis", "tendinitis", "sprain", "strain"])
    clear = {"sprain": ["Talus.r", "Calcaneus.r"], "strain": ["Long head of biceps femoris muscle.r"],
             "tendinitis": ["Calcaneus.r"], "bursitis": ["Patella.r"], "dislocation": ["Humerus.r"],
             "subluxation": [], "fracture": ["Radius.r"]}
    for v in (v131, v132):  # the source has no caption_clear: count only the subject, not the whole leg/arm
        for t in v["types"]:
            if clear[t["name"]]:
                t["show"]["clear_parts"] = clear[t["name"]]
    v131["title"] = "Sprain vs strain: a one-letter trick, plus 7 injury words"
    v132["title"] = "7 injury words, from sprain to subluxation"
    return {"trial_cranial": [v129, v130], "trial_sprain": [v131, v132]}


if __name__ == "__main__":
    for file, qs in build().items():
        path = BANK / f"{file}.json"
        path.write_text("[" + ",\n".join(compact(json.dumps(q, indent=1, ensure_ascii=False)) for q in qs) + "]\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {[q['id'] for q in qs]}")
