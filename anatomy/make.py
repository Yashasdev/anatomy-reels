"""Make an anatomy reel from one question in a bank: narration, a 3D render of the organ with one part lit, and
the quiz layout on top, in the QuantProf-style look the other channels use (black, lime, serif captions).

    python -m anatomy.make heart-01            # renders out/heart-01.mp4 (Blender, Kokoro and FFmpeg needed)

Order of a reel: a challenge hook, the setup, the question with four choices, a 3-2-1 to comment, the
explanation, the answer ("It's A"), and why it matters. The last half second repeats the question frame, so the
platforms' cover shows the puzzle, not the answer.

Other formats (an item's "kind"; banks in banks/formats/, see anatomy/formats.py) use the same look, voice and
order with a different 3D layer:
  "missing"  the region turns with one bone hidden ("hide"); at the answer it fades back in glowing lime
  "zoom"     the camera starts on an extreme close-up of one part and pulls back until it's obvious ("zoom");
             at the answer the part lights up
Both show their hook in big letters for its first line. The classic quiz (no kind) renders exactly as before.

look="studio" (or an item's "look": "studio"; off by default, an A/B test from Nov 14, 2026): the realistic look of
the Types videos instead of the flat black card. The 3D layer renders over the light-gray studio sweep of
anatomy/types.py with soft light and realistic bone and tissue (render/blender_scene.py "studio"), casting a soft
shadow on the backdrop; the text is white or yellow with a dark outline and soft shadow, the choices sit on dark
glass, and the ANATOMY ACE tag hangs from the top as in the Types videos. Same timeline, layout and safe area.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import soundfile as sf
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
W, H, FPS, LAYER_FPS = 1080, 1920, 30, 15
SR = 44100
LIME, RED, GREEN, YELLOW, WHITE, GREY = (163, 230, 53), (239, 68, 68), (34, 197, 94), (250, 204, 21), (255, 255, 255), (150, 150, 150)
# Phone safe area (measured from Yashas's iPhone screenshot, Nov 9, 2026): Instagram shows the video from the top of
# the screen down to just above the message bar, so the top ~230 px sit under the clock and back button (the old
# header was hidden there), the username row starts at ~1630, the sides lose ~45 px, and the like/comment/share
# column covers x > ~920 from y ~1100 down. Everything that matters lives in y 240-1610 and x 60-900 in the lower half.
SAFE_TOP, SAFE_BOTTOM, SAFE_LEFT, SAFE_RIGHT_LOW = 240, 1610, 60, 900
MODEL_BOX = (80, 300, 920)  # x, y, size of the square 3D layer: near full size; the header sits over its empty top edge
LEAD_IN, GAP, COVER_TAIL = 0.5, 0.2, 0.5
FORMATS = {  # kind: (label in the header, lead-in before the first line)
    "missing": ("MISSING BONE", 0.25),
    "zoom": ("ZOOM OUT", 0.25),
}
FADE = 0.7  # seconds for the hidden bone to fade back in, or the part to light up
LOOKS = ("classic", "studio")
STUDIO_BOX = (120, 364, 840)  # the studio 3D layer: below the header, above the question, inside x 120-960
STUDIO_ZOOM = 1.5  # the studio model is drawn about this much bigger than the classic one, where it fits (Yashas, Nov 15)
STUDIO_X = (120, 900)  # studio text and choices: tall phones crop ~100 px a side, the like column covers x > 900


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


SERIF = lambda s: font("lmroman10-regular.otf", s)  # noqa: E731
SANS = lambda s: font("Inter-ExtraBold.otf", s)  # noqa: E731


def blender() -> str:
    for p in [os.environ.get("BLENDER", ""), "/Applications/Blender.app/Contents/MacOS/Blender", shutil.which("blender") or ""]:
        if p and Path(p).exists():
            return p
    raise SystemExit("Blender isn't installed (set BLENDER to its path)")


def ffmpeg() -> str:
    return shutil.which("ffmpeg") or __import__("imageio_ffmpeg").get_ffmpeg_exe()


# --- voice --------------------------------------------------------------------------------------------------
KOKORO = Path(os.environ.get("KOKORO_DIR", Path.home() / ".cache" / "kokoro"))
MODEL_URL = "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/"


# Words Kokoro says wrong, as the Kokoro phonemes to say instead. The list lives in anatomy/pronounce.json (with the
# dictionary each one was checked against and what Kokoro said on its own), so the One Take builders in
# ~/anatomy-motion-topics read the same words. Every voice line (quizzes, formats, Types videos) swaps them in; lines
# without them are voiced from plain text exactly as before.
PRONOUNCE_FILE = Path(__file__).resolve().parent / "pronounce.json"
PRONOUNCE = {w: v["phonemes"] for w, v in json.loads(PRONOUNCE_FILE.read_text())["words"].items()}


def respell(tokenizer, text: str, full: str | None = None, strict: bool = True) -> str | None:
    """The line as Kokoro phonemes with the PRONOUNCE words swapped in (full: the line already phonemized), or None
    when it has none of them. strict=False skips a word whose usual phonemes aren't there (marked by hand)."""
    from .types import _find
    words = [w.lower() for w in re.findall(r"[A-Za-z]+", text) if w.lower() in PRONOUNCE]
    if not words:
        return None
    full = full if full is not None else tokenizer.phonemize(text, "en-us").strip()
    pos = 0
    for w in words:
        try:
            i, j = _find(full, tokenizer.phonemize(w, "en-us").strip(), pos)
        except ValueError:
            if strict:
                raise
            continue
        full = full[:i] + PRONOUNCE[w] + full[j:]
        pos = i + len(PRONOUNCE[w])
    return full


def voice_lines(texts: list[str], out: Path, voice: str, speed: float) -> list[tuple[Path, float]]:
    import urllib.request

    from kokoro_onnx import Kokoro
    KOKORO.mkdir(parents=True, exist_ok=True)
    for name in ("kokoro-v1.0.onnx", "voices-v1.0.bin"):
        if not (KOKORO / name).exists():
            urllib.request.urlretrieve(MODEL_URL + name, KOKORO / name)
    k = Kokoro(str(KOKORO / "kokoro-v1.0.onnx"), str(KOKORO / "voices-v1.0.bin"))
    out.mkdir(parents=True, exist_ok=True)
    lines = []
    for i, t in enumerate(texts):
        said = t.replace("%", " percent")
        ph = respell(k.tokenizer, said)
        if ph:
            samples, sr = k.create(ph, voice=voice, speed=speed, lang="en-us", is_phonemes=True)
        else:
            samples, sr = k.create(said, voice=voice, speed=speed, lang="en-us")
        x = np.asarray(samples, np.float32)
        loud = np.flatnonzero(np.abs(x) > 0.01)
        x = x[max(loud[0] - 400, 0): loud[-1] + 2400] if len(loud) else x
        path = out / f"line{i:02d}.wav"
        sf.write(path, x, sr)
        lines.append((path, len(x) / sr))
    return lines


# --- sounds (made here, nothing licensed) ------------------------------------------------------------------
def tone(freq: float, dur: float, decay: float, gain: float) -> np.ndarray:
    t = np.arange(int(dur * SR)) / SR
    return (np.sin(2 * np.pi * freq * t) * np.exp(-t * decay) * gain).astype(np.float32)


SOUNDS = {"tick": lambda: tone(1800, 0.06, 60, 0.35), "pop": lambda: tone(660, 0.15, 25, 0.4),
          "bell": lambda: tone(1320, 1.0, 4, 0.35) + tone(1980, 1.0, 6, 0.15),
          "whoosh": lambda: (np.random.default_rng(1).uniform(-1, 1, int(0.5 * SR)) *
                             np.sin(np.linspace(0, np.pi, int(0.5 * SR))) * 0.25).astype(np.float32)}


def bed(length: float) -> np.ndarray:
    """A soft, slow pad under the voice."""
    t = np.arange(int(length * SR)) / SR
    chords = [(220.0, 261.63, 329.63), (174.61, 220.0, 261.63), (196.0, 246.94, 293.66), (164.81, 207.65, 246.94)]
    out = np.zeros(len(t), np.float32)
    for i in range(int(length // 2) + 1):
        a, b = int(i * 2 * SR), min(int((i + 1) * 2 * SR), len(t))
        if a >= len(t):
            break
        s = t[a:b] - t[a]
        env = np.minimum(1, s / 0.4) * np.minimum(1, (2 - s) / 0.4)
        out[a:b] += sum(np.sin(2 * np.pi * f * s) for f in chords[i % 4]) * env / 3
    return out * 0.05


# --- layout -------------------------------------------------------------------------------------------------
def centered(d: ImageDraw.ImageDraw, y: int, text: str, f, fill) -> None:
    w = d.textlength(text, font=f)
    d.text(((W - w) / 2, y), text, font=f, fill=fill)


def wrap(d, text: str, f, width: int) -> list[str]:
    lines, cur = [], ""
    for w in text.split():
        test = f"{cur} {w}".strip()
        if cur and d.textlength(test, font=f) > width:
            lines.append(cur)
            cur = w
        else:
            cur = test
    return lines + [cur]


def fit(d, text: str, face, size: int, width: float):
    """The largest font of `face` up to `size` that fits `text` in `width`."""
    while size > 26 and d.textlength(text, font=face(size)) > width:
        size -= 2
    return face(size)


def caption(d, text: str, word: int) -> None:
    """A word-group caption in a white box, the current word on a lime highlight, inside the phone safe area."""
    f = fit(d, text, SERIF, 46, SAFE_RIGHT_LOW - SAFE_LEFT - 44)
    words = text.split()
    widths = [d.textlength(w, font=f) for w in words]
    gap = d.textlength(" ", font=f)
    total = sum(widths) + gap * (len(words) - 1)
    x, y = SAFE_LEFT + 22 + (SAFE_RIGHT_LOW - SAFE_LEFT - 44 - total) / 2, 1534
    d.rounded_rectangle((x - 22, y - 12, x + total + 22, y + 62), 8, fill=WHITE)
    for i, (w, ww) in enumerate(zip(words, widths)):
        if i == word:
            d.rounded_rectangle((x - 6, y - 6, x + ww + 6, y + 56), 6, fill=LIME)
        d.text((x, y), w, font=f, fill=(0, 0, 0))
        x += ww + gap


def chunks(line: str, most: int = 4) -> list[str]:
    out, cur = [], []
    for w in line.split():
        cur.append(w)
        if len(cur) == most or re.search(r"[.,:;?!]$", w):
            out.append(" ".join(cur))
            cur = []
    return out + ([" ".join(cur)] if cur else [])


def hook_banner(d, text: str) -> None:
    """The hook in big letters near the top (formats only), on a black box so it reads over a close-up."""
    f = SANS(62)
    sentences = re.findall(r"[^.?!]+[.?!]?", text.upper())
    rows = [x.strip() for x in sentences if x.strip()]
    if len(rows) > 2 or any(d.textlength(r, font=f) > 800 for r in rows):
        rows = wrap(d, text.upper(), f, 800)
    elif len(rows) == 1 and d.textlength(rows[0], font=f) > 600:  # one long sentence: two balanced rows
        words = rows[0].split()
        cut = min(range(1, len(words)), key=lambda k: abs(d.textlength(" ".join(words[:k]), font=f)
                                                        - d.textlength(" ".join(words[k:]), font=f)))
        rows = [" ".join(words[:cut]), " ".join(words[cut:])]
    y = 372
    w = max(d.textlength(r, font=f) for r in rows)
    d.rounded_rectangle(((W - w) / 2 - 30, y - 16, (W + w) / 2 + 30, y + 78 * len(rows) + 6), 16, fill=(0, 0, 0),
                        outline=LIME, width=4)
    for k, r in enumerate(rows):
        centered(d, y + 78 * k, r, f, WHITE)


def choice_boxes(d, choices: list[str], marks: dict[int, tuple]) -> None:
    f, badge = SERIF(44), SANS(30)
    for i, c in enumerate(choices):
        col, row = i % 2, i // 2
        cw = (SAFE_RIGHT_LOW - SAFE_LEFT - 16) / 2
        x0, y0 = SAFE_LEFT + col * (cw + 16), 1292 + row * 88
        box = (x0, y0, x0 + cw, y0 + 78)
        if i in marks:
            d.rounded_rectangle(box, 14, fill=tuple(int(v * 0.3) for v in marks[i]), outline=marks[i], width=6)
        else:
            d.rounded_rectangle(box, 14, fill=(0, 0, 0), outline=WHITE, width=2)
        d.ellipse((x0 + 22, y0 + 14, x0 + 72, y0 + 64), fill=WHITE)
        lw = d.textlength("ABCD"[i], font=badge)
        d.text((x0 + 47 - lw / 2, y0 + 19), "ABCD"[i], font=badge, fill=(0, 0, 0))
        g = fit(d, c, SERIF, 40, cw - 104)
        d.text((x0 + 88, y0 + 39 - g.size * 0.55), c, font=g, fill=WHITE)


# --- the studio look -----------------------------------------------------------------------------------------
def studio_fonts():
    from .types import BOLD, CAPTION
    return BOLD, CAPTION


def outlined(d, xy, text: str, f, fill, anchor: str = "mt", stroke: int = 4) -> None:
    d.text(xy, text, font=f, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=(12, 12, 14, 235))


def studio_caption(d, text: str, word: int) -> None:
    """White words with a dark outline (the Types captions), the word being said in yellow, inside x 120-900."""
    _, CAPTION = studio_fonts()
    f = fit(d, text, CAPTION, 50, STUDIO_X[1] - STUDIO_X[0] - 20)
    words = text.split()
    widths = [d.textlength(w, font=f) for w in words]
    gap = d.textlength(" ", font=f)
    x = (STUDIO_X[0] + STUDIO_X[1]) / 2 - (sum(widths) + gap * (len(words) - 1)) / 2
    for i, (w, ww) in enumerate(zip(words, widths)):
        outlined(d, (x, 1534), w, f, (246, 222, 64) if i == word else WHITE, anchor="lt")
        x += ww + gap


def studio_choices(d, choices: list[str], marks: dict[int, tuple]) -> None:
    """The four choices on dark glass, in the same 2 x 2 grid, inside x 120-900."""
    BOLD, CAPTION = studio_fonts()
    badge = BOLD(30)
    cw = (STUDIO_X[1] - STUDIO_X[0] - 16) / 2
    for i, c in enumerate(choices):
        x0, y0 = STUDIO_X[0] + (i % 2) * (cw + 16), 1292 + (i // 2) * 88
        box = (x0, y0, x0 + cw, y0 + 78)
        if i in marks:
            d.rounded_rectangle(box, 16, fill=(*(int(v * 0.35) for v in marks[i]), 225), outline=marks[i], width=6)
        else:
            d.rounded_rectangle(box, 16, fill=(16, 17, 20, 185), outline=(255, 255, 255, 200), width=2)
        d.ellipse((x0 + 20, y0 + 14, x0 + 70, y0 + 64), fill=WHITE)
        d.text((x0 + 45, y0 + 39), "ABCD"[i], font=badge, fill=(16, 17, 20), anchor="mm")
        g = fit(d, c, CAPTION, 40, cw - 104)
        d.text((x0 + 86, y0 + 39), c, font=g, fill=WHITE, anchor="lm")


def soft_shadow(img: Image.Image, layer: Image.Image, at: tuple[int, int]) -> None:
    """The model's soft shadow on the studio backdrop: its own outline, blurred, a little below and to the right
    (the key light is up and to the left), and a darker, tighter one right under it for contact."""
    a = layer.getchannel("A")
    for blur, offset, strength in ((26, (18, 30), 0.30), (8, (5, 9), 0.22)):
        sh = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v, k=strength: int(v * k))
        img.paste((14, 15, 18), (at[0] + offset[0], at[1] + offset[1]), sh)


def studio_text(img: Image.Image, overlay: Image.Image) -> None:
    """Puts the text layer on with a soft dark shadow under it, so it reads over the bright middle of the sweep."""
    shadow = overlay.getchannel("A").filter(ImageFilter.GaussianBlur(7)).point(lambda v: int(v * 0.4))
    img.paste((0, 0, 0), (0, 0), shadow)
    img.paste(overlay, (0, 0), overlay)


# --- the reel -----------------------------------------------------------------------------------------------
def studio_frame(q, backdrop, work, tt, k, edge, kind, reveal_at, starts, lines, ask_line, answer_line,
                 countdown_at, cue_words) -> Image.Image:
    """One frame in the studio look: the same elements, timing and places as the classic frame in build()."""
    BOLD, CAPTION = studio_fonts()
    img = backdrop.copy()
    layer = Image.open(work / "layer" / f"f{k:04d}.png").convert("RGBA")
    if kind and tt >= reveal_at:
        lit = Image.open(work / "reveal" / f"f{k:04d}.png").convert("RGBA")
        layer = Image.blend(layer, lit, min(1.0, (tt - reveal_at) / FADE))
    layer.putalpha(ImageChops.multiply(layer.getchannel("A"), edge))
    soft_shadow(img, layer, STUDIO_BOX[:2])
    img.paste(layer, STUDIO_BOX[:2], layer)
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    mid = W / 2
    if kind:
        outlined(d, (mid, 250), FORMATS[kind][0], BOLD(44), WHITE)
        outlined(d, (mid, 312), f"#{q['day']} · {q['title']}" if q.get("day") else q["title"], CAPTION(40), WHITE)
        if tt < starts[0] + lines[0][1] + GAP:
            hook_banner(d, q["lines"][0])
        elif q.get("note") and tt < starts[answer_line]:
            outlined(d, (mid, 372), q["note"], CAPTION(36), WHITE)
    else:
        outlined(d, (mid, 250), q.get("label", "ANATOMY CHECK"), BOLD(44), WHITE)
        outlined(d, (mid, 312), f"#{q.get('day', 1)} · {q['title']}", CAPTION(40), (235, 238, 242))
    if tt >= starts[ask_line]:
        f = fit(d, q["question"], BOLD, 50, STUDIO_X[1] - STUDIO_X[0])
        outlined(d, (mid, 1222), q["question"], f, (246, 222, 64))
        marks = {q["answer_index"]: GREEN, q["trap_index"]: RED} if tt >= starts[answer_line] else {}
        studio_choices(d, q["choices"], marks)
    if tt >= starts[answer_line]:
        outlined(d, (mid, 380), q["choices"][q["answer_index"]], BOLD(54), LIME, stroke=5)
    if countdown_at <= tt < countdown_at + 3:
        # the 3-2-1 sits beside "Comment your answer", so it never covers the bigger model (or its lit part)
        num, f, cy = 3 - int(tt - countdown_at), BOLD(46), 1554  # ring y 1509-1599
        tw = d.textlength("Comment your answer", font=f)
        x0 = mid - (tw + 24 + 84) / 2
        outlined(d, (x0, cy), "Comment your answer", f, WHITE, anchor="lm")
        cx = x0 + tw + 24 + 42
        d.ellipse((cx - 45, cy - 45, cx + 45, cy + 45), outline=(12, 12, 14, 235), width=12)
        d.ellipse((cx - 42, cy - 42, cx + 42, cy + 42), outline=(246, 222, 64), width=7)
        outlined(d, (cx, cy), str(num), f, (246, 222, 64), anchor="mm")
    else:
        cur = next((c for c in cue_words if c[0] <= tt < c[1]), None)
        if cur:
            studio_caption(d, cur[2], cur[3])
    studio_text(img, ov)
    return img


def build(q: dict, out: Path, voice: str = "af_heart", speed: float = 1.25, engine: str = "", look: str = "") -> float:
    engine = engine or os.environ.get("ANATOMY_ENGINE", "BLENDER_EEVEE_NEXT")
    look = look or q.get("look") or "classic"
    if look not in LOOKS:
        raise ValueError(f"unknown look {look!r} (one of {LOOKS})")
    studio = look == "studio"
    kind = q.get("kind") if q.get("kind") in FORMATS else None
    work = Path(tempfile.mkdtemp(prefix=f"anatomy-{q['id']}-"))
    lines = voice_lines(q["lines"], work / "voice", voice, speed)
    ask_line = q["ask_line"]                      # the narration line that asks the question (choices appear)
    answer_line = q["answer_line"]                # the line that says "It's A" (marks appear)
    # timeline: lead-in, each line with a gap, and the 3-2-1 right after the question
    starts, t = [], FORMATS[kind][1] if kind else LEAD_IN
    for i, (_, sec) in enumerate(lines):
        starts.append(t)
        t += sec + GAP
        if i == ask_line:
            countdown_at = t
            t += 3.0
    length = t + 0.3
    cover_at = starts[ask_line] + lines[ask_line][1]

    # the 3D layer, rendered once for the whole length at 15 fps
    # one full turn is enough: the model only spins, so later frames repeat it (saves a quarter of the render)
    turn = q.get("degrees_per_second", 24)
    frames = min(int(length * LAYER_FPS) + 1, round(360 * LAYER_FPS / turn))
    if kind and q.get("sway"):  # one back-and-forth swing, then it repeats
        frames = min(int(length * LAYER_FPS) + 1, round(q["sway"][1] * LAYER_FPS))
    if kind == "zoom":  # the camera moves, so no frame repeats
        frames = int(length * LAYER_FPS) + 1
    spec = {"model": str(ROOT / "assets" / "models" / f"{q['model']}.blend"), "out": str(work / "layer"),
            "frames": frames, "fps": LAYER_FPS, "highlight": q.get("highlight", []), "engine": engine,
            "width": MODEL_BOX[2], "height": MODEL_BOX[2], "distance": q.get("distance", 4.2),
            "degrees_per_second": turn, "start_degrees": q.get("start_degrees", -20), "focus": q.get("focus", False)}
    reveal_at = starts[answer_line]
    layer_index = lambda tt: int(tt * LAYER_FPS) % frames + 1  # noqa: E731
    if kind:
        later = sorted({layer_index(k / FPS) for k in range(int(reveal_at * FPS), int(length * FPS) + 1)})
        spec.update({"hide": q.get("hide", []), "glow": True, "focus_on": q.get("focus_on") or q.get("hide"),
                     "reveal": {"parts": q["reveal"], "frames": later, "out": str(work / "reveal")}})
        for key in ("lift", "sway"):
            if key in q:
                spec[key] = q[key]
    if kind == "zoom":  # pull back until the countdown ends, so the last of it shows the whole region
        z = q["zoom"]
        spec["zoom"] = {"target": z.get("target", q["reveal"]), "aim": z.get("aim", [0.5, 0.5, 0.5]),
                        "start": z.get("start", 0.03), "orbit": z.get("orbit", 20),
                        "frames": int((countdown_at + 3.0 - z.get("early", 0.0)) * LAYER_FPS)}
    if studio:  # the model fills the space between the header and the question
        spec.update(studio=True, width=STUDIO_BOX[2], height=STUDIO_BOX[2],
                    fit=[STUDIO_ZOOM * MODEL_BOX[2] / STUDIO_BOX[2], 0.94])
    threads = ["-t", os.environ["BLENDER_THREADS"]] if os.environ.get("BLENDER_THREADS") else []
    r = subprocess.run([blender(), "-b", "--factory-startup", *threads, "--python",
                        str(ROOT / "render" / "blender_scene.py"), "--", json.dumps(spec)], capture_output=True, text=True)
    if r.returncode or not (work / "layer" / "f0001.png").exists():
        raise RuntimeError(f"Blender failed for {q['id']}:\n{(r.stdout + r.stderr)[-3000:]}")

    header_title = SANS(44)
    header_sub = SERIF(42)
    frame_dir = work / "frames"
    frame_dir.mkdir()
    cue_words = []  # (start, end, chunk text, word index) for captions
    for (path, sec), s, text in zip(lines, starts, q["lines"]):
        groups = chunks(text)
        weights = [len(w) + 2 for g in groups for w in g.split()]
        edges = np.cumsum(weights) / sum(weights) * sec
        k = 0
        for g in groups:
            for wi, _ in enumerate(g.split()):
                a = s + (edges[k - 1] if k else 0)
                cue_words.append((a, s + edges[k], g, wi))
                k += 1

    n = int(length * FPS)
    cover = None
    edge = None
    backdrop = None
    if studio:
        from .types import studio as sweep, watermark
        backdrop = sweep(W, H, True)
    if studio:  # the fitted model stays inside its square; a light edge only guards against a hard line
        edge = Image.new("L", (STUDIO_BOX[2],) * 2, 0)
        ImageDraw.Draw(edge).rectangle((8, 8, STUDIO_BOX[2] - 8, STUDIO_BOX[2] - 8), fill=255)
        edge = edge.filter(ImageFilter.GaussianBlur(6))
    elif kind:  # soft edges, so a close-up that fills the 3D square fades into the black instead of ending in a hard line
        edge = Image.new("L", (MODEL_BOX[2],) * 2, 0)
        ImageDraw.Draw(edge).rounded_rectangle((40, 40, MODEL_BOX[2] - 40, MODEL_BOX[2] - 40), 80, fill=255)
        edge = edge.filter(ImageFilter.GaussianBlur(28))
    for i in range(n):
        tt = i / FPS
        if studio:
            img = studio_frame(q, backdrop, work, tt, layer_index(tt), edge, kind, reveal_at, starts, lines, ask_line,
                               answer_line, countdown_at, cue_words)
            watermark(img, 1.0)
            if cover is None and tt >= cover_at:
                cover = img.copy()
            img.save(frame_dir / f"{i:05d}.png")
            continue
        img = Image.new("RGB", (W, H), (0, 0, 0))
        layer = Image.open(work / "layer" / f"f{layer_index(tt):04d}.png").convert("RGBA")
        if kind and tt >= reveal_at:  # the hidden bone fades back in, glowing (or the part lights up)
            lit = Image.open(work / "reveal" / f"f{layer_index(tt):04d}.png").convert("RGBA")
            layer = Image.blend(layer, lit, min(1.0, (tt - reveal_at) / FADE))
        if edge is not None:
            layer.putalpha(ImageChops.multiply(layer.getchannel("A"), edge))
        img.paste(layer, MODEL_BOX[:2], layer)
        d = ImageDraw.Draw(img)
        if kind:
            centered(d, 250, FORMATS[kind][0], header_title, LIME)
            centered(d, 312, f"#{q['day']} · {q['title']}" if q.get("day") else q["title"], header_sub, WHITE)
            if tt < starts[0] + lines[0][1] + GAP:
                hook_banner(d, q["lines"][0])
            elif q.get("note") and tt < starts[answer_line]:  # e.g. which side is left
                centered(d, 372, q["note"], SERIF(38), (210, 210, 210))
        else:
            centered(d, 250, q.get("label", "ANATOMY CHECK"), header_title, LIME)
            centered(d, 312, f"#{q.get('day', 1)} · {q['title']}", header_sub, WHITE)
        if tt >= starts[ask_line]:
            centered(d, 1226, q["question"], fit(d, q["question"], SERIF, 50, SAFE_RIGHT_LOW - SAFE_LEFT), YELLOW)
            marks = {}
            if tt >= starts[answer_line]:
                marks = {q["answer_index"]: GREEN, q["trap_index"]: RED}
            choice_boxes(d, q["choices"], marks)
        if tt >= starts[answer_line]:
            centered(d, 380, q["choices"][q["answer_index"]], SANS(52), LIME)
        if countdown_at <= tt < countdown_at + 3:
            num = 3 - int(tt - countdown_at)
            d.ellipse((W / 2 - 55, 1090, W / 2 + 55, 1200), outline=YELLOW, width=8)
            centered(d, 1110, str(num), SANS(60), YELLOW)
            f = SANS(40)
            w = d.textlength("Comment your answer", font=f)
            d.rounded_rectangle(((W - w) / 2 - 22, 1524, (W + w) / 2 + 22, 1596), 8, fill=WHITE)
            centered(d, 1534, "Comment your answer", f, (0, 0, 0))
        else:
            cur = next((c for c in cue_words if c[0] <= tt < c[1]), None)
            if cur:
                caption(d, cur[2], cur[3])
        if cover is None and tt >= cover_at:
            cover = img.copy()
        img.save(frame_dir / f"{i:05d}.png")
    cover = cover or img
    for j in range(int(COVER_TAIL * FPS)):
        cover.save(frame_dir / f"{n + j:05d}.png")
    total = length + COVER_TAIL

    # sound: voice lines, effects, soft bed, leveled
    buf = np.zeros(int(total * SR) + SR, np.float32)

    def add(x, at, gain=1.0):
        a = int(at * SR)
        buf[a:a + len(x)] += x[: len(buf) - a] * gain
    add(SOUNDS["whoosh"](), 0.0)
    for (path, _), s in zip(lines, starts):
        v, sr = sf.read(path, dtype="float32")
        if sr != SR:
            v = np.interp(np.arange(0, len(v), sr / SR), np.arange(len(v)), v).astype(np.float32)
        add(v, s)
    add(SOUNDS["pop"](), starts[ask_line])
    for k in range(3):
        add(SOUNDS["tick"](), countdown_at + k)
    add(SOUNDS["bell"](), starts[answer_line])
    if q.get("music"):  # an original track (anatomy/music.py), ducked under the narrator
        from . import music
        track = music.render(q["music"], total).mean(axis=1)  # this mix is mono
        voiced = np.zeros(len(track), bool)
        for (path, sec), s in zip(lines, starts):
            voiced[int(s * SR): int((s + sec) * SR)] = True
        duck = np.convolve(np.where(voiced, 0.40, 1.0), np.ones(4410) / 4410, mode="same")
        buf[: len(track)] += (track * duck * 0.16).astype(np.float32)
    else:
        buf[: int(total * SR)] += bed(total)
    wav = work / "sound.wav"
    sf.write(wav, buf[: int(total * SR)], SR)
    out.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([ffmpeg(), "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(frame_dir / "%05d.png"),
                    "-i", str(wav), "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:v", "libx264", "-crf", "19",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest",
                    "-movflags", "+faststart", str(out)], check=True)
    cover.save(out.with_suffix(".jpg"), quality=92)
    shutil.rmtree(work, ignore_errors=True)
    return total


def load_bank(name: str = "heart") -> list[dict]:
    return json.loads((ROOT / "banks" / f"{name}.json").read_text())


def main() -> None:
    ids = sys.argv[1:]
    bank = [q for pattern in ("*.json", "formats/*.json")
            for b in sorted((ROOT / "banks").glob(pattern)) for q in json.loads(b.read_text())]
    for q in bank:
        if not ids or q["id"] in ids:
            sec = build(q, ROOT / "out" / f"{q['id']}.mp4")
            print(f"out/{q['id']}.mp4  {sec:.1f} s")


if __name__ == "__main__":
    main()
