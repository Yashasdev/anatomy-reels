"""The CPR video's push, moving (fmt-types-169 v2): poses for every frame, and the numbers that prove them.

    ~/.venvs/explain/bin/python -m anatomy.cpr_motion check [SECONDS]            hands, elbows, depth, overlaps, frame by frame
    ~/.venvs/explain/bin/python -m anatomy.cpr_motion cloth JOB.npz [SECONDS]    the body's frames for render/cpr_cloth.py
    ~/.venvs/explain/bin/python -m anatomy.cpr_motion export DIR TEE.npz [SECONDS]   one npz a frame for render/cpr_scene.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy.spatial import cKDTree

from .cpr_pose import OUT, Person, normals, ring, store
from .cpr_shots import DEPTH, RATE, clearance, cloth_job, cpr, export, hand_verts, lying, pushing, settle, shot, wear

FPS = 30
HOLD = 12                                 # frames the shirt gets to settle before the first push


def amount(t):
    """How far down the chest is at t seconds: 0 all the way up, 1 all the way down. Down a little faster than up, and it
    rests a moment at the top, so the full release can be seen."""
    c = (t * RATE / 60) % 1.0
    down, up = 0.40, 0.50
    if c < down:
        return 0.5 - 0.5 * np.cos(np.pi * c / down)
    if c < down + up:
        return 0.5 + 0.5 * np.cos(np.pi * (c - down) / up)
    return 0.0


def frames(seconds=4.0):
    """(patient, rescuer) posed for every frame. The hands are settled into contact once, then ride the chest."""
    pt, r = lying("open"), Person("rescuer")
    pt.push = 0.0
    settle(r, pt, lambda: pushing(r, pt.touch()))
    seat = {k: v.copy() for k, v in r.seat.items()}
    out = []
    for f in range(int(round(seconds * FPS))):
        pt.push = float(amount(f / FPS))
        r.seat = seat
        pushing(r, pt.touch())
        out.append((pt.push, r.partway(1.0)))
        out[-1][1].solved = r.solved
    return pt, r, out


def elbow(p, s):
    a, b, c = p.at(f"upperarm01.{s}"), p.at(f"lowerarm01.{s}"), p.at(f"wrist.{s}")
    u, v = a - b, c - b
    return float(np.degrees(np.arccos(np.clip(u @ v / np.linalg.norm(u) / np.linalg.norm(v), -1, 1))))


def inside(points, verts, tris, reach=0.05):
    """The deepest any of `points` goes under the surface (verts, tris), in metres (0 if none do)."""
    n = normals(verts, tris)
    d, i = cKDTree(verts).query(points, distance_upper_bound=reach)
    ok = np.isfinite(d)
    if not ok.any():
        return 0.0
    h = np.einsum("ij,ij->i", points[ok] - verts[i[ok]], n[i[ok]])
    return float(max(0.0, -h.min()))


def check(seconds=4.0):
    pt, r, seq = frames(seconds)
    _, bt = ring("patient.bodyfull")
    s = store()
    w = s["rescuer.body|co"]
    legs = np.where((w[:, 2] < 0.9))[0]
    arms = {q: np.where((np.abs(w[:, 0]) > 0.30) & (np.sign(w[:, 0]) == (1 if q == "L" else -1)) & (w[:, 2] > 0.8))[0] for q in "LR"}
    rows, first = [], None
    for push, p in seq:
        pt.push = push
        chest = pt.posed()["patient.bodyfull"]
        v = p.skin("rescuer.body")
        lo, hi = hand_verts(p, "R", v), hand_verts(p, "L", v)
        spot = pt.touch()
        heel = v[lo] - spot
        d, _ = cKDTree(chest).query(v[lo])
        touch = lo[d < 0.012] if first is None else first[0]
        if first is None:
            first = (touch, v[touch] - spot, v[hi].mean(0) - v[lo].mean(0), p.at("wrist.R") - spot)
        slide = np.linalg.norm((v[touch] - spot - first[1])[:, :2], axis=1).max()
        stack = np.linalg.norm(v[hi].mean(0) - v[lo].mean(0) - first[2])
        rows.append(dict(push=push, spot=spot[2], slide=slide * 1000, stack=stack * 1000, elbow_l=elbow(p, "L"), elbow_r=elbow(p, "R"),
                         gap=1000 * clearance(v[lo], chest), stack_gap=1000 * clearance(v[hi], v[lo]),
                         palm_in=1000 * inside(v[np.concatenate([lo, hi])], chest, bt), legs_in=1000 * inside(v[legs], chest, bt),
                         shoulder_ahead=1000 * float((p.at("upperarm01.L")[1] + p.at("upperarm01.R")[1]) / 2 - spot[1]),
                         knee=1000 * p.solved["miss"]["knees"]))
    k = {q: np.array([x[q] for x in rows]) for q in rows[0]}
    top = k["spot"].max()
    depth = (top - k["spot"]) * 100
    ends = [i for i in range(1, len(rows) - 1) if depth[i] > depth[i - 1] and depth[i] >= depth[i + 1]]
    rep = dict(frames=len(rows), pushes=len(ends), per_minute=round(60 * FPS * (len(ends) - 1) / (ends[-1] - ends[0]), 1),
               depth_cm=[round(float(depth[i]), 2) for i in ends], depth_in=round(float(np.mean([depth[i] for i in ends])) / 2.54, 2),
               lowest_between_cm=[round(float(depth[a:b].min()), 2) for a, b in zip(ends, ends[1:])],
               hand_slide_mm=round(float(k["slide"].max()), 2), stack_shift_mm=round(float(k["stack"].max()), 2),
               elbow_deg=[round(float(min(k["elbow_l"].min(), k["elbow_r"].min())), 1), round(float(max(k["elbow_l"].max(), k["elbow_r"].max())), 1)],
               heel_gap_mm=[round(float(k["gap"].min()), 1), round(float(k["gap"].max()), 1)],
               stack_gap_mm=[round(float(k["stack_gap"].min()), 1), round(float(k["stack_gap"].max()), 1)],
               palm_in_mm=round(float(k["palm_in"].max()), 1), legs_in_mm=round(float(k["legs_in"].max()), 1),
               shoulders_past_hands_mm=[round(float(k["shoulder_ahead"].min())), round(float(k["shoulder_ahead"].max()))], knee_miss_mm=round(float(k["knee"].max()), 1))
    print(json.dumps(rep, indent=1))
    return rep, rows


def cloth(path, seconds=4.0):
    pt, r, seq = frames(seconds)
    first = seq[0][1]
    n = cloth_job(first, path, frames=36, after=[first] * HOLD + [p for _, p in seq])
    print(n, "frames; keep from", 36 + HOLD + 1)


def drift(t, seconds):
    """The camera's slow move over the shot."""
    u = t / seconds
    return shot((0.0, 0.13, 0.40), 1.42 - 0.06 * u, 89 - 6 * u, 17 + u, 50, fstop=8, shift=0.035)


def exports(folder, tee, seconds=4.0):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    pt, r, seq = frames(seconds)
    z = np.load(tee) if tee and Path(tee).exists() else None
    for i, (push, p) in enumerate(seq):
        pt.push = push
        if z is not None:
            p.tee = wear(p, z, i)
        export(f"push{i:03d}", dict(people=[pt, p], cam=drift(i / FPS, seconds), wall=4.6, wall_turn=90), folder / f"{i:03d}.npz")
    print(len(seq), "frames in", folder)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "check":
        check(*map(float, a[1:]))
    elif a[0] == "cloth":
        cloth(a[1], *map(float, a[2:]))
    else:
        exports(a[1], a[2], *map(float, a[3:]))
