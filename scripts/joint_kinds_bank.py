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
from moves_set3_bank import STRAIGHT, finger_moves  # noqa: E402
from thumb_moves_bank import CMC, N as THUMB_N, THUMB, THUMB_LIFT, posed  # noqa: E402
from value_b_bank import X, Y, Z, about, compact, euler, keys_t, limb, rot, track, xyz  # noqa: E402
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


def steady(show, zoom, focus, push=None):
    show["steady_cam"] = {"zoom": zoom, "turn": 0, "focus": xyz(focus)}
    if push:  # (PR #272) the close-up on the name or payoff line: eases in over t and holds (a 4th item: back out)
        show["steady_cam"]["push"] = [{"t": list(push[0]), "zoom": push[1], "focus": xyz(push[2])}]
        if len(push) > 3:
            show["steady_cam"]["push"].append({"t": list(push[3])})
    return show


def rolled(yaw, pitch=0.0, tip=0.0, roll=0.0):
    """view(), then the picture turned `roll` degrees in its own plane (a long bone leaves by the side of the frame,
    not behind the subtitles: tags_off_model counts any mesh under a caption)."""
    return [round(v, 2) for v in euler(rot(Y, roll) @ rot(X, pitch) @ rot(Z, yaw) @ rot(X, tip))]


def sm(t, a, b):
    u = min(1.0, max(0.0, (t - a) / (b - a)))
    return u * u * (3 - 2 * u)


# ---------------------------------------------------------------------------------------------------- 1. ball and socket
# The hip: the thigh swings forward, back, then out to the side and back (sitting, you can do both). The pelvis and
# thigh only (the shin would run down through the captions).
HIP, _, _, _ = limb("leg")
PELVIS = ["Hip bone.r", "Hip bone.l", "Sacrum", "Coccyx"]  # (the whole pelvis, so the socket reads as part of it;
# leg_mm has both hip bones, the sacrum and the coccyx)
HIP_FLEX = [(0, 0), (0.15, 0), (0.85, 35), (1.15, 35), (1.8, 0), (3.0, 0), (3.6, 65), (9.0, 65)]  # then the thigh up and
# held for the close-up on the name line: from the front and side the raised thigh points across the frame, not down
# through the captions (65 with the knee straight: the straight-leg raise averages 40-85, Boyd 2012)
HIP_ABD = [(0, 0), (1.85, 0), (2.4, 30), (2.7, 30), (3.25, 0)]


def hip_motion(t):
    return about(HIP, rot(X, -track(t, HIP_FLEX)) @ rot(Y, track(t, HIP_ABD)))


BALL = lit({"model": "leg_mm", "parts": [*PELVIS, "Femur.r", "Patella.r"], "orient": list(view(45, 12)),  # (from the front and the right: forward
            # and out to the side swing the knee opposite ways across the frame)
            "frame": [[-0.2, -0.12, 0.45], [0.12, 0.12, 1.05]],
            "moves": [{"parts": ["Femur.r", "Patella.r"], "pivot": xyz(HIP), "keys": keys_t(hip_motion, 9.0, HIP, np.eye(3))}],
            "pin": xyz(HIP), "focus": xyz((-0.08, -0.02, 0.8)), "zoom": 0.9, "chart_t": 1.4,
            "clear_parts": [*PELVIS, "Femur.r", "Patella.r"]},
           [(-0.075, 0.008, 0.865)], 0.036, ["Femur.r", "Hip bone.r"])

# ---------------------------------------------------------------------------------------------------- 2. hinge
# The elbow from the side, bending and straightening twice: the humerus's trochlea and the ulna's trochlear notch lit.
_, ELBOW, _, ARM_F = limb("arm")
ARM_PARTS = ["Humerus.r", "Radius.r", "Ulna.r", *HAND_ONLY]  # (the forearm and hand: an arm, not any two bones)
BEND = [(0, 10), (0.15, 10), (1.0, 110), (1.4, 110), (2.0, 10), (3.9, 10), (4.7, 110), (5.1, 110), (6.2, 10)]  # (straight
# through the close-up on line 2, so the forearm leaves by the side, not over the mark)  # (125 ran the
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
             "pin": xyz(TROCH), "focus": xyz((-0.22, -0.08, 1.08)), "zoom": 1.0, "chart_t": 1.2,
             "clear_parts": ["Humerus.r"]},
            [TROCH], 0.022, ["Humerus.r", "Ulna.r"])

# ---------------------------------------------------------------------------------------------------- 3. pivot
# From the front, the arm hanging, fingers up (179's framing turned over): palm up -> palm down -> up, the radius head
# spinning in its ring at the elbow (the radius head and the ulna's radial notch lit).
R_HEAD = (-0.2345, 0.03, 1.089)
U_NOTCH = (-0.2265, 0.029, 1.0845)
PRO = [(0, 0), (0.15, 0), (1.5, 160), (2.2, 160), (3.5, 0), (4.0, 0), (5.3, 160), (6.0, 160), (7.0, 0)]  # (80 + 80:
# WikEM joint ROM table, pronation 80, supination 80; not 179's 180)
PIVOT = lit({"model": "arm_mm", "parts": ["Humerus.r", "Radius.r", "Ulna.r", *HAND_ONLY], "orient": rolled(0, 6, 0, -78),  # (the arm across the frame: humerus out at the left, the palm at the right)
             "frame": [[-0.34, -0.1, 0.64], [-0.16, 0.08, 1.2]],
             "moves": forearm_moves(PRO, bend=0, upper=("Humerus.r",)),  # (the humerus back, so "by your elbow" has
             # an elbow; it runs on below, behind the subtitles)
             "pin": xyz(R_HEAD), "focus": xyz((-0.235, 0.0, 0.95)), "zoom": 0.95, "chart_t": 0.15,
             "clear_parts": ["Humerus.r", "Radius.r", "Ulna.r", *HAND_ONLY]},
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
CONDYLOID = lit({"model": "hand_mm", "parts": list(HAND_ONLY), "orient": rolled(135, 15, 180, 78),  # (the back of the hand from the thumb side, turned so the
                 # fingers point across the frame: it reads as a hand, the index knuckle in front)
                 "frame": [[-0.36, -0.13, 0.68], [-0.19, 0.01, 0.88]],
                 "moves": [m for m in finger_moves([(t, {**STRAIGHT, **k}) for t, k in KNUCK]) if m["parts"][0] in IDX] +
                          [m for m in finger_moves([(0, STRAIGHT), (KNUCK[-1][0], STRAIGHT)]) if m["parts"][0] not in IDX],
                 "pin": xyz(MCP2), "focus": xyz((-0.285, -0.045, 0.78)), "zoom": 0.6, "chart_t": 1.2,
                 "clear_parts": ["Second metacarpal bone.r", *IDX]},  # (the wrist leaves by the corner)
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
              "clear_parts": HAND_ONLY},
             [CMC1], 0.011, ["Trapezium bone.r", "First metacarpal bone.r"])

# ---------------------------------------------------------------------------------------------------- 6. plane
# The lower back bending a little forward and back (167/178's trunk rig, the lumbar vertebrae only, about 5 degrees
# at each level): the L3/L4 facet joints' surfaces lit, seen from behind and to the side.
LUMB = [f"Vertebra L{i}" for i in range(1, 6)]  # (the whole lower back, so it reads as a spine bending)
FACETS = [(s * x, y, z) for x, y, z in ((0.0126, 0.0374, 1.0829), (0.0134, 0.0359, 1.0563), (0.0164, 0.0373, 1.0282),
                                       (0.0212, 0.0389, 1.002)) for s in (1, -1)]  # (the facet contacts, L1/L2 to
# L4/L5, read from the mesh Dec 28)
BACK = [(0, 0), (0.15, 0), (1.4, 36), (2.2, 36), (3.4, 0), (3.8, 0), (5.0, 36), (5.8, 36), (7.0, 0)]  # forward only:
# the step's action is "bend forward a little"
_moves, _ = spine_moves(TRUNK_ROWS, TRUNK_JOINTS, TRUNK_BEND, SPINE_FLEX, BACK)
PLANE = lit({"model": "trunk_mm", "parts": LUMB, "orient": list(view(120, 8)),
             "frame": [[-0.08, -0.06, 0.9], [0.08, 0.08, 1.12]],
             "moves": [m for m in ({**m, "parts": [p for p in m["parts"] if p in LUMB]} for m in _moves) if m["parts"]],
             "pin": xyz(FACETS[5]), "focus": xyz((0.0, 0.04, 1.0)), "zoom": 0.45, "chart_t": 1.8,
             "clear_parts": LUMB},
            FACETS, 0.008, LUMB)

SHOWS = {"ball": BALL, "hinge": HINGE, "pivot": PIVOT, "condyloid": CONDYLOID, "saddle": SADDLE, "plane": PLANE}
CAMS = {  # zoom, focus; the push on the name or payoff line: (t, zoom, focus)
    "ball": (1.9, (-0.135, 0.0, 0.718), (("L2+1.1", "L2+1.2"), 1.5, (-0.116, 0.008, 0.946))),
    "hinge": (0.573, (-0.2125, -0.221, 1.0328), (("L2-0.1", "L2+0.5"), 0.2, (-0.2125, 0.0204, 1.0916), ("L3-0.4", "L3+0.1"))),
    "pivot": (0.66, (-0.2166, 0.03, 0.9464), (("L3-0.3", "L3+0.6"), 0.3, (-0.2345, 0.03, 1.07))),
    "condyloid": (0.6, (-0.2477, -0.0527, 0.7768), (("L2-0.2", "L2+0.6"), 0.3, (-0.2885, -0.0499, 0.783))),
    "saddle": (1.09, (-0.29, -0.0622, 0.7289), (("L3-0.3", "L3+0.6"), 0.6, (-0.287, -0.0685, 0.8136))),
    "plane": (0.71, (0.0, 0.0593, 1.054), None)}  # (the whole lower back throughout: no push, the slide is too small to show)
for _n, (_z, _p, _push) in CAMS.items():
    steady(SHOWS[_n], _z, _p, _push)
for _n in ("ball", "saddle"):  # (PR #275) a straight cut to the close-up: easing in swept the pelvis and the fingers
    SHOWS[_n]["steady_cam"]["push"][0]["cut"] = True  # through the step tag for a frame
# In the hook montage: wider and lower, each moving joint under the big title; mid-move from its first frame
FLASH = {"hinge": (0.75, 0.16, [0.1, 1.1]), "saddle": (1.6, 0.44, [0.9, 1.9]), "ball": (1.8, 0.34, [0.15, 1.15]),
         "pivot": (0.6, 0.05, [0.4, 1.4])}  # (close on each joint, moving from its first frame; the shot's "focus" is the joint)
CHART_CAM = {  # (PR #273) each grid cell framed on its joint, the amber large
    "ball": (0.9, (-0.135, 0.0, 0.778)), "hinge": (0.6, (-0.2125, -0.221, 1.0328)), "pivot": (0.45, (-0.225, 0.03, 1.0)),
    "condyloid": (0.7, (-0.2817, -0.0527, 0.7768)), "saddle": (1.4, (-0.29, -0.04, 0.747)), "plane": (0.71, (0.0, 0.0593, 1.061))}
# (recognisable at phone size: the whole pelvis and thigh, the arm and hand, the whole hand, the lower back)
for _n, (_z, _f) in CHART_CAM.items():
    SHOWS[_n]["chart_cam"] = {"zoom": _z, "focus": xyz(_f)}
FOCUS = {"hinge": TROCH, "saddle": CMC1, "ball": (-0.075, 0.008, 0.865), "pivot": R_HEAD}
for _n, _f in FOCUS.items():
    SHOWS[_n]["focus"] = xyz(_f)
for _n, (_z, _d, _w) in FLASH.items():
    SHOWS[_n].update(flash_zoom=_z, flash_drop=_d, flash_window=_w)

# ---------------------------------------------------------------------------------------------------- the words
PH = {"cond": "[condyloid](kˈɑːndəlˌɔɪd)", "rad": "[radius](ɹˈeɪdiəs)"}
LINES = {
    "ball": [f"{nth(1)}, swing a thigh forward, then out to the side.", "Your hip is a [ball-and-socket](bˈɔːl ænd sˈɑːkɪt) joint.",
             "A round head in a cup moves in many directions."],
    "hinge": [f"{nth(2)}, bend your elbow.", "It's a hinge, like a door.", "It only bends and straightens."],
    "pivot": [f"{nth(3)}, turn your palm up, then down.",
              "That's a pivot joint, by your elbow.",
              f"The head of your {PH['rad']} spins inside a ring."],
    "condyloid": [f"{nth(4)}, bend a big knuckle, then straighten it and wiggle it side to side.",
                  f"Your big knuckles are {PH['cond']} joints.",
                  "Round end, shallow cup: it moves two ways."],
    "saddle": [f"{nth(5)}, circle your thumb.", "Its base is a saddle joint.",
               "Two saddle shapes let it tip both ways, so it circles."],
    "plane": [f"{nth(6)}, bend forward a little.", "Each small joint in the back of your spine only slides a bit.",
              "Joints that slide like that are plane joints."],
}
CHART = {  # (chart_lead, the 181/182 study sheet): the kind big in amber, the example, what it does
    "ball": ["1/6 BALL & SOCKET", "BALL &\nSOCKET", "Hip", "Moves many ways"],
    "hinge": ["2/6 HINGE", "HINGE", "Elbow", "Bends & straightens"],
    "pivot": ["3/6 PIVOT", "PIVOT", "Radius head", "Turns your palm"],
    "condyloid": ["4/6 CONDYLOID", "CONDYLOID", "Big knuckle", "Two ways"],
    "saddle": ["5/6 SADDLE", "SADDLE", "Thumb base", "Two ways"],
    "plane": ["6/6 PLANE", "PLANE", "Spine facets", "Slide a little"],
}
# Every model framed below its step tag for the whole step, push included (pointer_check's tag box check, with the
# type pins' "show" read as the tag's: the 183 writer's fix).
PLACES = {n: [[150, 410], 1] for n in LINES}  # (every step tag in one place, above the model, as 182)
LABEL_UNTIL = {}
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
    "question": "Which one was hardest to find on yourself?",
    "hook": "Your thumb can circle. Your elbow can't. Try these 6 and see why.",  # ("…6 joints and see why" wraps to 4 caption rows; the title says joints)
    "hook_title": "6 JOINTS YOU CAN FIND ON YOURSELF RIGHT NOW",
    "intro": "Here are 6 kinds of freely moving joints.", "skip_intro": True,
    "flash": ["saddle", "hinge", "ball", "pivot"], "flash_close": True,
    "flash_mystery": ["saddle", "hinge", "ball", "pivot"],
    "hook_marks": False,
    "chart_lead": True, "chart_lead_fit": True, "hook_caption_y": 1470, "caption_y": 1470,
    "tags_off_model": True, "no_leaders": True, "grid_title_clear_mark": True,
    "types": [{**t, "line_min": LINE_MIN[t["name"]], **({"label_until": LABEL_UNTIL[t["name"]]} if t["name"] in LABEL_UNTIL
                                                        else {})} for t in types_of(CHART, LINES, SHOWS, PLACES)],
    "outro": ["Send this to the friend whose joints sound like popcorn."],
    "grid_title": "6 KINDS OF FREELY MOVING JOINTS", "why": WHY,
    "hashtags": ["#anatomy", "#anatomyandphysiology", "#joints", "#physicaltherapy", "#nursingstudent"],
    "sources": [OPENSTAX], "credit": CREDIT,
    "send": "Send this to the friend whose joints sound like popcorn 🍿", "music": "lofi-3",
    "caption_first": "Your body has 6 kinds of freely moving joints. Find each one on yourself right now 👇",
    "caption_second": "Ball and socket (hip), hinge (elbow), pivot (radius at the elbow), condyloid (big knuckles), saddle "
                      "(thumb base), plane (the spine's facet joints). From OpenStax A&P 9.4.",
    "quick_cuts": True, "hook_cuts": True, "caption_phrases": True,
    **TAIL, "outro_seconds": 0.0, "end_seconds": 3.0}

if __name__ == "__main__":
    path = BANK / "joint_kinds.json"
    path.write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {ITEM['id']} {ITEM['title']}")
