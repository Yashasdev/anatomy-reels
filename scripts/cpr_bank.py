"""Writes "Minutes to Act #2: How to do CPR" (fmt-types-169; priority.md Dec 23, 2026) into banks/types/: the
step-by-step video the series promised after #1 (fmt-types-50, the Top 5 emergencies). Six numbered steps of
Hands-Only CPR for an adult who collapses, worded as the American Heart Association and the American Red Cross word
them (AHA 2025 Guidelines), each shown on the same 3D rig as #1's cardiac arrest: the Z-Anatomy heart with its coronary
arteries and the breastbone over it, laid on its back (Dec 23 stills: upright, the hands stuck out sideways;
lying down, they push down on the chest as in a class). The heart quivers (ventricular fibrillation) and its blood stops; two hands
go on the lower half of the breastbone; every push presses the chest in and squeezes the heart, and the chest comes
back up; the AED's pads go on, a shock runs pad to pad and the pushing starts again at once. One label at a time,
under the heart (#1's rule: every visual element that appears gets a label). keep_hold: Yashas reviews it.

    python scripts/cpr_bank.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from emergency_bank import (CALL, CHEST, CORONARY, CX, CYAN, HBLOOD, HEART, HEART_AXIS, HEART_TISSUE,  # noqa: E402
                            IVORY, LAD, LIME, LV_PIN, NOTE_AT, ORANGE, RCA, VESSELS)
from experiments_bank import BANK, CREDIT, ty  # noqa: E402

RED = [255, 110, 90]
ORIENT = [-90, 0, -90]  # lying on the back, chest up, head to the right, the heart side toward us
AED_AT = [-0.01, -0.185, 1.345]  # above the chest, between the hands and the upper-right pad (lying down)
STOPPED = [[-9, 0.0]]  # no blood moving: the heart isn't pumping
RIDE = [f"{c['name']} {i}" for c in CORONARY for i in (c.get("chains") or range({"LCA": 1, "LAD": 6, "Cx": 6}[c["name"]]))]
LOW_STERNUM = {"part": "Body of sternum", "at": [0.5, 0.0, 0.3]}  # the lower half of the breastbone
HANDS_AT = {"part": "Body of sternum", "at": [0.5, 0.0, 0.3]}
UNDER_HANDS = {"part": "Right ventricle", "at": [0.5, 0.0, 0.4]}  # behind the lower breastbone
AORTA_PIN = {"part": "Ascending aorta", "at": [0.5, 0.0, 0.6]}


def flows(v):
    """#1's blood: the aorta and the coronary arteries, moving with "v" and spurting out with each CPR push."""
    return ([{**HBLOOD, "name": "Aorta", "path": {"path": "Ascending aorta path"}, "n": 10, "v": v, "cpr_v": 0.08,
              "open_end": True, "ride": False},
             {**HBLOOD, "name": "Arch", "path": {"path": "Aortic arch path"}, "n": 16, "v": v, "cpr_v": 0.08,
              "open_end": True, "ride": False}] +
            [{**HBLOOD, "name": f"LAD{c}", "path": {"path": LAD, "chain": c}, "n": 14, "v": v, "cpr_v": 0.05} for c in (0, 2)] +
            [{**HBLOOD, "name": "Cx0", "path": {"path": CX, "chain": 0}, "n": 16, "v": v, "cpr_v": 0.05},
             {**HBLOOD, "name": "RCA0", "path": {"path": RCA, "chain": 0}, "n": 20, "v": v, "cpr_v": 0.05}])


def show(rhythm, notes, v=STOPPED, hands=None, shock=None, pin=None, zoom=1.4, focus=(0.02, -0.065, 1.295), **kw):
    """One step on #1's cardiac-arrest rig, the breastbone in front of the heart from the first frame."""
    organ = {
        "tissue": HEART_TISSUE, "alpha": {"Ascending aorta": 0.55, "Aortic arch": 0.55},
        "also": [{"model": "chest", "parts": CHEST, "kind": "bone", "alpha": 1.0, "fade": [[-9, 1.0]]}],
        "tubes": CORONARY,
        "heart": {"parts": HEART, "pivot": {"xyz": [0.025, -0.03, 1.29]}, "axis": HEART_AXIS, "ride": RIDE,
                  "rhythm": rhythm, "push": {"parts": CHEST, "by": [0, 0.02, 0]}, "vf_by": 0.0008, "vf_shake": 0.0007,
                  "vf_parts": ["Right ventricle", "Left ventricle"], "vf_rgb": [0.0, 0.6, 1.0],
                  "wave_rgb": [0.0, 0.6, 1.0], "wave_glow": 1.4, "wave_width": 0.035, "vf_scale_tex": 30.0,
                  "vf_width": 0.02, "vf_mask": [9.0, 0.44], "vf_glow": 4.0, "cpr_glow": 3.0},
        "flows": flows(v),
        "notes": [{"place": NOTE_AT, **n} for n in notes]}
    if hands:
        organ["hands"] = {"at": HANDS_AT, "rot": [0, 180, 0], "size": 0.6, "lift": [0, -0.05, 0.02], "on": hands}
    if shock:
        organ["shock"] = shock
    return {"model": "heart_vessels", "parts": HEART + VESSELS, "orient": ORIENT,
            "frame": [[-0.06, -0.13, 1.22], [0.10, 0.03, 1.40]], "smooth": HEART, "organ": organ,
            "pin": pin or {"part": "Left ventricle", "at": [0.7, 0.3, 0.4]}, "focus": {"xyz": list(focus)}, "zoom": zoom,
            **kw}


# 1: they've collapsed. The heart is quivering, not pumping; nothing moves in the arteries.
check = show([[-9, 99, "vf"]],
             [{"text": "CHAOTIC SIGNALS\nNO PUMPING", "when": [0.3, "E0"], "pins": [LV_PIN], "color": CYAN},
              {"text": "NO NORMAL BREATHING?\nSTART CPR", "when": ["L1+0.2", "END"], "pins": [LV_PIN], "color": RED}],
             flash_window=[0.3, 1.3], chart_t="L1")

# 2: call for help. Still quivering, still no blood moving.
call = show([[-9, 99, "vf"]],
            [{"text": "NO BLOOD FLOWING", "when": [0.3, "END"], "pins": [AORTA_PIN], "color": RED}],
            pin={"part": "Ascending aorta", "at": [0.4, 0.0, 0.8]}, chart_t="L1")

# 3: hands on. The breastbone lights up, then two hands land on its lower half (no pushing yet).
hands = show([[-9, 99, "vf"]],
             [{"text": "BREASTBONE", "when": [0.3, "L1"], "pins": [{"part": "Body of sternum", "at": [0.5, 0.0, 0.75]}],
               "color": IVORY},
              {"text": "LOWER HALF", "when": ["L1", "END"], "pins": [LOW_STERNUM], "color": ORANGE}],
             hands=[[-9, 0.0], ["L1+0.2", 0.0], ["L1+0.7", 1.0], [99, 1.0]],
             pin=UNDER_HANDS, chart_t="L1+0.8")

# 4: push. Every push presses the chest in and squeezes the heart (blood spurts out), then the chest comes back up.
push = show([[-9, 0.2, "vf"], [0.2, 99, "cpr"]],
            [{"text": "AT LEAST 2 INCHES", "when": [0.4, "L1"], "pins": [{"obj": "Hands"}], "color": ORANGE},
             {"text": "100-120 A MINUTE", "when": ["L1", "L2"], "pins": [{"obj": "Hands"}], "color": ORANGE},
             {"text": "LET THE CHEST\nCOME BACK UP", "when": ["L2", "END"], "pins": [LOW_STERNUM], "color": IVORY}],
            hands=[[-9, 1.0]], pin=UNDER_HANDS, flash_window=["L1", "L1+1.0"], chart_t="L1")

# 5: the AED. Pads on while the pushing goes on, hands off, the shock runs pad to pad, then the pushing starts again.
SHOCK_T = "E1-0.35"
aed = show([[-9, "L1+0.6", "cpr"], ["L1+0.6", SHOCK_T, "vf"], [SHOCK_T, "L2", "still"], ["L2", 99, "cpr_after"]],
           [{"text": "TURN IT ON\nFOLLOW ITS VOICE", "when": [0.3, "L1"], "pins": [{"obj": "AED"}], "color": LIME},
            {"text": "AED PADS", "when": ["L1", SHOCK_T], "pins": [{"obj": "Pad 0"}, {"obj": "Pad 1"}],
             "color": LIME},
            {"text": "SHOCK: NOBODY\nTOUCHES THEM", "when": [SHOCK_T, "L2"], "pins": [{"obj": "Spark"}], "color": CYAN},
            {"text": "PUSH AGAIN\nRIGHT AWAY", "when": ["L2", "END"], "pins": [{"obj": "Hands"}], "color": ORANGE}],
           v=[[-9, 0.03], ["L1+0.6", 0.03], ["L1+0.9", 0.0], ["L2", 0.0], ["L2+0.3", 0.03]],
           hands=[[-9, 1.0], ["L1+0.45", 1.0], ["L1+0.7", 0.0], ["L2-0.25", 0.0], ["L2", 1.0], [99, 1.0]],
           shock={"on": 0.0, "t": SHOCK_T, "dur": 0.6, "head": 0.007, "bead": 0.003, "trail": 0.09, "strength": 12.0,
                  "rgb": [0.2, 0.8, 1.0], "pad": [0.034, 0.046],
                  "box": {"at": {"xyz": AED_AT}, "size": [0.05, 0.016, 0.038], "tilt": [0, 0, 15]},
                  "pads": [{"at": {"xyz": [-0.072, -0.105, 1.37]}, "on": "L1+0.0", "tilt": [0, 0, 20], "sag": [-0.012, 0, 0]},
                           {"at": {"xyz": [0.118, -0.03, 1.225]}, "on": "L1+0.25", "tilt": [0, 0, -25], "sag": [0, 0, -0.02]}],
                  "path": [{"xyz": [-0.072, -0.11, 1.37]}, {"xyz": [-0.025, -0.145, 1.335]}, {"xyz": [0.035, -0.10, 1.29]},
                           {"xyz": [0.075, -0.075, 1.255]}, {"xyz": [0.118, -0.036, 1.225]}]},
           pin={"xyz": AED_AT}, flash_window=["E1-0.9", "E1+0.1"], chart_t="L0+1.0")

# 6: don't stop. The pushes go on to the end (no shock, no pads: this is the step for whoever is pushing).
keep = show([[-9, 99, "cpr"]],
            [{"text": "KEEP GOING", "when": [0.3, "L1"], "pins": [{"obj": "Hands"}], "color": ORANGE},
             {"text": "TIRED? SWAP\nEVERY 2 MINUTES", "when": ["L1", "L2"], "pins": [{"obj": "Hands"}], "color": ORANGE},
             {"text": "TRAINED?\n30 PUSHES, 2 BREATHS", "when": ["L2", "END"], "pins": [{"obj": "Hands"}], "color": IVORY}],
            hands=[[-9, 1.0]], pin=UNDER_HANDS, chart_t="L1")

TYPES = [
    ty("check", "STEP 1: CHECK", ["1 Check", "tap, shout,", "breathing normally?"], "thud",
       ["Step one: tap them and shout. No response?",
        "Check their breathing. Gasping is not normal breathing."], check),
    ty("call", "STEP 2: CALL 911", ["2 Call 911", "and get an AED"], "none",
       [f"Step two: call {CALL}, or point at someone and tell them to call.",
        "Send someone for an AED, the machine that can shock the heart."], call),
    ty("hands", "STEP 3: HANDS ON", ["3 Hands on", "center of the chest"], "none",
       ["Step three: put the heel of your hand on the center of the chest,",
        "on the lower half of the breastbone, other hand on top."], hands),
    ty("push", "STEP 4: PUSH", ["4 Push", "2+ inches,", "100-120 a minute"], "thud",
       ["Step four: push hard and fast, at least two inches deep,",
        "[100 to 120](wˈʌn hˈʌndɹɪd tə wˈʌn hˈʌndɹɪd twˈɛnti) pushes a minute.",
        "Let the chest come all the way back up after each push."], push),
    ty("aed", "STEP 5: AED", ["5 Use the AED", "follow its voice"], "none",
       ["Step five: when the AED arrives, turn it on and follow its voice.",
        "Pads on the bare chest. Nobody touches them during the shock.",
        "Then start pushing again right away."], aed),
    ty("keep", "STEP 6: DON'T STOP", ["6 Don't stop", "until help takes over"], "none",
       ["Step six: don't stop until help takes over.",
        "Getting tired? Swap with someone about every two minutes.",
        "Trained in CPR? Add two breaths after every [30](θˈɜːɾi) pushes."], keep),
]

STEPS = ("1. Check: make sure the scene is safe, then tap them and shout. No response, and not breathing normally (gasping doesn't count)?\n"
         "2. Call 911, or tell someone to, and send someone for an AED.\n"
         "3. Heel of one hand on the center of the chest (the lower half of the breastbone), other hand on top.\n"
         "4. Push hard and fast: at least 2 inches deep, 100 to 120 pushes a minute, and let the chest come all the "
         "way back up after each push.\n"
         "5. Use the AED as soon as it arrives: turn it on and follow its voice. Nobody touches them during the shock, "
         "then start pushing again right away.\n"
         "6. Don't stop until help takes over. Tired? Swap with someone about every 2 minutes.\n"
         "Trained in CPR? Add 2 breaths after every 30 pushes.")

WHY = (
    "Hands-Only CPR for an adult who suddenly collapses, as the American Heart Association teaches it: call 911 "
    "and push hard and fast in the center of the chest (AHA Hands-Only CPR; 2025 AHA Guidelines for CPR and Emergency "
    "Cardiovascular Care). If someone is unresponsive and not breathing normally, or only gasping, call 911 (or have "
    "someone call) and get an AED, then start CPR. Hands: the heel of one hand on the lower half of the breastbone, in "
    "the center of the chest, the other hand on top. Push at least 2 inches (5 cm) deep at 100 to 120 compressions a "
    "minute, and let the chest come all the way back up between compressions (full recoil). Use an AED as soon as one "
    "is available: turn it on and follow its voice prompts; nobody touches the person during the shock; restart "
    "compressions right after the shock. Keep going until EMS or another trained rescuer takes over, or the person "
    "shows an obvious sign of life; with more than one rescuer, switch who pushes about every 2 minutes. Trained "
    "rescuers add rescue breaths: 30 compressions, then 2 breaths (AHA 2025; American Red Cross). Children, and people who drowned or overdosed, need rescue breaths too: another reason to take a class. "
    "On screen: the heart quivering (ventricular fibrillation, a common rhythm in cardiac arrest) and not pumping, "
    "then the hands pushing on the breastbone. Learn it hands-on in a Red Cross or AHA "
    "class.")

ITEM = {
    "id": "fmt-types-169", "scene": "parts",
    "for": "Everyone who'd want to be useful if someone collapsed: parents, babysitters, coaches, teachers, partners, "
           "adult children of aging parents, students in health classes. They send it to the person they'd want next "
           "to them if they collapsed (their partner, parents, roommates, teammates), and save it to come back to: "
           "six numbered steps that could save a life (protect).",
    "experiment": {"variable": "Minutes to Act #2: the numbered how-to (a save-and-send step video) on the 3D heart",
                   "compare_with": ["fmt-types-50 (Minutes to Act #1, Top 5 emergencies: IG 2.1K at 7 days)"],
                   "hypothesis": "A step video people keep for an emergency gets saved and sent more than the ranked "
                                 "Top 5 did, even if it reaches fewer people.",
                   "judge": "Instagram at 1 and 3 days: saves and shares per person reached first, then follows per "
                            "1,000 views, then % watched."},
    "hold": True,
    "title": "How to do CPR in 6 steps",
    "question": "Have you ever taken a CPR class?",
    "hook": "If someone collapses in front of you, this is what you do.",
    "hook_title": "HOW TO DO CPR",
    "skip_intro": True,
    "intro": "Six steps.",
    "flash": ["check", "hands", "push", "aed"], "flash_seconds": 2.0, "flash_close": True, "flash_hit": "thud",
    "types": TYPES,
    "outro": ["Send this to someone you'd want next to you."],
    "end_seconds": 1.2,
    "grid_title": "HOW TO DO CPR",
    "speed": 1.2, "line_gap": 0.28, "type_tail": 0.2,
    "caption_clear": True,
    "why": WHY,
    "hashtags": ["#cpr", "#firstaid", "#emergency", "#anatomy", "#nursingstudent"],
    "sources": ["https://cpr.heart.org/en/resuscitation-science/cpr-and-ecc-guidelines",
                "https://cpr.heart.org/en/cpr-courses-and-kits/hands-only-cpr",
                "https://www.redcross.org/take-a-class/cpr/performing-cpr/cpr-steps",
                "https://www.redcross.org/take-a-class/resources/learn-first-aid/cardiac-arrest",
                "https://www.heart.org/en/health-topics/cardiac-arrest/about-cardiac-arrest"],
    "credit": CREDIT,
    "send": "Send this to someone you'd want next to you 🫀",
    "music": "ambient-3",
    "caption_first": "How to do CPR, if someone collapses in front of you:\n" + STEPS,
    "caption_second": "Learn hands-on CPR: a Red Cross or AHA class.\nNot medical advice. In an emergency, call 911.",
    "caption_extra": "Minutes to Act #2",
    "goal": "study",
}

if __name__ == "__main__":
    (BANK / "minutes_cpr.json").write_text(json.dumps([ITEM], indent=1, ensure_ascii=False) + "\n")
    print("wrote", ITEM["id"])
