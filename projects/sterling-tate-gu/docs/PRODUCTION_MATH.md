# Production math and timing — Chapters 51–55

The script counts below are Unicode character counts from the canonical narration/script files (including spaces and paragraph breaks) and whitespace-delimited word counts. Timing is from the recorded chapter durations in the final build configuration and QA, not from a generic speech-rate guess.

| Chapter | Canonical script file | Characters | Words | Beats / selected stills | Source narration duration | Final start | Approx. final chapter length at 1.15× |
|---:|---|---:|---:|---:|---:|---:|---:|
| 51 | `ch051/rebuild_54style/Chapter_51_Hindi_Rebuild_Script.txt` | 5,181 | 1,113 | 37 | 389.64 s | 00:00.000 | 05:38.817 |
| 52 | `ch052/rebuild_54style/Chapter_52_Hindi_Rebuild_Script.txt` | 4,132 | 887 | 30 | 300.44 s | 05:38.817 | 04:21.252 |
| 53 | `ch053/rebuild_54style/Chapter_53_Hindi_Rebuild_Script.txt` | 5,820 | 1,167 | 45 | 447.72 s | 10:00.070 | 06:29.322 |
| 54 | `ch054/Chapter_54_Narration_Hindi.txt` | 3,523 | 696 | 22 | 267.24 s | 16:29.391 | 03:52.383 |
| 55 | `ch055/Chapter_55_Narration_Hindi.txt` | 3,935 | 821 | 26 | 301.44 s | 20:21.774 | 04:22.122 |
| **Total** | — | **22,591** | **4,684** | **160** | **1,706.48 s (28:26.48)** | — | **about 24:43.90** |

Final chapter markers, rounded for YouTube:
```
00:00 Chapter 51
05:39 Chapter 52
10:00 Chapter 53
16:29 Chapter 54
20:22 Chapter 55
```

## Useful estimation rule (planning only)
Across this specific five-chapter sample:
- source-speed average: 22,591 characters / 1,706.48 s ≈ **13.24 Unicode characters per second**;
- after 1.15× speed-up: ≈ **15.22 characters per final-output second**;
- 1,000 similar-script characters correspond very roughly to **75.5 s before speed-up** or **65.7 s final**.

This is only a rough planning baseline: punctuation, dialogue, pauses, pronunciation and voice selection change runtime. Always prefer measured TTS audio/beat durations. A character count alone does not determine exact video length.

## Image-beat timing
- Total selected beats/stills: **160** (37 + 30 + 45 + 22 + 26).
- Average source hold: about 10.67 s; average final hold after 1.15×: about 9.28 s.
- Holds are variable and matched to the actual narration beat. Do not replace this with a fixed 4-second rule.
- Exact per-beat text, image/audio paths, starts, ends and timing basis are in the chapter JSONs under `source_archive/sterling_part2/ch05*/`.

## Final master QA snapshot
- 1920×1080, 25 fps, H.264 High, AAC stereo 48 kHz.
- 37,097 frames; video duration 1,483.88 s; audio/container duration 1,483.92 s; A/V delta 0.04 s.
- Full decode PASS; sampled chapter joins/endpoints and motion check PASS.
- Full human listen-through: not performed.
