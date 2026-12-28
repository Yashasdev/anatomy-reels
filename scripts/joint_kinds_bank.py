"""Writes fmt-types-184 (banks/types/joint_kinds.json): "6 kinds of moving joint, and where to find each on yourself",
the sequel to fmt-types-03 (and 123/124/147, the same six on other bones). Every shot is new: the hip (leg_mm), the
elbow bending (arm_mm, side view), the radius head spinning (arm_mm, front view, the palm turning), one knuckle
(hand_mm), the thumb base circling (hand_mm) and the lumbar facet joints (trunk_mm).

    python scripts/joint_kinds_bank.py

Each step opens on a one-second action the viewer can do sitting down, and the picture does exactly that action. The
bones are white; only the named joint is amber, and only its two joint surfaces (the organ "regions" key: amber within
r of the joint's contact points, measured from the meshes Dec 28), so the lumbar shot lights the facets, not the
vertebral body (the disc between bodies is a cartilaginous joint, not a plane one).
Source: OpenStax A&P 2e 9.4 (the six synovial joint kinds, each example and what it allows).
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from moves_sequels_bank import (FLEX as SPINE_FLEX, TAIL, TRUNK_BEND, TRUNK_JOINTS, TRUNK_ROWS, forearm_moves,  # noqa: E402
                                spine_moves, types_of, view)
from moves_set3_bank import finger_moves  # noqa: E402
from thumb_moves_bank import CMC, N as THUMB_N, THUMB, THUMB_LIFT, posed  # noqa: E402
from value_b_bank import X, Y, Z, about, compact, keys_t, limb, rot, track, xyz  # noqa: E402
from wrist_moves_bank import HAND_ONLY  # noqa: E402
from writer_bank import BANK, CREDIT, pt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from anatomy.types import NUMBER_PH  # noqa: E402

AMBER_RGB = [0.80, 0.30, 0.02]  # = render/types_scene.py TISSUE["amber"]


def nth(i, of=6):
    return f"[{i}/{of}]({NUMBER_PH[i]})"


def lit(show, seeds, r, parts):
    """White bone everywhere; amber only within r metres of the joint's contact points, on the joint's two bones."""
    show["organ"] = {"tissue": {p: "bone" for p in show["parts"]}, "notes": [],
                     "regions": [{"parts": list(parts), "seeds": [{"xyz": list(s)} for s in seeds],
                                  "keys": [[-30, r], [300, r]], "dead": AMBER_RGB, "soft": 0.002}]}
    return show


def steady(show, zoom, focus):
    show["steady_cam"] = {"zoom": zoom, "turn": 0, "focus": xyz(focus)}
    return show


def sm(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------------------------------------------- 1. ball and socket
# The hip: the thigh swings forward, back, then out to the side and back (sitting, you can do both). The pelvis and
# thigh only (the shin would run down through the captions).
HIP, _, _, _ = limb("leg")
PELVIS = ["Hip bone.r"]  # (the whole pelvis ran under the step tag: tags_off_model)
HIP_FLEX = [(0, 0), (0.15, 0), (1.1, 35), (1.6, 35), (2.5, 0), (5.0, 0), (5.9, 35), (6.4, 35), (7.2, 0)]
HIP_ABD = [(0, 0), (2.6, 0), (3.5, 30), (4.0, 30), (4.9, 0)]


def hip_motion(t):
    return about(HIP, rot(X, -track(t, HIP_FLEX)) @ rot(Y, track(t, HIP_ABD)))


BALL = lit({"model": "leg_mm", "parts": [*PELVIS, "Femur.r", "Patella.r"], "orient": list(view(35, 30)),
            "frame": [[-0.2, -0.12, 0.45], [0.12, 0.12, 1.05]],
            "moves": [{"parts": ["Femur.r", "Patella.r"], "pivot": xyz(HIP), "keys": keys_t(hip_motion, 7.2, HIP, np.eye(3))}],
            "pin": xyz(HIP), "focus": xyz((-0.08, -0.02, 0.8)), "zoom": 0.9, "chart_t": 1.4,
            "clear_parts": [*PELVIS],  # (framed ON the joint, the coordinator's Dec 28 review: the femur's shaft
            # runs on below, behind the subtitles, as a limb may (render "clear_parts"); the whole hip bone stays clear)
            "chart_frame": [[-0.16, -0.06, 0.74], [0.0, 0.1, 1.0]]},
           [(-0.075, 0.008, 0.865)], 0.036, ["Femur.r", "Hip bone.r"])

# ---------------------------------------------------------------------------------------------------- 2. hinge
# The elbow from the side, bending and straightening twice: the humerus's trochlea and the ulna's trochlear notch lit.
_, ELBOW, _, ARM_F = limb("arm")
ARM_PARTS = ["Humerus.r", "Radius.r", "Ulna.r", *HAND_ONLY]
BEND = [(0, 10), (0.15, 10), (1.2, 115), (1.8, 115), (2.9, 10), (3.4, 10), (4.5, 115), (5.1, 115), (6.2, 10)]  # (125 ran the
# humerus into the ulna on our rig: pointer_check poke-through 4%)


HINGE_AXIS = np.array(ELBOW) + np.array([0.0, 0.0, 0.004])  # (4 mm above limb("arm")'s elbow: about the old point the
# ulna's coronoid ran into the humerus at full bend, pointer_check poke-through 4%; this one passes)


def elbow_motion(t):
    return about(HINGE_AXIS, rot(ARM_F[:, 0], -track(t, BEND)))


TROCH = (-0.2125, 0.0445, 1.1025)  # the humerus-ulna contact (mesh, Dec 28)
HINGE = lit({"model": "arm_mm", "parts": ARM_PARTS, "orient": list(view(-90, 5, -60)),  # (tipped: the forearm swings across the frame, clear of the subtitles)
             "frame": [[-0.3, -0.35, 0.7], [-0.12, 0.12, 1.45]],
             "moves": [{"parts": ["Radius.r", "Ulna.r", *HAND_ONLY], "pivot": xyz(HINGE_AXIS),
                        "keys": keys_t(elbow_motion, 6.2, HINGE_AXIS, np.eye(3))}],
             "pin": xyz(TROCH), "focus": xyz((-0.22, -0.08, 1.08)), "zoom": 1.0, "chart_t": 1.5,
             "clear_parts": ["Humerus.r"],
             "chart_frame": [[-0.29, -0.1, 1.02], [-0.14, 0.1, 1.2]]},
            [TROCH], 0.022, ["Humerus.r", "Ulna.r"])

# ---------------------------------------------------------------------------------------------------- 3. pivot
# From the front, the arm hanging, fingers up (179's framing turned over): palm up -> palm down -> up, the radius head
# spinning in its ring at the elbow (the radius head and the ulna's radial notch lit).
R_HEAD = (-0.2345, 0.03, 1.089)
U_NOTCH = (-0.2265, 0.029, 1.0845)
PRO = [(0, 0), (0.15, 0), (1.5, 160), (2.2, 160), (3.5, 0), (4.0, 0), (5.3, 160), (6.0, 160), (7.0, 0)]  # (80 + 80:
# WikEM joint ROM table, pronation 80, supination 80; not 179's 180)
PIVOT = lit({"model": "arm_mm", "parts": ["Humerus.r", "Radius.r", "Ulna.r", *HAND_ONLY], "orient": list(view(0, 6, 180)),
             "frame": [[-0.34, -0.1, 0.64], [-0.16, 0.08, 1.2]],
             "moves": forearm_moves(PRO, bend=0, upper=("Humerus.r",)),  # (the humerus back, so "by your elbow" has
             # an elbow; it runs on below, behind the subtitles)
             "pin": xyz(R_HEAD), "focus": xyz((-0.235, 0.0, 0.95)), "zoom": 0.95, "chart_t": 0.15,
             "clear_parts": ["Radius.r", "Ulna.r"],
             "chart_frame": [[-0.28, -0.04, 0.9], [-0.18, 0.08, 1.14]]},
            [R_HEAD, U_NOTCH], 0.016, ["Radius.r", "Ulna.r"])

# ---------------------------------------------------------------------------------------------------- 4. condyloid
# One big knuckle (the index finger's): bend and straighten, then side to side; seen from the thumb side and the back
# of the hand (view 125: the index finger in front; from the little-finger side it bent out of sight). The metacarpal head and the first phalanx's
# base lit.
IDX = ["Proximal phalanx of second finger of hand.r", "Middle phalanx of second finger of hand.r",
       "Distal phalanx of second finger of hand.r"]
KNUCK = [(0, {"m": 0}), (0.15, {"m": 0}), (1.0, {"m": 40}), (1.5, {"m": 40}),  # (50+ ran the metacarpal head into
         # the phalanx: poke-through 4%)
         (2.3, {"m": 0}),
         (2.6, {"m": 0}), (3.3, {"s": 14}), (3.8, {"s": 14}), (4.7, {"s": -10}), (5.2, {"s": -10}), (5.9, {"m": 0})]
MCP2 = (-0.2953, -0.0383, 0.7703)
CONDYLOID = lit({"model": "hand_mm", "parts": list(HAND_ONLY), "orient": list(view(115, 15, 180)),  # (from the thumb side and a little behind: the bend reads)
                 "frame": [[-0.36, -0.13, 0.68], [-0.19, 0.01, 0.88]],
                 "moves": [m for m in finger_moves(KNUCK) if m["parts"][0] in IDX],
                 "pin": xyz(MCP2), "focus": xyz((-0.285, -0.045, 0.78)), "zoom": 0.6, "chart_t": 0.15,
                 "clear_parts": HAND_ONLY, "chart_frame": [[-0.34, -0.09, 0.71], [-0.24, 0.01, 0.84]]},
                [MCP2], 0.011, ["Second metacarpal bone.r", IDX[0]])

# ---------------------------------------------------------------------------------------------------- 5. saddle
# The thumb circling: lifted off the palm and swung across and out in turn (a/b of thumb_pose), twice. The trapezium
# and the first metacarpal's base lit.


def thumb_circle(t0=0.15, t1=6.2, turns=2):
    out = []
    for i in range(int((t1 - t0) / 0.1) + 1):
        t = t0 + i * 0.1
        ph = 2 * math.pi * turns * (t - t0) / (t1 - t0)
        k = sm(t, t0, t0 + 0.6) * (1 - sm(t, t1 - 0.6, t1))
        out.append((round(t, 2), {"a": k * (22 - 22 * math.cos(ph)), "b": k * 22 * math.sin(ph)}))
    return [(0, {})] + out


# thumb_pose's lift and swing, about a point 8 mm down the first metacarpal from the CMC contact: about the contact
# itself the lift ran the trapezium into the metacarpal's base at any size (pointer_check poke-through 4%, Dec 28);
# this one passes with the whole circle.
SADDLE_C = np.array(CMC) - 0.008 * np.array([0.607, 0.477, 0.635])


def saddle_moves(stops):
    at = posed(stops)

    def pose(p):
        return about(SADDLE_C, rot(THUMB_N, p.get("b", 0)) @ rot(THUMB_LIFT, p.get("a", 0)))
    return [{"parts": [b], "pivot": xyz(SADDLE_C), "keys": keys_t(lambda t: pose(at(t)), stops[-1][0], SADDLE_C, np.eye(3))}
            for b in THUMB]


CMC1 = (-0.287, -0.0275, 0.843)
SADDLE = lit({"model": "hand_mm", "parts": list(HAND_ONLY), "orient": list(view(75, 10, 180)),  # (on the thumb base from the thumb side)
              "frame": [[-0.36, -0.13, 0.68], [-0.19, 0.01, 0.88]],
              "moves": saddle_moves(thumb_circle()),
              "pin": xyz(CMC1), "focus": xyz((-0.295, -0.04, 0.81)), "zoom": 0.6, "chart_t": 1.7,
              "clear_parts": HAND_ONLY, "chart_frame": [[-0.34, -0.09, 0.76], [-0.25, 0.0, 0.88]]},
             [CMC1], 0.011, ["Trapezium bone.r", "First metacarpal bone.r"])

# ---------------------------------------------------------------------------------------------------- 6. plane
# The lower back bending a little forward and back (167/178's trunk rig, the lumbar vertebrae only, about 5 degrees
# at each level): the L3/L4 facet joints' surfaces lit, seen from behind and to the side.
LUMB = ["Vertebra L5", "Vertebra L4", "Vertebra L3", "Vertebra L2"]  # (L1 too and the column ran off the top)
FACETS = [(0.017, 0.036, 1.029), (-0.017, 0.036, 1.029)]
BACK = [(0, 0), (0.15, 0), (1.4, 36), (2.2, 36), (3.4, 0), (3.8, 0), (5.0, 36), (5.8, 36), (7.0, 0)]  # forward only:
# the step's action is "bend forward a little"
_moves, _ = spine_moves(TRUNK_ROWS, TRUNK_JOINTS, TRUNK_BEND, SPINE_FLEX, BACK)
PLANE = lit({"model": "trunk_mm", "parts": LUMB, "orient": list(view(120, 8)),
             "frame": [[-0.08, -0.06, 0.9], [0.08, 0.08, 1.12]],
             "moves": [m for m in ({**m, "parts": [p for p in m["parts"] if p in LUMB]} for m in _moves) if m["parts"]],
             "pin": xyz(FACETS[1]), "focus": xyz((0.0, 0.04, 1.0)), "zoom": 0.45, "chart_t": 1.8,
             "clear_parts": ["Vertebra L3", "Vertebra L4"],
             "chart_frame": [[-0.05, -0.01, 0.97], [0.05, 0.08, 1.09]]},
            FACETS, 0.009, ["Vertebra L3", "Vertebra L4"])

SHOWS = {"ball": BALL, "hinge": HINGE, "pivot": PIVOT, "condyloid": CONDYLOID, "saddle": SADDLE, "plane": PLANE}
CAMS = {"ball": (0.8, (-0.075, 0.008, 0.835)), "hinge": (0.6, (-0.2125, 0.0445, 1.08)),
        "pivot": (0.7, (-0.2345, 0.03, 0.99)), "condyloid": (0.45, (-0.2953, -0.0383, 0.7703)),
        "saddle": (0.4, (-0.29, -0.035, 0.83)), "plane": (0.3, (-0.017, 0.036, 1.029))}
for _n, (_z, _p) in CAMS.items():
    steady(SHOWS[_n], _z, _p)
# In the hook montage: wider and lower, each moving joint under the big title; mid-move from its first frame
FLASH = {"ball": (1.89, 0.026, [0.3, 1.3]), "hinge": (2.0, 0.10, [0.7, 1.7]), "pivot": (2.29, 0.132, [0.4, 1.4]),
         "saddle": (1.64, 0.126, [0.6, 1.6])}
for _n, (_z, _d, _w) in FLASH.items():
    SHOWS[_n].update(flash_zoom=_z, flash_drop=_d, flash_window=_w)

# ---------------------------------------------------------------------------------------------------- the words
PH = {"cond": "[condyloid](kˈɑːndəlˌɔɪd)", "rad": "[radius](ɹˈeɪdiəs)"}
LINES = {
    "ball": [f"{nth(1)}, swing a thigh forward, then out to the side.", "Your hip is a [ball-and-socket](bˈɔːl ænd sˈɑːkɪt) joint.",
             "A round head in a cup moves in many directions."],
    "hinge": [f"{nth(2)}, bend your elbow.", "It's a hinge, like a door.", "It only bends and straightens."],
    "pivot": [f"{nth(3)}, hand up, then turn the palm to you and away.",
              "That's a pivot joint, by your elbow.",
              f"The head of your {PH['rad']} spins inside a ring."],
    "condyloid": [f"{nth(4)}, bend a big knuckle, then straighten it and wiggle it side to side.",
                  f"Your big knuckles are {PH['cond']} joints.",
                  "Round end, shallow cup: it moves two ways."],
    "saddle": [f"{nth(5)}, circle your thumb.", "Its base is a saddle joint.",
               "Two saddle shapes let it tip both ways, so it circles."],
    "plane": [f"{nth(6)}, bend forward a little.", "Small joints in the back of your spine slide just a bit.",
              "Those are plane joints. That's the point."],
}
CHART = {  # (chart_lead, the 181/182 study sheet): the kind big in amber, the example, what it does
    "ball": ["1/6 BALL & SOCKET", "BALL &\nSOCKET", "Hip", "Moves many ways"],
    "hinge": ["2/6 HINGE", "HINGE", "Elbow", "Bends & straightens"],
    "pivot": ["3/6 PIVOT", "PIVOT", "Radius head", "Turns your palm"],
    "condyloid": ["4/6 CONDYLOID", "CONDYLOID", "Big knuckle", "Two ways"],
    "saddle": ["5/6 SADDLE", "SADDLE", "Thumb base", "Two ways"],
    "plane": ["6/6 PLANE", "PLANE", "Spine facets", "Slides a little"],
}
PLACES = {"ball": [[116, 410], 1], "hinge": [[640, 410], 1], "pivot": [[116, 410], 1], "condyloid": [[566, 410], 1],
          "saddle": [[640, 410], 1], "plane": [[116, 410], 1]}
POSE = 0.3
LINE_MIN = {"ball": 2.6, "hinge": 2.0, "pivot": 2.41, "condyloid": 2.41, "saddle": 2.2, "plane": 2.42}  # (2.41-2.42: the
# step cut rounds to a whole frame and 2.4 rounded it 0.2 frame short of the hold quick_cuts promises)
WHY = ("OpenStax A&P 2e 9.4: synovial joints are the most common joints and each is a diarthrosis (freely moveable). "
       "Ball-and-socket: the rounded head of one bone fits into the concave socket of another; the hip and shoulder; "
       "multiaxial, the greatest range of motion. Hinge: bending and straightening along a single axis; the elbow. "
       "Pivot: a bone rotates within a ring; the proximal radioulnar joint (the head of the radius is largely "
       "encircled by a ligament). Condyloid: a shallow depression meets a rounded structure; biaxial; the knuckle "
       "(metacarpophalangeal) joints. Saddle: both surfaces saddle-shaped; biaxial; the first carpometacarpal joint "
       "at the base of the thumb. Plane: flat or slightly curved surfaces, small motion tightly constrained by "
       "ligaments; the zygapophysial joints between vertebrae's articular processes.")
OPENSTAX = "https://openstax.org/books/anatomy-and-physiology-2e/pages/9-4-synovial-joints"
ITEM = {
    "id": "fmt-types-184", "scene": "parts",
    "for": "A&P, nursing, PT and kinesiology students (and anyone curious): the six kinds of moving (synovial) joint, "
           "each found on your own body with a one-second move you can do sitting down, while that joint lights up on "
           "a real 3D skeleton. fmt-types-03/147 showed them on other bones; the closing grid is the save sheet.",
    "title": "6 kinds of freely moving joints you can find on yourself",
    "question": "Which joint is your thumb's base?",
    "hook": "Your body has 6 kinds of freely moving joints, and you can try them all.",
    "hook_title": "6 JOINTS YOU CAN FIND ON YOURSELF RIGHT NOW",
    "intro": "Here are 6 kinds of freely moving joints.", "skip_intro": True,
    "flash": ["hinge", "saddle", "ball", "pivot"], "flash_close": True,
    "flash_mystery": ["hinge", "saddle", "ball", "pivot"],
    "hook_marks": False,
    "chart_lead": True, "chart_lead_fit": True, "hook_caption_y": 1470, "caption_y": 1470,
    "tags_off_model": True, "no_leaders": True, "grid_title_clear_mark": True,
    "types": [{**t, "line_min": LINE_MIN[t["name"]]} for t in types_of(CHART, LINES, SHOWS, PLACES)],
    "outro": ["Send this to the friend who dances like a door hinge."],
    "grid_title": "6 KINDS OF FREELY MOVING JOINTS", "why": WHY,
    "hashtags": ["#anatomy", "#anatomyandphysiology", "#joints", "#physicaltherapy", "#nursingstudent"],
    "sources": [OPENSTAX], "credit": CREDIT,
    "send": "Send this to the friend who dances like a door hinge 🕺", "music": "lofi-3",
    "caption_first": "Your body has 6 kinds of freely moving joints. Find each one on yourself right now 👇",
    "caption_second": "Ball and socket (hip), hinge (elbow), pivot (radius at the elbow), condyloid (big knuckles), saddle "
                      "(thumb base), plane (the spine's facet joints). From OpenStax A&P 9.4.",
    "quick_cuts": True,
    **TAIL, "outro_seconds": 0.0, "end_seconds": 3.0}

if __name__ == "__main__":
    path = BANK / "joint_kinds.json"
    path.write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {ITEM['id']} {ITEM['title']}")
