"""Build it: a body part built from nothing, step by step, one continuous shot (after @laboratoriohumano3d's "build a
hand" reel, 258K likes, Dec 2026), drawn in our navy studio. Items live in banks/build/ and post as "types" videos
(the same slots, stock and checks) with "series_name": "build". The 3D is render/build_scene.py.

    python -m anatomy.build release DIR [ids...]   # render items into DIR (<id>.mp4 + .json)
    python -m anatomy.build preview ID DIR         # half size, quick
    python -m anatomy.build stills ID DIR          # a contact sheet of key frames in minutes
    python -m anatomy.build say ID                 # voice every line and print what whisper hears

On screen: the big title over the hook (the finished hand bursts apart and is built again), then a header with the
step (STEP 3/9 · PHALANGES) and a bone counter that ticks as each bone lands, yellow labels pinned to the part being
named, the "try this" checklist during the test, captions, and at the end the finished hand with the count.
"""

from __future__ import annotations

import json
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
from .healing import plink
from .make import blender, ffmpeg
from .types import (BOLD, COVER_TAIL, FPS, SR, YELLOW, banner, callout, caption, font, line_speeds, pop, shown, speak,
                    studio, watermark, whoosh, wrap)

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text())
CAPTION_Y = 1450      # lower than the Types videos: the hand fills the middle
GREEN, RED = (90, 230, 120), (240, 80, 70)
LABELS = {"carpals": "CARPALS", "metacarpals": "METACARPALS", "phalanges": "PHALANGES", "boxer": "BOXER'S FRACTURE",
          "tendons": "FLEXOR TENDON", "pulleys": "PULLEY", "trigger": "TRIGGER FINGER", "thumb": "SADDLE JOINT",
          "test": "TENDON BANDS", "nerves": "DIGITAL NERVE"}
BONES_AT = {"carpals": 8, "metacarpals": 13, "phalanges": 27}


def items() -> list[dict]:
    out = []
    for p in sorted((ROOT / "banks" / "build").glob("*.json")):
        for q in json.loads(p.read_text()):
            q = dict(q)
            q["script"] = q["hook_lines"] + [x for s in q["steps"] for x in s["lines"]] + q["outro"]
            out.append(q)
    return out


def find(vid: str) -> dict:
    return next(q for q in items() if q["id"] == vid)


def plan(q: dict, lines: list[tuple[Path, float]]) -> tuple[list[dict], list[dict], float]:
    """Segments (the scene's timeline) and narration cues, from how long each line takes."""
    gap = q.get("line_gap", 0.26)
    k = 0
    cues: list[dict] = []

    def say(at: float) -> float:
        nonlocal k
        cues.append({"line": k, "at": at, "text": shown(q["script"][k])})
        end = at + lines[k][1]
        k += 1
        return end

    t = 0.1
    for i, _ in enumerate(q["hook_lines"]):
        t = say(t) + (gap if i < len(q["hook_lines"]) - 1 else 0)
    segs = [{"kind": "hook", "start": 0.0, "end": max(t + 0.25, 1.4)}]
    t = segs[0]["end"]
    for j, s in enumerate(q["steps"]):
        start, at, spans = t, t + 0.15, []
        for _ in s["lines"]:
            end = say(at)
            spans.append([round(at, 3), round(end, 3)])
            at = end + gap
        segs.append({"kind": "step", "name": s["name"], "label": s["label"], "n": j + 1, "of": len(q["steps"]),
                     "start": start, "end": spans[-1][1] + 0.25, "lines": spans})
        t = segs[-1]["end"]
    at = t + 0.15
    for _ in q["outro"]:
        at = say(at) + gap
    segs.append({"kind": "outro", "start": t, "end": at - gap + 1.3})
    assert k == len(q["script"]), "every line is said once"
    return segs, cues, segs[-1]["end"]


# --- drawing --------------------------------------------------------------------------------------------------
def header(img: Image.Image, q: dict, sg: dict, bones: int, pop_: float, s: float) -> None:
    """The title, the step pill and the bone counter, under the ANATOMY ACE mark (from y 300)."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    title = font("Montserrat.ttf", int(50 * s), 900)
    d.text((img.width / 2, 300 * s), q["headline"], font=title, fill=(255, 255, 255, 255), anchor="mm",
           stroke_width=max(1, int(5 * s)), stroke_fill=(10, 14, 30))
    f = BOLD(int(32 * s))
    step = f"STEP {sg['n']}/{sg['of']}"
    label = sg["label"]
    ws, wl = d.textlength(step, font=f), d.textlength(label, font=f)
    w = ws + wl + 70 * s
    x0, y0, h = img.width / 2 - w / 2, 345 * s, 58 * s
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=int(29 * s), fill=(10, 14, 30, 220))
    d.rounded_rectangle([x0, y0, x0 + ws + 36 * s, y0 + h], radius=int(29 * s), fill=(*YELLOW, 255))
    d.text((x0 + 18 * s, y0 + h / 2), step, font=f, fill=(14, 14, 18, 255), anchor="lm")
    d.text((x0 + ws + 54 * s, y0 + h / 2), label, font=f, fill=(255, 255, 255, 255), anchor="lm")
    if bones:
        g = font("Montserrat.ttf", int(40 * s * (1 + 0.18 * pop_)), 900)
        txt = f"{bones} BONES"
        d.text((img.width / 2, 446 * s), txt, font=g, fill=(*YELLOW, 255), anchor="mm", stroke_width=max(1, int(4 * s)),
               stroke_fill=(10, 14, 30))
    img.paste(layer, mask=layer)


def checklist(img: Image.Image, rows: list[tuple[str, str | None]], s: float) -> None:
    """The ring finger test, row by row (text, mark: None, "ok" or "no"), on a dark card under the header."""
    if not rows:
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = BOLD(int(38 * s))
    hd = font("Montserrat.ttf", int(40 * s), 900)
    x0, x1, y0 = 140 * s, 940 * s, 490 * s
    h = (78 + 54 * len(rows)) * s
    d.rounded_rectangle([x0, y0, x1, y0 + h], radius=int(26 * s), fill=(8, 12, 28, 215))
    d.text((x0 + 30 * s, y0 + 40 * s), "TRY THIS", font=hd, fill=(*YELLOW, 255), anchor="lm")
    w = max(2, int(5 * s))
    for i, (text, mark) in enumerate(rows):
        y = y0 + (100 + 54 * i) * s
        col = GREEN if mark == "ok" else RED if mark == "no" else (235, 238, 245)
        cx = x0 + 52 * s
        if mark == "ok":
            d.line([(cx - 13 * s, y), (cx - 4 * s, y + 10 * s), (cx + 14 * s, y - 12 * s)], fill=(*col, 255), width=w, joint="curve")
        elif mark == "no":
            d.line([(cx - 11 * s, y - 11 * s), (cx + 11 * s, y + 11 * s)], fill=(*col, 255), width=w)
            d.line([(cx - 11 * s, y + 11 * s), (cx + 11 * s, y - 11 * s)], fill=(*col, 255), width=w)
        else:
            d.ellipse([cx - 6 * s, y - 6 * s, cx + 6 * s, y + 6 * s], fill=(*col, 255))
        d.text((x0 + 88 * s, y), text, font=f, fill=(*col, 255), anchor="lm")
    img.paste(layer, mask=layer)


def check_rows(q: dict, sg: dict, t: float) -> list[tuple[str, str | None]]:
    """Which checklist rows show at t, with their marks, following the narration of the test step."""
    card = q["test_card"]
    (a0, _), (a1, e1), (a2, _), (a3, _) = sg["lines"][:4]
    if t >= a3 + 0.4 or t < a0:
        return []
    rows = []
    if t >= a0:
        rows += [(card[0], None), (card[1], None)]
    for i, frac in enumerate((0.05, 0.35, 0.66)):
        at = a1 + frac * (e1 - a1)
        if t >= at:
            rows.append((card[2 + i], "ok" if t >= at + 0.5 else None))
    if t >= a2:
        rows.append((card[5], "no" if t >= a2 + 1.1 else None))
    return rows


def end_card(img: Image.Image, q: dict, fade: float, s: float) -> None:
    if fade <= 0:
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = int(255 * fade)
    big = font("Montserrat.ttf", int(78 * s), 900)
    d.text((img.width / 2, 330 * s), "YOU BUILT A HAND", font=big, fill=(255, 255, 255, a), anchor="mt",
           stroke_width=max(1, int(7 * s)), stroke_fill=(10, 14, 30, a))
    d.text((img.width / 2, 430 * s), "27 BONES", font=font("Montserrat.ttf", int(56 * s), 900), fill=(*YELLOW, a),
           anchor="mt", stroke_width=max(1, int(6 * s)), stroke_fill=(10, 14, 30, a))
    img.paste(layer, mask=layer)


def overlay(img: Image.Image, q: dict, segs: list[dict], events: dict, anchors: dict, t: float, k: int,
            s: float) -> None:
    sg = next((x for x in segs if x["start"] <= t < x["end"]), segs[-1])
    if sg["kind"] == "hook":
        banner(img, q["headline"], 1.0, s)
    elif sg["kind"] == "step":
        landed = [x for x in events["counts"] if x <= t]
        bones = len(landed)
        pop_ = max(0.0, 1 - (t - landed[-1]) / 0.15) if landed and t - landed[-1] < 0.15 else 0.0
        header(img, q, sg, bones if sg["name"] in BONES_AT or bones >= 27 else bones, pop_, s)
        if sg["name"] == "test":
            checklist(img, check_rows(q, sg, t), s)
        a = anchors.get(k)
        if a:
            span = [kk for kk in anchors if anchors[kk]["label"] == a["label"]]
            first, last = min(span), max(span)
            age = (k - first) / FPS
            out = min(1.0, max(0.0, (last - k) / FPS / 0.25))
            callout(img, a["xy"], LABELS[a["label"]], age, out, s, clamp=True)
    else:
        end_card(img, q, min(1.0, (t - sg["start"]) / 0.3), s)
    watermark(img, s)


# --- render ---------------------------------------------------------------------------------------------------
def spec_for(segs: list[dict], frames: int, out: Path, W: int, H: int, samples: int) -> dict:
    return {"root": str(ROOT), "out": str(out), "fps": FPS, "width": W, "height": H, "samples": samples,
            "frames": frames, "timeline": segs}


def run_blender(spec: dict) -> None:
    r = subprocess.run([blender(), "-b", "--factory-startup", "-t", os.environ.get("BLENDER_THREADS", "4"),
                        "--python", str(ROOT / "render" / "build_scene.py"), "--", json.dumps(spec)],
                       capture_output=True, text=True)
    print("\n".join(x for x in r.stdout.splitlines() if x.startswith("BUILD")), flush=True)
    if r.returncode or not (Path(spec["out"]) / "anchors.json").exists():
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit("Blender failed")


def build(q: dict, out: Path, scale: float = 1.0, samples: int = 32) -> float:
    W, H = int(1080 * scale), int(1920 * scale)
    work = Path(tempfile.mkdtemp(prefix="build-"))
    lines = speak(q["script"], work / "voice", speed=line_speeds(q))
    segs, cues, length = plan(q, lines)
    frames = int(round(length * FPS))
    run_blender(spec_for(segs, frames, work / "frames", W, H, samples))
    anchors = {int(k): v for k, v in json.loads((work / "frames" / "anchors.json").read_text()).items()}
    events = json.loads((work / "frames" / "events.json").read_text())
    back = studio(W, H, True, backdrop=q.get("backdrop"))
    out.parent.mkdir(parents=True, exist_ok=True)
    tmp_video = work / "video.mp4"
    enc = subprocess.Popen([ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                            "-pix_fmt", "yuv420p", str(tmp_video)], stdin=subprocess.PIPE)
    last = None
    for k in range(frames):
        t = k / FPS
        img = back.copy()
        layer = Image.open(work / "frames" / f"{k:05d}.png").convert("RGBA")
        img.paste(layer, mask=layer)
        overlay(img, q, segs, events, anchors, t, k, scale)
        cue = next((c for c in reversed(cues) if c["at"] - 0.05 <= t < c["at"] + lines[c["line"]][1] + 0.3), None)
        if cue:
            caption(img, cue["text"], scale, CAPTION_Y)
        enc.stdin.write(img.tobytes())
        last = img
    for _ in range(int(COVER_TAIL * FPS)):
        enc.stdin.write(last.tobytes())
    enc.stdin.close()
    enc.wait()
    total = frames / FPS + COVER_TAIL

    buf = np.zeros(int((total + 1) * SR), np.float32)

    def add(x, at, gain=1.0):
        a = int(at * SR)
        if 0 <= a < len(buf):
            buf[a:a + len(x)] += x[: max(0, len(buf) - a)] * gain

    for c in cues:
        v, sr = sf.read(lines[c["line"]][0], dtype="float32")
        if sr != SR:
            v = np.interp(np.arange(0, len(v), sr / SR), np.arange(len(v)), v).astype(np.float32)
        add(v, c["at"])
    add(whoosh(0.7), events["scatter"] - 0.05, 0.6)
    for i, at in enumerate(events["landings"]):  # each bone clicks into place
        add(pop(100 + i), at + 0.2, 0.22)
    for i, at in enumerate(events["rings"]):
        add(plink(i % 4), at, 0.25)
    add(pop(7), events["snap"], 0.9)  # the trigger finger snapping straight
    add(plink(3), events["pen"], 0.5)
    for sg in segs:
        if sg["kind"] == "step":
            add(whoosh(0.45), sg["start"], 0.3)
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
    """The published json: a "types" video (same slots and stock), named as the Build it series."""
    out = types.info({**q, "hook": q["hook_lines"][0]}, seconds)
    out["series_name"] = q["series_name"]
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


def stills(q: dict, folder: Path, scale: float = 0.5, voiced: bool = False) -> Path:
    """Key frames at half size with every overlay drawn, in one contact sheet <id>-stills.jpg. Lines are timed at
    their real length when `voiced`, else about 2.8 words a second."""
    if voiced:
        work_v = Path(tempfile.mkdtemp(prefix="build-v-"))
        lines = speak(q["script"], work_v, speed=line_speeds(q))
    else:
        lines = [(Path("x"), 0.35 + len(shown(x).split()) / 3.3) for x in q["script"]]
    segs, cues, length = plan(q, lines)
    W, H = int(1080 * scale), int(1920 * scale)
    frames = int(round(length * FPS))
    picks = {0: "0.0 s", 15: "0.5 s burst"}
    for sg in segs:
        if sg["kind"] == "step":
            for i, (a, e) in enumerate(sg["lines"]):
                picks[int(((a + e) / 2) * FPS)] = f"{sg['name']} line {i + 1}"
            picks[int((sg["end"] - 0.15) * FPS)] = f"{sg['name']} end"
    picks[frames - 1] = "last (cover)"
    work = Path(tempfile.mkdtemp(prefix="build-stills-"))
    spec = spec_for(segs, frames, work / "frames", W, H, 8)
    spec["only"] = sorted(picks)
    run_blender(spec)
    anchors = {int(k): v for k, v in json.loads((work / "frames" / "anchors.json").read_text()).items()}
    events = json.loads((work / "frames" / "events.json").read_text())
    tiles = []
    for k, what in sorted(picks.items()):
        img = studio(W, H, True, backdrop=q.get("backdrop"))
        layer = Image.open(work / "frames" / f"{k:05d}.png").convert("RGBA")
        img.paste(layer, mask=layer)
        t = k / FPS
        overlay(img, q, segs, events, anchors, t, k, scale)
        cue = next((c for c in reversed(cues) if c["at"] - 0.05 <= t < c["at"] + lines[c["line"]][1] + 0.3), None)
        if cue:
            caption(img, cue["text"], scale, CAPTION_Y)
        ImageDraw.Draw(img).text((10, H - 36), what, font=BOLD(24), fill=(255, 255, 0))
        tiles.append(img)
    cols = 7
    rows = -(-len(tiles) // cols)
    sheet = Image.new("RGB", (cols * W, rows * H), (20, 20, 20))
    for i, tile in enumerate(tiles):
        sheet.paste(tile, ((i % cols) * W, (i // cols) * H))
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / f"{q['id']}-stills.jpg"
    sheet.save(out, quality=85)
    for i, tile in enumerate(tiles):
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
