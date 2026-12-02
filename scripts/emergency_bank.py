"""Writes the "Minutes to Act" series (Yashas's idea, priority.md Dec 2, 2026) into banks/types/: #1 is a ranked
TOP 5 in the mold of fmt-types-22 ("Top 5 most common sports injuries", 56K), counting 5 to 1 with #1 kept out of the
hook; each emergency shows what is happening on the 3D body and the ONE first thing to do. The step-by-step videos
(one per emergency, from #1 down) follow. Rules for the series: steps worded as the American Heart Association,
American Red Cross, NHS or CDC word them, with the guideline year in the caption; "call 911" in every one; no drug
doses; the caption says "Learn hands-on CPR: a Red Cross or AHA class."; every job is keep_hold until Yashas has
seen #1.

    python scripts/emergency_bank.py

Models: the atlas lungs (lobes y-up, trachea at the origin) and heart (valves at the origin) don't line up in the
parts scene, so the windpipe is drawn as a strap on the neck model, and the heart is its four chambers turned
upright (orient rx 90), as fmt-diagnose-16's trap shot does.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from experiments_bank import BANK, CREDIT, pt, ty  # noqa: E402

PARTS = json.loads((Path(__file__).resolve().parent.parent / "assets" / "models" / "parts.json").read_text())
CALL = "[911](nˈaɪn wˈʌn wˈʌn)"
# the countdown says the bare number ("Five, choking"): whisper hears "number five" as different words from "#5",
# and a plain "two" as "to", so #2 drops its article ("Two, heart attack")
N1, N2, N3, N4, N5 = "[#1](wˈʌn)", "[#2](tˈuː)", "[#3](θɹˈiː)", "[#4](fˈɔːɹ)", "[#5](fˈaɪv)"

# --- the throat: the neck model's bones, the windpipe drawn in front of the cervical spine ---------------------------
NECK = [n for n in PARTS["neck"] if "muscle" not in n and n not in ("Humerus.r", "Scapula.r")]
THROAT_FRAME = [[-0.08, -0.11, 1.33], [0.08, 0.09, 1.63]]
WINDPIPE = {"name": "Windpipe", "from": {"xyz": [0.0, -0.036, 1.505]}, "to": {"xyz": [0.0, -0.027, 1.37]},
            "width": 0.018, "thick": 0.016, "kind": "cartilage"}
FOOD_AT = {"xyz": [0.0, -0.036, 1.486]}
SWELL_AT = {"xyz": [0.0, -0.037, 1.49]}
choking = {"model": "neck", "parts": NECK, "orient": [0, 0, 70], "frame": THROAT_FRAME, "bands": [WINDPIPE],
           "blobs": [{"name": "Food", "at": FOOD_AT, "size": [0.0075, 0.0075, 0.009], "kind": "nucleus",
                      "grow": [0.0, 0.3]}],
           "lit": ["Food"], "hurt": ["Windpipe"], "pin": {"part": "Food", "at": [0.5, 0.5, 0.5]}, "focus": FOOD_AT,
           "zoom": 0.6}
allergy = {"model": "neck", "parts": NECK, "orient": [0, 0, 55], "frame": THROAT_FRAME, "bands": [WINDPIPE],
           "blobs": [{"name": "Swelling", "at": SWELL_AT, "size": [0.017, 0.014, 0.024], "kind": "disc",
                      "grow": [0.0, 1.2]}],
           "lit": ["Windpipe"], "hurt": ["Swelling"], "pin": {"part": "Swelling", "at": [0.5, 0.5, 0.5]},
           "focus": SWELL_AT, "zoom": 0.6}

# --- the brain: a vessel on the left side blocked by a clot, the area it feeds turning red ---------------------------
CLOT_AT = {"xyz": [0.0715, -0.004, 1.637]}
stroke = {"model": "brain", "orient": [0, 0, -90], "frame": [[-0.07, -0.09, 1.50], [0.07, 0.11, 1.70]],
          "bands": [{"name": "Blood vessel", "from": {"xyz": [0.0705, -0.034, 1.627]}, "to": {"xyz": [0.0725, 0.028, 1.648]},
                     "width": 0.0034, "thick": 0.003, "kind": "muscle"}],
          "blobs": [{"name": "Clot", "at": CLOT_AT, "size": [0.0045] * 3, "kind": "cell", "grow": [0.0, 0.25]}],
          "lit": ["Blood vessel"],
          "hurt": ["Precentral gyrus.l", "Postcentral gyrus.l", "Supramarginal gyrus.l",
                   "Opercular part of inferior frontal gyrus.l"],
          "pin": {"part": "Clot", "at": [0.5, 0.5, 0.5]}, "focus": CLOT_AT, "zoom": 0.75}

# --- the heart: the four chambers, upright ---------------------------------------------------------------------------
HEART = ["Right atrium", "Right ventricle", "Left atrium", "Left ventricle"]
HEART_FRAME = [[-0.037, 1.237, -0.032], [0.082, 1.346, 0.081]]
HEART_MID = {"xyz": [0.016, 1.29, 0.04]}
LAD = [[0.3, 0.92, 1.0], [0.42, 0.7, 1.0], [0.55, 0.45, 1.0], [0.68, 0.2, 1.0], [0.75, 0.05, 0.9]]
attack = {"model": "heart", "parts": HEART, "orient": [90, 0, 0], "frame": HEART_FRAME,
          # the artery in short pieces between points on the front of the left ventricle, so it rides the curved
          # surface instead of cutting through it; the clot sits where the blood stops
          "bands": [{"name": f"Coronary artery {k}", "from": pt("Left ventricle", a), "to": pt("Left ventricle", b),
                     "width": 0.0065, "thick": 0.006, "kind": "muscle"}
                    for k, (a, b) in enumerate(zip(LAD, LAD[1:]))],
          "blobs": [{"name": "Clot", "at": pt("Left ventricle", LAD[1]), "size": [0.0065] * 3, "kind": "cell",
                     "grow": [0.0, 0.25]}],
          "lit": [f"Coronary artery {k}" for k in range(len(LAD) - 1)], "hurt": ["Left ventricle"],
          "pin": {"part": "Clot", "at": [0.5, 0.5, 0.5]},
          "focus": HEART_MID, "zoom": 1.25}
QUIVER = [[0, 0, 0, 0]] + [[round(0.05 * k, 2), 1.6 * (-1) ** k, -1.0 * (-1) ** k, 1.2 * (-1) ** (k // 2)]
                           for k in range(1, 81)] + [[4.1, 0, 0, 0]]
arrest = {"model": "heart", "parts": HEART, "orient": [90, 0, 0], "frame": HEART_FRAME,
          "moves": [{"parts": HEART, "pivot": {"xyz": [0.022, 1.29, 0.025]}, "keys": QUIVER}],
          "hurt": HEART, "pin": pt("Left ventricle", [0.7, 0.4, 0.9]), "focus": HEART_MID, "zoom": 1.25}

TYPES = [
    ty("choking", "#5 CHOKING", ["#5 Choking", "back blows, thrusts"], "thud",
       [f"{N5}, choking. Food can block the windpipe, so no air gets in.",
        f"If they can't cough, speak or breathe, call {CALL},",
        "then give five back blows and five abdominal thrusts."], choking),
    ty("allergy", "#4 ANAPHYLAXIS", ["#4 Anaphylaxis", "epinephrine, now"], "thud",
       [f"{N4}, [anaphylaxis](ˌænəfɪlˈæksɪs), a severe allergic reaction.",
        "The throat can swell until breathing gets hard.",
        f"Call {CALL} now, and help them use their epinephrine auto-injector."], allergy),
    ty("stroke", "#3 STROKE", ["#3 Stroke", "BE FAST, call 911"], "thud",
       [f"{N3}, a stroke. Most often, a clot blocks a blood vessel in the brain,",
        "and brain cells start dying within minutes.",
        "Face drooping, arm weakness or trouble speaking?", f"Call {CALL} now, and note when symptoms started."], stroke),
    ty("attack", "#2 HEART ATTACK", ["#2 Heart attack", "call 911, don't drive"], "thud",
       [f"{N2}, heart attack. A blocked artery cuts off blood",
        "to part of the heart muscle.",
        f"Chest pain or pressure? Call {CALL}.",
        "Don't drive yourself to the hospital."], attack),
    ty("arrest", "#1 CARDIAC ARREST", ["#1 Cardiac arrest", "CPR + AED"], "thud",
       [f"{N1}, cardiac arrest. The heart suddenly stops pumping blood,",
        "often because its rhythm turns into a quiver.",
        "Without CPR, the chance of survival drops with every minute.",
        f"Call {CALL}, start CPR, and use an AED as soon as you can."], arrest),
]

WHY = (
    "Our ranking (our judgment, not an official list). In all five, every minute counts: cardiac arrest, severe "
    "choking and anaphylaxis can kill within minutes; a stroke or heart attack does damage every minute, and a heart "
    "attack can suddenly become cardiac arrest. We put cardiac arrest at #1 because the heart has already stopped "
    "pumping blood, so every second counts. "
    "#5 Choking: if an adult can't cough, speak or breathe, call 911 (or have someone call) and give 5 back blows, "
    "then 5 abdominal thrusts, and repeat; use chest thrusts for a pregnant person or someone you can't reach around "
    "(American Red Cross; the AHA 2025 Guidelines use the same 5-and-5 cycle, and chest thrusts in late pregnancy). "
    "#4 Anaphylaxis, a severe allergic reaction: the throat and tongue can swell and make breathing hard; do both "
    "right away: call 911 and help them use their epinephrine auto-injector (have someone else call while you help; if you're alone, "
    "give the epinephrine first, then call) (American Red Cross; NHS; AHA and Red Cross 2024 First Aid Guidelines). "
    "#3 Stroke: most strokes are ischemic, a clot blocking a blood vessel in the brain, and brain cells begin to die "
    "within minutes; BE FAST: Balance loss, Eye (vision) changes, Face drooping, Arm weakness, Speech difficulty, Time to call 911, and "
    "note when symptoms started (American Stroke Association; CDC). "
    "#2 Heart attack: a blocked coronary artery cuts off blood flow to part of the heart muscle; call 911 at the first "
    "warning signs (chest pain or pressure, pain spreading to an arm, the back, neck or jaw, shortness of breath, a cold "
    "sweat, nausea), and don't drive yourself (AHA). "
    "#1 Cardiac arrest: the heart suddenly stops pumping, often because of a chaotic quivering rhythm (ventricular "
    "fibrillation); the chance of survival drops every minute without CPR; call 911, start CPR (push hard and fast in "
    "the center of the chest) and use an AED as soon as one is available (AHA 2025 Guidelines; American Red Cross). "
    "Each one gets its own step-by-step video in this series.")

ITEM = {
    "id": "fmt-types-50", "scene": "parts",
    "for": "Everyone: parents, babysitters, coaches, partners, adult children of aging parents, students in health "
           "classes. They send it to the person they'd want next to them in an emergency, or the one they'd be next to "
           "(protect: five emergencies, one first move each, and a series that teaches each one properly).",
    "experiment": {"variable": "Minutes to Act #1: the ranked Top 5 mold on a protect-someone topic",
                   "compare_with": ["fmt-types-22 (Top 5 most common sports injuries: 56K)",
                                    "fmt-types-20 (Top 5 most painful injuries)"],
                   "hypothesis": "The ranked countdown held attention best (22-27 s watched); a topic everyone wants to "
                                 "know for someone they love should get sent more, and the series promise should get "
                                 "follows.",
                   "judge": "Instagram at 1 and 3 days: shares per person reached first, then follows per 1,000 views, "
                            "then % watched."},
    "hold": True,
    "title": "Top 5 emergencies where you have minutes to act (our ranking)",
    "question": "Which one would you know what to do for?",
    "hook": "Top 5 emergencies where you have minutes to act, and what to do first.",
    "hook_title": "TOP 5 EMERGENCIES: MINUTES TO ACT",
    "intro": "Here's our ranking, from 5 to 1.",
    "flash": ["choking", "allergy", "stroke", "attack"], "flash_seconds": 2.0, "flash_close": True, "flash_hit": "thud",
    "types": TYPES,
    "outro": ["Which one would *you* know what to do for?", "Follow, because each one gets its own video.",
              "Send this to someone you'd want next to you in an emergency."],
    "grid_title": "MINUTES TO ACT",
    "why": WHY,
    "hashtags": ["#cpr", "#firstaid", "#emergency", "#anatomy", "#nursingstudent"],
    "sources": ["https://cpr.heart.org/en/resuscitation-science/cpr-and-ecc-guidelines",
                "https://www.redcross.org/take-a-class/resources/learn-first-aid/adult-child-choking",
                "https://newsroom.heart.org/news/updated-cpr-guidelines-tackle-choking-response-opioid-related-emergencies-and-a-revised-chain-of-survival",
                "https://www.redcross.org/take-a-class/resources/learn-first-aid/allergic-reaction-anaphylaxis",
                "https://www.nhs.uk/conditions/anaphylaxis/",
                "https://www.stroke.org/en/about-stroke/stroke-symptoms",
                "https://www.cdc.gov/stroke/signs-symptoms/index.html",
                "https://www.heart.org/en/health-topics/heart-attack/warning-signs-of-a-heart-attack",
                "https://www.heart.org/en/health-topics/cardiac-arrest/about-cardiac-arrest",
                "https://cpr.heart.org/en/resources/what-is-cpr"],
    "credit": CREDIT,
    "send": "Send this to someone you'd want next to you in an emergency 🚑",
    "music": "ambient-3",
    "caption_second": "Learn hands-on CPR: a Red Cross or AHA class.",
    "caption_extra": "Minutes to Act #1. Follow for #2 👀",
    "goal": "reach",
}

if __name__ == "__main__":
    (BANK / "minutes_top5.json").write_text(json.dumps([ITEM], indent=1, ensure_ascii=False) + "\n")
    print("wrote", ITEM["id"])
