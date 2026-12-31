# Studio stock: the writer and the Mac render queue

Studio videos (Types breakdowns, Diagnose this, deep dives / One Takes) are the winners; plain quizzes are the
least shared format. When studio stock ran out in late November 2026, almost every slot fell back to quizzes for days.
This keeps that from happening again. Yashas approved (Nov 29, 2026) that studio videos which pass the automated
checks post automatically. Every one is still copied to `~/Anatomy Ace samples/Experiments/` so he can veto it: he
drags the file into its `Veto` folder, and the queue puts it on hold and swaps it out of Buffer.

## The pieces

| Piece | Where | When |
| --- | --- | --- |
| Stock check | `python -m anatomy.stock` (config.json `studio`) | every queue run; also on GitHub (watchdog) |
| Render queue | `python -m anatomy.studio run`, launchd `com.anatomyace.studio-queue` | every 30 minutes on the Mac |
| Writer | Claude Code task `~/.claude/scheduled-tasks/anatomy-studio-writer/SKILL.md`, launchd `com.anatomyace.studio-writer` | daily 11:15 AM, only when a format has under 7 days |
| Daily Short | `anatomy/shorts.py`, at the end of every queue run (config `youtube_direct`) | uploads the next 09:30 video straight to YouTube from 6 PM the evening before |
| Watchdog | the `studio-watchdog` job in daily.yml | daily; fails (GitHub emails Yashas) when the Mac has been quiet for 36 h |

State lives on the Mac in `~/.anatomy-studio/`: `settings.json` (Yashas's decisions: approved, pins, the daily mix; edit this one, the queue only reads it), `queue.json`, `ledger.jsonl` (every render, publish and promotion;
read it before promoting anything by hand), `state.json`, `reserved.json` (ids another chat has claimed),
`renders/<id>/render.log`. Logs: `~/Library/Logs/AnatomyStudio-queue.log` and `AnatomyStudio-writer.log`.

**Daily need** (config `studio.per_day`): Types 4.5, deep dive 0.5, Diagnose 0.
**Diagnose this is switched off (Yashas, Dec 30, 2026): write and render no new ones.** Movement videos (Types) replace it. A
format at 0 is not counted, never sets off a low-stock text, and `anatomy.studio add` refuses it. Finished Diagnose videos stay as a
backup for a slot nothing else can fill (config `formats.backup`). To switch it back: `per_day` diagnose 1 and types 3.5, and move
"diagnose" from `formats.backup` to `formats.cycle`.
Stock is counted in days: ready videos (published, not posted or queued, not on hold) divided by that need.

## The queue's rules (anatomy/studio.py)

- One render at a time. It starts with at least 60% battery, or 40% when plugged in, and pauses if the Mac is unplugged under 40%
  (config `studio.min_charge`; Main, Dec 31, 2026), so jobs can simply wait in the queue for power. Never alongside another Blender, Remotion
  or Manim job, Blender on 4 threads, 2 minutes of cool-down between renders, and no render with under 4 GB free.
- Each job renders from a temporary checkout of the writer's commit, so `~/anatomy-reels` (and other chats' work)
  is never touched. Temporary frames are deleted after every job; no 3D cache is kept.
- The video check: its length (Types 45-80 s, Diagnose 20-45 s, deep dives 25-80 s), sound, no blank frames, the
  caption builds with no pronunciation marks left, at most 5 hashtags, no `LABELOUT` (a label off screen) in the log.
  It also writes a contact sheet. A job is only accepted with a passing fact-check report and a passing whisper report.
- Published on `hold` until its labels are checked ("Checked first", below), or for `"keep_hold": true` jobs until Yashas
  approves them one by one (those are never promoted). Then the sample is copied.
- Promotion: each ready studio video goes into the earliest queued **quiz** slot at least 2 hours away, through
  daily.yml's `promote` action. It never goes over a studio video. Deep dives take 18:00 first, and other formats
  leave a far-off 18:00 to a deep dive that's rendering. A day gets at most two of one format.
- Texts Yashas (`~/ysq/bin/text-me.sh`, at most once a day per problem, never 10 PM to 8 AM) when a render fails
  twice or fails its check, disk is under 4 GB, the Mac was off or asleep for a day, a promotion didn't land, or any
  format has under 3 days of stock (renders included).

## Changing the caption of a queued post

Change `caption_text` (or the caption fields) in the video's JSON and `index.json` on its release first. Then run the daily
workflow with action `recaption` and the ids in "only": it edits the same Buffer posts, keeps their time and video, and prints
each post read back (4 Buffer calls for one video). The public index can be a few minutes old, so wait before running it.
Action `read-queued` (ids in "only") changes nothing: it checks that the queued posts have the right time, video and caption.

## The daily Short (anatomy/shorts.py, from Dec 31, 2026)

Buffer's free plan stopped publishing Shorts on Dec 28, so Yashas chose uploading straight to YouTube. Buffer gets no YouTube posts
at all now (config `platform_slots.youtube` is empty; keep it empty, or a Short posts twice).

- From 6 PM ET the evening before, the video queued for the next 09:30 slot goes up through the long-form line's bridge
  (`~/anatomy-longform/yt.py`): private, public at its slot, with Instagram's file and caption. One a day.
- The record is `~/.anatomy-studio/shorts/ledger.json` (video id -> YouTube id). Never delete it: it stops double uploads.
- If the slot's video changes, the old Short is parked (private, no date) and the new one goes up. Bridge only, never YouTube Studio.
- Mondays: the long-form uploads (at most 2) go first. After two of them, Tuesday's Short goes up from 03:15 on Tuesday.
- A daily limit stops it until the next day. Every problem is an `attention` line in `ledger.jsonl` (keys `shorts:...`).
- Numbers: once a day from 14:30 ET the pass reads the Shorts already out. Every reading, watch time included, stays in
  `~/.anatomy-studio/shorts/views.json`. Views, likes and comments go to `shorts.json` on the formats release, and GitHub's
  Tracker merges them into `metrics.json` (keys `yt-<YouTube id>`). Only the Tracker writes `metrics.json`; never do it from the Mac.
- Look: `python -m anatomy.shorts status`. Off: config `youtube_direct.enabled` false.

## Checked first (anatomy/cleared.py, from Dec 30, 2026)

No video posts, pinned or not, before someone has checked that every label points at the part it names. "Atlas vs axis" sat in
stock with its DENS label on the wrong bone, and a look at everything pinned for Jan 1-11 found three more (82, 83, 179).

- A new render goes out on hold with `hold_why: "unchecked"`; it still counts as stock. The queue promotes only videos that
  `~/.anatomy-studio/cleared.json` lists as checked, by the sha256 of the file, so a re-render has to be checked again.
- `python -m anatomy.cleared list` shows what waits, soonest post first. `sheet ID [SECONDS]` makes frames to look at (no
  Blender), to find the labels. Then look at each label's dot at full size with `zoom ID T:X:Y ...` (never clear from the sheet:
  five wrong labels got through that way on Dec 30), also **while the view turns or zooms**: a dot can slide onto a neighbour
  or behind the bone.
- When the voice or a caption tells people to **feel or find a spot**, the dot has to be on that exact spot, not just on the
  right bone (179: on the hamate, but beside its hook). The Blender check can't tell. For Types videos also read `~/.anatomy-studio/checks/pointer/ID.txt`, which the queue fills in by
  itself (with at least half a battery, or 40% on the charger, soonest post first). That Blender check can't see loose markers
  ("Landmark" blobs) or the yellow label's own line, so a clean report alone is not enough.
- Then `ok ID "what was checked, small flaws"`, which also takes off that hold, or `block ID "what is wrong"`. A label on the
  wrong structure blocks the video; a small overlap or graze is noted and doesn't.
- This comes on top of Yashas's or the main tab's approval; it never replaces it.

## The post check (anatomy/guard.py, from Dec 30, 2026)

Runs in every studio pass, so no chat has to be open. `python -m anatomy.guard` prints the latest results.

- **Before a slot** (posts in the next 24 hours): the queued video is the pinned one and isn't waiting for Yashas; its file is an approved one (only for ids in settings `approved_sha`); it's on the right platforms; Buffer holds that file for that time. The 09:30 Short must be uploaded 2 hours before. From 8 PM the evening before, an empty slot is a problem too.
- **After it**: it went out on Instagram and TikTok (a problem at once if Buffer reports an error, otherwise after an hour), and the Short is public.
- **Buffer calls**: one request when a post is queued and one after its slot, through the `check-posts` workflow (GitHub has the key). It asks again only if the post changed or something was wrong, 6 times at most each side.
- **Approved files**: settings `"approved_sha": {id: {"ok": [sha256, ...], "fallback": folder}}`. If the release holds another file for a pinned video, the copy in `fallback` goes back on the release, and into the queued post. So add a new version's sha to `ok` before publishing it.
- **Texts Yashas** once per problem, in one sentence, if it lasts 75 minutes or the post is within 2 hours. Between 11 PM and 8 AM only for a post in the next 2 hours. A different caption is only noted. Six hours without a working check is a problem too.
- **Files** in `~/.anatomy-studio`: `post-check.json` (every result with its time) and `readings.json` (Instagram and TikTok numbers of every studio video at about 24 and 72 hours, with `age_hours` when read and `numbers_age_hours` when Buffer last refreshed them, 4 to 8 hours earlier: compare posts on that one; a missed reading stays missing).

## Anatomy Ace is a study and anatomy channel first (Yashas, Dec 11, 2026)

- Never make a "re-ranked" video: a ranking reordered because of comments. (fmt-types-53, the re-ranked challenging
  sports list, was one; it's on hold.)
- Viewer-request sequels are fine ("You asked: the sports you said we missed", the wrestling knee video) when every
  item teaches real anatomy: which structure, how it gets hurt, the mechanism. The sport or the comment is only the hook.
- Sports content is a small side dish, at most 1 a day. The core is the Never Mix Them Up series, every-type-of sets,
  movement videos and deep dives (Diagnose This is switched off since Dec 30, 2026).

## Writing new items (the writer follows this)

Pick topics share-first (the viral-reels skill). Every item names **who it's for**, **who they send it to** and
**why sending helps** (the `for` field), and its send line names that person. Sources for topics, best first:

0. **Follower winners first** (top of `scorecard.md`, from Dec 23, 2026): sequels of the posts with the most saves per
   1,000 views. Saves track follows, which is the goal; views don't.
1. Sequels of a hot series (`hits.json`, `status.json` "hot"): more of what just hit, within a day. A hit whose `by` is
   only "shares" on a few hundred views isn't a reason to write anything.
2. The winners' molds: "Every way you can hurt / break your X" (the ankle, 84K), "Top 5 ... (our ranking)" with #1
   kept out of the hook (the sports one, 86K), "N types of X" broken on screen (fracture, 1.1M). Check
   `docs/EXPERIMENTS.md` for which molds are winning, and copy those.
3. `~/anatomy-motion-topics/BACKLOG.md` (deep dives) and the experiment ledger's "make sequels of the topics that win".

What the winners share: the first frame is the injury happening (a crack sound on frame 1), the big title from frame
0 (`hook_title`), something changes every 2-3 s, 57-67 s for Types, a send line naming a person, Kokoro af_heart
sentence by sentence, every line clear on its own to a first-time viewer, numbers spelled out for the voice.

Use only the models in `assets/models/` (new models need a person to extract them). Never invent a fact: standard
textbook anatomy and settled science, calm, no medical advice (an ER line where it's urgent).

**Ids:** the next free number after everything in `banks/`, the formats and deepdives indexes, `queue.json` and
`~/.anatomy-studio/reserved.json`.

### Types (`banks/types/<slug>.json`)
Write a script like `scripts/experiments_bank.py` (its `every()`, `top5()`, `ty()` and `old()` helpers reuse show
blocks that already rendered well) and run it. Then:
1. `python -m pytest -q tests/test_types.py`
2. `python -m anatomy.types say ID`: every line must come back `ok`. Fix the wording or add a `[word](IPA)` mark
   until it does.
3. `python -m anatomy.studio lock -- python -m anatomy.types stills ID DIR` and look at every still: the title fits,
   each pin sits on the right bone, labels stay in the safe area (header at y ≥ 245, nothing important below
   about 1600, below y 1100 within x 60-900), and the break or tear is visible.

### Diagnose this, switched off Dec 30, 2026 (`scripts/diagnose_bank.py` → `banks/diagnose/studio.json`)
Append a case to the script, rerun it, then `python -m anatomy.diagnose say ID` and
`python -m anatomy.studio lock -- python -m anatomy.diagnose stills ID DIR`. Four choices with a real trap,
the answer spread across A-D, and the cover never shows the answer.

### Deep dives (One Takes, in `~/anatomy-motion-topics`)
Copy `onetake-water-3d` (Kokoro voice, Remotion + three.js, no Blender) to `onetake-<topic>-3d`. Symlink its
`node_modules` instead of copying it (1 GB). Write `src/topic.json` and the topic's scene and HUD code, then build
the audio (`~/.venvs/explain/bin/python scripts/build_audio_kokoro.py`). Then run `sync_check.py` and `gap_check.py`
(the whisper checks), and `node scripts/stills.mjs` for stills (under `python -m anatomy.studio lock --`). The job's
`steps` are the Remotion render, `release6-3d/tools/encode_final.sh` and a step that writes the published json (the
fields of `stage-water-kokoro/dd-onetake-water.json`, with `seconds`). `output` names the mp4 and json.

### Healing Clock (`banks/healing/`, `python -m anatomy.healing`)
One bone healing under a running clock (`anatomy/healing.py`; docs/EXPERIMENTS.md batch 2). Items post as Types
(job kind `types`: `anatomy.types release` hands them to `anatomy.healing`) and carry `"series_name": "healing"`. An
item's `"bone"` picks an atlas bone (`{"model", "part", "break_at"}`; none: the CT femur) and `"bump"` keeps part of
the callus for good (a collarbone). Check with `python -m anatomy.healing say ID` and
`python -m anatomy.studio lock -- python -m anatomy.healing stills ID DIR`.

**Sequels that wait for a hit:** an item with `"release_on_hit": "<series>"` is published on hold and isn't stock.
While that series is hot (`hits.json`), the queue treats it as ready and promotes it first; it texts Yashas when that
happens, or once if the series' first post is 80 hours old without a hit (`studio.hit_watch`). Write sequels this
way whenever a new format's first video is an experiment, so a hit gets its follow-up within a day.

### The blind fact-check (required for every item)
A separate agent gets only the list of claims: every spoken line, label, chart row, caption line, the answer and the
trap. It doesn't get our sources or reasoning. It checks each claim against primary sources (textbooks, NCBI
StatPearls, AAOS OrthoInfo, NHS, university anatomy pages) and marks each one confirmed, disputed or unsure. Fix or
drop everything that isn't confirmed, then have it check the changed claims again. Save the result as
`~/.anatomy-studio/checks/<id>-facts.json`: `{"id", "verdict": "pass", "claims": [...], "sources": [...]}`. The
whisper result goes in `<id>-whisper.json`: `{"id", "verdict": "pass", "lines": [...]}`. The queue refuses a job
without both.

### Queue it
Commit the item on the writer's branch `claude/anatomy-studio` in its own worktree, `~/anatomy-reels-wt/writer`
(never in `~/anatomy-reels`). Push it, keep one open PR for that branch, and add the job. The PR merges by itself
(writer-automerge.yml, on since Nov 30) when its checks pass and it only adds `banks/types/*.json` files, appends
Diagnose cases or changes `scripts/*bank.py`; anything else waits for Yashas.

    python -m anatomy.studio add job.json
    {"id": "fmt-types-31", "kind": "types", "commit": "<sha>",
     "fact_check": "~/.anatomy-studio/checks/fmt-types-31-facts.json",
     "whisper": "~/.anatomy-studio/checks/fmt-types-31-whisper.json"}

## Other brands' renders (Ball Knowledge, Finance Explained, Anatomy long-form)

Every Blender, Remotion or Manim render on the Mac goes through this queue, so only one runs at a time. Another tab
adds a job with `python -m anatomy.studio add job.json`:

    {"id": "ball-crazy-12", "kind": "external", "brand": "ball", "project": "~/ball-breakdowns",
     "steps": [["npm", "run", "render", "--", "crazy-12"]], "done_file": "~/ball-breakdowns/out/crazy-12.mp4"}

The queue runs the steps under its rules (AC power, cool-downs, the disk floor) and logs `external_done` or
`render_failed` in the ledger. The owning tab checks, publishes and posts the result itself. Anatomy's own jobs go
first while its studio stock is under 3 days; otherwise jobs take turns in the order they were added.

## Texts (Yashas, Dec 3, 2026: hands-off)

Yashas gets a text only for a win (a hit, a milestone) or something only he can fix (the Mac off or on battery for a
day, disk space). Everything else (low stock, a failed render, a promotion that didn't land, the writer stopping) is
logged as an `attention` event in the ledger for the studio chats to handle.
