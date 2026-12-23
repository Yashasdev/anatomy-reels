"""Labels and drawn cues over the CPR video's rendered pictures (fmt-types-169 v2).

    ~/.venvs/explain/bin/python -m anatomy.cpr_stills FROM TO      FROM/<shot>.png (and <shot>_plain.png) -> TO/<file>.png, TO/plain/, sheet, card

Two layers: cues (arcs, arrows, the ring, the depth marker; no words, drawn on both versions) and words (labelled version only).
Every anchor is a 3D point of the posed scene put through the shot's own camera, so nothing is placed by eye.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from .cpr_pose import OUT, camera, rot, Y, Z
from .cpr_shots import DEPTH, PADS, SHOTS, pads, ride
from .types import BOLD, CAPTION, YELLOW, callout, caption, chart_label, cells, dotted, font, force_arrow, studio, title, watermark

SCRIPT = json.loads((Path(__file__).parent / "cpr_v2.json").read_text())
DARK = (12, 12, 14)
W, H = 1080, 1920


def heavy(z):
    return font("Montserrat.ttf", int(z), 900)


class View:
    def __init__(self, cam):
        self.M = camera(np.array(cam["eye"], float), np.array(cam["at"], float), cam["lens"], up=np.array(cam.get("up", (0, 0, 1)), float),
                        shift=cam.get("shift", 0.0))

    def __call__(self, p):
        q = self.M @ np.append(np.asarray(p, float), 1)
        return float((q[0] / q[3] * 0.5 + 0.5) * W), float((0.5 - q[1] / q[3] * 0.5) * H)


# --- cues -------------------------------------------------------------------------------------------------------------------
def layer(img):
    im = Image.new("RGBA", img.size, (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def lay(img, im, shade=0.45):
    a = im.getchannel("A").filter(ImageFilter.GaussianBlur(6))
    img.paste((0, 0, 0), mask=a.point(lambda v: v * shade))
    img.paste(im, mask=im)


def line(d, pts, col, w):
    pts = [tuple(p) for p in pts]
    d.line(pts, fill=(*DARK, 200), width=int(w + 6), joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - w / 2 - 3, p[1] - w / 2 - 3, p[0] + w / 2 + 3, p[1] + w / 2 + 3], fill=(*DARK, 200))
    d.line(pts, fill=(*col, 255), width=int(w), joint="curve")
    for p in (pts[0], pts[-1]):
        d.ellipse([p[0] - w / 2, p[1] - w / 2, p[0] + w / 2, p[1] + w / 2], fill=(*col, 255))


def arcs(d, at, face, radii, half=32, col=(255, 255, 255), w=8):
    """Sound or tap lines: arcs opening towards `face` (degrees, 0 right, 90 up)."""
    for r in radii:
        pts = [(at[0] + r * math.cos(math.radians(a)), at[1] - r * math.sin(math.radians(a))) for a in np.linspace(face - half, face + half, 24)]
        line(d, pts, col, w)


def curve(a, b, bulge, n=40):
    """A bowed line from a to b, bulging `bulge` px to its left."""
    a, b = np.array(a, float), np.array(b, float)
    m = (a + b) / 2 + bulge * np.array([(b - a)[1], -(b - a)[0]]) / np.linalg.norm(b - a)
    t = np.linspace(0, 1, n)[:, None]
    return ((1 - t) ** 2 * a + 2 * t * (1 - t) * m + t ** 2 * b).tolist()


def arrow(d, pts, col, w=12):
    pts = [np.array(p, float) for p in pts]
    tip = pts[-1]
    back = next(p for p in reversed(pts) if np.linalg.norm(p - tip) > w * 2.6)
    u = (tip - back) / np.linalg.norm(tip - back)
    n = np.array([-u[1], u[0]])
    base = tip - u * w * 2.4
    shaft = [tuple(p) for p in pts if np.linalg.norm(p - tip) > w * 2.4] + [tuple(base)]
    tri = lambda e: [tuple(tip + u * e * 1.5), tuple(base + n * (w * 1.6 + e) - u * e), tuple(base - n * (w * 1.6 + e) - u * e)]  # noqa: E731
    d.line(shaft, fill=(*DARK, 210), width=int(w + 7), joint="curve")
    d.polygon(tri(5), fill=(*DARK, 210))
    d.line(shaft, fill=(*col, 255), width=int(w), joint="curve")
    d.polygon(tri(0), fill=(*col, 255))


def dashes(d, pts, col, w=6, on=20, off=13):
    pts = np.array(pts, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    at = lambda q: (float(np.interp(q, s, pts[:, 0])), float(np.interp(q, s, pts[:, 1])))  # noqa: E731
    for c, k in (((*DARK, 220), w + 6), ((*col, 255), w)):
        q = 0.0
        while q < s[-1]:
            d.line([at(x) for x in np.linspace(q, min(q + on, s[-1]), 5)], fill=c, width=int(k))
            q += on + off


def person(sc, who):
    return next(p for p in sc["people"] if p.who == who)


def spark(d, a, b, seed=2, n=13, amp=26):
    """A shock's jagged line between two screen points."""
    rng = np.random.default_rng(seed)
    a, b = np.array(a, float), np.array(b, float)
    u = (b - a) / np.linalg.norm(b - a)
    k = np.array([-u[1], u[0]])
    t = np.linspace(0, 1, n)
    pts = [a + (b - a) * q + k * (rng.uniform(0.35, 1) * amp * (-1) ** i if 0 < i < n - 1 else 0) for i, q in enumerate(t)]
    return [tuple(p) for p in pts]


def cues(n, sc, v, img, beat=0.0, count=5):
    """The drawn cues for shot n; returns the anchors its labels use."""
    pt = person(sc, "patient")
    im, d = layer(img)
    k = {}
    if n == "1":
        r = person(sc, "rescuer")
        G, P = pt.fk()
        for s, face, dx in (("L", 200, -10), ("R", 60, 20)):
            sh = v(P[pt.ix[f"upperarm01.{s}"]] + np.array([0, 0, 0.09]))
            k["sh" + s] = sh
        h = v(r.at("wrist.L"))
        near = v(P[pt.ix["upperarm01.L"]] + np.array([-0.03, -0.02, 0.07]))
        arcs(d, (near[0] + 6, near[1] - 6), -28, (62, 92), 26)
        arcs(d, (near[0] - 6, near[1] - 6), 208, (62, 92), 26)
        jaw = r.at("jaw") if "jaw" in r.ix else r.at("head")
        m = v(jaw)
        him = v(P[pt.ix["head"]] + np.array([0.05, 0, 0.1]))
        face = math.degrees(math.atan2(-(him[1] - m[1]), him[0] - m[0]))
        arcs(d, m, face + 4, (96, 134, 172), 24, YELLOW, 9)
        k["chest"] = v(pt.touch())
    if n == "2a":
        ph = sc["things"][0]
        for q, f in ((v(np.array(ph["at"]) + rot(Z, ph["turn"]) @ np.array([-0.045, 0.03, 0.01])), 180), (v(np.array(ph["at"]) + rot(Z, ph["turn"]) @ np.array([0.045, 0.03, 0.01])), 0)):
            arcs(d, q, f, (40, 80, 120), 30, YELLOW, 10)
        k["phone"] = v(np.array(ph["at"]) + rot(Z, ph["turn"]) @ np.array([0.0, -0.078, 0.01]))
    if n == "2":
        b = person(sc, "bystander")
        cab = sc["things"][1]
        a, c = v(b.world("head") + np.array([0, 0, 0.0])), v(np.array(cab["at"]) + np.array([0, -0.1, 0.22]))
        k["aed"], k["run"] = c, a
        ph = sc["things"][0]
        p = v(np.array(ph["at"]) + np.array([0, 0, 0.03]))
        k["phone"] = p
        arcs(d, p, 90, (46, 74, 102), 34, YELLOW, 7)
    if n == "3":
        q = sc["spot_rest"]
        ring = []
        w, r = 0.026, 0.026
        zt, zb = q["top"], q["bottom"]
        for a in np.linspace(0, math.pi, 16):
            ring.append((w * math.cos(a), zt - r + r * math.sin(a)))
        for a in np.linspace(math.pi, 2 * math.pi, 16):
            ring.append((w * math.cos(a), zb + r + r * math.sin(a)))
        ring.append(ring[0])
        co = np.array([[x, pt.spot[1] + 0.012, z] for x, z in ring])
        dashes(d, [v(p) for p in ride(pt, co)], YELLOW, 7)
        k["low"] = v(ride(pt, np.array([[0.0, pt.spot[1] + 0.012, zt - 0.004]]))[0])
        k["bone"] = v(ride(pt, np.array([[0.0, pt.spot[1] + 0.012, 1.392]]))[0])
    if n == "4":
        now, pt.push = pt.push, 0.0
        top = pt.touch()
        pt.push = now
        bot = top - np.array([0, 0, DEPTH * now])
        off = np.array([-0.02, -0.20, 0])                    # on the camera's side of the hands, over his ribs
        a0, a1 = v(top + off), v(bot + off)
        x0, x1 = a0[0] - 205, a0[0] - 60
        dashes(d, [(x0, a0[1]), (a0[0] + 40, a0[1])], (255, 255, 255), 6, 16, 11)
        dashes(d, [(x0, a1[1]), (a0[0] + 40, a1[1])], YELLOW, 6, 16, 11)
        x = x0 + 36
        arrow(d, [(x, a0[1] - 120), (x, a0[1] - 60), (x, a0[1] - 4)], (255, 96, 64), 15)
        arrow(d, [(x, a1[1] + 120), (x, a1[1] + 60), (x, a1[1] + 4)], (255, 255, 255), 11)
        k["depth"] = (x0, (a0[1] + a1[1]) / 2)
        r = person(sc, "rescuer")
        G, P = r.fk()
        s0 = P[r.ix["upperarm01.L"]] * 0.5 + P[r.ix["upperarm01.R"]] * 0.5
        w0 = P[r.ix["wrist.L"]] * 0.5 + P[r.ix["wrist.R"]] * 0.5
        k["shoulder"], k["elbow"] = v(P[r.ix["upperarm01.L"]]), v(P[r.ix["lowerarm01.L"]])
        k["line"] = (v(s0), v(w0))
    if n == "4b":
        s = v(ride(pt, np.array([[0, -0.10, 1.30]]))[0])
        k["bone"] = s
        k["heart"] = v(ride(pt, np.array([[0.045, -0.045, 1.275]]))[0])
        k["brain"] = v(ride(pt, np.array([[0.03, 0.02, 1.66]]))[0])
        r = person(sc, "rescuer")
        w0 = v(r.at("wrist.L") * 0.5 + r.at("wrist.R") * 0.5)
        arrow(d, [(w0[0] - 128, w0[1] - 150), (w0[0] - 128, w0[1] - 60), (w0[0] - 128, w0[1] + 10)], (255, 96, 64), 18)
    if n == "5":
        r = person(sc, "rescuer")
        c = v(r.at("finger3-1.L"))
        for rad, a, w in ((150 + 60 * beat, 255, 14), (205 + 80 * beat, 120, 8)):
            d.ellipse([c[0] - rad - 3, c[1] - rad - 3, c[0] + rad + 3, c[1] + rad + 3], outline=(*DARK, int(a * 0.7)), width=w + 6)
            d.ellipse([c[0] - rad, c[1] - rad, c[0] + rad, c[1] + rad], outline=(*YELLOW, a), width=w)
        k["ring"] = c
        for i in range(12):
            x, y = W / 2 + (i - 5.5) * 60, 1250 + 250
            R = 21 if i == count - 1 else 15
            d.ellipse([x - R - 4, y - R - 4, x + R + 4, y + R + 4], fill=(*DARK, 215))
            d.ellipse([x - R, y - R, x + R, y + R], fill=(*YELLOW, 255) if i < count else (92, 95, 102, 255))
    if n == "6":
        q = pads(pt)
        a, b = v(q["right"]["center"]), v(q["left"]["center"])
        k["right"], k["left"] = a, b
        glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
        g = ImageDraw.Draw(glow)
        p = spark(d, a, b)
        g.line(p, fill=(255, 214, 90, 255), width=26, joint="curve")
        glow = glow.filter(ImageFilter.GaussianBlur(13))
        img.paste(glow, mask=glow)
        d.line(p, fill=(255, 205, 40, 255), width=9, joint="curve")
        d.line(p, fill=(255, 252, 225, 255), width=4, joint="curve")
        box = sc["things"][0]
        k["aed"] = v(np.array(box["at"]) + np.array([0, 0, 0.08]))
        for who in ("rescuer", "bystander"):
            r = person(sc, who)
            for s in "LR":
                h = v(r.world(f"finger3-1.{s}"))
                arcs(d, (h[0], h[1]), 90, (62,), 40, (255, 96, 64), 7)
    if n == "7":
        a, b = v(person(sc, "rescuer").world("head")), v(person(sc, "bystander").world("head"))
        a, b = (a[0] + 20, a[1] - 92), (b[0] - 20, b[1] - 82)
        arrow(d, curve((a[0] + 40, a[1] + 6), (b[0] - 26, b[1] + 6), 62), YELLOW, 11)
        k["swap"] = ((a[0] + b[0]) / 2, min(a[1], b[1]) - 40)
        k["medic"] = v(person(sc, "medic").world("head"))
    lay(img, im)
    return k


# --- words ------------------------------------------------------------------------------------------------------------------------
def head(img, text):
    """The step's name: one heavy line under the ANATOMY ACE mark's height, "STEP n:" in yellow."""
    d = ImageDraw.Draw(img)
    a, _, b = text.partition(": ")
    a, b = (a + ": ", b) if b else ("", text)
    z = 78
    while d.textlength(a + b, font=heavy(z)) > 690:
        z -= 2
    f = heavy(z)
    x, y = 215 + (745 - d.textlength(a + b, font=f)) / 2, 290
    im, q = layer(img)
    for t, c in ((a, YELLOW), (b, (255, 255, 255))):
        q.text((x, y), t, font=f, fill=(*c, 255), anchor="lm", stroke_width=7, stroke_fill=(*DARK, 255))
        x += q.textlength(t, font=f)
    lay(img, im)


def tag(img, pin, text, place, side=1):
    callout(img, pin, text, 9, 1, 1.0, clamp=True, place=(place, side))


def words(n, img, k, step, said=0):
    if n == "0":
        im, d = layer(img)
        z = 100
        while d.textlength(SCRIPT["hook_title"], font=heavy(z)) > 740:
            z -= 2
        d.text((590, 292), SCRIPT["hook_title"], font=heavy(z), fill=(255, 255, 255, 255), anchor="mm", stroke_width=8, stroke_fill=(*DARK, 255))
        lay(img, im)
    if step["head"]:
        head(img, step["head"])
    if n == "1":
        tag(img, k["shL"], "TAP", (k["shL"][0] + 120, k["shL"][1] + 210))
    if n == "2a":
        tag(img, k["phone"], "ON SPEAKER", (k["phone"][0] - 90, 1330), -1)
    if n == "2":
        tag(img, k["aed"], "AED", (k["aed"][0] - 20, k["aed"][1] + 190), -1)
    if n == "3":
        tag(img, k["low"], "LOWER HALF OF BREASTBONE", (k["low"][0] + 40, 1330), -1)
    if n == "4":
        tag(img, k["elbow"], "ARMS STRAIGHT", (k["elbow"][0] - 60, 640), -1)
        im, d = layer(img)
        x, y = k["depth"]
        d.text((x - 14, y), "2+ IN", font=font("Teko.ttf", 84, 600), fill=(*YELLOW, 255), anchor="rm", stroke_width=5, stroke_fill=(*DARK, 255))
        lay(img, im)
    if n == "4b":
        tag(img, k["heart"], "HEART", (k["heart"][0] - 90, 1330), -1)
        tag(img, k["brain"], "BRAIN", (k["brain"][0] - 10, 640))
    if n == "5":
        im, d = layer(img)
        d.text((k["ring"][0] + 330, k["ring"][1] - 330), "5", font=heavy(190), fill=(*YELLOW, 255), anchor="mm", stroke_width=9, stroke_fill=(*DARK, 255))
        lay(img, im)
    if n == "6":
        tag(img, k["right"], "PADS ON BARE CHEST", (k["right"][0] - 40, 1500 - 40), 1)
    if n == "7":
        im, d = layer(img)
        d.text((max(k["swap"][0], 200), k["swap"][1] - 26), "SWAP", font=font("Teko.ttf", 78, 560), fill=(*YELLOW, 255), anchor="ms", stroke_width=5, stroke_fill=(*DARK, 255))
        lay(img, im)
    text = step["lines"][min(said, len(step["lines"]) - 1)]
    import re
    caption(img, re.sub(r"\[(.+?)\]\(.+?\)", r"\1", text), 1.0, y=1640 if n in ("6", "5") else 1580)
    watermark(img, 1.0)


SAID = {"1": 0, "3": 0, "4": 1, "6": 1, "7": 0}


def still(n, src, labelled=True, **kw):
    step = next(s for s in SCRIPT["steps"] if s["shot"] == n)
    sc = SHOTS[n]()
    img = Image.open(src).convert("RGB")
    if img.size != (W, H):
        img = img.resize((W, H), Image.LANCZOS)
    k = cues(n, sc, View(sc["cam"]), img, **kw)
    if labelled:
        words(n, img, k, step, SAID.get(n, 0))
    return img


CROPS = {"1": (0.5, 0.42, 0.98), "2a": (0.52, 0.52, 0.9), "3": (0.5, 0.52, 0.95), "4": (0.5, 0.49, 1.0), "6": (0.5, 0.47, 1.0), "7": (0.46, 0.55, 1.0)}


def card(src: Path):
    """The closing card: the six steps, a person doing each."""
    img = studio(W, H, False, black=True)
    d = ImageDraw.Draw(img)
    title(img, SCRIPT["hook_title"], 1, 1.0)
    cw, ch, gap = 392, 330, 24
    for i, (n, rows) in enumerate(SCRIPT["card"]):
        cx, y = 480 + (-1 if i % 2 == 0 else 1) * (cw + gap) / 2, 372 + (i // 2) * (ch + 104)
        im = Image.open(src / f"{n}.png").convert("RGB").resize((W, H), Image.LANCZOS)
        fx, fy, fw = CROPS[n]
        w = W * fw
        h = w * ch / cw
        x0, y0 = min(max(W * fx - w / 2, 0), W - w), H * fy - h / 2
        im = im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((cw, ch), Image.LANCZOS)
        m = Image.new("L", (cw * 2, ch * 2), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, cw * 2 - 1, ch * 2 - 1], 48, fill=255)
        img.paste(im, (int(cx - cw / 2), int(y)), m.resize((cw, ch), Image.LANCZOS))
        chart_label(d, (cx, y + ch + 12), rows, 1, 1.0, cw + 16)
    caption(img, SCRIPT["outro"], 1.0, y=1740)
    watermark(img, 1.0)
    return img


def sheet(files, cols=5, w=432):
    h = w * 16 // 9
    rows = math.ceil(len(files) / cols)
    out = Image.new("RGB", (cols * (w + 12) + 12, rows * (h + 12) + 12), (18, 18, 20))
    for i, f in enumerate(files):
        im = (f if isinstance(f, Image.Image) else Image.open(f)).convert("RGB").resize((w, h), Image.LANCZOS)
        out.paste(im, (12 + (i % cols) * (w + 12), 12 + (i // cols) * (h + 12)))
    return out


def main(src, dst, *only):
    src, dst = Path(src), Path(dst)
    (dst / "plain").mkdir(parents=True, exist_ok=True)
    made = []
    for s in SCRIPT["steps"]:
        n = s["shot"]
        f = src / f"{n}.png"
        if not f.exists() or (only and n not in only):
            continue
        still(n, f).save(dst / f"{s['file']}.png")
        p = src / f"{n}_plain.png"
        still(n, p if p.exists() else f, labelled=False).save(dst / "plain" / f"{s['file']}.png")
        made.append(dst / f"{s['file']}.png")
        print(made[-1])
    if all((src / f"{n}.png").exists() for n, _ in SCRIPT["card"]):
        card(src).save(dst / "8-closing-card.png")
        made.append(dst / "8-closing-card.png")
    return made


if __name__ == "__main__":
    main(*sys.argv[1:])
