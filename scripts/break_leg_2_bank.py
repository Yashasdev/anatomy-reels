"""Writes fmt-types-136, "Every way you can break your leg, part 2: 6 more", into banks/types/break_leg_2.json.

The sequel of fmt-types-33 (Every way you can break your leg), which hit on TikTok (160K views, Dec 15) and Instagram
(18K). TikTok-aimed (priority.md, Dec 11): a visceral body topic, 61+ s so it qualifies for Creator Rewards, in the
same mold as the original (a break on frame 1, the big title from frame 0, a change every 2-3 s). None of its six breaks
repeats fmt-types-33 (femur, hip, kneecap, shin, ankle, stress) or the knee/ankle sequels (the tibial plateau of 99,
the two-sided ankle of 42). Shots start from blocks that already rendered well: the high ankle sprain of fmt-types-10
(the foot turning out, the ankle ligament tearing), the broken ankle of fmt-types-33, its broken shin, and the ACL tear
of fmt-types-17.

    python scripts/break_leg_2_bank.py
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from writer_bank import BANK, CREDIT, TEAR, old, ty  # noqa: E402

TIB, FIB, TAL = "Tibia.r", "Fibula.r", "Talus.r"
HIGH = old("ankle", "high")        # fmt-types-10: the foot turns out, the fibula shifts, the AITFL band tears
ANKLE = old("break_leg", "ankle")  # fmt-types-33: the end of the fibula breaks as the foot rolls
SHIN = old("break_leg", "tibia")   # fmt-types-33: the shin bone and the fibula snap mid-shaft
ACL = old("hurt_knee", "acl")      # fmt-types-17: the shin bone twists under the thigh bone, the ACL tears
FOOT = ANKLE["moves"][0]["parts"]  # the talus and every foot bone (they move together at the ankle)
LOWER_LEG = [TIB, FIB] + FOOT


def at(part, f, snap=True):
    return {"part": part, "at": f} if snap else {"part": part, "at": f, "snap": False}


# 1. Maisonneuve: the foot turns out (external rotation), the ligaments between the shin bones tear at the ankle, and
# the twist travels up the membrane between the bones and breaks the fibula high, near the knee. The high sprain's moves and bands, plus a break near the fibula's top
# (its lower part rides the fibula's twist, so the break opens), framed to show the whole lower leg.
MAISON = copy.deepcopy(HIGH)
MAISON.update({
    "parts": LOWER_LEG, "orient": [0, 0, 25], "frame": [[-0.15, -0.135, 0.0], [-0.03, 0.095, 0.43]],
    "tears": HIGH["tears"] + [{"part": FIB, "at": at(FIB, [0.5, 0.5, 0.84], snap=False), "normal": [0.35, 0.25, 1],
                               "groups": [0, 2], "jagged": 0.0016, "seed": 21, "gap": 0.003, "delay": 0.3,
                               "chips": 16}],
    "lit": [FIB, "AITFL", "Syndesmosis"], "hurt": [FIB, "AITFL", "Syndesmosis"],
    "pin": at(FIB, [0.3, 0.5, 0.84]), "focus": at(FIB, [0.5, 0.5, 0.72], snap=False), "zoom": 0.6,
    "chart_t": 1.0, "chart_frame": [[-0.15, -0.135, 0.0], [-0.03, 0.095, 0.43]]})

# 2. Pilon: a fall from a height drives the talus up into the bottom of the shin bone, which shatters. The foot jolts up;
# the bottom piece of the tibia rides with it (impacted), lots of chips.
PILON = {
    "model": "leg", "parts": LOWER_LEG, "orient": [0, 0, 30], "frame": [[-0.15, -0.135, 0.0], [-0.03, 0.095, 0.22]],
    "moves": [{"parts": FOOT, "pivot": at(TAL, [0.5, 0.5, 0.6], snap=False),
               "keys": [[0, 0, 0, 0, 0, 0, 0], [0.06, 0, 0, 0, 0, 0, 0], [0.12, 0, 0, 0, 0, 0, 0.007],
                        [0.4, 0, 0, 0, 0, 0, 0.004], [1.8, 0, 0, 0, 0, 0, 0.004]]}],
    "tears": [{"part": TIB, "at": at(TIB, [0.5, 0.5, 0.075], snap=False), "normal": [0.25, 0.1, 1], "groups": [0, 1],
               "jagged": 0.0026, "seed": 31, "gap": 0.003, "delay": 0.12, "chips": 32}],
    "impacts": [0.12], "lit": [TIB, TAL], "hurt": [TIB],
    "pin": at(TIB, [0.5, 0.0, 0.07]), "focus": at(TIB, [0.5, 0.5, 0.06], snap=False), "zoom": 0.45, "chart_t": 1.0}

# 3. Toddler's fracture: a thin spiral crack down the lower shin bone, nothing displaced, from a twisting trip.
TODDLER = {
    "model": "leg", "parts": LOWER_LEG, "orient": [0, 0, -30], "frame": [[-0.15, -0.135, 0.0], [-0.03, 0.095, 0.43]],
    "moves": [{"parts": FOOT, "pivot": at(TAL, [0.5, 0.5, 0.6], snap=False),
               "keys": [[0, 0, 0, 0], [0.25, 0, 0, 14], [0.9, 0, 0, 14], [1.6, 0, 0, 0]]}],
    "cracks": [{"part": TIB, "from": at(TIB, [0.7, 0.1, 0.36]), "to": at(TIB, [0.35, 0.3, 0.17]),
                "steps": [0.25, 0.5, 0.75, 1.0], "width": 0.0014, "jag": 0.0006, "seed": 8}],
    "impacts": [0.25], "lit": [TIB],
    "pin": at(TIB, [0.55, 0.1, 0.27]), "focus": at(TIB, [0.5, 0.2, 0.27], snap=False), "zoom": 0.5, "chart_t": 1.6}

# 4. Segond fracture: the knee twists (fmt-types-17's ACL tear) and a small flake pulls off the outer edge of the top of
# the shin bone. The flake is a thin slice off the lateral condyle (the plane sits just inside the bone's outer edge).
SEGOND = copy.deepcopy(ACL)
SEGOND.update({
    "orient": [0, 0, 15],
    "tears": ACL["tears"] + [{"part": TIB, "at": at(TIB, [0.07, 0.5, 0.9], snap=False), "normal": [-1, -0.15, 0.3],
                              "jagged": 0.0012, "seed": 41, "gap": 0.004, "delay": 0.2, "chips": 10}],
    "lit": ["Anterior cruciate ligament.r"], "hurt": ["Anterior cruciate ligament.r"],
    "pin": at(TIB, [0.03, 0.5, 0.9]), "focus": at(TIB, [0.2, 0.5, 0.9], snap=False), "zoom": 0.5, "chart_t": 1.0})

# 5. The fibula alone: a kick to the outside of the leg snaps just the thin bone, mid-shaft.
FIBULA = {
    "model": "leg", "parts": LOWER_LEG, "orient": [0, 0, 35], "frame": [[-0.15, -0.135, 0.0], [-0.03, 0.095, 0.43]],
    "arrows": [{"name": "kick", "to": at(FIB, [0.0, 0.5, 0.5]), "dir": [1, 0, 0], "len": 0.075, "r": 0.0055,
                "at": [0.1]}],
    "tears": [{"part": FIB, "at": at(FIB, [0.5, 0.5, 0.5], snap=False), "normal": [0.2, 0.1, 1], "jagged": 0.0016,
               "seed": 51, "gap": 0.0035, "delay": 0.12, "chips": 14}],
    "impacts": [0.1], "lit": [FIB], "hurt": [FIB],
    "pin": at(FIB, [0.2, 0.5, 0.5]), "focus": at(FIB, [0.5, 0.5, 0.5], snap=False), "zoom": 0.55, "chart_t": 1.0}

# 6. Open fracture: the shin bone and fibula snap mid-shaft (fmt-types-33's break) and the upper pieces swing forward,
# so the broken end juts out at the front, where the shin bone sits right under the skin. Seen from the inner side.
OPEN = copy.deepcopy(SHIN)
OPEN.update({
    "orient": [0, 0, -65],
    "moves": [{"parts": [], "pivot": at(TIB, [0.5, 0.5, 0.97], snap=False),
               "keys": [[0, 0, 0, 0], [0.1, 0, 0, 0], [0.3, -7, 0, 0], [1.8, -7, 0, 0]]}],
    "tears": [{**t, "groups": [1, 0]} for t in SHIN["tears"]],
    "impacts": [0.1], "pin": at(TIB, [0.5, 0.0, 0.42]), "focus": at(TIB, [0.5, 0.3, 0.45], snap=False), "zoom": 0.5})

MAISON_SAY = "[Maisonneuve](mˌeɪzənˈɜːv)"
SEGOND_SAY = "[Segond](seɪɡˈɔːn)"
TYPES = [
    ty("maisonneuve", "MAISONNEUVE", ["Maisonneuve", "a twisted ankle"], "snap",
       [f"{MAISON_SAY} fracture. You twist your ankle hard,",
        f"and the ligaments between your shin bones {TEAR}.",
        "The twist travels up your leg,", "and snaps the thin fibula way up near your knee."], MAISON),
    ty("pilon", "PILON FRACTURE", ["Pilon", "a fall from a height"], "snap",
       ["[Pilon](pˈiːlˌɒn) fracture. Land on your feet from a height,",
        "and your ankle bone is driven up into the bottom of your shin bone,", "shattering it."], PILON),
    ty("toddler", "TODDLER'S", ["Toddler's", "a twisting trip"], "thud",
       ["Toddler's fracture. A little kid trips while twisting,",
        "and a thin crack spirals down the shin bone.",
        "Often, the child just limps, or won't stand on that leg."], TODDLER),
    ty("segond", "SEGOND FRACTURE", ["Segond", "a sign of a torn ACL"], "snap",
       [f"{SEGOND_SAY} fracture. Twist your knee,",
        "and a tiny flake of bone pulls off the outer top of your shin bone.",
        "It looks small, but it usually means your ACL is torn too."], SEGOND),
    ty("fibula", "BROKEN FIBULA", ["Fibula alone", "a kick to the side"], "snap",
       ["Broken fibula. A hard kick to the outside of your leg", "can snap just the thin bone.",
        "It carries only a small part of your weight,", "so some people can still walk on it."], FIBULA),
    ty("open", "OPEN FRACTURE", ["Open fracture", "bone through the skin"], "snap",
       ["Open fracture. The broken bone pokes through your skin.",
        "Your shin bone sits right under the skin at the front,",
        "so it's one of the bones that breaks through the skin most often."], OPEN),
]

ITEM = {
    "id": "fmt-types-136", "scene": "parts",
    "for": "The TikTok audience of the broken-leg video (fmt-types-33: 160K TikTok views, Dec 15), skiers and "
           "snowboarders heading out this winter, parents of toddlers, athletes, and PT, nursing and pre-med students "
           "(Maisonneuve, pilon and Segond are named fractures they get tested on). They send it to the friend who says "
           "'it's just a sprain' (a tease with a real warning: a twisted ankle can hide a break up by the knee, and "
           "some people walk on a broken fibula), and parents send the toddler's fracture to each other.",
    "goal": "reach", "sports": False,
    "experiment": {
        "variable": "TikTok sequel: a visceral body topic that hit on TikTok (fmt-types-33, 160K), made 61+ s long so "
                    "it qualifies for TikTok's Creator Rewards (over 1 minute)",
        "compare_with": ["fmt-types-33 (Every way you can break your leg: 160K TikTok, 18K Instagram)",
                         "fmt-types-99 (Every way you can hurt your knee, part 3: the same sequel test on the knee)"],
        "hypothesis": "The broken-leg video's TikTok audience follows it to a part 2 when it opens on a break "
                      "happening and the hook promises a surprise (a twisted ankle that breaks the bone by the knee).",
        "judge": "TikTok at 1 and 3 days: views and % watched against TikTok's own median (anatomy/hits.py per "
                 "platform), then shares; Instagram judged separately."},
    "title": "Every way you can break your leg, part 2: 6 more",
    "question": "Which one have you had?",
    "hook": "Every way you can break your leg, part two. One starts as a twisted ankle.",
    "hook_title": "EVERY WAY YOU CAN BREAK YOUR LEG, PART 2",
    "intro": "Here are 6 more.",
    "flash": ["pilon", "open", "fibula", "segond"],  # the Maisonneuve break sits high, behind the hook title "flash_seconds": 2.0, "flash_close": True,
    "flash_hit": "snap",
    "types": TYPES,
    "outro": ["Bone through the skin? Call 911. Can't stand on it? Get it checked.",
              "Which one surprised you? Follow for part 3.",
              "Send this to the friend who says it's just a sprain."],
    "grid_title": "MORE WAYS TO BREAK YOUR LEG",
    "why": "Maisonneuve fracture: an outward (external) rotation injury of the ankle that tears the ligaments joining "
           "the lower ends of the tibia and fibula (the distal tibiofibular syndesmosis) and the membrane between the "
           "two bones, with a fracture of the upper (proximal) third of the fibula, near the knee; the ankle's inner "
           "side is often injured too (StatPearls). Pilon (tibial plafond) fracture: a break of the bottom of the "
           "tibia at the ankle joint, from a high-energy axial load such as a fall from a height or a car crash, as "
           "the talus is driven up into the tibia; the bone is often broken into several pieces (AAOS OrthoInfo; "
           "StatPearls). Toddler's fracture: a non-displaced spiral or oblique fracture of the lower tibia shaft in "
           "children about 9 months to 3 years old, from a low-energy twisting fall; the injury is often not "
           "witnessed, and the child limps or refuses to bear weight (StatPearls). Segond fracture: a small "
           "avulsion fracture of the outer (lateral) side of the top of the tibia, from a twisting knee injury; it is "
           "strongly associated with an ACL tear (StatPearls; Radiopaedia). Isolated fibula shaft fracture: from a "
           "direct blow to the outer leg; the fibula bears only a small share of body weight, so people can often "
           "still walk (StatPearls). Open fracture: the broken bone breaks through the skin; open tibia "
           "fractures are among the most common open fractures, because much of the tibia lies just under the skin "
           "at the front of the shin, and an open fracture is an emergency (StatPearls; PMC review).",
    "hashtags": ["#brokenleg", "#fracture", "#anatomy", "#xray", "#physicaltherapy"],
    "sources": ["https://www.ncbi.nlm.nih.gov/books/NBK542324/",
                "https://radiopaedia.org/articles/maisonneuve-fracture",
                "https://www.ncbi.nlm.nih.gov/books/NBK482176/",
                "https://pmc.ncbi.nlm.nih.gov/articles/PMC6184974/",
                "https://www.statpearls.com/point-of-care/28834",
                "https://www.ncbi.nlm.nih.gov/books/NBK556139/",
                "https://www.ncbi.nlm.nih.gov/books/NBK513267/",
                "https://pmc.ncbi.nlm.nih.gov/articles/PMC11149748/"],
    "credit": CREDIT,
    "send": "Send this to the friend who says it's just a sprain 🦵",
    "music": "ambient-2", "line_gap": 0.32, "type_tail": 0.15, "speed": 1.1,
    "caption_first": "Every way you can break your leg, part 2 🦵",
    "caption_second": "6 breaks we haven't covered yet, and how each one happens.",
    "youtube_title": "Every way you can break your leg, part 2",
}

if __name__ == "__main__":
    (BANK / "break_leg_2.json").write_text(json.dumps([ITEM], indent=1, ensure_ascii=False) + "\n")
    print("wrote", ITEM["id"])
