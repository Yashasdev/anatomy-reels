"""Is every post right, and did it go out? Runs inside the studio pass (anatomy/studio.py), so it needs no chat to be open
(Dec 30, 2026: reminders set in a chat never fired while the chat was idle).

Before a slot, for each post in the next 24 hours: is it the pinned video, is the queued file the approved one (settings
"approved_sha", for the videos that have one), is it on the right platforms, and does Buffer hold that file for that time?
After it: did it go out on Instagram and TikTok, and is the 09:30 Short public? GitHub holds the Buffer key, so the Buffer part
is asked through the check-posts workflow: once when a post is queued, once after its slot, and again only if something
changed or was wrong. The same requests carry the numbers of posts that are 24 and 72 hours old.

    ~/.anatomy-studio/post-check.json    every result with its time, and the problems
    ~/.anatomy-studio/readings.json      Instagram and TikTok numbers at about 24 and 72 hours, each with its real age
    python -m anatomy.guard              # both, in short

A problem that lasts texts Yashas once, in one sentence. Between 11 PM and 8 AM a text waits for the morning, unless the post
is due within 2 hours. An approved video whose release file changed goes back to its saved copy (settings "approved_sha":
{id: {"ok": [sha256, ...], "fallback": folder}}).
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, time as clock, timedelta
from pathlib import Path

from . import publish, series, shorts, stock, studio

AHEAD = timedelta(hours=24)
SETTLE = timedelta(minutes=75)  # the daily run and the promotions correct each other: only what lasts this long is a problem
SOON = timedelta(hours=2)       # unless the post is this close
SENT_AFTER = timedelta(minutes=10)  # Buffer posts within a few minutes of the slot
LATE = timedelta(hours=1)
BACK = timedelta(hours=36)
QUIET = (23, 8)
MAX_ASKS = 6  # answers from Buffer about one post before its slot, and as many after it
BLIND = timedelta(hours=6)  # no working check for this long is itself a problem
AGES = {"24h": 24, "72h": 72}
AGE_LATE = timedelta(hours=12)  # a reading later than this isn't "about" 24 or 72 hours any more: it stays missing
NAMES = {"instagram": "Instagram", "tiktok": "TikTok", "youtube": "YouTube"}


def path() -> Path:
    return studio.HOME / "post-check.json"


def readings_path() -> Path:
    return studio.HOME / "readings.json"


def when(at: datetime) -> str:
    at = at.astimezone(studio.TZ)
    return f"{at:%b} {at.day}, {at:%I:%M %p}".replace(" 0", " ")


def iso(at: datetime) -> str:
    return at.astimezone(studio.TZ).replace(microsecond=0).isoformat()


def ask(ids: list[str]) -> dict:
    """What Buffer says about these videos' posts, by Buffer post id (a GitHub run of about half a minute)."""
    token = f"{time.time():.0f}-{os.getpid()}"
    stock.gh("workflow", "run", "check-posts.yml", "-R", series.REPO, "--ref", "main", "-f", f"only={','.join(sorted(ids))}", "-f", f"token={token}")
    end = time.monotonic() + 360
    while time.monotonic() < end:
        time.sleep(15)
        try:
            got = json.loads(stock.gh("release", "download", series.release("formats"), "-R", series.REPO, "-p", "post-check.json", "-O", "-"))
        except (RuntimeError, ValueError):  # not there yet, or being replaced right now
            continue
        if got.get("token") == token:
            return got["posts"]
    raise RuntimeError("the Buffer check on GitHub gave no answer in 6 minutes")


def queued_sha(url: str, known: dict) -> dict:
    """The sha256 of a queued file; downloaded again only if the file behind the link changed."""
    head = subprocess.run(["curl", "-fsSIL", "--max-time", "60", url], check=True, capture_output=True, text=True).stdout.lower()
    tag = " ".join(sorted(x.strip() for x in head.splitlines() if x.startswith(("etag:", "content-length:"))))
    if known.get("url") == url and known.get("tag") == tag:
        return known
    with tempfile.TemporaryDirectory(prefix="guard-") as tmp:
        return {"url": url, "tag": tag, "sha": shorts.fetch(url, Path(tmp) / "video.mp4")}


def release_shas(name: str) -> dict[str, str]:
    out = json.loads(stock.gh("release", "view", series.release(name), "-R", series.REPO, "--json", "assets"))["assets"]
    return {a["name"]: (a.get("digest") or "").removeprefix("sha256:") for a in out}


def file_sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def restore(vid: str, folder: Path, ok: list[str]) -> None:
    """Put the saved approved copy back on the release (video, caption data and index)."""
    if file_sha(folder / f"{vid}.mp4") not in ok:
        raise RuntimeError(f"the saved copy of {vid} isn't an approved file either")
    with tempfile.TemporaryDirectory(prefix="guard-") as tmp:
        for ext in ("mp4", "json"):
            shutil.copy2(folder / f"{vid}.{ext}", tmp)
        series.publish_dir("deepdive" if vid.startswith("dd-") else "formats", Path(tmp))


def swap_queued(vid: str) -> bool:
    """Put the release's file into this video's queued Buffer posts. False if the daily workflow is busy: only one run can
    wait in its group, so starting another could cancel a waiting daily run."""
    runs = json.loads(stock.gh("run", "list", "-R", series.REPO, "-w", "daily.yml", "-L", "10", "--json", "status"))
    if any(r["status"] != "completed" for r in runs):
        return False
    stock.gh("workflow", "run", "daily.yml", "-R", series.REPO, "--ref", "main", "-f", "action=rerender-queued", "-f", f"only={vid}")
    return True


def keep_approved(data: dict, rules: dict, coming: dict[str, datetime], now: datetime) -> None:
    """A pinned video whose release file isn't an approved one goes back to its saved copy, if it has one."""
    want = {i: r for i, r in rules.items() if i in coming and r.get("fallback")}
    for name in ("formats", "deepdive"):
        ids = [i for i in want if i.startswith("dd-") == (name == "deepdive")]
        shas = release_shas(name) if ids else {}
        for i in ids:
            now_there = shas.get(f"{i}.mp4")
            if now_there in want[i]["ok"]:
                continue
            log = data["restored"].setdefault(i, [])
            if len(log) >= 2:
                continue
            restore(i, Path(want[i]["fallback"]).expanduser(), want[i]["ok"])
            log.append({"at": iso(now), "was": now_there})
            studio.ledger("approved_file_restored", id=i, was=now_there)
            studio.log(f"guard: {i} on the release wasn't the approved file ({now_there}); put the saved copy back")


def run(now: datetime | None = None) -> None:
    """One look. Never raises: a failed check must not stop the pass."""
    now = now or studio.now_utc()
    data = studio.read_json(path(), {})
    for k in ("posts", "problems", "restored", "reading_tries"):
        data.setdefault(k, {})
    data.setdefault("since", iso(now - timedelta(hours=12)))  # posts before the first run aren't looked at
    data.setdefault("last_ok", iso(now))
    seen: dict[str, tuple[str, datetime | None]] = {}
    try:
        look(data, seen, now)
        data["last_ok"] = iso(now)
        data.pop("error", None)
        complete = True
    except (Exception, SystemExit) as e:  # noqa: BLE001
        studio.log(f"guard: {e!r}"[:300])
        data["error"], complete = f"{e!r}"[:300], False
        if now - datetime.fromisoformat(data["last_ok"]) > BLIND:
            seen["check"] = (f"The automatic check of the posts hasn't worked since {when(datetime.fromisoformat(data['last_ok']))}.", None)
    try:
        problems(data, seen, now, complete)
        data["updated_at"], data["all_well"] = iso(now), complete and not any(not p.get("fixed") for p in data["problems"].values())
        old = now - timedelta(days=5)
        data["posts"] = {s: r for s, r in sorted(data["posts"].items()) if datetime.fromisoformat(s) > old}
        data["problems"] = {k: p for k, p in data["problems"].items() if datetime.fromisoformat(p["last_seen"]) > now - timedelta(days=14)}
        studio.write_json(path(), data)
    except Exception as e:  # noqa: BLE001
        studio.log(f"guard: couldn't save its results ({e!r})"[:300])


def look(data: dict, seen: dict, now: datetime) -> None:
    s = studio.decisions()
    pins = {datetime.fromisoformat(k): v for k, v in s.get("pins", {}).items()}
    rules = s.get("approved_sha", {})
    review = studio.under_review(s, set(s.get("approved", [])) | studio.approved_after(s, studio.ledger_lines()))
    hist = {datetime.fromisoformat(h["slot"]): h for h in stock.remote_history()}
    readings = studio.read_json(readings_path(), {})
    ahead = {at: h for at, h in hist.items() if now < at <= now + AHEAD}
    behind = {at: h for at, h in hist.items() if max(now - BACK, datetime.fromisoformat(data["since"])) <= at <= now - SENT_AFTER}

    def bad(at: datetime, kind: str, text: str) -> None:
        seen[f"{iso(at)[:16]} {kind}"] = (text, at)

    def row(at: datetime, h: dict) -> dict:
        """The post's record; a changed post starts a fresh one."""
        mark = [h["id"], h["video_url"], h["buffer"]]
        r = data["posts"].get(iso(at))
        if not r or r["mark"] != mark:
            r = data["posts"][iso(at)] = {"id": h["id"], "title": h.get("title"), "mark": mark, "file": (r or {}).get("file", {}), "asks": {}}
        return r

    coming = {i: at for at, ids in sorted(pins.items(), reverse=True) if at > now and hist.get(at, {}).get("id") in (None, *ids) for i in ids}
    failure = None
    try:
        keep_approved(data, rules, coming, now)
    except (Exception, SystemExit) as e:  # noqa: BLE001 - the other checks still run
        failure = e

    want: set[str] = set()
    for at, h in sorted(ahead.items()):
        r, vid = row(at, h), h["id"]
        r["checked_at"] = iso(now)
        r["pinned"] = pins.get(at)
        r["video_ok"] = (not pins.get(at) or vid in pins[at]) and vid not in review
        if vid in review:
            bad(at, "video", f"The {when(at)} post has a video queued that isn't approved ({vid}).")
        elif not r["video_ok"]:
            bad(at, "video", f"The {when(at)} post has {vid} queued instead of {' or '.join(pins[at])}.")
        right = set(publish.platforms_for(at, vid))
        r["platforms_ok"] = set(h["buffer"]) == right
        if not r["platforms_ok"]:
            wrong = sorted(right - set(h["buffer"])), sorted(set(h["buffer"]) - right)
            bad(at, "platforms", f"The {when(at)} post " + " and ".join(
                f"{verb} {' and '.join(NAMES[p] for p in ps)}" for verb, ps in zip(("isn't queued on", "shouldn't be on"), wrong) if ps) + ".")
        r["file_ok"] = None
        if rule := rules.get(vid):
            try:
                r["file"] = queued_sha(h["video_url"], r["file"])
                r["file_ok"] = r["file"]["sha"] in rule["ok"]
                if not r["file_ok"]:
                    bad(at, "file", f"The video file queued for {when(at)} ({vid}) isn't the approved version.")
                    done = data["restored"].get(vid)
                    if done and at > now + timedelta(minutes=45) and "swapped" not in done[-1] and swap_queued(vid):
                        done[-1]["swapped"] = iso(now)
            except (Exception, SystemExit) as e:  # noqa: BLE001
                failure = failure or e
        if f"{at.astimezone(studio.TZ):%H:%M}" == shorts.cfg().get("slot") and shorts.cfg().get("enabled"):
            up = shorts.load().get(vid, {})
            r["short_uploaded"] = bool(up.get("youtube_id")) and not up.get("parked") and shorts.same_time(up.get("at"), h["slot"])
            if not r["short_uploaded"] and at - now <= SOON:
                bad(at, "short", f"The YouTube Short for {when(at)} hasn't been uploaded.")
        if not r.get("buffer_ok"):
            want.add(vid)

    for at in slots_ahead(now):  # nothing queued at all? The daily run fills a day by the evening before it
        local = at.astimezone(studio.TZ)
        if at not in hist and now >= datetime.combine(local.date() - timedelta(days=1), clock(20), studio.TZ):
            bad(at, "empty", f"Nothing is queued for {when(at)}.")

    for at, h in sorted(behind.items()):
        r = row(at, h)
        if set(h["buffer"]) - set(r.get("out", {})):
            want.add(h["id"])
        if f"{at.astimezone(studio.TZ):%H:%M}" == shorts.cfg().get("slot") and shorts.cfg().get("enabled"):
            up = shorts.load().get(h["id"], {})
            r["short_public"] = up.get("public")  # shorts.check asks YouTube; one uploaded by hand has no answer
            if not up.get("youtube_id") or up.get("parked"):
                bad(at, "short", f"The {when(at)} YouTube Short was never uploaded.")
            elif not up.get("public") and up.get("src") and now - at >= LATE + SENT_AFTER:
                bad(at, "short", f"The {when(at)} YouTube Short didn't go public.")

    due = [(h, age) for h, age in readings_due(hist, readings, now) if data["reading_tries"].get(f"{h['id']} {age}", 0) < 3]
    asked = [at for at in (*ahead, *behind) if hist[at]["id"] in want and data["posts"][iso(at)]["asks"].get(side(at, now), 0) < MAX_ASKS]
    if ids := {hist[at]["id"] for at in asked} | {h["id"] for h, _ in due}:
        try:
            answer = ask(sorted(ids))
            for at in asked:
                r = data["posts"][iso(at)]
                r["asks"][side(at, now)] = r["asks"].get(side(at, now), 0) + 1
                (before if at > now else after)(at, hist[at], r, answer, now)
            for h, age in due:
                data["reading_tries"][f"{h['id']} {age}"] = data["reading_tries"].get(f"{h['id']} {age}", 0) + 1
                note_reading(readings, h, age, answer, now)
            if due:
                studio.write_json(readings_path(), readings)
        except (Exception, SystemExit) as e:  # noqa: BLE001
            failure = failure or e

    for at in (*ahead, *behind):  # what Buffer said last still stands until it's asked again
        for kind, text in data["posts"][iso(at)].get("buffer_says", {}).items():
            bad(at, kind, text)
    if failure:
        raise failure


def side(at: datetime, now: datetime) -> str:
    return "before" if at > now else "after"


def slots_ahead(now: datetime) -> list[datetime]:
    today = now.astimezone(studio.TZ).date()
    out = [datetime.combine(today + timedelta(days=d), clock.fromisoformat(t), studio.TZ) for d in (0, 1) for t in studio.CONFIG["slots"]]
    return sorted(at for at in out if now < at <= now + AHEAD and publish.platforms_for(at))


def before(at: datetime, h: dict, r: dict, answer: dict, now: datetime) -> None:
    """Buffer's side of a post that's still to come."""
    says = {}
    for service, pid in h["buffer"].items():
        p = answer.get(pid)
        if not p or p["status"] != "scheduled":
            says[f"buffer {service}"] = f"The {when(at)} post isn't waiting on {NAMES[service]} any more."
        elif not p.get("dueAt") or datetime.fromisoformat(p["dueAt"]) != at:
            says[f"buffer {service}"] = f"The {when(at)} post is set to another time on {NAMES[service]}."
        elif p.get("video") != h["video_url"]:
            says[f"buffer {service}"] = f"The {when(at)} post has another video on {NAMES[service]}."
    r.update(buffer_says=says, buffer_ok=not says, buffer_checked_at=iso(now),
             caption_ok=all((answer.get(pid) or {}).get("caption_ok") is not False for pid in h["buffer"].values()))


def after(at: datetime, h: dict, r: dict, answer: dict, now: datetime) -> None:
    """Did it go out?"""
    says, out = {}, r.setdefault("out", {})
    for service, pid in h["buffer"].items():
        p = answer.get(pid)
        if p and p["status"] == "sent":
            out[service] = {"at": p.get("sentAt"), "link": p.get("externalLink")}
        elif not p or p["status"] == "error" or now - at >= LATE:
            says[f"buffer {service}"] = f"The {when(at)} post didn't go out on {NAMES[service]}."
    r.update(buffer_says=says, sent_checked_at=iso(now))


def readings_due(hist: dict, readings: dict, now: datetime) -> list[tuple[dict, str]]:
    """Studio videos that just turned 24 or 72 hours old. Timed with the check after the same slot today, so the numbers come
    in a request that's made anyway."""
    return [(h, age) for at, h in sorted(hist.items()) if h.get("kind") in series.SERIES for age, hours in AGES.items()
            if timedelta(0) <= now - at - timedelta(hours=hours) - SENT_AFTER <= AGE_LATE
            and any(age not in readings.get(h["id"], {}).get(s, {}) for s in h["buffer"])]


def note_reading(readings: dict, h: dict, age: str, answer: dict, now: datetime) -> None:
    for service, pid in h["buffer"].items():
        p = answer.get(pid)
        if not p or p["status"] != "sent" or not p.get("sentAt") or p["metrics"].get("views") is None:
            continue  # missing stays missing
        sent = datetime.fromisoformat(p["sentAt"])
        rec = readings.setdefault(h["id"], {"title": h.get("title"), "slot": h["slot"]}).setdefault(service, {"sent_at": p["sentAt"], "link": p.get("externalLink")})
        upd = p.get("metricsUpdatedAt")
        rec.setdefault(age, {"age_hours": round((now - sent).total_seconds() / 3600, 1), "checked_at": iso(now),
                             "numbers_age_hours": round((datetime.fromisoformat(upd) - sent).total_seconds() / 3600, 1) if upd else None, **p["metrics"]})


def problems(data: dict, seen: dict, now: datetime, complete: bool) -> None:
    """Keep track of what's wrong, and text Yashas once about each thing that lasts."""
    book = data["problems"]
    for key, (text, at) in seen.items():
        p = book.setdefault(key, {"first_seen": iso(now)})
        if fixed := p.pop("fixed", None):
            p["first_seen"] = iso(now)
            if now - datetime.fromisoformat(fixed) > timedelta(hours=12):
                p.pop("texted", None)  # the same trouble on another day is a new problem
        p.update(text=text, last_seen=iso(now), slot=iso(at) if at else None)
    for key, p in book.items():
        if key not in seen and not p.get("fixed") and complete:
            p["fixed"] = iso(now)
            studio.log(f"guard: fixed: {p['text']}")
    hour = now.astimezone(studio.TZ).hour
    for key in seen:
        p = book[key]
        at = datetime.fromisoformat(p["slot"]) if p["slot"] else None
        soon = at is not None and at - now <= SOON
        lasts = soon or now - datetime.fromisoformat(p["first_seen"]) >= SETTLE or key == "check"
        if not lasts or p.get("texted"):
            continue
        if (hour >= QUIET[0] or hour < QUIET[1]) and not (soon and at > now):
            continue
        if text_yashas(f"Anatomy Ace: {p['text']} Open Conductor and tell the Main tab."):
            p["texted"] = iso(now)
            studio.ledger("post_problem", key=key, text=p["text"])


def text_yashas(msg: str) -> bool:
    if os.environ.get("STUDIO_NO_TEXT"):
        studio.log(f"(would text) {msg}")
        return True
    r = subprocess.run([str(studio.TEXT), msg], capture_output=True, text=True, timeout=120)
    studio.log(f"texted Yashas: {msg}" if r.returncode == 0 else f"text failed: {(r.stderr or r.stdout)[:200]}")
    return r.returncode == 0


def status() -> int:
    d = studio.read_json(path(), {})
    print(f"checked {d.get('updated_at')}: {'all well' if d.get('all_well') else 'NOT all well'}" + (f" (last look failed: {d['error']})" if d.get("error") else ""))
    for k, p in d.get("problems", {}).items():
        print(f"  {'fixed ' + p['fixed'][:16] if p.get('fixed') else 'OPEN'}  {p['text']}" + (f" (texted {p['texted'][:16]})" if p.get("texted") else ""))
    for slot, r in d.get("posts", {}).items():
        facts = {k: r[k] for k in ("video_ok", "file_ok", "platforms_ok", "buffer_ok", "caption_ok", "short_uploaded", "short_public") if k in r}
        print(f"{slot[:16]} {r['id']}: {facts}" + (f" out: {', '.join(r['out'])}" if r.get("out") else ""))
    for i, r in studio.read_json(readings_path(), {}).items():
        for s in ("instagram", "tiktok"):
            for a in AGES:
                if n := r.get(s, {}).get(a):
                    print(f"{i} {s}, as it was at {n['numbers_age_hours']} h (read at {n['age_hours']} h): " + ", ".join(f"{k} {n[k]}" for k in ("views", "averageTimeWatched", "shares", "saves", "comments") if k in n))
    return 0


if __name__ == "__main__":
    sys.exit(status())
