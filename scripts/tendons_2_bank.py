"""Writes fmt-types-137, "Top 5 most painful tendons to tear, part 2 (our ranking)", into banks/types/top_tendons_2.json.

The sequel fmt-types-96 promised ("follow for part 2"): fmt-types-96 went hot on Dec 19 (3.6K views against a 528
median). TikTok-aimed like its parent (priority.md, Dec 11): a visceral body topic, 61+ s so it qualifies for Creator
Rewards, our ranking with #1 kept out of the hook. None of its five tendons repeats fmt-types-96 (rotator cuff,
hamstring, biceps, quadriceps, Achilles). Every shot reuses a block that already rendered well: mallet finger
(fmt-types-38), the peroneal tendons slipping (fmt-types-10), the groin tear (fmt-types-34), the hip flexor tear
(fmt-types-40) and the patellar tendon tearing as the kneecap rides up (fmt-types-39).

    python scripts/tendons_2_bank.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from writer_bank import BANK, CREDIT, TEAR, old, ty  # noqa: E402

N = {n: f"[#{n}](nˈʌmbɚ {ph})" for n, ph in ((1, "wˈʌn"), (2, "tˈuː"), (3, "θɹˈiː"), (4, "fˈɔːɹ"), (5, "fˈaɪv"))}
PERONEAL = "[peroneal](pɛɹoʊnˈiəl)"
PATELLAR = "[patellar](pətˈɛlɚ)"


def shot(file, name):
    s = old(file, name)
    s["chart_t"] = 1.0
    return s


TYPES = [
    ty("mallet", "#5 MALLET FINGER", ["#5 Mallet finger", "tip droops"], "pop",
       [f"{N[5]}, mallet finger.",
        "A ball jams your fingertip, and the tendon that straightens it [tears](tˈɛɹz).",
        "Now the tip droops and won't straighten on its own."], shot("hurt_hand", "mallet")),
    ty("peroneal", "#4 PERONEAL", ["#4 Peroneal", "behind the ankle"], "thud",
       [f"{N[4]}, the {PERONEAL} tendons, behind the bony bump on the outside of your ankle.",
        f"Roll your ankle hard, and they can {TEAR}, or slip out of their groove.",
        "It's often mistaken for a plain ankle sprain."], shot("ankle", "peroneal")),
    ty("groin", "#3 GROIN", ["#3 Groin", "kicking, cutting"], "pop",
       [f"{N[3]}, your groin. That's the tendon high on your inner thigh.",
        "The adductor longus pulls your leg in toward the other one.",
        f"Kick or cut hard, and it can {TEAR} near your pubic bone."], shot("hurt_thigh", "groin")),
    ty("flexor", "#2 HIP FLEXOR", ["#2 Hip flexor", "a hard kick"], "pop",
       [f"{N[2]}, the [rectus femoris](ɹˈɛktəs fˈɛmɚɹɪs), at the front of your hip.",
        "It's the one quad muscle that also lifts your thigh.",
        f"Kick a ball hard, and it can {TEAR} up near your hip.",
        "In teens, its tendon can even pull a chip of bone off the pelvis."], shot("hurt_hip", "flexor")),
    ty("patellar", "#1 PATELLAR", ["#1 Patellar", "can't straighten"], "pop",
       [f"{N[1]}, the {PATELLAR} tendon, just below your kneecap.",
        "It links your kneecap to your shin bone.",
        f"Land hard from a jump, and it can {TEAR} right through.",
        "Your kneecap rides up, and you can't straighten your leg."], shot("hurt_knee_2", "tendon")),
]

ITEM = {
    "id": "fmt-types-137", "scene": "parts",
    "for": "The TikTok audience of the painful-tendons ranking (fmt-types-96, hot Dec 19) and of the painful-bones "
           "ranking (2.2M TikTok), plus anyone who plays a sport or has rolled an ankle. They argue the order in the "
           "comments ('patellar over Achilles? no way') and send it to the friend who walks off every injury (a tease "
           "with a real warning: a 'sprain' can be a torn tendon). Each entry names the tendon, where it is and how it "
           "tears, so it still teaches anatomy.",
    "goal": "reach", "sports": False,
    "experiment": {
        "variable": "TikTok sequel: part 2 of a ranking that went hot (fmt-types-96), made 61+ s long so it qualifies "
                    "for TikTok's Creator Rewards (over 1 minute)",
        "compare_with": ["fmt-types-96 (Top 5 most painful tendons to tear: hot Dec 19)",
                         "fmt-types-20 (Top 5 most painful bones to break: 2.24M TikTok views, 14K Instagram)"],
        "hypothesis": "The part 1 viewers who were promised a part 2 come back for it, and the debate over #1 "
                      "drives comments like part 1.",
        "judge": "TikTok at 1 and 3 days: views and % watched against TikTok's own median (anatomy/hits.py per "
                 "platform), then shares; Instagram judged separately."},
    "title": "Top 5 most painful tendons to tear, part 2 (our ranking)",
    "question": "What would you put at #1?",
    "hook": f"Top 5 most painful tendons to {TEAR}, part two. {N[1]} isn't even close.",
    "hook_title": "MOST PAINFUL TENDONS TO TEAR, PART 2",
    "intro": "Here's our ranking, from 5 to 1.",
    "flash": ["mallet", "peroneal", "groin", "flexor"], "flash_seconds": 2.0, "flash_close": True,
    "flash_hit": "pop",
    "types": TYPES,
    "outro": ["Felt a pop, and now it's weak? Get it checked.",
              f"What's *your* {N[1]}? Comment below.",
              "Save this, and follow for part 3.",
              "Send this to the friend who walks off every injury."],
    "grid_title": "MOST PAINFUL TENDONS, PART 2",
    "why": "Our ranking (our judgment); every fact is sourced. Mallet finger: the extensor tendon that straightens the "
           "fingertip is injured, usually when an object such as a ball strikes the tip of a straight finger and "
           "forces it to bend; the fingertip droops and cannot straighten on its own (AAOS OrthoInfo). Peroneal "
           "tendons: two tendons (peroneus longus and brevis) run side by side behind the outer ankle bone (the "
           "lateral malleolus of the fibula); they can tear or slip out of their groove (subluxation), often with an "
           "ankle sprain or injury, and these injuries are often misdiagnosed as a simple ankle sprain (AAOS OrthoInfo; "
           "ACFAS FootHealthFacts). Groin strain: the adductor longus is the adductor muscle most often injured; the "
           "adductors pull the leg toward the midline; injuries happen with kicking and sudden changes of direction "
           "and are common in soccer and ice hockey; the adductor longus attaches to the pubic bone (StatPearls; "
           "AAOS OrthoInfo). Rectus femoris: the only quadriceps muscle that crosses the hip, so it also flexes the "
           "hip; it is injured in kicking and sprinting; in adolescents the pull can avulse a piece of bone from the "
           "anterior inferior iliac spine of the pelvis (StatPearls; AAOS OrthoInfo). Patellar tendon: joins the "
           "bottom of the kneecap to the top of the shinbone (tibia); a tear often happens when landing from a jump "
           "with the knee partly bent; with a complete tear the kneecap can move up into the thigh and the person "
           "cannot straighten the knee (AAOS OrthoInfo). A sudden pop with weakness after an injury should be checked "
           "by a doctor: some tears need surgery soon.",
    "hashtags": ["#tendon", "#injury", "#anatomy", "#kneeinjury", "#sportsmedicine"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/mallet-finger-baseball-finger/",
                "https://www.orthoinfo.org/en/diseases--conditions/peroneal-tendon-tears/",
                "https://www.foothealthfacts.org/conditions/peroneal-tendon-injuries",
                "https://www.ncbi.nlm.nih.gov/books/NBK557534/",
                "https://www.orthoinfo.org/en/diseases--conditions/groin-strain/",
                "https://www.ncbi.nlm.nih.gov/books/NBK545240/",
                "https://www.orthoinfo.org/en/diseases--conditions/patellar-tendon-tear/"],
    "credit": CREDIT,
    "send": "Send this to the friend who walks off every injury 🦵",
    "music": "ambient-3", "line_gap": 0.32, "type_tail": 0.15, "speed": 1.1,
    "caption_first": "Top 5 most painful tendons to tear, part 2 (our ranking) 😬",
    "caption_second": "Part 2 of the painful tendons video: five more tendons, where each one is and how it tears.",
    "youtube_title": "Top 5 most painful tendons to tear, part 2 (our ranking)",
}

if __name__ == "__main__":
    (BANK / "top_tendons_2.json").write_text(json.dumps([ITEM], indent=1, ensure_ascii=False) + "\n")
    print("wrote", ITEM["id"])
