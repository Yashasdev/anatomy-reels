"""Writes two sports-ranked "types" videos (Dec 5, 2026), copied from the reach hits' mold (fmt-types-14, "Top 5 most
anatomically challenging sports", 110K; fmt-types-22, "Top 5 most common sports injuries", 76K): the title from frame 0,
an injury or a force on the first frame with a snap, our ranking counted 5 to 1 with #1 kept out of the hook, and a
closing chart that is the cover. Edit this file and rerun it rather than the JSON.

    python scripts/sports_top5_bank.py

  fmt-types-55  Top 5 sports hardest on your knees (banks/types/top_knees.json): our ranking, each sport's knee injury
                on the knee model, each with one sourced number
  fmt-types-56  Top 5 sports that build the strongest bones (banks/types/top_bones.json): our ranking from bone-density
                studies, on the whole skeleton: blue force arrows strike where each sport loads you, and the loaded
                bones fill with gold, step by step (render/types_scene.py's "loads" block). The twist in the hook:
                swimming isn't on it
"""
import copy
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "banks" / "types"
CREDIT = "3D model: Z-Anatomy / BodyParts3D (CC BY-SA 4.0)"
N1, N2, N3, N4, N5 = ("[#1](nˈʌmbɚ wˈʌn)", "[#2](nˈʌmbɚ tˈuː)", "[#3](nˈʌmbɚ θɹˈiː)", "[#4](nˈʌmbɚ fˈɔːɹ)",
                      "[#5](nˈʌmbɚ fˈaɪv)")
TEAR, TEARS = "[tear](tˈɛɹ)", "[tears](tˈɛɹz)"
MENISCUS = "[meniscus](mənˈɪskəs)"


def old(file: str, name: str) -> dict:
    """A type's show block from an earlier video, as it rendered there."""
    q = json.loads((BANK / f"{file}.json").read_text())[0]
    return copy.deepcopy(next(t["show"] for t in q["types"] if t["name"] == name))


def pt(part, at, **kw):
    return {"part": part, "at": at, **kw}


def ty(name, label, chart, sound, lines, show):
    return {"name": name, "label": label, "chart": chart, "sound": sound, "lines": lines, "show": show}


def top5(id_, file, title, types, flash, outro, send, why, sources, tags, music, who, grid, hook_tail,
         intro="Here's our ranking, from 5 to 1."):
    return file, {
        "id": id_, "scene": "parts", "for": who, "goal": "reach",
        "title": f"{title} (our ranking)", "question": "What's your sport?",
        "hook": f"{title}. {hook_tail}", "hook_title": title.upper(),
        "intro": intro,
        "flash": flash, "flash_seconds": 2.0, "flash_close": True, "flash_hit": "snap",
        "types": types, "outro": outro + [send.rstrip(" 🦵🏊")],
        "grid_title": grid, "why": why, "hashtags": tags, "sources": sources, "credit": CREDIT, "send": send,
        "music": music, "line_gap": 0.32, "type_tail": 0.15}


# --- fmt-types-55: the knees -------------------------------------------------------------------------------------
LANDINGS = [0.45, 1.35, 2.25, 3.15]  # the jumper's-knee shot bends the knee on each of these (a landing)
VOLLEY = old("knee", "jumpers")
VOLLEY["impacts"] = LANDINGS  # a thud on every landing
VOLLEY["chart_t"] = 0.9  # straight again, the tendon red

FOOTBALL = old("knee", "mcl")  # the hit: a blue force arrow strikes the outside of the knee, then it bends inward
FOOTBALL["arrows"] = [{"name": "hit", "to": pt("Tibia.r", [0.0, 0.5, 0.97]), "dir": [1, 0, 0], "len": 0.075,
                       "r": 0.0055, "at": [0.12]}]
FOOTBALL["moves"][0]["keys"] = [[0, 0, 0, 0], [0.12, 0, 0, 0], [0.37, 0, 12, 0], [1.4, 0, 12, 0], [2.4, 0, 5, 0]]
FOOTBALL["chart_t"] = 0.5

BASKET = old("knee", "acl")  # a landing: a jolt down, then the knee caves inward and twists
BASKET["moves"][0]["keys"] = [[0, 0, 0, 0], [0.08, 0, 0, 0, 0, 0, 0.004], [0.3, 5, 14, 10, 0, -0.006, 0],
                              [1.5, 5, 14, 10, 0, -0.006, 0], [2.5, 3, 7, 5, 0, -0.003, 0]]
BASKET["orient"] = [0, 0, 0]  # from the front, so the knee caving inward shows
BASKET["tears"][0]["delay"] = 0.25
BASKET["impacts"] = [0.08]
BASKET["chart_t"] = 1.0

SOCCER = old("sports", "soccer")  # plant and cut: the ACL tears and takes the inner meniscus with it
SOCCER["tears"].append({"part": "Medial meniscus.r", "at": {"xyz": [-0.05, 0.05, 0.43]}, "normal": [0.3, 1, 0],
                        "gap": 0.003, "delay": 0.3})
SOCCER["lit"] = ["Anterior cruciate ligament.r", "Medial meniscus.r"]
SOCCER["hurt"] = ["Anterior cruciate ligament.r", "Medial meniscus.r"]

SKI = old("knee", "acl")  # slip, then catch: the outer ski's edge bites and wrenches the knee inward and around
SKI["moves"][0]["keys"] = [[0, 0, 0, 0], [0.1, -4, 0, 0], [0.28, 7, 13, 26, 0, -0.01, 0], [1.6, 7, 13, 26, 0, -0.01, 0],
                           [2.6, 4, 7, 13, 0, -0.005, 0]]
SKI["tears"][0]["delay"] = 0.26
SKI["orient"] = [0, 0, 30]  # from the other side than soccer and basketball
SKI["chart_t"] = 1.2

KNEES = top5("fmt-types-55", "top_knees", "Top 5 sports hardest on your knees", [
    ty("volleyball", "#5 VOLLEYBALL", ["#5 Volleyball", "jumper's knee"], "thud",
       [f"{N5}, volleyball. Every landing strains the tendon below your kneecap.",
        "In one study, over four in ten elite players had jumper's knee."], VOLLEY),
    ty("football", "#4 FOOTBALL", ["#4 Football", "MCL sprain"], "thud",
       [f"{N4}, football. A hit to the outside of your knee bends it inward,",
        f"and the MCL, the ligament on the inside, stretches or {TEARS}."], FOOTBALL),
    ty("basketball", "#3 BASKETBALL", ["#3 Basketball", "ACL, on a landing"], "pop",
       [f"{N3}, basketball. Land with your knee caving in, and the ACL inside it can {TEAR}.",
        f"Per game or practice, high school girls {TEAR} it nearly [4](fˈɔːɹ) times as often as boys."], BASKET),
    ty("soccer", "#2 SOCCER", ["#2 Soccer", "ACL + meniscus"], "pop",
       [f"{N2}, soccer. Cut hard off a planted foot, and the ACL can {TEAR},",
        f"often with the {MENISCUS}, the knee's cushion.",
        f"Of all high school sports, soccer for girls has the top ACL {TEAR} rate."], SOCCER),
    ty("ski", "#1 SKI RACING", ["#1 Ski racing", "ACL, edge catch"], "pop",
       [f"{N1}, ski racing. The ski catches an edge and twists your knee.",
        "On France's national team, over one in four racers had torn an ACL."], SKI),
], ["volleyball", "football", "basketball", "soccer"],
    ["What's *your* sport? Comment below."],
    "Send this to the teammate who never warms up 🦵",
    "The order is our ranking (our judgment); each fact is sourced. Volleyball: in a study of about 50 elite Norwegian "
    "athletes per sport, current jumper's knee (patellar tendinopathy) was most common in volleyball, 44.6%, then "
    "basketball, 31.9% (Lian 2005). Football: an MCL injury usually comes from a blow to the outside of the knee that "
    "pushes it inward (valgus), stretching or tearing the medial collateral ligament (AAOS OrthoInfo); the MCL is the "
    "most commonly injured ligament of the knee (StatPearls). Basketball: in a meta-analysis of high school athletes, "
    "the female-to-male relative risk of ACL tears per athletic exposure was highest in basketball, 3.80 (Gornitzky "
    "2016); landing with the knee collapsing inward is a common non-contact mechanism (AAOS). Soccer: girls' soccer "
    "had the highest ACL tear rate of the high school sports in that meta-analysis, 0.148 per 1,000 exposures (Gornitzky "
    "2016); ACL tears often come with a meniscus tear too (AAOS OrthoInfo). "
    "Ski racing: 28.2% of women and 27.2% of men on the French national alpine ski teams from 1980 to 2005 had at least "
    "one ACL injury (Pujol 2007); in World Cup video analysis the main mechanism was the 'slip-catch', the outer ski's "
    "inside edge catching and forcing the knee into internal rotation and valgus (Bere 2011). A pop with swelling "
    "after a knee injury should be checked. Not medical advice.",
    ["https://pubmed.ncbi.nlm.nih.gov/15722279/",
     "https://www.orthoinfo.org/en/diseases--conditions/collateral-ligament-injuries/",
     "https://www.ncbi.nlm.nih.gov/books/NBK431095/",
     "https://pubmed.ncbi.nlm.nih.gov/26657853/",
     "https://www.orthoinfo.org/en/diseases--conditions/anterior-cruciate-ligament-acl-injuries/",
     "https://pubmed.ncbi.nlm.nih.gov/17468379/",
     "https://pubmed.ncbi.nlm.nih.gov/21515807/"],
    ["#kneeinjury", "#acl", "#sportsinjury", "#athlete", "#anatomy"], "ambient-4",
    "Athletes and parents of athletes (soccer, basketball, volleyball, football and ski families), and anyone who has "
    "felt a knee pop. They comment their own sport ('volleyball should be #1') and send it to the teammate who never "
    "warms up, or the friend whose sport they think is easier (rivalry: 'my sport is harder on your knees'), and the "
    "parent sends it to protect their kid.",
    "HARDEST SPORTS ON YOUR KNEES", f"{N1} might surprise you.")


# --- fmt-types-56: the bones -------------------------------------------------------------------------------------
PARTS = json.loads((ROOT / "assets" / "models" / "parts.json").read_text())
SKEL = sorted({n for m in ("head", "spine", "chest", "pelvis", "shoulder", "forearm", "leg") for n in PARTS[m]
               if not any(w in n.lower() for w in ("muscle", "ligament", "tendon", "menisc", "labrum", "tensor"))})
SKEL = sorted(set(SKEL) | {n[:-2] + ".l" for n in SKEL if n.endswith(".r")})
SKULL = {n for n in PARTS["head"] if n in SKEL} | {n[:-2] + ".l" for n in PARTS["head"] if n.endswith(".r")}
LEG_R = [n for n in PARTS["leg"] if n in SKEL]
LEG_L = [n[:-2] + ".l" for n in LEG_R]
PELVIS = ["Hip bone.r", "Hip bone.l"]
SPINE = [n for n in SKEL if n.startswith("Vertebra") or n in ("Sacrum", "Coccyx")]
ARM_R = [n for n in PARTS["forearm"] if n in SKEL and n.endswith(".r")]
FILL_SOFT = 0.03


def steps(z0, z1, at, rise=0.3):
    """Fill levels that climb from z0 to z1 in equal steps, one at each impact."""
    lv, n = [[0.0, z0]], len(at)
    for i, t in enumerate(at):
        lv += [[t + 0.02, z0 + (z1 - z0) * i / n], [t + rise, z0 + (z1 - z0) * (i + 1) / n]]
    return lv


def jolt_all(at, drop=0.012):
    keys = [[0, 0, 0, 0]]
    for t in at:
        keys += [[max(0.0, t - 0.05), 0, 0, 0], [t + 0.02, 0, 0, 0, 0, 0, -drop], [t + 0.18, 0, 0, 0]]
    return {"parts": SKEL, "pivot": {"xyz": [0, 0, 0.9]}, "keys": keys}


def up(foot, at, side=None, length=0.28):
    """A force arrow up into the sole of a foot (a landing), or in from the side."""
    d = side or [0, 0, 1]
    return {"name": f"{foot}-{at[0]}", "to": pt(f"Calcaneus.{foot}", [0.5, 0.4, 0.0]) if not side else
            pt(f"Fifth metatarsal bone.{foot}" if foot == "r" else f"First metatarsal bone.{foot}", [0.5, 0.5, 0.3]),
            "dir": d, "len": length, "r": 0.016, "at": at}


# The skeleton sits high in a tall box, so its feet (where the landings strike) stay above the captions (y 1335) and
# the phone's bottom bar: in a close-up, a body height z shows at y = 0.43 + 0.78 (focus z - z) / (zoom x 2.62) of the
# screen (feet under 0.66, the neck over 0.13)
FRAME = [[-0.42, -0.2, -0.9], [0.42, 0.2, 1.72]]
CHART = [[-0.45, -0.2, -0.4], [0.45, 0.2, 1.75]]
HITS = [0.0, 0.9, 1.8, 2.7, 3.6]
TENNIS = {"model": "skeleton", "orient": [0, 0, 18], "frame": FRAME, "chart_frame": CHART,
          "arrows": [{"name": "ball", "to": pt("Second metacarpal bone.r", [0.0, 0.3, 0.5]), "dir": [1, 0.35, 0],
                      "len": 0.2, "r": 0.012, "at": HITS}],
          "moves": [{"parts": ARM_R,
                     "pivot": pt("Humerus.r", [0.5, 0.5, 1.0]),
                     "keys": [[0, 0, 0, 0]] + [k for t in HITS for k in
                                               ([max(0.0, t - 0.04), 0, 0, 0], [t + 0.03, -3, 0, 0], [t + 0.2, 0, 0, 0])]}],
          "fill": {"parts": ARM_R, "levels": steps(0.62, 1.47, HITS), "flash": HITS, "soft": FILL_SOFT},
          "impacts": HITS, "pin": pt("Humerus.r", [0.3, 0.5, 0.6]), "focus": pt("Humerus.r", [0.5, 0.5, 0.1]),
          "zoom": 0.6, "chart_t": 3.75}
CUTS = [0.0, 0.8, 1.6, 2.4, 3.2]
SOCCER_B = {"model": "skeleton", "orient": [0, 0, -15], "frame": FRAME, "chart_frame": CHART,
            "arrows": [up("r", [0.0], [1, 0, 0], 0.22), up("l", [0.8]), up("r", [1.6], [1, 0, 0.6], 0.22),
                       up("l", [2.4], [-1, 0, 0], 0.22), up("r", [3.2])],
            "moves": [jolt_all(CUTS, 0.008)],
            "fill": {"parts": LEG_R + LEG_L + PELVIS, "levels": steps(0.0, 1.0, CUTS), "flash": CUTS,
                     "soft": FILL_SOFT},
            "impacts": CUTS, "pin": pt("Femur.r", [0.8, 0.5, 0.93]), "focus": {"xyz": [0, 0, 0.5]},
            "zoom": 0.7, "chart_t": 3.35}
JUMPS = [0.0, 1.0, 2.0, 3.0]
VOLLEY_B = {"model": "skeleton", "orient": [0, 0, 25], "frame": FRAME, "chart_frame": CHART,
            "arrows": [up("r", JUMPS), up("l", JUMPS)],
            "moves": [jolt_all(JUMPS)],
            "fill": {"parts": LEG_R + LEG_L + PELVIS + SPINE, "levels": steps(0.0, 1.22, JUMPS), "flash": JUMPS,
                     "soft": FILL_SOFT},
            "impacts": JUMPS, "pin": pt("Vertebra L3", [0.5, 1.0, 0.5]), "focus": {"xyz": [0, 0, 0.55]},
            "zoom": 0.8, "chart_t": 3.15}
PLAYS = [0.0, 0.75, 1.5, 2.25, 3.0, 3.75]
BASKET_B = {"model": "skeleton", "orient": [0, 0, -30], "frame": FRAME, "chart_frame": CHART,
            "arrows": [up("r", [0.0, 1.5, 3.0]), up("l", [0.0, 1.5, 3.0]), up("r", [0.75], [1, 0, 0], 0.22),
                       up("l", [2.25], [-1, 0, 0], 0.22), up("r", [3.75], [1, 0, 0], 0.22)],
            "moves": [jolt_all([0.0, 1.5, 3.0])],
            "fill": {"parts": LEG_R + LEG_L + PELVIS + SPINE, "levels": steps(0.0, 1.4, PLAYS), "flash": PLAYS,
                     "soft": FILL_SOFT},
            "impacts": PLAYS, "pin": pt("Femur.l", [0.3, 0.5, 0.5]), "focus": {"xyz": [0, 0, 0.6]},
            "zoom": 0.9, "chart_t": 3.9}
LANDS = [0.0, 1.1, 2.2, 3.3]
GYM = {"model": "skeleton", "orient": [0, 0, 12], "frame": FRAME, "chart_frame": CHART,
       "arrows": [up("r", LANDS, length=0.4), up("l", LANDS, length=0.4)],
       "moves": [jolt_all(LANDS, 0.02)],
       "fill": {"parts": [n for n in SKEL if n not in SKULL], "levels": steps(0.0, 1.56, LANDS), "flash": LANDS,
                "soft": FILL_SOFT},
       "impacts": LANDS, "pin": pt("Femur.r", [0.8, 0.5, 0.93]), "focus": {"xyz": [0, 0, 0.62]},
       "zoom": 1.0, "chart_t": 3.45}

BONES = top5("fmt-types-56", "top_bones", "Top 5 sports that build the strongest bones", [
    ty("tennis", "#5 TENNIS", ["#5 Tennis", "the playing arm"], "thud",
       [f"{N5}, tennis. Each hit jolts your playing arm.",
        "In pros, that arm's bone wall was about [30%](θˈɜːɾi pɚsˈɛnt) thicker than the other's."], TENNIS),
    ty("soccer", "#4 SOCCER", ["#4 Soccer", "hips and legs"], "thud",
       [f"{N4}, soccer. Sprints, cuts and kicks load your legs from all sides.",
        "Players' hips were [21%](twˈɛnti wˈʌn pɚsˈɛnt) denser than non-athletes' in one study."], SOCCER_B),
    ty("volleyball", "#3 VOLLEYBALL", ["#3 Volleyball", "hips and spine"], "thud",
       [f"{N3}, volleyball. Every jump ends in a hard landing.",
        "Pros' hips were [24%](twˈɛnti fˈɔːɹ pɚsˈɛnt) denser, their lower spines [14%](fˈɔːɹtˈiːn pɚsˈɛnt)."], VOLLEY_B),
    ty("basketball", "#2 BASKETBALL", ["#2 Basketball", "legs to spine"], "thud",
       [f"{N2}, basketball. Jump, land and cut, all game long.",
        "A [2020](twˈɛnti twˈɛnti) review: denser bones than soccer and volleyball players."], BASKET_B),
    ty("gym", "#1 GYMNASTICS", ["#1 Gymnastics", "the whole body"], "thud",
       [f"{N1}, gymnastics. Over [200](tˈuː hˈʌndɹɪd) leg impacts each practice,",
        "with peaks of ten times body weight.",
        "In one study, gymnasts' hips gained [5%](fˈaɪv pɚsˈɛnt) in a year. Swimmers' didn't."], GYM),
], ["tennis", "soccer", "volleyball", "basketball"],
    ["Swimmers and cyclists? In most studies, no denser than non-athletes'.",
     "Which sport are *you* in? Comment below."],
    "Send this to your swimmer friend 🏊",
    "The order is our ranking, based on bone-density studies; each fact is sourced. Bone adapts to the loads placed on "
    "it: more loading strengthens it, less weakens it (Wolff's law; StatPearls, Physiology, Bone Remodeling). Tennis: in "
    "professional players, the cortical thickness of the playing arm's humerus was 34.9% greater in men and 28.4% in "
    "women than the other arm (Jones 1977). Soccer: men who had played recreational soccer since childhood had 21% "
    "higher femoral neck bone mineral density than non-active men (Calbet 2001). Volleyball: professional male volleyball players had 24% higher "
    "femoral neck and 14% higher lumbar spine bone mineral density, adjusted, than controls (Calbet 1999). Basketball: a "
    "2020 meta-analysis found basketball players had higher bone mineral density than non-athletes and than swimming, "
    "soccer and volleyball athletes (Stojanovic 2020). Gymnastics: in young elite male gymnasts, 217 lower-limb impacts "
    "a session, with peaks of 10.4 times body weight (Daly 1999); over 12 months, gymnasts' femoral neck density rose 5.0% while "
    "swimmers' changed by -0.6% (Taaffe 1997). Swimming: most studies found bone density in swimmers similar to sedentary "
    "controls (Gomez-Bruton 2013 systematic review); road cycling does not appear to confer any significant bone "
    "benefit, likely because of long hours in a weight-supported position (Olmedillas 2012 systematic review). Swimming "
    "and cycling are still great exercise. Not medical advice.",
    ["https://www.ncbi.nlm.nih.gov/books/NBK499863/",
     "https://pubmed.ncbi.nlm.nih.gov/845205/",
     "https://pubmed.ncbi.nlm.nih.gov/11581552/",
     "https://pubmed.ncbi.nlm.nih.gov/10663347/",
     "https://pubmed.ncbi.nlm.nih.gov/32761271/",
     "https://pubmed.ncbi.nlm.nih.gov/10404025/",
     "https://pubmed.ncbi.nlm.nih.gov/9041058/",
     "https://pubmed.ncbi.nlm.nih.gov/23950908/",
     "https://pubmed.ncbi.nlm.nih.gov/23256921/"],
    ["#bonedensity", "#sportsscience", "#athlete", "#anatomy", "#gymnastics"], "ambient-2",
    "Athletes, gym-goers and students (kinesiology, PT, A&P: Wolff's law in one picture). They comment their sport and "
    "send it to their swimmer or cyclist friend (a tease: the fittest athletes don't make the list) or to a teammate "
    "(rivalry: 'basketball over volleyball?').",
    "SPORTS THAT BUILD THE STRONGEST BONES", "Swimming isn't on it.",
    "Blue is the force. Gold is bone getting stronger. Our top 5.")

PCL, MENISCI = "Posterior cruciate ligament.r", ["Medial meniscus.r", "Lateral meniscus.r"]
for _s, drop in ((BASKET, [PCL] + MENISCI), (SKI, [PCL] + MENISCI), (SOCCER, [PCL])):  # only what the lines name
    _s["parts"] = [n for n in _s["parts"] if n not in drop]
    _s["smooth"] = [n for n in _s.get("smooth", []) if n not in drop]
    _s["moves"][0]["parts"] = [n for n in _s["moves"][0]["parts"] if n not in drop]
    _s["spans"] = [x for x in _s["spans"] if x["part"] not in drop]
for _s in (TENNIS, SOCCER_B, VOLLEY_B, BASKET_B, GYM):  # the hook montage plays the first strike, not the whole shot
    _s["flash_window"] = [-0.2, 0.45]
FOOTBALL["flash_window"] = [-0.1, 0.6]

ITEMS = [KNEES, BONES]

if __name__ == "__main__":
    for file, q in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {q['id']} {q['title']}")
