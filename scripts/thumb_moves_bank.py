"""Writes fmt-types-170 ("6 moves of your thumb") into banks/types/thumb_moves.json: set 1 of the Dec 23 research
sprint (~/.anatomy-studio/priority.md), in the mold of fmt-types-148 (the shoulder movements): every movement numbered
"i/6", the thumb really moving on the bones, the viewer trying each one, the closing grid as the study sheet. The thumb
has no muscles in our models, so this one names the movements only (the brief asks for no muscles here).

    python scripts/thumb_moves_bank.py

Model "arm_mm" (the right arm's bones in body coordinates; only the forearm and hand bones are shown). Its hand is the
same mesh as the "forearm" model, so the palm's axes of scripts/wrist_moves_bank.py hold: N out of the palm, the thumb
turning at its base (the CMC, saddle, joint between the trapezium and the first metacarpal). The thumb sits turned about
90 degrees from the fingers, so its movements are named in its own planes:
  flexion / extension: in the plane of the palm, across it toward the little finger / back out to the side
  abduction / adduction: square to the palm, forward off it / back to it
  opposition / reposition: the thumb turning to meet the little finger's tip (the little finger curls to meet it) / back
Joint centres were read from the meshes (the arm_mm dump, Dec 23): each is halfway between one bone's far end and the
next bone's near end.
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from joints_shoulder_bank import n  # noqa: E402
from moves_sequels_bank import OPENSTAX_MOVES, TAIL, types_of, view  # noqa: E402
from value_b_bank import X, about, compact, keys_t, rot, smooth, xyz  # noqa: E402
from wrist_moves_bank import CMC, HAND_ONLY, N, THUMB_DIR, THUMB_LIFT, note  # noqa: E402
from writer_bank import BANK, CREDIT, pt  # noqa: E402

MC1, P1, D1 = ("First metacarpal bone.r", "Proximal phalanx of first finger of hand.r",
               "Distal phalanx of first finger of hand.r")
P5, M5, D5 = (f"{k} phalanx of fifth finger of hand.r" for k in ("Proximal", "Middle", "Distal"))
THUMB = [MC1, P1, D1]
PINKY = [P5, M5, D5]
mid = lambda a, b: (np.array(a) + np.array(b)) / 2  # noqa: E731
MCP1 = mid([-0.3136, -0.0484, 0.8152], [-0.3129, -0.0483, 0.8112])
IP1 = mid([-0.3261, -0.06, 0.7881], [-0.3243, -0.0641, 0.7888])
MCP5 = mid([-0.2384, -0.0398, 0.7842], [-0.2341, -0.0437, 0.782])
PIP5 = mid([-0.2339, -0.057, 0.7524], [-0.2334, -0.0584, 0.7514])
DIP5 = mid([-0.2287, -0.0706, 0.7362], [-0.2308, -0.0708, 0.734])
TIP1 = np.array([-0.3327, -0.0714, 0.7694])   # the thumb's pad, at its tip
TIP5 = np.array([-0.2294, -0.0823, 0.7248])   # the little finger's pad, at its tip
FX = -X                                       # a finger's bend: + about -X curls its tip toward the palm side


def thumb_pose(p):
    """4x4 poses of the thumb's bones: a lifts it off the palm, b swings it across the palm (- out to the side), s spins
    it about its own length, m and i bend its two outer joints. The little finger curls by k (0 to 1)."""
    rc = rot(N, p.get("b", 0)) @ rot(THUMB_LIFT, p.get("a", 0)) @ rot(THUMB_DIR, p.get("s", 0))
    mc = about(CMC, rc)
    pp = mc @ about(MCP1, rot(N, p.get("m", 0)))
    dd = pp @ about(IP1, rot(N, p.get("i", 0)))
    k = p.get("k", 0)
    p5 = about(MCP5, rot(FX, 48 * k))
    m5 = p5 @ about(PIP5, rot(FX, 54 * k))
    d5 = m5 @ about(DIP5, rot(FX, 24 * k))
    return {MC1: mc, P1: pp, D1: dd, P5: p5, M5: m5, D5: d5}


PIVOTS = {MC1: CMC, P1: MCP1, D1: IP1, P5: MCP5, M5: PIP5, D5: DIP5}
REST = {}
FLEX = {"b": 38, "m": 18, "i": 22}
EXT = {"b": -24, "i": -8}
ABD = {"a": 50}
OPP = {"a": 21.8, "b": 62.1, "s": -7.9, "m": 16.9, "i": 4.4, "k": 1.0}   # solved: the pads meet (1 mm), 28 mm clear of the other fingers


def blend(p, q, t):
    keys = set(p) | set(q)
    return {k: p.get(k, 0) + (q.get(k, 0) - p.get(k, 0)) * t for k in keys}


def posed(stops):
    """stops [(t, pose)] -> pose at time t, easing from one stop to the next and resting on each."""
    def at(t):
        if t <= stops[0][0]:
            return stops[0][1]
        for (t0, a), (t1, b) in zip(stops, stops[1:]):
            if t <= t1:
                return blend(a, b, smooth((t - t0) / (t1 - t0)))
        return stops[-1][1]
    return at


def swings(rest, peak, starts=(0.3, 3.8), out=1.1, back=1.0):
    """As moves_sequels_bank.swings, for whole poses: rest -> peak at each start, back before the next, the last holds."""
    pts = [(0, rest)]
    for t, nxt in zip(starts, [*starts[1:], None]):
        pts += [(t, rest), (round(t + out, 2), peak)]
        if nxt:
            pts += [(round(nxt - back - 0.3, 2), peak), (round(nxt - 0.3, 2), rest)]
    return pts


def thumb_moves(stops, bones=THUMB):
    at = posed(stops)
    end = stops[-1][0]
    return [{"parts": [b], "pivot": xyz(PIVOTS[b]),
             "keys": keys_t(lambda t, b=b: thumb_pose(at(t))[b], end, PIVOTS[b], np.eye(3))} for b in bones]


def end_of(point, bone, pose):
    """Where a point on a moving bone ends up in `pose` (a note's pin stays with the resting pose)."""
    m = thumb_pose(pose)[bone]
    return xyz(m[:3, :3] @ point + m[:3, 3])


ARM = ["Radius.r", "Ulna.r"]
BOX = [[-0.36, -0.13, 0.68], [-0.19, 0.01, 0.88]]   # the hand, with room for the thumb either way
CREAMC, WHITE = [255, 220, 120], [235, 235, 235]
FOCUS = xyz((-0.282, -0.045, 0.79))


THUMB_TIP = pt(D1, [0.5, 0.5, 0.3])                  # the yellow label rides the moving thumb
HAND_BOX = [[-0.35, -0.12, 0.72], [-0.21, 0.0, 0.86]]  # the hand alone (the forearm runs off screen)


def show(stops, orient, notes, lit=THUMB, bones=THUMB, zoom=0.85, chart_t=1.6, box=BOX):
    return {"model": "arm_mm", "parts": [*ARM, *HAND_ONLY], "orient": list(orient), "frame": box,
            "moves": thumb_moves(stops, bones), "lit": list(lit), "pin": THUMB_TIP,
            "focus": FOCUS, "zoom": zoom, "chart_t": chart_t, "clear_parts": HAND_ONLY, "organ": {"notes": list(notes)}}


FRONT = view(0, 6)       # the palm toward us: the thumb on our left, as you see someone else's right hand
OPP_VIEW = view(25, 8)  # a little from the pinky side: the thumb meets the curled pinky tip in plain sight
PALM_UP = view(90, 20, -90)  # the hand laid palm up, seen from the thumb side: abduction points the thumb at the ceiling
#   (the offline muted test could not tell palm from back in a plain side view; palm up matches the "try it" line)

S_FLEX = swings(REST, FLEX, (1.0, 4.2))
S_EXT = swings(REST, EXT, (1.0, 4.0))
S_ABD = swings(REST, ABD, (1.0, 4.0))
S_ADD = swings(ABD, REST, (1.0, 4.0))
S_OPP = swings(REST, OPP, (1.0, 4.4), out=1.3)
S_REP = swings(OPP, REST, (1.0, 4.0), out=1.2)

SHOWS = {
    "flexion": show(S_FLEX, FRONT, [note("ACROSS THE PALM", ["L1", "END"], end_of(TIP1, D1, FLEX), [540, 1090], CREAMC)]),
    "extension": show(S_EXT, FRONT, [note("OUT TO THE SIDE", ["L1", "END"], end_of(TIP1, D1, EXT), [540, 1090], CREAMC)]),
    "abduction": show(S_ABD, PALM_UP, [note("FORWARD, OFF THE PALM", ["L1", "END"], end_of(TIP1, D1, ABD), [540, 1090],
                                            CREAMC)], box=HAND_BOX),
    "adduction": show(S_ADD, PALM_UP, [note("BACK TO THE PALM", ["L1", "END"], end_of(TIP1, D1, REST), [540, 1090], CREAMC)],
                      box=HAND_BOX),
    "opposition": show(S_OPP, OPP_VIEW, [note("THUMB TIP TO PINKY TIP", ["L1", "END"], end_of(TIP1, D1, OPP), [540, 1090],
                                           CREAMC)], lit=THUMB + PINKY, bones=THUMB + PINKY),
    "reposition": show(S_REP, OPP_VIEW, [note("BACK TO THE START", ["L1", "END"], end_of(TIP1, D1, REST), [540, 1090], WHITE)],
                       lit=THUMB + PINKY, bones=THUMB + PINKY),
}


def thumb_lines():
    return {
        "flexion": [f"{n(1)}, flexion.", "Your thumb bends across your palm.",
                    "Try it with me: slide it toward your pinky."],
        "extension": [f"{n(2)}, extension.", "Your thumb swings back out to the side, the opposite way.",
                      "It stays flat, in line with your palm."],
        "abduction": [f"{n(3)}, abduction.", "Your thumb lifts forward, away from your palm.",
                      "Try it: palm up, point your thumb at the ceiling."],
        "adduction": [f"{n(4)}, adduction.", "The opposite: it comes back down beside your hand.",
                      "Try it: tuck it against your index finger."],
        "opposition": [f"{n(5)}, opposition.", "Your thumb turns to meet a fingertip.",
                       "Touching your pinky is the classic test.", "It's what lets you pinch and grip.", "The saddle joint at your thumb's base makes it possible."],
        "reposition": [f"{n(6)}, reposition.", "The opposite: your thumb goes back to where it started.",
                       "Which one was hardest for you?"],
    }


CHART = {"flexion": ["1/6 FLEXION", "Flexion", "across the palm"],
         "extension": ["2/6 EXTENSION", "Extension", "out to the side"],
         "abduction": ["3/6 ABDUCTION", "Abduction", "forward, off the palm"],
         "adduction": ["4/6 ADDUCTION", "Adduction", "back to the palm"],
         "opposition": ["5/6 OPPOSITION", "Opposition", "meets a fingertip"],
         "reposition": ["6/6 REPOSITION", "Reposition", "back to the start"]}
PLACES = {k: [[540, 400], 1] for k in CHART}

SEND = "Send this to your A&P study partner 👍"
WHY = ("The thumb's carpometacarpal (CMC) joint, between the trapezium and the first metacarpal, is a saddle joint. "
       "Because the thumb sits rotated about 90 degrees from the fingers, its movements are named in their own planes: "
       "flexion moves the thumb across the palm and extension moves it back out to the side, in the plane of the palm; "
       "abduction moves it forward, away from the palm, and adduction brings it back, at right angles to the palm. "
       "Opposition brings the tip of the thumb to meet the tip of a finger (touching the little finger is the classic test); it "
       "is what makes pinching and gripping possible. Reposition returns the thumb to its anatomical position.")
WHO = ("A&P, nursing, OT and PT students who have to name the thumb's six movements for a practical, plus anyone "
       "curious who tries each one along with the video. Three opposite pairs, each shown on real 3D bones with the "
       "thumb moving; the closing grid (movement and direction) is the study sheet. They send it to their A&P study "
       "partner.")

ITEM = {"id": "fmt-types-170", "scene": "parts", "for": WHO,
        "title": "The 6 main moves of your thumb (try them with me)",
        "question": "6 thumb movements. Can you do all of them?",
        "hook": "Your thumb has six main moves. Try each one with me.", "hook_title": "6 MOVES OF YOUR THUMB",
        "intro": "Here are the 6 movements of your thumb.", "skip_intro": True,
        "flash": ["flexion", "abduction", "opposition", "extension"],
        "types": types_of(CHART, thumb_lines(), SHOWS, PLACES),
        "outro": [SEND.rsplit(" ", 1)[0] + "."],
        "grid_title": "THE 6 MOVEMENTS OF YOUR THUMB", "why": WHY,
        "hashtags": ["#anatomy", "#thumb", "#anatomyandphysiology", "#occupationaltherapy", "#physicaltherapy"],
        "sources": [OPENSTAX_MOVES, "https://www.kenhub.com/en/library/anatomy/trapeziometacarpal-joint",
                    "https://openstax.org/books/anatomy-and-physiology-2e/pages/9-4-synovial-joints"],
        "credit": CREDIT, "send": SEND, "music": "lofi-3",
        "caption_first": "Every way your thumb moves. Try each one with me 👍",
        "caption_second": "Three pairs of opposite movements, named in the thumb's own planes. Save this for your "
                          "practical.",
        "caption_extra": "Follow for the next one 👀", **TAIL}

ITEMS = [("thumb_moves", ITEM)]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
