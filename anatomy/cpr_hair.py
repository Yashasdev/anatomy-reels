"""Hair for the CPR video's people, strand by strand: MakeHuman's hair is a flat-looking shell, so it only lends its hairline.

    ~/.venvs/explain/bin/python -m anatomy.cpr_hair      -> out/cpr/hair_<who>.npz (rest-pose curves for render/cpr_scene.py)
"""

from __future__ import annotations

import sys

import numpy as np
from scipy.spatial import cKDTree

from .cpr_pose import OUT, Person, normals, ring, rot, store, unit, X, Y, Z


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


class Scalp:
    """The part of the head under the shell, where strands may grow."""

    def __init__(self, who, rng, line=0.0, drawn=False):
        s = store()
        self.p = Person(who)
        self.v = s[f"{who}.bodyfull|co"].astype(float)
        _, t = ring(f"{who}.bodyfull")
        n = normals(self.v, t)
        head = self.p.h("head")
        self.c = np.array([0, head[1] + 0.012, head[2] + 0.075])      # about the middle of the skull
        hair = s[f"{who}.hair|co"].astype(float)
        _, th = ring(f"{who}.hair")
        pts = np.concatenate([hair, hair[th].mean(1)])
        top = self.v[:, 2] > head[2] - 0.03
        d, i = cKDTree(pts).query(self.v, k=12)
        out = np.einsum("vkj,vj->vk", pts[i] - self.v[:, None], n)
        side = np.linalg.norm(pts[i] - self.v[:, None] - out[..., None] * n[:, None], axis=2)
        cover = ((side < 0.012) & (out > 0.0005) & (out < 0.06)).any(1) & top
        # nothing on the face, the ears or below the hairline at the back of the neck
        ears = np.zeros(len(self.v), bool)
        face = (self.v[:, 1] < self.c[1] - 0.052) & (self.v[:, 2] < self.brow(who))
        cover &= ~face & ~ears
        w = cover.astype(float)
        if drawn:                                    # a barber's hairline, by angle round the head (0 the face, 180 the nape)
            eye = self.p.h("eye.L")[2]
            a = np.degrees(np.arctan2(np.abs(self.v[:, 0]), -(self.v[:, 1] - self.c[1])))
            hl = np.interp(a, [0, 25, 45, 58, 66, 74, 80, 102, 112, 125, 145, 180],
                           [0.060, 0.057, 0.060, 0.046, 0.020, -0.004, 0.024, 0.024, 0.000, -0.026, -0.050, -0.056])
            ear = (np.abs(self.v[:, 0]) > 0.0775) & (self.v[:, 2] < eye + 0.022) & (a > 60) & (a < 135)
            w = np.clip((self.v[:, 2] - eye - hl) / 0.006 + 0.5, 0, 1) * (self.v[:, 2] > head[2] - 0.03) * ~ear
        A, _ = ring(f"{who}.bodyfull")
        for _ in range(3):
            w = 0.5 * w + 0.5 * (A @ w)
        self.w, self.t, self.n = w, t, n
        ok = w[t].mean(1) > 0.45 + line
        self.tri = t[ok]
        self.rng = rng
        shell = top & (np.linalg.norm(self.v - self.c, axis=1) < 0.17)
        self.dirs = (self.v[shell] - self.c)
        self.rad = np.linalg.norm(self.dirs, axis=1)
        self.tree = cKDTree(self.dirs / self.rad[:, None])

    def brow(self, who):
        eye = self.p.h("eye.L")
        return eye[2] + 0.062

    def roots(self, n):
        a, b, c = (self.v[self.tri[:, k]] for k in range(3))
        ar = np.linalg.norm(np.cross(b - a, c - a), axis=1)
        w = self.w[self.tri].mean(1)
        i = self.rng.choice(len(self.tri), n, p=ar * w / (ar * w).sum())
        u, q = self.rng.random((2, n))
        m = u + q > 1
        u[m], q[m] = 1 - u[m], 1 - q[m]
        k = lambda f: f[self.tri[i, 0]] * (1 - u - q)[:, None] + f[self.tri[i, 1]] * u[:, None] + f[self.tri[i, 2]] * q[:, None]  # noqa: E731
        nn = k(self.n)
        edge = (self.w[self.tri[i]] * np.stack([1 - u - q, u, q], 1)).sum(1)
        return k(self.v), nn / np.linalg.norm(nn, axis=1, keepdims=True), smooth((edge - 0.45) / 0.45)

    def radius(self, d):
        """How far the skull reaches in direction d."""
        q, i = self.tree.query(d, k=5)
        w = 1 / (q + 1e-3) ** 2
        return (self.rad[i] * w).sum(-1) / w.sum(-1)


def lay(scalp, p, n, flow, length, lift, K=9, clump=0.35, messy=0.25, groups=700):
    """Strands that leave the scalp along `lift`, then follow `flow` (a direction field over the head) without entering it."""
    rng = scalp.rng
    N = len(p)
    pts = np.zeros((N, K, 3))
    pts[:, 0] = p - n * 0.0015
    d = n * lift[:, None] + flow
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    g = rng.choice(N, groups, replace=False)
    _, j = cKDTree(p[g]).query(p)
    kick = rng.normal(0, messy, (groups, 3))[j] + rng.normal(0, messy * 0.45, (N, 3))
    step = length / (K - 1)
    q = pts[:, 0].copy()
    for k in range(1, K):
        t = k / (K - 1)
        want = flow + n * (lift * (1 - t) ** 1.5)[:, None] + kick * t + np.array([0, 0, -0.25]) * t
        d = d * 0.45 + 0.55 * want / np.linalg.norm(want, axis=1, keepdims=True)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        q = q + d * step[:, None]
        r = q - scalp.c
        R = np.linalg.norm(r, axis=1)
        u = r / R[:, None]
        low = scalp.radius(u) + 0.0012 + 0.004 * t * lift
        q = np.where((R < low)[:, None], scalp.c + u * low[:, None], q)
        pts[:, k] = q
    # neighbours gather into locks towards the tips
    tips = pts[g][j]
    t = np.linspace(0, 1, K)[None, :, None]
    near = np.exp(-(np.linalg.norm(p - p[g][j], axis=1) / 0.012) ** 2)[:, None, None]
    return pts + (tips - pts) * (clump * t ** 1.5 * near)


def tangent(f, n):
    f = f - np.einsum("ij,ij->i", f, n)[:, None] * n
    return f / np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9)


def short_cut(who, seed, n=30000, top=0.045, sides=0.016, sweep=(0.35, -1.0, 0.1), lift=0.7, messy=0.22, line=0.0, root=0.00006):
    """A man's cut: short at the sides, longer on top, combed from the crown."""
    rng = np.random.default_rng(seed)
    s = Scalp(who, rng, line, drawn=True)
    p, nn, edge = s.roots(n)
    crown = s.c + np.array([0.0, 0.055, 0.085])
    out = tangent(p - crown, nn)
    comb = tangent(np.tile(np.array(sweep, float), (n, 1)), nn)
    hi = smooth((p[:, 2] - s.c[2] - 0.005) / 0.05)
    flow = tangent(out * (1 - 0.65 * hi)[:, None] + comb * (0.65 * hi)[:, None], nn)
    L = (sides + (top - sides) * hi) * (0.55 + 0.45 * edge) * rng.uniform(0.75, 1.1, n)
    pts = lay(s, p, nn, flow, L, (0.18 + lift * hi) * (0.4 + 0.6 * edge), messy=messy)
    return s, pts, np.full(n, root)


def puff(who, seed, n=26000, m=30000):
    """Hair brushed back into a round curly puff at the back of the head."""
    rng = np.random.default_rng(seed)
    s = Scalp(who, rng)
    p, nn, edge = s.roots(n)
    dirb = unit([0, 0.80, 0.60])
    K = 12
    u0 = p - s.c
    u0 /= np.linalg.norm(u0, axis=1, keepdims=True)
    ang = np.arccos(np.clip(u0 @ dirb, -1, 1))
    reach = np.clip(rng.uniform(0.35, 1.0, n), 0, 1)
    pts = np.zeros((n, K, 3))
    h = rng.uniform(0.0008, 0.0060, n) * (0.35 + 0.65 * edge)
    phase = rng.uniform(0, 6.28, n)
    for k in range(K):
        t = k / (K - 1) * reach
        so = np.maximum(np.sin(ang), 1e-3)
        u = (np.sin((1 - t) * ang) / so)[:, None] * u0 + (np.sin(t * ang) / so)[:, None] * dirb
        u /= np.linalg.norm(u, axis=1, keepdims=True)
        wave = np.cross(u, dirb) * (np.sin(phase + t * ang * 26) * 0.0011 * smooth(t * 4))[:, None]
        R = s.radius(u) + np.minimum(h, 0.0006 + 0.02 * t)
        pts[:, k] = s.c + u * (R + (-0.0015 if k == 0 else 0))[:, None] + wave
    # the puff: tight curls standing out from a knot
    knot = s.c + dirb * (s.radius(dirb[None])[0] + 0.012)
    d = rng.normal(size=(m, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    d += 0.35 * dirb
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    lump = 1 + 0.10 * np.sin(d @ np.array([9.0, 2, 1])) + 0.08 * np.sin(d @ np.array([1.0, 11, 4])) + 0.07 * np.sin(d @ np.array([3.0, 4, 12]))
    L = 0.060 * lump * rng.uniform(0.72, 1.04, m)
    a = np.cross(d, unit([0.3, 0.2, 0.9]))
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(d, a)
    K2 = 20
    ph = rng.uniform(0, 6.28, m)
    curl = rng.uniform(0.0022, 0.0042, m)
    turns = rng.uniform(16, 24, m)
    q = np.zeros((m, K2, 3))
    for k in range(K2):
        t = k / (K2 - 1)
        w = ph + turns * t
        r = curl * smooth(np.full(m, t * 3))
        q[:, k] = knot + d * (L * (0.12 + 0.88 * t))[:, None] * [1, 1, 0.94] + a * (r * np.cos(w))[:, None] + b * (r * np.sin(w))[:, None]
    # nothing inside the skull
    rel = q - s.c
    R = np.linalg.norm(rel, axis=2)
    uu = rel / R[..., None]
    low = s.radius(uu.reshape(-1, 3)).reshape(R.shape) + 0.002
    q = np.where((R < low)[..., None], s.c + uu * low[..., None], q)
    band = dict(at=(knot - dirb * 0.004), axis=dirb)
    return s, (pts, q), (np.full(n, 0.00006), np.full(m, 0.00006)), band


def main(who=None):
    jobs = {"patient": lambda: short_cut("patient", 3, n=42000, top=0.042, sides=0.014, sweep=(0.55, -0.9, 0.0), lift=0.55),
            "bystander": lambda: short_cut("bystander", 4, n=46000, top=0.046, sides=0.012, sweep=(-0.3, -1.0, 0.25), lift=0.8, messy=0.26, root=0.00007),
            "medic": lambda: short_cut("medic", 5, n=42000, top=0.030, sides=0.009, sweep=(0.2, -1.0, 0.15), lift=0.8),
            "rescuer": lambda: puff("rescuer", 6)}
    for k in ([who] if who else jobs):
        r = jobs[k]()
        d = {}
        if k == "rescuer":
            _, (a, b), (ra, rb), band = r
            d.update(p0=a.astype(np.float32), r0=ra.astype(np.float32), p1=b.astype(np.float32), r1=rb.astype(np.float32), band=band["at"], axis=band["axis"])
        else:
            _, a, ra = r
            d.update(p0=a.astype(np.float32), r0=ra.astype(np.float32))
        s = r[0]
        top = s.v[:, 2] > s.p.h("head")[2] - 0.05
        d.update(scalp=s.v[top].astype(np.float32), weight=np.clip(s.w[top], 0, 1).astype(np.float32))
        np.savez_compressed(OUT / f"hair_{k}.npz", **d)
        print(k, {q: v.shape for q, v in d.items()})


if __name__ == "__main__":
    main(*sys.argv[1:])
