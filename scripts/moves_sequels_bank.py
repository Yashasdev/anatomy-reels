"""Writes the sequels of fmt-types-148 ("6 basic movements of your shoulder, and a main muscle behind each", the
channel's best follow rate), in exactly its format: three opposite pairs, each movement numbered "i/6", the joint
really moving (keyed moves), its main mover lit in muscle colours with a label, and the closing grid of movement and
main muscle. "A main mover" is the wording throughout: which muscle leads depends on position and load.

    python scripts/moves_sequels_bank.py

fmt-types-162 (banks/types/hip_moves.json): the hip. Model "leg_mm" (extracted for these videos with
    scripts/extract_organ.py: the right leg's bones, the pelvis and lumbar spine, and every hip, knee and ankle mover).
fmt-types-163 (banks/types/wrist_forearm_moves.json): the wrist and forearm. Model "arm_mm" (the right arm's bones and
    its forearm movers, the biceps, brachialis and triceps).
fmt-types-166 (banks/types/ankle_moves.json): the ankle and foot, with the big toe. Model "leg_mm".
fmt-types-165 (banks/types/knee_moves.json): the knee, bending and (bent) turning. Model "leg_mm".
fmt-types-168 (banks/types/elbow_moves.json): the elbow bending in three grips, and straightening. Model "arm_mm".
fmt-types-164 (banks/types/neck_moves.json): the neck, each vertebra taking its share. Model "neck_mm".
fmt-types-167 (banks/types/trunk_moves.json): the spine and trunk, on a still pelvis. Model "trunk_mm".

Adding a joint: extract its model (MOVES in scripts/extract_organ.py), write its lines and one move_show() per movement
(swings() for the timing, view() for the camera, span() to hook each muscle, slide() to make room for the labels), give
every shot a label place on empty background, then types_of(), item(), hook_copies() and a line in ITEMS. Keep the shot's
"zoom" at 0.8 or more, or the push-in cuts the moving end off. A muscle whose bone turns under it needs swing_groups(), or
it folds. A note's pin stays with the resting pose, so on a part that travels give the point where it ends up (BICEPS_PIN), or
pin it on the muscle with follow=True. Check every dot with anatomy.pointer_check before queuing (Dec 25: 165-168 had
dots on the wrong structure); its --suggest gives a visible spot.

Body coordinates (z up, -y front, the right side at -x), as fmt-types-148. Points were read from the extracted meshes
(Blender, Dec 23, under the studio lock).
"""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from exp_habits_bank import CREAM, note  # noqa: E402
from joints_shoulder_bank import BLUE, G_ON, G_REST, GLOW, NUM, hook_copies, n, tissue  # noqa: E402
from value_b_bank import about, axes_json, compact, euler, frame_of, keys_t, limb, rot, track, xyz, X, Y, Z  # noqa: E402
from wrist_moves_bank import HAND_ONLY, N as PALM, WRIST  # noqa: E402
from writer_bank import BANK, CREDIT, pt, ty  # noqa: E402


def glow_keys(parts, pts, peak):
    """The main mover's wash, its strength following the movement's size (pts: [(t, degrees)], peak: full)."""
    ks = [[round(t, 3), round(G_REST + (G_ON - G_REST) * min(1.0, abs(v) / peak), 3)] for t, v in pts]
    return {"parts": parts, "color": GLOW, "keys": ks}


def span(part, a, b, ga, gb):
    """A muscle hooked between two groups: points a and b are body coordinates (no snapping), the muscle's vertices
    past a follow group ga, past b group gb, and blend in between."""
    return {"part": part, "from": {**xyz(a), "group": ga}, "to": {**xyz(b), "group": gb}}


def swing_groups(origin, insertion, motion, end, lift=(0, 0, 0)):
    """Two helper groups (moves with no parts) for a muscle whose bone turns a lot under it, for span(part, near origin,
    near insertion, g, g + 1). Hooked to the bones themselves such a muscle folds, as its far end turns with the bone;
    these only swing it: the origin stays (moved by `lift`), the insertion rides motion(t), the bone's 4x4 pose, and
    the muscle keeps pointing from one to the other."""
    o, i = np.array(origin, float), np.array(insertion, float)

    def pose(t, far):
        o_t, i_t = o + lift, (motion(t) @ [*i, 1.0])[:3]
        a, b = (i - o) / np.linalg.norm(i - o), (i_t - o_t) / np.linalg.norm(i_t - o_t)
        v, c = np.cross(a, b), a @ b
        k = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        r = np.eye(3) + k + k @ k / (1 + c)  # the smallest turn that takes a to b
        return about(i, r, i_t - i) if far else about(o, r, o_t - o)
    return [{"parts": [], "pivot": xyz(p), "keys": keys_t(lambda t, far=far: pose(t, far), end, p, np.eye(3))}
            for far, p in ((False, o), (True, i))]


def move_show(model, parts, orient, frame, moves, muscles, working, pts, peak, notes, pin, focus, zoom, chart_t,
              **extra):
    return {"model": model, "parts": parts, "orient": list(orient), "frame": frame, "moves": moves,
            "pin": pin, "focus": focus, "zoom": zoom, "chart_t": chart_t,
            "organ": {"tissue": tissue(muscles), "glow": [glow_keys(working, pts, peak)], "notes": notes}, **extra}


def r4(v):
    return [round(float(x), 4) for x in v]


def view(yaw, pitch=0.0, tip=0.0):
    """A show's "orient": the body turned by `yaw` (0 from the front, 90 from the right side, 180 from behind, -90 from
    the left), then seen from `pitch` degrees above. `tip` swings the model about its left-right line first."""
    return [round(v, 2) for v in euler(rot(X, pitch) @ rot(Z, yaw) @ rot(X, tip))]


def slide(show, yaw, right, tip=0.0):
    """The same shot with its subject moved `right` metres on screen (- is left), to make room for the labels."""
    d = (rot(Z, yaw) @ rot(X, tip)).T @ np.array([right, 0.0, 0.0])
    return {**show, "frame": [r4(np.array(c) - d) for c in show["frame"]], "focus": xyz(np.array(show["focus"]["xyz"]) - d)}


def swings(rest, peak, starts=(0.3, 3.8), out=1.1, back=1.0):
    """The movement as stops [(t, degrees)]: from `rest` to `peak` at each start (seconds after the shot's event),
    holding there until it goes back for the next; the last one holds, so the muscle is at full glow while it's named."""
    pts = [(0, rest)]
    for t, nxt in zip(starts, [*starts[1:], None]):
        pts += [(t, rest), (round(t + out, 2), peak)]
        if nxt:
            pts += [(round(nxt - back - 0.3, 2), peak), (round(nxt - 0.3, 2), rest)]
    return pts


def shifted(pts, rest):
    """The same stops counted from the resting pose, so the glow is dim at rest and full at the far end."""
    return [(t, v - rest) for t, v in pts]


SEND = "Send this to your A&P study partner 💪"
TAIL = {"goal": "study", "value": True, "flash_close": True, "caption_clear": True,
        "speed": 1.1, "line_gap": 0.26, "type_tail": 0.2, "outro_seconds": 0.64, "end_seconds": 1.2}


# ==================================================================================================== fmt-types-162
PH_ILIO = "[iliopsoas](ˌɪliˌoʊsˈoʊəs)"
PH_GMAX = "[gluteus maximus](ɡlˈuːtiəs mˈæksɪməs)"
PH_GMED = "[gluteus medius](ɡlˈuːtiəs mˈiːdiəs)"
PH_PIRI = "[piriformis](pˌɪɹɪfˈɔːɹmɪs)"
PH_GMIN = "[minimus](mˈɪnɪməs)"


def hip_lines():
    return {
        "flexion": [f"{n(1)}, flexion.", "Your thigh swings forward and up.",
                    f"A main mover is the {PH_ILIO},", "deep in the front of your hip."],
        "extension": [f"{n(2)}, extension.", "The opposite: your thigh swings back.",
                      f"A main mover is the {PH_GMAX},", "the big muscle of your buttock."],
        "abduction": [f"{n(3)}, abduction.", "Your leg lifts out to the side.",
                      f"A main mover is the {PH_GMED},", "on the side of your hip."],
        "adduction": [f"{n(4)}, adduction.", "The opposite: your leg comes back in.",
                      "Main movers are the adductor muscles,", "like the adductor longus, on your inner thigh."],
        "external": [f"{n(5)}, external rotation.", "Your thigh turns outward, so your bent leg swings in.",
                     "Main movers include small deep muscles behind your hip,", f"like the {PH_PIRI}."],
        "internal": [f"{n(6)}, internal rotation.", "The opposite: your thigh turns in, so your bent leg swings out.",
                     f"Main movers are the front fibers of the gluteus medius and {PH_GMIN}."],
    }


# The right leg about the hip's ball, the knee bending at the middle of the thigh bone's far end.
HIP, KNEE, _, LEG_F = limb("leg")
ANKLE = np.array([-0.0755, 0.036, 0.08])  # the top of the talus
FEMUR, PATELLA = "Femur.r", "Patella.r"
FOOT = ["Talus.r", "Calcaneus.r", "Navicular bone.r", "Cuboid bone.r", "Medial cuneiform bone.r",
        "Intermediate cuneiform bone.r", "Lateral cuneiform bone.r",
        *[f"{k} metatarsal bone.r" for k in ("First", "Second", "Third", "Fourth", "Fifth")],
        *[f"{p} phalanx of {k} finger of foot.r" for k in ("first", "second", "third", "fourth", "fifth")
          for p in ("Proximal", "Middle", "Distal") if (p, k) != ("Middle", "first")]]
SHIN = ["Tibia.r", "Fibula.r", *FOOT]
LEG = [FEMUR, PATELLA, *SHIN]
THIGH = [FEMUR, PATELLA]  # the leg cut at the knee, where the shin would only shrink the shot
PELVIS = ["Hip bone.r", "Hip bone.l", "Sacrum", "Coccyx"]
LUMBAR = [f"Vertebra L{i}" for i in range(1, 6)]
PSOAS, ILIAC, GMAX = "Psoas major muscle.r", "Iliacus muscle.r", "Gluteus maximus muscle.r"
GMED, GMIN = "Gluteus medius muscle.r", "Gluteus minimus muscle.r"
ADDL, ADDB, ADDM = "Adductor longus.r", "Adductor brevis muscle.r", "Adductor magnus muscle.r"
PIRI, QUADF, OBTI = "Piriformis muscle.r", "Quadratus femoris muscle.r", "Obturator internus muscle.r"
GEMS = ["Superior gemellus muscle.r", "Inferior gemellus muscle.r"]


def hip_moves(kind, pts, knee=None, parts=None, toes=0):
    """The leg about the hip: kind "flex" (forward, + degrees), "out" (to the side, +) or "turn" (about its own length,
    + inward). `knee`: stops of the knee's bend, which takes the shin and foot (and the kneecap half as far); `toes`:
    how far the relaxed foot points."""
    end = pts[-1][0]

    def hip(t):
        a = track(t, pts)
        r = {"flex": lambda: rot(X, -a), "out": lambda: rot(Y, a), "turn": lambda: rot(LEG_F[:, 2], a)}[kind]()
        return about(HIP, r)
    if knee is None:
        return [{"parts": parts or LEG, "pivot": xyz(HIP), "keys": keys_t(hip, end, HIP, np.eye(3))}]
    out = [{"parts": [FEMUR], "pivot": xyz(HIP), "keys": keys_t(hip, end, HIP, np.eye(3))}]
    for group, pivot, share in ((SHIN[:2], KNEE, 1.0), ([PATELLA], KNEE, 0.5), (FOOT, ANKLE, 1.0)):
        def motion(t, share=share, foot=group is FOOT):
            m = hip(t) @ about(KNEE, rot(LEG_F[:, 0], share * track(t, knee)))
            return m @ about(ANKLE, rot(X, toes)) if foot else m
        f = LEG_F if kind == "turn" else np.eye(3)
        out.append({"parts": group, "pivot": xyz(pivot), "axes": axes_json(pivot, f), "keys": keys_t(motion, end, pivot, f)})
    return out


def hip_show(parts, orient, frame, moves, muscles, working, pts, peak, notes, pin, focus, zoom, chart_t, **extra):
    return move_show("leg_mm", parts, orient, frame, moves, muscles, working, pts, peak, notes, pin, focus, zoom,
                     chart_t, **{"clear_parts": [p for p in parts if p in LEG or p in PELVIS], **extra})


# 1. flexion: the thigh swings forward and up, the knee bending (seen from the front and the inner side, the left hip
#    bone left out, so the iliacus shows in the pelvis's bowl and the psoas beside the spine)
H_FLEX = [(0, 0), (0.6, 0), (1.8, 78), (2.8, 78), (3.7, 32), (3.9, 32), (4.9, 78)]
HIP_FLEX = hip_show(
    ["Hip bone.r", "Sacrum", "Coccyx", *LUMBAR, *LEG, PSOAS, ILIAC], view(-48, 6),
    [[-0.2, -0.42, 0.42], [0.06, 0.12, 1.15]],
    hip_moves("flex", H_FLEX, knee=[(t, v * 80 / 78) for t, v in H_FLEX]),
    [PSOAS, ILIAC], [PSOAS, ILIAC], H_FLEX, 78,
    [note("ILIOPSOAS", ["L2", "END"], pt(PSOAS, [0.5, 0.0, 0.35]), [760, 660], CREAM)],
    pt(PSOAS, [0.5, 0.2, 0.5]), xyz((-0.08, -0.05, 0.86)), 0.8, 1.8, clear_parts=["Hip bone.r", *LEG],
    spans=[span(PSOAS, (-0.088, -0.02, 0.862), (-0.094, 0.02, 0.8), 0, 1),
           span(ILIAC, (-0.09, -0.02, 0.862), (-0.094, 0.02, 0.8), 0, 1)])

# 2. extension: from a little forward to 20 degrees back (seen from behind and the right side)
H_EXT = swings(25, -20, (1.2, 4.6))
HIP_EXT = hip_show(
    [*PELVIS, *THIGH, GMAX], view(128, 6), [[-0.2, -0.16, 0.42], [0.1, 0.2, 1.02]],
    hip_moves("flex", H_EXT, parts=THIGH), [GMAX], [GMAX], shifted(H_EXT, 25), 45,
    [note("GLUTEUS\nMAXIMUS", ["L2", "END"], pt(GMAX, [0.4, 1.0, 0.5]), [780, 520], CREAM)],
    xyz((-0.09, 0.09, 0.86)), xyz((-0.08, 0.05, 0.8)), 0.8, 1.8,
    spans=[span(GMAX, (-0.06, 0.06, 0.86), (-0.118, 0.022, 0.77), 0, 1)])

# 3. abduction: the leg lifts out to the side (seen from behind and the right side, where the gluteus medius sits)
H_ABD = swings(0, 40, (0.8, 4.0))
HIP_ABD = slide(hip_show(
    [*PELVIS, *THIGH, GMED], view(150, 6), [[-0.36, -0.05, 0.42], [0.14, 0.1, 1.02]],
    hip_moves("out", H_ABD, parts=THIGH), [GMED], [GMED], H_ABD, 40,
    [note("GLUTEUS\nMEDIUS", ["L2", "END"], pt(GMED, [0.4, 0.6, 0.6]), [780, 440], CREAM)],
    xyz((-0.125, 0.045, 0.93)), xyz((-0.12, 0.02, 0.84)), 0.9, 1.8,
    spans=[span(GMED, (-0.115, 0.025, 0.885), (-0.138, 0.03, 0.852), 0, 1)]), 150, 0.02)

# 4. adduction: the lifted leg comes back in (seen from the front); the adductor longus, brevis and magnus glow
H_ADD = swings(40, 0, (1.3, 4.8))
HIP_ADD = slide(hip_show(
    [*PELVIS, *THIGH, ADDL, ADDB, ADDM], view(-14, 4), [[-0.36, -0.05, 0.42], [0.14, 0.1, 1.02]],
    hip_moves("out", H_ADD, parts=THIGH), [ADDL, ADDB, ADDM], [ADDL, ADDB, ADDM], shifted(H_ADD, 40), 40,
    [note("ADDUCTOR\nLONGUS", ["L2", "END"], pt(ADDL, [0.5, 0.0, 0.5]), [745, 1000], CREAM)],
    xyz((-0.04, -0.03, 0.8)), xyz((-0.09, 0.0, 0.76)), 0.95, 1.8,
    spans=[span(ADDL, (-0.02, -0.04, 0.8), (-0.088, -0.005, 0.73), 0, 1),
           span(ADDB, (-0.025, -0.027, 0.81), (-0.09, -0.004, 0.77), 0, 1),
           span(ADDM, (-0.025, 0.018, 0.77), (-0.085, 0.01, 0.7), 0, 1)]), -14, -0.07)

# 5 and 6. rotation: the knee bent to 90 degrees when the shot opens (as 148's elbow), so the shin shows the thigh
#    turning about its own length: outward swings the bent leg in, inward swings it out.
BENT = [(0, 90)]
H_ER = swings(0, -40, (1.8, 6.0))  # seen from behind, the shin toward us; the deep rotators glow
HIP_ER = slide(hip_show(
    ["Hip bone.r", "Sacrum", "Coccyx", *LEG, PIRI, *GEMS, OBTI, QUADF], view(155, 22),
    [[-0.2, -0.05, 0.4], [0.06, 0.45, 1.0]],
    hip_moves("turn", H_ER, knee=BENT, toes=45), [PIRI, *GEMS, OBTI, QUADF], [PIRI, *GEMS, OBTI, QUADF], H_ER, 40,
    [note("PIRIFORMIS", ["L3", "END"], pt(PIRI, [0.5, 1.0, 0.5]), [320, 580], CREAM)],
    pt(PIRI, [0.5, 1.0, 0.5]), xyz((-0.07, 0.03, 0.78)), 0.95, 1.8, clear_parts=LEG,
    spans=[span(PIRI, (-0.075, 0.045, 0.885), (-0.122, 0.022, 0.86), 0, 1),
           span(GEMS[0], (-0.07, 0.04, 0.862), (-0.112, 0.018, 0.855), 0, 1),
           span(GEMS[1], (-0.075, 0.05, 0.845), (-0.112, 0.018, 0.845), 0, 1),
           span(OBTI, (-0.065, 0.045, 0.85), (-0.11, 0.019, 0.847), 0, 1),
           span(QUADF, (-0.07, 0.036, 0.82), (-0.105, 0.03, 0.815), 0, 1)]), 155, 0.06)

H_IR = swings(0, 38, (2.0, 6.0))  # seen from the front and the right side; the gluteus medius and minimus glow
HIP_IR = slide(hip_show(
    ["Hip bone.r", "Sacrum", "Coccyx", *LEG, GMED, GMIN], view(76, 18), [[-0.3, -0.05, 0.4], [0.06, 0.45, 1.0]],
    hip_moves("turn", H_IR, knee=BENT, toes=45), [GMED, GMIN], [GMED, GMIN], H_IR, 38,
    [note("GLUTEUS MEDIUS\nAND MINIMUS", ["L2", "END"], pt(GMED, [0.4, 0.1, 0.4]), [335, 720], CREAM)],
    xyz((-0.135, -0.005, 0.92)), xyz((-0.11, 0.15, 0.76)), 0.92, 1.8, clear_parts=LEG,
    spans=[span(GMED, (-0.12, 0.02, 0.885), (-0.138, 0.028, 0.852), 0, 1),
           span(GMIN, (-0.12, 0.005, 0.88), (-0.14, 0.016, 0.86), 0, 1)]), 76, 0.03)

HIP_CHART = {"flexion": ["1/6 FLEXION", "Flexion", "iliopsoas"], "extension": ["2/6 EXTENSION", "Extension", "gluteus maximus"],
             "abduction": ["3/6 ABDUCTION", "Abduction", "gluteus medius"],
             "adduction": ["4/6 ADDUCTION", "Adduction", "the adductors"],
             "external": ["5/6 EXTERNAL", "Ext. rotation", "deep rotators"],
             "internal": ["6/6 INTERNAL", "Int. rotation", "gluteus medius,", "minimus"]}


# where each yellow label's elbow sits (x, y) and which side of it the name runs (1 right, -1 left): always on empty
# background, off the glowing muscle, the note boxes and the ANATOMY ACE mark
HIP_PLACES = {"flexion": [[450, 400], -1], "extension": [[510, 790], -1], "abduction": [[522, 760], -1],
              "adduction": [[553, 820], 1], "external": [[490, 430], -1], "internal": [[490, 540], -1]}


def types_of(chart, lines, shows, places):
    """The video's types: {name: [on-screen label, *closing chart rows]}, its spoken lines, its shows and its yellow
    labels' places."""
    return [{**ty(k, label, rows, "none", lines[k], shows[k]), "label_place": places[k]}
            for k, (label, *rows) in chart.items()]


def hip_types():
    return types_of(HIP_CHART, hip_lines(), {"flexion": HIP_FLEX, "extension": HIP_EXT, "abduction": HIP_ABD,
                                             "adduction": HIP_ADD, "external": HIP_ER, "internal": HIP_IR}, HIP_PLACES)


# ==================================================================================================== fmt-types-163
PH_CARPI = "[carpi](kˈɑːɹpˌaɪ)"
PH_RAD = "[radialis](ɹˌeɪdiˈeɪlɪs)"
PH_ULN = "[ulnaris](ʌlnˈɛɹɪs)"
PH_SUP = "[supinator](sˈuːpᵻnˌeɪɾɚ)"
PH_PQ = "[pronator quadratus](pɹˈoʊnˌeɪɾɚ kwɑːdɹˈeɪɾəs)"
PH_TERES = "[teres](tˈɛɹiːz)"
PH_PRON = "[pronator](pɹˈoʊnˌeɪɾɚ)"


def wrist_lines():
    return {
        "flexion": [f"{n(1)}, wrist flexion.", "Your hand bends toward your palm.",
                    f"Main movers are the flexor {PH_CARPI} muscles,", "on the front of your forearm."],
        "extension": [f"{n(2)}, wrist extension.", "The opposite: your hand bends back.",
                      f"Main movers are the extensor {PH_CARPI} muscles,", "on the back of your forearm."],
        "radial": [f"{n(3)}, radial deviation.", "Your hand tips toward your thumb.",
                   "Main movers are the thumb-side pair,", f"your flexor and extensor {PH_CARPI} {PH_RAD}, pulling together."],
        "ulnar": [f"{n(4)}, [ulnar](ˈʌlnɚ) deviation.", "The opposite: your hand tips toward your pinky.",
                  "Main movers are the pinky-side pair,", f"the flexor and extensor {PH_CARPI} {PH_ULN}."],
        "supination": [f"{n(5)}, supination.", "Your forearm turns your palm up.",
                       f"Main movers are the {PH_SUP} and your biceps,", "which is strongest when your elbow is bent."],
        "pronation": [f"{n(6)}, [pronation](pɹoʊnˈeɪʃən).", "The opposite: your palm turns down.",
                      f"A main mover is the {PH_PQ}, near your wrist,", f"helped by the {PH_PRON} {PH_TERES}."],
    }


# The right forearm and hand. Wrist bends turn the hand about the palm's own axes (scripts/wrist_moves_bank.py: the atlas
# hand is curled and leans forward): about X for flexion (+ here) and extension, about the palm's normal N for the
# deviations (+ toward the pinky). The forearm turns about the line from the radius's head to the ulna's head.
CARPI = {"fcr": ["Flexor carpi radialis muscle.r"],
         "fcu": ["Humeral head of flexor carpi ulnaris muscle.r", "Ulnar head of flexor carpi ulnaris muscle.r"],
         "ecr": ["Extensor carpi radialis longus muscle.r", "Extensor carpi radialis brevis muscle.r"],
         "ecu": ["Humeral head of extensor carpi ulnaris muscle.r", "Ulnar head of extensor carpi ulnaris muscle.r"]}
FCR, FCU, ECR, ECU = CARPI["fcr"][0], CARPI["fcu"][0], CARPI["ecr"][0], CARPI["ecu"][0]
ARM_BONES = ["Humerus.r", "Radius.r", "Ulna.r"]


def wrist_show(which, yaw, right, moves, pts, peak, notes, pin, zoom=1.0, chart_t=1.8, **extra):
    """Wrist shots: the forearm still, the hand moving; `which` names the CARPI muscles at work."""
    ms = [m for k in which for m in CARPI[k]]
    # each tendon bends over the wrist only: the forearm's above it, the hand's below
    spans = [span(m, (-0.262, -0.014, 0.876), (-0.265, -0.022, 0.84), 0, 1) for m in ms]
    return slide(move_show("arm_mm", [*ARM_BONES, *HAND_ONLY, *ms], view(yaw, 5), [[-0.36, -0.12, 0.69], [-0.17, 0.08, 1.12]], moves,
                     ms, ms, pts, peak, notes, pin, xyz((-0.255, -0.01, 0.9)), zoom, chart_t,
                     **{"spans": spans, "clear_parts": HAND_ONLY, **extra}), yaw, right)


def wrist_moves(axis, pts):
    return [{"parts": HAND_ONLY, "pivot": xyz(WRIST),
             "keys": keys_t(lambda t: about(WRIST, rot(axis, track(t, pts))), pts[-1][0], WRIST, np.eye(3))}]


# 1. flexion: seen from the front and the pinky side, where both flexor carpi muscles show
W_FLEX = swings(0, 58, (1.1, 4.6))
WRIST_FLEX = wrist_show(["fcr", "fcu"], -50, 0.028, wrist_moves(-X, W_FLEX), W_FLEX, 58,
                        [note("FLEXOR\nCARPI RADIALIS", ["L2", "END"], pt(FCR, [0.5, 0.0, 0.6]), [300, 510], CREAM),
                         note("FLEXOR\nCARPI ULNARIS", ["L2+0.3", "END"], pt(FCU, [0.6, 0.3, 0.5]), [300, 650], BLUE)],
                        xyz((-0.236, -0.004, 1.0)))
# 2. extension: seen from behind and the pinky side, where the extensor carpi muscles show
W_EXT = swings(0, 50, (1.5, 5.0))
WRIST_EXT = wrist_show(["ecr", "ecu"], -125, 0.02, wrist_moves(X, W_EXT), W_EXT, 50,
                       [note("EXTENSOR\nCARPI RADIALIS", ["L2", "END"], pt(ECR, [0.3, 0.8, 0.6]), [300, 510], CREAM),
                        note("EXTENSOR\nCARPI ULNARIS", ["L2+0.3", "END"], pt(ECU, [0.5, 1.0, 0.5]), [300, 650], BLUE)],
                       xyz((-0.262, 0.03, 1.03)))
# 3. radial deviation: seen from the front and the thumb side
W_RAD = swings(0, -22, (1.6, 4.8, 7.4))
WRIST_RAD = wrist_show(["fcr", "ecr"], 35, -0.035, wrist_moves(PALM, W_RAD), W_RAD, 22,
                       [note("FLEXOR\nCARPI RADIALIS", ["L3", "END"], pt(FCR, [0.5, 0.0, 0.5]), [720, 510], CREAM),
                        note("EXTENSOR\nCARPI RADIALIS", ["L3+0.3", "END"], pt(ECR, [0.0, 0.4, 0.5]), [720, 650], BLUE)],
                       xyz((-0.236, -0.004, 1.0)))
# 4. ulnar deviation: seen from behind and the pinky side
W_ULN = swings(0, 34, (2.0, 5.0, 7.4))
WRIST_ULN = wrist_show(["fcu", "ecu"], -155, -0.02, wrist_moves(PALM, W_ULN), W_ULN, 34,
                       [note("FLEXOR\nCARPI ULNARIS", ["L3", "END"], pt(FCU, [1.0, 0.8, 0.5]), [720, 510], CREAM),
                        note("EXTENSOR\nCARPI ULNARIS", ["L3+0.3", "END"], pt(ECU, [0.5, 1.0, 0.5]), [720, 650], BLUE)],
                       xyz((-0.232, 0.03, 1.0)))

# 5 and 6. the forearm turning, the elbow bent to 90 degrees: the ulna stays still, the radius and hand turn about it.
#    The model's forearm keeps its hanging place and the UPPER ARM is bent up from it (so the turn is a plain turn about
#    one line, no gimbal lock), then view(tip=-90) lays the forearm level again. In these shots' coordinates the forearm
#    runs down -z, the upper arm along -y.
_, ELBOW, _, ARM_F = limb("arm")
R_HEAD, U_HEAD = np.array([-0.2378, 0.0283, 1.0896]), np.array([-0.2462, -0.0135, 0.8627])
F_AXIS = (R_HEAD - U_HEAD) / np.linalg.norm(R_HEAD - U_HEAD)
BICEPS = ["Long head of biceps brachii muscle.r", "Short head of biceps brachii muscle.r"]
SUPI, PQ = "Supinator muscle.r", "Pronator quadratus muscle.r"
PT = ["Superficial head of pronator teres muscle.r", "Deep head of pronator teres muscle.r"]


def forearm_moves(pts, bend=90, upper=("Scapula.r", "Humerus.r")):
    """Group 1 (the upper arm, the elbow bent by `bend`) and group 2 (the radius and hand, pronated by pts degrees about
    the still ulna; 0 is palm up)."""
    f = frame_of(ARM_F[:, 0], F_AXIS)
    e = rot(ARM_F[:, 0], bend)
    return [{"parts": list(upper), "pivot": xyz(ELBOW), "keys": [[0, *[round(v, 2) for v in euler(e)]]]},
            {"parts": ["Radius.r", *HAND_ONLY], "pivot": xyz(U_HEAD), "axes": axes_json(U_HEAD, f),
             "keys": keys_t(lambda t: about(U_HEAD, rot(F_AXIS, track(t, pts))), pts[-1][0], U_HEAD, f)}]


TURN = 120
# the biceps's belly where the bent-up arm carries it (a pin on the muscle itself would stay with the hanging arm)
BICEPS_PIN = xyz((about(ELBOW, rot(ARM_F[:, 0], 90)) @ np.array([-0.2306, 0.011, 1.2112, 1.0]))[:3])
F_SUP = swings(TURN, 0, (1.0, 4.8))
FOREARM_SUP = move_show(
    "arm_mm", ["Scapula.r", *ARM_BONES, *HAND_ONLY, SUPI, *BICEPS], view(90, 12, -90), [[-0.36, -0.36, 0.7], [-0.08, 0.08, 1.12]],
    forearm_moves(F_SUP), [SUPI, *BICEPS], [SUPI, *BICEPS], shifted(F_SUP, TURN), TURN,
    [note("BICEPS", ["L2+0.3", "END"], BICEPS_PIN, [740, 560], BLUE),
     note("SUPINATOR", ["L2", "END"], pt(SUPI, [0.0, 0.3, 0.5]), [740, 700], CREAM)],
    BICEPS_PIN, xyz((-0.22, -0.14, 0.935)), 0.95, 1.8,
    spans=[span(SUPI, (-0.236, 0.05, 1.1), (-0.243, 0.03, 1.06), 0, 2),
           *[span(b, (-0.215, 0.01, 1.14), (-0.232, 0.02, 1.066), 1, 2) for b in BICEPS]],
    clear_parts=["Humerus.r", "Radius.r", "Ulna.r", *HAND_ONLY])

# The pronator teres runs from the inner elbow to the middle of the radius, which turns 110 degrees under it: each head
# swings on its own pair of helper groups (3 and 4, 5 and 6). The upper head's origin, on the humerus, also slides a
# little when the upper arm is bent up.
PT_ENDS = [((-0.1976, 0.0304, 1.1197), (-0.2629, 0.0158, 0.9908), (0, -0.0007, -0.0173)),
           ((-0.2142, 0.0252, 1.0794), (-0.2621, 0.0151, 0.9954), (0, 0, 0))]
F_PRO = swings(0, 110, (1.6, 5.2), out=1.4)
FOREARM_PRO = move_show(
    "arm_mm", [*ARM_BONES, *HAND_ONLY, PQ, *PT], view(-75, 16, -90), [[-0.36, -0.2, 0.7], [-0.12, 0.08, 1.12]],
    [*forearm_moves(F_PRO, upper=("Humerus.r",)),
     *[m for o, i, lift in PT_ENDS
       for m in swing_groups(o, i, lambda t: about(U_HEAD, rot(F_AXIS, track(t, F_PRO))), F_PRO[-1][0], lift)]], [PQ, *PT], [PQ, *PT], F_PRO, 110,
    [note("PRONATOR\nQUADRATUS", ["L2", "END"], pt(PQ, [0.6, 0.0, 0.5]), [300, 590], CREAM),
     note("PRONATOR\nTERES", ["L3", "END"], xyz((-0.2243, 0.0028, 1.0639)), [610, 490], BLUE)],
    pt(PQ, [0.5, 0.0, 0.5]), xyz((-0.24, 0.0, 0.91)), 0.78, 1.8,
    spans=[span(PQ, (-0.248, -0.013, 0.897), (-0.262, -0.013, 0.897), 0, 2),
           span(PT[0], *PT_ENDS[0][:2], 3, 4), span(PT[1], *PT_ENDS[1][:2], 5, 6)],
    clear_parts=["Radius.r", "Ulna.r", *HAND_ONLY])

WRIST_CHART = {"flexion": ["1/6 FLEXION", "Flexion", "flexor carpi group"],
               "extension": ["2/6 EXTENSION", "Extension", "extensor carpi group"],
               "radial": ["3/6 RADIAL", "Radial dev.", "carpi radialis pair"],
               "ulnar": ["4/6 ULNAR", "Ulnar dev.", "carpi ulnaris pair"],
               "supination": ["5/6 SUPINATION", "Supination", "supinator, biceps"],
               "pronation": ["6/6 PRONATION", "Pronation", "pronator quadratus,", "teres"]}


WRIST_PLACES = {"flexion": [[450, 400], -1], "extension": [[522, 400], -1], "radial": [[590, 400], 1],
                "ulnar": [[590, 400], 1], "supination": [[540, 450], 1], "pronation": [[525, 1140], -1]}


def wrist_types():
    return types_of(WRIST_CHART, wrist_lines(), {
        "flexion": WRIST_FLEX, "extension": WRIST_EXT, "radial": WRIST_RAD, "ulnar": WRIST_ULN,
        "supination": FOREARM_SUP, "pronation": FOREARM_PRO}, WRIST_PLACES)


# ==================================================================================================== fmt-types-166
PH_DORSI = "[dorsiflexion](dˌɔːɹsəflˈɛkʃən)"
PH_PLANT = "[plantarflexion](plˈæntɚflˌɛkʃən)"
PH_TIB = "[tibialis](tˌɪbiˈælɪs)"
PH_GASTROC = "[gastrocnemius](ɡˌæstɹəknˈiːmiəs)"
PH_SOL = "[soleus](sˈoʊliəs)"
PH_FIB = "[fibularis](fˌɪbjəlˈɛɹɪs)"
PH_HAL = "[hallucis](hˈæljʊsɪs)"
PH_EVER = "[eversion](ˌiːvˈɜːʒən)"


def ankle_lines():
    return {
        "dorsi": [f"{n(1)}, {PH_DORSI}.", "Your foot lifts toward your shin.",
                  f"A main mover is the {PH_TIB} anterior,", "on the front of your shin."],
        "plantar": [f"{n(2)}, {PH_PLANT}.", "The opposite: your foot points down, like on tiptoe.",
                    "Main movers are your calf muscles,", f"the {PH_GASTROC} and the {PH_SOL}."],
        "inversion": [f"{n(3)}, inversion.", "The sole of your foot turns in.",
                      f"A main mover is the {PH_TIB} posterior,", "deep behind your shin bone."],
        "eversion": [f"{n(4)}, {PH_EVER}.", "The opposite: the sole turns out.",
                     f"Main movers are the {PH_FIB} longus and brevis,", "on the outside of your lower leg."],
        "toe_up": [f"{n(5)}, toe extension.", "Your big toe lifts up.",
                   f"A main mover is the extensor {PH_HAL} longus.", "[Hallucis](hˈæljʊsɪs) just means of the big toe."],
        "toe_down": [f"{n(6)}, toe flexion.", "The opposite: your big toe curls down.",
                     f"A main mover is the flexor {PH_HAL} longus,", "which helps you push off when you walk."],
    }


# The right foot. It bends up and down about the ankle (a line through the talus's dome, square to the foot, which points
# a little outward), rolls in and out under the talus about its own length (the real subtalar axis slants more, which
# would also swing the toes sideways and hide the roll), and
# the big toe bends at its two joints.
TROCH, ANKLE_AX = np.array([-0.0755, 0.038, 0.066]), np.array([1.0, -0.13, 0.1])
SUBTALAR, SUB_AX = np.array([-0.078, 0.02, 0.05]), np.array([0.18, -0.96, 0.2])
MTP, IP, TOE_AX = np.array([-0.073, -0.079, 0.022]), np.array([-0.079, -0.110, 0.017]), np.array([0.98, -0.2, 0.0])
TOE1, TOE2 = "Proximal phalanx of first finger of foot.r", "Distal phalanx of first finger of foot.r"
TIBA, TIBP, EHL = "Tibialis anterior muscle.r", "Tibialis posterior muscle.r", "Extensor hallucis longus muscle.r"
FHL, SOLEUS, ACHILLES = "Flexor hallucis longus muscle.r", "Soleus muscle.r", "Calcaneal tendon.r"
GASTROC = ["Medial head of gastrocnemius muscle.r", "Lateral head of gastrocnemius muscle.r"]
FIBL, FIBB = "Fibularis longus muscle.r", "Fibularis brevis muscle.r"


def turn(parts, pivot, axis, pts):
    """One group turning about `axis` through `pivot` by the stops' degrees."""
    return {"parts": parts, "pivot": xyz(pivot),
            "keys": keys_t(lambda t: about(pivot, rot(axis, track(t, pts))), pts[-1][0], pivot, np.eye(3))}


def flipped(pts):
    return [(t, -v) for t, v in pts]


def ankle_show(parts, orient, frame, moves, muscles, pts, peak, notes, pin, focus, zoom, **extra):
    """An ankle or toe shot: only the foot has to clear the captions, so the shin may run off the top."""
    return move_show("leg_mm", [*parts, *muscles], orient, frame, moves, muscles, muscles, pts, peak, notes, pin, focus,
                     zoom, 1.8, **{"clear_parts": FOOT, **extra})


SIDE_BOX, FRONT_BOX = [[-0.16, -0.17, -0.03], [-0.03, 0.09, 0.42]], [[-0.18, -0.17, -0.03], [-0.02, 0.09, 0.42]]
# 1. dorsiflexion: the foot lifts from a little pointed to 22 degrees up (seen from the outer side and the front)
A_DORSI = swings(-22, 22, (0.9, 4.0))
ANKLE_DORSI = slide(ankle_show(SHIN, view(66, 6), SIDE_BOX,
                         [turn(FOOT, TROCH, ANKLE_AX, flipped(A_DORSI))], [TIBA], shifted(A_DORSI, -22), 44,
                         [note("TIBIALIS\nANTERIOR", ["L3", "END"], pt(TIBA, [0.0, 0.2, 0.7]), [780, 330], CREAM)],
                         xyz((-0.0947, 0.0072, 0.2347)), xyz((-0.09, -0.04, 0.2)), 0.95,
                         spans=[span(TIBA, (-0.075, 0.012, 0.105), (-0.062, -0.012, 0.06), 0, 1)]), 66, 0.01)

# 2. plantarflexion: the foot points down (seen from the inner side and behind); the calf is pulled up with the heel
A_PLANT = swings(12, -45, (1.3, 5.0))
CALF_ENDS = ((-0.085, 0.055, 0.46), (-0.071, 0.088, 0.035))
ANKLE_PLANT = slide(ankle_show([FEMUR, *SHIN], view(-108, 4), [[-0.16, -0.17, -0.08], [-0.03, 0.09, 0.5]],
                         [turn(FOOT, TROCH, ANKLE_AX, flipped(A_PLANT)),
                          *swing_groups(*CALF_ENDS, lambda t: about(TROCH, rot(ANKLE_AX, -track(t, A_PLANT))), A_PLANT[-1][0])],
                         [*GASTROC, SOLEUS, ACHILLES], shifted(A_PLANT, 12), 57,
                         [note("GASTROCNEMIUS", ["L4", "END"], pt(GASTROC[0], [1.0, 0.7, 0.4]), [332, 420], CREAM),
                          note("SOLEUS", ["L4+0.6", "END"], pt(SOLEUS, [0.75, 0.402, 0.349], follow=True), [332, 560], BLUE)],
                         xyz((-0.0664, 0.0221, 0.1234)), xyz((-0.09, -0.03, 0.2)), 1.0,
                         spans=[span(m, *CALF_ENDS, 2, 3) for m in [*GASTROC, SOLEUS, ACHILLES]]), -108, 0.03)

# 3 and 4. inversion and eversion: the foot rolls in and out under the talus. Both seen from the front and a little
#    below, so the pair reads as one movement and its opposite.
A_INV = swings(-6, 36, (1.0, 4.4))
ROLL, ROLL_VIEW = [p for p in FOOT if p != "Talus.r"], view(8, -7)
ANKLE_INV = slide(ankle_show(SHIN, ROLL_VIEW, FRONT_BOX,
                       [turn(ROLL, SUBTALAR, SUB_AX, A_INV)], [TIBP], shifted(A_INV, -6), 42,
                       [note("TIBIALIS\nPOSTERIOR", ["L3", "END"], pt(TIBP, [0.091, 0.839, 0.773], follow=True), [768, 580], CREAM)],
                       xyz((-0.0939, 0.0247, 0.3192)), xyz((-0.09, 0.0, 0.2)), 0.95,
                       spans=[span(TIBP, (-0.055, 0.053, 0.082), (-0.058, 0.012, 0.055), 0, 1)]), 8, -0.02)
A_EV = swings(30, -22, (1.1, 4.8))
ANKLE_EV = slide(ankle_show(SHIN, ROLL_VIEW, FRONT_BOX,
                      [turn(ROLL, SUBTALAR, SUB_AX, A_EV)], [FIBL, FIBB], shifted(A_EV, 30), 52,
                      [note("FIBULARIS\nLONGUS", ["L3", "END"], pt(FIBL, [0.0, 0.3, 0.75]), [762, 560], CREAM),
                       note("FIBULARIS\nBREVIS", ["L3+0.6", "END"], pt(FIBB, [0.0, 0.2, 0.5]), [762, 700], BLUE)],
                      xyz((-0.1205, 0.029, 0.3347)), xyz((-0.09, 0.0, 0.2)), 0.95,
                      spans=[span(m, (-0.098, 0.059, 0.075), (-0.1, 0.035, 0.045), 0, 1) for m in (FIBL, FIBB)]), 8, -0.01)

# 5 and 6. the big toe: up at its base joint (from the outer side and above, where the muscle shows between the bones),
#    down at both joints (from the inner side, where the tendon runs under the foot)
A_UP = swings(0, 65, (0.9, 3.6))
ANKLE_UP = slide(ankle_show(SHIN, view(66, 14), [[-0.16, -0.17, -0.02], [-0.03, 0.09, 0.38]],
                      [turn([TOE1, TOE2], MTP, TOE_AX, flipped(A_UP))], [EHL], A_UP, 65,
                      [note("EXTENSOR\nHALLUCIS LONGUS", ["L3", "END"], pt(EHL, [0.2, 0.7, 0.6]), [704, 500], CREAM)],
                      xyz((-0.073, -0.088, 0.03)), xyz((-0.09, -0.045, 0.12)), 0.78,
                      spans=[span(EHL, (-0.073, -0.066, 0.035), (-0.077, -0.1, 0.03), 0, 1)]), 66, 0.018)
A_DOWN = swings(20, -35, (1.2, 4.6))


def toe_tip(t):
    """The toe's end bone: it follows its base joint and curls some more at its own."""
    a = track(t, A_DOWN)
    return about(MTP, rot(TOE_AX, -a)) @ about(IP, rot(TOE_AX, max(0.0, -a) * 1.2))


ANKLE_DOWN = slide(ankle_show(SHIN, view(-98, -3), [[-0.16, -0.17, -0.02], [-0.03, 0.09, 0.38]],
                        [turn([TOE1], MTP, TOE_AX, flipped(A_DOWN)),
                         {"parts": [TOE2], "pivot": xyz(IP), "keys": keys_t(toe_tip, A_DOWN[-1][0], IP, np.eye(3))}],
                        [FHL], shifted(A_DOWN, 20), 55,
                        [note("FLEXOR\nHALLUCIS LONGUS", ["L3", "END"], pt(FHL, [0.458, 0.962, 0.554], follow=True), [318, 520], CREAM)],
                        xyz((-0.073, -0.088, 0.02)), xyz((-0.09, -0.045, 0.12)), 0.78,
                        spans=[span(FHL, (-0.072, -0.068, 0.012), (-0.08, -0.114, 0.012), 0, 2)]), -98, 0.0)

ANKLE_CHART = {"dorsi": ["1/6 DORSIFLEX", "Dorsiflexion", "tibialis anterior"],
               "plantar": ["2/6 PLANTARFLEX", "Plantarflexion", "gastrocnemius,", "soleus"],
               "inversion": ["3/6 INVERSION", "Inversion", "tibialis posterior"],
               "eversion": ["4/6 EVERSION", "Eversion", "fibularis longus,", "brevis"],
               "toe_up": ["5/6 TOE EXTENSION", "Toe extension", "extensor", "hallucis longus"],
               "toe_down": ["6/6 TOE FLEXION", "Toe flexion", "flexor", "hallucis longus"]}
ANKLE_PLACES = {"dorsi": [[584, 560], 1], "plantar": [[580, 740], -1], "inversion": [[578, 430], 1],
                "eversion": [[598, 430], 1], "toe_up": [[468, 780], 1], "toe_down": [[546, 780], -1]}


def ankle_types():
    return types_of(ANKLE_CHART, ankle_lines(), {
        "dorsi": ANKLE_DORSI, "plantar": ANKLE_PLANT, "inversion": ANKLE_INV, "eversion": ANKLE_EV,
        "toe_up": ANKLE_UP, "toe_down": ANKLE_DOWN}, ANKLE_PLACES)


# ==================================================================================================== fmt-types-165
PH_SEMIT = "[semitendinosus](sˌɛmitˌɛndɪnˈoʊsʌs)"
PH_SEMIM = "[semimembranosus](sˌɛmimˌɛmbɹənˈoʊsʌs)"
PH_FEM = "[femoris](fˈɛmɚɹɪs)"


def nth(i, of):
    """n() for a set that isn't six: the on-screen "i/of", voiced as the number alone."""
    return f"[{i}/{of}]({NUM[i]})"


def knee_lines():
    return {
        "flexion": [f"{nth(1, 4)}, flexion.", "Your knee bends, and your heel comes toward your buttock.",
                    "Main movers are your hamstrings,", "the muscles on the back of your thigh."],
        "extension": [f"{nth(2, 4)}, extension.", "The opposite: your knee straightens, like kicking a ball.",
                      "The main movers are your quadriceps,", "on the front of your thigh, pulling through your kneecap."],
        "internal": [f"{nth(3, 4)}, internal rotation.", "This one only works with your knee bent.",
                     "Your shin turns in, so your toes point inward.", "Main movers include your inner hamstrings,",
                     f"the {PH_SEMIT} and {PH_SEMIM}."],
        "external": [f"{nth(4, 4)}, external rotation.", "The opposite: your shin turns out, so your toes point outward.",
                     "The main mover is your outer hamstring,", f"the biceps {PH_FEM}."],
    }


SEMIT, SEMIM = "Semitendinosus muscle.r", "Semimembranosus muscle.r"
BFL, BFS = "Long head of biceps femoris muscle.r", "Short head of biceps femoris muscle.r"
QUADS = ["Rectus femoris muscle.r", "Vastus lateralis muscle.r", "Vastus medialis muscle.r", "Vastus intermedius muscle.r"]
# where each hamstring starts (the sit bone, or the back of the thigh bone) and ends (just below the knee)
HAMS = {SEMIT: ((-0.053, 0.047, 0.80), (-0.059, 0.028, 0.375)), SEMIM: ((-0.045, 0.037, 0.80), (-0.055, 0.03, 0.40)),
        BFL: ((-0.062, 0.055, 0.80), (-0.122, 0.044, 0.40)), BFS: ((-0.10, 0.021, 0.66), (-0.121, 0.045, 0.405))}


def knee_show(orient, frame, muscles, bend, spin, pts, peak, notes, pin, focus, zoom, chart_t=3.0, **extra):
    """The thigh still, the shin and foot bending (`bend`, degrees) and turning about their own length (`spin`, +
    inward) at the knee, the kneecap gliding round the thigh bone's rounded end about three
    quarters as far. Each hamstring swings on its own pair of helper groups."""
    end, ax = pts[-1][0], LEG_F[:, 0]

    def shin(t):
        return about(KNEE, rot(ax, track(t, bend))) @ about(KNEE, rot(LEG_F[:, 2], track(t, spin)))

    def kneecap(t):  # it sinks 17 mm toward the joint as the knee bends, staying on the bone
        b = track(t, bend)
        r = rot(ax, 0.75 * b)
        return about(KNEE, r, r @ np.array([0.0, 0.017, 0.0]) * min(1.0, b / 80))
    moves = [{"parts": SHIN, "pivot": xyz(KNEE), "axes": axes_json(KNEE, LEG_F), "keys": keys_t(shin, end, KNEE, LEG_F)},
             {"parts": [PATELLA], "pivot": xyz(KNEE), "axes": axes_json(KNEE, LEG_F),
              "keys": keys_t(kneecap, end, KNEE, LEG_F)}]
    spans = []
    for m in muscles:
        if m in HAMS:
            spans.append(span(m, *HAMS[m], len(moves) + 1, len(moves) + 2))
            moves += swing_groups(*HAMS[m], shin, end)
        else:  # the quadriceps' tendon bends over the front of the knee
            spans.append(span(m, (-0.086, -0.008, 0.475), (-0.083, -0.004, 0.385), 0, 1))
    return move_show("leg_mm", [*LEG, *muscles], orient, frame, moves, muscles, muscles, pts, peak, notes, pin, focus,
                     zoom, chart_t, **{"clear_parts": LEG, "spans": spans, **extra})


# 1. flexion: standing, the heel comes up behind (seen from the outer side and a little behind)
K_STILL = [(0, 0)]
K_FLEX = swings(8, 112, (1.4, 5.2), out=1.3)
KNEE_FLEX = slide(knee_show(view(98, 4), [[-0.16, -0.12, 0.08], [-0.02, 0.4, 0.9]], [BFL, BFS, SEMIT, SEMIM], K_FLEX,
                            K_STILL, shifted(K_FLEX, 8), 104,
                            [note("HAMSTRINGS", ["L3", "END"], xyz((-0.1, 0.07, 0.66)), [290, 380], CREAM)],
                            xyz((-0.11, 0.065, 0.56)), xyz((-0.09, 0.1, 0.5)), 0.95), 98, 0.12)
# 2. extension: sitting, the thigh level, the shin kicks up (seen from the outer side and the front)
K_EXT = swings(90, 3, (1.4, 5.2), out=1.3)
KNEE_EXT = slide(knee_show(view(42, 8, -90), [[-0.16, -0.05, 0.0], [-0.02, 0.45, 0.88]], QUADS, K_EXT, K_STILL,
                     shifted(K_EXT, 90), 87,
                     [note("QUADRICEPS", ["L3", "END"], xyz((-0.12, -0.05, 0.65)), [294, 830], CREAM)],
                     xyz((-0.09, -0.02, 0.44)), xyz((-0.09, 0.12, 0.4)), 0.95), 42, 0.04, -90)
# 3 and 4. the bent knee turns: sitting, the foot swings in (seen from the inner side) and out (from the outer side),
#    both from the front and above, so the turn shows
K_BENT = [(0, 90)]
SHIN_PIN = xyz((about(KNEE, rot(LEG_F[:, 0], 90)) @ np.array([-0.08, 0.02, 0.17, 1.0]))[:3])  # on the bent shin
RIGHT_OUT = (rot(Z, 36) @ rot(X, -90))[0]  # screen right in shot 4, where only this line stays on the shin all along
SHIN_PIN_OUT = xyz(np.array(SHIN_PIN["xyz"]) + (-0.331 - RIGHT_OUT @ np.array(SHIN_PIN["xyz"])) * RIGHT_OUT)
K_IN = swings(-10, 30, (3.0, 6.4))
KNEE_IN = slide(knee_show(view(-36, 22, -90), [[-0.16, -0.05, 0.4], [-0.02, 0.45, 0.88]], [SEMIT, SEMIM], K_BENT, K_IN,
                    shifted(K_IN, -10), 40,
                    [note("SEMITENDINOSUS", ["L5", "END"], pt(SEMIT, [0.807, 0.749, 0.233], follow=True), [674, 740], CREAM),
                     note("SEMIMEMBRANOSUS", ["L5+0.6", "END"], xyz((-0.03, 0.05, 0.65)), [642, 860], BLUE)],
                    SHIN_PIN, xyz((-0.09, 0.15, 0.6)), 0.95, 4.3), -36, -0.015, -90)
K_OUT = swings(20, -40, (1.6, 6.0))
KNEE_OUT = slide(knee_show(view(36, 22, -90), [[-0.16, -0.05, 0.4], [-0.02, 0.45, 0.88]], [BFL, BFS], K_BENT, K_OUT,
                     shifted(K_OUT, 20), 60,
                     [note("BICEPS\nFEMORIS", ["L4", "END"], pt(BFL, [0.187, 0.703, 0.492], follow=True), [230, 800], CREAM)],
                     SHIN_PIN_OUT, xyz((-0.09, 0.15, 0.6)), 0.95), 36, 0.015, -90)

KNEE_CHART = {"flexion": ["1/4 FLEXION", "Flexion", "hamstrings"],
              "extension": ["2/4 EXTENSION", "Extension", "quadriceps"],
              "internal": ["3/4 INTERNAL", "Int. rotation", "inner hamstrings"],
              "external": ["4/4 EXTERNAL", "Ext. rotation", "biceps femoris"]}
KNEE_PLACES = {"flexion": [[431, 560], -1], "extension": [[573, 430], 1], "internal": [[603, 1020], 1],
               "external": [[492, 1020], -1]}


def knee_types():
    return types_of(KNEE_CHART, knee_lines(), {"flexion": KNEE_FLEX, "extension": KNEE_EXT, "internal": KNEE_IN,
                                               "external": KNEE_OUT}, KNEE_PLACES)


# ==================================================================================================== fmt-types-168
PH_BRACH = "[brachialis](bɹˌeɪkiˈælɪs)"
PH_BRAD = "[brachioradialis](bɹˌeɪkioʊɹˌeɪdiˈælɪs)"
PH_ULNA = "[ulna](ˈʌlnə)"
PH_ANC = "[anconeus](æŋkˈoʊniəs)"


def elbow_lines():
    return {
        "up": [f"{nth(1, 4)}, flexion with your palm up.", "Your elbow bends, like in a normal curl.",
               "A main mover is your biceps,", "which pulls better with your palm up than down."],
        "down": [f"{nth(2, 4)}, flexion with your palm down.", "Like in a reverse curl, your biceps loses some leverage.",
                 f"But the {PH_BRACH} underneath keeps pulling,",
                 f"because it's attached to the {PH_ULNA}, the bone that doesn't turn."],
        "thumb": [f"{nth(3, 4)}, flexion with your thumb up.", "Your elbow bends, like in a hammer curl.",
                  f"A key muscle is the {PH_BRAD},", "on the thumb side of your forearm."],
        "extension": [f"{nth(4, 4)}, extension.", "The opposite: your elbow straightens, like in a push-up.",
                      "The main mover is your triceps, on the back of your arm,",
                      f"with a little help from the {PH_ANC}."],
    }


BRACH, BRAD, ANC = "Brachialis muscle.r", "Brachioradialis muscle.r", "Anconeus muscle.r"
TRI = [f"{k} head of triceps brachii muscle.r" for k in ("Long", "Lateral", "Medial")]
# where each elbow muscle starts and ends, and whether its end rides the radius (which turns with the palm) or the ulna
ELBOW_ENDS = {BICEPS[0]: ((-0.183, 0.010, 1.38), (-0.236, 0.020, 1.055), "radius"),
              BICEPS[1]: ((-0.150, 0.000, 1.38), (-0.232, 0.018, 1.060), "radius"),
              BRACH: ((-0.212, 0.031, 1.26), (-0.221, 0.028, 1.057), "ulna"),
              BRAD: ((-0.221, 0.043, 1.20), (-0.287, -0.017, 0.865), "radius"),
              TRI[0]: ((-0.150, 0.050, 1.35), (-0.214, 0.056, 1.100), "ulna"),
              TRI[1]: ((-0.194, 0.057, 1.33), (-0.219, 0.055, 1.100), "ulna"),
              TRI[2]: ((-0.180, 0.037, 1.30), (-0.212, 0.051, 1.095), "ulna"),
              ANC: ((-0.234, 0.052, 1.115), (-0.219, 0.050, 1.030), "ulna")}


def elbow_show(orient, muscles, bend, palm, pts, peak, notes, pin, focus, zoom, chart_t=3.0, **extra):
    """The upper arm still, the forearm bending at the elbow (`bend`: 0 straight), the palm turned by `palm` degrees all
    along (PALM_UP, THUMB_UP or PALM_DOWN). Each muscle swings on its own pair of helper groups."""
    end, f = pts[-1][0], frame_of(ARM_F[:, 0], F_AXIS)
    ride = {"ulna": lambda t: about(ELBOW, rot(ARM_F[:, 0], -track(t, bend))),
            "radius": lambda t: about(ELBOW, rot(ARM_F[:, 0], -track(t, bend))) @ about(U_HEAD, rot(F_AXIS, palm))}
    moves = [{"parts": parts, "pivot": xyz(ELBOW), "axes": axes_json(ELBOW, f), "keys": keys_t(ride[k], end, ELBOW, f)}
             for k, parts in (("ulna", ["Ulna.r"]), ("radius", ["Radius.r", *HAND_ONLY]))]
    spans = []
    for m in muscles:
        o, i, bone = ELBOW_ENDS[m]
        spans.append({**span(m, o, i, len(moves) + 1, len(moves) + 2), "ride": True})  # the brachioradialis swings 80 degrees
        moves += swing_groups(o, i, ride[bone], end)
    return move_show("arm_mm", ["Scapula.r", *ARM_BONES, *HAND_ONLY, *muscles], orient, [[-0.3, -0.3, 0.72], [-0.1, 0.09, 1.42]],
                     moves, muscles, muscles, pts, peak, notes, pin, focus, zoom, chart_t,
                     **{"clear_parts": [*ARM_BONES, *HAND_ONLY], "spans": spans, **extra})


# 1 to 3: the same bend in three grips, seen from the outer side and the front; 4: straightening, from the outer side
#    and behind. The bend stops at 95 degrees, which keeps the top right free for the names
PALM_UP, THUMB_UP, PALM_DOWN = 0, 77, 150  # degrees of turn; the palm then faces up, inward, down (measured)
E_UP = swings(15, 95, (1.6, 5.4), out=1.3)
E_THUMB = swings(15, 95, (1.6, 4.4), out=1.2)  # bent again by the time the note points at the muscle
ELBOW_PIN, ELBOW_AIM = xyz((-0.23, 0.0, 1.1)), xyz((-0.2, -0.05, 1.12))
# the brachioradialis's middle once the elbow is bent and the thumb up (a pin stays with the resting pose)
BRAD_END = about(ELBOW, rot(ARM_F[:, 0], -95)) @ about(U_HEAD, rot(F_AXIS, THUMB_UP)) @ np.array([*ELBOW_ENDS[BRAD][1], 1.0])
BRAD_PIN = (np.array(ELBOW_ENDS[BRAD][0]) + BRAD_END[:3]) / 2


def curl(muscles, pts, palm, text, since, pin, x):
    return slide(elbow_show(view(52, 5), muscles, pts, palm, shifted(pts, 15), 80,
                            [note(text, [since, "END"], pin if isinstance(pin, dict) else xyz(pin), [x, 470], CREAM)],
                            ELBOW_PIN, ELBOW_AIM, 1.05), 52, -0.02)


ELBOW_UP = curl(BICEPS, E_UP, PALM_UP, "BICEPS", "L3", (-0.2, -0.01, 1.24), 770)
ELBOW_DOWN = curl([BRACH], E_UP, PALM_DOWN, "BRACHIALIS", "L3", (-0.215, 0.015, 1.17), 735)
ELBOW_THUMB = curl([BRAD], E_THUMB, THUMB_UP, "BRACHIORADIALIS", "L3+1.0", pt(BRAD, [0.381, 0.622, 0.562], follow=True), 665)
E_EXT = swings(100, 5, (1.6, 5.4), out=1.3)
ELBOW_EXT = elbow_show(view(118, 5), [*TRI, ANC], E_EXT, THUMB_UP, shifted(E_EXT, 100), 95,
                       [note("TRICEPS", ["L3", "END"], xyz((-0.21, 0.08, 1.22)), [775, 470], CREAM),
                        note("ANCONEUS", ["L4", "END"], xyz((-0.228, 0.056, 1.09)), [275, 930], BLUE)],
                       xyz((-0.23, 0.04, 1.1)), ELBOW_AIM, 0.95)

ELBOW_CHART = {"up": ["1/4 PALM UP", "Flex, palm up", "biceps"], "down": ["2/4 PALM DOWN", "Flex, palm down", "brachialis"],
               "thumb": ["3/4 THUMB UP", "Flex, thumb up", "brachioradialis"],
               "extension": ["4/4 EXTENSION", "Extension", "triceps"]}
ELBOW_PLACES = {"up": [[590, 360], 1], "down": [[536, 360], 1], "thumb": [[586, 360], 1], "extension": [[568, 360], 1]}


def elbow_types():
    return types_of(ELBOW_CHART, elbow_lines(), {"up": ELBOW_UP, "down": ELBOW_DOWN, "thumb": ELBOW_THUMB,
                                                 "extension": ELBOW_EXT}, ELBOW_PLACES)


# ================================================================================ fmt-types-164 and 167: the spine
def chain(joints, shares, axis, pts):
    """Poses of a row of vertebrae: joints is [(x, y, z)] from the lowest up, shares how much of the whole angle (pts)
    each one takes. Returns one motion(t) per joint, for the bone just above it."""
    def above(k):
        def motion(t):
            m = np.eye(4)
            for j, part in zip(joints[:k + 1], shares):
                m = m @ about(j, rot(axis, part * track(t, pts)))
            return m
        return motion
    assert abs(sum(shares) - 1) < 1e-6
    return [above(k) for k in range(len(joints))]


def spine_moves(rows, joints, shares, axis, pts):
    """rows: the parts that ride each joint of the chain, lowest first. Also returns the top one's motion."""
    ms = chain(joints, shares, axis, pts)
    return [{"parts": parts, "pivot": xyz(j), "keys": keys_t(m, pts[-1][0], j, np.eye(3))}
            for parts, j, m in zip(rows, joints, ms)], ms


FLEX, LEFT = X, Z  # + bends forward, + turns to the left; -Y leans to the right

SKULL = ["Frontal bone", "Occipital bone", "Sphenoid bone", "Mandible", "Vomer", "Ethmoid bone",
         *[f"{b}.{s}" for b in ("Parietal bone", "Temporal bone", "Zygomatic bone", "Maxilla", "Nasal bone", "Lacrimal bone",
                                "Palatine bone") for s in "lr"]]
NECK_STILL = ["Vertebra T1", "Vertebra T2", "Vertebra T3", "Manubrium of sternum", "Clavicle.l", "Clavicle.r", "First rib.l",
              "First rib.r"]
NECK_ROWS = [["Vertebra C7"], ["Vertebra C6"], ["Vertebra C5"], ["Vertebra C4"], ["Vertebra C3"], ["Axis (C2)"],
             ["Atlas (C1)"], SKULL]
NECK_JOINTS = [(0, 0.018, 1.443), (0, 0.014, 1.459), (0, 0.011, 1.473), (0, 0.009, 1.486), (0, 0.008, 1.499),
               (0, 0.008, 1.513), (0, 0.008, 1.535), (0, 0.012, 1.555)]
NECK_BEND = [0.08, 0.15, 0.16, 0.15, 0.12, 0.08, 0.10, 0.16]
NECK_TURN = [0.04, 0.08, 0.10, 0.10, 0.10, 0.06, 0.50, 0.02]  # half of it between the atlas and the axis


def both(name):
    return [f"{name}.r", f"{name}.l"]


SCM, SPLEN = both("Sternocleidomastoid muscle"), both("Splenius capitis muscle")
SCALENES = [f"Scalenus {k} muscle.r" for k in ("anterior", "medius", "posterior")]


def side(p, name):
    return (-p[0], *p[1:]) if name.endswith(".l") else p


def neck_show(orient, axis, shares, muscles, pts, notes, pin, focus, zoom, chart_t=3.0, **extra):
    """The shoulders still, the neck bending or turning joint by joint, the skull on top. Each muscle
    swings between its ends."""
    moves, ms = spine_moves(NECK_ROWS, NECK_JOINTS, shares, axis, pts)
    end, spans = pts[-1][0], []
    for m in muscles:
        o, i, ride = (((-0.02, -0.05, 1.40), (-0.056, 0.03, 1.565), ms[-1]) if m in SCM else
                      ((-0.004, 0.09, 1.40), (-0.05, 0.035, 1.565), ms[-1]) if m in SPLEN else
                      ((-0.052, 0.0, 1.42), (-0.026, 0.01, 1.50), ms[3]))
        o, i = side(o, m), side(i, m)
        spans.append({**span(m, o, i, len(moves) + 1, len(moves) + 2), "ride": True})
        moves += swing_groups(o, i, ride, end)
    parts = [*NECK_STILL, *[b for row in NECK_ROWS for b in row], *muscles]
    return move_show("neck_mm", parts, orient, [[-0.13, -0.12, 1.36], [0.13, 0.12, 1.80]], moves, muscles, muscles,
                     shifted(pts, pts[0][1]), abs(max(pts, key=lambda q: abs(q[1] - pts[0][1]))[1] - pts[0][1]), notes, pin, focus,
                     zoom, chart_t, **{"clear_parts": SKULL + NECK_STILL, "spans": spans, **extra})


N_FLEX = swings(-10, 45, (1.4, 5.0))
NECK_FLEX = slide(neck_show(view(70, 4), FLEX, NECK_BEND, SCM, N_FLEX,
                            [note("STERNOCLEIDO-\nMASTOID (SCM)", ["L3", "END"], xyz((-0.028, -0.045, 1.425)), [695, 1080], CREAM)],
                            xyz((0, 0.06, 1.45)), xyz((0, 0, 1.53)), 1.25), 70, -0.03)
N_EXT = swings(15, -45, (1.4, 5.0))
NECK_EXT = slide(neck_show(view(110, 4), FLEX, NECK_BEND, SPLEN, N_EXT,
                           [note("SPLENIUS\nCAPITIS", ["L3", "END"], xyz((-0.02, 0.07, 1.47)), [260, 1080], CREAM)],
                           xyz((-0.02, 0.07, 1.45)), xyz((0, 0, 1.53)), 1.25), 110, 0.03)
N_SIDE = swings(8, -38, (1.4, 5.0))
NECK_SIDE = neck_show(view(12, 4), Y, NECK_BEND, SCALENES, N_SIDE,
                      [note("SCALENES", ["L3", "END"], xyz((-0.045, 0.0, 1.45)), [264, 900], CREAM)],
                      xyz((0.02, 0.0, 1.46)), xyz((0, 0, 1.53)), 1.25)
N_TURN = swings(-10, 65, (1.4, 5.0))
NECK_TURNS = neck_show(view(20, 4), LEFT, NECK_TURN, SCM[:1], N_TURN,
                       [note("RIGHT SCM", ["L3", "END"], xyz((-0.034, -0.035, 1.435)), [270, 900], CREAM)],
                       xyz((0.02, 0.0, 1.46)), xyz((0, 0, 1.53)), 1.25)

NECK_CHART = {"flexion": ["1/4 FLEXION", "Flexion", "sternocleidomastoids", "(both sides)"],
              "extension": ["2/4 EXTENSION", "Extension", "splenius capitis"],
              "side": ["3/4 SIDE BEND", "Lateral flexion", "scalenes"],
              "rotation": ["4/4 ROTATION", "Rotation", "sternocleidomastoid", "(opposite side)"]}
NECK_PLACES = {"flexion": [[440, 400], -1], "extension": [[570, 360], 1], "side": [[580, 960], 1], "rotation": [[572, 960], 1]}

PH_SCM = "[sternocleidomastoid](stˌɜːnoʊklˌaɪdoʊmˈæstɔɪd)"
PH_SPLEN = "[splenius capitis](splˈiːniəs kˈæpɪɾɪs)"
PH_SCAL = "[scalene](skeɪlˈiːn)"


def neck_lines():
    return {
        "flexion": [f"{nth(1, 4)}, flexion.", "Your neck bends forward, like lifting your head off a pillow.", f"Main movers are both {PH_SCM} muscles,",
                    "one on each side, pulling together."],
        "extension": [f"{nth(2, 4)}, extension.", "The opposite: you look up at the ceiling.",
                      f"A main mover is the {PH_SPLEN},", "on the back of your neck, both sides together."],
        "side": [f"{nth(3, 4)}, lateral flexion.", "Your ear drops toward your shoulder.",
                 f"Main movers include your {PH_SCAL} muscles,", "on the side you're bending toward."],
        "rotation": [f"{nth(4, 4)}, rotation.", "Your face turns, like when you check your blind spot.",
                     f"A main mover is your {PH_SCM} again,", "but only one: the one on the opposite side.",
                     "About half the turn happens between your top two vertebrae."],
    }


def neck_types():
    return types_of(NECK_CHART, neck_lines(), {"flexion": NECK_FLEX, "extension": NECK_EXT, "side": NECK_SIDE,
                                               "rotation": NECK_TURNS}, NECK_PLACES)


TRUNK_JOINTS = [(0, 0.006, 0.965), (0, 0.0, 1.0), (0, 0.0, 1.028), (0, 0.0, 1.055), (0, 0.002, 1.083), (0, 0.008, 1.115),
                (0, 0.015, 1.147), (0, 0.024, 1.175)]
TRUNK_BEND = [0.16, 0.16, 0.14, 0.13, 0.12, 0.11, 0.10, 0.08]
TRUNK_TURN = [0.06, 0.06, 0.06, 0.06, 0.06, 0.32, 0.28, 0.10]  # the lower back hardly turns, the chest does
NTH = ("First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh", "Eighth", "Ninth", "Tenth", "Eleventh", "Twelfth")
CHEST = [*[f"Vertebra T{i}" for i in range(1, 11)], "Manubrium of sternum", "Body of sternum", "Xiphoid process",
         *[b for k in NTH[:10] for b in both(f"{k} rib") + both(f"Costal cartilage of {k.lower()} rib")]]
TRUNK_ROWS = [["Vertebra L5"], ["Vertebra L4"], ["Vertebra L3"], ["Vertebra L2"], ["Vertebra L1"],
              ["Vertebra T12", *both("Twelfth rib")], ["Vertebra T11", *both("Eleventh rib")], CHEST]
RECTUS, QUADLUMB = both("Rectus abdominis muscle"), ["Quadratus lumborum muscle.r"]
ERECTOR = [m for k in ("Iliocostalis lumborum", "Iliocostalis thoracis", "Longissimus thoracis", "Spinalis thoracis")
           for m in both(f"{k} muscle")]
EXT_OBL, INT_OBL = "External abdominal oblique muscle.r", "Internal abdominal oblique muscle.l"


def trunk_show(orient, axis, shares, muscles, pts, notes, pin, focus, zoom, chart_t=3.0, **extra):
    """The pelvis still, the lower back bending joint by joint, the ribcage riding on top as one piece. The muscles are
    sheets and columns along the spine, so they bend with it: still at the pelvis, with the ribs at the top (the rectus
    swings straight between the two)."""
    moves, ms = spine_moves(TRUNK_ROWS, TRUNK_JOINTS, shares, axis, pts)
    spans = []
    for m in muscles:
        if m in RECTUS:  # it swings, straight from the pubis to the ribs: bent like the others it would dip under them
            o, i = side((-0.02, -0.055, 0.86), m), side((-0.045, -0.115, 1.24), m)
            spans.append({**span(m, o, i, len(moves) + 1, len(moves) + 2), "ride": True})
            moves += swing_groups(o, i, ms[-1], pts[-1][0])
        else:
            low, high, g = {QUADLUMB[0]: (0.95, 1.14, 6), EXT_OBL: (0.92, 1.12, 8), INT_OBL: (0.92, 1.12, 8)}.get(m, (0.93, 1.2, 8))
            spans.append(span(m, (0, 0, low), (0, 0, high), 0, g))
    return move_show("trunk_mm", ["Sacrum", "Coccyx", *both("Hip bone"), *[b for row in TRUNK_ROWS for b in row], *muscles],
                     orient, [[-0.14, -0.13, 0.80], [0.14, 0.1, 1.64]], moves, muscles, muscles, shifted(pts, pts[0][1]),
                     abs(max(pts, key=lambda q: abs(q[1] - pts[0][1]))[1] - pts[0][1]), notes, pin, focus, zoom, chart_t,
                     **{"clear_parts": ["Sacrum", *both("Hip bone"), *CHEST], "spans": spans, **extra})


T_FLEX = swings(-5, 42, (1.4, 5.0))
TRUNK_FLEX = slide(trunk_show(view(62, 4), FLEX, TRUNK_BEND, RECTUS, T_FLEX,
                              [note("RECTUS\nABDOMINIS", ["L3", "END"], xyz((-0.02, -0.066, 0.885)), [745, 1080], CREAM)],
                              xyz((-0.04, -0.09, 0.95)), xyz((0, 0, 1.13)), 1.25), 62, -0.06)
T_EXT = swings(38, -22, (1.4, 5.0))
TRUNK_EXT = trunk_show(view(125, 4), FLEX, TRUNK_BEND, ERECTOR, T_EXT,
                       [note("ERECTOR\nSPINAE", ["L3", "END"], pt("Longissimus thoracis muscle.r", [0.459, 0.859, 0.663], follow=True), [250, 1080], CREAM)],
                       xyz((-0.03, 0.085, 1.0)), xyz((0, 0, 1.13)), 1.25)
T_SIDE = swings(8, -27, (1.4, 5.0))
TRUNK_SIDE = slide(trunk_show(view(180, 4), Y, TRUNK_BEND, [EXT_OBL, *QUADLUMB], T_SIDE,
                              [note("EXTERNAL\nOBLIQUE", ["L3", "END"], pt("External abdominal oblique muscle.r", [0.24, 0.85, 0.493], follow=True), [755, 900], CREAM),
                               note("QUADRATUS\nLUMBORUM", ["L4", "END"], xyz((-0.05, 0.05, 1.03)), [740, 1080], BLUE)],
                              xyz((-0.05, 0.05, 0.98)), xyz((0, 0, 1.13)), 1.25), 180, -0.06)
T_TURN = swings(-8, 30, (1.4, 5.0))
TRUNK_TURNS = trunk_show(view(15, 4), LEFT, TRUNK_TURN, [EXT_OBL, INT_OBL], T_TURN,
                         [note("EXTERNAL\nOBLIQUE", ["L4", "END"], pt("External abdominal oblique muscle.r", [0.497, 0.185, 0.467], follow=True), [264, 1080], CREAM),
                          note("INTERNAL\nOBLIQUE", ["L4+0.9", "END"], xyz((0.09, -0.08, 1.0)), [755, 1080], BLUE)],
                         xyz((-0.06, -0.1, 1.0)), xyz((0, 0, 1.13)), 1.25)

TRUNK_CHART = {"flexion": ["1/4 FLEXION", "Flexion", "rectus abdominis"], "extension": ["2/4 EXTENSION", "Extension", "erector spinae"],
               "side": ["3/4 SIDE BEND", "Lateral flexion", "obliques"],
               "rotation": ["4/4 ROTATION", "Rotation", "external oblique,", "opposite internal"]}
TRUNK_PLACES = {"flexion": [[440, 400], -1], "extension": [[570, 360], 1], "side": [[510, 400], -1], "rotation": [[572, 360], 1]}

PH_RECT = "[rectus abdominis](ɹˈɛktəs æbdˈɑːmɪnɪs)"
PH_ERECT = "[erector spinae](ɪɹˈɛktɚ spˈaɪniː)"
PH_QL = "[quadratus lumborum](kwɑːdɹˈeɪɾəs lʌmbˈoːɹəm)"
PH_OBL = "[obliques](əblˈiːks)"


def trunk_lines():
    return {
        "flexion": [f"{nth(1, 4)}, flexion.", "Your trunk curls forward, like in a crunch.",
                    f"The main mover is your {PH_RECT},", "better known as your six [pack](pˈæk)."],
        "extension": [f"{nth(2, 4)}, extension.", "The opposite: you straighten up and arch back.",
                      f"Main movers are your {PH_ERECT},", "three columns of muscle on each side of your spine."],
        "side": [f"{nth(3, 4)}, lateral flexion.", "You bend to the side.",
                 f"Main movers include your {PH_OBL}, on the side you're bending toward,", f"with help from the {PH_QL} in your lower back."],
        "rotation": [f"{nth(4, 4)}, rotation.", "Your chest turns while your hips stay still.",
                     f"Main movers are your {PH_OBL}:", "the external on one side, and the internal on the other.",
                     "So turning left uses your right external and your left internal."],
    }


def trunk_types():
    return types_of(TRUNK_CHART, trunk_lines(), {"flexion": TRUNK_FLEX, "extension": TRUNK_EXT, "side": TRUNK_SIDE,
                                                 "rotation": TRUNK_TURNS}, TRUNK_PLACES)


# ==================================================================================================== the items
OPENSTAX_MOVES = "https://openstax.org/books/anatomy-and-physiology-2e/pages/9-5-types-of-body-movements"


def item(n_id, joint, title_what, hook, hook_title, types, flash, grid_title, why, hashtags, sources, caption_first, who,
         title=None, shape="Three opposite pairs", second="Three pairs of opposite movements."):
    """A sequel in 148's exact shape; only the joint's words, shows and sources change (and, for a joint with fewer than
    six movements, how the set is described)."""
    count = len(types)
    return {"id": n_id, "scene": "parts",
            "for": who + f" {shape}, each shown on a real 3D model with its main mover glowing and the joint "
                         "moving; the closing grid (movement and main muscle) is the study sheet. They send it to their "
                         "A&P study partner.",
            "title": title or f"{count} basic movements of your {title_what}, and a main muscle behind each",
            "question": f"{count} {joint} movements. Can you name the muscle behind each one?",
            "hook": hook, "hook_title": hook_title, "intro": f"Here are the {count} movements of your {title_what}.",
            "skip_intro": True, "flash": flash, "types": types, "outro": [SEND.rsplit(" ", 1)[0] + "."],
            "grid_title": grid_title, "why": why, "hashtags": hashtags, "sources": sources, "credit": CREDIT,
            "send": SEND, "music": "lofi-3", "caption_first": caption_first,
            "caption_second": f"{second} Which muscle leads depends on position: these are main "
                              "movers.",
            "caption_extra": "Follow for the next one 👀", **TAIL}


HIP_ITEM = ("hip_moves", item(
    "fmt-types-162", "hip", "hip", "Six basic hip moves. Learn a main muscle behind each.", "6 HIP MOVEMENTS",
    hip_types(), ["extension", "abduction", "adduction", "internal"],
    "HIP MOVEMENTS AND THEIR MAIN MOVERS",
    "Three pairs of opposite movements at the hip joint, with a main (prime) mover for each. Which muscle leads depends on "
    "leg position and load. Flexion: the iliopsoas (psoas major and iliacus). Extension: the gluteus maximus (with the "
    "hamstrings). Abduction: the gluteus medius (with the gluteus minimus). Adduction: the adductor group (adductor "
    "longus, brevis and magnus). External (lateral) rotation: the deep lateral rotators such as the piriformis, with the "
    "gluteus maximus. Internal (medial) rotation: the anterior fibers of the gluteus medius and minimus (with the tensor "
    "fasciae latae). With the knee bent, external rotation of the thigh swings the foot inward, and internal rotation "
    "swings it outward.",
    ["#anatomy", "#hip", "#anatomyandphysiology", "#physicaltherapy", "#gymtok"],
    ["https://teachmeanatomy.info/lower-limb/joints/hip-joint/",
     "https://www.kenhub.com/en/library/anatomy/iliopsoas-muscle",
     "https://www.kenhub.com/en/library/anatomy/piriformis-muscle"],
    "Every way your hip moves, and a main muscle behind each one 💪",
    "Gym-goers, physical-therapy, nursing and A&P students who have to name the hip's six movements and the muscle behind "
    "each."))
WRIST_ITEM = ("wrist_forearm_moves", item(
    "fmt-types-163", "wrist and forearm", "wrist and forearm",
    "Six wrist and forearm moves. Learn a main muscle behind each.", "6 WRIST AND FOREARM MOVES",
    wrist_types(), ["flexion", "extension", "radial", "ulnar", "supination"],
    "WRIST AND FOREARM MOVEMENTS AND THEIR MAIN MOVERS",
    "Three pairs of opposite movements, with main (prime) movers for each. Which muscle leads depends on position and load. "
    "Wrist flexion: the flexor carpi radialis and flexor carpi ulnaris (palmaris longus helps). Wrist extension: the "
    "extensor carpi radialis longus and brevis and the extensor carpi ulnaris. Radial deviation (wrist abduction): the "
    "flexor carpi radialis and extensor carpi radialis longus and brevis acting together. Ulnar deviation (wrist "
    "adduction): the flexor carpi ulnaris and extensor carpi ulnaris acting together. Supination (palm up): the supinator "
    "and the biceps brachii; the biceps is a powerful supinator mainly when the elbow is flexed. Pronation (palm down, the "
    "radius crossing over the ulna): the pronator quadratus and the pronator teres. Supination and pronation happen at the "
    "radioulnar joints, not the wrist.",
    ["#anatomy", "#wrist", "#anatomyandphysiology", "#physicaltherapy", "#gymtok"],
    ["https://teachmeanatomy.info/upper-limb/joints/wrist-joint/",
     "https://teachmeanatomy.info/upper-limb/joints/radioulnar-joints/", OPENSTAX_MOVES],
    "Every way your wrist and forearm move, and a main muscle behind each one 💪",
    "Climbers and lifters, physical- and occupational-therapy, nursing and A&P students who have to name the wrist and "
    "forearm movements and the muscle behind each."))

ANKLE_ITEM = ("ankle_moves", item(
    "fmt-types-166", "ankle and foot", "ankle and foot",
    "Six basic ankle and foot moves. Learn a main muscle behind each.", "6 ANKLE AND FOOT MOVES",
    ankle_types(), ["dorsi", "plantar", "inversion", "eversion", "toe_up"],
    "ANKLE AND FOOT MOVEMENTS AND THEIR MAIN MOVERS",
    "Three pairs of opposite movements, with main (prime) movers for each. Which muscle leads depends on position and load. "
    "Dorsiflexion: the tibialis anterior (the extensor hallucis longus and extensor digitorum longus help). Plantarflexion: "
    "the gastrocnemius and soleus, through the calcaneal (Achilles) tendon. Inversion: the tibialis posterior, with the "
    "tibialis anterior. Eversion: the fibularis (peroneus) longus and brevis. Big toe extension: the extensor hallucis "
    "longus. Big toe flexion: the flexor hallucis longus. Dorsiflexion and plantarflexion happen at the ankle joint; "
    "inversion and eversion happen mostly at the subtalar joint, just below it.",
    ["#anatomy", "#ankle", "#anatomyandphysiology", "#physicaltherapy", "#gymtok"],
    ["https://teachmeanatomy.info/lower-limb/muscles/leg/anterior-compartment/",
     "https://teachmeanatomy.info/lower-limb/muscles/leg/posterior-compartment/",
     "https://teachmeanatomy.info/lower-limb/muscles/leg/lateral-compartment/"],
    "Every way your ankle and foot move, and a main muscle behind each one 💪",
    "Runners, physical-therapy, nursing and A&P students who have to name the ankle and foot movements and the muscle "
    "behind each."))

KNEE_ITEM = ("knee_moves", item(
    "fmt-types-165", "knee", "knee", "Four basic knee moves. Learn a main muscle behind each.", "4 KNEE MOVEMENTS",
    knee_types(), ["extension", "flexion", "internal", "external"],
    "KNEE MOVEMENTS AND THEIR MAIN MOVERS",
    "Two pairs of opposite movements at the knee joint, with main (prime) movers for each. Which muscle leads depends on "
    "position and load. Flexion: the hamstrings (biceps femoris, semitendinosus, semimembranosus). Extension: the "
    "quadriceps femoris (rectus femoris and the three vasti), through the patella. Internal (medial) rotation of the bent "
    "knee: the semitendinosus and semimembranosus, with the popliteus, gracilis and sartorius. External (lateral) rotation "
    "of the bent knee: the biceps femoris. The knee can turn like this when it is bent, not when it is straight.",
    ["#anatomy", "#knee", "#anatomyandphysiology", "#physicaltherapy", "#gymtok"],
    ["https://teachmeanatomy.info/lower-limb/joints/knee-joint/",
     "https://www.kenhub.com/en/library/anatomy/the-knee-joint",
     "https://openstax.org/books/anatomy-and-physiology-2e/pages/9-6-anatomy-of-selected-synovial-joints"],
    "Every way your knee moves, and a main muscle behind each one 💪",
    "Gym-goers, physical-therapy, nursing and A&P students who have to name the knee's movements and the muscle behind "
    "each.", shape="Two opposite pairs", second="Two pairs of opposite movements."))
ELBOW_ITEM = ("elbow_moves", item(
    "fmt-types-168", "elbow", "elbow", "Four basic elbow moves. Learn a main muscle behind each.", "4 ELBOW MOVES",
    elbow_types(), ["up", "down", "thumb", "extension"],
    "ELBOW MOVES AND THEIR MAIN MOVERS",
    "The elbow's hinge only bends (flexion) and straightens (extension); turning your palm happens at the radioulnar "
    "joints. Your grip changes how much each flexor can help. Palm up: the biceps brachii, which works better palm up than "
    "palm down. Palm down: the brachialis, often called the elbow's main flexor. It attaches to the ulna, so turning your "
    "palm doesn't change its pull, and it works in every grip. Thumb up: the brachioradialis helps too. Extension: the "
    "triceps brachii, with a little help from the anconeus. These muscles work together; which one leads depends on "
    "position and load.",
    ["#anatomy", "#elbow", "#anatomyandphysiology", "#physicaltherapy", "#gymtok"],
    ["https://openstax.org/books/anatomy-and-physiology-2e/pages/11-5-muscles-of-the-pectoral-girdle-and-upper-limbs",
     "https://www.kenhub.com/en/library/anatomy/brachialis-muscle",
     "https://www.kenhub.com/en/library/anatomy/brachioradialis-muscle"],
    "3 ways to bend your elbow, 1 way to straighten it, and a main muscle behind each 💪",
    "Gym-goers (a regular, reverse and hammer curl), physical-therapy, nursing and A&P students who have to name the "
    "elbow's muscles.", title="4 basic elbow moves, and a main muscle behind each",
    shape="The elbow bending in three grips, then straightening",
    second="Your elbow only bends and straightens, but your grip changes how much your biceps can help."))

OPENSTAX_AXIAL = "https://openstax.org/books/anatomy-and-physiology-2e/pages/11-3-axial-muscles-of-the-head-neck-and-back"
OPENSTAX_TRUNK = "https://openstax.org/books/anatomy-and-physiology-2e/pages/11-4-axial-muscles-of-the-abdominal-wall-and-thorax"
BEND_TURN = {"shape": "One opposite pair, then the side bend and the turn",
             "second": "Two opposites, plus two moves you can do to either side."}
NECK_ITEM = ("neck_moves", item(
    "fmt-types-164", "neck", "neck", "Four basic neck moves. Learn a main muscle behind each.", "4 NECK MOVEMENTS",
    neck_types(), ["rotation", "flexion", "extension", "side"], "NECK MOVEMENTS AND THEIR MAIN MOVERS",
    "The neck's four basic movements, with a main (prime) mover for each. Which muscle leads depends on position and load. "
    "Flexion: both sternocleidomastoids together, with the deep neck flexors. Extension: the splenius capitis on both "
    "sides, with other muscles of the back of the neck. Lateral flexion: the scalenes on the side you bend toward, among "
    "others. Rotation: the sternocleidomastoid on the opposite side (turn left, and the right one pulls). About half of the "
    "turn happens between your top two vertebrae, the atlas and the axis.",
    ["#anatomy", "#neck", "#anatomyandphysiology", "#physicaltherapy", "#nursingstudent"],
    [OPENSTAX_MOVES, OPENSTAX_AXIAL], "Every way your neck moves, and a main muscle behind each one 💪",
    "Physical-therapy, massage, nursing and A&P students who have to name the neck's movements and the muscle behind each.",
    **BEND_TURN))
TRUNK_ITEM = ("trunk_moves", item(
    "fmt-types-167", "spine", "spine", "Four basic spine moves. Learn a main muscle behind each.", "4 SPINE MOVEMENTS",
    trunk_types(), ["flexion", "extension", "side", "rotation"], "SPINE MOVEMENTS AND THEIR MAIN MOVERS",
    "The trunk's four basic movements, with a main (prime) mover for each. Which muscle leads depends on position and load. "
    "Flexion: the rectus abdominis, with the obliques. Extension: the erector spinae (iliocostalis, longissimus and "
    "spinalis). Lateral flexion: the obliques on the side you bend toward, with help from the quadratus lumborum. Rotation: the external "
    "oblique on one side works with the internal oblique on the other (turning left: right external, left internal). The "
    "ribcage is shown moving as one piece.",
    ["#anatomy", "#spine", "#anatomyandphysiology", "#physicaltherapy", "#gymtok"],
    [OPENSTAX_MOVES, OPENSTAX_AXIAL, OPENSTAX_TRUNK], "Every way your spine moves, and a main muscle behind each one 💪",
    "Gym-goers, physical-therapy, nursing and A&P students who have to name the trunk's movements and the muscle behind "
    "each.", **BEND_TURN))

# the hook montage: the same shots, pulled back and aimed so the joint and its yellow label sit under the big title
hook_copies(HIP_ITEM[1], {"extension": (xyz((-0.121, 0.031, 0.8)), (-0.08, 0.04, 0.8), 1.45),
                          "abduction": (xyz((-0.13, 0.03, 0.88)), (-0.1, 0.03, 0.8), 1.35),
                          "adduction": (xyz((-0.05, -0.02, 0.76)), (-0.1, 0.0, 0.78), 1.35),
                          "internal": (xyz((-0.13, 0.0, 0.88)), (-0.1, 0.1, 0.76), 1.45)}, True)
hook_copies(WRIST_ITEM[1], {"flexion": (xyz((-0.2536, -0.0243, 0.905)), (-0.25, -0.04, 0.99), 1.8),
                            "extension": (xyz((-0.2391, 0.0101, 0.905)), (-0.25, 0.0, 0.99), 1.8),
                            "radial": (xyz((-0.2536, -0.0243, 0.905)), (-0.26, 0.0, 0.99), 1.8),
                            "ulnar": (xyz((-0.2391, 0.0101, 0.905)), (-0.25, 0.0, 0.99), 1.8),
                            "supination": (xyz((-0.2465, 0.06, 1.0)), (-0.22, -0.14, 0.93), 1.4)}, True)
hook_copies(ANKLE_ITEM[1], {"dorsi": (xyz((-0.09, -0.05, 0.21)), (-0.09, -0.05, 0.2), 1.75),
                            "plantar": (xyz((-0.06, -0.33, 0.122)), (-0.08, -0.09, 0.2), 1.75),
                            "inversion": (xyz((-0.045, 0.0, 0.21)), (-0.075, 0.0, 0.2), 1.75),
                            "eversion": (xyz((-0.045, 0.0, 0.21)), (-0.075, 0.0, 0.2), 1.75),
                            "toe_up": (xyz((-0.075, -0.09, 0.029)), (-0.09, -0.05, 0.18), 1.7)}, True)
hook_copies(KNEE_ITEM[1], {"extension": (xyz((-0.06, -0.1, 0.36)), (-0.09, 0.12, 0.47), 1.15),
                           "flexion": (xyz((-0.09, -0.1, 0.45)), (-0.09, 0.06, 0.46), 1.95),
                           "internal": (xyz((-0.05, 0.2, 0.42)), (-0.09, 0.17, 0.6), 1.95),
                           "external": (xyz((-0.05, 0.2, 0.3)), (-0.09, 0.17, 0.6), 1.95)}, True)
hook_copies(ELBOW_ITEM[1], {"up": (xyz((-0.23, -0.05, 1.05)), (-0.2, -0.05, 1.18), 1.6),
                            "down": (xyz((-0.23, -0.05, 1.05)), (-0.2, -0.05, 1.18), 1.6),
                            "thumb": (xyz((-0.23, -0.05, 1.05)), (-0.2, -0.05, 1.18), 1.6),
                            "extension": (xyz((-0.23, -0.05, 1.05)), (-0.2, -0.05, 1.18), 1.6)}, True)
hook_copies(NECK_ITEM[1], {k: (xyz((0.03, -0.02, 1.42)), (0, 0, 1.6), 1.3) for k in ("flexion", "extension", "side", "rotation")},
            True)
hook_copies(TRUNK_ITEM[1], {k: (xyz((0.0, 0.0, 0.9)), (0, 0, 1.25), 1.5) for k in ("flexion", "extension", "side", "rotation")},
            True)

ITEMS = [HIP_ITEM, WRIST_ITEM, ANKLE_ITEM, KNEE_ITEM, ELBOW_ITEM, NECK_ITEM, TRUNK_ITEM]

if __name__ == "__main__":
    for file, q in ITEMS:
        path = BANK / f"{file}.json"
        path.write_text(compact(json.dumps([q], indent=1, ensure_ascii=False)) + "\n")
        print(f"{path.relative_to(BANK.parent.parent)}: {q['id']} {q['title']}")
