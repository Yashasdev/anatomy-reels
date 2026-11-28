#!/bin/bash
# Renders the Nov 28 experiment batch (docs/EXPERIMENTS.md) one video at a time, unattended, then publishes each to
# the formats release with "hold": true (waits for Yashas's OK) and copies it to the samples folder.
#
#   nohup scripts/render_experiments.sh > out/experiments/render.log 2>&1 &
#
# Kind to the Mac: Blender on 4 threads, a 2-minute cool-down between videos, never alongside another Blender,
# Remotion or Manim job, and only on AC power (a render in progress is paused while on battery and resumed on AC).
# No 3D cache is kept (TYPES_CACHE unset), and every video's temporary frames are deleted after it.
set -u
cd "$(dirname "$0")/.."
REPO=$PWD
PY=${PY:-$HOME/.venvs/explain/bin/python}
OUT=$REPO/out/experiments
SAMPLES="$HOME/Anatomy Ace samples/Experiments"
IDS=${IDS:-"fmt-types-17 fmt-types-18 fmt-types-19 fmt-types-20 fmt-types-21 fmt-types-22"}
export BLENDER_THREADS=4
unset TYPES_CACHE
mkdir -p "$OUT" "$SAMPLES"

log() { echo "$(date '+%Y-%m-%d %H:%M:%S') $*"; }
on_battery() { pmset -g batt | grep -q "Battery Power"; }
busy() { pgrep -f "blender|remotion|manim" > /dev/null; }

wait_for_turn() {
  while busy || on_battery; do
    busy && log "another render job is running; waiting"
    on_battery && log "on battery power; waiting for AC"
    sleep 60
  done
}

render() {  # one video, in its own process group so it can be paused on battery
  local id=$1 dir=$2
  set -m
  "$PY" -m anatomy.types release "$dir" "$id" &
  local pid=$!
  set +m
  local paused=0
  while kill -0 "$pid" 2> /dev/null; do
    if on_battery && [ $paused = 0 ]; then
      log "$id: on battery, pausing the render"; kill -STOP -- -"$pid"; paused=1
    elif ! on_battery && [ $paused = 1 ]; then
      log "$id: back on AC, resuming"; kill -CONT -- -"$pid"; paused=0
    fi
    sleep 30
  done
  wait "$pid"
}

check() {  # duration 55-68 s, sound present, frames not blank; writes a contact sheet next to the video
  "$PY" - "$1" <<'EOF'
import subprocess, sys, json
from pathlib import Path
import numpy as np
from PIL import Image
from anatomy.make import ffmpeg
mp4 = Path(sys.argv[1])
info = json.loads(mp4.with_suffix(".json").read_text())
sec = info["seconds"]
assert 55 <= sec <= 68.5, f"length {sec}"
assert info.get("hold") is True, "hold missing"
r = subprocess.run([ffmpeg(), "-i", str(mp4), "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
assert "mean_volume" in r.stderr and "-inf" not in r.stderr.split("mean_volume")[1][:20], "no sound"
tiles = []
for t in (0.0, 0.4, 1.5, 3.0, sec * 0.3, sec * 0.5, sec * 0.7, sec - 0.3):
    raw = subprocess.run([ffmpeg(), "-loglevel", "error", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-f", "rawvideo",
                          "-pix_fmt", "rgb24", "-s", "270x480", "-"], capture_output=True).stdout
    img = np.frombuffer(raw, np.uint8).reshape(480, 270, 3)
    assert img.std() > 8, f"blank frame at {t:.1f} s"
    tiles.append(Image.fromarray(img))
sheet = Image.new("RGB", (270 * len(tiles), 480))
for i, t in enumerate(tiles):
    sheet.paste(t, (270 * i, 0))
sheet.save(mp4.with_name(mp4.stem + "-check.jpg"), quality=85)
print(f"ok: {sec:.1f} s")
EOF
}

first=1
for id in $IDS; do
  if [ -f "$OUT/$id.published" ]; then log "$id: already published, skipping"; continue; fi
  [ $first = 1 ] || { log "cool-down, 2 minutes"; sleep 120; }
  first=0
  free=$(df -g "$HOME" | awk 'NR==2 {print $4}')
  if [ "$free" -lt 4 ]; then log "only ${free} GB free on disk; stopping"; exit 1; fi
  wait_for_turn
  dir=$OUT/$id
  rm -rf "$dir"; mkdir -p "$dir"
  log "$id: rendering"
  if ! render "$id" "$dir" || [ ! -f "$dir/$id.mp4" ]; then
    log "$id: render FAILED; trying once more"
    sleep 120; wait_for_turn
    rm -rf "$dir"; mkdir -p "$dir"
    render "$id" "$dir" || { log "$id: render FAILED twice; skipping"; continue; }
  fi
  rm -rf "${TMPDIR:-/tmp}"/types-* 2> /dev/null  # any frames a failed run left behind
  if ! check "$dir/$id.mp4"; then log "$id: CHECK FAILED; not published"; continue; fi
  title=$("$PY" -c "import json,sys; print(json.load(open(sys.argv[1]))['title'].replace(':', ' -').replace('/', '-'))" "$dir/$id.json")
  cp "$dir/$id.mp4" "$SAMPLES/$id - $title.mp4"
  pub=$(mktemp -d)  # only this video, so publish rebuilds index.json from the live one plus this entry
  cp "$dir/$id.mp4" "$dir/$id.json" "$pub/"
  if "$PY" -m anatomy.series publish formats "$pub"; then
    touch "$OUT/$id.published"; log "$id: published with hold, sample in $SAMPLES"
  else
    log "$id: PUBLISH FAILED"
  fi
  rm -rf "$pub"
done
log "all done"
