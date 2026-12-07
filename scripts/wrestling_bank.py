"""Writes the Dec 7, 2026 answers to the knees hit's top comments (fmt-types-55, "Top 5 sports hardest on your knees",
132K+ views): wrestling was the most-asked sport. Edit this file and rerun it rather than the JSON.

    python scripts/wrestling_bank.py

  fmt-types-77  Wrestler's knee vs a torn meniscus (banks/types/hybrid_wrestling.json): a hybrid in the mold of
                fmt-types-70/72 (scripts/hybrid_bank.py): the sports hook, then a "never mix them up" study payoff. It
                answers @zspic_e3 ("Bro why isn't wrestling in there", 149 likes) and @bettercallchoper ("3 years of
                wrestling and tripping on stairs is a common occurrence idk how wrestling isnt on here", 113), and the
                account's own reply asking wrestlers whether the takedowns or the hours kneeling on the mat wreck their
                knees more: the mat (prepatellar bursitis), the twist (a torn meniscus), the trap between them, the
                takedown's sideways forces (MCL, LCL) and the other kneeling bursa (clergyman's knee).
  fmt-types-78  "You asked: the sports you said we missed" (banks/types/top_missed.json): a sports ranking sequel in
                fmt-types-55's mold (scripts/sports_top5_bank.py), our ranking of the sports the comments named, each
                with the knee injury it's known for and one sourced number. It counts as the day's sports ranking.

Comments are quoted from the public post (read Dec 7, 2026), never DMs.
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hybrid_bank import FOOTBALL, hybrid  # noqa: E402
from sports_top5_bank import BASKET, FRAME, VOLLEY, jolt_all, up  # noqa: E402
from writer_bank import BANK, BURSA, CREDIT, KNEE_BONES, KNEE_FRAME, P_TENDON, RUNNERS, old, pt, ty  # noqa: E402

TEAR, TEARS = "[tear](tˈɛɹ)", "[tears](tˈɛɹz)"
MENISCUS = "[meniscus](mənˈɪskəs)"
BURSITIS = "bursitis"  # Kokoro says it right on its own (bɜːsˈaɪɾɪs)
BURSA_W = "[bursa](bˈɜːsə)"
PREPATELLAR = "[prepatellar](pɹˌiː pætˈɛlɚ)"
INFRAPATELLAR = "[infrapatellar](ˌɪnfɹəpətˈɛlɚ)"
MENISCI = ["Medial meniscus.r", "Lateral meniscus.r"]
LCL_PART = "Fibular collateral ligament.r"
ASKED = {"label": "YOU ASKED FOR IT", "handle": "@zspic_e3 + @bettercallchoper", "note": "Comment the next sport you want",
         "from_line": 0, "color": [0, 132, 255]}

# --- fmt-types-77: wrestler's knee vs a torn meniscus (model "knee") ------------------------------------------------
FRONT = {"xyz": [-0.086, -0.0275, 0.447]}  # just in front of the bursa (the BURSA shot's pin): where the mat presses
PRESS = [0.1, 0.8, 1.5]
MAT = copy.deepcopy(BURSA)  # the kneecap from the front and side; the bursa in front of it swells at each press
MAT["moves"][0]["keys"] = [[0, 0, 0, 0, 0, 0, 0]] + [k for t in PRESS for k in
                                                     ([t - 0.05, 0, 0, 0, 0, 0, 0], [t, 0, 0, 0, 0, 0.003, 0],
                                                      [t + 0.14, 0, 0, 0, 0, 0, 0])]
MAT["arrows"] = [{"name": "mat", "to": FRONT, "dir": [0, 1, 0], "len": 0.045, "r": 0.0045, "at": PRESS}]
MAT["impacts"] = PRESS
MAT["blobs"][0]["grow"] = [0.2, 1.9]
MAT.update({"chart_t": 2.2, "flash_window": [-0.1, 0.6]})

TWIST = old("hurt_knee", "meniscus")  # from above: the shin twists under a bent knee and the inner meniscus splits
TWIST["chart_t"] = 1.0

INOUT = {"model": "knee", "parts": KNEE_BONES + MENISCI, "smooth": MENISCI, "orient": [0, 0, 60], "frame": KNEE_FRAME,
         "blobs": [{**copy.deepcopy(BURSA["blobs"][0]), "at": {"xyz": BURSA["blobs"][0]["at"]["xyz"]}, "grow": [0.0, 0.4]}],
         "lit": MENISCI, "hurt": ["Bursa"], "ghost": ["Femur.r"],
         "pin": {"xyz": [-0.086, -0.027, 0.447]}, "zoom": 0.55, "chart_t": 0.6}

MCL = copy.deepcopy(FOOTBALL)  # a blue arrow strikes the outside of the knee, it bends inward, the MCL tears
MCL["flash_window"] = [-0.1, 0.6]

LCL = copy.deepcopy(FOOTBALL)  # the mirror image: struck from the inside, the knee bows out, the LCL to the fibula tears
LCL["parts"] = KNEE_BONES + MENISCI + [LCL_PART]
LCL.pop("bands")
LCL["orient"] = [0, 0, 40]
LCL["moves"][0]["pivot"] = {"xyz": [-0.071, 0.03, 0.435]}  # the inner side: the outer side opens
LCL["moves"][0]["keys"] = [[0, 0, 0, 0], [0.12, 0, 0, 0], [0.37, 0, -12, 0], [1.4, 0, -12, 0], [2.4, 0, -5, 0]]
LCL["arrows"] = [{"name": "hit", "to": pt("Tibia.r", [1.0, 0.5, 0.97]), "dir": [-1, 0, 0], "len": 0.075, "r": 0.0055,
                  "at": [0.12]}]
LCL["tears"] = [{"part": LCL_PART, "at": pt(LCL_PART, [0.5, 0.5, 0.5]), "normal": [0, 0, 1], "groups": [1, 0],
                 "gap": 0.003, "delay": 0.25}]
LCL.update({"lit": [LCL_PART], "hurt": [LCL_PART], "pin": pt(LCL_PART, [0.5, 0.5, 0.6]), "chart_t": 0.5})
LCL.pop("flash_window", None)

CLERGY = {"model": "knee", "parts": KNEE_BONES, "orient": [0, 0, 60], "frame": KNEE_FRAME,
          "bands": [P_TENDON],
          "blobs": [{"name": "Lower bursa", "at": {"xyz": [-0.0855, -0.0135, 0.402], "group": 0},
                     "size": [0.011, 0.005, 0.012], "kind": "disc", "grow": [0.2, 1.4]}],
          "hurt": ["Lower bursa"], "pulse": 1.2,  # the tendon unlit: the line names only the bursa
          "pin": {"xyz": [-0.0855, -0.019, 0.402]}, "zoom": 0.5, "chart_t": 1.6}

WRESTLING = hybrid(
    "fmt-types-77", "hybrid_wrestling",
    "Kneecap bursitis vs a torn meniscus: 6 wrestling knee facts you'll never mix up again",
    "You asked why wrestling wasn't on the list.",
    f"Wrestlers: knee {BURSITIS} versus a torn {MENISCUS}. Never mix them up again.",
    "WRESTLING KNEES: BURSITIS VS TORN MENISCUS", "6 facts, and the exam trap.", [
        ty("mat", "KNEECAP BURSITIS", ["Kneecap bursitis", "prepatellar bursa"], "thud",
           [f"Kneecap {BURSITIS}: a college team's most common wrestling knee injury.",
            f"Kneeling and takedowns press on the {BURSA_W}, a fluid cushion, and it swells.",
            f"Its name: {PREPATELLAR} {BURSITIS}. Pre means in front."], MAT),
        ty("meniscus", "TORN MENISCUS", ["Torn meniscus", "inside: catches, locks"], "pop",
           [f"Torn {MENISCUS}. Twist on a planted, loaded knee,",
            f"and the rubbery cushion inside the joint can {TEAR}."], TWIST),
        ty("trap", "EXAM TRAP", ["Exam trap", "bump outside joint"], "none",
           [f"Exam trap: kneecap {BURSITIS} is outside the joint.",
            f"Catching or locking? That's inside the joint, most often the {MENISCUS}."], INOUT),
        ty("mcl", "MCL", ["MCL", "hit outside, caves in"], "thud",
           [f"MCL. Hit from the outside, the ligament on the inner side can {TEAR}."], MCL),
        ty("lcl", "LCL", ["LCL", "hit inside, bows out"], "thud",
           [f"LCL. Hit from the inside, the outer ligament can {TEAR}.", "Medial means inner, lateral means outer."], LCL),
        ty("clergy", "CLERGYMAN'S KNEE", ["Infrapatellar", "clergyman's knee"], "none",
           [f"Clergyman's knee: a {BURSA_W} below your kneecap swells.",
            f"Textbook name: {INFRAPATELLAR} {BURSITIS}. [Infra](ˈɪnfɹə) means below."], CLERGY),
    ], ["mcl", "mat", "meniscus", "lcl"], "Takedowns or the mat: which wrecks *your* knees? Comment below.",
    "Send this to your wrestling partner 🤼",
    "In a six-year study of the University of Iowa wrestling team (1986), the most frequent knee injuries were "
    "prepatellar bursitis, lateral and medial (collateral ligament) sprains, and lateral and medial meniscal tears; "
    "prepatellar bursitis was the most frequent, 21% of initial knee injuries, and direct impact during a takedown was "
    "suspected as its most frequent cause (Wroble 1986; Mysnyk 1986). Prepatellar (kneecap) bursitis: the prepatellar "
    "bursa, a small fluid-filled sac between the kneecap (patella) and the skin, becomes inflamed and swells, from "
    "pressure of constant kneeling or a direct blow to the front of the knee; wrestlers are at greater risk; it is also "
    "called housemaid's knee or carpet layer's knee; 'pre' means in front of (AAOS OrthoInfo; StatPearls). A torn "
    "meniscus: each knee has two menisci, C-shaped rubbery cartilage cushions between the thighbone and shinbone "
    "inside the joint; they can tear when the knee twists on a planted, weight-bearing foot; symptoms include catching "
    "or locking and the knee giving way (AAOS OrthoInfo; StatPearls). Exam trap: the prepatellar bursa does not "
    "connect with the knee joint, so kneecap bursitis is outside the joint; catching or locking points to a problem "
    "inside the joint, most often a torn meniscus. MCL: a hit to the outside of the knee pushes it inward and can "
    "strain or tear the medial collateral ligament on the inner side; LCL: a hit to the inside of the knee forces it "
    "outward and stresses the lateral collateral ligament on the outer side (AAOS OrthoInfo). Medial means the inner "
    "side, lateral the outer side; LCL tears are much less common than MCL tears. Clergyman's knee: infrapatellar "
    "bursitis, swelling of the superficial infrapatellar bursa below the kneecap, in front of the lower patellar tendon "
    "(between the skin and the bump at the top of the shinbone); 'infra' means below. Not medical advice: a knee that "
    "locks, gives way or swells badly, or a red, hot bursa, should be checked by a doctor.",
["https://pubmed.ncbi.nlm.nih.gov/3752347/",
     "https://pubmed.ncbi.nlm.nih.gov/3752346/",
     "https://www.orthoinfo.org/en/diseases--conditions/prepatellar-kneecap-bursitis/",
     "https://www.ncbi.nlm.nih.gov/books/NBK557508/",
     "https://www.orthoinfo.org/en/diseases--conditions/meniscus-tears/",
     "https://www.orthoinfo.org/en/diseases--conditions/collateral-ligament-injuries/",
     "https://radiopaedia.org/articles/32225"],
    ["#wrestling", "#kneeinjury", "#bursitis", "#anatomy", "#physicaltherapy"], "ambient-2",
    "Wrestlers (high school and college) and their parents and coaches, the commenters who asked why wrestling wasn't "
    "on the knees list, and A&P, PT, nursing and athletic-training students (prepatellar vs infrapatellar bursitis, the "
    "meniscus and the valgus/varus collateral ligaments are classic exam questions). Wrestlers send it to their wrestling "
    "partner (the knee they both kneel on every practice), and students save the closing chart as a study sheet.",
    flash_hit="thud", credit_card=ASKED,
    caption_first="You asked for it: @zspic_e3 and @bettercallchoper 🤼",
    caption_second="From the knees video that blew up: kneecap bursitis vs a torn meniscus, the wrestling knee "
                   "injuries you'll never mix up again.",
    youtube_title="Wrestling knees: kneecap bursitis vs a torn meniscus")


# --- fmt-types-78: the sports you said we missed (our ranking, 6 to 1) ----------------------------------------------
N = {n: f"[#{n}](nˈʌmbɚ {ph})" for n, ph in ((1, "wˈʌn"), (2, "tˈuː"), (3, "θɹˈiː"), (4, "fˈɔːɹ"), (5, "fˈaɪv"),
                                             (6, "sˈɪks"))}
PCL = "Posterior cruciate ligament.r"

DANCE = copy.deepcopy(RUNNERS)  # the knee bending, the kneecap aching (a slow red pulse)
DANCE["flash_window"] = [-0.1, 0.6]

HOPS = [0.0, 0.9, 1.8]  # hop (right foot), step (left foot), jump (both feet into the pit)
JUMP3 = {"model": "skeleton", "orient": [0, 0, 25], "frame": FRAME,
         "arrows": [up("r", [0.0]), up("l", [0.9]), up("r", [1.8]), up("l", [1.8])],
         "moves": [jolt_all(HOPS, 0.016)], "impacts": HOPS, "lit": ["Tibia.r", "Femur.r", "Tibia.l", "Femur.l"],
         "pin": pt("Tibia.l", [0.5, 0.5, 0.9]), "focus": {"xyz": [0, 0, 0.5]}, "zoom": 0.8, "chart_t": 1.95,
         "flash_window": [-0.2, 0.45]}

SKATE = copy.deepcopy(VOLLEY)  # landing after landing, the tendon below the kneecap turning red
SKATE["flash_window"] = [-0.1, 0.6]

GYM = copy.deepcopy(BASKET)  # a landing: a jolt down, the knee caves inward and the ACL tears

HANDBALL = old("sports", "soccer")  # plant and cut: the shin twists under the thigh bone and the ACL tears
HANDBALL["parts"] = [n for n in HANDBALL["parts"] if n != PCL]
HANDBALL["moves"][0]["parts"] = [n for n in HANDBALL["moves"][0]["parts"] if n != PCL]
HANDBALL["spans"] = [x for x in HANDBALL["spans"] if x["part"] != PCL]
HANDBALL["lit"] = ["Anterior cruciate ligament.r"]
HANDBALL["hurt"] = ["Anterior cruciate ligament.r"]
HANDBALL["tears"] = [t for t in HANDBALL["tears"] if t["part"] == "Anterior cruciate ligament.r"]
HANDBALL["flash_window"] = [-0.1, 0.6]

WREST = copy.deepcopy(FOOTBALL)  # the takedown: a blue arrow drives into the knee, it bends in, the ligament tears

MISSED = ("top_missed", {
    "id": "fmt-types-78", "scene": "parts", "goal": "reach", "sports": True,
    "for": "Athletes in the sports the knees hit left out (wrestlers, handball players, gymnasts, dancers, triple "
           "jumpers, figure skaters) and their parents and coaches: the commenters themselves. They comment the next "
           "sport we missed ('BMX', 'rugby', 'cricket'), defend their spot in the order, and send it to the teammate or "
           "friend whose sport finally made the list.",
    "title": "You asked: 6 sports you said we missed, hardest on your knees (our ranking)",
    "question": "Which sport did we miss this time?",
    "hook": "You said we missed these. 6 more sports, hard on your knees.",
    "hook_title": "THE SPORTS YOU SAID WE MISSED",
    "intro": "Here's our ranking, from 6 to 1.",
    "flash": ["handball", "gymnastics", "skating", "dance"], "flash_seconds": 2.0, "flash_close": True,
    "flash_hit": "snap",
    "types": [
        ty("dance", "#6 DANCE", ["#6 Dance", "pain around kneecap"], "thud",
           [f"{N[6]}, dance. Aching around the kneecap:", "about [3](θɹˈiː) in [10](tˈɛn) ballet students in one small study."],
           DANCE),
        ty("triplejump", "#5 TRIPLE JUMP", ["#5 Triple jump", "~15x body weight"], "thud",
           [f"{N[5]}, triple jump. Each blue arrow is a landing.",
            "In one study, the biggest hit the foot with about [15](fˈɪftˈiːn) times body weight."], JUMP3),
        ty("skating", "#4 FIGURE SKATING", ["#4 Skating", "jumper's knee"], "thud",
           [f"{N[4]}, figure skating. Every landing loads", "the tendon below your kneecap.",
            "At junior worlds, jumper's knee was the top injury in men's singles."], SKATE),
        ty("gymnastics", "#3 GYMNASTICS", ["#3 Gymnastics", "ACL, landings"], "pop",
           [f"{N[3]}, gymnastics. Land with your knee caving in, and the ACL can [tear](tˈɛɹ).",
            "Of [15](fˈɪftˈiːn) college sports, women's gymnastics tied for the top ACL rate."], GYM),
        ty("handball", "#2 HANDBALL", ["#2 Handball", "ACL, plant and cut"], "pop",
           [f"{N[2]}, handball. Plant and cut at full speed, and the ACL can [tear](tˈɛɹ).",
            "In elite Norwegian handball, women had [5](fˈaɪv) times the men's ACL rate."], HANDBALL),
        ty("wrestling", "#1 WRESTLING", ["#1 Wrestling", "~1 in 4 match injuries"], "thud",
           [f"{N[1]}, wrestling. [149](wˈʌn hˈʌndɹɪd fˈɔːɹɾi nˈaɪn) of you asked for it.",
            "In college matches, nearly [1](wˈʌn) in [4](fˈɔːɹ) injuries hurt knee ligaments or a [meniscus](mənˈɪskəs)."], WREST),
    ],
    "outro": ["Which sport did *we* miss this time? Comment below.",
              "Send this to the friend whose sport finally made the list."],
    "grid_title": "THE SPORTS YOU SAID WE MISSED",
    "credit_card": {"label": "149 OF YOU SAID WRESTLING", "handle": "@zspic_e3",
                    "note": "Comment the sport we missed this time", "from_line": 0, "color": [0, 132, 255]},
    "why": "The order is our ranking (our judgment); each fact is sourced. Dance: in one small study of 41 female ballet students, 29% had patellofemoral pain, pain around and behind the kneecap (Winslow and Yoder, cited in Smith 2015 systematic review). Triple jump: in 7 national-level triple jumpers, the largest ground reaction forces, in the step, reached 15.2 times body weight, measured at the foot (Perttunen 2000). Figure skating: at four Junior World Championships and the Croatia Cup, among 469 elite junior skaters, jumper's knee (patellar tendinopathy, the tendon below the kneecap) was the most frequent injury in men's singles, 16.1% (Dubravcic-Simunjak 2003). Gymnastics: of 15 NCAA sports, 1988-2004, women's gymnastics had the highest ACL injury rate, 0.33 per 1,000 athlete-exposures, equal to spring football (Hootman 2007); most competition injuries came from floor landings or dismounts (Marshall 2007). Handball: in elite Norwegian team handball, women's ACL injury rate was 5 times men's (0.31 vs 0.06 per 1,000 player hours), and nearly all were non-contact plant-and-cut movements (Myklebust 1998). Wrestling: in NCAA men's wrestling matches, 1988-2004, knee internal derangements (ligament or meniscus damage) were 22.9% of injuries, the largest category, and takedowns were the most common injury situation, 42.3% (Agel 2007). 149 is the like count on the top comment asking for wrestling when this was written. A pop with swelling after a knee injury should be checked. Not medical advice.",
    "hashtags": ["#wrestling", "#handball", "#gymnastics", "#kneeinjury", "#anatomy"],
    "sources": ["https://pmc.ncbi.nlm.nih.gov/articles/PMC4622328/",
     "https://pubmed.ncbi.nlm.nih.gov/10855682/",
     "https://pubmed.ncbi.nlm.nih.gov/12860537/",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC1941297/",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC1941288/",
     "https://pubmed.ncbi.nlm.nih.gov/9659675/",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC1941299/"],
    "credit": CREDIT, "send": "Send this to the friend whose sport finally made the list 🦵", "music": "ambient-4",
    "caption_first": "You asked: the sports you said we missed on the knees list 🦵",
    "caption_second": "149 of you said wrestling. Handball, gymnastics, dance, triple jump and figure skating made "
                      "it too. Our ranking; every fact is sourced below.",
    "youtube_title": "You asked: 6 sports you said we missed, hardest on your knees",
    "line_gap": 0.32, "type_tail": 0.15})

ITEMS = [WRESTLING, MISSED]

if __name__ == "__main__":
    for file, q in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {q['id']} {q['title']}")
