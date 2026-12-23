# Experiments ledger

Each experiment video carries an `"experiment"` field in its bank item (variable tested, what it's compared with, the
hypothesis, how to judge it), copied into its published json. Videos go out with `"hold": true` until Yashas approves
them. Judge each one on **Instagram** at **1 day** and **3 days** old, against the posts named in "Compared with":

1. **% of the video watched**: the clearest gap so far (hits 29-36%, flops 11-17%).
2. Views.
3. Shares per person reached (reach).
4. **Follows per 1,000 views** (the goal is 10K followers by Feb 28, 2027) and **saves as % of views**. Follows per video
   come from Instagram's Edits app (Insights), not Buffer, so they're filled in by hand. Saves are in `metrics.json`.

**Two kinds of winner (Dec 1, 2026, Edits Insights):** reach videos and follow videos are different formats.
- Study videos are followed and saved: supination vs pronation (fmt-types-08) 8.6 follows per 1K views and 3.6%
  saved; 6 kinds of freely moving joints (fmt-types-03) 5.4 and 4.2%; Diagnose (arm abduction) 4.7.
- Injury and ranking videos are shared but rarely followed: 11 types of fracture 1.7 per 1K, ankle 1.2,
  knee (fmt-types-17: 71K views, 1.59% shares per reach) 0.5, Top 5 sports 0.4.

Since Dec 1, the studio writer alternates the two: knee-mold injury sequels for reach, and "X vs Y, you'll never mix
them up again" study videos for follows, about half each.

Fill in the result columns from `metrics.json` (or Reels HQ). A result counts only once the post is 1 or 3 days old.

## Batch 1: Nov 28, 2026 ("types" studio videos)

**Starting data** (Instagram, before this batch):
- Winners:
  - fmt-types-01, 11 types of fracture: 1.1M views, 34% watched.
  - fmt-types-14, Top 5 most anatomically challenging sports: 86K, 36%.
  - fmt-types-10, Every way you can hurt your ankle: 84K, 29%.
  - fmt-types-08, 8 movement terms: 47K, 14%, 3% shares.
- Flops (1.5-5K views, 11-17% watched): knee (02), shoulder (04), joints (03), bones people break (06), headaches
  (07), back pain (11), planes (12), directional terms (13), pain relievers (16), deodorant (hiw-01).

**What all six copy from the winners:**
- The first frame is an injury happening: a bone snapping with chips, or a tear. There's a crack sound on frame 1.
- The title is big on screen from frame 0, the same size as Types 14's.
- Something changes every 2-3 s.
- A send line names a person.
- 57-67 s long.
- Kokoro af_heart reads it sentence by sentence.
- Every fact was checked blind by a separate agent and fixed where it disagreed.

### A) Title framing: "Every way you can hurt your X" (the ankle winner's words)

| id | Title | Compared with | Hypothesis | 1 day: watched / views / shares per reach | 3 days |
| --- | --- | --- | --- | --- | --- |
| fmt-types-17 | Every way you can hurt your knee | fmt-types-02 (5 knee injuries athletes get, flop) | Same topic, mostly the same shots; the framing, first frame and title alone lift watch-through from ~15% toward the ankle's 29% | **126,705 views, 21 s of 57 (37%) watched, 1.99% shares per reach, 0.80% saved, 0.54 follows per 1K. HIT** (still growing) | |
| fmt-types-18 | Every way you can hurt your shoulder | fmt-types-04 (4 shoulder injuries athletes get, flop) | Same as above, with two new shots (a collarbone snapping, impingement) | 3,683 views, 14 s of 58 (24%), 0.71% shares, 1.03% saved, 0.54 follows per 1K | |
| fmt-types-19 | Every way you can break your wrist | fmt-types-10 and fmt-types-01 (winners); fmt-types-06 (bones people break, flop) | A new topic in the winners' mold (bones breaking on screen, the ankle's framing) lands near 29-34% watched | 3,784 views, 16 s of 67 (24%), 0.30% shares, 0.42% saved, 0.53 follows per 1K | |

How to read it: if 17 and 18 beat their flopped twins clearly (about 2x watch-through), the framing is a lever, so
re-title the other flops' topics. If they stay near 15%, the topic was the problem, not the title.

### B) The ranked "Top 5" debate (the sports winner's format)

All three say "our ranking", count 5 to 1, keep #1 out of the hook montage ("#1 isn't even close"), and end on
"What's your #1? Comment below."

| id | Title | Compared with | Hypothesis | 1 day: watched / views / shares per reach / comments | 3 days |
| --- | --- | --- | --- | --- | --- |
| fmt-types-20 | Top 5 most painful bones to break | fmt-types-14 (winner); fmt-types-06 (flop, same subject) | Waiting for #1 holds viewers near 36% watched, and the order draws arguing comments | 7,587 views, 27 s of 60 (45%, the best watch-through), 0.69% shares, 0.33% saved, 0.40 follows per 1K | |
| fmt-types-21 | Top 5 injuries that end an athlete's season | fmt-types-14 (winner); fmt-types-02 and 04 (athlete-injury flops) | The flopped athlete-injury topic works as a debate | 6,299 views, 24 s (about 40%), 0.34% shares, 0.70% saved, **1.27 follows per 1K** (the batch's best) | |
| fmt-types-22 | Top 5 most common sports injuries | fmt-types-14 and fmt-types-10 (both winners) | A ranking plus "which one have you had" stacks and beats both winners' 29-36% | **56,476 views, 22 s (about 37%), 0.65% shares, 0.36% saved, 0.25 follows per 1K. Second hit** | |

How to read it: if the ranked videos average clearly more comments per view than batch A at similar watch-through,
the ranking is what draws comments. Make ranked sequels of the topics that win.

**Notes:**
- In fmt-types-22, only #1 (ankle sprains) comes from data: the NCAA Injury Surveillance System (Hootman 2007).
  Places 2-5 are our ranking, and the video says so.
- Jumper's knee appears in both 17 and 22.
- Music is ambient on all six (pinned per item) to keep it out of the comparison.

### Batch 1 results at 1 day (Instagram, Meta Business Suite, read Dec 2, 1:25 PM)

Also posted the same days, for comparison: foot (fmt-types-31, writer, same "every way" mold) 5,370 views, 19 s,
0.13% shares, 0.28% saved, 0.56 follows per 1K. Elbow (fmt-types-32) too early. Ask the Ace #1 (fmt-types-15) 1,988
views, 10 s, 0.12% shares, 0 follows. Quizzes about 1,500 views, 6-7 s, 0.1% shares, 0 follows.

**What we learned:**
- **A) The title framing is not the lever on its own; the topic is.** The same "Every way you can hurt your X" mold
  gave the knee 127K views but shoulder, wrist, foot and elbow 0.5-5K. The knee, like the ankle (89K), is the injury
  nearly everyone has had or fears. Body parts with a low ceiling (wrist, elbow, foot) don't spread in this mold.
- **B) The ranked Top 5 holds attention best** (22-27 s watched, more than anything else we post) and made a second
  hit (common sports injuries, 56K). The countdown to #1 is what keeps people watching.
- **C) Injury videos bring few followers, whatever the mold** (about 0.5 per 1K views; the Top 5s 0.25-1.27). Study
  videos bring 5-9 per 1K (supination vs pronation 8.6), so the 2 study slots a day stay.

**So, from Dec 2:** reach videos are universal knee- and ankle-level topics in Top 5 form ("Top 5 knee injuries ranked
by recovery time", "Top 5 most common gym injuries", "Top 5 injuries runners get"). Low-ceiling body parts (wrist,
elbow, foot, hand) only as a ranking, if at all. The 3-day columns get filled on Dec 3-4.

## Batch 2: Nov 30, 2026 (Healing Clock)

### C) A running clock over one process (fmt-types-35)

Copied from a format, not a topic: @ortho_tidbits' bone-healing reel (109K likes, Oct 18, 2026): one bone, a big
counter climbing from 0 DAYS to 1 YEAR, a stage tracker (1/4 to 4/4), one picture changing, and a last frame that
matches the first so it loops. Ours is drawn in the studio with the CT femur from "11 types of fracture"
(anatomy/healing.py, render/healing_scene.py, banks/healing/), narrated like the Types videos.

| id | Title | Compared with | Hypothesis | 1 day: watched / views / shares per reach | 3 days |
| --- | --- | --- | --- | --- | --- |
| fmt-types-35 | How a broken bone heals, from day 0 to 1 year | fmt-types-01 (fracture: 1.1M, 34%); the Types median | The climbing clock and the tracker keep people to the end and the loop adds rewatches: at or above 34% watched; everyone knows someone in a cast, so shares per reach beat the Types median | | |

**Sequels wait for the result.** fmt-types-36 (a broken wrist) and fmt-types-37 (a collarbone, and where the bump
comes from) are published on hold with `"release_on_hit": "healing"`. If fmt-types-35 is a hit (anatomy/hits.py:
3x the Types median in views, or in shares per reach), the series "healing" is hot for 5 days, the studio queue
promotes the sequels into the next open slots and texts Yashas. If it isn't a hit 80 hours after it posts, he gets
one text and they stay on hold.

## Dec 7, 2026: optimizing for followers per view (Yashas's decisions)

**Data** (Business Suite follows, every reel Nov 8-Dec 6, fracture excluded), follows per 1,000 views:
- "Never mix them up" / X vs Y / kinds of: **7.9**. Supination vs pronation 52K views, 495 follows; joints 5.3; radius
  and ulna 4.4.
- Diagnose This: 3.5 (the abduction case 4.7).
- Injury "every way": 0.87 (ankle 1.4).
- Sports rankings: 0.44 (about 16 follows a post, even at 30-110K views).
- Deep dives: 0.5, median 438 views.

**Decisions:**
1. **Never Mix Them Up is the channel's core.** Viewer requests go first: meniscus vs ACL (fmt-types-58), then tendon vs
   ligament (fmt-types-46), then the rest of the batch (#10-#19, written Dec 7).
2. **Daily mix from Dec 8:** 3 study (Never Mix Them Up, Diagnose, a deep dive on its days) and 2 reach. At most 1 sports
   ranking a day; the other reach slot is an injury breakdown or a hybrid.
3. **Hybrids are an ongoing test** ("testing can never go wrong"): a sports hook with a never-mix-them-up payoff (ACL vs
   MCL for football players, pitcher's vs tennis elbow, runner's vs jumper's knee). Judge them on views AND follows per
   1K against the sports rankings (0.44) and the study videos (7.9).
4. **Deep dives shrink temporarily, not permanently:** about every other day, as an ongoing test. Change one thing at a
   time (the hook, the framing toward an injury or "inside you, right now", the length), and track follows per 1K and
   views. **Back to daily** once one beats about 1,500 views and 2 follows per 1K.

| Test | id | Variable changed | Views (1 day) | Follows per 1K | Verdict |
| --- | --- | --- | --- | --- | --- |
| Hybrid 1 | fmt-types-70 | sports hook + study payoff | | | |
| Hybrid 2 | fmt-types-71 | | | | |
| Hybrid 3 | fmt-types-72 | | | | |
| Deep dive A | (next) | | | | |

## Dec 7, 2026: the knees hit and its sequels

**The hit:** fmt-types-55 "Top 5 sports hardest on your knees" (our ranking), posted Dec 6 at 8 PM: about 132K Instagram
views in its first 16 hours. Sports rankings bring reach but few followers (about 0.4 follows per 1K views), so its
sequels are mostly study videos meant to turn that audience into followers. Each caption opens by tying it to the hit
("Part 2 of the knee video that blew up: ..."). The question: do study sequels posted right after a sports hit convert
its viewers better than the hit itself?

| Sequel | id | Slot | Type | Views (1 day) | Follows per 1K | vs the hit |
| --- | --- | --- | --- | --- | --- | --- |
| The hit | fmt-types-55 | Dec 6 20:00 | sports ranking | ~132K at 16 h | | baseline |
| ACL vs MCL | fmt-types-70 | Dec 8 09:30 | hybrid (sports hook, study payoff) | | | |
| Meniscus vs ACL (viewer request) | fmt-types-58 | Dec 8 12:30 | Never Mix Them Up #10 | | | |
| Runner's knee vs jumper's knee | fmt-types-72 | Dec 8 16:00 | hybrid | | | |
| Top 5 sports hardest on your shoulders | fmt-types-54 | Dec 8 20:00 | sports ranking (the day's one) | | | |

Fill in from Business Suite (follows per post) at 1 day. If the study sequels convert at 3x+ the hit's rate, every
future sports hit gets 2-3 study sequels within 24 hours.

## Dec 11, 2026: content rule (Yashas)

"The latest video of the top 5 most anatomically challenging sports remake is not ideal. That isn't the point of this
page, it's just some fun videos, but we shouldn't be reordering a ranking list just because of comments. I liked how
you did the wrestling comment and you said the sports you said we missed, but make sure not to sway from the Anatomy
Ace portion."

- fmt-types-53 (challenging sports, re-ranked; posted Dec 10 20:00) put on hold; no more re-ranked lists.
- Viewer-request sequels stay (fmt-types-77 wrestling knee, fmt-types-78 the sports you said we missed) when every item
  teaches real anatomy; the sport is only the hook.
- Sports stay at most 1 a day; the study formats are the core.

## Dec 11, 2026: TikTok and Instagram pick different hits

Views by platform (metrics.json):

| Video | TikTok | Instagram |
| --- | --- | --- |
| Top 5 most painful bones to break (fmt-types-20) | 2,241,278 | 14,335 |
| Every degree of burn (fmt-types-27) | 163,657 | 3,194 |
| Every way you can hurt your knee, part 2 (fmt-types-39) | 41K | 2K |
| 8 body movement terms (fmt-types-08) | 560 | 53K |
| Top 5 sports hardest on your shoulders (fmt-types-54) | 25K | 188K |

TikTok rewards visceral body topics ("would hurt most", pain, burns); Instagram rewards sports framing and study
videos. From Dec 11 the hit check runs per platform: a post that does 3x its own platform's median is a hit on that
platform and its series gets sequels, even if it flopped on the other one. **New formats are judged per platform**:
the 1-day columns get a TikTok and an Instagram number each. TikTok's Creator Rewards only pays for videos over 1 minute,
so TikTok-aimed sequels run 60 s or more.

## Dec 16, 2026: outlier formats and the skip-intro variable

Three formats copied from outlier videos (notes in ~/virality-research/anatomy-outliers/notes/), two videos each, all
study items ("value": true, "goal": "study", each item's "experiment" names its format). Every one says its claim in
the first second. One at 12:30 a day, Dec 17-22:

| Posts | id | Format | Video | Opening |
| --- | --- | --- | --- | --- |
| Dec 17 12:30 | fmt-types-103 | how doctors fix it | How doctors rebuild a torn ACL in 6 steps | with the intro (baseline) |
| Dec 18 12:30 | fmt-types-105 | everyday claim | That crack in your knuckles is not your bones | straight on the claim |
| Dec 19 12:30 | fmt-types-107 | not where you think | 5 organs that are not where you point | straight on the claim |
| Dec 20 12:30 | fmt-types-104 | how doctors fix it | How doctors fix a broken thigh bone in 6 steps | straight on the claim |
| Dec 21 12:30 | fmt-types-106 | everyday claim | Your funny bone is not a bone | straight on the claim |
| Dec 22 12:30 | fmt-types-108 | not where you think | 5 bones that are not what you think | straight on the claim |

**The second variable: skip the intro.** The types engine used to put a ~3 s intro after the hook ("6 steps.", "5
organs, and where they really are.") over a pull-back shot. An item with `"skip_intro": true` (anatomy/types.py, Dec 16)
drops that line and shot: the hook is said from 0 s over the montage, the big title is on screen from frame 0, and the
first step follows the montage, about 3-4 s sooner. fmt-types-103 already rendered with its intro and keeps it as the
baseline; 104-108 open straight on the claim. Only 104 vs 103 (same format) compares the intro directly; the rest
compare formats, all without the intro.

**Judge** each post at 1 day and 3 days old, **per platform** (Instagram and TikTok separately): views against that
platform's own median for the channel, shares per reach, and follows per 1K views (Business Suite on Instagram).
**The winning format gets 3 sequels within 48 hours** from the value-writer tab. 104 vs 103 is the evidence for whether
`skip_intro` should become the default for new types items.

| id | Format | Intro | IG views 1d (x median) | IG views 3d | IG shares/reach | IG follows/1K | TT views 1d (x median) | TT views 3d | TT shares/reach | TT follows/1K |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| fmt-types-103 | how doctors fix it | yes | | | | | | | | |
| fmt-types-105 | everyday claim | no | | | | | | | | |
| fmt-types-107 | not where you think | no | | | | | | | | |
| fmt-types-104 | how doctors fix it | no | | | | | | | | |
| fmt-types-106 | everyday claim | no | | | | | | | | |
| fmt-types-108 | not where you think | no | | | | | | | | |

## Dec 19, 2026: look test, navy vs grey studio (one variable)

Yashas picked the navy studio backdrop for "5 moves your knees love": fmt-types-135 (navy) posts Dec 20 at 16:00;
fmt-types-113 (the same video on the usual grey sweep) is retired and never posts. The only change is the backdrop and
colour scheme; script, voice, shots and length are the same.

Judge 135 at 1 day, Instagram and TikTok separately, against the grey study videos of the same week (Never Mix Them Up,
5 habits): views, saves as % of views, and follows per 1,000 views. No wider switch to navy until it clearly wins on
saves and follows, not just views; if it does, test navy on 2-3 more study videos before changing the default look.

| Video | Look | Posted | 1-day views (IG / TT) | Saves % | Follows per 1K | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| fmt-types-135 | navy | Dec 20 16:00 | | | | |
| grey baseline (same week) | grey | Dec 18-22 | | | | |
