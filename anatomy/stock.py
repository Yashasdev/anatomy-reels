"""Studio stock: how many days of each winning format are ready to post (config.json "studio").

A video counts as ready when it's published on its release (index.json), not posted or queued yet (not in
history.json), and not on "hold". Days = ready / that format's daily need. Videos still in the Mac's render queue
(anatomy/studio.py) are counted separately, so the writer knows what's already on its way.

    python -m anatomy.stock              # the table, from GitHub (history on main, the release indexes)
    python -m anatomy.stock --json       # the same as JSON
    python -m anatomy.stock watchdog     # GitHub's daily run: fails (so GitHub emails) if the Mac's queue went quiet
"""

from __future__ import annotations

import json
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from . import series

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "config.json").read_text())
REPO = series.REPO
UTC = ZoneInfo("UTC")


def settings() -> dict:
    return CONFIG.get("studio", {})


def per_day() -> dict[str, float]:
    return settings().get("per_day", {"types": 2, "diagnose": 1, "deepdive": 1})


def is_off(fmt: str | None) -> bool:
    """A format whose daily need is 0 (Diagnose, from Dec 30, 2026): none are made, counted or missed. Finished ones stay
    as a backup for a slot nothing else can fill."""
    return per_day().get(fmt) == 0


def series_of(fmt: str) -> str:
    return "deepdive" if fmt == "deepdive" else "formats"


def format_of(name: str, video: dict) -> str | None:
    """The stock bucket a released video belongs to: deep dives are one bucket, formats go by their "format"."""
    return "deepdive" if name == "deepdive" else video.get("format")


def gh(*args: str, timeout: int = 120) -> str:
    r = subprocess.run(["gh", *args], capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError(f"gh {' '.join(args[:3])}: {(r.stderr or '').strip()[:300]}")
    return r.stdout


def remote_history() -> list[dict]:
    """history.json as it is on GitHub's main right now (the Actions bot commits it several times a day)."""
    return json.loads(gh("api", "-H", "Accept: application/vnd.github.raw", f"repos/{REPO}/contents/history.json?ref=main"))


def remote_index(name: str) -> list[dict]:
    try:
        return json.loads(gh("release", "download", series.release(name), "-R", REPO, "-p", "index.json", "-O", "-"))
    except RuntimeError as e:
        if "no assets match" in str(e).lower():
            return []
        raise


def count(hist: list[dict], indexes: dict[str, list[dict]], jobs: list[dict] = (), now: datetime | None = None,
          approved: set[str] = frozenset()) -> dict:
    """Per format: ready ids (oldest first), held ids, posts already queued in Buffer, renders on the way, days.
    `approved`: held videos Yashas's rule lets post anyway (the queue's own checked videos)."""
    now = now or datetime.now(UTC)
    used = {h["id"] for h in hist}
    out = {}
    for fmt, need in per_day().items():
        if is_off(fmt):
            continue
        name = series_of(fmt)
        vids = [v for v in indexes.get(name, []) if format_of(name, v) == fmt and not series.is_trial(v)]
        ready = [v["id"] for v in vids if v["id"] not in used and (not v.get("hold") or v.get("hold_why") == "unchecked" or v["id"] in approved)]
        held = [v["id"] for v in vids if v["id"] not in used and v.get("hold") and v.get("hold_why") != "unchecked" and v["id"] not in approved]
        queued = [h["id"] for h in hist if datetime.fromisoformat(h["slot"]) > now
                  and (h.get("kind") == name and (fmt == "deepdive" or h.get("format") == fmt))]
        coming = [j["id"] for j in jobs if j.get("kind") == fmt and j.get("status") in ("waiting", "rendering")]
        out[fmt] = {"ready": ready, "held": held, "queued_posts": queued, "rendering": coming, "per_day": need,
                    "days": round(len(ready) / need, 1), "days_with_renders": round((len(ready) + len(coming)) / need, 1)}
    return out


def low(stock: dict, below: float, with_renders: bool = True) -> list[str]:
    key = "days_with_renders" if with_renders else "days"
    return [f for f, s in stock.items() if s[key] < below]


def to_write(stock: dict) -> list[str]:
    """Formats the writer should refill: under write_below_days (7), or a format's own threshold
    (write_below_days_by_format: deep dives refill under 10, since each takes hours to build)."""
    st = settings()
    own = st.get("write_below_days_by_format", {})
    return [f for f, s in stock.items() if s["days_with_renders"] < own.get(f, st.get("write_below_days", 7))]


def table(stock: dict) -> str:
    rows = [f"{'format':<10} {'ready':>5} {'days':>5}  {'+renders':>8}  {'queued in Buffer':>16}  held"]
    for f, s in stock.items():
        rows.append(f"{f:<10} {len(s['ready']):>5} {s['days']:>5}  {s['days_with_renders']:>8}  {len(s['queued_posts']):>16}  "
                    f"{', '.join(s['held']) or '-'}")
    return "\n".join(rows)


def watchdog(now: datetime | None = None, max_hours: float = 36) -> int:
    """For the daily GitHub run: the Mac's queue uploads studio.json (its heartbeat and stock) to the formats
    release every run. Older than max_hours means the Mac has been off or the queue stopped; fail so GitHub emails."""
    now = now or datetime.now(UTC)
    try:
        info = json.loads(series.fetch(f"{series.source('formats')}/studio.json"))
    except Exception as e:
        print(f"::warning::No studio.json from the Mac's render queue yet ({e}).")
        return 0
    seen = datetime.fromisoformat(info["checked_at"])
    hours = (now - seen).total_seconds() / 3600
    print(f"The Mac's render queue last checked in {hours:.1f} hours ago.")
    for f, s in info.get("stock", {}).items():
        print(f"  {f}: {len(s['ready'])} ready ({s['days']} days), {len(s['rendering'])} rendering")
    if hours > max_hours:
        print(f"::error::The Mac's studio render queue hasn't run for {hours:.0f} hours (Mac off, asleep or the queue "
              "stopped). Studio videos aren't being made, so quiz slots will fill up. Turn the Mac on and plug it in.")
        return 1
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["watchdog"]:
        return watchdog()
    s = count(remote_history(), {n: remote_index(n) for n in series.SERIES})
    print(json.dumps(s, indent=1) if "--json" in argv else table(s))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
