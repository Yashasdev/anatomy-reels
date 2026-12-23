"""Poses for the CPR video's people (fmt-types-169 v2), worked out in numpy so they can be checked without Blender.

render/cpr_people.py saves each person in rest pose (standing, facing -y, arms half down) with bone weights and a
skeleton. Here a pose is a rotation per bone; hands, feet and knees are placed by inverse kinematics, so a palm or a
knee is exactly where the pose says it is. The posed vertices go to render/cpr_scene.py, which only draws them.

World: metres, z up, the floor at z 0. The patient lies on his back along x, head at +x, and the push point (the lower
half of the breastbone) is above the origin. His left side faces -y (the camera of the side views); the rescuer kneels
at +y facing -y.
"""

from __future__ import annotations

import math
from functools import lru_cache
from pathlib import Path

import numpy as np
import scipy.sparse as sp

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out" / "cpr"
X, Y, Z = np.eye(3)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


def rot(axis, deg):
    """Rotation by deg about axis (right-hand rule)."""
    a = unit(axis)
    t = math.radians(deg)
    K = np.array([[0, -a[2], a[1]], [a[2], 0, -a[0]], [-a[1], a[0], 0]])
    return np.eye(3) + math.sin(t) * K + (1 - math.cos(t)) * K @ K


def frame(a, b):
    """Right-handed axes: the first along a, the second along b's part across a."""
    a = unit(a)
    b = unit(np.asarray(b, float) - np.dot(b, a) * a)
    return np.stack([a, b, np.cross(a, b)], 1)


def turn(a0, b0, a1, b1):
    """The rotation taking directions a0, b0 to a1, b1 (b only up to its part across a)."""
    return frame(a1, b1) @ frame(a0, b0).T


def log3(R):
    c = np.clip((np.trace(R) - 1) / 2, -1, 1)
    t = math.acos(c)
    if t < 1e-8:
        return np.zeros(3)
    if t > math.pi - 1e-4:
        w, v = np.linalg.eigh(R)
        return v[:, -1] * t
    return t / (2 * math.sin(t)) * np.array([R[2, 1] - R[1, 2], R[0, 2] - R[2, 0], R[1, 0] - R[0, 1]])


def part(R, f):
    """A fraction f of rotation R."""
    w = log3(R)
    n = np.linalg.norm(w)
    return np.eye(3) if n < 1e-9 else rot(w, math.degrees(n) * f)


def twist(R, axis):
    """R split as swing @ twist, the twist about axis (a rest direction). Returns the twist in degrees."""
    a = unit(axis)
    b = unit(np.cross(a, X if abs(a[0]) < 0.8 else Y))
    a1, b1 = R @ a, R @ b
    s = turn(a, np.cross(a, a1) if np.linalg.norm(np.cross(a, a1)) > 1e-6 else b,
             a1, np.cross(a, a1) if np.linalg.norm(np.cross(a, a1)) > 1e-6 else b)
    b2 = s.T @ b1
    return math.degrees(math.atan2(np.dot(np.cross(b, b2), a), np.dot(b, b2)))


@lru_cache(None)
def store():
    return dict(np.load(OUT / "people.npz"))


SPINE = ["spine05", "spine04", "spine03", "spine02", "spine01"]
NECK = ["neck01", "neck02", "neck03", "head"]


class Person:
    """One person's skeleton, rest meshes and pose."""

    def __init__(self, who: str, meshes: list[str] | None = None):
        s = store()
        self.who = who
        self.names = [str(n) for n in s[f"{who}|names"]]
        self.ix = {n: i for i, n in enumerate(self.names)}
        self.parent = s[f"{who}|parent"]
        self.head, self.tail = s[f"{who}|head"], s[f"{who}|tail"]
        self.order = []
        left = set(range(len(self.names)))
        while left:
            for i in sorted(left):
                if self.parent[i] < 0 or self.parent[i] not in left:
                    self.order.append(i)
            left -= set(self.order)
        self.meshes = {k.split("|")[0].split(".")[1]: k.split("|")[0] for k in s if k.startswith(f"{who}.") and k.endswith("|co")}
        self.face = {}  # which variant's face meshes to use ("shout")
        self.stand = (np.eye(3), np.zeros(3))  # where the finished figure is put: poses are worked out facing -y at x 0, y 0
        self.reset()

    # --- rest geometry
    def h(self, n):
        return self.head[self.ix[n]]

    def rest_hand(self, s):
        """The hand's rest directions: along the middle finger, and out of the palm."""
        w, m, i, p = (self.h(f"{b}.{s}") for b in ("wrist", "finger3-1", "finger2-1", "finger5-1"))
        f = unit(m - w)
        n = np.cross(i - p, f)
        n = unit(n - np.dot(n, f) * f)
        tip = self.tail[self.ix[f"finger3-3.{s}"]]
        if np.dot(n, tip - m) < 0:
            n = -n
        return f, n

    def rest_arm(self, s):
        a, b, c = self.h(f"upperarm01.{s}"), self.h(f"lowerarm01.{s}"), self.h(f"wrist.{s}")
        return a, b, c

    def rest_leg(self, s):
        return self.h(f"upperleg01.{s}"), self.h(f"lowerleg01.{s}"), self.h(f"foot.{s}")

    # --- pose
    def reset(self):
        self.G = [None] * len(self.names)
        self.T = self.h("root").copy()
        self.local = {}

    def g(self, n, R):
        """Set a bone's world turn from rest."""
        self.G[self.ix[n]] = R

    def fk(self):
        """World turn and head position of every bone; a bone without its own turn follows its parent."""
        n = len(self.names)
        G, P = np.zeros((n, 3, 3)), np.zeros((n, 3))
        for i in self.order:
            p = self.parent[i]
            if p < 0:
                G[i] = self.G[i] if self.G[i] is not None else np.eye(3)
                P[i] = self.T
                continue
            G[i] = self.G[i] if self.G[i] is not None else G[p] @ self.local.get(self.names[i], np.eye(3))
            P[i] = P[p] + G[p] @ (self.head[i] - self.head[p])
        return G, P

    def at(self, n):
        return self.fk()[1][self.ix[n]]

    def trunk(self, pelvis_R, chest_R=None, head_R=None, hips=None, curve=(0.1, 0.2, 0.25, 0.25, 0.2)):
        """Turn the pelvis, bend the spine so the chest has chest_R, the neck so the head has head_R (all world turns
        from standing upright facing -y), and put the point midway between the hip joints at hips."""
        chest_R = pelvis_R if chest_R is None else chest_R
        head_R = chest_R if head_R is None else head_R
        self.g("root", pelvis_R)
        d = pelvis_R.T @ chest_R
        k = 0
        for b, w in zip(SPINE, curve):
            k += w
            self.g(b, pelvis_R @ part(d, k))
        d = chest_R.T @ head_R
        for b, k in zip(NECK, (0.2, 0.45, 0.75, 1.0)):
            self.g(b, chest_R @ part(d, k))
        if hips is not None:
            G, P = self.fk()
            mid = (P[self.ix["upperleg01.L"]] + P[self.ix["upperleg01.R"]]) / 2
            self.T = self.T + np.asarray(hips, float) - mid

    def limb(self, s, bones, target, bend, end_R=None, straight=None, end_twist=(0.3, 0.7), lift=0.5):
        """Two-bone reach: bones = (upper1, upper2, lower1, lower2, end). target: where the end joint goes; bend: the way
        the lower half folds (elbow: towards the front of the arm; knee: backwards) as a world direction, which picks
        the plane. The end's own twist is shared along the lower half, as a real forearm does."""
        u1, u2, l1, l2, e = (f"{b}.{s}" for b in bones)
        a0, b0, c0 = self.h(u1), self.h(l1), self.h(e)
        L1, L2 = np.linalg.norm(b0 - a0), np.linalg.norm(c0 - b0)
        u0, f0 = unit(b0 - a0), unit(c0 - b0)
        rest_bend = np.array([0, -1, 0.0]) if bones[0].startswith("upperarm") else np.array([0, 1, 0.0])
        want = np.asarray(target, float)
        aim = want.copy()
        for _ in range(6):
            for n in (u1, u2, l1, l2, e):
                self.g(n, None)
            G, P = self.fk()
            a = P[self.ix[u1]]
            d = aim - a
            D = np.linalg.norm(d)
            D1 = min(D, (L1 + L2) * 0.9995)
            d = d / D
            ca = np.clip((L1 * L1 + D1 * D1 - L2 * L2) / (2 * L1 * D1), -1, 1)
            out = np.asarray(bend, float)
            out = unit(out - np.dot(out, d) * d)      # the way the end folds; the joint itself pokes the other way
            joint = a + L1 * (ca * d - math.sqrt(1 - ca * ca) * out)
            end = a + D1 * d
            u, f = unit(joint - a), unit(end - joint)
            Gu = turn(u0, rest_bend, u, out)
            Gf = turn(f0, rest_bend, f, out)
            par = G[self.parent[self.ix[u1]]]
            tw = twist(par.T @ Gu, u0)
            self.g(u1, Gu @ rot(u0, -tw * lift))
            self.g(u2, Gu)
            if end_R is not None:
                t = twist(Gf.T @ end_R, f0)
                self.g(l1, Gf @ rot(f0, t * end_twist[0]))
                self.g(l2, Gf @ rot(f0, t * end_twist[1]))
                self.g(e, end_R)
            else:
                self.g(l1, Gf)
                self.g(l2, Gf)
            got = self.at(e)
            miss = want - got
            if D <= (L1 + L2) * 0.9995:
                aim = aim + miss
            if np.linalg.norm(miss) < 1e-5:
                break
        return np.linalg.norm(want - self.at(e))

    def arm(self, s, wrist, hand, bend=(0, -1, 0.3), **kw):
        """hand: (finger direction, palm direction) in the world, or a rotation."""
        R = hand if isinstance(hand, np.ndarray) and hand.shape == (3, 3) else turn(*self.rest_hand(s), *hand)
        return self.limb(s, ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02", "wrist"), wrist, bend, R, **kw)

    def leg(self, s, ankle, foot=None, bend=(0, 1, 0)):
        """foot: (toe direction, sole direction) in the world, or None to follow the shin."""
        R = None if foot is None else turn(np.array([0, -1, 0.0]), np.array([0, 0, -1.0]), *foot)
        return self.limb(s, ("upperleg01", "upperleg02", "lowerleg01", "lowerleg02", "foot"), ankle, bend, R,
                         end_twist=(0.1, 0.35))

    def fingers(self, s, curl, spread=0.0, thumb=(10, 10, 10, 0), each=None):
        """curl: degrees at the three joints of each finger (one triple, or a dict per finger 2-5); spread: degrees of
        fan between neighbours; thumb: (towards the palm, towards the index finger, middle joint, tip)."""
        f0, n0 = self.rest_hand(s)
        side = 1 if s == "L" else -1
        for k in (2, 3, 4, 5):
            c = curl[k] if isinstance(curl, dict) else curl
            sp_ = spread[k] if isinstance(spread, dict) else spread * (k - 3.4)
            for j in (1, 2, 3):
                b = f"finger{k}-{j}.{s}"
                d = unit(self.tail[self.ix[b]] - self.head[self.ix[b]])
                R = rot(np.cross(d, n0), c[j - 1])
                if j == 1 and sp_:
                    R = rot(n0, side * sp_) @ R
                self.local[b] = R
        b = [f"finger1-{j}.{s}" for j in (1, 2, 3)]
        d = unit(self.tail[self.ix[b[1]]] - self.head[self.ix[b[1]]])
        self.local[b[0]] = rot(np.cross(d, n0), thumb[0]) @ rot(np.cross(d, f0), thumb[1])
        ax = np.cross(d, unit(0.5 * n0 + f0 - np.dot(f0, d) * d))
        self.local[b[1]] = rot(ax, thumb[2])
        self.local[b[2]] = rot(ax, thumb[3])

    def look(self, target):
        """Turn both eyes to a world point (kept inside what an eye can do)."""
        G, P = self.fk()
        hd = G[self.ix["head"]]
        for s in "LR":
            p = P[self.ix[f"eye.{s}"]]
            d = hd.T @ unit(self.here(target) - p)
            yaw = np.clip(math.degrees(math.atan2(d[0], -d[1])), -28, 28)
            pit = np.clip(math.degrees(math.asin(np.clip(d[2], -1, 1))), -10, 12)  # (the lids don't follow, so no further)
            self.g(f"eye.{s}", hd @ rot(Z, yaw) @ rot(X, -pit))

    # --- skinning
    def skin(self, mesh, co=None, smooth=True):
        s = store()
        co = rest(mesh) if co is None else co
        G, P = self.fk()
        off = P - np.einsum("bij,bj->bi", G, self.head)
        wi, ww = s[f"{mesh}|wi"], s[f"{mesh}|ww"].astype(float)
        M = np.einsum("vk,vkij->vij", ww, G[wi])
        t = np.einsum("vk,vki->vi", ww, off[wi])
        out = np.einsum("vij,vj->vi", M, co) + t
        if smooth:
            out = mush(mesh, co, out)
        return out @ self.stand[0].T + self.stand[1]

    def put(self, x, y, face=(0, -1), z=0.0):
        """Stand the finished figure at (x, y), facing the direction `face`."""
        a = math.degrees(math.atan2(face[0], -face[1]))
        self.stand = (rot(Z, a), np.array([x, y, z], float))
        return self

    def here(self, q):
        """A world point in the figure's own pose space."""
        return self.stand[0].T @ (np.asarray(q, float) - self.stand[1])

    def partway(self, f):
        """This pose's skeleton a fraction f of the way from standing at rest."""
        G, P = self.fk()
        q = Person.__new__(Person)
        q.__dict__.update(self.__dict__)
        q.local, q.G = {}, [None] * len(self.names)
        for i in self.order:
            p = self.parent[i]
            if p < 0:
                q.G[i] = part(G[i], f)
            else:
                q.local[self.names[i]] = part(G[p].T @ G[i], f)
        q.T = self.h("root") * (1 - f) + self.T * f
        return q

    def world(self, n):
        return self.stand[0] @ self.at(n) + self.stand[1]

    def aim_leg(self, s, thigh, shin, foot=None):
        a, b, c = self.rest_leg(s)
        L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b)
        t, f = unit(thigh), unit(shin)
        end = L1 * t + L2 * f
        return self.leg(s, self.at(f"upperleg01.{s}") + end, foot, bend=f - np.dot(f, unit(end)) * unit(end) + 1e-6 * np.array([0, 1, 0]))

    def aim_arm(self, s, upper, fore, hand, **kw):
        a, b, c = self.rest_arm(s)
        L1, L2 = np.linalg.norm(b - a), np.linalg.norm(c - b)
        t, f = unit(upper), unit(fore)
        end = L1 * t + L2 * f
        return self.arm(s, self.at(f"upperarm01.{s}") + end, hand, bend=f - np.dot(f, unit(end)) * unit(end) + 1e-6 * np.array([0, -1, 0]), **kw)


@lru_cache(None)
def rest(mesh):
    """A mesh's rest vertices; skin that clothes cover is drawn in so it can't poke through a bent sleeve or knee."""
    s = store()
    co = s[f"{mesh}|co"].astype(float)
    who, kind = mesh.split(".")
    if kind.startswith("body"):
        co = legs_in(bare_feet_in(co))
    if kind == "body":
        return tuck(co, mesh, ["suit", "shoes"])
    if kind == "bodyfull":                      # trousers and shoes only: the shirt may be open, or hang loose
        return tuck(co, mesh, ["shoes"], suit=trousers(who.split("_")[0]), by=0.022)
    if kind == "shoes":                         # the socks, under the trouser legs
        return tuck(co, mesh, [], suit=trousers(who.split("_")[0]), by=0.020)
    return co


def bare_feet_in(co):
    """The feet, shrunk towards their own middle line: they only have to stay inside the shoes."""
    out = co.copy()
    k = np.clip((0.105 - co[:, 2]) / 0.03, 0, 1)
    for sgn in (1, -1):
        m = (k > 0) & (np.sign(co[:, 0]) == sgn)
        if m.sum() < 50:
            continue
        y = co[m, 1]
        cut = np.linspace(y.min(), y.max(), 12)
        mid = 0.5 * (cut[1:] + cut[:-1])
        cx = np.array([np.median(co[m][np.abs(y - q) < 0.02, 0]) for q in mid])
        cx = np.polyval(np.polyfit(mid, cx, 2), y)
        yy = y.mean() + (y - y.mean()) * 0.86
        t = np.stack([cx + (co[m, 0] - cx) * 0.5, yy, 0.045 + (co[m, 2] - 0.045) * 0.5], 1)
        out[m] = co[m] * (1 - k[m])[:, None] + t * k[m][:, None]
    return out


def legs_in(co):
    """The bare legs, slimmed inside the trousers (never seen), so no kneecap comes through a folded knee."""
    out = co.copy()
    z = co[:, 2]
    k = np.clip((0.86 - z) / 0.07, 0, 1) * np.clip((z - 0.11) / 0.03, 0, 1)
    for sgn in (1, -1):
        m = (k > 0) & (co[:, 0] * sgn > 0) & (np.abs(co[:, 0]) < 0.27)
        if m.sum() < 50:
            continue
        cut = np.linspace(0.11, 0.86, 26)
        c = np.array([co[m][np.abs(z[m] - q) < 0.03][:, :2].mean(0) if (np.abs(z[m] - q) < 0.03).sum() > 3 else [np.nan] * 2 for q in cut])
        ok = ~np.isnan(c[:, 0])
        mid = np.stack([np.interp(z[m], cut[ok], c[ok, i]) for i in (0, 1)], 1)
        out[m, :2] = co[m, :2] + (mid - co[m, :2]) * (0.42 * k[m])[:, None]
    return out


def trousers(who):
    """Which of a suit's triangles always lie close: the trousers, and for the patient's one-piece shirt its sleeves."""
    s = store()
    name = f"{who}.suit"
    co, lab = s[f"{name}|co"], s[f"{name}|island"]
    _, t = ring(name)
    tops = {u: co[lab == u][:, 2].max() for u in np.unique(lab)}
    if len(tops) == 1:
        c = co[t].mean(1)
        return t[(c[:, 2] < 1.0) | (np.abs(c[:, 0]) > 0.24)]
    low, high = min(tops, key=tops.get), max(tops, key=tops.get)
    return t[(lab[t[:, 0]] == low) | ((lab[t[:, 0]] == high) & (np.abs(co[t].mean(1)[:, 0]) > 0.17))]     # and the sleeves


def tuck(co, mesh, cloths, suit=None, by=0.009, reach=0.035):
    from scipy.spatial import cKDTree
    s = store()
    A, tris = ring(mesh)
    n = normals(co, tris)
    who = mesh.split(".")[0].split("_")[0]
    pts, nrm = [], []
    for c in cloths + (["suit"] if suit is not None else []):
        name = f"{who}.{c}"
        v = s[f"{name}|co"].astype(float)
        _, t = ring(name)
        if c == "suit" and suit is not None:
            t = suit
        for w in ((1 / 3, 1 / 3, 1 / 3), (0.6, 0.2, 0.2), (0.2, 0.6, 0.2), (0.2, 0.2, 0.6)):
            pts.append(sum(k * v[t[:, i]] for i, k in enumerate(w)))
            nrm.append(np.cross(v[t[:, 1]] - v[t[:, 0]], v[t[:, 2]] - v[t[:, 0]]))
    pts, nrm = np.concatenate(pts), np.concatenate(nrm)
    nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-12)
    d, i = cKDTree(pts).query(co, k=6, distance_upper_bound=reach)
    ok = np.isfinite(d)
    i = np.where(ok, i, 0)
    out = np.einsum("vkj,vj->vk", pts[i] - co[:, None], n)
    side = np.linalg.norm(pts[i] - co[:, None] - out[..., None] * n[:, None], axis=2)
    covered = (ok & (side < 0.014) & (out > -0.006)).any(1).astype(float)
    # only well inside the cloth: a vertex whose neighbours are all covered too
    w = np.minimum(covered, A @ covered)
    for _ in range(2):
        w = np.minimum(w, 0.4 * w + 0.6 * (A @ w))
    if who != "patient" and mesh.endswith("bodyfull"):
        w = w * np.where((np.abs(co[:, 0]) > 0.15) & (co[:, 2] > 1.0), 0.55, 1)
    if who == "patient" and mesh.endswith("bodyfull"):          # his wrists stay full, so no gap shows at the cuffs
        w = w * np.where(np.abs(co[:, 0]) > 0.3, np.clip((np.abs(s["patient.suit|co"][:, 0]).max() - 0.045 - np.abs(co[:, 0])) / 0.03, 0, 1), 1)
    return co - n * (by * w)[:, None]


@lru_cache(None)
def ring(mesh):
    """The neighbour-average matrix of a mesh, and its triangles."""
    s = store()
    fc, fv = s[f"{mesh}|fc"], s[f"{mesh}|fv"]
    start = np.cumsum(fc) - fc
    nxt = np.arange(len(fv)) + 1
    nxt[start + fc - 1] = start
    a, b = fv, fv[nxt]
    n = len(s[f"{mesh}|co"])
    A = sp.coo_matrix((np.ones(2 * len(a)), (np.r_[a, b], np.r_[b, a])), shape=(n, n)).tocsr()
    A.data[:] = 1
    deg = np.asarray(A.sum(1)).ravel()
    deg[deg == 0] = 1
    tris = np.array([(fv[i], fv[i + k], fv[i + k + 1]) for i, c in zip(start, fc) for k in range(1, c - 1)])
    return sp.diags(1 / deg) @ A, tris


def normals(co, tris):
    fn = np.cross(co[tris[:, 1]] - co[tris[:, 0]], co[tris[:, 2]] - co[tris[:, 0]])
    n = np.zeros_like(co)
    for k in range(3):
        np.add.at(n, tris[:, k], fn)
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def relax(A, co, times, f=0.5):
    for _ in range(times):
        co = co + f * (A @ co - co)
    return co


def mush(mesh, rest, posed, times=14):
    """Delta mush: smooth the posed skin, then put the rest shape's detail back in each vertex's own frame. Takes the
    creases and thin spots out of bent knees, hips, shoulders and wrists."""
    A, tris = ring(mesh)
    def frames(co):
        n = normals(co, tris)
        e = np.zeros_like(co)
        np.add.at(e, tris[:, 0], co[tris[:, 1]] - co[tris[:, 0]])
        np.add.at(e, tris[:, 1], co[tris[:, 2]] - co[tris[:, 1]])
        e -= n * np.einsum("ij,ij->i", e, n)[:, None]
        L = np.linalg.norm(e, axis=1, keepdims=True)
        e = np.where(L > 1e-9, e / np.maximum(L, 1e-9), np.cross(n, X))
        return np.stack([n, e, np.cross(n, e)], 2)
    a, b = relax(A, rest, times), relax(A, posed, times)
    d = np.einsum("vji,vj->vi", frames(a), rest - a)
    return b + np.einsum("vij,vj->vi", frames(b), d)


# --- a quick look without Blender -----------------------------------------------------------------------------------
_GL = {}


def camera(eye, at, lens=50, w=1080, h=1920, up=Z, shift=0.0):
    """A camera like Blender's with a 24 mm tall sensor (sensor fit vertical); shift slides the picture down by that share
    of its height."""
    f = unit(np.asarray(at, float) - eye)
    r = unit(np.cross(f, up))
    u = np.cross(r, f)
    V = np.eye(4)
    V[:3, :3] = np.stack([r, u, -f])
    V[:3, 3] = -V[:3, :3] @ np.asarray(eye, float)
    t = 12 / lens
    n, fa = 0.05, 50
    P = np.zeros((4, 4))
    P[0, 0], P[1, 1], P[2, 2], P[2, 3], P[3, 2] = h / w / t, 1 / t, -(fa + n) / (fa - n), -2 * fa * n / (fa - n), -1
    P[1, 2] = 2 * shift
    return P @ V


def project(M, p, w=1080, h=1920):
    q = M @ np.append(p, 1)
    return (q[0] / q[3] * 0.5 + 0.5) * w, (0.5 - q[1] / q[3] * 0.5) * h


def preview(parts, M, path, w=540, h=960):
    """parts: [(vertices, triangles, (r, g, b[, alpha])), ...]"""
    import moderngl
    from PIL import Image
    if not _GL:
        c = moderngl.create_standalone_context(require=330)
        _GL["c"] = c
        _GL["p"] = c.program(vertex_shader="""#version 330
in vec3 p; uniform mat4 M; out vec3 q; void main(){ q=p; gl_Position=M*vec4(p,1.0);}""", fragment_shader="""#version 330
in vec3 q; uniform vec4 col; out vec4 o; void main(){ vec3 n=normalize(cross(dFdx(q),dFdy(q)));
float a=max(dot(n,normalize(vec3(-0.5,-0.6,0.9))),0.0), b=max(dot(n,normalize(vec3(0.8,-0.2,0.4))),0.0);
o=vec4(col.rgb*(0.28+0.62*a+0.25*b)+0.04*n, col.a);}""")
    c, p = _GL["c"], _GL["p"]
    W, H = w * 2, h * 2
    fbo = c.framebuffer([c.texture((W, H), 4)], c.depth_renderbuffer((W, H)))
    fbo.use()
    c.enable(moderngl.DEPTH_TEST | moderngl.BLEND)
    c.clear(0.55, 0.57, 0.6)
    p["M"].write(M.T.astype("f4").tobytes())
    for v, t, col in sorted(parts, key=lambda q: -(q[2][3] if len(q[2]) > 3 else 1)):
        p["col"] = tuple(col) if len(col) == 4 else (*col, 1.0)
        vb = c.buffer(np.asarray(v, "f4")[np.asarray(t).ravel()].tobytes())
        c.vertex_array(p, [(vb, "3f", "p")]).render()
        vb.release()
    im = Image.frombytes("RGBA", (W, H), fbo.read(components=4)).transpose(Image.FLIP_TOP_BOTTOM)
    im = im.convert("RGB").resize((w, h), Image.LANCZOS)
    fbo.release()
    if path:
        im.save(path)
    return im


COLORS = {"skin": (0.85, 0.62, 0.5), "hair": (0.15, 0.1, 0.08), "eyes": (0.9, 0.9, 0.92), "brows": (0.1, 0.08, 0.06),
          "lashes": (0.1, 0.08, 0.06), "teeth": (0.95, 0.93, 0.88), "tongue": (0.8, 0.4, 0.4), "shoes": (0.3, 0.22, 0.18)}
SUIT = {"patient": ((0.7, 0.8, 0.95), (0.35, 0.36, 0.42)), "rescuer": ((0.95, 0.35, 0.28), (0.25, 0.35, 0.55)),
        "bystander": ((0.95, 0.75, 0.2), (0.3, 0.32, 0.38)), "medic": ((0.15, 0.2, 0.4), (0.12, 0.15, 0.3))}
SKIN = {"patient": (0.88, 0.66, 0.54), "rescuer": (0.45, 0.28, 0.2), "bystander": (0.85, 0.65, 0.48), "medic": (0.86, 0.64, 0.52)}


def draw_parts(posed: dict):
    """posed: {mesh name: vertices} -> parts for preview()."""
    out = []
    s = store()
    for name, v in posed.items():
        if isinstance(v, dict):
            out.append((v["co"], v["tris"], SUIT[name.split(".")[0]][0]))
            continue
        base = name.split("@")[0]
        who, kind = base.split(".")
        who = who.split("_")[0]
        _, t = ring(base)
        if kind.startswith("body"):
            out.append((v, t, SKIN[who]))
        elif kind == "suit":
            co, lab = s[f"{base}|co"], s[f"{base}|island"]
            top = {u: co[lab == u][:, 2].max() for u in np.unique(lab)}
            hi = max(top.values())
            up = np.array([top[l] > hi - 0.02 and len(top) > 1 for l in lab])
            if who == "patient":                       # leave out the sheet across an open shirt
                over = (co[t][:, :, 0].min(1) < 0) & (co[t][:, :, 0].max(1) >= 0) & (co[t][:, :, 1].max(1) < 0) & (co[t][:, :, 2].min(1) > 1.06)
                t = t[~(over & (np.ptp(v[t], axis=1).max(1) > 1.25 * np.ptp(co[t], axis=1).max(1)))]
            for m, c in ((up, SUIT[who][0]), (~up, SUIT[who][1])):
                if m.any() and not (m is up and f"{who}.tee" in posed):
                    out.append((v, t[m[t[:, 0]]], c))
        else:
            out.append((v, t, COLORS[kind]))
    return out


def floor(size=6):
    v = np.array([[-size, -size, 0], [size, -size, 0], [size, size, 0], [-size, size, 0]], float)
    return v, np.array([[0, 1, 2], [0, 2, 3]]), (0.62, 0.63, 0.65)
