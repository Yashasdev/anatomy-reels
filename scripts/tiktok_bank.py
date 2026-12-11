"""Writes the Dec 11, 2026 TikTok-hit sequels (studio chat). TikTok and Instagram pick different hits: on TikTok
"Top 5 most painful bones to break" (fmt-types-20) passed 2.2M views (14K on Instagram), "Every degree of burn"
(fmt-types-27) 164K (3.2K) and "Every way you can hurt your knee, part 2" (fmt-types-39) 41K. TikTok rewards
visceral body topics (pain, burns, "would hurt most"), and its Creator Rewards pay only for videos over a minute,
so each of these runs 61-75 s. Every entry still teaches the structure and the mechanism (priority.md, Dec 11).
Edit this file and rerun it rather than the JSON.

    python scripts/tiktok_bank.py

  fmt-types-96  Top 5 most painful tendons to tear (banks/types/top_tendons.json): the painful-bones sequel, our
                ranking, each tendon tearing the way it really does (cause, then effect), #1 kept out of the hook.
  fmt-types-97  Every degree of frostbite (banks/types/frostbite.json): frostnip and the 4 degrees on the burn video's
                skin block (render/types_scene.py "skin"), ice crystals forming, calm, with the CDC's warming rules.
  fmt-types-98  What a burn destroys, layer by layer (banks/types/burn_layers.json): the burn video's part 2, one
                structure of the skin block lit per beat, and why a deep burn can hurt less and scars.
  fmt-types-99  Every way you can hurt your knee, part 3 (banks/types/hurt_knee_3.json): five knee injuries not in
                fmt-types-17 or 39, each with how it happens.

The skin block came from the unmerged branch new-types-nov30 (fmt-types-27 rendered from there); it's ported into
main's render/types_scene.py as the opt-in "props" block.
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from writer_bank import BANK, CREDIT, KJ, KNEE_BONES, KNEE_FRAME, old, pt, ty  # noqa: E402

TEAR, TEARS = "[tear](tˈɛɹ)", "[tears](tˈɛɹz)"
N = {n: f"[#{n}](nˈʌmbɚ {ph})" for n, ph in ((1, "wˈʌn"), (2, "tˈuː"), (3, "θɹˈiː"), (4, "fˈɔːɹ"), (5, "fˈaɪv"))}
SKIN_CREDIT = "3D skin layers: made in Blender for Anatomy Ace"
TIKTOK = {
    "variable": "TikTok sequel: a visceral body topic that hit on TikTok (not Instagram), made 61-75 s long so it "
                "qualifies for TikTok's Creator Rewards (over 1 minute)",
    "judge": "TikTok at 1 and 3 days: views and % watched against TikTok's own median (anatomy/hits.py per platform), "
             "then shares; Instagram judged separately."}


def item(id_, file, title, question, hook, hook_title, intro, types, flash, outro, send, grid, why, sources, tags, music, who,
         goal, compare, hypothesis, credit=CREDIT, **extra):
    return file, {
        "id": id_, "scene": "parts", "for": who, "goal": goal,
        "experiment": {"variable": TIKTOK["variable"], "compare_with": compare, "hypothesis": hypothesis,
                       "judge": TIKTOK["judge"]},
        "title": title, "question": question,
        "hook": hook, "hook_title": hook_title, "intro": intro,
        "flash": flash, "flash_seconds": 2.0, "flash_close": True,
        "types": types, "outro": outro + [send.rsplit(" ", 1)[0] + "."], "grid_title": grid,
        "why": why, "hashtags": tags, "sources": sources, "credit": credit, "send": send, "music": music,
        "line_gap": 0.32, "type_tail": 0.15, **extra}


# --- fmt-types-96: Top 5 most painful tendons to tear (our ranking) -------------------------------------------------
CUFF = {"model": "shoulder",  # fmt-types-28's rotator cuff shot (branch new-types-nov30): the top tendon splits
        "parts": ["Clavicle.r", "Scapula.r", "Humerus.r", "Supraspinatus muscle.r", "Infraspinatus muscle.r",
                  "Teres minor muscle.r", "Subscapularis muscle.r"],
        "orient": [60, 0, 180], "frame": [[-0.21, 0.0, 1.3], [-0.06, 0.11, 1.43]],
        "tears": [{"part": "Supraspinatus muscle.r", "at": {"xyz": [-0.172, 0.045, 1.4]}, "normal": [-1, 0, 0],
                   "gap": 0.005, "delay": 0.1}],
        "lit": ["Supraspinatus muscle.r"], "hurt": ["Supraspinatus muscle.r"],
        "ghost": ["Infraspinatus muscle.r", "Teres minor muscle.r", "Subscapularis muscle.r"],
        "pin": pt("Supraspinatus muscle.r", [0.15, 0.5, 0.8]), "focus": pt("Supraspinatus muscle.r", [0.3, 0.5, 0.7]),
        "zoom": 0.6, "chart_t": 1.0}

HAM = old("top_season", "avulsion")  # the three hamstrings pull away from the sit bone (fmt-types-21)
HAM["chart_t"] = 1.0

ARM = ["Humerus.r", "Radius.r", "Ulna.r"]
HAND = [p for p in old("common", "wrist")["parts"] if p not in ARM]
ELBOW_PIVOT = {"part": "Humerus.r", "at": [0.5, 0.5, 0.04], "snap": False}
BICEPS = {"model": "forearm", "orient": [0, 0, 70], "frame": [[-0.3, -0.1, 0.96], [-0.16, 0.05, 1.18]],
          "moves": [{"parts": ["Radius.r", "Ulna.r"] + HAND, "pivot": ELBOW_PIVOT,  # bent, then forced straight
                     "keys": [[0, -75, 0, 0], [0.3, -15, 0, 0], [2.0, -15, 0, 0]]}],
          "bands": [{"name": "Biceps tendon", "from": pt("Humerus.r", [0.5, 0.0, 0.16]),
                     "to": pt("Radius.r", [0.5, 0.0, 0.86]), "width": 0.011, "thick": 0.005}],
          "tears": [{"part": "Biceps tendon", "at": pt("Biceps tendon", [0.5, 0.5, 0.3]), "normal": [0, 0, 1],
                     "groups": [0, 1], "gap": 0.008, "delay": 0.3}],
          "lit": ["Biceps tendon"], "hurt": ["Biceps tendon"], "pin": pt("Biceps tendon", [0.5, 0.0, 0.5]),
          "focus": pt("Humerus.r", [0.5, 0.5, 0.05]), "zoom": 0.4, "chart_t": 1.0,
          "chart_frame": [[-0.3, -0.1, 0.96], [-0.16, 0.05, 1.18]]}

Q_TENDON = {"name": "Quadriceps tendon", "from": {"xyz": [-0.086, -0.006, 0.535]},
            "to": pt("Patella.r", [0.5, 0.3, 1.0]), "width": 0.028, "thick": 0.006}
QUAD = {"model": "knee", "parts": KNEE_BONES, "orient": [0, 0, 55], "frame": KNEE_FRAME,
        "bands": [Q_TENDON, {"name": "Patellar tendon", "from": pt("Patella.r", [0.5, 0.2, 0.0]),
                             "to": pt("Tibia.r", [0.42, 0.0, 0.86]), "width": 0.022, "thick": 0.0045}],
        "arrows": [{"name": "pull", "to": {"xyz": [-0.086, -0.012, 0.56]}, "dir": [0, 0, 1], "len": 0.05,
                    "r": 0.0045, "at": [0.05]}],
        "moves": [{"parts": ["Patella.r"], "pivot": pt("Patella.r", [0.5, 0.5, 0.5], snap=False),  # it sags
                   "keys": [[0, 0, 0, 0], [0.3, 0, 0, 0], [0.5, 6, 0, 0, 0, -0.002, -0.006], [2.0, 6, 0, 0, 0, -0.002, -0.006]]}],
        "tears": [{"part": "Quadriceps tendon", "at": pt("Quadriceps tendon", [0.5, 0.5, 0.35]), "normal": [0, 0.1, 1],
                   "groups": [0, 1], "gap": 0.006, "delay": 0.3}],
        "lit": ["Quadriceps tendon"], "hurt": ["Quadriceps tendon"], "pin": pt("Quadriceps tendon", [0.5, 0.0, 0.6]),
        "zoom": 0.55, "chart_t": 1.2}

ACHILLES = old("top_season", "achilles")  # push off: the foot points down, the tendon above the heel snaps
ACHILLES["chart_t"] = 1.0

TENDONS = item(
    "fmt-types-96", "top_tendons", "Top 5 most painful tendons to tear (our ranking)", "What would you put at #1?",
    f"Top 5 most painful tendons to {TEAR}. {N[1]} isn't even close.",
    "TOP 5 MOST PAINFUL TENDONS TO TEAR", "Here's our ranking, from 5 to 1.", [
        ty("cuff", "#5 ROTATOR CUFF", ["#5 Rotator cuff", "wears or rips"], "pop",
           [f"{N[5]}, the rotator cuff.", "Its tendons help hold your shoulder's ball in its socket.",
            "The top one wears thin with age, or rips in a fall onto an outstretched arm."], CUFF),
        ty("hamstring", "#4 HAMSTRING", ["#4 Hamstring", "off the sit bone"], "pop",
           [f"{N[4]}, the hamstring tendons, at your sit bone.",
            "Slip into the splits with your knee straight,", f"and they can {TEAR} right off the bone.",
            "A pop, then a huge bruise spreads down the back of your thigh."], HAM),
        ty("biceps", "#3 BICEPS", ["#3 Biceps", "snaps at the elbow"], "pop",
           [f"{N[3]}, the biceps tendon at your elbow.",
            "A heavy load forces your bent elbow straight,", f"and it {TEARS} off your forearm bone.",
            "Your biceps bunches up toward your shoulder."], BICEPS),
        ty("quad", "#2 QUADRICEPS", ["#2 Quadriceps", "can't straighten"], "pop",
           [f"{N[2]}, the quadriceps tendon, above your kneecap.",
            "Land awkwardly on a partly bent knee,", "and the load can rip it off your kneecap.",
            "Your kneecap can droop, and you may not be able to straighten your leg."], QUAD),
        ty("achilles", "#1 ACHILLES", ["#1 Achilles", "like a kick"], "pop",
           [f"{N[1]}, the Achilles, the biggest tendon in your body.",
            "Push off hard to sprint or jump, and it can snap just above your heel.",
            "People say it feels like being kicked in the calf."], ACHILLES),
    ], ["cuff", "hamstring", "biceps", "quad"],
    [f"What's *your* {N[1]}? Comment below.", "Save this, and follow for part 2."],
    "Send this to the gym friend who lifts way too heavy 🏋️", "MOST PAINFUL TENDONS TO TEAR",
    "Our ranking (our judgment); every fact is sourced. Rotator cuff: four muscles whose tendons cover the "
    "head of the upper arm bone and help keep it in the shoulder socket; the supraspinatus (top) tendon tears most "
    "often; tears come from a fall on an outstretched arm, or from wear with age and overuse;"
    " pain at rest and at night, especially lying on that shoulder, is a common symptom (AAOS OrthoInfo). "
    "Hamstring tendon avulsion: the hamstring tendons attach the back of the thigh to the ischial tuberosity (the sit "
    "bone); an avulsion is the tendon tearing completely off the bone, usually when the hip is forced to bend with the "
    "knee straight, as in a slip into the splits or water skiing; symptoms are sudden sharp pain, a pop, and bruising "
    "down the back of the thigh (AAOS OrthoInfo; hamstring review, 2019). Distal biceps tendon: attaches the biceps to the radius "
    "at the elbow; it usually tears when the elbow is forced straight against a heavy load; signs include a pop, pain, "
    "bruising, and a bulge in the upper arm as the biceps pulls back (AAOS OrthoInfo). Quadriceps tendon: attaches the "
    "thigh muscles to the top of the kneecap; it often tears in an awkward landing with the foot planted and the knee "
    "partly bent; afterward the kneecap can sag and you may not be able to straighten the knee (AAOS OrthoInfo). Achilles tendon: "
    "the largest tendon in the body, joining the calf muscles to the heel bone; ruptures usually happen about 2 to 6 cm (1 to 2.5 "
    "inches) above the heel, often with a sudden push-off; many people feel a pop and say it felt like being "
    "kicked in the calf (AAOS OrthoInfo; Achilles review, 2020). A sudden pop with weakness after an injury should be checked by "
    "a doctor within days: some tears need surgery soon.",
    ["https://www.orthoinfo.org/en/diseases--conditions/rotator-cuff-tears/",
     "https://www.orthoinfo.org/en/diseases--conditions/hamstring-muscle-injuries/",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC6542878/",
     "https://www.orthoinfo.org/en/diseases--conditions/biceps-tendon-tear-at-the-elbow/",
     "https://www.orthoinfo.org/en/diseases--conditions/quadriceps-tendon-tear/",
     "https://www.orthoinfo.org/en/diseases--conditions/achilles-tendon-rupture/",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC7804867/"],
    ["#tendon", "#achilles", "#injury", "#anatomy", "#gym"], "ambient-3",
    "Anyone who lifts, plays a sport or has torn something (and the TikTok viewers who argued the painful-bones order): "
    "they argue the order in the comments ('Achilles is #1, trust me') and send it to the gym friend who lifts way "
    "too heavy. Each entry teaches the tendon, where it attaches and how it tears, so it still teaches anatomy.",
    "reach", ["fmt-types-20 (Top 5 most painful bones to break: 2.24M TikTok views, 14K Instagram)"],
    "The painful-bones ranking's TikTok audience comes back for the same debate on tendons, and the 61+ s length "
    "earns Creator Rewards; watch-through should hold near fmt-types-20's because the countdown keeps #1 for last.",
    flash_hit="pop", sports=False,
    caption_first="Top 5 most painful tendons to tear (our ranking) 😬",
    caption_second="Part 2 of the most painful bones video: how each tendon tears, from the rotator cuff to #1.",
    youtube_title="Top 5 most painful tendons to tear (our ranking)")


# --- the skin block (fmt-types-27): shared by the frostbite and burn-layers videos ---------------------------------
SKIN_PARTS = ["Epidermis", "Epidermis burn", "Dermis", "Dermis burn", "Fat", "Fat burn", "Muscle", "Muscle burn", "Bone",
              "Bone burn", "Nerve", "Hair", "Hair burn", "Follicle", "Follicle burn", "Gland", "Artery", "Artery burn",
              "Vein", "Vein burn"]
SKIN = {"model": "skin", "parts": SKIN_PARTS, "orient": [30, 0, 22],
        "frame": [[-0.042, -0.03, -0.05], [0.042, 0.03, 0.004]], "focus": {"xyz": [0.0, -0.02, -0.012]}, "zoom": 0.6}
DEAD = [0.07, 0.045, 0.035]  # burnt black (fmt-types-27)
WAXY = [0.84, 0.82, 0.74]  # frozen skin: white to grayish-yellow, waxy (CDC)
PALE = [0.82, 0.76, 0.74]  # frostnip: cold and pale
RED = [0.80, 0.16, 0.12]  # a first-degree burn, or rewarmed skin
DARK_NERVE = [0.25, 0.2, 0.16]


def skin(pin, tint, chart_t=2.2, **kw):
    return {**copy.deepcopy(SKIN), "tint": tint, "pin": {"xyz": pin}, "chart_t": chart_t, **kw}


def tint(parts, to, at):
    return {"parts": parts, "to": to, "at": at}


def blobs(name, kind, spots, grow0, size=1.0):
    """Blisters (or ice crystals) on or in the skin, each swelling in a little after the last."""
    return [{"name": f"{name} {i + 1}", "at": {"xyz": xyz}, "size": [s * size for s in sz], "kind": kind,
             "grow": [grow0 + 0.25 * i, grow0 + 0.25 * i + 0.6]} for i, (xyz, sz) in enumerate(spots)]


BLISTERS = [([-0.006, -0.008, 0.0], [0.0075, 0.006, 0.00375]), ([0.008, 0.003, 0.0], [0.006, 0.0048, 0.003]),
            ([-0.001, 0.013, 0.0], [0.005, 0.004, 0.0025])]  # where fmt-types-27's blisters rose
ICE = [([x, -0.0302, z], [0.0013, 0.0007, 0.0013]) for x, z in
       ((-0.013, -0.0012), (-0.0075, -0.0022), (-0.002, -0.0011), (0.0035, -0.0023), (0.009, -0.0013), (0.014, -0.0021),
        (0.0, -0.0028))]  # ice crystals standing out of the epidermis's cut face (pale blue), in the burn column

# --- fmt-types-97: every degree of frostbite --------------------------------------------------------------------
FROSTNIP = skin([0.0, -0.03, -0.0015], [tint(["Epidermis burn"], PALE, [0.0, 0.8]),
                                        tint(["Epidermis burn"], [0.78, 0.42, 0.36], [1.6, 2.6])])
FIRST_F = skin([0.0, -0.03, -0.0015], [tint(["Epidermis burn"], WAXY, [0.3, 1.2])],
               blobs=blobs("Ice", "disc", ICE, 0.0), chart_t=2.4, flash_window=[0.6, 1.4])
SECOND_F = skin([0.0, -0.03, -0.006], [tint(["Epidermis burn"], WAXY, [-1, 0]),
                                       tint(["Dermis burn"], [0.86, 0.74, 0.72], [0.0, 1.0])],
                blobs=blobs("Blister", "blister", BLISTERS, 0.8), chart_t=2.6, flash_window=[1.0, 1.8])
THIRD_F = skin([0.0, -0.03, -0.008], [tint(["Epidermis burn"], WAXY, [-1, 0]),
                                      tint(["Dermis burn"], WAXY, [0.0, 0.8]),
                                      tint(["Hair burn", "Follicle burn", "Artery burn", "Vein burn"], [0.35, 0.32, 0.3],
                                           [0.2, 1.0]),
                                      tint(["Nerve"], DARK_NERVE, [0.4, 1.2]),
                                      tint(["Epidermis burn"], [0.1, 0.07, 0.06], [2.4, 3.6])],
               blobs=blobs("Blood blister", "cell", BLISTERS, 0.8, 0.8), chart_t=3.0, flash_window=[0.8, 1.6])
FOURTH_F = skin([0.0, -0.03, -0.03], [tint(["Epidermis burn", "Dermis burn"], [0.12, 0.09, 0.08], [0.0, 0.6]),
                                      tint(["Hair burn", "Follicle burn", "Artery burn", "Vein burn", "Nerve"],
                                           [0.15, 0.12, 0.1], [0.2, 0.8]),
                                      tint(["Fat burn"], [0.28, 0.2, 0.1], [0.4, 1.0]),
                                      tint(["Muscle burn"], [0.18, 0.08, 0.06], [0.8, 1.4]),
                                      tint(["Bone burn"], [0.36, 0.32, 0.28], [1.2, 1.8])], chart_t=2.4,
                flash_window=[0.6, 1.4])

FROST = item(
    "fmt-types-97", "frostbite", "Frostnip and every degree of frostbite: 5 cold injuries, by depth",
    "Have you ever had frostnip?",
    "Every degree of frostbite. The deepest one can reach the bone.", "EVERY DEGREE OF FROSTBITE",
    "Frostnip, the warning stage, then the 4 degrees of frostbite: 5 in all.", [
        ty("frostnip", "FROSTNIP", ["Frostnip", "no lasting damage"], "none",
           ["Frostnip. Cold skin turns pale, stings, then goes numb.",
            "Nothing freezes, and it leaves no lasting damage."], FROSTNIP),
        ty("first", "FIRST DEGREE", ["First degree", "top layer freezes"], "none",
           ["First degree. Ice crystals form in the top layer of skin,", "and pull the water out of its cells.",
            "The skin turns white or grayish-yellow, hard and numb."], FIRST_F),
        ty("second", "SECOND DEGREE", ["Second degree", "clear blisters"], "none",
           ["Second degree. The freeze reaches the upper dermis, the layer below.",
            "Within a day or two of warming up, blisters of clear or milky fluid form."], SECOND_F),
        ty("third", "THIRD DEGREE", ["Third degree", "blood blisters"], "none",
           ["Third degree goes all the way through the skin.",
            "Blood-filled blisters form,", "and over days to weeks, the skin hardens into a black crust."], THIRD_F),
        ty("fourth", "FOURTH DEGREE", ["Fourth degree", "fat, muscle, bone"], "none",
           ["Fourth degree. Through the skin, into fat, muscle, and even bone.",
            "That tissue dies and turns black, and it's often lost or has to be removed."], FOURTH_F),
    ], ["first", "second", "third", "fourth"],
    ["Have *you* ever had frostnip?",
     "Numb, white, or waxy skin? Get somewhere warm, and see a doctor.",
     "Warm it in warm water, not hot, and don't rub it.", "No heaters: numb skin burns easily.",
     "Save this for winter, and follow for part 2."],
    "Send this to the friend who skis without gloves 🧤", "FROSTNIP + THE 4 DEGREES",
    "Frostbite is skin and the tissue under it freezing; it most often affects the nose, ears, cheeks, chin, fingers "
    "and toes. Signs: numbness, and skin that turns white or grayish-yellow and feels unusually firm or waxy (CDC). "
    "Frostnip is the mildest cold injury: the skin gets cold, pale or red, stings and goes numb, but the tissue doesn't "
    "freeze, and it recovers fully once warmed (StatPearls; Cleveland Clinic). In frostbite, ice crystals form in the fluid "
    "between the cells and draw water out of them, so the cells dry out and are damaged, and the blood vessels are "
    "injured too (StatPearls). The degrees, by depth: first degree, the epidermis (top layer) freezes: numb, white, "
    "then red and swollen after warming, no blisters; second degree, into the upper dermis: blisters of clear or "
    "milky fluid within 24 to 48 hours of rewarming; third degree, through the full thickness of the skin: blood-filled blisters, and over days to weeks the skin hardens into a black, hard crust (eschar); fourth degree, "
    "through the skin into the fat, muscle, tendon and bone: the tissue dies and is often lost or amputated (StatPearls). Warming "
    "(CDC): get into a warm room; immerse the area in warm, not hot, water (test it with unaffected skin), or warm it with "
    "body heat; don't thaw it if it could freeze again before you reach care (StatPearls); don't rub or "
    "massage it; don't use a heating pad, heat lamp, stove, fireplace or radiator, because numb skin burns easily; "
    "don't walk on frostbitten feet or toes. Frostbite needs medical care; if someone is also shivering hard, confused "
    "or very drowsy (signs of hypothermia), call 911.",
    [     "https://www.cdc.gov/winter-weather/prevention/preventing-frostbite.html",
     "https://www.ncbi.nlm.nih.gov/books/NBK536914/",
     "https://my.clevelandclinic.org/health/diseases/15439-frostbite",
     "https://www.nhs.uk/conditions/frostbite/"],
    ["#frostbite", "#winter", "#skin", "#anatomy", "#firstaid"], "ambient-1",
    "Anyone who lives with real winters, skis, snowboards, hikes or works outside, and the TikTok viewers of the burn "
    "degrees video. They send it to the friend who skis without gloves (help: the warming rules, warm water not hot and "
    "no rubbing, are things people get wrong), and students save the chart: the degrees by skin layer.",
    "study", ["fmt-types-27 (Every degree of burn: 164K TikTok views, 3.2K Instagram)"],
    "The burn video's skin block and its degree-by-depth structure carry over to frostbite, a winter topic in December; "
    "the calm first-aid lines (warm water, no rubbing) drive saves and sends.",
    credit=SKIN_CREDIT, flash_hit="none",
    caption_first="Every degree of frostbite, layer by layer 🥶",
    caption_second="Frostnip, then all 4 degrees of frostbite: how deep each goes, and how to warm it up safely.",
    youtube_title="Every degree of frostbite, layer by layer")


# --- fmt-types-98: what a burn destroys, layer by layer (the burn video's part 2) ---------------------------------
EPI = skin([0.0, -0.03, -0.0015], [tint(["Epidermis burn"], RED, [0.0, 0.8])], lit=["Epidermis", "Epidermis burn"], flash_window=[0.4, 1.2])
NERVE = skin([-0.02, -0.03, -0.012], [tint(["Epidermis burn"], RED, [-1, 0]), tint(["Dermis burn"], [0.82, 0.2, 0.16], [0.0, 1.0])],
             lit=["Nerve"])
VESSELS = skin([-0.02, -0.03, -0.0165], [tint(["Epidermis burn"], RED, [-1, 0]),
                                         tint(["Dermis burn"], [0.78, 0.14, 0.12], [-1, 0])],
               blobs=blobs("Blister", "blister", BLISTERS, 0.6), chart_t=2.4, flash_window=[0.9, 1.7])
THIRD_B = [tint(["Epidermis burn"], DEAD, [0.0, 0.6]), tint(["Dermis burn"], [0.88, 0.84, 0.74], [0.2, 1.0]),
           tint(["Hair burn", "Follicle burn", "Artery burn", "Vein burn"], DEAD, [0.3, 1.0])]
NUMB = skin([0.0, -0.03, -0.012], THIRD_B + [tint(["Nerve"], DARK_NERVE, [0.6, 1.4])], chart_t=2.4,
            flash_window=[0.6, 1.4])
SCAR = skin([-0.034, -0.03, -0.0145], [{**t, "at": [-1, 0]} for t in THIRD_B] + [tint(["Nerve"], DARK_NERVE, [-1, 0])],
            lit=["Hair", "Follicle", "Gland"])
DEEP = skin([0.0, -0.03, -0.024], [tint(["Epidermis burn", "Dermis burn", "Hair burn", "Follicle burn", "Artery burn",
                                         "Vein burn", "Nerve"], DEAD, [0.0, 0.6]),
                                   tint(["Fat burn"], [0.22, 0.12, 0.05], [0.4, 1.0]),
                                   tint(["Muscle burn"], [0.14, 0.05, 0.035], [0.8, 1.4]),
                                   tint(["Bone burn"], [0.32, 0.28, 0.24], [1.2, 1.8])], chart_t=2.4,
           flash_window=[0.8, 1.6])

LAYERS = item(
    "fmt-types-98", "burn_layers", "What a burn destroys, layer by layer: 6 things",
    "Which layer surprised you?",
    "What a burn destroys, layer by layer. The deepest burns can hurt the least.", "WHAT A BURN DESTROYS",
    "Part 2: 6 things, top to bottom.", [
        ty("epidermis", "EPIDERMIS", ["Epidermis", "1st degree, no scar"], "none",
           ["Epidermis. The thin outer layer, your waterproof barrier.",
            "A first-degree burn stops here: it heals in about a week, no scar."], EPI),
        ty("nerves", "NERVE ENDINGS", ["Nerve endings", "2nd: often very painful"], "none",
           ["Nerve endings. They sit in the dermis, the layer below.",
            "A second-degree burn irritates them without killing them,", "so it's often the most painful."], NERVE),
        ty("vessels", "BLOOD VESSELS", ["Blood vessels", "leak: blisters"], "none",
           ["Blood vessels. Heat makes their walls leak fluid,",
            "and the fluid pools under the top layer, lifting it into a blister."], VESSELS),
        ty("numb", "WHY IT HURTS LESS", ["3rd degree", "nerves gone: numb"], "none",
           ["Why a deep burn can hurt less:", "a third-degree burn destroys the nerve endings.",
            "The skin may look white or leathery, and feel numb."], NUMB),
        ty("scar", "WHY IT SCARS", ["Why it scars", "scar fills the gap"], "none",
           ["Why does it scar? Follicles and sweat glands hold the cells that regrow skin.",
            "Burn them away, and skin can only creep in from the edges,", "while scar tissue fills the gap."], SCAR),
        ty("deep", "MUSCLE AND BONE", ["4th degree", "muscle, bone"], "none",
           ["Muscle and bone. A fourth-degree burn goes through the skin and fat,", "into muscle, even bone."], DEEP),
    ], ["epidermis", "vessels", "numb", "deep"],
    ["Burned? Cool it under cool running water for 20 minutes.",
     "Bigger than your hand, or white or charred? Go to the ER.",
     "Save this for your exam, and follow for part 3."],
    "Send this to the friend who still puts butter on burns 🔥", "WHAT A BURN DESTROYS",
    "Skin has two layers: the epidermis, the thin outer barrier, and the dermis below it, which holds the nerve "
    "endings, blood vessels, hair follicles and sweat glands; under it lies fat (subcutaneous tissue), then muscle. A "
    "first-degree (superficial) burn involves only the epidermis: red and painful, no blisters, it heals in about a "
    "week without a scar. A second-degree (partial-thickness) burn reaches into the dermis: damaged vessels leak "
    "fluid, which collects under the epidermis as blisters, and with the nerve endings irritated but alive, superficial "
    "second-degree burns are often the most painful. Partial-thickness burns heal from the skin cells that line the "
    "hair follicles and sweat glands deeper in the dermis. A third-degree (full-thickness) burn destroys the whole "
    "dermis, including its nerve endings, so the skin may look white, leathery or charred and feel numb. With the "
    "follicles and glands gone, skin can only grow in from the edges while scar tissue fills the wound; all but small ones usually "
    "need skin grafts. Full-thickness burns can reach the fat; a fourth-degree burn goes through the skin and fat into muscle, tendon "
    "or bone (StatPearls; MSD Manual; Cleveland Clinic). First aid (NHS): cool the burn under cool or lukewarm running water for 20 "
    "minutes; no ice, creams or butter. Go to A&E / the ER for a burn bigger than the injured person's hand, any burn "
    "that makes the skin white or charred, a chemical or electrical burn, or blistering burns on the face, hands, "
    "arms, feet, legs or genitals.",
    ["https://www.ncbi.nlm.nih.gov/books/NBK539773/",
     "https://www.ncbi.nlm.nih.gov/books/NBK430795/",
     "https://my.clevelandclinic.org/health/diseases/12063-burns",
     "https://www.msdmanuals.com/professional/injuries-poisoning/burns/burns",
     "https://www.nhs.uk/conditions/burns-and-scalds/"],
    ["#burns", "#skin", "#anatomy", "#firstaid", "#nursingstudent"], "ambient-4",
    "Students learning the skin layers and burn depths (A&P, nursing, EMT, pre-med) and everyone who saw the burn "
    "degrees video on TikTok. They send it to the friend who still puts butter on burns, and save the chart (each "
    "skin structure and the burn depth that destroys it) for the integumentary exam.",
    "study", ["fmt-types-27 (Every degree of burn: 164K TikTok views, 3.2K Instagram)"],
    "A part 2 that answers the burn video's surprise (why a deeper burn can hurt less) keeps its TikTok audience and "
    "turns it into saves: one skin structure per beat, then the payoff.",
    credit=SKIN_CREDIT, flash_hit="none",
    caption_first="What a burn destroys, layer by layer 🔥",
    caption_second="Part 2 of the burn video: why a deep burn can hurt less, and why it scars.",
    youtube_title="What a burn destroys, layer by layer")


# --- fmt-types-99: every way you can hurt your knee, part 3 (model "knee") ------------------------------------------
ACL_P, PCL_P = "Anterior cruciate ligament.r", "Posterior cruciate ligament.r"
HYPER = old("hurt_knee", "acl")  # side view: a hit to the front, the shin goes back past straight, the ACL gives way
HYPER.update({"orient": [0, 0, -80], "lit": [ACL_P, PCL_P], "hurt": [ACL_P], "ghost": ["Femur.r"],
              "pin": pt(ACL_P, [0.5, 0.3, 0.6]), "chart_t": 1.0, "zoom": 0.6, "focus": KJ})
HYPER["moves"][0]["keys"] = [[0, 0, 0, 0], [0.12, 0, 0, 0], [0.35, -14, 0, 0, 0, 0.004, 0], [1.5, -14, 0, 0, 0, 0.004, 0],
                             [2.5, -6, 0, 0, 0, 0.002, 0]]
HYPER["arrows"] = [{"name": "hit", "to": pt("Tibia.r", [0.5, 0.0, 0.95]), "dir": [0, 1, 0], "len": 0.07, "r": 0.0055,
                    "at": [0.12]}]
HYPER["tears"][0]["delay"] = 0.35

PLATEAU = {"model": "knee", "parts": KNEE_BONES + ["Medial meniscus.r", "Lateral meniscus.r"],
           "smooth": ["Medial meniscus.r", "Lateral meniscus.r"], "orient": [0, 0, 0], "frame": KNEE_FRAME,
           "arrows": [{"name": "hit", "to": pt("Tibia.r", [0.0, 0.5, 0.97]), "dir": [1, 0, 0], "len": 0.075,
                       "r": 0.0055, "at": [0.1]}],
           "moves": [{"parts": ["Femur.r", "Patella.r"], "pivot": KJ,  # the thigh bone is driven down into the shin
                      "keys": [[0, 0, 0, 0], [0.1, 0, 0, 0], [0.22, 0, 0, 0, 0, 0, -0.004], [0.5, 0, 0, 0]]}],
           "tears": [{"part": "Tibia.r", "at": {"xyz": [-0.1, 0.03, 0.415]}, "normal": [1, 0, -0.45], "jagged": 0.0018,
                      "seed": 5, "gap": 0.003, "delay": 0.2, "chips": 16}],
           "lit": ["Tibia.r"], "hurt": ["Tibia.r"], "pin": pt("Tibia.r", [0.1, 0.3, 0.95]), "zoom": 0.5, "chart_t": 1.0}

DISLOC = old("hurt_knee", "acl")  # the whole shin shoved back off the thigh bone: both cruciates tear
DISLOC.update({"orient": [0, 0, -80], "lit": [ACL_P, PCL_P], "hurt": [ACL_P, PCL_P, "Popliteal artery"],
               "ghost": ["Femur.r"], "pin": pt("Tibia.r", [0.5, 0.0, 0.9]), "chart_t": 1.2, "pulse": 1.2,
               "zoom": 0.65, "focus": KJ})
DISLOC["moves"][0]["keys"] = [[0, 0, 0, 0], [0.1, 0, 0, 0], [0.35, 4, 0, 0, 0, 0.018, -0.004], [2.4, 4, 0, 0, 0, 0.018, -0.004]]
DISLOC["tears"] = [{"part": ACL_P, "at": pt(ACL_P, [0.5, 0.5, 0.5]), "normal": [0, -0.6, -0.8], "groups": [1, 0],
                    "gap": 0.004, "delay": 0.25},
                   {"part": PCL_P, "at": pt(PCL_P, [0.5, 0.5, 0.5]), "normal": [0, 0.35, -0.94], "groups": [1, 0],
                    "gap": 0.004, "delay": 0.3}]
DISLOC["bands"] = [{"name": "Popliteal artery", "from": {"xyz": [-0.085, 0.066, 0.54]}, "to": {"xyz": [-0.085, 0.062, 0.36]},
                    "width": 0.008, "thick": 0.008, "kind": "artery"}]
DISLOC["arrows"] = [{"name": "hit", "to": pt("Tibia.r", [0.5, 0.0, 0.95]), "dir": [0, 1, 0], "len": 0.08, "r": 0.006,
                     "at": [0.1]}]

OA = {"model": "knee", "parts": KNEE_BONES, "orient": [0, 0, 0], "frame": KNEE_FRAME,  # no menisci: the gap shows
      "moves": [{"parts": ["Tibia.r", "Fibula.r"], "pivot": KJ,
                 "keys": [[0, 0, 0, 0], [0.3, 0, 0, 0], [1.4, 0, 0, 0, 0, 0, 0.004]]}],  # the gap closes as cartilage wears
      "blobs": [{"name": f"Spur {i + 1}", "at": at, "size": [0.0045, 0.005, 0.005], "kind": "spur",
                 "grow": [1.2 + 0.3 * i, 2.0 + 0.3 * i]}
                for i, at in enumerate([pt("Tibia.r", [0.0, 0.5, 0.97]), pt("Tibia.r", [1.0, 0.5, 0.97]),
                                        pt("Femur.r", [0.0, 0.5, 0.04]), pt("Femur.r", [1.0, 0.5, 0.04])])],
      "hurt": ["Spur 1", "Spur 2", "Spur 3", "Spur 4"], "pulse": 1.2,
      "pin": pt("Tibia.r", [1.0, 0.5, 0.97]), "zoom": 0.55, "chart_t": 3.0}

BAKER = {"model": "knee", "parts": KNEE_BONES + ["Medial meniscus.r", "Lateral meniscus.r"],
         "smooth": ["Medial meniscus.r", "Lateral meniscus.r"], "orient": [0, 0, 160], "frame": KNEE_FRAME,
         "blobs": [{"name": "Cyst", "at": {"xyz": [-0.07, 0.072, 0.44]}, "size": [0.013, 0.011, 0.02], "kind": "disc",
                    "grow": [0.2, 2.0]}],
         "hurt": ["Cyst"], "pulse": 1.2, "pin": {"xyz": [-0.07, 0.083, 0.44]}, "zoom": 0.5, "chart_t": 2.4}

KNEE3 = item(
    "fmt-types-99", "hurt_knee_3", "Every way you can hurt your knee, part 3: 5 more",
    "Which one have you had?",
    "Every way you can hurt your knee, part three. One is always an emergency.",
    "EVERY WAY YOU CAN HURT YOUR KNEE, PART 3", "Here are 5 more, and how each one happens.", [
        ty("hyper", "HYPEREXTENSION", ["Hyperextension", "bends backward"], "pop",
           ["Hyperextension. A hit to the front of a straight knee", "can push the knee backward, the wrong way.",
            f"That can {TEAR} the ACL or PCL, the ligaments crossing inside it."], HYPER),
        ty("plateau", "TIBIAL PLATEAU", ["Tibial plateau", "top of the shin"], "snap",
           ["Tibial plateau fracture. The flat top of your shin bone cracks.",
            "A bad fall, or a car bumper to the side of the knee,", "drives the thigh bone down into it."], PLATEAU),
        ty("dislocation", "DISLOCATED KNEE", ["Dislocated knee", "an emergency"], "thud",
           ["[Dislocated](dˈɪsloʊkˌeɪɾᵻd) knee: the shin bone is knocked off the thigh bone.",
            f"Usually several ligaments {TEAR},", "and the artery behind the knee can be damaged.",
            "It's an emergency."], DISLOC),
        ty("arthritis", "OSTEOARTHRITIS", ["Osteoarthritis", "cartilage wears"], "none",
           ["Osteoarthritis. Over years, the smooth cartilage on the bone ends wears thin.",
            "Bone can end up rubbing on bone, and bony spurs grow."], OA),
        ty("baker", "BAKER'S CYST", ["Baker's cyst", "bulge behind knee"], "none",
           [f"Baker's cyst. Arthritis or a [meniscus](mənˈɪskəs) {TEAR}", "can make your knee build up extra fluid.",
            "It bulges into a pocket at the back of the knee."], BAKER),
    ], ["plateau", "dislocation", "hyper", "arthritis"],
    ["Which one have *you* had?",
     "A knee knocked out of shape, or a cold, pale foot after an injury? Call 911.",
     "Save this, and follow for part 4."],
    "Send this to the friend who's always icing a knee 🦵", "MORE WAYS TO HURT YOUR KNEE",
    "Hyperextension: the knee is forced to straighten past its normal range and bend backward, from a blow to the front "
    "of the knee or an awkward landing on a straight leg; it can sprain or tear the ACL and PCL, the two cruciate "
    "ligaments that cross inside the knee (Cleveland Clinic; AAOS OrthoInfo). Tibial plateau fracture: a break in the "
    "flat top of the shinbone (tibia), where it meets the thighbone (femur); from high-energy injuries such as a fall "
    "from a height or a car crash, including the 'bumper fracture' when a car bumper strikes the side of the knee and "
    "drives the femur into the tibia, or from a simple fall in older people with weak bones (AAOS OrthoInfo; "
    "Tibial Plateau Fractures in Elderly Patients, 2016). Knee dislocation: the tibia is displaced from the femur (different from a dislocated kneecap); "
    "usually several ligaments tear, and the popliteal artery behind the knee can be injured, so it is a "
    "limb-threatening emergency, even if the knee slips back into place (StatPearls; MSD Manual). Osteoarthritis: the smooth articular cartilage covering the ends of the "
    "bones gradually wears away, the joint space narrows, bone can rub on bone, and bone spurs (osteophytes) form (AAOS "
    "OrthoInfo). Baker's cyst (popliteal cyst): a fluid-filled swelling at the back of the knee, usually from a knee "
    "problem such as arthritis or a torn meniscus that makes the joint produce extra fluid, which collects in a sac "
    "behind the knee (NHS; Cleveland Clinic; MedlinePlus); a cyst that bursts can look like a blood clot, so sudden "
    "calf pain or swelling needs prompt care. After a knee injury, a deformed or very loose knee, or a foot that is cold, pale or numb, "
    "needs emergency care: call 911.",
    ["https://my.clevelandclinic.org/health/diseases/22481-hyperextended-knee",
     "https://www.orthoinfo.org/en/diseases--conditions/fractures-of-the-proximal-tibia-shinbone/",
     "https://pmc.ncbi.nlm.nih.gov/articles/PMC4976737/",
     "https://www.msdmanuals.com/professional/injuries-poisoning/dislocations/knee-tibiofemoral-dislocations",
     "https://www.orthoinfo.org/en/diseases--conditions/arthritis-of-the-knee/",
     "https://www.nhs.uk/conditions/bakers-cyst/",
     "https://my.clevelandclinic.org/health/diseases/15183-bakers-cyst"],
    ["#kneeinjury", "#knee", "#anatomy", "#injury", "#physicaltherapy"], "ambient-2",
    "Anyone with knees that hurt, crack or once gave way, athletes and the TikTok viewers of the knee part 2 video "
    "(41K). They comment which one they've had, and send it to the friend whose knees crack on the stairs. Each entry "
    "names the structure and how it gets hurt.",
    "reach", ["fmt-types-39 (Every way you can hurt your knee, part 2: 41K TikTok views)",
              "fmt-types-17 (Every way you can hurt your knee: 138K Instagram)"],
    "The knee series' TikTok audience follows it to a part 3 when it runs past a minute and opens on an injury "
    "happening; the emergency (a dislocated knee) gives a reason to stay.",
    flash_hit="snap", sports=False,
    caption_first="Every way you can hurt your knee, part 3 🦵",
    caption_second="5 knee problems we haven't covered yet, and how each one happens.",
    youtube_title="Every way you can hurt your knee, part 3")

ITEMS = [TENDONS, FROST, LAYERS, KNEE3]

if __name__ == "__main__":
    for file, q in ITEMS:
        (BANK / f"{file}.json").write_text(json.dumps([q], indent=1, ensure_ascii=False) + "\n")
        print(f"banks/types/{file}.json: {q['id']} {q['title']}")
