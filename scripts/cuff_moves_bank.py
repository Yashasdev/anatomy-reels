"""Writes fmt-types-183 (banks/types/cuff_moves.json): "Your 4 rotator cuff muscles, and what each one does". The
viewer does each move on their own arm while the muscle doing it lights red on a real 3D shoulder (model "shoulder_mm",
fmt-types-148 and 172's rig) and pulls the arm bone. Not a repeat of fmt-types-48, which only named the four and
where they sit.

    python scripts/cuff_moves_bank.py

Four muscles, three moves (honest: two of them share a job):
  1. supraspinatus  start lifting the arm out to the side (it HELPS start the lift, with the deltoid: 177's wording)
  2. infraspinatus  elbow at your side, turn the forearm out (lateral rotation)
  3. teres minor    the same move: it turns the arm out too
  4. subscapularis  turn the forearm in (medial rotation); on the FRONT of the blade, seen from the front and below,
                    bent only between two fixed points at the ball, the blade solid, "front_of" (172's lessons)
The payoff (OpenStax A&P 2e 9.6): together they hold the head of the humerus in the glenoid cavity, close up on
the ball with the arm held out to the side: from behind (three lit), then a straight cut to the front (the fourth).
Sources: OpenStax 11.5 (actions, the subscapularis on the anterior scapula), 9.6 (holding the ball in the socket).
Red (the 148/177 material) only on the named muscle, by itself (the muted test read faded neighbours as ghosts);
bones white (the 183 review: only the named part lit). Amber only for the names in the closing grid.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from joints_shoulder_bank import (ARM, CLAV, FOREARM, HUM, INFRA, SCAP, SUBSC, SUPRA, TOP,  # noqa: E402
                                  arm_keys, move_show, rotation, span, stops)
from moves_sequels_bank import TAIL, types_of, view  # noqa: E402
from shoulder_trial_bank import BEND, abd_spans  # noqa: E402
from value_b_bank import compact, track, xyz  # noqa: E402
from writer_bank import BANK, CREDIT, pt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from anatomy.types import NUMBER_PH  # noqa: E402

TMIN = "Teres minor muscle.r"


def nth(i, of=4):
    return f"[{i}/{of}]({NUMBER_PH[i]})"


# ---------------------------------------------------------------------------------------------------- the moves
# 1. start lifting the arm out to the side, twice: to 30 degrees, where the blade has barely begun to turn (the
# setting phase; past it the blade would have to turn too, and this rig moves the arm alone: the blind check, Dec 28)
# Lifted once and held (the 183 review: the camera pushes in for the name and the fact; lowered, the hanging arm ran
# under the caption and the clearance lift made the picture jump up and down)
ABD_T = stops((0, 0), (0.15, 0), (1.5, 30), (7.2, 30))
# 2-4. the elbow bent to 90 at the side, the arm bone turning about its length (60 in, 25 out: inside normal range)
# (both turns finish by 5.8 s: the voiced steps are ~6.4-8 s long, so the second turn isn't cut off by the next shot)
ER_T = stops((0, 60), (0.15, 60), (1.1, -25), (1.9, -25), (2.8, 60), (3.2, 60), (4.1, -25), (4.9, -25), (5.8, 60))
# (from turned in, toward the belly, to out: from behind, the forearm swings across like a door. Started straight
# ahead, it pointed away from the camera and opened like an elbow straightening, the muted test, Dec 28. Turned 40
# out, the muscle twisted into a notch by the ball and read as torn, the fourth muted test: 25 out keeps it whole)
IR_T = stops((0, -20), (0.15, -20), (1.1, 60), (1.9, 60), (2.8, -20), (3.2, -20), (4.1, 60), (4.9, 60), (5.8, -20))
# (from 20 out: straight ahead it pointed at the camera and read as a crumpled stump, the fifth muted test; from 40
# out the forearm left the frame and the muscle slid behind the blade. 60 in, not 35: from the front a 35 turn left the forearm pointing at the camera, a stub, the fourth muted test)
ON = [(0, 1), (60, 1)]  # (the muscle's red at full the whole step, the 148/177 material: a red that brightened with
# the move read as the muscle changing colour, the fourth muted test; the 183 review: only the named muscle coloured)
ARM_BOX = [[-0.28, -0.05, 0.84], [0.0, 0.15, 1.48]]
BENT_BOX = [[-0.28, -0.22, 1.06], [0.0, 0.1, 1.48]]

SUPRA_STEP = move_show(  # (no faded deltoid: the muted test read the see-through shell as a "pink bubble")
    [SCAP, *ARM, SUPRA], view(180, 52), ARM_BOX,  # (no collarbone: from above it ran under the tag and the logo)  # (from behind and above: the whole muscle in its hollow above
    # the blade's spine, the acromion off it; from 20 deg up it was a sliver under the acromion, the 183 review)
    [{"parts": ARM, "pivot": xyz(TOP), "keys": arm_keys(lambda t: track(t, ABD_T), "abd", 7.2)}],
    [SUPRA], [SUPRA], ON, 1, [], pt(SUPRA, [0.55, 0.6, 0.5]), pt(SUPRA, [0.5, 0.5, 0.5]), 0.55, 0.9,
    spans=[sp for sp in abd_spans() if sp["part"] == SUPRA], clear_parts=[SUPRA, SCAP, *ARM])  # (chart_t
# 0.9: the grid picture part way up, so the arm fits its cell; the forearm amber as in 2-4, the muted test)

ER_SPAN_INFRA = span(INFRA, [0.1, 0.5, 0.5], [0.55, 0.5, 0.5], 1, 0, BEND)  # (bent over the outer half: over
# the outer third (172) the turn bunched into a notch, the fourth muted test;
# straight fibres ("slide") ran into the arm bone, pointer_check)
INFRA_STEP = move_show(  # (from behind, the blade face on; no see-through teres minor beside it, which
    # read as a ghost wedge, the muted test. From high above the blade read as a bowl, the second muted test)
    [SCAP, CLAV, HUM, *FOREARM, INFRA], view(165, 5), BENT_BOX,
    rotation(ER_T, 5.8), [INFRA], [INFRA], ON, 1, [], pt(INFRA, [0.5, 1.0, 0.4]),
    xyz((-0.15, 0.0, 1.3)), 0.8, 1.3, spans=[ER_SPAN_INFRA],
    clear_parts=[INFRA, HUM, *FOREARM])

TMIN_STEP = move_show(  # (2's camera: "same move again" must look the same, the muted test)
    [SCAP, CLAV, HUM, *FOREARM, TMIN], view(165, 5), BENT_BOX,
    rotation(ER_T, 5.8), [TMIN], [TMIN], ON, 1, [], pt(TMIN, [0.5, 1.0, 0.4]),
    xyz((-0.16, 0.02, 1.27)), 0.75, 1.3, spans=[span(TMIN, [0.1, 0.5, 0.5], [0.55, 0.5, 0.5], 1, 0, BEND)],
    clear_parts=[TMIN, HUM, *FOREARM])

SUBSC_STEP = move_show(
    [SCAP, HUM, *FOREARM, SUBSC], view(-15, 10), BENT_BOX,  # (from the front, a little above: from below,
    # the forearm turning in toward the belly read as a curl, the muted test; from 25 deg above, the collarbone cut
    # the muscle in two, pointer_check --whole)
    rotation(IR_T, 5.8), [SUBSC], [SUBSC], ON, 1, [], pt(SUBSC, [0.5, 0.0, 0.4]),
    xyz((-0.13, -0.03, 1.3)), 0.75, 1.3,
    spans=[{"part": SUBSC, "from": {**xyz((-0.166, 0.006, 1.379)), "group": 1},
            "to": {**xyz((-0.152, 0.03, 1.362)), "group": 0}, "bend": BEND}],
    clear_parts=[SUBSC, SCAP], front_of={SUBSC: [SCAP]})  # (no collarbone, as step 1: it ran under the 4/4 tag and
# the logo, round 8; the blade and the muscle kept clear of the captions: after the push only the upper arm bone shows,
# beside the caption, pointer_check's caption boxes guard it)

CUFF = [SUPRA, INFRA, TMIN, SUBSC]
ALL4_ABD = 30  # the arm held out to the side (the main tab, Dec 28: hanging, the arm bone ran down through the caption
# band, so the ball could never be shown large), each cuff muscle's arm end riding the arm bone (its step's span)
ALL4_STEP = move_show(  # the payoff (OpenStax 9.6): all 4 lit round the ball, close up from behind and above (the
    [SCAP, HUM, *CUFF], view(170, 35), BENT_BOX,  # supraspinatus, infraspinatus and teres minor), then a straight cut
    [{"parts": [HUM], "pivot": xyz(TOP), "keys": arm_keys(lambda t: ALL4_ABD, "abd", 7.2)}],  # to the front, where
    CUFF, CUFF, ON, 1, [], pt(SUPRA, [0.5, 0.5, 0.5]), xyz(TOP), 0.6, 1.0,  # the subscapularis joins
    spans=[*[sp for sp in abd_spans() if sp["part"] == SUPRA], ER_SPAN_INFRA, *TMIN_STEP["spans"], *SUBSC_STEP["spans"]],
    clear_parts=CUFF, no_cell=True)  # (no collarbone: from above it cut the subscapularis in two, pointer_check --whole;
# from behind and above, the blade's lower half runs off the left edge above the caption and the arm off the right;
# 30 out, not 40: the muted test read the more bent muscles as a melted lump)
# From behind, the 3 light one at a time as "3 of them" is said (the muted test counted the three lit together as one
# red blob); the subscapularis, behind the blade until the cut to the front, lit throughout
_GLOW = ALL4_STEP["organ"]["glow"][0]
ALL4_STEP["organ"]["glow"] = [
    {**_GLOW, "parts": [m], "keys": [[0, 0.1], [f"L1+{t:.2f}", 0.1], [f"L1+{t + 0.3:.2f}", 0.9], [60, 0.9]]}
    for m, t in ((SUPRA, 2.4), (INFRA, 2.9), (TMIN, 3.4))] + [{**_GLOW, "parts": [SUBSC]}]
# Round 8 (the 17th muted test: two fresh helpers counted 2 from behind, the teres minor merged into the
# infraspinatus, and the paler lit red read as "fading"; the engine draws no line between two lit muscles): each
# lit muscle gets a number as it lights (fmt-types-178's count tags, 1 2 3, the words off the lit muscles), and
# after the cut to the front the back 3 dim again, so the front's one lit muscle is the subscapularis with its 4
# (round 8b, the 18th muted test: once all 3 were lit the same red, the 2-3 boundary was gone again and 3 read as part
# of 2: the one being counted is brightest, the ones counted before settle to a lighter-than-unlit 0.35)
ALL4_SETTLE = 0.35
for g, nxt in zip(ALL4_STEP["organ"]["glow"][:3], (2.9, 3.4, None)):
    g["keys"] = g["keys"][:-1] + ([[f"L1+{nxt:.2f}", 0.9], [f"L1+{nxt + 0.3:.2f}", ALL4_SETTLE],
                                   ["L2-0.14", ALL4_SETTLE]] if nxt else [["L2-0.14", 0.9]]) + [["L2-0.1", 0.1], [60, 0.1]]
ALL4_TAGS = [(SUPRA, "1", [0.92, 0.5, 0.55], [-8, 0], 150, "L1+2.4", "L2-0.1"),  # (left of the blade, as 2: above it, the
             # number floated off any muscle and crossed the step tag's line, pointer_check)
             (INFRA, "2", [0.97, 0.5, 0.5], [-8, 0], 150, "L1+2.9", "L2-0.1"),  # (left of the blade's inner edge)
             (TMIN, "3", [0.15, 0.5, 0.6], [8, 40], 830, "L1+3.4", "L2-0.1"),  # (between the band and the arm, its line
             # well inside the band: from below its edge it ended on the 2-3 boundary, the 18th muted test)
             (SUBSC, "4", [0.95, 0.5, 0.5], [8, 0], 750, "L2+0.1", "END")]  # (right of the blade, on the front)
ALL4_STEP["organ"]["notes"] = [{"text": n, "when": [t0, t1], "pins": [pt(m, at)], "place": [540, 900],
                                "color": [255, 255, 255], "style": "tag", "offset": off,
                                **({"column": col} if col else {})}  # (a column tag: its words at that x, a hairline
                               for m, n, at, off, col, t0, t1 in ALL4_TAGS]  # to its muscle)

SHOWS = {"supra": SUPRA_STEP, "infra": INFRA_STEP, "tmin": TMIN_STEP, "subsc": SUBSC_STEP, "all4": ALL4_STEP}
# One framing per step ("steady_cam", as 182: the straight cuts of "quick_cuts" need it): [zoom, turn, body point]
CAMS = {"supra": (1.25, 0, (-0.22, 0.05, 1.21)), "infra": (0.9, 0, (-0.17, 0.0, 1.258)),
        "tmin": (0.9, 0, (-0.17, 0.0, 1.258)), "subsc": (0.97, 0, (-0.18, -0.03, 1.2746)),
        "all4": (0.53, 0, (-0.1155, 0.03, 1.33))}  # (all4: the whole back of the blade in frame, round 7 review:
# cropped at the left edge, no muscle had its own whole outline and the three read as one red mass; ~90 px right of
# centre, round 8: the 1 and 2 count tags left of the blade inside the safe area, LABEL_X)  # (each whole model,
# moving or not, between its tag (y 422) and the clearance limit (1327), so "caption_clear" never lifts it)
for _n, (_z, _t, _p) in CAMS.items():
    SHOWS[_n]["steady_cam"] = {"zoom": _z, "turn": _t, "focus": xyz(_p)}
# the supraspinatus pushed in for its name and its fact (the 183 review: at least as big as the teres minor in 3/4)
SHOWS["supra"]["steady_cam"]["push"] = [{"t": ["L2-0.35", "L2+0.35"], "zoom": 0.8, "focus": pt(SUPRA, [0.5, 0.5, 0.5])}]
# the subscapularis pushed in for its name too (round 7 review: small at its name line; round 8: "as close as the front
# of all 4"): a straight cut once the second turn-in has finished (IR_T holds turned in 4.1-4.9 s after the event, L2
# starts ~3.7), on the muscle as big as in all 4's front view, held to the end; the forearm out of shot below, the
# upper arm bone running down beside the caption (a 0.88 ease-in was all the room allowed with the whole arm in frame)
SHOWS["subsc"]["steady_cam"]["push"] = [{"t": ["L2+0.45", "L2+0.45"], "zoom": 0.5, "focus": pt(SUBSC, [0.5, 0.5, 0.5]),
                                         "cut": True}]
# all 4: from behind, then a straight cut to the front for the second line (one view can't show all 4: the
# subscapularis is on the blade's front; a turn swept the arm through the caption)
SHOWS["all4"]["steady_cam"]["push"] = [{"t": ["L2-0.1", "L2-0.1"], "turn": 180, "cut": True}]
# each grid cell framed on the shoulder (blade, ball and upper arm bone), the muscle large (the 183 review)
for _n, (_z, _p) in {"supra": (0.5, pt(SUPRA, [0.5, 0.5, 0.5])), "infra": (0.42, xyz((-0.13, 0.0, 1.35))),
                     "tmin": (0.37, xyz((-0.13, 0.0, 1.33))), "subsc": (0.37, xyz((-0.13, -0.03, 1.35)))}.items():
    # (the bottom two 0.42 -> 0.37, round 8 review: "a bit bigger, each muscle easy to see at phone size"; no hands)
    SHOWS[_n]["chart_cam"] = {"zoom": _z, "focus": _p}
    if _n != "supra":  # (round 7 review: the forearm's tips peeked into the bottom of the cells)
        SHOWS[_n]["chart_hide"] = list(FOREARM)
# In the hook montage: wider and lower, each moving arm under the big title and above the subtitle; mid-move from
# its first frame
FLASH_FRAME = {"supra": (1.55, -0.015), "infra": (1.44, 0.008), "tmin": (1.50, 0.045), "subsc": (1.43, 0.019)}  # (the
# whole model between the title (y ~600) and the clearance limit (1327), each as large as that allows (round 7
# review: the flashes were modest); the first stills had the collarbone under the
# title and the forearm on the subtitle)
FLASH_WINDOW = {"supra": [1.0, 2.0], "infra": [0.3, 1.3], "tmin": [0.3, 1.3], "subsc": [0.3, 1.3]}
for _n, (_z, _f) in FLASH_FRAME.items():  # (all4 isn't in the hook)
    SHOWS[_n].update(flash_zoom=_z, flash_drop=_f, flash_window=FLASH_WINDOW[_n])

# ---------------------------------------------------------------------------------------------------- the words
PH = {"supra": "[supraspinatus](sˌuːpɹəspaɪnˈeɪɾəs)", "infra": "[infraspinatus](ˌɪnfɹəspaɪnˈeɪtəs)",
      "teres": "[teres](tˈɛɹiːz)", "subsc": "[subscapularis](sˌʌbskæpjʊlˈɛɹɪs)", "delt": "[deltoid](dˈɛltɔɪd)"}
LINES = {
    "supra": [f"{nth(1)}, start lifting your arm out to the side.", f"Your {PH['supra']}, on top of the blade, helps start it.",
              "It's the rotator cuff muscle that [tears](tˈɛɹz) most often."],
    "infra": [f"{nth(2)}, elbow at your side, turn your forearm out.", f"That's your {PH['infra']}.",
              "It's on the back of your shoulder blade."],  # (each caption a phrase by itself, the 183 review)
    "tmin": [f"{nth(3)}, same move again: elbow in, turn it out.",
             f"Your {PH['teres']} minor muscle, on the blade's outer edge, turns it out too.",
             "So two of the four share one job."],
    "subsc": [f"{nth(4)}, from the front: turn your forearm in, toward your belly.",  # (the camera turns to the
              # front: the muted test read the in-turn as the same move from the other side)
              f"Of the 4, only your {PH['subsc']} turns it in.", "It's on the front of your shoulder blade."],
    "all4": ["All 4 hold the ball of your arm bone in its socket. From behind, you see 3.",  # (OpenStax 9.6, the
             f"The fourth, your {PH['subsc']}, is on the front."],  # payoff; the main tab: behind, then the front; the
    # muted test never counted 3 when the line only said "All 4")
}
CHART = {  # (chart_lead, as 181 and 182): the muscle big in amber, its move, where it sits; the muscle red in each cell
    "supra": ["1/4 SUPRASPINATUS", "SUPRASPINATUS", "Helps start the lift", "Top of the blade"],
    "infra": ["2/4 INFRASPINATUS", "INFRASPINATUS", "Turns your arm out", "Back of the blade"],
    "tmin": ["3/4 TERES MINOR", "TERES MINOR", "Turns it out too", "Outer edge of the blade"],  # (full size)
    "subsc": ["4/4 SUBSCAPULARIS", "SUBSCAPULARIS", "Turns your arm in", "Front of the blade"],
    "all4": ["ALL 4 TOGETHER", "ALL 4", "Hold the ball in its socket"],  # ("no_cell": not in the grid)
}
PLACES = {k: [[150, 410], 1] for k in SHOWS}
WHY = ("OpenStax A&P 2e 11.5: the tendons of the subscapularis, supraspinatus, infraspinatus and teres minor form the "
       "rotator cuff; the supraspinatus abducts the arm (with the deltoid: it helps start the lift), the infraspinatus "
       "and the teres minor laterally rotate it, and the subscapularis, which originates on the anterior scapula, "
       "medially rotates it. 9.6: the rotator cuff muscles hold the head of the humerus in position within the glenoid "
       "cavity. OrthoInfo (AAOS), Rotator Cuff Tears: most tears occur in the supraspinatus tendon. Kenhub: the "
       "subscapularis is the only medial rotator among the rotator cuff muscles.")
OPENSTAX = ["https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs",
            "https://openstax.org/books/anatomy-and-physiology-2e/pages/9-6-anatomy-of-selected-synovial-joints",
            "https://www.orthoinfo.org/en/diseases--conditions/rotator-cuff-tears/",
            "https://www.kenhub.com/en/library/anatomy/subscapularis-muscle"]
ITEM = {
    "id": "fmt-types-183", "scene": "parts",
    "for": "A&P, nursing, PT and kinesiology students (and anyone whose shoulder hurts at the gym): the four rotator cuff "
           "muscles by what each one does, each move done on your own arm while that muscle lights up and pulls the "
           "arm bone. fmt-types-48 only named them; the closing grid is the save sheet.",
    "title": "Your 4 rotator cuff muscles, and what each one does",
    "question": "Which of the 4 moves was hardest to feel?",
    "hook": "Your rotator cuff is 4 muscles that hold your shoulder in. Try each one.",  # (3 caption rows)
    "hook_title": "4 MUSCLES KEEP YOUR SHOULDER IN PLACE",  # (the muted test: "hold your arm in" read as "keep it
    # tucked in"; hook A of 3 in the sample package)
    "intro": "Here are your 4 rotator cuff muscles.", "skip_intro": True,
    "flash": ["infra", "supra", "tmin", "subsc"], "flash_close": True, "hook_cuts": True,  # (the 183 review: open
    # on the biggest muscle, already turning; straight cuts, no smear)
    "flash_mystery": ["infra", "supra", "tmin", "subsc"], "caption_phrases": True,
    "hook_marks": False,  # (the 182 review: the hook's "?" reads as a speck and the voice already asks)
    "chart_lead": True, "chart_lead_fit": True, "chart_lead_even": True, "chart_low_centred": True, "chart_lead_rank": [6, 10],
    "hook_caption_y": 1470, "caption_y": 1470,
    "tags_off_model": True, "no_leaders": True, "grid_title_clear_mark": True,
    "types": [{**t, **({"tail": 0.8} if t["name"] == "infra" else {"tail": 1.2} if t["name"] == "all4" else {})}
              for t in types_of(CHART, LINES, SHOWS, PLACES)],  # (all4: the front view held after its turn)
    # (2/4's words got shorter, the muted test: its step held on so the second turn back (to 5.8 s) finishes and holds
    # before the cut)
    "outro": ["Send this to the friend whose bench press is all ego and no rotator cuff."],  # (the main tab's pick)
    "grid_title": "4 ROTATOR CUFF MUSCLES", "why": WHY,
    "hashtags": ["#anatomy", "#anatomyandphysiology", "#rotatorcuff", "#physicaltherapy", "#nursingstudent"],
    "sources": OPENSTAX, "credit": CREDIT,
    "send": "Send this to the friend whose bench press is all ego and no rotator cuff 🏋️", "music": "lofi-3",
    "caption_first": "Your rotator cuff is 4 muscles that hold your shoulder in. Try each one 💪",
    "caption_second": "Supraspinatus helps start lifting your arm out to the side, infraspinatus and teres minor turn "
                      "it out, subscapularis turns it in. From OpenStax A&P 11.5 and 9.6.",
    "quick_cuts": True,  # (straight cuts, each caption with its shot: the 182 render review's rule, no blank frames)
    **TAIL, "outro_seconds": 0.0, "end_seconds": 3.0}  # (a straight cut into the study sheet, held 3 s after the send line)

if __name__ == "__main__":
    path = BANK / "cuff_moves.json"
    path.write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {ITEM['id']} {ITEM['title']}")
