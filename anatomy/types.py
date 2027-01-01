"""The "types" format: one bone, every way it can break ("11 types of fracture"), copied from the studio-style
breakdowns that do well on Instagram. Rendered ahead on a Mac and posted in the rotating formats slots.

    python -m anatomy.types release DIR [ids...]   # render each item in banks/types/ into DIR (<id>.mp4 + .json)
    python -m anatomy.types preview ID DIR         # half size, quick: check the timing and labels
    python -m anatomy.types say ID                 # voice the script and print what whisper hears, line by line
    python -m anatomy.types stills ID DIR          # a few frames per type at half size, in minutes: check the framing
    python -m anatomy.types clearance ID [off]     # how low the subject reaches, frame by frame, vs the captions (no render)

The shot list, second by second (all timings come from the narration):
  0-3 s   the hook: the whole femur breaks a different way every half second, chips flying, tiny labels
  3-6 s   extreme close-up on the head of the femur, pulling back to the whole bone ("Here are 11 types...")
  then per type: the intact bone whips in from the right, breaks (chips burst, a crack sound), the camera pushes in
          slowly while the bone turns a little, a yellow label types itself in, pinned to the break by a dotted
          line, white captions read the definition; then the bone whips out to the left
  end     pull far back, then the chart: every fracture in rows of 4, 4 and 3 with its name; the last frame is
          the cover
Background: a gray studio gradient, lighter and darker on alternate types; black for the chart.

Items with "scene": "parts" (knee injuries, joints...) use the same timeline and drawing, but their 3D layer is
render/types_scene.py: each type carries a "show" block (which Z-Anatomy parts, how they move, tear or light up,
where the label pins; see that file), an optional "chart" (the lines under it in the closing chart) and "sound"
("pop", "thud" or "none" at its event). The fracture item has no "scene" and renders exactly as before.
An item's "hook_shows" ({name: {"label", "show", "sound"}}) are extra shots only the hook montage uses (fmt-types-16's
plain pills before the body shots); "flash" can name them.
"intro_on_hook": true (Dec 28, fmt-types-181) plays the intro line over the hook's single shot, which runs on in the
hook's close framing, instead of the intro's close-up on the first type.
"skip_intro": true (Dec 16, 2026, the outlier tests fmt-types-104 to 108) drops the intro: no "intro" line, no intro
shot. The hook is said from 0 s over the montage with the big title (hook_title) on screen from frame 0, and the first
type follows the montage. Items without it render exactly as before (tests/fixtures/types_timelines.json).
A type's "guess_pause": seconds (Dec 16, 2026, the "guess the cause" tests fmt-types-111 and 112) adds that much quiet
after the line before its "switch_line", so a viewer can guess before the answer (label2) is said and shown. Types
without it are timed exactly as before.
A type's "label_place": [[x, y], side] (Dec 16, 2026, fmt-types-112's weaver) fixes where its yellow label's elbow sits
(1080 x 1920 units; side 1 writes the name to the right of it, -1 to the left) for the whole shot, instead of the spot
place_label picks from the rendered frames: there the pick, fixed for the shot, sat on the swollen bursa as the camera's
push-in moved it up the screen. Types without it are placed exactly as before.
Voice and ending keys (Dec 17, 2026, Yashas's review of the outlier tests; all opt-in, items without them render exactly
as before, tests/fixtures/types_timelines.json):
  "speed": Kokoro's speed for every line of the item (default SPEED, 0.95). A faster voice, not a pitch-shifted video;
           pair it with tighter "line_gap", "type_tail" and "outro_seconds" for a faster video.
  "hook_speed": the speed of the hook line(s) only ("hook", or every "hook_lines" phrase; not an Ask the Ace opener),
           default the item's "speed". build(), `say` and `preview` all voice through line_speeds(), so the whisper
           check hears what the render says. (`stills` and `clearance` don't voice: 2.2 s a line, as before.)
  "end_seconds": the closing chart lasts this long after the outro's last line ends (replacing the 4.0 s minimum and
           the 1.6 s pad), plus the 0.5 s cover tail, so a one-line outro ends on a 1-2 s end screen.
  "end_on_shot": true = no closing chart (parts or heart scene): the outro lines are said over the last type's shot, which
           holds (no whip out, its label stays up) for "end_seconds" (default 1.0) after the last line; the cover tail
           repeats that shot's last frame, which is also the cover.
"backdrop" (Dec 18, 2026, fmt-types-135's look test of 113): {"light": [centre, corners], "dark": [...], "chart": [...]},
           RGB 0-255, the studio sweep's colours for the light and dark type shots and the closing chart (studio()); a
           shade left out stays gray. 2D only, so the 3D frames and their cache key don't change. Items without it draw
           the gray studio exactly as before.
"chart_big" (Dec 24, 2026, fmt-types-172's trial of 148): true = the closing chart's names and lines bigger and bold, the
           lines yellow, outlined dark (CHART_BIG), the pictures leaving them room; pair it with a gray "backdrop"
           "chart". "caption_follow" (same video): replaces the caption's last line before the hashtags (the
           "Follow for..." line, anatomy/series.py). Items without them draw and caption exactly as before.
"chart_lead" (Dec 28, 2026, the 181 review: the end screen must work as a study sheet by itself): true = each chart
           cell's first row is a big amber headline (the nerve's name), the second the type's own name with its "icon",
           the rest smaller (CHART_LEAD, chart_lead_label); each chart row gets the room its cells need. A type's
           "chart_keep": the top fraction of its chart picture kept (keep_top: a hand bigger, its arm cut shorter),
           after "chart_rotate" turns it (degrees, chart_pic).
           "hook_caption_y": the hook's captions centred at this y instead of CAPTION_Y (off the hand). Items without
           them draw exactly as before. "chart_lead_even" (fmt-types-183, with "chart_lead_fit"): every headline at
           one size, with LEAD_EVEN_PAD px clear each side of the widest (chart()). "chart_low_centred" (fmt-types-183): the
           chart's low rows in x 120-900, nearly centred, from the safe area's left edge to the like/comment column
           (cells()). "chart_lead_rank" [a, b] (fmt-types-183): a cell's move line at most a px under its headline's
           size, its place b px under (chart_lead_label), so the name stays the biggest line. "chart_rows" (fmt-types-187):
           the chart's pictures per row, e.g. [2, 1] for three cells (grid_rows; ROWS otherwise). "hook_title_rows"
           (fmt-types-187): the hook title in at most this many lines (banner(); 3 otherwise). "chart_lead_fit" (fmt-types-182): a headline's lines share one size and keep
           together when it shrinks, and neighbouring cells with the same headline share it (lead_heads).
           "caption_y" (fmt-types-182 review: the model lower, its step tag in the clear space above it): every
           caption but the hook's and the grid's centred at this y instead of CAPTION_Y; the caption band, and so the
           subject's clearance limit, moves with it (caption_top). "no_leaders": the step tags draw their name and rule
           only, no ring or dotted leader to the part (the moving part is amber; a leader would cross the model).
           A show's "hook_q": {"offset": [dx, dy], "hold": bool}: in the hook montage its small name (the "?") sits
           centred at the pin plus the offset, held where the pin was on the shot's first frame if "hold" (a thumb
           tip crossing the palm would drag it over the other bones). "hook_marks": false (the 182 review: the "?"
           read as a speck, and the voice and subtitle already ask) draws no small names or "?" in the hook at all.
           "grid_title_clear_mark": a one-line closing-chart title that would touch the ANATOMY ACE mark shrinks
           until it clears it (title()).
           "quick_cuts" (fmt-types-182 render review: the whips left a blank gray screen between shots, and the hand
           sat without its caption): every type must have a "steady_cam"; each step cuts straight to the next with no
           whip out or in (the type segments are marked "cut", plan() leaves out the WHIP's time, the studio light
           changes on the cut, the whoosh lands on it, no motion blur crosses it), each step's first caption shows
           from the cut ("from"), before its line is said, and no caption outlasts its step ("until"). Pair it with "outro_seconds": 0 for a straight cut into the closing chart.
           The outro's last line (the send line) stays up from when it is said to the last frame. A type's
           "line_min" (seconds, quick_cuts only; the 182 review: slower moves, each holding its finished pose) starts
           each of its lines at least that long after the one before and holds the step that long after its last
           line starts, so a move keyed from its line has finished before the next line or the cut.
           "hook_cuts" (with "quick_cuts"; the 183 review: the hook's frames either side of a shot change smeared
           with the camera's jump): the hook montage's shots cut straight on whole frames too. A step's "steady_cam"
           "push": [{"t": [t0, t1], "zoom": z, "focus": point, "turn": deg}, ...] eases its one framing to each in turn
           (seconds after the event or "L2-0.2"-style line times; a step without "zoom"/"focus"/"turn" goes back to
           the steady framing's), held after (render/types_scene.py "steady push"); a step with "cut": true jumps
           to its framing at t0, a straight cut inside the shot with no smear (fmt-types-183's "all 4": behind, then front).
           A show's "chart_cam": {"zoom": z, "focus": point} frames its closing-chart picture on that point (the
           camera WIDE_D * z from it, as a steady cam frames a step) instead of the wide shot, so a cell can show
           one region large (fmt-types-183: the shoulder, not the whole arm); a show's "no_cell": true gives its
           step no cell in the closing chart (a payoff shot after the counted steps).
           "caption_phrases" (item; the 183 review: "…does / it." and "turn it / in,"): every caption keeps wrap()'s
           number of rows but breaks after punctuation where it fits and never leaves one word alone on its last
           row (phrase_wrap); pointer_check's caption boxes use the same rows.
"stage" (Dec 20, 2026, fmt-types-144's warm look; parts scene): {"key", "fill", "rim", "world", "exposure", "look",
           "key_rgb", "fill_rgb", "rim_rgb", "world_rgb"}: the 3D studio's light strengths, exposure and AgX look, and
           the colours (linear RGB 0-1) of its three lights and the ambient world (render/types_scene.py "stage
           colours"), so the light can match a warm "backdrop". Items without it are lit exactly as before.
A one-shot story (Dec 17, 2026, fmt-types-105 and 106; Yashas: no step labels, one continuous story, the camera keeps
moving on the same subject): one type whose show carries any of STORY_KEYS. "cam" keys replace the push-in and the
whips for the whole shot (render/types_scene.py "cam path"; the outro carries on with it), "sacs" draw a joint's
capsule, fluid and gas bubble, "flares" make parts glow in turn (render/types_scene.py "sacs"), "sounds" play pops and
thuds, and every time in them, in the moves and in "flash_window" may be "L3+0.5" (the type's line 3 starts, plus
0.5 s), "E3" (it ends) or "END", turned into seconds by timed() from the narration. A type with "label": "" gets no
yellow name (its notes label each thing as the story reaches it); stills() samples the long shot every 2.5 s. Shows
without these keys get exactly the spec they got before (tests/fixtures/types_timelines.json).
"""

from __future__ import annotations

import functools
import hashlib
import itertools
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
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from . import music
import re

from .make import KOKORO, MODEL_URL, blender, ffmpeg, respell

ROOT = Path(__file__).resolve().parent.parent
FONTS = ROOT / "assets" / "fonts"
CONFIG = json.loads((ROOT / "config.json").read_text())
FPS, SR = 30, 44100
VOICE, SPEED = "af_heart", 0.95  # the Deep Dives pace Yashas picked (Nov 6)
YELLOW = (246, 222, 64)
FLASH, INTRO_MIN, TYPE_MIN, WHIP, OUTRO, COVER_TAIL = 2.9, 3.0, 3.4, 0.27, 0.8, 0.5
SAY_AT = 0.32  # each type's name is said just as the bone breaks (the break is at 0.45 s)
HOOK_BEAT = 0.35  # the pause between a phrased hook's phrases (fmt-types-12)
CAPTION_Y, CAPTION_W = 1335, 720  # inside the phone's safe area: the like/comment column covers x > 900 down here
PARTS_LIKE = ("parts", "heart")  # scenes drawn from a "show" per type; "heart": render/heart_path_scene.py (fmt-types-84 v2)
LABEL_X = (120, 960)  # where the new items' yellow names stay: tall phones crop about 100 px off each side (Nov 13)


NUMBER_PH = {1: "wˈʌn", 2: "tˈuː", 3: "θɹˈiː", 4: "fˈɔːɹ", 5: "fˈaɪv", 6: "sˈɪks", 7: "sˈɛvən", 8: "ˈeɪt", 9: "nˈaɪn",
             10: "tˈɛn", 11: "ɪlˈɛvən", 12: "twˈɛlv"}


def ask_the_ace(q: dict) -> dict:
    """An "Ask the Ace" episode (config.json "ask_the_ace"): the item gives only its "ask" (episode, handle,
    request, topic); the opener, the sign-off after its own outro, the card and the caption lines come from the shared
    settings, so every episode looks and sounds the same."""
    a, cfg = q["ask"], CONFIG["ask_the_ace"]
    n = a["episode"]
    f = {"n": n, "next": n + 1, "n_ph": NUMBER_PH[n], "next_ph": NUMBER_PH[n + 1], "handle": a["handle"],
         "topic": a.get("topic", "")}
    return {**q, "opener": cfg["opener"].format(**f),
            "outro": q["outro"] + [x.format(**f) for x in cfg["signoff"]],
            "credit_card": {"label": cfg["card"]["label"], "handle": a["handle"], "note": cfg["card"]["note"].format(**f),
                            "from_line": len(q["outro"]), "color": cfg["color"]},
            "caption_first": cfg["caption_first"].format(**f), "caption_second": cfg["caption_second"].format(**f),
            "caption_extra": cfg["caption_extra"], "youtube_title": q.get("youtube_title") or cfg["youtube_title"].format(**f)}


def items() -> list[dict]:
    """Every video in banks/types/, with its script in speaking order: hook, intro (unless "skip_intro"), each type's
    lines, outro."""
    out = []
    for p in sorted((ROOT / "banks" / "types").glob("*.json")):
        for q in json.loads(p.read_text()):
            if q.get("ask"):
                q = ask_the_ace(q)
            hook = q.get("hook_lines") or ([q["opener"]] if q.get("opener") else []) + [q["hook"]]  # fmt-types-12: phrase by phrase
            intro = [] if q.get("skip_intro") else [q["intro"]]
            out.append({**q, "script": hook + intro + [x for t in q["types"] for x in t["lines"]] + q["outro"]})
    return out


def font(name: str, size: int, weight: int | None = None) -> ImageFont.FreeTypeFont:
    f = ImageFont.truetype(str(FONTS / name), size)
    if weight is not None:
        f.set_variation_by_axes([weight])
    return f


LABEL = lambda s: font("Teko.ttf", s, 560)  # noqa: E731  condensed, like the reference's callouts
CAPTION = lambda s: font("Montserrat.ttf", s, 620)  # noqa: E731
BOLD = lambda s: font("Montserrat.ttf", s, 800)  # noqa: E731


# --- voice -------------------------------------------------------------------------------------------------
# Script lines carry light markup, so the narrator says them right:
#   [word](phonemes)   say the word with these phonemes (Kokoro's own guess is wrong for some medical words)
#   *word*             a slight lean: the word gets the line's main stress and the words around it are kept
#                      light. Nothing is stretched or pitched (Yashas, Nov 10: stretched vowels and a pasted-in,
#                      pitched-up "you" sounded wrong; he wants slight emphasis)
MARKUP = re.compile(r"\*(.+?)\*|\[(.+?)\]\((.+?)\)")


def shown(line: str) -> str:
    """The line as the captions show it, without the markup."""
    return MARKUP.sub(lambda m: m.group(1) or m.group(2), line)


def stressed(ph: str) -> str:
    """Primary stress on the word (secondary stress becomes primary; an unstressed word gets it at the start)."""
    ph = ph.replace("ˌ", "ˈ")
    return ph if "ˈ" in ph else "ˈ" + ph


def _find(full: str, word_ph: str, start: int) -> tuple[int, int]:
    """Where a word's phonemes sit in the line's, ignoring stress marks; whole words only."""
    bare = word_ph.replace("ˈ", "").replace("ˌ", "").rstrip(".,?!")
    pattern = "".join("[ˈˌ]?" + re.escape(ch) for ch in bare)
    m = re.compile(r"(?:(?<=\s)|^)" + pattern + r"(?=[\s.,?!:;]|$)").search(full, start)
    if not m:
        raise ValueError(f"can't find {word_ph!r} in {full!r}; mark a different word")
    return m.start(), m.end()


def phonemes(k, line: str) -> str:
    """The line as Kokoro phonemes. The whole line is phonemized at once (so "a" stays "uh"), then the marked
    words are swapped in; next to a leaned-on word, the neighbouring words lose their main stress."""
    full = k.tokenizer.phonemize(shown(line), "en-us").strip()
    pos = 0
    for m in MARKUP.finditer(line):
        word = m.group(1) or m.group(2)
        try:
            i, j = _find(full, k.tokenizer.phonemize(word, "en-us").strip(), pos)
        except ValueError:
            if not m.group(3):
                raise
            try:
                i, j = _find(full, m.group(3), pos)  # in this line Kokoro already says it the way we want
            except ValueError:
                if word.lower() != "a":
                    raise
                i, j = _find(full, "ɐ", pos)  # the letter A (a blood type), which Kokoro reads as "uh" mid-line
        if m.group(1):
            a = full.rfind(" ", 0, max(0, full.rfind(" ", 0, i)))  # the word before, kept light
            b = full.find(" ", j + 1)
            b = len(full) if b < 0 else b  # and the word after
            lo, hi = max(a, 0), b
            new_word = stressed(full[i:j])
            full = full[:lo] + full[lo:i].replace("ˈ", "ˌ") + new_word + full[j:hi].replace("ˈ", "ˌ") + full[hi:]
            pos = lo + len(full[lo:i]) + len(new_word)
        else:
            full = full[:i] + m.group(3) + full[j:]
            pos = i + len(m.group(3))
    return full


def _trim(x: np.ndarray) -> np.ndarray:
    loud = np.flatnonzero(np.abs(x) > 0.01)
    return x[max(loud[0] - 200, 0): loud[-1] + 600] if len(loud) else x


def line_speeds(q: dict) -> list[float]:
    """Kokoro's speed for each script line: the item's "speed" (default SPEED), its "hook_speed" for the hook line(s)."""
    base = q.get("speed", SPEED)
    first = 1 if q.get("opener") and not q.get("hook_lines") else 0  # Ask the Ace's opener comes before the hook
    hook = range(first, first + (len(q["hook_lines"]) if q.get("hook_lines") else 1))
    return [q.get("hook_speed", base) if i in hook else base for i in range(len(q["script"]))]


def speak(texts: list[str], out: Path, voice: str = VOICE, speed: float | list[float] = SPEED) -> list[tuple[Path, float]]:
    """Like make.voice_lines, but reading the markup above. `speed`: one for every line, or a list, one per line."""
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
        ph = phonemes(k, t)
        ph = respell(k.tokenizer, shown(t), ph, strict=False) or ph  # words Kokoro says wrong (make.PRONOUNCE)
        x, sr = k.create(ph, voice=voice, speed=speed[i] if isinstance(speed, (list, tuple)) else speed, lang="en-us",
                         is_phonemes=True)
        x = _trim(np.asarray(x, np.float32))
        path = out / f"line{i:02d}.wav"
        sf.write(path, x, sr)
        lines.append((path, len(x) / sr))
    return lines


# --- timeline ----------------------------------------------------------------------------------------------
def cue_window(c: dict, lines: list) -> tuple[float, float]:
    """When a line's caption shows: from just before it is said to 0.35 s after; a "quick_cuts" step's (plan()) from
    its cut ("from", its first line) and never past its next cut ("until")."""
    return c.get("from", c["at"] - 0.05), c.get("until", c["at"] + lines[c["line"]][1] + 0.35)


def plan(q: dict, lines: list[tuple[Path, float]], gap: float = 0.42) -> tuple[list[dict], list[dict], float]:
    """Segments for Blender and the narration cues (line index, start, text), from how long each line takes. An item
    can tighten its pace (fmt-types-16): "line_gap" (seconds between lines, default 0.42), "type_tail" (after a type's
    last line, before its whip out; default 0.25) and "outro_seconds" (the pull back; default OUTRO). "skip_intro":
    the hook starts at 0 s, the montage lasts at least until it's said, and the first type follows the montage.
    "end_seconds" and "end_on_shot" (Dec 17): see the module docstring."""
    gap = q.get("line_gap", gap)
    skip = bool(q.get("skip_intro"))
    first_at = 0.0 if skip else 0.12
    tail, outro = q.get("type_tail", 0.25), q.get("outro_seconds", OUTRO)
    on_shot = bool(q.get("end_on_shot"))
    k = 0
    cues, segs = [], []

    def say(at: float) -> float:
        nonlocal k
        cues.append({"line": k, "at": at, "text": shown(q["script"][k])})
        end = at + lines[k][1]
        k += 1
        return end

    if q.get("hook_lines"):  # fmt-types-12: a phrase per montage shot, a beat between phrases, then the rest
        starts, t = [], first_at
        for _ in q["hook_lines"]:
            starts.append(t)
            t = say(t) + HOOK_BEAT
        n = len(q["flash"])
        single = bool(q.get("flash_single"))  # (Dec 31, fmt-types-155: one shot under every phrase, no cuts)
        flash = starts[n] - 0.05 if len(starts) > n and not single else t
        segs.append({"kind": "flash", "start": 0.0, "end": flash, "types": q["flash"],
                     "cuts": [0.0] + [round(x - 0.05, 3) for x in starts[1:n]]})
        if q.get("hook_cuts"):  # (Dec 30, fmt-types-155: a phrased hook's shots cut on whole frames too, no smear)
            segs[-1]["hook_cut"] = True
        if single:
            segs[-1]["single"] = True
            del segs[-1]["cuts"]
            if q.get("flash_close"):  # framed on the injury itself (render/types_scene.py's "close")
                segs[-1]["close"] = True
        end = t - HOOK_BEAT if skip else say(t - HOOK_BEAT + 0.35)
    else:
        t = say(first_at)
        if q.get("opener"):  # Ask the Ace: the series' opener, then the hook, both over the one-shot hook visual
            t = say(t + 0.2)
        flash = max(q.get("flash_seconds", FLASH), t + 0.1 if q.get("opener") else 0)  # fmt-types-14: 0.5 s cuts
        if skip:  # no intro line to finish the hook over: the montage runs until the hook has been said
            flash = max(flash, t + 0.25)
        segs.append({"kind": "flash", "start": 0.0, "end": flash, "types": q["flash"]})
        if q.get("flash_close"):
            segs[-1]["close"] = True
        if q.get("hook_cuts"):  # (fmt-types-183, with "quick_cuts": the montage's shots cut on whole frames, no smear)
            segs[-1]["hook_cut"] = True
        if q.get("flash_single"):  # fmt-types-15: one shot, played at its own pace (the crack creeping across a bone)
            segs[-1]["single"] = True
        end = t if skip else say(max(flash + 0.15, t + 0.25))  # a hook longer than the montage finishes before the intro line
    if not skip:
        segs.append({"kind": "intro", "start": flash, "end": max(flash + INTRO_MIN, end + 0.35)})
        if q.get("intro_on_hook"):  # fmt-types-181: the intro line plays on over the hook's one shot, in its framing
            segs[-1]["hook"] = True
    t = segs[-1]["end"]
    cut = bool(q.get("quick_cuts"))  # (fmt-types-182: no whip, so no time for one; cuts on whole frames)
    for i, ty in enumerate(q["types"]):
        if cut:  # a cut on a frame boundary, so the 3D shot (frame round(t * FPS)) and the 2D layer (the studio light,
            t = round(t * FPS) / FPS  # the caption: frame k at k / FPS) change on the same frame (the render showed
            # the new shot under the old caption for one frame at every cut)
            segs[-1]["end"] = t  # (the hook montage too: its title showed over the first step's first frame)
        at = t + SAY_AT
        starts, first_cue = [], len(cues)
        pause = ty.get("guess_pause")  # fmt-types-111: seconds of quiet to guess in, before the answer's line (opt-in)
        for j, _ in enumerate(ty["lines"]):
            starts.append(at)
            at = say(at) + gap
            if pause and j + 1 == ty.get("switch_line", 1):
                at += pause
            if cut and ty.get("line_min"):  # (182 review: the move keyed from this line finishes and holds first)
                at = max(at, starts[-1] + ty["line_min"])
        seg_end = max(t + TYPE_MIN, at - gap + ty.get("tail", tail) + (0.0 if cut else WHIP))  # a type can hold longer (fmt-types-50's #1)
        if cut:
            if ty.get("line_min"):
                seg_end = max(seg_end, starts[-1] + ty["line_min"])
            seg_end = round(seg_end * FPS) / FPS
        if on_shot and i == len(q["types"]) - 1:  # "end_on_shot": the outro over the last shot, which holds to the end
            for _ in q["outro"]:
                at = say(at) + gap
            seg_end = max(t + TYPE_MIN, at - gap + q.get("end_seconds", 1.0))
        segs.append({"kind": "type", "name": ty["name"], "label": ty["label"], "start": t, "end": seg_end,
                     "whip_in": i > 0})
        if on_shot and i == len(q["types"]) - 1:
            segs[-1]["hold"] = True
        if cut:  # "quick_cuts": straight cuts, the step's first caption up from the cut, and none left over after it
            segs[-1]["cut"] = True
            cues[first_cue]["from"] = t
            for c in cues[first_cue:first_cue + len(ty["lines"])]:
                c["until"] = min(c["at"] + lines[c["line"]][1] + 0.35, seg_end)
        if ty.get("label2"):  # a pair (fmt-types-08): the second term's line starts its own move and label
            segs[-1]["switch"] = round(starts[ty.get("switch_line", 1)] - (t + 0.45), 3)
        if "break_line" in ty:  # cause, then effect (fmt-types-52): the force shows from the cause line (after the
            sg = segs[-1]       # name), the bone breaks on the effect line; "hits" repeated loads end on the break
            sg["cause"] = round(starts[0] + ty.get("cause_delay", 0.7) - t, 3)
            sg["crack"] = round(starts[ty["break_line"]] + ty.get("break_delay", 0.15) - t, 3)
            if ty.get("hits"):
                n = ty["hits"]
                sg["hits"] = [round(sg["cause"] + (sg["crack"] - sg["cause"]) * (j + 1) / n, 3) for j in range(n)]
            if ty.get("cam"):
                sg["cam"] = ty["cam"]
        t = seg_end
    if on_shot:
        assert k == len(q["script"]), "every script line is said once"
        return segs, cues, segs[-1]["end"]
    segs.append({"kind": "outro", "start": t, "end": t + outro})
    t += outro
    end = t + 0.3 - gap
    for _ in q["outro"]:  # the comment question, then who to send it to
        end = say(end + gap)
    segs.append({"kind": "grid", "start": t, "end": end + q["end_seconds"] if "end_seconds" in q else max(t + 4.0, end + 1.6)})
    if q.get("quick_cuts") and q["outro"]:  # (182 review: the send line stays up to the last frame)
        cues[-1]["until"] = segs[-1]["end"] + 1.0
    assert k == len(q["script"]), "every script line is said once"
    return segs, cues, segs[-1]["end"]


# --- drawing -----------------------------------------------------------------------------------------------
BACKDROP = {"light": [[150, 154, 162], [86, 90, 98]], "dark": [[112, 116, 124], [34, 36, 42]],
            "chart": [[62, 64, 68], [4, 4, 6]]}  # the default gray studio: [centre, corners] per shade, 0-255


def studio(w: int, h: int, light: bool, black: bool = False, backdrop: dict | None = None) -> Image.Image:
    """The gray studio sweep: brighter in the middle, falling off to the corners. An item's opt-in "backdrop" (Dec 18,
    2026, fmt-types-135's look test) swaps the colours: {"light": [centre, corners], "dark": [...], "chart": [...]},
    RGB 0-255, any shade it leaves out keeping the gray (BACKDROP); the 3D layer is rendered see-through over it."""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    r = np.sqrt(((x - w * 0.5) / (w * 0.75)) ** 2 + ((y - h * 0.42) / (h * 0.62)) ** 2)
    shade = "chart" if black else "light" if light else "dark"
    hi, lo = (np.array(c) for c in {**BACKDROP, **(backdrop or {})}[shade])
    if black:
        r = np.sqrt(((x - w * 0.5) / (w * 0.55)) ** 2 + ((y - h * 0.4) / (h * 0.42)) ** 2)
    k = np.clip(r, 0, 1)[..., None] ** 1.4
    img = hi * (1 - k) + lo * k
    img += np.random.default_rng(3).normal(0, 1.2, img.shape)  # a little grain so the gradient doesn't band
    return Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")


def wrap(d: ImageDraw.ImageDraw, text: str, f, width: int) -> list[str]:
    out, cur = [], ""
    for word in text.split():
        nxt = f"{cur} {word}".strip()
        if d.textlength(nxt, font=f) <= width or not cur:
            cur = nxt
        else:
            out.append(cur)
            cur = word
    return out + [cur] if cur else out


PHRASE_END = (",", ".", ":", ";", "!", "?")


def phrase_wrap(d: ImageDraw.ImageDraw, text: str, f, width: int) -> list[str]:
    """wrap()'s rows, re-broken (Dec 28, the 183 review: "…does / it." and "turn it / in,"): the same number of rows,
    each within `width`, breaking after a comma, colon or full stop where one fits, and never one word alone on the
    last row when another break avoids it; ties keep the rows even."""
    rows = wrap(d, text, f, width)
    words = text.split()
    n, r = len(words), len(rows)
    if r < 2:
        return rows
    best = None
    for cut in itertools.combinations(range(1, n), r - 1):
        parts = [" ".join(words[a:b]) for a, b in zip((0, *cut), (*cut, n))]
        ws = [d.textlength(x, font=f) for x in parts]
        if max(ws) > width:
            continue
        cost = sum(0 if words[c - 1].endswith(PHRASE_END) else 2 for c in cut)
        cost += 4 if len(parts[-1].split()) == 1 else 0
        cost += sum(((width - w) / width) ** 2 for w in ws[:-1])
        if best is None or cost < best[0] - 1e-9:
            best = (cost, parts)
    return best[1] if best else rows


def caption_rows_of(d: ImageDraw.ImageDraw, text: str, f, width: int, phrases: bool = False) -> list[str]:
    """A caption's rows: wrap(), or phrase_wrap() for an item with "caption_phrases"."""
    return phrase_wrap(d, text, f, width) if phrases else wrap(d, text, f, width)


def caption(img: Image.Image, text: str, s: float, y: int = CAPTION_Y, phrases: bool = False) -> None:
    """White captions with a dark outline, centred low on the screen ("phrases": phrase_wrap's breaks)."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = CAPTION(int(52 * s))
    rows = caption_rows_of(d, text, f, int(CAPTION_W * s), phrases)
    lh = int(62 * s)
    y0 = int(y * s) - lh * len(rows) // 2
    for i, row in enumerate(rows):
        d.text((img.width / 2, y0 + i * lh), row, font=f, fill=(255, 255, 255, 255), anchor="mt",
               stroke_width=max(2, int(4 * s)), stroke_fill=(10, 10, 12, 235))
    shadow = layer.getchannel("A").filter(ImageFilter.GaussianBlur(6 * s))
    img.paste((0, 0, 0), mask=shadow.point(lambda a: a * 0.35))
    img.paste(layer, mask=layer)


def dotted(d: ImageDraw.ImageDraw, a, b, s: float, fill) -> None:
    n = max(1, int(math.dist(a, b) / (9 * s)))
    for i in range(0, n, 2):
        p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
        q = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)
        d.line([p, q], fill=fill, width=max(1, int(2 * s)))


def callout(img: Image.Image, pin, text: str, age: float, fade: float, s: float, clamp: bool = False,
            place: tuple | None = None, leader: bool = True) -> None:
    """The yellow label: the pin ring, a dotted leader up to a thin rule, and the name typing in above it.
    New items ("scene": "parts") pass `place` ((elbow x, y), side), chosen over the gray background by place_label,
    and get a dark outline and soft shadow so the yellow reads over anything; the fracture video is drawn as it was."""
    if age < 0:
        return
    alpha = int(255 * fade)
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    f = LABEL(int(74 * s))
    full_w = d.textlength(text, font=f)
    side = 1 if pin[0] + (110 + 40) * s + full_w <= 900 * s else -1  # keep it clear of the right-hand buttons
    # the label stays above the captions and below the app's top bar, however low or high the break is
    elbow = (pin[0] + side * 110 * s, min(max(pin[1] - 150 * s, 270 * s), (CAPTION_Y - 170) * s))
    if place:
        elbow, side = (place[0][0] * s, place[0][1] * s), place[1]
    lead = min(1.0, age / 0.16)
    tip = (pin[0] + (elbow[0] - pin[0]) * lead, pin[1] + (elbow[1] - pin[1]) * lead)
    white = (255, 255, 255, int(alpha * 0.9))
    r = 9 * s
    if leader:  # (an item's "no_leaders": the name and its rule only, no ring or leader across the model)
        d.ellipse([pin[0] - r, pin[1] - r, pin[0] + r, pin[1] + r], outline=white, width=max(2, int(2.5 * s)))
        d.ellipse([pin[0] - 2.5 * s, pin[1] - 2.5 * s, pin[0] + 2.5 * s, pin[1] + 2.5 * s], fill=white)
    if leader and place:  # a dark line under the leader and ring, so they show on white bone
        dark = (10, 10, 12, int(alpha * 0.55))
        d.ellipse([pin[0] - r - 2 * s, pin[1] - r - 2 * s, pin[0] + r + 2 * s, pin[1] + r + 2 * s], outline=dark,
                  width=max(2, int(2 * s)))
        d.line([pin, tip], fill=dark, width=max(2, int(4 * s)))
    if leader:
        dotted(d, pin, tip, s, white)
    if age > 0.16:
        grow = min(1.0, (age - 0.16) / 0.25)
        rule = (full_w + 34 * s) * grow
        end = (elbow[0] + side * rule, elbow[1])
        d.line([elbow, end], fill=(255, 255, 255, int(alpha * 0.75)), width=max(1, int(2 * s)))
        shown = text[: int(round(len(text) * min(1.0, (age - 0.2) / 0.38)))] if age > 0.2 else ""
        if shown:
            x = elbow[0] + 6 * s if side > 0 else elbow[0] - 6 * s - d.textlength(shown, font=f)
            if clamp:  # keep the whole name inside the phone's safe area (LABEL_X), however far left the pin is
                x = min(max(x, LABEL_X[0] * s), LABEL_X[1] * s - full_w)
            if place:
                d.text((x, elbow[1] - 6 * s), shown, font=f, fill=YELLOW + (alpha,), anchor="ls",
                       stroke_width=max(2, int(4 * s)), stroke_fill=(12, 12, 14, int(alpha * 0.9)))
            else:
                d.text((x, elbow[1] - 6 * s), shown, font=f, fill=YELLOW + (alpha,), anchor="ls",
                       stroke_width=max(1, int(1.5 * s)), stroke_fill=(40, 34, 0, int(alpha * 0.5)))
    if place:  # a soft shadow, like the captions'
        shadow = layer.getchannel("A").filter(ImageFilter.GaussianBlur(6 * s))
        img.paste((0, 0, 0), mask=shadow.point(lambda a: a * 0.4))
    img.paste(layer, mask=layer)


TAG_SIZE, COUNT_SIZE = 38, 170  # fmt-types-178's count: a vertebra's number tag, and the region's big total


def tag_box(n: dict, d: ImageDraw.ImageDraw, s: float = 1.0) -> tuple[float, float, float, float]:
    """A count tag's text box, in the frame's pixels (its pin "xy" is projected at the render's size; s = render width
    / 1080): beside its pin, on its "offset" side ([dx, dy] in 1080 units; dx < 0 puts the text left of the pin,
    ending dx from it), centred on the pin's height plus dy."""
    (px, py), (dx, dy) = n["xy"][0], n.get("offset", [-18, 0])
    w = d.textlength(n["text"], font=BOLD(TAG_SIZE)) * s
    edge = n["column"] * s if "column" in n else px + dx * s  # a column tag keeps its x (the spine turns, it stays)
    x0 = edge - w if dx < 0 else edge
    return x0, py + (dy - TAG_SIZE * 0.55) * s, x0 + w, py + (dy + TAG_SIZE * 0.55) * s


def count_box(n: dict, d: ImageDraw.ImageDraw) -> tuple[float, float, float, float]:
    """A big count's box: the number (Teko, COUNT_SIZE) over one word (bold 34), centred on "place"."""
    rows = n["text"].split("\n")
    w = max([d.textlength(rows[0], font=LABEL(COUNT_SIZE))] + [d.textlength(r, font=BOLD(34)) for r in rows[1:]])
    h = COUNT_SIZE * 0.82 + 44 * (len(rows) - 1)
    x, y = n["place"]
    return x - w / 2, y - h / 2, x + w / 2, y + h / 2


def tag(img: Image.Image, n: dict, s: float) -> None:
    """A count tag (fmt-types-178: C1, C2 ... beside each vertebra as the region is counted): white bold text with a
    dark outline beside its pin, popping in over 0.15 s and staying while the step runs (it follows the pin)."""
    a = max(0.0, min(1.0, n["age"] / 0.15, n["left"] / 0.2))
    if a <= 0 or not n.get("xy"):
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = tag_box(n, d, s)
    if "column" in n:  # a hairline from the words to the vertebra they count
        (px, py), near = n["xy"][0], (x1 + 6 * s if n["offset"][0] < 0 else x0 - 6 * s)
        if abs(px - near) > 8 * s:
            d.line([(near, (y0 + y1) / 2), (px, py)], fill=(12, 12, 14, int(150 * a)), width=max(2, int(5 * s)))
            d.line([(near, (y0 + y1) / 2), (px, py)], fill=(255, 255, 255, int(220 * a)), width=max(1, int(2 * s)))
    d.text((x0, (y0 + y1) / 2), n["text"], font=BOLD(int(TAG_SIZE * s)), fill=(255, 255, 255, int(255 * a)),
           anchor="lm", stroke_width=max(2, int(5 * s)), stroke_fill=(12, 12, 14, int(235 * a)))
    img.paste(layer, mask=layer)


def count(img: Image.Image, n: dict, s: float) -> None:
    """A region's big total (fmt-types-178: "7" / "VERTEBRAE"): the number in yellow over the word, at "place",
    growing in over 0.25 s. "tick": true makes it one step of a running count (no fade)."""
    a = max(0.0, min(1.0, n["age"] / 0.2, n["left"] / 0.2))
    grow = 0.7 + 0.3 * min(1.0, n["age"] / 0.25)
    if n.get("tick"):  # a running count's step ("1", "2" ... fmt-types-179): no fade, a quick small pop each
        a, grow = (1.0 if n["age"] >= 0 and n["left"] > 0 else 0.0), 0.85 + 0.15 * min(1.0, n["age"] / 0.1)
    if a <= 0:
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rows = n["text"].split("\n")
    x0, y0, x1, y1 = count_box(n, d)
    cx = n["place"][0] * s
    top = y0 * s + (y1 - y0) * s * (1 - grow) / 2
    d.text((cx, top + COUNT_SIZE * 0.41 * s * grow), rows[0], font=LABEL(int(COUNT_SIZE * s * grow)),
           fill=YELLOW + (int(255 * a),), anchor="mm", stroke_width=max(2, int(6 * s)), stroke_fill=(12, 12, 14, int(235 * a)))
    for i, r in enumerate(rows[1:]):
        d.text((cx, top + (COUNT_SIZE * 0.82 + 22 + 44 * i) * s * grow), r, font=BOLD(int(34 * s * grow)),
               fill=(255, 255, 255, int(255 * a)), anchor="mm", stroke_width=max(2, int(4 * s)),
               stroke_fill=(12, 12, 14, int(235 * a)))
    img.paste(layer, mask=layer)


def note(img: Image.Image, n: dict, s: float) -> None:
    """A note (fmt-types-50's cardiac arrest: the breastbone, CPR, the AED pads, the shock): its words in a dark box
    at n["place"] (1080 x 1920 units; "\n" breaks lines, the first line in the note's colour), a line from the box
    to each pin with a ring on it, fading in and out over 0.2 s. "style" "tag" / "count" draw a count (above)."""
    if n.get("style") == "tag":
        return tag(img, n, s)
    if n.get("style") == "count":
        return count(img, n, s)
    a = max(0.0, min(1.0, n["age"] / 0.2, n["left"] / 0.2))
    if a <= 0:
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    rows = n["text"].split("\n")
    fonts = [BOLD(int((40 if i == 0 else 34) * s)) for i in range(len(rows))]
    w = max(d.textlength(r, font=f) for r, f in zip(rows, fonts)) + 44 * s
    lh = [int((52 if i == 0 else 44) * s) for i in range(len(rows))]
    h = sum(lh) + 26 * s
    cx, cy = n["place"][0] * s, n["place"][1] * s
    x0, y0 = cx - w / 2, cy - h / 2
    col = tuple(n.get("color", (255, 255, 255)))
    dark = (12, 12, 14, int(215 * a))
    grow = min(1.0, n["age"] / 0.25)
    for px, py in n.get("xy", []):  # the leaders, from the box's nearest edge to each pin
        ex, ey = min(max(px, x0), x0 + w), min(max(py, y0), y0 + h)
        tip = (ex + (px - ex) * grow, ey + (py - ey) * grow)
        d.line([(ex, ey), tip], fill=(10, 10, 12, int(170 * a)), width=max(2, int(7 * s)))
        d.line([(ex, ey), tip], fill=col + (int(255 * a),), width=max(1, int(3 * s)))
        if grow >= 1:
            r = 10 * s
            d.ellipse([px - r - 2 * s, py - r - 2 * s, px + r + 2 * s, py + r + 2 * s], outline=(10, 10, 12, int(170 * a)),
                      width=max(2, int(3 * s)))
            d.ellipse([px - r, py - r, px + r, py + r], outline=col + (int(255 * a),), width=max(2, int(3 * s)))
            d.ellipse([px - 3 * s, py - 3 * s, px + 3 * s, py + 3 * s], fill=col + (int(255 * a),))
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=int(14 * s), fill=dark, outline=col + (int(255 * a),),
                        width=max(2, int(3 * s)))
    y = y0 + 13 * s
    for i, (r, f) in enumerate(zip(rows, fonts)):
        d.text((cx, y + lh[i] / 2), r, font=f, fill=(col if i == 0 else (255, 255, 255)) + (int(255 * a),), anchor="mm")
        y += lh[i]
    shadow = layer.getchannel("A").filter(ImageFilter.GaussianBlur(6 * s))
    img.paste((0, 0, 0), mask=shadow.point(lambda v: v * 0.35))
    img.paste(layer, mask=layer)


def small_label_box(text: str, big: bool) -> dict:
    """Where small_label() draws (1080 x 1920 units), for anatomy/pointer_check's "hook mark" box: its text width and
    its ink box round the anchor point (stroke included), so the check places it as small_label() does."""
    d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
    if big:
        f = LABEL(56)
        return {"big": True, "w": d.textlength(text, font=f),
                "ink": list(d.textbbox((0, 0), text, font=f, anchor="lm", stroke_width=4))}
    return {"big": False, "w": d.textlength(text, font=CAPTION(22)),
            "ink": list(d.textbbox((0, 0), text, font=CAPTION(22), anchor="lm"))}


def small_label(img: Image.Image, pin, text: str, s: float, big: bool = False, at=None) -> None:
    """A hook montage's small name (or "?"): 40 px right of the pin, or centred on `at` (a show's "hook_q"). Placed
    as anatomy/pointer_check's "hook mark" box assumes (small_label_box): keep the two in step."""
    d = ImageDraw.Draw(img)
    if big:  # the new items' hook montage: readable, outlined, inside the safe area
        f = LABEL(int(56 * s))
        x0 = pin[0] + 40 * s if at is None else at[0] - d.textlength(text, font=f) / 2
        x = min(max(x0, LABEL_X[0] * s), LABEL_X[1] * s - d.textlength(text, font=f))
        y = pin[1] if at is None else at[1]
        d.text((x, min(max(y, 300 * s), 1200 * s)), text, font=f, fill=YELLOW, anchor="lm",
               stroke_width=max(2, int(4 * s)), stroke_fill=(12, 12, 14))
        return
    d.text((pin[0] + 40 * s, pin[1] - 4 * s), text, font=CAPTION(int(22 * s)), fill=(225, 228, 234), anchor="lm")


ARROW = (255, 96, 64)  # the remake's force arrows: warm red, apart from the yellow names and white captions


def force_arrow(img: Image.Image, ar: dict, s: float) -> None:
    """A force (fmt-types-52): a thick red arrow along screen points ar["pts"] (the tip last), grown to ar["grow"] of
    its length, pushed ar["shift"] arrow-lengths along its direction, with its word in white by the tail."""
    pts = [tuple(p) for p in ar["pts"]]
    if ar["shift"]:
        dx, dy = pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1]
        pts = [(x + dx * ar["shift"], y + dy * ar["shift"]) for x, y in pts]
    seg = [math.dist(p, q) for p, q in zip(pts, pts[1:])]
    total = sum(seg)
    if total < 2 or ar["alpha"] <= 0.02 or ar["grow"] <= 0.02:
        return
    want, run, keep = total * ar["grow"], 0.0, [pts[0]]
    for p, q, ln in zip(pts, pts[1:], seg):  # the curve up to `grow` of its length
        if run + ln >= want:
            f = (want - run) / ln
            keep.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))
            break
        keep.append(q)
        run += ln
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = int(255 * ar["alpha"])
    w = (22 if ar.get("big") else 15) * s
    head = w * 2.3
    tip = keep[-1]
    back = next((p for p in reversed(keep[:-1]) if math.dist(p, tip) > head * 0.6), keep[0])
    ux, uy = tip[0] - back[0], tip[1] - back[1]
    n = math.hypot(ux, uy) or 1.0
    ux, uy = ux / n, uy / n
    base = (tip[0] - ux * head, tip[1] - uy * head)
    shaft = [p for p in keep[:-1] if math.dist(p, tip) > head] + [base]
    tri = [tip, (base[0] - uy * head * 0.62, base[1] + ux * head * 0.62), (base[0] + uy * head * 0.62, base[1] - ux * head * 0.62)]
    for col, extra in (((14, 14, 18, int(a * 0.8)), 5 * s), ((*ARROW, a), 0)):  # a dark edge, then the red
        if len(shaft) > 1:
            d.line(shaft, fill=col, width=int(w + extra), joint="curve")
        d.polygon(tri, fill=col, outline=col if extra else None, width=int(extra) if extra else 0)
    if ar.get("word"):
        f = BOLD(int(42 * s))
        tw = d.textlength(ar["word"], font=f)
        x0, y0 = keep[0]
        x = min(max(x0 - ux * 30 * s, LABEL_X[0] * s + tw / 2), 900 * s - tw / 2)
        y = min(max(y0 - uy * 30 * s + (34 * s if abs(uy) < 0.5 else 0), 330 * s), 1240 * s)  # under a sideways arrow
        d.text((x, y), ar["word"], font=f, fill=(255, 255, 255, a), anchor="mm", stroke_width=max(2, int(5 * s)),
               stroke_fill=(14, 14, 18, a))
    shadow = layer.getchannel("A").filter(ImageFilter.GaussianBlur(6 * s))
    img.paste((0, 0, 0), mask=shadow.point(lambda v: v * 0.35))
    img.paste(layer, mask=layer)


def coverage(frames: Path, a: int, b: int) -> np.ndarray:
    """How much of each spot the 3D layer covers over frames a..b (mean alpha at 1/8 size, 1080 / 8 wide)."""
    acc, n = None, 0
    for k in range(a, b, 3):
        f = frames / f"{k:05d}.png"
        if not f.exists():
            continue
        al = Image.open(f).getchannel("A").resize((135, 240), Image.BILINEAR)
        x = np.asarray(al, np.float32) / 255
        acc = x if acc is None else acc + x
        n += 1
    return acc / n if acc is not None else np.zeros((240, 135), np.float32)


def empty_runs(frames: Path, segs: list[dict], longest: float = 0.15, least: float = 0.003) -> list[tuple[float, float]]:
    """Stretches longer than `longest` seconds where the 3D layer is empty or almost (under `least` of the frame
    covered, at 1/8 size), outside the closing chart and the last 0.5 s (the 182 render review: a whip showed a blank
    gray screen between shots, and the last hand flew off into a speck for a second before the chart)."""
    end = max(sg["end"] for sg in segs) - 0.5
    keep = [(sg["start"], sg["end"]) for sg in segs if sg["kind"] != "grid"]
    runs, start, k = [], None, 0
    while True:
        f = frames / f"{k:05d}.png"
        t = k / FPS
        live = f.exists() and t < end and any(a <= t < b for a, b in keep)
        empty = live and float((np.asarray(Image.open(f).getchannel("A").resize((135, 240), Image.BILINEAR)) > 128).mean()) < least
        if empty and start is None:
            start = t
        if not empty and start is not None:
            if t - start > longest:
                runs.append((round(start, 2), round(t, 2)))
            start = None
        if not f.exists():
            return runs
        k += 1


def place_label(cover: np.ndarray, pin, text_w: float, s: float) -> tuple:
    """Where a type's label goes ((elbow x, y) in 1080 x 1920 units, side), fixed for the whole shot: the spot over
    the gray background that the 3D layer covers least across the shot (`cover`: mean alpha, 0-1, at 1/8 size),
    inside the safe area, preferring spots near the pin. The dotted leader does the pointing."""
    h, w = cover.shape
    k = 1080 / w  # units per cover pixel
    best, score = None, 1e9
    for side in (1, -1):
        for ex in range(100, 1000, 30):
            x0, x1 = (ex, ex + text_w + 40) if side > 0 else (ex - text_w - 40, ex)
            t0, t1 = (ex + 6, ex + 6 + text_w) if side > 0 else (ex - 6 - text_w, ex - 6)  # the name itself
            if t0 < LABEL_X[0] or t1 > LABEL_X[1]:
                continue
            for ey in range(330, CAPTION_Y - 150, 30):
                if ey > 1100 and x1 > 900:
                    continue  # the like/comment column
                box = cover[int((ey - 80) / k): int((ey + 12) / k), int(x0 / k): int(x1 / k)]
                over = float(box.mean()) if box.size else 1.0
                dist = math.dist((ex, ey), (pin[0] / s, pin[1] / s)) / 1000
                sc = over * 4 + dist * 0.6
                if sc < score:
                    best, score = ((ex, ey), side), sc
    return best


ROWS = {1: [1], 2: [2], 3: [3], 4: [2, 2], 5: [3, 2], 6: [3, 3], 7: [4, 3], 8: [4, 4], 9: [3, 3, 3]}
CHART_TOP, CHART_BOTTOM = 370, 1390  # under the title, above the closing caption (CHART_CAPTION_Y)
CHART_CAPTION_Y = 1505  # three caption rows end by y 1598, above the username row


def crop(img: Image.Image) -> Image.Image:
    box = img.getchannel("A").point(lambda a: 255 if a > 8 else 0).getbbox()
    return img.crop(box) if box else img


def grid_rows(n: int, rows: list[int] | None = None) -> list[int]:
    """How many pictures each closing-chart row holds: ROWS, or an item's opt-in "chart_rows" (fmt-types-187: three
    cells as [2, 1], so each name has half the width, not a third)."""
    if rows:
        assert sum(rows) == n, (rows, n)
        return list(rows)
    return ROWS.get(n, [4] * (n // 4) + ([n % 4] if n % 4 else []))


def cells(n: int, bottom: float = 0, label_h: float | list[float] = 78,
          gap: float = 26, centre_low: bool = False, rows: list[int] | None = None) -> list[tuple[float, float, float, float]]:
    """(x centre, y top, width, height) per picture in the closing chart, in 1080 x 1920 units. Rows that reach
    below y 1100 stay within x 60-900, clear of the like/comment column. `label_h`: the room under each picture for
    its name and lines (a "chart_big" chart needs more, big_label_h), or one room per row (a "chart_lead" chart,
    lead_rooms); `gap` between rows (the item's opt-in "chart_gap", Dec 26 review of 178: more room between a row's
    lines and the pictures under them). `centre_low` (the item's opt-in "chart_low_centred"; the 183 review: "bottom
    row centred"; round 8, "the bottom cells a bit bigger, inside the safe area"): those low rows sit in x 120-900
    (LABEL_X's left edge to the column) instead, nearly centred (on x 510). `rows`: the item's opt-in "chart_rows"
    (grid_rows)."""
    rows = grid_rows(n, rows)
    low = (LABEL_X[0], 900) if centre_low else (60, 900)
    if isinstance(label_h, list):  # (fmt-types-181's grid) every picture the same height, each row's own room
        h = ((bottom or CHART_BOTTOM) - CHART_TOP - (len(rows) - 1) * gap - sum(label_h)) / len(rows)
        out, y = [], CHART_TOP
        for r, k in enumerate(rows):
            lo, hi = low if y + h + label_h[r] > 1100 else (60, 1020)
            w = (hi - lo) / k
            out += [(lo + w * (c + 0.5), y, w - 16, h) for c in range(k)]
            y += h + label_h[r] + gap
        return out
    h = ((bottom or CHART_BOTTOM) - CHART_TOP - (len(rows) - 1) * gap) / len(rows) - label_h
    out = []
    for r, k in enumerate(rows):
        y = CHART_TOP + r * (h + label_h + gap)
        lo, hi = low if y + h + label_h > 1100 else (60, 1020)
        w = (hi - lo) / k
        out += [(lo + w * (c + 0.5), y, w - 16, h) for c in range(k)]
    return out


def chart_pic(img: Image.Image, t: dict) -> Image.Image:
    """A type's closing-chart picture, cropped to what shows; a type's opt-in "chart_rotate" (degrees, counter-clockwise;
    fmt-types-181's grid: a hand on its long forearm turned diagonal fills the wide cell, so the nerve in the forearm
    stays in and the hand is bigger) turns it first, then "chart_keep" keeps its top (keep_top)."""
    img = crop(img)
    if t.get("chart_rotate"):
        img = crop(img.rotate(t["chart_rotate"], resample=Image.BICUBIC, expand=True))
    return keep_top(img, t.get("chart_keep"))


def keep_top(img: Image.Image, keep: float | None) -> Image.Image:
    """A type's opt-in "chart_keep" (fmt-types-181's grid: "make the hands bigger, crop the arms shorter"): only the top
    `keep` of its closing-chart picture, fading out over the last 12% of what is kept. None: the picture as it is."""
    if not keep:
        return img
    h = max(1, int(round(img.height * keep)))
    out = img.crop((0, 0, img.width, h))
    fade = max(1, int(h * 0.12))
    a = np.asarray(out.getchannel("A")).astype(np.float32)
    a[h - fade:] *= np.linspace(1.0, 0.0, fade)[:, None]
    out.putalpha(Image.fromarray(a.astype(np.uint8)))
    return out


def title(img: Image.Image, text: str, fade: float, s: float, outline: bool = False, clear_mark: bool = False) -> None:
    """The bold header (the closing chart's title, and fmt-types-14's hook title): one line at y 300 as always; a title
    wider than the safe area (x 120-960) takes two lines, the first no higher than y 245, each within x 215-865 so
    they clear the ANATOMY ACE mark (x 105-195, y 258-300), the font shrinking a little if it must."""
    d = ImageDraw.Draw(img)
    f = BOLD(int(46 * s))
    col = tuple(int(255 * fade) for _ in range(3))
    rows = [text]
    if clear_mark and 650 * s < d.textlength(text, font=f) <= 840 * s:  # (an item's "grid_title_clear_mark", the 182
        size = 46  # review: "ACE" touched the "7") one line, shrunk until it starts right of the mark's box (x 215)
        while size > 34 and d.textlength(text, font=f) > 2 * (540 - 225) * s:
            size -= 1
            f = BOLD(int(size * s))
    if d.textlength(text, font=f) > 840 * s:
        size = 46
        while True:
            f = BOLD(int(size * s))
            rows = wrap(d, text, f, int(650 * s))
            if size <= 34 or (len(rows) <= 2 and max(d.textlength(r, font=f) for r in rows) <= 650 * s):
                break
            size -= 1
    for j, row in enumerate(rows):
        d.text((img.width / 2, (300 - 27 * (len(rows) - 1) + 54 * j) * s), row, font=f, fill=col, anchor="mm",
               **({"stroke_width": max(1, int(5 * s)), "stroke_fill": (18, 18, 22)} if outline else {}))  # over bone


SIGN_PARTS = {  # Dec 28, 2026 (fmt-types-181): our own simple hand-sign glyphs (no emoji artwork), on a 100 x 120 grid:
    # ("r", x0, y0, x1, y1, radius) a rounded box, ("c", x0, y0, x1, y1, width) a capsule, ("o", cx, cy, r, width) a ring;
    # drawn in order, each white with a dark outline, so the parts drawn later show their edges over the earlier ones
    "rock": [("r", 20, 40, 80, 110, 16), ("r", 20, 30, 36, 62, 8), ("r", 35, 28, 51, 62, 8), ("r", 50, 29, 66, 62, 8),
             ("r", 65, 33, 80, 62, 8), ("c", 22, 80, 62, 72, 15)],
    "paper": [("r", 24, 14, 36, 74, 6), ("r", 37, 5, 49, 74, 6), ("r", 50, 9, 62, 74, 6), ("r", 63, 21, 74, 74, 5),
              ("c", 28, 94, 8, 58, 14), ("r", 22, 58, 78, 112, 15)],
    "scissors": [("c", 40, 66, 26, 10, 13), ("c", 54, 66, 66, 8, 13), ("r", 22, 58, 78, 112, 15),
                 ("r", 51, 50, 65, 72, 7), ("r", 64, 52, 78, 72, 7), ("c", 24, 88, 58, 76, 15)],
    "ok": [("r", 44, 6, 56, 70, 6), ("r", 57, 11, 69, 70, 6), ("r", 70, 23, 81, 70, 5), ("r", 32, 60, 84, 112, 15),
           ("o", 27, 58, 19, 11)],
}
STEP_ICON_PX, STEP_ICON_GAP = 84, 12  # a type's "icon" sits after its yellow label's rule, as tall as the label
HOOK_ICON_PX = 200                    # an item's "hook_icons" in the hook


@functools.lru_cache(maxsize=32)
def sign_icon(name: str, px: int) -> Image.Image:
    """A hand sign (SIGN_PARTS) as a white glyph with a dark outline, px tall (drawn at 4x and scaled down)."""
    k, o = 4, 4.5
    im = Image.new("RGBA", (112 * k, 132 * k), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dark, white = (12, 12, 14, 255), (250, 250, 250, 255)
    P = lambda v: (v + 6) * k  # noqa: E731
    for p in SIGN_PARTS[name]:
        for col, grow in ((dark, o), (white, 0)):
            if p[0] == "r":
                _, x0, y0, x1, y1, r = p
                d.rounded_rectangle([P(x0 - grow), P(y0 - grow), P(x1 + grow), P(y1 + grow)], radius=(r + grow) * k,
                                    fill=col)
            elif p[0] == "c":
                _, x0, y0, x1, y1, w = p
                h = w / 2 + grow
                d.line([P(x0), P(y0), P(x1), P(y1)], fill=col, width=int(2 * h * k))
                for x, y in ((x0, y0), (x1, y1)):
                    d.ellipse([P(x - h), P(y - h), P(x + h), P(y + h)], fill=col)
            else:
                _, cx, cy, r, w = p
                R = r + w / 2 + grow
                d.ellipse([P(cx - R), P(cy - R), P(cx + R), P(cy + R)], fill=col)
                if col == white:
                    a, b = r - w / 2, r - w / 2 - o
                    d.ellipse([P(cx - a), P(cy - a), P(cx + a), P(cy + a)], fill=dark)
                    d.ellipse([P(cx - b), P(cy - b), P(cx + b), P(cy + b)], fill=(0, 0, 0, 0))
    im = im.crop(im.getbbox())
    return im.resize((max(1, round(im.width * px / im.height)), px), Image.LANCZOS)


def step_icon_box(t: dict) -> list[float] | None:
    """Where a type's "icon" sits (1080 x 1920 units): after its fixed label ("label_place") and the label's rule."""
    if not t.get("icon") or not t.get("label_place"):
        return None
    (ex, ey), side = t["label_place"]
    w = ImageDraw.Draw(Image.new("RGB", (4, 4))).textlength(t["label"], font=LABEL(74)) + 34 + STEP_ICON_GAP
    iw = sign_icon(t["icon"], STEP_ICON_PX).width
    x0 = ex + w if side > 0 else ex - w - iw
    return [x0, ey + 4 - STEP_ICON_PX, x0 + iw, ey + 4]


def hook_icon_at(q: dict, t: float, end: float) -> tuple[str, list[float], float] | None:
    """The hook's sign icon at t (an item's "hook_icons": [[from, sign, [x, y] its centre], ...], each until the next
    one's start or `end`, the montage's end; a None sign shows none): (sign, box, alpha). The first may start at 0."""
    icons = q.get("hook_icons") or []
    for i, (at, name, xy) in enumerate(icons):
        until = icons[i + 1][0] if i + 1 < len(icons) else end
        if at <= t < until:
            if name is None:  # [from, None, None]: no icon (between two signs)
                return None
            cx, cy = xy
            g = sign_icon(name, HOOK_ICON_PX)
            box = [cx - g.width / 2, cy - g.height / 2, cx + g.width / 2, cy + g.height / 2]
            alpha = 1.0 if at == 0 else min(1.0, (t - at) / 0.12)
            return name, box, min(alpha, max(0.0, (end - t) / 0.3))
    return None


def paste_icon(img: Image.Image, name: str, px: int, xy, alpha: float, s: float) -> None:
    if alpha <= 0:
        return
    g = sign_icon(name, max(1, int(round(px * s))))
    if alpha < 1:
        g = g.copy()
        g.putalpha(g.getchannel("A").point(lambda v: int(v * alpha)))
    img.paste(g, (int(round(xy[0] * s)), int(round(xy[1] * s))), g)


def banner(img: Image.Image, text: str, fade: float, s: float, scale: float = 1.0, most: int = 3) -> None:
    """The big title over the hook (fmt-types-14, Yashas Nov 20: bigger on the start page): the heaviest weight, as
    large as fits x 120-960 in at most 3 lines, starting at y 318 so it clears the ANATOMY ACE mark (to y 300),
    with a dark outline so it reads over bone. `scale` (the item's opt-in "hook_title_scale", Dec 26 review of 178:
    "30%+ bigger") raises the largest size tried from 104; items without the key draw exactly as before. `most` (the
    item's opt-in "hook_title_rows", fmt-types-187: two rows, so the moving model under it can be twice as big): the
    most lines it may take, shrinking until it fits them."""
    d = ImageDraw.Draw(img)
    for size in range(int(round(104 * scale)), 40, -2):
        f = font("Montserrat.ttf", int(size * s), 900)
        rows = wrap(d, text, f, int(840 * s))
        if len(rows) <= most and max(d.textlength(r, font=f) for r in rows) <= 840 * s:
            break
    col = tuple(int(255 * fade) for _ in range(3))
    for j, row in enumerate(rows):
        d.text((img.width / 2, (318 + j * size * 1.08) * s), row, font=f, fill=col, anchor="mt",
               stroke_width=max(1, int(7 * s)), stroke_fill=(14, 14, 18))


def ace_card(img: Image.Image, ask: dict, fade: float, s: float) -> None:
    """Ask the Ace's title card (config.json "ask_the_ace"), from frame 0: the series' name big and heavy on its
    signature badge with the episode number beside it, and under it the follower's question as a social reply. Inside
    x 120-960 and y 318-760, under the ANATOMY ACE mark."""
    if fade <= 0:
        return
    cfg = CONFIG["ask_the_ace"]
    col = tuple(cfg["color"])
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = int(255 * fade)
    heavy = lambda z: font("Montserrat.ttf", int(z * s), 900)  # noqa: E731
    title, num = cfg["title"], f"#{ask['episode']}"
    size = 92
    while size > 50 and d.textlength(title, font=heavy(size)) + d.textlength(num, font=heavy(size)) + 150 * s > 840 * s:
        size -= 2
    tw, nw = d.textlength(title, font=heavy(size)), d.textlength(num, font=heavy(size))
    w = tw + nw + 150 * s
    x0, y0, h = img.width / 2 - w / 2, 330 * s, (size + 50) * s
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=int(26 * s), fill=(*col, a))
    d.text((x0 + 36 * s, y0 + h / 2), title, font=heavy(size), fill=(255, 255, 255, a), anchor="lm")
    cx = x0 + 36 * s + tw + 30 * s  # the number on a white tag at the badge's end
    d.rounded_rectangle([cx, y0 + 14 * s, cx + nw + 44 * s, y0 + h - 14 * s], radius=int(18 * s), fill=(255, 255, 255, a))
    d.text((cx + 22 * s + nw / 2, y0 + h / 2), num, font=heavy(size), fill=(*col, a), anchor="mm")
    # the reply bubble: an avatar dot, the handle, "asked:", then the question
    by = y0 + h + 34 * s
    body = CAPTION(int(38 * s))
    rows = wrap(d, ask["request"], body, int(600 * s))
    bh = (96 + 50 * len(rows)) * s
    bx0, bx1 = 150 * s, 930 * s
    d.rounded_rectangle([bx0, by, bx1, by + bh], radius=int(30 * s), fill=(255, 255, 255, int(245 * fade)))
    d.polygon([(bx0 + 70 * s, by + bh - 2), (bx0 + 70 * s, by + bh + 30 * s), (bx0 + 110 * s, by + bh - 2)],
              fill=(255, 255, 255, int(245 * fade)))
    d.ellipse([bx0 + 28 * s, by + 28 * s, bx0 + 92 * s, by + 92 * s], fill=(*col, a))
    d.text((bx0 + 60 * s, by + 60 * s), ask["handle"][1:2].upper(), font=BOLD(int(34 * s)), fill=(255, 255, 255, a), anchor="mm")
    hx = bx0 + 112 * s
    d.text((hx, by + 44 * s), ask["handle"], font=BOLD(int(36 * s)), fill=(20, 20, 24, a), anchor="lm")
    d.text((hx + d.textlength(ask["handle"], font=BOLD(int(36 * s))) + 12 * s, by + 44 * s), cfg["asked"],
           font=CAPTION(int(34 * s)), fill=(110, 114, 122, a), anchor="lm")
    for j, row in enumerate(rows):
        d.text((hx, by + (96 + 50 * j) * s), row, font=body, fill=(20, 20, 24, a), anchor="lm")
    img.paste(layer, (0, 0), layer)


def ace_sting(length: float = 0.55) -> np.ndarray:
    """Ask the Ace's signature sound: a quick rising swish into two bright notes (a fifth apart), all synthesized."""
    t = np.arange(int(length * SR)) / SR
    rng = np.random.default_rng(11)
    swish = np.convolve(rng.uniform(-1, 1, len(t)), np.ones(30) / 30, mode="same") * np.clip(t / 0.12, 0, 1) * np.exp(-np.clip(t - 0.12, 0, None) * 30)
    out = 0.5 * swish
    for at, hz in ((0.12, 659.25), (0.24, 987.77)):
        u = np.clip(t - at, 0, None)
        env = (t >= at) * np.exp(-u * 9) * np.clip(u / 0.006, 0, 1)
        out = out + env * (np.sin(2 * np.pi * hz * u) + 0.35 * np.sin(4 * np.pi * hz * u)) * 0.45
    return (out / max(1e-6, np.abs(out).max()) * 0.8).astype(np.float32)


def series_tag(img: Image.Image, text: str, fade: float, s: float) -> None:
    """The series' name at the top from the first frame (fmt-types-15: "DESIGNED BY A FOLLOWER · VIDEO 1"): black
    on a yellow pill, under the ANATOMY ACE mark's line (y 318-372) and inside x 120-960."""
    if fade <= 0:
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    size = 40
    while size > 24 and d.textlength(text, font=BOLD(int(size * s))) > 760 * s:
        size -= 1
    f = BOLD(int(size * s))
    w = d.textlength(text, font=f)
    a = int(255 * fade)
    d.rounded_rectangle([img.width / 2 - w / 2 - 26 * s, 318 * s, img.width / 2 + w / 2 + 26 * s, 374 * s],
                        radius=int(28 * s), fill=(*YELLOW, a))
    d.text((img.width / 2, 346 * s), text, font=f, fill=(16, 16, 18, a), anchor="mm")
    img.paste(layer, (0, 0), layer)


def chart(img: Image.Image, thumbs: list[Image.Image], rows: list[list[str]], age: float, s: float,
          bottom: float = 0, big: bool = False, gap: float = 26, icons: list | None = None, fit: bool = False,
          even: bool = False, centre_low: bool = False, rank: list | None = None, grid: list[int] | None = None) -> None:
    """The closing chart (and the cover): every type's picture popping in one by one, its name under it. `big` (the
    item's opt-in "chart_big"): bigger names and lines (CHART_BIG), so the pictures leave them more room. `icons` (one
    sign or None per cell, given only for a "chart_lead" chart): the lead layout (chart_lead_label). `even` (the
    item's opt-in "chart_lead_even", with "chart_lead_fit"; the 183 muted test: SUBSCAPULARIS came out smaller than
    the other names, and two long names almost touched): every headline at one size, the largest that leaves
    LEAD_EVEN_PAD px clear on each side of the widest. `grid`: the item's opt-in "chart_rows" (grid_rows)."""
    d = ImageDraw.Draw(img)
    room = lead_rooms(rows, grid) if icons is not None else big_label_h(rows) if big else 78
    boxes = cells(len(thumbs), bottom, room, gap, centre_low, grid)  # ("chart_low_centred": the low rows centred, cells())
    heads = lead_heads(rows, boxes) if fit else [None] * len(rows)
    one = None
    if even and fit and icons is not None:
        one = CHART_LEAD["sizes"][0]
        while one > 16 and any(d.textlength(x, font=BOLD(one)) > (hd[1] if hd else w) - 8 - 2 * LEAD_EVEN_PAD
                               for r, hd, (_, _, w, _) in zip(rows, heads, boxes) for x in r[0].split("\n")):
            one -= 1
    for i, (th, label, (cx, y, w, h)) in enumerate(zip(thumbs, rows, boxes)):
        f = min(1.0, max(0.0, (age - 0.15 * i) / 0.35))
        if f <= 0:
            continue
        k = min(w / th.width, h / th.height) * (0.9 + 0.1 * f) * s
        pic = th.resize((max(1, int(th.width * k)), max(1, int(th.height * k))), Image.LANCZOS)
        if f < 1:
            pic.putalpha(pic.getchannel("A").point(lambda a: int(a * f)))
        img.paste(pic, (int(cx * s - pic.width / 2), int((y + h) * s - pic.height)), pic)
        if icons is not None:
            chart_lead_label(img, (cx, y + h + 12), label, icons[i], f, s, w, heads[i], fit, one, rank)
        else:
            chart_label(d, (cx * s, (y + h + 12) * s), label, f, s, w, big)


# "chart_big" (Dec 24, 2026, fmt-types-172's trial of 148: Yashas wanted the muscle names bigger, on the gray studio):
# the name and each line under it in bold, their sizes and line steps (1080 x 1920 units), the lines in yellow, both
# outlined dark so they read on gray. Charts without the key draw exactly as before.
CHART_BIG = {"sizes": (36, 31), "steps": (44, 37), "stroke": 3}


# "chart_lead" (Dec 28, 2026, the 181 review: "make the NERVE NAME the big line in amber, with the sign's name and its
# icon, and the muscle smaller below"; the end screen must work as a study sheet by itself): a cell's first row is the
# headline, big, bold and amber, outlined dark ("\n" breaks it in two); the second the item's name for it in bold white
# with the type's "icon" after it; any more rows smaller, light gray. Sizes and steps in 1080 x 1920 units.
CHART_LEAD = {"sizes": (60, 38, 27), "steps": (64, 46, 33), "stroke": 3, "icon": 42,
              "colors": ((255, 186, 72), (255, 255, 255), (214, 218, 226))}
LEAD_EVEN_PAD = 22  # "chart_lead_even": px kept clear each side of the widest headline


def lead_label_h(row: list[str]) -> float:
    """The room one "chart_lead" cell needs under its picture: the 12 px gap, the headline's lines and the rest."""
    st = CHART_LEAD["steps"]
    return 12 + st[0] * len(row[0].split("\n")) + sum(st[min(j, 2)] for j in range(1, len(row))) + 6


def lead_rooms(rows: list[list[str]], grid: list[int] | None = None) -> list[float]:
    """Each chart row's room under its pictures (cells()' per-row `label_h`): its tallest cell's lead_label_h. `grid`:
    the item's opt-in "chart_rows" (grid_rows)."""
    k = grid_rows(len(rows), grid)
    starts = [sum(k[:r]) for r in range(len(k))]
    return [max(lead_label_h(row) for row in rows[a:a + n]) for a, n in zip(starts, k)]


def chart_lead_label(img: Image.Image, xy, rows: list[str], icon: str | None, fade: float, s: float,
                     width: float, head: tuple | None = None, fit: bool = False, even: int | None = None,
                     rank: list | None = None) -> None:
    """A "chart_lead" cell's rows (CHART_LEAD), centred at xy (1080 x 1920 units) under its picture; each row shrinks
    to fit `width`, the second with its sign's icon after the name. `head` (x centre, width, drawn): the headline
    shared by neighbouring cells, centred across them and drawn by the first only (the others leave its room);
    `fit` (the item's "chart_lead_fit"): the headline's lines share one size and step down by that size, so a
    shrunk headline keeps its lines together. `rank` (the item's opt-in "chart_lead_rank" [a, b], the 183 review:
    long names shrunk below the move line): the second row at most a px under the headline's size, the rest b px,
    each stepping down with its size."""
    d = ImageDraw.Draw(img)
    y = xy[1]
    stroke = (14, 14, 18)
    top = None
    for j, row in enumerate(rows):
        k = min(j, 2)
        parts = row.split("\n") if j == 0 else [row]
        hx, hw, drawn = head if j == 0 and head else (xy[0], width, True)
        f = BOLD if k < 2 else CAPTION
        one = None
        if fit and j == 0 and even:  # "chart_lead_even": the chart's one headline size (chart())
            one = even
        elif fit and j == 0:  # one size for every line of the headline: the largest the longest line allows
            one = CHART_LEAD["sizes"][0]
            while one > 16 and max(d.textlength(x, font=f(one)) for x in parts) > hw - 8:
                one -= 1
        for part in parts:
            size = one or CHART_LEAD["sizes"][k]
            gw = sign_icon(icon, CHART_LEAD["icon"]).width + 12 if k == 1 and icon else 0
            while size > 16 and d.textlength(part, font=f(size)) + gw > hw - 8:
                size -= 1
            if j == 0:
                top = size
            elif rank and top:  # "chart_lead_rank": under the headline's size
                size = min(size, top - rank[k - 1])
            tw = d.textlength(part, font=f(size))
            x0 = hx - (tw + gw) / 2
            col = tuple(int(c * fade) for c in CHART_LEAD["colors"][k])
            if drawn:
                d.text((x0 * s, y * s), part, font=f(int(size * s)), fill=col, anchor="lt",
                       stroke_width=max(1, int(CHART_LEAD["stroke"] * s)) if k < 2 else 0,
                       stroke_fill=tuple(int(c * fade) for c in stroke))
            if gw:
                paste_icon(img, icon, CHART_LEAD["icon"], (x0 + tw + 12, y + (CHART_LEAD["steps"][1] - 4 -
                                                                         CHART_LEAD["icon"]) / 2), fade, s)
            y += CHART_LEAD["steps"][k] * (one / CHART_LEAD["sizes"][0] if one else
                                           min(1.0, size / CHART_LEAD["sizes"][k]) if rank and j else 1)


def lead_heads(rows: list[list[str]], boxes: list[tuple]) -> list[tuple | None]:
    """A "chart_lead_fit" chart's shared headlines: neighbouring cells in one chart row with the same headline
    (182: ELEVATION & DEPRESSION on the jaw and the shoulder blade) get it once, centred across them, as
    chart_lead_label's `head`; a cell with its own headline gets None."""
    out: list[tuple | None] = [None] * len(rows)
    i = 0
    while i < len(rows):
        j = i
        while j + 1 < len(rows) and rows[j + 1][0] == rows[i][0] and boxes[j + 1][1] == boxes[i][1]:
            j += 1
        if j > i:
            lo = boxes[i][0] - boxes[i][2] / 2
            hi = boxes[j][0] + boxes[j][2] / 2
            for n in range(i, j + 1):
                out[n] = ((lo + hi) / 2, hi - lo, n == i)
        i = j + 1
    return out


def big_label_h(rows: list[list[str]]) -> float:
    """The room a "chart_big" chart leaves under each picture: the 12 px gap, the name and the longest cell's lines."""
    k = max(len(r) for r in rows)
    return 12 + CHART_BIG["steps"][0] + CHART_BIG["steps"][1] * (k - 1) + 6


def chart_label(d: ImageDraw.ImageDraw, xy, rows: list[str], fade: float, s: float, width: float = 1e9,
                big: bool = False) -> None:
    """Under each picture in the closing chart: the name in bold white, then a smaller gray line or two. A row wider
    than its picture's cell (`width`, 1080 x 1920 units) gets a smaller font, so neighbours never run together."""
    y = xy[1]
    if big:  # "chart_big": every row bold and bigger, the lines yellow, outlined dark
        for j, row in enumerate(rows):
            size = CHART_BIG["sizes"][min(j, 1)]
            while size > 16 and d.textlength(row, font=BOLD(int(size * s))) > (width - 8) * s:
                size -= 1
            col = (255, 255, 255) if j == 0 else YELLOW
            d.text((xy[0], y), row, font=BOLD(int(size * s)), fill=tuple(int(c * fade) for c in col), anchor="mt",
                   stroke_width=max(1, int(CHART_BIG["stroke"] * s)), stroke_fill=tuple(int(14 * fade) for _ in range(3)))
            y += CHART_BIG["steps"][min(j, 1)] * s
        return
    for j, row in enumerate(rows):
        size = 30 if j == 0 else 23
        while size > 16 and d.textlength(row, font=(BOLD if j == 0 else CAPTION)(int(size * s))) > (width - 8) * s:
            size -= 1
        f = BOLD(int(size * s)) if j == 0 else CAPTION(int(size * s))
        col = (255, 255, 255) if j == 0 else (190, 194, 202)
        d.text((xy[0], y), row, font=f, fill=tuple(int(c * fade) for c in col), anchor="mt")
        y += (38 if j == 0 else 29) * s


CREDIT_TOP = 1110  # with a credit card, the chart ends here and the card fills y 1140-1390 (x 130-830)


def credit_card(img: Image.Image, card: dict, fade: float, s: float) -> None:
    """The follower series' card under the closing chart (fmt-types-15): who designed the video, their handle big,
    and how to be next. Clear of the like/comment column (x > 900) and above the closing caption."""
    if fade <= 0:
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = int(255 * fade)
    d.rounded_rectangle([130 * s, 1140 * s, 830 * s, 1390 * s], radius=int(28 * s), fill=(24, 24, 28, int(235 * fade)),
                        outline=(*card.get("color", YELLOW), a), width=max(1, int(4 * s)))
    d.text((480 * s, 1180 * s), card["label"], font=BOLD(int(32 * s)), fill=(255, 255, 255, a), anchor="mm")
    f = 76
    while f > 40 and d.textlength(card["handle"], font=BOLD(int(f * s))) > 640 * s:
        f -= 2
    d.text((480 * s, 1262 * s), card["handle"], font=BOLD(int(f * s)), fill=(*card.get("color", YELLOW), a), anchor="mm")
    d.text((480 * s, 1345 * s), card["note"], font=CAPTION(int(27 * s)), fill=(200, 204, 212, a), anchor="mm")
    img.paste(layer, (0, 0), layer)


def watermark(img: Image.Image, s: float) -> None:
    """Our mark where the reference has its logo: a short hairline and the name under it. Tall phones crop about
    100 px off each side of a 9:16 video and Instagram's back arrow sits near (180, 190), so the mark stays at x 150
    and below y 200 (Nov 13, 2026: at x 58 it showed as "TOMY CE" on an iPhone)."""
    d = ImageDraw.Draw(img)
    x = 150 * s
    d.line([(x, 0), (x, 246 * s)], fill=(235, 238, 242), width=max(1, int(2 * s)))  # hangs from the top (Yashas, Nov 14)
    for i, word in enumerate(("ANATOMY", "ACE")):
        d.text((x, 258 * s + i * 24 * s), word, font=BOLD(int(19 * s)), fill=(235, 238, 242), anchor="mt")


# --- sound -------------------------------------------------------------------------------------------------
def snap(seed: int) -> np.ndarray:
    """A bone snapping: a sharp crack, a few splinter clicks and a low thump."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(0.45 * SR)) / SR
    crack = rng.uniform(-1, 1, len(t)) * np.exp(-t * 55)
    crack = np.diff(np.concatenate([[0], crack]))  # brighter
    thump = np.sin(2 * np.pi * 75 * t) * np.exp(-t * 22) * 0.7
    out = crack * 1.4 + thump
    for _ in range(5):
        a = int(rng.uniform(0.01, 0.12) * SR)
        n = int(0.006 * SR)
        out[a:a + n] += rng.uniform(-1, 1, n) * np.exp(-np.arange(n) / (n / 4)) * 0.6
    return (out / np.abs(out).max() * 0.55).astype(np.float32)


def pop(seed: int) -> np.ndarray:
    """A ligament giving way: a dull, hollow pop (a short low knock with a soft click on top), not a crack."""
    rng = np.random.default_rng(seed)
    t = np.arange(int(0.3 * SR)) / SR
    knock = np.sin(2 * np.pi * (180 * np.exp(-t * 18) + 70) * t) * np.exp(-t * 30)
    click = np.convolve(rng.uniform(-1, 1, len(t)) * np.exp(-t * 400), np.ones(6) / 6, mode="same")
    out = knock + click * 0.5
    return (out / np.abs(out).max() * 0.5).astype(np.float32)


def thud(seed: int) -> np.ndarray:
    """A soft, low thump for a movement or a strain (no break, nothing tearing)."""
    t = np.arange(int(0.35 * SR)) / SR
    rng = np.random.default_rng(seed)
    body = np.sin(2 * np.pi * 62 * t) * np.exp(-t * 14)
    air = np.convolve(rng.uniform(-1, 1, len(t)), np.ones(40) / 40, mode="same") * np.exp(-t * 25)
    out = body + air * 0.6
    return (out / np.abs(out).max() * 0.4).astype(np.float32)


def event_sound(kind: str, seed: int) -> np.ndarray:
    return {"pop": pop, "thud": thud, "snap": snap}.get(kind, lambda s: np.zeros(1, np.float32))(seed)


def whoosh(length: float = 0.32) -> np.ndarray:
    n = int(length * SR)
    x = np.random.default_rng(7).uniform(-1, 1, n)
    x = np.convolve(x, np.ones(12) / 12, mode="same")  # softer
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    return (x * env * 0.5).astype(np.float32)


# --- render ------------------------------------------------------------------------------------------------
def paired(show: dict, switch: float | None) -> dict:
    """A pair's show (fmt-types-08): each move's "keys2" play from the second term's line, after its "keys"."""
    if switch is None or not any(mv.get("keys2") for mv in show.get("moves", [])):
        return show
    moves = [{k: v for k, v in mv.items() if k != "keys2"} | {"keys": mv["keys"] + [[k[0] + switch] + k[1:] for k in mv.get("keys2", [])]}
             for mv in show["moves"]]
    return {**show, "moves": moves}


def beats(q: dict, segs: list[dict], cues: list[dict] | None, lines: list | None, every: bool = False) -> dict:
    """Per type with an "organ" show (fmt-types-50 on; every type with `every`, the heart scene): its lines' [start,
    end] in seconds after its event, and when its shot ends, so the 3D can time what happens to each line ("L2", "E3"
    in render/types_scene.py and render/heart_path_scene.py)."""
    out = {}
    if not cues or not lines:
        return out
    first = len(q["script"]) - sum(len(t["lines"]) for t in q["types"]) - len(q["outro"])
    for t in q["types"]:
        n = len(t["lines"])
        if every or t.get("show", {}).get("organ") is not None:
            sg = next(s for s in segs if s.get("name") == t["name"] and s["kind"] == "type")
            event = sg["start"] + 0.45
            out[t["name"]] = {"beats": [[round(c["at"] - event, 3), round(c["at"] + lines[c["line"]][1] - event, 3)]
                                        for c in cues if first <= c["line"] < first + n],
                              "end": round(sg["end"] - event, 3)}
        first += n
    return out


STORY_KEYS = ("cam", "sacs", "flares", "sounds")  # a one-shot story's keys (Dec 17, fmt-types-105 and 106)


def story_time(x, beat: dict | None) -> float:
    """Seconds after the event for a time spec, as render/types_scene.py's Organ.T reads it: a number, "L2" (the
    type's line 2 starts), "E2" (it ends), "END" (the shot's end), each with an optional "+0.5" / "-0.4"."""
    if isinstance(x, (int, float)):
        return float(x)
    m = re.fullmatch(r"\s*(?:(L|E)(\d+)|(END))\s*([+-]\d+(?:\.\d+)?)?\s*", x)
    if not m:
        raise ValueError(f"not a time: {x!r}")
    off = float(m.group(4) or 0)
    if m.group(3):
        return round((beat or {}).get("end", 9.0) + off, 3)
    i = int(m.group(2)) - 1
    bs = (beat or {}).get("beats") or []
    b = bs[min(i, len(bs) - 1)] if bs else [2.0 * i, 2.0 * i + 2.0]
    return round((b[0] if m.group(1) == "L" else b[1]) + off, 3)


def timed(show: dict, beat: dict | None) -> dict:
    """A story show (one with any of STORY_KEYS) with every time in its moves, "cam", "sacs", "flares", "sounds" and
    "flash_window" turned into seconds after the event, from the type's line times, so one long shot can time each
    move to the line that names it. Shows without those keys are never passed here."""
    s = json.loads(json.dumps(show))
    T = lambda x: story_time(x, beat)  # noqa: E731
    for mv in s.get("moves", []):
        for key in ("keys", "keys2"):
            if key in mv:
                mv[key] = [[T(k[0])] + k[1:] for k in mv[key]]
    if "cam" in s:
        s["cam"] = [[T(k[0])] + k[1:] for k in s["cam"]]
    for x in s.get("sacs", []) + s.get("flares", []):
        x["keys"] = [[T(k[0])] + k[1:] for k in x["keys"]]
        if "wobble" in x:
            x["wobble"] = [[T(w[0])] + w[1:] for w in x["wobble"]]
    for nr in s.get("nerves", []):  # Dec 20: thick glowing nerve tubes (render/types_scene.py "nerves")
        for x in nr.get("glows", []) + ([nr["squeeze"]] if nr.get("squeeze") else []):
            for key in ("keys", "centre"):
                if key in x:
                    x[key] = [[T(k[0])] + k[1:] for k in x[key]]
    if "sounds" in s:
        s["sounds"] = [[T(k[0])] + k[1:] for k in s["sounds"]]
    if "flash_window" in s:
        s["flash_window"] = [T(x) for x in s["flash_window"]]
    for p in (s.get("steady_cam") or {}).get("push", []):  # Dec 28 (fmt-types-183): a steady push's step times
        p["t"] = [T(x) for x in p["t"]]
    return s


CLEAR_GAP, HEADER_Y, PIN_TOP = 50, 245, 330  # px at 1080 x 1920: the gap above the captions, the app's header, a pin's highest


def caption_rows(q: dict) -> int:
    """The most rows any of the item's lines takes in the captions (CAPTION_W wide, as caption() wraps them)."""
    d = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    return max(len(wrap(d, shown(x), CAPTION(52), CAPTION_W)) for x in q["script"])


def caption_top(q: dict) -> int:
    """Where the caption band starts (px from the top, 1080 x 1920): its tallest caption, centred on CAPTION_Y (or the
    item's "caption_y")."""
    return q.get("caption_y", CAPTION_Y) - 62 * caption_rows(q) // 2


def clear_spec(q: dict) -> dict:
    """render/types_scene.py's "clear": the lowest the subject may reach (the band's top less CLEAR_GAP), the highest
    its top may be pushed (the header) and, for a subject already cropped at the top, the highest its label's pin may go;
    as shares of the frame's height."""
    return {"bottom": round((caption_top(q) - CLEAR_GAP) / 1920, 5), "top": round(HEADER_Y / 1920, 5),
            "pin": round(PIN_TOP / 1920, 5)}


STAGE_KEYS = ("key", "fill", "rim", "world", "exposure", "look", "key_rgb", "fill_rgb", "rim_rgb", "world_rgb")
STAGE_RGB = ("key_rgb", "fill_rgb", "rim_rgb", "world_rgb")  # render/types_scene.py's "stage colours" block

MACRO_BLOCKS = ("macro", "flycam", "flylens")  # render/types_scene.py's opt-in blocks for a show's "macro" (Dec 21)
DEEP_BLOCKS = ("deep",)  # render/types_scene.py's opt-in block for a show's "deep" (Dec 22, fmt-types-158 and 159)

SURGERY_SHAPES, SURGERY_KINDS =("drill", "screw"), ("chrome", "titanium", "graft", "tunnel", "suture")
SURGERY_KEYS = ("spin", "grow", "leave", "sweep", "glow")


LOOP_KINDS = {"nerve", "ice", "chyme"}  # render/types_scene.py's "loop motion" block defines these


def uses_loop_motion(shows) -> bool:
    """Whether a video needs render/types_scene.py's "loop motion" block (Dec 20, the loop trials): a flow's "period",
    several swells on one part, a swell on a drawn vessel, or one of its kinds (LOOP_KINDS)."""
    for sh in shows:
        o = sh.get("organ", {})
        sw = [x["part"] for x in o.get("swell", [])]
        kinds = {x.get("kind") for k in ("vessels", "lumps", "flows", "also") for x in o.get(k, [])}
        if any(f.get("period") for f in o.get("flows", [])) or len(sw) != len(set(sw)) or \
                any(x.get("axis") for x in o.get("swell", [])) or \
                {v["name"] for v in o.get("vessels", [])} & set(sw) or kinds & LOOP_KINDS:
            return True
    return False


def uses_bend(shows) -> bool:
    """A show with a span that bends in steps ("bend") or slides straight ("slide"), or a label pin that rides a deforming part ("follow"):
    render/types_scene.py's bend block (Dec 25, fmt-types-172)."""
    def follows(p):
        return isinstance(p, dict) and bool(p.get("follow"))
    return any(any(sp.get("bend") or sp.get("slide") for sp in sh.get("spans", [])) or follows(sh.get("pin"))
               or any(follows(p) for n in sh.get("organ", {}).get("notes", []) for p in n.get("pins", []))
               for sh in shows)


def uses_skin(shows) -> bool:
    """A show with a part skinned to a chain of bones ("skins"): render/types_scene.py's skin block (Dec 25,
    fmt-types-173 on: tendons that cross several moving finger joints)."""
    return any(sh.get("skins") for sh in shows)


def uses_surgery(shows) -> bool:
    """Whether any show's props use render/types_scene.py's "surgery" block (Dec 17, fmt-types-103 and 104): a drill or
    threaded screw, a spin, grow, leave, sweep or glow, one of its materials, or a show's "ghost_tint". Other videos keep
    their 3D cache keys."""
    return any(p.get("shape") in SURGERY_SHAPES or p.get("kind") in SURGERY_KINDS or any(k in p for k in SURGERY_KEYS)
               for sh in shows for p in sh.get("props", [])) or any(sh.get("ghost_tint") for sh in shows)


def scene_for(q: dict, segs: list[dict], frames: int, out: Path, W: int, H: int, samples: int,
              cues: list[dict] | None = None, lines: list | None = None) -> tuple[Path, dict]:
    """The Blender script and its spec. The fracture item (no "scene") gets exactly what it always got."""
    if q.get("end_on_shot") and q.get("scene") not in ("parts", "heart"):  # the heart holds its last shot by itself
        raise ValueError(f"{q['id']}: \"end_on_shot\" needs \"scene\": \"parts\" (render/types_scene.py's hold block)")
    spec = {"root": str(ROOT), "out": str(out), "fps": FPS, "width": W, "height": H,
            "samples": samples, "frames": frames, "timeline": segs}
    if q.get("whip"):  # Dec 31 (fmt-types-155): each whip between two shots in this many seconds (render/types_scene.py)
        spec["whip"] = q["whip"]
    if q.get("scene") == "remake":  # fmt-types-52: the cause-then-effect remake of the fracture video
        return ROOT / "render" / "fracture_remake_scene.py", {**spec, "types": [t["name"] for t in q["types"]]}
    if q.get("scene") == "heart":  # fmt-types-84 v2: the cut-open translucent heart, its valves and the blood's path
        spec["shows"] = {t["name"]: {**t["show"], **beats(q, segs, cues, lines, every=True).get(t["name"], {})}
                         for t in q["types"]}
        for k in ("hook_lights", "hook_views", "papillary", "valve_glow", "build", "stage_rgb", "look", "exposure"):  # opt-ins
            if q.get(k) is not None:
                spec[k] = q[k]
        if q.get("caption_clear"):
            spec["clear"] = clear_spec(q)
        return ROOT / "render" / "heart_path_scene.py", spec
    if q.get("scene") == "parts":
        bad = set(q.get("stage", {})) - set(STAGE_KEYS)
        if bad:
            raise ValueError(f"{q['id']}: unknown \"stage\" keys {sorted(bad)}")
        spec.update(q.get("stage", {}))  # opt-in (Dec 20, fmt-types-144): the 3D lights' strengths and colours
        if q.get("chart_turn") is not None:  # opt-in (Dec 31, fmt-types-191): the closing grid's cells turned about
            # the vertical by this many degrees (render/types_scene.py's default 8), seen from another side than the steps
            spec["chart_turn"] = q["chart_turn"]
        if q.get("caption_clear"):  # Dec 12: the subject ends 50 px above the caption band (render/types_scene.py "clear")
            spec["clear"] = clear_spec(q)
        spec["shows"] = {t["name"]: paired(t["show"], next((s.get("switch") for s in segs if s.get("name") == t["name"]), None))
                         for t in q["types"]}
        for n, b in beats(q, segs, cues, lines).items():  # an organ show's line times (only organ shows get them)
            spec["shows"][n] = {**spec["shows"][n], "organ": {**spec["shows"][n]["organ"], **b}}
        # (Dec 27, fmt-types-181: a show with nerve tubes gets its "L2"-style glow times turned into seconds too; 145's
        # one show already was, by its "sounds")
        story = [t["name"] for t in q["types"] if any(k in t["show"] for k in STORY_KEYS) or t["show"].get("nerves")
                 or (t["show"].get("steady_cam") or {}).get("push")]  # (Dec 28: a steady push's "L2"-style times)
        if story:  # Dec 17: a one-shot story's times, in seconds (opt-in: only shows with STORY_KEYS)
            every = beats(q, segs, cues, lines, every=True)
            for n in story:
                spec["shows"][n] = timed(spec["shows"][n], every.get(n))
        for n, h in q.get("hook_shows", {}).items():  # shots only the hook uses (fmt-types-16's pills)
            spec["shows"][n] = h["show"]
        return ROOT / "render" / "types_scene.py", spec
    return ROOT / "render" / "fracture_scene.py", spec


def backdrops(segs: list[dict]) -> list[str]:
    """The studio behind each segment: light for the hook and intro, light and dark alternating per type (counted as if
    an intro were there, so a "skip_intro" video's types keep their shades), black for the chart."""
    shift = 0 if any(sg["kind"] == "intro" for sg in segs) else 1
    return ["black" if sg["kind"] == "grid" else "light" if sg["kind"] != "type" else ("light", "dark")[(i + shift) % 2]
            for i, sg in enumerate(segs)]


def hook_end(segs: list[dict]) -> float:
    """When the hook's title and series tag finish fading out: the end of the intro, or of the montage without one."""
    return max(sg["end"] for sg in segs if sg["kind"] in ("flash", "intro"))


def build(q: dict, out: Path, scale: float = 1.0, samples: int = 48) -> float:
    W, H = int(1080 * scale), int(1920 * scale)
    work = Path(tempfile.mkdtemp(prefix="types-"))
    lines = speak(q["script"], work / "voice", speed=line_speeds(q))
    segs, cues, length = plan(q, lines)
    frames = int(round(length * FPS))
    script, spec = scene_for(q, segs, frames, work / "frames", W, H, samples, cues, lines)
    story = {n: sh for n, sh in spec.get("shows", {}).items() if any(k in sh for k in STORY_KEYS)}  # times in seconds
    cache =os.environ.get("TYPES_CACHE")  # keep the 3D frames (one set per video), so 2D-only fixes skip Blender
    text = script.read_text()  # opt-in blocks a video doesn't use stay out of its key, so older videos stay cached
    shows = spec.get("shows", {}).values() if script.name == "types_scene.py" else []  # its blocks; the heart's own script has none
    if not any(x.get("chips") for sh in shows for x in sh.get("tears", [])):
        text = re.sub(r"# --- chips .*?# --- end chips\n\n", "", text, flags=re.S)
    if not any(x.get("jagged") for sh in shows for x in sh.get("tears", [])):
        text = re.sub(r"# --- breaks .*?# --- end breaks\n\n", "", text, flags=re.S)
    if not any(sh.get("cracks") for sh in shows):
        text = re.sub(r"# --- cracks .*?# --- end cracks\n\n", "", text, flags=re.S)
    if not any(sh.get("pulse") for sh in shows):
        text = re.sub(r"# --- pulse .*?# --- end pulse\n\n", "", text, flags=re.S)
    if not any(sh.get("model") == "pills" for sh in shows):
        text = re.sub(r"# --- pills .*?# --- end pills\n\n", "", text, flags=re.S)
    if not any(sh.get("props") or sh.get("tint") or sh.get("cuts") or sh.get("model") == "skin" for sh in shows):
        text = re.sub(r"# --- props .*?# --- end props\n\n", "", text, flags=re.S)
    if not uses_surgery(shows):
        text = re.sub(r"# --- surgery .*?# --- end surgery\n\n", "", text, flags=re.S)
    if not any(sh.get("calm") for sh in shows):
        text = re.sub(r"# --- calm .*?# --- end calm\n\n", "", text, flags=re.S)
    if not any(sh.get("organ") for sh in shows):
        text = re.sub(r"# --- organs .*?# --- end organs\n\n", "", text, flags=re.S)
    if not any(sh.get("organ", {}).get("notes") for sh in shows):
        text = re.sub(r"# --- notes .*?# --- end notes\n\n", "", text, flags=re.S)
    if not any(sh.get("organ", {}).get(k) for sh in shows for k in ("vessels", "rings", "valves", "flaps", "bone_cells")):
        text = re.sub(r"# --- vessels .*?# --- end vessels\n\n", "", text, flags=re.S)
    if not any(sh.get("arrows") or sh.get("fill") for sh in shows):
        text = re.sub(r"# --- loads .*?# --- end loads\n\n", "", text, flags=re.S)
    if not any(sh.get("blobs") or sh.get("chart_hide") or sh.get("ghost_alpha") or sh.get("chart_frame") or sh.get("model") in ("cells", "skeleton") or sh.get("pin", {}).get("group") for sh in shows):
        text = re.sub(r"# --- extras .*?# --- end extras\n\n", "", text, flags=re.S)
    if not any(sh.get("clear_pieces") for sh in shows):  # Dec 31 (fmt-types-155): a torn part's halves stay clear
        text = re.sub(r" *# --- clear pieces .*?# --- end clear pieces\n\n", "", text, flags=re.S)
    if not spec.get("clear"):
        text = re.sub(r"# --- clear .*?# --- end clear\n\n", "", text, flags=re.S)
    if not spec.get("whip"):  # Dec 31 (fmt-types-155): shorter whips between shots
        text = re.sub(r"# --- short whip .*?# --- end short whip\n\n", "", text, flags=re.S)
    if not any(sh.get("sacs") or sh.get("flares") or sh.get("nerves") for sh in shows):
        text = re.sub(r"# --- sacs .*?# --- end sacs\n\n", "", text, flags=re.S)
    if not uses_loop_motion(shows):
        text = re.sub(r"# --- loop motion .*?# --- end loop motion\n\n", "", text, flags=re.S)
    if not any(sh.get("nerves") for sh in shows):
        text = re.sub(r"# --- nerves .*?# --- end nerves\n\n", "", text, flags=re.S)
    if not any(sh.get("chart_nerve_scale") or sh.get("chart_alpha") for sh in shows):  # Dec 28 (fmt-types-181's grid)
        text = re.sub(r"# --- chart nerves .*?# --- end chart nerves\n\n", "", text, flags=re.S)
    if not any(sh.get("chart_tissue") for sh in shows):  # Dec 31 (fmt-types-194): a grid-only tissue
        text = re.sub(r"# --- chart tissue .*?# --- end chart tissue\n\n", "", text, flags=re.S)
    if not any(sh.get("cam") for sh in shows):
        text = re.sub(r"# --- cam path .*?# --- end cam path\n\n", "", text, flags=re.S)
    if not any(spec.get(k) for k in STAGE_RGB):
        text = re.sub(r"# --- stage colours .*?# --- end stage colours\n\n", "", text, flags=re.S)
    if not any(sg.get("hold") for sg in segs):
        text = re.sub(r"# --- hold .*?# --- end hold\n\n", "", text, flags=re.S)
    if not any(sh.get("push") for sh in shows):  # Dec 27 (fmt-types-179): the camera eases in after a move
        text = re.sub(r"# --- push .*?# --- end push\n\n", "", text, flags=re.S)
    if not any(sh.get("steady_cam") for sh in shows):  # Dec 28 (fmt-types-182): one framing for a whole shot
        text = re.sub(r"# --- steady cam .*?# --- end steady cam\n\n", "", text, flags=re.S)
    if not any((sh.get("steady_cam") or {}).get("push") for sh in shows):  # Dec 28 (fmt-types-183): a push-in
        text = re.sub(r"# --- steady push .*?# --- end steady push\n\n", "", text, flags=re.S)
    push_cut = any(p.get("cut") for sh in shows for p in (sh.get("steady_cam") or {}).get("push", []))
    if not (push_cut or any(sg.get("cut") or sg.get("hook_cut") for sg in segs)):  # Dec 28 (fmt-types-182's "quick_cuts"): no blur across a cut
        text = re.sub(r"# --- cut blur .*?# --- end cut blur\n\n", "", text, flags=re.S)
    if not any(sh.get("macro") for sh in shows):  # Dec 21 (fmt-types-144): the detailed close-ups and the flown camera
        for block in MACRO_BLOCKS:
            text = re.sub(rf"# --- {block} .*?# --- end {block}\n\n", "", text, flags=re.S)
    if not any(sh.get("deep") for sh in shows):  # Dec 22 (fmt-types-158, 159): the procedural long bone and ACL fibres
        for block in DEEP_BLOCKS:
            text = re.sub(rf"# --- {block} .*?# --- end {block}\n\n", "", text, flags=re.S)
    if not uses_bend(shows):  # Dec 25 (fmt-types-172): muscles that bend in steps, label pins that ride them
        text = re.sub(r"# --- bend .*?# --- end bend\n\n", "", text, flags=re.S)
    if not uses_skin(shows):  # Dec 25 (fmt-types-173 on): tendons skinned to the finger bones they cross
        text = re.sub(r"# --- skin .*?# --- end skin\n\n", "", text, flags=re.S)
    if not any(sh.get("root_keys") or sh.get("floor") for sh in shows):  # Dec 30 (fmt-types-188): a squat's lean, its floor
        text = re.sub(r"# --- root keys .*?# --- end root keys\n\n", "", text, flags=re.S)
    if not any(any(sp.get("tip") for sp in sh.get("spans", [])) or sh.get("organ", {}).get("windows")
               or any(b.get("ride") for b in sh.get("bands", [])) or sh.get("swap")
               for sh in shows):  # Dec 30 (fmt-types-188): a tendon end pulled onto the kneecap, muscles dissolving,
        # a ligament between two moving bones, a step cutting from the whole body to a close-up
        text = re.sub(r"# --- tip and windows .*?# --- end tip and windows\n\n", "", text, flags=re.S)
    if not any(sh.get("organ", {}).get("clip_above") or sh.get("swap", {}).get("clip_above")
               for sh in shows):  # Dec 31 (fmt-types-191): a thigh bone cut off above the knee
        text = re.sub(r"# --- clip above .*?# --- end clip above\n\n", "", text, flags=re.S)
    key = hashlib.sha256((json.dumps({**spec, "out": ""}, sort_keys=True) + text).encode()).hexdigest()
    if cache:
        keep = Path(cache).expanduser() / q["id"]
        if (keep / "key.txt").exists() and (keep / "key.txt").read_text() == key and (keep / "frames" / "anchors.json").exists():
            shutil.copytree(keep / "frames", work / "frames")
            print(f"{q['id']}: 3D frames from the cache", flush=True)
            r = None
        else:
            r = True
    if not cache or r is True:
        # threads capped (the Mac overheats): BLENDER_THREADS, default 4
        r = subprocess.run([blender(), "-b", "--factory-startup", "-t", os.environ.get("BLENDER_THREADS", "4"),
                            "--python", str(script), "--", json.dumps(spec)], capture_output=True, text=True)
        if r.returncode or not (work / "frames" / "anchors.json").exists():
            print(r.stdout[-3000:], r.stderr[-3000:])
            raise SystemExit("Blender failed")
        if cache:
            shutil.rmtree(keep, ignore_errors=True)
            shutil.copytree(work / "frames", keep / "frames")
            (keep / "key.txt").write_text(key)
    anchors = {int(k): v for k, v in json.loads((work / "frames" / "anchors.json").read_text()).items()}
    if q.get("quick_cuts"):  # (the 182 render review) no blank or near-blank screen between shots
        gaps = empty_runs(work / "frames", segs)
        if gaps:
            raise SystemExit(f"{q['id']}: the 3D layer is (almost) empty for over 0.15 s at {gaps}")
    labels = {t["name"]: t["label"] for t in q["types"]} | {n: h["label"] for n, h in q.get("hook_shows", {}).items()}
    hook_q = {n: sh["hook_q"] for n, sh in [(t["name"], t["show"]) for t in q["types"]] +
              [(n, h["show"]) for n, h in q.get("hook_shows", {}).items()] if sh.get("hook_q")}
    q_first: dict = {}  # a held "hook_q": where its pin was on the shot's first frame
    labels2 = {t["name"]: t["label2"] for t in q["types"] if t.get("label2")}
    # "label_until" (Dec 27, fmt-types-179): a type's label fades out at that time (seconds after its event, or "L3-0.3")
    until_beats = beats(q, segs, cues, lines, every=True) if any(t.get("label_until") for t in q["types"]) else {}
    charts = {t["name"]: t.get("chart") or [t["label"].title()] for t in q["types"]}
    places: dict[int, tuple] = {}  # segment -> where its label sits (new items)
    cells_of = [t for t in q["types"] if not t["show"].get("no_cell")]  # (a "no_cell" step: no grid cell, Dec 28)
    thumbs = [chart_pic(Image.open(work / "frames" / f"thumb_{t['name']}.png").convert("RGBA"), t) for t in cells_of
              if q.get("scene") in PARTS_LIKE and any(sg["kind"] == "grid" for sg in segs)]  # none for "end_on_shot"

    bd = q.get("backdrop")  # opt-in colours (fmt-types-135); without it, the gray studio as always
    backs = {"light": studio(W, H, True, backdrop=bd), "dark": studio(W, H, False, backdrop=bd),
             "black": studio(W, H, False, black=True, backdrop=bd)}
    which = backdrops(segs)  # alternate light and dark studio per type, black for the chart

    def seg_at(t: float) -> int:
        return next((i for i, sg in enumerate(segs) if sg["start"] <= t < sg["end"]), len(segs) - 1)

    out.parent.mkdir(parents=True, exist_ok=True)
    tmp_video = work / "video.mp4"
    enc = subprocess.Popen([ffmpeg(), "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "18", "-preset", "medium",
                            "-pix_fmt", "yuv420p", str(tmp_video)], stdin=subprocess.PIPE)
    last = None
    for k in range(frames):
        t = k / FPS
        i = seg_at(t)
        sg = segs[i]
        img = backs[which[i]].copy()
        if sg["kind"] == "type" and t < sg["start"] + WHIP and i > 0 and segs[i - 1]["kind"] == "type" and not sg.get("cut"):
            # the studio light changes during the whip, so the cut hides in the motion blur
            a = (t - sg["start"]) / WHIP
            img = Image.blend(backs[which[i - 1]], backs[which[i]], a)
        layer = Image.open(work / "frames" / f"{k:05d}.png").convert("RGBA")
        img.paste(layer, mask=layer)
        a = anchors.get(k)
        for ar in (a or {}).get("arrows", []):  # the remake's forces, under the label
            force_arrow(img, ar, scale)
        if a and "grid" in a:
            d = ImageDraw.Draw(img)
            fade = min(1.0, (t - sg["start"]) / 0.5)
            col = tuple(int(255 * fade) for _ in range(3))
            title(img, q["grid_title"], fade, scale, clear_mark=bool(q.get("grid_title_clear_mark")))
            if q.get("scene") in PARTS_LIKE:
                card = q.get("credit_card")
                # "chart_bottom" (fmt-types-91): a chart whose rows carry three or four small lines ends higher, so the
                # bottom row's lines stay clear of the closing caption
                chart(img, thumbs, [charts[t["name"]] for t in cells_of], t - sg["start"], scale,
                      CREDIT_TOP if card else q.get("chart_bottom", 0), bool(q.get("chart_big")), q.get("chart_gap", 26),
                      [t.get("icon") for t in cells_of] if q.get("chart_lead") else None, bool(q.get("chart_lead_fit")),
                      bool(q.get("chart_lead_even")), bool(q.get("chart_low_centred")), q.get("chart_lead_rank"),
                      q.get("chart_rows"))
                if card:
                    at = next(c["at"] for c in cues if c["line"] == len(q["script"]) - len(q["outro"]) + card["from_line"])
                    credit_card(img, card, min(1.0, max(0.0, (t - at + 0.1) / 0.35)), scale)
            for g in a["grid"]:
                for j, word in enumerate(labels[g["label"]].title().split()):
                    d.text((g["xy"][0], g["xy"][1] + j * 26 * scale), word, font=BOLD(int(20 * scale)),
                           fill=col, anchor="mt")
        elif a and a.get("small") and not labels[a["label"]]:  # a hook shot that names itself (fmt-types-16's bottles)
            pass
        elif a and "label" not in a:  # the remake's force arrows before its label
            pass
        elif a and not a.get("small") and not labels[a["label"]]:  # a one-shot story's type (Dec 17): no yellow
            for n in a.get("notes", []):  # name, its notes label each thing as the story reaches it
                note(img, n, scale)
        elif a and a.get("small") and q.get("hook_marks") is False:  # (the 182 review: no "?" in the hook at all)
            pass
        elif a and a.get("small"):
            mystery = a["label"] in q.get("flash_mystery", [])  # the hook asks about it: no answer in second 1
            hq = hook_q.get(a["label"])  # (a show's "hook_q", fmt-types-182: the "?" off the bones, at the moving tip)
            p0 = q_first.setdefault(a["label"], a["xy"]) if hq and hq.get("hold") else a["xy"]
            at = (p0[0] + hq["offset"][0] * scale, p0[1] + hq["offset"][1] * scale) if hq else None
            small_label(img, a["xy"], "?" if mystery else labels[a["label"]], scale, big=q.get("scene") in PARTS_LIKE, at=at)
        elif a:
            crack = sg["start"] + 0.45
            fade = 1.0 if sg.get("hold") else min(1.0, max(0.0, (sg["end"] - 0.12 - t) / 0.25))  # a held shot keeps its label
            until = next((ty.get("label_until") for ty in q["types"] if ty["name"] == sg.get("name")), None)
            if until is not None:
                fade = min(fade, max(0.0, (story_time(until, until_beats.get(sg["name"])) - (t - crack)) / 0.25))
            spot = None
            if q.get("scene") in PARTS_LIKE:
                if i not in places and a.get("place"):  # the heart scene places its own labels
                    places[i] = (tuple(a["place"][0]), a["place"][1])
                fixed = next((t.get("label_place") for t in q["types"] if t["name"] == a["label"]), None)
                if i not in places and fixed:  # a type's own spot (Dec 16, fmt-types-112), not place_label's pick
                    places[i] = (tuple(fixed[0]), fixed[1])
                if i not in places:
                    widest = max(labels[a["label"]], labels2.get(a["label"], ""), key=lambda x: ImageDraw.Draw(img).textlength(x, font=LABEL(74)))
                    cover = coverage(work / "frames", int((crack + 0.1) * FPS), int(sg["end"] * FPS))
                    for kk in range(int(sg["start"] * FPS), int(sg["end"] * FPS)):  # the notes' boxes (fmt-types-50)
                        for n in anchors.get(kk, {}).get("notes", []):
                            x, y = n["place"]
                            cover[max(0, int((y - 75) / 8)): int((y + 75) / 8), max(0, int((x - 290) / 8)): int((x + 290) / 8)] = 1.0
                    places[i] = place_label(cover, a["xy"], ImageDraw.Draw(img).textlength(widest, font=LABEL(74)), scale)
                spot = places[i]
            text, age = labels[a["label"]], t - crack - 0.12
            if sg.get("switch") is not None and t - crack >= sg["switch"]:  # the pair's second term
                text, age = labels2[a["label"]], t - crack - sg["switch"]
            callout(img, a["xy"], text, age, fade, scale, clamp=q.get("scene") in PARTS_LIKE, place=spot,
                    leader=not q.get("no_leaders"))
            ty = next((ty for ty in q["types"] if ty["name"] == a["label"]), {})
            fixed_here = ty.get("label_place") and spot == (tuple(ty["label_place"][0]), ty["label_place"][1])
            ibox = step_icon_box(ty) if fixed_here else None
            if ibox:  # the sign's icon after the label, once the name has typed in (Dec 28, fmt-types-181)
                paste_icon(img, ty["icon"], STEP_ICON_PX, ibox[:2], fade * min(1.0, max(0.0, (age - 0.58) / 0.2)), scale)
            for n in a.get("notes", []):  # fmt-types-50: a label for everything else that appears
                note(img, n, scale)
        if q.get("step_header") and sg["kind"] == "type":  # Build it (Dec 21, 2026): the step pill under the title
            from .build import header
            names = [ty["name"] for ty in q["types"]]
            header(img, {"headline": q["step_header"]}, {"n": names.index(sg["name"]) + 1, "of": len(names),
                                                       "label": sg["label"]}, 0, 0.0, scale)
        opener = q.get("ask") and sg["kind"] == "flash" and t < cues[0]["at"] + lines[cues[0]["line"]][1] + 0.4
        if q.get("hook_title") and sg["kind"] in ("flash", "intro") and not opener:  # the title over the hook
            # (fmt-types-14); after Ask the Ace's card, never behind it (fmt-types-160 showed both at once)
            banner(img, q["hook_title"], min(1.0, max(0.0, (hook_end(segs) - t) / 0.3)), scale,
                   q.get("hook_title_scale", 1.0), q.get("hook_title_rows", 3))
        if q.get("hook_icons") and (sg["kind"] == "flash" or sg.get("hook")):  # each sign's icon beside the hand
            hi = hook_icon_at(q, t, hook_end(segs) if q.get("intro_on_hook") else sg["end"])  # (fmt-types-181), on the
            # hook's own shot only (its first render's intro, a different shot, kept the scissors icon on the hand)
            if hi:
                paste_icon(img, hi[0], HOOK_ICON_PX, hi[1][:2], hi[2], scale)
        if q.get("ask") and sg["kind"] == "flash":  # Ask the Ace's title card, until the opener has been said
            ends = cues[0]["at"] + lines[cues[0]["line"]][1] + 0.4
            ace_card(img, q["ask"], min(1.0, max(0.0, (ends - t) / 0.3)), scale)
        if q.get("series_tag") and sg["kind"] in ("flash", "intro"):  # the series' name over the hook (fmt-types-15)
            series_tag(img, q["series_tag"], min(1.0, max(0.0, (hook_end(segs) - t) / 0.3)), scale)
        cue = next((c for c in reversed(cues) if cue_window(c, lines)[0] <= t < cue_window(c, lines)[1]), None)
        if cue:
            grid_y = CHART_CAPTION_Y if q.get("scene") in PARTS_LIKE else 1480
            low = q.get("hook_caption_y") if sg["kind"] == "flash" or sg.get("hook") else None  # (fmt-types-181: the
            # hook's caption lower, on the forearm, off the fist and thumb)
            caption(img, cue["text"], scale, grid_y if sg["kind"] == "grid" else low or q.get("caption_y", CAPTION_Y),
                    bool(q.get("caption_phrases")))
        watermark(img, scale)
        enc.stdin.write(img.tobytes())
        last = img
    for _ in range(int(COVER_TAIL * FPS)):  # the chart (or, "end_on_shot", the last shot) holds for the cover
        enc.stdin.write(last.tobytes())
    enc.stdin.close()
    enc.wait()
    total = frames / FPS + COVER_TAIL

    # sound: the narrator, a snap at every break, a whoosh at every cut, an original track under it all
    buf = np.zeros(int((total + 1) * SR), np.float32)

    def add(x, at, gain=1.0):
        a = int(at * SR)
        buf[a:a + len(x)] += x[: max(0, len(buf) - a)] * gain

    for c in cues:
        v, sr = sf.read(lines[c["line"]][0], dtype="float32")
        if sr != SR:
            v = np.interp(np.arange(0, len(v), sr / SR), np.arange(len(v)), v).astype(np.float32)
        add(v, c["at"])
    hits = {t["name"]: t.get("sound", "thud") for t in q["types"]} | {n: h.get("sound", "none") for n, h in q.get("hook_shows", {}).items()}
    if q.get("flash_hit"):  # an impact on the very first cut (fmt-types-14)
        add(event_sound(q["flash_hit"], 7), 1 / FPS, 0.9)
    for j, at in enumerate(q.get("hook_beats", [])):  # heartbeats under the hook (fmt-types-84 v2)
        add(event_sound("thud", 30 + j), at, 0.55 if j % 2 == 0 else 0.4)
    if q.get("ask"):  # Ask the Ace's signature sound on frame 0
        add(ace_sting(), 0.0, 0.85)
    shows = {t["name"]: story.get(t["name"]) or t.get("show", {}) for t in q["types"]}  # a story's times in seconds
    for sg in segs:
        if sg["kind"] == "flash" and sg.get("single"):  # one shot: its event, then each impact as it lands
            name = sg["types"][0]
            # played as fast as types_scene.py plays it, so each thud lands on its jolt; fmt-types-172's single shot is
            # a hook show of its own ("own"), not a type
            sh = shows[name] if name in shows else q["hook_shows"][name]["show"]
            slow = max([mv["keys"][-1][0] for mv in sh.get("moves", [])] or [0.4])  # not `last`: that's the cover
            slow = max([slow] + [t.get("delay", 0.0) + 0.35 for t in sh.get("tears", [])])
            speed = max(1.0, slow / ((round(sg["end"] * FPS) - 3) / FPS))
            add(event_sound(hits[name], 0), 1 / FPS, 0.5)
            for j, at in enumerate(sh.get("impacts", [])):
                add(event_sound("thud", 20 + j), 1 / FPS + at / speed, 0.6)
            for j, tr in enumerate(x for x in sh.get("tears", []) if x.get("jagged")):  # the bone snapping
                add(snap(60 + j), 1 / FPS + tr.get("delay", 0.0) / speed, 0.9)
            st = story.get(name, {})
            if st.get("sounds") and st.get("flash_window"):  # a story's sounds inside the hook's window (Dec 17)
                w0, w1 = st["flash_window"]
                fast = (w1 - w0) / max(1e-3, (round(sg["end"] * FPS) - round(sg["start"] * FPS)) / FPS)
                for j, (at, kind) in enumerate(st["sounds"]):
                    if w0 <= at <= w1:
                        add(event_sound(kind, 140 + j), sg["start"] + (at - w0) / fast, 0.6)
            continue
        if sg["kind"] == "type":
            for j, at in enumerate(shows[sg["name"]].get("impacts", [])):  # each impact that grows a crack
                add(event_sound("thud", 40 + j), sg["start"] + 0.45 + at, 0.5)
            for j, tr in enumerate(x for x in shows[sg["name"]].get("tears", []) if x.get("jagged")):
                add(snap(80 + j), sg["start"] + 0.45 + tr.get("delay", 0.0), 0.85)
        if sg["kind"] == "flash":
            for j, name in enumerate(sg["types"]):
                at = (sg["cuts"][j] if sg.get("cuts") else sg["start"] + j * (sg["end"] - sg["start"]) / len(sg["types"])) + 1 / FPS
                if q.get("scene") in PARTS_LIKE:
                    add(event_sound(hits[name], j), at, 0.5)
                    continue
                add(snap(j), at, 0.55)
        if sg["kind"] == "type":
            if q.get("scene") in PARTS_LIKE:
                add(event_sound(hits[sg["name"]], zlib.crc32(sg["name"].encode())), sg["start"] + 0.45, 0.75)
            else:
                gain = next((t.get("snap_gain", 0.8) for t in q["types"] if t["name"] == sg["name"]), 0.8)
                add(snap(zlib.crc32(sg["name"].encode())), sg["start"] + sg.get("crack", 0.45), gain)
                for j, h in enumerate(sg.get("hits", [])[:-1]):  # each load before the one that breaks it
                    add(event_sound("thud", 90 + j), sg["start"] + h, 0.7)
            for j, (at, kind) in enumerate(story.get(sg["name"], {}).get("sounds", [])):  # a story's sounds (Dec 17)
                add(event_sound(kind, 120 + j), sg["start"] + 0.45 + at, 0.75)
            # a held last shot ("end_on_shot") doesn't whip out, nor does a story's camera
            if not sg.get("hold") and not story.get(sg["name"], {}).get("cam"):
                add(whoosh(), sg["end"] - (0.12 if sg.get("cut") else WHIP + 0.05), 0.7)  # (a cut: on the cut)
        if sg["kind"] == "intro":
            add(whoosh(0.6), sg["start"], 0.4)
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
    """What the posting job needs (anatomy/series.py), like the other formats' <id>.json."""
    return {"id": q["id"], "format": "types", "title": q["title"], "hook": shown(q["hook"]), "question": q["question"],
            "choices": [], "answer": "", "why": q["why"], "seconds": round(seconds, 2), "music": q["music"],
            "hashtags": q["hashtags"][:5], "sources": q["sources"], "credit": q["credit"], "send": q["send"],
            **{k: q[k] for k in ("caption_first", "caption_second", "caption_extra", "caption_follow", "youtube_title", "first_comment", "hold",
                                 "experiment", "goal", "series_name", "trial_reel", "trial", "trial_of") if q.get(k)},
            **({"sports": q["sports"]} if "sports" in q else {})}  # "hold": waits for Yashas's OK (series.next_video)


def release(folder: Path, ids: list[str], scale: float = 1.0) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    from . import healing  # Healing Clock videos (banks/healing/) post as Types, so the studio queue renders them here
    clock = [i for i in ids if i in {q["id"] for q in healing.items()}]
    if clock:
        healing.release(folder, clock, scale)
        ids = [i for i in ids if i not in clock]
        if not ids:
            return
    from . import build as build_it  # Build it videos (banks/build/) post as Types too (not "build": that's this
    built = [i for i in ids if i in {q["id"] for q in build_it.items()}]  # module's render function)
    if built:
        build_it.release(folder, built, scale)
        ids = [i for i in ids if i not in built]
        if not ids:
            return
    for q in items():
        if ids and q["id"] not in ids:
            continue
        q = {**q, "music": q.get("music") or music.pick(zlib.crc32(q["id"].encode()), styles=CONFIG.get("music_styles"))}
        t = time.time()
        seconds = build(q, folder / f"{q['id']}.mp4", scale=scale, samples=32 if scale == 1.0 else 12)
        (folder / f"{q['id']}.json").write_text(json.dumps(info(q, seconds), indent=1, ensure_ascii=False) + "\n")
        print(f"{q['id']}: {seconds:.1f} s video, {q['music']}, rendered in {time.time() - t:.0f} s", flush=True)


def stills(q: dict, folder: Path, scale: float = 0.5) -> Path:
    """A quick look before a full render (minutes, not an hour): every line counted as 2.2 s, Blender renders only a
    few frames (the hook, and each type just after its event, mid-shot and before its whip out) at half size, drawn
    over the studio with the hook title and a dot at the label's pin, in one contact sheet <id>-stills.jpg."""
    lines = [(Path("x"), 2.2)] * len(q["script"])
    segs, cues, length = plan(q, lines)
    W, H = int(1080 * scale), int(1920 * scale)
    picks = {0: "hook 0.0 s", 10: "hook 0.3 s", 30: "hook 1.0 s"}
    story = {t["name"] for t in q["types"] if any(k in t["show"] for k in STORY_KEYS)}
    for sg in segs:
        if sg["kind"] == "type" and sg["name"] in story:  # a one-shot story: a frame every 2.5 s of its long shot
            for dt in [0.6 + 2.5 * i for i in range(int((sg["end"] - sg["start"] - 1.0) / 2.5) + 1)]:
                picks[int((sg["start"] + dt) * FPS)] = f"{sg['name']} +{dt:.1f} s"
        elif sg["kind"] == "type":
            for dt in (0.6, 1.6, sg["end"] - sg["start"] - 0.4) if "crack" not in sg else \
                    (sg["cause"] + 0.5, sg["crack"] - 0.1, sg["crack"] + 0.5, sg["end"] - sg["start"] - 0.4):
                picks[int((sg["start"] + dt) * FPS)] = f"{sg['name']} +{dt:.1f} s"
    work = Path(tempfile.mkdtemp(prefix="stills-"))
    script, spec = scene_for(q, segs, int(round(length * FPS)), work / "frames", W, H, 8, cues, lines)
    spec["only"] = sorted(picks)
    r = subprocess.run([blender(), "-b", "--factory-startup", "-t", os.environ.get("BLENDER_THREADS", "4"),
                        "--python", str(script), "--", json.dumps(spec)], capture_output=True, text=True)
    if r.returncode or not (work / "frames" / "anchors.json").exists():
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit("Blender failed")
    anchors = {int(k): v for k, v in json.loads((work / "frames" / "anchors.json").read_text()).items()}
    tiles = []
    for k, what in sorted(picks.items()):
        img = studio(W, H, True, backdrop=q.get("backdrop"))
        layer = Image.open(work / "frames" / f"{k:05d}.png").convert("RGBA")
        img.paste(layer, mask=layer)
        if k < 60 and q.get("hook_title"):
            banner(img, q["hook_title"], 1.0, scale, q.get("hook_title_scale", 1.0), q.get("hook_title_rows", 3))
        d = ImageDraw.Draw(img)
        for ar in anchors.get(k, {}).get("arrows", []):
            force_arrow(img, ar, scale)
        if anchors.get(k, {}).get("xy"):
            x, y = anchors[k]["xy"]
            d.ellipse([x - 8, y - 8, x + 8, y + 8], outline=YELLOW, width=3)
        cue = next((c for c in reversed(cues) if c["at"] - 0.05 <= k / FPS < c["at"] + 2.2 + 0.35), None)
        if cue and k >= 60:  # the caption as it will sit (the stills' timing: 2.2 s a line)
            caption(img, cue["text"], scale)
        d.text((10, H - 40), what, font=BOLD(26), fill=(255, 255, 0))
        tiles.append(img.resize((W // 2, H // 2)))
    thumbs = sorted((work / "frames").glob("thumb_*.png"))
    cols = 6
    rows = -(-len(tiles) // cols)
    sheet = Image.new("RGB", (cols * W // 2, rows * H // 2 + (H // 3 if thumbs else 0)), (20, 20, 20))
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % cols) * W // 2, (i // cols) * H // 2))
    for i, p in enumerate(thumbs):  # the closing chart's pictures, along the bottom
        th = crop(Image.open(p).convert("RGBA"))
        th.thumbnail((W // 2, H // 3))
        sheet.paste(th, (i * W // 2, rows * H // 2), th)
    folder.mkdir(parents=True, exist_ok=True)
    out = folder / f"{q['id']}-stills.jpg"
    sheet.save(out, quality=85)
    shutil.rmtree(work, ignore_errors=True)
    return out


def clearance(q: dict, scale: float = 0.5, clear: bool | None = None) -> dict:
    """The subject's top and bottom on screen, frame by frame, without rendering (render/types_scene.py "measure"), on
    the stills' timeline (2.2 s a line). clear: None as the item says, False as it would render without the fix.
    Returns {"limit": px, "frames": {k: {"before", "after", "fit"}}} in 1080 x 1920 pixels."""
    lines = [(Path("x"), 2.2)] * len(q["script"])
    segs, cues, length = plan(q, lines)
    work = Path(tempfile.mkdtemp(prefix="clear-"))
    W, H = int(1080 * scale), int(1920 * scale)
    script, spec = scene_for({**q, "caption_clear": q.get("caption_clear") if clear is None else clear},
                             [s for s in segs if s["kind"] != "grid"], int(round(length * FPS)), work / "frames", W, H, 4,
                             cues, lines)
    spec["measure"] = True
    r = subprocess.run([blender(), "-b", "--factory-startup", "-t", os.environ.get("BLENDER_THREADS", "4"),
                        "--python", str(script), "--", json.dumps(spec)], capture_output=True, text=True)
    if not (work / "frames" / "bounds.json").exists():
        print(r.stdout[-3000:], r.stderr[-3000:])
        raise SystemExit("Blender failed")
    b = json.loads((work / "frames" / "bounds.json").read_text())
    shutil.rmtree(work, ignore_errors=True)
    k = 1920 / b["height"]
    scaled = lambda v: [round(x * k, 1) for x in v] if isinstance(v, list) else v  # noqa: E731
    return {"limit": caption_top(q) - CLEAR_GAP,
            "frames": {int(f): {n: (scaled(v) if n in ("before", "after", "pin") else v) for n, v in x.items()}
                       for f, x in b["frames"].items()}}


CLEAR_RECORD = ROOT / "tests" / "fixtures" / "caption_clear.json"  # what `clearance ID record` measured, per item


def clear_key(q: dict) -> str:
    """What a clearance measurement depends on: the item's shots, its lines (the timeline), the limit and the scene's
    "clear" code. A change to any of them needs a new measurement (tests/test_types.py checks)."""
    scene = ROOT / "render" / ("heart_path_scene.py" if q.get("scene") == "heart" else "types_scene.py")
    text = scene.read_text()
    if not any(t["show"].get("clear_pieces") for t in q["types"]):  # (Dec 31, fmt-types-155's opt-in sub-block)
        text = re.sub(r" *# --- clear pieces .*?# --- end clear pieces\n\n", "", text, flags=re.S)
    block = re.search(r"# --- clear .*?# --- end clear\n", text, re.S) if q.get("scene") != "heart" else \
        re.search(r"    # --- clear \(opt-in.*?    # --- every frame\n", text, re.S)
    body = {"shows": [t["show"] for t in q["types"]], "script": q["script"], "clear": clear_spec(q),
            "flash": q.get("flash"), "scene": q.get("scene"), "gaps": [q.get("line_gap"), q.get("type_tail")]}
    if q.get("end_on_shot"):  # the last shot runs on through the outro (only items with the key; the rest keep their keys)
        body["end_on_shot"] = True
    return hashlib.sha256((json.dumps(body, sort_keys=True) + (block.group(0) if block else "")).encode()).hexdigest()[:16]


def overlap(c: dict, key: str = "after") -> list[tuple[int, float]]:
    """The frames whose subject reaches below the limit, with how far below (px)."""
    return [(f, x[key][1] - c["limit"]) for f, x in sorted(c["frames"].items())
            if x.get(key) and x[key][1] > c["limit"] + 0.5]


WHISPER = Path.home() / "ysq" / "models" / "ggml-small.bin"


def heard(wav: Path) -> str:
    """What whisper.cpp hears in a line (16 kHz copy first)."""
    x, sr = sf.read(wav, dtype="float32")
    x16 = np.interp(np.arange(0, len(x), sr / 16000), np.arange(len(x)), x).astype(np.float32)
    w16 = wav.with_name(wav.stem + "-16k.wav")
    sf.write(w16, x16, 16000)
    subprocess.run(["whisper-cli", "-m", str(WHISPER), "-f", str(w16), "-otxt", "-of", str(w16.with_suffix("")),
                    "-l", "en", "-np"], check=True, capture_output=True)
    return w16.with_suffix(".txt").read_text().strip()


def word_check(q: dict) -> list[tuple[str, str]]:
    """Voice every line and list the ones whisper hears differently (words only, ignoring case and punctuation)."""
    work = Path(tempfile.mkdtemp(prefix="say-"))
    same = {"1": "one", "2": "two", "3": "three", "4": "four", "5": "five", "6": "six", "7": "seven", "8": "eight",
            "9": "nine", "10": "ten", "11": "eleven", "12": "twelve", "13": "thirteen", "20": "twenty", "50": "fifty",  # fmt-types-105: "fifty years" is written "50"
            "tendonitis": "tendinitis",
            "humorous": "humerus", "sessamoid": "sesamoid", "osgoode": "osgood",  # exact homophones: whisper writes the common word
            "palmer": "palmar", "planter": "plantar", "parasagital": "parasagittal", "vs": "versus",
            "semitendinosis": "semitendinosus", "semimembranosis": "semimembranosus",
            "milk": "milc", "maleoli": "malleoli", "bancart": "bankart", "aduction": "adduction",
            "spondylolisis": "spondylolysis", "disk": "disc", "disks": "discs",  # disc's (fmt-types-110) is heard "disk's"
            "supraspinus": "supraspinous", "infraspinus": "infraspinous", "spinus": "spinous",
            "whole": "hole", "illium": "ilium", "ileum": "ilium", "eye": "i", "synthesis": "symphysis",
            "optirator": "obturator", "upturator": "obturator", "4amen": "foramen", "halex": "hallux",
            "chords": "cords", "mitre": "miter",
            "vernicke": "wernicke", "vernickes": "wernickes", "verneke": "wernicke", "vernekes": "wernickes",
            "verniky": "wernicke", "vernikys": "wernickes",  # fmt-types-93: Wernicke is said VER-nih-kee, whisper writes Vernicke
            "site": "sight", "vegas": "vagus", "ponds": "pons", "vestibulococlear": "vestibulocochlear", "o": "oh",
            "nemanic": "mnemonic", "medallion": "medulla", "pneumonic": "mnemonic",
            "oxipital": "occipital", "tale": "tail",
            "taylors": "tailors", "bunyan": "bunion",
            "brake": "break", "brakes": "breaks",  # fmt-types-117: break/brake are exact homophones (whisper wrote "the brake wind around")
            "segon": "segond", "maisonerve": "maisonneuve",  # fmt-types-136: Segond's d is silent (seɪɡˈɔːn), and whisper spells the rare surname Maisonneuve (said may-zon-NERV) as it sounds
            "soul": "sole", "plain": "plane", "conduloid": "condyloid", "condeloid": "condyloid",
            "sack": "sac", "erector": "arrector", "pilli": "pili",
            "sacs": "sachs", "sacks": "sachs",  # fmt-types-186: Hill-Sachs (said "hill sacks", right), spelled as it sounds
            "borboregmae": "borborygmi",  # fmt-types-151: borborygmi (bˌɔːɹbəɹˈɪɡmaɪ, said right) is written "Borboregmae"
            "iliosoas": "iliopsoas", "carpie": "carpi", "ulneris": "ulnaris", "terrys": "teres",  # fmt-types-162 and 163: iliopsoas (silent p), carpi (KAR-pie), ulnaris (ul-NAIR-iss) and teres (TEH-reez), said right, spelled as they sound
            "halusis": "hallucis", "anconius": "anconeus", "dorsiflection": "dorsiflexion",  # fmt-types-166: said right, spelled as they sound
            "policies": "pollicis", "policis": "pollicis", "polisys": "pollicis", "pollices": "pollicis", "opponents": "opponens", "scapuli": "scapulae", "enterior": "anterior", "pteragoid": "pterygoid", "pterigoid": "pterygoid", "enteroscii": "interossei", "lumbricles": "lumbricals",  # fmt-types-173 to 176: pollicis (PAH-lih-sis), opponens (oh-POH-nenz), scapulae (SKAP-yoo-lee) and anterior, said right, are spelled as they sound or heard as common words
            "sartorias": "sartorius", "ancerine": "anserine",  # fmt-diagnose-45: sartorius (-iəs) and anserine (AN-ser-), said right, spelled as they sound
            "supercondyler": "supracondylar", "supracondyler": "supracondylar", "galliazzi": "galeazzi", "galeotsi": "galeazzi", "galeatsi": "galeazzi", "montegia": "monteggia", "montedgia": "monteggia", "gagliazzi": "galeazzi", "olekronon": "olecranon",  # fmt-types-180: the fracture eponyms Galeazzi (gal-ee-AT-see) and Monteggia (mon-TEJ-uh) and supracondylar (soo-pruh-), said right, spelled as they sound
            "okay": "ok",  # fmt-types-181: the OK sign, written "OK" and heard "okay"
            "haymate": "hamate",  # fmt-types-179: hamate is said HAY-mate (hˈeɪmeɪt), and whisper spells it as it sounds
            "seavers": "severs",  # fmt-diagnose-42: Sever's is said SEE-vurz (sˈivɚz, KidsHealth), and whisper spells it like the name Seaver
            "for": "four", "to": "two"}  # fmt-types-147/148: "[4/6](fˈɔːɹ), saddle" is heard "for saddle", "[2/6](tˈuː), extension" "to extension" (same sounds, both sides mapped); fmt-types-144: sac/sack are homophones; 146: arrector is said right, written "erector"  # fmt-types-114: sole/soul, plane/plain are homophones; condyloid (said right) heard "conduloid"  # fmt-types-112: Tailor/Taylor and bunion/Bunyan are homophones  # fmt-types-108: tail and tale are homophones  # fmt-types-102: occipital (said right, "ox-") is written "oxipital"  # (fmt-types-85: cords/chords and miter/mitre are exact homophones; fmt-types-90: halex/hallux; fmt-types-91: cranial nerves, vagus is said right)
    # (fmt-diagnose-26; the surname Osgood, fmt-diagnose-31; palmar, plantar and parasagittal, fmt-types-60 and 61;
    # whisper writes "versus" as "vs.", fmt-types-74; it spells the hamstrings' -osus as the commoner -osis whatever
    # the vowel Kokoro is given (-səs, -sʌs, -sʊs, -sɐs all came back "tendinosis"), fmt-types-73)
    # the tarsal mnemonic "Tiger Cubs Need MILC" is said "milk" by design, fmt-types-76
    # whisper spells malleoli (məlˈiːoʊlaɪ, said right) with one l, fmt-types-79
    # and the surname Bankart (said right) as "Bancart", fmt-types-80
    # spondylolysis (said right) as "spondylolisis", and disc as "disk" (the same word), fmt-types-81
    # the fossae's -spinous (said right; -ous and -us sound the same) as "-spinus", fmt-types-82
    # ileum and ilium are said the same (hole/whole too), fmt-types-88
    # "#2" on screen is voiced "number two" (its [#2](nˈʌmbɚ tˈuː) mark), so that's what whisper should hear
    joined = {"green stick": "greenstick", "plantar flexion": "plantarflexion",  # one-word terms whisper writes as two
              "goose bumps": "goosebumps", "goose bump": "goosebump",  # fmt-types-146
              "snuff box": "snuffbox", "hyper extension": "hyperextension", "mid sagittal": "midsagittal",
              "mid-sagittal": "midsagittal", "semi-membranosus": "semimembranosus",
              "semi membranosus": "semimembranosus", "semi-tendinosus": "semitendinosus",
              "semi tendinosus": "semitendinosus", "semi-tendinosis": "semitendinosus",
              "semi tendinosis": "semitendinosus", "semi-membranosis": "semimembranosus",
              "semi membranosis": "semimembranosus",
              "warm ups": "warmups", "warm-ups": "warmups",  # fmt-types-183: one word or two, said the same
              "knee cap": "kneecap", "knee-cap": "kneecap", "take downs": "takedowns", "take-downs": "takedowns",
              "collar bone": "collarbone", "pro traction": "protraction", "for raymond": "foramen", "for rayman": "foramen",
              "carp eye": "carpi",  # fmt-types-163
              "erect or spiny": "erector spinae", "erector spiny": "erector spinae",  # fmt-types-167: SPY-nee, said right
              "pro nation": "pronation", "brain stem": "brainstem", "forego": "four go",
              "semi lunar": "semilunar", "semi alunar": "semilunar", "semi-lunar": "semilunar", "semi-alunar": "semilunar",
              "cordy tendini": "chordae tendineae", "cordy tendineae": "chordae tendineae",
              "m c l": "mcl", "l c l": "lcl",  # fmt-types-90: spelled-out ligaments, heard as one word
              "a v": "av", "exam trap": "examtrap", "eye trick": "itrick",
              "lr6": "l r six", "so4": "s o four", "be as both": "b is both",  # fmt-types-92: run-together and digit spellings
              "post central": "postcentral", "post-central": "postcentral", "pre central": "precentral",
              "pre-central": "precentral", "vernicci": "wernicke",
              "atlanto axial": "atlantoaxial",
              "door deflection": "dorsiflexion", "dorsey flexion": "dorsiflexion",  # fmt-types-114: dorsiflexion (said right) heard split
              "o-lekronon": "olecranon", "o lekronon": "olecranon",  # fmt-types-180: olecranon (oh-LEK-ruh-non), said right, written with a hyphen
              "bank art": "bankart",  # fmt-types-186: Bankart (BANK-art), said right, heard as two words
              "maze a nerve": "maisonneuve", "say gone": "segond", "peel on": "pilon",  # fmt-types-136: the eponyms Maisonneuve (may-zon-NERV), Segond (seh-GON, silent d) and pilon (PEE-lon), said right, heard as plain words
              "planter flexion": "plantarflexion", "plant reflection": "plantarflexion"}  # fmt-types-102: atlantoaxial heard split  # (fmt-types-93: pre/postcentral heard split; fmt-types-52, 57; fmt-diagnose-28; fmt-types-59, 61, 73, 77, 82, 86, 87, 88: whisper splits protraction, pronation and foramen; fmt-types-85: semilunar, and chordae tendineae heard "Cordy tendini")
    norm = lambda t: [same.get(w, w) for w in re.sub(r"[^a-z0-9 ]", "", re.sub(r"[\s-]+", " ", re.sub(r"#(\d+)", r"number \1", t.lower()))).split()]  # noqa: E731,E501
    _norm = norm
    norm = lambda t: _norm(re.sub("|".join(rf"\b{k}\b" for k in joined), lambda m: joined[m.group(0).lower()], t, flags=re.I))  # noqa: E731
    bad = []
    for line, (wav, sec) in zip(q["script"], speak(q["script"], work, speed=line_speeds(q))):
        got = heard(wav)
        # a countdown number voiced bare ("[#5](fˈaɪv)": "Five, choking") is heard as the number alone
        bare = re.sub(r"\[#(\d+)\]\((\S+?)\)", lambda m: m.group(1) if NUMBER_PH.get(int(m.group(1))) == m.group(2) else m.group(0), line)
        # and a list count shown as "1/5" but voiced as the number ("[1/5](wˈʌn)", fmt-types-109 and 110) as that number
        bare = re.sub(r"\[(\d+)/\d+\]\((\S+?)\)", lambda m: m.group(1) if NUMBER_PH.get(int(m.group(1))) == m.group(2) else m.group(0), bare)
        ok = norm(shown(bare)) == norm(got)
        print(f"{'ok ' if ok else 'XX '} {sec:4.1f}s  {shown(line)}\n          heard: {got}", flush=True)
        if not ok:
            bad.append((shown(line), got))
    return bad


if __name__ == "__main__":
    if sys.argv[1:2] == ["say"] and len(sys.argv) == 3:
        word_check(next(q for q in items() if q["id"] == sys.argv[2]))
    elif sys.argv[1:2] == ["release"] and len(sys.argv) >= 3:
        release(Path(sys.argv[2]).expanduser(), sys.argv[3:])
    elif sys.argv[1:2] == ["stills"] and len(sys.argv) == 4:
        print(stills(next(q for q in items() if q["id"] == sys.argv[2]), Path(sys.argv[3]).expanduser()))
    elif sys.argv[1:2] == ["clearance"] and len(sys.argv) >= 3:  # clearance ID [off]: how far the subject reaches down
        c = clearance(next(q for q in items() if q["id"] == sys.argv[2]), clear=False if sys.argv[3:4] == ["off"] else None)
        key = "before" if sys.argv[3:4] == ["off"] or not any(x.get("after") for x in c["frames"].values()) else "after"
        bad = overlap(c, key)
        worst = max([x[key][1] for x in c["frames"].values() if x.get(key)] or [0])
        print(json.dumps({"id": sys.argv[2], "limit": c["limit"], "lowest": worst, "frames": len(c["frames"]),
                          "overlapping": len(bad), "worst_px_below": max([d for _, d in bad] or [0]),
                          "pins": [x["pin"] for x in c["frames"].values() if x.get("pin")][:6]}))
        if sys.argv[3:4] == ["record"]:  # keep the measurement for the tests (tests/fixtures/caption_clear.json)
            q = next(x for x in items() if x["id"] == sys.argv[2])
            rec = json.loads(CLEAR_RECORD.read_text()) if CLEAR_RECORD.exists() else {}
            rec[q["id"]] = {"key": clear_key(q), "limit": c["limit"], "lowest": worst, "frames": len(c["frames"]),
                            "overlapping": len(bad)}
            CLEAR_RECORD.write_text(json.dumps(rec, indent=1, sort_keys=True) + "\n")
    elif sys.argv[1:2] == ["preview"] and len(sys.argv) == 4:
        release(Path(sys.argv[3]).expanduser(), [sys.argv[2]], scale=0.5)
    else:
        raise SystemExit(__doc__)
