"""The CPR video's shots (fmt-types-169 v2): who stands, kneels or lies where in each storyboard step.

    ~/.venvs/explain/bin/python -m anatomy.cpr_shots preview DIR [SHOT ...]   quick looks, no Blender
    ~/.venvs/explain/bin/python -m anatomy.cpr_shots export [SHOT ...]        posed vertices for render/cpr_scene.py
"""

from __future__ import annotations

import math
from functools import lru_cache

import numpy as np
import scipy.sparse as sp
from scipy.optimize import least_squares

from .cpr_pose import OUT, X, Y, Z, Person, rest, ring, normals, relax, rot, store, turn, unit, part

LIE = np.stack([-Y, -Z, X], 1)          # standing -> on his back, head at +x, his left side to -y
DEPTH = 0.055                           # a push: 5.5 cm (AHA: at least 2 inches = 5.1 cm, no more than 2.4 = 6 cm)
RATE = 110                              # pushes a minute


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


# --- the patient -----------------------------------------------------------------------------------------------------
class Patient(Person):
    """The man on the floor. All shape changes (the push, the open shirt, his back flattening on the floor) happen here."""

    def __init__(self, shirt="closed"):
        super().__init__("patient")
        self.shirt = shirt
        self.spread = 1.0               # how far the open shirt is folded back (the AED pads need more room)
        self.push = 0.0
        full = store()["patient.bodyfull|co"].astype(float)
        nip = self.tail[self.ix["breast.L"]]
        mid = full[(np.abs(full[:, 0]) < 0.012) & (full[:, 1] < 0) & (np.abs(full[:, 2] - (nip[2] + 0.008)) < 0.02)]
        self.spot = np.array([0, mid[:, 1].min(), nip[2] + 0.008])   # skin over the lower half of the breastbone, at rest

    def press(self, co, inner=False):
        """The chest under a push, in rest coordinates (his front is -y): deepest at the breastbone's lower half,
        fading over the ribs and to nothing at the spine."""
        if self.push <= 0:
            return co
        d = co - self.spot
        up = np.where(d[:, 2] > 0, d[:, 2] / 0.17, d[:, 2] / 0.12)          # the breastbone hinges at its top
        across = d[:, 0] / 0.13
        w = np.exp(-0.5 * (np.abs(up) ** 2.4 + np.abs(across) ** 2.4))
        depth = np.clip((0.085 - co[:, 1]) / (0.085 - self.spot[1]), 0, 1)   # 1 at the front skin, 0 at the spine
        out = co.copy()
        out[:, 1] += self.push * DEPTH * w * smooth(depth * 1.15)
        return out

    def open_shirt(self, co):
        """The shirt unbuttoned and folded back: the front panels slide round his sides, bunching into folds."""
        import numpy as np
        out = co.copy()
        z0, z2 = 1.075, self.h("neck01")[2] + 0.02
        sel = (np.abs(co[:, 0]) < 0.26) & (co[:, 2] > 1.0) & (co[:, 2] < z2 + 0.05)
        c = np.array([0, 0.0])
        x, y, z = co[:, 0], co[:, 1], co[:, 2]
        ang = np.arctan2(x, -(y - 0.0))                      # 0 at the breastbone, +-90 deg at his sides
        a = np.abs(ang)
        gap = smooth((z - z0) / 0.15) ** 0.7 * (1.0 - 0.45 * smooth((z - 1.36) / 0.12))      # how far it opens, by height
        lo = math.radians(66 * self.spread) * gap
        hi = math.radians(118 + 40 * (self.spread - 1))
        t = np.clip(a / hi, 0, 1)
        a2 = np.where(a < hi, lo + (hi - lo) * t ** 0.9, a)
        arm = smooth((np.abs(x) - 0.165) / 0.05)            # leave the sleeves alone
        a2 = a2 * (1 - arm) + a * arm
        r = np.hypot(x, y)
        body = self._girth()
        side = np.where(x >= 0, 1.0, -1.0)
        r2 = body(side * a2, z)
        squeeze = np.clip(1 - (hi - lo) / hi, 0, 1)
        fold = 0.008 + 0.012 * squeeze * (0.5 + 0.5 * np.sin(a * 26 + z * 9 + 1.3 * np.sin(z * 31))) * (1 - t * 0.6)
        rr = r2 + fold
        k = (sel & (a < hi) & (gap > 0.001)) * (1 - arm)
        out[:, 0] = x * (1 - k) + k * side * rr * np.sin(a2)
        out[:, 1] = y * (1 - k) - k * rr * np.cos(a2)
        return out

    def _girth(self):
        """His bare torso's radius by angle and height (rest pose), to lay cloth on."""
        if not hasattr(self, "_g"):
            b = store()["patient.bodyfull|co"].astype(float)
            m = (np.abs(b[:, 0]) < 0.2) & (b[:, 2] > 0.95) & (b[:, 2] < 1.6)
            b = b[m]
            from scipy.interpolate import griddata
            A = np.arctan2(b[:, 0], -b[:, 1])
            R = np.hypot(b[:, 0], b[:, 1])
            ga, gz = np.meshgrid(np.linspace(-2.6, 2.6, 80), np.linspace(0.97, 1.56, 50), indexing="ij")
            g = griddata(np.c_[A, b[:, 2] * 2], R, (ga, gz * 2), method="linear")
            n = griddata(np.c_[A, b[:, 2] * 2], R, (ga, gz * 2), method="nearest")
            g = np.where(np.isnan(g), n, g)
            from scipy.interpolate import RegularGridInterpolator
            f = RegularGridInterpolator((ga[:, 0], gz[0]), g, bounds_error=False, fill_value=None)
            self._g = lambda a, z: f(np.c_[np.clip(a, -2.6, 2.6), np.clip(z, 0.97, 1.56)])
        return self._g

    def posed(self):
        out = {}
        for k, m in self.meshes.items():
            if k == ("bodyfull" if self.shirt == "closed" else "body"):
                continue
            co = rest(m)
            if k == "suit" and self.shirt == "open":
                co = self.open_shirt(co)
            if k in ("suit", "body", "bodyfull"):
                co = self.press(co)
            v = self.skin(m, co, smooth=k in ("suit", "body", "bodyfull"))
            low = 0.004 if k.startswith("body") else 0.001
            v[:, 2] = np.where(v[:, 2] < low + 0.01, low + 0.01 * np.exp((v[:, 2] - low - 0.01) / 0.01), v[:, 2])
            out[m] = v
        if self.shirt == "open":
            m = "patient.suit"
            r = store()[f"{m}|co"]
            up = (r[:, 2] > 1.02) & (np.abs(r[:, 0]) < 0.31)
            _, t = ring("patient.bodyfull")
            v = out[m].copy()
            v[up] = lift(v[up], out["patient.bodyfull"], t, 0.004)
            v[up] = lift((0.5 * v + 0.5 * (halves() @ v))[up], out["patient.bodyfull"], t, 0.004)
            v[:, 2] = np.maximum(v[:, 2], 0.001)
            out[m] = v
        return out

    def gap(self, v):
        """The shirt's polygons that bridge the opening (the shirt is one closed shell): not drawn once it's open."""
        s = store()
        r, fc, fv = (s[f"patient.suit|{k}"] for k in ("co", "fc", "fv"))
        st = np.cumsum(fc) - fc
        lo, hi = np.minimum.reduceat(r[fv, 0], st), np.maximum.reduceat(r[fv, 0], st)
        front, z = np.maximum.reduceat(r[fv, 1], st) < 0.0, np.minimum.reduceat(r[fv, 2], st)
        wide = np.zeros(len(fc))
        for k in range(3):
            wide = np.maximum(wide, np.maximum.reduceat(v[fv, k], st) - np.minimum.reduceat(v[fv, k], st))
        old = np.zeros(len(fc))
        for k in range(3):
            old = np.maximum(old, np.maximum.reduceat(r[fv, k], st) - np.minimum.reduceat(r[fv, k], st))
        return front & (z > 1.06) & (lo < 0) & (hi >= 0) & (wide > 1.25 * old)

    def touch(self):
        """Where the skin over the push point is now (world)."""
        co = self.press(self.spot[None])
        G, P = self.fk()
        i = self.ix["spine02"]
        return G[i] @ (co[0] - self.head[i]) + P[i]


@lru_cache(None)
def halves():
    """The shirt's neighbour-average matrix with the two front halves cut apart."""
    A, _ = ring("patient.suit")
    r = store()["patient.suit|co"]
    B = A.tocoo()
    front = (r[B.row, 1] < 0) & (r[B.row, 2] > 1.0) & ((r[B.row, 0] >= 0) != (r[B.col, 0] >= 0))
    B = sp.coo_matrix((np.ones((~front).sum()), (B.row[~front], B.col[~front])), shape=A.shape).tocsr()
    return sp.diags(1 / np.maximum(np.asarray(B.sum(1)).ravel(), 1)) @ B


def lying(shirt="closed", arm="out", head_turn=0):
    p = Patient(shirt)
    p.trunk(LIE, LIE, LIE)
    # head: tip it back until the back of the skull rests on the floor
    b = store()["patient.bodyfull|co"].astype(float)
    base = p.T.copy()
    back = lambda: p.skin("patient.bodyfull", smooth=False)
    v = back()
    torso = (b[:, 2] > 1.0) & (b[:, 2] < 1.45) & (np.abs(b[:, 0]) < 0.15)
    skull = b[:, 2] > 1.56
    p.T = p.T - np.array([0, 0, v[torso, 2].min() - 0.001])
    lo, hi = -5, 35
    for _ in range(14):
        a = (lo + hi) / 2
        H = rot(X, head_turn) @ rot(Y, a) @ LIE              # chin up a little, as a flat floor makes it
        p.trunk(LIE, LIE, H)
        if back()[skull, 2].min() < 0.004:
            hi = a
        else:
            lo = a
    t = p.touch()
    p.T = p.T - np.array([t[0], t[1], 0])
    # legs: relaxed, feet falling outwards
    for s, sy in (("L", -1), ("R", 1)):
        hip = p.at(f"upperleg01.{s}")
        p.leg(s, [hip[0] - 0.858, sy * 0.17, 0.062], ([-0.25, sy * 0.45, 0.86], [-0.9, -sy * 0.2, -0.25]), bend=(0, sy * 0.4, -1))
    # arms on the floor
    far = {"out": ([0.27, 0.46], [0.47, 0.60]), "side": ([-0.09, 0.30], [-0.33, 0.33])}[arm]
    sh = p.at("upperarm01.R")
    p.arm("R", [far[1][0], far[1][1], 0.035], ([0.8, 0.45, 0.02], [0, 0.15, 1]) if arm == "out" else ([-1, 0.1, 0], [0.0, -0.8, 0.6]),
          bend=(0.6, 0.1, 0.25) if arm == "out" else (0, 0, 1))
    p.arm("L", [-0.27, -0.41, 0.035], ([-0.93, -0.3, -0.02], [-0.15, 0.55, 0.8]), bend=(-0.2, 0.3, 1))
    for s in "LR":
        p.fingers(s, {2: (18, 25, 14), 3: (24, 30, 16), 4: (28, 34, 18), 5: (30, 34, 18)}, 3, (12, 6, 12, 14))
    return p


# --- the rescuer's hands on the breastbone -----------------------------------------------------------------------------
def heel(p, s):
    """The heel of the hand (rest coordinates): the palm-side skin 2.5 cm past the wrist, on the little-finger half."""
    b = store()[f"{p.who}.body|co"].astype(float)
    f, n = p.rest_hand(s)
    w = p.h(f"wrist.{s}")
    d = b - w
    along, out = d @ f, d @ n
    across = np.linalg.norm(d - np.outer(along, f) - np.outer(out, n), axis=1)
    m = (along > 0.012) & (along < 0.042) & (across < 0.022)
    i = np.where(m)[0][np.argmax(out[m])]
    return np.array([0, 0, 0.0]) + w + f * 0.026 + n * out[i]


def back_of_hand(p, s, along=0.045):
    b = store()[f"{p.who}.body|co"].astype(float)
    f, n = p.rest_hand(s)
    w = p.h(f"wrist.{s}")
    d = b - w
    al, out = d @ f, d @ n
    across = np.linalg.norm(d - np.outer(al, f) - np.outer(out, n), axis=1)
    m = (np.abs(al - along) < 0.014) & (across < 0.02)
    return w + f * along + n * out[m].min()


def hands_on(p, spot, low="R", gap=0.0, tilt=15, yaw=6, lift=0.0, side=0.0, only=None):
    """Wrist positions and hand turns for two stacked hands, fingers across the chest (towards -y), the lower hand's
    heel on spot. Returns {side: (wrist position, turn)}. p.seat holds the small shifts settle() found."""
    up = "L" if low == "R" else "R"
    seat = getattr(p, "seat", {"low": np.zeros(3), "up": np.zeros(3)})
    sgn = 1 if low == "R" else -1
    f = rot(X, -tilt) @ rot(Z, yaw * sgn) @ -Y              # fingers point away from her, tips raised off the ribs
    n = rot(X, -tilt) @ rot(Z, yaw * sgn) @ -Z
    R = turn(*p.rest_hand(low), f, n)
    w_low = np.asarray(spot) + np.array([side, 0, gap]) + seat["low"] - R @ (heel(p, low) - p.h(f"wrist.{low}"))
    f2 = rot(X, -tilt + 2) @ rot(Z, -yaw * sgn * 0.6) @ -Y
    n2 = rot(X, -tilt + 2) @ rot(Z, -yaw * sgn * 0.6) @ -Z
    R2 = turn(*p.rest_hand(up), f2, n2)
    m_low = w_low + R @ (p.h(f"finger3-1.{low}") - p.h(f"wrist.{low}"))          # knuckle over knuckle, half a finger over
    w_up = m_low + np.array([0.011 * sgn, 0.006, 0.030 + lift]) + seat["up"] - R2 @ (p.h(f"finger3-1.{up}") - p.h(f"wrist.{up}"))
    return {low: (w_low, R), up: (w_up, R2)}


def interlock(p, low="R"):
    up = "L" if low == "R" else "R"
    p.fingers(low, {2: (-6, 4, 2), 3: (-8, 5, 2), 4: (-8, 5, 2), 5: (-6, 5, 2)}, {2: -13, 3: -3, 4: 6, 5: 18}, (6, -16, 2, 2))
    p.fingers(up, {2: (34, 48, 20), 3: (34, 52, 22), 4: (34, 52, 22), 5: (32, 46, 20)}, {2: -11, 3: -2.5, 4: 5, 5: 15}, (10, -4, 10, 10))


def hand_verts(p, s, v, parts=("wrist", "metacarpal")):
    """Which body vertices belong to the palm and back of a hand."""
    m = f"{p.who}.body"
    wi, ww = store()[f"{m}|wi"], store()[f"{m}|ww"]
    ids = [i for n, i in p.ix.items() if n.endswith("." + s) and n.startswith(parts)]
    return np.where((np.isin(wi, ids) * ww).sum(1) > 0.8)[0]


def clearance(upper, lower, r=0.006):
    """The smallest height of points `upper` above the surface points `lower` right under them."""
    from scipy.spatial import cKDTree
    d, i = cKDTree(lower[:, :2]).query(upper[:, :2], k=8, distance_upper_bound=r)
    ok = np.isfinite(d)
    z = np.where(ok, lower[np.where(ok, i, 0), 2], -9).max(1)
    m = ok.any(1)
    return (upper[m, 2] - z[m]).min() if m.any() else 9


def settle(p, patient, solve, low="R", sink=0.005, squash=0.003):
    """Bring the stacked hands into real contact: the lower heel 5 mm into the skin of the chest (it dents under it),
    the upper palm resting on the back of the lower hand."""
    up = "L" if low == "R" else "R"
    p.seat = {"low": np.zeros(3), "up": np.zeros(3)}
    chest = patient.posed()["patient." + ("bodyfull" if patient.shirt == "open" else "suit")]
    for _ in range(3):
        solve()
        v = p.skin(f"{p.who}.body")
        lo, hi = hand_verts(p, low, v), hand_verts(p, up, v)
        top = v[hi]
        g2 = clearance(top, v[lo])
        g1 = clearance(v[lo], chest)
        p.seat["low"][2] -= g1 + sink
        p.seat["up"][2] -= g2 + squash
    solve()
    p.contact = {"heel_gap_mm": round(1000 * clearance(p.skin(f"{p.who}.body")[lo], chest), 1),
                 "stack_gap_mm": round(1000 * clearance(p.skin(f"{p.who}.body")[hi], p.skin(f"{p.who}.body")[lo]), 1)}


def kneel(p, knees_y, spread=0.12, x=0.0, toes=False, shin=None):
    """Both knees on the floor at y = knees_y, shins straight back (+y). Call after trunk()."""
    miss = 0
    for s, sx in (("L", 1), ("R", -1)):
        a, b, c = p.rest_leg(s)
        L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b)
        knee = np.array([x + sx * spread, knees_y, KNEE_Z])
        sh = unit(shin[s] if shin else (sx * 0.06, 1, 0.012 if not toes else 0.10))
        ankle, hip = knee + sh * L2, p.at(f"upperleg01.{s}")
        line = unit(ankle - hip)
        poke = (knee - hip) - np.dot(knee - hip, line) * line
        p.leg(s, ankle, ([sx * 0.06, 1, -0.25], [0, 0.2, 1]) if not toes else ([0, -0.35, -1], [0, 1, -0.3]), bend=-poke)
        G, P = p.fk()
        miss += np.linalg.norm(P[p.ix[f"lowerleg01.{s}"]] - knee)
    return miss


KNEE_Z = 0.062


def pushing(p, spot, knees_y=0.30, x=0.0, low="R", head_at=None, back=0.0, **kw):
    """The CPR posture, solved: knees on the floor, hands stacked on spot, elbows locked, shoulders over the hands."""
    hands = hands_on(p, spot, low=low, **kw)
    La = {s: sum(np.linalg.norm(q) for q in (p.rest_arm(s)[1] - p.rest_arm(s)[0], p.rest_arm(s)[2] - p.rest_arm(s)[1])) for s in "LR"}
    thigh = np.linalg.norm(p.rest_leg("L")[1] - p.rest_leg("L")[0])

    def setup(q):
        lean, bow, hy, hz, sway, cl, cr = q
        Rp = rot(X, lean)
        Rc = rot(X, lean + bow)
        Rh = rot(X, (lean + bow) * 0.62 + 16)
        p.reset_keep()
        for s, sx in (("L", 1), ("R", -1)):
            p.local[f"clavicle.{s}"] = rot(Z, sx * -13) @ rot(Y, sx * -(cl if s == "L" else cr))
        p.trunk(Rp, Rc, Rh, hips=(x + sway, hy, hz))

    def cost(q):
        setup(q)
        G, P = p.fk()
        out = []
        for s in "LR":
            sh = P[p.ix[f"upperarm01.{s}"]]
            out.append((np.linalg.norm(hands[s][0] - sh) - La[s] * 0.9985) * 60)
            out.append((sh[1] - hands[s][0][1] - back) * 6)
            hip = P[p.ix[f"upperleg01.{s}"]]
            knee = np.array([x + (1 if s == "L" else -1) * 0.12, knees_y, KNEE_Z])
            out.append((np.linalg.norm(hip - knee) - thigh) * 40)
        out += [(q[1] - 14) * 0.012, q[4] * 12, (q[5] - 6) * 0.03, (q[6] - 6) * 0.03]
        return out

    r = least_squares(cost, getattr(p, "_last", [38, 14, knees_y + 0.2, 0.42, 0, 6, 6]), diff_step=1e-3)
    p._last = r.x
    setup(r.x)
    miss = {}
    for s in "LR":
        miss[s] = p.arm(s, hands[s][0], hands[s][1], bend=((0.5 if s == "L" else -0.5), -1, 0.1))
    miss["knees"] = kneel(p, knees_y, x=x)
    interlock(p, low)
    p.look(head_at if head_at is not None else np.asarray(spot))
    p.solved = dict(zip(("lean", "bow", "hips_y", "hips_z", "sway", "clav_l", "clav_r"), r.x.round(3)), miss={k: round(float(v), 5) for k, v in miss.items()})
    return p


def cpr(p, patient, **kw):
    """Put a rescuer in the pushing posture on this patient, hands settled into contact at the top of a push."""
    now, patient.push = patient.push, 0.0
    settle(p, patient, lambda: pushing(p, patient.touch(), **kw), low=kw.get("low", "R"))
    patient.push = now
    return pushing(p, patient.touch(), **kw)


def _reset_keep(self):
    last = getattr(self, "_last", None)
    self.reset()
    if last is not None:
        self._last = last


Person.reset_keep = _reset_keep


FIST = {k: (62, 78, 45) for k in (2, 3, 4, 5)}
LOOSE = {2: (22, 28, 14), 3: (28, 34, 16), 4: (32, 38, 18), 5: (34, 38, 18)}
OPEN = {k: (2, 4, 2) for k in (2, 3, 4, 5)}
POINT = {2: (0, 3, 2), 3: (66, 82, 45), 4: (70, 86, 45), 5: (70, 84, 45)}


def running(p, lead="R", lean=16, hips_z=0.93, look=None, drive=1.0):
    """Mid-stride: one knee driving up (drive 1) or about to land (0), the other leg pushing off behind, opposite arm forward."""
    back = "L" if lead == "R" else "R"
    sx = 1 if lead == "L" else -1
    tw = 9 * sx
    p.trunk(rot(Z, -tw) @ rot(X, lean * 0.7), rot(Z, tw) @ rot(X, lean), rot(X, lean * 0.35), hips=(0, 0, hips_z))
    p.aim_leg(lead, [0.03 * sx, -0.50 - 0.36 * drive, -0.86 + 0.44 * drive], [0.0, 0.10 + 0.32 * drive, -0.95], ([0, -0.95, 0.12], [0, -0.12, -0.95]))
    p.aim_leg(back, [-0.02 * sx, 0.42, -0.9], [0, 0.72, -0.66], ([0, -0.28, -0.95], [0, 0.95, -0.28]))
    for s, fwd in ((back, 1), (lead, -1)):
        q = 1 if s == "L" else -1
        if fwd > 0:
            p.aim_arm(s, [q * 0.18, -0.50, -0.80], [-q * 0.22, -0.72, 0.62], ([-q * 0.2, -0.6, 0.75], [-q, 0, 0.1]))
        else:
            p.aim_arm(s, [q * 0.30, 0.72, -0.62], [q * 0.05, -0.55, -0.80], ([0, -0.7, -0.7], [-q, 0, 0.1]))
        p.fingers(s, {k: (45, 55, 30) for k in (2, 3, 4, 5)}, 1, (24, 10, 20, 20))
    if look is not None:
        p.look(look)
    p.stand = (p.stand[0], np.r_[p.stand[1][:2], 0.0])
    p.stand = (p.stand[0], np.r_[p.stand[1][:2], 0.002 - p.skin(p.meshes["shoes"])[:, 2].min()])      # the pushing foot on the floor
    return p


def collapsing(p):
    """Legs gone: one knee on the floor, slumping forward over it, a hand on his chest, the other reaching for the floor."""
    p.trunk(rot(Y, -8) @ rot(X, 14), rot(Y, -24) @ rot(X, 28), rot(Y, -36) @ rot(X, 34) @ rot(Z, 8), hips=(0, 0, 0.475))
    p.leg("L", [0.17, -0.34, 0.075], ([0.15, -1, 0], [0, 0, -1]), bend=(0.1, 1, -0.1))
    p.leg("R", [-0.12, 0.40, 0.10], ([0, -0.35, -1], [0, 1, -0.35]), bend=(0, 1, -0.1))
    G, P = p.fk()
    C = G[p.ix["spine02"]]
    q = C @ (np.array([0.02, -0.135, 1.27]) - p.head[p.ix["spine02"]]) + P[p.ix["spine02"]]
    p.arm("L", q + C @ np.array([0.085, -0.028, 0.0]), (C @ np.array([-0.95, -0.12, 0.25]), C @ np.array([0.05, 1, 0])), bend=C @ np.array([-0.6, -0.5, 0.9]))
    p.fingers("L", {2: (18, 30, 18), 3: (18, 32, 18), 4: (18, 32, 18), 5: (18, 30, 18)}, 5, (14, 0, 10, 10))
    p.aim_arm("R", [-0.55, -0.35, -0.75], [-0.45, -0.35, -0.75], ([-0.5, -0.5, -0.6], [0, 0.3, -1]))
    p.fingers("R", LOOSE, 7, (10, -10, 6, 8))
    return p


def tee_piece(who):
    """The T-shirt's own vertices and polygons out of the suit mesh."""
    s = store()
    name = f"{who}.suit"
    co, lab, fc, fv = (s[f"{name}|{k}"] for k in ("co", "island", "fc", "fv"))
    tops = {u: co[lab == u][:, 2].max() for u in np.unique(lab)}
    up = lab == max(tops, key=tops.get)
    st = np.cumsum(fc) - fc
    keep = up[fv[st]]
    new = np.cumsum(up) - 1
    co = co.astype(float).copy()
    co[:, 2] -= 0.085 * smooth((1.24 - co[:, 2]) / 0.24) * up          # a slightly longer cut, so it stays over the waistband
    return co[up], fc[keep], new[np.concatenate([fv[a:a + n] for a, n in zip(st[keep], fc[keep])])], up


TEES = ("rescuer", "bystander")
# the armpit: from the shoulder joint how far forward (-y) and down, full strength within, fading over, times
PIT = ((-0.05, 0.09, 0.03, 0.06, 60), (0.0, 0.11, 0.05, 0.05, 6))


def cloth_job(p, path, frames=40, after=None):
    """The body on its way from standing to this pose, for render/cpr_cloth.py to drop the T-shirt on. after: more poses
    (a moving shot's frames) to follow it with."""
    m = f"{p.who}.bodyfull"
    r = store()[f"{m}|co"].astype(float)
    _, t = ring(m)
    n = normals(r, t)
    jeans = smooth((1.07 - r[:, 2]) / 0.03) * (np.abs(r[:, 0]) < 0.30) * (r[:, 2] > 0.4)
    r2 = r + n * (0.007 * jeans)[:, None]
    B, T = [], []
    seq = [p.partway(smooth(f)) for f in np.linspace(0, 1, frames)] + list(after or [])
    keep = np.where((r[:, 2] > 0.45) & (r[:, 2] < 1.62))[0]          # only the part the shirt can touch
    new = np.full(len(r), -1)
    new[keep] = np.arange(len(keep))
    t2 = t[(new[t] >= 0).all(1)]
    co, fc, fv, up = tee_piece(p.who)
    suit = f"{p.who}.suit"
    stand = p.stand
    for q in seq:
        q.stand = (np.eye(3), np.zeros(3))
        B.append(q.skin(m, r2)[keep].astype(np.float32))
        T.append(q.skin(suit)[up].astype(np.float32))                 # where a stiff shirt would be: the collar follows this
    p.stand = stand
    neck = np.linalg.norm((co - np.array([0, -0.02, p.h("neck01")[2] - 0.02])) * [1, 1, 1.3], axis=1)
    pin = 1.0 * (1 - smooth((neck - 0.085) / 0.05)) + 0.0
    top = smooth((co[:, 2] - (p.h("upperarm01.L")[2] + 0.028)) / 0.03)  # along the top of the shoulders, held a little
    np.savez_compressed(path, body=np.array(B), bt=new[t2], co=co, fc=fc, fv=fv, pin=np.clip(np.maximum(pin, 0.55 * top), 0, 1), tee=np.array(T))
    return len(seq)


def outside(co, p, rest, gap=0.0035):
    """Lift any cloth still inside the skin (or the jeans) back out of it: sleeves out of the arm, the rest out of the trunk.
    (Where the arm folds against the chest their skins cross, and lifting out of both at once tears the cloth.)"""
    m = f"{p.who}.bodyfull"
    keep_stand, p.stand = p.stand, (np.eye(3), np.zeros(3))
    r = store()[f"{m}|co"].astype(float)
    v = p.skin(m, r)
    p.stand = keep_stand
    _, t = ring(m)
    jeans = smooth((1.07 - r[:, 2]) / 0.03) * (np.abs(r[:, 0]) < 0.30) * (r[:, 2] > 0.4)
    n = normals(v, t)
    v = v + n * (0.006 * jeans)[:, None]
    x, c = np.abs(r[t, 0]), abs(p.h("upperarm01.L")[0]) - 0.008
    sleeve, out = np.abs(rest[:, 0]) > c, co.copy()
    out[sleeve] = lift(co[sleeve], v, t[(x > c - 0.03).any(1)], gap)
    out[~sleeve] = lift(co[~sleeve], v, t[(x < c + 0.02).any(1)], gap)
    return out


def lift(co, v, t, gap=0.0035, rounds=3):
    """Move points that are inside the surface (v, t), or closer than gap to it, out along its normals."""
    from scipy.spatial import cKDTree
    c = v[t].mean(1)
    fn = np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]])
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-15)
    tree = cKDTree(c)
    for _ in range(rounds):
        d, i = tree.query(co, k=6)
        h = np.einsum("vkj,vkj->vk", co[:, None] - c[i], fn[i])
        w = 1 / (d + 1e-4) ** 2
        w /= w.sum(1, keepdims=True)
        hh = (h * w).sum(1)
        nn = (fn[i] * w[..., None]).sum(1)
        nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        co = co + nn * np.where((hh < gap) & (hh > -0.05), gap - hh, 0)[:, None]
    return co


def wear(p, z, frame=-1):
    """The settled T-shirt, as {vertices, polygons, rest} in the world."""
    fc, fv = z["fc"], z["fv"]
    e = tri(fc, fv)
    n = len(z["rest"])
    A = sp.coo_matrix((np.ones(6 * len(e)), (np.r_[e[:, 0], e[:, 1], e[:, 2], e[:, 1], e[:, 2], e[:, 0]], np.r_[e[:, 1], e[:, 2], e[:, 0], e[:, 0], e[:, 1], e[:, 2]])), shape=(n, n)).tocsr()
    A = sp.diags(1 / np.asarray(A.sum(1)).ravel()) @ A
    co = z["co"][frame].astype(float)
    # the sleeves mostly follow the arm: loose, their hems flare out into points when the arm swings forward
    from scipy.spatial import cKDTree
    c0, _, _, up = tee_piece(p.who)
    keep, p.stand = p.stand, (np.eye(3), np.zeros(3))
    d = p.skin(f"{p.who}.suit")[up] - co[:len(c0)]
    p.stand = keep
    q, i = cKDTree(c0).query(z["rest"], k=4)
    w = 1 / (q + 1e-4) ** 2
    d = (d[i] * (w / w.sum(1, keepdims=True))[..., None]).sum(1)
    co = co + d * (0.85 * smooth((np.abs(z["rest"][:, 0]) - 0.150) / 0.05))[:, None]
    co = outside(relax(A, co, 4, 0.6), p, z["rest"])
    # how far each point is from an edge of the cloth, for the stitched hems
    a, b = e[:, [0, 1, 2]].ravel(), e[:, [1, 2, 0]].ravel()
    key = np.minimum(a, b) * n + np.maximum(a, b)
    u, k = np.unique(key, return_counts=True)
    rim = np.unique(np.r_[u[k == 1] // n, u[k == 1] % n])
    hem = cKDTree(z["rest"][rim]).query(z["rest"])[0]
    # and the armpit is pulled smooth, hems left alone (the skin under it isn't drawn, see covered)
    for y, z0, full, fade, times in PIT:
        pit = np.array([p.h(f"upperarm01.{s}") + [0, y, -z0] for s in "LR"])
        near = (1 - smooth((cKDTree(pit).query(z["rest"])[0] - full) / fade)) * smooth((hem - 0.004) / 0.03)
        for _ in range(times):
            co = co + (0.6 * near)[:, None] * (A @ co - co)
    # the hems themselves run in smooth curves, not up and down with the mesh, and the cloth just above goes with them
    r0, r1 = u[k == 1] // n, u[k == 1] % n
    B = sp.coo_matrix((np.ones(2 * len(r0)), (np.r_[r0, r1], np.r_[r1, r0])), shape=(n, n)).tocsr()[rim][:, rim]
    B = sp.diags(1 / np.asarray(B.sum(1)).ravel()) @ B
    x = co[rim]
    for _ in range(14):                                                    # (there and part of the way back, so hems don't shrink)
        x = x + 0.6 * (B @ x - x)
        x = x - 0.61 * (B @ x - x)
    q, i = cKDTree(z["rest"][rim]).query(z["rest"], k=3)
    w = 1 / (q + 1e-4) ** 2
    co = co + ((x - co[rim])[i] * (w / w.sum(1, keepdims=True))[..., None]).sum(1) * (1 - smooth(hem / 0.03))[:, None]
    return dict(co=co @ p.stand[0].T + p.stand[1], fc=fc, fv=fv, rest=z["rest"], hem=hem, tris=e)


def covered(p):
    """The skin's polygons well under the T-shirt, away from its hems: not drawn, so none of it can show through a fold."""
    from scipy.spatial import cKDTree
    s = store()
    r, fc, fv = (s[f"{p.who}.bodyfull|{k}"] for k in ("co", "fc", "fv"))
    d, i = cKDTree(p.tee["rest"]).query(r)
    pit = np.array([p.h(f"upperarm01.{s}") - [0, 0, 0.11] for s in "LR"])
    deep = (d < 0.05) & (p.tee["hem"][i] > np.where(cKDTree(pit).query(r)[0] < 0.12, 0.006, 0.035)) & (r[:, 2] > 1.12)     # (a strip of back may show at the waist)
    deep |= (r[:, 2] > 0.16) & (r[:, 2] < 0.90) & (np.abs(r[:, 0]) < 0.27)           # and the legs, all jeans
    return np.logical_and.reduceat(deep[fv], np.cumsum(fc) - fc)


def posed(p):
    if hasattr(p, "posed"):
        return p.posed()
    out = {}
    for k, m in p.meshes.items():
        loose = getattr(p, "tee", None) is not None
        if k == ("body" if loose else "bodyfull"):
            continue
        name, co = m, None
        if k.replace("full", "") in p.face:
            name = f"{p.who}_{p.face[k.replace('full', '')]}.{k}"
        elif k.startswith("body") and getattr(p, "shout", 0) > 0:          # part of the way to the shouting face
            co = rest(m) + min(p.shout, 1.0) * (rest(f"{p.who}_shout.{k}") - rest(m))
        v = p.skin(name, co, smooth=k in ("suit", "body", "bodyfull"))
        v[:, 2] = np.maximum(v[:, 2], 0.001)
        out[name] = v
    if loose:
        out[f"{p.who}.tee"] = p.tee
    return out


# --- inside the chest ---------------------------------------------------------------------------------------------------
def fit(co):
    """The atlas torso (Z-Anatomy, its own size) to this man at rest: notch under his notch, breastbone 1 cm under his skin,
    spine inside his back."""
    out = np.asarray(co, float).copy()
    out[:, 0] *= 1.08
    out[:, 1] = 0.82 * out[:, 1] - 0.0136
    out[:, 2] = 1.430 + (out[:, 2] - 1.404) * 1.065
    return out


def fit_up(co):
    """The same for everything above the notch: the neck stretches into his, the brain fills his skull."""
    co = np.asarray(co, float)
    lo = fit(co)
    hi = np.stack([co[:, 0] * 0.90, 0.88 * co[:, 1] - 0.053, 1.605 + (co[:, 2] - 1.565) * 0.93], 1)
    w = smooth((co[:, 2] - 1.404) / 0.146)[:, None]
    return lo * (1 - w) + hi * w


def ride(pt, co, press=True):
    """Carry points inside him (rest coordinates) along with his spine, neck and head."""
    G, P = pt.fk()
    chain = ["spine02", "spine01", "neck01", "neck02", "neck03", "head"]
    zs = np.array([pt.head[pt.ix[b]][2] for b in chain])
    zs[0], zs[1] = -1.0, 1.30
    c = pt.press(co) if press else co
    j = np.clip(np.searchsorted(zs, co[:, 2]) - 1, 0, len(chain) - 1)
    out = np.zeros_like(c)
    pos = lambda k: (c - pt.head[pt.ix[chain[k]]]) @ G[pt.ix[chain[k]]].T + P[pt.ix[chain[k]]]  # noqa: E731
    allp = np.stack([pos(k) for k in range(len(chain))])
    nxt = np.minimum(j + 1, len(chain) - 1)
    span = np.maximum(zs[nxt] - zs[j], 1e-6)
    f = np.where(nxt > j, smooth((co[:, 2] - zs[j]) / span - 0.5 + 0.5 * (co[:, 2] - zs[j]) / span), 0.0)[:, None]
    f = np.where(np.isfinite(f), f, 0)
    n = np.arange(len(c))
    out = allp[j, n] * (1 - f) + allp[nxt, n] * f
    return out


def atlas():
    if not hasattr(atlas, "d"):
        atlas.d = dict(np.load(OUT / "anatomy.npz"))
    return atlas.d


def polys(k):
    d = atlas()
    fc, fv = d[k + "|fc"], d[k + "|fv"]
    st = np.cumsum(fc) - fc
    return fc, fv, st


HEART = ["Right atrium", "Right ventricle", "Left atrium", "Left ventricle", "Pulmonary trunk", "Ascending aorta", "Aortic arch",
         "Superior vena cava", "Left pulmonary artery", "Right pulmonary artery", "Anterior interventricular artery",
         "Right coronary artery", "Circumflex artery of heart", "Left coronary artery", "Inferior vena cava (thoracic part)"]
VEINS = {"Superior vena cava", "Inferior vena cava (thoracic part)", "Left pulmonary artery", "Right pulmonary artery", "Pulmonary trunk"}


def insides(pt, lungs=True, spine=True, brain=False, ribs="lr"):
    """{name: (world vertices, polygon sizes, polygon vertices, kind)} for the anatomy, moving with the push."""
    out, heap = {}, {}
    d = atlas()
    for k in sorted({q.rsplit("|", 1)[0] for q in d}):
        model, name = k.split("|")
        if "path" in name or not len(d[k + "|fc"]):
            continue
        if model == "chest":
            if name.endswith((".l", ".r")) and name[-1] not in ribs:
                continue
            kind = "sternum" if ("sternum" in name or "Xiphoid" in name) else "cartilage" if "cartilage" in name else "bone"
        elif model == "heart_vessels" and name in HEART:
            kind = "vein" if name in VEINS else "aorta" if "ort" in name and "coronary" not in name else "coronary" if ("artery" in name) else "heart"
        elif model == "lungs" and lungs and "lobe" in name:
            kind = "lung"
        elif model == "spine" and spine and ("Vertebra T" in name or "Vertebra C" in name or "(C" in name or "Vertebra L1" in name):
            kind = "bone"
        elif model == "brain" and brain and d[k + "|co"][:, 2].min() > 1.52:
            kind = "brain"
        else:
            continue
        co = d[k + "|co"]
        place = fit_up if model in ("spine", "brain") else fit
        group = {"brain": "brain", "bone": "spine" if model == "spine" else "ribs", "cartilage": "cartilage", "sternum": "sternum"}.get(kind, name)
        heap.setdefault((group, kind), []).append((place(co), d[k + "|fc"], d[k + "|fv"]))
    for (group, kind), ps in heap.items():
        n = np.cumsum([0] + [len(q[0]) for q in ps])
        co = np.concatenate([q[0] for q in ps])
        out[group] = (ride(pt, co), np.concatenate([q[1] for q in ps]), np.concatenate([q[2] + m for q, m in zip(ps, n)]), kind, co)
    return out


def bloodway(pt):
    """Blood's way from the left ventricle to the brain (world points): up the aorta, both carotids, into the brain."""
    d = atlas()
    asc = d["heart_vessels|Ascending aorta path|co"].astype(float)
    arch = d["heart_vessels|Aortic arch path|co"].astype(float)
    lv = np.array([[0.045, -0.035, 1.285], [0.032, -0.027, 1.303]])
    ica = d["brain_arteries|Internal carotid artery.l|co"].astype(float)
    ends = np.array([[0.024, -0.004, 1.488], [0.027, -0.002, 1.520], [0.026, -0.006, 1.555], [0.014, -0.012, 1.590], [0.012, -0.016, 1.606]])
    tips = {"m": [[0.030, -0.020, 1.618], [0.046, 0.004, 1.640], [0.050, 0.030, 1.662]], "a": [[0.006, -0.040, 1.622], [0.006, -0.050, 1.655], [0.006, -0.020, 1.688]]}
    out = {}
    for s, q in (("l", 1), ("r", -1)):
        i = 14 if q > 0 else 6
        up = np.array([[0.020 if q > 0 else -0.012, -0.010, 1.405], [0.022 * q, -0.008, 1.440]])
        for t, pts in tips.items():
            path = np.concatenate([lv, asc, arch[:i], up, ends * [q, 1, 1], np.array(pts) * [q, 1, 1]])
            out[s + t] = path
    from scipy.interpolate import splev, splprep
    res = {}
    for k, p in out.items():
        keep = np.r_[True, np.linalg.norm(np.diff(p, axis=0), axis=1) > 0.0015]
        tck, _ = splprep(p[keep].T, s=0.00006, k=3)
        c = np.array(splev(np.linspace(0, 1, 160), tck)).T
        res[k] = ride(pt, fit_up(c))
    return res


# --- things on his skin ---------------------------------------------------------------------------------------------------
def cast(v, t, origins, d):
    """Where rays from origins along d first meet the triangles (v, t); returns points and face normals."""
    a, e1, e2 = v[t[:, 0]], v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]
    h = np.cross(d, e2)
    det = np.einsum("ij,ij->i", e1, h)
    ok = np.abs(det) > 1e-12
    inv = np.where(ok, 1 / np.where(ok, det, 1), 0)
    pts, nrm = [], []
    fn = np.cross(e1, e2)
    fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-15)
    for o in origins:
        s_ = o - a
        u = inv * np.einsum("ij,ij->i", s_, h)
        q = np.cross(s_, e1)
        w = inv * (q @ d)
        dist = inv * np.einsum("ij,ij->i", e2, q)
        hit = ok & (u >= -1e-6) & (w >= -1e-6) & (u + w <= 1 + 1e-6) & (dist > 0)
        if not hit.any():
            pts.append([np.nan] * 3)
            nrm.append([0, 0, 0])
            continue
        i = np.where(hit)[0][np.argmin(dist[hit])]
        pts.append(o + d * dist[i])
        n = fn[i]
        nrm.append(n if n @ d < 0 else -n)
    return np.array(pts), np.array(nrm)


PADS = {"right": dict(x=-0.078, z=1.368, ang=-22, roll=12), "left": dict(x=0.128, z=1.225, ang=58, roll=-8)}


def pads(pt):
    """Both AED pads laid on his skin: under the right collarbone, and on his left side below the armpit."""
    m = "patient.body"
    rest_v = store()["patient.bodyfull|co"].astype(float)
    m = "patient.bodyfull"
    _, t = ring(m)
    keep = (np.abs(rest_v[t].mean(1)[:, 0]) < 0.21) & (rest_v[t].mean(1)[:, 2] > 1.0) & (rest_v[t].mean(1)[:, 2] < 1.5)
    t = t[keep]
    out = {}
    nu, nv = 15, 21
    W, H, r = 0.092, 0.122, 0.022
    for name, q in PADS.items():
        d = rot(Z, q["ang"]) @ Y                       # looking into the body
        c0 = np.array([q["x"], -0.02 if name == "left" else 0.0, q["z"]]) - d * 0.35
        side = np.cross(Z, d)
        side, up = side / np.linalg.norm(side), Z
        R = rot(d, q["roll"])
        side, up = R @ side, R @ up
        U, V = np.meshgrid(np.linspace(-1, 1, nu), np.linspace(-1, 1, nv), indexing="ij")
        # a rounded rectangle: pull the grid's corners in
        x, y = U * W / 2, V * H / 2
        cx, cy = np.maximum(np.abs(x) - (W / 2 - r), 0), np.maximum(np.abs(y) - (H / 2 - r), 0)
        L = np.hypot(cx, cy)
        f = np.where(L > 1e-9, np.minimum(1, r / np.maximum(L, 1e-9)), 1) if True else 1
        k = np.maximum(cx, cy) / np.maximum(L, 1e-9)
        k = np.where(L > 1e-9, k, 1)
        x = np.sign(x) * (np.minimum(np.abs(x), W / 2 - r) + cx * k)
        y = np.sign(y) * (np.minimum(np.abs(y), H / 2 - r) + cy * k)
        o = c0 + x.ravel()[:, None] * side + y.ravel()[:, None] * up
        p, n = cast(rest_v, t, o, d)
        g = p.reshape(nu, nv, 3)
        for _ in range(3):                                # a stiff-ish pad doesn't follow every bump
            e = np.pad(g, ((1, 1), (1, 1), (0, 0)), mode="edge")
            g = g * 0.5 + 0.125 * (e[2:, 1:-1] + e[:-2, 1:-1] + e[1:-1, 2:] + e[1:-1, :-2])
        n = -d
        base, top = g.reshape(-1, 3) + n * 0.0012, g.reshape(-1, 3) + n * 0.0034
        out[name] = dict(base=ride(pt, base), top=ride(pt, top), nu=nu, nv=nv, uv=np.stack([U.ravel(), V.ravel()], 1) * 0.5 + 0.5,
                         center=ride(pt, (g[nu // 2, nv // 2] + n * 0.004)[None])[0], out=G_of(pt) @ n)
    return out


def G_of(pt):
    return pt.fk()[0][pt.ix["spine02"]]


WAY = ((0.10, 0.0), (0.105, -0.17), (0.20, -0.36), (0.42, -0.43))         # the far pad's cable: down over his chest and shoulder to the floor


def wire(pt, start, end, verts, sag=0.004, n=60, via=()):
    """A cable from a pad to the machine, lying on whatever is under it."""
    from scipy.interpolate import splev, splprep
    from scipy.spatial import cKDTree
    a, b = np.asarray(start, float), np.asarray(end, float)
    t = np.linspace(0, 1, n)
    d = b - a
    nrm = np.array([-d[1], d[0], 0]) / np.hypot(d[0], d[1])
    if via:                                          # a chosen way round (never over his face)
        from scipy.interpolate import PchipInterpolator
        k = np.array([a[:2], *via, b[:2]], float)
        u = np.r_[0, np.cumsum(np.linalg.norm(np.diff(k, axis=0), axis=1))]
        xy = PchipInterpolator(u / u[-1], k)(t)
        from scipy.ndimage import gaussian_filter1d
        xy = np.r_[xy[:1], gaussian_filter1d(xy, 4, axis=0, mode="nearest")[1:-1], xy[-1:]]
    else:
        xy = a[:2] + t[:, None] * d[:2] + (np.sin(t * math.pi) * 0.05 + np.sin(t * math.pi * 3) * 0.018)[:, None] * nrm[:2]
    tree = cKDTree(verts[:, :2])
    z = np.array([max([0.004] + [verts[j, 2] for j in tree.query_ball_point(q, 0.018)]) for q in xy]) + sag
    z[0], z[-1] = a[2], b[2]
    from scipy.ndimage import maximum_filter1d, gaussian_filter1d
    z = np.maximum(gaussian_filter1d(maximum_filter1d(z, 5), 2.5), z)
    z[0], z[-1] = a[2], b[2]
    tck, _ = splprep(np.c_[xy, z].T, s=0.00002, k=3)
    return np.array(splev(np.linspace(0, 1, 90), tck)).T


def shot(at, width, az, el, lens=50, **kw):
    """A camera framing `width` metres across at the point `at`, from az degrees round (0: his left side, facing the
    rescuer; 90: beyond his head) and el degrees up."""
    d = width * 16 / 9 / (2 * 12 / lens)
    a, e = math.radians(az), math.radians(el)
    eye = np.array(at, float) + d * np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    return dict(eye=eye.round(4).tolist(), at=list(at), lens=lens, **kw)


# --- the storyboard ----------------------------------------------------------------------------------------------------
def hook():
    pt = Patient("closed")
    collapsing(pt)
    pt.put(0.33, 0.0, (-0.45, -1))
    r = Person("rescuer")
    r.face = {"body": "shout"}
    r.put(-0.70, 2.05, (0.62, -1))
    running(r, "L", lean=20, look=pt.world("head"))
    return dict(people=[pt, r], cam=shot((0.02, 0.3, 0.55), 1.88, 6, 9, 50, fstop=5.6, shift=0.075), wall=4.6)


def check():
    pt = lying("closed")
    r = Person("rescuer")
    r.face = {"body": "shout"}
    x = 0.17
    r.trunk(rot(X, 38), rot(X, 56), rot(X, 34) @ rot(Z, 8), hips=(x, 0.50, 0.45))
    kneel(r, 0.33, x=x)
    G, P = pt.fk()
    for s, o in (("L", "R"), ("R", "L")):       # her left hand on his right... whichever shoulder is on that side
        pass
    for s, sh in (("L", "R"), ("R", "L")):
        q = P[pt.ix[f"upperarm01.{sh}"]] + np.array([-0.01, 0, 0.0])
        top = q + np.array([0, 0, 0.072])
        f = [0.10 if s == "L" else -0.05, -0.95, -0.22]
        r.arm(s, top + np.array([0.0, 0.085, 0.035]), (f, [0, 0.2, -1]), bend=((0.8 if s == "L" else -0.8), -0.2, 0.3))
        r.fingers(s, {k: (16, 18, 10) for k in (2, 3, 4, 5)}, 5, (12, -12, 6, 6))
    r.look(pt.world("head"))
    return dict(people=[pt, r], cam=shot((0.20, 0.10, 0.36), 1.18, -26, 20, 50, fstop=5.6, shift=0.03))


def fingertip(p, s, finger, target, hand, bend, press=0.0, **kw):
    """Place a hand so one fingertip touches target."""
    w = np.asarray(target, float)
    for _ in range(5):
        p.arm(s, w, hand, bend=bend, **kw)
        G, P = p.fk()
        i = p.ix[f"finger{finger}-3.{s}"]
        tip = P[i] + G[i] @ (p.tail[i] - p.head[i])
        w = w + (np.asarray(target, float) - tip)
    return p


def phone(at=(0.70, 0.02, 0.0), lean=(58, 76.5, 46), hips=(0.40, 0.46, 0.45)):
    """She sets her phone down by his head and taps the speaker on."""
    pt = lying("closed")
    r = Person("rescuer")
    x, at = hips[0], np.array(at)
    turn_ = 24
    r.trunk(rot(Z, 14) @ rot(X, lean[0]), rot(Z, 32) @ rot(X, lean[1]), rot(Z, 36) @ rot(X, lean[2]), hips=hips)
    kneel(r, 0.32, x=x)
    r.fingers("L", {2: (10, 14, 8), 3: (38, 50, 26), 4: (46, 56, 28), 5: (50, 56, 28)}, 0, (24, 16, 22, 20))
    btn = at + rot(Z, turn_) @ np.array([0.004, -0.024, 0.012])
    d = unit([0.30, -0.80, -0.55])
    fingertip(r, "L", 2, btn, (d, [-0.25, -0.60, -0.78]), (0.9, -0.1, 0.5))
    r.arm("R", [0.20, 0.10, 0.27], ([0.1, -0.95, -0.2], [0, 0.2, -1]), bend=(-0.9, -0.2, 0.3))
    r.fingers("R", {k: (12, 16, 8) for k in (2, 3, 4, 5)}, 4, (10, -8, 6, 6))
    r.look(at)
    return dict(people=[pt, r], things=[dict(kind="phone", at=at.tolist(), turn=turn_)],
                cam=shot((at[0] - 0.055, at[1] + 0.07, 0.05), 0.40, 28, 46, 60, fstop=4.0, focus_at=at.tolist()))


def call():
    pt = lying("closed")
    r = Person("rescuer")
    x = 0.16
    man = np.array([-1.0, 2.1, 1.2])
    r.trunk(rot(Z, -8) @ rot(X, 4), rot(Z, -26) @ rot(X, 4), rot(Z, -62) @ rot(X, 2), hips=(x, 0.42, 0.485))
    kneel(r, 0.32, x=x)
    d = unit(np.array([-1.0, 0.42, 0.10]))
    r.aim_arm("R", d + np.array([0, 0, -0.06]), d + np.array([0, 0, 0.02]), (d, [0, -0.35, -1]))
    r.fingers("R", POINT, 0, (30, 22, 30, 25))
    r.arm("L", [0.13, 0.04, 0.245], ([0.05, -0.95, -0.12], [0, 0.1, -1]), bend=(0.9, -0.2, 0.2))
    r.fingers("L", {k: (12, 16, 8) for k in (2, 3, 4, 5)}, 4, (10, -8, 6, 6))
    r.look(man)
    b = Person("bystander")
    b.put(-0.30, 2.15, (-0.40, 1))
    running(b, "L", hips_z=0.915, drive=0.25)
    return dict(people=[pt, r, b], things=[dict(kind="phone", at=[0.50, -0.36, 0.0], turn=10), dict(kind="cabinet", at=[-0.98, 3.95, 0.92])], wall=4.0,
                cam=shot((0.0, 0.2, 0.72), 1.80, 2, 9, 42, fstop=8, shift=0.045))


def hands():
    """Top down: the see-through chest, the lower half of the breastbone lit, two hands landing on it."""
    pt = lying("open")
    r = Person("rescuer")
    cpr(r, pt, back=0.17, knees_y=0.34)       # her weight not over them yet, so a camera above sees the hands
    return dict(people=[pt, r], insides=insides(pt), window=dict(at=[0, -0.13, 1.290], r=[0.150, 0.150], soft=0.16, film=0.05, edge=0.22, cavity=1), target=1.0, spot_rest=dict(top=1.340, bottom=1.272),
                cam=shot((0.055, 0.005, 0.20), 0.43, 0, 64, 60, fstop=16))


def where():
    """The same view just before: the spot lit and uncovered, the first hand coming down to it, the second behind."""
    sc = hands()
    r = sc["people"][1]
    G, P = r.fk()
    for s, off in (("R", [0.0, 0.135, 0.075]), ("L", [0.175, 0.13, 0.10])):
        w, R = P[r.ix[f"wrist.{s}"]], G[r.ix[f"wrist.{s}"]]
        r.arm(s, w + np.array(off), rot(X, 12) @ R, bend=(0.6 if s == "L" else -0.6, -0.5, 0.4))
    r.fingers("R", {k: (4, 8, 4) for k in (2, 3, 4, 5)}, 3, (6, -10, 4, 4))
    r.fingers("L", {k: (14, 18, 10) for k in (2, 3, 4, 5)}, 4, (8, -4, 8, 8))
    return sc


def push(amount=0.0, shirt="open", who="rescuer", **kw):
    pt = lying(shirt, **kw)
    pt.push = amount
    r = cpr(Person(who), pt)
    return pt, r


def push_side():
    """From beyond his head, so her fingers plainly run across his chest (from his side they seem to point at his feet)."""
    pt, r = push(1.0)
    return dict(people=[pt, r], cam=shot((0.0, 0.13, 0.40), 1.36, 86, 18, 50, fstop=8, shift=0.035), wall=4.6, wall_turn=90)


def inside():
    """The cutaway: from his side, the body turned to glass, breastbone pressing the heart, blood to the brain."""
    pt, r = push(1.0)
    return dict(people=[pt, r], insides=insides(pt, brain=True, lungs=False, ribs="r"), blood=bloodway(pt), glass_shirt=True, squeeze=1, faint=0.16, lit_brain=1.0, window=dict(at=[0, -0.13, 1.42], r=[0.6, 0.40], soft=0.12, film=0.045, edge=0.26, back=9), bald=["patient"],
                hide=[f"patient.{k}" for k in ("eyes", "teeth", "tongue", "brows", "lashes", "hair")], cam=shot((0.19, 0.0, 0.25), 0.74, 0, 8, 60, fstop=11, shift=-0.08))


def along():
    pt, r = push(0.25)
    r.look([0.0, -1.6, 0.9])
    return dict(people=[pt, r], cam=shot((0.05, 0, 0.28), 1.12, -4, 17, 50, fstop=8, shift=0.05))


def hands_up(p, x, y, face, lean=2, spread=0.30, height=0.10, look=None):
    """Kneeling back with both palms up: nobody is touching him."""
    p.put(x, y, face)
    p.trunk(rot(X, -4), rot(X, lean), rot(X, 27), hips=(0, 0.19, 0.46))
    kneel(p, 0.05)
    for s, q in (("L", 1), ("R", -1)):
        sh = p.at(f"upperarm01.{s}")
        p.arm(s, sh + np.array([q * (spread - 0.18), -0.26, height]), ([q * 0.12, -0.10, 1], [q * -0.12, -1, -0.06]), bend=(q * -0.2, -0.4, 1))
        p.fingers(s, {k: (6, 8, 5) for k in (2, 3, 4, 5)}, 6, (4, -14, 2, 2))
    if look is not None:
        p.look(look)
    return p


def aed():
    pt = lying("open", arm="side")
    pt.spread = 1.32
    r = hands_up(Person("rescuer"), -0.02, 0.50, (0, -1), look=(0.1, 0, 0.2))
    b = hands_up(Person("bystander"), 0.74, 0.44, (-0.5, -1), look=(0.1, 0, 0.2), height=0.06)
    return dict(people=[pt, r, b], things=[dict(kind="aed", at=[0.70, -0.40, 0.0], turn=14, shock=1, lid=128), dict(kind="pads", lit=1.0)],
                cam=shot((0.29, 0.02, 0.33), 1.60, -8, 34, 36, fstop=8, shift=0.115))


def swap():
    pt = lying("open", arm="side")
    pt.spread = 1.32
    pt.push = 0.3
    b = cpr(Person("bystander"), pt)
    r = Person("rescuer")
    r.put(-0.60, 0.50, (0.55, -1))
    r.trunk(rot(X, 6), rot(X, 24), rot(X, 26), hips=(0, 0.34, 0.27))
    kneel(r, 0.0)
    G, P = r.fk()
    for s, q in (("L", 1), ("R", -1)):
        k = P[r.ix[f"lowerleg01.{s}"]]
        h = P[r.ix[f"upperleg01.{s}"]]
        r.arm(s, k * 0.62 + h * 0.38 + np.array([0, 0.0, 0.105]), ([q * -0.15, -0.95, -0.28], [0, 0.1, -1]), bend=(q * -0.9, -0.3, 0.3))
        r.fingers(s, LOOSE, 3, (12, 4, 8, 8))
    m = Person("medic")
    m.put(0.62, 2.1, (-0.42, -1))
    running(m, "L", lean=10, hips_z=1.0, look=(0, 0, 0.3), drive=0.45)
    G, P = m.fk()
    bag = m.stand[0] @ (P[m.ix["finger3-2.R"]]) + m.stand[1]
    return dict(people=[pt, b, r, m], things=[dict(kind="pads", lit=0.0), dict(kind="aed", at=[0.60, -0.40, 0.0], turn=18), dict(kind="beacons", at=[-0.30, 6.8, 0.0], turn=10), dict(kind="bag", at=bag.round(4).tolist(), turn=20)],
                wall=9.0, cam=shot((0.06, 0.25, 0.60), 2.0, -5, 10, 50, fstop=2.4, shift=0.07), light=dict(key=120, world=0.14))


SHOTS = {"0": hook, "1": check, "2a": phone, "2": call, "3a": where, "3": hands, "4": push_side, "4b": inside, "5": along, "6": aed, "7": swap}
KIND_RGB = {"bone": (0.93, 0.9, 0.8), "sternum": (1.0, 0.8, 0.3), "cartilage": (0.8, 0.86, 0.9), "heart": (0.8, 0.2, 0.18),
            "aorta": (0.9, 0.2, 0.15), "vein": (0.3, 0.35, 0.7), "coronary": (0.95, 0.75, 0.3), "lung": (0.85, 0.6, 0.6), "brain": (0.9, 0.7, 0.68)}


def tri(fc, fv):
    st = np.cumsum(fc) - fc
    out = []
    for n in np.unique(fc):
        s = st[fc == n]
        for k in range(1, n - 1):
            out.append(np.stack([fv[s], fv[s + k], fv[s + k + 1]], 1))
    return np.concatenate(out)


def boxes(sc):
    size = {"phone": (0.075, 0.155, 0.009), "aed": (0.27, 0.22, 0.09), "cabinet": (0.36, 0.16, 0.44)}
    out = []
    for t in sc.get("things", []):
        if t["kind"] not in size:
            continue
        a, b, c = size[t["kind"]]
        v = np.array([[x, y, z] for x in (-a / 2, a / 2) for y in (-b / 2, b / 2) for z in (0, c)]) @ rot(Z, t.get("turn", 0)).T + t["at"]
        f = np.array([[0, 1, 3], [0, 3, 2], [4, 6, 7], [4, 7, 5], [0, 4, 5], [0, 5, 1], [2, 3, 7], [2, 7, 6], [0, 2, 6], [0, 6, 4], [1, 5, 7], [1, 7, 3]])
        out.append((v, f, (0.1, 0.8, 0.4)))
    return out


def inner_face(x):
    """Which of the body's points line the mouth and the eye sockets, behind the face: clutter in a glass head."""
    top = x[:, 2].max()
    near = (np.abs(x[:, 0]) < 0.052) & (x[:, 2] > top - 0.215) & (x[:, 2] < top - 0.085)
    cell = np.round(x[:, [0, 2]] / 0.008).astype(int)
    front = {}
    for c, y in zip(map(tuple, cell[near]), x[near, 1]):
        front[c] = min(front.get(c, 9), y)
    y0 = np.array([min(front.get((c[0] + i, c[1] + j), 9) for i in (-1, 0, 1) for j in (-1, 0, 1)) if n else 9 for c, n in zip(cell, near)])
    return near & (x[:, 1] > y0 + 0.013) & (x[:, 1] < y0 + 0.085)


def export(name, sc, path):
    """Everything render/cpr_scene.py needs for one picture: posed vertices, anatomy, pads, cables, camera, options."""
    import json
    d = {}
    v = parts_of(sc)
    for k, q in v.items():
        if isinstance(q, dict):
            for e in ("co", "fc", "fv", "rest", "hem"):
                d[f"tee|{k.split('.')[0]}|{e}"] = np.asarray(q[e], np.int32 if e in ("fc", "fv") else np.float32)
        else:
            d[f"mesh|{k}"] = q.astype(np.float32)
    for p in sc["people"]:
        if p.who == "patient" and sc.get("no_arms"):                 # the glass body without its arms, which only clutter it
            s = store()
            x, fc, fv = (s[f"patient.bodyfull|{e}"] for e in ("co", "fc", "fv"))
            d["hide|patient.bodyfull"] = np.logical_or.reduceat(((np.abs(x[:, 0]) > 0.205) | inner_face(x))[fv], np.cumsum(fc) - fc)
        if p.who == "patient" and p.shirt == "open":
            d["hide|patient.suit"] = p.gap(v["patient.suit"])
        if getattr(p, "tee", None) is not None:
            d[f"hide|{p.who}.bodyfull"] = covered(p)
    for k, (w, fc, fv, kind, r0) in (sc.get("insides") or {}).items():
        d[f"in|{k}|{kind}|co"], d[f"in|{k}|{kind}|fc"], d[f"in|{k}|{kind}|fv"] = w.astype(np.float32), fc, fv
        d[f"in|{k}|{kind}|rest"] = r0.astype(np.float32)
    for k, q in (sc.get("blood") or {}).items():
        d[f"blood|{k}"] = q.astype(np.float32)
    things = sc.get("things", [])
    if any(t["kind"] == "pads" for t in things):
        pt = next(p for p in sc["people"] if p.who == "patient")
        ps = pads(pt)
        for k, off in sc.get("fly", {}).items():                    # a pad still on its way down to the skin
            for z in ("base", "top", "center"):
                ps[k][z] = ps[k][z] + np.asarray(off)
        body = np.concatenate([v["patient.bodyfull"], v["patient.suit"]])
        box = next((t for t in things if t["kind"] == "aed"), sc.get("box"))
        ways = sc.get("ways", {"right": WAY})
        for k, q in ps.items():
            d[f"pad|{k}|base"], d[f"pad|{k}|top"], d[f"pad|{k}|uv"] = (q[z].astype(np.float32) for z in ("base", "top", "uv"))
            if box:
                port = np.array(box["at"]) + rot(Z, box.get("turn", 0)) @ np.array([-0.06 if k == "right" else -0.03, 0.115, 0.05])
                d[f"wire|{k}"] = wire(pt, q["center"], port, body, via=ways.get(k, ())).astype(np.float32)
        sc["pad_centers"] = {k: q["center"].round(4).tolist() for k, q in ps.items()}
    heads = {}
    for p in sc["people"]:
        G, P = p.fk()
        i = p.ix["head"]
        M = np.eye(4)
        M[:3, :3] = p.stand[0] @ G[i]
        M[:3, 3] = p.stand[0] @ (P[i] - G[i] @ p.head[i]) + p.stand[1]
        heads[p.who] = M.tolist()
        for s in "LR":
            i = p.ix[f"wrist.{s}"]
            M = np.eye(4)
            M[:3, :3] = p.stand[0] @ G[i]
            M[:3, 3] = p.stand[0] @ (P[i] - G[i] @ p.head[i]) + p.stand[1]
            heads[f"{p.who}.{s}"] = M.tolist()
    spec = {k: q for k, q in sc.items() if k not in ("people", "insides", "blood")} | {"name": name, "bones": heads}
    np.savez_compressed(path, spec=json.dumps(spec), **d)
    return spec


def dress(sc, n):
    """Put the settled T-shirts on (render/cpr_cloth.py must have run for this shot)."""
    for p in sc["people"]:
        f = OUT / f"tee_{n}_{p.who}.npz"
        if p.who in TEES and f.exists():
            p.tee = wear(p, np.load(f))
    return sc


def parts_of(sc):
    v = {}
    for p in sc["people"]:
        v.update(posed(p))
    return v


def quick(sc, path=None, cam=None, w=540, h=960):
    from .cpr_pose import camera, draw_parts, floor, preview
    c = cam or sc["cam"]
    M = camera(np.array(c["eye"], float), np.array(c["at"], float), c["lens"], up=np.array(c.get("up", (0, 0, 1)), float), shift=c.get("shift", 0.0))
    parts = draw_parts(parts_of(sc))
    if sc.get("insides"):
        parts = [(v, t, (*c[:3], 0.25) if c == (0.88, 0.66, 0.54) else c) for v, t, c in parts]
        parts += [(q[0], tri(q[1], q[2]), KIND_RGB[q[3]]) for q in sc["insides"].values()]
    return preview(parts + boxes(sc) + [floor()], M, path, w, h)
