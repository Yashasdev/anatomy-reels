"""Series of finished videos posted in quiz slots: Anatomy Deep Dives and the rotating short formats.

Each video is made and checked ahead of time (Remotion or Blender on the Mac, Kokoro voice, original music) and
published on one of this repo's GitHub releases with an index.json listing the videos in posting order and what
the caption needs. A series in config.json names its release and the daily slots it takes from a date:

  "deepdive": {"release": "deepdives", "slots": ["18:00"], "from": "2026-11-07", "order": [...]}
  "formats":  {"release": "formats", "slots": ["12:30", "16:00"], "from": "...",
               "cycle": ["missing", "zoom", "diagnose", "myth", "rank", "types"]}

A slot of a series posts its next unposted video; with a "cycle", the day's slots take the next formats in turn
(two slots a day over six formats: every format twice in six days, never twice on one day), and if that format
has nothing ready the next one in the cycle steps in, then any format in "backup" (finished videos of a format we no
longer make). With nothing ready at all, the slot posts a quiz.

    python -m anatomy.series publish SERIES DIR     # upload DIR/<id>.mp4 + .json, rebuild index.json (on the Mac)
"""

from __future__ import annotations

import fnmatch
import json
import re
import subprocess
import sys
import urllib.request
from datetime import date, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text())
REPO = "Yashasdev/anatomy-reels"
SERIES = ("deepdive", "formats")
FOLLOW = {"deepdive": "Follow for a new deep dive every day.", "formats": "Follow for a new anatomy challenge every day."}
_INDEX: dict[str, list[dict]] = {}


def settings(name: str) -> dict:
    return CONFIG.get(name, {})


def release(name: str) -> str:
    return settings(name).get("release", "deepdives" if name == "deepdive" else name)


def source(name: str) -> str:
    return f"https://github.com/{REPO}/releases/download/{release(name)}"


def fetch(url: str, timeout: int = 60) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": "anatomy-reels"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read()


def index(name: str) -> list[dict]:
    """A series' published videos, in posting order (fetched once per run; none if it can't be reached)."""
    if name not in _INDEX:
        try:
            _INDEX[name] = json.loads(fetch(f"{source(name)}/index.json"))
        except Exception as e:
            print(f"::warning::Couldn't read the {name} index ({e}); its slots post quizzes this run.", file=sys.stderr)
            _INDEX[name] = []
    return _INDEX[name]


def series_for(at: datetime) -> str | None:
    """Which series owns this slot, if any."""
    for name in SERIES:
        s = settings(name)
        if s and at.date().isoformat() >= s["from"] and f"{at:%H:%M}" in s["slots"]:
            alt = s.get("every_other_day_from")  # Dec 7, 2026 (Yashas): deep dives every other day from Dec 8; the
            if alt and at.date().isoformat() >= alt and (at.date() - date.fromisoformat(alt)).days % 2:  # other day
                continue  # the slot is a quiz, which the Mac's queue replaces with a study video or Diagnose
            return name
    return None


def wanted_format(name: str, at: datetime) -> str | None:
    """The format this slot should carry today (series with a "cycle"), or None for a plain series."""
    s = settings(name)
    if not s.get("cycle"):
        return None
    day = (at.date() - date.fromisoformat(s["from"])).days
    slots = sorted(s["slots"])
    hm = f"{at:%H:%M}"  # a slot borrowed from another series (an empty deep-dive slot, Dec 17, 2026) counts as the last
    k = day * len(slots) + (slots.index(hm) if hm in slots else len(slots) - 1)
    return s["cycle"][k % len(s["cycle"])]


def family(video_id: str) -> str | None:
    """A deep dive id's family prefix: dd-onetake-rbc -> onetake."""
    rest = video_id[3:] if video_id.startswith("dd-") else video_id
    return rest.split("-")[0] or None


SERIES_MAP = ROOT / "series.json"
_MAP: dict | None = None


def series_map() -> dict[str, str]:
    """series.json "series": deep dive id (or a pattern like dd-onetake-*) -> series name, kept in the repo so no
    release asset has to be edited."""
    global _MAP
    if _MAP is None:
        try:
            _MAP = json.loads(SERIES_MAP.read_text()).get("series", {}) if SERIES_MAP.exists() else {}
        except Exception as e:
            print(f"::warning::Couldn't read series.json ({e}); deep dive series come from their ids.", file=sys.stderr)
            _MAP = {}
    return _MAP


def named_series(v: dict) -> str | None:
    """A deep dive's series when one is set: series.json (exact id first, then patterns), else its json's
    "series_name"."""
    m = series_map()
    if v["id"] in m:
        return m[v["id"]]
    pattern = next((k for k in m if "*" in k and fnmatch.fnmatchcase(v["id"], k)), None)
    return m[pattern] if pattern else v.get("series_name")


def series_name(name: str, video: dict | str, videos: list[dict] | None = None) -> str | None:
    """Which run of videos one belongs to, for the hit check (anatomy/hits.py). Formats: the format (types,
    missing...). Deep dives: series.json or the video's own "series_name" (named_series), else the id's family
    (dd-heart-electric -> heart) when two or more videos in the index share it, else the id itself (a one-off)."""
    videos = index(name) if videos is None else videos
    vid = video if isinstance(video, str) else video["id"]
    v = video if isinstance(video, dict) else next((x for x in videos if x["id"] == vid), {"id": vid})
    if name == "formats":  # a run within a format (Healing Clock: "series_name": "healing"), else the format
        return v.get("series_name") or v.get("format")
    if named := named_series(v):
        return named
    fam = family(vid)
    kin = [x for x in videos if (named_series(x) or family(x["id"])) == fam]
    return fam if fam and len({x["id"] for x in kin} | {vid}) >= 2 else vid


def next_video(name: str, at: datetime, used: list[str], today: tuple[str, ...] = (),
               hot: tuple[str, ...] = ()) -> dict | None:
    """The slot's next video. `today`: formats already planned that day, skipped so a day never repeats one
    (unless nothing else is ready). `hot`: series with a recent hit (anatomy/hits.py), best first; the first one
    with a video in stock goes before the usual pick (formats: the caller passes only formats not used that day)."""
    videos = index(name)
    # "hold": waiting for Yashas's OK; "trial": an Instagram trial reel, posted by hand, never in a normal slot
    videos = [v for v in videos if not is_trial(v) and v["id"] not in never_post()]
    fresh = [v for v in videos if v["id"] not in used and not v.get("hold")]
    cycle_now = settings(name).get("cycle")
    for s in hot:
        mine = [v for v in videos if series_name(name, v, videos) == s]
        if name == "formats" and cycle_now and not any(v.get("format") in cycle_now for v in mine) and s not in cycle_now:
            continue  # a dropped format stays dropped even when its old posts were a hit (Nov 24, 2026)
        # a sequel held until its series hits ("release_on_hit") is free to post while that series is hot
        pick = next((v for v in videos if v["id"] not in used and series_name(name, v, videos) == s
                     and (not v.get("hold") or v.get("release_on_hit") == s)), None)
        if pick:
            return {**pick, "hot": s}
    want = wanted_format(name, at)
    if want is None:
        return fresh[0] if fresh else None
    cycle = settings(name)["cycle"]
    order = [cycle[(cycle.index(want) + k) % len(cycle)] for k in range(len(cycle))]
    order = [f for f in order if f not in today] + [f for f in order if f in today]
    order += [f for f in settings(name).get("backup", []) if f not in order]
    for fmt in order:  # the wanted format, else the next one in the cycle that has a video ready
        pick = next((v for v in fresh if v.get("format") == fmt), None)
        if pick:
            return pick
    return None


def never_post() -> set[str]:
    """config.json "never_post": rejected videos (Dec 24, 2026: the first CPR video, fmt-types-169). No route posts
    them: not the plan, a pin, an approval or a promote by hand."""
    return set(CONFIG.get("never_post", {}).get("ids", []))


def is_trial(v: dict) -> bool:
    """A trial-reel variant of a hit (Dec 17, 2026): posted by hand as an Instagram trial reel, so it never takes a
    normal slot, never counts as its format's stock and never drives the hit / sequel logic."""
    return bool(v.get("trial") or v.get("trial_reel") or v.get("trial_of"))


def left(name: str, used: list[str]) -> dict[str, int]:
    """Videos not posted yet, per format (or under the series' name)."""
    out: dict[str, int] = {}
    for v in index(name):
        if v["id"] not in used and not is_trial(v):
            key = v.get("format", name)
            out[key] = out.get(key, 0) + 1
    return out


def answer_text(q: dict) -> str:
    letters = [a.strip() for a in q["answer"].split(",")]
    if len(letters) > 1:  # a ranking: "C, A, D, B" -> "C, A, D, B (Liver, Brain, Lungs, Heart)"
        return f"{q['answer']} ({', '.join(q['choices']['ABCD'.index(x)] for x in letters)})"
    return f"{q['answer']}) {q['choices']['ABCD'.index(letters[0])]}"


def spoken(text: str) -> str:
    """Drops the narrator's pronunciation marks ("[tears](tˈɛɹz)" -> "tears"), which belong to the voice, not captions."""
    return re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)


def caption(q: dict) -> str:
    """Hook, the question with its choices, then the answer far below so people comment first. A number written
    "#3" ("Never Mix Them Up Again #3", "#1 might surprise you") is counted as a hashtag by Buffer's composer and
    Instagram's 5-hashtag limit, on top of the 5 real tags, so it becomes "No. 3" (Dec 17, 2026)."""
    return re.sub(r"#(\d+)\b", r"No. \1", spoken(_caption(q)))


def _caption(q: dict) -> str:
    if q.get("caption_text"):  # a one-off format whose caption Yashas set line by line (dd-words-vessels, Dec 23, 2026)
        return q["caption_text"].strip()
    if q.get("format") == "types" or not q.get("choices"):  # a breakdown (types.py, cinematic.py): no choices, the
        tags = (q.get("hashtags") or CONFIG["hashtags"])[:5]   # comment prompt is the question
        follow = FOLLOW["formats"] if q.get("format") == "types" else FOLLOW.get(q.get("series", "deepdive"), FOLLOW["deepdive"])
        follow = q.get("caption_follow") or follow  # an item's own last line (fmt-types-172's profile line), opt-in
        extra = q.get("caption_extra") if not q.get("trial") else ""  # a trial reel goes to non-followers: no series line
        return (f"{q.get('caption_first') or q['hook']}\n" + (f"{q['caption_second']}\n" if q.get("caption_second") else "") +
                f"\n{q['question']} Comment below 👇\n" + (f"{q['send']}\n" if q.get("send") else "") +
                (f"{extra}\n" if extra else "") +
                f"{follow}\n\n" + " ".join(tags) + "\n\n.\n.\n.\n"
                + q["why"] + "\nFor learning only, not medical advice.\n" + f"{q.get('credit') or CONFIG['credit']}.")
    choices = "\n".join(f"{'ABCD'[k]}) {c}" for k, c in enumerate(q["choices"]))
    tags = (q.get("hashtags") or CONFIG["hashtags"])[:5]  # Instagram allows 5
    medical = "Educational, not medical advice." if q.get("format") == "diagnose" else "For learning only, not medical advice."
    credit = f"\n{CONFIG['credit']}." if q.get("format") in ("missing", "zoom") else \
        f"\n{q['credit']}." if q.get("credit") else ""  # the studio Diagnose videos (anatomy/diagnose.py) show 3D models
    hook = "" if q["hook"].strip().rstrip(".?!") == q["question"].strip().rstrip(".?!") else f"{q['hook']}\n\n"
    return (hook + f"{q['question']}\n{choices}\n"
            "Comment your answer 👇 (answer at the bottom)\n"
            + (f"{q['send']}\n" if q.get("send") else "") +
            (f"{q['caption_extra']}\n" if q.get("caption_extra") and not q.get("trial") else "") +
            f"{FOLLOW.get(q.get('series', 'deepdive'), FOLLOW['deepdive'])}\n\n"
            + " ".join(tags) + "\n\n.\n.\n.\n"
            f"✅ Answer: {answer_text(q)}\n"
            + re.sub(r"^[A-D][:,.)]\s*", "", q["why"]) + "\n"
            + medical + credit + (f"\n{q['credit_voice']}" if q.get("credit_voice") else ""))


def youtube_title(q: dict) -> str:
    if q.get("youtube_title"):  # set by the item when title + question would be cut off (fmt-types-15)
        return f"{q['youtube_title'][:91]} #shorts"
    title = q["title"].rstrip("?!:. ")
    head = q["question"] if title.lower() in q["question"].lower() else f"{title}: {q['question']}"
    if len(head) > 91:  # YouTube allows 100: the title alone reads better than a question cut off mid-word
        head = title
    return f"{head if len(head) <= 91 else head[:91].rsplit(' ', 1)[0]} #shorts"


def download(q: dict, out: Path) -> float:
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_bytes(fetch(f"{source(q.get('series', 'deepdive'))}/{q['id']}.mp4", timeout=300))
    return float(q["seconds"])


def publish_dir(name: str, folder: Path) -> None:
    """Upload every <id>.mp4 with its <id>.json in folder, then rebuild the series' index.json."""
    rel = release(name)
    if subprocess.run(["gh", "release", "view", rel, "-R", REPO], capture_output=True).returncode:
        subprocess.run(["gh", "release", "create", rel, "-R", REPO, "--title", f"Anatomy Ace: {name}",
                        "--notes", "Finished videos. index.json lists them in posting order."], check=True)
    infos = {p.stem: json.loads(p.read_text()) for p in sorted(folder.glob("*.json")) if p.name != "index.json"}
    for vid in infos:
        subprocess.run(["gh", "release", "upload", rel, "-R", REPO, "--clobber",
                        str(folder / f"{vid}.mp4"), str(folder / f"{vid}.json")], check=True)
    # Read the current index through gh (GitHub's API), never the public download URL: that one is cached for a few
    # minutes, so two publishes in a row rebuilt from a stale list and dropped videos (Dec 3, 2026).
    r = subprocess.run(["gh", "release", "download", rel, "-R", REPO, "-p", "index.json", "-O", "-"], capture_output=True, text=True)
    if r.returncode and "no assets match" not in (r.stderr or "").lower():
        raise SystemExit(f"Couldn't read the {name} index (gh: {(r.stderr or '').strip()[:200]}); "
                         "index.json not rebuilt, or it would drop every other video.")
    old = {v["id"]: v for v in json.loads(r.stdout)} if r.returncode == 0 else {}
    merged = {**old, **infos}
    order = settings(name).get("order", [])
    listing = [merged[i] for i in order if i in merged] + [v for i, v in merged.items() if i not in order]
    (folder / "index.json").write_text(json.dumps(listing, indent=1, ensure_ascii=False) + "\n")
    subprocess.run(["gh", "release", "upload", rel, "-R", REPO, "--clobber", str(folder / "index.json")], check=True)
    print(f"{name}: index lists {len(listing)} videos")


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "publish" and sys.argv[2] in SERIES:
        publish_dir(sys.argv[2], Path(sys.argv[3]))
    else:
        raise SystemExit(__doc__)
