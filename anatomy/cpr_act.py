"""The CPR video, acted out (fmt-types-169 v2): every shot as a function of time, built from the poses in cpr_shots.py.

    ~/.venvs/explain/bin/python -m anatomy.cpr_act look DIR [SHOT ...]      quick strips of every shot (no Blender)
    ~/.venvs/explain/bin/python -m anatomy.cpr_act cloth SHOT DIR           the T-shirt jobs for render/cpr_cloth.py
    ~/.venvs/explain/bin/python -m anatomy.cpr_act export SHOT DIR [EVERY [FIRST STEP]]   npz frames for render/cpr_scene.py

A foot, knee or hand that is down stays exactly where it was put: feet come from planted footsteps, hands from inverse
kinematics to a point on the chest, so nothing slides.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np

from .cpr_motion import FPS, amount
from .cpr_pose import OUT, X, Y, Z, Person, part, rest, rot, turn, unit
from .cpr_shots import (KNEE_Z, LOOSE, POINT, TEES, Patient, bloodway, cloth_job, collapsing, cpr, export, fingertip,
                        insides, interlock, kneel, lying, pushing, settle, shot, smooth, wear)

BEAT = 60 / 110


# --- time ---------------------------------------------------------------------------------------------------------------
def go(t, a, b):
    """0 before a, 1 after b, eased between."""
    return float(smooth((t - a) / (b - a)))


def keys(t, *ks):
    """Eased from one (time, value) to the next."""
    if t <= ks[0][0]:
        return np.asarray(ks[0][1], float)
    for (a, u), (b, v) in zip(ks, ks[1:]):
        if t <= b:
            f = smooth((t - a) / (b - a))
            return np.asarray(u, float) * (1 - f) + np.asarray(v, float) * f
    return np.asarray(ks[-1][1], float)


def lerp(a, b, f):
    return np.asarray(a, float) * (1 - f) + np.asarray(b, float) * f


def slerp(A, B, f):
    return A @ part(A.T @ B, f)


# --- poses in motion ----------------------------------------------------------------------------------------------------
def clone(p):
    q = type(p).__new__(type(p))
    q.__dict__.update(p.__dict__)
    q.local, q.G, q.T = dict(p.local), list(p.G), p.T.copy()
    q.face = dict(p.face)
    return q


def mix(a, b, f):
    """The pose a fraction f of the way from a to b (joint by joint)."""
    if f <= 0:
        return clone(a)
    if f >= 1:
        return clone(b)
    Ga, Gb = a.fk()[0], b.fk()[0]
    q = clone(a)
    q.local, q.G = {}, [None] * len(a.names)
    for i in a.order:
        p = a.parent[i]
        if p < 0:
            q.G[i] = slerp(Ga[i], Gb[i], f)
        else:
            q.local[a.names[i]] = slerp(Ga[p].T @ Ga[i], Gb[p].T @ Gb[i], f)
    q.T = lerp(a.T, b.T, f)
    q.stand = (slerp(a.stand[0], b.stand[0], f), lerp(a.stand[1], b.stand[1], f))
    return q


def end(p, bone):
    """A bone's (position, turn) in the figure's own space."""
    G, P = p.fk()
    i = p.ix[bone]
    return P[i], G[i]


def ground(p, meshes=("suit", "shoes", "bodyfull")):
    """Lift or drop the figure so its lowest point is on the floor."""
    low = min(p.skin(p.meshes[k], smooth=False)[:, 2].min() for k in meshes)
    p.T = p.T + np.array([0, 0, 0.002 - low])
    return p


ELBOW = {"L": (0.5, -1, 0.1), "R": (-0.5, -1, 0.1)}


class Pusher:
    """Someone pushing on this patient's chest: the posture solved once for nine depths, then blended."""

    def __init__(self, who, pt, **kw):
        self.pt, self.kw = pt, kw
        r = Person(who)
        now, pt.push = pt.push, 0.0
        settle(r, pt, lambda: pushing(r, pt.touch(), **kw), low=kw.get("low", "R"))
        seat = {k: v.copy() for k, v in r.seat.items()}
        self.at = np.linspace(0, 1, 9)
        self.poses = []
        for a in self.at:
            pt.push = float(a)
            r.seat = seat
            pushing(r, pt.touch(), **kw)
            self.poses.append(clone(r))
        pt.push = now
        self.miss = max(max(q.solved["miss"].values()) for q in self.poses)

    def pose(self, a):
        k = min(int(a * 8), 7)
        return mix(self.poses[k], self.poses[k + 1], a * 8 - k)


def reach(p, s, pos, R, bend=None):
    return p.arm(s, pos, R, bend=ELBOW[s] if bend is None else bend)


class Walk:
    """Feet that plant and stay. path(t) -> (x, y) of the hips and heading(t) -> the way they face; a foot lands every
    `beat` seconds, where the hips will be half way through its time on the floor."""

    def __init__(self, who, path, heading, beat, t0, stop, first="L", spread=0.075, run=2.4):
        self.p = Person(who)
        self.path, self.heading, self.run = path, heading, run
        self.rest = {s: self.p.h(f"foot.{s}") for s in "LR"}
        self.sole = float(rest(self.p.meshes["shoes"])[:, 2].min())
        self.ankle_z = self.rest["L"][2] + 0.002 - self.sole
        L = self.p.rest_leg("L")
        self.leg = np.linalg.norm(L[1] - L[0]) + np.linalg.norm(L[2] - L[1])
        self.steps = {"L": [], "R": []}
        s, t = first, t0
        while True:
            v = self.speed(t + beat / 2)
            down = beat * (1.3 - 0.52 * min(1, v / run))
            last = t >= stop
            mid = t + down / 2
            c, a = self.xy(mid if not last else 99), self.face(mid if not last else 99)
            side = np.array([math.cos(a), math.sin(a)]) * spread * (1 if s == "L" else -1)
            self.steps[s].append(dict(down=t, up=1e9 if last else t + down, at=c + side, a=a))
            if last and self.steps["L" if s == "R" else "R"][-1]["up"] > 1e8:
                break
            s, t = "L" if s == "R" else "R", t + beat

    def xy(self, t):
        return np.asarray(self.path(t), float)

    def face(self, t):
        h = self.heading(t)
        return math.atan2(h[0], -h[1])

    def speed(self, t):
        return float(np.linalg.norm(self.xy(t + 0.05) - self.xy(t - 0.05)) / 0.1)

    def foot(self, s, t):
        """(ankle position, heading, heel lift in degrees) of a foot, in the world."""
        st = self.steps[s]
        k = max([i for i, q in enumerate(st) if q["down"] <= t], default=0)
        q = st[k]
        fast = min(1, self.speed(t) / self.run)
        if t <= q["up"] or k + 1 >= len(st):                       # on the floor: rolls up on to its toes before it leaves
            u = np.clip((t - q["down"]) / (q["up"] - q["down"]), 0, 1) if q["up"] < 1e8 else 0
            lift = 48 * smooth((u - 0.45) / 0.55)
            return self.on_toes(q["at"], q["a"], lift)
        n = st[k + 1]
        u = (t - q["up"]) / max(n["down"] - q["up"], 1e-6)
        a0, _, _ = self.on_toes(q["at"], q["a"], 48)
        a1, _, _ = self.on_toes(n["at"], n["a"], 0)
        p = lerp(a0, a1, 0.35 * u + 0.65 * smooth(u))
        p[2] += (0.05 + 0.27 * fast) * math.sin(math.pi * u ** 0.8) ** 1.3
        pitch = float(np.interp(u, [0, 0.3, 0.75, 1], [48, 48 + 34 * fast, 6, 0]))
        th = math.radians(pitch)
        p[2] = max(p[2], 0.022 + 0.150 * math.sin(th) + (self.ankle_z - 0.018) * math.cos(th))      # toes clear of the floor
        d = (n["a"] - q["a"] + math.pi) % (2 * math.pi) - math.pi
        return p, q["a"] + d * smooth(u), pitch

    def on_toes(self, xy, a, lift):
        f = np.array([math.sin(a), -math.cos(a), 0])
        ball = np.array([xy[0], xy[1], 0.018]) + f * 0.125
        back = -f * 0.125 + np.array([0, 0, self.ankle_z - 0.018])
        th = math.radians(lift)
        side = np.cross(Z, f)
        return ball + rot(side, math.degrees(th)) @ back, a, lift

    def pose(self, t, lean=12, drop=0.0, look=None, knees=None, arms=1.0, bend=0.0):
        """The figure at time t. drop 0 to 1: sinking from standing on to both knees, right where the feet stopped."""
        p = self.p
        p.reset()
        c, a = self.xy(t), self.face(t)
        p.put(c[0], c[1], (math.sin(a), -math.cos(a)))
        feet = {s: self.foot(s, t) for s in "LR"}
        if drop > 0:                                                        # going down: heels up, the balls of the feet stay put
            feet = {s: self.on_toes(self.steps[s][-1]["at"], self.steps[s][-1]["a"], 66 * drop) for s in "LR"}
        here = {s: p.here(feet[s][0]) for s in "LR"}
        fast = min(1, self.speed(t) / self.run)
        q = np.clip((here["R"][1] - here["L"][1]) / 0.75, -1, 1)          # + when the left foot is ahead
        base = p.h("upperleg01.L")[2] - 0.035 - 0.02 * fast
        z = base
        for s in "LR":
            d = here[s][:2] - [0.10 if s == "L" else -0.10, 0]
            z = min(z, here[s][2] + math.sqrt(max((0.988 * self.leg) ** 2 - d @ d, 0.2)))
        h1, k, sh = p.rest_leg("L")
        L1, L2 = np.linalg.norm(k - h1), np.linalg.norm(sh - k)
        hips = np.array([0, 0, z])
        if drop > 0:
            down = np.array([0, 0.5 * (here["L"][1] + here["R"][1]) - L2 * 0.97 + 0.13, KNEE_Z + L1 * 0.95])
            hips = lerp(hips, down, drop) + np.array([0, 0.10 * math.sin(math.pi * drop), 0])
        ln = lean * (1 - 0.4 * drop) + bend
        p.trunk(rot(Z, -9 * q * fast) @ rot(X, ln * 0.6), rot(Z, 9 * q * fast) @ rot(X, ln), rot(X, ln * 0.45), hips=hips)
        for s in "LR":
            pos, fa, pitch = feet[s]
            R = p.stand[0].T @ rot(Z, math.degrees(fa)) @ rot(X, pitch)
            p.leg(s, here[s], (R @ -Y, R @ -Z), bend=(0.0, 1, 0.15))
            for k in range(1, 6):                                            # the shoe bends at the ball of the foot
                p.local[f"toe{k}-1.{s}"] = rot(X, -0.92 * min(pitch, 66))
        for s, sg in (("L", 1), ("R", -1)):
            w = -q * sg * fast * arms                                      # the arm swings against its own leg
            th = 4 + 40 * w
            up = rot(X, -th) @ np.array([sg * 0.16, 0, -1])
            el = 18 + 82 * fast * arms
            fo = rot(X, -th - el) @ np.array([-sg * 0.22 * fast, 0, -1])      # (the elbow folds forwards)
            p.aim_arm(s, up, fo, (fo, [-sg, 0, 0.1]))
            p.fingers(s, LOOSE if fast < 0.4 else {k: (45, 55, 30) for k in (2, 3, 4, 5)}, 1, (18, 6, 14, 14))
        if look is not None:
            p.look(look)
        return p


def knees_at(p, x, y, hips, lift=(0, 0), spread=0.12, trunk=None):
    """Kneeling with each knee at its own x (and height), for shuffling along on the knees. Call after trunk()."""
    for s, sx, xx, up in (("L", 1, x[0], lift[0]), ("R", -1, x[1], lift[1])):
        a, b, c = p.rest_leg(s)
        L2 = np.linalg.norm(c - b)
        knee = np.array([xx + sx * spread, y, KNEE_Z + up])
        ankle = knee + unit((sx * 0.06, 1, 0.012)) * L2
        hip = p.at(f"upperleg01.{s}")
        line = unit(ankle - hip)
        poke = (knee - hip) - np.dot(knee - hip, line) * line
        p.leg(s, ankle, ([sx * 0.06, 1, -0.25], [0, 0.2, 1]), bend=-poke)


# --- the shots ------------------------------------------------------------------------------------------------------------
class Act:
    """One shot: at(t) gives the scene (people posed, props, camera) t seconds in."""
    length = 3.0

    def __init__(self, length=None):
        self.length = length or type(self).length
        self.setup()

    def cam(self, t):
        u = t / self.length
        a, b = self.move
        return shot(tuple(lerp(a[0], b[0], u)), *(float(lerp(a[i], b[i], u)) for i in (1, 2, 3)), self.lens, **self.camkw)

    lens, camkw = 50, {}


class Hook(Act):
    """He clutches his chest, his legs go, he drops to a knee and over on to his side; she runs in and gets down to him."""
    length = 3.0
    move = ((0.06, 0.30, 0.56), 2.12, 9, 8), ((0.12, 0.34, 0.46), 2.16, 3, 12)
    camkw = dict(fstop=5.6, shift=0.075)

    def setup(self):
        p = Patient("closed")
        self.a1 = clone(collapsing(p))
        p.reset()
        p.trunk(rot(X, 6), rot(Y, -5) @ rot(X, 17), rot(Y, -8) @ rot(X, 30), hips=(0.0, 0.02, 0.885))
        p.leg("L", [0.15, -0.20, 0.073], ([0.15, -1, 0], [0, 0, -1]))
        p.leg("R", [-0.12, 0.20, 0.073], ([-0.15, -1, 0], [0, 0, -1]))
        G, P = p.fk()
        C, i = G[p.ix["spine02"]], p.ix["spine02"]
        q = C @ (np.array([0.02, -0.135, 1.27]) - p.head[i]) + P[i]
        p.arm("L", q + C @ np.array([0.085, -0.028, 0.0]), (C @ np.array([-0.95, -0.12, 0.25]), C @ np.array([0.05, 1, 0])), bend=C @ np.array([-0.6, -0.5, 0.9]))
        p.fingers("L", {2: (18, 30, 18), 3: (18, 32, 18), 4: (18, 32, 18), 5: (18, 30, 18)}, 5, (14, 0, 10, 10))
        p.aim_arm("R", [-0.40, -0.30, -0.85], [-0.35, -0.75, -0.45], ([-0.3, -0.8, -0.3], [0, 0.3, -1]))
        p.fingers("R", LOOSE, 7, (10, -10, 6, 8))
        self.a0 = clone(p)
        p.reset()                                                          # over on his right side, slack
        p.trunk(rot(Y, -84) @ rot(X, 16), rot(Y, -95) @ rot(Z, 14) @ rot(X, 20), rot(Y, -136) @ rot(X, 14), hips=(-0.16, 0.02, 0.19))
        p.leg("R", [0.44, 0.34, 0.040], ([0.75, -0.6, -0.1], [0.5, 0.75, 0]), bend=(0.1, 1, 0))
        p.leg("L", [0.52, 0.05, 0.105], ([0.75, -0.6, -0.2], [0.55, 0.75, -0.1]), bend=(0.1, 1, 0.1))
        sh = p.at("upperarm01.R")
        p.arm("R", [sh[0] - 0.34, sh[1] - 0.36, 0.045], ([-0.5, -0.8, 0], [0, 0, 1]), bend=(-0.6, 0.2, 0.1))
        p.fingers("R", LOOSE, 4, (10, 0, 10, 10))
        sh = p.at("upperarm01.L")
        p.arm("L", [sh[0] + 0.30, sh[1] - 0.36, 0.05], ([-0.1, -1, -0.05], [0, 0, -1]), bend=(0.9, -0.5, 0.2))
        p.fingers("L", LOOSE, 4, (10, 0, 10, 10))
        self.a2 = clone(ground(p))
        for q in (self.a0, self.a1, self.a2):
            q.put(0.42, 0.0, (-0.45, -1))
        ground(self.a1)
        ground(self.a0)
        self.w = Walk("rescuer", self.dash, lambda t: (0.32 * (1 - go(t, 1.0, 1.7)) + 0.02, -1), 0.29, -0.72, 1.30, first="L")

    @staticmethod
    def dash(t):
        """In at a run, braking to a stop beside him at 1.5 s."""
        T, v = 1.56, 2.8
        s = T - np.clip(t, -2, T)
        d = v * s - v * 0.42 * (1 - math.exp(-s / 0.42))
        return np.array([-0.10 - 0.30 * d, 1.22 + 0.95 * d])

    def man(self, t):
        f, g = go(t, 0.08, 0.80) ** 1.35, np.clip((t - 0.78) / 0.62, 0, 1) ** 1.9
        if g <= 0:
            q = mix(self.a0, self.a1, f)
            for s in "LR":                                                  # his feet stay under him
                (p0, R0), (p1, R1) = end(self.a0, f"foot.{s}"), end(self.a1, f"foot.{s}")
                R = slerp(R0, R1, f)
                q.leg(s, lerp(p0, p1, f), (R @ -Y, R @ -Z), bend=(0, 1, 0.1) if s == "L" else (0, 1, -0.1))
            return q
        q = mix(self.a1, self.a2, float(g))
        if t > 1.40:                                                         # lands, gives a little, lies still
            k = math.exp(-(t - 1.40) * 9) * math.sin((t - 1.40) * 24)
            q.g("head", q.fk()[0][q.ix["head"]] @ rot(X, 5 * k))
        return ground(q)

    def at(self, t):
        d = go(t, 1.60, 2.50)
        r = self.w.pose(t, lean=17 - 8 * go(t, 1.2, 1.8), drop=d, bend=16 * go(t, 1.15, 1.8) + 14 * d)
        pt = self.man(t)
        G, down = r.fk()[0], 30 * go(t, 1.05, 1.60)                          # her eyes and face go down to him
        for b, k in (("neck02", 0.35), ("neck03", 0.7), ("head", 1.0)):
            r.g(b, rot(X, k * down) @ G[r.ix[b]])
        r.look(pt.world("head"))
        r.shout = 0.75 * go(t, 0.1, 0.35) * (1 - go(t, 0.9, 1.2))
        if t > 1.5:                                                          # her hands go out to him
            r0 = clone(r)
            for s, tx, ty in (("L", -0.04, 0.50), ("R", -0.34, 0.60)):
                reach(r, s, r.here([tx, ty, 0.33]), turn(*r.rest_hand(s), [0, -0.9, -0.35], [0, 0.3, -1]), bend=(0.7 if s == "L" else -0.7, -0.1, 0.6))
            r1, r = r, mix(r0, r, go(t, 1.5, 2.45))
            r.shout = r1.shout
        return dict(people=[pt, r], wall=5.9)


def rock(pt, base, t, hits, size=2.2):
    """His head rocks a little after each hit."""
    k = sum(math.exp(-(t - h) * 9) * math.sin((t - h) * 26) for h in hits if t >= h)
    for b in ("neck02", "head"):
        pt.g(b, rot(X, size * k) @ base[b])


class Check(Act):
    """She taps both his shoulders and shouts at him. Nothing."""
    length = 2.6
    move = ((0.20, 0.09, 0.34), 1.16, 16, 33), ((0.21, 0.08, 0.33), 1.06, 24, 35)
    camkw = dict(fstop=8, shift=0.03)
    TAPS = (0.42, 0.68, 0.94, 1.50, 1.76, 2.02)

    def setup(self):
        self.pt = lying("closed", arm="side")
        G, P = self.pt.fk()
        self.neck = {b: G[self.pt.ix[b]].copy() for b in ("neck02", "head")}
        self.sh = {"L": P[self.pt.ix["upperarm01.R"]], "R": P[self.pt.ix["upperarm01.L"]]}
        self.r = Person("rescuer")

    def lift(self, t):
        d = min((abs(t - h) for h in self.TAPS))
        return 0.085 * smooth(min(d / 0.12, 1)) * (1 if t < 2.05 else 1 - go(t, 2.05, 2.2)) + 0.10 * (1 - go(t, 0.0, 0.40))

    def at(self, t):
        r, x = self.r, 0.13
        r.reset()
        h = self.lift(t)
        beat = 9 * h
        dn = go(t, 0, 0.45)
        r.trunk(rot(X, 36 + 14 * dn - beat * 2), rot(X, 48 + 18 * dn - beat * 5), rot(X, 24 - 2 * dn - beat * 3) @ rot(Z, 8 - 14 * go(t, 1.05, 1.4)), hips=(x, 0.50, 0.43))
        kneel(r, 0.35, x=x)
        for s in "LR":
            top = self.sh[s] + np.array([-0.01, 0, 0.072])
            f = [0.10 if s == "L" else -0.05, -0.95, -0.22]
            r.arm(s, top + np.array([0.0, 0.085 + 0.25 * h, (0.030 if s == "L" else 0.032) + h]), (rot(X, -140 * h) @ np.array(f), rot(X, -140 * h) @ np.array([0, 0.2, -1])), bend=((0.8 if s == "L" else -0.8), -0.2, 0.3))
            r.fingers(s, {k: (16, 18, 10) for k in (2, 3, 4, 5)}, 5, (12, -12, 6, 6))
        r.look(self.pt.world("head"))
        r.shout = max(go(t, a, a + 0.12) * (1 - go(t, b, b + 0.14)) for a, b in ((0.22, 0.62), (0.80, 1.12), (1.30, 1.72), (1.88, 2.25)))
        rock(self.pt, self.neck, t, self.TAPS)
        return dict(people=[self.pt, r])


class Listen(Act):
    """Down by his mouth, watching along his chest: it doesn't rise. Then one gasp, which isn't breathing."""
    length = 3.4
    move = ((0.13, 0.03, 0.235), 0.86, -9, 10), ((0.16, 0.03, 0.235), 0.76, -3, 12)
    camkw = dict(fstop=8, shift=-0.02)
    GASP = 2.12

    def setup(self):
        self.pt = lying("closed", arm="side")
        G, P = self.pt.fk()
        self.neck = {b: G[self.pt.ix[b]].copy() for b in ("neck02", "head")}
        r = self.r = Person("rescuer")
        self.up, self.dn = (self.pose(u) for u in (0, 1))

    def pose(self, u):
        r = Person("rescuer")
        hips = lerp((0.36, 0.60, 0.455), (0.40, 0.66, 0.40), u)
        lean, chest = 34 + 34 * u, 52 + 34 * u
        r.trunk(rot(Z, -6 * u) @ rot(X, lean), rot(Z, -10 * u) @ rot(X, chest), rot(Z, -20 - 38 * u) @ rot(X, 40 + 26 * u), hips=hips)
        kneel(r, 0.38, x=0.36)
        for s, sg in (("L", 1), ("R", -1)):
            if u == 0:
                k, h = r.at(f"lowerleg01.{s}"), r.at(f"upperleg01.{s}")
                r.arm(s, k * 0.6 + h * 0.4 + np.array([0, 0.0, 0.115]), ([sg * -0.15, -0.95, -0.28], [0, 0.1, -1]), bend=(sg * -0.9, -0.3, 0.3))
            else:
                r.arm(s, ([0.60, 0.25, 0.045], [0.08, 0.56, 0.045])[s == "R"], ([-0.1 * sg, -1, -0.02], [0, 0, -1]), bend=(0.9 * sg, 0.0, 0.4))
            r.fingers(s, {k: (6, 8, 4) for k in (2, 3, 4, 5)}, 5, (10, -10, 6, 6))
        return clone(r)

    def at(self, t):
        u = (0.38 + 0.62 * go(t, -0.3, 1.45)) * (1 - 0.28 * go(t, 2.55, 3.3))
        r = mix(self.up, self.dn, u)
        kneel(r, 0.38, x=0.36)
        G, _ = r.fk()
        nod = 4.5 * math.sin(t * 2.9)
        r.g("head", rot(Z, nod) @ G[r.ix["head"]])
        r.look(self.pt.touch() if t < self.GASP + 0.25 else self.pt.world("head"))
        g = go(t, self.GASP, self.GASP + 0.22) * (1 - go(t, self.GASP + 0.42, self.GASP + 0.85))
        self.pt.local["jaw"] = rot(X, self.JAW * g)
        for b, k in (("neck02", 3), ("head", 6)):
            self.pt.g(b, rot(Y, -k * g) @ self.neck[b])
        return dict(people=[self.pt, r], gasp=g)

    JAW = 17


PHONE = dict(at=np.array((0.70, 0.02, 0.0)), turn=24)
KEYPAD = {**{str(3 * r + c + 1): (150 + 210 * c, 560 + 190 * r) for r in range(3) for c in range(3)}, "call": (360, 1330), "speaker": (360, 988)}


def on_screen(name, lift=0.0):
    """A key's place on the phone's glass, in the world."""
    x, y = KEYPAD[name]
    return PHONE["at"] + rot(Z, PHONE["turn"]) @ np.array([(x / 720 - 0.5) * 0.069, (0.5 - y / 1500) * 0.1496, 0.0105 + lift])


class Phone(Act):
    """Nine, one, one, call; then the speaker."""
    length = 3.1
    move = ((0.660, 0.075, 0.05), 0.36, 24, 48), ((0.655, 0.075, 0.05), 0.30, 30, 45)
    lens, camkw = 60, dict(fstop=5.6, focus_at=PHONE["at"].tolist())
    TAPS = ((0.42, "9"), (0.74, "1"), (0.98, "1"), (1.30, "call"), (2.08, "speaker"))

    def setup(self):
        self.pt = lying("closed", arm="side")
        self.r = Person("rescuer")

    def screen(self, t):
        n = sum(t >= a for a, _ in self.TAPS)
        s = ("dial0", "dial1", "dial2", "dial3", "ring", "phone")[n]
        if n == 4:
            s = "ring" if (t - self.TAPS[3][0]) % 0.5 < 0.3 else "ring2"
        return s

    def at(self, t):
        r, lean, hips = self.r, (58, 76.5, 46), (0.40, 0.46, 0.45)
        r.reset()
        away = 1 - go(t, 0.0, 0.34) + 0.55 * go(t, 2.36, 2.8)
        r.trunk(rot(Z, 14) @ rot(X, lean[0] - 4 * away), rot(Z, 32) @ rot(X, lean[1] - 7 * away), rot(Z, 36) @ rot(X, lean[2]), hips=hips)
        kneel(r, 0.32, x=hips[0])
        stops = [(0.0, on_screen("9", 0.07) + [0.03, 0.05, 0.03])]
        for a, k in self.TAPS:
            stops += [(a - 0.11, on_screen(k, 0.020)), (a, on_screen(k)), (a + 0.07, on_screen(k)), (a + 0.15, on_screen(k, 0.020))]
        stops += [(2.8, on_screen("speaker", 0.075) + [0.02, 0.05, 0.02])]
        tip = keys(t, *stops)
        r.fingers("L", {2: (10, 14, 8), 3: (38, 50, 26), 4: (46, 56, 28), 5: (50, 56, 28)}, 0, (24, 16, 22, 20))
        fingertip(r, "L", 2, tip, (unit([0.30, -0.80, -0.55]), [-0.25, -0.60, -0.78]), (0.9, -0.1, 0.5))
        r.arm("R", [0.20, 0.10, 0.27], ([0.1, -0.95, -0.2], [0, 0.2, -1]), bend=(-0.9, -0.2, 0.3))
        r.fingers("R", {k: (12, 16, 8) for k in (2, 3, 4, 5)}, 4, (10, -8, 6, 6))
        r.look(PHONE["at"])
        return dict(people=[self.pt, r], things=[dict(kind="phone", at=PHONE["at"].tolist(), turn=PHONE["turn"], screen=self.screen(t))])


class Call(Act):
    """She points at him: go get an AED. He turns and runs for the box on the wall."""
    length = 2.5
    move = ((0.0, 0.25, 0.70), 1.92, 6, 9), ((-0.05, 0.3, 0.72), 1.78, 0, 10)
    lens, camkw = 42, dict(fstop=8, shift=0.045)

    def setup(self):
        self.pt = lying("closed", arm="side")
        self.r = Person("rescuer")
        a, b = np.array([-0.60, 1.62]), np.array([-0.56, 3.38])

        def path(t):
            s = np.clip((t - 0.62) / 1.68, 0, 1)
            return lerp(a, b, s ** 1.55 if s < 1 else 1)
        turn_ = lambda t: keys(t, (0.45, 25.0), (1.0, 178.0))  # noqa: E731
        head = lambda t: (math.sin(math.radians(turn_(t))), -math.cos(math.radians(turn_(t))))  # noqa: E731
        self.w = Walk("bystander", path, head, 0.27, -0.27 * 1, 2.45, first="R", run=1.9)

    def at(self, t):
        r, x = self.r, 0.16
        r.reset()
        e = go(t, 0.10, 0.42)
        over = 0.06 * math.exp(-max(t - 0.42, 0) * 7) * math.sin(max(t - 0.42, 0) * 22)
        back = go(t, 1.65, 2.2)
        man = self.w.xy(t)
        tw = 1 - back * 0.75
        r.trunk(rot(Z, -8 * tw) @ rot(X, 4), rot(Z, -26 * e * tw) @ rot(X, 4 + 14 * back), rot(Z, -30 - 34 * e + 50 * back) @ rot(X, 2 + 26 * back), hips=(x, 0.42, 0.485))
        kneel(r, 0.34, x=x)
        d = unit([-1.0, 0.42, 0.10 + over])
        jab = 0.05 * sum(math.exp(-((t - c) / 0.07) ** 2) for c in (0.75, 1.15))
        r.aim_arm("R", d + np.array([0, 0, -0.06]), d + np.array([0, 0, 0.02 + jab]), (d, [0, -0.35, -1]))
        w = e * (1 - go(t, 1.65, 2.2))
        if w < 1:                                                              # up from her chest, and back down
            low = clone(r)
            low.arm("R", [0.04, 0.10, 0.62], ([0.35, -0.90, 0.1], [0.3, 0.2, -1]), bend=(0.2, -0.6, 0.6))
            r = mix(low, r, w)
        r.fingers("R", {k: tuple(lerp((14, 18, 9), POINT[k], w)) for k in POINT}, 0, (30, 22, 30, 25))
        r.arm("L", [0.13, 0.04, 0.245], ([0.05, -0.95, -0.12], [0, 0.1, -1]), bend=(0.9, -0.2, 0.2))
        r.fingers("L", {k: (12, 16, 8) for k in (2, 3, 4, 5)}, 4, (10, -8, 6, 6))
        r.look([man[0], man[1], 1.5] if back < 0.5 else self.pt.touch())
        r.shout = max(go(t, a, a + 0.1) * (1 - go(t, b, b + 0.12)) for a, b in ((0.12, 0.45), (0.62, 0.9), (1.05, 1.5)))
        b = self.w.pose(t, lean=4 + 14 * go(t, 0.7, 1.2))
        if t < 0.7:
            b.look([0.16, 0.4, 0.95])
        e = go(t, 1.75, 2.35)                                                   # reaching for the box
        if e > 0:
            c = clone(b)
            c.arm("L", b.here([-1.04, 3.74, 1.16]), (b.stand[0].T @ unit([-0.6, 0.8, 0]), b.stand[0].T @ unit([0.2, 0.1, -1])), bend=(0.3, -0.5, 0.9))
            b = mix(b, c, e)
        return dict(people=[self.pt, r, b], wall=4.0,
                    things=[dict(kind="phone", at=[0.50, -0.36, 0.0], turn=10, screen="phone"), dict(kind="cabinet", at=[-1.26, 3.95, 0.92])])


GLASS = dict(at=[0, -0.13, 1.290], r=[0.150, 0.150], soft=0.16, film=0.05, edge=0.22, cavity=1)
SPOT = dict(top=1.340, bottom=1.272)


class Where(Act):
    """Straight down on his chest: it turns to glass, the lower half of the breastbone lights up, one hand lands on it."""
    length = 3.4
    move = ((0.055, 0.005, 0.20), 0.45, 0, 62), ((0.045, 0.0, 0.20), 0.40, 0, 66)
    lens, camkw = 60, dict(fstop=16)
    LAND = 2.05

    def setup(self):
        self.pt = lying("open")
        self.push = Pusher("rescuer", self.pt, back=0.17, knees_y=0.34)
        self.r0 = self.push.pose(0.0)
        self.far = clone(self.r0)
        self.far.trunk(rot(X, 30), rot(X, 38), rot(X, 34), hips=self.r0.fk()[1][self.r0.ix["upperleg01.L"]] * 0.5 + self.r0.fk()[1][self.r0.ix["upperleg01.R"]] * 0.5)
        self.inside = None

    HOVER = {"R": [0.0, 0.135, 0.085], "L": [0.175, 0.13, 0.10]}

    def hands(self, r, t):
        w = {s: end(self.r0, f"wrist.{s}") for s in "LR"}
        off = keys(t, (0.0, [0.02, 0.24, 0.17]), (0.9, self.HOVER["R"]), (1.45, [0, 0.10, 0.075]), (self.LAND - 0.12, [0, 0.008, 0.03]), (self.LAND, [0, 0, 0]))
        tilt = 12 * (1 - go(t, 1.5, self.LAND))
        reach(r, "R", w["R"][0] + off, rot(X, tilt) @ w["R"][1], bend=(-0.6, -0.5, 0.4))
        sway = 0.012 * math.sin(t * 2.1)
        reach(r, "L", w["L"][0] + np.array(self.HOVER["L"]) + [sway, 0.05 * (1 - go(t, 0, 1.2)), sway], rot(X, 12) @ w["L"][1], bend=(0.6, -0.5, 0.4))
        c = go(t, 1.6, 2.2)
        interlock(r, "R")
        lock = dict(r.local)
        r.fingers("R", {k: (4, 8, 4) for k in (2, 3, 4, 5)}, 3, (6, -10, 4, 4))
        for b in [b for b in lock if b.startswith("finger") and b.endswith(".R")]:
            r.local[b] = slerp(r.local[b], lock[b], c)
        r.fingers("L", {k: (14, 18, 10) for k in (2, 3, 4, 5)}, 4, (8, -4, 8, 8))

    def at(self, t):
        r = mix(self.far, self.r0, go(t, 0.0, 1.9))
        kneel(r, 0.34)
        self.hands(r, t)
        r.look(self.pt.touch())
        if self.inside is None:
            self.pt.push = 0.0
            self.inside = insides(self.pt)
        o = max(go(t, 0.0, 0.55), 0.04)
        glow = go(t, 0.45, 0.9) * (1.0 + 0.45 * math.sin((t - 0.6) * 2 * math.pi / 0.62))
        return dict(people=[self.pt, r], insides=self.inside, window=GLASS | dict(r=[round(0.150 * o if o > 0.08 else 1e-4, 4)] * 2), target=round(max(glow, 0.0), 3), spot_rest=SPOT)


class Both(Act):
    """The second hand comes down on the first and the fingers lock."""
    length = 2.1
    move = ((0.02, -0.015, 0.25), 0.36, -26, 47), ((0.015, -0.025, 0.25), 0.29, -34, 42)
    lens, camkw = 60, dict(fstop=16)
    LAND, LOCK = 0.62, 1.15

    def setup(self):
        self.pt = lying("open")
        self.push = Pusher("rescuer", self.pt, back=0.17, knees_y=0.34)
        self.r0 = self.push.pose(0.0)
        self.inside = None

    def at(self, t):
        r = clone(self.r0)
        p, R = end(self.r0, "wrist.L")
        off = keys(t, (-0.2, [0.13, 0.12, 0.12]), (self.LAND - 0.1, [0.004, 0.012, 0.035]), (self.LAND, [0, 0, 0.0]))
        k = go(t, 0.1, self.LAND)
        reach(r, "L", p + off, rot(X, 10 * (1 - k)) @ R, bend=(0.6, -0.5, 0.4))
        interlock(r, "R")
        lock = dict(r.local)
        r.fingers("L", {q: (2, 5, 3) for q in (2, 3, 4, 5)}, {2: -11, 3: -2.5, 4: 5, 5: 15}, (6, -10, 6, 6))
        c = go(t, self.LAND + 0.05, self.LOCK)
        pull = go(t, self.LOCK + 0.05, self.LOCK + 0.4)                        # and draw the lower fingers up off the ribs
        for b in [b for b in lock if b.startswith("finger") and b.endswith(".L")]:
            r.local[b] = slerp(r.local[b], lock[b], c)
        r.fingers("R", {q: (v[0] - 9 * pull, v[1], v[2]) for q, v in {2: (-6, 4, 2), 3: (-8, 5, 2), 4: (-8, 5, 2), 5: (-6, 5, 2)}.items()}, {2: -13, 3: -3, 4: 6, 5: 18}, (6, -16, 2, 2))
        r.look(self.pt.touch())
        if self.inside is None:
            self.pt.push = 0.0
            self.inside = insides(self.pt)
        return dict(people=[self.pt, r], insides=self.inside, window=GLASS, target=round(1 - go(t, 0.3, 1.0), 3), spot_rest=SPOT)


class Push(Act):
    """From beyond his head: she comes up over her hands, arms lock straight, and the pushing starts."""
    length = 1.4 + 3 * BEAT
    move = ((0.0, 0.17, 0.42), 1.46, 90, 17), ((0.0, 0.14, 0.41), 1.36, 84, 18)
    camkw = dict(fstop=8, shift=0.035)
    START = 1.4
    shirt = "open"

    def setup(self):
        self.pt = lying("open")
        self.push = Pusher("rescuer", self.pt)
        back = Pusher("rescuer", self.pt, back=0.24)
        self.low = back.pose(0.0)
        self.top = self.push.pose(0.0)

    def down(self, t):
        return float(amount(t - self.START)) if t >= self.START else 0.0

    def at(self, t):
        a = self.pt.push = self.down(t)
        f = go(t, 0.10, 1.15)
        if f < 1:
            r = mix(self.low, self.top, f)
            kneel(r, 0.30)
            for s in "LR":
                reach(r, s, *end(self.top, f"wrist.{s}"))
        else:
            r = self.push.pose(a)
        r.look(self.pt.touch())
        return dict(people=[self.pt, r], wall=4.6, wall_turn=90)


class Depth(Push):
    """Close on the hands: two inches down, all the way back up."""
    length = 6 * BEAT
    START = 0.0
    move = ((0.0, 0.06, 0.255), 0.62, 74, 13), ((0.0, 0.05, 0.25), 0.56, 67, 14)
    camkw = dict(fstop=8, shift=-0.01)

    def setup(self):
        self.pt = lying("open")
        self.push = Pusher("rescuer", self.pt)

    def at(self, t):
        a = self.pt.push = self.down(t)
        r = self.push.pose(a)
        r.look(self.pt.touch())
        return dict(people=[self.pt, r], wall=4.6, wall_turn=70)


class Inside(Depth):
    """The same push with his body turned to glass: the breastbone goes down towards the heart, blood moves on to the brain."""
    length = 5 * BEAT
    move = ((0.19, 0.0, 0.25), 0.80, -4, 9), ((0.20, 0.0, 0.25), 0.72, 5, 9)
    lens, camkw = 60, dict(fstop=11, shift=-0.05)

    def at(self, t):
        a = self.pt.push = self.down(t)
        r = self.push.pose(a)
        r.look(self.pt.touch())
        n, c = divmod(t / BEAT, 1.0)
        flow = 0.050 * (n + smooth(c / 0.55))                                  # the blood goes on with every push down, then waits
        return dict(people=[self.pt, r], insides=insides(self.pt, brain=True, lungs=False, ribs="r"), blood=bloodway(self.pt), squeeze=round(a, 3),
                    flow=round(float(flow), 5), faint=0.16, lit_brain=round(0.55 + 0.6 * math.exp(-((c - 0.6) / 0.22) ** 2), 3), no_arms=1,
                    window=dict(at=[0, -0.13, 1.42], r=[0.6, 0.40], soft=0.12, film=0.03, edge=0.24, back=9), bald=["patient"],
                    hide=["patient.suit"] + [f"patient.{k}" for k in ("eyes", "teeth", "tongue", "brows", "lashes", "hair")])


class Along(Depth):
    """She pushes and counts, looking at us. (The beat is the shot's own clock: pushes land every 60/110 s.)"""
    length = 16 * BEAT
    CUT = 10 * BEAT                                                             # half way through the count, the other side
    move = ((0.05, 0, 0.32), 1.18, -9, 8), ((0.05, 0, 0.31), 1.04, 4, 11)
    move2 = ((-0.02, 0.10, 0.35), 1.12, 38, 20), ((-0.02, 0.10, 0.35), 1.02, 48, 16)
    camkw = dict(fstop=8, shift=0.05)

    def cam(self, t):
        first = t < self.CUT
        u = t / self.CUT if first else (t - self.CUT) / (self.length - self.CUT)
        a, b = self.move if first else self.move2
        return shot(tuple(lerp(a[0], b[0], u)), *(float(lerp(a[i], b[i], u)) for i in (1, 2, 3)), self.lens, **self.camkw)

    def at(self, t):
        a = self.pt.push = self.down(t)
        r = self.push.pose(a)
        G, _ = r.fk()
        up = go(t, 0.1, 0.5)
        for b, k in (("neck02", 0.35), ("neck03", 0.7), ("head", 1.0)):         # her face lifts to the camera, nodding the beat
            i = r.ix[b]
            r.g(b, rot(X, -k * (34 * up - 5 * a)) @ G[i])
        r.look([0.0, -1.6, 0.9])
        c = (t / BEAT) % 1.0
        r.shout = 0.55 * math.exp(-((c - 0.30) / 0.16) ** 2) if t > 4 * BEAT - 0.05 else 0.0
        return dict(people=[self.pt, r])


def kneeling(p, x, y, face, lean=14, chest=30, head=28, hips=(0, 0.17, 0.465), turn_=0):
    """Upright on both knees at (x, y)."""
    p.reset()
    p.put(x, y, face)
    p.trunk(rot(X, lean), rot(Z, turn_) @ rot(X, chest), rot(Z, turn_) @ rot(X, head), hips=hips)
    kneel(p, 0.0)
    return p


AED = dict(at=np.array((0.72, -0.30, 0.0)), turn=8)


def on_aed(q, base=None, tilt=0.0):
    b = AED if base is None else base
    return np.asarray(b["at"]) + rot(Z, b["turn"]) @ rot(X, tilt) @ np.asarray(q, float)


class Arrive(Act):
    """He sets the AED down beside them, opens it and turns it on. She hasn't stopped pushing."""
    length = 6 * BEAT
    move = ((0.66, -0.08, 0.36), 1.52, -14, 20), ((0.71, -0.12, 0.31), 1.30, -20, 25)
    camkw = dict(fstop=8, shift=0.03)
    OPEN, ON = (0.95, 1.50), 1.95

    def setup(self):
        self.pt = lying("open", arm="side")
        self.pt.spread = 1.32
        self.push = Pusher("rescuer", self.pt)
        self.b = Person("bystander")

    def lid(self, t):
        return 180 - 62 * go(t, *self.OPEN)

    def at(self, t):
        a = self.pt.push = float(amount(t))
        r = self.push.pose(a)
        r.look(self.pt.touch())
        up = np.array([0.10, 0.02, 0.34]) * (1 - go(t, 0.0, 0.55))
        box = dict(at=AED["at"] + up, turn=AED["turn"])
        b = self.b
        sit = 1 - go(t, 0.0, 0.6)
        kneeling(b, 1.24, -0.22, (-1, -0.12), lean=22 - 6 * sit, chest=52 - 20 * sit, head=44 - 10 * sit, hips=(0, 0.17 - 0.02 * sit, 0.462))
        hold = 1 - go(t, 0.55, 0.80)
        L = rot(X, self.lid(t))
        edge = np.array([-0.02, 0.121, 0.080]) + L @ np.array([0.09, 0.225, -0.020])
        wR = on_aed([0.150, 0.03, 0.115], box)                                   # right hand (his far side from us): carrying, then the lid
        lidhand = on_aed(edge + [0.075, -0.02, 0.045], box)
        rest_ = on_aed([0.24, 0.10, 0.13], box)
        w = go(t, 0.62, 0.92)
        pos = lerp(lerp(wR, lidhand, w), rest_, go(t, 1.55, 1.85))
        b.arm("R", b.here(pos), (b.stand[0].T @ unit([-0.75, -0.1, -0.60 + 0.35 * w]), b.stand[0].T @ unit([-0.45, 0.1 - 0.2 * w, -0.85])), bend=(-0.8, 0.0, 0.4))
        b.fingers("R", {k: (28, 34, 16) for k in (2, 3, 4, 5)}, 3, (26, 6, 14, 12))
        btn = on_aed([0.001, -0.066, 0.078], box)                                  # the green power button
        car = on_aed([0.150, -0.07, 0.115], box)
        home = on_aed([0.24, -0.12, 0.17], box)
        d = b.stand[0].T @ unit([-0.70, 0.05, -0.70])
        n = b.stand[0].T @ unit([-0.60, 0.0, -0.75])
        press = go(t, 1.35, self.ON) * (1 - go(t, self.ON + 0.15, self.ON + 0.6))
        flat = {k: (28, 34, 16) for k in (2, 3, 4, 5)}
        b.fingers("L", flat, 1, (24, 10, 16, 14))
        b.arm("L", b.here(lerp(car, home, go(t, 0.7, 1.1))), (d, n), bend=(0.8, 0.0, 0.4))
        if press > 0:
            c = clone(b)
            c.fingers("L", {2: (8, 12, 8), 3: (44, 56, 30), 4: (52, 60, 30), 5: (54, 60, 30)}, 1, (24, 10, 16, 14))
            fingertip(c, "L", 2, b.here(btn), (d, n), (0.8, 0.0, 0.4))
            b = mix(b, c, press)
        b.look(AED["at"])
        return dict(people=[self.pt, r, b], hold=hold,
                    things=[dict(kind="aed", at=np.round(box["at"], 5).tolist(), turn=box["turn"], lid=round(self.lid(t), 3), lit=1 if t >= self.ON else 0)])


class Pads(Act):
    """Close on his bare chest: one pad is on under the right collarbone, the other goes on his left side. She keeps pushing."""
    length = 4 * BEAT
    move = ((0.04, -0.05, 0.22), 0.72, -24, 46), ((0.04, -0.05, 0.22), 0.62, -31, 43)
    camkw = dict(fstop=11, shift=0.0)
    ON = 0.95

    def setup(self):
        self.pt = lying("open", arm="side")
        self.pt.spread = 1.32
        self.push = Pusher("rescuer", self.pt)
        self.b = Person("bystander")

    def at(self, t):
        from .cpr_shots import pads
        a = self.pt.push = float(amount(t))
        r = self.push.pose(a)
        r.look(self.pt.touch())
        q = pads(self.pt)
        b = self.b
        b.reset()
        b.put(0.60, -0.40, (-1, 0.60))
        ease = go(t, 0.0, self.ON)
        ln = 60 + 15 * ease
        b.trunk(rot(X, ln * 0.55), rot(Z, -25) @ rot(X, ln), rot(Z, -10) @ rot(X, ln * 0.7), hips=(0, 0.20, 0.34 + 0.05 * (1 - ease)))
        kneel(b, 0.06, spread=0.16)
        k, h = b.at("lowerleg01.R"), b.at("upperleg01.R")
        b.arm("R", k * 0.55 + h * 0.45 + np.array([0, 0.0, 0.115]), ([0.15, -0.95, -0.28], [0, 0.1, -1]), bend=(-0.9, -0.3, 0.3))
        b.fingers("R", LOOSE, 3, (12, 4, 8, 8))
        k = 1 - go(t, 0.15, self.ON)
        off = np.array([0.13, -0.14, 0.17]) * k
        away = go(t, self.ON + 0.40, self.ON + 0.85)
        c, n = q["left"]["center"], q["left"]["out"]
        c = c + off + np.array([0.15, -0.05, 0.12]) * away
        d = unit(np.array([-0.95, 0.22, -0.10]) - n * 0.10)
        b.fingers("L", {k_: (6, 8, 5) for k_ in (2, 3, 4, 5)}, 3, (6, -10, 4, 4))
        press = 0.004 * go(t, self.ON, self.ON + 0.15) * (1 - go(t, self.ON + 0.25, self.ON + 0.4))
        b.arm("L", b.here(c + n * (0.034 - press) - d * 0.118), (b.stand[0].T @ d, b.stand[0].T @ unit(-n + 0.25 * d)), bend=(0.8, 0.0, 0.5))
        fly = {"left": off}
        b.look(self.pt.touch())
        return dict(people=[self.pt, r, b], things=[dict(kind="pads", lit=0.0)], fly={k: v.round(5).tolist() for k, v in fly.items()},
                    box=dict(at=AED["at"].tolist(), turn=AED["turn"]))


WAYS = {"right": ((0.10, 0.0), (0.105, -0.17), (0.22, -0.31), (0.50, -0.27), (0.62, -0.12)), "left": ((0.10, -0.23), (0.30, -0.36), (0.56, -0.31), (0.68, -0.15))}


class Shock(Act):
    """Hands off, the button, the shock, and straight back to pushing."""
    length = 2.0 + 2.6 * BEAT
    move = ((0.36, 0.03, 0.43), 1.72, -12, 28), ((0.35, 0.03, 0.43), 1.64, -5, 30)
    lens, camkw = 40, dict(fstop=8, shift=0.10)
    HIT, BACK = 1.32, 2.0

    def setup(self):
        self.pt = lying("open", arm="side")
        self.pt.spread = 1.32
        self.push = Pusher("rescuer", self.pt)
        self.b = Person("bystander")
        self.T = self.pt.T.copy()
        r = clone(self.push.pose(0.0))                                           # sitting up off him, palms out
        r.trunk(rot(X, 2), rot(X, 8), rot(X, 30), hips=(0, 0.60, 0.46))
        kneel(r, 0.30)
        for s, q in (("L", 1), ("R", -1)):
            sh = r.at(f"upperarm01.{s}")
            r.arm(s, sh + np.array([q * 0.12, -0.26, 0.10]), ([q * 0.12, -0.10, 1], [q * -0.12, -1, -0.06]), bend=(q * -0.2, -0.4, 1))
            r.fingers(s, {k: (6, 8, 5) for k in (2, 3, 4, 5)}, 6, (4, -14, 2, 2))
        self.off = clone(r)
        self.box = dict(at=np.array((0.78, 0.00, 0.0)), turn=6)
        b = self.b
        for ln in (10, 44):
            kneeling(b, 0.80, 0.42, (-0.12, -1), lean=ln * 0.75, chest=ln * 1.55, head=26 + 22 * (ln > 10), hips=(0, 0.17, 0.462))
            for s, q in (("L", 1), ("R", -1)):
                sh = b.at(f"upperarm01.{s}")
                b.arm(s, sh + np.array([q * 0.12, -0.26, 0.06]), ([q * 0.12, -0.10, 1], [q * -0.12, -1, -0.06]), bend=(q * -0.2, -0.4, 1))
                b.fingers(s, {k: (6, 8, 5) for k in (2, 3, 4, 5)}, 6, (4, -14, 2, 2))
            if ln == 10:
                self.sit = clone(b)
        b.fingers("R", {2: (8, 12, 8), 3: (44, 56, 30), 4: (52, 60, 30), 5: (54, 60, 30)}, 0, (24, 10, 16, 14))
        fingertip(b, "R", 2, b.here(on_aed([0.078, -0.066, 0.087], self.box)), (b.stand[0].T @ unit([0.15, -0.62, -0.76]), b.stand[0].T @ unit([0.1, 0.55, -0.72])), (-0.8, 0.0, 0.4))
        self.lean = clone(b)

    def at(self, t):
        a = 0.0
        if t < BEAT:
            a = float(amount(t))
        if t >= self.BACK:
            a = float(amount(t - self.BACK))
        self.pt.push = a
        f = go(t, 0.50, 0.98) * (1 - go(t, 1.52, self.BACK))
        r = mix(self.push.pose(a), self.off, f)
        if 0 < f < 1:
            kneel(r, 0.30)
        r.look(self.pt.touch())
        jolt = 0.012 * math.exp(-max(t - self.HIT, 0) * 9) * abs(math.sin((t - self.HIT) * 26)) if t >= self.HIT else 0.0
        self.pt.T = self.T + np.array([0, 0, jolt])
        press = go(t, 0.72, self.HIT - 0.06) * (1 - go(t, self.HIT + 0.12, self.HIT + 0.55))
        b = mix(self.sit, self.lean, press)
        kneel(b, 0.0)
        b.look(self.box["at"] if press > 0.3 else self.pt.touch())
        hot = float(go(t, self.HIT - 0.02, self.HIT + 0.03) * (1 - go(t, self.HIT + 0.25, self.HIT + 0.45)))
        return dict(people=[self.pt, r, b], shock=round(hot, 3), ways=WAYS,
                    things=[dict(kind="aed", at=self.box["at"].tolist(), turn=self.box["turn"], shock=1 if (t % 0.3 < 0.18 and t < self.HIT) or hot > 0.2 else 0, lid=118, lit=1),
                            dict(kind="pads", lit=round(hot, 3))])


def beacon(t):
    """How bright the red and the blue lights are: they take turns, about two flashes a second."""
    c = (t / 0.5) % 1.0
    f = lambda q: float(math.exp(-(((q + 0.5) % 1.0 - 0.5) / 0.16) ** 2))  # noqa: E731
    return round(0.12 + 0.88 * f(c - 0.25), 3), round(0.12 + 0.88 * f(c - 0.75), 3)


class Swap(Act):
    """She lifts off and shuffles aside as he shuffles in, and he takes over the pushing."""
    length = 2 * BEAT + 1.15 + 3 * BEAT
    move = ((0.05, 0.22, 0.51), 1.74, -10, 16), ((0.05, 0.22, 0.51), 1.64, -2, 18)
    camkw = dict(fstop=8, shift=0.06)
    GO, IN = 2 * BEAT, 2 * BEAT + 1.15
    lamps, far = 0.45, 0.58

    def setup(self):
        self.pt = lying("open", arm="side")
        self.pt.spread = 1.32
        self.her, self.him = Pusher("rescuer", self.pt), Pusher("bystander", self.pt)
        r = Person("rescuer")
        r.trunk(rot(X, 6), rot(X, 22), rot(X, 26), hips=(0, 0.78, 0.40))
        kneel(r, 0.48)
        for s, q in (("L", 1), ("R", -1)):
            k, h = r.at(f"lowerleg01.{s}"), r.at(f"upperleg01.{s}")
            r.arm(s, k * 0.55 + h * 0.45 + np.array([0, 0.0, 0.105]), ([q * -0.15, -0.95, -0.28], [0, 0.1, -1]), bend=(q * -0.9, -0.3, 0.3))
            r.fingers(s, LOOSE, 3, (12, 4, 8, 8))
        self.rest_ = clone(r)
        b = Person("bystander")
        b.trunk(rot(X, 8), rot(X, 24), rot(X, 30), hips=(0, 0.52, 0.45))
        kneel(b, 0.30)
        for s, q in (("L", 1), ("R", -1)):
            sh = b.at(f"upperarm01.{s}")
            b.arm(s, sh + np.array([-q * 0.08, -0.34, -0.30]), ([q * -0.35, -0.9, -0.2], [0, 0.1, -1]), bend=(q * -0.9, -0.3, 0.3))
            b.fingers(s, {k: (10, 14, 8) for k in (2, 3, 4, 5)}, 4, (8, -6, 6, 6))
        self.wait = clone(b)

    def shuffle(self, p, x0, x1, u, mirror=1):
        """Move p sideways from x0 to x1 in three little steps of each knee."""
        n = 3
        lead, trail = ("L", "R") if x1 > x0 else ("R", "L")
        pos, lift = {}, {}
        for s, late in ((lead, 0.0), (trail, 0.5)):
            v = np.clip(u * (n + 0.5) - late, 0, n)
            k = min(int(v), n - 1)
            c = np.clip((v - k) / 0.5, 0, 1)
            pos[s] = x0 + (x1 - x0) * (k + smooth(c)) / n
            lift[s] = 0.035 * math.sin(math.pi * c) if 0 < c < 1 else 0.0
        c = 0.5 * (pos["L"] + pos["R"])
        p.T = p.T + np.array([c, 0, 0.0])
        return (pos["L"], pos["R"]), (lift["L"], lift["R"]), c

    def at(self, t, stay=False):
        hers = t < self.GO
        a = float(amount(t)) if hers else float(amount(t - self.IN)) if t >= self.IN else 0.0
        self.pt.push = a
        u = go(t, self.GO + 0.10, self.IN - 0.12)
        m = go(t, self.GO, self.GO + 0.5)
        r = mix(self.her.pose(a if hers else 0.0), self.rest_, m)
        x, l, _ = self.shuffle(r, 0.0, -self.far, float(np.clip((u - 0.25) / 0.75, 0, 1)))
        if t >= self.GO:
            yk = go(u, 0.0, 0.32)
            hop = 0.03 * math.sin(math.pi * yk)
            r.T = r.T + np.array([0, 0.18 * (yk - m), 0])
            knees_at(r, x, 0.30 + 0.18 * yk, None, (l[0] + hop, l[1] + hop))
            r.stand = (rot(Z, 0), np.zeros(3))
        breathe = math.sin(t * 5.2) * go(t, self.IN - 0.2, self.IN)                 # out of breath, watching him work
        G, _ = r.fk()
        if m >= 1:
            for b_, k in (("spine02", 1.0), ("spine01", 1.4)):
                r.g(b_, rot(X, -k * breathe) @ G[r.ix[b_]])
        g = go(t, self.IN - 0.55, self.IN - 0.02)
        b = mix(self.wait, self.him.pose(a), g)
        x, l, c = self.shuffle(b, self.far, 0.0, u)
        if t < self.IN:
            knees_at(b, x, 0.30, None, l)
        if 0 < g < 1:                                                              # his hands come down on the spot from above
            q = clone(b)
            for s in "LR":
                p1, R1 = end(self.him.poses[0], f"wrist.{s}")
                p0, R0 = end(b, f"wrist.{s}")
                k = go(g, 0.55, 1.0)
                q.arm(s, lerp(p0, p1, k) + [0, 0, 0.04 * math.sin(math.pi * k)], slerp(R0, R1, k), bend=ELBOW[s])
            b = mix(b, q, go(g, 0.0, 0.6))                                          # (his elbows turn over on the way, not at once)
        r.look(self.pt.touch())
        b.look(self.pt.touch())
        red, blue = beacon(t + 0.1)
        return dict(people=[self.pt, r, b], things=[dict(kind="pads", lit=0.0), dict(kind="aed", at=[0.58, -0.44, 0.0], turn=16, lid=118, lit=1), dict(kind="wash", red=round(red * self.lamps, 3), blue=round(blue * self.lamps, 3))],
                    wall=4.6)


class Help(Act):
    """He keeps pushing until the paramedic is there, through the doors with the ambulance lights behind."""
    length = 2.35
    move = ((-0.02, 0.35, 0.62), 2.02, -6, 10), ((0.0, 0.32, 0.56), 1.90, 0, 13)
    camkw = dict(fstop=5.6, shift=0.07)
    far = 0.58

    def setup(self):
        self.pt = lying("open", arm="side")
        self.pt.spread = 1.32
        self.him = Pusher("bystander", self.pt)
        r = Person("rescuer")
        r.trunk(rot(X, 6), rot(X, 22), rot(X, 26), hips=(-self.far, 0.78, 0.40))
        kneel(r, 0.48, x=-self.far)
        for q_, q in (("L", 1), ("R", -1)):
            k, h = r.at(f"lowerleg01.{q_}"), r.at(f"upperleg01.{q_}")
            r.arm(q_, k * 0.55 + h * 0.45 + np.array([0, 0.0, 0.105]), ([q * -0.15, -0.95, -0.28], [0, 0.1, -1]), bend=(q * -0.9, -0.3, 0.3))
            r.fingers(q_, LOOSE, 3, (12, 4, 8, 8))
        self.r0 = clone(r)
        self.w = Walk("medic", self.come, lambda t: (-0.16 - 0.3 * go(t, 1.2, 1.7), -1), 0.30, -0.6, 1.62, first="R", run=2.4)

    @staticmethod
    def come(t):
        T, v = 1.75, 2.3
        s = T - np.clip(t, -2, T)
        d = v * s - v * 0.40 * (1 - math.exp(-s / 0.40))
        return np.array([0.60 + 0.17 * d, 0.98 + 0.98 * d])

    def at(self, t):
        a = self.pt.push = float(amount(t))
        b = self.him.pose(a)
        b.look(self.pt.touch())
        r = clone(self.r0)
        G, _ = r.fk()
        up = go(t, 0.25, 0.7)
        for k, w in (("spine02", 0.15), ("spine01", 0.3), ("neck02", 0.6), ("head", 1.0)):     # she looks round to the medic, a hand up
            r.g(k, rot(Z, 58 * w * up) @ rot(X, -20 * w * up) @ G[r.ix[k]])
        sh = r.at("upperarm01.R")
        wave = 14 * math.sin((t - 0.6) * 11) * go(t, 0.55, 0.75) * (1 - go(t, 1.6, 1.9))
        c = clone(r)
        c.arm("R", sh + [-0.16, -0.06, 0.40], turn(*r.rest_hand("R"), rot(Y, wave) @ np.array([-0.15, 0.1, 1]), [0.1, 1, 0.1]), bend=(0.2, 0.1, 1))
        c.fingers("R", {k: (4, 6, 4) for k in LOOSE}, 5, (8, -6, 6, 6))
        r = mix(r, c, go(t, 0.25, 0.70) * (1 - go(t, 1.70, 2.2)))
        kneel(r, 0.48, x=-self.far)
        d = go(t, 1.75, 2.35)
        m = self.w.pose(t, lean=12 - 4 * go(t, 1.2, 1.7), drop=0.62 * d, bend=22 * d, arms=0.85)
        # the bag hangs from his right hand
        sh = m.at("upperarm01.R")
        q = m.here([*(m.world("root")[:2]), 0])
        hang = sh + np.array([-0.10, -0.02 - 0.12 * d, -0.50 + 0.015 * math.sin(t * 21)])
        hang[2] = max(hang[2], 0.40)
        m.arm("R", hang, ([-0.05, -0.05, -1], [1, 0, 0]), bend=(-0.2, -1, 0.2))
        m.fingers("R", {k: (62, 70, 40) for k in (2, 3, 4, 5)}, 0, (30, 20, 30, 20))
        m.look([0, 0, 0.3])
        G, P = m.fk()
        grip = m.stand[0] @ P[m.ix["finger3-2.R"]] + m.stand[1]
        red, blue = beacon(t)
        turn_ = math.degrees(math.atan2(m.stand[0][1, 0], m.stand[0][0, 0]))
        return dict(people=[self.pt, b, r, m], wall=9.0,
                    things=[dict(kind="pads", lit=0.0), dict(kind="aed", at=[0.58, -0.44, 0.0], turn=16, lid=118, lit=1), dict(kind="wash", red=red, blue=blue),
                            dict(kind="doors", at=[1.14, 4.35, 0.0], red=red, blue=blue), dict(kind="bag", at=np.round(grip, 5).tolist(), turn=round(turn_ + 90, 2), swing=round(6 * math.sin(t * 10.5) * (1 - d), 2))],
                    light=dict(key=125, world=0.15))


# --- where the drawn marks go -------------------------------------------------------------------------------------------------
def marks(act, sc, t):
    """World points the labels, arrows and rings hang on, by name (a point or a line of points)."""
    from .cpr_shots import pads, ride
    ps = {p.who: p for p in sc["people"]}
    pt, r = ps["patient"], ps.get("rescuer")
    G, P = pt.fk()
    w = lambda p, b: p.stand[0] @ p.at(b) + p.stand[1]  # noqa: E731
    mouth = lambda p: p.stand[0] @ (P2[p.ix["head"]] + G2[p.ix["head"]] @ np.array([0, -0.105, 0.03])) + p.stand[1]  # noqa: E731
    k = {}
    if r is not None:
        G2, P2 = r.fk()
        k["mouth"] = mouth(r)
        k["hands"] = 0.5 * (w(r, "finger3-1.L") + w(r, "finger3-1.R"))
        for s in "LR":
            k["wrist" + s], k["elbow" + s], k["shoulder" + s] = w(r, f"wrist.{s}"), w(r, f"lowerarm01.{s}"), w(r, f"upperarm01.{s}")
    k["him"] = pt.stand[0] @ (P[pt.ix["head"]] + G[pt.ix["head"]] @ np.array([0, -0.05, 0.05])) + pt.stand[1]
    now, k["touch"] = pt.push, pt.touch()
    pt.push = 0.0
    k["top"] = pt.touch()
    pt.push = now
    k["low"] = k["top"] - np.array([0, 0, 0.055])
    for s in "LR":
        k["his" + s] = w(pt, f"upperarm01.{s}") + np.array([0, 0, 0.07])
    k["chest"] = [w_ for w_ in ride(pt, np.array([[0.0, pt.spot[1] - 0.004 + 0.03 * max(0, (z - 1.36) / 0.07), z] for z in np.linspace(1.14, 1.42, 15)]))]
    if sc.get("spot_rest"):
        q, a, zt, zb = sc["spot_rest"], 0.026, sc["spot_rest"]["top"], sc["spot_rest"]["bottom"] - 0.008
        loop = [(a * math.cos(u), zt - a + a * math.sin(u)) for u in np.linspace(0, math.pi, 16)] + [(a * math.cos(u), zb + a + a * math.sin(u)) for u in np.linspace(math.pi, 2 * math.pi, 16)]
        k["ring"] = list(ride(pt, np.array([[x, pt.spot[1] + 0.012, z] for x, z in loop + loop[:1]])))
        k["spot"] = ride(pt, np.array([[0.0, pt.spot[1] + 0.012, 1.302]]))[0]
        k["spot_end"] = ride(pt, np.array([[0.0, pt.spot[1] + 0.012, zt - 0.004]]))[0]
    if sc.get("blood"):
        k["heart"] = ride(pt, np.array([[0.045, -0.045, 1.275]]))[0]
        k["brain"] = ride(pt, np.array([[0.03, 0.02, 1.66]]))[0]
    if any(q["kind"] == "pads" for q in sc.get("things", [])):
        for side, q in pads(pt).items():
            k["pad_" + side] = q["center"] + np.array(sc.get("fly", {}).get(side, (0, 0, 0)))
    for q in sc.get("things", []):
        if q["kind"] == "phone":
            for n, x, y in (("a", -0.045, 0.03), ("b", 0.045, -0.055), ("bottom", 0, -0.078), ("mid", 0, 0)):
                k["phone_" + n] = np.array(q["at"]) + rot(Z, q["turn"]) @ np.array([x, y, 0.012])
        if q["kind"] == "aed":
            k["aed"] = np.array(q["at"]) + np.array([0, 0, 0.08])
            k["button"] = np.array(q["at"]) + rot(Z, q["turn"]) @ np.array([0.078, -0.066, 0.087])
            k["power"] = np.array(q["at"]) + rot(Z, q["turn"]) @ np.array([0.001, -0.066, 0.078])
        if q["kind"] == "cabinet":
            k["box"] = np.array(q["at"]) + np.array([0, -0.1, 0.22])
            k["sign"] = np.array(q["at"]) + np.array([0, -0.02, 0.74])
    for who in ("rescuer", "bystander", "medic"):
        if who in ps:
            k["head_" + who] = w(ps[who], "head") + np.array([0, 0, 0.10])
    if "bystander" in ps:
        for s in "LR":
            k["bwrist" + s] = w(ps["bystander"], f"wrist.{s}")
    if isinstance(act, Phone):
        i = r.ix["finger2-3.L"]
        k["tip"] = P2[i] + G2[i] @ (r.tail[i] - r.head[i])
    return k


ACTS = {"0": Hook, "1": Check, "1b": Listen, "2a": Phone, "2": Call, "3a": Where, "3": Both, "4": Push, "4c": Depth, "4b": Inside,
        "5": Along, "6a": Arrive, "6b": Pads, "6": Shock, "7": Swap, "7b": Help}


def scene(act, t):
    sc = act.at(t)
    sc["cam"] = act.cam(t)
    return sc


def count(act):
    return int(round(act.length * FPS))


# --- quick looks --------------------------------------------------------------------------------------------------------
def look(folder, *names, n=8, w=300):
    from PIL import Image
    from .cpr_shots import quick
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for k in names or ACTS:
        act = ACTS[k]()
        ims = []
        for t in np.linspace(0, act.length - 1 / FPS, n):
            ims.append(Image.fromarray(np.asarray(quick(scene(act, float(t)), w=w * 2, h=w * 32 // 9))).convert("RGB").resize((w, w * 16 // 9)))
        out = Image.new("RGB", ((w + 6) * n, w * 16 // 9))
        for i, im in enumerate(ims):
            out.paste(im, (i * (w + 6), 0))
        out.save(folder / f"act_{k}.jpg", quality=88)
        print(k, flush=True)


HOLD, FALL = 12, 36                        # frames the shirt gets to settle, and to follow the body from standing


def cloth(name, folder):
    """The bodies of everyone in a T-shirt, frame by frame, for render/cpr_cloth.py; returns its jobs."""
    act = ACTS[name]()
    seq = {}
    for i in range(count(act)):
        for p in act.at(i / FPS)["people"]:
            if p.who in TEES:
                seq.setdefault(p.who, []).append(clone(p))
    jobs = []
    for who, q in seq.items():
        f = Path(folder) / f"cloth_{name}_{who}.npz"
        cloth_job(q[0], f, frames=FALL, after=[q[0]] * HOLD + q)
        jobs.append(dict(**{"in": str(f)}, out=str(OUT / f"tees_{name}_{who}.npz"), settle=1, keep=FALL + HOLD + 1))
    j = Path(folder) / f"cloth_{name}.json"
    j.write_text(json.dumps(jobs))
    print(j, count(act), "frames", flush=True)


def draft(name, folder, every=1, first=0, step=1):
    """exports(), but plain gray pictures from the graphics card instead of files for Blender: for checking movement and timing."""
    from .cpr_shots import quick
    exports(name, folder, every, first, step, lambda sc, f: quick(sc, str(f.with_suffix(".png"))))


def exports(name, folder, every=1, first=0, step=1, draw=None):
    """Frames first, first + every * step, ... of a shot, and where its marks are on screen (marks/NNN.json, 1080 x 1920)."""
    from .cpr_stills import View
    folder = Path(folder) / name
    folder.mkdir(parents=True, exist_ok=True)
    act = ACTS[name]()
    tees = {}
    for who in TEES:
        f = OUT / f"tees_{name}_{who}.npz"
        if f.exists():
            tees[who] = dict(np.load(f))
    for i in range(first * every, count(act), every * step):
        if not draw and (folder / f"{i:03d}.npz").exists() and (folder / f"{i:03d}.json").exists():
            continue
        t = i / FPS
        sc = scene(act, t)
        for p in sc["people"]:
            if p.who in tees:
                p.tee = wear(p, tees[p.who], i)
        if draw:
            draw(sc, folder / f"{i:03d}")
        else:
            part = folder / f"{i:03d}.part.npz"
            export(f"{name}-{i:03d}", sc, part)
            part.replace(folder / f"{i:03d}.npz")
        v = View(sc["cam"])
        m = {k: ([v(x) for x in q] if isinstance(q, list) else v(q)) for k, q in marks(act, sc, t).items()}
        (folder / f"{i:03d}.json").write_text(json.dumps(dict(marks=m, push=float(sc["people"][0].push), gasp=sc.get("gasp", 0), shock=sc.get("shock", 0))))
    print(name, "exported", flush=True)


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "look":
        look(a[1], *a[2:])
    elif a[0] == "cloth":
        cloth(a[1], a[2])
    elif a[0] == "export":
        exports(a[1], a[2], *map(int, a[3:]))
    elif a[0] == "draft":
        draft(a[1], a[2], *map(int, a[3:]))
