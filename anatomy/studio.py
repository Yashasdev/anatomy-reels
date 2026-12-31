"""The studio render queue on the Mac: studio videos never run out (config.json "studio", docs/STUDIO.md).

launchd runs `python -m anatomy.studio run` every 30 minutes. Each run:

  1. Heartbeat and alerts: texts Yashas (~/ysq/bin/text-me.sh) if the Mac was off or asleep for a day, the disk is
     low, a render failed twice, a promotion didn't land, or a format has under alert_below_days of stock.
  2. Vetoes: a sample dragged into "<samples>/Veto" goes back on hold, and if it's already queued in Buffer the next
     ready studio video takes its slot.
  3. Renders the next waiting job, one at a time: only on AC power (a render is paused on battery), never alongside
     another Blender, Remotion or Manim job, Blender on 4 threads, a cool-down after each, and never under 4 GB of
     free disk. Each job renders from its own temporary checkout of the commit the writer made, so nothing here
     touches ~/anatomy-reels or another chat's work. Temporary frames are deleted; no 3D cache is kept.
  4. Checks the video (length, sound, no blank frames, the caption builds, the fact-check and whisper reports passed),
     publishes it to its release without "hold" (Yashas's Nov 29 rule), copies the sample, and logs it.
  5. Promotes ready studio videos into the next queued quiz slots (the daily workflow's promote action): never over
     a studio video, deep dives first into 18:00.
  6. The evening before, uploads the next 09:30 video straight to YouTube as the day's Short (anatomy/shorts.py).

Yashas's decisions live in ~/.anatomy-studio/settings.json (approved, approve_after, pins, mix, study, avoid_slots;
the queue only reads it). Its own state lives outside the repo, in ~/.anatomy-studio (STUDIO_HOME): queue.json (the jobs), ledger.jsonl (everything
that happened, one JSON line each; other chats read it before promoting anything themselves), state.json, and
reserved.json (video ids another chat has claimed: {"fmt-types-23": "who"}; the writer skips them). A job with
"keep_hold": true is published with "hold" and never promoted (videos Yashas wants to approve one by one).

    python -m anatomy.studio run          # one pass (what launchd runs)
    python -m anatomy.studio status       # stock, the queue and the last ledger lines
    python -m anatomy.studio add JOB.json # add a job (the writer does this)
    python -m anatomy.studio lock -- CMD  # run CMD holding the Blender lock (the writer's stills and previews)
    python -m anatomy.studio promote      # only the promote pass
"""

from __future__ import annotations

import fcntl
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from . import series, stock

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text())
TZ = ZoneInfo(CONFIG["timezone"])
UTC = ZoneInfo("UTC")
HOME = Path(os.environ.get("STUDIO_HOME", Path.home() / ".anatomy-studio"))
QUEUE, LEDGER, STATE, LOCK = HOME / "queue.json", HOME / "ledger.jsonl", HOME / "state.json", HOME / "blender.lock"
SETTINGS = HOME / "settings.json"  # Yashas's decisions (approved, pins, mix, study...): edited by people, only read here
DECISIONS = ("approved", "approve_after", "pins", "mix", "study", "avoid_slots", "experiments", "promote")
MAIN_REPO = Path(os.environ.get("STUDIO_MAIN_REPO", Path.home() / "anatomy-reels"))  # its object store holds the commits
PY = os.environ.get("STUDIO_PY", str(Path.home() / ".venvs/explain/bin/python"))
TEXT = Path.home() / "ysq/bin/text-me.sh"
MIN_FREE_GB = 4
COOL_DOWN = 120
LENGTHS = {"types": (45, 80), "diagnose": (20, 45), "deepdive": (20, 80)}  # seconds a finished video may run (Rare Find rounds are 22-30 s)
QUIET = (22, 8)  # no texts from 10 PM to 8 AM; they wait for the morning
CAPTION_MAX = 2200  # Instagram and TikTok caption limit
PROMOTE_LEAD = timedelta(hours=2)  # a promotion needs a slot at least this far ahead (the workflow takes minutes)
PROMOTE_WAIT = timedelta(minutes=50)  # a dispatched promotion not in history after this didn't land


def samples() -> Path:
    return Path(CONFIG.get("studio", {}).get("samples", "~/Anatomy Ace samples/Experiments")).expanduser()


def now_utc() -> datetime:
    return datetime.now(UTC)


def log(msg: str) -> None:
    print(f"{datetime.now(TZ):%Y-%m-%d %H:%M:%S} {msg}", flush=True)


def read_json(path: Path, default):
    try:
        return json.loads(path.read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return default


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
    tmp.replace(path)


def decisions() -> dict:
    """settings.json, read fresh every time. The queue never writes it, so a long render pass can't overwrite a
    decision made while it ran (on Dec 2 a pass that started before an edit saved its stale state.json over it)."""
    return read_json(SETTINGS, {})


def ledger(event: str, **kw) -> None:
    HOME.mkdir(parents=True, exist_ok=True)
    with LEDGER.open("a") as f:
        f.write(json.dumps({"at": now_utc().replace(microsecond=0).isoformat(), "event": event, **kw}, ensure_ascii=False) + "\n")


def ledger_lines() -> list[dict]:
    if not LEDGER.exists():
        return []
    out = []
    for x in LEDGER.read_text().splitlines():
        try:
            line = json.loads(x)
        except json.JSONDecodeError:
            continue
        slot = line.get("slot")
        if slot is not None:  # a hand-written line with a bad slot (Dec 16) crashed a whole promote pass
            try:
                datetime.fromisoformat(slot)
            except (TypeError, ValueError):
                continue
        out.append(line)
    return out


# --- the queue ------------------------------------------------------------------------------------------------
def jobs() -> list[dict]:
    """The queue, with missing fields filled in: a job added by hand without "tries" crashed every pass from Dec 20 to
    Dec 21, 2026, so no quiz slot was swapped for 30 hours."""
    js = read_json(QUEUE, [])
    for j in js:
        j.setdefault("tries", 0)
        j.setdefault("status", "waiting")
    return js


def save_jobs(js: list[dict]) -> None:
    write_json(QUEUE, js)


def validate(job: dict) -> list[str]:
    """What's missing before a job may render. The writer must have run the separate blind fact-check and the whisper
    check and written their reports (each with "verdict": "pass")."""
    bad = []
    if job.get("kind") == "external":  # another tab's render (Ball, Finance, Anatomy long-form): it checks and posts
        if not (job.get("brand") and job.get("id") and job.get("project") and job.get("steps")):
            bad.append("external jobs need brand, id, project (folder) and steps (commands run there)")
        return bad
    if job.get("kind") not in LENGTHS:
        bad.append(f"kind must be one of {sorted(LENGTHS)}")
    if not re.fullmatch(r"(fmt-(types|diagnose)|dd)-[a-z0-9-]+", job.get("id", "")):
        bad.append("id looks wrong (fmt-types-NN, fmt-diagnose-NN or dd-<topic>)")
    if stock.is_off(job.get("kind")):
        bad.append(f"{job['kind']} is switched off (config studio.per_day is 0): make a movement (Types) video instead")
    for key in ("fact_check", "whisper"):
        report = read_json(Path(job.get(key, "")).expanduser(), None) if job.get(key) else None
        if not report or report.get("verdict") != "pass" or report.get("id") != job.get("id"):
            bad.append(f"{key}: needs a report file with \"id\": \"{job.get('id')}\" and \"verdict\": \"pass\"")
    if job.get("kind") in ("types", "diagnose") and not job.get("commit"):
        bad.append("commit: the writer's commit that has the bank item")
    if job.get("kind") == "deepdive" and not (job.get("steps") and job.get("output")):
        bad.append("deep dives need steps (commands run in project) and output (the mp4 and json they make)")
    return bad


def add(job: dict) -> int:
    bad = validate(job)
    if bad:
        for b in bad:
            print(f"not added: {b}", file=sys.stderr)
        return 1
    js = jobs()
    if any(j["id"] == job["id"] and j.get("status") != "failed" for j in js):
        print(f"{job['id']} is already in the queue", file=sys.stderr)
        return 1
    js.append({**job, "status": "waiting", "tries": 0, "added": now_utc().replace(microsecond=0).isoformat()})
    save_jobs(js)
    ledger("queued", id=job["id"], kind=job["kind"])
    print(f"queued {job['id']} ({len([j for j in js if j['status'] == 'waiting'])} waiting)")
    return 0


# --- the Mac --------------------------------------------------------------------------------------------------
def on_battery() -> bool:
    r = subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True)
    return "Battery Power" in r.stdout


def battery_pauses() -> bool:
    """Whether renders wait for AC power (config "studio" "render_on_battery": true turns the wait off; Yashas, Dec 3,
    on the new M5 Mac: keep rendering on battery)."""
    return not CONFIG.get("studio", {}).get("render_on_battery", False)


def charge() -> int | None:
    """The battery's level in percent; None on a Mac without one (or if it can't be read)."""
    m = re.search(r"(\d+)%", subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout)
    return int(m[1]) if m else None


def power_wait(running: bool = False) -> str | None:
    """Why a render has to wait for power, or None (Main, Dec 31, 2026; config "studio" "min_charge"): one starts with 60% on
    battery or 40% on AC, and a running one pauses when an unplugged Mac falls under 40%."""
    unplugged, level = on_battery(), charge()
    if unplugged and battery_pauses():
        return "on battery; renders wait for AC power"
    need = CONFIG.get("studio", {}).get("min_charge", {})
    least = need.get("running" if running else "battery", 0) if unplugged else 0 if running else need.get("ac", 0)
    if level is not None and level < least:
        return f"{'on battery' if unplugged else 'charging'} at {level}%; renders need {least}%"
    return None


def blender_threads() -> str:
    """Blender's thread count (config "studio" "blender_threads"; 4 kept the old Mac cool, the M5 has 10 cores)."""
    return str(CONFIG.get("studio", {}).get("blender_threads", 4))


HEAVY = re.compile(r"blender|remotion|manim|render_experiments\.sh|anatomy\.(types|diagnose|cinematic) (release|preview|stills)",
                   re.I)
SHELLS = {"zsh", "bash", "sh", "-zsh", "-bash", "dash", "fish"}
NOT_RENDERS = {"claude", "timeout", "grep", "pgrep", "ps", "less", "tail", "vim", "nano", "code", "Electron"}


def busy(ps_output: str | None = None) -> str | None:
    """Another heavy render running (anyone's Blender, Remotion or Manim, or a render script between its videos), or
    None. Goes by each process's own program, so a Claude session whose prompt mentions Blender isn't a render (it was,
    with pgrep -f, and the writer's stills waited on themselves). render_experiments.sh counts as busy for its whole
    run: its own check is case-sensitive and can't see Blender.app, so it must never find our Blender mid-cool-down."""
    if ps_output is None:
        ps_output = subprocess.run(["ps", "-axww", "-o", "pid=,comm=,args="], capture_output=True, text=True).stdout
    me = os.getpid()
    for line in ps_output.splitlines():
        parts = line.strip().split(None, 2)
        if len(parts) < 3 or int(parts[0]) == me:
            continue
        prog = os.path.basename(parts[1])
        if prog in NOT_RENDERS or "anatomy.studio" in parts[2]:
            continue
        if prog in SHELLS:  # a shell is busy only when it IS a render script, not when its text mentions Blender
            words = parts[2].split()  # (Dec 5: a wait loop saying "Blender failed" froze the lock for everyone)
            if len(words) > 1 and re.search(r"render_experiments\.sh$", words[1]):
                return f"{parts[0]} {parts[2]}"[:120]
            continue
        if HEAVY.search(parts[2]):
            return f"{parts[0]} {parts[2]}"[:120]
    return None


def free_gb() -> float:
    st = os.statvfs(Path.home())
    return st.f_bavail * st.f_frsize / 1e9


class Lock:
    """The Blender lock: the queue holds it while rendering, the writer while it renders stills or previews."""

    def __init__(self, wait: bool):
        self.wait = wait

    def __enter__(self):
        HOME.mkdir(parents=True, exist_ok=True)
        self.f = LOCK.open("w")
        self.held = False
        try:
            fcntl.flock(self.f, fcntl.LOCK_EX | (0 if self.wait else fcntl.LOCK_NB))
        except BlockingIOError:
            self.f.close()
            return None
        self.held = True
        return self

    def __exit__(self, *exc):
        if self.held:  # a lock we didn't get has nothing to release (this crashed every pass on Nov 30)
            fcntl.flock(self.f, fcntl.LOCK_UN)
            self.f.close()


def run_paused_on_battery(cmd: list[str], cwd: Path, env: dict, out) -> int:
    """Run cmd in its own process group; pause it while power_wait says so, and keep the Mac awake only while it runs."""
    p = subprocess.Popen(cmd, cwd=cwd, env=env, stdout=out, stderr=subprocess.STDOUT, start_new_session=True)
    # -s keeps it awake on AC only (a paused render lets it sleep); rendering on battery keeps it awake on both (-i)
    # -i: no idle sleep mid-render, on battery too (Dec 4-5 a render died when the Mac slept); -s: no sleep on AC
    stay_awake = lambda: subprocess.Popen(["caffeinate", "-is", "-w", str(p.pid)])  # noqa: E731
    awake = stay_awake()
    paused = False
    while p.poll() is None:
        wait = power_wait(running=True)
        if wait and not paused:
            log(f"{wait}: pausing the render (pid {p.pid})")
            os.killpg(p.pid, signal.SIGSTOP)
            awake.terminate()  # a paused render mustn't drain the battery by keeping the Mac awake
            paused = True
        elif not wait and paused:
            log("enough power again: resuming the render")
            os.killpg(p.pid, signal.SIGCONT)
            awake = stay_awake()
            paused = False
        time.sleep(30)
    awake.wait(timeout=30)
    return p.returncode


def checkout(commit: str) -> Path:
    """A temporary checkout of the writer's commit (git worktree; the objects are shared, so it's ~35 MB)."""
    where = Path(tempfile.mkdtemp(prefix="studio-src-"))
    where.rmdir()
    if subprocess.run(["git", "-C", str(MAIN_REPO), "cat-file", "-e", f"{commit}^{{commit}}"], capture_output=True).returncode:
        # a merge made on GitHub isn't on this Mac until it's fetched (165, Dec 25)
        subprocess.run(["git", "-C", str(MAIN_REPO), "fetch", "-q", "origin"], check=True)
    subprocess.run(["git", "-C", str(MAIN_REPO), "worktree", "add", "--detach", "-q", str(where), commit], check=True)
    return where


def drop_checkout(where: Path) -> None:
    subprocess.run(["git", "-C", str(MAIN_REPO), "worktree", "remove", "--force", str(where)], capture_output=True)
    shutil.rmtree(where, ignore_errors=True)


def clean_temp(since: float) -> None:
    """Frames our own render left in $TMPDIR (types-*, diagnose-*, say-*), never anyone else's older ones."""
    tmp = Path(tempfile.gettempdir())
    for d in list(tmp.glob("types-*")) + list(tmp.glob("diagnose-*")) + list(tmp.glob("say-*")) + list(tmp.glob("cine-*")):
        try:
            if d.is_dir() and d.stat().st_mtime >= since - 5:
                shutil.rmtree(d, ignore_errors=True)
        except FileNotFoundError:
            pass


# --- checking a finished video --------------------------------------------------------------------------------
def ffmpeg() -> str:
    from .make import ffmpeg as f
    return f()


def label_out(log_text: str) -> bool:
    """The One Take HUD logs LABELOUT with a label's position BEFORE it clamps the label into the safe area, so a
    label that's merely placed wrong is drawn fine. Only one wider than the allowed span can't fit anywhere
    (Dec 3, 2026: muscle and mitosis were held for 1-8 px of pre-clamp overshoot)."""
    for a, b, lo, hi in re.findall(r"LABELOUT \d+ \".*?\" (-?\d+)-(-?\d+) \(limit (\d+)-(\d+)\)", log_text):
        if int(b) - int(a) > int(hi) - int(lo):
            return True
    return False


def check_video(mp4: Path, info: dict, kind: str, log_text: str = "") -> list[str]:
    """Problems with a finished video, or []. Writes a contact sheet <id>-check.jpg next to it."""
    import numpy as np
    from PIL import Image
    bad = []
    lo, hi = LENGTHS[kind]
    sec = float(info.get("seconds") or 0)
    if not lo <= sec <= hi:
        bad.append(f"length {sec:.1f} s (expected {lo}-{hi})")
    r = subprocess.run([ffmpeg(), "-i", str(mp4), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
    m = re.search(r"mean_volume: (-?[\d.inf]+) dB", r.stderr)
    if not m or m.group(1) in ("-inf", "inf") or float(m.group(1)) < -45:
        bad.append("no sound (or almost silent)")
    tiles = []
    for t in (0.0, 0.5, 1.5, 3.0, sec * 0.3, sec * 0.5, sec * 0.7, max(sec - 0.3, 0)):
        raw = subprocess.run([ffmpeg(), "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-f",
                              "rawvideo", "-pix_fmt", "rgb24", "-s", "270x480", "-"], capture_output=True).stdout
        if len(raw) != 270 * 480 * 3:
            bad.append(f"no frame at {t:.1f} s")
            continue
        img = np.frombuffer(raw, np.uint8).reshape(480, 270, 3)
        if img.std() <= 8:
            bad.append(f"blank frame at {t:.1f} s")
        tiles.append(Image.fromarray(img))
    if tiles:
        sheet = Image.new("RGB", (270 * len(tiles), 480))
        for i, t in enumerate(tiles):
            sheet.paste(t, (270 * i, 0))
        sheet.save(mp4.with_name(mp4.stem + "-check.jpg"), quality=85)
    for key in ("id", "title", "seconds", "why", "hashtags"):
        if not info.get(key):
            bad.append(f"json is missing {key}")
    if len(info.get("hashtags") or []) > 5:
        bad.append("more than 5 hashtags")
    try:
        q = {**info, "kind": stock.series_of(kind), "series": stock.series_of(kind)}
        text = series.caption(q)
        if re.search(r"\[[^\]]+\]\(", text):
            bad.append("a pronunciation mark is left in the caption")
        if len(text) > CAPTION_MAX:  # Dec 11, 2026: Buffer refused a 2,558-character caption every hour
            bad.append(f"caption is {len(text)} characters (Instagram and TikTok allow {CAPTION_MAX})")
    except Exception as e:
        bad.append(f"the caption doesn't build ({e})")
    if label_out(log_text):
        bad.append("a label is too wide to fit the screen (LABELOUT in the render log)")
    return bad


# --- one job --------------------------------------------------------------------------------------------------
def render_job(job: dict) -> tuple[Path, Path, str] | None:
    """Render one job into a fresh folder. Returns (mp4, json, log text), or None if it failed."""
    out = HOME / "renders" / job["id"]
    shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True)
    logf = out / "render.log"
    env = {**os.environ, "BLENDER_THREADS": blender_threads()}
    env.pop("TYPES_CACHE", None)  # never keep a 3D cache (the disk is small)
    started = time.time()
    src = None
    try:
        with logf.open("w") as f:
            if job["kind"] == "deepdive":
                cwd = Path(job["project"]).expanduser()
                for step in job["steps"]:
                    log(f"{job['id']}: {' '.join(step)[:100]}")
                    if run_paused_on_battery([os.path.expanduser(a) for a in step], cwd, env, f):
                        return None
                mp4 = (cwd / job["output"]["mp4"]).expanduser()
                meta = (cwd / job["output"]["json"]).expanduser()
            else:
                src = checkout(job["commit"])
                module = "anatomy.types" if job["kind"] == "types" else "anatomy.diagnose"
                if run_paused_on_battery([PY, "-m", module, "release", str(out), job["id"]], src, env, f):
                    return None
                mp4, meta = out / f"{job['id']}.mp4", out / f"{job['id']}.json"
        if not (mp4.exists() and meta.exists()):
            return None
        if mp4.parent != out:
            shutil.copy2(mp4, out / f"{job['id']}.mp4")
            shutil.copy2(meta, out / f"{job['id']}.json")
            mp4, meta = out / f"{job['id']}.mp4", out / f"{job['id']}.json"
        return mp4, meta, logf.read_text(errors="replace")[-200000:]
    finally:
        if src:
            drop_checkout(src)
        clean_temp(started)


def publish_job(job: dict, mp4: Path, meta: Path) -> bool:
    """Publish without hold (Yashas, Nov 29: checked studio videos post automatically), from the job's own code."""
    info = json.loads(meta.read_text())
    if job.get("keep_hold") or info.get("release_on_hit"):
        # keep_hold: Yashas approves this one himself (it never gets promoted). release_on_hit: a sequel that waits
        # for its series to hit (anatomy/hits.py), then posts first (promotable)
        info["hold"] = True
    else:
        # free to post once someone has checked its labels (anatomy/cleared.py); until then not even GitHub's plan takes it
        info.update(hold=True, hold_why="unchecked")
    info["auto_checked"] = {"date": datetime.now(TZ).date().isoformat(), "fact_check": Path(job["fact_check"]).name,
                            "whisper": Path(job["whisper"]).name, "video": "ok"}
    pub = Path(tempfile.mkdtemp(prefix="studio-pub-"))
    src = None
    try:
        shutil.copy2(mp4, pub / mp4.name)
        (pub / meta.name).write_text(json.dumps(info, indent=1, ensure_ascii=False) + "\n")
        name = stock.series_of(job["kind"])
        src = checkout(job["commit"]) if job.get("commit") else ROOT
        r = subprocess.run([PY, "-m", "anatomy.series", "publish", name, str(pub)], cwd=src, capture_output=True, text=True)
        print(r.stdout + r.stderr, flush=True)
        return r.returncode == 0
    finally:
        shutil.rmtree(pub, ignore_errors=True)
        if src and src != ROOT:
            drop_checkout(src)


def copy_sample(mp4: Path, info: dict) -> Path:
    title = re.sub(r"[:/]", " -", info.get("title", ""))[:80].strip()
    dest = samples() / f"{info['id']} - {title}.mp4"
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(mp4, dest)
    return dest


def run_external(job: dict) -> str:
    """Another tab's render: run its steps under the queue's rules (one at a time, AC power, cool-downs). That tab
    checks and publishes the result itself; "done_file" (optional) must exist afterwards."""
    out = HOME / "renders" / job["id"]
    out.mkdir(parents=True, exist_ok=True)
    started = time.time()
    try:
        with (out / "render.log").open("w") as f:
            for step in job["steps"]:
                log(f"{job['id']} ({job['brand']}): {' '.join(step)[:100]}")
                if run_paused_on_battery([os.path.expanduser(a) for a in step], Path(job["project"]).expanduser(),
                                         {**os.environ, "BLENDER_THREADS": blender_threads()}, f):
                    ledger("render_failed", id=job["id"], brand=job["brand"])
                    return "failed"
    finally:
        clean_temp(started)
    if job.get("done_file") and not Path(job["done_file"]).expanduser().exists():
        ledger("render_failed", id=job["id"], brand=job["brand"], why="done_file missing")
        return "failed"
    ledger("external_done", id=job["id"], brand=job["brand"], minutes=round((time.time() - started) / 60))
    return "done"


def order_key(v: dict) -> int:
    """settings.json "value_order": ids in the order they should render and post (e.g. test formats rotated one a
    day, Dec 16, 2026). Listed ids come first, in that order; everything else keeps its place (a stable sort)."""
    order = decisions().get("value_order", [])
    return order.index(v["id"]) if v.get("id") in order else len(order)


def is_value(v: dict) -> bool:
    """A "value video" (Dec 10, 2026, Yashas): a study video built to also go viral, like Types of fracture and
    supination vs pronation. Marked "value": true on the job and the published json, or listed in settings.json
    "value_ids"."""
    if v.get("value") or v.get("id") in set(decisions().get("value_ids", [])):
        return True
    note = read_json(HOME / "reserved.json", {}).get(v.get("id"), "")  # ids a value-video writer claimed
    return "value" in str(note).lower()


def next_job(waiting: list[dict], anatomy_days: float | None, ready: dict[str, float] | None = None) -> dict:
    """A format under its front_until_days of ready videos (deep dives: 4) renders first. Then Anatomy's daily slots
    come first while its studio stock (renders included) is under 3 days; otherwise jobs take turns in order."""
    value = [j for j in waiting if is_value(j)]  # Dec 10, 2026 (Yashas): value videos render first
    if value:
        return sorted(value, key=order_key)[0]  # settings "value_order" first, in that order; then queue order
    order = decisions().get("render_order", [])  # Dec 17: ids listed here render next, in that order (e.g. trial
    listed = [j for j in waiting if j["id"] in order]  # variants queued later that should jump ahead)
    if listed:
        return min(listed, key=lambda j: order.index(j["id"]))
    front = stock.settings().get("front_until_days", {})
    for fmt, floor in front.items():
        if ready is not None and ready.get(fmt, 0) < floor:
            pick = next((j for j in waiting if j.get("kind") == fmt), None)
            if pick:
                return pick
    ours = [j for j in waiting if j.get("kind") != "external"]
    if ours and (anatomy_days is None or anatomy_days < 3):
        return ours[0]
    return waiting[0]


def do_one(job: dict) -> str:
    """Render, check, publish one job. Returns its new status."""
    if job.get("kind") == "external":
        return run_external(job)
    log(f"{job['id']}: rendering ({job['kind']}, try {job['tries'] + 1})")
    t = time.time()
    got = render_job(job)
    if not got:
        log(f"{job['id']}: render FAILED (log in {HOME / 'renders' / job['id'] / 'render.log'})")
        ledger("render_failed", id=job["id"], try_=job["tries"] + 1)
        return "failed"
    mp4, meta, text = got
    info = json.loads(meta.read_text())
    bad = check_video(mp4, info, job["kind"], text)
    if bad:
        log(f"{job['id']}: CHECK FAILED: {'; '.join(bad)}")
        ledger("check_failed", id=job["id"], problems=bad)
        return "check_failed"
    if not publish_job(job, mp4, meta):
        log(f"{job['id']}: PUBLISH FAILED")
        ledger("publish_failed", id=job["id"])
        return "failed"
    sample = copy_sample(mp4, info)
    ledger("published", id=job["id"], kind=job["kind"], hold=bool(job.get("keep_hold")), seconds=info["seconds"], minutes=round((time.time() - t) / 60),
           sample=str(sample))
    log(f"{job['id']}: published ({info['seconds']:.1f} s, {(time.time() - t) / 60:.0f} min); sample: {sample}")
    shutil.rmtree(mp4.parent, ignore_errors=True)  # the sample and the release have it; keep the disk free
    return "done"


# --- promoting into quiz slots --------------------------------------------------------------------------------
def pending_promotions(lines: list[dict], hist: list[dict], now: datetime) -> dict[str, str]:
    """slot -> id for promotions dispatched recently that aren't in history yet."""
    landed = {(h["slot"], h["id"]) for h in hist}
    out = {}
    for x in lines:
        if x["event"] == "promote_dispatched" and (x["slot"], x["id"]) not in landed \
                and now - datetime.fromisoformat(x["at"]) < PROMOTE_WAIT:
            out[x["slot"]] = x["id"]
    return out


def promotable(indexes: dict[str, list[dict]], hist: list[dict], approved: set[str], pending: dict[str, str],
               hot: frozenset[str] = frozenset()) -> list[dict]:
    """Ready winner-format videos, oldest first: deep dives, then the rest in release order. A series with a recent
    hit (`hot`, anatomy/hits.py) goes first, and its sequels held with "release_on_hit" become ready while it's hot."""
    used = {h["id"] for h in hist} | set(pending.values())
    want = set(stock.per_day())
    out = []
    for name in ("deepdive", "formats"):
        for v in indexes.get(name, []):
            fmt = stock.format_of(name, v)
            run = series.series_name(name, v, indexes.get(name, []))
            free = not v.get("hold") or v["id"] in approved or (v.get("release_on_hit") and v["release_on_hit"] in hot)
            if fmt in want and v["id"] not in used and free and not series.is_trial(v):
                out.append({**v, "_fmt": fmt, "_hot": run in hot})
    late = set(decisions().get("deprioritize", []))  # weak performers go last (Dec 19, 2026)
    # a format that is switched off goes last of all, even after a hit: only a slot nothing else fills gets one
    return sorted(out, key=lambda v: (stock.is_off(v["_fmt"]), not v["_hot"], v["id"] in late, not is_value(v), order_key(v)))


def goal_of(v: dict, study: set[str] = frozenset()) -> str:
    """"study" (saved and followed: X vs Y, classifications, Diagnose, deep dives) or "reach" (injury and ranking
    videos: shared, rarely followed). Yashas, Dec 2, 2026: 3 reach + 2 study a day."""
    if v.get("goal") in ("study", "reach"):
        return v["goal"]
    if v["id"] in study or v.get("format") == "diagnose" or v.get("_fmt") in ("diagnose", "deepdive") \
            or v.get("kind") == "deepdive":
        return "study"
    return "reach"


def is_sports(v: dict) -> bool:
    """A sports ranking (Top 5 ... sports/athletes): huge reach, few follows. A video can say so with "sports": true."""
    if "sports" in v:
        return bool(v["sports"])
    t = (v.get("title") or "").lower()
    return t.startswith("top 5") and bool(re.search(r"\bsports?\b|athlete", t))


def slot_goal(slot: str) -> str | None:
    """settings.json "slot_goals" {"from", "until", "goals": {"09:30": "study", ...}}: which kind of video a slot wants
    in that window (the 3-a-day plan, from Dec 22, 2026: two study slots and one reach slot on Instagram)."""
    t = CONFIG.get("test_3_a_day_sports") or {}  # one switch, shared with the GitHub plan (publish.platforms_for)
    at = datetime.fromisoformat(slot).astimezone(TZ)
    if not t.get("enabled") or not t["from"] <= at.date().isoformat() <= t["until"]:
        return None
    return (t.get("goals") or {}).get(f"{at:%H:%M}")


def goal_fits(h: dict, v: dict) -> bool:
    want = slot_goal(h["slot"])
    if want == "sports":  # a sports-anatomy video (the sport is the hook, the anatomy is taught)
        return is_sports(v)
    if want == "study" and is_sports(v):  # a sports video tagged study ("Guess the sport") isn't a study slot's (1 a day)
        return False
    if want == "reach" and is_sports(v):  # any sports video is a reach video, however it's tagged
        return True
    return want is None or v.get("_goal", v.get("goal", "reach")) == want


def quiz_fallback(vids: list[dict], hist: list[dict], now: datetime, taken: set[str]) -> list[tuple[str, str]]:
    """Every queued quiz slot 2+ hours away that nothing else filled gets the next ready studio video (vids is already
    in priority order: hot, value, release), whatever the day's mix: a quiz is the one format that never wins.
    Pinned slots whose pick isn't ready yet are left for the pin; on the slot's last pass they fall back too."""
    out, used = [], set()
    for h in sorted(hist, key=lambda x: x["slot"]):
        at = datetime.fromisoformat(h["slot"])
        if h.get("kind") in series.SERIES or h.get("notify") or h["slot"] in taken or at <= now + PROMOTE_LEAD:
            continue
        free_v = [v for v in vids if v["id"] not in used]
        v = next((v for v in free_v if goal_fits(h, v)), None) or next(iter(free_v), None)
        if not v:
            break
        used.add(v["id"])
        out.append((h["slot"], v["id"]))
    return out


def pick_slots(videos: list[dict], hist: list[dict], now: datetime, pending: dict[str, str],
               deepdive_coming: bool, avoid: set[str] = frozenset(), experiments: set[str] = frozenset(),
               mix: dict | None = None, goals: dict[str, str] | None = None) -> list[tuple[str, str]]:
    """(slot, id) pairs: each video into the earliest queued quiz slot at least PROMOTE_LEAD away. Never over a
    studio video, a Notify-me post or a slot in `avoid` (state.json "avoid_slots"). Deep dives take 18:00 first; other
    formats leave an 18:00 more than a day away to a deep dive that's rendering. A day gets at most two of the same
    format, and at most one experiment video (an "experiment" field, or an id in `experiments`), so each experiment is
    judged on its own day. `mix` ({"from": date, "reach": 3, "study": 2}): from that day, at most that many of each
    goal a day (`goals`: id -> goal for videos already in history)."""
    dd = set(CONFIG["deepdive"]["slots"])
    goals = goals or {}
    per_goal: dict[tuple[str, str], int] = {}
    for h in hist:
        if h.get("kind") in series.SERIES:
            k = (datetime.fromisoformat(h["slot"]).astimezone(TZ).date().isoformat(), goals.get(h["id"], "reach"))
            per_goal[k] = per_goal.get(k, 0) + 1
            if is_sports(h):
                per_goal[(k[0], "sports")] = per_goal.get((k[0], "sports"), 0) + 1
    for slot, vid in pending.items():
        k = (datetime.fromisoformat(slot).astimezone(TZ).date().isoformat(), goals.get(vid, "reach"))
        per_goal[k] = per_goal.get(k, 0) + 1

    def mix_ok(h: dict, v: dict) -> bool:
        day = datetime.fromisoformat(h["slot"]).astimezone(TZ).date().isoformat()
        if not mix or day < mix.get("from", ""):
            return True
        g = v.get("_goal", "reach")
        if g == "reach" and "sports" in mix and is_sports(v) and per_goal.get((day, "sports"), 0) >= mix["sports"]:
            return False  # Dec 7, 2026: at most one sports ranking a day (0.44 follows per 1K views)
        return per_goal.get((day, g), 0) < mix.get(g, 5)
    free = [h for h in hist if h.get("kind") not in series.SERIES and h["slot"] not in pending and h["slot"] not in avoid
            and not h.get("notify") and datetime.fromisoformat(h["slot"]) > now + PROMOTE_LEAD]
    free.sort(key=lambda h: h["slot"])
    on_day: dict[tuple[str, str], int] = {}
    for h in hist:
        if h.get("kind") in series.SERIES:
            k = (h["slot"][:10], stock.format_of(h["kind"], h) or "")
            on_day[k] = on_day.get(k, 0) + 1
    is_exp = lambda v: bool(v.get("experiment")) or v["id"] in experiments  # noqa: E731
    exp_days = {h["slot"][:10] for h in hist if h["id"] in experiments} | {pending_slot[:10] for pending_slot, vid in pending.items() if vid in experiments}
    out = []
    for v in videos:
        local = lambda h: datetime.fromisoformat(h["slot"]).astimezone(TZ)  # noqa: E731
        options = [h for h in free if on_day.get((h["slot"][:10], v["_fmt"]), 0) < (5 if mix else 2)
                   and not (is_exp(v) and h["slot"][:10] in exp_days) and mix_ok(h, v) and goal_fits(h, v)]
        if v["_fmt"] == "deepdive":
            options = sorted(options, key=lambda h: (f"{local(h):%H:%M}" not in dd, h["slot"]))
        elif deepdive_coming:
            options = [h for h in options if f"{local(h):%H:%M}" not in dd or local(h) < now + timedelta(hours=24)]
        if not options:
            continue
        h = options[0]
        free.remove(h)
        k = (h["slot"][:10], v["_fmt"])
        on_day[k] = on_day.get(k, 0) + 1
        if is_exp(v):
            exp_days.add(h["slot"][:10])
        gk = (datetime.fromisoformat(h["slot"]).astimezone(TZ).date().isoformat(), v.get("_goal", "reach"))
        per_goal[gk] = per_goal.get(gk, 0) + 1
        if is_sports(v):
            per_goal[(gk[0], "sports")] = per_goal.get((gk[0], "sports"), 0) + 1
        out.append((h["slot"], v["id"]))
    return out


def dispatch(pairs: list[tuple[str, str]]) -> bool:
    spec = "; ".join(f"{datetime.fromisoformat(s).astimezone(TZ):%Y-%m-%d %H:%M}={vid}" for s, vid in pairs)
    r = subprocess.run(["gh", "workflow", "run", "daily.yml", "-R", series.REPO, "-f", "action=promote", "-f", f"promote={spec}"],
                       capture_output=True, text=True)
    log(f"promote dispatched: {spec}" if r.returncode == 0 else f"promote dispatch FAILED: {r.stderr.strip()[:200]}")
    return r.returncode == 0


def under_review(state: dict, approved: set[str]) -> set[str]:
    """Videos waiting on Yashas's yes to the exact version: settings "yashas_reviews" and "dont_post", and keep_hold
    jobs, unless "approved" lists them. They never post, not even through a pin (Dec 23, 2026: Build a heart 157 was
    rejected while still pinned to Dec 26 12:30, and its v2 had published without hold)."""
    held_jobs = {j["id"] for j in jobs() if j.get("keep_hold")}
    waiting = (set(state.get("yashas_reviews", [])) | set(state.get("dont_post", [])) | held_jobs) - approved
    return waiting | series.never_post()  # a rejected video stays out even if someone lists it as approved


def dead_pin_pairs(dead: set[str], vids: list[dict], hist: list[dict], now: datetime, taken: set[str],
                   goals: dict[str, str], review: set[str]) -> list[tuple[str, str]]:
    """A pinned slot whose pick can't post (held for review, vetoed, used) keeps what the daily plan put there only if
    that fits the slot's goal (a study slot gets a study video); a quiz, a video under review or a misfit is swapped
    for the next ready video that fits. Never a quiz."""
    out, used = [], set()
    for h in sorted(hist, key=lambda x: x["slot"]):
        if h["slot"] not in dead or h["slot"] in taken or datetime.fromisoformat(h["slot"]) <= now + PROMOTE_LEAD:
            continue
        cur = {**h, "_goal": goals.get(h["id"], h.get("goal", "reach"))}
        if h.get("kind") in series.SERIES and h["id"] not in review and goal_fits(h, cur):
            continue
        free = [v for v in vids if v["id"] not in used]
        v = next((v for v in free if goal_fits(h, v)), None)
        must_go = h.get("kind") not in series.SERIES or h["id"] in review  # a quiz, or a video he hasn't approved
        if v is None and must_go:
            v = next(iter(free), None)
        if v:
            used.add(v["id"])
            out.append((h["slot"], v["id"]))
    return out


def approved_after(state: dict, lines: list[dict]) -> set[str]:
    """settings.json "approve_after": {id: time}: approved once the video is published again after that time (a fix
    Yashas asked for before it may post)."""
    out = set()
    for vid, t in state.get("approve_after", {}).items():
        if any(x["event"] == "published" and x["id"] == vid and x["at"] >= t for x in lines):
            out.add(vid)
    return out


def pin_pairs(state: dict, vids: list[dict], hist: list[dict], now: datetime, pending: dict[str, str]) -> list[tuple[str, str]]:
    """settings.json "pins": {slot: [ids, best first]}: Yashas's picks for a slot. The first ready one goes in as soon as
    the slot is queued and 2+ hours away, replacing WHATEVER the daily plan put there (a quiz or another studio video,
    which goes back to unused). Before Dec 9, 2026 pins only replaced quizzes, so pins on the 12:30/16:00 format slots,
    which the plan always fills with a studio video, were silently ignored (the meniscus sequel missed Dec 8)."""
    ready = {v["id"] for v in vids}
    used = set(pending.values())
    out = []
    for slot, ids in sorted(state.get("pins", {}).items()):
        h = next((x for x in hist if x["slot"] == slot), None)
        if h is None or h["id"] in ids or slot in pending or datetime.fromisoformat(slot) <= now + PROMOTE_LEAD:
            continue
        pick = next((i for i in ids if i in ready and i not in used), None)
        if pick:
            out.append((slot, pick))
            used.add(pick)
    return out


def sports_cap_pairs(state: dict, vids: list[dict], hist: list[dict], now: datetime, pending: dict[str, str],
                     taken: set[str]) -> list[tuple[str, str]]:
    """The daily plan picks format videos without the mix's sports cap, so a day could get two sports rankings (Dec 9,
    2026). Past the cap (mix "sports", from mix "from"), swap the later ones for a ready non-sports video. Pinned slots
    are left alone."""
    mix = state.get("mix") or {}
    cap = mix.get("sports")
    if cap is None:
        return []
    pins = state.get("pins", {})
    spare = [v for v in vids if not is_sports(v) and v["id"] not in taken and v["id"] not in pending.values()]
    out, by_day = [], {}
    for h in sorted(hist, key=lambda x: x["slot"]):
        day = datetime.fromisoformat(h["slot"]).astimezone(TZ).date().isoformat()
        cur = pending.get(h["slot"], h["id"])
        if day < mix.get("from", "") or h.get("kind") not in series.SERIES and cur == h["id"]:
            continue
        if not is_sports(h if cur == h["id"] else next((v for v in vids if v["id"] == cur), {"id": cur})):
            continue
        by_day[day] = by_day.get(day, 0) + 1
        if by_day[day] <= cap or h["slot"] in pins or h["slot"] in pending or \
                datetime.fromisoformat(h["slot"]) <= now + PROMOTE_LEAD or not spare:
            continue
        out.append((h["slot"], spare.pop(0)["id"]))
    return out


def gave_up_pairs(lines: list[dict], hist: list[dict], now: datetime) -> set[tuple[str, str]]:
    """(slot, id) promotions dispatched twice or more that never landed (each older than PROMOTE_WAIT)."""
    landed = {(h["slot"], h["id"]) for h in hist}
    failed: dict[tuple[str, str], int] = {}
    for x in lines:
        k = (x.get("slot"), x.get("id"))
        if x["event"] == "promote_dispatched" and k not in landed and now - datetime.fromisoformat(x["at"]) >= PROMOTE_WAIT:
            failed[k] = failed.get(k, 0) + 1
    return {k for k, n in failed.items() if n >= 2}


def promote_pass(state: dict, now: datetime | None = None) -> None:
    now = now or now_utc()
    if os.environ.get("STUDIO_NO_PROMOTE") or decisions().get("promote") is False:
        log("promotions are switched off (state.json \"promote\": false)")
        return
    hist = stock.remote_history()
    indexes = {n: stock.remote_index(n) for n in series.SERIES}
    lines = ledger_lines()
    # promotions that should have landed by now and didn't
    landed = {(h["slot"], h["id"]) for h in hist}
    for x in lines:
        if x["event"] == "promote_dispatched" and (x["slot"], x["id"]) not in landed and \
                now - datetime.fromisoformat(x["at"]) >= PROMOTE_WAIT and not x.get("checked"):
            if not any(y["event"] == "promote_missing" and y["slot"] == x["slot"] and y["id"] == x["id"] for y in lines):
                ledger("promote_missing", slot=x["slot"], id=x["id"])
                alert(state, f"promote:{x['id']}", f"Anatomy: promoting {x['id']} into {x['slot'][:16]} didn't go through. "
                                                    "I'll try another slot; nothing for you to do yet.")
    pending = pending_promotions(lines, hist, now)
    # a slot+video that already failed twice isn't tried again (Dec 10-11: one bad caption was retried hourly, using up
    # Buffer requests); it shows as an attention event instead
    gave_up = gave_up_pairs(lines, hist, now)
    approved = set(decisions().get("approved", [])) | approved_after(decisions(), lines)
    review = under_review(decisions(), approved)
    hot = hot_series(now)
    hit_watch(state, indexes, hist, hot, now)
    vids = [v for v in promotable(indexes, hist, approved, pending, hot) if v["id"] not in review]
    study = set(decisions().get("study", []))
    goals = {v["id"]: goal_of({**v, "kind": n}, study) for n in indexes for v in indexes[n]}
    for v in vids:
        v["_goal"] = goal_of(v, study)
    # a pin is an explicit decision, so a pinned video posts even while held ("hold" keeps it out of automatic slots,
    # e.g. a part 1 / part 2 pair that must post on consecutive days), but never while it's re-rendering, and a held
    # one only once Yashas approved it (Dec 23, 2026: a pin never posts a video under his review)
    used_ids = {h["id"] for h in hist} | set(pending.values())
    rendering = {j["id"] for j in jobs() if j["status"] in ("waiting", "rendering")}
    pin_ids = {i for ids in decisions().get("pins", {}).values() for i in ids}
    pinnable = vids + [{**v, "_fmt": stock.format_of(n, v)} for n in indexes for v in indexes[n]
                       if v.get("hold") and v["id"] in pin_ids and v["id"] not in used_ids and not series.is_trial(v)
                       and v["id"] in approved and v["id"] not in review]
    pinnable = [v for v in pinnable if v["id"] not in rendering]
    from . import cleared
    checked = cleared.ids()  # its labels were checked, on this very file (Dec 30, 2026)
    if waits := sorted({v["id"] for v in pinnable if v["id"] in pin_ids} - checked):
        log(f"pinned but not checked yet, so not promoted: {', '.join(waits)} (python -m anatomy.cleared list)")
    vids, pinnable = ([v for v in vs if v["id"] in checked] for vs in (vids, pinnable))
    pinned = pin_pairs(decisions(), pinnable, hist, now, pending)
    pinned += sports_cap_pairs(decisions(), vids, hist, now, {**pending, **dict(pinned)}, {i for _, i in pinned})
    for slot, vid in pinned:
        pending[slot] = vid
    # a video pinned to a later slot is saved for it, not used earlier by the automatic picks (Dec 19, 2026: one
    # sports-style video a day, spaced by pins). A pin whose slot has passed no longer reserves anything.
    later = {i for slot, ids in decisions().get("pins", {}).items() if datetime.fromisoformat(slot) > now for i in ids}
    vids = [v for v in vids if v["id"] not in {vid for _, vid in pinned} and v["id"] not in later]
    coming = any(j["kind"] == "deepdive" and j["status"] in ("waiting", "rendering") for j in jobs())
    experiments = {v["id"] for n in indexes for v in indexes[n] if v.get("experiment")} | set(decisions().get("experiments", []))
    avoid = set(decisions().get("avoid_slots", [])) | set(decisions().get("pins", {}))
    pairs = pinned + pick_slots(vids, hist, now, pending, coming, avoid, experiments, decisions().get("mix"), goals)
    # never leave a quiz while studio videos are ready (Dec 16, 2026: two quizzes posted with 26 videos ready, because
    # the day's study quota was full and no reach video was ready). Fill what the mix left, ignoring the mix caps.
    taken = {s for s, _ in pairs} | set(pending)
    left = [v for v in vids if v["id"] not in {i for _, i in pairs}]
    # a pin whose videos are all held, vetoed or used (none ready, none rendering) protects nothing: fill its slot too
    alive = {v["id"] for v in pinnable} | (rendering - review)
    # a slot already holding one of its pin's videos is done, not dead (its pick is "used" once it lands; Dec 23, 2026)
    holds = {h["slot"]: pending.get(h["slot"], h["id"]) for h in hist}
    dead = {slot for slot, ids in decisions().get("pins", {}).items()
            if not any(i in alive for i in ids) and holds.get(slot) not in ids}
    pairs += quiz_fallback(left, hist, now, taken | (avoid - dead))
    # and a dead pin's slot gets a video that fits its goal (a study slot: a ready, approved study video)
    left = [v for v in left if v["id"] not in {i for _, i in pairs}]
    pairs += dead_pin_pairs(dead, left, hist, now, {s for s, _ in pairs} | set(pending), goals, review)
    if not pairs:
        log(f"promote: nothing to do ({len(vids)} ready, no free quiz slot for them)" if vids else "promote: no ready studio video")
        return
    dropped = [p for p in pairs if p in gave_up]
    for slot, vid in dropped:
        alert(state, f"gaveup:{vid}:{slot}", f"Anatomy: promoting {vid} into {slot[:16]} failed twice; not retrying.")
    pairs = [p for p in pairs if p not in gave_up]
    if not pairs:
        return
    if dispatch(pairs):
        for slot, vid in pairs:
            ledger("promote_dispatched", slot=slot, id=vid,
                   replaces=next(h["id"] for h in hist if h["slot"] == slot))


# --- hits: held sequels post when their series takes off --------------------------------------------------------
NO_HIT_AFTER = timedelta(hours=80)  # hits.py judges posts 12-72 h old, once a day after the tracker


def hot_series(now: datetime) -> frozenset[str]:
    """Series with a recent hit (hits.json on GitHub's main, written daily by track.yml). None if it can't be read."""
    from . import hits
    try:
        data = json.loads(stock.gh("api", "-H", "Accept: application/vnd.github.raw", f"repos/{series.REPO}/contents/hits.json?ref=main"))
    except Exception as e:  # noqa: BLE001
        log(f"hits.json unreadable ({str(e)[:120]}); no series treated as hot this pass")
        return frozenset()
    today = now.astimezone(TZ).date()
    return frozenset(hits.hot("formats", today, data) + hits.hot("deepdive", today, data))


def hit_watch(state: dict, indexes: dict[str, list[dict]], hist: list[dict], hot: frozenset[str], now: datetime) -> list[str]:
    """For every series with sequels waiting ("release_on_hit"): text Yashas once when it hits (its sequels post
    next), or once when its first post is past the hit check's window with no hit (they stay on hold). Returns the
    texts' keys (for the tests)."""
    said = state.setdefault("hit_watch", {})
    out = []
    for name in series.SERIES:
        videos = indexes.get(name, [])
        waiting: dict[str, list[str]] = {}
        for v in videos:
            if v.get("release_on_hit") and v.get("hold"):
                waiting.setdefault(v["release_on_hit"], []).append(v["id"])
        for run, ids in waiting.items():
            first = [v for v in videos if series.series_name(name, v, videos) == run and not v.get("release_on_hit")]
            posted = sorted((h for h in hist if h["id"] in {v["id"] for v in first}
                             and datetime.fromisoformat(h["slot"]) <= now), key=lambda h: h["slot"])
            title = (first[0].get("title") if first else None) or run
            if run in hot and said.get(run) != "hit":
                said[run] = "hit"
                ledger("hit_release", series=run, ids=ids)
                alert(state, f"hit:{run}", f"Anatomy: \"{title}\" is a hit! Its {len(ids)} waiting sequel"
                      f"{'s' if len(ids) > 1 else ''} ({', '.join(ids)}) now go into the next open slots. Drag one into "
                      "the Veto folder to stop it.", force=True)
                out.append(f"hit:{run}")
            elif run not in hot and posted and not said.get(run) and now - datetime.fromisoformat(posted[0]["slot"]) > NO_HIT_AFTER:
                said[run] = "no_hit"
                ledger("no_hit", series=run, ids=ids, post=posted[0]["id"])
                alert(state, f"nohit:{run}", f"Anatomy: \"{title}\" wasn't a hit after 3 days (under 3x the usual views and "
                      f"shares), so its sequels ({', '.join(ids)}) stay on hold. Nothing for you to do.", force=True)
                out.append(f"nohit:{run}")
    return out


# --- vetoes ---------------------------------------------------------------------------------------------------
def veto_pass(state: dict) -> None:
    """A sample moved into <samples>/Veto: hold it on its release, and swap it out of Buffer if it's queued."""
    folder = samples() / "Veto"
    folder.mkdir(parents=True, exist_ok=True)
    done = set(state.setdefault("vetoed", []))
    for f in sorted(folder.glob("*.mp4")):
        vid = f.name.split(" - ")[0].strip()
        if vid in done:
            continue
        name = "deepdive" if vid.startswith("dd-") else "formats"
        work = Path(tempfile.mkdtemp(prefix="studio-veto-"))
        try:
            got = subprocess.run(["gh", "release", "download", series.release(name), "-R", series.REPO, "-p", f"{vid}.json",
                                  "-D", str(work)], capture_output=True, text=True)
            if got.returncode:
                log(f"veto {vid}: not on the {name} release ({got.stderr.strip()[:120]})")
                done.add(vid)
                continue
            info = json.loads((work / f"{vid}.json").read_text())
            info["hold"] = True
            info["vetoed"] = datetime.now(TZ).date().isoformat()
            (work / f"{vid}.json").write_text(json.dumps(info, indent=1, ensure_ascii=False) + "\n")
            # publish_dir needs the mp4 beside the json; upload just the json and rebuild the index by hand
            subprocess.run(["gh", "release", "upload", series.release(name), "-R", series.REPO, "--clobber", str(work / f"{vid}.json")], check=True)
            idx = stock.remote_index(name)
            for v in idx:
                if v["id"] == vid:
                    v.update(hold=True, vetoed=info["vetoed"])
            (work / "index.json").write_text(json.dumps(idx, indent=1, ensure_ascii=False) + "\n")
            subprocess.run(["gh", "release", "upload", series.release(name), "-R", series.REPO, "--clobber", str(work / "index.json")], check=True)
        finally:
            shutil.rmtree(work, ignore_errors=True)
        done.add(vid)
        ledger("vetoed", id=vid)
        hist = stock.remote_history()
        queued = next((h for h in hist if h["id"] == vid and datetime.fromisoformat(h["slot"]) > now_utc() + PROMOTE_LEAD), None)
        if not queued:
            posted = any(h["id"] == vid for h in hist)
            alert(state, f"veto:{vid}", f"Anatomy: {vid} is on hold now." + (" It already posted, so delete it in the app if you want it gone." if posted else " It won't post."), force=True)
            continue
        indexes = {n: stock.remote_index(n) for n in series.SERIES}
        repl = promotable(indexes, hist, set(decisions().get("approved", [])), pending_promotions(ledger_lines(), hist, now_utc()))
        if repl and dispatch([(queued["slot"], repl[0]["id"])]):
            ledger("promote_dispatched", slot=queued["slot"], id=repl[0]["id"], replaces=vid, reason="veto")
            alert(state, f"veto:{vid}", f"Anatomy: {vid} is on hold and swapped out of its {queued['slot'][11:16]} post for {repl[0]['id']}.", force=True)
        else:
            alert(state, f"veto:{vid}", f"Anatomy: {vid} is on hold, but it's still queued for {queued['slot'][:16]} and no other "
                                        "studio video is ready. Delete that post in Buffer if you don't want it out.", force=True)
    state["vetoed"] = sorted(done)


# --- alerts and the heartbeat ---------------------------------------------------------------------------------
TEXTS = ("hit:", "milestone:", "mac_off", "disk", "veto:")  # Yashas, Dec 3: text only wins, and what only he can fix


def alert(state: dict, key: str, text: str, every: timedelta = timedelta(hours=20), force: bool = False) -> None:
    """Text Yashas once per key per `every`; overnight texts wait in state.json for the morning. Only wins (a hit, a
    milestone) and what only he can fix (plug the Mac in, free disk space) text him; everything else is ledgered as
    "attention" for the studio chats to handle (Yashas, Dec 3, 2026: hands-off, no progress reports)."""
    if not key.startswith(TEXTS):
        if not any(x.get("event") == "attention" and x.get("key") == key and
                   now_utc() - datetime.fromisoformat(x["at"]) < every for x in ledger_lines()[-200:]):
            ledger("attention", key=key, text=text)
        return
    sent = state.setdefault("texted", {})
    if not force and key in sent and now_utc() - datetime.fromisoformat(sent[key]) < every:
        return
    hour = datetime.now(TZ).hour
    if QUIET[0] <= hour or hour < QUIET[1]:
        waiting = state.setdefault("texts_waiting", {})
        waiting[key] = text
        return
    if os.environ.get("STUDIO_NO_TEXT"):
        log(f"(would text) {text}")
    else:
        subprocess.run([str(TEXT), text], capture_output=True, timeout=120)
        log(f"texted Yashas: {text}")
    sent[key] = now_utc().isoformat()
    state.get("texts_waiting", {}).pop(key, None)


def flush_waiting(state: dict) -> None:
    hour = datetime.now(TZ).hour
    if QUIET[0] <= hour or hour < QUIET[1]:
        return
    waiting = state.get("texts_waiting", {})
    if waiting:
        text = " | ".join(waiting.values()) if len(waiting) > 1 else next(iter(waiting.values()))
        state["texts_waiting"] = {}
        alert(state, "morning:" + datetime.now(TZ).date().isoformat(), text[:600])
        for k in list(waiting):
            state.setdefault("texted", {})[k] = now_utc().isoformat()


def heartbeat(state: dict, current: dict) -> None:
    """The Mac was off or asleep for a day: say so once it's back. Then upload studio.json for GitHub's watchdog."""
    last = state.get("last_run")
    if last and now_utc() - datetime.fromisoformat(last) > timedelta(hours=24):
        hours = (now_utc() - datetime.fromisoformat(last)).total_seconds() / 3600
        alert(state, "mac_off", f"Anatomy: the Mac was off or asleep for about {hours:.0f} hours, so no studio videos "
                                "were made. It's back and rendering again; keep it plugged in overnight.")
    state["last_run"] = now_utc().isoformat()
    js = jobs()
    info = {"checked_at": now_utc().replace(microsecond=0).isoformat(), "stock": current,
            "queue": [{k: j.get(k) for k in ("id", "kind", "status", "tries", "added")} for j in js[-30:]],
            "free_gb": round(free_gb(), 1)}
    last_up = state.get("uploaded_at")
    if last_up and now_utc() - datetime.fromisoformat(last_up) < timedelta(hours=3) and state.get("uploaded_stock") == current:
        return
    path = HOME / "studio.json"
    write_json(path, info)
    r = subprocess.run(["gh", "release", "upload", series.release("formats"), "-R", series.REPO, "--clobber", str(path)],
                       capture_output=True, text=True)
    if r.returncode == 0:
        state["uploaded_at"], state["uploaded_stock"] = now_utc().isoformat(), current


def stock_alerts(state: dict, current: dict) -> None:
    below = CONFIG.get("studio", {}).get("alert_below_days", 3)
    low = stock.low(current, below)
    if low:
        parts = [f"{f} {current[f]['days_with_renders']:g} days" for f in low]
        alert(state, "stock", f"Anatomy: studio videos are low ({', '.join(parts)} incl. renders). Some slots will post "
                              "quizzes until the writer and the Mac catch up. Keep the Mac on and plugged in.")


# --- one pass -------------------------------------------------------------------------------------------------
def current_stock(state: dict) -> dict:
    return stock.count(stock.remote_history(), {n: stock.remote_index(n) for n in series.SERIES}, jobs(),
                       approved=set(decisions().get("approved", [])))


def save_state(state: dict) -> None:
    """Write the queue's own bookkeeping without dropping keys someone else added while this pass ran."""
    fresh = read_json(STATE, {})
    for k in DECISIONS:
        state.pop(k, None)
    write_json(STATE, {**{k: v for k, v in fresh.items() if k not in state}, **state})


def run() -> int:
    """One pass. The stock check, vetoes and promotions always run; only rendering needs the Blender lock, so the
    writer holding it for its stills (sometimes for hours, waiting for another render) never stops promotions.
    launchd's wrapper keeps two passes from running at once."""
    HOME.mkdir(parents=True, exist_ok=True)
    state = read_json(STATE, {})
    try:
        flush_waiting(state)
        try:
            current = current_stock(state)
            heartbeat(state, current)
            stock_alerts(state, current)
        except Exception as e:  # GitHub unreachable: still render, promote next time
            log(f"couldn't read GitHub for the stock check: {e}")
        veto_pass(state)
        from . import guard, shorts
        if any(j["status"] == "waiting" for j in jobs()):
            guard.run()  # a render can hold this pass for over an hour, so look at the posts first; it never raises
        with Lock(wait=False) as held:
            if held is None:
                log("the writer's stills (or another render) hold the Blender lock; no render this pass")
            else:
                render_next(state)
        try:
            promote_pass(state)
        except Exception as e:
            log(f"promote pass failed: {e}")
        shorts.daily(state)  # after the promotions, so the Short is the slot's final pick; it never raises
        shorts.views(state)  # once a day: how the Shorts already out are doing
        guard.run()  # are the next day's posts right, and did the last ones go out?
        from . import cleared
        cleared.pointer_checks()  # last: up to 20 minutes of Blender, only with enough power
    finally:
        save_state(state)
    return 0


def render_next(state: dict) -> None:
    js = jobs()
    # only one pass runs at a time (the launchd wrapper and the lock), so a job still marked "rendering" now was left
    # by a pass that died (the Mac slept or was shut mid-render): put it back in line
    for j in js:
        if j["status"] == "rendering":
            log(f"{j['id']}: its last render never finished; back to waiting")
            j["status"] = "waiting"
    save_jobs(js)
    waiting = [j for j in js if j["status"] == "waiting"]
    if not waiting:
        return
    gb = free_gb()
    if MIN_FREE_GB <= gb < MIN_FREE_GB + 2:  # Yashas, Dec 2: a heads-up before renders stop, not after
        alert(state, "disk_soon", f"Anatomy: the Mac is down to {gb:.0f} GB free; studio renders stop at {MIN_FREE_GB}. "
                                  "Empty the Trash or delete big downloads when you can.")
    if gb < MIN_FREE_GB:
        log(f"only {gb:.1f} GB free; not rendering")
        alert(state, "disk", f"Anatomy: only {gb:.0f} GB free on the Mac, so studio renders stopped. Free up some space "
                             "(empty the Trash, delete big downloads) and they'll start again.")
        return
    if wait := power_wait():
        log(wait)
        return
    other = busy()
    if other:
        log(f"another render is running ({other}); waiting")
        return
    last = state.get("last_render_end")
    if last and time.time() - last < COOL_DOWN:
        log("cooling down after the last render")
        return
    try:
        cur = current_stock(state)
        days = min(v["days_with_renders"] for v in cur.values())
        ready = {f: v["days"] for f, v in cur.items()}
    except Exception:
        days, ready = None, None
    job = next_job(waiting, days, ready)
    job["status"] = "rendering"
    save_jobs(js)
    try:
        status = do_one(job)
    except Exception as e:
        log(f"{job['id']}: crashed: {e}")
        status = "failed"
    job["tries"] += 1
    job["finished"] = now_utc().replace(microsecond=0).isoformat()
    if status == "failed" and job["tries"] < 2:
        status = "waiting"  # one more try after a cool-down
    job["status"] = status
    js = [job if j["id"] == job["id"] else j for j in jobs()]  # the writer may have added jobs meanwhile
    save_jobs(js)
    state["last_render_end"] = time.time()
    if status in ("failed", "check_failed"):
        why = "failed twice" if status == "failed" else "failed its video check"
        alert(state, f"fail:{job['id']}", f"{job.get('brand', 'Anatomy')}: render {job['id']} {why}; skipped.", force=True)


def status() -> int:
    state = read_json(STATE, {})
    print(stock.table(current_stock(state)))
    print("\nqueue:")
    for j in jobs()[-15:]:
        print(f"  {j['id']:<22} {j['kind']:<9} {j['status']:<12} tries {j['tries']}  added {j['added'][:16]}")
    print("\nledger (last 15):")
    for x in ledger_lines()[-15:]:
        print("  " + json.dumps(x, ensure_ascii=False)[:160])
    print(f"\n{free_gb():.1f} GB free; {'battery' if on_battery() else 'AC power'}; busy: {busy() or 'no'}")
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["run"]:
        return run()
    if argv[:1] == ["status"]:
        return status()
    if argv[:1] == ["promote"]:
        with Lock(wait=True):
            state = read_json(STATE, {})
            promote_pass(state)
            save_state(state)
        return 0
    if argv[:1] == ["add"] and len(argv) == 2:
        return add(json.loads(Path(argv[1]).read_text()))
    if argv[:1] == ["lock"] and "--" in argv:
        cmd = argv[argv.index("--") + 1:]
        log("waiting for the Blender lock" if LOCK.exists() else "taking the Blender lock")
        with Lock(wait=True):
            while busy():
                time.sleep(30)
            return subprocess.call(cmd)
    raise SystemExit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
