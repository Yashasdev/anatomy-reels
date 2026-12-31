"""Nothing posts before someone has checked that its labels point at the right things (Main, Dec 30, 2026: "Atlas vs axis"
sat in stock with its DENS label on the wrong bone, free to fill any open slot).

A video is cleared once its finished file was looked at, every label against the part it names, and for a Types video the
Blender pointer check's report was read too. ~/.anatomy-studio/cleared.json holds the sha256 of the file that was checked, so a
new render has to be checked again. The studio queue (anatomy/studio.py) promotes cleared videos only, pinned or not, and
publishes every new render on hold ("hold_why": "unchecked") so GitHub's own daily plan can't use it either.

    python -m anatomy.cleared list                  # what still needs a look, soonest post first
    python -m anatomy.cleared sheet ID [SECONDS]    # frames to look at (no Blender): checks/eye/ID-*.png, one per SECONDS (2)
    python -m anatomy.cleared ok ID "what was checked, small flaws"
    python -m anatomy.cleared block ID "what is wrong"   # keeps it out; for good, also add it to settings "dont_post"

The Blender part runs by itself in the studio pass (`pointer_checks`), pinned videos first, with at least half a battery, or
40% on the charger; reports in ~/.anatomy-studio/checks/pointer/ID.txt. It can't see a loose marker ("blobs") or the yellow label's own
line, so a clean report alone never clears a video.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

from . import guard, series, stock, studio

MIN_BATTERY, MIN_AC = 50, 40  # percent, unplugged and on the charger (Main, Dec 31, 2026: 40% on AC for every Blender job)
BUDGET = 20 * 60  # seconds of Blender checks in one pass
LIMIT = 40 * 60  # and for one video


def path() -> Path:
    return studio.HOME / "cleared.json"


def load() -> dict:
    return studio.read_json(path(), {})


def files() -> dict[str, str]:
    """The sha256 of every studio video now on the releases."""
    return {n.removesuffix(".mp4"): sha for s in series.SERIES for n, sha in guard.release_shas(s).items() if n.endswith(".mp4")}


def ids(shas: dict[str, str] | None = None) -> set[str]:
    """Videos whose current file has been checked and found right."""
    shas = files() if shas is None else shas
    return {i for i, r in load().items() if r.get("ok") and r.get("sha") and r["sha"] == shas.get(i)}


def mark(vid: str, ok: bool, note: str) -> int:
    sha = files().get(vid)
    if not sha:
        print(f"{vid} isn't on a release")
        return 1
    studio.write_json(path(), {**load(), vid: {"ok": ok, "sha": sha, "at": guard.iso(studio.now_utc()), "note": note}})
    studio.ledger("cleared" if ok else "label_problem", id=vid, sha=sha, text=note)
    if ok:
        lift_hold(vid)
    print(f"{vid}: {'cleared' if ok else 'blocked'} ({sha[:8]})")
    return 0


def lift_hold(vid: str) -> None:
    """Take off the hold it got only because nobody had looked yet. Any other hold stays."""
    rel = series.release("deepdive" if vid.startswith("dd-") else "formats")
    get = lambda f: json.loads(stock.gh("release", "download", rel, "-R", series.REPO, "-p", f, "-O", "-"))  # noqa: E731
    index = get("index.json")
    row = next((v for v in index if v["id"] == vid), {})
    if row.get("hold_why") != "unchecked":
        return
    info = get(f"{vid}.json")
    with tempfile.TemporaryDirectory(prefix="cleared-") as tmp:
        for v in (row, info):
            v.pop("hold", None)
            v.pop("hold_why", None)
        for name, data in ((f"{vid}.json", info), ("index.json", index)):
            (Path(tmp) / name).write_text(json.dumps(data, indent=1, ensure_ascii=False) + "\n")
        stock.gh("release", "upload", rel, "-R", series.REPO, "--clobber", f"{tmp}/{vid}.json", f"{tmp}/index.json")


def todo(shas: dict[str, str], hist: list[dict], indexes: dict[str, list[dict]], now: datetime, everything: bool = False) -> list[tuple[str | None, str]]:
    """(slot or None, id) of every video that could still post and isn't cleared (or `everything`), soonest first."""
    s = studio.decisions()
    pins = {i: slot for slot, vids in sorted(s.get("pins", {}).items(), reverse=True) for i in vids if datetime.fromisoformat(slot) > now}
    pins |= {h["id"]: h["slot"] for h in hist if h.get("kind") in series.SERIES and datetime.fromisoformat(h["slot"]) > now}
    used = {h["id"] for h in hist if datetime.fromisoformat(h["slot"]) <= now}
    out, done = [], set() if everything else ids(shas)
    blocked = studio.under_review(s, set(s.get("approved", []))) | {i for i, r in load().items() if not r["ok"] and r["sha"] == shas.get(i)}
    want = set(stock.per_day())
    for name in series.SERIES:
        for v in indexes.get(name, []):
            free = not v.get("hold") or v.get("hold_why") == "unchecked" or v["id"] in s.get("approved", [])
            if v["id"] not in done | used | blocked and (v["id"] in pins or free and stock.format_of(name, v) in want):
                out.append((pins.get(v["id"]), v["id"]))
    return sorted(out, key=lambda x: (x[0] is None, x[0] and datetime.fromisoformat(x[0]).timestamp() or 0, x[1]))


def power_ok(text: str | None = None) -> bool:
    text = text if text is not None else subprocess.run(["pmset", "-g", "batt"], capture_output=True, text=True).stdout
    level = re.search(r"(\d+)%", text)
    return not level or int(level[1]) >= (MIN_BATTERY if "Battery Power" in text else MIN_AC)


def report(vid: str) -> Path:
    return studio.HOME / "checks" / "pointer" / f"{vid}.txt"


def look_again(shas: dict[str, str]) -> list[str]:
    """Cleared videos whose Blender report came in later, with something to look at."""
    out = []
    for i in sorted(ids(shas)):
        head, _, body = (report(i).read_text() if report(i).exists() else "").partition("\n")
        if head.startswith(f"{shas[i]} checked ") and head.split(" checked ")[1] > load()[i]["at"] and re.search("FAIL|LOOK|didn't run|Traceback", body):
            out.append(i)
    return out


def pointer_checks() -> None:
    """The Blender pointer check of every Types video that hasn't had one, soonest post first, also when it was already cleared
    by eye. Never raises."""
    try:
        until = studio.decisions().get("label_checks_paused_until")  # ISO time with its zone: Blender is wanted for something else
        if not power_ok() or studio.busy() or until and studio.now_utc() < datetime.fromisoformat(until):
            return
        shas = files()
        due = [i for _, i in todo(shas, stock.remote_history(), {n: stock.remote_index(n) for n in series.SERIES}, studio.now_utc(), True)
               if i.startswith("fmt-types-") and not (report(i).exists() and report(i).read_text().startswith(shas[i]))]
        end = time.monotonic() + BUDGET
        for vid in due:
            if time.monotonic() > end or not power_ok():
                return
            with studio.Lock(wait=False) as held:
                if held is None:
                    return
                try:
                    r = subprocess.run([studio.PY, "-m", "anatomy.pointer_check", vid, "--overlap", "--whole"], cwd=studio.ROOT,
                                       capture_output=True, text=True, timeout=LIMIT)
                except subprocess.TimeoutExpired:  # say so once, instead of holding the lock 40 minutes in every pass (Dec 31, fmt-types-75)
                    subprocess.run(["pkill", "-f", "Blender.*pointers-"])  # its Blender outlives it; we still hold the lock, so it's ours
                    r = subprocess.CompletedProcess([], 1, f"didn't run to the end in {LIMIT // 60} minutes: check this one by hand\n", "")
            report(vid).parent.mkdir(parents=True, exist_ok=True)
            report(vid).write_text(f"{shas[vid]} checked {guard.iso(studio.now_utc())}\n{r.stdout}{r.stderr[-2000:] if r.returncode else ''}")
            verdict = "clean" if r.returncode == 0 else f"{r.stdout.count('FAIL ')} flags to look at" if "FAIL" in r.stdout or "LOOK" in r.stdout else "didn't run"
            studio.ledger("pointer_check", id=vid, result=verdict)
            studio.log(f"pointer check {vid}: {verdict}")
    except (Exception, SystemExit) as e:  # noqa: BLE001
        studio.log(f"pointer checks: {e!r}"[:300])


def sheet(vid: str, step: float = 2.0) -> int:
    out = studio.HOME / "checks" / "eye"
    out.mkdir(parents=True, exist_ok=True)
    for old in out.glob(f"{vid}-*.png"):
        old.unlink()
    with tempfile.TemporaryDirectory(prefix="cleared-") as tmp:
        stock.gh("release", "download", series.release("deepdive" if vid.startswith("dd-") else "formats"), "-R", series.REPO, "-p", f"{vid}.mp4", "-D", tmp, timeout=300)
        subprocess.run([studio.ffmpeg(), "-y", "-loglevel", "error", "-i", f"{tmp}/{vid}.mp4", "-vf",
                        f"fps=1/{step},scale=400:-1,crop=400:620:0:20,tile=5x2", str(out / f"{vid}-%02d.png")], check=True)
    print("\n".join(str(p) for p in sorted(out.glob(f"{vid}-*.png"))))
    return 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["list"]:
        shas = files()
        for slot, vid in todo(shas, stock.remote_history(), {n: stock.remote_index(n) for n in series.SERIES}, studio.now_utc()):
            seen = report(vid).exists() and report(vid).read_text().startswith(shas.get(vid, "?"))
            print(f"{slot[:16] if slot else 'no slot yet':16s} {vid}" + (f"  report: {report(vid)}" if seen else ""))
        for vid in look_again(shas):
            print(f"cleared by eye, but the Blender report has flags: read {report(vid)}, then ok or block it")
        return 0
    if argv[:1] == ["sheet"] and len(argv) in (2, 3):
        return sheet(argv[1], float(argv[2]) if len(argv) == 3 else 2.0)
    if argv[:1] in (["ok"], ["block"]) and len(argv) == 3 and argv[2].strip():
        return mark(argv[1], argv[0] == "ok", argv[2])
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
