"""Re-ranks the studio's sports hit on viewers' request (priority.md, Dec 3 and Dec 5, 2026). Edit this file and
rerun it rather than the JSON.

    python scripts/rerank_bank.py

fmt-types-53: "You said gymnastics should rank higher", a re-ranked Top 5 most anatomically challenging sports, the
sequel of fmt-types-14 (110K on Instagram). A viewer (salitagibson, with others agreeing) asked for gymnastics to
rank higher, so it moves from #3 to #1 and every other sport says where it moved. The order is our opinion, said on
screen; each fact is sourced. The shots are fmt-types-14's own, which already rendered well (banks/types/sports.json),
so the re-rank looks like the video people argued about.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from writer_bank import BANK, CREDIT, TEAR, old, ty  # noqa: E402

N1, N2, N3, N4, N5 = ("[#1](nˈʌmbɚ wˈʌn)", "[#2](nˈʌmbɚ tˈuː)", "[#3](nˈʌmbɚ θɹˈiː)", "[#4](nˈʌmbɚ fˈɔːɹ)",
                      "[#5](nˈʌmbɚ fˈaɪv)")

TYPES = [
    ty("swim", "#5 SWIMMING", ["#5 Swimming", "stays at #5"], "thud",
       [f"{N5}, swimming, stays put. An elite swimmer's shoulder",
        "can turn about 30,000 times a week."], old("sports", "swim")),
    ty("soccer", "#4 SOCCER", ["#4 Soccer", "stays at #4"], "pop",
       [f"{N4}, soccer, stays put. Cut, pivot, or land wrong,",
        f"and your ACL can {TEAR}. Most happen with *nothing* hitting your knee."], old("sports", "soccer")),
    ty("climb", "#3 CLIMBING", ["#3 Climbing", "down from #2"], "pop",
       [f"{N3}, climbing, down one. Pulleys hold your finger tendons to the bone.",
        f"Crimp a tiny edge, and one can {TEAR}."], old("sports", "climb")),
    ty("pitch", "#2 PITCHING", ["#2 Pitching", "down from #1"], "pop",
       [f"{N2}, pitching, our old {N1}. Every pitch loads this elbow ligament, the UCL,",
        "close to its breaking point."], old("sports", "pitch")),
    ty("gym", "#1 GYMNASTICS", ["#1 Gymnastics", "up from #3"], "snap",
       [f"{N1}, gymnastics. You were right.",
        "Landing a backflip can hit up to 13 times your body weight.",
        "Arch your back again and again, and a vertebra can crack."], old("sports", "gym")),
]

q = {
    "id": "fmt-types-53", "scene": "parts",
    "for": "Gymnasts, former gymnasts, cheerleaders and gym parents (a big, proud identity group), plus everyone who "
           "argued in the comments of the first ranking (fmt-types-14, 110K). A viewer asked for it, so the asker "
           "shares it too. Gymnasts send it to the friend who said their sport was harder ('told you'), and everyone "
           "else comments their own sport, because the order is our opinion.",
    "title": "Top 5 most anatomically challenging sports, re-ranked (our ranking)",
    "question": "What's your sport?",
    "hook": "You said gymnastics should rank higher. So we re-ranked our top 5.",
    "hook_title": "YOU SAID GYMNASTICS SHOULD RANK HIGHER",
    "intro": "The most anatomically challenging sports, from 5 to 1.",
    "flash": ["climb", "pitch", "soccer", "swim"], "flash_seconds": 2.0, "flash_close": True, "flash_hit": "snap",
    "types": TYPES,
    "outro": ["What's *your* sport? Comment below.", "Send this to the gymnast who's been saying it all along."],
    "grid_title": "TOP 5 MOST ANATOMICALLY CHALLENGING SPORTS",
    "why": "A re-rank of our earlier Top 5, on viewers' request; the order is our opinion and the facts are sourced. "
           "Swimming: an elite competitive swimmer may swim 60,000-80,000 m a week, about 30,000 rotations of each "
           "shoulder (Heinlein & Cosgarea 2010). Soccer: most ACL injuries happen without direct impact to the knee, from "
           "cutting, pivoting, sudden stops or bad landings (AAOS OrthoInfo). Climbing: the finger flexor pulleys hold "
           "the tendons to the bone and can tear under the crimp grip; pulley injuries are the most common finger "
           "injury in climbing (Schöffl 2015; Miro 2021). Pitching: an adult pitch puts about 64 N·m of valgus torque on the "
           "elbow, while the UCL fails at about 33 N·m (Langer 2006). Gymnastics: elite female gymnasts landing a back "
           "somersault took ground reaction forces of 6.8-13.3 times body weight (Wade et al. 2012); spondylolysis is "
           "a stress fracture of the pars interarticularis, a thin part of the vertebra, linked to repeated back "
           "hyperextension, and it is more common in young gymnasts than in their non-athletic peers (Jackson et al. "
           "1976; AAOS OrthoInfo).",
    "hashtags": ["#gymnastics", "#gymnast", "#sportsinjury", "#anatomy", "#athlete"],
    "sources": ["https://pubmed.ncbi.nlm.nih.gov/23015983/",
                "https://www.orthoinfo.org/en/diseases--conditions/anterior-cruciate-ligament-acl-injuries/",
                "https://pubmed.ncbi.nlm.nih.gov/25712297/",
                "https://pubmed.ncbi.nlm.nih.gov/33966972/",
                "https://pubmed.ncbi.nlm.nih.gov/16488902/",
                "https://pubmed.ncbi.nlm.nih.gov/22661081/",
                "https://pubmed.ncbi.nlm.nih.gov/132328/",
                "https://orthoinfo.aaos.org/en/diseases--conditions/spondylolysis-and-spondylolisthesis/"],
    "credit": CREDIT,
    "send": "Send this to the gymnast who's been saying it all along 🤸",
    "caption_extra": "You asked for it: @salitagibson 🙌",
    "music": "ambient-1",
    "goal": "reach",
}
ITEMS = [("sports_rerank", q)]

if __name__ == "__main__":
    for file, item in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([item], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {item['id']} {item['title']}")
