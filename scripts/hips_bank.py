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
# a band of bruise along the top ridge, front to back, not one round dot (stock tab's review of the 12:03 stills):
# four flat discs snapped onto the crest, growing on "slam" with the jolt; the label's pin stays at the front one
CREST_RUN = [[0.05, 0.15, 0.9], [0.0, 0.35, 0.98], [0.1, 0.55, 1.0], [0.3, 0.75, 0.97]]
POINTER["blobs"] = [{"name": f"Bruise {i + 1}", "at": {"part": "Hip bone.r", "at": at, "group": 1},
                     "size": [0.011, 0.011, 0.011], "kind": "disc", "grow": [4.2 + 0.08 * i, 4.8 + 0.08 * i]}
                    for i, at in enumerate(CREST_RUN)]
POINTER["hurt"] = [b["name"] for b in POINTER["blobs"]]
POINTER.update({"steady_cam": {"zoom": 0.45, "focus": CREST}, "clear_parts": ["Hip bone.r"], "chart_t": 6.0})

GROIN["tears"][0].update({"delay": 6.7, "at": pt("Adductor longus.r", [0.6, 0.3, 0.93])})  # on "can often tear up high",
GROIN["pin"] = pt("Adductor longus.r", [0.6, 0.2, 0.93])  # at the top, next to the pubic bone (stock tab's review)
GROIN.update({"steady_cam": {"zoom": 0.55, "focus": pt("Adductor longus.r", [0.5, 0.5, 0.92])},
              "clear_parts": ["Hip bone.r", "Adductor longus.r"], "chart_t": 7.5})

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
STRESS.update({"steady_cam": {"zoom": 0.35, "focus": NECK}, "clear_parts": ["Hip bone.r"], "chart_t": 8.5})

HIP_JOINT = {"xyz": [-0.078, 0.006, 0.863]}
DISLOC["moves"][0]["keys"] = [[0, 0, 0, 0], [4.4, 0, 0, 0, 0, 0, 0], [4.6, -20, 0, 12, 0, 0.028, 0.012],
                              [9.0, -20, 0, 12, 0, 0.028, 0.012]]  # on "shoved out the back of its socket"
DISLOC["impacts"] = [4.5]
DISLOC.update({"steady_cam": {"zoom": 0.7, "focus": HIP_JOINT}, "chart_t": 5.5})  # (0.45 hid the socket: Dec 31 stills)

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
for _k in ("chart_t", "steady_cam"):
    HOOK_DIS.pop(_k, None)
# Stock tab's review (Main: frame 0 matters most): red from frame 0 and the ball already on its way out. The shot
# plays its own timeline from 0.4 s ("flash_window"), so the red (which ramps in 0.05-0.35 s after the event) is full
# on frame 0; the ball creeps out of the socket from frame 0, then pops all the way out the back at about 3.2 s, before
# "emergency" (3.8 s). Close on the ball and neck (zoom 0.5, as the 11:39 set) and lowered off the title (flash_drop).
# The thud: types.py times a single shot's impacts from frame 1 without the window, so 3.2 is the pop's real time.
HOOK_DIS["moves"][0]["keys"] = [[0, 0, 0, 0, 0, 0, 0], [0.4, 0, 0, 0, 0, 0, 0], [3.2, -6, 0, 4, 0, 0.008, 0.004],
                                [3.6, -20, 0, 12, 0, 0.028, 0.012], [5.6, -20, 0, 12, 0, 0.028, 0.012]]
HOOK_DIS["impacts"] = [3.2]
HOOK_DIS.update({"zoom": 0.5, "focus": HIP_JOINT, "flash_drop": 0.12, "flash_window": [0.4, 6.2]})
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
