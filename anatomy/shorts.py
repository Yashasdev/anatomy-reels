"""The daily YouTube Short, uploaded straight to YouTube from the Mac (Yashas, Dec 30, 2026: Buffer's free plan stopped
publishing Shorts). The studio queue calls `daily` at the end of every pass (anatomy/studio.py), after the promotions.

The evening before (config "youtube_direct": "upload_after"), the video queued for the next 09:30 slot goes up through the
long-form line's Apps Script bridge (~/anatomy-longform/yt.py, the official YouTube Data API): private, with publishAt set
to that slot, and the same file, title and caption as Instagram. One Short a day.

It never uploads twice. ~/.anatomy-studio/shorts/ledger.json holds each video's YouTube id and its upload session, saved
the moment it opens, so a pass that dies carries on with the same upload. A title already on the channel is refused. If
the slot's video changes after its upload, the old one is parked (private, no date) before the new one goes up; a parked
video that comes back is rescheduled, not uploaded again.

On Mondays the long-form uploads go first (its data/videos.json is read, never written). Anything that goes wrong is an
"attention" line in ledger.jsonl for the studio chat; it never touches the Instagram and TikTok posts.

Once a day (`views`, from "read_after") it reads how the Shorts already out are doing. Every reading, watch time included,
stays in ~/.anatomy-studio/shorts/views.json; only views, likes and comments go to shorts.json on the formats release,
which GitHub's Tracker (anatomy/track.py) merges into metrics.json. The Mac never writes metrics.json itself.

    python -m anatomy.shorts status     # the next Short, what's recorded, and the latest numbers
"""

from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import time
from datetime import datetime, time as clock, timedelta
from pathlib import Path

from . import publish, series, stock, studio

LONGFORM = Path.home() / "anatomy-longform"
CUTOFF = timedelta(minutes=45)  # no upload starts closer than this to its slot (YouTube still has to process it)
MAX_TRIES = 5  # uploads opened for one slot before giving up on it
BUDGET = 20 * 60  # seconds one pass may spend sending a video
READ_DAYS = 33  # the Tracker's last snapshot is at 30 days, taken up to 2 days late
COUNTS = {"views": "viewCount", "reactions": "likeCount", "comments": "commentCount"}  # Buffer's names: YouTube's
WATCH = "views,averageViewDuration,averageViewPercentage"
# how YouTube says the channel or the API is out of uploads for the day
LIMIT_WORDS = ("uploadLimitExceeded", "exceeded the number of videos", "quotaExceeded", "exceeded your quota", "rateLimitExceeded")


class Refused(Exception):
    """This video must not be uploaded for this slot (trying again wouldn't change that)."""


def cfg() -> dict:
    return studio.CONFIG.get("youtube_direct", {})


def ledger_path() -> Path:
    return studio.HOME / "shorts" / "ledger.json"


def load() -> dict:
    """The record of what's on YouTube. A missing file is a fresh start; an unreadable one stops the pass, because
    treating it as empty could upload everything again."""
    p = ledger_path()
    return json.loads(p.read_text()) if p.exists() else {}


def save(led: dict) -> None:
    studio.write_json(ledger_path(), led)


def bridge():
    """The long-form line's bridge client (call, asset_url, upload_assets)."""
    if str(LONGFORM) not in sys.path:
        sys.path.append(str(LONGFORM))
    import yt
    return yt


def fetch(url: str, out: Path) -> str:
    """Download a queued video with curl (the R2 links answer Python with a 403). Returns its sha256."""
    subprocess.run(["curl", "-fsSL", "--retry", "3", "--max-time", "600", "-o", str(out), url], check=True, capture_output=True)
    data = out.read_bytes()
    if len(data) < 100_000 or data[4:8] != b"ftyp":
        raise RuntimeError(f"{url} isn't a video ({len(data)} bytes)")
    return hashlib.sha256(data).hexdigest()


def utc(iso: str) -> str:
    return datetime.fromisoformat(iso).astimezone(studio.UTC).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def same_time(a: str | None, b: str) -> bool:
    return bool(a) and datetime.fromisoformat(a.replace("Z", "+00:00")) == datetime.fromisoformat(b)


def next_post(hist: list[dict], now: datetime) -> dict | None:
    """The next queued post in the Shorts slot (09:30)."""
    c = cfg()
    out = []
    for h in hist:
        at = datetime.fromisoformat(h["slot"]).astimezone(studio.TZ)
        if at > now and f"{at:%H:%M}" == c["slot"] and at.date().isoformat() >= c["from"]:
            out.append(h)
    return min(out, key=lambda h: datetime.fromisoformat(h["slot"]), default=None)


def window_open(slot: str, now: datetime) -> bool:
    """From the evening before the slot until CUTOFF before it (a Mac that slept through the evening catches up)."""
    at = datetime.fromisoformat(slot).astimezone(studio.TZ)
    opens = datetime.combine(at.date() - timedelta(days=1), clock.fromisoformat(cfg()["upload_after"]), studio.TZ)
    return opens <= now <= at - CUTOFF


def longform_first(now: datetime) -> str | None:
    """Mondays belong to the long-form uploads: why the Short should wait, or None. Agreed with the long-form tab, Dec 30,
    2026: they start nothing after 9 PM, and Monday never gets a third upload (three knocked one out on Dec 12), so after
    two of theirs the Short waits for Tuesday 03:15, past midnight Pacific, when the API's day starts over."""
    local, c = now.astimezone(studio.TZ), cfg()
    hhmm, day = f"{local:%H:%M}", local.weekday()
    if day not in (0, 1) or day == 1 and hhmm >= c["after_full_monday"]:
        return None
    data = studio.read_json(LONGFORM / "data" / "videos.json", {})
    monday = (local.date() - timedelta(days=day)).isoformat()
    if data.get("_upload_days", []).count(monday) >= 2:
        return f"two long-form uploads on Monday: from {c['after_full_monday']} on Tuesday"
    if day == 0 and data.get("_sessions") and hhmm < c["monday_latest"]:
        return "a long-form upload is still running"
    if day == 0 and hhmm < c["monday_after"]:
        return f"Monday: the long-form uploads go first (until {c['monday_after']})"
    return None


def on_channel(yt, title: str, led: dict) -> str | None:
    """The id of a video on the channel with this title that isn't one we parked."""
    parked = {r["youtube_id"] for r in rows(led) if r.get("parked") and r.get("youtube_id")}
    return next((u["id"] for u in yt.call("uploads", max=50) if u["title"].strip() == title.strip() and u["id"] not in parked), None)


def rows(led: dict) -> list[dict]:
    """Every upload on record, earlier versions of a video included."""
    out = []
    for k, r in led.items():
        if not k.startswith("_"):
            out += [r, *r.get("earlier", [])]
    return out


def park(yt, vid: str, row: dict, led: dict, why: str) -> None:
    yt.call("unschedule", videoId=row["youtube_id"])
    row["parked"] = studio.now_utc().replace(microsecond=0).isoformat()
    row.pop("checked", None)
    save(led)
    studio.ledger("short_parked", id=vid, youtube_id=row["youtube_id"], why=why)
    studio.log(f"shorts: parked {vid} ({row['youtube_id']}): {why}")


def drop_session(yt, vid: str, row: dict, led: dict) -> None:
    """An upload that was open when its slot's video changed. Unfinished, it leaves nothing on YouTube; if it did finish
    and only the answer was lost, the video is there with a date, so find it by title and record it."""
    found = on_channel(yt, row["title"], led)
    row.pop("session", None)
    if found and found not in {r.get("youtube_id") for r in rows(led)}:
        row["youtube_id"] = found
    save(led)


def settle(yt, hist: list[dict], led: dict, now: datetime) -> None:
    """Park every scheduled Short whose slot now holds another video (or another cut of the same one)."""
    at_slot = {datetime.fromisoformat(h["slot"]): h for h in hist}
    for vid, row in list(led.items()):
        if vid.startswith("_") or row.get("parked") or not row.get("at") or datetime.fromisoformat(row["at"]) <= now:
            continue
        h = at_slot.get(datetime.fromisoformat(row["at"]))
        why = f"its slot now has {h['id'] if h else 'nothing'}"
        if h and h["id"] == vid:
            if h["video_url"] == row.get("src"):
                continue
            with tempfile.TemporaryDirectory(prefix="short-") as tmp:
                if fetch(h["video_url"], Path(tmp) / "video.mp4") == row.get("sha"):  # the same file under a new link
                    row["src"] = h["video_url"]
                    save(led)
                    continue
            why = "the video was made again"
        if row.get("session"):
            drop_session(yt, vid, row, led)
        if row.get("youtube_id"):
            park(yt, vid, row, led, why)


def send(yt, vid: str, row: dict, led: dict) -> None:
    """Carry an open upload to the end. Safe to repeat: YouTube says where the session is."""
    t = time.monotonic()
    while True:
        try:
            res = yt.call("resume", video_url=yt.asset_url(row["asset"]), session=row["session"])
        except RuntimeError as e:
            if not any(k in str(e) for k in ("status 404", "status 410", "chunk 404", "chunk 410")):
                raise
            drop_session(yt, vid, row, led)  # the session is gone: finished without our hearing it, or expired
            if row.get("youtube_id"):
                break
            raise RuntimeError(f"the upload session expired; starting again next pass ({e})") from e
        if "video" in res:
            row["youtube_id"] = res["video"]["id"]
            row.pop("session", None)
            save(led)
            break
        if time.monotonic() - t > BUDGET:
            studio.log(f"shorts: {vid} is part way up; the next pass carries on")
            return
    studio.ledger("short_uploaded", id=vid, youtube_id=row["youtube_id"], slot=row["at"])
    studio.log(f"shorts: {vid} is on YouTube ({row['youtube_id']}), private until {row['at'][:16]}")


def upload(yt, h: dict, led: dict, now: datetime) -> None:
    """Get this queued post onto YouTube for its slot: resume, reschedule or upload, whichever it needs."""
    vid, slot = h["id"], h["slot"]
    row = led.get(vid, {})
    if row.get("youtube_id") and not row.get("parked") and same_time(slot, row["at"]) and row.get("src") == h["video_url"]:
        return  # done
    if row.get("youtube_id") and not row.get("parked") and datetime.fromisoformat(row["at"]) <= now:
        raise Refused(f"{vid} already went out on YouTube ({row['youtube_id']}, {row['at'][:10]})")
    if row.get("gave_up") == slot:
        return
    if row.get("session") and same_time(slot, row["at"]) and row["src"] == h["video_url"]:
        return send(yt, vid, row, led)
    with tempfile.TemporaryDirectory(prefix="short-") as tmp:
        f = Path(tmp) / "video.mp4"
        sha = fetch(h["video_url"], f)
        if row.get("session"):  # opened for another slot or cut
            drop_session(yt, vid, row, led)
        if row.get("youtube_id") and row.get("sha") == sha:  # the same file: only the date changes
            if not same_time(slot, row["at"]) or row.get("parked"):
                yt.call("reschedule", videoId=row["youtube_id"], publishAt=utc(slot))
                studio.ledger("short_rescheduled", id=vid, youtube_id=row["youtube_id"], slot=slot)
                studio.log(f"shorts: {vid} ({row['youtube_id']}) moved to {slot[:16]}")
                row.pop("parked", None)
                row.pop("checked", None)
            row.update(at=slot, src=h["video_url"])
            save(led)
            return
        if row.get("youtube_id"):  # a new cut: the old one must never go public
            if not row.get("parked"):  # (settle has normally done this already)
                park(yt, vid, row, led, "the video was made again")
            old = {k: v for k, v in row.items() if k != "earlier"}
            row = {"earlier": [*row.get("earlier", []), old]}
            led[vid] = row
        q = publish.queued_question(h)
        title = publish.youtube_title(q)
        text = publish.caption(q).replace("<", "‹").replace(">", "›")  # YouTube refuses angle brackets
        if len(title) > 100 or set("<>") & set(title) or len(text.encode()) > 4900:
            raise Refused(f"{vid}: YouTube wouldn't take its title or caption ({len(title)} characters, {len(text.encode())} bytes)")
        if found := on_channel(yt, title, led):
            raise Refused(f"{vid}: a video called \"{title}\" is already on the channel ({found})")
        led[vid] = row
        tries = row.get("tries", 0) if row.get("at") == slot else 0
        if tries >= MAX_TRIES:
            row["gave_up"] = slot
            save(led)
            raise Refused(f"{vid}: {MAX_TRIES} uploads failed; no Short for {slot[:10]}")
        asset = f"short-{vid}-{sha[:8]}.mp4"  # a new name per cut, so nobody ever gets an older copy from a cache
        row.update(at=slot, title=title, src=h["video_url"], sha=sha, asset=asset, tries=tries)
        save(led)
        named = Path(tmp) / asset
        f.rename(named)
        yt.upload_assets([named])
        row["tries"] = tries + 1
        save(led)
        res = yt.call("upload", video_url=yt.asset_url(asset), title=title, description=text,
                      tags=[t.lstrip("#") for t in (q.get("hashtags") or publish.CONFIG["hashtags"])[:5]], categoryId="27",
                      privacyStatus="private", publishAt=utc(slot), containsSyntheticMedia=False)
        row["session"] = res["session"]  # saved before a byte is sent: from here a rerun resumes, never opens another
        save(led)
    send(yt, vid, row, led)


def check(yt, state: dict, led: dict, now: datetime) -> None:
    """Look at each uploaded Short once it's processed, and again after its time: is it really public?"""
    for vid, row in led.items():
        if vid.startswith("_") or not row.get("youtube_id") or row.get("parked") or "public" in row or not row.get("src"):
            continue
        at = datetime.fromisoformat(row["at"])
        if at > now and row.get("checked") or at <= now < at + timedelta(minutes=5):
            continue
        items = yt.call("videos", ids=[row["youtube_id"]])
        st = items[0]["status"] if items else {}
        done = (items[0].get("processingDetails") or {}).get("processingStatus") if items else "missing"
        if at > now:
            if done in ("failed", "missing") or st.get("uploadStatus") in ("failed", "rejected"):
                problem(state, f"shorts:bad:{vid}", f"YouTube couldn't use {vid}'s Short ({row['youtube_id']}: {done}, "
                                                    f"{st.get('rejectionReason') or st.get('failureReason') or 'no reason given'}).")
            elif done == "succeeded" and same_time(st.get("publishAt"), row["at"]):
                row["checked"] = True
            elif done == "succeeded":
                problem(state, f"shorts:date:{vid}", f"{vid}'s Short ({row['youtube_id']}) is dated {st.get('publishAt')}, not {row['at']}.")
        elif st.get("privacyStatus") == "public":
            row["public"] = True
            studio.ledger("short_public", id=vid, youtube_id=row["youtube_id"], slot=row["at"])
        elif now > at + timedelta(hours=1):
            row["public"] = False
            problem(state, f"shorts:private:{vid}", f"{vid}'s Short ({row['youtube_id']}) didn't go public at {row['at'][:16]}.")
        save(led)


def problem(state: dict, key: str, text: str) -> None:
    studio.log(f"shorts: {text}")
    studio.alert(state, key, f"YouTube Short: {text}")  # ledgered as "attention" for the studio chat, never a text


def daily(state: dict, now: datetime | None = None) -> None:
    """One pass. Never raises: a YouTube problem must not stop the queue or the other platforms' posts."""
    now = now or studio.now_utc()
    if not cfg().get("enabled"):
        return
    try:
        led = load()
        yt = bridge()
        hist = stock.remote_history()
        settle(yt, hist, led, now)  # if this fails the pass ends: an old Short may still be dated for the slot
        try:
            check(yt, state, led, now)
        except (Exception, SystemExit) as e:  # noqa: BLE001
            problem(state, "shorts:check", f"couldn't check the uploaded ones ({str(e)[:200]})")
        h = next_post(hist, now)
        if h is None or not window_open(h["slot"], now) or h["slot"] in studio.pending_promotions(studio.ledger_lines(), hist, now):
            return
        today = now.astimezone(studio.TZ).date().isoformat()
        row = led.get(h["id"], {})
        if not row.get("session"):  # an upload that's already open is always finished
            if led.get("_limit", {}).get("day") == today:
                return
            if why := longform_first(now):
                studio.log(f"shorts: waiting ({why})")
                return
        try:
            upload(yt, h, led, now)
        except Refused as e:
            problem(state, f"shorts:refused:{h['id']}", str(e))
        except (Exception, SystemExit) as e:  # noqa: BLE001
            if any(w.lower() in str(e).lower() for w in LIMIT_WORDS):
                led["_limit"] = {"day": today, "at": now.replace(microsecond=0).isoformat(), "error": str(e)[:300]}
                save(led)
                problem(state, "shorts:limit", f"a daily limit refused {h['id']}; no more tries today ({str(e)[:200]})")
            else:
                problem(state, f"shorts:failed:{h['id']}", f"uploading {h['id']} for {h['slot'][:16]} failed, trying again next pass ({str(e)[:200]})")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        problem(state, "shorts:pass", f"the pass stopped ({str(e)[:200]})")


# --- the numbers ----------------------------------------------------------------------------------------------
def views_path() -> Path:
    return studio.HOME / "shorts" / "views.json"


def read_counts(yt, led: dict, data: dict, now: datetime) -> dict:
    """One reading of every public Short. A number YouTube doesn't give is left out, never written as 0.
    Returns the readings by YouTube id, for the watch time."""
    due = {r["youtube_id"]: (vid, r) for vid, r in led.items() if not vid.startswith("_") and r.get("youtube_id")
           and not r.get("parked") and timedelta(0) <= now - datetime.fromisoformat(r["at"]) <= timedelta(days=READ_DAYS)}
    out = {}
    for x in yt.call("videos", ids=list(due)) if due else []:
        if x["id"] not in due or x["status"].get("privacyStatus") != "public":
            continue
        vid, row = due[x["id"]]
        counts = {k: int(x["statistics"][v]) for k, v in COUNTS.items() if (x.get("statistics") or {}).get(v) is not None}
        if not counts:
            continue
        rec = data["shorts"].setdefault(x["id"], {"readings": []})
        published = datetime.fromisoformat(x["snippet"]["publishedAt"].replace("Z", "+00:00"))
        rec.update(id=vid, slot=row["at"], sent_at=stamp(max(published, datetime.fromisoformat(row["at"]))))
        out[x["id"]] = {"checked_at": stamp(now), **counts}
        rec["readings"].append(out[x["id"]])
    if missing := sorted(due[i][0] for i in set(due) - set(out)):
        if not out:
            raise RuntimeError(f"YouTube gave no numbers for {', '.join(missing)}")
        studio.log(f"shorts: no numbers for {', '.join(missing)}")
    return out


def read_watch(yt, readings: dict, data: dict, now: datetime) -> None:
    """Average watch time so far, from YouTube Analytics (days behind the view count, so it carries its own views)."""
    first = min(data["shorts"][i]["sent_at"] for i in readings)[:10]
    res = yt.call("analytics", startDate=first, endDate=stamp(now)[:10], filters="video==" + ",".join(readings),
                  dimensions="video", metrics=WATCH, sort="-views", maxResults=200)
    names = [c["name"] for c in res["columnHeaders"]]
    for r in res.get("rows") or []:
        got = dict(zip(names, r))
        if (i := got.pop("video")) in readings:
            readings[i]["watch"] = {k: v for k, v in got.items() if v is not None}


def stamp(at: datetime) -> str:
    return at.astimezone(studio.UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def publish_counts(data: dict, now: datetime) -> None:
    """The public part, for the Tracker: the same three counts Buffer used to give, and nothing else."""
    recent = stamp(now - timedelta(days=READ_DAYS + 7))
    info = {"updated_at": stamp(now), "shorts": [
        {"youtube_id": i, "id": s["id"], "slot": s["slot"], "sent_at": s["sent_at"],
         "readings": [{k: r[k] for k in ("checked_at", *COUNTS) if k in r} for r in s["readings"]]}
        for i, s in data["shorts"].items() if s["sent_at"] >= recent]}
    path = studio.HOME / "shorts" / "shorts.json"
    studio.write_json(path, info)
    subprocess.run(["gh", "release", "upload", series.release("formats"), "-R", series.REPO, "--clobber", str(path)],
                   check=True, capture_output=True, timeout=300)


def views(state: dict, now: datetime | None = None) -> None:
    """Once a day, after the upload work. Never raises. A read that fails is tried again next pass; a day without one
    stays a gap."""
    now = now or studio.now_utc()
    local = now.astimezone(studio.TZ)
    today = local.date().isoformat()
    if not cfg().get("read_after") or f"{local:%H:%M}" < cfg()["read_after"]:
        return
    try:
        data = json.loads(views_path().read_text()) if views_path().exists() else {"shorts": {}}
        if data.get("read_on") != today:
            yt = bridge()
            readings = read_counts(yt, load(), data, now)
            if readings:
                try:
                    read_watch(yt, readings, data, now)
                except (Exception, SystemExit) as e:  # noqa: BLE001
                    problem(state, "shorts:watch", f"no watch time today ({str(e)[:200]})")
            data.update(read_on=today, published=not readings)
            studio.write_json(views_path(), data)
            studio.log(f"shorts: read the numbers of {len(readings)} Short(s)")
        if not data["published"]:
            publish_counts(data, now)
            data["published"] = True
            studio.write_json(views_path(), data)
    except (Exception, SystemExit) as e:  # noqa: BLE001
        problem(state, "shorts:views", f"couldn't read or publish the view counts, trying again next pass ({str(e)[:200]})")


def status() -> int:
    now = studio.now_utc()
    h = next_post(stock.remote_history(), now)
    print(f"next: {h['id']} at {h['slot'][:16]}, upload window {'open' if window_open(h['slot'], now) else 'closed'}" if h else "next: nothing queued")
    print(json.dumps(load(), indent=1, ensure_ascii=False))
    for s in studio.read_json(views_path(), {}).get("shorts", {}).values():
        print(f"{s['slot'][:10]} {s['id']}: {s['readings'][-1]}")
    return 0


if __name__ == "__main__":
    if sys.argv[1:] != ["status"]:
        raise SystemExit(__doc__)
    sys.exit(status())
