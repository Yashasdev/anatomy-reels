# Anatomy reels (3D)

Short vertical quiz videos about human anatomy, made from real 3D anatomy models with Blender. A part of an
organ glows; viewers name it; the video explains it. Separate from the act-reels engine on purpose: Blender is a
big, different install, and 3D rendering is slow, so it lives in its own repo.

    python -m anatomy.make heart-01      # renders out/heart-01.mp4 (needs Blender, see requirements.txt)

- `banks/*.json`: the questions (organ model, the part to light up, four choices, the trap, the narration).
- `render/blender_scene.py`: runs inside Blender; renders the organ turning, one part lit, as transparent frames.
- `anatomy/make.py`: the narration (Kokoro), the quiz layout on top, sound, and the final MP4.
- `banks/formats/` and `anatomy/formats.py`: two more formats drawn by the same code, rendered ahead on a Mac
  (`python -m anatomy.formats release DIR`): "Which bone is missing?" (`missing.json`: the region swings with one bone
  hidden, which fades back in glowing at the answer) and "Zoom out: guess the body part" (`zoom.json`: the camera starts
  on an extreme close-up of one part and pulls back; the part lights up at the answer). Rules are in tests/test_formats.py.
- `banks/types/` and `anatomy/types.py` (+ `render/fracture_scene.py`): the "types" format, a sixth rotating format
  copied from a studio-style breakdown reel: one femur on a gray studio sweep breaks 11 ways (booleans in Blender),
  with chips flying, a slow push-in, a typed yellow label pinned to each break, captions read by Kokoro, whip cuts
  between types and a closing chart that is also the cover. Rendered on a Mac (`python -m anatomy.types release DIR`,
  about an hour at full size; `preview ID DIR` makes a quick half-size check), then published with
  `python -m anatomy.series publish formats DIR`. Other topics need no new Blender script: an item with
  `"scene": "parts"` (banks/types/knee.json, joints.json, shoulder.json) is drawn by `render/types_scene.py` from
  Z-Anatomy parts, each type saying which parts show, how they move (joints through their range), tear, stretch
  (drawn straps for tendons the atlas lacks), light up or turn red, and where the label pins. `python -m anatomy.types
  say ID` voices a script and prints what whisper hears, to catch mispronounced words before rendering.
  `scripts/extract_organ.py` has the `knee` and `shoulder` models (bones, cruciates, menisci, rotator cuff, labrum).
  From fmt-types-09 a show can also add `blobs` (discs between vertebrae, a disc bulge, bone spurs; they can swell
  in at the event), tear a drawn strap, crop the chart picture (`chart_frame`) or use `"model": "cells"`: red blood
  cells built in the scene (A = lime spikes, B = grey beads, Rh = blue studs), no model file. These sit in an opt-in
  block of `render/types_scene.py`, left out of the 3D cache key when unused, so earlier videos keep their caches.
  From fmt-types-12: `"model": "skeleton"` (the head, spine, chest, pelvis, shoulder, forearm and leg bones joined,
  right side mirrored), glowing see-through panes (`"shape": "box"`, kind `slab`) for body planes, and label pins
  that ride a move's group, so a pin slides between two spots as a pair's second term is said.
- From fmt-types-50 (Dec 5, 2026) a show can carry an `"organ"` block (render/types_scene.py, opt-in and out of older
  videos' cache keys): wet soft-tissue materials, vessels rebuilt along the atlas centre lines, blood or air particles
  that flow, pile up behind a clot or drain, food and clots moving along a path, swelling, starved tissue spreading out
  from a blocked vessel, a beating heart (normal beat, ventricular fibrillation, CPR, an AED shock), timed to the
  narration's lines ("L2", "E3"). Models `airway`, `brain_arteries` and `heart_vessels` come from scripts/extract_organ.py.
- From fmt-types-55 (Dec 5, 2026) a show can carry the opt-in "loads" keys (render/types_scene.py): `arrows` (glowing blue force arrows that strike a point at given times)
  and `fill` (bones filling with gold from the ground up, a step per impact: bone building where it's loaded). Written by
  `scripts/sports_top5_bank.py` (Top 5 sports hardest on your knees; Top 5 sports that build the strongest bones).
- `banks/cinematic/` and `anatomy/cinematic.py` (+ `render/brain_scene.py`, `render/blood_scene.py`): cinematic 3D
  videos on dark backgrounds (Nov 2026): the deep dive dd-brain-anger ("This is why you hate your boyfriend") and the
  blood types rebuild fmt-types-09b. Each item lists `beats` (a voiced line; it can start a `shot`, pin a yellow
  `label`, colour caption words with `hl`, show a `stage` pill or a 2D `fx`: bubbles, meters, a hormone tag, the
  cortisol clock, memory cards, a counter, a stamp, a checklist) and `shots` (what Blender animates: camera orbit and
  push, which deep structure glows when, particle streams for nerve signals and hormones, a glass window through the
  remeshed cortex). Captions show as short phrases timed to the voice; the last beat is the send line, held alone.
  The brain is the Z-Anatomy gyri voxel-remeshed into smooth hemispheres (EEVEE; Cycles measured at 10+ min a frame).
  `python -m anatomy.cinematic stills DIR` (look samples), `preview DIR ID` (half size, every third frame),
  `release DIR ID --keep FRAMES --samples N` (full render; a stopped render resumes from the kept frames).
- `banks/diagnose/` and `anatomy/diagnose.py`: "Diagnose this" in the gray studio (fmt-diagnose-09 on; 01-08 were
  Remotion cards): a short case read by Kokoro af_heart sentence by sentence, a pulsing red spot where it hurts, four
  choices on a card under the 3D, a 3-2-1 countdown, the answer lit yellow and the trap turned red on Z-Anatomy parts
  (`render/types_scene.py` draws the five shots), then a send line. The cover repeats the question, never the answer.
  The bank is written by `scripts/diagnose_bank.py` (edit that, then rerun it). `python -m anatomy.diagnose say ID`
  (whisper check), `stills ID DIR`, `preview ID DIR`, `release DIR [ids]` (each video's json has `"hold": true` until
  Yashas approves). Models `elbow`, `foot`, `hamstring` and `neck` come from `scripts/extract_organ.py`.
- `anatomy/hits.py` and `hits.json`: the daily hit check (after the tracker). An Instagram post 12-72 hours old with 3x
  the median views of the last 30 Instagram posts of its own type (quizzes, deep dives, or that format) and 1,000+, or
  3x their median shares per person reached (and 2+ shares), makes its series hot for 5 days. A type with under 6
  posts of its own gets no verdict yet. Series: a format, or for deep dives `series.json` (id or
  `dd-onetake-*` -> name), else a `"series_name"` in the video's json, else the id family; one-offs are their own id. Hot series post first in their slots (a hot format at most once
  a day); quizzes are reported only. Under 3 left in stock: a "make more" warning and `status.json` `"hot"`.
- `hints.json`: id -> "Hint: ..." posted as the Instagram first comment (config `"first_comment"`, off until approved;
  a video's own `"hint"` works too). Never on Notify-me posts. Each post is read back from Buffer; a dropped comment
  only warns. New hints get a separate check: true, and not giving the answer away.
- `scripts/extract_organ.py`: pulls one organ out of the 300 MB Z-Anatomy atlas into a small model file.
- `anatomy/stock.py`, `anatomy/studio.py` and `docs/STUDIO.md` (Nov 30, 2026): studio videos never run out. The stock
  check counts ready Types, Diagnose and deep-dive videos in days (config `studio`); a daily Claude Code writer on the
  Mac writes more when a format has under a week (blind fact-check and whisper check required), and a launchd render
  queue renders one at a time (AC power, 4 threads, cool-downs, 4 GB disk floor), checks, publishes and promotes each
  into the next queued quiz slot. It texts Yashas when something blocks. Install with `scripts/mac/install_studio.sh`.
- `ATTRIBUTION.md`: model licenses (CC BY-SA) and credits every caption must carry.

Facts must be standard textbook anatomy, checked by a separate blind pass like the other channels. Nothing is
medical advice.
