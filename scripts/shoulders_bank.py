"""fmt-types-54: "Top 5 sports hardest on your shoulders" (our ranking), a sports-framed Top 5 (priority.md, Dec 5
evening: reach comes from sports rankings people identify with). Each sport gets its signature shoulder injury, and
every shot is one that already rendered well in "Every way you can hurt your shoulder" (fmt-types-18,
banks/types/hurt_shoulder.json). The order is our opinion, said on screen; each fact is sourced. Edit this file and
rerun it rather than the JSON.

    python scripts/shoulders_bank.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from writer_bank import BANK, CREDIT, TEAR, old, ty  # noqa: E402

N1, N2, N3, N4, N5 = ("[#1](nˈʌmbɚ wˈʌn)", "[#2](nˈʌmbɚ tˈuː)", "[#3](nˈʌmbɚ θɹˈiː)", "[#4](nˈʌmbɚ fˈɔːɹ)",
                      "[#5](nˈʌmbɚ fˈaɪv)")

TYPES = [
    ty("cycling", "#5 CYCLING", ["#5 Cycling", "the collarbone"], "snap",
       [f"{N5}, cycling. Crash onto your shoulder,",
        "and you can snap your collarbone.", "In road racing, it's the bone riders break most."], old("hurt_shoulder", "collarbone")),
    ty("hockey", "#4 ICE HOCKEY", ["#4 Ice hockey", "the AC joint"], "thud",
       [f"{N4}, ice hockey. Hit the boards shoulder first,",
        f"and the ligaments holding your collarbone can stretch or {TEAR}."], old("hurt_shoulder", "separation")),
    ty("swimming", "#3 SWIMMING", ["#3 Swimming", "the rotator cuff"], "thud",
       [f"{N3}, swimming. Thousands of strokes a week,",
        "and the tendon on top can get pinched against the bone above it."], old("hurt_shoulder", "impinge")),
    ty("baseball", "#2 BASEBALL", ["#2 Baseball", "the labrum"], "pop",
       [f"{N2}, baseball. Throw hard again and again,",
        f"and the rim of cartilage around your socket can {TEAR}."], old("hurt_shoulder", "labrum")),
    ty("rugby", "#1 RUGBY", ["#1 Rugby", "dislocation"], "pop",
       [f"{N1}, rugby. Tackle with your arm out,",
        "and the ball of your arm bone can pop out of its socket,",
        "almost always out the *front*."], old("hurt_shoulder", "dislocation")),
]

q = {
    "id": "fmt-types-54", "scene": "parts",
    "for": "Athletes and ex-athletes in five big shoulder sports (cyclists, hockey players, swimmers, baseball players, "
           "rugby players) plus anyone who's hurt a shoulder: each sees their own sport and argues the order in the "
           "comments. They send it to the teammate who's always icing a shoulder, or to the friend who says their "
           "sport is easy.",
    "title": "Top 5 sports hardest on your shoulders (our ranking)",
    "question": "What's your sport?",
    "hook": f"Top 5 sports hardest on your shoulders. {N1} isn't even close.",
    "hook_title": "TOP 5 SPORTS HARDEST ON YOUR SHOULDERS",
    "intro": "Here's our ranking, from 5 to 1.",
    "flash": ["cycling", "hockey", "swimming", "baseball"], "flash_seconds": 2.0, "flash_close": True,
    "flash_hit": "snap",
    "types": TYPES,
    "outro": ["What's *your* sport? Comment below.", "Send this to the teammate who's always icing their shoulder."],
    "grid_title": "SPORTS HARDEST ON YOUR SHOULDERS",
    "why": "The order is our opinion; the facts are sourced. Cycling: the clavicle (collarbone) is the most commonly "
           "fractured bone in road and racing cyclists, usually from a fall onto the shoulder. Ice hockey: an acromioclavicular (AC) "
           "joint separation, a sprain or tear of the ligaments that hold the collarbone to the shoulder blade, usually "
           "comes from a direct blow to the point of the shoulder, such as hitting the boards, and is among the most "
           "common shoulder injuries in hockey. Swimming: in shoulder impingement the rotator cuff tendon on top (the "
           "supraspinatus) gets pinched against the acromion above it; swimmers are at risk because of the huge number "
           "of strokes they take. Baseball: repeated hard throwing can tear the labrum, the rim of cartilage around "
           "the shoulder socket (a SLAP tear in throwers). Rugby: tackling with the arm out to the side can force the "
           "ball of the arm bone out of its socket; almost all shoulder dislocations (about 95%) are anterior, out "
           "the front, and shoulder dislocation and instability are among the costliest injuries in rugby by time lost.",
    "hashtags": ["#sportsinjury", "#shoulderinjury", "#rugby", "#athlete", "#anatomy"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/clavicle-fracture-broken-collarbone/",
                "https://www.orthoinfo.org/en/diseases--conditions/shoulder-separation/",
                "https://www.orthoinfo.org/en/diseases--conditions/shoulder-impingementrotator-cuff-tendinitis/",
                "https://www.orthoinfo.org/en/diseases--conditions/shoulder-joint-tear-glenoid-labrum-tear/",
                "https://www.orthoinfo.org/en/diseases--conditions/dislocated-shoulder/",
                "https://pubmed.ncbi.nlm.nih.gov/17673574/"],
    "credit": CREDIT,
    "send": "Send this to the teammate who's always icing their shoulder 🧊",
    "music": "ambient-2",
    "goal": "reach",
}
ITEMS = [("shoulder_sports", q)]

if __name__ == "__main__":
    for file, item in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([item], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {item['id']} {item['title']}")
