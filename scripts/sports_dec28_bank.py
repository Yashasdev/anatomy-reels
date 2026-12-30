"""Writes fmt-types-153 (Guess the sport from the injury, round 5), 154 (Top 5 sports hardest on your ankles) and 155
(Top 5 sports hardest on your elbows) into banks/types/ for Instagram's 20:00 sports slot on Dec 28-30, 2026.

    python scripts/sports_dec28_bank.py

153 is the format of fmt-types-111/139-141 with five new sports and injuries (climber's finger, cyclist's palsy, rower's
rib stress fracture, jersey finger, surfer's ear). 154 is ranked by a published rate (NCAA ankle injuries per 10,000
athlete-exposures, Wiersma et al. 2018, Injury Epidemiology 5:33, open on PMC6119677), and each sport shows the ankle
structure it hurts and how. 155 is ranked by how bad the sport's classic elbow injury can be (our judgment, said in the
video, the way fmt-types-142/143 do it). The sport is only the hook: every item teaches the structure, where it is
and the mechanism. Shots reuse what rendered before; new ones are named at their definition.
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp_guess_bank import guess  # noqa: E402
from sequels_dec19_bank import N, clue_answer, guess_item, ranking, shot  # noqa: E402
from value_b_bank import compact  # noqa: E402
from writer_bank import BANK, TEAR, TEARS, old, pt, ty  # noqa: E402

SPORTS_HASHTAGS = ["#anatomy", "#sportsmedicine", "#physicaltherapy", "#athletictraining", "#anatomyandphysiology"]


def old_at(file, idx, name):
    q = json.loads((BANK / f"{file}.json").read_text())[idx]
    return copy.deepcopy(next(t["show"] for t in q["types"] if t["name"] == name))


# ====================================================================== fmt-types-153: round 5
# 1. climber's finger: the A2 pulley tears (fmt-types-14's climbing shot)
CLIMB = old_at("sports", 0, "climb")
CLIMB = clue_answer(CLIMB, "A2 PULLEY\nstrap at the finger base", "CRIMPING A\nTINY EDGE", pt("Proximal phalanx of third finger of hand.r", [0.5, 0.0, 0.7]))
# 2. cyclist's palsy: the ulnar nerve pressed at the heel of the hand (fmt-types-106's nerve chain, framed at the wrist)
WRIST = old("funny_bone_nerve", "funny")
for _k in ("flares", "cam", "sounds", "flash_window", "organ"):
    WRIST.pop(_k, None)
WRIST.update({"lit": [f"Ulnar nerve {i}" for i in (7, 8, 9)], "hurt": ["Ulnar nerve 9"], "pulse": 1.2,
              "pin": {"xyz": [-0.2365, -0.066, 0.757]}, "focus": {"xyz": [-0.2365, -0.066, 0.757]}, "zoom": 0.3,
              "chart_t": 1.0})
WRIST = clue_answer(WRIST, "ULNAR NERVE\nat the wrist", "LEANING ON\nTHE HANDLEBARS", {"xyz": [-0.2365, -0.066, 0.757]})
# 3. rower's rib: a stress fracture on the side of a rib (new: a hairline break drawn on the seventh rib)
ROW = {"model": "chest", "orient": [0, 0, 80], "lit": ["Seventh rib.r"], "hurt": ["Seventh rib.r"],
       "tears": [{"part": "Seventh rib.r", "at": {"part": "Seventh rib.r", "at": [0.5, 0.5, 0.5]}, "normal": [0, 1, 0],
                  "jagged": 0.0008, "seed": 5, "gap": 0.004, "delay": 0.1, "chips": 12}],
       "pin": {"part": "Seventh rib.r", "at": [0.5, 0.5, 0.5]}, "focus": {"part": "Seventh rib.r", "at": [0.5, 0.5, 0.5]},
       "zoom": 0.6, "chart_t": 1.0}
ROW = clue_answer(ROW, "RIB\nstress crack", "STROKE AFTER STROKE", pt("Seventh rib.r", [0.5, 0.5, 0.5]))
# 4. jersey finger: the tendon that bends the fingertip tears off the bone (a band from the tip to the middle bone)
JERSEY = old("hurt_hand", "mallet")
for k in ("tears", "moves", "bands", "pin", "focus"):
    JERSEY.pop(k, None)
FDP = "Finger bending tendon"
JERSEY.update({"orient": [15, -25, 165], "lit": ["Distal phalanx of fourth finger of hand.r"], "hurt": [FDP], "pulse": 1.2,
               "moves": [{"parts": ["Distal phalanx of fourth finger of hand.r"], "pivot": pt("Distal phalanx of fourth finger of hand.r", [0.5, 0.5, 0.5], snap=False),
                          "keys": [[0, 0, 0, 0, 0, 0, 0]]}],
               "bands": [{"name": FDP, "from": pt("Distal phalanx of fourth finger of hand.r", [0.5, 0.5, 0.5], group=1),
                          "to": pt("Middle phalanx of fourth finger of hand.r", [0.5, 0.5, 0.5]), "width": 0.005,
                          "thick": 0.003}],
               "tears": [{"part": FDP, "at": {"part": FDP, "at": [0.3, 0.5, 0.5]}, "normal": [0, 0, 1], "groups": [0, 1],
                          "gap": 0.006, "delay": 0.15}],
               "pin": {"part": "Distal phalanx of fourth finger of hand.r", "at": [0.5, 0.5, 0.5]},
               "focus": {"part": "Middle phalanx of fourth finger of hand.r", "at": [0.5, 0.5, 0.5]}, "zoom": 0.4,
               "chart_t": 1.0})
JERSEY = clue_answer(JERSEY, "FINGERTIP TENDON\nthe one that bends it", "A GRABBED JERSEY",
                     pt("Distal phalanx of fourth finger of hand.r", [0.5, 0.5, 0.5]))
# 5. surfer's ear: bony bumps grow in the ear canal (new: two small blobs on the temporal bone, side view)
EAR = old("skull_bones", "temporal")
EAR.pop("lit", None)
EAR.update({"lit": ["Temporal bone.r"], "hurt": ["Bone bumps"], "pulse": 1.2,
            "blobs": [{"name": "Bone bumps", "at": {"part": "Temporal bone.r", "at": [0.0, 0.45, 0.4], "group": 0},
                       "size": [0.008, 0.008, 0.008], "kind": "disc", "grow": [0.2, 1.2]}],
            "pin": {"part": "Temporal bone.r", "at": [0.0, 0.45, 0.4]}, "focus": {"part": "Temporal bone.r", "at": [0.0, 0.45, 0.4]},
            "zoom": 0.5, "chart_t": 1.0})
EAR = clue_answer(EAR, "EAR CANAL BONE\nbumps narrowing the opening", "COLD WATER\nAND WIND", pt("Temporal bone.r", [0.0, 0.45, 0.4]))

SEND153 = "Send this to the teammate who got all five 🏆"
R5 = [
    guess("climb", "FINGER PULLEY", "ROCK CLIMBING", ["Climber's finger", "A2 pulley tear"], "pop",
          ["Finger pulley, torn at the base of the finger.",
           "Which sport?",
           "Rock climbing. Crimping a tiny edge",
           f"can {TEAR} the A2 pulley, the band holding your tendon to the bone."], CLIMB),
    guess("cycle", "WRIST NERVE", "CYCLING", ["Handlebar palsy", "ulnar nerve, wrist"], "none",
          ["Wrist nerve, squeezed until the little finger tingles.",
           "Which sport?",
           "Cycling. Long rides leaning on the handlebars",
           "can press the ulnar nerve at the base of your palm."], WRIST),
    guess("row", "RIB CRACK", "ROWING", ["Rib stress crack", "overuse"], "snap",
          ["Rib crack, from repeated strain.",
           "Which sport?",
           "Rowing. Stroke after stroke, hard pulls",
           "can slowly crack a rib."], ROW),
    guess("jersey", "FINGER TENDON", "RUGBY", ["Jersey finger", "bending tendon torn"], "pop",
          ["Finger tendon, torn off the bone: the fingertip won't bend.",
           "Which sport?",
           "Rugby and football. It's called jersey finger: a player grabs a jersey,",
           f"the finger is pulled straight, and the tendon that bends the tip {TEARS}."], JERSEY),
    guess("surf", "EAR CANAL BONE", "SURFING", ["Surfer's ear", "ear canal bumps"], "thud",
          ["Ear canal bone, with new bumps narrowing the opening.",
           "Which sport?",
           "Surfing. It's called surfer's ear: repeated cold water and [wind](wˈɪnd)",
           "can grow bone bumps in the ear canal."], EAR),
]
ROUND5 = ("guess_sport_5", guess_item(
    "fmt-types-153", 5, "five", R5, ["climb", "cycle", "row", "jersey"],
    "Climber's finger: a tear of a finger pulley, most often the A2 pulley, the band of tissue that holds the flexor "
    "tendons against the finger bone, from crimping small edges. Handlebar neuropathy (cyclist's palsy): compression of the ulnar nerve at the "
    "wrist and base of the palm (Guyon's canal) from pressure on the handlebars, causing tingling or numbness of the little "
    "and ring finger side. Rib stress fracture: a stress fracture of a rib, most often along the side of the rib cage, from repeated forceful "
    "rowing strokes. Jersey finger: the flexor digitorum profundus tendon tears off the fingertip bone when a flexed finger "
    "is forced straight, as when grabbing a jersey; the ring finger is most often hurt and the tip can no longer bend. "
    "Surfer's ear: exostoses, bony growths in the ear canal, from repeated exposure to cold water and wind over time.",
    ["https://www.ncbi.nlm.nih.gov/books/NBK541130/", "https://www.orthoinfo.org/en/diseases--conditions/jersey-finger/",
     "https://www.ncbi.nlm.nih.gov/books/NBK544254/", "https://www.ncbi.nlm.nih.gov/books/NBK430847/"],
    SEND153, "lofi-3",
    "Guess the sport from the injury, round 5: 5 more, each shown on the 3D body. Comment your score 🏆",
    "Athletes, coaches and A&P, PT and athletic-training students: round 5 of the guessing game that did best on "
    "Dec 19 (fmt-types-111, rounds 2-4 follow). Viewers type their guess and their score; each reveal teaches the "
    "structure and how it gets hurt. They send it to the teammate who got all five, and the closing chart is a "
    "screenshot of all five.", SPORTS_HASHTAGS))
ROUND5[1]["sports"] = True

# ====================================================================== fmt-types-154: ankles
ANKLE_COMPARE = ["fmt-types-54 (Top 5 sports hardest on your shoulders)", "fmt-types-142 / 143 (the rankings with a stated basis)"]
ANKLE = [
    ty("volley", "#5 VOLLEYBALL", ["#5 Volleyball", "8.1 per 10,000"], "snap",
       [f"{N[5]}, volleyball. Women's teams: about 8 per 10,000.",
        "Land on an opponent's foot, and your foot can roll inward.",
        "A chip can pull off the base of the fifth metatarsal, a foot bone."], old("ankle", "fifth")),
    ty("lax", "#4 LACROSSE", ["#4 Lacrosse", "8.3 per 10,000"], "thud",
       [f"{N[4]}, lacrosse. Women's teams: about 8 per 10,000.",
        "Ankle sprains are common in sports with sharp cuts.",
        "The [peroneal](pɛɹoʊnˈiəl) tendons run behind the outer ankle bone and steady it."], old("ankle", "peroneal")),
    ty("football", "#3 FOOTBALL", ["#3 Football", "12.4 per 10,000"], "pop",
       [f"{N[3]}, football. About 12 per 10,000.",
        "A tackle that twists your foot outward",
        "can injure the ligaments between your two shin bones: a high ankle sprain."], old("ankle", "high")),
    ty("soccer", "#2 SOCCER", ["#2 Soccer", "13.9 per 10,000"], "thud",
       [f"{N[2]}, soccer. Women's teams: about 14 per 10,000.",
        "Roll your ankle inward, as when landing on a player,",
        "and the outside ligaments can stretch.",
        "That includes the CFL: heel bone to outer shin bone."], old("ankle_sprains", "cfl")),
    ty("basket", "#1 BASKETBALL", ["#1 Basketball", "16.2 per 10,000"], "pop",
       [f"{N[1]}, basketball. Men's teams: about 16 per 10,000.",
        "Contact with another player causes about half of these injuries,",
        "often as they land from a rebound.",
        f"The [ATFL](ˈeɪ tˈi ˈɛf ˈɛl), a ligament on the outside of your ankle, can {TEAR}."], old("ankle", "rolled")),
]
ANKLES = ("top_ankles", ranking(
    "fmt-types-154", "Top 5 sports hardest on your ankles (our ranking)", "dangerous sports for your ankles",
    "SPORTS HARDEST ON YOUR ANKLES", "SPORTS HARDEST ON YOUR ANKLES", ANKLE, ["volley", "lax", "football", "soccer"],
    "Here's our ranking, from 5 to 1, by each sport's top college ankle injury rate.",
    ["Send this to the friend who keeps rolling their ankle."],
    "Send this to the friend who keeps rolling their ankle 🦶",
    "PLACEHOLDER", [], ["#ankle", "#sportsinjury", "#anatomy", "#sportsmedicine", "#basketball"],
    "Athletes and ex-athletes in five college sports (basketball, soccer, football, lacrosse, volleyball) plus anyone who "
    "has rolled an ankle: each sees their own sport and argues the order in the comments. They send it to the friend who "
    "keeps rolling their ankle. Each entry names the sport's rate, the ankle structure that gets hurt and how.",
    ANKLE_COMPARE,
    "Five sports ranked by college ankle injury rates (12 sports in one NCAA study), with the ankle structure each one hurts and how."))
ANKLES[1]["hook"] = "Top 5 sports hardest on your ankles. Our [#1](nˈʌmbɚ wˈʌn) might surprise you."
ANKLES[1]["sports"] = True
ANKLES[1]["speed"] = 1.15
ANKLES[1]["why"] = (
    "Our ranking basis, said in the video: ankle injuries per 10,000 college athlete-exposures (games and practices), NCAA "
    "Injury Surveillance Program, 2009-10 to 2013-14 (Wiersma et al., Injury Epidemiology 2018, Table 2), each sport shown at "
    "its highest team rate: men's basketball 16.2, women's soccer 13.9, football 12.4, women's lacrosse 8.3, women's "
    "volleyball 8.1. Only 12 sports are in that table, ranks 2 to 4 are close, and high school and non-college play can differ. "
    "Basketball: lateral ligament complex injuries were about 80% of ankle injuries in NCAA basketball; the ATFL is on the "
    "outside of the ankle and a rolled ankle (inversion) strains it; contact with another player caused 50.4% (women) and 57.6% (men) of those injuries. Soccer: an inward roll can stretch the ligaments on the outside; the CFL joins the heel bone to the fibula. Football: a high ankle sprain is a tear of the ligaments between the tibia "
    "and fibula (syndesmosis). Each sport is shown at its highest team rate (men's soccer 13.0 and women's basketball 12.2 are the same sports' other teams). Lacrosse: ankle sprains are common in sports with sharp cuts. Volleyball: landing on an opponent's foot can roll the ankle.")
ANKLES[1]["sources"] = [
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC6119677", "https://pmc.ncbi.nlm.nih.gov/articles/PMC6240983",
    "https://www.orthoinfo.org/en/diseases--conditions/sprained-ankle/"]

# ====================================================================== fmt-types-155: elbows
ELBOWDIS = old_at("top_dislocations", 0, "elbow")
ELBOW5 = [
    ty("tennis", "#5 TENNIS", ["#5 Tennis", "tendon, outer elbow"], "pop",
       [f"{N[5]}, tennis. Swing again and again,",
        "and the outer elbow tendon gets overworked.",
        "It's called tennis elbow, and it usually gets better without surgery."], old("hurt_elbow", "tennis")),
    ty("baseball", "#4 BASEBALL", ["#4 Baseball", "UCL, inner elbow"], "pop",
       [f"{N[4]}, baseball. Throw hard again and again,",
        f"and the ligament on the inside of your elbow, the UCL, can {TEAR}.",
        f"Many complete {TEARS} are fixed with a surgery called Tommy John."], old("hurt_elbow", "ucl")),
    ty("lifting", "#3 WEIGHTLIFTING", ["#3 Weightlifting", "biceps tendon"], "snap",
       [f"{N[3]}, weightlifting. A heavy load forces your bent elbow straight,",
        f"and the biceps tendon can {TEAR} off your forearm bone.",
        "Your biceps bunches up toward your shoulder."], old_at("top_tendons", 0, "biceps")),
    ty("skate", "#2 SKATEBOARDING", ["#2 Skateboard", "radial head"], "snap",
       [f"{N[2]}, skateboarding. A fall onto your hand",
        "drives the force up your forearm to the elbow.",
        "The top of the radius, the radial head, can break."], old("hurt_elbow", "radial")),
    ty("football", "#1 FOOTBALL", ["#1 Football", "dislocated elbow"], "thud",
       [f"{N[1]}, football. A fall onto your hand",
        "can force the forearm bones out of place.",
        "Nerves and blood vessels run right past it,",
        "and severe cases can hurt them."], ELBOWDIS),
]
ELBOWS = ("top_elbows", ranking(
    "fmt-types-155", "Top 5 sports hardest on your elbows (our ranking)", "dangerous sports for your elbows",
    "SPORTS HARDEST ON YOUR ELBOWS", "SPORTS HARDEST ON YOUR ELBOWS", ELBOW5, ["tennis", "baseball", "lifting", "skate"],
    "Here's our ranking, from 5 to 1, by how bad the worst case can be.",
    ["Send this to the friend whose elbow always aches."],
    "Send this to the friend whose elbow always aches 💪",
    "PLACEHOLDER", [], ["#elbow", "#sportsinjury", "#anatomy", "#sportsmedicine", "#orthopedics"],
    "Athletes in five elbow-heavy sports (tennis, baseball, weightlifting, skateboarding, football) plus anyone whose elbow "
    "hurts: each sees their own sport and argues the order in the comments. They send it to the friend whose elbow always "
    "aches. Each entry names the structure, where it is and how the sport hurts it.",
    ANKLE_COMPARE, "Five sports ranked by how bad their classic elbow injury can be, with the structure and how it gets hurt."))
ELBOWS[1]["hook"] = "Top 5 sports hardest on your elbows. Our [#1](nˈʌmbɚ wˈʌn) might surprise you."
ELBOWS[1]["sports"] = True
ELBOWS[1]["why"] = (
    "Our ranking basis, said in the video: how bad a sport's classic elbow injury can be (our judgment, not how often it "
    "happens; every fact is sourced). Tennis elbow: overuse of the tendon on the outside of the elbow, lateral "
    "epicondylitis; most people improve without surgery. Baseball: repeated throwing can tear the ulnar collateral ligament "
    "(UCL) on the inside of the elbow, often fixed with UCL reconstruction (Tommy John surgery). Weightlifting: a heavy load "
    "forcing a bent elbow straight can tear the distal biceps tendon off the radius. Skateboarding: a fall onto the hand "
    "can break the radial head. Football: a fall onto the hand can dislocate the elbow, and nerves and "
    "blood vessels run next to the joint.")
ELBOWS[1]["sources"] = [
    "https://www.orthoinfo.org/en/diseases--conditions/tennis-elbow-lateral-epicondylitis/",
    "https://www.orthoinfo.org/en/diseases--conditions/ulnar-collateral-ligament-injuries/",
    "https://www.orthoinfo.org/en/diseases--conditions/distal-biceps-tendon-tears/",
    "https://www.orthoinfo.org/en/diseases--conditions/radial-head-fractures-of-the-elbow/",
    "https://www.orthoinfo.org/en/diseases--conditions/elbow-dislocation/"]

for _f, _q in (ANKLES, ELBOWS):
    _q["question"] = "What would you put at number one?"

# ====================================================================== fmt-types-155: the Dec 30 fix (Main's review)
# 154, built the same way, got 1,164 views in 16 h against 572K for the knees ranking (fmt-types-55): the opening lost
# people (a thin whole arm under the title, the sport tags behind it, #5 at 8.4 s). 155 now opens like the knees video:
# the full title over sharp close-ups of the elbow from frame 0, the ranking basis said in the hook (no intro line), #5
# by about 6 s. And the picture does what the voice says: #3 starts bent and is forced straight on screen, #2 lights
# only the radial head (the radius breaks just below it), #5 and #1 start close on the elbow, #1's bones slip back out
# of the joint where you can see it, above the subtitle. Facts, order, the other lines, the send line and the caption
# are unchanged; "can" added to "Your biceps bunches up" (OrthoInfo: it "often" pulls back toward the shoulder).
# White bones, red only on the named part: no yellow "lit", no see-through muscles. Times in the moves are seconds
# after each type's event (0.45 s into its shot), from the voice's line times (the narration is Kokoro, the same every run).
E155 = ELBOWS[1]
E155["hook"] = ("Top 5 sports hardest on your elbows. Our [#1](nˈʌmbɚ wˈʌn) might surprise you. "
                "Ranked by how bad it can get.")
E155["hook_title"] = "TOP 5 SPORTS HARDEST ON YOUR ELBOWS"
E155["skip_intro"] = True  # the basis is the hook's last sentence; the caption keeps the full version
E155.pop("intro", None)
E155["hook_marks"] = False  # no sport names in the montage: nothing behind or touching the title
E155["hook_cuts"] = True  # straight cuts on whole frames, so frame 0 and every cut are sharp
_by = {t["name"]: t for t in ELBOW5}
for _t in ELBOW5:
    _t["show"].pop("lit", None)
_by["lifting"]["lines"][2] = "Your biceps can bunch up toward your shoulder."
ELBOW_BONES = ["Humerus.r", "Radius.r", "Ulna.r"]
E155["hook_lines"] = ["Top 5 sports hardest on your elbows.", "Our [#1](nˈʌmbɚ wˈʌn) might surprise you.",
                      "Ranked by how bad it can get."]  # one phrase per montage shot (all of it is 4 caption rows)
E155["hook_speed"] = 1.2  # the hook only (5.3 s with its two beats): #5 starts at about 5.9 s

# #5 tennis: the elbow's bones and the one red muscle (ECRB) only, close on the outer elbow from the first frame
TEN = _by["tennis"]["show"]
TEN.pop("ghost", None)
TEN["parts"] = [p for p in json.loads((BANK.parent.parent / "assets" / "models" / "parts.json").read_text())["elbow"]
                if "muscle" not in p] + ["Extensor carpi radialis brevis muscle.r"]
LAT_EPI = pt("Humerus.r", [0.0, 0.5, 0.06])
TEN["orient"] = [-90, 0, 90]  # the arm across the screen, the outer elbow toward you: all of it above the subtitle
TEN["steady_cam"] = {"zoom": 0.32, "focus": LAT_EPI, "push": [{"t": [0.0, 8.0], "zoom": 0.27}]}
TEN["clear_parts"] = ELBOW_BONES + ["Extensor carpi radialis brevis muscle.r"]

# #4 baseball: as before (white bones, the UCL red), its two hardest bends 20 degrees less and less twisted, so the
# radius doesn't run into the end of the arm bone (pointer_check --overlap)
_by["baseball"]["show"]["moves"][0]["keys"] = [[0, -70, 0, 0], [0.45, -85, 0, -15], [0.8, -40, 0, -5], [1.3, -85, 0, -15],
                                               [2.8, -85, 0, -15], [3.8, -80, 0, -20]]

# #3 weightlifting: starts bent, forced straight while "forces your bent elbow straight" is said, then the tendon tears
LIFT = _by["lifting"]["show"]
LIFT["moves"][0]["keys"] = [[0, -75, 0, 0], [1.9, -75, 0, 0], [3.4, -15, 0, 0], [9.0, -15, 0, 0]]
LIFT["tears"][0]["delay"] = 4.8
LIFT["zoom"] = 0.32
LIFT["clear_pieces"] = True  # the torn tendon's lower end stays above "can bunch up" (Main's review, Dec 31)
LIFT["pin"] = pt("Biceps tendon", [0.5, 0.0, 0.8])  # the tag on the tendon part the bent elbow leaves in view (muted check)
LIFT["clear_parts"] = ["Humerus.r", "Biceps tendon"]  # the elbow and the tendon above the subtitle (the forearm runs behind it)

# #2 skateboarding: the radius splits just below its head from the start, only the head red; the break opens with
# chips on "can break"; the camera closes in on the radial head for line 3
SK = _by["skate"]["show"]
RAD_HEAD = pt("Radius.r", [0.5, 0.5, 0.97])
SK["tears"][0].update({"show_from": 0.0, "delay": 7.2, "hurt_at": RAD_HEAD})
# the push aims a little to the side of the head, so the arm bone stays clear of the logo (muted check, Dec 31)
SK["push"] = {"t": [5.2, 6.2], "zoom": 0.25, "focus": pt("Radius.r", [-1.6, 0.5, 0.97])}
SK["clear_parts"] = ["Humerus.r"]

# #1 football: the elbow bent, seen from the side, close from the first frame; on "can force the forearm bones out of
# place" both forearm bones drop out of the joint and slide back, leaving a clear gap under the arm bone (the
# muted check read the old "back and up behind it" end as bones passing through each other)
FOREARM = old("hurt_elbow", "ucl")["moves"][0]["parts"]
FOOT = {"model": "forearm", "orient": [0, 0, 90], "frame": [[-0.31, -0.08, 0.98], [-0.16, 0.07, 1.22]],
        "hurt": ["Ulna.r", "Radius.r"], "pin": pt("Radius.r", [0.5, 0.5, 0.85]),
        "moves": [{"parts": FOREARM, "pivot": {"xyz": [-0.216, 0.034, 1.097]},  # the elbow's axis (fmt-types-142)
                   # down out of the joint first, then back, ending clear of the arm bone
                   "keys": [[0, -85, 0, 0, 0, 0, 0], [2.4, -85, 0, 0, 0, 0, 0], [2.8, -85, 0, 0, 0, 0.002, -0.012],
                            [3.15, -85, 0, 0, 0, 0.012, -0.024], [3.5, -85, 0, 0, 0, 0.02, -0.028],
                            [9.0, -85, 0, 0, 0, 0.02, -0.028]]}],
        "steady_cam": {"zoom": 0.5, "focus": pt("Humerus.r", [0.5, 0.5, 0.03])},
        "clear_parts": ELBOW_BONES, "zoom": 0.42, "chart_t": 4.0}
_by["football"]["show"] = FOOT
_by["tennis"]["label_place"] = [[150, 520], 1]  # the tags above the model, where the others sit (place_label put
_by["football"]["label_place"] = [[600, 470], 1]  # these two under it); #1's right of the arm bone


# The hook (Dec 31, Main's review of the e18e9637 render: the 4-shot montage opened on a tall thin arm with the elbow
# small): ONE shot, #1's own, under all three phrases. The elbow bent, from the side, filling the width between the
# title and the caption; in place on frame 0; on "Our number 1 might surprise you" the forearm bones drop and slide
# out of place, as in #1, with no tag (it teases #1 without naming it). Its own time: the slide 2.4-3.5 s after
# frame 1, a thud as it goes; the last key at 5 s so the shot plays at real speed.
HOOK_FOOT = copy.deepcopy(FOOT)
for _k in ("steady_cam", "chart_t"):
    HOOK_FOOT.pop(_k)
HOOK_FOOT["moves"][0]["keys"][-1][0] = 5.0
HOOK_FOOT.update({"zoom": 0.55, "flash_drop": 0.07, "focus": FOOT["steady_cam"]["focus"], "impacts": [2.55], "clear_parts": ELBOW_BONES})
E155["hook_shows"] = {"h_football": {"of": "football", "close": True, "label": _by["football"]["label"],
                                     "sound": _by["football"]["sound"], "show": HOOK_FOOT}}
E155["flash"] = ["h_football"]
E155["flash_single"] = True
E155["flash_close"] = True

# the whips between shots in 0.1 s, not 0.27 s: the close shots left 0.2 s of empty screen at two of them (Main's
# blank-frame measure on e18e9637; 154 has 0.13 s)
E155["whip"] = 0.1

ITEMS = [ROUND5, ANKLES, ELBOWS]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
