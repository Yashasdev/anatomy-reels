"""Check every note pointer of a "parts" Types video lands on the muscle (or part) it names, and that no pointer line
crosses another label (Dec 25, 2026, after the fmt-types-174 review: a SERRATUS ANTERIOR dot sat on bare shoulder
blade, a LEVATOR SCAPULAE dot on the trapezius above it, and that line ran through the UPPER TRAPEZIUS box).

    python -m anatomy.studio lock -- python -m anatomy.pointer_check ID [ID ...] [--suggest] [--overlap] [--whole] [--pad=N]  (lock)

For each note, at the first and last frame of its window and every ~0.25 s between (the real voice's timing, as the
render, so every movement's peak under the label is sampled), Blender
casts a ray from the camera through the pin's 3D point and 8 points on the dot's ring (12 px out); the FIRST visible
thing the centre ray hits (hidden shows, ghosted parts
and the atlas's cutting planes are skipped) must be the pinned part, or a part of the same muscle the note names
(a TRAPEZIUS note may land on any trapezius part); at most 2 ring rays may land on another muscle (a dot on the edge
of a neighbouring muscle fails) and at most 2 on anything more than 2 mm in front of the dot (a thin tendon may spill
onto the bone behind it). That also catches a pin on a muscle hidden behind bone. A dot that passes with more than
35% of its area (16 rays, 6 and 12 px out) off the named muscle is printed as a WARN: a dot on a muscle's edge. Then, on
the label layout (1080 x 1920), no note's leader may cross another note's box or the yellow movement label, and the
yellow label's leader may not cross a note's box. Prints one line per check and exits 1 if any fails; writes
<work>/pointer_check.json. --overlap also looks for poke-through: something that sat behind a moving bone when its
shot began showing in front of it later (a blade sinking into the ribs). --whole flags frames where a lit muscle shows
as two or more pieces with bone between (a muscle passing behind a bone it should cover). Always (Dec 28, the 181
review): no hook title, hook sign icon, fixed step label (label_place, with its icon) or note box may sit on the part being shown (the show's
"clear_parts" and lit muscles; 2+ of 108 rays over the box landing on it fail, on every hook frame and every 6th frame after; --pad=N
grows the boxes). Always (Dec 28, the 181 check: a subtitle covered the FLEXOR POLLICIS LONGUS dot): no label or note dot,
nor the last 20 px of its leader, may sit inside the subtitle's text box (plus CAP_MARGIN px) on any frame
(caption_dot_checks, on anchors.json; no render). --suggest also scores a spread of each pinned muscle's vertices and proposes, per note,
the part-box fractions ("at") of the most central one that passes the check at all three frames.
"""
from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

from . import types as T

LAST_SUGGEST: list[dict] = []
OVERLAP = [False]
WHOLE = [False]
PAD = [0]  # --pad=N: the boxes check grows every box by N px (clear space round a label, the 181 review asked 20)
LAST_WHOLE: list[dict] = []
LAST_OVERLAP: list[dict] = []
LAST_BOXES: list[dict] = []
LAST_CAPDOTS: list[dict] = []
CAP_MARGIN, CAP_LEAD = 6, 20  # px round the subtitle's text box; how much of a leader's end must stay off it
SAFE = (60, 1020, 200, 1280)  # where a dot may sit on the 1080 x 1920 frame (off the edges, above the captions)
WATERMARK = (95, 0, 215, 318)  # the ANATOMY ACE mark's hairline and name (anatomy/types.py watermark), with a margin
LOGO_S = 0.5  # "quick_cuts": the longest a step's model may cover the mark (box "logo") before it fails
CHECK = r'''
# --- pointer check (anatomy/pointer_check.py): replaces the render
import json as _json
SAFE = (60, 1020, 200, 1280)  # where a dot may sit on the 1080 x 1920 frame (off the edges, above the captions)
_res = []
_dg = None
_frames = {}
for _k in sorted(pins):
    _it = pins[_k]
    if "grid" in _it or _it.get("small"):
        continue
    _sh = SHOWN[_it["show"]]
    _org = getattr(_sh, "organ", None)
    if _org is None or not _org.o.get("notes"):
        continue
    for _n in _org.notes_at(poses[_it["show"]][_k]):
        if _n["age"] >= 0.2 and _n["left"] >= 0.25:  # fully shown (not fading in, or out while the camera whips away)
            _frames.setdefault((_it["show"], _n["text"]), []).append(_k)
_pick = {}
for (_show, _text), _ks in _frames.items():  # the label's first and last frame, and one every ~0.25 s between (so the
    # peak of every movement under the label is sampled too: moving pointers are the ones that failed, Dec 25)
    for _k in sorted({_ks[0], _ks[-1], *_ks[::8]}):
        _pick.setdefault(_k, set()).add((_show, _text))
_DIST = {}


def _cast(_dg, _origin, _target, _ghost):
    _d = _target - _origin
    _d.normalize()
    _o = _origin.copy()
    for _ in range(80):
        _ok, _loc, _nrm, _idx, _hobj, _m = scene.ray_cast(_dg, _o, _d)
        if not _ok:
            return None
        _orig = getattr(_hobj, "original", _hobj)
        if _orig.hide_render or _orig in _ghost or _orig.name.startswith("Cross Section") or _orig.type != "MESH":
            _o = _loc + _d * 1e-5
            continue
        _DIST["last"] = (_loc - _origin).length
        return _orig
    return None


def _onscreen(_P):
    _s = world_to_camera_view(scene, cam, _P)
    return [_s.x * 1080, (1 - _s.y) * 1920]


def _dot(_dg, _P, _ghost):
    """What the dot's centre and 8 points on its ring (12 px out on a 1080-wide frame) first hit."""
    _origin = cam.matrix_world.translation.copy()
    _pc = cam.matrix_world.inverted() @ _P
    _fr = cam.data.view_frame(scene=scene)
    _px = (max(v.x for v in _fr) - min(v.x for v in _fr)) / 1080.0 * (-_pc.z / -_fr[0].z)
    _out, _ds = [], []
    for _a in [None] + [i * math.pi / 4 for i in range(8)]:
        _q = _pc.copy() if _a is None else _pc + Vector((math.cos(_a), math.sin(_a), 0)) * 12 * _px
        _DIST["last"] = None
        _out.append(_cast(_dg, _origin, cam.matrix_world @ _q, _ghost))
        _ds.append(_DIST["last"])
    _DIST["ring"] = _ds
    return _out


def _inner(_dg, _P, _ghost):
    """What 8 points halfway out on the dot (6 px) first hit: with the ring, the dot's area (the edge warning)."""
    _origin = cam.matrix_world.translation.copy()
    _pc = cam.matrix_world.inverted() @ _P
    _fr = cam.data.view_frame(scene=scene)
    _px = (max(v.x for v in _fr) - min(v.x for v in _fr)) / 1080.0 * (-_pc.z / -_fr[0].z)
    return [_cast(_dg, _origin, cam.matrix_world @ (_pc + Vector((math.cos(i * math.pi / 4), math.sin(i * math.pi / 4), 0))
                                                     * 6 * _px), _ghost) for i in range(8)]


_cands = {}  # (show, text, j): {vertex index: [frames it passed]}
for _k in sorted(_pick):
    scene.frame_set(_k)
    _dg = bpy.context.evaluated_depsgraph_get()
    _it = pins[_k]
    _sh = SHOWN[_it["show"]]
    _org = _sh.organ
    _ghost = {_sh.parts[g] for g in _sh.s.get("ghost", []) if g in _sh.parts}
    _spec_notes = {n["text"]: n for n in _org.o["notes"]}
    _by_obj = {o: n for n, o in _sh.parts.items()}
    for _n in _org.notes_at(poses[_it["show"]][_k]):
        if (_it["show"], _n["text"]) not in _pick[_k] or _n.get("style") == "count":
            continue
        if _n.get("style") == "tag":  # (fmt-types-178) its words must sit BESIDE the bones being taught
            _ob, _co = _n["pins"][0]
            _P = _ob.matrix_world @ _co
            _pxy = _onscreen(_P)
            _dx, _dy = _n.get("offset", [-18, 0])
            _tw, _th = spec.get("tag_w", {}).get(_n["text"], 60), spec.get("tag_h", 40)
            _edge = _n["column"] if "column" in _n else _pxy[0] + _dx
            _tx0 = _edge - _tw if _dx < 0 else _edge
            _lit_t = {_sh.parts[n] for g in (_sh.s.get("organ") or {}).get("glow", []) for n in g.get("parts", [])
                      if n in _sh.parts}
            _origin = cam.matrix_world.translation.copy()
            _vf = cam.data.view_frame(scene=scene)
            _fx0, _fx1 = min(v.x for v in _vf), max(v.x for v in _vf)
            _fy0, _fy1 = min(v.y for v in _vf), max(v.y for v in _vf)
            _cov = set()
            for _u in (0.05, 0.3, 0.55, 0.8, 0.98):
                for _v in (-0.3, 0.0, 0.3):
                    _sx, _sy = _tx0 + _tw * _u, _pxy[1] + _dy + _th * _v
                    _q = Vector((_fx0 + (_fx1 - _fx0) * _sx / 1080, _fy1 - (_fy1 - _fy0) * _sy / 1920, _vf[0].z))
                    _h = _cast(_dg, _origin, cam.matrix_world @ _q, _ghost)
                    if _h is not None and _h in _lit_t:
                        _cov.add(_by_obj.get(_h, _h.name))
            _sp = _spec_notes[_n["text"]]["pins"][0]
            _hits = [None if h is None else _by_obj.get(h, h.name) for h in _dot(_dg, _P, _ghost)]
            _res.append({"frame": _k, "show": _it["show"], "note": _n["text"], "want": _sp.get("part") or _sp.get("obj"),
                         "hit": _hits[0], "ring": [], "inner": [], "dist": [None] * 9, "xy": _pxy, "style": "tag",
                         "covers": sorted(_cov)})
            continue
        for _j, (_ob, _co) in enumerate(_n["pins"]):
            _sp = _spec_notes[_n["text"]]["pins"][_j]
            _want = _sp.get("part") or _sp.get("obj")
            _hits = [None if h is None else _by_obj.get(h, h.name) for h in _dot(_dg, _ob.matrix_world @ _co, _ghost)]
            _dd = [None if v is None else v / _sh.scale * 1000 for v in _DIST["ring"]]  # mm in body units
            _inn = [None if h is None else _by_obj.get(h, h.name) for h in _inner(_dg, _ob.matrix_world @ _co, _ghost)]
            _res.append({"frame": _k, "show": _it["show"], "note": _n["text"], "want": _want, "hit": _hits[0],
                         "ring": _hits[1:], "inner": _inn, "dist": _dd, "xy": _onscreen(_ob.matrix_world @ _co)})
            if spec.get("suggest") and _want in _sh.parts:  # score a spread of the muscle's own (deformed) vertices
                _mo = _sh.parts[_want]
                _zone = _spec_notes[_n["text"]].get("zone")
                if _zone:
                    _rv = [v.co[_zone["axis"]] for v in _mo.data.vertices]
                    _zlo, _zhi = min(_rv), max(_rv)
                _ev = _mo.evaluated_get(_dg).data.vertices
                _step = max(1, len(_ev) // 150)
                _key = (_it["show"], _n["text"], _j)
                _seen = _cands.setdefault(_key, {"frames": 0, "ok": {}})
                _seen["frames"] += 1
                for _vi in range(0, len(_ev), _step):
                    if _zone:
                        _f = (_mo.data.vertices[_vi].co[_zone["axis"]] - _zlo) / max(1e-9, _zhi - _zlo)
                        if not (_zone.get("min", 0) <= _f <= _zone.get("max", 1)):
                            continue
                    _Pv = _mo.matrix_world @ _ev[_vi].co
                    _xy = _onscreen(_Pv)
                    if not (SAFE[0] <= _xy[0] <= SAFE[1] and SAFE[2] <= _xy[1] <= SAFE[3]):
                        continue
                    _hs = _dot(_dg, _Pv, _ghost)
                    _rd = _DIST["ring"]
                    _mus = sum(h is not None and h is not _mo and "muscle" in h.name.lower() for h in _hs[1:])
                    _blk = sum(h is not None and h is not _mo and _rd[i + 1] is not None and _rd[0] is not None
                               and _rd[i + 1] < _rd[0] - 0.002 * _sh.scale for i, h in enumerate(_hs[1:]))
                    _edge = sum(h is not _mo for h in _hs[1:])  # (and the edge warning: most of the ring on it)
                    if _hs[0] is _mo and _mus <= 2 and _blk <= 2 and _edge <= 2:  # the check's rule
                        _seen["ok"][_vi] = _seen["ok"].get(_vi, 0) + 1
# --- poke-through (spec "overlap"): something that sat BEHIND a moving bone when its shot began must not come out in
# front of it later (the 174 review: the blade sank into the ribs and the serratus and rib ends showed through it).
# At the shot's start, camera rays to ~300 points spread over each moving bone (those facing the camera) record what
# lies behind each point; every ~0.25 s after, an object hit IN FRONT of points it sat behind is reported when it
# covers 10% or more of the bone's facing points (smaller shares are joints sliding past each other).
_over = []


def _all_hits(_dg, _origin, _target, _ghost, _far):
    """Every visible object along the ray up to distance _far, nearest first."""
    _d = _target - _origin
    _d.normalize()
    _o, _out = _origin.copy(), []
    for _ in range(120):
        _ok, _loc, _nrm, _idx, _hobj, _m = scene.ray_cast(_dg, _o, _d)
        if not _ok or (_loc - _origin).length > _far:
            break
        _orig = getattr(_hobj, "original", _hobj)
        if not (_orig.hide_render or _orig in _ghost or _orig.name.startswith("Cross Section") or _orig.type != "MESH"):
            if not _out or _out[-1][0] is not _orig:
                _out.append((_orig, (_loc - _origin).length))
        _o = _loc + _d * 1e-5
    return _out


if spec.get("overlap"):
    from mathutils.bvhtree import BVHTree as _BVH
    _shots = {}
    for _k in sorted(pins):
        _it = pins[_k]
        if "grid" in _it or _it.get("small"):
            continue
        _shots.setdefault(_it["show"], []).append(_k)
    for _show, _ks in _shots.items():
        _sh = SHOWN[_show]
        _ghost = {_sh.parts[g] for g in _sh.s.get("ghost", []) if g in _sh.parts}
        _by_obj = {o: n for n, o in _sh.parts.items()}
        _grp = {n: g for n, g in _sh.group_of.items()}
        _bones = [n for mv in _sh.moves for n in mv["parts"] if n in _sh.parts and kind_of(n) == "bone"]
        _base = {}
        for _k in _ks[3::8]:
            scene.frame_set(_k)
            _dg = bpy.context.evaluated_depsgraph_get()
            for _b in _bones:
                _mo = _sh.parts[_b]
                if _mo.hide_render:
                    continue
                _tree = _BVH.FromObject(_mo, _dg)
                _inv = _mo.matrix_world.inverted()
                for _on, _oo in _sh.parts.items():  # parts that move apart from this bone (not its own rigid group)
                    if _oo is _mo or _oo.hide_render or _oo in _ghost or _grp.get(_on) == _grp.get(_b) and _on not in \
                            {sk["part"] for sk in _sh.s.get("skins", [])} | {sp["part"] for sp in _sh.s.get("spans", [])}:
                        continue
                    _ev = _oo.evaluated_get(_dg).data.vertices
                    _step = max(1, len(_ev) // 300)
                    _inside, _n = 0, 0
                    for _vi in range(0, len(_ev), _step):
                        _q = _inv @ (_oo.matrix_world @ _ev[_vi].co)
                        _n += 1
                        _hits, _o = 0, _q.copy()
                        for _ in range(24):  # ray parity along +x: an odd count of surface crossings = inside
                            _loc, _nrm, _idx, _dd = _tree.ray_cast(_o, Vector((1, 0, 0)))
                            if _loc is None:
                                break
                            _hits += 1
                            _o = _loc + Vector((1e-6, 0, 0))
                        _inside += _hits % 2
                    _key = (_b, _on)
                    if _key not in _base:
                        _base[_key] = _inside
                        continue
                    if _inside - _base[_key] >= 8 and (_inside - _base[_key]) / max(1, _n) >= 0.03:
                        _over.append({"frame": _k, "show": _show, "bone": _b, "in_front": _on,
                                      "share": round((_inside - _base[_key]) / max(1, _n), 2), "at_start": _base[_key]})
(out / "overlap.json").write_text(_json.dumps(_over))
# --- whole (spec "whole"): each lit muscle must stay ONE visible piece from the camera (the 172 review: the
# subscapularis passed behind the scapula's neck and showed as two pieces with bare bone between). Every ~0.25 s of
# each type, rays on a 10 px grid over the muscle's projected box mark where it is seen first (1) and where a bone in
# front hides it (2); two or more seen pieces (each 6+ cells and 4%+ of the seen area) that touch hidden cells are
# reported for a look (a bone truly in front, like the coracoid, is fine). A show's opt-in "front_of" {muscle: [bones]}
# (bones it lies in front of, from this camera) also flags any growth, past the shot's start, of the cells where one of
# those bones hides it: the split test missed the 172 subscapularis passing behind the scapula's neck at small turns.
_whole = []
_MUST0 = {}  # (shot, muscle): grid cells hidden by its "front_of" bones at the shot's first sample
if spec.get("whole"):
    import numpy as _np
    _fr = None
    _shots = {}
    for _k in sorted(pins):
        _it = pins[_k]
        if "grid" in _it or _it.get("small"):
            continue
        _shots.setdefault(_it["show"], []).append(_k)
    for _show, _ks in _shots.items():
        _sh = SHOWN[_show]
        _ghost = {_sh.parts[g] for g in _sh.s.get("ghost", []) if g in _sh.parts}
        _lit = [n for g in (_sh.s.get("organ") or {}).get("glow", []) for n in g.get("parts", []) if n in _sh.parts]
        for _k in _ks[3:-6:8]:
            scene.frame_set(_k)
            _dg = bpy.context.evaluated_depsgraph_get()
            _origin = cam.matrix_world.translation.copy()
            _mw = cam.matrix_world
            _vf = cam.data.view_frame(scene=scene)  # camera-local corners: [top right, bottom right, bottom left, top left]
            _x0, _x1 = min(v.x for v in _vf), max(v.x for v in _vf)
            _y0, _y1 = min(v.y for v in _vf), max(v.y for v in _vf)
            _z = _vf[0].z
            for _m in _lit:
                _mo = _sh.parts[_m]
                if _mo.hide_render:
                    continue
                _ev = _mo.evaluated_get(_dg).data.vertices
                _xy = [_onscreen(_mo.matrix_world @ _ev[i].co) for i in range(0, len(_ev), max(1, len(_ev) // 500))]
                _xs = [max(0, min(1080, a)) for a, b in _xy]
                _ys = [max(0, min(1920, b)) for a, b in _xy]
                _gx = list(range(int(min(_xs)), int(max(_xs)) + 1, 10))
                _gy = list(range(int(min(_ys)), int(max(_ys)) + 1, 10))
                if len(_gx) < 3 or len(_gy) < 3:
                    continue
                _grid = _np.zeros((len(_gy), len(_gx)), int)
                _must = {_sh.parts[b] for b in (_sh.s.get("front_of") or {}).get(_m, []) if b in _sh.parts}
                _behind_must = 0  # cells where a bone this muscle must stay in front of hides it
                for _iy, _py in enumerate(_gy):
                    for _ix, _px in enumerate(_gx):
                        _q = Vector((_x0 + (_x1 - _x0) * _px / 1080, _y1 - (_y1 - _y0) * _py / 1920, _z))
                        _hits = _all_hits(_dg, _origin, _mw @ _q, _ghost, 1e9)
                        if not _hits:
                            continue
                        if _hits[0][0] is _mo:
                            _grid[_iy, _ix] = 1
                        elif kind_of(_by := getattr(_hits[0][0], "name", "").split(":", 1)[-1]) == "bone" and \
                                any(h is _mo for h, _ in _hits[1:]):
                            _grid[_iy, _ix] = 2
                            _behind_must += _hits[0][0] in _must
                _lab = _np.zeros_like(_grid)
                _sizes, _n = [], 0
                for _iy in range(_grid.shape[0]):
                    for _ix in range(_grid.shape[1]):
                        if _grid[_iy, _ix] == 1 and not _lab[_iy, _ix]:
                            _n += 1
                            _st, _cnt, _touch = [(_iy, _ix)], 0, False
                            _lab[_iy, _ix] = _n
                            while _st:
                                _a, _b = _st.pop()
                                _cnt += 1
                                for _da, _db in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                                    _c, _d = _a + _da, _b + _db
                                    if 0 <= _c < _grid.shape[0] and 0 <= _d < _grid.shape[1]:
                                        if _grid[_c, _d] == 1 and not _lab[_c, _d]:
                                            _lab[_c, _d] = _n
                                            _st.append((_c, _d))
                                        elif _grid[_c, _d] == 2:
                                            _touch = True
                            _sizes.append((_cnt, _touch))
                if _must:
                    _bk = (_show, _m)
                    if _bk not in _MUST0:
                        _MUST0[_bk] = _behind_must
                    elif _behind_must >= _MUST0[_bk] + 4:
                        _whole.append({"frame": _k, "show": _show, "muscle": _m, "pieces": [],
                                       "hidden_cells": int(_behind_must - _MUST0[_bk]), "behind": True})
                _tot = sum(c for c, _ in _sizes)
                _big = [c for c, t in _sizes if c >= 6 and c >= 0.04 * _tot and t]
                if len(_big) >= 2:
                    _whole.append({"frame": _k, "show": _show, "muscle": _m, "pieces": sorted(_big, reverse=True),
                                   "hidden_cells": int((_grid == 2).sum())})
(out / "whole.json").write_text(_json.dumps(_whole))

_sug = []
for (_show, _text, _j), _c in _cands.items():
    _sh = SHOWN[_show]
    _want = next(n for n in _sh.organ.o["notes"] if n["text"] == _text)["pins"][_j]["part"]
    _mo = _sh.parts[_want]
    _good = [v for v, c in _c["ok"].items() if c == _c["frames"]]
    if not _good:
        _sug.append({"show": _show, "note": _text, "part": _want, "at": None})
        continue
    _vs = [_mo.data.vertices[v].co for v in _good]
    _mid = sum(_vs, Vector()) / len(_vs)
    _best = min(_good, key=lambda v: (_mo.data.vertices[v].co - _mid).length)
    _all = [v.co for v in _mo.data.vertices]
    _lo = Vector([min(c[i] for c in _all) for i in range(3)])
    _hi = Vector([max(c[i] for c in _all) for i in range(3)])
    _c0 = _mo.data.vertices[_best].co
    _sug.append({"show": _show, "note": _text, "part": _want, "good": len(_good),
                 "at": [round((_c0[i] - _lo[i]) / max(1e-9, _hi[i] - _lo[i]), 3) for i in range(3)]})
(out / "suggest.json").write_text(_json.dumps(_sug))
# --- boxes (spec "boxes", Dec 28 after the 181 review: "NO title or label ever sits on the part being shown"): every
# ~0.2 s, rays on a 9 x 4 grid over the hook title (while it shows), each step's fixed yellow label (label_place, once
# typed in) and each note's box (fully shown) report the subject they land on first: the show's "clear_parts" (the
# moving hand, say) and its lit muscles. Two or more grid points on the subject fail. An item with "tags_off_model"
# (fmt-types-182 review) counts any of the show's meshes under its step tags, its hook title, its hook subtitle and (the
# 182 render review: the hanging arm bone ran behind "Same words as your jaw") every step caption (each text box plus
# CAP_MARGIN, while it shows), not just the subject; with "quick_cuts" also the ANATOMY ACE mark's box ("logo") over
# every step, which a step's model may pass for LOGO_S at most (the 182 review: the neck sat on it for a whole step).
# Every item: the hook's small names or "?" ("hook mark", types.small_label; none with "hook_marks": false) on any of
# the show's meshes fail (the 182 review: a "?" sat on the chin and on the blade, and no box covered it).
_boxes = []
_B = spec.get("boxes")


def _tag_of(_it, _labels):
    """A frame's step tag box: box_spec keys "labels" by the type's name, and types_scene's type pins carry it as
    "show" (Dec 28, the 184 build: looked up by "label", which type pins never carry, no step tag was ever checked)."""
    return _labels.get(_it.get("label") or _it.get("show") or "")


if _B:
    _shots = {}
    for _k in sorted(pins):
        if "grid" not in pins[_k]:
            _shots.setdefault(pins[_k]["show"], []).append(_k)
    for _show, _ks in _shots.items():
        _sh = SHOWN[_show]
        _ghost = {_sh.parts[g] for g in _sh.s.get("ghost", []) if g in _sh.parts}
        _subj = set(_sh.s.get("clear_parts") or []) | {n for g in (_sh.s.get("organ") or {}).get("glow", [])
                                                        for n in g.get("parts", [])}
        _subj_o = {_sh.parts[n] for n in _subj if n in _sh.parts}
        _mark = _B.get("marks", {}).get(_show)
        if not _subj_o and not _mark:
            continue
        _by_obj = {o: n for n, o in _sh.parts.items()}
        _first = None  # a held "hook_q": the pin where the shot's first hook frame had it (as types.build)
        _org = getattr(_sh, "organ", None)
        for _k in [k for j, k in enumerate(_ks) if j % 6 == 0 or pins[k].get("small")]:  # every hook frame
            _it = pins[_k]
            _list, _tag = [], None
            if _B.get("title") and _B["title_frames"][0] <= _k < _B["title_frames"][1]:
                _list.append(("hook title", _B["title"]))
            for _ic in _B.get("icons", []) + _B.get("captions", []):
                if _ic["frames"][0] <= _k < _ic["frames"][1]:
                    _list.append((_ic["text"], _ic["box"]))
            _lb = _tag_of(_it, _B.get("labels", {}))
            if _lb and not _it.get("small") and _lb["frames"][0] <= _k < _lb["frames"][1]:
                _list.append((_lb["text"], _lb["box"]))
                _tag = _lb["text"]
            if _mark and _it.get("small"):  # the hook's small name or "?", where types.small_label draws it
                scene.frame_set(_k)
                _p = world_to_camera_view(scene, cam, _sh.pin_obj.matrix_world @ _sh.pin_co)
                _px, _py = _p.x * 1080, (1 - _p.y) * 1920
                _hq = _mark.get("hook_q")
                if _first is None:
                    _first = (_px, _py)
                _p0 = _first if _hq and _hq.get("hold") else (_px, _py)
                _w, _ink = _mark["w"], _mark["ink"]
                if _mark["big"]:
                    _x = _px + 40 if not _hq else _p0[0] + _hq["offset"][0] - _w / 2
                    _x = min(max(_x, 120), 960 - _w)
                    _y = min(max(_py if not _hq else _p0[1] + _hq["offset"][1], 300), 1200)
                else:
                    _x, _y = _px + 40, _py - 4
                _list.append(("hook mark", [_x + _ink[0], _y + _ink[1], _x + _ink[2], _y + _ink[3]]))
            if _org is not None and _org.o.get("notes"):
                for _n in _org.notes_at(poses[_show][_k]):
                    _dim = _B.get("notes", {}).get(_n["text"])
                    if _dim and _n["age"] >= 0.2 and _n["left"] >= 0.25 and not _n.get("style"):
                        _x, _y = _n["place"]
                        _list.append((_n["text"], [_x - _dim[0] / 2, _y - _dim[1] / 2, _x + _dim[0] / 2, _y + _dim[1] / 2]))
            if not _list:
                continue
            scene.frame_set(_k)
            _dg = bpy.context.evaluated_depsgraph_get()
            _origin = cam.matrix_world.translation.copy()
            _vf = cam.data.view_frame(scene=scene)
            _fx0, _fx1 = min(v.x for v in _vf), max(v.x for v in _vf)
            _fy0, _fy1 = min(v.y for v in _vf), max(v.y for v in _vf)
            for _text, _bx in _list:
                _on = []
                for _u in [0.02 + 0.96 * j / 17 for j in range(18)]:  # (a 9 x 4 grid missed a fingertip under "4/4 OK")
                    for _v in (0.05, 0.23, 0.41, 0.59, 0.77, 0.95):
                        _sx, _sy = _bx[0] + (_bx[2] - _bx[0]) * _u, _bx[1] + (_bx[3] - _bx[1]) * _v
                        _q = Vector((_fx0 + (_fx1 - _fx0) * _sx / 1080, _fy1 - (_fy1 - _fy0) * _sy / 1920, _vf[0].z))
                        _h = _cast(_dg, _origin, cam.matrix_world @ _q, _ghost)
                        if _h is not None and (_h in _subj_o or (_text == "hook mark" and _h in _by_obj) or (_B.get("labels_any") and _text in (_tag, "hook title", "hook subtitle", "step caption", "logo")
                                                                 and _h in _by_obj)):
                            _on.append(_by_obj.get(_h, _h.name))  # ("tags_off_model": a step tag or the hook title on
                            # any of the model fails)
                if len(_on) >= 2:
                    _boxes.append({"frame": _k, "show": _show, "box": _text, "points": len(_on), "on": sorted(set(_on))})
(out / "boxes.json").write_text(_json.dumps(_boxes))
(out / "pointer_check.json").write_text(_json.dumps(_res))
(out / "anchors.json").write_text(_json.dumps(anchors))
raise SystemExit(0)
'''


def words(text: str) -> set[str]:
    """The note's words that can name a muscle ("RHOMBOIDS" -> rhomboid, "LEVATOR\nSCAPULAE" -> levator, scapulae)."""
    out = set()
    for w in re.findall(r"[a-z]+", text.lower()):
        if len(w) > 4 and w not in ("shown", "fibers", "right", "upper", "lower", "middle"):
            out.add(w[:-1] if w.endswith("s") and not w.endswith("us") else w)
    return out


ALIAS = {"scm": ["sternocleidomastoid"], "hamstrings": ["biceps femoris", "semitendinosus", "semimembranosus"],
         "quadriceps": ["rectus femoris", "vastus"], "erector": ["longissimus", "iliocostalis", "spinalis"]}  # group names and abbreviations a note may use


# Dec 26 (176 review: the FLEXOR DIGITORUM SUPERFICIALIS dot sat on its tendon's edge, half over the wrist bone
# behind it, and passed: the bone behind doesn't count against the ring): WARN when more than this share of the dot's
# area (16 rays, 6 and 12 px out) is off the named muscle, even with the centre on it. --suggest only proposes spots
# whose 12 px ring is at least 6/8 on the muscle.
EDGE_WARN = 0.35


def hit_ok(note: str, want: str | None, hit: str | None) -> bool:
    """The hit is the pinned part, or a part whose name carries one of the note's words (stems of 6 letters, so
    SCALENES matches "Scalenus medius"; SCM is the sternocleidomastoid). Bones never pass by name."""
    if hit is None:
        return False
    if hit == want:
        return True
    h = hit.lower()
    stems = {w[:6] for w in words(note)} | {a for w in re.findall(r"[a-z]+", note.lower()) for a in ALIAS.get(w, [])}
    return any(st in h for st in stems) and "bone" not in h


def note_box(n: dict, d: ImageDraw.ImageDraw) -> tuple[float, float, float, float]:
    if n.get("style") == "tag":  # (fmt-types-178's count: a number beside its pin, a big total)
        return T.tag_box(n, d)
    if n.get("style") == "count":
        return T.count_box(n, d)
    rows = n["text"].split("\n")
    w = max(d.textlength(r, font=T.BOLD(40 if i == 0 else 34)) for i, r in enumerate(rows)) + 44
    h = 52 + 44 * (len(rows) - 1) + 26
    x, y = n["place"]
    return x - w / 2, y - h / 2, x + w / 2, y + h / 2


def crosses(a, b, box, pad: float = 2.0) -> bool:
    """Whether segment a-b passes through the rectangle (x0, y0, x1, y1) (Liang-Barsky)."""
    x0, y0, x1, y1 = box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad
    dx, dy = b[0] - a[0], b[1] - a[1]
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, a[0] - x0), (dx, x1 - a[0]), (-dy, a[1] - y0), (dy, y1 - a[1])):
        if abs(p) < 1e-9:
            if q < 0:
                return False
            continue
        r = q / p
        if p < 0:
            t0 = max(t0, r)
        else:
            t1 = min(t1, r)
        if t0 > t1:
            return False
    return t1 - t0 > 0.02


def segs_cross(a0, a1, b0, b1) -> bool:
    """Whether two leader lines cross (properly: touching at an end does not count)."""
    def side(p, q, r):
        return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
    d1, d2, d3, d4 = side(b0, b1, a0), side(b0, b1, a1), side(a0, a1, b0), side(a0, a1, b1)
    return (d1 > 0) != (d2 > 0) and (d3 > 0) != (d4 > 0) and 0 not in (d1, d2, d3, d4)


def layout_checks(q: dict, anchors: dict) -> list[dict]:
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    places = {t["name"]: t.get("label_place") for t in q["types"]}
    labels = {t["name"]: t["label"] for t in q["types"]}
    out, seen = [], set()
    def on_mark(bx):
        return not (bx[2] < WATERMARK[0] or bx[0] > WATERMARK[2] or bx[3] < WATERMARK[1] or bx[1] > WATERMARK[3])

    for k, a in sorted(anchors.items(), key=lambda kv: int(kv[0])):
        if a.get("label") in places and not a.get("small") and places[a["label"]]:
            # the step's yellow label and its leader stay off the ANATOMY ACE mark in EVERY frame of its step, notes
            # or none (Dec 26 review of 178: "3/4 L1-L5" sat on the mark in a step with no notes)
            (elx, ely), side = places[a["label"]]
            w = d.textlength(labels[a["label"]], font=T.LABEL(74))
            lb = (elx + 6, ely - 78, elx + 6 + w, ely - 6) if side > 0 else (elx - 6 - w, ely - 78, elx - 6, ely - 6)
            key = (a["label"], "label", "watermark")
            if key not in seen and (on_mark(lb) or crosses(tuple(a["xy"]), (elx, ely), WATERMARK)):
                seen.add(key)
                out.append({"frame": int(k), "show": a["label"], "line": labels[a["label"]], "crosses": "the ANATOMY ACE mark"})
        ns = [n for n in (a.get("notes") or []) if n.get("age", 1) >= 0.2 and n.get("left", 1) >= 0.25]
        if not ns or a.get("small") or a.get("label") not in places or len(ns) < len(a.get("notes") or []):
            continue  # (only frames with every label fully shown: none fading in, or out during the whip)
        boxes = [note_box(n, d) for n in ns]
        for i, (n, bx) in enumerate(zip(ns, boxes)):  # count tags and totals: no box on another (fmt-types-178)
            for m, by in list(zip(ns, boxes))[i + 1:]:
                if not (n.get("style") or m.get("style")):
                    continue  # (two boxed notes: their leaders are checked below, as before)
                if not (bx[2] < by[0] or bx[0] > by[2] or bx[3] < by[1] or bx[1] > by[3]):
                    key = (a["label"], n["text"], m["text"])
                    if key not in seen:
                        seen.add(key)
                        out.append({"frame": int(k), "show": a["label"], "line": n["text"], "crosses": m["text"]})
        lines = []
        for n, bx in zip(ns, boxes):
            if n.get("style") == "tag" and "column" in n:  # a column tag's hairline must not cross a label either
                near = bx[2] + 6 if n["offset"][0] < 0 else bx[0] - 6
                lines.append((n["text"], (near, (bx[1] + bx[3]) / 2), tuple(n["xy"][0])))
            if n.get("style"):  # a tag or a total draws no leader and no dot
                continue
            for px, py in n.get("xy", []):
                ex, ey = min(max(px, bx[0]), bx[2]), min(max(py, bx[1]), bx[3])
                lines.append((n["text"], (ex, ey), (px, py)))
        for n, bx in zip(ns, boxes):  # a box must not sit on its own dot (Dec 25 review: DIGASTRIC hid its dot)
            for px, py in ([] if n.get("style") else n.get("xy", [])):
                if bx[0] - 14 <= px <= bx[2] + 14 and bx[1] - 14 <= py <= bx[3] + 14:
                    key = (a["label"], n["text"], "own dot")
                    if key not in seen:
                        seen.add(key)
                        out.append({"frame": int(k), "show": a["label"], "line": n["text"], "crosses": "its own dot"})
        for n, bx in zip(ns, boxes):  # nothing over the ANATOMY ACE mark (its hairline and name, top left)
            if on_mark(bx):
                key = (a["label"], n["text"], "watermark")
                if key not in seen:
                    seen.add(key)
                    out.append({"frame": int(k), "show": a["label"], "line": n["text"], "crosses": "the ANATOMY ACE mark"})
        place = places[a["label"]]
        lab = None
        if place:
            (elx, ely), side = place
            w = d.textlength(labels[a["label"]], font=T.LABEL(74))
            lab = (elx + 6, ely - 78, elx + 6 + w, ely - 6) if side > 0 else (elx - 6 - w, ely - 78, elx - 6, ely - 6)
            lines.append(("(movement label)", tuple(a["xy"]), (elx, ely)))
        for n, bx in zip(ns, boxes):  # a count tag or total under the step's yellow label (fmt-types-178)
            if lab and n.get("style") and not (bx[2] < lab[0] or bx[0] > lab[2] or bx[3] < lab[1] or bx[1] > lab[3]):
                key = (a["label"], n["text"], "label")
                if key not in seen:
                    seen.add(key)
                    out.append({"frame": int(k), "show": a["label"], "line": n["text"], "crosses": labels[a["label"]]})
        leaders = [(n["text"], (min(max(px, bx[0]), bx[2]), min(max(py, bx[1]), bx[3])), (px, py))
                   for n, bx in zip(ns, boxes) if not n.get("style") for px, py in n.get("xy", [])]
        for i, (who, p0, p1) in enumerate(leaders):  # two notes' leaders must not cross (Dec 27 review of 179:
            for other, q0, q1 in leaders[i + 1:]:     # RADIUS pointed left from the right, ULNA right from the left)
                key = (a["label"], who, other, "leader")
                if other != who and key not in seen and segs_cross(p0, p1, q0, q1):
                    seen.add(key)
                    out.append({"frame": int(k), "show": a["label"], "line": who, "crosses": f"{other}'s line"})
        for who, p0, p1 in lines:
            for n, bx in zip(ns, boxes):
                if n["text"] == who:
                    continue
                key = (a["label"], who, n["text"])
                if crosses(p0, p1, bx) and key not in seen:
                    seen.add(key)
                    out.append({"frame": int(k), "show": a["label"], "line": who, "crosses": n["text"]})
            if lab and who != "(movement label)" and crosses(p0, p1, lab):
                key = (a["label"], who, "label")
                if key not in seen:
                    seen.add(key)
                    out.append({"frame": int(k), "show": a["label"], "line": who, "crosses": labels[a["label"]]})
    return out


def zone_checks(q: dict) -> list[dict]:
    """A note that names PART of a muscle ("BACK FIBERS") carries "zone": {"axis", "min", "max"}: its pin's "at" must
    lie in that slice of the part's box (Dec 25 review of 175: a BACK FIBERS dot sat two thirds toward the front)."""
    out = []
    for t in q["types"]:
        for n in (t["show"].get("organ") or {}).get("notes", []):
            z = n.get("zone")
            if not z:
                continue
            for p in n.get("pins", []):
                v = (p.get("at") or [None] * 3)[z["axis"]]
                if v is None or not (z.get("min", 0) <= v <= z.get("max", 1)):
                    out.append({"show": t["name"], "note": n["text"], "at": p.get("at"), "zone": z})
    return out


def hook_marks(q: dict) -> dict:
    """The hook's small names or "?" (types.small_label) by show: text, width, ink box and "hook_q", for the boxes
    check's "hook mark" (any mesh under one fails). None when the item has "hook_marks": false."""
    if q.get("hook_marks") is False:
        return {}
    labels = {t["name"]: t["label"] for t in q["types"]} | {n: h["label"] for n, h in q.get("hook_shows", {}).items()}
    shows = {t["name"]: t["show"] for t in q["types"]} | {n: h["show"] for n, h in q.get("hook_shows", {}).items()}
    out = {}
    for n in dict.fromkeys(q.get("flash") or []):
        text = "?" if n in q.get("flash_mystery", []) else labels.get(n, "")
        if text:
            out[n] = {**T.small_label_box(text, q.get("scene") in T.PARTS_LIKE), "text": text,
                      "hook_q": shows.get(n, {}).get("hook_q")}
    return out


TITLE_GAP = 8  # px clear under the hook title's last line (the 183 review, Dec 28: a shoulder touched "IN PLACE";
# the box ended at the letters' foot)


def box_spec(q: dict, segs: list[dict], cues: list[dict] | None = None, lines: list | None = None) -> dict:
    """The boxes the "boxes" check casts over (1080 x 1920 units): the hook title while it shows, each step's yellow
    label where its "label_place" fixes it (from when it has typed in to the whip out; a label placed per render
    can't be known here; with its sign "icon" after it), the hook's sign icons ("hook_icons") and each note's box
    ({text: [w, h]}, the size the note test measures). With "tags_off_model": the hook subtitle's box and, given the
    narration's cues and lines, every step caption's box while it shows ("captions")."""
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    out: dict = {"labels": {}, "notes": {}, "labels_any": bool(q.get("tags_off_model"))}
    if q.get("hook_title"):
        for size in range(int(round(104 * q.get("hook_title_scale", 1.0))), 40, -2):
            f = T.font("Montserrat.ttf", size, 900)
            rows = T.wrap(d, q["hook_title"], f, 840)
            if len(rows) <= q.get("hook_title_rows", 3) and max(d.textlength(r, font=f) for r in rows) <= 840:
                break
        w = max(d.textlength(r, font=f) for r in rows)
        out["title"] = [540 - w / 2 - 7, 318 - 7, 540 + w / 2 + 7,
                        318 + (len(rows) - 1) * size * 1.08 + size * 0.95 + TITLE_GAP]
        out["title_frames"] = [0, int(T.hook_end(segs) * T.FPS)]
    if q.get("hook_icons"):  # the hook's sign icons, each while it shows
        end = T.hook_end(segs) if q.get("intro_on_hook") else next(g["end"] for g in segs if g["kind"] == "flash")
        out["icons"] = []
        for i, (at, name, _xy) in enumerate(q["hook_icons"]):
            until = q["hook_icons"][i + 1][0] if i + 1 < len(q["hook_icons"]) else end
            if name is None:
                continue
            box = T.hook_icon_at(q, at, end)[1]
            out["icons"].append({"text": f"hook icon {name}", "box": box, "frames": [int(at * T.FPS), int(until * T.FPS)]})
    if q.get("tags_off_model") and q.get("hook"):  # (182 review: the humerus ran down into the hook's subtitle) the
        y = q.get("hook_caption_y") or q.get("caption_y", T.CAPTION_Y)  # hook subtitle's text box, plus CAP_MARGIN
        b = caption_box(T.shown(q["hook"]), y, bool(q.get("caption_phrases")))
        out["captions"] = [{"text": "hook subtitle", "frames": [0, int(T.hook_end(segs) * T.FPS)],
                            "box": [b[0] - CAP_MARGIN, b[1] - CAP_MARGIN, b[2] + CAP_MARGIN, b[3] + CAP_MARGIN]}]
        hook_cues = [c for c in (cues or []) if lines and c["at"] < T.hook_end(segs)] if q.get("hook_lines") else []
        if hook_cues:  # (fmt-types-194) a "hook_lines" hook shows one phrase at a time, as types.build draws it: each
            out["captions"] = []  # phrase's own box while it shows, not the whole hook's (a box two rows too tall)
            for c in hook_cues:
                b = caption_box(c["text"], y, bool(q.get("caption_phrases")))
                out["captions"].append({"text": "hook subtitle", "frames": [int(x * T.FPS) for x in T.cue_window(c, lines)],
                                        "box": [b[0] - CAP_MARGIN, b[1] - CAP_MARGIN, b[2] + CAP_MARGIN, b[3] + CAP_MARGIN]})
        for c in (cues or []) if lines else []:  # every step caption too, while it shows (as types.build draws it)
            sg = next((g for g in segs if g["start"] <= c["at"] < g["end"]), None)
            if not sg or sg["kind"] != "type":
                continue
            b = caption_box(c["text"], q.get("caption_y", T.CAPTION_Y), bool(q.get("caption_phrases")))
            out["captions"].append({"text": "step caption", "frames": [int(x * T.FPS) for x in T.cue_window(c, lines)],
                                    "box": [b[0] - CAP_MARGIN, b[1] - CAP_MARGIN, b[2] + CAP_MARGIN, b[3] + CAP_MARGIN]})
        if q.get("quick_cuts"):  # (the 182 review: lifted ~70 px, the top of the neck sat on the ANATOMY ACE mark for
            for g in segs:       # the whole step) the mark's box, its margin included, over every step
                if g["kind"] == "type":
                    out["captions"].append({"text": "logo", "frames": [int(round(g["start"] * T.FPS)),
                                                                       int(round(g["end"] * T.FPS))], "box": list(WATERMARK)})
    if q.get("hook_marks") is not False:  # the hook's small names or "?", each placed in Blender at its pin as
        out["marks"] = hook_marks(q)     # build() places it (the 182 review: a "?" sat on the chin and on the blade)
    for t in q["types"]:
        if t.get("label_place"):
            (ex, ey), side = t["label_place"]
            w = max(d.textlength(x, font=T.LABEL(74)) for x in (t["label"], t.get("label2") or "")) + 34  # (a pair's
            # second name, "LATERAL FLEXION", can be the wider)
            sg = next(g for g in segs if g["kind"] == "type" and g["name"] == t["name"])
            box = [ex if side > 0 else ex - w, ey - 80, ex + w if side > 0 else ex, ey + 12]
            ib = T.step_icon_box(t)  # its sign icon, after the rule (fmt-types-181)
            if ib:
                box = [min(box[0], ib[0]), min(box[1], ib[1]), max(box[2], ib[2]), max(box[3], ib[3])]
            out["labels"][t["name"]] = {"text": t["label"], "box": box,
                                        "frames": [int((sg["start"] + 1.05) * T.FPS), int((sg["end"] - 0.3) * T.FPS)]}
        for n in (t["show"].get("organ") or {}).get("notes", []):
            if not n.get("style"):
                rows = n["text"].split("\n")
                out["notes"][n["text"]] = [max(d.textlength(r, font=T.BOLD(40 if i == 0 else 34)) for i, r in enumerate(rows)) + 44,
                                           52 + 44 * (len(rows) - 1) + 26]
    return out


def caption_box(text: str, y: float, phrases: bool = False) -> tuple[float, float, float, float]:
    """The subtitle's text box (1080 x 1920, outline included), as types.caption() draws it centred on y."""
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    f = T.CAPTION(52)
    rows = T.caption_rows_of(d, text, f, T.CAPTION_W, phrases)
    y0 = int(y) - 62 * len(rows) // 2
    bs = [d.textbbox((540, y0 + i * 62), r, font=f, anchor="mt", stroke_width=4) for i, r in enumerate(rows)]
    return min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)


def caption_dot_checks(q: dict, anchors: dict, segs: list[dict], cues: list[dict], lines: list) -> list[dict]:
    """Every label's and note's dot, and the last CAP_LEAD px of its leader, stays off the subtitle on screen with it
    (the 181 check at 0:44: the subtitle covered the FLEXOR POLLICIS LONGUS dot, so its line seemed to run behind)."""
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    places = {t["name"]: t.get("label_place") for t in q["types"]}
    labels = {t["name"]: t["label"] for t in q["types"]}
    out, seen, boxes = [], set(), {}
    for k, a in sorted(anchors.items(), key=lambda kv: int(kv[0])):
        t = int(k) / T.FPS
        cue = next((c for c in reversed(cues) if T.cue_window(c, lines)[0] <= t < T.cue_window(c, lines)[1]), None)
        sg = next((x for x in segs if x["start"] <= t < x["end"]), None)
        if not cue or not sg or sg["kind"] == "grid" or a.get("small"):
            continue
        y = (q.get("hook_caption_y") if sg["kind"] == "flash" or sg.get("hook") else None) or q.get("caption_y", T.CAPTION_Y)
        key = (cue["text"], y)
        if key not in boxes:
            boxes[key] = caption_box(cue["text"], y, bool(q.get("caption_phrases")))
        b = boxes[key]
        b = (b[0] - CAP_MARGIN, b[1] - CAP_MARGIN, b[2] + CAP_MARGIN, b[3] + CAP_MARGIN)
        ends = []  # (who, dot, the leader's other end)
        if a.get("xy") and places.get(a.get("label")) and not q.get("no_leaders"):  # (no leader, no dot drawn)
            ends.append((labels[a["label"]], tuple(a["xy"]), tuple(places[a["label"]][0])))
        for n in a.get("notes") or []:
            if n.get("style") or n.get("age", 1) < 0.2:
                continue
            nb = note_box(n, d)
            for px, py in n.get("xy", []):
                ends.append((n["text"], (px, py), (min(max(px, nb[0]), nb[2]), min(max(py, nb[1]), nb[3]))))
        for who, (px, py), (ex, ey) in ends:
            ln = max(1e-6, ((ex - px) ** 2 + (ey - py) ** 2) ** 0.5)
            pts = [(px + (ex - px) * min(1.0, s_ / ln), py + (ey - py) * min(1.0, s_ / ln)) for s_ in range(0, CAP_LEAD + 1, 4)]
            if any(b[0] <= x <= b[2] and b[1] <= yy <= b[3] for x, yy in pts):
                kk = (a.get("label"), who)
                if kk not in seen:
                    seen.add(kk)
                    out.append({"frame": int(k), "show": a.get("label"), "who": who, "at": [round(px), round(py)],
                                "caption": cue["text"]})
    return out


def check(q: dict, suggest: bool = False) -> tuple[list[dict], list[dict]]:
    work = Path(tempfile.mkdtemp(prefix="pointers-"))
    lines = T.speak(q["script"], work / "voice", speed=T.line_speeds(q))
    segs, cues, length = T.plan(q, lines)
    script, spec = T.scene_for(q, segs, int(round(length * T.FPS)), work / "frames", 1080, 1920, 1, cues, lines)
    text = script.read_text()
    cut = '(out / "anchors.json").write_text(json.dumps(anchors))'
    assert cut in text, "render/types_scene.py no longer writes anchors.json where pointer_check expects"
    patched = work / "types_scene_check.py"
    patched.write_text(text.split(cut)[0] + CHECK)
    spec["suggest"] = suggest
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    spec["tag_w"] = {n["text"]: d.textlength(n["text"], font=T.BOLD(T.TAG_SIZE)) for t in q["types"]
                     for n in (t["show"].get("organ") or {}).get("notes", []) if n.get("style") == "tag"}
    spec["tag_h"] = T.TAG_SIZE * 1.1
    spec["overlap"] = OVERLAP[0]
    spec["whole"] = WHOLE[0]
    spec["boxes"] = box_spec(q, segs, cues, lines)
    if PAD[0]:
        g = lambda b: [b[0] - PAD[0], b[1] - PAD[0], b[2] + PAD[0], b[3] + PAD[0]]  # noqa: E731
        bx = spec["boxes"]
        bx["title"] = g(bx["title"]) if bx.get("title") else bx.get("title")
        for v in [*bx["labels"].values(), *bx.get("icons", [])]:
            v["box"] = g(v["box"])
        bx["notes"] = {k: [w + 2 * PAD[0], h + 2 * PAD[0]] for k, (w, h) in bx["notes"].items()}
    r = subprocess.run([T.blender(), "-b", "--factory-startup", "-t", "6", "--python", str(patched), "--",
                        json.dumps(spec)], capture_output=True, text=True)
    res = work / "frames" / "pointer_check.json"
    if not res.exists():
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit("Blender failed")
    hits = json.loads(res.read_text())
    for h in hits:  # the centre on the named muscle; of the ring's 8 points at most 2 on another muscle and at most 2 on
        # anything in FRONT of the dot (a thin tendon may spill onto the bone behind it)
        dist = h.get("dist") or [None] * 9
        others = [r for i, r in enumerate(h.get("ring", [])) if r is not None and not hit_ok(h["note"], h["want"], r)
                  and ("muscle" in r.lower() or (dist[i + 1] is not None and dist[0] is not None
                                                 and dist[i + 1] < dist[0] - 2.0))]
        x, y = h.get("xy") or (540, 900)
        h["onscreen"] = SAFE[0] <= x <= SAFE[1] and SAFE[2] <= y <= SAFE[3]
        h["ok"] = hit_ok(h["note"], h["want"], h["hit"]) and len(others) <= 2 and h["onscreen"]
        h["ring_other"] = sorted(set(others))
        area = list(h.get("ring", [])) + list(h.get("inner", []))  # 8 rays 12 px out and 8 rays 6 px out
        off = [r for r in area if not hit_ok(h["note"], h["want"], r)]
        h["edge"] = round(len(off) / len(area), 2) if area else 0.0
        h["edge_warn"] = h["ok"] and h["edge"] > EDGE_WARN
        h["edge_on"] = sorted({r for r in off if r is not None})
        if h.get("style") == "tag":  # a count tag draws no dot: its pin in the frame, its words off every lit bone
            h["onscreen"] = 40 <= x <= 1040 and 40 <= y <= 1240
            h["ok"] = h["onscreen"] and not h["covers"]
            h["edge_warn"], h["ring_other"] = False, []
    t0 = {sg["name"]: sg["start"] for sg in segs if sg["kind"] == "type"}
    for h in hits:
        h["video_s"] = round(h["frame"] / T.FPS, 2)
    crossings = layout_checks(q, json.loads((work / "frames" / "anchors.json").read_text()))
    LAST_CAPDOTS[:] = caption_dot_checks(q, json.loads((work / "frames" / "anchors.json").read_text()), segs, cues, lines)
    for c in crossings:
        c["video_s"] = round(c["frame"] / T.FPS, 2)
    wh = work / "frames" / "whole.json"
    LAST_WHOLE[:] = json.loads(wh.read_text()) if wh.exists() else []
    ov = work / "frames" / "overlap.json"
    LAST_OVERLAP[:] = json.loads(ov.read_text()) if ov.exists() else []
    bx = work / "frames" / "boxes.json"
    LAST_BOXES[:] = json.loads(bx.read_text()) if bx.exists() else []
    sug = work / "frames" / "suggest.json"
    sugg = json.loads(sug.read_text()) if sug.exists() else []
    LAST_SUGGEST[:] = sugg
    (work / "pointer_check.json").write_text(json.dumps({"hits": hits, "crossings": crossings, "suggest": sugg},
                                                        indent=1))
    print(f"{q['id']}: {work / 'pointer_check.json'} (type starts {json.dumps({k: round(v, 1) for k, v in t0.items()})})")
    return hits, crossings


# Step tags already approved on a tag over the model (Dec 28: the step tags were never box-checked before the
# 184 build found the lookup bug; the main tab kept these videos as approved, none re-rendered). Exactly the hits
# reported then, (id, step, tag): each prints KNOWN instead of FAIL; any other hit on these videos still fails, and
# nothing from fmt-types-182 on may be listed (test_pointer_check_known_tags_are_old_and_exact).
KNOWN_TAGS = {
    ("fmt-types-170", "flexion", "1/6 FLEXION"), ("fmt-types-171", "pad", "5/6 PAD PINCH"),
    ("fmt-types-172", "abduction", "1/6 ABDUCTION"), ("fmt-types-172", "adduction", "2/6 ADDUCTION"),
    ("fmt-types-172", "internal", "4/6 INTERNAL"), ("fmt-types-172", "extension", "6/6 EXTENSION"),
    ("fmt-types-173", "extension", "2/5 EXTENSION"), ("fmt-types-173", "opposition", "5/5 OPPOSITION"),
    ("fmt-types-174", "elevation", "1/6 ELEVATION"),
    ("fmt-types-175", "depression", "1/5 DEPRESSION"), ("fmt-types-175", "elevation", "2/5 ELEVATION"),
    ("fmt-types-175", "retrusion", "4/5 RETRUSION"),
    ("fmt-types-176", "abduction", "3/4 ABDUCTION"), ("fmt-types-176", "adduction", "4/4 ADDUCTION"),
    ("fmt-types-177", "start", "1/4 FIRST 15°"), ("fmt-types-177", "deltoid", "2/4 TO 90°"),
    ("fmt-types-177", "blade", "3/4 BLADE TURNS"), ("fmt-types-177", "overhead", "4/4 OVERHEAD"),
    ("fmt-types-178", "neck", "1/4 C1-C7"), ("fmt-types-178", "chest", "2/4 T1-T12"),
    ("fmt-types-178", "low", "3/4 L1-L5"), ("fmt-types-178", "base", "4/4 BASE OF SPINE"),
    ("fmt-types-179", "fingers", "3/4 PHALANGES"), ("fmt-types-179", "forearm", "4/4 FOREARM"),
    ("fmt-types-181", "paper", "2/4 PAPER"),
}


def box_lines(qid: str, boxes: list[dict]) -> tuple[list[str], int]:
    """The boxes rule's report: one line per box and show (its first frame on the subject, and how many sampled
    frames it covered), FAIL unless it is a KNOWN_TAGS hit; and how many failed."""
    out, bad, seen = [], 0, set()
    for b in boxes:
        key = (b["show"], b["box"])
        if key in seen:
            continue
        seen.add(key)
        known = (qid, b["show"], b["box"]) in KNOWN_TAGS
        bad += not known
        n = sum((x["show"], x["box"]) == key for x in boxes)
        out.append(f"{'KNOWN' if known else 'FAIL'} {qid} {b['frame'] / T.FPS:6.2f}s {b['show']:12s} "
                   f"{b['box'].replace(chr(10), ' ')} sits on the part being shown: {b['points']} of 108 grid points on "
                   f"{b['on']} (in {n} sampled frames)" + (" (approved before the tag check, Dec 28)" if known else ""))
    return out, bad


def main(args: list[str]) -> int:
    suggest = "--suggest" in args
    OVERLAP[0] = "--overlap" in args
    WHOLE[0] = "--whole" in args
    PAD[0] = next((int(a.split("=")[1]) for a in args if a.startswith("--pad=")), 0)
    ids = [a for a in args if not a.startswith("--")]
    bad = 0
    for qid in ids:
        q = next(x for x in T.items() if x["id"] == qid)
        hits, crossings = check(q, suggest)
        for h in hits:
            mark = "ok  " if h["ok"] else "FAIL"
            bad += not h["ok"]
            print(f"{mark} {qid} {h['video_s']:6.2f}s {h['show']:12s} {h['note'].replace(chr(10), ' '):34s} "
                  f"pin on {h['want']} -> first hit {h['hit']}" + (f"; ring also on {h['ring_other']}" if h["ring_other"] else "")
                  + ("" if h["onscreen"] else f"; OFF SCREEN at {[round(v) for v in h['xy']]}")
                  + (f"; its tag covers {h['covers']}" if h.get("covers") else ""))
            if h.get("edge_warn"):
                print(f"WARN {qid} {h['video_s']:6.2f}s {h['show']:12s} {h['note'].replace(chr(10), ' '):34s} "
                      f"dot on the EDGE: {round(h['edge'] * 100)}% of its area off {h['want']} (on {h['edge_on']})")
        for c in crossings:
            bad += 1
            print(f"FAIL {qid} {c['video_s']:6.2f}s {c['show']:12s} line of {c['line'].replace(chr(10), ' ')} crosses "
                  f"{c['crosses'].replace(chr(10), ' ')}")
        for z in zone_checks(q):
            bad += 1
            print(f"FAIL {qid}        {z['show']:12s} {z['note'].replace(chr(10), ' ')}: dot at {z['at']} is outside the part "
                  f"it names {z['zone']}")
        if not crossings:
            print(f"ok   {qid} no pointer line crosses another label")
        brief = {}  # a step may pass over the mark for up to LOGO_S (the box check samples every 6th frame)
        for b in LAST_BOXES:
            if b["box"] == "logo":
                brief.setdefault(b["show"], []).append(b)
        for show, bs in brief.items():
            if len(bs) * 6 / T.FPS <= LOGO_S:
                LAST_BOXES[:] = [b for b in LAST_BOXES if (b["show"], b["box"]) != (show, "logo")]
                print(f"ok   {qid} {bs[0]['frame'] / T.FPS:6.2f}s {show:12s} passes the ANATOMY ACE mark for "
                      f"{len(bs)} sampled frame(s), under {LOGO_S} s")
        out_b, bad_b = box_lines(qid, LAST_BOXES)
        bad += bad_b
        for line in out_b:
            print(line)
        if not LAST_BOXES:
            print(f"ok   {qid} no title or label sits on the part being shown")
        for c in LAST_CAPDOTS:
            bad += 1
            print(f"FAIL {qid} {c['frame'] / T.FPS:6.2f}s {str(c['show']):12s} {c['who'].replace(chr(10), ' ')}'s dot (or its "
                  f"leader's end) at {c['at']} sits in the subtitle \"{c['caption']}\"")
        if not LAST_CAPDOTS:
            print(f"ok   {qid} every dot and leader end stays off the subtitles")
        if OVERLAP[0]:
            seen = set()
            for o in LAST_OVERLAP:
                key = (o["show"], o["bone"], o["in_front"])
                bad += key not in seen
                if key not in seen:
                    print(f"FAIL {qid} {o['frame'] / T.FPS:6.2f}s {o['show']:12s} poke-through: {o['in_front']} runs into "
                          f"{o['bone']} ({o['share']:.0%} more of its points inside the bone than at the shot's start)")
                seen.add(key)
            if not LAST_OVERLAP:
                print(f"ok   {qid} no poke-through")
        if WHOLE[0]:
            for o in LAST_WHOLE:
                bad += 1
                if o.get("behind"):
                    print(f"LOOK {qid} {o['frame'] / T.FPS:6.2f}s {o['show']:12s} {o['muscle']} passes BEHIND a bone it must stay "
                          f"in front of ({o['hidden_cells']} more grid cells hidden than at the shot's start)")
                    continue
                print(f"LOOK {qid} {o['frame'] / T.FPS:6.2f}s {o['show']:12s} {o['muscle']} shows in {len(o['pieces'])} pieces "
                      f"{o['pieces']} with {o['hidden_cells']} grid cells of it hidden behind bone")
            if not LAST_WHOLE:
                print(f"ok   {qid} every lit muscle stays one visible piece")
        if suggest:
            for sg in LAST_SUGGEST:
                print(f"suggest {qid} {sg['show']:12s} {sg['note'].replace(chr(10), ' '):34s} {sg['part']} at {sg['at']} "
                      f"({sg.get('good', 0)} spots pass)")
    print("pass" if not bad else f"{bad} failed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
