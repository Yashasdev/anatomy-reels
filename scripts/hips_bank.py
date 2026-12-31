"""Writes fmt-types-196 (Top 5 sports hardest on your hips, our ranking) into banks/types/top_hips.json, for
Instagram's 20:00 sports slot on Jan 8, 2027 (priority.md, Dec 30 evening plan, item 1).

    python scripts/hips_bank.py

Built like the fixed elbows ranking (fmt-types-155, scripts/sports_dec28_bank.py): the full title over a sharp,
close shot of the hip from frame 0, the ranking basis said in the hook (no intro line, no sport tags behind the
title), #5 by about 6 s. Same stated basis as 155: how bad the sport's classic hip injury can be (our judgment;
every fact is sourced). No "might surprise you": #1 (football) wouldn't. Each sport teaches the structure, where it
is and how it gets hurt. Every shot is one that rendered before (fmt-types-40 hurt_hip, fmt-types-34 hurt_thigh);
white bones, red only on the part the voice names (no yellow "lit").
"""
import copy
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from sequels_dec19_bank import N, ranking  # noqa: E402
from value_b_bank import compact  # noqa: E402
from writer_bank import BANK, TEAR, old, pt, ty  # noqa: E402

HIP_COMPARE = ["fmt-types-155 (Top 5 sports hardest on your elbows, the same opening)",
               "fmt-types-55 (Top 5 sports hardest on your knees, 572K)"]

POINTER = old("hurt_hip", "pointer")
GROIN = old("hurt_thigh", "groin")
AVULSION = old("hurt_thigh", "avulsion")
STRESS = old("hurt_hip", "stress")
DISLOC = old("hurt_hip", "disloc")
DISLOC["clear_parts"] = ["Hip bone.r"]

HIP5 = [
    ty("hockey", "#5 HOCKEY", ["#5 Hockey", "hip pointer"], "thud",
       [f"{N[5]}, hockey. A check into the boards or a fall on the ice",
        "can slam the top ridge of your hip bone. That's a hip pointer:",
        "a deep bruise that can make walking or twisting hurt."], POINTER),
    ty("soccer", "#4 SOCCER", ["#4 Soccer", "groin strain"], "pop",
       [f"{N[4]}, soccer. Kick or cut hard,",
        "and the adductor longus, an inner thigh muscle that starts at your pubic bone,",
        f"can often {TEAR} up high, near that bone."], GROIN),
    ty("waterski", "#3 WATER SKIING", ["#3 Water skiing", "hamstring torn off"], "pop",
       [f"{N[3]}, water skiing. A fall or a hard start",
        "can fold you forward while your knee is straight.",
        "Your hip bends hard while the hamstring pulls back,",
        f"and the hamstring tendon can {TEAR} right off your sit bone.",
        "It often takes surgery to reattach it."], AVULSION),
    ty("running", "#2 RUNNING", ["#2 Running", "femoral neck"], "snap",
       [f"{N[2]}, distance running. Add miles too fast,",
        "and tiny cracks can build in the neck of your thigh bone, just below the ball.",
        "A crack here can break all the way through.",
        "Pain in your hip when you run? Stop and get it checked fast."], STRESS),
    ty("football", "#1 FOOTBALL", ["#1 Football", "dislocated hip"], "thud",
       [f"{N[1]}, football. Land hard on a bent knee during a tackle,",
        "and the ball of your thigh bone can be shoved out the back of its socket.",
        "It's rare, but it's an emergency.",
        "The blood supply to the ball can be damaged."], DISLOC),
]
for _t in HIP5:
    _t["show"].pop("lit", None)  # white bones, red only on the named part (155)

# Dec 31 stills: the old shots framed the whole thigh, so the hip was small and the bruise a dot. Each shot now keeps
# one close framing on the named structure ("steady_cam", as 155), keeps only the hip bone (and the named muscle) clear
# of the captions (the thigh bone's shaft runs behind them, like 155's forearm), and its injury lands on the line that
# names it. Times are seconds after the type's event (0.45 s into its shot), from the voice's line times (Kokoro).
def jolt(t, drop=0.006):
    return [[t - 0.05, 0, 0, 0, 0, 0, 0], [t, 0, 0, 0, 0, 0, -drop], [t + 0.14, 0, 0, 0, 0, 0, 0]]


CREST = pt("Hip bone.r", [0.0, 0.2, 0.9])
POINTER["moves"][0]["keys"] = [[0, 0, 0, 0, 0, 0, 0]] + jolt(4.2)  # on "can slam the top ridge"
POINTER["impacts"] = [4.2]
# the ridge itself is lit, not dots on it (review of the 12:03 stills): a cut with no gap makes the top strip of the hip
# bone its own piece, and only that piece is red (155's "show_from"/"hurt_at"); the jolt lands on "slam"
CREST_MID = pt("Hip bone.r", [0.1, 0.5, 1.0])
POINTER.pop("blobs", None)
POINTER["tears"] = [{"part": "Hip bone.r", "at": pt("Hip bone.r", [0.0, 0.3, 0.82]), "normal": [0, -0.7, 1], "jagged": 0.0002,
                     "seed": 5, "gap": 0.0, "delay": 60.0, "chips": 0, "show_from": 0.0, "hurt_at": CREST_MID}]
POINTER["hurt"] = ["Hip bone.r"]
# seen from the side (85, not 60): the muted test read the old angle as "a shoe or a cup"
POINTER.update({"orient": [0, 0, 85], "steady_cam": {"zoom": 0.6, "focus": pt("Hip bone.r", [0.1, 0.5, 0.72])}, "clear_parts": [], "chart_t": 6.0})

GROIN["tears"][0].update({"delay": 6.7, "at": pt("Adductor longus.r", [0.6, 0.3, 0.93])})  # on "can often tear up high",
GROIN["parts"] = [p for p in GROIN["parts"] if p != "Gracilis muscle.r"]  # never named; the muted test asked what it was
GROIN.pop("ghost", None)
GROIN["pin"] = pt("Adductor longus.r", [0.6, 0.2, 0.93])  # at the top, next to the pubic bone (stock tab's review)
GROIN.update({"steady_cam": {"zoom": 0.55, "focus": pt("Adductor longus.r", [0.5, 0.5, 0.92])},
              "clear_parts": ["Hip bone.r"], "chart_t": 7.5})  # the muscle may run behind the captions, or the shot goes wide

AVULSION["moves"][0]["keys"] = [[0, 0, 0, 0, 0, 0, 0], [8.2, 0, 0, 0, 0, 0, 0], [8.35, 0, 0, 0, 0, 0.004, -0.03],
                                [9.8, 0, 0, 0, 0, 0.004, -0.03], [10.8, 0, 0, 0, 0, 0.002, -0.022]]  # on "can tear right off"
AVULSION.update({"steady_cam": {"zoom": 0.5, "focus": pt("Hip bone.r", [0.6, 0.8, 0.0])}, "clear_parts": ["Hip bone.r"],
                 "chart_t": 9.0})

NECK = STRESS["pin"]
CRACKS = [3.2, 3.9, 4.6, 5.3, 6.0]  # "and tiny cracks can build"
STRESS["moves"][0]["keys"] = [[0, 0, 0, 0, 0, 0, 0]] + [k for t in CRACKS for k in jolt(t, 0.0035)]
STRESS["cracks"][0]["steps"] = CRACKS
STRESS["impacts"] = CRACKS
# "A crack here can break all the way through": one clean crack across the neck opening into a gap, no chips or
# fragments (stock tab: gory and wrong for a stress fracture); the piece with the head and neck red from the event,
# as 155's radial head (the pieces shown touching from the start, only the one nearest the neck red)
STRESS["tears"][0].update({"delay": 7.1, "chips": 0, "jagged": 0.0012, "show_from": 0.0, "hurt_at": NECK})
STRESS["hurt"] = ["Femur.r"]
# the break sits mid-neck, 8 mm further from the ball, so the red piece shows the neck and not only the ball; the tiny
# crack grows along the same line the bone then breaks on
_n = (1 + 0.8 ** 2) ** 0.5
_x, _y, _z = NECK["xyz"]
_x, _z = _x - 0.008 / _n, _z - 0.8 * 0.008 / _n
for _p in (NECK, STRESS["tears"][0]["at"]):
    _p["xyz"] = [round(_x, 4), _y, round(_z, 4)]
# (points measured on the front of the neck along the break's line: one short stretch of crack per jolt)
FRONT = [[-0.1112, -0.0030, 0.8545], [-0.1082, -0.0060, 0.8507], [-0.1048, -0.0059, 0.8464], [-0.1014, -0.0050, 0.8422],
         [-0.0973, -0.0040, 0.8371], [-0.0929, -0.0011, 0.8316]]
STRESS["cracks"] = [{"part": "Femur.r", "from": {"xyz": a}, "to": {"xyz": b}, "steps": [s], "width": 0.0011, "jag": 0.0005, "seed": 11 + k}
                    for k, (a, b, s) in enumerate(zip(FRONT, FRONT[1:], CRACKS))]
STRESS["tears"][0]["hurt_at"] = {"xyz": [round(_x + 0.02 / _n, 4), _y, round(_z + 0.016 / _n, 4)]}
STRESS.update({"steady_cam": {"zoom": 0.35, "focus": NECK}, "clear_parts": ["Hip bone.r"], "chart_t": 8.5})

HIP_JOINT = {"xyz": [-0.078, 0.006, 0.863]}
DISLOC["moves"][0]["keys"] = [[0, 0, 0, 0], [1.42, 0, 0, 0, 0, 0, 0], [1.5, -2, 0, 0, 0, 0.003, 0], [1.75, 0, 0, 0, 0, 0, 0], [4.4, 0, 0, 0, 0, 0, 0], [4.6, -20, 0, 12, 0, 0.028, 0.012],
                              [9.0, -20, 0, 12, 0, 0.028, 0.012]]  # a jolt on "Land hard", then "shoved out the back of its socket"
DISLOC["impacts"] = [4.5]
DISLOC.update({"steady_cam": {"zoom": 0.5, "focus": {"xyz": [-0.078, 0.02, 0.863]}}, "chart_t": 5.5})

# Dec 31, Main: "one more fix round for the long still stretches and the two overlapping lines". Nothing on the model
# stays still for more than about 4 s now: the soccer thigh kicks twice, the water skier's pelvis folds over a straight
# leg before the tendon goes, and the other shots push in slowly. Voice, wording, facts and frame 0 are unchanged.
def push(show, *steps):
    show["steady_cam"]["push"] = [{"t": list(t), **to} for t, to in steps]


push(POINTER, ((4.7, 10.2), {"zoom": 0.48}))  # after the jolt, through "a deep bruise"

# "Kick or cut hard": the thigh swings back and out, then through, twice (- rx bends the hip, + ry takes the leg out);
# the muscle is hooked from the pubic bone to the thigh bone, so it stretches with it. Back at rest before the tear.
ADD = "Adductor longus.r"
KICK, WIND, REST = [-32, -6, 0, 0, 0, 0], [12, 16, 0, 0, 0, 0], [0] * 6
GROIN["moves"] = [{"parts": ["Femur.r"], "pivot": HIP_JOINT, "keys": [
    [0, *REST], [0.55, *WIND], [0.95, *KICK], [1.6, *WIND], [2.0, *KICK], [2.9, *REST]]}]
GROIN["spans"] = [{"part": ADD, "from": pt(ADD, [0.6, 0.3, 1.0], group=0), "to": pt(ADD, [0.4, 0.6, 0.0], group=1)}]
push(GROIN, ((2.9, 8.8), {"zoom": 0.43}))  # onto the top of the muscle, where it tears

# "can fold you forward ... your hip bends hard": the pelvis tips forward over the still, straight leg (+ rx), so the
# sit bone climbs and pulls the hamstrings long; then their top end lets go and springs back down the thigh. The top
# end is a group of its own (2, no parts): it follows the pelvis (1) until the tendon goes.
HAM = ["Long head of biceps femoris muscle.r", "Semitendinosus muscle.r", "Semimembranosus muscle.r"]
FOLD = [[0, *REST], [2.7, *REST], [4.6, 16, 0, 0, 0, 0, 0], [5.4, 18, 0, 0, 0, 0, 0], [7.2, 34, 0, 0, 0, 0, 0]]
AVULSION["moves"] = [
    {"parts": ["Hip bone.r"], "pivot": HIP_JOINT, "keys": FOLD},
    {"parts": [], "pivot": HIP_JOINT, "keys": FOLD + [[8.15, 34, 0, 0, 0, 0, 0], [8.35, 8, 0, 0, 0, 0.004, -0.03],
                                                      [9.8, 8, 0, 0, 0, 0.004, -0.03], [10.8, 9, 0, 0, 0, 0.002, -0.024]]}]
AVULSION["spans"] = [{"part": m, "from": {"xyz": [-0.07, 0.055, 0.8], "group": 2}, "to": {"xyz": [-0.07, 0.03, 0.45], "group": 0}}
                     for m in HAM]
# (from behind the fold only looked like the bone getting shorter: the view swings round to the side with it)
push(AVULSION, ((2.7, 7.2), {"turn": -45}), ((9.0, 13.6), {"turn": -30, "zoom": 0.42}))  # then "It often takes surgery"

push(STRESS, ((7.5, 12.3), {"zoom": 0.28}))  # after the break, through "Pain in your hip"
# after the ball is out, through "the blood supply": in and a little round, onto the ball and the empty socket
push(DISLOC, ((4.8, 11.5), {"zoom": 0.45, "turn": -15, "focus": {"xyz": [-0.078, 0.022, 0.873]}}))
DISLOC["pin"] = pt("Femur.r", [0.5, 0.14, 0.987])  # the ball's front edge, next to the label, so its line never crosses the ball

# the two names that sat on the ANATOMY ACE mark (top left, down to y 300)
for _t in HIP5:
    if _t["name"] == "waterski":
        _t["label_place"] = [[575, 440], -1]
    if _t["name"] == "football":
        _t["label_place"] = [[620, 345], 1]

HIPS = ("top_hips", ranking(
    "fmt-types-196", "Top 5 sports hardest on your hips (our ranking)", "dangerous sports for your hips",
    "SPORTS HARDEST ON YOUR HIPS", "SPORTS HARDEST ON YOUR HIPS", HIP5, ["hockey", "soccer", "waterski", "running"],
    "Here's our ranking, from 5 to 1, by how bad the worst case can be.",
    ["Send this to the teammate who's always icing their hip."],
    "Send this to the teammate who's always icing their hip 🧊",
    "PLACEHOLDER", [], ["#hip", "#sportsinjury", "#anatomy", "#sportsmedicine", "#orthopedics"],
    "Athletes in five hip-heavy sports (hockey, soccer, water skiing, distance running, football) plus anyone with a sore "
    "hip or groin: each sees their own sport and argues the order in the comments. They send it to the teammate who's "
    "always icing their hip, a gentle tease that also tells them which pain to get checked (hip pain when running). "
    "Each entry names the structure, where it is and how the sport hurts it.",
    HIP_COMPARE, "Five sports ranked by how bad their classic hip injury can be, with the structure and how it gets hurt."))
H = HIPS[1]
H["sports"] = True
H["question"] = "What would you put at number one?"
H["hook"] = "Top 5 sports hardest on your hips. Ranked by how bad it can get. Our [#1](nˈʌmbɚ wˈʌn) is an emergency."
H["hook_title"] = "TOP 5 SPORTS HARDEST ON YOUR HIPS"
H["hook_lines"] = ["Top 5 sports hardest on your hips.", "Ranked by how bad it can get.",
                   "Our [#1](nˈʌmbɚ wˈʌn) is an emergency."]
H["skip_intro"] = True  # the basis is said in the hook; the caption keeps the full version
H.pop("intro", None)
H["hook_marks"] = False  # no sport names in the montage: nothing behind or touching the title
H["hook_cuts"] = True
H["hook_speed"] = 1.2
H["whip"] = 0.1
H["grid_title_clear_mark"] = True  # the one-line chart title shrinks off the ANATOMY ACE mark (182 on)
H["why"] = (
    "Our ranking basis, said in the video: how bad a sport's classic hip injury can be (our judgment, not how often it "
    "happens; no source ranks these five, and #1 and #2 are close; every fact is sourced). Hockey: a hip pointer is a "
    "deep bruise of the iliac crest, the top ridge of the hip bone, from a direct blow such as a check into the boards "
    "or a hard fall; it can make walking or twisting hurt. Soccer: kicking and cutting can strain the adductor longus, "
    "an inner-thigh muscle that starts at the pubic bone; strains often happen toward its top (a groin strain). Water "
    "skiing: a fall or a hard start can fold the body forward over a straight knee, bending the hip hard while the "
    "hamstrings contract, and the hamstring tendons can tear off the ischial tuberosity (the sit bone); these tears "
    "often need surgery. Distance running: a femoral neck stress fracture, tiny cracks from repeated load, often after a "
    "quick rise in training; it can progress to a complete fracture, and groin pain with running should be checked "
    "promptly. Football: rare in sports, but a fall or tackle onto a bent knee with the hip bent can drive the head of "
    "the femur out the back of the socket (posterior hip dislocation), a medical emergency because the blood vessels "
    "to the femoral head can be torn.")
H["sources"] = [
    "https://www.nationwidechildrens.org/conditions/sports-medicine-hip-pointer",
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC10569248/",
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC9943812/",
    "https://www.orthoinfo.org/en/diseases--conditions/hamstring-muscle-injuries/",
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC6226070",
    "https://www.orthoinfo.org/en/diseases--conditions/stress-fractures/",
    "https://www.orthoinfo.org/en/diseases--conditions/hip-dislocation",
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC2409980"]

# The hook: ONE shot of its own ("own", as fmt-types-172), #1's dislocation (as 155 teases its #1): the hip from the side, close, in place on frame 0; on "Our number 1 is an
# emergency" the ball of the thigh bone is shoved out of its socket, with no tag. The dislocation 4 s after frame 1
# (the third phrase), a thud as it goes; the last key at 5 s so the shot plays at real speed.
HOOK_DIS = copy.deepcopy(DISLOC)
HOOK_DIS["pin"] = pt("Femur.r", [0.6, 0.5, 0.97])  # as rendered before: frame 0 stays the same
for _k in ("chart_t", "steady_cam"):
    HOOK_DIS.pop(_k, None)
# Stock tab's review (Main: frame 0 matters most): a big red close-up of the ball coming out of its socket. The shot
# plays its own timeline from 0.4 s ("flash_window"), so the red (which ramps in 0.05-0.35 s after the event) is full
# on frame 0. The ball is already partly out on frame 0, creeps on, then pops all the way out the back at about 3.2 s,
# before "emergency" (3.8 s). Zoom 0.38, the ball between the title and the captions (flash_drop), a little right of
# the joint so it stays in the frame when it's out.
# The thud: types.py times a single shot's impacts from frame 1 without the window, so 3.2 is the pop's real time.
HOOK_DIS["moves"][0]["keys"] = [[0, -4, 0, 2.5, 0, 0.006, 0.003], [0.4, -4, 0, 2.5, 0, 0.006, 0.003], [3.2, -9, 0, 5.5, 0, 0.013, 0.006],
                                [3.6, -20, 0, 12, 0, 0.028, 0.012], [5.6, -20, 0, 12, 0, 0.028, 0.012]]
HOOK_DIS["impacts"] = [3.2]
HOOK_DIS.update({"zoom": 0.38, "focus": {"xyz": [-0.078, 0.02, 0.863]}, "flash_drop": 0.14, "flash_window": [0.4, 6.2],
                 "clear_parts": []})  # only the ball matters here: the caption rule kept pushing the ball up under the title
H["hook_shows"] = {"h_football": {"own": True, "label": "#1 FOOTBALL", "sound": "thud", "show": HOOK_DIS}}
H["flash"] = ["h_football"]
H["flash_single"] = True
H["flash_close"] = True

ITEMS = [HIPS]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
