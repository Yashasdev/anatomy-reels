"""fmt-types-100: "Top 5 sports hardest on your lower back" (our ranking), the sequel priority.md (Dec 11) asks for to
"Top 5 sports hardest on your shoulders" (fmt-types-54, 188K on Instagram). Anatomy first: each sport gets the
structure it hurts and the mechanism, and every shot is one that already rendered well in the lower back videos
(fmt-types-11 back.json, fmt-types-41 hurt_lower_back.json) or the painful-bones ranking (the tailbone). The order is
our opinion, said on screen; each fact is sourced. Edit this file and rerun it rather than the JSON.

    python scripts/back_sports_bank.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from writer_bank import BANK, CREDIT, old, ty  # noqa: E402

N1, N2, N3, N4, N5 = ("[#1](nˈʌmbɚ wˈʌn)", "[#2](nˈʌmbɚ tˈuː)", "[#3](nˈʌmbɚ θɹˈiː)", "[#4](nˈʌmbɚ fˈɔːɹ)",
                      "[#5](nˈʌmbɚ fˈaɪv)")
SPONDY = "[spondylolisthesis](spˌɑːndɪloʊlɪsθˈiːsɪs)"

TYPES = [
    ty("golf", "#5 GOLF", ["#5 Golf", "a back muscle"], "pop",
       [f"{N5}, golf. Every swing twists your lower back hard,",
        "and a back muscle can get overstretched.",
        "Low back pain is the most common complaint in golfers."], old("back", "strain")),
    ty("snowboard", "#4 SNOWBOARDING", ["#4 Snowboard", "the tailbone"], "snap",
       [f"{N4}, snowboarding. Catch an edge and slam down on your butt,",
        "and the tailbone at the bottom of your spine can crack."], old("top_painful", "tailbone")),
    ty("rowing", "#3 ROWING", ["#3 Rowing", "a disc"], "pop",
       [f"{N3}, rowing. Every stroke starts bent forward under load.",
        "Over thousands of strokes, a disc can bulge out and press on a nerve.",
        "Low back pain is the most common injury in rowers."], old("back", "disc")),
    ty("cricket", "#2 CRICKET", ["#2 Cricket", "a stress fracture"], "snap",
       [f"{N2}, cricket fast bowling.", "Arch, twist and bend sideways at once, every ball,",
        "and a thin bridge of bone at the back of a vertebra can crack.",
        "No injury costs fast bowlers more matches."], old("back", "stress")),
    ty("gymnastics", "#1 GYMNASTICS", ["#1 Gymnastics", "a slipped vertebra"], "thud",
       [f"{N1}, gymnastics. Bend over backward again and again,", "and that same bridge can crack.",
        "Crack both sides, and the vertebra can slide forward over the one below.",
        f"That's called {SPONDY}."], old("back", "slip")),
]

q = {
    "id": "fmt-types-100", "scene": "parts",
    "for": "Athletes and ex-athletes in five sports that load the lower back (golfers, snowboarders, rowers, cricket "
           "fast bowlers, gymnasts) plus the many adults who've had back pain: each sees their own sport and argues the "
           "order in the comments, and learns which part of the back their sport strains. They send it to the friend "
           "who says golf isn't a sport, or to the teammate who's always stretching their back.",
    "title": "Top 5 sports hardest on your lower back (our ranking)",
    "question": "What's your sport?",
    "hook": f"Top 5 sports hardest on your lower back. {N1} might surprise you.",
    "hook_title": "TOP 5 SPORTS HARDEST ON YOUR LOWER BACK",
    "intro": "Here's our ranking, from 5 to 1.",
    "flash": ["golf", "snowboard", "rowing", "cricket"], "flash_seconds": 2.0, "flash_close": True,
    "flash_hit": "snap",
    "types": TYPES,
    "outro": ["What's *your* sport? Comment below.", "Send this to the friend who says golf isn't a sport."],
    "grid_title": "SPORTS HARDEST ON YOUR LOWER BACK",
    "why": "The order is our opinion; the facts are sourced. Golf: the swing puts a high twisting force on the lumbar spine; "
           "low back pain is the most common complaint among golfers, and many cases are muscle strains. "
           "Snowboarding: falls backward onto the buttocks are common, and a hard fall onto the tailbone (coccyx), the "
           "bottom of the spine, can bruise or fracture it. Rowing: each stroke begins at the catch with the trunk "
           "flexed forward under load, which loads the lumbar discs, and over time a disc can bulge or herniate and press on a nerve root; low back pain is the most common injury in "
           "rowers. Cricket: fast bowling combines extension, rotation and side bending of the lumbar spine; lumbar "
           "stress fractures (of the pars interarticularis, a thin bridge of bone at the back of a vertebra) cost fast "
           "bowlers more matches than any other injury. Gymnastics: repeated hyperextension (backbends) can cause a "
           "stress fracture of the pars interarticularis (spondylolysis); when both sides crack, the vertebra can "
           "slip forward over the one below (spondylolisthesis), and both are more common in gymnasts than in "
           "the general population.",
    "hashtags": ["#backpain", "#sportsinjury", "#gymnastics", "#athlete", "#anatomy"],
    "sources": ["https://www.orthoinfo.org/en/diseases--conditions/low-back-pain/",
                "https://www.orthoinfo.org/en/diseases--conditions/spondylolysis-and-spondylolisthesis/",
                "https://www.ncbi.nlm.nih.gov/books/NBK430767/",
                "https://my.clevelandclinic.org/health/diseases/22012-broken-tailbone"],
    "credit": CREDIT,
    "send": "Send this to the friend who says golf isn't a sport ⛳",
    "music": "ambient-2",
    "goal": "reach",
    "sports": True,
}
ITEMS = [("back_sports", q)]

if __name__ == "__main__":
    for file, item in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([item], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {item['id']} {item['title']}")
