"""Writes "Never Mix Them Up Again" #41 (fmt-types-101, radial vs ulnar deviation) into banks/types/wrist_moves.json:
a value video (a whole exam set on real 3D bones, something moving every 2-3 s, the closing chart as the study sheet),
part 3 of the movement set after "8 body movement terms" (fmt-types-08, the 52.8K study hit) and internal vs external
rotation (fmt-types-87).

    python scripts/wrist_moves_bank.py

6 parts: radial / ulnar deviation, the radius trick (and the radial pulse), the wrist abduction trap, finger abduction /
adduction, the middle-finger trap, thumb abduction vs thumb flexion. Every move is seen on the bones.

Model "forearm" (the right radius, ulna and hand, in body coordinates: x more negative toward the right side, so the
thumb is at -x; y negative to the front; z up). Points were read from the meshes (Blender, Dec 12, under the studio
lock). The atlas hand hangs with the palm forward but its fingers are curled forward about 40 degrees and the
metacarpals lean forward, so every turn here is about the PALM's own axes, not the body's:
  D, the hand's long axis: along the third metacarpal, from its base (-0.2717, -0.0134, 0.8349) to its head
     (-0.2721, -0.0363, 0.7696).
  N, the palm's normal (out of the palm, forward and a little up): perpendicular to D and to x.
A turn about N by a positive angle carries the fingertips toward +x (the pinky side), so ULNAR deviation is positive and
RADIAL negative; finger abduction is negative for the index finger and positive for the ring and little fingers.
The wrist turns about the capitate's head (-0.2647, -0.0198, 0.8547): the deviation axis runs front to back through it.
The knuckles (MCP joints) are halfway between each metacarpal's head and its proximal phalanx's base. The thumb turns at
its base, the carpometacarpal (CMC) joint, between the trapezium and the first metacarpal's base.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from study_b_bank import CARPALS, HAND, PH, study as _study  # noqa: E402
from value_b_bank import X, about, compact, move, rot  # noqa: E402
from writer_bank import BANK, pt, ty  # noqa: E402

PH.update({42: "fˈɔːɹɾi tˈuː"})
SEND = "Send this to the lab partner who mixes up radial and ulnar 📚"


def study(*args, **kw):
    file, q = _study(*args, **kw)
    return file, {**q, "goal": "study", "value": True}


# --- the palm's axes ------------------------------------------------------------------------------------------------
D = np.array([-0.2721, -0.0363, 0.7696]) - np.array([-0.2717, -0.0134, 0.8349])
D = D / np.linalg.norm(D)                      # down the hand
N = np.cross(D, X)                             # out of the palm (forward, a little up)
N = N / np.linalg.norm(N)
assert N[1] < 0 and np.cross(N, D)[0] > 0      # forward; a positive turn about N carries the fingertips to +x
WRIST = np.array([-0.2647, -0.0198, 0.8547])   # the capitate's head

FINGERS = {  # metacarpal head (its far end) and proximal phalanx base (its near end), from the meshes
    "second": ([-0.2928, -0.0357, 0.768], [-0.3011, -0.0406, 0.7707]),
    "third": ([-0.2721, -0.0363, 0.7696], [-0.2756, -0.0429, 0.7721]),
    "fourth": ([-0.2554, -0.0336, 0.7747], [-0.2542, -0.0436, 0.7769]),
    "fifth": ([-0.2392, -0.0371, 0.7808], [-0.2349, -0.0451, 0.7841]),
}
MCP = {f: (np.array(a) + np.array(b)) / 2 for f, (a, b) in FINGERS.items()}
CMC = (np.array([-0.284, -0.0251, 0.8363]) + np.array([-0.2912, -0.0307, 0.8458])) / 2  # trapezium end, 1st MC base
THUMB_DIR = np.array([-0.3109, -0.0435, 0.8099]) - np.array([-0.2912, -0.0307, 0.8458])
THUMB_DIR = THUMB_DIR / np.linalg.norm(THUMB_DIR)
THUMB_LIFT = np.cross(THUMB_DIR, N)            # a positive turn about this carries the thumb toward N: off the palm
THUMB_LIFT = THUMB_LIFT / np.linalg.norm(THUMB_LIFT)


def digit(f):
    if f == "first":
        return ["First metacarpal bone.r", "Proximal phalanx of first finger of hand.r",
                "Distal phalanx of first finger of hand.r"]
    return [f"{p} phalanx of {f} finger of hand.r" for p in ("Proximal", "Middle", "Distal")]


HAND_ONLY = [p for p in HAND if p not in ("Radius.r", "Ulna.r")]   # carpals, metacarpals, phalanges
BOX = [[-0.40, -0.11, 0.66], [-0.14, 0.04, 0.95]]                  # room for the hand to swing either way
CLOSE = [[-0.345, -0.11, 0.68], [-0.20, 0.0, 0.87]]                # the hand alone, for the finger beats


def turn(parts, axis, pivot, stops, stops2=None):
    """A rigid group turning about `axis` through `pivot`; stops are [(t, degrees)]."""
    st = lambda s: [(t, {"a": a}) for t, a in s]
    return move(parts, lambda p: about(pivot, rot(axis, p["a"])), pivot, st(stops), st(stops2) if stops2 else None)


def note(text, when, pin, place, color):
    return {"text": text, "when": list(when), "pins": [pin], "place": list(place), "color": list(color)}


RAD_C, ULN_C, WHITE = [255, 220, 120], [120, 200, 255], [235, 235, 235]   # thumb side warm, pinky side cool


def shot(parts, moves, orient, box, lit, pin, focus, zoom, notes=(), chart_t=1.6):
    s = {"model": "forearm", "parts": parts, "orient": list(orient), "frame": box, "moves": moves, "lit": list(lit),
         "pin": pin, "focus": focus, "zoom": zoom, "chart_t": chart_t}
    if notes:
        s["organ"] = {"notes": list(notes)}
    return s


THUMB_TIP = pt("Distal phalanx of first finger of hand.r", [0.5, 0.5, 0.3])
PINKY_TIP = pt("Distal phalanx of fifth finger of hand.r", [0.5, 0.5, 0.3])
MID_TIP = pt("Distal phalanx of third finger of hand.r", [0.5, 0.5, 0.3])
RADIUS_END = pt("Radius.r", [0.25, 0.3, 0.05])
ULNA_END = pt("Ulna.r", [0.6, 0.3, 0.03])
MID_HAND = pt("Third metacarpal bone.r", [0.5, 0.0, 0.5])
FRONT = (0, 0, 0)          # the palm toward us: the thumb on our left, as you see someone else's right hand
THUMB_VIEW = (0, 0, -55)   # from the thumb side and a little front, so the thumb lifting off the palm reads

# 1. radial, then ulnar deviation (the whole hand turns at the wrist; the forearm stays still)
DEVIATION = shot(HAND, [turn(HAND_ONLY, N, WRIST, [(0, 0), (0.3, 0), (1.2, -20)], [(0, -20), (1.2, 30)])], FRONT, BOX,
                 ["Radius.r", "Ulna.r"], MID_HAND, pt("Capitate bone.r", [0.5, 0.5, 0.2]), 0.75,
                 [note("THUMB SIDE", ["L0+0.8", "L1"], THUMB_TIP, [540, 1060], RAD_C),
                  note("PINKY SIDE", ["L1+0.6", "END"], PINKY_TIP, [540, 1060], ULN_C)])
# 2. the trick: the radius is the thumb-side bone (lit), and the radial pulse is felt over its far end
TRICK = shot(HAND, [turn(HAND_ONLY, N, WRIST, [(0, 0), (0.6, 0), (1.5, -20), (3.0, -20), (3.8, 0)])], FRONT, BOX,
             ["Radius.r"], RADIUS_END, RADIUS_END, 0.7,
             [note("RADIUS", ["L0+0.6", "END"], RADIUS_END, [540, 1000], RAD_C),
              note("RADIAL PULSE", ["L1+0.4", "END"], pt("Radius.r", [0.3, 0.0, 0.08]), [540, 1120], [255, 150, 150])])
# 3. the abduction trap: radial = wrist abduction, ulnar = wrist adduction; ulnar goes farther
# lines start near 0, 4.4 and 6.8 s: radial with the first, ulnar with the second, then both ranges side by side
TRAP = shot(HAND, [turn(HAND_ONLY, N, WRIST, [(0, 0), (0.4, 0), (1.4, -20), (4.4, -20), (5.3, 30), (6.7, 30),
                                               (7.3, -20), (7.6, -20), (8.6, 35)])], FRONT, BOX,
            [], MID_HAND, pt("Capitate bone.r", [0.5, 0.5, 0.2]), 0.75,
            [note("ABDUCTION", ["L0+0.8", "L1"], THUMB_TIP, [540, 1060], RAD_C),
             note("ADDUCTION", ["L1+0.6", "L2"], PINKY_TIP, [540, 1060], ULN_C),
             note("ULNAR: FARTHER", ["L2+0.6", "END"], PINKY_TIP, [540, 1060], ULN_C)])
# 4. finger abduction (the fingers spread away from the middle finger), then adduction (back together)
SPREAD = {"second": -14, "fourth": 10, "fifth": 18}
FINGER_MOVES = [turn(digit(f), N, MCP[f], [(0, 0), (0.3, 0), (1.2, a)], [(0, a), (0.9, 0)]) for f, a in SPREAD.items()]
FINGERS_SHOT = shot(HAND, FINGER_MOVES, FRONT, CLOSE, digit("second") + digit("fourth") + digit("fifth"),
                    MID_HAND, pt("Third metacarpal bone.r", [0.5, 0.5, 0.0]), 0.6,
                    [note("APART", ["L0+0.8", "L1"], pt("Proximal phalanx of fifth finger of hand.r", [0.5, 0.5, 0.5]),
                          [540, 1060], RAD_C),
                     note("TOGETHER", ["L1+0.6", "END"], pt("Proximal phalanx of fifth finger of hand.r", [0.5, 0.5, 0.5]),
                          [540, 1060], ULN_C)])
# 5. the middle-finger trap: it is the line, so a move to either side is abduction
MIDDLE = shot(HAND, [turn(digit("third"), N, MCP["third"], [(0, 0), (3.7, 0), (4.3, -12), (4.7, -12), (5.6, 12),
                                                            (6.3, 12), (7.0, 0)])], FRONT, CLOSE,
              digit("third") + ["Third metacarpal bone.r"], MID_TIP, pt("Third metacarpal bone.r", [0.5, 0.5, 0.0]),
              0.6,
              [note("THE LINE", ["L0+0.6", "L1"], MID_TIP, [540, 1060], WHITE),
               note("EITHER WAY: ABDUCTION", ["L1+0.8", "END"], MID_TIP, [540, 1060], RAD_C)])
# 6. thumb abduction (off the palm, forward) vs thumb flexion (across the palm)
def thumb_move():
    """One group: lift off the palm by "a" degrees, bend across it by "b" (keys2 starts at the flexion line)."""
    motion = lambda p: about(CMC, rot(N, p.get("b", 0.0)) @ rot(THUMB_LIFT, p.get("a", 0.0)))
    return move(digit("first"), motion, CMC, [(0, {"a": 0}), (0.3, {"a": 0}), (1.3, {"a": 45})],
                [(0, {"a": 45}), (0.7, {"a": 0, "b": 0}), (1.7, {"a": 0, "b": 35})])


THUMB = shot(HAND, [thumb_move()],
             THUMB_VIEW, CLOSE, digit("first"), THUMB_TIP, pt("First metacarpal bone.r", [0.5, 0.5, 0.3]), 0.6,
             [note("OFF THE PALM", ["L0+0.8", "L1"], THUMB_TIP, [540, 1060], RAD_C),
              note("ACROSS THE PALM", ["L1+1.0", "END"], THUMB_TIP, [540, 1060], ULN_C)])

WHY = ("Radial deviation (also called abduction of the wrist) moves the hand at the wrist toward the thumb side, the "
       "side of the radius; ulnar deviation (adduction of the wrist) moves it toward the little-finger side, the side of "
       "the ulna. Ulnar deviation normally has the larger range (about 30 to 40 degrees, against about 15 to 20 "
       "for radial deviation). The radial pulse is felt at the wrist on the thumb side, over the far end of the radius. Abduction "
       "and adduction of the fingers are measured from a line through the middle finger: abduction spreads the fingers "
       "away from it, adduction brings them back to it; the middle finger itself abducts when it moves to either side. "
       "The thumb is turned about 90 degrees from the fingers, so its movements happen in different planes: thumb "
       "abduction moves it forward, away from the palm, and thumb flexion bends it across the palm.")
WHO = ("A&P, nursing, PT, OT and kinesiology students before a practical (and anyone who's had a hand or wrist exam). "
       "They send it to the lab partner who mixes up radial and ulnar (help: each move is shown on real bones, with a "
       "trick and the exam trap), and the closing chart is a study sheet worth saving.")

ITEM = study(
    "fmt-types-101", "wrist_moves", 41, "Radial", "Ulnar",
    "Radial versus ulnar deviation. You'll never mix them up again.",
    "Radial vs ulnar deviation: 6 hand moves you'll never mix up again",
    "6 wrist and hand moves, and 2 exam traps.", [
        {**ty("deviation", "RADIAL DEVIATION", ["Radial deviation", "toward the thumb"], "none",
              ["Radial deviation. Your hand tilts at the wrist toward your thumb.",
               "Ulnar deviation tilts it toward your pinky."], DEVIATION), "label2": "ULNAR DEVIATION"},
        ty("trick", "MEMORY TRICK", ["Trick", "radius = thumb side"], "none",
           ["Memory trick: the radius is the forearm bone on your thumb side.",
            "Your radial pulse is there too, at the thumb side of your wrist."], TRICK),
        ty("trap", "EXAM TRAP", ["Exam trap", "radial = abduction"], "none",
           ["Exam trap: radial deviation is also called wrist abduction.",
            "And ulnar deviation is adduction of the wrist.",
            "And your hand tilts farther toward the pinky side."], TRAP),
        {**ty("fingers", "FINGER ABDUCTION", ["Fingers", "apart vs together"], "none",
              ["Finger abduction spreads your fingers apart.",
               "Finger adduction brings them back together."], FINGERS_SHOT), "label2": "FINGER ADDUCTION"},
        ty("middle", "MIDDLE FINGER", ["Middle finger", "the line"], "none",
           ["Middle finger. It's the line that finger spreading is measured from.",
            "Exam trap: so when it moves to either side, that's abduction."], MIDDLE),
        {**ty("thumb", "THUMB ABDUCTION", ["Thumb", "lift vs bend"], "none",
              ["Thumb abduction lifts your thumb forward, off your palm.",
               "Thumb flexion bends it across your palm.",
               "Your thumb sits turned sideways, so its moves are turned too."], THUMB), "label2": "THUMB FLEXION"},
    ], ["deviation", "fingers", "middle", "thumb"], "Which one did you have backwards?",
    WHY,
    ["https://openstax.org/books/anatomy-and-physiology-2e/pages/9-5-types-of-body-movements",
     "https://www.ncbi.nlm.nih.gov/books/NBK534779/"],
    "lofi-2",
    WHO, send=SEND, hook_title="RADIAL VS ULNAR DEVIATION", grid_title="RADIAL VS ULNAR",
    question="Radial vs ulnar deviation. Which one did you have backwards?",
    caption_first="Radial vs ulnar deviation and 5 more hand moves, shown on real bones, for your exam 🦴",
    line_gap=0.32, flash_close=True, caption_clear=True)

ITEMS = [ITEM]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
