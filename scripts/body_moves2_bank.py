"""Writes fmt-types-182 (banks/types/body_moves_2.json), the sequel to fmt-types-08 ("8 body movement terms, shown on
real bones": supination/pronation, flexion/extension, abduction/adduction, medial/lateral rotation, dorsiflexion/
plantar flexion, inversion/eversion, circumduction, opposition). This one teaches the moves 08 skipped, all OpenStax A&P
9.5 terms a viewer can do: protraction/retraction and elevation/depression, on the jaw AND the shoulder blade (the
same words on two bones), the spine's lateral flexion and rotation, and opposition's partner, reposition.
(Hyperextension is left out: OpenStax defines it as abnormal or excessive extension, an injury word, not a move.)

    python scripts/body_moves2_bank.py

Seven opposite pairs, top to bottom, in 08's pair format: the yellow label names the first move ("label") and switches
to its opposite on line 2 ("label2"); each moving part's "keys2" play from line 2 (anatomy/types.py paired()). The
moving bone is amber; no muscles. Each line names the move as it happens, so a viewer can do it along. The rigs are
the ones built for fmt-types-174/175 (jaw, shoulder blade), 167 (spine) and 170 (thumb).
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from moves_sequels_bank import (LEFT, TAIL, TRUNK_BEND, TRUNK_TURN, spine_moves, TRUNK_JOINTS,  # noqa: E402
                                TRUNK_ROWS, types_of, view)
from moves_set3_bank import (DEPR, ELEV, FWD_J, G_BOX, G_NECK, JAW, NECK_BONES, OPEN, PROT, REST_G, RETR, SHUT,  # noqa: E402
                             SKULL_B, jaw_moves, lifted_moves)
from moves_set3_bank import BACK_BONES, GIRDLE_BONES  # noqa: E402
from thumb_moves_bank import ARM as FOREARM, OPP, REST as T_REST, THUMB, PINKY, thumb_moves  # noqa: E402
from value_b_bank import Y, compact, xyz  # noqa: E402
from wrist_moves_bank import HAND_ONLY  # noqa: E402
from writer_bank import BANK, CREDIT, pt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from anatomy.types import NUMBER_PH  # noqa: E402

GO, HOLD = 0.15, 1.0  # each move starts this long after its line starts and takes this long, then holds
SLOW = 1.7  # fmt-types-182's jaw, spine and thumb moves (the 182 review: slower than HOLD, the grid's spare
# seconds given to the moves; the blades take BLADE_HOLD)
POSE = 0.3  # each finished pose held this long before the next line or the cut (plan()'s "line_min")


def nth(i, of):
    """The step count shown "i/7" and said as the number (anatomy.types voices "[i/N](number)")."""
    return f"[{i}/{of}]({NUMBER_PH[i]})"


def two(rest, a, b, hold=HOLD):
    """A pair's stops: rest -> a on line 1 ("keys"), then a -> b from line 2's start ("keys2"). Each holds after its
    last stop; the first must end before line 2 starts (paired() appends keys2 at the switch, so a later hold stop
    put the keys out of order and the second move never played: the muted test, Dec 28)."""
    return [(0, rest), (GO, rest), (GO + hold, a)], [(0, a), (GO, a), (GO + hold, b)]


def paired_moves(build, rest, a, b, hold=HOLD):
    """build(stops) -> moves; the second move's keys ride along as each part's "keys2"."""
    s1, s2 = two(rest, a, b, hold)
    m1, m2 = build(s1), build(s2)
    assert [m["parts"] for m in m1] == [m["parts"] for m in m2]
    return [{**x, "keys2": y["keys"]} for x, y in zip(m1, m2)]


def amber(show, parts):
    show["organ"] = {"tissue": {p: "amber" for p in parts}, "notes": []}
    return show


# ---------------------------------------------------------------------------------------------------- the jaw
JAW_FRAME = [[-0.08, -0.1, 1.49], [0.08, 0.06, 1.67]]


def jaw_step(rest, a, b, orient, focus, zoom):
    return amber({"model": "jaw_mm", "parts": [*[b for b in SKULL_B if b != "Hyoid bone"], *JAW], "orient": list(orient), "frame": JAW_FRAME,
                  "moves": paired_moves(jaw_moves, rest, a, b, SLOW), "pin": pt("Mandible", [0.5, 0.0, 0.2]),
                  "focus": xyz(focus), "zoom": zoom, "chart_t": GO + SLOW, "clear_parts": ["Mandible"]}, ["Mandible"])


JAW_OPEN = jaw_step(SHUT, OPEN, SHUT, view(30, -4), (-0.01, -0.06, 1.53), 0.62)    # a three-quarter front view: the mouth opens
JAW_FWD = jaw_step(SHUT, FWD_J, SHUT, view(90, 5), (-0.03, -0.04, 1.55), 0.85)  # from the side: the chin slides forward and back


# ---------------------------------------------------------------------------------------------------- the shoulder blade
# The muted test's weakest clips (Dec 28): the full normal range, slower. The collarbone at the breastbone moves about
# 45 deg up and 10 down (Physiopedia, "Sternoclavicular Joint"; Kenhub: 40 deg elevation-depression in all) and about
# 35 deg forward-back in all (Kenhub, GPnotebook). fmt-types-174/175's stops (18/-8, 24/-10) were kept small for their
# muscles (the rhomboid minor met the blade); 182 shows no muscles. Local stops, so 174/175 render as before.
ELEV2, DEPR2, PROT2, RETR2 = {"elev": 30}, {"elev": -10}, {"prot": 20}, {"prot": -14}
BLADE_HOLD = 2.4  # each blade move takes this long (the jaw, spine and thumb take SLOW): the 182 review, the blade
# moves (the muted helpers' hardest) slowest (1.4 s before)
CRANIUM = {"Occipital bone", "Parietal bone.l", "Parietal bone.r", "Temporal bone.l", "Temporal bone.r"}  # left out
# of the blade steps (the 182 review): from behind, the skull cap sat over the ANATOMY ACE mark for the whole step, and
# framing it below the mark shrank the blade, the muted test's weakest clip; the neck (C1 up) still shows which way is up


def blade_step(rest, a, b, orient, box, focus, zoom, bones=None):
    return amber({"model": "scapula_mm", "parts": [*[b for b in (bones or BACK_BONES) if b not in CRANIUM], *GIRDLE_BONES],
                  "orient": list(orient),
                  "frame": box, "moves": paired_moves(lifted_moves, rest, a, b, BLADE_HOLD),
                  "pin": pt("Scapula.r", [0.45, 1.0, 0.45]), "focus": xyz(focus), "zoom": zoom,
                  "chart_t": GO + BLADE_HOLD, "clear_parts": ["Scapula.r", "Clavicle.r"]},
                 ["Scapula.r", "Clavicle.r"])


BLADE_UP = blade_step(REST_G, ELEV2, DEPR2, view(170, 8), G_NECK, (-0.08, 0.06, 1.42), 0.9, bones=NECK_BONES)  # from behind
BLADE_FWD = blade_step(REST_G, PROT2, RETR2, view(150, 55), G_BOX, (-0.1, 0.04, 1.33), 0.85)  # from behind and above
BLADE_UP["parts"] = [b for b in BLADE_UP["parts"] if b != "Humerus.r"]
BLADE_UP["moves"] = [m for m in ({**m, "parts": [b for b in m["parts"] if b != "Humerus.r"]} for m in BLADE_UP["moves"])
                     if m["parts"]]  # (the render review: the hanging arm bone ran
# down through the captions, to ~1610 px; moving the shot up the ~115 px free under the mark couldn't clear it, and
# zooming out would shrink the blade. As in its hook shot, the blade, collarbone and neck show the shrug)


# ---------------------------------------------------------------------------------------------------- the spine
VERTEBRAE = [f"Vertebra {s}{i}" for s, n in (("L", 5), ("T", 12)) for i in range(1, n + 1)]


def spine_step(axis, shares, a, b, orient, zoom):
    def build(stops):
        return spine_moves(TRUNK_ROWS, TRUNK_JOINTS, shares, axis, stops)[0]
    rows = ["Sacrum", "Coccyx", "Hip bone.r", "Hip bone.l", *[x for row in TRUNK_ROWS for x in row]]
    return amber({"model": "trunk_mm", "parts": rows, "orient": list(orient), "frame": [[-0.14, -0.13, 0.80], [0.14, 0.1, 1.64]],
                  "moves": paired_moves(build, 0, a, b, SLOW), "pin": xyz((-0.05, 0.05, 0.98)), "focus": xyz((0, 0, 1.13)),
                  "zoom": zoom, "chart_t": GO + SLOW, "clear_parts": ["Sacrum", "Hip bone.r", "Hip bone.l",  # (the ribs turn
                                                                   *[x for row in TRUNK_ROWS for x in row]]},  # and lean too)
                 VERTEBRAE)


SPINE_SIDE = spine_step(Y, TRUNK_BEND, -27, 27, view(180, 4), 1.55)  # from behind: -Y leans to the right, then the left
SPINE_TURN = spine_step(LEFT, TRUNK_TURN, 30, -30, view(0, 35), 1.6)  # from the front and above, hips still: most of the
# turn in the chest (TRUNK_TURN, as fmt-types-167 and 178), the lower back hardly turning


# ---------------------------------------------------------------------------------------------------- the thumb
THUMB_STEP = amber({"model": "arm_mm", "parts": [*FOREARM, *HAND_ONLY], "orient": list(view(25, 8)),
                    "frame": [[-0.36, -0.13, 0.68], [-0.19, 0.01, 0.88]],
                    "moves": paired_moves(lambda s: thumb_moves(s, THUMB + PINKY), T_REST, OPP, T_REST, SLOW),
                    "pin": pt("Distal phalanx of first finger of hand.r", [0.5, 0.5, 0.3]),
                    "focus": xyz((-0.282, -0.045, 0.79)), "zoom": 0.85, "chart_t": GO + SLOW, "clear_parts": HAND_ONLY},
                   THUMB)

# ---------------------------------------------------------------------------------------------------- the item
SHOWS = {"jaw_open": JAW_OPEN, "jaw_fwd": JAW_FWD, "blade_up": BLADE_UP, "blade_fwd": BLADE_FWD,
         "spine_side": SPINE_SIDE, "spine_turn": SPINE_TURN, "thumb": THUMB_STEP}
# Each step's camera held for its whole shot ("steady_cam": render/types_scene.py "steady cam"), so the second move is
# as big as the first (the push-in shrank the spine's), the model low with its step tag in the clear space above it
# and the ANATOMY ACE mark clear (the 182 review): [zoom, turn, body point]
CAMS = {"jaw_open": (1.04, 0, (-0.01, -0.03, 1.6095)), "jaw_fwd": (1.29, 0, (-0.03, 0.0, 1.624)),
        "blade_up": (1.12, 0, (-0.08, 0.06, 1.404)), "blade_fwd": (0.92, 0, (-0.1, 0.04, 1.368)),  # (blade_fwd 0.026
        # lower, so the shot sits ~45 px higher: the arm bone's end off the captions, the render review; 0.04, ~70 px,
        # put the top of the neck on the ANATOMY ACE mark: pointer_check's "logo" box)
        "spine_side": (1.5, 0, (0.0, 0.0, 1.178)), "spine_turn": (1.2, 0, (0.0, 0.0, 1.211)),
        "thumb": (0.92, 0, (-0.266, -0.045, 0.807))}  # (each moving part's whole range stays above the caption band,
# so "caption_clear" never has to lift the shot: its lift, eased per shot, ate most of the shrug and the jaw's drop)
for _n, (_z, _t, _p) in CAMS.items():
    SHOWS[_n]["steady_cam"] = {"zoom": _z, "turn": _t, "focus": xyz(_p)}
FLASH_FRAME = {"jaw_open": (1.95, 0.13), "spine_side": (1.45, 0.1)}  # (the 182 review: the
# title off every bone, not just the moving one: "tags_off_model" fails the hook title over any of the model)
SHOWS["jaw_open"]["flash_window"] = [1.95, 3.0]  # the hook's first shot: the mouth wide open, closing from frame 0
for _n, (_z, _f) in FLASH_FRAME.items():  # in the hook montage: wider and lower, so each moving bone clears the big title
    SHOWS[_n].update(flash_zoom=_z, flash_drop=_f)  # (the first stills: the title sat on the clavicle, spine and hand)
# The hook's thumb shot: the hand from the wrist down (the forearm ran straight up behind the whole title)
THUMB_HOOK = {**{k: v for k, v in THUMB_STEP.items() if k not in ("steady_cam", "chart_t")},
              "parts": list(HAND_ONLY), "flash_zoom": 1.05, "flash_drop": 0.026,  # (the hand ~700 px: the review)
              "hook_q": {"offset": [-80, 10], "hold": True}}  # the "?" beside the thumb tip where the shot starts, in
# the clear space left of the hand (riding the tip, it crossed the palm onto the other bones)
SHOWS["spine_side"]["hook_q"] = {"offset": [120, -40]}  # the "?" right of the spine, off the hip bone
# The hook's shrug: the step's own show now (its arm bone left out of both, the render review), framed as the hook's
# trimmed shot was
BLADE_UP.update(flash_zoom=1.7, flash_drop=0.04)
PH = {"pro": "[protraction](pɹoʊtɹˈækʃən)", "re": "[retraction](ɹɪtɹˈækʃən)", "dep": "[depression](dɪpɹˈɛʃən)",
      "elev": "[elevation](ˌɛlɪvˈeɪʃən)", "lat": "[lateral](lˈæɾɚɹəl)", "opp": "[opposition](ˌɑːpəzˈɪʃən)",
      "rep": "[reposition](ˌɹiːpəzˈɪʃən)"}
def cap(ph):
    """"[word](ipa)" with the word capitalised, for a line that starts with it."""
    return ph[0] + ph[1].upper() + ph[2:]


LINES = {  # the same words back to back: the jaw, then the shoulder blade (the exam trap the hook names)
    "jaw_open": [f"{nth(1, 7)}, open your mouth: {PH['dep']}.", f"{cap(PH['elev'])}: close it."],
    "blade_up": [f"{nth(2, 7)}, shrug your shoulders up: {PH['elev']}.", f"{cap(PH['dep'])}: drop them. Same words as your jaw."],
    "jaw_fwd": [f"{nth(3, 7)}, jaw forward: {PH['pro']}.", f"{cap(PH['re'])}: pull it back."],
    "blade_fwd": [f"{nth(4, 7)}, shoulders forward: {PH['pro']}.", f"{cap(PH['re'])}: squeeze them back. Same words again."],
    "spine_side": [f"{nth(5, 7)}, bend to the side: {PH['lat']} flexion.", f"{cap(PH['lat'])} flexion, other side."],
    "spine_turn": [f"{nth(6, 7)}, hips still, turn: rotation.", "Rotation, the other way."],
    "thumb": [f"{nth(7, 7)}, thumb to pinky: {PH['opp']}.", f"{cap(PH['rep'])}: back beside your hand."],
}
# The grid ("chart_lead" + "chart_lead_fit", as 181's): the pair big in amber (the jaw's and the blade's share one
# headline across both cells), the move, the bone that does it. The end screen is the study sheet by itself.
CHART = {"jaw_open": ["1/7 DEPRESSION", "ELEVATION &\nDEPRESSION", "Close & open", "Jaw"],
         "blade_up": ["2/7 ELEVATION", "ELEVATION &\nDEPRESSION", "Shrug & drop", "Shoulder blades"],
         "jaw_fwd": ["3/7 PROTRACTION", "PROTRACTION &\nRETRACTION", "Forward & back", "Jaw"],
         "blade_fwd": ["4/7 PROTRACTION", "PROTRACTION &\nRETRACTION", "Forward & back", "Shoulder blades"],
         "spine_side": ["5/7 SIDE BEND", "LATERAL\nFLEXION", "Bend side to side", "Spine"],
         "spine_turn": ["6/7 ROTATION", "ROTATION", "Turn, hips still", "Spine"],
         "thumb": ["7/7 OPPOSITION", "OPPOSITION\nREPOSITION", "Thumb to pinky", "Thumb"]}
CHART_KEEP = {"thumb": 0.58}  # the grid picture's top only: the thumb and pinky without the long forearm, so the moving
# bones are bigger in the cell (the shrug's arm bone, which blade_up's 0.7 cut off, is left out of its shots now)
SECOND = {"jaw_open": "ELEVATION", "jaw_fwd": "RETRACTION", "blade_up": "DEPRESSION", "blade_fwd": "RETRACTION",
          "spine_side": "LATERAL FLEXION", "spine_turn": "ROTATION", "thumb": "REPOSITION"}
PLACES = {**{k: [[150, 410], 1] for k in SHOWS}, "blade_up": [[590, 440], 1], "blade_fwd": [[505, 420], 1],
          "thumb": [[560, 420], 1]}  # in the clear space above the model ("tags_off_model": off every bone); the blades'
# and the thumb's to the right, clear of the skull and the forearm
WHY = ("All OpenStax A&P 2e section 9.5 terms. Protraction and retraction are anterior-posterior movements of the "
       "scapula or mandible: the lower jaw pushed forward and pulled back; the shoulder moved forward, and the scapula "
       "pulled back toward the spine. Elevation and depression are upward and downward movements of the scapula or "
       "mandible: closing the mouth elevates the lower jaw, opening it depresses it; a shrug elevates the shoulder "
       "blade. Lateral flexion is bending the neck or trunk toward the right or left side. Rotation of the vertebral "
       "column turns it about its long axis (most of the trunk's turn happens in the thoracic spine; the lumbar spine "
       "turns very little). Opposition brings the tip of the thumb to the tip of a finger; reposition returns the thumb "
       "to its anatomical position next to the index finger.")
OPENSTAX = "https://openstax.org/books/anatomy-and-physiology-2e/pages/9-5-types-of-body-movements"
ITEM = {
    "id": "fmt-types-182", "scene": "parts",
    "for": "A&P, nursing, PT and kinesiology students who learned the basic movement terms (fmt-types-08) and get "
           "caught by the special ones: the same words (protraction/retraction, elevation/depression) on the jaw and "
           "the shoulder blade. Seven opposite pairs, each done on a real 3D bone as it is named, so they can do them "
           "along; the closing grid is the save sheet. They send it to their study partner.",
    "title": "7 moves you do every day, and their names",
    "question": "Shrugging is elevation. What's opening your mouth?",
    "hook": "You do these 7 moves every day. Do you know their names?",
    "hook_title": "7 MOVES YOU DO EVERY DAY", "hook_title_scale": 0.981,  # (hook C, picked Dec 28; no "part 2"
    # anywhere: a stranger mustn't feel late. 102 px is the biggest that keeps it on 2 lines inside x 120-960)
    "intro": "Here are 7 pairs of body moves.", "skip_intro": True,
    "flash_mystery": ["jaw_open", "blade_up", "spine_side", "thumb_hook"],  # (the hook asks their names: "?" in it)
    "hook_marks": False,  # (the render review: the "?" read as specks on the chin and the blade, and the voice and
    # subtitle already ask the question: no marks in the hook at all)
    "flash": ["jaw_open", "blade_up", "spine_side", "thumb_hook"], "flash_close": True,  # (each framed by FLASH_FRAME;
    # frame 0 is the mouth already wide open and closing: an action from the first frame)
    "chart_lead": True, "chart_lead_fit": True,
    "hook_caption_y": 1470, "caption_y": 1470,  # (every caption low: the model sits lower, its tag above it)
    "tags_off_model": True, "no_leaders": True, "grid_title_clear_mark": True,  # (the 182 review: the amber part is
    # what moves, so a leader only crossed the model; the grid title touched the ANATOMY ACE mark)
    "types": [{**t, "label2": SECOND[t["name"]], "line_min": GO + (BLADE_HOLD if t["name"].startswith("blade") else SLOW) + POSE,
               **({"chart_keep": CHART_KEEP[t["name"]]} if t["name"] in CHART_KEEP else {}),
               **({"chart_rotate": 180} if t["name"] == "thumb" else {})}  # (the hand hangs fingers down: turned
              # over in the grid, so keeping the picture's top keeps the hand, not the forearm)
              for t in types_of(CHART, LINES, SHOWS, PLACES)],
    "outro": ["Send this to the friend who shrugs at every exam question."],
    "grid_title": "7 MOVES YOU DO EVERY DAY", "why": WHY,
    "hashtags": ["#anatomy", "#anatomyandphysiology", "#nursingstudent", "#physicaltherapy", "#premed"],
    "sources": [OPENSTAX], "credit": CREDIT,
    "send": "Send this to the friend who shrugs at every exam question 🤷", "music": "lofi-3",
    "caption_first": "7 moves you do every day. Do you know their names? 🤷",
    "caption_second": "Protraction/retraction and elevation/depression work on the jaw AND the shoulder blade. Plus "
                      "lateral flexion, rotation and reposition. All from OpenStax A&P 9.5.",
    "quick_cuts": True,  # (the render review: straight cuts between steps, no blank whip, each caption up with its shot)
    **TAIL, "outro_seconds": 0.0, "end_seconds": 2.6}  # (no pull back into a speck before the study sheet: a straight
# cut. The sheet ~6 s, the send line up to the last frame; the 182 review gave its spare seconds to slower moves, each
# holding its finished pose (SLOW, BLADE_HOLD, POSE), so the value video stays over the studio's 45 s)

_thumb = next(t for t in ITEM["types"] if t["name"] == "thumb")
ITEM["hook_shows"] = {"thumb_hook": {"label": _thumb["label"], "show": THUMB_HOOK, "sound": _thumb.get("sound", "none"),
                                     "trim": "thumb"}}

if __name__ == "__main__":
    path = BANK / "body_moves_2.json"
    path.write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {ITEM['id']} {ITEM['title']}")
