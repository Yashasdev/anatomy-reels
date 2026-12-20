"""Loop trials (Dec 19, 2026, from markdgang's trial-reel playbook): a 6-7 s seamless loop for Instagram trial reels,
posted by hand to non-followers, never through the studio queue.

    python -m anatomy.loop render SLUG DIR   # banks/loops/SLUG.json -> DIR/SLUG.mp4, DIR/SLUG.txt (caption), DIR/SLUG.json
    python -m anatomy.loop stills SLUG DIR   # a few frames at half size + the loop seam (last frame | first frame)
    python -m anatomy.loop caption SLUG      # print the caption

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
  "cam": {"zoom", "focus": [x, y, z], "turn": [centre, amplitude, cycles], "spin": degrees per loop}
         (parts; the fracture scene: {"d", "target": [x, y, z], "elev", "turn": [centre, amplitude, cycles]}),
  "moves": [{"parts", "pivot", "axes", "cycles", "keys": [[phase 0-1, rx, ry, rz, (tx, ty, tz)], ...]}]  phase 0 and 1
         are the same pose, so each cycle ends where the next starts,
  "wave": {"groups": [[part or band names], ...], "color", "strength", "width"}  a glow travelling through the groups in
         order, once a loop, wrapping from the last back to the first,
  "shift": [dx, dy]  pixels the 3D layer moves on screen (to sit under the hook), "backdrop" (as types.studio),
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
from PIL import Image, ImageDraw, ImageFilter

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
CROSSFADE = 0.25  # seconds of the music's loop point blended (the bar after the loop into its first bar)
MEDICAL = "For learning only, not medical advice."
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


def turn_at(cam: dict, phase: float) -> float:
    """The assembly's turn (degrees) at a phase of the loop: a sway about "turn"'s centre plus any whole spin."""
    centre, amp, cycles = (cam.get("turn") or [0, 0, 1]) + [1] * (3 - len(cam.get("turn") or [0, 0, 1]))
    return centre + amp * math.sin(2 * math.pi * cycles * phase) + cam.get("spin", 0) * phase


def wave_at(w: dict, i: int, phase: float) -> float:
    """How lit group i of n is (0-1) at a phase: a pulse that reaches each group in turn, once a loop, wrapping round."""
    n = len(w["groups"])
    d = (phase - i / n) % 1.0  # how long ago the pulse reached this group, in loops
    rise, hold, fall = 0.03, w.get("width", 0.14), 0.12
    if d < hold:
        return min(1.0, d / rise) if d < rise else 1.0
    if d < hold + fall:
        return 1.0 - (d - hold) / fall
    return 0.0


def parts_spec(q: dict, out: Path, W: int, H: int, samples: int, only: list[int] | None = None) -> tuple[Path, dict]:
    """render/types_scene.py's spec: one type, its event at frame 0, the loop's camera, moves and glows in seconds."""
    n, length = frames(q), seconds(q)
    show = json.loads(json.dumps(q["show"]))
    cam = q.get("cam", {})
    focus = cam.get("focus", [0, 0, 0])
    show["cam"] = [[k / FPS, cam.get("zoom", 1.0), turn_at(cam, k / n), focus] for k in range(n + 1)]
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
            "frames": 2 * n, "period": n, "types": sorted(set(names), key=names.index), "cam": q.get("cam", {}),
            "timeline": [{"kind": "flash", "start": 0.0, "end": 2 * n / FPS, "types": names * 2}], "blur": False,
            **q.get("stage", {})}
    if only:
        spec["only"] = only
    return ROOT / "render" / "loop_scene.py", spec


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
    cx, top, bot = x1 - a / 2, y0 + 0.04 * size, y0 + 1.0 * size  # a shaft and a head, as tall as the row
    shaft, neck = a * 0.4, bot - a * 0.62
    pts = [(cx - shaft / 2, top), (cx + shaft / 2, top), (cx + shaft / 2, neck), (cx + a / 2, neck), (cx, bot),
           (cx - a / 2, neck), (cx - shaft / 2, neck)]
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon([(x * s, y * s) for x, y in pts], fill=255)
    edge = mask.filter(ImageFilter.MaxFilter(2 * stroke + 1))  # the outline grows outward, so the arrow keeps its width
    layer.paste((14, 14, 18, 255), mask=edge)
    layer.paste((255, 255, 255, 255), mask=mask)
    shadow = layer.getchannel("A").filter(ImageFilter.GaussianBlur(8 * s))
    img.paste((0, 0, 0), mask=shadow.point(lambda v: v * 0.4))
    img.paste(layer, mask=layer)


def overlay(q: dict, W: int, H: int) -> Image.Image:
    """Everything 2D that sits over the 3D layer, the same on every frame: the hook and our mark."""
    s = W / 1080
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_hook(img, q["hook"], s)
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
        subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(video), "-i", str(wav), "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", str(out)], check=True)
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


def main(argv: list[str]) -> None:
    if len(argv) >= 2 and argv[0] == "caption":
        print(caption(load(argv[1])))
    elif len(argv) >= 3 and argv[0] == "render":
        q = load(argv[1])
        print(json.dumps(build(q, Path(argv[2]) / f"{q['id']}.mp4"), ensure_ascii=False))
    elif len(argv) >= 3 and argv[0] == "stills":
        print(stills(load(argv[1]), Path(argv[2])))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
