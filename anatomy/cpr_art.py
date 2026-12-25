"""Small pictures used inside the CPR video's 3D scenes: the phone's call screen, the AED's face and lid, its wall sign, a
pad. Drawn here (nothing downloaded), each with and without its lettering ("_plain") for the no-text stills.

    ~/.venvs/explain/bin/python -m anatomy.cpr_art        -> out/cpr/art/*.png
"""

from __future__ import annotations

import math

from PIL import Image, ImageDraw, ImageFilter

from .cpr_pose import OUT
from .types import BOLD, CAPTION, font

ART = OUT / "art"


def heavy(z):
    return font("Montserrat.ttf", z, 900)


def handset(d, cx, cy, r, col, ang=0.0):
    """A telephone handset, tilted by ang degrees."""
    im = Image.new("L", (400, 400), 0)
    q = ImageDraw.Draw(im)
    q.arc([60, 110, 340, 390], 200, 340, fill=255, width=52)
    q.rounded_rectangle([52, 188, 128, 268], 20, fill=255)
    q.rounded_rectangle([272, 188, 348, 268], 20, fill=255)
    im = im.rotate(ang, resample=Image.BICUBIC, center=(200, 210)).resize((int(r * 2), int(r * 2)), Image.LANCZOS)
    d._image.paste(col, (int(cx - r), int(cy - r * 1.02)), im)


def bolt(d, cx, cy, h, col):
    p = [(0.10, -0.5), (-0.30, 0.08), (-0.03, 0.08), (-0.12, 0.5), (0.30, -0.12), (0.03, -0.12)]
    d.polygon([(cx + x * h, cy + y * h) for x, y in p], fill=col)


def heart(d, cx, cy, w, col):
    pts = []
    for i in range(200):
        t = i / 200 * 2 * math.pi
        x = 16 * math.sin(t) ** 3
        y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
        pts.append((cx + x * w / 32, cy - y * w / 32))
    d.polygon(pts, fill=col)


def speaker(d, cx, cy, r, col):
    d.polygon([(cx - r * 0.75, cy - r * 0.25), (cx - r * 0.35, cy - r * 0.25), (cx, cy - r * 0.62), (cx, cy + r * 0.62), (cx - r * 0.35, cy + r * 0.25), (cx - r * 0.75, cy + r * 0.25)], fill=col)
    for k in (0.35, 0.62, 0.9):
        d.arc([cx - r * k + r * 0.02, cy - r * k, cx + r * k + r * 0.02, cy + r * k], -48, 48, fill=col, width=max(2, int(r * 0.12)))


def phone(text, on=True, wide=0):
    W, H = 720, 1500
    im = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(im)
    for y in range(H):
        t = y / H
        d.line([(0, y), (W, y)], fill=(int(20 + 14 * t), int(96 - 52 * t), int(70 - 26 * t)))
    cx = W / 2
    for k, a in ((250 + wide, 26), (205 + wide, 40), (165 + wide, 60)):                 # the call's rings
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(ov).ellipse([cx - k, 420 - k, cx + k, 420 + k], fill=(120, 255, 190, a))
        im.paste(ov, mask=ov)
    d.ellipse([cx - 128, 292, cx + 128, 548], fill=(52, 199, 89))
    handset(d, cx, 425, 100, (255, 255, 255), 135)
    if text:
        d.text((cx, 130), "911", font=heavy(190), fill=(255, 255, 255), anchor="mm")
        d.text((cx, 660), "Emergency", font=BOLD(66), fill=(235, 255, 243), anchor="mm")
        d.text((cx, 742), "00:07", font=CAPTION(58), fill=(190, 230, 208), anchor="mm")
    for x, lit in ((150, False), (360, on), (570, False)):
        c = (255, 255, 255) if lit else (70, 118, 100)
        d.ellipse([x - 88, 900, x + 88, 1076], fill=c)
        if x == 360:
            speaker(d, x - 4, 988, 58, (16, 74, 54) if lit else (225, 240, 232))
        elif x < 300:                                              # muted-mic-free: a plain microphone
            d.rounded_rectangle([x - 20, 938, x + 20, 1010], 20, fill=(225, 240, 232))
            d.arc([x - 38, 960, x + 38, 1036], 0, 180, fill=(225, 240, 232), width=9)
            d.line([(x, 1036), (x, 1052)], fill=(225, 240, 232), width=9)
        else:
            for i in range(9):
                gx, gy = x - 34 + 34 * (i % 3), 954 + 34 * (i // 3)
                d.ellipse([gx - 9, gy - 9, gx + 9, gy + 9], fill=(225, 240, 232))
    if text:
        for x, w in ((150, "mute"), (360, "speaker"), (570, "keypad")):
            d.text((x, 1112), w, font=CAPTION(36), fill=(214, 238, 226), anchor="mm")
    d.ellipse([cx - 104, 1210, cx + 104, 1418], fill=(255, 59, 48))
    handset(d, cx, 1318, 80, (255, 255, 255), 0)
    return im


def dial(typed, hit=None):
    """The keypad, with what has been typed so far ("9", "91", "911") and the key under the finger lit."""
    W, H = 720, 1500
    im = Image.new("RGB", (W, H), (16, 20, 28))
    d = ImageDraw.Draw(im)
    d.text((W / 2, 260), typed, font=heavy(250), fill=(255, 255, 255), anchor="mm")
    for i in range(9):
        x, y = 150 + 210 * (i % 3), 560 + 190 * (i // 3)
        on = str(i + 1) == hit
        d.ellipse([x - 84, y - 84, x + 84, y + 84], fill=(255, 255, 255) if on else (62, 70, 86))
        d.text((x, y), str(i + 1), font=heavy(96), fill=(16, 20, 28) if on else (255, 255, 255), anchor="mm")
    d.ellipse([W / 2 - 112, 1330 - 112, W / 2 + 112, 1330 + 112], fill=(52, 199, 89))
    handset(d, W / 2, 1333, 86, (255, 255, 255), 135)
    return im


def torso(d, x0, y0, s, line, pad):
    """A line drawing of a chest with the two pads where they go."""
    w = max(3, int(s * 0.022))
    P = lambda x, y: (x0 + x * s, y0 + y * s)  # noqa: E731
    d.line([P(0.36, 0.0), P(0.36, 0.10), P(0.12, 0.17), P(0.06, 0.30), P(0.10, 0.62), P(0.17, 0.62), P(0.20, 0.95)], fill=line, width=w, joint="curve")
    d.line([P(0.64, 0.0), P(0.64, 0.10), P(0.88, 0.17), P(0.94, 0.30), P(0.90, 0.62), P(0.83, 0.62), P(0.80, 0.95)], fill=line, width=w, joint="curve")
    d.arc([*P(0.24, 0.30), *P(0.50, 0.50)], 20, 150, fill=line, width=w)
    d.arc([*P(0.50, 0.30), *P(0.76, 0.50)], 30, 160, fill=line, width=w)
    for x, y, a in ((0.33, 0.25, 0), (0.74, 0.60, 0)):
        d.rounded_rectangle([*P(x - 0.085, y - 0.105), *P(x + 0.085, y + 0.105)], int(s * 0.03), fill=pad)
        bolt(d, *P(x, y), s * 0.12, (255, 255, 255))


def aed_face(text):
    W, H = 1100, 920
    im = Image.new("RGB", (W, H), (226, 230, 232))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([28, 28, W - 28, H - 28], 70, fill=(20, 132, 88))
    d.rounded_rectangle([70, 70, 640, 600], 44, fill=(238, 243, 241))
    torso(d, 150, 108, 420, (70, 82, 86), (232, 120, 28))
    heart(d, 850, 236, 250, (255, 255, 255))
    bolt(d, 850, 236, 150, (20, 132, 88))
    if text:
        d.text((850, 440), "AED", font=heavy(150), fill=(255, 255, 255), anchor="mm")
    for i in range(6):
        for j in range(3):
            d.ellipse([110 + i * 46, 690 + j * 46, 134 + i * 46, 714 + j * 46], fill=(12, 82, 56))
    d.ellipse([474, 676, 634, 836], fill=(120, 214, 96))
    d.arc([518, 716, 590, 796], -55, 235, fill=(255, 255, 255), width=13)
    d.line([(554, 706), (554, 756)], fill=(255, 255, 255), width=13)
    return im


def aed_lid(text):
    W, H = 1100, 760
    im = Image.new("RGB", (W, H), (236, 240, 241))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([24, 24, W - 24, H - 24], 60, outline=(20, 132, 88), width=16)
    torso(d, 250, 70, 610, (70, 82, 86), (232, 120, 28))
    return im


def sign(text):
    W, H = 800, 960
    im = Image.new("RGB", (W, H), (14, 140, 84))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([26, 26, W - 26, H - 26], 40, outline=(255, 255, 255), width=14)
    y = 360 if text else 480
    heart(d, W / 2, y, 480, (255, 255, 255))
    bolt(d, W / 2, y, 290, (14, 140, 84))
    if text:
        d.text((W / 2, 780), "AED", font=heavy(230), fill=(255, 255, 255), anchor="mm")
    return im


def pad(which):
    W, H = 460, 610
    im = Image.new("RGB", (W, H), (246, 248, 250))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([34, 34, W - 34, H - 34], 80, fill=(14, 92, 196))
    heart(d, W / 2, H * 0.47, 300, (255, 255, 255))
    bolt(d, W / 2, H * 0.46, 190, (14, 92, 196))
    return im


def main():
    ART.mkdir(parents=True, exist_ok=True)
    for name, f in (("phone", phone), ("aed_face", aed_face), ("aed_lid", aed_lid), ("sign", sign)):
        for text in (True, False):
            f(text).save(ART / f"{name}{'' if text else '_plain'}.png")
    for name, im in (("dial0", dial("")), ("dial1", dial("9", "9")), ("dial2", dial("91", "1")), ("dial3", dial("911", "1")), ("ring", phone(True, on=False)), ("ring2", phone(True, on=False, wide=22))):
        im.save(ART / f"{name}.png")
    b = Image.new("RGB", (200, 200), (255, 90, 10))
    bolt(ImageDraw.Draw(b), 100, 100, 170, (255, 255, 255))
    b.save(ART / "bolt.png")
    pad("x").save(ART / "pad.png")


if __name__ == "__main__":
    main()
