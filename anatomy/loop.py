"""Loop trials (Dec 19, 2026, from markdgang's trial-reel playbook): a 6-7 s seamless loop for Instagram trial reels,
posted by hand to non-followers, never through the studio queue.

    python -m anatomy.loop render SLUG DIR [--scale 0.5 --samples 8]   # banks/loops/SLUG.json -> DIR/SLUG.mp4,
                                             # DIR/SLUG.txt (caption), DIR/SLUG.json (a quick preview with --scale)
    python -m anatomy.loop stills SLUG DIR   # a few frames at half size + the loop seam (last frame | first frame)
    python -m anatomy.loop caption SLUG      # print the caption
    python -m anatomy.loop motion MP4 [--top Y]  # how much of the picture below the hook moves, frame by frame

CONSTANT MOTION (Yashas, Dec 20: the why-loops were "not moving at all, so no visual stimulus"): every second of every
loop moves. (a) The camera is always on a cyclic path, by default a 36-degree orbit and back twice a loop (a sine)
with a push-in and pull-out once a loop (a cosine, so the camera never stops); an item tunes it with
cam "turn" and "push". (b) The thing itself is always happening: keyed moves, glows that travel, particles that flow,
walls that squeeze, with no stretch over 0.5 s where nothing but the camera moves (tests/test_loop.py checks both
without rendering; `motion` measures a render: aim for an average of 3% or more and no still frame).
CAPTION POINTER: a smaller line under the hook, "Answer in caption 👇" (a question hook) or "Full list in caption 👇",
on every loop; an item's "pointer" overrides the words.

One clean 3D shot whose motion is cyclic (a turn that comes back to where it started, a back-and-forth, a glow that
travels round), one big hook line with a down arrow on screen the whole time, a music bed cut to whole bars with its
loop point crossfaded, and the whole payoff in the caption (the hook, mnemonics, a numbered list, the save line, one send line, the profile CTA,
at most 5 hashtags, the not-medical-advice line and the model credit). No voice, no captions, no end screen.

The 3D comes from the Types renderers, unchanged:
  "scene": "parts"     render/types_scene.py, one show ("show", the same keys as a Types show) held for the whole loop.
                       The loop keys below are turned into its per-second "cam", "moves" and "flares" keys here.
  "scene": "fracture"  render/loop_scene.py: render/fracture_scene.py's femur broken a different way on each beat
                       ("fractures": [names], one per beat), the camera swaying on a cycle.

Item keys (banks/loops/<slug>.json):
  "id", "hook" (ends with "↓"; the arrow is drawn), "music" (a track whose "beats" fill 6-7 s in whole frames),
  "beats" (the loop's length in beats), "scene", "show" / "fractures",
  "cam": {"zoom", "focus": [x, y, z], "turn": [centre, amplitude, cycles], "spin": degrees per loop, "push": 0-1, "push_cycles"}
         (parts; the fracture scene: {"d", "target": [x, y, z], "elev", "turn": [centre, amplitude, cycles], "push",
         "push_cycles", "sway": degrees the picture rocks, "pan": metres the target slides along the bone});
         "turn" defaults to CAM_TURN and "push" (how much closer the camera gets at mid-loop) to CAM_PUSH;
         "track": [[phase 0-1, x, y, z], ...] moves the focus along the subject (phase 1 the same point as phase 0,
         eased from key to key): the camera follows the story along the gut, or from the mouth to the forehead,
  "moves": [{"parts", "pivot", "axes", "cycles", "keys": [[phase 0-1, rx, ry, rz, (tx, ty, tz)], ...]}]  phase 0 and 1
         are the same pose, so each cycle ends where the next starts,
  "wave": {"groups": [[part or band names], ...], "color", "strength", "width", "offset"}  a glow travelling through the groups in
         order, once a loop, wrapping from the last back to the first,
  "shift": [dx, dy]  pixels the 3D layer moves on screen (to sit under the hook), "backdrop" (as types.studio),
  "pointer": the words of the line under the hook (default POINTER_Q for a question hook, else POINTER_LIST),
  "caption": {"mnemonics": [lines], "lists": [{"title", "items": [...]}], "send", "hashtags"} (items: short, <= ~60 characters), "credit", "sources", "for".
  "status": "draft", "scene": "draft": a caption and hook written and fact-checked ahead, with no 3D shot yet.
"""

from __future__ import annotations

import json
import math
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import music
from .make import blender, ffmpeg
from .types import BOLD, font, studio, watermark

ROOT = Path(__file__).resolve().parent.parent
BANK = ROOT / "banks" / "loops"
FPS = 30
SR = 44100
LENGTH = (6.0, 7.0)  # seconds, inclusive
HOOK_TOP, HOOK_X = 318, (120, 960)  # under the ANATOMY ACE mark (to y 300), inside the tall-phone crop
HOOK_BOTTOM = 1100  # the hook ends above this (below it, x 60-900 only, and the 3D lives there)
MAX_BYTES = 9_500_000
CROSSFADE = 0.25  # seconds of the music's loop point blended (the bar after the loop into its first bar)
MEDICAL = "For learning only, not medical advice."
CAM_TURN = [0, 18, 2]  # the default camera: a 36-degree orbit and back, twice a loop (Dec 20 renders: one slow orbit
CAM_PUSH = 0.2  # measured 2.3-2.8% moving; two orbits and a 20% push-in measured 5.1%), and 20% closer at mid-loop
MAX_STILL = 0.5  # seconds: the longest stretch with nothing but the camera moving
POINTER_Q, POINTER_LIST = "Answer in caption", "Full list in caption"  # + a pointing-down emoji (drawn)
EMOJI_FONT = Path("/System/Library/Fonts/Apple Color Emoji.ttc")  # macOS; elsewhere the pointer's arrow is drawn
SAVE = "Save this for your exam \U0001F4CC"


# --- items ---------------------------------------------------------------------------------------------------
def load(slug: str) -> dict:
    return json.loads((BANK / f"{slug}.json").read_text())


def items() -> list[dict]:
    return [json.loads(p.read_text()) for p in sorted(BANK.glob("*.json"))]


def bpm(track: str) -> int:
    """The track's tempo, drawn exactly as music.render draws it (the first number from its seeded generator)."""
    style = track.split("-")[0]
    lo, hi = music.SETTINGS[style]["bpm"]
    return int(np.random.default_rng(zlib.crc32(track.encode())).integers(lo, hi + 1))


def frames(q: dict) -> int:
    """The loop's length in frames: its beats of music, which must come out a whole number of frames."""
    n = q["beats"] * 60 / bpm(q["music"]) * FPS
    if abs(n - round(n)) > 1e-6:
        raise ValueError(f"{q['id']}: {q['beats']} beats of {q['music']} is {n:.3f} frames, not a whole number")
    return int(round(n))


def seconds(q: dict) -> float:
    return frames(q) / FPS


def hook_text(q: dict) -> str:
    """The hook without its arrow (the arrow is drawn), as the file name and the caption's first line use it."""
    return " ".join(q["hook"].replace("↓", "").split())


# --- cyclic motion -------------------------------------------------------------------------------------------
def tile(keys: list[list[float]], cycles: int, length: float) -> list[list[float]]:
    """Phase keys (0-1, phase 1 the same pose as phase 0) repeated `cycles` times over `length` seconds."""
    out = []
    for c in range(cycles):
        for k in keys:
            if c and k[0] == 0:
                continue  # the previous cycle's phase-1 key is this one's phase 0
            out.append([round((c + k[0]) / cycles * length, 6)] + list(k[1:]))
    return out


def cyclic(keys: list[list[float]]) -> bool:
    """Phase keys that start at 0, end at 1 and end in the pose they start in (so the next cycle follows on)."""
    return keys[0][0] == 0 and keys[-1][0] == 1 and list(keys[0][1:]) == list(keys[-1][1:]) and \
        all(a[0] < b[0] for a, b in zip(keys, keys[1:]))


def camera(q: dict) -> dict:
    """The item's camera with the defaults filled in: it always orbits and pushes in unless the item tunes them."""
    cam = dict(q.get("cam", {}))
    cam.setdefault("turn", list(CAM_TURN))
    cam.setdefault("push", CAM_PUSH)
    return cam


def focus_at(cam: dict, phase: float) -> list[float]:
    """The point the camera looks at: "focus", or along "track" (cyclic phase keys, eased between them)."""
    tr = cam.get("track")
    if not tr:
        return list(cam.get("focus", [0, 0, 0]))
    for a, b in zip(tr, tr[1:]):
        if a[0] <= phase <= b[0]:
            f = (phase - a[0]) / max(1e-9, b[0] - a[0])
            f = f * f * (3 - 2 * f)
            return [round(x + (y - x) * f, 6) for x, y in zip(a[1:], b[1:])]
    return list(tr[-1][1:])


def push_cycles(cam: dict) -> int:
    """How many times a loop the camera pushes in: "push_cycles", else as often as the orbit swings ("turn"'s cycles),
    so the push is fastest exactly where the orbit turns round (Dec 20: a push once a loop under a twice-a-loop orbit
    left near-still frames at 1/8 and 7/8 of the loop)."""
    t = cam.get("turn") or [0, 0, 1]
    return int(cam.get("push_cycles", t[2] if len(t) > 2 else 1))


def push_at(cam: dict, phase: float) -> float:
    """The camera's distance at a phase, as a share of its set distance: 1 at the loop point, 1 - push half-way through
    each push cycle."""
    return 1 - cam.get("push", 0.0) * (1 - math.cos(2 * math.pi * push_cycles(cam) * phase)) / 2


def turn_at(cam: dict, phase: float) -> float:
    """The assembly's turn (degrees) at a phase of the loop: a sway about "turn"'s centre plus any whole spin."""
    centre, amp, cycles = (cam.get("turn") or [0, 0, 1]) + [1] * (3 - len(cam.get("turn") or [0, 0, 1]))
    return centre + amp * math.sin(2 * math.pi * cycles * phase) + cam.get("spin", 0) * phase


def wave_at(w: dict, i: int, phase: float) -> float:
    """How lit group i of n is (0-1) at a phase: a pulse that reaches each group in turn, once a loop, wrapping round."""
    n = len(w["groups"])
    d = (phase - i / n + w.get("offset", 0.0)) % 1.0  # how long ago the pulse reached this group, in loops ("offset":
    # the share of a loop already gone at frame 0, so a loop can open on a later group)
    rise, hold, fall = 0.03, w.get("width", 0.14), 0.12
    top = 1.0 - 0.2 * max(0.0, d - rise) / max(1e-6, hold - rise)  # fading a little while lit, so it never holds still
    if d < hold:
        return d / rise if d < rise else round(top, 6)
    if d < hold + fall:
        return 0.8 * (1.0 - (d - hold) / fall)
    return 0.0


def parts_spec(q: dict, out: Path, W: int, H: int, samples: int, only: list[int] | None = None) -> tuple[Path, dict]:
    """render/types_scene.py's spec: one type, its event at frame 0, the loop's camera, moves and glows in seconds."""
    n, length = frames(q), seconds(q)
    show = json.loads(json.dumps(q["show"]))
    cam = camera(q)
    show["cam"] = [[k / FPS, round(cam.get("zoom", 1.0) * push_at(cam, k / n), 6), turn_at(cam, k / n),
                    focus_at(cam, k / n)] for k in range(n + 1)]
    show["moves"] = [{**{k: v for k, v in mv.items() if k not in ("cycles", "keys")},
                      "keys": tile(mv["keys"], mv.get("cycles", 1), length)} for mv in q.get("moves", [])]
    if q.get("wave"):
        w = q["wave"]
        show["flares"] = show.get("flares", []) + [
            {"parts": g, "color": w["color"], "strength": w.get("strength", 2.0),
             "keys": [[k / FPS, round(wave_at(w, i, k / n), 4)] for k in range(n + 1)]}
            for i, g in enumerate(w["groups"])]
    spec = {"root": str(ROOT), "out": str(out), "fps": FPS, "width": W, "height": H, "samples": samples, "frames": n,
            "timeline": [{"kind": "type", "name": "loop", "start": 0.0, "end": length, "crack": 0.0, "whip_in": False}],
            "shows": {"loop": show}, "blur": False, **q.get("stage", {})}
    if only:
        spec["only"] = only
    return ROOT / "render" / "types_scene.py", spec


def fracture_spec(q: dict, out: Path, W: int, H: int, samples: int, only: list[int] | None = None) -> tuple[Path, dict]:
    """render/loop_scene.py's spec: two loops of breaks (the second is rendered, so chips from the last break of the
    loop before carry into its first frames, as they do on every replay)."""
    n, names = frames(q), q["fractures"]
    if (2 * n) % (2 * len(names)):
        raise ValueError(f"{q['id']}: {n} frames don't split into {len(names)} even shots")
    spec = {"root": str(ROOT), "out": str(out), "fps": FPS, "width": W, "height": H, "samples": samples,
            "frames": 2 * n, "period": n, "types": sorted(set(names), key=names.index), "cam": camera(q),
            "timeline": [{"kind": "flash", "start": 0.0, "end": 2 * n / FPS, "types": names * 2}], "blur": False,
            **q.get("stage", {})}
    if only:
        spec["only"] = only
    return ROOT / "render" / "loop_scene.py", spec


# --- constant motion: what moves on each frame step, without rendering -----------------------------------------
def _changes(keys: list, t0: float, t1: float) -> bool:
    """Whether a keyed value ([[t, v, ...], ...], held before its first key and after its last) changes in t0-t1."""
    def vals(k):
        out = []
        for x in k[1:]:
            out += list(x) if isinstance(x, (list, tuple)) else [x]
        return out
    for k in keys:
        if not isinstance(k[0], (int, float)):
            raise ValueError(f"loop keys use seconds, not {k[0]!r}")
    ks = sorted(keys, key=lambda k: k[0])
    return any(a[0] < t1 and b[0] > t0 and any(abs(x - y) > 1e-6 for x, y in zip(vals(a), vals(b)))
               for a, b in zip(ks, ks[1:]))


def action(q: dict) -> list[bool]:
    """For each frame step of the loop (k -> k + 1, the last one wrapping to frame 0): is the subject itself doing
    something (a keyed move, a travelling glow, flowing particles, a squeezing wall, a bubble), camera aside?
    A fracture loop always is: each break drifts open through its whole shot (render/loop_scene.py)."""
    n = frames(q)
    if q["scene"] == "fracture":
        return [True] * n
    show = parts_spec(q, Path("/tmp/loop-action"), 54, 96, 1)[1]["shows"]["loop"]
    o = show.get("organ", {})
    if o.get("flows") or o.get("heart"):
        return [True] * n  # particles always running (whole path lengths a loop), a heart always beating
    channels = [mv["keys"] for mv in show.get("moves", [])] + [f["keys"] for f in show.get("flares", [])] + \
        [sc["keys"] for sc in show.get("sacs", [])] + [g["keys"] for g in o.get("glow", []) if g.get("keys")] + \
        [sw["keys"] for sw in o.get("swell", [])] + [lp["at"] for lp in o.get("lumps", [])] + \
        [lp[k] for lp in o.get("lumps", []) for k in ("grow", "glow_keys") if lp.get(k)] + \
        [fl["open"] for fl in o.get("flaps", []) if fl.get("open")] + \
        [v["grow"] for v in o.get("vessels", []) + o.get("rings", []) if v.get("grow")]
    return [any(_changes(ch, k / FPS, (k + 1) / FPS) for ch in channels) for k in range(n)]


def longest_still(flags: list[bool]) -> int:
    """The longest run of False in a cyclic list (the loop wraps)."""
    if not any(flags):
        return len(flags)
    run = best = 0
    for f in flags + flags:
        run = 0 if f else run + 1
        best = max(best, run)
    return min(best, len(flags))


def render_3d(q: dict, out: Path, scale: float, samples: int, only: list[int] | None = None) -> None:
    if q.get("status") == "draft":
        raise SystemExit(f"{q['id']} is a text-only draft: it gets its 3D shot once Yashas approves the format")
    W, H = int(1080 * scale), int(1920 * scale)
    make = fracture_spec if q["scene"] == "fracture" else parts_spec
    script, spec = make(q, out, W, H, samples, only)
    r = subprocess.run([blender(), "-b", "--factory-startup", "-t", os.environ.get("BLENDER_THREADS", "4"),
                        "--python", str(script), "--", json.dumps(spec)], capture_output=True, text=True)
    want = [out / f"{k:05d}.png" for k in (only or range(frames(q)))]
    if r.returncode or not all(p.exists() for p in want):
        print(r.stdout[-4000:], r.stderr[-3000:])
        raise SystemExit("Blender failed")


# --- the hook ------------------------------------------------------------------------------------------------
def hook_layout(text: str, s: float = 1.0) -> dict:
    """The hook's rows, size and boxes (1080 x 1920 units at s 1): the heaviest weight, as large as fits x 120-960 in
    at most 4 rows (with room for the arrow after the last row), from y 318 down; a "\n" forces a new row."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    text = text.replace("↓", "").strip()
    width = HOOK_X[1] - HOOK_X[0]
    for size in range(100, 40, -2):
        f = font("Montserrat.ttf", size, 900)
        arrow = size * 0.72
        rows = []
        for para in text.split("\n"):  # a "\n" in the hook forces a new row
            cur = ""
            for word in para.split():
                nxt = f"{cur} {word}".strip()
                if d.textlength(nxt, font=f) <= width or not cur:
                    cur = nxt
                else:
                    rows.append(cur)
                    cur = word
            rows.append(cur)
        if len(rows) <= 4 and max(d.textlength(r, font=f) for r in rows) <= width \
                and d.textlength(rows[-1], font=f) + 0.3 * size + arrow <= width:
            break
    lh = size * 1.1
    boxes = []
    for j, row in enumerate(rows):
        w = d.textlength(row, font=f) + (0.3 * size + arrow if j == len(rows) - 1 else 0)
        x0 = 540 - w / 2
        boxes.append([x0, HOOK_TOP + j * lh, x0 + w, HOOK_TOP + j * lh + size * 1.02])
    return {"size": size, "rows": rows, "line": lh, "boxes": boxes, "arrow": arrow}


def arrow_points(cx: float, top: float, bot: float, a: float) -> list[tuple[float, float]]:
    """A down arrow (a shaft and a head) a wide, from top to bot, centred on cx."""
    shaft, neck = a * 0.4, bot - a * 0.62
    return [(cx - shaft / 2, top), (cx + shaft / 2, top), (cx + shaft / 2, neck), (cx + a / 2, neck), (cx, bot),
            (cx - a / 2, neck), (cx - shaft / 2, neck)]


def pointer_text(q: dict) -> str:
    """The line under the hook that points at the caption: an item's "pointer", else by the hook's kind."""
    return q.get("pointer") or (POINTER_Q if hook_text(q).rstrip().endswith("?") else POINTER_LIST)


POINTER_SIZE = 44  # px at 1080 wide: well under the hook (70-100)


def pointer_layout(q: dict) -> dict:
    """The pointer's pill (1080 x 1920 units): centred under the hook's last row, the words then the emoji."""
    L = hook_layout(q["hook"])
    size = POINTER_SIZE
    f = font("Montserrat.ttf", size, 800)
    tw = ImageDraw.Draw(Image.new("RGB", (8, 8))).textlength(pointer_text(q), font=f)
    emoji = size * 1.3
    padx, pady = 26, 8
    w = padx + tw + 0.3 * size + emoji + padx
    top = L["boxes"][-1][3] + 0.32 * L["size"]
    h = pady + emoji + pady
    x0 = 540 - w / 2
    return {"size": size, "box": [x0, top, x0 + w, top + h], "text_xy": [x0 + padx, top + h / 2],
            "emoji": [x0 + padx + tw + 0.3 * size, top + pady, emoji]}


def emoji_image(char: str, px: int) -> Image.Image | None:
    """A colour emoji px tall (Apple Color Emoji, drawn at its 160 px size and scaled), or None without the font."""
    try:
        f = ImageFont.truetype(str(EMOJI_FONT), 160)
    except OSError:
        return None
    im = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((10, 10), char, font=f, embedded_color=True)
    bb = im.getbbox()
    if not bb:
        return None
    im = im.crop(bb)
    return im.resize((max(1, round(im.width * px / im.height)), px), Image.LANCZOS)


def draw_pointer(img: Image.Image, q: dict, s: float) -> None:
    """A dark see-through pill with the words in white and a pointing-down emoji (a drawn arrow without the font)."""
    P = pointer_layout(q)
    x0, y0, x1, y1 = (v * s for v in P["box"])
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle([x0, y0, x1, y1], radius=(y1 - y0) / 2, fill=(14, 14, 18, 170))
    f = font("Montserrat.ttf", int(P["size"] * s), 800)
    d.text((P["text_xy"][0] * s, P["text_xy"][1] * s), pointer_text(q), font=f, fill=(255, 255, 255, 255), anchor="lm")
    ex, ey, eh = P["emoji"]
    em = emoji_image("\U0001F447", max(1, int(eh * s)))
    if em is not None:
        layer.alpha_composite(em, (int(ex * s + (eh * s - em.width) / 2), int(ey * s)))
    else:
        a = eh * 0.62
        d.polygon([(x * s, y * s) for x, y in arrow_points(ex + eh / 2, ey + 0.06 * eh, ey + 0.96 * eh, a)],
                  fill=(255, 255, 255, 255))
    img.alpha_composite(layer)


def draw_hook(img: Image.Image, text: str, s: float) -> None:
    """White, heaviest weight, a dark outline and a soft shadow (as types.banner), and a drawn down arrow after the
    last row, pointing at the caption."""
    L = hook_layout(text)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = font("Montserrat.ttf", int(L["size"] * s), 900)
    stroke = max(1, int(7 * s))
    for j, row in enumerate(L["rows"]):
        x0, y0 = L["boxes"][j][0], L["boxes"][j][1]
        d.text((x0 * s, y0 * s), row, font=f, fill=(255, 255, 255, 255), anchor="lt", stroke_width=stroke,
               stroke_fill=(14, 14, 18, 255))
    x1, y0 = L["boxes"][-1][2], L["boxes"][-1][1]
    a, size = L["arrow"], L["size"]
    pts = arrow_points(x1 - a / 2, y0 + 0.04 * size, y0 + 1.0 * size, a)  # as tall as the row
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon([(x * s, y * s) for x, y in pts], fill=255)
    edge = mask.filter(ImageFilter.MaxFilter(2 * stroke + 1))  # the outline grows outward, so the arrow keeps its width
    layer.paste((14, 14, 18, 255), mask=edge)
    layer.paste((255, 255, 255, 255), mask=mask)
    shadow = layer.getchannel("A").filter(ImageFilter.GaussianBlur(8 * s))
    img.paste((0, 0, 0), mask=shadow.point(lambda v: v * 0.4))
    img.paste(layer, mask=layer)


def overlay(q: dict, W: int, H: int) -> Image.Image:
    """Everything 2D that sits over the 3D layer, the same on every frame: the hook, the caption pointer, our mark."""
    s = W / 1080
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_hook(img, q["hook"], s)
    draw_pointer(img, q, s)
    watermark(img, s)
    return img


def frame(q: dict, base: Image.Image, top: Image.Image, layer: Image.Image) -> Image.Image:
    s = base.width / 1080
    img = base.copy()
    dx, dy = (int(v * s) for v in q.get("shift", [0, 0]))
    img.paste(layer, (dx, dy), layer)
    img.paste(top, (0, 0), top)
    return img


# --- the caption ---------------------------------------------------------------------------------------------
CTA = "More every day \u2192 @the.anatomy.ace"


def caption(q: dict) -> str:
    """The payoff, always in this order (Yashas, Dec 20): the hook line; the mnemonic(s), if any ("mnemonics": [lines]);
    the numbered list(s), short lines; the save line; one send line naming a person; the profile CTA (the last line
    before the hashtags); at most 5 hashtags; the not-medical-advice line and the model credit. A number is never
    written "#3" (Buffer and Instagram count it as a hashtag)."""
    c = q["caption"]
    out = [hook_text(q), ""]
    out += list(c.get("mnemonics", [])) + ([""] if c.get("mnemonics") else [])
    for lst in c["lists"]:
        out += ([lst["title"]] if lst.get("title") else []) + [f"{i}. {x}" for i, x in enumerate(lst["items"], 1)] + [""]
    out += [c.get("save", SAVE), c["send"], CTA, "", " ".join(c["hashtags"][:5]), "", MEDICAL, f"{q['credit'].rstrip('.')}."]
    text = "\n".join(out)
    return re.sub(r"#(\d+)\b", r"No. \1", text)


# --- sound ---------------------------------------------------------------------------------------------------
def bed(q: dict) -> np.ndarray:
    """The music for one loop, stereo: whole bars from after the track's intro bar, the bar that follows the loop
    crossfaded into its start (equal power), so the end flows straight back into the beginning."""
    length = seconds(q)
    bar = 4 * 60 / bpm(q["music"])
    start = bar * max(1, math.ceil(1.0 / bar))  # past the track's 0.8 s fade-in and its chords-only first bar
    track = music.render(q["music"], start + length + CROSSFADE + 1.5)
    a, n, x = int(round(start * SR)), int(round(length * SR)), int(round(CROSSFADE * SR))
    seg = track[a: a + n + x].astype(np.float64)
    out = seg[:n].copy()
    t = np.linspace(0, 1, x)[:, None]
    out[:x] = seg[:x] * np.sin(t * math.pi / 2) + seg[n:n + x] * np.cos(t * math.pi / 2)
    rms = math.sqrt(float(np.mean(out ** 2))) or 1.0
    out *= 10 ** (-16 / 20) / rms  # a steady level (no loudnorm: its gain would drift across the loop)
    return (np.tanh(out * 1.1) / 1.1).astype(np.float32)


# --- checks --------------------------------------------------------------------------------------------------
def seam(around: list[Path], others: list[tuple[Path, Path]] = ()) -> dict:
    """The loop point against ordinary steps: `around` is the frames n-2, n-1, 0, 1 in loop order (the middle pair is
    the wrap), `others` more pairs of neighbouring frames. Mean abs difference per pixel (0-255) at quarter size; a
    seamless loop's wrap is no bigger than its ordinary steps (ratio about 1)."""
    def img(p):
        return np.asarray(Image.open(p).convert("RGB").resize((270, 480)), np.float32)

    def diff(a, b):
        return float(np.abs(img(a) - img(b)).mean())
    steps = [diff(around[0], around[1]), diff(around[2], around[3])] + [diff(a, b) for a, b in others]
    wrap = diff(around[1], around[2])
    med = float(np.median(steps))
    return {"wrap": round(wrap, 3), "steps": [round(x, 3) for x in steps], "ratio": round(wrap / max(1e-6, med), 2)}


# --- outputs -------------------------------------------------------------------------------------------------
def build(q: dict, out: Path, scale: float = 1.0, samples: int = 32) -> dict:
    W, H = int(1080 * scale), int(1920 * scale)
    n = frames(q)
    work = Path(tempfile.mkdtemp(prefix="loop-"))
    try:
        render_3d(q, work / "frames", scale, samples)
        base = studio(W, H, True, backdrop=q.get("backdrop")).convert("RGBA")
        top = overlay(q, W, H)
        comp = work / "comp"
        comp.mkdir()
        video = work / "video.mp4"
        enc = subprocess.Popen([ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                                "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17", "-preset", "medium",
                                "-pix_fmt", "yuv420p", str(video)], stdin=subprocess.PIPE)
        for k in range(n):
            img = frame(q, base, top, Image.open(work / "frames" / f"{k:05d}.png").convert("RGBA")).convert("RGB")
            if k in (0, 1, n // 2, n // 2 + 1, n // 2 + 10) or k >= n - 2:
                img.save(comp / f"{k:05d}.png")
            enc.stdin.write(img.tobytes())
        enc.stdin.close()
        if enc.wait():
            raise SystemExit("ffmpeg failed")
        wav = work / "bed.wav"
        sf.write(wav, bed(q), SR)
        out.parent.mkdir(parents=True, exist_ok=True)
        for crf in (None, 22, 25, 28):  # Instagram's upload cap is far off, but the samples stay under 10 MB
            vargs = ["-c:v", "copy"] if crf is None else ["-c:v", "libx264", "-crf", str(crf), "-preset", "slow",
                                                           "-pix_fmt", "yuv420p"]
            subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(video), "-i", str(wav), *vargs, "-c:a", "aac",
                            "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(out)], check=True)
            if out.stat().st_size <= MAX_BYTES:
                break
        c = lambda k: comp / f"{k:05d}.png"  # noqa: E731
        check = seam([c(n - 2), c(n - 1), c(0), c(1)], [(c(n // 2), c(n // 2 + 1))])
        side = Image.new("RGB", (W, H // 2))  # the loop point: the last frame | the first frame
        for i, k in enumerate((n - 1, 0)):
            side.paste(Image.open(comp / f"{k:05d}.png").resize((W // 2, H // 2)), (i * W // 2, 0))
        side.save(out.with_name(out.stem + "-seam.jpg"), quality=88)
        Image.open(comp / f"{n // 2 + 10:05d}.png").save(out.with_suffix(".jpg"), quality=92)  # mid-shot, past a beat
    finally:
        shutil.rmtree(work, ignore_errors=True)
    out.with_suffix(".txt").write_text(caption(q) + "\n")
    meta = {"id": q["id"], "format": "loop", "hook": hook_text(q), "seconds": round(n / FPS, 3), "frames": n,
            "music": q["music"], "bpm": bpm(q["music"]), "seam": check, "trial_reel": True}
    out.with_suffix(".json").write_text(json.dumps(meta, indent=1, ensure_ascii=False) + "\n")
    return meta


def stills(q: dict, folder: Path, scale: float = 0.5) -> Path:
    """A contact sheet at half size: frames across the loop, then the loop point (last frame | first frame)."""
    W, H = int(1080 * scale), int(1920 * scale)
    n = frames(q)
    picks = sorted({0, 1, n // 4 + 10, n // 2 + 10, 3 * n // 4 + 10, n - 2, n - 1})  # +10: mid-shot, past a beat
    work = Path(tempfile.mkdtemp(prefix="loopstills-"))
    try:
        render_3d(q, work / "frames", scale, 16, picks)
        base = studio(W, H, True, backdrop=q.get("backdrop")).convert("RGBA")
        top = overlay(q, W, H)
        imgs = {k: frame(q, base, top, Image.open(work / "frames" / f"{k:05d}.png").convert("RGBA")).convert("RGB")
                for k in picks}
        show = [0, n // 4 + 10, n // 2 + 10, 3 * n // 4 + 10, n - 1, 0]
        sheet = Image.new("RGB", (len(show) * W, H + 40), (20, 20, 20))
        d = ImageDraw.Draw(sheet)
        for i, k in enumerate(show):
            sheet.paste(imgs[k], (i * W, 40))
            d.text((i * W + 10, 6), f"frame {k}" + (" (loop point: last | first)" if i >= len(show) - 2 else ""),
                   font=BOLD(24), fill=(255, 255, 0))
        folder.mkdir(parents=True, exist_ok=True)
        out = folder / f"{q['id']}-stills.jpg"
        sheet.save(out, quality=85)
        for k in (0, n - 1):
            imgs[k].save(folder / f"{q['id']}-{k:03d}.png")
        tmp = work / "seam"
        tmp.mkdir()
        for k in (n - 2, n - 1, 0, 1):
            imgs[k].save(tmp / f"{k}.png")
        print(json.dumps({"seam": seam([tmp / f"{k}.png" for k in (n - 2, n - 1, 0, 1)])}))  # 1 = seamless
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return out


MOVING, STILL = 6, 0.5  # a pixel moves if it changes by more than 6 levels; a frame under 0.5% moving is still
AIM = 3.0  # % of the picture below the hook moving per frame, on average


def motion(mp4: Path, top: float | None = None) -> dict:
    """How much moves, frame to frame, below the hook: the share of pixels (135 x 240, gray) that change by more than
    6 levels, for every step including the loop point (last frame -> first). `top` (1080 x 1920 units) defaults to
    the bottom of the hook's last row, found from the file name (banks/loops/<slug>.json), else 700."""
    if top is None:
        slug = Path(mp4).stem.split(" - ")[0]
        top = hook_layout(load(slug)["hook"])["boxes"][-1][3] if (BANK / f"{slug}.json").exists() else 700
    raw = subprocess.run([ffmpeg(), "-v", "error", "-i", str(mp4), "-vf", "scale=135:240", "-pix_fmt", "gray",
                          "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
    a = np.frombuffer(raw, np.uint8).reshape(-1, 240, 135).astype(np.int16)[:, math.ceil(top * 240 / 1920):]
    steps = (np.abs(np.diff(a, axis=0)) > MOVING).mean(axis=(1, 2)) * 100
    wrap = float((np.abs(a[0] - a[-1]) > MOVING).mean() * 100)
    every = np.append(steps, wrap)
    still = [bool(x < STILL) for x in every]
    return {"file": Path(mp4).name, "frames": len(a), "mean": round(float(every.mean()), 2),
            "min": round(float(every.min()), 2), "still_frames": sum(still),
            "still_share": round(sum(still) / len(still) * 100, 1),
            "longest_still_s": round(longest_still([not x for x in still]) / FPS, 2),
            "loop_point": round(wrap, 2), "median": round(float(np.median(steps)), 2),
            "pass": bool(every.mean() >= AIM and not any(still))}


def main(argv: list[str]) -> None:
    if len(argv) >= 2 and argv[0] == "caption":
        print(caption(load(argv[1])))
    elif len(argv) >= 3 and argv[0] == "render":
        q = load(argv[1])
        opt = {k: float(argv[argv.index(f"--{k}") + 1]) for k in ("scale", "samples") if f"--{k}" in argv}
        meta = build(q, Path(argv[2]) / f"{q['id']}.mp4", opt.get("scale", 1.0), int(opt.get("samples", 32)))
        print(json.dumps(meta, ensure_ascii=False))
    elif len(argv) >= 2 and argv[0] == "motion":
        top = float(argv[argv.index("--top") + 1]) if "--top" in argv else None
        print(json.dumps(motion(Path(argv[1]), top), ensure_ascii=False))
    elif len(argv) >= 3 and argv[0] == "stills":
        print(stills(load(argv[1]), Path(argv[2])))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
