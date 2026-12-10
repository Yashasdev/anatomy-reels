# Fast render experiment (Dec 9, 2026)

> **Dropped Dec 10, 2026 (Yashas):** a 4-9% gain wasn't worth it, so the fast-render code was removed (revert of PR #110). Kept only as a record of where render time goes.

Goal from the be-delusional ask: make Anatomy studio renders 10x faster on the M5 Air (Types under 3 min from a
26.5-min median; Diagnose under 90 s from 15 min) with the same output. **Result: 10x is not physically possible on
this Mac at today's quality.** The GPU's own drawing time is about 83% of a job, and nothing that leaves the picture
the same makes it shorter. The new path (`anatomy/fastrender.py`, `studio.fast_render`, **off**) removes the waiting
around the GPU and saves **4-9%** a job (Types median 32.9 -> 30.3 min, Diagnose 14.5 -> 13.5 min) with the same
video: identical duration, identical audio, SSIM the same as the old pipeline against itself, every check passing.

## Where the time goes (old pipeline, per job)

| Stage | Types (fmt-types-81, 71 s video, 2,130 frames) | Diagnose (fmt-diagnose-31, 37 s, 1,089 frames) |
|---|---|---|
| Voice (Kokoro, 5 cores) | 16 s | 9 s |
| Blender scene setup and shader compile | 14 s | 6 s |
| Blender drawing (GPU, 32 samples, motion blur) | 1,347 s (0.63 s/frame) | 682 s (0.63 s/frame) |
| Blender PNG save (CPU, GPU idle) | 179 s (0.084 s/frame) | 87 s (0.080 s/frame) |
| 2D pass and x264 encode (after Blender) | 131 s | 84 s |
| Audio and mux | 4 s | 2 s |
| Video check | 3 s | 1 s |
| **Total** | **28.2 min** | **14.5 min** |

During Blender the GPU is 83-93% busy (ioreg "Device Utilization") and Blender's CPU is about 40% of one core. The
"near one core" seen before was the 2D pass after Blender, and the "GPU 50%" an average over the whole job.

## The true floor

GPU drawing time x frames, measured per job from Blender's own log (render time minus save time):
Types median **25.3 min** (0.46-0.94 s/frame, set by how much anatomy is on screen), Diagnose median **11.4 min**.
A 3-min Types render would need about 0.08 s a frame, 6-12x less GPU work than 32 EEVEE samples with motion blur at
1080x1920 take on this GPU. The new path ends within about 17% of the floor (floor/new = 0.83); the rest is the PNG
save (Blender saves each frame before drawing the next) and setup.

## What was tried (fmt-types-81, frames 600-719)

| Variant | Blender s/frame | Picture vs today |
|---|---|---|
| Today (1 process, 8 threads, PNG compression 15) | 0.63 | (the baseline) |
| Uncompressed PNG frames | 1.04 (the save itself went from 0.095 to 0.25 s) | identical (SSIM 1.000000) |
| 2 Blender processes x 4 threads | 1.30 per frame per process, slower overall | identical |
| 3 processes x 2 threads | 1.60, slower overall | identical |
| 16 samples | 0.74 (ran last, on a hot Mac) | SSIM min 0.9886 on the 3D layer: fails |
| 8 samples | 0.42 | SSIM min 0.9727: fails |
| Blender's frame list ("only") instead of animation render | same | SSIM 1.000000 |

The GPU is already saturated, so more processes only contend for it. Not tried because the data rules them out:
h264_videotoolbox (the encode now runs during Blender and costs nothing extra), voice caching (16 s of ~30 min),
dropping the 2-min cool-down (it sits between jobs, not inside them; frames also get slower through a long render,
e.g. 0.51 -> 0.84 s on fmt-diagnose-30, from the heavier shots and the fanless Air warming up, in old and new alike).

## The 10-job proof (old = main, new = switch on; back to back, idle queue, under the Blender lock)

| Job | Video | Old min | New min | Saved | Voice s | Blender s (old / new) | 2D pass after Blender s (old / new) | Audio+mux s | GPU draw s/frame | Save s/frame (old / new) | SSIM min / mean | Control min / mean | Checks |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| fmt-types-73 | 75.3 s, 2251 fr | 41.4 | 37.9 | 8% | 17 / 18 | 2317 / 2248 | 141 / 0 | 5 / 4 | 0.939 | 0.085 / 0.092 | 0.9897 / 0.9970 | 0.9912 / 0.9970 | ok / ok |
| fmt-types-76 | 76.9 s, 2300 fr | 32.9 | 30.3 | 8% | 26 / 18 | 1789 / 1793 | 152 / 0 | 4 / 5 | 0.660 | 0.111 / 0.119 | 0.9902 / 0.9980 | 0.9902 / 0.9981 | ok / ok |
| fmt-types-79 | 70.6 s, 2110 fr | 21.5 | 20.0 | 7% | 17 / 13 | 1152 / 1179 | 116 / 0 | 4 / 4 | 0.455 | 0.084 / 0.096 | 0.9894 / 0.9976 | 0.9917 / 0.9979 | ok / ok |
| fmt-types-80 | 73.3 s, 2191 fr | 33.1 | 31.7 | 4% | 18 / 16 | 1838 / 1880 | 123 / 0 | 4 / 4 | 0.752 | 0.081 / 0.092 | 0.9931 / 0.9978 | 0.9932 / 0.9974 | ok / ok |
| fmt-types-81 | 71.3 s, 2130 fr | 28.2 | 26.9 | 5% | 16 / 17 | 1539 / 1591 | 131 / 0 | 4 / 4 | 0.632 | 0.084 / 0.099 | 0.9834 / 0.9961 | 0.9834 / 0.9959 | ok / ok |
| fmt-diagnose-28 | 41.5 s, 1230 fr | 19.7 | 17.9 | 9% | 12 / 14 | 1050 / 1055 | 114 / 0 | 3 / 2 | 0.729 | 0.119 / 0.126 | 0.9938 / 0.9985 | 0.9937 / 0.9985 | ok / ok |
| fmt-diagnose-29 | 38.9 s, 1153 fr | 17.9 | 21.4 | -20% | 10 / 10 | 974 / 1272 | 88 / 0 | 2 / 3 | 0.755 | 0.083 / 0.205 | 0.9931 / 0.9979 | 0.9934 / 0.9979 | ok / ok |
| fmt-diagnose-30 | 34.3 s, 1013 fr | 13.8 | 13.1 | 5% | 8 / 8 | 742 / 772 | 75 / 0 | 2 / 2 | 0.645 | 0.082 / 0.100 | 0.9941 / 0.9985 | 0.9935 / 0.9985 | ok / ok |
| fmt-diagnose-31 | 36.8 s, 1089 fr | 14.5 | 13.5 | 7% | 9 / 8 | 775 / 797 | 84 / 0 | 2 / 2 | 0.626 | 0.080 / 0.095 | 0.9917 / 0.9988 | 0.9947 / 0.9988 | ok / ok |
| fmt-diagnose-32 | 37.4 s, 1106 fr | 11.2 | 10.7 | 5% | 11 / 9 | 580 / 627 | 79 / 0 | 2 / 2 | 0.426 | 0.092 / 0.113 | 0.9947 / 0.9988 | 0.9947 / 0.9992 | ok / ok |

Old/new minutes are end to end (voice to video check); publishing isn't included because nothing was published.
"Control" is the old pipeline against itself: today's re-render against the sample it published (same render code).

**SSIM.** The new videos match the old ones as closely as the old pipeline matches itself. EEVEE isn't bit-exact from
run to run (only 9 of 120 frames were identical between two identical runs, though SSIM before encoding was 1.000000),
and x264 turns those tiny differences into block-level ones. So per-frame SSIM >= 0.99 isn't met even by old vs old on
fmt-types-81 (min 0.9834, 80 frames below; a second old re-render vs the first: min 0.9834). New vs old: min 0.9834-0.9947,
mean 0.9961-0.9988, within the control band on every job. Duration and decoded audio were identical on all 10.

**Checks.** `studio.check_video` (length, sound, blank frames, caption, hashtags) passed on all 20 renders. The
fact-check and whisper reports don't change (they depend only on the bank item).

**fmt-diagnose-29 (new) is contaminated:** another chat's Remotion, headless Chrome and ffmpeg ran for 45% of it
(they don't take the studio lock), and its Blender save time doubled. Without it, Diagnose saves 5-9%.

## Resources (the Mac stays usable)

| Job | Peak RAM GB (old / new) | Min free RAM GB (old / new) | Swap GB start-end (old / new) | Peak CPU % (old / new) | GPU busy % (old / new) | Thermal | Foreign load share (old / new) |
|---|---|---|---|---|---|---|---|
| fmt-types-73 | 0.95 / 1.34 | 5.3 / 4.3 | 7.38-7.68 / 7.30-7.38 | 496 / 596 | 88 / 93 | no warning, CPU limit 100% | 1% / 0% |
| fmt-types-76 | 0.88 / 1.54 | 5.8 / 5.3 | 7.71-7.76 / 7.68-7.71 | 500 / 498 | 83 / 90 | no warning, CPU limit 100% | 1% / 1% |
| fmt-types-79 | 0.93 / 1.58 | 7.2 / 7.5 | 8.35-8.42 / 8.34-8.35 | 500 / 526 | 83 / 90 | no warning, CPU limit 100% | 5% / 1% |
| fmt-types-80 | 0.96 / 1.59 | 8.3 / 7.8 | 8.57-9.30 / 8.49-8.57 | 498 / 500 | 87 / 92 | no warning, CPU limit 100% | 1% / 1% |
| fmt-types-81 | 1.01 / 1.73 | 8.2 / 8.2 | 9.50-9.65 / 9.39-9.50 | 693 / 637 | 86 / 93 | no warning, CPU limit 100% | 1% / 1% |
| fmt-diagnose-28 | 0.80 / 1.22 | 5.5 / 6.0 | 7.68-7.68 / 7.68-7.68 | 511 / 498 | 84 / 91 | no warning, CPU limit 100% | 2% / 2% |
| fmt-diagnose-29 | 0.93 / 1.03 | 7.9 / 4.2 | 8.32-8.33 / 7.79-8.32 | 500 / 498 | 85 / 88 | no warning, CPU limit 100% | 6% / 45% |
| fmt-diagnose-30 | 0.94 / 1.26 | 7.9 / 7.4 | 8.44-8.49 / 8.42-8.44 | 497 / 495 | 82 / 89 | no warning, CPU limit 100% | 0% / 2% |
| fmt-diagnose-31 | 0.94 / 1.49 | 8.6 / 8.4 | 9.33-9.39 / 9.30-9.33 | 499 / 497 | 84 / 92 | no warning, CPU limit 100% | 1% / 0% |
| fmt-diagnose-32 | 0.94 / 1.47 | 8.2 / 8.9 | 9.71-10.21 / 9.65-9.71 | 498 / 491 | 78 / 87 | no warning, CPU limit 100% | 5% / 61% |

At most 6.9 cores busy (Kokoro's voice burst); Blender uses 8 threads but about 0.4 cores. Peak RAM of the render rises
from about 0.95 to 1.6 GB, because the 2D pass now runs beside Blender. Free RAM (free + inactive) stayed at 4.2 GB or more: 4.3 GB on the clean fmt-types-73 run and 4.2 on the contaminated one, against 5.3 GB for old.
That is just above the 4 GB floor, so the extra ~0.6 GB is worth watching on long Types. Swap didn't grow in any clean new run; it grew 0.3-0.7 GB in three old runs and in the contaminated one,
with other apps active. `pmset -g therm` recorded no thermal or performance warning and CPU_Speed_Limit stayed 100
(the Air reports little without sudo). The render-speed drift inside long renders is the same in old and new.

## The switch

- Off (default): `types.build` / `diagnose.build` run exactly as before. Tests check the Blender command line and spec
  are the ones main built, and that nothing is swapped. A full fmt-types-81 render from the new code with the switch off
  matched the old baseline like the control (SSIM min 0.9835 / mean 0.9961, same duration and audio, check ok).
- On: the same Blender command runs in the background, and the 2D pass reads each frame once Blender has written the
  next one (or exited). Blender's failures still fail the job.
- Turn on: `"fast_render": true` under `"studio"` in config.json on main. Turn off: set it to false, or revert that commit.
  The queue passes its runner's value to every job (`STUDIO_FAST_RENDER`).

## If more speed is wanted, the levers left change the picture

Fewer EEVEE samples (16 failed the 0.99 bar on the 3D layer), a smaller render upscaled, or a faster GPU.
Those are quality or hardware decisions for Yashas, not something this flag should do.

Raw data: `~/anatomy-bench/` on the Mac (profiles/, cmp/, summary.json, the 22 mp4s).
