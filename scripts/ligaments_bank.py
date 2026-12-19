"""Writes fmt-types-138, "Top 5 most painful ligaments to tear (our ranking)", into banks/types/top_ligaments.json.

The ligament counterpart of fmt-types-96 (Top 5 most painful tendons to tear, hot Dec 19: 3.6K views against a 528
median), aimed at the same TikTok audience (priority.md, Dec 11): a visceral body topic, 61+ s for Creator Rewards, our
ranking with #1 kept out of the hook. Every shot reuses a block that already rendered well: the shoulder separation
(fmt-types-18), skier's thumb (fmt-types-38), the rolled ankle and the high ankle sprain (fmt-types-10) and the ACL
tear (fmt-types-17). Their facts were blind-checked for those videos and again for this one.

    python scripts/ligaments_bank.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from writer_bank import BANK, CREDIT, TEAR, old, ty  # noqa: E402

N = {n: f"[#{n}](nˈʌmbɚ {ph})" for n, ph in ((1, "wˈʌn"), (2, "tˈuː"), (3, "θɹˈiː"), (4, "fˈɔːɹ"), (5, "fˈaɪv"))}
ATFL = "[ATFL](ˈeɪ tˈi ˈɛf ˈɛl)"


def shot(file, name):
    s = old(file, name)
    s["chart_t"] = 1.0
    return s


TYPES = [
    ty("separation", "#5 AC JOINT", ["#5 AC joint", "fall on the shoulder"], "thud",
       [f"{N[5]}, a separated shoulder.",
        "Land on the point of your shoulder,",
        f"and the ligaments holding your collarbone stretch or {TEAR}."], shot("hurt_shoulder", "separation")),
    ty("skier", "#4 SKIER'S THUMB", ["#4 Thumb", "skier's thumb"], "pop",
       [f"{N[4]}, skier's thumb.",
        "Fall while gripping a ski pole,",
        "and the pole bends your thumb back and away from your fingers.",
        "The ligament on the inner side of your thumb's base joint [tears](tˈɛɹz)."], shot("hurt_hand", "skier")),
    ty("rolled", "#3 ROLLED ANKLE", ["#3 Rolled ankle", "outer ligament, ATFL"], "pop",
       [f"{N[3]}, the rolled ankle.",
        f"Your foot turns in, and the outside ligaments {TEAR},",
        f"most often the front one, the {ATFL}."], shot("ankle", "rolled")),
    ty("high", "#2 HIGH ANKLE", ["#2 High ankle", "foot twists outward"], "pop",
       [f"{N[2]}, the high ankle sprain.",
        "Your foot twists outward, and the ligaments",
        "joining your two leg bones, just above the ankle,",
        f"stretch or {TEAR}.",
        "It's slower to heal than a regular sprain."], shot("ankle", "high")),
    ty("acl", "#1 ACL", ["#1 ACL", "plant and twist"], "pop",
       [f"{N[1]}, the [ACL](ˈeɪ sˈiː ˈɛl), deep inside your knee.",
        "You plant your foot and twist,",
        f"and it can {TEAR}, often with a pop.",
        "Most happen with *nobody* touching you."], shot("hurt_knee", "acl")),
]

ITEM = {
    "id": "fmt-types-138", "scene": "parts",
    "for": "The TikTok audience of the painful-tendons ranking (fmt-types-96, hot Dec 19) and the painful-bones ranking "
           "(2.2M TikTok), plus anyone who has rolled an ankle or plays a cutting sport. They argue the order in the "
           "comments ('high ankle sprain is worse than an ACL') and send it to the friend who rolls an ankle every "
           "season (a tease with a real lesson: which ligament it was). Each entry names the ligament, where it is and "
           "how it tears.",
    "goal": "reach", "sports": False,
    "experiment": {
        "variable": "TikTok sequel: the ligament counterpart of a ranking that went hot (fmt-types-96), made 61+ s long "
                    "so it qualifies for TikTok's Creator Rewards (over 1 minute)",
        "compare_with": ["fmt-types-96 (Top 5 most painful tendons to tear: hot Dec 19)",
                         "fmt-types-137 (its part 2, the same week)"],
        "hypothesis": "A new body-part list in the same painful-ranking mold travels as far as a numbered part 2.",
        "judge": "TikTok at 1 and 3 days: views and % watched against TikTok's own median (anatomy/hits.py per "
                 "platform), then shares; Instagram judged separately."},
    "title": "Top 5 most painful ligaments to tear (our ranking)",
    "question": "What would you put at #1?",
    "hook": f"Top 5 most painful ligaments to {TEAR}. {N[1]} isn't even close.",
    "hook_title": "MOST PAINFUL LIGAMENTS TO TEAR",
    "intro": "Here's our ranking, from 5 to 1.",
    "flash": ["separation", "skier", "rolled", "high"], "flash_seconds": 2.0, "flash_close": True,
    "flash_hit": "pop",
    "types": TYPES,
    "outro": ["Felt a pop, and it swelled up fast? Get it checked.",
              f"What's *your* {N[1]}? Comment below.",
              "Save this, and follow for part 2.",
              "Send this to the friend who rolls an ankle every season."],
    "grid_title": "MOST PAINFUL LIGAMENTS TO TEAR",
    "why": "Our ranking (our judgment); every fact is sourced. Shoulder separation: an injury to the acromioclavicular "
           "(AC) joint, usually from a fall directly onto the point of the shoulder, which stretches or tears the "
           "ligaments that hold the collarbone to the shoulder blade (AAOS OrthoInfo). Skier's thumb: a tear of the "
           "ulnar collateral ligament at the thumb's metacarpophalangeal (lower) joint, classically from falling onto "
           "an outstretched hand while holding a ski pole, which forces the thumb back and away from the hand "
           "(StatPearls; AAOS OrthoInfo). Rolled ankle: most ankle sprains are inversion injuries (the foot turns "
           "in), injuring the lateral ligaments, most often the anterior talofibular ligament, ATFL (AAOS OrthoInfo; "
           "StatPearls). High ankle sprain: an injury to the syndesmosis, the ligaments joining the lower ends of the "
           "tibia and fibula above the ankle joint, usually from the foot twisting outward (external rotation); it "
           "typically takes longer to recover than a common lateral sprain (AAOS OrthoInfo; StatPearls). ACL: a "
           "ligament inside the knee; most tears are non-contact, from planting the foot and cutting or pivoting, "
           "and many people feel or hear a pop (AAOS OrthoInfo). A pop with fast swelling after an injury should be "
           "checked by a doctor.",
    "hashtags": ["#ligament", "#acl", "#anklesprain", "#anatomy", "#injury"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/shoulder-separation/",
                "https://www.ncbi.nlm.nih.gov/books/NBK525962/",
                "https://www.orthoinfo.org/en/diseases--conditions/sprained-ankle/",
                "https://www.orthoinfo.org/en/diseases--conditions/high-ankle-sprain/",
                "https://www.orthoinfo.org/en/diseases--conditions/anterior-cruciate-ligament-acl-injuries/"],
    "credit": CREDIT,
    "send": "Send this to the friend who rolls an ankle every season 🦶",
    "music": "ambient-3", "line_gap": 0.32, "type_tail": 0.15, "speed": 1.1,
    "caption_first": "Top 5 most painful ligaments to tear (our ranking) 😬",
    "caption_second": "After the painful tendons video: five ligaments, where each one is and how it tears.",
    "youtube_title": "Top 5 most painful ligaments to tear (our ranking)",
}

if __name__ == "__main__":
    (BANK / "top_ligaments.json").write_text(json.dumps([ITEM], indent=1, ensure_ascii=False) + "\n")
    print("wrote", ITEM["id"])
