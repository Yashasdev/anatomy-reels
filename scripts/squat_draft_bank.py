"""DRAFT (not for release): fmt-types-188 "Which muscle works when you squat". Rough stills only, to choose a structure
after 177's numbers (Jan 5). Writes banks/types/squat_draft.json.

    python scripts/squat_draft_bank.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np  # noqa: E402
from moves_sequels_bank import (ANKLE, FOOT, GMAX, HIP, KNEE, LEG, LEG_F, LUMBAR, PELVIS, QUADS, SHIN, TAIL, THIGH,  # noqa: E402
                                move_show, span, types_of, view)
from value_b_bank import X, about, compact, keys_t, rot, track, xyz  # noqa: E402
from writer_bank import BANK, CREDIT, pt  # noqa: E402

ON = [(0, 1), (60, 1)]
END = 6.0
DOWN = [(0, 0), (0.6, 0), (2.4, 1), (3.2, 1), (4.8, 0), (END, 0)]  # 0 standing, 1 at the bottom: down, hold, up
BOTTOM = {"shin": 25, "knee": 110, "hip": 110}  # degrees: thigh level (-85), pelvis and lower back 25 forward
FEMUR, PATELLA = THIGH


def ang(t, k):
    return BOTTOM[k] * track(t, DOWN)


# a closed chain: the foot stays planted (still group 0); the shin tips forward at the ankle, the thigh turns back
# about the knee on it, and the pelvis about the hip on the thigh
def shin(t):
    return about(ANKLE, rot(X, ang(t, "shin")))


def thigh(t):
    return shin(t) @ about(KNEE, rot(LEG_F[:, 0], -ang(t, "knee")))


def pelvis(t):
    return thigh(t) @ about(HIP, rot(X, ang(t, "hip")))


E, E4 = np.eye(3), np.eye(4)


def kneecap(t):
    """The kneecap glides round the thigh bone's end three quarters as far as the knee bends, sinking 17 mm toward the
    joint (knee_show's kneecap, on the moving thigh)."""
    b = ang(t, "knee")
    r = rot(LEG_F[:, 0], 0.75 * b)
    return thigh(t) @ about(KNEE, r, r @ np.array([0.0, 0.017, 0.0]) * min(1.0, b / 80))


def rel(m):  # a pose seen from the pelvis (still group 0: the glute max can bend smoothly off it)
    return lambda t: np.linalg.inv(pelvis(t)) @ m(t)


MOVES = [{"parts": SHIN[:2], "pivot": xyz(ANKLE), "keys": keys_t(rel(shin), END, ANKLE, E)},                 # group 1
         {"parts": [FEMUR], "pivot": xyz(HIP), "keys": keys_t(rel(thigh), END, HIP, E)},                     # group 2 (turns about the hip)
         {"parts": FOOT, "pivot": xyz(ANKLE), "keys": keys_t(rel(lambda t: E4), END, ANKLE, E)},             # group 3
         {"parts": [PATELLA], "pivot": xyz(KNEE), "keys": keys_t(rel(kneecap), END, KNEE, E)}]                # group 4
GMAX_O, GMAX_I = (-0.07, 0.08, 0.84), (-0.115, 0.03, 0.72)  # back of the hip bone and sacrum -> below the hip
SPAN_GMAX = {**span(GMAX, GMAX_O, GMAX_I, 0, 2), "to": {"part": GMAX, "at": [0.5, 0.5, 0.0], "snap": False, "group": 2}, "slide": True}  # a flat sheet stretched from the pelvis to the thigh bone
RF, VASTI = QUADS[0], QUADS[1:]
# the rectus femoris starts on the hip bone (the AIIS, OpenStax 11.6 / TeachMeAnatomy): its top stays on the pelvis
# (group 0) and it bends off it with the thigh; the vasti start on the thigh bone and simply ride it
SPAN_RF = {**span(RF, (0, 0, 0), (0, 0, 0), 0, 4), "from": {"part": RF, "at": [0.5, 0.5, 0.97], "group": 0},
           "to": {"part": RF, "at": [0.5, 0.5, 0.03], "group": 4}, "slide": True}  # straight from the AIIS to the kneecap
SPAN_V = [{**span(v, (0, 0, 0), (0, 0, 0), 2, 4), "from": {"part": v, "at": [0.5, 0.5, 0.35], "group": 2},
           "to": {"part": v, "at": [0.5, 0.5, 0.0], "group": 4}} for v in VASTI]  # their tendon ends on the kneecap
ROOT_KEYS = keys_t(pelvis, END, HIP, E)  # the whole model carried as the pelvis drops and leans (engine "root_keys")
FLOOR = {"at": {"xyz": [-0.10, -0.02, 0.0090], "group": 3}, "r": [0.13, 0.26], "group": 3}  # (the sole: heel 0.0114, toes 0.0092)
FRAME = [[-0.2, -0.5, 0.0], [0.1, 0.25, 1.2]]


def world(t, m, p):
    return (m(t) @ [*p, 1.0])[:3]


def frame_of(t):
    """A body box round the pose at time t (world = body at rest): the lumbar top, sacrum, hip, knee, heel, toes."""
    pts = [world(t, pelvis, (-0.0, 0.03, 1.10)), world(t, pelvis, (-0.03, 0.13, 0.86)), world(t, pelvis, HIP),
           world(t, thigh, KNEE), np.array((-0.075, 0.10, 0.0)), np.array((-0.085, -0.18, 0.0))]
    lo, hi = np.min(pts, 0), np.max(pts, 0)
    return (lo + hi) / 2, hi - lo


def squat(lit, spans, phase, yaw=95, zoom=None, **extra):
    t = {"stand": 0.3, "mid": 1.5, "bottom": 2.8}[phase]
    c, size = frame_of(t)
    c = c + np.array([0, 0, {"stand": 0.0, "mid": 0.05, "bottom": 0.06}[phase]])  # (the lumbar top clear of the step tag)
    z = zoom or {"stand": 1.4, "mid": 1.15, "bottom": 0.9}[phase]
    s = move_show("leg_mm", [*PELVIS, *LUMBAR, *LEG, *lit], view(yaw, 12), FRAME, MOVES, lit, lit, ON, 1, [],
                  pt(lit[0], [0.5, 0.5, 0.5]), xyz(c), z, 1.7, clear_parts=[*PELVIS, *LUMBAR, *LEG, *lit],
                  spans=spans, root_keys=ROOT_KEYS, root_pivot=xyz(HIP), floor=FLOOR, **extra)
    s["steady_cam"] = {"zoom": z, "turn": 0, "focus": xyz(c)}
    return s


SHOWS = {f"{n}_{ph}": squat(lit, sp, ph, yaw) for ph in ("mid", "bottom")
         for n, lit, sp, yaw in (("both", [*QUADS, GMAX], [SPAN_RF, *SPAN_V, SPAN_GMAX], 95), ("quads", QUADS, [SPAN_RF, *SPAN_V], 95),
                                 ("gmax", [GMAX], [SPAN_GMAX], 120))}
LINES = {k: ["Draft line one.", "Draft line two.", "Draft line three."] for k in SHOWS}
CHART = {k: [k.upper().replace("_", " "), k, "draft"] for k in SHOWS}
PLACES = {k: [[150, 410], 1] for k in SHOWS}
ITEM = {
    "id": "fmt-types-188", "scene": "parts", "draft": True,
    "title": "DRAFT: which muscle works when you squat", "question": "Draft", "hook": "Draft hook.",
    "hook_title": "WHICH MUSCLE WORKS WHEN YOU SQUAT", "hook_title_rows": 2, "skip_intro": True, "intro": "Draft.",
    "flash": list(SHOWS)[:4], "flash_close": True, "hook_cuts": True, "caption_phrases": True, "hook_marks": False,
    "hook_caption_y": 1470, "caption_y": 1470, "tags_off_model": True, "no_leaders": True,
    "types": types_of(CHART, LINES, SHOWS, PLACES), "outro": ["Draft."], "grid_title": "SQUAT",
    "why": "Draft.", "hashtags": ["#anatomy"], "sources": [], "credit": CREDIT, "send": "Draft", "music": "lofi-3",
    **TAIL, "outro_seconds": 0.0, "end_seconds": 3.0}

if __name__ == "__main__":
    path = BANK / "squat_draft.json"
    path.write_text(compact(json.dumps([ITEM], indent=1, ensure_ascii=False)) + "\n")
    print(f"{path.relative_to(BANK.parent.parent)}: {ITEM['id']} {ITEM['title']}")
