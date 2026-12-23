"""The CPR video's shots (fmt-types-169 v2): who stands, kneels or lies where in each storyboard step.

    ~/.venvs/explain/bin/python -m anatomy.cpr_shots preview DIR [SHOT ...]   quick looks, no Blender
    ~/.venvs/explain/bin/python -m anatomy.cpr_shots export [SHOT ...]        posed vertices for render/cpr_scene.py
"""

from __future__ import annotations

import math

import numpy as np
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
        self.push = 0.0
        full = store()["patient.bodyfull|co"].astype(float)
        nip = self.tail[self.ix["breast.L"]]
        mid = full[(np.abs(full[:, 0]) < 0.012) & (full[:, 1] < 0) & (np.abs(full[:, 2] - (nip[2] - 0.005)) < 0.02)]
        self.spot = np.array([0, mid[:, 1].min(), nip[2] - 0.005])   # skin over the lower half of the breastbone, at rest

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
        lo = math.radians(66) * gap
        hi = math.radians(118)
        t = np.clip(a / hi, 0, 1)
        a2 = np.where(a < hi, lo + (hi - lo) * t ** 0.9, a)
        arm = smooth((np.abs(x) - 0.165) / 0.05)            # leave the sleeves alone
        a2 = a2 * (1 - arm) + a * arm
        r = np.hypot(x, y)
        body = self._girth()
        r2 = body(np.sign(ang) * a2, z)
        squeeze = np.clip(1 - (hi - lo) / hi, 0, 1)
        fold = 0.008 + 0.012 * squeeze * (0.5 + 0.5 * np.sin(a * 26 + z * 9 + 1.3 * np.sin(z * 31))) * (1 - t * 0.6)
        rr = r2 + fold
        k = (sel & (a < hi) & (gap > 0.001)) * (1 - arm)
        out[:, 0] = x * (1 - k) + k * np.sign(ang) * rr * np.sin(a2)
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
        return out

    def touch(self):
        """Where the skin over the push point is now (world)."""
        co = self.press(self.spot[None])
        G, P = self.fk()
        i = self.ix["spine02"]
        return G[i] @ (co[0] - self.head[i]) + P[i]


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


def hands_on(p, spot, low="R", gap=0.0, tilt=8, yaw=6, lift=0.0, side=0.0, only=None):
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
    p.fingers(low, {2: (6, 6, 4), 3: (4, 8, 4), 4: (4, 8, 4), 5: (6, 8, 4)}, {2: -13, 3: -3, 4: 6, 5: 18}, (6, -16, 2, 2))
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


def pushing(p, spot, knees_y=0.30, x=0.0, low="R", head_at=None, **kw):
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
            out.append((np.linalg.norm(hands[s][0] - sh) - La[s] * 0.996) * 40)
            out.append((sh[1] - hands[s][0][1] + 0.0) * 6)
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


def posed(p):
    if hasattr(p, "posed"):
        return p.posed()
    out = {}
    for k, m in p.meshes.items():
        name = m
        if k in p.face:
            name = f"{p.who}_{p.face[k]}.{k}"
        v = p.skin(name, smooth=k in ("suit", "body"))
        v[:, 2] = np.maximum(v[:, 2], 0.001)
        out[name] = v
    return out
