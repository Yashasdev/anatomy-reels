"""Healing Clock: one injury healing on screen while a big clock climbs from 0 days to a year (the format of a bone-
healing reel by @ortho_tidbits, 109K likes in Oct 2026, redrawn in our studio look with the CT femur from "11 types of
fracture"). Items live in banks/healing/ and post as "types" videos (the same slots, stock and checks), with
"series_name": "healing" so a hit makes the Healing Clock series hot (anatomy/hits.py) and its held sequels post next.

    python -m anatomy.healing release DIR [ids...]   # render items into DIR (<id>.mp4 + .json)
    python -m anatomy.healing preview ID DIR         # half size, quick
    python -m anatomy.healing stills ID DIR          # a contact sheet of key frames in minutes
    python -m anatomy.healing say ID                 # voice every line and print what whisper hears

The shot, second by second (all timings come from the narration):
  0 s      the whole femur under the studio light, the clock at 0 DAYS and the title; it snaps on frame 2
  ~1-3 s   the camera pushes in to the break ("The clock starts the moment it snaps.")
  stages   the camera stays on the break while the bone turns slowly under the lights; per stage the callus grows
           into its next form (clot, cartilage, new bone, thinning away), its name pins to it in yellow, the clock
           climbs through the stage's days, and the tracker fills 1/4 .. 4/4
  end      the camera pulls back to the opening framing; the clock lands on "1 YEAR+"; the comment question and the
           send line; the last frame matches the first (the video loops) and is the cover
"""

from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import time
import zlib
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter

from . import music, types
from .make import blender, ffmpeg
from .types import (BOLD, CAPTION, COVER_TAIL, FPS, LABEL, SR, YELLOW, callout, caption, font, shown, snap, speak,
                    studio, watermark, whoosh, wrap)

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text())
BREAK_AT = 2 / FPS     # the bone snaps on frame 2 (the winners open on the injury, with a crack on frame 1)
GAP = 0.42             # between lines
STAGE_LEAD = 0.25      # a stage's visuals start this long before its first line
PILL_Y, PILL_H = 322, 150   # the clock, under the ANATOMY ACE mark (to y 300)
ROW2_Y = 498           # the title / the stage tracker
NOTE_Y = 566           # the small "typical times" note


def items() -> list[dict]:
    out = []
    for p in sorted((ROOT / "banks" / "healing").glob("*.json")):
        for q in json.loads(p.read_text()):
            q = dict(q)
            q["script"] = [q["hook"], q["intro"]] + [x for s in q["stages"] for x in s["lines"]] + \
                q["end_lines"] + q["outro"]
            out.append(q)
    return out


def find(vid: str) -> dict:
    return next(q for q in items() if q["id"] == vid)


# --- the clock ------------------------------------------------------------------------------------------------
def clock_text(days: float, final: bool = False) -> tuple[str, str]:
    """(number, unit) as the clock shows it: days up to 3 weeks, then weeks up to 12, then months, then a year."""
    if final or days >= 365:
        return "1", "YEAR+"
    d = int(days)
    if d < 21:
        return str(d), "DAY" if d == 1 else "DAYS"
    if d < 84:
        return str(d // 7), "WEEKS"
    return str(min(11, max(3, int(d / 30.44)))), "MONTHS"


def plan(q: dict, lines: list[tuple[Path, float]]) -> tuple[list[dict], list[dict], float]:
    """The segments (Blender's timeline and the clock's) and the narration cues, from how long each line takes."""
    k = 0
    cues: list[dict] = []

    def say(at: float) -> float:
        nonlocal k
        cues.append({"line": k, "at": at, "text": shown(q["script"][k])})
        end = at + lines[k][1]
        k += 1
        return end

    t = say(0.12)
    t = say(t + GAP)
    segs = [{"kind": "break", "start": 0.0, "end": t + 0.15}]
    t += 0.15
    for j, s in enumerate(q["stages"]):
        start = t
        at = start + STAGE_LEAD
        for _ in s["lines"]:
            at = say(at) + GAP
        segs.append({"kind": "stage", "name": s["name"], "label": s["label"], "n": j + 1, "of": len(q["stages"]),
                     "clock": s["clock"], "start": start, "end": at - GAP + 0.35})
        t = segs[-1]["end"]
    start = t
    at = start + 0.35
    for _ in q["end_lines"]:
        at = say(at) + GAP
    segs.append({"kind": "end", "start": start, "end": at - GAP + 0.2})
    t = segs[-1]["end"]
    at = t + 0.1
    for _ in q["outro"]:
        at = say(at) + GAP
    segs.append({"kind": "outro", "start": t, "end": at - GAP + 1.3})
    assert k == len(q["script"]), "every line is said once"
    return segs, cues, segs[-1]["end"]


def clock_at(segs: list[dict], t: float) -> tuple[float, bool]:
    """Days on the clock at time t, and whether it's the final reading."""
    for sg in segs:
        if sg["start"] <= t < sg["end"]:
            if sg["kind"] == "break":
                return 0.0, False
            if sg["kind"] in ("end", "outro"):
                return 365.0, True
            a, b = sg["clock"]
            u = (t - sg["start"]) / max(0.01, sg["end"] - sg["start"] - 0.3)
            u = min(1.0, max(0.0, u))
            u = u * u * (3 - 2 * u)
            return a + (b - a) * u, False
    return 365.0, True


# --- drawing --------------------------------------------------------------------------------------------------
def pill(img: Image.Image, num: str, unit: str, pop: float, s: float, gold: bool = False) -> None:
    """The clock: a big yellow number and a white unit on a dark pill, centred under the mark."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    size = int(150 * s * (1 + 0.07 * pop))
    f = LABEL(size)
    gap = 26 * s
    wn, wu = d.textlength(num, font=f), d.textlength(unit, font=f)
    w = wn + gap + wu + 90 * s
    x0, y0 = img.width / 2 - w / 2, PILL_Y * s
    h = PILL_H * s
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=int(30 * s), fill=(14, 14, 18, 215))
    if gold:  # the last reading: a thin yellow rule under the pill
        d.rounded_rectangle([x0 + 30 * s, y0 + h - 9 * s, x0 + w - 30 * s, y0 + h - 4 * s], radius=int(3 * s),
                            fill=(*YELLOW, 255))
    base = y0 + h / 2 + size * 0.36  # Teko sits low: put the baseline so the caps look centred
    d.text((x0 + 45 * s, base), num, font=f, fill=(*YELLOW, 255), anchor="ls")
    d.text((x0 + 45 * s + wn + gap, base), unit, font=f, fill=(245, 246, 248, 255), anchor="ls")
    shadow = layer.getchannel("A").filter(ImageFilter.GaussianBlur(10 * s))
    img.paste((0, 0, 0), mask=shadow.point(lambda a: a * 0.3))
    img.paste(layer, mask=layer)


def headline(img: Image.Image, text: str, fade: float, s: float) -> None:
    """The title under the clock (the hook and the last frame): heavy white with a dark outline, one line."""
    if fade <= 0:
        return
    d = ImageDraw.Draw(img)
    for size in range(76, 40, -2):
        f = font("Montserrat.ttf", int(size * s), 900)
        if d.textlength(text, font=f) <= 820 * s:
            break
    col = tuple(int(255 * fade) for _ in range(3))
    d.text((img.width / 2, ROW2_Y * s), text, font=f, fill=col, anchor="mt", stroke_width=max(1, int(6 * s)),
           stroke_fill=(14, 14, 18))


def tracker(img: Image.Image, n: int, of: int, grow: float, fade: float, s: float) -> None:
    """STAGE n/of and a bar of `of` segments, the current one filling as its stage starts."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = int(255 * fade)
    seg_w, seg_h, gap = 118 * s, 14 * s, 12 * s
    label = f"STAGE {n}/{of}"
    f = BOLD(int(34 * s))
    lw = d.textlength(label, font=f)
    total = lw + 26 * s + of * seg_w + (of - 1) * gap
    x = img.width / 2 - total / 2
    y = (ROW2_Y + 22) * s
    d.text((x, y), label, font=f, fill=(255, 255, 255, a), anchor="lm", stroke_width=max(1, int(4 * s)),
           stroke_fill=(14, 14, 18, int(a * 0.9)))
    x += lw + 26 * s
    for i in range(of):
        box = [x, y - seg_h / 2, x + seg_w, y + seg_h / 2]
        d.rounded_rectangle(box, radius=int(7 * s), fill=(14, 14, 18, int(a * 0.75)))
        fill = 1.0 if i < n - 1 else grow if i == n - 1 else 0.0
        if fill > 0:
            d.rounded_rectangle([x, y - seg_h / 2, x + seg_w * fill, y + seg_h / 2], radius=int(7 * s),
                                fill=(*YELLOW, a))
        x += seg_w + gap
    img.paste(layer, mask=layer)


def note(img: Image.Image, text: str, fade: float, s: float) -> None:
    if fade <= 0 or not text:
        return
    d = ImageDraw.Draw(img)
    d.text((img.width / 2, NOTE_Y * s), text, font=BOLD(int(24 * s)), fill=tuple(int(c * fade) for c in (226, 229, 235)),
           anchor="mt", stroke_width=max(1, int(3 * s)), stroke_fill=(14, 14, 18))


def overlay(img: Image.Image, q: dict, segs: list[dict], t: float, anchors: dict, k: int, s: float,
            last_text: list) -> None:
    """Everything drawn over the 3D frame at time t (frame k)."""
    sg = next((x for x in segs if x["start"] <= t < x["end"]), segs[-1])
    days, final = clock_at(segs, t)
    num, unit = clock_text(days, final)
    if last_text and last_text[0][0] != (num, unit):
        last_text[0] = ((num, unit), t)
    elif not last_text:
        last_text.append(((num, unit), -1.0))
    pop = max(0.0, 1 - (t - last_text[0][1]) / 0.14) if last_text[0][1] >= 0 else 0.0
    pill(img, num, unit, pop, s, gold=final)
    if sg["kind"] == "break":
        headline(img, q["headline"], 1.0, s)
    elif sg["kind"] == "stage":
        fade = min(1.0, (t - sg["start"]) / 0.25)
        tracker(img, sg["n"], sg["of"], min(1.0, (t - sg["start"]) / 0.6), fade if sg["n"] == 1 else 1.0, s)
        note(img, q.get("note", ""), fade if sg["n"] == 1 else 1.0, s)
        a = anchors.get(k)
        if a and a["label"] == sg["name"]:
            age = t - sg["start"] - 0.5
            out = min(1.0, max(0.0, (sg["end"] - 0.12 - t) / 0.25))
            # out to the left of the bone, over the studio, outlined (the pin is on the callus's left edge)
            place = ((a["xy"][0] / s - 90, a["xy"][1] / s - 120), -1)
            callout(img, a["xy"], sg["label"], age, out, s, clamp=True, place=place)
    elif sg["kind"] == "end":
        headline(img, q["end_label"], min(1.0, (t - sg["start"]) / 0.3), s)
    else:  # the outro and the last frame (the cover): the title again, as in the first frame
        headline(img, q["headline"], min(1.0, (t - sg["start"]) / 0.3), s)
    watermark(img, s)


# --- sound ----------------------------------------------------------------------------------------------------
def plink(seed: int) -> np.ndarray:
    """A soft, falling plink as a new stage starts (Red Pen Prep's counter sound, synthesized)."""
    t = np.arange(int(0.35 * SR)) / SR
    hz = 1320 * np.exp(-t * 2.5) + 660
    x = np.sin(2 * np.pi * np.cumsum(hz) / SR) * np.exp(-t * 14) * np.clip(t / 0.004, 0, 1)
    return (x * 0.35).astype(np.float32)


def riser(length: float = 1.1) -> np.ndarray:
    t = np.arange(int(length * SR)) / SR
    noise_ = np.convolve(np.random.default_rng(5).uniform(-1, 1, len(t)), np.ones(20) / 20, mode="same")
    tone = np.sin(2 * np.pi * np.cumsum(220 + 660 * (t / length) ** 2) / SR)
    env = (t / length) ** 2.2
    return ((noise_ * 0.5 + tone * 0.25) * env * 0.5).astype(np.float32)


# --- render ---------------------------------------------------------------------------------------------------
def spec_for(q: dict, segs: list[dict], frames: int, out: Path, W: int, H: int, samples: int) -> dict:
    """The Blender spec. An item's "bone" ({"model", "part", "break_at", "flip", "spin"}: an atlas bone; none: the CT
    femur) and "bump" (the share of the hard callus that stays for good) go in only when set."""
    return {"root": str(ROOT), "out": str(out), "fps": FPS, "width": W, "height": H, "samples": samples,
            "frames": frames, "timeline": segs, "break_at": BREAK_AT, **{k: q[k] for k in ("bone", "bump", "callus_scale") if q.get(k)}}


def run_blender(spec: dict) -> None:
    r = subprocess.run([blender(), "-b", "--factory-startup", "-t", os.environ.get("BLENDER_THREADS", "4"),
                        "--python", str(ROOT / "render" / "healing_scene.py"), "--", json.dumps(spec)],
                       capture_output=True, text=True)
    if r.returncode or not (Path(spec["out"]) / "anchors.json").exists():
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit("Blender failed")


def build(q: dict, out: Path, scale: float = 1.0, samples: int = 32) -> float:
    W, H = int(1080 * scale), int(1920 * scale)
    work = Path(tempfile.mkdtemp(prefix="healing-"))
    lines = speak(q["script"], work / "voice")
    segs, cues, length = plan(q, lines)
    frames = int(round(length * FPS))
    run_blender(spec_for(q, segs, frames, work / "frames", W, H, samples))
    anchors = {int(k): v for k, v in json.loads((work / "frames" / "anchors.json").read_text()).items()}
    back = studio(W, H, True)
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp_video = work / "video.mp4"
    enc = subprocess.Popen([ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                            "-pix_fmt", "yuv420p", str(tmp_video)], stdin=subprocess.PIPE)
    last, state = None, []
    for k in range(frames):
        t = k / FPS
        img = back.copy()
        layer = Image.open(work / "frames" / f"{k:05d}.png").convert("RGBA")
        img.paste(layer, mask=layer)
        overlay(img, q, segs, t, anchors, k, scale, state)
        cue = next((c for c in reversed(cues) if c["at"] - 0.05 <= t < c["at"] + lines[c["line"]][1] + 0.35), None)
        if cue:
            caption(img, cue["text"], scale)
        enc.stdin.write(img.tobytes())
        last = img
    for _ in range(int(COVER_TAIL * FPS)):  # the last frame holds for the cover
        enc.stdin.write(last.tobytes())
    enc.stdin.close()
    enc.wait()
    total = frames / FPS + COVER_TAIL

    buf = np.zeros(int((total + 1) * SR), np.float32)

    def add(x, at, gain=1.0):
        a = int(at * SR)
        buf[a:a + len(x)] += x[: max(0, len(buf) - a)] * gain

    for c in cues:
        v, sr = sf.read(lines[c["line"]][0], dtype="float32")
        if sr != SR:
            v = np.interp(np.arange(0, len(v), sr / SR), np.arange(len(v)), v).astype(np.float32)
        add(v, c["at"])
    add(snap(2), BREAK_AT, 0.95)
    add(whoosh(0.6), 0.7, 0.35)
    for j, sg in enumerate(x for x in segs if x["kind"] == "stage"):
        add(plink(j), sg["start"] + 0.05, 0.8)
    end = next(x for x in segs if x["kind"] == "end")
    add(riser(), end["start"] - 1.1, 0.5)
    add(whoosh(0.8), end["start"] + 0.3, 0.4)
    track = music.render(q["music"], total).mean(axis=1)
    voiced = np.zeros(len(track), bool)
    for c in cues:
        voiced[int(c["at"] * SR): int((c["at"] + lines[c["line"]][1]) * SR)] = True
    duck = np.convolve(np.where(voiced, 0.45, 1.0), np.ones(4410) / 4410, mode="same")
    buf[: len(track)] += (track * duck * 0.15).astype(np.float32)
    wav = work / "sound.wav"
    sf.write(wav, buf[: int(total * SR)], SR)
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-i", str(tmp_video), "-i", str(wav),
                    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-ar", "48000", "-shortest", "-movflags", "+faststart", str(out)], check=True)
    last.save(out.with_suffix(".jpg"), quality=92)
    shutil.rmtree(work, ignore_errors=True)
    return total


def info(q: dict, seconds: float) -> dict:
    """The published json: a "types" video (same slots and stock) that names its series for the hit check."""
    out = types.info(q, seconds)
    out["series_name"] = q["series_name"]
    if q.get("release_on_hit"):  # a sequel: held until its series is hot (anatomy/studio.py)
        out["release_on_hit"] = q["release_on_hit"]
    return out


def release(folder: Path, ids: list[str], scale: float = 1.0) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    for q in items():
        if ids and q["id"] not in ids:
            continue
        q = {**q, "music": q.get("music") or music.pick(zlib.crc32(q["id"].encode()), styles=CONFIG.get("music_styles"))}
        t = time.time()
        seconds = build(q, folder / f"{q['id']}.mp4", scale=scale, samples=32 if scale == 1.0 else 12)
        (folder / f"{q['id']}.json").write_text(json.dumps(info(q, seconds), indent=1, ensure_ascii=False) + "\n")
        print(f"{q['id']}: {seconds:.1f} s video, {q['music']}, rendered in {time.time() - t:.0f} s", flush=True)


def stills(q: dict, folder: Path, scale: float = 0.5) -> Path:
    """Key frames at half size with every overlay drawn, in one contact sheet <id>-stills.jpg (every line timed at
    2.4 s, so the shots are about where they'll be)."""
    lines = [(Path("x"), 2.4)] * len(q["script"])
    segs, cues, length = plan(q, lines)
    W, H = int(1080 * scale), int(1920 * scale)
    picks = {0: "0.0 s", 3: "snap", int(1.6 * FPS): "push in"}
    for sg in segs:
        if sg["kind"] == "stage":
            for dt in (0.7, 2.0, sg["end"] - sg["start"] - 0.3):
                picks[int((sg["start"] + dt) * FPS)] = f"{sg['name']} +{dt:.1f}"
        if sg["kind"] in ("end", "outro"):
            picks[int((sg["start"] + 0.9) * FPS)] = f"{sg['kind']} +0.9"
    frames = int(round(length * FPS))
    picks[frames - 1] = "last (cover)"
    work = Path(tempfile.mkdtemp(prefix="healing-stills-"))
    spec = spec_for(q, segs, frames, work / "frames", W, H, 8)
    spec["only"] = sorted(picks)
    run_blender(spec)
    anchors = {int(k): v for k, v in json.loads((work / "frames" / "anchors.json").read_text()).items()}
    tiles = []
    for k, what in sorted(picks.items()):
        img = studio(W, H, True)
        layer = Image.open(work / "frames" / f"{k:05d}.png").convert("RGBA")
        img.paste(layer, mask=layer)
        t = k / FPS
        state: list = []
        overlay(img, q, segs, t, anchors, k, scale, state)
        cue = next((c for c in reversed(cues) if c["at"] - 0.05 <= t < c["at"] + 2.4 + 0.35), None)
        if cue:
            caption(img, cue["text"], scale)
        ImageDraw.Draw(img).text((10, H - 36), what, font=BOLD(24), fill=(255, 255, 0))
        tiles.append(img)
    cols = 6
    rows = -(-len(tiles) // cols)
    sheet = Image.new("RGB", (cols * W, rows * H), (20, 20, 20))
    for i, tile in enumerate(tiles):
        sheet.paste(tile, ((i % cols) * W, (i // cols) * H))
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / f"{q['id']}-stills.jpg"
    sheet.save(out, quality=85)
    for i, tile in enumerate(tiles):  # each still on its own too, for a close look
        tile.save(folder / f"{q['id']}-still-{i:02d}.jpg", quality=88)
    shutil.rmtree(work, ignore_errors=True)
    return out


if __name__ == "__main__":
    if sys.argv[1:2] == ["say"] and len(sys.argv) == 3:
        types.word_check(find(sys.argv[2]))
    elif sys.argv[1:2] == ["release"] and len(sys.argv) >= 3:
        release(Path(sys.argv[2]).expanduser(), sys.argv[3:])
    elif sys.argv[1:2] == ["stills"] and len(sys.argv) == 4:
        print(stills(find(sys.argv[2]), Path(sys.argv[3]).expanduser()))
    elif sys.argv[1:2] == ["preview"] and len(sys.argv) == 4:
        release(Path(sys.argv[3]).expanduser(), [sys.argv[2]], scale=0.5)
    else:
        raise SystemExit(__doc__)
