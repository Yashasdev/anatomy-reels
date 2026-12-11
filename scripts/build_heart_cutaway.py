"""The cut-open heart of fmt-types-84 v2 ("Blood through the heart, in order"): the frontal cutaway built for the
heartbeat One Take v2 (Yashas approved it Dec 6, 2026; ~/anatomy-heart-v2/build_heart.py), saved as an asset with
what the types video needs on top:

  - "part" per vertex: which structure each bit of tissue belongs to, so the narration can light exactly that one
    (PARTS below: the four chambers, the septum, the venae cavae, the pulmonary trunk and arteries, the pulmonary
    veins, the aorta);
  - a "shell": the front wall the cut removed, as a separate skin, drawn see-through over the cutaway so the heart
    reads as one translucent organ with its valves and chambers showing inside.

    ~/.venvs/heartmesh/bin/python scripts/build_heart_cutaway.py      # numpy, scipy, scikit-image

Layout (the textbook frontal section, OpenStax A&P fig. 19.9), viewed from the front: x = the viewer's right = the
patient's left, y = depth (away from the camera), z = up, in cm (saved in metres). Writes
assets/models/heart_cutaway.npz and heart_cutaway.json (valve frames, chamber centres, vessel centre lines).
Everything here is drawn from simple shapes (no scan, no atlas mesh), so it needs no credit.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from scipy import ndimage  # noqa: F401
from scipy.spatial import cKDTree
from skimage import measure

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "models"
RES = float(sys.argv[sys.argv.index("--res") + 1]) if "--res" in sys.argv else 0.05  # cm per voxel
SHELL_RES = 0.08


def nrm(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


# --- the layout (cm) ------------------------------------------------------------------------------------------------
LV_C, LV_R, LV_U = np.array([2.0, 0.8, -0.6]), np.array([1.7, 1.7, 3.2]), nrm([0.42, 0.0, -0.91])  # u: base -> apex
LV_WALL = 1.15
RV_C, RV_R, RV_U = np.array([-0.7, 0.3, -0.4]), np.array([2.0, 1.35, 2.6]), nrm([-0.15, 0.0, -0.99])
RV_WALL = 0.42
RA_C, RA_R = np.array([-3.0, 0.7, 2.6]), np.array([1.6, 1.5, 1.85])
LA_W = 0.28
MITRAL = {"c": np.array([2.2, 1.55, 2.0]), "n": nrm([-0.1, -0.35, -0.93]), "r": 1.15}
LA_C, LA_R = MITRAL["c"] - 1.65 * MITRAL["n"], np.array([1.75, 1.2, 1.2])
TRICUSPID = {"c": np.array([-2.3, 0.5, 1.05]), "n": nrm([0.62, -0.08, -0.78]), "r": 1.3}
AORTIC = {"c": np.array([-0.2, 1.1, 2.15]), "n": nrm([-0.12, 0.0, 0.99]), "r": 0.95}
PULMONARY = {"c": np.array([2.2, -0.4, 3.45]), "n": nrm([0.12, 0.08, 0.99]), "r": 0.95}
AORTA = [AORTIC["c"] - 0.2 * AORTIC["n"], [-0.3, 1.1, 3.5], [-0.45, 1.1, 5.4], [0.15, 1.6, 7.1], [1.6, 2.6, 7.8],
         [2.9, 3.6, 7.1], [3.3, 4.3, 5.2], [3.3, 4.4, 1.0]]
AORTA_R = 1.05
PT = [PULMONARY["c"] - 0.2 * PULMONARY["n"], [2.45, -0.2, 4.8], [2.6, 0.5, 5.7]]
LPA = [[2.6, 0.5, 5.7], [4.0, 1.2, 5.95], [5.9, 1.7, 5.7]]
RPA = [[2.6, 0.5, 5.7], [1.6, 2.8, 5.75], [-0.6, 3.3, 5.7], [-4.2, 3.1, 5.4]]
PT_R, PA_R = 1.0, 0.72
SVC = [[-3.05, 0.8, 4.0], [-3.0, 0.9, 6.0], [-2.95, 1.0, 9.0]]
IVC = [[-3.2, 1.5, 1.2], [-3.4, 1.9, -0.6], [-3.5, 2.0, -3.6]]
VC_R = 0.92
PVS = [[[3.6, 2.4, 3.9], [4.6, 2.7, 4.15], [5.5, 2.9, 4.35]], [[3.7, 2.4, 2.95], [4.6, 2.7, 2.75], [5.5, 2.9, 2.55]],
       [[1.6, 3.0, 3.95], [1.2, 3.9, 4.15], [0.9, 4.8, 4.3]], [[1.7, 3.0, 2.9], [1.2, 3.9, 2.75], [0.9, 4.8, 2.6]]]
PV_R = 0.5
ARCH = [([0.25, 1.75, 7.25], [-0.6, 1.7, 9.3], 0.55), ([1.15, 2.3, 7.75], [1.25, 2.3, 9.4], 0.38),
        ([2.1, 2.95, 7.6], [2.9, 3.0, 9.3], 0.42)]
LVOT = [LV_C - 1.6 * LV_U + np.array([-0.4, 0.15, 0.0]), AORTIC["c"] - 0.15 * AORTIC["n"]]
RVOT = [np.array([-0.95, -0.45, 1.15]), np.array([0.6, -0.55, 2.2]), PULMONARY["c"] - 0.15 * PULMONARY["n"]]
LVOT_R, RVOT_R = 0.95, 0.95
# papillary muscles: (base on the wall, tip) — LV: anterolateral, posteromedial; RV: anterior, inferior, septal
PAPS = {
    "lv_al": (np.array([3.75, 0.5, -1.7]), np.array([3.0, 0.75, -0.35])),
    "lv_pm": (np.array([2.6, 2.35, -1.75]), np.array([2.35, 1.75, -0.35])),
    "rv_ant": (np.array([-1.95, -0.55, -1.7]), np.array([-1.85, -0.1, -0.35])),
    "rv_inf": (np.array([-1.5, 1.45, -1.6]), np.array([-1.7, 1.0, -0.4])),
    "rv_sep": (np.array([-0.65, 0.3, 0.05]), np.array([-1.15, 0.3, 0.3])),
}
SA_NODE = np.array([-2.35, 0.55, 4.05])
AV_NODE = np.array([-0.35, 0.95, 0.85])
# the cut: keep y > ycut(x, z): mid-depth per structure, blended (sigma ~1.2 cm), base 0.45
CUT_BASE = 0.45
CUT_TARGETS = [  # (x, z, ycut, sigma)
    (-3.0, 2.6, 0.55, 1.6),    # right atrium
    (-1.0, -0.6, 0.15, 1.6),   # right ventricle
    (2.2, -0.8, 0.55, 1.6),    # left ventricle
    (2.0, 3.3, 1.55, 1.0),     # left atrium (behind)
    (3.6, 3.3, 1.75, 1.0),
    (-0.35, 3.2, 0.95, 0.9),   # ascending aorta
    (-0.4, 5.0, 1.0, 1.0),
    (0.6, 7.2, 1.85, 1.2),     # arch
    (2.3, 4.0, -0.45, 0.9),    # pulmonary trunk (in front)
    (2.5, 5.2, -0.15, 0.8),
    (-3.0, 6.5, 0.9, 1.2),     # superior vena cava
    (-3.3, -1.5, 1.8, 1.2),    # inferior vena cava
    (5.0, 3.4, 2.6, 1.0),      # pulmonary veins (right)
]


# --- distance functions ----------------------------------------------------------------------------------------------------
def frame_from(u):
    u = nrm(u)
    a = np.array([0.0, 1.0, 0.0]) if abs(u[1]) < 0.9 else np.array([1.0, 0.0, 0.0])
    x = nrm(np.cross(a, u))
    y = np.cross(u, x)
    return np.stack([x, y, u])  # rows: local axes in world


def ellipsoid(P, c, r, u=None):
    q = P - c
    if u is not None:
        q = q @ frame_from(u).T  # local coords, last axis along u
        r = np.array([r[0], r[1], r[2]])
    k0 = np.linalg.norm(q / r, axis=-1)
    k1 = np.linalg.norm(q / (r * r), axis=-1)
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


def seg_dist(P, a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[..., None] * ab), axis=-1), t


def tube(P, pts, r):
    d = np.full(P.shape[:-1], 1e9)
    for a, b in zip(pts, pts[1:]):
        d = np.minimum(d, seg_dist(P, a, b)[0])
    return d - r


def cone(P, a, b, ra, rb):
    d, t = seg_dist(P, a, b)
    return d - (ra + (rb - ra) * t)


def smin(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def ycut(x, z):
    w_sum = np.full(x.shape, 0.15)
    acc = np.full(x.shape, 0.15 * CUT_BASE)
    for cx, cz, yc, s in CUT_TARGETS:
        w = np.exp(-((x - cx) ** 2 + (z - cz) ** 2) / (2 * s * s))
        w_sum += w
        acc += w * yc
    return acc / w_sum


def fields(P):
    """(solid sdf, cavity sdf, vessel lumens sdf, uncut solid) on points P (..., 3)."""
    lv_in = ellipsoid(P, LV_C, LV_R, LV_U)
    lv_out = ellipsoid(P, LV_C, LV_R + LV_WALL, LV_U)
    rv_in = smax(ellipsoid(P, RV_C, RV_R, RV_U), -(lv_out - 0.0), 0.25)
    rv_out = ellipsoid(P, RV_C, RV_R + RV_WALL, RV_U)
    ra_in = ellipsoid(P, RA_C, RA_R)
    ra_out = ellipsoid(P, RA_C, RA_R + LA_W)
    la_in = ellipsoid(P, LA_C, LA_R)
    la_out = ellipsoid(P, LA_C, LA_R + LA_W)
    # passages
    tri = tube(P, [TRICUSPID["c"] - 1.1 * TRICUSPID["n"], TRICUSPID["c"] + 0.9 * TRICUSPID["n"]], TRICUSPID["r"])
    mit = tube(P, [MITRAL["c"] - 1.1 * MITRAL["n"], MITRAL["c"] + 0.9 * MITRAL["n"]], MITRAL["r"])
    lvot = tube(P, LVOT, LVOT_R)
    rvot = tube(P, RVOT, RVOT_R)
    # vessels: lumen and wall
    art = [(AORTA, AORTA_R), (PT, PT_R), (LPA, PA_R), (RPA, PA_R)] + [([a, b], r) for a, b, r in ARCH]
    vein = [(SVC, VC_R), (IVC, VC_R)] + [(p, PV_R) for p in PVS]
    lum = np.full(P.shape[:-1], 1e9)
    wall = np.full(P.shape[:-1], 1e9)
    for pts, r in art + vein:
        d = tube(P, pts, r)
        lum = np.minimum(lum, d)
        wall = smin(wall, d - (0.2 if r > 0.8 else 0.14), 0.15)
    outer = smin(smin(smin(lv_out, rv_out, 0.6), smin(ra_out, la_out, 0.5), 0.7), wall, 0.35)
    outer = smin(outer, tube(P, LVOT, LVOT_R + 0.3), 0.4)
    outer = smin(outer, tube(P, RVOT, RVOT_R + 0.32), 0.4)
    # the passages stay inside the walls (no holes to the outside)
    tri, mit = smax(tri, outer + 0.24, 0.1), smax(mit, outer + 0.24, 0.1)
    lvot, rvot = smax(lvot, outer + 0.22, 0.1), smax(rvot, outer + 0.22, 0.1)
    cav = np.minimum.reduce([lv_in, rv_in, ra_in, la_in])
    cav = smin(cav, np.minimum.reduce([tri, mit]), 0.25)
    cav = np.minimum(cav, smin(lv_in, lvot, 0.5))
    cav = np.minimum(cav, smin(rv_in, rvot, 0.5))
    cav = np.minimum(cav, lum)
    solid = smax(outer, -cav, 0.08)
    # papillary muscles: cones from the wall into the cavity (part of the wall)
    for a, b in PAPS.values():
        solid = smin(solid, cone(P, a, b, 0.42, 0.16), 0.25)
    # open vessel ends: a box clip far out
    uncut = solid.copy()
    cut = ycut(P[..., 0], P[..., 2]) - P[..., 1]
    solid = smax(solid, cut, 0.06)
    return solid, cav, lum, uncut, dict(lv_in=lv_in, rv_in=rv_in, ra_in=ra_in, la_in=la_in, lum=lum, cut=cut, outer=outer)



def grid():
    lo, hi = np.array([-6.0, -2.6, -6.2]), np.array([7.2, 6.4, 9.8])
    n = np.ceil((hi - lo) / RES).astype(int) + 1
    xs = [lo[i] + RES * np.arange(n[i]) for i in range(3)]
    return lo, n, xs


def main():
    lo, n, xs = grid()
    print("grid", n, n.prod() / 1e6, "M points")
    vol = np.empty(tuple(n), np.float32)
    for i in range(n[0]):  # slab by slab (memory)
        X, Y, Z = np.meshgrid(xs[0][i:i + 1], xs[1], xs[2], indexing="ij")
        P = np.stack([X, Y, Z], -1)
        vol[i] = fields(P)[0][0]
    # bound the vessel ends: everything outside the box is empty (marching cubes needs a closed surface)
    vol[0], vol[-1], vol[:, 0], vol[:, -1], vol[:, :, 0], vol[:, :, -1] = 1, 1, 1, 1, 1, 1
    verts, faces, normals, _ = measure.marching_cubes(vol, 0.0, spacing=(RES, RES, RES))
    verts += lo
    faces = faces[:, ::-1]  # outward normals (marching_cubes winds them for increasing values = outside)
    print("mesh", len(verts), "verts", len(faces), "faces")
    _, cav, lum, uncut, F = fields(verts)
    # materials per face (from its vertices' mean)
    fv = verts[faces].mean(axis=1)
    _, cav_f, lum_f, uncut_f, Ff = fields(fv)
    cut_f = Ff["cut"]
    mat = np.zeros(len(faces), np.int8)                       # 0 epicardium
    mat[cav_f > -0.12] = 0
    near_cav = np.abs(cav_f) < 0.12
    mat[near_cav] = 1                                         # 1 endocardium (inside the chambers)
    vessel = (lum_f < 0.6) & (np.abs(lum_f) < 0.6)
    mat[(np.abs(cut_f) < 0.07)] = 2                           # 2 the cut face
    # vessel walls: arteries 3 (aorta, PT, PAs), veins 4 — outer surfaces only, not the cut face
    art = [(AORTA, AORTA_R)] + [([a, b], r) for a, b, r in ARCH] + [(p, PV_R) for p in PVS]   # oxygen-rich
    vein = [(PT, PT_R), (LPA, PA_R), (RPA, PA_R), (SVC, VC_R), (IVC, VC_R)]                      # oxygen-poor
    da = np.min([tube(fv, p, r) for p, r in art], axis=0)
    dv = np.min([tube(fv, p, r) for p, r in vein], axis=0)
    heart_core = np.minimum.reduce([ellipsoid(fv, LV_C, LV_R + LV_WALL, LV_U), ellipsoid(fv, RV_C, RV_R + RV_WALL, RV_U),
                                   ellipsoid(fv, RA_C, RA_R + LA_W), ellipsoid(fv, LA_C, LA_R + LA_W)])
    isv = (mat != 2) & (heart_core > 0.35)
    mat[isv & (da < dv) & (da < 0.5)] = 3
    mat[isv & (dv <= da) & (dv < 0.5)] = 4
    # region per vertex: 0 atria, 1 ventricles, 2 vessels (for the electrical wave and the squeeze)
    d_at = np.minimum(ellipsoid(verts, RA_C, RA_R + LA_W + 0.3), ellipsoid(verts, LA_C, LA_R + LA_W + 0.3))
    d_ve = np.minimum(ellipsoid(verts, LV_C, LV_R + LV_WALL + 0.3, LV_U), ellipsoid(verts, RV_C, RV_R + RV_WALL + 0.3, RV_U))
    # the squeeze: towards each chamber's centre (atria) / long axis (ventricles); the inner surface moves most
    # (walls thicken), fading out near the valve rings and the vessels so the valves stay attached
    def fade_near(p, frames, r0, r1):
        f = np.ones(len(p))
        for fr in frames:
            d = np.linalg.norm(p - fr["c"], axis=-1)
            f = np.minimum(f, np.clip((d - r0) / (r1 - r0), 0, 1))
        return f
    valves = [MITRAL, TRICUSPID, AORTIC, PULMONARY]
    keep = fade_near(verts, valves, 1.4, 2.6)
    inner = np.clip(1 - (-np.minimum(cav, 0) + np.maximum(cav, 0)) / 1.2, 0, 1)  # 1 on the cavity surface
    dV = np.zeros_like(verts)
    for c, u, in_d, w in ((LV_C, LV_U, F["lv_in"], 0.42), (RV_C, RV_U, F["rv_in"], 0.32)):
        q = verts - c
        along = (q @ u)[:, None] * u
        toward = -(q - along)  # towards the long axis
        dist = np.linalg.norm(toward, axis=-1, keepdims=True)
        toward = toward / np.maximum(dist, 1e-6)
        own = (in_d < 1.6).astype(float)  # near this ventricle
        amt = w * (0.35 + 0.65 * inner) * own
        dV += toward * amt[:, None] * np.minimum(dist, 2.0) / 2.0
        dV += -u * (0.12 * own * (q @ u < 0))[:, None]  # the base pulls a little towards the apex
    vmask = (d_ve < d_at).astype(float) * (lum > 0.4)
    dV *= (vmask * keep)[:, None]
    dA = np.zeros_like(verts)
    for c in (RA_C, LA_C):
        q = verts - c
        d = np.linalg.norm(q, axis=-1, keepdims=True)
        own = (ellipsoid(verts, c, (RA_R if c is RA_C else LA_R) + 0.9) < 0).astype(float)
        dA += -q / np.maximum(d, 1e-6) * (0.22 * (0.4 + 0.6 * inner) * own)[:, None] * np.minimum(d, 1.6) / 1.6
    amask = (d_at < d_ve).astype(float) * (lum > 0.3)
    dA *= (amask * keep)[:, None]
    region = np.where(lum < 0.25, 2, np.where(d_at < d_ve, 0, 1)).astype(np.int8)
    part = parts_of(verts, F)
    print("parts", {k: int((part == v).sum()) for k, v in PARTS.items()})
    sv, sf, s_part, s_dA, s_dV = shell(verts, dA, dV)
    S = 0.01  # cm -> m
    np.savez_compressed(OUT / "heart_cutaway.npz", verts=(verts * S).astype(np.float32), faces=faces.astype(np.int32),
                        mat=mat, region=region, part=part, dA=(dA * S).astype(np.float32), dV=(dV * S).astype(np.float32),
                        shell_verts=(sv * S).astype(np.float32), shell_faces=sf.astype(np.int32), shell_part=s_part,
                        shell_dA=(s_dA * S).astype(np.float32), shell_dV=(s_dV * S).astype(np.float32))
    frames = {
        "mitral": {k: (v * S).tolist() if k == "c" else (v.tolist() if k == "n" else v * S) for k, v in MITRAL.items()},
        "tricuspid": {k: (v * S).tolist() if k == "c" else (v.tolist() if k == "n" else v * S) for k, v in TRICUSPID.items()},
        "aortic": {k: (v * S).tolist() if k == "c" else (v.tolist() if k == "n" else v * S) for k, v in AORTIC.items()},
        "pulmonary": {k: (v * S).tolist() if k == "c" else (v.tolist() if k == "n" else v * S) for k, v in PULMONARY.items()},
        "paps": {k: {"base": (a * S).tolist(), "tip": (b * S).tolist()} for k, (a, b) in PAPS.items()},
        "chambers": {"la": (LA_C * S).tolist(), "ra": (RA_C * S).tolist(), "lv": (LV_C * S).tolist(), "rv": (RV_C * S).tolist()},
        "lv_u": LV_U.tolist(), "rv_u": RV_U.tolist(),
        "aorta": (np.array(AORTA, float) * S).tolist(), "aorta_r": AORTA_R * S,
        "arch": [[(np.array(a, float) * S).tolist(), (np.array(b, float) * S).tolist(), r * S] for a, b, r in ARCH],
        "pt": (np.array(PT, float) * S).tolist(), "lpa": (np.array(LPA, float) * S).tolist(), "rpa": (np.array(RPA, float) * S).tolist(),
        "svc": (np.array(SVC, float) * S).tolist(), "ivc": (np.array(IVC, float) * S).tolist(),
        "pvs": [(np.array(p, float) * S).tolist() for p in PVS],
        "lvot": (np.array(LVOT, float) * S).tolist(), "rvot": (np.array(RVOT, float) * S).tolist(),
        "septum": (np.array([0.35, 0.7, -0.9]) * S).tolist(),
        "lv_wall": (np.array([4.3, 0.75, -1.6]) * S).tolist(), "rv_wall": (np.array([-2.95, 0.3, -1.0]) * S).tolist(),
        "parts": PARTS,
    }
    tree = cKDTree(verts)  # the squeeze at the papillary tips (nearest vertex's displacement), for the cords
    for k, (a, b) in PAPS.items():
        _, i = tree.query(b)
        frames["paps"][k]["dV"] = (dV[i] * S).tolist()
    (OUT / "heart_cutaway.json").write_text(json.dumps(frames, indent=1) + "\n")
    print("materials", np.bincount(mat, minlength=5), "shell", len(sv), "verts", len(sf), "faces")


# --- what each bit of tissue is (for the highlights) ------------------------------------------------------------------
PARTS = {"right atrium": 1, "right ventricle": 2, "left atrium": 3, "left ventricle": 4, "septum": 5,
         "superior vena cava": 6, "inferior vena cava": 7, "pulmonary trunk": 8, "left pulmonary artery": 9,
         "right pulmonary artery": 10, "pulmonary veins": 11, "aorta": 12}


def parts_of(P, F=None):
    """The structure each point belongs to: the nearest of the four chambers (their outer walls; each outflow tract
    counts as its ventricle) and the vessels (their centre lines), the interventricular septum where a point lies in
    the wall between the two ventricles' cavities."""
    F = F if F is not None else fields(P)[4]
    d = {
        1: ellipsoid(P, RA_C, RA_R + LA_W), 3: ellipsoid(P, LA_C, LA_R + LA_W),
        2: np.minimum(ellipsoid(P, RV_C, RV_R + RV_WALL, RV_U), tube(P, RVOT, RVOT_R + 0.32)),
        4: np.minimum(ellipsoid(P, LV_C, LV_R + LV_WALL, LV_U), tube(P, LVOT, LVOT_R + 0.3)),
        6: tube(P, SVC, VC_R) + 0.25, 7: tube(P, IVC, VC_R) + 0.25,
        8: tube(P, PT, PT_R) + 0.2, 9: tube(P, LPA, PA_R) + 0.2, 10: tube(P, RPA, PA_R) + 0.2,
        11: np.min([tube(P, p, PV_R) for p in PVS], axis=0) + 0.2,
        12: np.min([tube(P, AORTA, AORTA_R)] + [tube(P, [a, b], r) for a, b, r in ARCH], axis=0) + 0.2,
    }
    keys = list(d)
    stack = np.stack([np.maximum(d[k], -0.5) for k in keys])  # inside counts as on the wall (a chamber's cavity
    part = np.array(keys, np.int8)[stack.argmin(axis=0)]      # is all "inside" its ellipsoid)
    lv, rv = F["lv_in"], F["rv_in"]
    sep = (lv > -0.08) & (rv > -0.08) & (lv < 1.5) & (rv < 1.0) & (P[..., 2] < 0.9) & np.isin(part, [2, 4])
    part[sep] = 5
    return part


def shell(body_v, dA, dV):
    """The front wall the cut took away (the filled outer surface in front of the cut), without its flat back, as
    its own skin; its part ids and its squeeze come from the nearest point of the body."""
    lo, hi = np.array([-6.0, -2.6, -6.2]), np.array([7.2, 6.4, 9.8])
    n = np.ceil((hi - lo) / SHELL_RES).astype(int) + 1
    xs = [lo[i] + SHELL_RES * np.arange(n[i]) for i in range(3)]
    vol = np.empty(tuple(n), np.float32)
    for i in range(n[0]):
        X, Y, Z = np.meshgrid(xs[0][i:i + 1], xs[1], xs[2], indexing="ij")
        P = np.stack([X, Y, Z], -1)
        F = fields(P)[4]
        vol[i] = np.maximum(F["outer"], -F["cut"])[0]  # in front of the cut: cut = ycut - y > 0
    vol[0], vol[-1], vol[:, 0], vol[:, -1], vol[:, :, 0], vol[:, :, -1] = 1, 1, 1, 1, 1, 1
    v, f, nrms, _ = measure.marching_cubes(vol, 0.0, spacing=(SHELL_RES,) * 3)
    v += lo
    f = f[:, ::-1]
    c = v[f].mean(axis=1)
    e1, e2 = v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]
    fn = np.cross(e1, e2)
    fn /= np.linalg.norm(fn, axis=-1, keepdims=True) + 1e-12
    flat_back = (np.abs(ycut(c[:, 0], c[:, 2]) - c[:, 1]) < 0.12) & (fn[:, 1] > 0.5)
    f = f[~flat_back]
    used = np.unique(f)
    remap = -np.ones(len(v), np.int64)
    remap[used] = np.arange(len(used))
    v, f = v[used], remap[f]
    _, idx = cKDTree(body_v).query(v)
    return v, f, parts_of(v), dA[idx], dV[idx]


if __name__ == "__main__":
    main()
