"""Tracker: once a day, save every Anatomy Ace post's numbers from Buffer and write scorecard.md.

    python -m anatomy.track        # needs BUFFER_API_KEY (the daily workflow passes it)

metrics.json has one record per post per platform, keyed by Buffer post ID: what the post was (type: quiz, deep
dive or one of the rotating formats; organ; length; music), "latest" numbers, and "snapshots" at 1, 3, 7 and 30
days old so posts are compared at the same age. YouTube Shorts uploaded straight from the Mac (from Dec 30, 2026) aren't in
Buffer: the Mac reads their counts and leaves them in shorts.json on the formats release, and `add_shorts` merges them
here under "yt-<YouTube id>". This job is the only one that writes metrics.json. scorecard.md compares the types; the Strategist reads both.

The main score is shares per person reached (Nov 10, 2026): on Instagram a reel only reaches people past its first
test audience when viewers send it on, and Anatomy Ace's reels stalled at 1,000-1,400 views with 0.26% shares per
reach (an average Reel gets about 0.8%, the top quarter 2.5%). Views follow from it, so tables are sorted by it.
"""

from __future__ import annotations

import json
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MILESTONES = {"1d": 1, "3d": 3, "7d": 7, "30d": 30}
GRACE_HOURS = 48
COLUMNS = [("views", "Views"), ("reactions", "Likes"), ("comments", "Comments"), ("shares", "Shares"),
           ("saves", "Saves"), ("averageTimeWatched", "Avg watch (s)")]


def parse_time(s: str) -> datetime:
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def post_type(entry: dict) -> str:
    """quiz, deepdive, or the format's name (missing, zoom, diagnose, myth, rank, types)."""
    if entry.get("kind") == "formats":
        return entry.get("format", "format")
    return entry.get("kind") or "quiz"


def describe(entry: dict, platform: str) -> dict:
    return {"slot": entry["slot"], "day": entry["day"], "id": entry["id"], "type": post_type(entry),
            "organ": entry.get("organ"), "title": entry.get("title"), "platform": platform,
            "video_seconds": entry.get("video_seconds"), "music": entry.get("music"), "look": entry.get("look"),
            "sound": "trending (by hand)" if entry.get("notify") == platform else "original track"}


def update(hist: list[dict], data: dict, now: datetime, fetch, recent_hours: float | None = None) -> list[str]:
    posts, notes, todo = data["posts"], [], []
    for entry in hist:
        if parse_time(entry["slot"]) > now:
            continue  # not out yet
        if recent_hours is not None and (now - parse_time(entry["slot"])).total_seconds() > recent_hours * 3600:
            continue  # the light run: only posts young enough for the hit check (about 2 Buffer requests)
        for platform, post_id in entry["buffer"].items():
            if not posts.get(post_id, {}).get("done"):
                todo.append((entry, platform, post_id))
    results = fetch([pid for _, _, pid in todo]) if todo else {}
    for entry, platform, post_id in todo:
        post = results.get(post_id)
        label = f"Day {entry['day']} {entry['id']} {platform}"
        if post is None:
            notes.append(f"{label}: Buffer can't find post {post_id}")
            continue
        if post.get("status") != "sent" or not post.get("sentAt"):
            if post.get("status") not in ("scheduled", "sending"):
                notes.append(f"{label}: Buffer status is {post.get('status')}")
            continue
        rec = posts.setdefault(post_id, {"snapshots": {}})
        rec.update(describe(entry, platform), sent_at=post["sentAt"], link=post.get("externalLink"))
        age = (now - parse_time(post["sentAt"])).total_seconds() / 3600
        snap = {"checked_at": now.strftime("%Y-%m-%dT%H:%M:%SZ"), "age_hours": round(age, 1),
                **{m["type"]: m["value"] for m in post.get("metrics") or []}}
        rec["latest"] = snap
        for name, days in MILESTONES.items():
            if name not in rec["snapshots"] and days * 24 <= age < days * 24 + GRACE_HOURS:
                rec["snapshots"][name] = snap
        if age >= MILESTONES["30d"] * 24 + GRACE_HOURS or "30d" in rec["snapshots"]:
            rec["done"] = True
    data["updated_at"] = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    return notes


def fetch_shorts() -> dict:
    from . import series
    return json.loads(series.fetch(f"{series.source('formats')}/shorts.json"))


def add_shorts(hist: list[dict], data: dict, info: dict) -> list[str]:
    """The Mac's readings of the direct Shorts, each at the age it was really read. A reading without a view count is
    skipped, so a missing number stays missing."""
    notes = []
    for s in info["shorts"]:
        readings = sorted((r for r in s["readings"] if r.get("views") is not None), key=lambda r: r["checked_at"])
        entry = next((h for h in hist if h["id"] == s["id"] and parse_time(h["slot"]) == parse_time(s["slot"])), None)
        if entry is None:
            notes.append(f"Short {s['youtube_id']}: no {s['id']} at {s['slot']} in history.json")
        if entry is None or not readings:
            continue
        rec = data["posts"].setdefault(f"yt-{s['youtube_id']}", {"snapshots": {}})
        if rec.get("done"):
            continue
        rec.update(describe(entry, "youtube"), sent_at=s["sent_at"], link=f"https://www.youtube.com/shorts/{s['youtube_id']}")
        for r in readings:
            age = (parse_time(r["checked_at"]) - parse_time(s["sent_at"])).total_seconds() / 3600
            snap = {"checked_at": r["checked_at"], "age_hours": round(age, 1),
                    **{m: r[m] for m in ("views", "reactions", "comments") if r.get(m) is not None}}
            if r["views"] and "reactions" in snap and "comments" in snap:  # as Buffer works it out
                snap["engagementRate"] = round(100 * (r["reactions"] + r["comments"]) / r["views"], 2)
            if snap["checked_at"] >= rec.get("latest", snap)["checked_at"]:
                rec["latest"] = snap
            for name, days in MILESTONES.items():
                if name not in rec["snapshots"] and days * 24 <= age < days * 24 + GRACE_HOURS:
                    rec["snapshots"][name] = snap
            if age >= MILESTONES["30d"] * 24 + GRACE_HOURS or "30d" in rec["snapshots"]:
                rec["done"] = True
    return notes


def _avg(values: list) -> str:
    values = [v for v in values if v is not None]
    if not values:
        return "–"
    mean = sum(values) / len(values)
    return f"{mean:,.1f}" if mean < 100 else f"{mean:,.0f}"


def _watched(recs: list[dict], snap: str) -> str:
    shares = [r["snapshots"][snap]["averageTimeWatched"] / r["video_seconds"] for r in recs
              if "averageTimeWatched" in r["snapshots"][snap] and r.get("video_seconds")]
    return f"{100 * sum(shares) / len(shares):.0f}%" if shares else "–"


def per_reach(recs: list[dict], metric: str, snap: str | None = None) -> float | None:
    """A metric per person reached, pooled (total shares / total reach), so one tiny post can't swing it."""
    nums = [(r["snapshots"][snap] if snap else r.get("latest") or {}) for r in recs]
    nums = [n for n in nums if n.get("reach") and n.get(metric) is not None]
    reach = sum(n["reach"] for n in nums)
    return sum(n[metric] for n in nums) / reach if reach else None


def _pct(x: float | None) -> str:
    return "–" if x is None else f"{100 * x:.2f}%"


def _table(groups: dict, snap: str, key_name: str) -> list[str]:
    head = [key_name, "Posts", "Shares / reach", "Saves / reach"] + [t for _, t in COLUMNS] + ["Watched"]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    rank = lambda kv: (-(per_reach(kv[1], "shares", snap) or -1), str(kv[0]))  # noqa: E731
    for key, recs in sorted(groups.items(), key=rank):
        cells = [str(key), str(len(recs)), _pct(per_reach(recs, "shares", snap)), _pct(per_reach(recs, "saves", snap))]
        cells += [_avg([r["snapshots"][snap].get(m) for r in recs]) for m, _ in COLUMNS]
        lines.append("| " + " | ".join(cells + [_watched(recs, snap)]) + " |")
    return lines


FOLLOW_SAVES = 20      # saves per 1,000 views at 1 day old (Instagram) that mark a follower winner
FOLLOW_MIN_SAVES = 30  # and at least this many saves, so a tiny post can't qualify


def saves_per_1k(numbers: dict) -> float | None:
    return 1000 * numbers["saves"] / numbers["views"] if numbers.get("views") and numbers.get("saves") is not None else None


def is_follower_winner(numbers: dict) -> bool:
    """Buffer never reports follows, but saves per view are a usable stand-in. In Business Suite's export of 248 Instagram
    posts (Dec 23, 2026) the two move together only moderately (rank correlation 0.45; an earlier 0.92 came from 11
    posts), but posts over this line brought about ten times the follows per view of the rest."""
    rate = saves_per_1k(numbers)
    return rate is not None and rate >= FOLLOW_SAVES and numbers["saves"] >= FOLLOW_MIN_SAVES


def follower_winners(recs: list[dict]) -> list[str]:
    won = [r for r in recs if r["platform"] == "instagram" and is_follower_winner(r["snapshots"].get("1d", {}))]
    if not won:
        return []
    out = ["## Follower winners (Instagram): make sequels of these first", "",
           f"Saves per 1,000 views at 1 day old, {FOLLOW_SAVES} or more with at least {FOLLOW_MIN_SAVES} saves. Posts over "
           "this line bring about ten times the follows per view (Buffer doesn't report follows); views alone don't: the "
           "980K sports ranking had 2 saves and 0.4 follows per 1,000 views.", "",
           "| Posted | Post | Id | Saves / 1K views | Views at 1 day | Views now |", "|---|---|---|---|---|---|"]
    for r in sorted(won, key=lambda r: -saves_per_1k(r["snapshots"]["1d"])):
        day = r["snapshots"]["1d"]
        out.append(f"| {r['sent_at'][:10]} | {r['title']} | {r['id']} | {saves_per_1k(day):.0f} | {day['views']:,} | "
                   f"{(r.get('latest') or day).get('views', 0):,} |")
    return out + [""]


def scorecard(data: dict) -> str:
    recs = list(data["posts"].values())
    out = ["# Anatomy Ace scorecard", "",
           f"Updated {data.get('updated_at', '?')}. Averages per post at the same age (Buffer's numbers). "
           "Types: quiz (3D bone/organ quiz), deepdive, and the rotating formats (missing, zoom, diagnose, myth, rank, types). "
           "YouTube has only views, likes and comments here.", "",
           "**Main score: shares per person reached** (people who send a reel on are what carries it past its first "
           "test audience). Instagram benchmarks: about 0.8% for an average Reel, 2.5% for the top quarter. Tables are "
           "sorted by it; judge a type or format by it first, then by views and the share of the video watched.", ""]
    out += follower_winners(recs)
    for snap in ("1d", "7d"):
        have = [r for r in recs if snap in r["snapshots"]]
        out += [f"## At {snap} old", ""]
        if not have:
            out += ["No posts this old yet.", ""]
            continue
        by_type = defaultdict(list)
        for r in have:
            by_type[r["type"]].append(r)
        out += ["### By type (all platforms)", ""] + _table(by_type, snap, "Type") + [""]
        for platform in sorted({r["platform"] for r in have}):
            g = defaultdict(list)
            for r in have:
                if r["platform"] == platform:
                    g[r["type"]].append(r)
            out += [f"### {platform.title()}", ""] + _table(g, snap, "Type") + [""]
    styled = [r for r in recs if "1d" in r["snapshots"] and r.get("music") and r["platform"] in ("instagram", "tiktok")
              and r.get("sound") != "trending (by hand)"]
    if styled:
        g = defaultdict(list)
        for r in styled:
            g[f"{r['type']} / {r['music'].split('-')[0]}"].append(r)
        out += ["## Music style (Instagram and TikTok, 1 day old)", "",
                "Our original background tracks by style, per post type (hand-finished trending-sound posts left out).", ""]
        out += _table(g, "1d", "Type / style") + [""]
    have = [r for r in recs if "1d" in r["snapshots"] and r["platform"] == "instagram" and r.get("sound")]
    if any(r["sound"] != "original track" for r in have):
        g = defaultdict(list)
        for r in have:
            g[f"{r['type']} / {r['sound']}"].append(r)
        out += ["## Trending sound vs original track (Instagram, 1 day old)", "",
                "The 8 PM quiz goes out as Buffer 'Notify me' and is finished by hand with an Instagram trending sound.", ""]
        out += _table(g, "1d", "Type / sound") + [""]
    looked = [r for r in recs if "1d" in r["snapshots"] and r["type"] == "quiz" and r.get("look")]
    if looked:
        g = defaultdict(list)
        for r in looked:
            g[f"{r['platform']} / {r['look']}"].append(r)
        out += ["## Quiz look A/B (1 day old)", "",
                "The 09:30 quiz alternates days between the classic black card and the studio look (config quiz_look; "
                "other quiz slots stay classic). Compare views at 1 day and shares per reach on each platform. Buffer "
                "doesn't report non-follower reach; read it in Instagram's insights if needed.", ""]
        out += _table(g, "1d", "Platform / look") + [""]
    sendable = [r for r in recs if r["platform"] == "instagram" and (r.get("latest") or {}).get("reach", 0) >= 200]
    best = sorted(sendable, key=lambda r: -(per_reach([r], "shares") or 0))[:10]
    if best:
        out += ["## Top 10 Instagram posts by shares per person reached (200+ reached)", "",
                "| Day | Type | Post | Shares / reach | Shares | Reach | Views | Watched |", "|---|---|---|---|---|---|---|---|"]
        out += [f"| {r['day']} | {r['type']} | {r['title']} | {_pct(per_reach([r], 'shares'))} | "
                f"{r['latest'].get('shares', '–')} | {r['latest']['reach']:,} | {r['latest'].get('views', 0):,} | "
                + (f"{100 * r['latest']['averageTimeWatched'] / r['video_seconds']:.0f}%"
                   if r['latest'].get('averageTimeWatched') is not None and r.get('video_seconds') else "–") + " |"
                for r in best]
        out.append("")
    top = sorted((r for r in recs if r.get("latest")), key=lambda r: -(r["latest"].get("views") or 0))[:10]
    if top:
        out += ["## Top 10 posts by views so far", "", "| Day | Type | Post | Platform | Views | Comments | Shares |",
                "|---|---|---|---|---|---|---|"]
        out += [f"| {r['day']} | {r['type']} | {r['title']} | {r['platform']} | {r['latest'].get('views', '–')} | "
                f"{r['latest'].get('comments', '–')} | {r['latest'].get('shares', '–')} |" for r in top]
    return "\n".join(out) + "\n"


def run(now: datetime, fetch, recent_hours: float | None = None, shorts=None) -> list[str]:
    hist = json.loads((ROOT / "history.json").read_text())
    path = ROOT / "metrics.json"
    data = json.loads(path.read_text()) if path.exists() else {"posts": {}}
    notes = update(hist, data, now, fetch, recent_hours)
    if shorts:
        try:
            notes += add_shorts(hist, data, shorts())
        except Exception as e:  # the Shorts keep the numbers they had; the other posts' are saved as usual
            notes.append(f"::warning::No new numbers for the direct YouTube Shorts ({e!r})")
    path.write_text(json.dumps(data, indent=1, sort_keys=True) + "\n")
    (ROOT / "scorecard.md").write_text(scorecard(data))
    return notes


def main() -> int:
    from .buffer import post_metrics
    recent = float(sys.argv[sys.argv.index("--recent") + 1]) if "--recent" in sys.argv else None
    for note in run(datetime.now(timezone.utc), post_metrics, recent, fetch_shorts):
        print(note)
    print("metrics.json and scorecard.md updated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
