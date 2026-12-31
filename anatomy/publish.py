"""Queue Anatomy Ace reels: pick the next question, render it, upload it to R2 and schedule it on Buffer.

    python -m anatomy.publish plan               # what would be queued next (no secrets needed)
    python -m anatomy.publish render-only        # render the next posts into out/, post nothing
    python -m anatomy.publish publish            # render, upload and schedule (GitHub Actions only)
    python -m anatomy.publish list-channels      # the Buffer channels and their IDs
    python -m anatomy.publish check-setup        # Buffer channels and an R2 round trip; posts nothing

Every slot from config.json "start" on, within "days_ahead" days, gets one reel. Organs take turns in
"rotation" order and each organ's questions are used in bank order, so the schedule only depends on history.json.
Slots named in config "deepdive" and "formats" post finished videos from those series instead (anatomy/series.py:
deep dives, and the five rotating short formats), or a quiz if none is ready.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from . import hits, music, series

ROOT = Path(__file__).resolve().parent.parent
MUSIC_FROM = date(2026, 11, 1)  # posts from this day get original music (anatomy/music.py) instead of the old bed
CONFIG = json.loads((ROOT / "config.json").read_text())
HISTORY = ROOT / "history.json"
HINTS = ROOT / "hints.json"  # id -> "Hint: ..." for the Instagram first comment (first_comment_for)


def platforms_for(at: datetime, vid: str | None = None) -> list[str]:
    """The platforms a post of video `vid` at `at` goes to. Buffer caps YouTube posts per channel per day (2 from about Nov 22, 2026;
    1 since about Dec 21, none on the free plan since Dec 28), so config "platform_slots" gives YouTube no slot: the Mac
    uploads the daily Short itself (anatomy/shorts.py).
    Instagram and TikTok get every slot, except where the 3-a-day plan narrows Instagram: outside its slots, only a
    video named in "instagram_extra" ({"16:00": [ids]}, the strong ones) goes there too; anything else stays off it."""
    rules = dict(CONFIG.get("platform_slots", {}))
    local = at.astimezone(ZoneInfo("America/New_York"))
    hhmm, day = local.strftime("%H:%M"), local.date().isoformat()
    t = CONFIG.get("test_3_a_day_sports") or {}  # from Dec 22, 2026: Instagram 3 a day; "enabled": false reverts it
    if t.get("enabled") and t["from"] <= day <= t["until"]:
        extra = vid in t.get("instagram_extra", {}).get(hhmm, [])
        rules["instagram"] = t["instagram_slots"] + ([hhmm] if extra else [])
    return [p for p in CONFIG["platforms"] if p not in rules or hhmm in rules[p]]


def history() -> list[dict]:
    return json.loads(HISTORY.read_text()) if HISTORY.exists() else []


def banks(active_only: bool = True) -> dict[str, list[dict]]:
    """The quiz banks in the rotation (or every bank, including ones paused from the daily quiz)."""
    names = CONFIG["rotation"] + ([] if active_only else CONFIG.get("quiz_paused", []))
    return {name: json.loads((ROOT / "banks" / f"{name}.json").read_text()) for name in names}


def next_question(used: list[str], last_organ: str | None) -> dict | None:
    """The next organ after the last one posted (skipping organs with nothing left), and its first unused question."""
    order = CONFIG["rotation"]
    start = (order.index(last_organ) + 1) % len(order) if last_organ in order else 0
    all_banks = banks()
    for k in range(len(order)):
        organ = order[(start + k) % len(order)]
        fresh = [q for q in all_banks[organ] if q["id"] not in used]
        if fresh:
            return {**fresh[0], "organ": organ}
    return None


def unused_questions(used) -> int:
    used = set(used)
    return sum(q["id"] not in used for b in banks().values() for q in b)


def last_organ(hist: list[dict]) -> str | None:
    return next((h["organ"] for h in reversed(hist) if h.get("organ")), None)  # deep dives have no organ


def per_day(unused: int) -> int:
    """How many reels a day: config "ramp" steps up as the banks fill ([unused questions needed, reels a day]),
    and steps back down by itself if the Writer falls behind, so the account never runs dry."""
    return max(n for need, n in CONFIG["ramp"] if unused >= need)


def due_slots(now: datetime, hist: list[dict], unused: int) -> list[datetime]:
    """Slots from today through days_ahead that are still in the future (20+ minutes) and not queued yet, keeping
    at most max_queued posts waiting in Buffer (its free plan holds 10 per channel)."""
    tz = ZoneInfo(CONFIG["timezone"])
    taken = {h["slot"] for h in hist}
    waiting = sum(1 for h in hist if datetime.fromisoformat(h["slot"]) > now)
    # only after the last queued post, so day numbers always go out in order (a ramp-up adds slots to later days)
    after = max((datetime.fromisoformat(h["slot"]) for h in hist), default=now)
    first = max(date.fromisoformat(CONFIG["start"]), now.astimezone(tz).date())
    times = sorted(CONFIG["slots"][:per_day(unused)])  # slots are listed in the order they're added
    out = []
    for d in range(CONFIG["days_ahead"]):
        day = first + timedelta(days=d)
        for hhmm in times:
            at = datetime.combine(day, datetime.strptime(hhmm, "%H:%M").time(), tz)
            if at > now + timedelta(minutes=20) and at > after and at.isoformat() not in taken:
                out.append(at)
    return out[: max(0, CONFIG["max_queued"] - waiting)]


NO_QUIZ_FROM = "2026-12-22"  # planned slots from this day never default to a quiz


def plan_now() -> datetime:
    """One clock for every job of a run (PLAN_NOW), so the render jobs and the posting job agree on the plan."""
    fixed = os.environ.get("PLAN_NOW")
    return datetime.fromisoformat(fixed) if fixed else datetime.now(ZoneInfo("UTC"))


def plan(now: datetime | None = None) -> list[tuple[datetime, dict]]:
    now = now or plan_now()
    hist = history()
    used = [h["id"] for h in hist]
    last = last_organ(hist)
    out = []
    unused = unused_questions(used)
    hit_data = hits.load()
    for at in due_slots(now, hist, unused):
        name = series.series_for(at)
        if not name and series.settings("formats") and at.date().isoformat() >= NO_QUIZ_FROM:
            # Dec 21, 2026: quizzes are a dead format. A slot no series owns (09:30, 20:00, an off-day 18:00) takes a
            # ready studio video; it falls back to a quiz only when no studio video is ready at all.
            name = "formats"
        if name:
            today = tuple(q2.get("format") for at2, q2 in out if at2.date() == at.date() and q2.get("format"))
            # a series with a recent hit goes first (anatomy/hits.py); a hot format at most once a day
            on_day = set(today) | {h.get("format") for h in hist if datetime.fromisoformat(h["slot"]).astimezone(at.tzinfo).date() == at.date()}
            hot = tuple(s for s in hits.hot(name, at.date(), hit_data) if name != "formats" or s not in on_day)
            video = series.next_video(name, at, used, today, hot)
            if not video and name != "formats" and series.settings("formats"):
                # Dec 17, 2026: an empty deep-dive slot takes a studio video before it would ever take a quiz
                fhot = tuple(s for s in hits.hot("formats", at.date(), hit_data) if s not in on_day)
                video = series.next_video("formats", at, used, today, fhot)
                name = "formats" if video else name
            if video:
                out.append((at, {**video, "kind": name, "series": name, "day": len(hist) + len(out) + 1}))
                used.append(video["id"])
                continue
            print(f"::warning::no new {name} video is ready for {at:%b %d %H:%M}; posting a quiz there instead", file=sys.stderr)
        q = next_question(used, last)
        if q is None:
            print(f"::warning::the question banks are used up; nothing for {at:%b %d %H:%M}", file=sys.stderr)
            break
        q["day"] = len(hist) + len(out) + 1
        q["label"] = CONFIG["label"]
        if look_for(at):
            q["look"] = look_for(at)
        if at.date() >= MUSIC_FROM:  # an original track, never one of the last eight
            recent = [h["music"] for h in hist if h.get("music")] + [q2.get("music") for _, q2 in out]
            q["music"] = music.pick(q["day"] * 7919, avoid=[m for m in recent if m][-8:],
                                    styles=CONFIG.get("music_styles"))
            fixed = (CONFIG.get("slot_music") or {}).get(f"{at:%H:%M}")
            if fixed and at.date().isoformat() >= fixed.get("from", ""):  # a slot pinned to one track (config slot_music)
                q["music"] = fixed["track"]
        out.append((at, q))
        used.append(q["id"])
        last = q["organ"]
    for name in series.SERIES:
        if series.settings(name) and series.index(name):
            counts = series.left(name, used)
            low = {k: counts.get(k, 0) for k in series.settings(name).get("cycle", [name]) if counts.get(k, 0) < 4}
            if low:
                print(f"::warning::{name}: few videos left after this plan ({low}); make more", file=sys.stderr)
    left = unused_questions(used)
    if left < 14:
        print(f"::warning::only {left} unused anatomy questions left (about {left // per_day(left)} days)", file=sys.stderr)
    return out


def caption(q: dict) -> str:
    if q.get("kind") in series.SERIES:
        return series.caption(q)
    tags = CONFIG["hashtags"][:5]  # Instagram allows 5
    return (f"Day {q['day']} · {q['title']}: {q['question']}\n"
            "Comment your answer before the reveal 👇\n"
            "Follow for a new body part every day.\n\n"
            f"{CONFIG['credit']}. For learning only, not medical advice.\n"
            + " ".join(tags))


def youtube_title(q: dict) -> str:
    if q.get("kind") in series.SERIES:
        return series.youtube_title(q)
    return f"{q['question']} {q['title']} | Anatomy Check #{q['day']} #shorts"[:100]


def render(q: dict, out: Path) -> float:
    if q.get("kind") in series.SERIES:  # made and checked ahead of time; just download it
        return series.download(q, out)
    from .make import build
    return build(q, out)


def file_name(at: datetime, q: dict) -> str:
    return f"{at:%Y-%m-%d-%H%M}-{q['id']}"


def look_for(at: datetime) -> str | None:
    """The quiz look A/B test (config "quiz_look": {"slots", "from", "studio_days"}): from that date, quizzes in those
    slots alternate days between "studio" and "classic" ("odd": the 1st, 3rd, 5th... day counted from "from" is
    studio). None before the date (or with no test): the quiz renders and records exactly as before."""
    cfg = CONFIG.get("quiz_look")
    day = at.astimezone(ZoneInfo(CONFIG["timezone"])).date()
    if not cfg or day < date.fromisoformat(cfg["from"]):
        return None
    if f"{at.astimezone(ZoneInfo(CONFIG['timezone'])):%H:%M}" not in cfg["slots"]:
        return "classic"
    nth = (day - date.fromisoformat(cfg["from"])).days + 1
    return "studio" if (nth % 2 == 1) == (cfg.get("studio_days", "odd") == "odd") else "classic"


def notify_for(at: datetime) -> dict | None:
    """The trending-sound test (config "notify": {"service", "slots", "from", "note"}): that platform's post in these
    slots goes out as Buffer "Notify me", so Yashas can add a trending sound in the Instagram app before posting."""
    n = CONFIG.get("notify")
    if not n or f"{at:%H:%M}" not in n["slots"] or at.date().isoformat() < n["from"] or at.date().isoformat() > n.get("until", "9999"):
        return None
    return n


_HINTS: dict | None = None
_COMMENT_WARNED = False


def hints() -> dict[str, str]:
    global _HINTS
    if _HINTS is None:
        _HINTS = json.loads(HINTS.read_text()) if HINTS.exists() else {}
    return _HINTS


def hint_for(q: dict) -> str | None:
    """A video's hint: hints.json (id -> text) first, else the video's own "hint" (a series video's release json, or
    a quiz's bank item). Always "Hint: ..."; none means no first comment."""
    if q.get("first_comment"):  # a video can carry its own first comment (the follower series asks for the next topic)
        return q["first_comment"].strip()
    text = (hints().get(q["id"]) or q.get("hint") or "").strip()
    if not text:  # no hint written: every post still gets a question that invites a reply
        fc = CONFIG.get("first_comment") or {}
        kind = q.get("format") or ("deepdive" if q.get("kind") == "deepdive" else "quiz")
        return fc.get(kind) or fc.get("default")
    if not text:
        return None
    return text if text.lower().startswith("hint:") else f"Hint: {text}"


def first_comment_for(at: datetime, q: dict, service: str, notify: str | None = None) -> str | None:
    """The Instagram first comment for a post (config "first_comment": {"instagram": true, "from": "YYYY-MM-DD"}):
    its hint, on Instagram only, from that date, never on a Notify-me post (those are finished by hand)."""
    fc = CONFIG.get("first_comment") or {}
    if service != "instagram" or notify or not fc.get("instagram") or at.date().isoformat() < fc.get("from", ""):
        return None
    return hint_for(q)


def confirm_first_comment(post_id: str, text: str) -> bool | None:
    """Read the post back from Buffer and check it kept the first comment (Buffer once dropped firstComment on posts
    made through the API). A miss only warns, once per run: the post itself is fine either way."""
    global _COMMENT_WARNED
    from . import buffer
    try:
        kept = buffer.first_comment(post_id)
    except Exception as e:
        ok, why = None, f"couldn't read the post back ({e})"
    else:
        ok = (kept or "").strip() == text.strip()
        why = "Buffer didn't keep it" if not kept else f"Buffer kept different text: {kept!r}"
    if ok:
        print(f"  first comment saved on {post_id}")
    elif not _COMMENT_WARNED:
        _COMMENT_WARNED = True
        print(f"::warning::Instagram first comment not confirmed on post {post_id}: {why}. The posts still go out, "
              "without the hint.", file=sys.stderr)
    else:
        print(f"  first comment not confirmed on {post_id}: {why}")
    return ok


def queue_post(ch: dict, q: dict, url: str, due: str, cover_ms: int, note: str | None = None,
               comment: str | None = None) -> tuple[str, bool | None]:
    """Schedule one post; with a first comment, read it back. Returns the post ID and whether the comment was kept
    (None: no comment, or it couldn't be checked)."""
    from . import buffer
    comment = comment if ch["service"].lower() == "instagram" and not note else None
    pid = buffer.schedule_video(ch, caption(q), url, due, title=youtube_title(q), thumbnail_ms=cover_ms, notify=note,
                                first_comment=comment)
    return pid, (confirm_first_comment(pid, comment) if comment else None)


def entry(at: datetime, q: dict, url: str, seconds: float, posts: dict) -> dict:
    return {"slot": at.isoformat(), "day": q["day"], "id": q["id"], "organ": q.get("organ"),
            "title": q["title"], "video_url": url, "video_seconds": round(seconds, 2), "buffer": posts,
            **({"kind": q["kind"]} if q.get("kind") else {}), **({"format": q["format"]} if q.get("format") else {}),
            **({"music": q["music"]} if q.get("music") else {}), **({"hot": q["hot"]} if q.get("hot") else {}),
            **({"look": q["look"]} if q.get("look") else {})}


def render_one(slot: str) -> int:
    """Render the reel planned for one slot (each runs on its own GitHub machine)."""
    at, q = next((at, q) for at, q in plan() if at.isoformat() == slot)
    out = ROOT / "out" / f"{file_name(at, q)}.mp4"
    seconds = render(q, out)
    out.with_suffix(".json").write_text(json.dumps({"slot": slot, "id": q["id"], "seconds": seconds}))
    print(f"rendered {out.name} ({seconds:.1f} s): Day {q['day']} {q['id']} for {at:%a %b %d %I:%M %p} ET")
    return 0


def retry_failed(hist: list[dict], channels: list[dict]) -> int:
    """Posts from the last 3 days a platform failed to publish: queue each again once, 15 minutes from now (same
    video and caption). One that fails after its retry is reported once, never looped. Returns failures."""
    from . import buffer
    now, failures, changed = datetime.now(ZoneInfo("UTC")), 0, False
    banks_by_id = {q["id"]: q for b in banks(active_only=False).values() for q in b}
    for h in hist:
        if datetime.fromisoformat(h["slot"]) < now - timedelta(days=3):
            continue
        for service, pid in list(h["buffer"].items()):
            if service not in platforms_for(datetime.fromisoformat(h["slot"]), h["id"]) or service in h.get("dropped", []):
                continue  # a YouTube post outside its daily slot: Buffer would refuse a retry too
            try:
                if buffer.post_status(pid).get("status") != "error":
                    continue
            except Exception:
                continue
            print(f"Day {h['day']} {h['id']} failed on {service} in Buffer.")
            if service in h.get("retried", {}):
                if service not in h.get("gave_up", []):
                    h.setdefault("gave_up", []).append(service)
                    print(f"::error::Day {h['day']} on {service} failed again after one retry; check Buffer.", file=sys.stderr)
                    failures += 1
                    changed = True
                continue
            if h.get("kind") in series.SERIES:
                q = next((v for v in series.index(h["kind"]) if v["id"] == h["id"]), None)
                if q is None:
                    print(f"::error::{h['id']} isn't in the {h['kind']} index any more; not retried.", file=sys.stderr)
                    failures += 1
                    continue
                q = {**q, "kind": h["kind"], "series": h["kind"]}
            else:
                q = {**banks_by_id[h["id"]], "day": h["day"]}
            due = (now + timedelta(minutes=15)).isoformat()
            try:
                ch = buffer.channel_for(service, channels, CONFIG["channels"].get(service))
                comment = h.get("first_comment") if service == "instagram" and h.get("notify") != service else None
                new, _ = queue_post(ch, q, h["video_url"], due, int((h["video_seconds"] - 0.25) * 1000), comment=comment)
            except Exception as e:
                if service == "youtube" and any(k in str(e) for k in ("maximum number of posts YouTube allows",
                                                                    "daily posting limit")):
                    # Buffer allows 1 YouTube post a day (2 until Dec 2026) and that day's is taken: a retry can never
                    # fit, so skip that Short quietly instead of failing (and emailing) on every run (Dec 12, 2026; act-reels #134)
                    h.setdefault("gave_up", []).append(service)
                    print(f"  YouTube is full that day; Day {h['day']}'s Short is skipped.")
                    changed = True
                    continue
                print(f"::error::Retry on {service} failed: {e}", file=sys.stderr)
                failures += 1
                continue
            h.setdefault("retried", {})[service] = pid
            h["buffer"][service] = new
            changed = True
            print(f"  queued again on {service}: {new}")
    if changed:
        HISTORY.write_text(json.dumps(hist, indent=2) + "\n")
    return failures


def post() -> int:
    """Upload and schedule the rendered reels in slot order, stopping at the first one that's missing, so the
    questions and day numbers stay in order (the next run renders the missing one again)."""
    from . import buffer, storage

    hist = history()
    channels = buffer.channels()
    failed = 0
    for at, q in plan():
        out = ROOT / "out" / f"{file_name(at, q)}.mp4"
        if not out.exists():
            print(f"::warning::{out.name} wasn't rendered; it and the slots after it wait for the next run", file=sys.stderr)
            return 1
        if at < datetime.now(ZoneInfo("UTC")) + timedelta(minutes=5):
            print(f"::warning::{out.name} is too close to its time to schedule; skipping", file=sys.stderr)
            continue
        seconds = json.loads(out.with_suffix(".json").read_text())["seconds"]
        url = storage.upload_to_r2(out, out.name, CONFIG["r2"])
        cover_ms = int((seconds - 0.25) * 1000)  # the designed cover frame is the last half second
        posts, sent_comment = {}, {}
        for service in platforms_for(at, q["id"]):
            try:
                ch = buffer.channel_for(service, channels, CONFIG["channels"].get(service))
                hand = notify_for(at)
                note = hand["note"] if hand and service == hand["service"] else None
                comment = first_comment_for(at, q, service, note)
                posts[service], saved = queue_post(ch, q, url, at.astimezone(ZoneInfo("UTC")).isoformat(), cover_ms,
                                                   note=note, comment=comment)
                if comment:
                    sent_comment = {"first_comment": comment, "first_comment_saved": saved}
                print(f"queued Day {q['day']} {q['id']} on {service} for {at:%a %b %d %I:%M %p} ET: {posts[service]}")
            except Exception as e:  # one network failing shouldn't stop the others
                failed += 1
                print(f"::error::{service} failed for {q['id']}: {e}", file=sys.stderr)
        if not posts:
            return 1
        hist.append({**entry(at, q, url, seconds, posts), **sent_comment})
        hand = notify_for(at)
        if hand and hand["service"] in posts:
            hist[-1]["notify"] = hand["service"]
        HISTORY.write_text(json.dumps(hist, indent=2) + "\n")
    try:
        failed += retry_failed(hist, channels)
    except Exception as e:
        print(f"::warning::Couldn't check for failed posts: {e}", file=sys.stderr)
    return 1 if failed else 0


def publish(dry: bool) -> int:
    from . import buffer, storage

    todo = plan()[: int(os.environ.get("LIMIT") or 0) or None]  # LIMIT=1 for a quick test
    if not todo:
        print("Nothing to queue: every slot in the window is already scheduled.")
        return 0
    hist = history()
    channels = None if dry else buffer.channels()
    failed = 0
    for at, q in todo:
        name = f"{at:%Y-%m-%d-%H%M}-{q['id']}"
        out = ROOT / "out" / f"{name}.mp4"
        seconds = render(q, out)
        print(f"rendered {out.name} ({seconds:.1f} s): Day {q['day']} {q['id']} for {at:%a %b %d %I:%M %p} ET")
        if dry:
            continue
        url = storage.upload_to_r2(out, f"{name}.mp4", CONFIG["r2"])
        cover_ms = int((seconds - 0.25) * 1000)  # the designed cover frame is the last half second
        posts, sent_comment = {}, {}
        for service in platforms_for(at, q["id"]):
            try:
                ch = buffer.channel_for(service, channels, CONFIG["channels"].get(service))
                hand = notify_for(at)
                note = hand["note"] if hand and service == hand["service"] else None
                comment = first_comment_for(at, q, service, note)
                posts[service], saved = queue_post(ch, q, url, at.astimezone(ZoneInfo("UTC")).isoformat(), cover_ms,
                                                   note=note, comment=comment)
                if comment:
                    sent_comment = {"first_comment": comment, "first_comment_saved": saved}
                print(f"  queued on {service}: {posts[service]}")
            except Exception as e:  # one network failing shouldn't stop the others
                failed += 1
                print(f"::error::{service} failed for {q['id']}: {e}", file=sys.stderr)
        if not posts:
            continue
        hist.append({**entry(at, q, url, seconds, posts), **sent_comment})
        hand = notify_for(at)
        if hand and hand["service"] in posts:
            hist[-1]["notify"] = hand["service"]
        HISTORY.write_text(json.dumps(hist, indent=2) + "\n")
    return 1 if failed else 0


def metrics_summary(metrics: dict) -> dict | None:
    """What Reels HQ shows: all-time totals and, per platform, posts, views and the average share watched at 1 day."""
    recs = list(metrics.get("posts", {}).values())
    if not recs:
        return None
    def total(vals):
        vals = [v for v in vals if isinstance(v, (int, float))]
        return sum(vals) if vals else None
    by_platform = []
    for platform in CONFIG["platforms"]:
        items = [r for r in recs if r.get("platform") == platform]
        watch = [100 * r["snapshots"]["1d"]["averageTimeWatched"] / r["video_seconds"] for r in items
                 if r.get("video_seconds") and isinstance(r.get("snapshots", {}).get("1d", {}).get("averageTimeWatched"), (int, float))]
        by_platform.append({"platform": platform, "posts": len(items), "views": total(r.get("latest", {}).get("views") for r in items),
                            "watched": round(sum(watch) / len(watch), 1) if watch else None, "watch_samples": len(watch)})
    return {"updated_at": metrics.get("updated_at"),
            "totals": {m: total(r.get("latest", {}).get(m) for r in recs) for m in ("views", "reactions", "comments", "shares", "saves")},
            "by_platform": by_platform}


def queued(now: datetime | None = None) -> list[dict]:
    """History entries still waiting in Buffer (due 30+ minutes from now): the posts a re-render can still fix.
    ONLY="fmt-types-164, dd-x" (the workflow's "only" box) keeps it to those videos, so one fix doesn't re-upload
    every queued post."""
    now = now or plan_now()
    only = {i.strip() for i in os.environ.get("ONLY", "").replace(";", ",").split(",") if i.strip()}
    return [h for h in history() if datetime.fromisoformat(h["slot"]) > now + timedelta(minutes=30)
            and (not only or h["id"] in only)]


def queued_question(h: dict) -> dict:
    """What a queued post was made from: its bank question, or its series video (downloaded again, so a video that
    was re-rendered and republished on the release comes back fixed)."""
    if h.get("kind") in series.SERIES:
        video = next((v for v in series.index(h["kind"]) if v["id"] == h["id"]), None)
        if video is None:
            raise LookupError(f"{h['id']} isn't in the {h['kind']} index")
        return {**video, "kind": h["kind"], "series": h["kind"], "day": h["day"]}
    q = next(q for b in banks(active_only=False).values() for q in b if q["id"] == h["id"])
    return {**q, "organ": h.get("organ"), "day": h["day"], "label": CONFIG["label"],
            **({"music": h["music"]} if h.get("music") else {}), **({"look": h["look"]} if h.get("look") else {})}


def render_queued(slot: str) -> int:
    """Re-render one queued post with the current templates (a render job of the rerender-queued action)."""
    h = next(h for h in history() if h["slot"] == slot)
    q = queued_question(h)
    out = ROOT / "out" / f"{file_name(datetime.fromisoformat(slot), q)}-v{datetime.now(ZoneInfo('UTC')):%H%M}.mp4"
    seconds = render(q, out)
    out.with_suffix(".json").write_text(json.dumps({"slot": slot, "id": q["id"], "seconds": seconds, "rerender": True}))
    print(f"re-rendered {out.name} ({seconds:.1f} s) for the queued Day {h['day']} {h['id']}")
    return 0


def swap_queued() -> int:
    """Upload each re-rendered video and swap it into the same Buffer posts (same post IDs, time and caption)."""
    from . import buffer, storage
    hist, failed = history(), 0
    for meta in sorted((ROOT / "out").glob("*.json")):
        info = json.loads(meta.read_text())
        if not info.get("rerender"):
            continue
        h = next((x for x in hist if x["slot"] == info["slot"] and x["id"] == info["id"]), None)
        video = meta.with_suffix(".mp4")
        if h is None or not video.exists() or datetime.fromisoformat(h["slot"]) <= datetime.now(ZoneInfo("UTC")) + timedelta(minutes=10):
            print(f"::warning::{meta.stem}: not queued any more (or too close to its time); left as it was", file=sys.stderr)
            continue
        url = storage.upload_to_r2(video, video.name, CONFIG["r2"])
        q = queued_question(h)
        cover_ms = int((info["seconds"] - 0.25) * 1000)
        for service, pid in h["buffer"].items():
            try:
                buffer.replace_video(pid, service, url, cover_ms, title=youtube_title(q),
                                     **({"first_comment": h["first_comment"]} if service == "instagram" and h.get("first_comment") else {}))
                print(f"swapped the video for Day {h['day']} {h['id']} on {service}")
            except Exception as e:
                failed += 1
                print(f"::error::{service} swap failed for {h['id']}: {e}", file=sys.stderr)
        if q.get("series") and q.get("music"):  # a re-made series video may carry a different track
            h["music"] = q["music"]
        h.update(video_url=url, video_seconds=round(info["seconds"], 2), rerendered=datetime.now(ZoneInfo("UTC")).date().isoformat())
        HISTORY.write_text(json.dumps(hist, indent=2) + "\n")
    return 1 if failed else 0


def recaption(now: datetime | None = None) -> int:
    """Put a series video's current caption and title (its index entry) on the posts already in Buffer: same posts, time
    and video link. ONLY must name the videos. Reads every post before the first edit and once after the last, and
    changes nothing if a post isn't exactly what history says."""
    from . import buffer
    if not os.environ.get("ONLY", "").strip():
        print("::error::recaption needs the video ids in \"only\"", file=sys.stderr)
        return 1
    todo = [(h, queued_question(h)) for h in queued(now)]
    before = buffer.read_posts([pid for h, _ in todo for pid in h["buffer"].values()]) if todo else {}
    if not todo:
        print("::error::no queued post for " + os.environ["ONLY"], file=sys.stderr)
        return 1
    for h, _ in todo:
        for service, pid in h["buffer"].items():
            p = before.get(pid) or {}
            if p.get("status") != "scheduled" or not p.get("dueAt") or datetime.fromisoformat(p["dueAt"]) != datetime.fromisoformat(h["slot"]):
                print(f"::error::{service} {pid} isn't waiting for {h['slot']} ({p.get('status')}, {p.get('dueAt')}); nothing changed", file=sys.stderr)
                return 1
    if all((before[pid].get("text") or "").strip() == caption(q).strip() for h, q in todo for pid in h["buffer"].values()):
        print("::error::Buffer already has this caption. If it was just changed, the index may still be the old copy; try again in 10 minutes", file=sys.stderr)
        return 1
    failed = 0
    for h, q in todo:
        for service, pid in h["buffer"].items():
            try:
                buffer.replace_video(pid, service, h["video_url"], int((h["video_seconds"] - 0.25) * 1000), title=youtube_title(q), text=caption(q),
                                     **({"first_comment": h["first_comment"]} if service == "instagram" and h.get("first_comment") else {}))
            except Exception as e:
                failed += 1
                print(f"::error::{service} caption not changed for {h['id']}: {e}", file=sys.stderr)
    after = buffer.read_posts(list(before))
    for h, q in todo:
        for service, pid in h["buffer"].items():
            a, b = after.get(pid) or {}, before[pid]
            same = {k: a.get(k) == b.get(k) for k in ("status", "dueAt", "assets")}
            ok = (a.get("text") or "").strip() == caption(q).strip() and all(same.values())
            failed += not ok
            print(f"{'ok' if ok else '::error::check this post'}: {h['id']} {service} {pid} due {a.get('dueAt')}; unchanged: {same}\n"
                  f"video: {json.dumps(a.get('assets'))} (before: {json.dumps(b.get('assets'))})\n{a.get('text')}\n")
    return 1 if failed else 0


def read_queued(now: datetime | None = None) -> int:
    """Read-only, one Buffer call: is each queued post named in ONLY really waiting at its time, with the video in history
    and that video's caption?"""
    from . import buffer
    todo = queued(now) if os.environ.get("ONLY", "").strip() else []
    if not todo:
        print("::error::no queued post for these ids (put them in \"only\")", file=sys.stderr)
        return 1
    posts, bad = buffer.read_posts([pid for h in todo for pid in h["buffer"].values()]), 0
    for h in todo:
        for service, pid in h["buffer"].items():
            p = posts.get(pid) or {}
            right = {"waiting": p.get("status") == "scheduled",
                     "time": bool(p.get("dueAt")) and datetime.fromisoformat(p["dueAt"]) == datetime.fromisoformat(h["slot"]),
                     "video": [a.get("source") for a in p.get("assets") or []] == [h["video_url"]],
                     "caption": (p.get("text") or "").strip() == caption(queued_question(h)).strip()}
            bad += not all(right.values())
            print(f"{'ok' if all(right.values()) else '::error::check this post'}: {h['id']} {service} {pid} due {p.get('dueAt')} {right}\n{p.get('text')}\n")
    return 1 if bad else 0


def check_posts() -> int:
    """For the Mac's post check (anatomy/guard.py): Buffer's facts about the posts of the videos in ONLY, past or to come,
    in out/post-check.json. Judges nothing and changes nothing."""
    from . import buffer
    ids = {i.strip() for i in os.environ.get("ONLY", "").split(",") if i.strip()}
    todo = [(h, service, pid) for h in history() if h["id"] in ids for service, pid in h["buffer"].items()]
    posts = buffer.read_posts([pid for _, _, pid in todo]) if todo else {}
    now, out = datetime.now(ZoneInfo("UTC")), {}

    def caption_ok(h: dict, p: dict) -> bool | None:
        if datetime.fromisoformat(h["slot"]) <= now:
            return None
        try:
            return (p.get("text") or "").strip() == caption(queued_question(h)).strip()
        except (Exception, SystemExit) as e:  # noqa: BLE001 - the video's own text can't be read: not known, not wrong
            print(f"{h['id']}: no caption to compare ({e})")
            return None

    for h, service, pid in todo:
        p = posts.get(pid)
        out[pid] = p and {"id": h["id"], "service": service, **{k: p.get(k) for k in ("status", "dueAt", "sentAt", "externalLink", "metricsUpdatedAt")},
                          "video": next((a.get("source") for a in p.get("assets") or []), None),
                          "caption_ok": caption_ok(h, p),
                          "metrics": {m["type"]: m["value"] for m in p.get("metrics") or []}}
    (ROOT / "out").mkdir(exist_ok=True)
    (ROOT / "out" / "post-check.json").write_text(json.dumps(
        {"token": os.environ.get("TOKEN", ""), "checked_at": now.isoformat(), "posts": out}, indent=1) + "\n")
    print(f"{len(out)} posts read")
    return 0


def promotions(spec: str) -> list[tuple[str, str]]:
    """PROMOTE="2026-11-14 12:30=fmt-types-02; 2026-11-14 16:00=fmt-types-03": queued slots (Eastern) and the
    series video each should post instead."""
    tz = ZoneInfo(CONFIG["timezone"])
    out = []
    for part in filter(None, (p.strip() for p in spec.replace("\n", ";").split(";"))):
        when, vid = (x.strip() for x in part.split("="))
        out.append((datetime.strptime(when, "%Y-%m-%d %H:%M").replace(tzinfo=tz).isoformat(), vid))
    return out


def promote(spec: str, now: datetime | None = None) -> int:
    """Sequels after a hit, sooner than the plan would post them (the Red Pen Prep move: more of a hit within a
    day). Each named queued post becomes the named series video: same Buffer posts, time and day number, new video,
    caption and YouTube title. What it replaces goes back to unused, so it simply posts later. History records
    "promoted" (the date) and "replaced" (the old id)."""
    from . import buffer, storage
    now = now or datetime.now(ZoneInfo("UTC"))
    hist, failed = history(), 0
    used = {h["id"] for h in hist}
    uneven = set()  # slots whose new video goes to other platforms than the old one (a strong video at 16:00)
    for slot, vid in promotions(spec):
        h = next((x for x in hist if x["slot"] == slot), None)
        if h is None or datetime.fromisoformat(slot) <= now + timedelta(minutes=30):
            print(f"::error::{slot}: no queued post there (or it's within 30 minutes); not changed", file=sys.stderr)
            failed += 1
            continue
        if vid in series.never_post():
            print(f"::error::{vid} is on config.json's never_post list; not promoted to {slot}", file=sys.stderr)
            failed += 1
            continue
        if vid in used:
            print(f"::error::{vid} is already in history; not promoted to {slot}", file=sys.stderr)
            failed += 1
            continue
        name, video = next(((n, v) for n in series.SERIES for v in series.index(n) if v["id"] == vid), (None, None))
        if video is None:
            print(f"::error::{vid} isn't in any series index", file=sys.stderr)
            failed += 1
            continue
        q = {**video, "kind": name, "series": name, "day": h["day"]}
        text, title = caption(q), youtube_title(q)  # before any download or edit, so a bad video changes nothing
        out = ROOT / "out" / f"{file_name(datetime.fromisoformat(slot), q)}.mp4"
        seconds = render(q, out)
        url = storage.upload_to_r2(out, out.name, CONFIG["r2"])
        cover_ms = int((seconds - 0.25) * 1000)
        ok = {}
        for service, pid in h["buffer"].items():
            try:
                buffer.replace_video(pid, service, url, cover_ms, title=title, text=text)
                ok[service] = pid
                print(f"Day {h['day']} {slot}: {h['id']} -> {vid} on {service}")
            except Exception as e:
                failed += 1
                print(f"::error::{service} promote failed for {slot}: {e}", file=sys.stderr)
        if not ok:
            continue
        if len(ok) < len(h["buffer"]):
            print(f"::error::{slot} is now mixed (only {sorted(ok)} changed); fix the rest in Buffer", file=sys.stderr)
        new = {**entry(datetime.fromisoformat(slot), q, url, seconds, h["buffer"]),
               "promoted": now.date().isoformat(), "replaced": h["id"]}
        hist[hist.index(h)] = new
        used.add(vid)
        HISTORY.write_text(json.dumps(hist, indent=2) + "\n")
        at = datetime.fromisoformat(slot)
        if set(platforms_for(at, vid)) != set(platforms_for(at, h["id"])):
            uneven.add(slot)
    if uneven:
        failed += fill_missing(now, uneven)
    return 1 if failed else 0


def fill_missing(now: datetime | None = None, slots: set[str] | None = None) -> int:
    """Queued posts missing a platform in CONFIG["platforms"] (a network refused it, or its channel was down): schedule
    that platform now with the post's own video, caption and time. History gets the new post id. Posts on a platform
    their slot no longer uses (platforms_for changed after they were queued) are deleted; history keeps the old id
    under "dropped". `slots` limits it to those slots (promote uses it)."""
    from . import buffer
    now = now or datetime.now(ZoneInfo("UTC"))
    hist, channels, failed = history(), buffer.channels(), 0
    for h in hist:
        at = datetime.fromisoformat(h["slot"])
        if at <= now + timedelta(minutes=20) or (slots is not None and h["slot"] not in slots):
            continue
        extra = [s for s in h["buffer"] if s in CONFIG["platforms"] and s not in platforms_for(at, h["id"])]
        for service in extra:  # a slot rule changed after it was queued (the 3-a-day test): that post comes out
            try:
                buffer.delete_post(h["buffer"][service])
                h.setdefault("dropped", {})[service] = h["buffer"].pop(service)
                print(f"removed {service} from Day {h['day']} {h['id']} at {at:%a %b %d %I:%M %p} (not a {service} slot)")
            except Exception as e:
                failed += 1
                print(f"::error::couldn't remove {service} from {h['id']}: {e}", file=sys.stderr)
        missing = [s for s in platforms_for(at, h["id"]) if s not in h["buffer"]]
        if not missing:
            if extra:
                HISTORY.write_text(json.dumps(hist, indent=2) + "\n")
            continue
        q = queued_question(h)
        cover_ms = int((h["video_seconds"] - 0.25) * 1000)
        for service in missing:
            try:
                ch = buffer.channel_for(service, channels, CONFIG["channels"].get(service))
                pid, _ = queue_post(ch, q, h["video_url"], at.astimezone(ZoneInfo("UTC")).isoformat(), cover_ms)
                h["buffer"][service] = pid
                print(f"added {service} for Day {h['day']} {h['id']} at {at:%a %b %d %I:%M %p}: {pid}")
            except Exception as e:
                failed += 1
                print(f"::error::{service} still failed for {h['id']}: {e}", file=sys.stderr)
        HISTORY.write_text(json.dumps(hist, indent=2) + "\n")
    return 1 if failed else 0


def write_status() -> None:
    """status.json: what Reels HQ shows for Anatomy Ace (stock, daily rate, recent and queued posts). The daily
    workflow commits it, so the dashboard reads one public file instead of every bank."""
    hist = history()
    used = {h["id"] for h in hist}
    all_banks = banks()
    unused = unused_questions(used)
    mpath = ROOT / "metrics.json"
    metrics = json.loads(mpath.read_text()) if mpath.exists() else {}
    sent = set(metrics.get("posts", {}))  # Buffer post IDs the tracker has seen go out
    run = os.environ.get("GITHUB_RUN_ID")
    flag = os.environ.get("PUBLISHING_ENABLED")
    status = {
        "generated_at": datetime.now(ZoneInfo("UTC")).replace(microsecond=0).isoformat(),
        "run_url": f"https://github.com/Yashasdev/anatomy-reels/actions/runs/{run}" if run else None,
        "publishing": None if flag is None else flag.strip().lower() == "true",
        "name": CONFIG["name"], "platforms": CONFIG["platforms"],
        "per_day": per_day(unused), "unused": unused, "total": unused + len(used), "posted": len(hist),
        "ramp": CONFIG["ramp"],
        "series": {n: {"slots": series.settings(n).get("slots", []), "from": series.settings(n).get("from"),
                       "cycle": series.settings(n).get("cycle"), "posted": sum(h.get("kind") == n for h in hist)}
                   for n in series.SERIES if series.settings(n)},
        "banks": {n: {"total": len(b), "unused": sum(q["id"] not in used for q in b)} for n, b in all_banks.items()},
        # series with a recent hit (anatomy/hits.py) and what's left of them; make_more: under 3 left
        "hot": hits.report(datetime.now(ZoneInfo(CONFIG["timezone"])).date(), used),
        "posts": [{"slot": h["slot"], "day": h["day"], "id": h["id"], "organ": h["organ"], "title": h["title"],
                   "video_url": h["video_url"], "platforms": sorted(h["buffer"]),
                   "sent": sorted(pl for pl, pid in h["buffer"].items() if pid in sent)} for h in hist[-30:]],
        "metrics": metrics_summary(metrics),
    }
    (ROOT / "status.json").write_text(json.dumps(status, indent=1) + "\n")


def main() -> int:
    action = sys.argv[1] if len(sys.argv) > 1 else "plan"
    if action == "plan":
        for at, q in plan():
            print(f"{at:%a %b %d %I:%M %p}  Day {q['day']}  {q['id']}  {q['title']}: {q['question']}")
        return 0
    if action == "status":
        write_status()
        return 0
    if action == "plan-json":  # for the workflow: one render job per slot
        print(json.dumps([at.isoformat() for at, _ in plan()]))
        return 0
    if action == "render-one":
        return render_one(sys.argv[2])
    if action == "queued-json":  # for the workflow's rerender-queued action: one render job per queued post
        print(json.dumps([h["slot"] for h in queued()]))
        return 0
    if action == "render-queued":
        return render_queued(sys.argv[2])
    if action == "swap-queued":
        return swap_queued()
    if action == "check-posts":
        return check_posts()
    if action == "read-queued":
        return read_queued()
    if action == "recaption":
        return recaption()
    if action == "fill-missing":
        return fill_missing()
    if action == "promote":
        return promote(os.environ.get("PROMOTE", ""))
    if action == "post":
        return post()
    if action in ("render-only", "publish"):
        return publish(dry=action == "render-only")
    from . import buffer, storage
    if action == "list-channels":
        for c in buffer.channels():
            print(f"{c['service']:10} {c['id']}  {c['name']}  paused={c['isQueuePaused']}")
        return 0
    if action == "show-posts":  # read-only: what Buffer says happened to every post in history
        bad = 0
        now = datetime.now(ZoneInfo("UTC"))
        for h in history():
            due = datetime.fromisoformat(h["slot"])
            for service, pid in h["buffer"].items():
                try:
                    st = buffer.post_status(pid)
                    status, link = st.get("status"), st.get("externalLink") or ""
                except Exception as e:
                    status, link = f"unreadable ({e})", ""
                late = due < now - timedelta(minutes=30) and status != "sent"
                bad += late
                print(f"{'PROBLEM ' if late else ''}Day {h['day']:>2} {h['id']:12} {due:%b %d %I:%M %p} {service:9} {status} {link}")
        print(f"{bad} post(s) past their time without going out" if bad else "Every post past its time went out.")
        return 1 if bad else 0
    if action == "check-setup":
        problems = []
        chans = buffer.channels()
        for service in CONFIG["platforms"]:
            try:
                ch = buffer.channel_for(service, chans, CONFIG["channels"].get(service))
                print(f"Buffer {service}: {ch['name']} ({ch['id']})" + ("  QUEUE PAUSED" if ch["isQueuePaused"] else ""))
            except Exception as e:
                problems.append(str(e))
        err = storage.round_trip(CONFIG["r2"], "setup-check.txt")
        print("R2 round trip: " + (err or "ok"))
        problems += [err] if err else []
        for p in problems:
            print(f"::error::{p}", file=sys.stderr)
        return 1 if problems else 0
    raise SystemExit(f"unknown action {action!r}")


if __name__ == "__main__":
    sys.exit(main())
