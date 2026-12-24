"""Puts the CPR video together (fmt-types-169 v2): labels and drawn marks that move with the action, captions, voice and sounds.

Every mark hangs on a point of the 3D scene (saved with each frame by cpr_act.exports), and every sound is timed by the
same clock as the movement: a push sounds when the chest is at its lowest, a footstep when the foot lands. All sounds are
made by code here and in types.py and diagnose.py: nothing is sampled, downloaded or licensed.
"""

from __future__ import annotations

import json
import math
import re
import subprocess
from concurrent.futures import ProcessPoolExecutor
from itertools import combinations
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter

from .cpr_act import ACTS, BEAT, FPS, Arrive, Both, Check, Help, Listen, Pads, Phone, Push, Shock, Swap, Where, go
from .cpr_pose import OUT
from .cpr_stills import DARK, H, SCRIPT, W, arcs, arrow, curve, dashes, head, heavy, lay, layer, spark
from .diagnose import chime, tick
from .types import BOLD, CAPTION, CAPTION_W, CAPTION_Y, SR, YELLOW, callout, caption, ffmpeg, font, heard, pop, speak, studio, thud, watermark, whoosh, wrap

WHITE, RED = (255, 255, 255), (255, 96, 64)
LOW = 0.40                                  # how far into a beat the chest is at its lowest (cpr_motion.amount)
CARD = 3.0
UP_AT = 1.5                                 # seconds into 4c: the voice goes from "down two inches" to "all the way back up"
COUNT = "One... two... three... four... five... six... seven... eight... nine... ten... eleven... twelve."      # one take: alone, "six" comes out wrong
VIDEO = SCRIPT["video"]
CAPTION_AT = {"5": 1650, "6": 1650, "7": 1650, "7b": 1650, "2": 1650, "0": 1620}


def lengths():
    """Each shot's first frame and number of frames."""
    out, at = {}, 0
    for v in VIDEO:
        n = int(round(ACTS[v["act"]].length * FPS))
        out[v["act"]] = (at, n)
        at += n
    return out, at


def pushes(act):
    """When the chest is at its lowest in this shot (seconds into it)."""
    n = ACTS[act].length
    first, last = {"4": (Push.START, n), "4c": (0, n), "4b": (0, n), "5": (0, n), "6a": (0, n), "6b": (0, n), "7b": (0, n)}.get(act, (0, 0))
    out = [t for t in np.arange(first, last, BEAT) + LOW * BEAT if t < last]
    if act == "6":
        out = [LOW * BEAT] + [t for t in np.arange(Shock.BACK, n, BEAT) + LOW * BEAT if t < n]
    if act == "7":
        out = [t for t in np.arange(0, Swap.GO - 0.01, BEAT) + LOW * BEAT] + [t for t in np.arange(Swap.IN, n, BEAT) + LOW * BEAT if t < n]
    return out


# --- voice ----------------------------------------------------------------------------------------------------------------
def read(p):
    x, sr = sf.read(p, dtype="float32")
    return np.interp(np.arange(0, len(x), sr / SR), np.arange(len(x)), x).astype(np.float32)


def lines():
    return [x for s in SCRIPT["steps"] for x in s["lines"]] + [SCRIPT["outro"]]


def plain(x):
    return re.sub(r"\[(.+?)\]\(.+?\)", r"\1", x)


def counts(speed=1.1):
    """The count, said in one go and cut into its twelve words at the quiet between them."""
    p, _ = speak([COUNT], OUT / "voice" / "count", speed=speed)[0]
    x, sr = sf.read(p, dtype="float32")
    n = int(0.02 * sr)
    e = np.convolve(np.abs(x), np.ones(n) / n, mode="same")
    edge = np.flatnonzero(np.diff(np.r_[0, (e < 0.012).astype(int), 0]))
    quiet = [(a, b) for a, b in zip(edge[::2], edge[1::2]) if b - a > 0.05 * sr and b < len(x) - 0.02 * sr]
    k = int(0.15 * sr) + np.argmin(e[int(0.15 * sr): int(0.45 * sr)])               # "one two" run together: cut at the t
    quiet = [(k, k)] + quiet
    six = [i for i, (a, b) in enumerate(quiet[1:], 1) if b - a < 0.09 * sr]              # the k in "six" isn't a gap
    quiet = [q for i, q in enumerate(quiet) if i not in six]
    assert len(quiet) == 11, f"{len(quiet) + 1} words in the count"
    cut = [0] + [(a + b) // 2 for a, b in quiet] + [len(x)]
    out = []
    for i, (a, b) in enumerate(zip(cut, cut[1:])):
        w = x[a:b].copy()
        w[-200:] *= np.linspace(1, 0, 200)
        f = OUT / "voice" / "count" / f"word{i:02d}.wav"
        sf.write(f, w, sr)
        out.append((f, len(w) / sr))
    return out


def onset(x):
    return np.flatnonzero(np.abs(x) > 0.25 * np.abs(x).max())[0]


def voice(check=True):
    """Every line and the twelve counts, spoken; whisper writes down what it hears."""
    d = OUT / "voice"
    said = speak(lines(), d, speed=SCRIPT["speed"])
    each = counts()
    if check:
        for (p, n), x in zip(said, lines()):
            print(f"{n:5.2f}s  {plain(x)}\n        heard: {' '.join(heard(p).split())}")
        row = np.zeros(int(13 * BEAT * SR), np.float32)
        for i, (p, _) in enumerate(each):
            x = read(p)
            a = int((0.4 + i * BEAT) * SR) - onset(x)
            row[a:a + len(x)] += x
        sf.write(d / "count" / "row.wav", row, SR)
        print("count on the beat, heard:", heard(d / "count" / "row.wav"), [round(n, 2) for _, n in each])
    return said, each


# --- drawn marks ------------------------------------------------------------------------------------------------------------
def back_out(u):
    """0 to 1 with a little overshoot: how things pop in."""
    u = min(max(u, 0.0), 1.0) - 1
    return 1 + 2.4 * u ** 3 + 1.4 * u ** 2


def ripple(d, at, age, r0=26, r1=110, col=YELLOW, w=9, life=0.40):
    """A ring that spreads from a touch and fades."""
    if not 0 <= age < life:
        return
    u = age / life
    r, a = r0 + (r1 - r0) * (1 - (1 - u) ** 2), int(255 * (1 - u) ** 0.8)
    d.ellipse([at[0] - r - 3, at[1] - r - 3, at[0] + r + 3, at[1] + r + 3], outline=(*DARK, int(a * 0.7)), width=w + 6)
    d.ellipse([at[0] - r, at[1] - r, at[0] + r, at[1] + r], outline=(*col, a), width=w)


def waves(d, at, face, t, col=YELLOW, near=48, gap=36, n=3, half=26, w=9, rate=2.6):
    """Sound arcs travelling outwards one after another."""
    k = int(t * rate * n) % (n + 1)
    show = [near + gap * i for i in range(k)] or [near]
    arcs(d, at, face, show, half, col, w)


def word(img, xy, text, size, age, col=YELLOW, fade=1.0, face="heavy", anchor="mm"):
    """Heavy lettering that pops in."""
    if age < 0 or fade <= 0:
        return
    k = back_out(age / 0.22)
    f = heavy(max(8, size * k)) if face == "heavy" else font("Teko.ttf", max(8, int(size * k)), 560)
    im, d = layer(img)
    a = int(255 * min(1, age / 0.08) * fade)
    x = xy[0]
    if anchor[0] == "m":                                                      # inside the phone's safe width
        half = d.textlength(text, font=heavy(size) if face == "heavy" else font("Teko.ttf", int(size), 560)) / 2
        x = min(max(x, 130 + half), 950 - half)
    d.text((x, xy[1]), text, font=f, fill=(*col, a), anchor=anchor, stroke_width=max(3, int(size * 0.08)), stroke_fill=(*DARK, a))
    lay(img, im)


def tag(img, pin, text, place, side, age, fade=1.0):
    if age >= 0 and fade > 0:
        callout(img, tuple(pin), text, age, fade, 1.0, clamp=True, place=(place, side))


def part_of(pts, a, b):
    """The stretch of a line from fraction a to b."""
    pts = np.array(pts, float)
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    q = np.linspace(a * s[-1], max(b, a + 0.01) * s[-1], 40)
    return np.c_[np.interp(q, s, pts[:, 0]), np.interp(q, s, pts[:, 1])].tolist()


def fade(t, end, by=0.2):
    return min(1.0, max(0.0, (end - t) / by))


def marks(act, t, m, img, info):
    """The moving marks of one frame."""
    n = ACTS[act].length
    im, d = layer(img)
    done = lambda: lay(img, im)  # noqa: E731
    if act == "0":
        if 0.12 < t < 1.05:
            waves(d, m["mouth"], -40, t, near=34, gap=20, n=3, w=6)
        done()
    if act == "1":
        for h in Check.TAPS:
            for k in ("hisL", "hisR"):
                ripple(d, m[k], t - h, 30, 104, WHITE, 8, 0.30)
        f = math.degrees(math.atan2(-(m["him"][1] - m["mouth"][1]), m["him"][0] - m["mouth"][0]))
        if any(a < t < b for a, b in ((0.25, 0.70), (0.84, 1.18), (1.34, 1.80), (1.92, 2.32))):
            waves(d, m["mouth"], f, t, near=70, gap=38)
        done()
        tag(img, m["hisL"], "TAP", (m["hisL"][0] + 60, m["hisL"][1] + 185), 1, t - Check.TAPS[0])
    if act == "1b":
        g = Listen.GASP
        if t > 0.75:
            line_ = part_of(m["chest"], 0, go(t, 0.75, 1.30))
            dashes(d, line_, YELLOW, 8, 22, 12)
        if t > 1.30:                                                         # a dot runs along the still chest, looking for a rise
            u = 0.5 - 0.5 * math.cos((t - 1.30) * 2 * math.pi / 1.5)
            x, y = part_of(m["chest"], 0, max(u, 0.02))[-1]
            d.ellipse([x - 17, y - 17, x + 17, y + 17], fill=(*DARK, 220))
            d.ellipse([x - 13, y - 13, x + 13, y + 13], fill=(255, 255, 255, 255))
        done()
        c = m["chest"][5]
        tag(img, c, "NOT RISING", (c[0] + 10, c[1] - 190), -1, t - 1.15, fade(t, g + 0.05))
        word(img, (540, 1360), "GASPING ≠ BREATHING", 62, t - g - 0.12, face="heavy")
    if act == "2a":
        for h, _ in Phone.TAPS:
            ripple(d, info["tip"], t - h, 20, 92, WHITE, 8, 0.32)
        s = Phone.TAPS[-1][0]
        if t > s + 0.08:
            waves(d, m["phone_a"], 180, t - s, near=40, gap=40, half=30, w=10)
            waves(d, m["phone_b"], 0, t - s, near=40, gap=40, half=30, w=10)
        done()
        tag(img, m["phone_a"], "ON SPEAKER", (m["phone_a"][0] - 60, m["phone_a"][1] + 170), -1, t - s - 0.05)
    if act == "2":
        if any(a < t < b for a, b in ((0.15, 0.5), (0.65, 0.95), (1.05, 1.55))):
            waves(d, m["mouth"], 170, t, near=52, gap=28, w=7)
        for k in range(4):
            ripple(d, m["box"], t - 0.75 - 0.5 * k, 60, 150, YELLOW, 8, 0.5)
        waves(d, m["phone_mid"], 90, t, near=40, gap=26, half=34, w=6)
        done()
    if act == "3a":
        land = Where.LAND
        if 0.5 < t < land + 0.25:
            k = 1.10 + 0.07 * math.sin((t - 0.6) * 2 * math.pi / 0.62)
            c = np.mean(m["ring"], 0)
            loop = (c + (np.array(m["ring"]) - c) * k)
            if t < 1.0:
                dashes(d, part_of(loop, 0, go(t, 0.5, 1.0)), YELLOW, 8)
            else:
                dashes(d, loop.tolist(), YELLOW, 8)
        ripple(d, m["spot"], t - land, 60, 190, YELLOW, 11, 0.45)
        done()
        tag(img, m["spot_end"], "LOWER HALF OF BREASTBONE", (m["spot_end"][0] + 40, 1330), -1, t - 1.05)
    if act == "3":
        ripple(d, m["hands"], t - Both.LAND, 80, 210, YELLOW, 11, 0.42)
        ripple(d, m["hands"], t - Both.LOCK, 80, 230, YELLOW, 11, 0.42)
        done()
        tag(img, m["hands"], "FINGERS LOCKED", (m["hands"][0] + 60, m["hands"][1] + 330), -1, t - Both.LOCK)
    if act == "4":
        sh = 0.5 * (np.array(m["shoulderL"]) + m["shoulderR"])
        wr = 0.5 * (np.array(m["wristL"]) + m["wristR"])
        if t > 0.85:
            dashes(d, part_of([sh, wr], 0, go(t, 0.85, 1.25)), YELLOW, 8, 22, 13)
            for q, a in ((sh, 0.85), (wr, 1.2)):
                ripple(d, q, t - a, 14, 70, YELLOW, 8, 0.35)
        done()
        tag(img, 0.5 * (sh + wr), "ARMS STRAIGHT", (sh[0] - 170, 0.5 * (sh + wr)[1] - 120), -1, t - 1.0)
    if act in ("4c", "4b"):
        a0, a1, now = m["top"], m["low"], m["touch"]
        c = (t / BEAT) % 1.0
        down = c < LOW + 0.02
        if act == "4c":
            x0 = m["hands"][0] + 120
            x1, x = x0 + 230, x0 + 78
            s = go(t, 0.0, 0.3)
            dashes(d, [(x0, a0[1]), (x0 + (x1 - x0) * s, a0[1])], WHITE, 7, 18, 12)
            dashes(d, [(x0, a1[1]), (x0 + (x1 - x0) * s, a1[1])], YELLOW, 7, 18, 12)
            y = now[1]
            if down:
                arrow(d, [(x, y - 190), (x, y - 100), (x, y)], RED, 20)
            else:
                arrow(d, [(x - 8, y + 125), (x - 8, y + 65), (x - 8, y)], WHITE, 20)          # on his chest, short of his face
            done()
            b = 1 + 0.10 * math.exp(-((c - LOW) / 0.12) ** 2)
            word(img, (310, a1[1] + 200), "2+ INCHES", 66 * b, t - 0.35, YELLOW, fade(t, UP_AT, 0.12))         # left of his face
            for j, row in enumerate(("ALL THE", "WAY UP")):
                word(img, (310, a1[1] + 170 + 84 * j), row, 78 * (1 + 0.06 * (c > 0.85)), t - UP_AT, YELLOW)
        else:
            x, y = m["hands"][0] - 150, m["wristL"][1]
            if down:
                arrow(d, [(x, y - 190), (x, y - 90), (x, y + 20)], RED, 20)
            done()
            tag(img, m["heart"], "HEART", (m["heart"][0] - 60, m["heart"][1] + 330), -1, t - 0.25)
            tag(img, m["brain"], "BRAIN", (m["brain"][0] - 30, m["brain"][1] - 420), 1, t - 0.95)
    if act == "5":
        c = m["hands"]
        k = t / BEAT - LOW
        b = k - math.floor(k)                                                 # 0 as the chest is lowest
        hit = math.exp(-b * 4.5) if k >= 0 else 0.0
        for rad, a, w in ((140 + 70 * hit, 255, 14), (190 + 120 * (1 - math.exp(-b * 3)), int(170 * math.exp(-b * 2.2)) if k >= 0 else 0, 8)):
            d.ellipse([c[0] - rad - 3, c[1] - rad - 3, c[0] + rad + 3, c[1] + rad + 3], outline=(*DARK, int(a * 0.7)), width=w + 6)
            d.ellipse([c[0] - rad, c[1] - rad, c[0] + rad, c[1] + rad], outline=(*YELLOW, a), width=w)
        got = math.floor(k) - 3
        on = go(t, 3.4 * BEAT, 4.0 * BEAT)
        if on > 0:
            for i in range(12):
                x, y = W / 2 + (i - 5.5) * 60, 1500
                R = (15 + (9 * hit if i == got - 1 else 0)) * on
                d.ellipse([x - R - 4, y - R - 4, x + R + 4, y + R + 4], fill=(*DARK, 215))
                d.ellipse([x - R, y - R, x + R, y + R], fill=(*YELLOW, 255) if i < got else (92, 95, 102, 255))
        done()
        if got >= 1:
            word(img, (830, 760) if t < ACTS["5"].CUT else (215, 900), str(min(got, 12)), 190 * (1 + 0.22 * hit), 1.0, YELLOW)
    if act == "6a":
        on = Arrive.ON
        ripple(d, m["power"], t - on, 24, 130, YELLOW, 10, 0.45)
        if t > on + 0.25:
            waves(d, m["aed"], 125, t - on, near=120, gap=44, half=28, w=10)
        done()
        tag(img, m["power"], "TURN IT ON", (m["power"][0] - 60, m["power"][1] + 185), -1, t - on - 0.02)
    if act == "6b":
        on = Pads.ON
        ripple(d, m["pad_right"], t - on - 0.12, 60, 170, YELLOW, 10, 0.45)
        ripple(d, m["pad_left"], t - on, 60, 170, YELLOW, 10, 0.45)
        done()
        tag(img, m["pad_left"], "PADS ON BARE CHEST", (m["pad_left"][0] - 40, 1400), 1, t - on)
    if act == "6":
        h = Shock.HIT
        if h <= t < h + 0.34:
            p = spark(d, m["pad_right"], m["pad_left"], seed=int((t - h) * FPS) // 2 + 3)
            glow = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ImageDraw.Draw(glow).line(p, fill=(255, 214, 90, 255), width=28, joint="curve")
            glow = glow.filter(ImageFilter.GaussianBlur(13))
            img.paste(glow, mask=glow)
            d.line(p, fill=(255, 205, 40, 255), width=10, joint="curve")
            d.line(p, fill=(255, 252, 225, 255), width=4, joint="curve")
        ripple(d, m["button"], t - h + 0.05, 20, 110, YELLOW, 9, 0.4)
        done()
        word(img, (540, 425), "HANDS OFF", 96, t - 0.62, RED, fade(t, Shock.BACK - 0.05))
        word(img, (540, 425), "PUSH AGAIN", 96, t - Shock.BACK, YELLOW)
    if act == "7":
        s = go(t, Swap.GO - 0.35, Swap.GO + 0.45)
        f = fade(t, Swap.IN + 0.9, 0.3)
        if s > 0.05 and f > 0:
            y = 470
            p = part_of(curve((800, y), (300, y), -90), 0, s)
            q = part_of(curve((300, y + 90), (800, y + 90), -90), 0, s)
            if len(p) > 3 and s > 0.15:
                arrow(d, p, (255, 200, 40), 13)
                arrow(d, q, (255, 96, 80), 13)
            im.putalpha(im.getchannel("A").point(lambda v: int(v * f)))
        done()
        word(img, (550, 516), "SWAP", 88, t - Swap.GO + 0.35, YELLOW, f)


def hook_title(img, k):
    """The title, there from the very first frame (it settles by a hair), clear of the brand mark."""
    im, d = layer(img)
    z = 100
    while d.textlength(SCRIPT["hook_title"], font=heavy(z)) > 730:
        z -= 1
    d.text((588, 292), SCRIPT["hook_title"], font=heavy(z * k), fill=(*WHITE, 255), anchor="mm", stroke_width=8, stroke_fill=(*DARK, 255))
    lay(img, im)


# --- one frame --------------------------------------------------------------------------------------------------------------
def step_head(img, text, age):
    """The step's title drops in on its first shot."""
    if age >= 0.25:
        return head(img, text)
    im = Image.new("RGB", img.size)
    im.paste(img)
    head(im, text)
    k = back_out(age / 0.25)
    dy = int((1 - k) * -120)
    box = (200, 220, 980, 360)
    strip = im.crop(box)
    a = Image.new("L", strip.size, int(255 * min(1, age / 0.1)))
    diff = Image.fromarray((np.abs(np.asarray(strip, int) - np.asarray(img.crop(box), int)).max(2) > 6).astype(np.uint8) * 255).filter(ImageFilter.GaussianBlur(1))
    img.paste(strip, (box[0], box[1] + dy), Image.fromarray((np.asarray(diff, float) * np.asarray(a, float) / 255).astype(np.uint8)))


def source(folder, act, i, every):
    """The rendered picture for frame i of a shot, and its marks."""
    j = i - i % every
    f = Path(folder) / act / f"{j:03d}"
    img = Image.open(f.with_suffix(".png")).convert("RGB")
    return (img if img.size == (W, H) else img.resize((W, H), Image.LANCZOS)), json.loads(f.with_suffix(".json").read_text())


def cues():
    """(first second, seconds, words) of every spoken line."""
    out, at = [], lengths()[0]
    d = [sf.info(str(OUT / "voice" / f"line{i:02d}.wav")).duration for i in range(len(lines()))]
    for v in VIDEO:
        for i, t in v["say"]:
            out.append((at[v["act"]][0] / FPS + t, d[i], i))
    out.append((lengths()[1] / FPS + 0.35, d[-1], len(d) - 1))
    return out


def balanced(d, text, f, width):
    """The same number of rows as wrap() gives, split so none is left with a lone word; a row likes to end at a comma."""
    words, n = text.split(), len(wrap(d, text, f, width))
    best = None
    for cut in combinations(range(1, len(words)), n - 1):
        rows = [" ".join(words[a:b]) for a, b in zip((0, *cut), (*cut, len(words)))]
        w = [d.textlength(r, font=f) for r in rows]
        if max(w) <= width:
            cost = max(w) - min(w) - 500 * sum(r[-1] in ",.?!" for r in rows[:-1])
            best = min(best or (cost, rows), (cost, rows))
    return best[1] if best else wrap(d, text, f, width)


def say(img, text, y):
    """The caption, its rows evened out."""
    rows = balanced(ImageDraw.Draw(img), text, CAPTION(52), CAPTION_W)
    for i, row in enumerate(rows):
        caption(img, row, 1.0, y=y + 62 * i - 31 * (len(rows) - 1))


def card_label(img, xy, rows, width):
    """A step's name in outlined white and what to do in near-black, both big enough for a phone, on the light sweep."""
    d = ImageDraw.Draw(img)
    d.text(xy, rows[0], font=BOLD(42), fill=WHITE, anchor="mt", stroke_width=5, stroke_fill=DARK)
    size = 34
    while d.textlength(rows[1], font=BOLD(size)) > width:
        size -= 1
    d.text((xy[0], xy[1] + 51), rows[1], font=BOLD(size), fill=(16, 18, 24), anchor="mt")


def card(folder, t, every):
    """The closing card: the six steps come up one by one, each still being done."""
    img = studio(W, H, True, backdrop={"light": [[182, 185, 190], [128, 132, 139]]})      # the gray of the video's own set
    hook_title(img, 1.0)
    cw, ch, gap = 392, 300, 24
    clip = {"1": "1", "2a": "2a", "3": "3", "4": "4c", "6": "6", "7": "7b"}
    first = {"1": 0.35, "2a": 0.05, "3": 0.5, "4": 0.0, "6": 0.6, "7": 0.2}
    where_ = {"1": (0.5, 0.445, 1.0), "2a": (0.52, 0.52, 0.9), "3": (0.5, 0.52, 0.95), "4": (0.45, 0.42, 1.0), "6": (0.5, 0.52, 1.0), "7": (0.46, 0.55, 1.0)}
    for i, (n, rows) in enumerate(SCRIPT["card"]):
        k = back_out((t - 0.08 * i) / 0.25)
        if t < 0.08 * i:
            continue
        a, L = clip[n], ACTS[clip[n]].length
        u = t % (6 * BEAT) if a == "4c" else min(first[n] + t * 0.36, Shock.BACK - 0.3) if a == "6" else (first[n] + t) % (L - 0.05)
        im, _ = source(folder, a, min(int(u * FPS), int(round(L * FPS)) - 1), every)
        fx, fy, fw = where_[n]
        w = W * fw
        h = w * ch / cw
        x0, y0 = min(max(W * fx - w / 2, 0), W - w), H * fy - h / 2
        kw, kh = max(8, int(cw * k)), max(8, int(ch * k))
        im = im.crop((int(x0), int(y0), int(x0 + w), int(y0 + h))).resize((kw, kh), Image.LANCZOS)
        m = Image.new("L", (kw * 2, kh * 2), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, kw * 2 - 1, kh * 2 - 1], 48, fill=255)
        cx, y = 480 + (-1 if i % 2 == 0 else 1) * (cw + gap) / 2, 372 + (i // 2) * (ch + 120)
        img.paste(im, (int(cx - kw / 2), int(y + ch / 2 - kh / 2)), m.resize((kw, kh), Image.LANCZOS))
        if t > 0.08 * i + 0.12:
            card_label(img, (cx, y + ch + 13), rows, cw + 16)
    return img


def frame(folder, i, every):
    at, total = lengths()
    T = i / FPS
    if i >= total:
        img = card(folder, T - total / FPS, every)
        cap = 1740
    else:
        k = next(j for j, v in enumerate(VIDEO) if at[v["act"]][0] <= i < sum(at[v["act"]]))
        v = VIDEO[k]
        act = v["act"]
        t = (i - at[act][0]) / FPS
        img, info = source(folder, act, i - at[act][0], every)
        info["tip"] = info["marks"].get("tip", info["marks"].get("phone_mid"))
        marks(act, t, info["marks"], img, info)
        if act == "0":
            hook_title(img, 1.0 + 0.06 * math.exp(-t * 9))
        else:
            new = VIDEO[k - 1]["head"] != v["head"]
            step_head(img, v["head"], t if new else 9)
        cap = CAPTION_AT.get(act, CAPTION_Y if CAPTION_Y > 1500 else 1580)
    for a, n, j in cues():
        if a - 0.05 <= T < a + n + (9 if j == len(lines()) - 1 else 0.25):
            say(img, plain(lines()[j]), cap)
    watermark(img, 1.0)
    return img


# --- sound --------------------------------------------------------------------------------------------------------------------
def env(t, up, k):
    return np.clip(t / up, 0, 1) * np.exp(-t * k)


def pulse(strong=False):
    """The beat of a push: a soft low knock, with a clearer tick on top when it's the beat to tap to."""
    t = np.arange(int(0.26 * SR)) / SR
    x = np.sin(2 * np.pi * (52 * t + 1.6 * (1 - np.exp(-t * 34)))) * env(t, 0.004, 15)
    if strong:
        x = x + 0.32 * np.sin(2 * np.pi * 1245 * t) * env(t, 0.001, 55) + 0.16 * np.sin(2 * np.pi * 2490 * t) * env(t, 0.001, 80)
    return (x / np.abs(x).max() * 0.6).astype(np.float32)


def tone(hz, n=0.16, up=0.008, k=9):
    t = np.arange(int(n * SR)) / SR
    x = (np.sin(2 * np.pi * hz * t) + 0.25 * np.sin(4 * np.pi * hz * t)) * env(t, up, k) * np.clip((n - t) / 0.02, 0, 1)
    return (x * 0.4).astype(np.float32)


def ringing(n=0.42):
    """A phone calling out: two close tones together."""
    t = np.arange(int(n * SR)) / SR
    x = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * np.clip(t / 0.02, 0, 1) * np.clip((n - t) / 0.04, 0, 1)
    return (x * 0.16).astype(np.float32)


def charge(n=0.62):
    """The AED charging: a rising whine."""
    t = np.arange(int(n * SR)) / SR
    f = 420 + 900 * (t / n) ** 1.6
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.clip(t / 0.15, 0, 1) * np.clip((n - t) / 0.03, 0, 1) * 0.20).astype(np.float32)


def zap(seed=5):
    t = np.arange(int(0.34 * SR)) / SR
    rng = np.random.default_rng(seed)
    buzz = np.sign(np.sin(2 * np.pi * 110 * t)) * 0.4 + rng.uniform(-1, 1, len(t)) * 0.6
    buzz = np.convolve(buzz, np.ones(9) / 9, mode="same") * (0.55 + 0.45 * np.sign(np.sin(2 * np.pi * 31 * t))) * env(t, 0.003, 11)
    x = buzz + 0.9 * np.sin(2 * np.pi * 58 * t) * env(t, 0.003, 14)
    return (x / np.abs(x).max() * 0.5).astype(np.float32)


def siren(n):
    """Far away: two slow alternating notes, dull, as if through a wall."""
    t = np.arange(int(n * SR)) / SR
    f = 560 + 190 * (0.5 + 0.5 * np.tanh(5 * np.sin(2 * np.pi * t / 1.1)))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR)
    return (x * np.clip(t / 0.5, 0, 1) * np.clip((n - t) / 0.4, 0, 1) * 0.12).astype(np.float32)


def sound(path):
    """The whole soundtrack: voice, pulses, effects, and a quiet bed of our own music where nobody is pushing."""
    from . import music
    at, total = lengths()
    end = total / FPS + CARD
    fx, say, beat = (np.zeros(int((end + 1) * SR), np.float32) for _ in range(3))

    def add(buf, x, t, gain=1.0):
        a = int(round(t * SR))
        if a >= 0:
            buf[a:a + len(x)] += x[: max(0, len(buf) - a)] * gain

    for t, _, i in cues():
        add(say, read(OUT / "voice" / f"line{i:02d}.wav"), t)
    s = {a: v[0] / FPS for a, v in at.items()}
    for i in range(12):                                                    # the count, on the beat
        x = read(OUT / "voice" / "count" / f"word{i:02d}.wav")
        add(say, x, s["5"] + (4 + i + LOW) * BEAT - onset(x) / SR, 0.85)
    for a in at:
        for t in pushes(a):
            loud = {"5": 0.95, "4": 0.8, "4c": 0.8, "4b": 0.8}.get(a, 0.5)
            add(beat, pulse(a == "5"), s[a] + t, loud)
    for a, t in s.items():
        if a not in ("0", "4c", "4b", "5"):                                # the pushing runs on through its own cuts
            add(fx, whoosh(), t - 0.12, 0.40)
    add(fx, thud(3), s["0"] + 0.76, 0.6)
    add(fx, thud(4), s["0"] + 1.40, 1.1)
    for act, k in (("0", 0.30), ("2", 0.22), ("7b", 0.28)):                 # shoes on the floor
        w = ACTS[act]().w
        for q in (x for side in w.steps.values() for x in side):
            if 0 <= q["down"] < ACTS[act].length:
                add(fx, thud(int(q["down"] * 100) + 7), s[act] + q["down"], k)
    add(fx, thud(9), s["0"] + 2.55, 0.35)
    for t in Check.TAPS:
        add(fx, pop(int(t * 100)), s["1"] + t, 0.45)
    add(fx, tone(330, 0.3, 0.02, 9), s["1b"] + 1.15, 0.35)
    add(fx, whoosh(0.42), s["1b"] + Listen.GASP, 0.45)
    for t, k in Phone.TAPS:
        add(fx, tone({"9": 852, "1": 697}.get(k, 620), 0.12) if k in "91" else tick(3), s["2a"] + t, 0.55 if k in "91" else 1.0)
    add(fx, ringing(), s["2a"] + Phone.TAPS[3][0] + 0.12, 0.5)
    add(fx, ringing(0.5), s["2a"] + Phone.TAPS[4][0] + 0.10, 0.9)
    add(fx, whoosh(0.22), s["2"] + 0.16, 0.45)
    add(fx, chime(), s["3a"] + 0.48, 0.55)
    add(fx, thud(11), s["3a"] + Where.LAND, 0.6)
    add(fx, thud(12), s["3"] + Both.LAND, 0.6)
    add(fx, tick(5), s["3"] + Both.LOCK, 0.9)
    add(fx, thud(13), s["6a"] + 0.52, 0.7)
    add(fx, pop(14), s["6a"] + Arrive.OPEN[1], 0.35)
    for k, hz in enumerate((660, 880)):
        add(fx, tone(hz, 0.16), s["6a"] + Arrive.ON + 0.02 + 0.13 * k, 0.6)
    add(fx, pop(15), s["6b"] + Pads.ON, 0.5)
    add(fx, charge(), s["6"] + Shock.HIT - 0.64, 0.45)
    add(fx, zap(), s["6"] + Shock.HIT, 0.75)
    add(fx, whoosh(0.4), s["7"] + Swap.GO + 0.1, 0.4)
    add(fx, siren(Help.length + 1.2), s["7b"] - 0.9, 0.55)
    for i in range(6):
        add(fx, pop(20 + i), total / FPS + 0.08 * i, 0.22)
    n = int(end * SR)
    bed = music.render("ambient-2", end).mean(axis=1)[:n].astype(np.float32)
    on = np.ones(n)
    for a in ("4", "4c", "4b", "5", "6a", "6b", "6", "7", "7b"):
        on[int(s[a] * SR): int((s[a] + ACTS[a].length) * SR)] = 0.0
    ease = np.ones(SR // 2) / (SR // 2)
    talk = np.convolve((np.abs(say[:n]) > 0.01).astype(np.float32), np.ones(4410) / 4410, mode="same").clip(0, 1)
    mix = say[:n] * 1.0 + (beat[:n] + fx[:n]) * (1 - 0.35 * talk) + bed * np.convolve(on, ease, mode="same") * (0.16 - 0.08 * talk)
    peak = np.abs(mix).max()
    sf.write(path, (mix / max(1.0, peak / 0.97)).astype(np.float32), SR)
    return end


# --- the file -----------------------------------------------------------------------------------------------------------------
def _chunk(a):
    folder, i0, i1, every, size, out = a
    enc = subprocess.Popen([ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{size[0]}x{size[1]}", "-r", str(FPS), "-i", "-",
                            "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "17", "-preset", "medium", str(out)], stdin=subprocess.PIPE)
    for i in range(i0, i1):
        im = frame(folder, i, every)
        enc.stdin.write((im if im.size == size else im.resize(size, Image.LANCZOS)).tobytes())
    enc.stdin.close()
    enc.wait()
    return str(out)


def build(width, out, every=1, size=(1080, 1920), workers=8):
    folder = OUT / f"v{width}"
    work = OUT / "work"
    work.mkdir(exist_ok=True)
    if not (OUT / "voice" / "count" / "word11.wav").exists():
        voice()
    end = sound(work / "sound.wav")
    n = int(round(end * FPS))
    step = 90
    jobs = [(str(folder), a, min(a + step, n), every, size, work / f"part{a:05d}.mp4") for a in range(0, n, step)]
    with ProcessPoolExecutor(workers) as ex:
        parts = list(ex.map(_chunk, jobs))
    (work / "parts.txt").write_text("".join(f"file '{p}'\n" for p in parts))
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(work / "parts.txt"), "-i", str(work / "sound.wav"),
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    print(out, round(end, 2), "seconds", n, "frames")


if __name__ == "__main__":
    voice()
