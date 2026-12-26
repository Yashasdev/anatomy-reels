"""Writes fmt-types-172 (banks/types/trial_shoulder.json): an Instagram TRIAL reel that rebuilds fmt-types-148 ("6 basic
movements of your shoulder, and a main muscle behind each", the channel's best follow getter) with a NEW opening, to
test whether a different first 3 s reaches more non-followers (Dec 24, 2026). Held for Yashas: never posted by us.

    python scripts/shoulder_trial_bank.py

What changes from 148 (scripts/joints_shoulder_bank.py, same model "shoulder_mm", same teaching):
- The first 3 s: no montage. ONE big shoulder already lifting out to the side (a single hook shot, "flash_single", seen
  from behind and above, the supraspinatus lit with a "?"), the spoken hook a thing to try plus a question ("Lift your
  arm out to the side. Which muscle helps start that?") and a new on-screen title.
- Fresh footage: every type has a new camera (VIEWS; tests/test_types.py checks each looks from at least 25 degrees away from 148's) and
  the order is new: abduction first, since the hook asks about it, then adduction, the rotations, flexion and
  extension. The abduction lines answer the hook first (the supraspinatus helps start it, the deltoid does most of
  the lifting).
- The closing chart sits on the gray studio instead of black ("backdrop" "chart") with bigger muscle names
  ("chart_big", anatomy/types.py, opt-in).
- ONE outro line (148's), and the caption ends on "More every day → @the.anatomy.ace" ("caption_follow", opt-in).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp_habits_bank import CREAM, note  # noqa: E402
from joints_shoulder_bank import (ABD_PTS, ADD_PTS, AC_DELT, ARM, BLUE, CL_DELT, CLAV, ER_PTS, EXT_PTS, FLEX_PTS,  # noqa: E402
                                  FOREARM, HUM, INFRA, IR_PTS, LAT, PEC_C, PEC_S, RIBS, SCAP, SHOULDER, SUBSC, SUPRA,
                                  TOP, arm_keys, move_show, n, rotation, span, stops)
from moves_sequels_bank import view  # noqa: E402
from value_b_bank import compact, track, xyz  # noqa: E402
from writer_bank import BANK, pt, ty  # noqa: E402

SRC = SHOULDER[1]  # fmt-types-148 as built (its lines, chart, sources, caption)

# this video's: yaw 0 = from the front, 90 = from the right side, 180 = from behind; pitch = degrees from above
VIEWS = {"hook": (200, 45), "abduction": (140, 14), "adduction": (-32, -12), "external": (122, 24),
         "internal": (-15, -38), "flexion": (92, 8), "extension": (100, -32)}
ORDER = ["abduction", "adduction", "external", "internal", "flexion", "extension"]


def cam(name):
    return view(*VIEWS[name])


BEND = 32  # every muscle spreads its turn over 32 steps (12 left faint ridges on the stretched pectoralis) (render/types_scene.py "bend"): 148's two-hook blend caved the
# deltoid in two on the lift, bone showing through the gap (Dec 25 review). And each muscle bends only between its
# still end and the ball's centre (the pivot): the part lying along the arm bone turns whole with it (148 blended it
# too, so the bone swung out past it). Fractions from the parts' boxes (Blender, Dec 25): the ball's centre sits at
# 0.77 of the acromial deltoid's height, 0.74 of the clavicular's, 0.22 across the supraspinatus, 0.21 across the
# infraspinatus, 0.14 / 0.19 across the pectoralis heads.


def abd_spans():
    return [span(AC_DELT, [0.5, 0.5, 1.0], [0.5, 0.5, 0.72], 0, 1, BEND),
            span(SUPRA, [0.2, 0.5, 0.5], [0.6, 0.5, 0.5], 1, 0, BEND)]


def on(part, at):
    """A label pin that rides the muscle's bent surface ("follow"), so it stays on it when the arm is up."""
    return pt(part, at, follow=True)


# --- the hook: one shot, the arm already part way out and lifting, the supraspinatus lit (its name held back: "?")
HOOK_PIN = [0.55, 0.6, 0.5]  # the "?": on top of the supraspinatus, in its hollow above the shoulder blade's ridge
HOOK_DELT_ALPHA = 0.22
HOOK_PTS = [(0, 28), (1.0, 78), (1.6, 78), (2.5, 20), (3.5, 78), (4.2, 78)]  # under 80: the keys gimbal-lock
HOOK = move_show(
    [SCAP, CLAV, *ARM, AC_DELT, SUPRA], cam("hook"), [[-0.36, -0.05, 1.2], [0.02, 0.15, 1.5]],
    [{"parts": ARM, "pivot": xyz(TOP), "keys": arm_keys(lambda t: track(t, HOOK_PTS), "abd", 4.2)}],
    [AC_DELT, SUPRA], [SUPRA], HOOK_PTS, 78, [],
    on(SUPRA, HOOK_PIN), xyz((-0.18, 0.05, 1.47)), 0.7, 1.0, spans=abd_spans(), clear_parts=[SCAP, HUM, SUPRA, AC_DELT])
HOOK["organ"]["alpha"] = {AC_DELT: HOOK_DELT_ALPHA}  # the deltoid fades back, so the lit supraspinatus is the one muscle

# --- the six movements, each from a camera 148 didn't use. The wide shot that opens each type fits its "frame": here
# the whole resting arm (148 framed only the shoulder, so the caption framing shrank the hanging arm to fit), and the
# push-in stops at "zoom" 0.75-0.8, so the subject stays big from the first frame without the push-in cutting it off.
ARM_PIN = [0.5, 0.5, 0.55]  # the movement's label on the arm bone itself, so it lifts with the arm (148's sat at a
# fixed point, left floating under the raised arm)
ARM_BOX = [[-0.28, -0.05, 0.84], [0.0, 0.15, 1.48]]
BENT_BOX = [[-0.28, -0.22, 1.06], [0.0, 0.1, 1.48]]
ABD = move_show(
    [SCAP, CLAV, *ARM, AC_DELT, SUPRA], cam("abduction"), ARM_BOX,
    [{"parts": ARM, "pivot": xyz(TOP), "keys": arm_keys(lambda t: track(t, ABD_PTS), "abd", 7.2)}],
    [AC_DELT, SUPRA], [AC_DELT, SUPRA], ABD_PTS, 76,
    [note("SUPRASPINATUS", ["L3", "END"], on(SUPRA, [0.769, 0.706, 0.676]), [463, 905], BLUE),
     note("DELTOID", ["L4", "END"], on(AC_DELT, [0.5, 1.0, 0.5]), [778, 285], CREAM)],
    pt(HUM, ARM_PIN), xyz((-0.2, 0.05, 1.3)), 0.8, 2.0, spans=abd_spans(), clear_parts=ARM,
    chart_frame=[[-0.8, -0.05, 1.0], [0.02, 0.2, 1.5]])

# adduction starts with the arm 42 degrees out, not 148's 76, and every repeat stays there: past ~45 degrees the
# pectoralis, stretched from the breastbone to the raised arm, sagged under the arm like a bag (Dec 25 review)
ADD_UP = 42
ADD_PTS_172 = [(t, ADD_UP if v else 0) for t, v in ADD_PTS]
ADD_CHART_T = 2.1  # the chart's picture: the arm in (ADD_PTS holds 0 from 1.8 to 2.5 s)
ADD = move_show(
    [SCAP, CLAV, *ARM, "Manubrium of sternum", "Body of sternum", *RIBS[:4], PEC_S, PEC_C], cam("adduction"),
    [[-0.36, -0.2, 1.0], [0.06, 0.15, 1.5]],
    [{"parts": ARM, "pivot": xyz(TOP), "keys": arm_keys(lambda t: track(t, ADD_PTS_172), "abd", 6.4)}],
    [PEC_S, PEC_C], [PEC_S, PEC_C], ADD_PTS_172, ADD_UP,
    [note("PECTORALIS MAJOR", ["L3", "END"], on(PEC_S, [0.5, 0.0, 0.5]), [581, 945], CREAM)],
    xyz((-0.095, -0.1155, 1.2859)), xyz((-0.15, -0.05, 1.3)), 0.8, ADD_CHART_T,
    spans=[span(PEC_S, [0.05, 0.5, 0.5], [1.0, 0.5, 0.5], 1, 0, slide=True),  # fibres straight from breastbone to arm:
           span(PEC_C, [0.05, 0.5, 0.5], [1.0, 0.5, 0.5], 1, 0, slide=True)],  # bent about the ball, it sagged like a bag
    ghost=RIBS[:4], ghost_alpha=0.14, clear_parts=ARM, chart_frame=[[-0.8, -0.2, 1.0], [0.06, 0.15, 1.5]])

# The rotations turn 40 degrees, not 148's 50, and each cuff muscle bends only near the ball (0.1 to 0.32 of its box
# from the arm end): bent over half its length, its middle swung behind the scapula's neck and it showed in two pieces
# (Dec 25 review of 172; anatomy.pointer_check --whole flags it)
ER_T = stops((0, 0), (0.9, 0), (1.9, -40), (2.8, -40), (3.9, 0), (4.4, 0), (5.4, -40), (6.2, -40), (7.2, 0))
IR_T = stops((0, 0), (0.9, 0), (1.9, 35), (2.8, 35), (3.9, 0), (4.4, 0), (5.4, 35), (6.2, 35), (7.2, 0))
ER = move_show(
    [SCAP, CLAV, HUM, *FOREARM, INFRA], cam("external"), BENT_BOX,
    rotation(ER_T, 7.2), [INFRA], [INFRA], ER_T, 40,
    [note("INFRASPINATUS", ["L3", "END"], on(INFRA, [0.5, 1.0, 0.5]), [540, 1060], CREAM)],
    pt(INFRA, [0.5, 1.0, 0.4]), xyz((-0.15, 0.0, 1.3)), 0.75, 2.2,
    spans=[span(INFRA, [0.1, 0.5, 0.5], [0.32, 0.5, 0.5], 1, 0, BEND)], clear_parts=[HUM, *FOREARM])

IR = move_show(
    [SCAP, CLAV, HUM, *FOREARM, SUBSC], cam("internal"), BENT_BOX,
    rotation(IR_T, 7.2), [SUBSC], [SUBSC], IR_T, 35,
    [note("SUBSCAPULARIS", ["L3", "END"], on(SUBSC, [0.578, 0.56, 0.682]), [330, 1000], CREAM)],
    pt(SUBSC, [0.5, 0.0, 0.4]), xyz((-0.13, -0.03, 1.3)), 0.75, 2.2,
    spans=[{"part": SUBSC, "from": {**xyz((-0.166, 0.006, 1.379)), "group": 1},
            "to": {**xyz((-0.152, 0.03, 1.362)), "group": 0}, "bend": BEND}],
    clear_parts=[HUM, *FOREARM], front_of={SUBSC: [SCAP]})
# The subscapularis turns only between two fixed points at the ball (its tendon at the humeral head to just short of
# the glenoid): bent along a box span, its belly swung behind the scapula's neck and read as two pieces (Dec 25 review
# of 172). The blade stays solid; "front_of" makes anatomy.pointer_check --whole fail if the neck hides it again

FLEX = move_show(
    [SCAP, CLAV, *ARM, "Manubrium of sternum", "First rib.r", CL_DELT], cam("flexion"), ARM_BOX,
    [{"parts": ARM, "pivot": xyz(TOP), "keys": arm_keys(lambda t: track(t, FLEX_PTS), "flex", 7.0)}],
    [CL_DELT], [CL_DELT], FLEX_PTS, 90,
    [note("ANTERIOR DELTOID", ["L3", "END"], on(CL_DELT, [0.5, 0.0, 0.6]), [540, 1060], CREAM)],
    pt(HUM, ARM_PIN), xyz((-0.17, -0.02, 1.3)), 0.8, 1.8,
    spans=[span(CL_DELT, [0.5, 0.5, 1.0], [0.5, 0.5, 0.7], 0, 1, BEND)], clear_parts=ARM,
    chart_frame=[[-0.3, -0.62, 1.0], [0.02, 0.15, 1.5]])

EXT = move_show(
    [SCAP, *ARM, LAT, *RIBS], cam("extension"), [[-0.3, -0.05, 0.84], [0.06, 0.3, 1.48]],
    [{"parts": ARM, "pivot": xyz(TOP), "keys": arm_keys(lambda t: track(t, EXT_PTS), "ext", 6.8)}],
    [LAT], [LAT], EXT_PTS, 55,
    [note("LATISSIMUS DORSI", ["L3", "END"], on(LAT, [0.657, 0.766, 0.613]), [445, 285], CREAM)],
    pt(LAT, [0.5, 1.0, 0.6]), xyz((-0.15, 0.1, 1.2)), 0.8, 1.8,
    spans=[span(LAT, [0.5, 0.5, 0.92], [0.5, 0.5, 0.5], 1, 0, BEND)], ghost=RIBS, ghost_alpha=0.14, clear_parts=ARM)

SHOWS = {"abduction": ABD, "adduction": ADD, "external": ER, "internal": IR, "flexion": FLEX, "extension": EXT}
CHART = {"abduction": ["Abduction", "deltoid", "supraspinatus"], "adduction": ["Adduction", "pectoralis major"],
         "external": ["Ext. rotation", "infraspinatus"], "internal": ["Int. rotation", "subscapularis"],
         "flexion": ["Flexion", "anterior deltoid"], "extension": ["Extension", "latissimus dorsi"]}
LABEL = {"abduction": "ABDUCTION", "adduction": "ADDUCTION", "external": "EXTERNAL", "internal": "INTERNAL",
         "flexion": "FLEXION", "extension": "EXTENSION"}


def lines_of(name, i):
    """148's lines for the type, renumbered for the new order; abduction answers the hook's question first."""
    src = next(t for t in SRC["types"] if t["name"] == name)["lines"]
    rest = src[1:]
    if name == "abduction":
        rest = ["Your arm lifts out to the side.", "The supraspinatus helps start it,", "and the deltoid does most of the lifting."]
    return [f"{n(i)}, {src[0].split(', ', 1)[1]}"] + rest


# Fixed label spots (1080 x 1920, elbow and side) where place_label's pick sat on the ANATOMY ACE mark (top left)
PLACES = {"abduction": [[420, 760], 1], "adduction": [[540, 880], 1], "internal": [[560, 930], 1],  # 8 px spare: CI's
          "extension": [[510, 1185], -1]}  # Linux fonts are wider. Extension: left of the latissimus's tail (Dec 25
# review: it sat on the tail); no spot in this shot clears the muscle for the whole 376 px name, and this one overlaps
# only the tail's thin left edge. Abduction, adduction and the note boxes: the pointer_check layout (no line crosses a
# box, Dec 25)


def trial_types():
    out = [ty(name, f"{i}/6 {LABEL[name]}", CHART[name], "none", lines_of(name, i), SHOWS[name])
           for i, name in enumerate(ORDER, 1)]
    for t in out:
        if t["name"] in PLACES:
            t["label_place"] = PLACES[t["name"]]
    return out


HOOK_LINE = "Lift your arm out to the side. Which muscle helps start that?"
GRAY = [[150, 154, 162], [86, 90, 98]]  # the type shots' gray studio (anatomy/types.py BACKDROP "light") for the chart
ITEM = {
    "id": "fmt-types-172", "scene": "parts", "trial": True, "trial_of": "fmt-types-148",
    "variant": "new opening (one big shoulder lifting, try-it hook, no montage), every camera new, abduction-first "
               "order, chart on gray with bigger muscle names",
    "for": SRC["for"], "title": SRC["title"], "question": SRC["question"],
    "hook": HOOK_LINE, "hook_title": "WHICH MUSCLE HELPS START THIS?",
    "intro": SRC["intro"], "skip_intro": True,
    "hook_shows": {"lift": {"label": "?", "sound": "none", "own": True, "show": HOOK}},
    "flash": ["lift"], "flash_single": True, "flash_close": True, "flash_mystery": ["lift"],
    "types": trial_types(),
    "outro": SRC["outro"], "grid_title": SRC["grid_title"],
    "backdrop": {"chart": GRAY}, "chart_big": True,
    "why": SRC["why"], "hashtags": SRC["hashtags"], "sources": SRC["sources"], "credit": SRC["credit"],
    "send": SRC["send"], "music": SRC["music"],
    "caption_first": "Lift your arm out to the side. Which muscle helps start that? 💪",
    "caption_second": "Then all 6 basic shoulder movements, with a main muscle behind each. Which muscle leads depends on "
                      "arm position: these are the main movers.",
    "caption_follow": "More every day → @the.anatomy.ace",
    "goal": SRC["goal"], "caption_clear": True,
    "speed": 1.1, "line_gap": 0.26, "type_tail": 0.2, "outro_seconds": 0.64, "end_seconds": 1.2}

if __name__ == "__main__":
    path = BANK / "trial_shoulder.json"
    path.write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {ITEM['id']} {ITEM['title']}")
