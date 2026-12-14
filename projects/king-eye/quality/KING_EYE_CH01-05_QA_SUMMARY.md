# King Eye — Hindi Video Series · Chapters 1–5 QA summary (2026-12-14)

Source: 《神眼》 "King Eye" by Fast Food Restaurant. Hindi narration, voice-00.
Build: 1920x1080, 25 fps, H.264 CRF 19, AAC 192k 48 kHz stereo. Narration 1.0x, frames = round(audio_s x 25).

| Ch | Novel ch | Beats | Images | Shots | Audio (s) | Min | Frames | A/V delta | Full decode | Size |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 1–3 | 110 | 84 | 134 | 728.68 | 12.14 | 18217/18217 | 0.0 s | none | 184.4 MB |
| 2 | 4–6 | 70 | 60 | 97 | 473.84 | 7.90 | 11846/11846 | 0.0 s | none | 118.9 MB |
| 3 | 7–9 | 70 | 67 | 89 | 452.64 | 7.54 | 11316/11316 | 0.0 s | none | 116.9 MB |
| 4 | 10–12 | 70 | 60 | 91 | 429.76 | 7.16 | 10744/10744 | 0.0 s | none | 107.6 MB |
| 5 | 13–15 | 70 | 62 | 125 | 460.72 | 7.68 | 11518/11518 | 0.0 s | none | 117.0 MB |
| **Total** | **1–15** | **390** | **333** | **536** | **2545.64** | **42.43** | exact | **all 0.0** | **all clean** | **644.8 MB** |

All five videos pass `tools/build_episode_video.py` QA: `av_sync_pass: true`, A/V duration delta 0.0000 s, frame count == expected, full decode with zero errors.

Status vs 60-minute floor: 42.43 min built. Remaining 17.57 min → chapters 6–8 (novel 16–24) at ~7.5 min each would reach ~65 min.

Drive upload status: BLOCKED from the build sandbox — each MP4 is >100 MB (connector upload cap) and the sandbox cannot reach www.googleapis.com for resumable chunk streaming (egress probe returned 000). Google Docs connector is OFF, so the Drive-side summary document could not be created there either.
