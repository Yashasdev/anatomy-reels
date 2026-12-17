"""Writes the Dec 17 Instagram TRIAL variants of two proven hits (brief: trial-variants-dec17.md) into banks/types/.
Each is a copy of its source item with a new id, "trial": true, a new hook (spoken + on screen + first frame) and one
more change. The source banks are untouched; teaching lines and (for the ranking) the order are unchanged.

    python scripts/trial_c_bank.py

fmt-types-119, 120: from fmt-types-17 (every way you can hurt your knee), banks/types/trial_hurt_knee.json
  119: hook "Learn 6 common ways to hurt your knee." + first shot MCL + voice speed 1.12 (slightly tighter pacing; 1.2 planned 44.3 s, under the 45 s floor)
  120: hook "Some knee injuries happen with nobody touching you. Learn all 6." + first shot jumper's knee + the six
       types re-ordered (ACL last, where its "nobody touching you" line pays off the hook), original voice speed
fmt-types-121, 122: from fmt-types-55 (top 5 sports hardest on your knees), banks/types/trial_top_knees.json; THE
  RANKING ORDER (5 to 1) IS NEVER CHANGED
  121: hook "See if your sport made our knee ranking." + first shot soccer + voice speed 1.2
  122: hook "See which sports are hard on your knees, and how." + first shot basketball + original speed, ends on
       the #1 shot (no closing chart)
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from writer_bank import BANK  # noqa: E402
from value_b_bank import compact  # noqa: E402


def src(file, id_):
    return next(q for q in json.loads((BANK / f"{file}.json").read_text()) if q["id"] == id_)


def variant(q, id_, hook, title, flash, note, outro, **keys):
    v = copy.deepcopy(q)
    for k in ("hold", "experiment", "line_gap", "type_tail"):
        v.pop(k, None)
    v.update({"id": id_, "trial": True, "trial_of": q["id"], "variant": note, "hook": hook, "hook_title": title,
              "flash": flash, "outro": [outro], "caption_first": hook, "end_seconds": 1.0, **keys})
    v["send"] = outro + " \U0001f9b5"
    return v


MEN = ["Medial meniscus.r", "Lateral meniscus.r"]
ACL, PAT = "Anterior cruciate ligament.r", "Patella.r"
# what must clear the captions in each knee shot: the injured structure, not the whole shin hanging below it (without
# "clear_parts" the shin counts and the "clear" framing shrinks the knee to the top edge; fmt-types-109/111)
SUBJECT = {"acl": [ACL] + MEN, "meniscus": MEN, "mcl": MEN + [PAT], "broken": [PAT], "dislocation": [PAT],
           "jumpers": [PAT], "volleyball": [PAT], "football": MEN + [PAT], "basketball": [ACL], "soccer": [ACL] + MEN,
           "ski": [ACL]}


def clear(v):
    """Older items have no "caption_clear" (a straight copy overlaps the captions in hundreds of frames): opt in and count
    only the injured structure (the montage plays the same shots, so its labels clear the title too)."""
    v["caption_clear"] = True
    for t in v["types"]:
        t["show"]["clear_parts"] = [n for n in SUBJECT[t["name"]] if n in t["show"]["parts"]]
    return v


def build():
    k17 = src("hurt_knee", "fmt-types-17")
    k55 = src("top_knees", "fmt-types-55")
    send17 = "Send this to the teammate who just tweaked their knee"
    send55 = "Send this to the teammate who never warms up"
    fast = {"speed": 1.2, "line_gap": 0.26, "type_tail": 0.2, "outro_seconds": 0.64}
    v119 = variant(k17, "fmt-types-119", "Learn 6 common ways to hurt your knee.", "KNEE INJURIES, EXPLAINED",
                   ["mcl", "dislocation", "acl", "broken"],
                   "new hook + first shot MCL + voice speed 1.12 with slightly tighter pacing; one outro line", send17,
                   speed=1.12, line_gap=0.3, type_tail=0.25)
    for t in v119["types"]:
        if t["name"] == "mcl":
            t["label"] = "SPRAINED MCL"  # said first ("Sprained MCL."): whisper heard "MCL sprain" as "MC Elsbrain" at this speed  # at 1.2x whisper hears "Maniscus" and "MC Elsbrain" without these marks
        t["lines"] = [x.replace("[Meniscus](m\u0259n\u02c8\u026ask\u0259s)", "[Meniscus](m\u025bn\u02c8\u026ask\u0259s)")
                      .replace("MCL sprain.", "Sprained MCL.") for x in t["lines"]]
    v119["title"] = "Learn 6 common ways to hurt your knee"
    v120 = variant(k17, "fmt-types-120", "Some knee injuries happen with nobody touching you. Learn all 6.",
                   "6 KNEE INJURIES TO KNOW", ["jumpers", "acl", "mcl", "meniscus"],
                   "new hook + first shot jumper's knee + types re-ordered (ACL last); original voice speed; one outro line",
                   send17)
    order = ["jumpers", "dislocation", "broken", "mcl", "meniscus", "acl"]
    by = {t["name"]: t for t in v120["types"]}
    v120["types"] = [by[n] for n in order]
    v120["title"] = "6 knee injuries to know: some happen with nobody touching you"
    v121 = variant(k55, "fmt-types-121", "See if your sport made our knee ranking.", "DID YOUR SPORT MAKE THE LIST",
                   ["soccer", "basketball", "football", "volleyball"],
                   "new hook + first shot soccer + voice speed 1.2 with tighter pacing; order #5 to #1 unchanged; one outro line",
                   send55, **fast)
    v121["title"] = "Top 5 sports hardest on your knees: did your sport make the list"
    v122 = variant(k55, "fmt-types-122", "See which sports are hard on your knees, and how.", "HOW SPORTS HURT YOUR KNEES",
                   ["basketball", "volleyball", "soccer", "football"],
                   "new hook + first shot basketball + ends on the #1 shot (no closing chart); original voice speed; order #5 to #1 unchanged; one outro line",
                   send55, end_on_shot=True)
    v122["title"] = "Top 5 sports hardest on your knees: how each one hurts"
    v122["line_gap"], v122["type_tail"] = k55["line_gap"], k55["type_tail"]
    return {"trial_hurt_knee": [clear(v119), clear(v120)], "trial_top_knees": [clear(v121), clear(v122)]}


if __name__ == "__main__":
    for file, qs in build().items():
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps(qs, indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {[q['id'] for q in qs]}")
