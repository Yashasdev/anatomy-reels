"""Writes fmt-types-199 (Top 5 sports hardest on your hands and wrists, our ranking) into banks/types/top_hands.json,
for Instagram's 20:00 sports slot on Jan 10, 2027 (priority.md, Dec 30 evening plan, item 2).

    python scripts/hands_bank.py

Built like the approved hips ranking (fmt-types-196, scripts/hips_bank.py) and the elbows one (fmt-types-155): the
full title over a big red close-up of the #1 injury from frame 0 (no sport named, no tag), the ranking basis said in
the hook (no intro line), #5 by about 6 s, the model doing every move the voice names as it's said, slow push-ins
between moves, sport labels off the ANATOMY ACE mark. Same stated basis as 155 and 196: how bad the sport's classic
hand or wrist injury can be (our judgment; every fact is sourced). No "might surprise you". Every shot is one that
rendered before (fmt-types-38 hurt_hand, fmt-types-19 break_wrist); white bones, red only on the part the voice names.
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sequels_dec19_bank import N, ranking  # noqa: E402
from value_b_bank import compact  # noqa: E402
from writer_bank import BANK, TEAR, old, pt, ty  # noqa: E402

HAND_COMPARE = ["fmt-types-196 (Top 5 sports hardest on your hips, the same opening)",
                "fmt-types-155 (Top 5 sports hardest on your elbows)"]

JAMMED = old("hurt_hand", "jammed")
HAMATE = old("break_wrist", "hamate")
SKIER = old("hurt_hand", "skier")
COLLES = old("break_wrist", "colles")
SCAPHOID = old("break_wrist", "scaphoid")

HAND5 = [
    ty("basketball", "#5 BASKETBALL", ["#5 Basketball", "jammed finger"], "thud",
       [f"{N[5]}, basketball. A pass hits the tip of your finger",
        "and jams it back toward your hand.",
        "Usually the middle knuckle sprains.",
        "It swells and can get stiff. That's a jammed finger."], JAMMED),
    ty("baseball", "#4 BASEBALL", ["#4 Baseball", "hook of the hamate"], "snap",
       [f"{N[4]}, baseball. Swing hard, and the knob of the bat",
        "presses into your palm, right on a tiny hook of bone.",
        "That's the hook of the [hamate](hˈeɪmeɪt), and it can break.",
        "Then gripping the bat hurts."], HAMATE),
    ty("skiing", "#3 SKIING", ["#3 Skiing", "skier's thumb"], "pop",
       [f"{N[3]}, skiing. Fall while you grip your pole,",
        "and it can bend your thumb back and away from your hand.",
        f"That can {TEAR} a ligament at the base of your thumb.",
        f"It's called skier's thumb. A bad {TEAR} can need surgery."], SKIER),
    ty("snowboard", "#2 SNOWBOARDING", ["#2 Snowboarding", "broken wrist"], "snap",
       [f"{N[2]}, snowboarding. Fall, and you throw out a hand to catch yourself.",
        "The end of one forearm bone can break.",
        "In a common type, the broken end tilts toward the back of your hand.",
        "Wrist injuries are one of the most common snowboarding injuries."], COLLES),
    ty("skate", "#1 SKATEBOARDING", ["#1 Skateboarding", "scaphoid"], "snap",
       [f"{N[1]}, skateboarding. Fall onto your outstretched hand,",
        "and your [scaphoid](skˈæfˌɔɪd) bone can break,",
        "a small wrist bone at the base of your thumb.",
        "The break can hide on the first X-ray.",
        "Its blood supply is poor, so a missed break may not heal.",
        "Thumb-side wrist pain that won't go away? Get it checked."], SCAPHOID),
]
for _t in HAND5:
    _t["show"].pop("lit", None)  # white bones, red only on the named part (155, 196)

# Each shot keeps one close framing on the named structure ("steady_cam", as 155 and 196) with a slow push-in or turn
# between moves, so nothing is still for more than about 4 s, and its injury lands on the line that names it. Times
# are seconds after the type's event (0.45 s into its shot), from the voice's line times (Kokoro, the same every run):
# each type's first line starts at about -0.1 s.
REST7 = [0, 0, 0, 0, 0, 0]


def push(show, *steps):
    show["steady_cam"]["push"] = [{"t": list(t), **to} for t, to in steps]


# #5 basketball: "jams it back toward your hand" (3.4-5.0 s): the fingertip's two bones are forced back at the
# middle knuckle and ease back; the middle knuckle swells red on "sprains" / "swells" (5.3-10 s)
PIP = {"xyz": [-0.308, -0.0552, 0.735]}
TIP = [f"{p} phalanx of second finger of hand.r" for p in ("Middle", "Distal")]
JAM_AT = 3.7
JAMMED["moves"] = [{"parts": TIP, "pivot": PIP,
                    "axes": {"x": [pt("Proximal phalanx of third finger of hand.r", [0.5, 0.5, 0.5]),
                                   pt("Proximal phalanx of second finger of hand.r", [0.5, 0.5, 0.5])],
                             "z": [pt("Distal phalanx of second finger of hand.r", [0.5, 0.5, 0.0]), PIP]},
                    # bent back at the middle knuckle (a slide down the finger ran the bones into each other:
                    # pointer_check --overlap, r3)
                    "keys": [[0, *REST7], [JAM_AT - 0.08, *REST7], [JAM_AT + 0.05, -18, 0, 0, 0, 0, 0],
                             [JAM_AT + 0.6, -10, 0, 0, 0, 0, 0], [JAM_AT + 1.4, *REST7]]}]
JAMMED["impacts"] = [JAM_AT]
# the sprained knuckle is lit, not marked: a cut with no gap (hips' crest, 155's "show_from"/"hurt_at") makes the
# head of the first finger bone its own piece, and only it is red at the middle knuckle (a swelling
# blob read as "a ball or a bubble" in the muted test, as a ball and as a disc, r1-r5)
JAMMED.pop("blobs", None)
PROX = "Proximal phalanx of second finger of hand.r"
_x, _y, _z = PIP["xyz"]
JAMMED["tears"] = [{"part": PROX, "at": {"xyz": [_x, _y, _z + 0.0045]}, "normal": [0, 0, 1], "jagged": 0.0002, "seed": 3,
                    "gap": 0.0, "delay": 60.0, "chips": 0, "show_from": 0.0, "hurt_at": {"xyz": [_x, _y, _z + 0.001]}}]
JAMMED["hurt"] = [PROX]  # one lit band at the joint (muted test 2: two red ends with slanted cuts read as a break)
JAMMED.pop("focus", None)
JAMMED.update({"steady_cam": {"zoom": 0.27, "focus": PIP}, "clear_parts": [TIP[0]], "chart_t": 9.0})
push(JAMMED, ((0.2, 3.4), {"zoom": 0.25}), ((5.2, 10.2), {"zoom": 0.21}))

# #4 baseball: "Swing hard" (1.1-2.8 s): the hand cocks and snaps through at the wrist; "presses into your palm"
# (3.5 s): a jolt at the hook; "it can break" (7.9 s): the hook splits off, only the hook red from the start (155's
# radial head: "show_from" 0, "hurt_at"), no chips
HAND_BONES = [p for p in HAMATE["parts"] if p not in ("Radius.r", "Ulna.r", "Pisiform bone.r")]
WRIST = pt("Lunate bone.r", [0.5, 0.5, 0.5])
HOOK = {"xyz": [-0.252, -0.033, 0.841]}
HAMATE["moves"] = [{"parts": HAND_BONES, "pivot": WRIST, "keys": [
    [0, *REST7], [1.1, *REST7], [1.6, 0, -12, 0, 0, 0, 0], [2.1, 0, 16, 0, 0, 0, 0], [2.8, *REST7],
    [3.45, *REST7], [3.55, 0, 0, 0, 0, 0.0025, 0], [3.8, *REST7]]}]
HAMATE["impacts"] = [3.55]
HAMATE["tears"][0].update({"delay": 7.9, "chips": 0, "gap": 0.0045, "jagged": 0.0006, "show_from": 0.0, "hurt_at": HOOK})
HAMATE["orient"] = [0, 0, -90]  # from the pinky side: the hook seen in profile, so its break opens across the screen
# (muted test r4: at -55 the hook sat half behind the pisiform; r5: from the front the gap opens toward the camera)
# from the pinky side the pisiform (never named) sits in front of the hook's tip and took the label dot (r7-r9)
HAMATE["parts"] = [x for x in HAMATE["parts"] if x != "Pisiform bone.r"]
HAMATE["pin"] = pt("Hamate bone.r", [0.5, 0.0, 0.45])  # snaps to the hook, the bone's front-most part (r6-r8: xyz points sat beside it)
HAMATE.update({"steady_cam": {"zoom": 0.21, "focus": HOOK}, "clear_parts": ["Hamate bone.r"],
               "chart_t": 9.0})
push(HAMATE, ((4.0, 7.3), {"zoom": 0.18}), ((8.0, 10.4), {"zoom": 0.16}))

# #3 skiing: "can bend your thumb back and away" (3.0-3.9 s): the thumb's two bones swing out at its lower knuckle and
# stay there; "That can tear" (5.8 s): the ligament on its inner side splits; the thumb eases back on "skier's thumb"
SKIER["moves"][0]["keys"] = [[0, 0, 0, 0], [3.0, 0, 0, 0], [3.9, 0, 35, 0], [7.4, 0, 35, 0], [8.6, 0, 12, 0]]
SKIER["tears"][0].update({"delay": 5.8, "gap": 0.003})
SKIER["impacts"] = [5.8]
SKIER.pop("focus", None)
SKIER["orient"] = [0, 0, 15]  # r3: from the side it read as any bones; from the front the thumb swings away in frame
SKIER.update({"steady_cam": {"zoom": 0.36, "focus": {"xyz": [-0.3141, -0.0498, 0.8138]}},
              "clear_parts": ["Proximal phalanx of first finger of hand.r"],  # (r2 stills: with the metacarpal the shot stayed wide)
              "chart_t": 9.0})
push(SKIER, ((0.2, 2.9), {"zoom": 0.34}), ((7.0, 11.0), {"zoom": 0.29}))

# #2 snowboarding: "The end of one forearm bone can break" (5.7 s): a jagged break across the end of the radius, only
# the end piece red, no chips; "the broken end tilts toward the back of your hand" (7.4-8.3 s): the hand and that piece tilt back
COLLES["moves"][0]["keys"] = [[0, 0, 0, 0], [7.4, 0, 0, 0], [8.3, 20, 0, 0, 0, 0.004, 0], [12.0, 20, 0, 0, 0, 0.004, 0]]
COLLES["tears"][0].update({"delay": 5.7, "chips": 0, "jagged": 0.0008, "seed": 7, "show_from": 0.0,
                           "hurt_at": {"xyz": [-0.2707, -0.0119, 0.866]}})
COLLES["impacts"] = [5.7]
COLLES.update({"steady_cam": {"zoom": 0.5, "focus": {"xyz": [-0.2707, -0.0119, 0.872]}}, "clear_parts": ["Scaphoid bone.r", "Lunate bone.r"],
               "chart_t": 9.0})
# (preview 1 still_check: 0.5 -> 0.42 and 0.36 were too gentle, 5.3 s and 5.2 s "still"; now in and round)
push(COLLES, ((0.2, 5.4), {"zoom": 0.38, "turn": 18}), ((8.4, 12.2), {"zoom": 0.3, "turn": -12}))

# #1 skateboarding: "Fall onto your outstretched hand" (2.6 s): the whole wrist jolts; "your scaphoid bone can break"
# (4.5 s): it splits across its middle; then slow push-ins through "hide on the first X-ray" and "blood supply"
ALL_WRIST = list(SCAPHOID["parts"])
SCAPHOID["moves"] = [{"parts": ALL_WRIST, "pivot": WRIST, "keys": [
    [0, *REST7], [2.55, *REST7], [2.6, 0, 0, 0, 0, 0, 0.004], [2.75, *REST7]]}]
SCAPHOID["impacts"] = [2.6, 4.5]
SCAPHOID["tears"][0].update({"delay": 4.5, "chips": 0, "gap": 0.0014})
SCAPHOID.update({"steady_cam": {"zoom": 0.42, "focus": pt("Scaphoid bone.r", [0.5, 0.5, 0.5])}, "clear_parts": ["Scaphoid bone.r"],
                 "chart_t": 9.0})
push(SCAPHOID, ((0.0, 2.5), {"zoom": 0.34, "turn": 12}), ((4.9, 9.0), {"zoom": 0.29}), ((9.4, 15.0), {"zoom": 0.25, "turn": -20}))

HANDS = ("top_hands", ranking(
    "fmt-types-199", "Top 5 sports hardest on your hands and wrists (our ranking)", "dangerous sports for your hands",
    "SPORTS HARDEST ON YOUR HANDS AND WRISTS", "SPORTS HARDEST ON YOUR HANDS", HAND5,
    ["basketball", "baseball", "skiing", "snowboard"],
    "Here's our ranking, from 5 to 1, by how bad the worst case can be.",
    ["Send this to the friend who always says it's just a sprain."],
    "Send this to the friend who always says it's just a sprain 🤕",
    "PLACEHOLDER", [], ["#wrist", "#sportsinjury", "#anatomy", "#sportsmedicine", "#orthopedics"],
    "Athletes in five hand-heavy sports (basketball, baseball, skiing, snowboarding, skateboarding) plus anyone who has "
    "jammed a finger or fallen on a hand: each sees their own sport and argues the order in the comments. They send it "
    "to the friend who always says it's just a sprain, a gentle tease that also tells them which pain to get checked "
    "(thumb-side wrist pain after a fall). Each entry names the structure, where it is and how the sport hurts it.",
    HAND_COMPARE, "Five sports ranked by how bad their classic hand or wrist injury can be, with the structure and how it "
                  "gets hurt."))
H = HANDS[1]
H["sports"] = True
H["question"] = "Which of these has happened to you?"
H["hook"] = ("Top 5 sports hardest on your hands and wrists. Ranked by how bad it can get. "
             "Our [#1](nˈʌmbɚ wˈʌn) can hide on an X-ray.")
H["hook_title"] = "TOP 5 SPORTS HARDEST ON YOUR HANDS AND WRISTS"
H["hook_lines"] = ["Top 5 sports hardest on your hands and wrists.", "Ranked by how bad it can get.",
                   "Our [#1](nˈʌmbɚ wˈʌn) can hide on an X-ray."]
H["skip_intro"] = True  # the basis is said in the hook; the caption keeps the full version
H.pop("intro", None)
H["hook_marks"] = False  # no sport names in the opening: nothing behind or touching the title
H["hook_cuts"] = True
H["hook_speed"] = 1.2
H["whip"] = 0.1
H["grid_title_clear_mark"] = True  # the one-line chart title shrinks off the ANATOMY ACE mark (182 on)
H["why"] = (
    "Our ranking basis, said in the video: how bad a sport's classic hand or wrist injury can be (our judgment, not how "
    "often it happens; no source ranks these five, and #1 and #2 are close; every fact is sourced). Basketball: a ball "
    "that hits a fingertip pushes it back toward the hand, a jammed finger, most often a sprain of the middle knuckle "
    "(the PIP joint); it swells and can stiffen. Baseball: the knob of the bat can press into the pinky side of the "
    "palm, over the hook of the hamate, and break it (golf and tennis too); gripping then hurts. Skiing: a fall with a "
    "hand on a ski pole can bend the thumb back and away from the hand and can tear the ulnar collateral ligament on the "
    "inside of the thumb's lower knuckle (skier's thumb); a bad tear can need surgery. Snowboarding: wrist injuries are "
    "among the most common snowboarding injuries; a fall onto an outstretched hand can break the end of the radius, and in "
    "a Colles' fracture the broken end tilts toward the back of the hand. Skateboarding: a fall onto an outstretched "
    "hand can break the scaphoid, a small wrist bone on the thumb side; the break may not show on the first X-ray, is "
    "often mistaken for a sprain, and the bone's poor blood supply means a missed break may not heal. Wrist pain on "
    "the thumb side that doesn't go away after a fall should be checked.")
H["sources"] = [
    "https://www.orthoinfo.org/en/diseases--conditions/sprained-finger",
    "https://www.orthoinfo.org/en/diseases--conditions/hook-of-the-hamate-fracture-of-the-wrist",
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC8495527/",
    "https://www.orthoinfo.org/en/diseases--conditions/sprained-thumb",
    "https://www.orthoinfo.org/en/diseases--conditions/distal-radius-fractures-broken-wrist/",
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC6035969/",
    "https://www.orthoinfo.org/en/diseases--conditions/scaphoid-fracture-of-the-wrist",
    "https://www.loyolamedicine.org/services/orthopaedics/orthopaedic-conditions/wrist-scaphoid-fractures"]

# The hook: ONE shot of its own, #1's scaphoid (as 155 and 196 tease their #1): the wrist close, the scaphoid red on
# frame 0 with its crack already showing (a jagged seam, "show_from" 0); on "Ranked by how bad it can get" the wrist
# jolts and the crack opens (about 3 s), a snap as it goes. No tag. The shot plays its own timeline from 0.4 s
# ("flash_window"), so the red (it ramps in 0.05-0.35 s after the event) is full on frame 0.
HOOK_SC = copy.deepcopy(SCAPHOID)
for _k in ("chart_t", "steady_cam"):
    HOOK_SC.pop(_k, None)
HOOK_SC["moves"][0]["keys"] = [[0, *REST7], [3.05, *REST7], [3.1, 0, 0, 0, 0, 0, 0.004], [3.25, *REST7], [6.2, *REST7]]
HOOK_SC["impacts"] = [3.1]
HOOK_SC["tears"][0].update({"delay": 3.1, "gap": 0.0016, "jagged": 0.0006, "seed": 5, "show_from": 0.0})
HOOK_SC.update({"zoom": 0.3, "focus": pt("Scaphoid bone.r", [0.5, 0.5, 0.5]), "flash_drop": 0.12,
                "flash_window": [0.4, 6.4], "clear_parts": []})  # only the scaphoid matters here (as 196's ball)
H["hook_shows"] = {"h_skate": {"own": True, "label": "#1 SKATEBOARDING", "sound": "snap", "show": HOOK_SC}}
H["flash"] = ["h_skate"]
H["flash_single"] = True
H["flash_close"] = True

ITEMS = [HANDS]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
