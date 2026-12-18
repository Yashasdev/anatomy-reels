"""Writes the Dec 17 Instagram TRIAL variants, batch D (brief: trial-variants-dec17.md, plus the extra rule that a re-run
must change more of the body than the opening, so Instagram doesn't flag it as a duplicate).

    python scripts/trial_d_bank.py

fmt-types-127, 128: from fmt-types-10 (every way you can hurt your ankle; 1.4 follows per 1K views), written to
banks/types/trial_ankle.json. Each has its own hook, title and first shot, the SIX TYPES RE-ORDERED (a different
order for each; "peroneal" always follows "broken" because its first line says "that bump", and "fifth" always follows
"rolled" because it says "Roll your ankle"), one outro line and a short end screen. They differ from each other in the
voice: 127 is at the source pace, 128 at speed 1.12 with tighter gaps. The teaching lines are the source's, word for word.

fmt-diagnose-38, 39: from fmt-diagnose-04 (the "Diagnose This" arm abduction case, supraspinatus; 4.7 follows per 1K
views), written to banks/diagnose/trial_abduction.json. The original was a Remotion card video from Nov 16 and was
never in a bank, so these are NEW studio-engine items (anatomy/diagnose.py: a case, four choices, the answer lit on
real 3D, the trap, a send line) with the same case and the same teaching (the supraspinatus starts the lift, the deltoid
takes over). A Diagnose video has a fixed shot order (case, question, answer, trap, send), so the body is changed by
presenting the case in a different order, reshuffling the choices (the answer letter moves), a different camera for
each shot and the reveal/trap lines re-ordered; they differ from each other in the voice (38 at source pace, 39 at 1.12).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from value_b_bank import compact  # noqa: E402
from writer_bank import BANK  # noqa: E402


def src(file, id_):
    return next(q for q in json.loads((BANK / f"{file}.json").read_text()) if q["id"] == id_)


def variant(q, id_, hook, title, flash, note, outro, order, **keys):
    import copy
    v = copy.deepcopy(q)
    for k in ("hold", "experiment", "line_gap", "type_tail", "flash_mystery", "factcheck"):
        v.pop(k, None)
    by = {t["name"]: t for t in v["types"]}
    assert sorted(order) == sorted(by), "same types, new order"
    v["types"] = [by[n] for n in order]
    assert set(flash) <= set(by) and flash[0] != q["flash"][0]
    v.update({"id": id_, "trial": True, "trial_of": q["id"], "variant": note, "hook": hook, "hook_title": title,
              "skip_intro": True, "flash": flash, "flash_close": True, "outro": [outro], "caption_first": hook,
              "end_seconds": 1.0, "caption_clear": True, **keys})
    v["send"] = outro + " \U0001f9b6"
    return v


# what must clear the captions in each ankle shot: the lowest-lying thing at the injury (the "clear" framing counts
# only these parts, not the whole leg hanging below; fmt-types-109 / trial_c)
SUBJECT = {"rolled": ["Talus.r", "Calcaneus.r"], "high": ["Talus.r"], "broken": ["Fibula.r"],
           "fifth": ["Fifth metatarsal bone.r"], "peroneal": ["Calcaneus.r", "Cuboid bone.r"], "achilles": ["Calcaneus.r"]}


def resplit(v):
    """Same words, split where whisper hears them: "...Roll your ankle, and a ligament" (line end) came back "alligament"
    (the source fmt-types-10 has the same miss)."""
    for t in v["types"]:
        if t["name"] == "fifth":
            assert t["lines"][:2] == ["Fifth metatarsal. Roll your ankle, and a ligament",
                                      "can pull a chip off the bone on the outside of your foot."]
            t["lines"] = ["Fifth metatarsal. Roll your ankle,",
                          "and a ligament can pull a chip off the bone on the outside of your foot.", t["lines"][2]]
    return v


def clear(v):
    for t in v["types"]:
        t["show"]["clear_parts"] = [n for n in SUBJECT[t["name"]] if n in t["show"]["parts"]]
    return v


def ankle():
    a = src("ankle", "fmt-types-10")
    cap = "Can't put weight on it? Get it checked \U0001fa7a"
    v127 = variant(a, "fmt-types-127", "If you've rolled your ankle, learn the other 5 ways to hurt it.",
                   "ROLLED YOUR ANKLE? LEARN THE OTHER 5",
                   ["peroneal", "fifth", "broken", "rolled"],
                   "new hook + title, peroneal tendons open, types re-ordered (high sprain first, Achilles in the middle); source voice pace; one outro line",
                   "Send this to the friend who rolls their ankle every game.",
                   ["high", "rolled", "fifth", "achilles", "broken", "peroneal"], caption_extra=cap)
    v128 = variant(a, "fmt-types-128", "Not every ankle injury is a sprain. Learn 6 ways to hurt it.",
                   "NOT EVERY ANKLE INJURY IS A SPRAIN",
                   ["broken", "high", "rolled", "fifth"],
                   "new hook + title, broken ankle opens, types re-ordered (Achilles first, rolled ankle last but one); voice speed 1.12 with tighter pacing; one outro line",
                   "Send this to the friend who keeps playing on a sore ankle.",
                   ["achilles", "broken", "peroneal", "rolled", "fifth", "high"], caption_extra=cap,
                   speed=1.12, line_gap=0.26, type_tail=0.2, outro_seconds=0.64)
    return {"trial_ankle": [clear(resplit(v127)), clear(resplit(v128))]}


# --- Diagnose: the arm abduction case (fmt-diagnose-04) ---------------------------------------------------------------
DIAG = BANK.parent / "diagnose"
SH_PARTS = ["Clavicle.r", "Scapula.r", "Humerus.r", "Supraspinatus muscle.r", "Infraspinatus muscle.r",
            "Teres minor muscle.r", "Subscapularis muscle.r"]
CUFF = ["Infraspinatus muscle.r", "Teres minor muscle.r", "Subscapularis muscle.r"]
SUPRA = "Supraspinatus muscle.r"
DELT = ["Acromial part of deltoid muscle.r", "Clavicular part of deltoid muscle.r", "Scapular spinal part of deltoid muscle.r"]
DELT_PARTS = ["Clavicle.r", "Scapula.r", "Humerus.r", SUPRA] + DELT
WIDE = [[-0.26, -0.06, 1.18], [-0.01, 0.12, 1.45]]
TIGHT = [[-0.21, 0.0, 1.3], [-0.06, 0.11, 1.43]]
PIVOT = {"fit": "Humerus.r", "at": [0.9, 0.5, 0.92], "r": 0.02}


def pt(part, at, **kw):
    return {"part": part, "at": at, **kw}


def lift(keys):
    return [{"parts": ["Humerus.r"], "pivot": PIVOT, "keys": keys}]


# the arm tries and can't start (stuck within about 8 degrees), and the same arm helped past 15 degrees lifts on
STUCK = [[0, 0, 0, 0], [0.6, 0, 8, 0], [1.2, 0, 0, 0], [1.8, 0, 8, 0], [2.4, 0, 0, 0]]
HELPED = [[2.8, 0, 14, 0], [4.2, 0, 78, 0], [60, 0, 78, 0]]
UP_FIRST = [[0, 0, 0, 0], [0.5, 0, 14, 0], [1.9, 0, 78, 0], [3.0, 0, 78, 0], [3.6, 0, 0, 0], [4.2, 0, 8, 0],
            [4.8, 0, 0, 0], [5.4, 0, 8, 0], [6.0, 0, 0, 0], [60, 0, 0, 0]]
TRY_FIRST = STUCK + HELPED
SEND_LIFT = [[0, 0, 0, 0], [0.8, 0, 14, 0], [2.2, 0, 70, 0], [60, 0, 70, 0]]


def abduction(vid, subtitle, hook_title, case, ask, reveal, trap, send_line, choices, answer, trap_letter, labels,
              cams, note, **extra):
    """cams: the camera (orient, zoom) of each show; the case's arm keys are in cams["moves"]."""
    c = cams
    sup = pt(SUPRA, [0.15, 0.5, 0.8])
    spot = pt("Humerus.r", [0.0, 0.35, 0.86])  # the outer side of the top of the arm bone
    mv = lift(c["moves"])
    shows = {
        "case": {"model": "shoulder", "parts": SH_PARTS, "ghost": CUFF, "orient": c["case"][0], "frame": WIDE, "moves": mv,
                 "pin": {"part": "pain", "at": [0.5, 0.5, 0.5]}, "focus": spot, "zoom": c["case"][1],
                 "blobs": [{"name": "pain", "at": spot, "size": [0.012] * 3, "kind": "disc", "grow": [0.0, 0.25]}],
                 "hurt": ["pain"], "pulse": 1.4},
        "question": {"model": "shoulder", "parts": SH_PARTS, "ghost": CUFF, "orient": c["question"][0], "frame": WIDE,
                     "pin": spot, "focus": spot, "zoom": c["question"][1]},
        "answer": {"model": "shoulder", "parts": SH_PARTS, "ghost": CUFF, "orient": c["answer"][0], "frame": TIGHT,
                   "moves": lift(SEND_LIFT), "lit": [SUPRA], "pin": sup,
                   "focus": pt(SUPRA, [0.3, 0.5, 0.7]), "zoom": c["answer"][1]},
        "trap": {"model": "neck", "parts": DELT_PARTS, "ghost": ["Clavicle.r", "Scapula.r", "Humerus.r", SUPRA],
                 "orient": c["trap"][0], "frame": WIDE, "hurt": DELT, "pin": pt(DELT[0], [0.5, 0.5, 0.6]),
                 "focus": pt(DELT[0], [0.5, 0.5, 0.6]), "zoom": c["trap"][1]},
        "send": {"model": "shoulder", "parts": SH_PARTS, "ghost": CUFF, "orient": c["send"][0], "frame": TIGHT,
                 "lit": [SUPRA], "pin": sup, "zoom": c["send"][1]},
    }
    return {
        "id": vid, "subtitle": subtitle, "trial": True, "trial_of": "fmt-diagnose-04", "variant": note,
        "for": "Nursing, PT, pre-med and A&P students (the rotator cuff muscles and what each one does are on every "
               "shoulder exam); they send it to the classmate who mixes up the cuff muscles (help and a light tease).",
        "hook_title": hook_title, "title": "Diagnose this",
        "lines": {"case": case, "ask": ask, "reveal": reveal, "trap": trap, "send": [send_line]},
        "question": ask[0], "choices": choices, "answer": answer, "trap": trap_letter,
        "symptom_label": labels[0], "answer_label": "SUPRASPINATUS", "trap_label": "TRAP: DELTOID",
        "shows": shows,
        "why": "Classic textbook teaching: the supraspinatus, the rotator cuff muscle on top of the shoulder blade, helps "
               "start abduction (roughly the first 15 degrees); then the deltoid, the main abductor of the arm, does most "
               "of the work. (Modern studies show both muscles work through the range.) The deltoid is the trap: it is the "
               "main lifter from about 15 to 90 degrees, not the muscle this case points to.",
        "hashtags": ["#anatomy", "#rotatorcuff", "#physicaltherapy", "#premed", "#nursingstudent"],
        "sources": ["https://www.ncbi.nlm.nih.gov/books/NBK441844/", "https://pubmed.ncbi.nlm.nih.gov/23265661/", "https://www.ncbi.nlm.nih.gov/books/NBK537148/", "https://www.ncbi.nlm.nih.gov/books/NBK537202/",
                    "https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs"],
        "send": send_line + " \U0001f4aa", "credit": "3D model: Z-Anatomy / BodyParts3D (CC BY-SA 4.0)", **extra}


SUPRA_SAY = "[supraspinatus](sˌuːpɹəspaɪnˈɑːtəs)"


def diagnose():
    # 38: the case is told in the other order (the helped lift first, then the failed start), choices shuffled (the answer
    # is B), the reveal puts the 15 degrees first, a camera from the front and then from behind; source voice pace
    d38 = abduction(
        "fmt-diagnose-38", "Which muscle starts the lift", "THE ARM THAT WON'T START THE LIFT",
        ["Learn which muscle helps start lifting your arm.",
         "A patient's arm lifts fine once someone helps it past 15 degrees.",
         "But alone, they can't start lifting it out to the side."],
        ["Which muscle is injured?", "Comment your answer."],
        [f"It's B, the {SUPRA_SAY}.", "Classically, it helps start the lift, about the first 15 degrees.", "Then the deltoid does most of the work."],
        ["The deltoid is the trap.", "It does most of the big lift, from about 15 to 90 degrees."],
        "Send this to the classmate who mixes up the rotator cuff muscles.",
        ["Teres minor", "Supraspinatus", "Deltoid", "Infraspinatus"], "B", "C", ["CAN'T START THE LIFT"],
        {"moves": UP_FIRST, "case": ([0, 0, -20], 0.6), "question": ([10, 0, -30], 0.6), "answer": ([60, 0, 180], 0.6),
         "trap": ([0, 0, -20], 0.5), "send": ([60, 0, 170], 0.85)},
        "new hook + title + first frame (the helped lift, front view); case told in the other order; choices shuffled "
        "(answer B, trap C); reveal re-ordered; new cameras; source voice pace; one send line")
    # 39: the case in the source order but behind the shoulder, choices shuffled differently (the answer is A), the
    # reveal puts the deltoid hand-over first, a camera from behind, above and the side; voice speed 1.12
    d39 = abduction(
        "fmt-diagnose-39", "Name the muscle", "THIS ARM CAN'T START LIFTING. WHY?",
        ["Think you know your shoulder muscles? Try this patient.",
         "They can't start lifting their arm out to the side.",
         "Help it past 15 degrees, and they lift it fine."],
        ["Which muscle is injured?", "Comment your answer."],
        [f"It's A, the {SUPRA_SAY}.", "Classically, after about 15 degrees, the deltoid does most of the work.", f"Before that, the {SUPRA_SAY} helps get it going."],
        ["The deltoid is the trap.", "It's the main lifter from about 15 to 90 degrees."],
        "Send this to your study partner before the shoulder exam.",
        ["Supraspinatus", "Infraspinatus", "Teres minor", "Deltoid"], "A", "D", ["WON'T START LIFTING"],
        {"moves": TRY_FIRST, "case": ([20, 0, 200], 0.6), "question": ([20, 0, 190], 0.6), "answer": ([25, 0, 225], 0.6),
         "trap": ([0, 0, 160], 0.5), "send": ([20, 0, 205], 0.85)},
        "new hook + title + first frame (the stuck arm, seen from behind); choices shuffled (answer A, trap D); reveal "
        "re-ordered (deltoid hand-over first); cameras from behind; voice speed 1.12; one send line",
        speed=1.12)
    return {"trial_abduction": [d38, d39]}


if __name__ == "__main__":
    for file, qs in {**ankle()}.items():
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps(qs, indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {[q['id'] for q in qs]}")
    for file, qs in diagnose().items():
        path = DIAG / f"{file}.json"
        path.write_text(json.dumps(qs, indent=1, ensure_ascii=False) + "\n")
        print(f"{path.relative_to(DIAG.parent.parent)}: {[q['id'] for q in qs]}")
