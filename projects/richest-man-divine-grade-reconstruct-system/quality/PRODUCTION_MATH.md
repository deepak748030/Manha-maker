# Production math and timing — Chapter 01 (part-1)

Counts are Unicode characters (with spaces), whitespace words, and **measured** TTS segment durations (ground truth). Build speed 1.0× — narration time is not reduced. Final master: `outputs/final/chapter01_hindi_v1.mp4`.

| Beat | Characters (with spaces) | Words | Source narration | Sub-shots | Max shot dwell |
|---:|---:|---:|---:|---:|---:|
| b01 | 458 | 96 | 24.44 s | 3 | 8.56 s |
| b02 | 271 | 55 | 13.96 s | 2 | 7.68 s |
| b03 | 394 | 74 | 19.08 s | 2 | 9.54 s |
| b04 | 468 | 92 | 24.32 s | 2 | 12.16 s |
| b05 | 625 | 128 | 32.16 s | 3 | 11.58 s |
| b06 | 399 | 82 | 20.08 s | 2 | 12.05 s |
| b07 | 500 | 93 | 24.72 s | 2 | 13.60 s |
| b08 | 560 | 112 | 34.20 s | 3 | 13.00 s |
| b09 | 568 | 118 | 35.84 s | 3 | 12.19 s |
| b10 | 573 | 117 | 37.68 s | 3 | 14.32 s |
| b11 | 605 | 112 | 44.92 s | 4 | 11.68 s |
| b12 | 530 | 104 | 36.60 s | 3 | 13.18 s |
| b13 | 605 | 114 | 48.80 s | 4 | 13.17 s |
| **Total** | **5,389** | **1,142** | **396.76 s (6:36.76)** | **36** | **14.32 s** |

Per-beat character counts are the narration strings as measured by the build (per-beat values in `quality/chapter01_timing.json`; this table's per-beat characters/words are rounded references from that file).

## Useful rates (this episode, measured)

- source-speed average: 5,389 chars / 396.76 s ≈ **13.58 Unicode chars/second** (sterling prior was 13.24 — close).
- runtime estimate rule check: 1,000 chars ≈ 73.6 s here.
- **Final video runtime: 6:36.76 (≈ 6 minutes 37 seconds)** at 1.0× (no speed-up applied).

## Image-beat timing (post user-feedback revision)

- Total sub-shots: **36** (13 beats × 2–4 cuts). Earlier single-image-per-beat build held one image up to 32 s; the revision caps dwell at **14.32 s**, average ≈ 11.0 s.
- Sub-shot mix: 11 distinct generated scene/angle images + virtual cuts (distinct crop focus + Ken Burns direction per shot, ~6% zoom).
- Holds are variable and matched to the measured narration segments. Exact per-shot text, image paths, focus/motion, starts/ends are in `quality/chapter01_timing.json`.

## Final master QA snapshot

- 1920×1080, 25 fps, H.264 High, AAC stereo 48 kHz 192 kb/s; 9,919 frames.
- Video duration 396.76 s; audio duration 396.76 s; **A/V duration delta 0.00 s** (target ≤ 0.04 s = one frame at 25 fps).
- Full decode PASS (no errors). Two short clips (shots 11, 31) were diagnosed and re-rendered before the final mux.
- Human listen-through: not performed by the agent; beginning/joins/end frames extracted for visual check.
