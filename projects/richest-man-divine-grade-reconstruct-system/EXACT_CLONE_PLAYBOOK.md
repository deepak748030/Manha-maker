# EXACT-CLONE PLAYBOOK — Richest Man: Divine-Grade Reconstruct System

> Purpose: hand this repository to **any Arena agent session**, say "Continue", and get the
> **exact same manga** — same story beats, same image style/characters, same voiceover, same
> pacing, same quality gates, same delivery. Every number, prompt and rule lives here.
> Owner rule: the user will mostly just send "Continue". Work autonomously; do not ask
> unnecessary questions.

---

## 0. Golden operating rules (user-mandated, 2026-12-14)

1. **Git**: `commit` + `push` to the working branch = allowed. **PR / merge = FORBIDDEN** until the
   user explicitly says so ("PR banao / merge karo"). Never merge on your own.
2. **Media in Git (policy updated 2026-12-14)**: anything **except video** may be committed —
   scene PNGs, narration MP3s, character anchors, prompts, records, manifests. **NEVER commit
   `.mp4` video, the narration `.wav`, shot clips or QA frames.**
3. **Nothing is ever deleted** (files, Drive items, history). Append, never destroy.
4. **Time is never reduced** — no speed-up, no narration cuts ("time kam nahi hoga"). If a rebuild
   produces a longer runtime, that is fine.
5. **The video is never touched** for delivery — no compress, no re-encode, no byte-splitting.
6. **Report runtime in minutes** to the user every episode.
7. **Backup media to Drive after EVERY generation batch** — the sandbox prunes large media and
   `.venv` at restarts (observed repeatedly). Pattern: generate batch → zip to `/tmp` →
   `upload_file` to the manga Drive folder.
8. Never fabricate: no false "uploaded/completed/perfect" claims. Say "blocked/failed" honestly.

---

## 1. Identity

| Field | Value |
|---|---|
| Series (official) | Richest Man: Divine-Grade Reconstruct System |
| Slug | `richest-man-divine-grade-reconstruct-system` |
| Source recap | https://www.youtube.com/watch?v=HwN8_QNihns (Ch 1-70 Manhwa Recap in Hindi) |
| Source novel | https://m.webnovel.com/book/richest-man-divine-grade-reconstruct-system_23523223406340705 |
| Narration language | Hindi — first person, past tense, recap-drama style |
| MC name in narration | **श्याऊई** (shaoyi). Girl topper: **श्याओ जिहान** (jihan). Her partner: **वांग लिंगलिंग**. Friend: **ली हुई चुन**. Homeroom teacher: **शिताई मैम**. Mom: **मॉम** |
| Episode template | 13 beats ≈ 5,200–5,400 Hindi chars ≈ **6:45–6:50** runtime |

## 2. How an episode is planned (do it exactly this way)

1. **Story research**: fetch the recap transcript for the episode; write down the arc
   (setup → escalation → cliffhanger). Episodes are "Midnight Super Pill"-style self-contained days.
2. **Narration file** `chapters/XX/Chapter_XX_Hindi_Narration.txt`: 13 blocks `[BEAT N]`, each
   **340–470 chars**, vivid past-tense Hindi, dialogue in single quotes, character names as §1.
3. **Beats file** `chapters/XX/chapterXX_beats.json` — schema v1 (mirror `chapters/02/chapter02_beats.json`):
   top-level: `schema_version, manhua_id, chapter_id, part_id, language, narration_file, style_tail,
   character_core, beats[]`; per beat: `beat_id, scene_id, image_file, audio_file, characters[],
   outfit_state, props[], camera_and_geography, narration, image_prompt, sub_shots[]`;
   per sub-shot: `image_file, fx, fy, zoom0, motion, weight`.
4. **Image budget (user rule)**: whatever natural count you plan, **multiply by 1.7×** —
   ch01 planned 18 → ch02 uses **31 images**. Every sub-shot gets its own image (no gaps);
   **virtual cuts** (same image, new fx/fy/zoom0/motion) are only for pacing-gate fixes.
   Target: **37 sub-shots** (ch02 template), one image change every ~10–13 s.
5. **Timing**: after TTS, measure every mp3 (ground truth!), set `weight` so that
   `dwell = beat_duration × max(weight)` ≤ **15.00 s** (weights: 2 shots = 0.5/0.5;
   3 shots = 0.34/0.33/0.33). If a beat still exceeds, split its longest shot into two virtual
   cuts and re-balance weights. **Never use `--allow-long-dwell`.**

## 3. Image generation (exact prompts)

- **Prompt anatomy**: `[character core or subject] — [scene, action, props] , [camera/light/mood] ,
  [STYLE TAIL]`. Always end with the exact style tail.
- **Locked style tail (verbatim, every image)**:
  `modern Chinese urban webtoon manhua digital art style, clean bold lineart, vibrant cel shading, cinematic lighting, 16:9 landscape composition, no text, no letters, no logos, no watermark`
- **Locked character cores (verbatim)** — see `characters/CHARACTER_BIBLE.md` for the full registry
  (shaoyi, jihan, mom, shitai, lihuichun, lingling). Never paraphrase a core; copy it.
- **Full per-image prompts**: `chapters/02/chapter02_beats.json` (`image_prompt` per beat) and
  `prompts/CH02_IMAGE_PROMPTS.md` (all 31 verbatim). ch01: beats JSON + manifest.
- **Call pattern**: `generate_image` with `file_path=projects/<slug>/chapters/XX/scenes/chXX_sNN.png`.
  Caps: **10 images per turn, 3 per minute**. PNG ~2.5–4 MB. Batch order follows shot order.
- **EXACTNESS warning**: text-to-image is stochastic — the same prompt does NOT produce identical
  pixels. Bit-exact images come ONLY from the committed PNG files (ch02 in Git; ch01 on Drive).
  Regeneration reproduces style/composition, not pixels. Always prefer the files.

## 4. Voiceover (exact method)

- **Ground truth = the committed MP3s.** If `chapters/XX/audio/*.mp3` exist, reuse them — never
  regenerate (regeneration changes words' timings and the audio bytes).
- **Voice identity**: the approved narrator profile lives in `voice_profiles/` (repo root,
  shared across projects by design — see root AGENTS.md "Same-voice policy"). Session `voice_id`s
  (like `voice-00`) are NOT portable; a new session must call `add_voice`
  (`language='hi'`, `voice_identity={use_case:'narration'}`, audition text from `voice_profiles/`),
  then **audition-compare against the reference sample** in `voice_profiles/` before mass-generating.
  Full recipe: `prompts/VOICEOVER_PLAYBOOK.md`.
- **Synthesis**: `generate_speech(text=<exact [BEAT N] text>, voice_id=<registered>, language='hi')`
  → `projects/<slug>/chapters/XX/audio/chXX_bNN.mp3`. Cap: **10 clips per turn**, 1500 chars/call.
- The narration text IS the voiceover prompt — there is no separate "voice prompt"; the beat text
  from the narration file is spoken verbatim by the approved voice.

## 5. Build & QA (commands of record)

```bash
# every sandbox restart:
python3 -m venv .venv && .venv/bin/pip install -q -r requirements.txt

# measure TTS durations (ground truth) → re-derive weights → fix >15s shots by virtual cuts

# build (from repo root; renders 37 animated clips, muxes, writes QA):
.venv/bin/python tools/build_episode_video.py \
  --chapter projects/richest-man-divine-grade-reconstruct-system/chapters/02 \
  --output-name chapter02_hindi_v1

# QA gate (must PASS: full decode clean, A/V delta 0.00s, frames == round(audio_s*25)):
.venv/bin/python tools/verify_av_sync.py \
  projects/richest-man-divine-grade-reconstruct-system/outputs/final/chapter02_hindi_v1.mp4 \
  --fps 25 --tolerance 0.04 --joins 3 --joins-dir projects/richest-man-divine-grade-reconstruct-system/quality/joins

# if master > 100 MB -> verified delivery chunks (cuts snap to shot starts):
.venv/bin/python tools/split_episode_for_delivery.py \
  --master outputs/final/chapter02_hindi_v1.mp4 \
  --timing quality/chapter02_hindi_v1_timing.json \
  --out-prefix outputs/final/chapter02_hindi_v1_chunk \
  --narration-wav outputs/final/chapter02_hindi_v1_narration.wav \
  --max-bytes 99000000
```

Video spec: **1920×1080, 25 fps, H.264 + AAC 48 kHz stereo 192 kbps**. Frames =
`round(audio_s × 25)` with cumulative per-shot rounding (last shot absorbs).

## 6. Delivery (Drive)

- Manga folder: `1OMtdOaiRmcRbhrRVC1Dy2mbre0ehHfBv` · scene images folder: `1itom1tbxqEoVZl12-8ep_oI3E53iCrml` ·
  narration clips folder: `1HEZ1-Rvsxs4WjuHST3kM30fJpa4cur10`.
- `upload_file` per chunk (hard cap 100 MB — the platform refuses larger and says "Do not send this
  file again"). Verify every upload by `list_files` size + give the user the links.
- Single file >100 MB intact: only the resumable path (`tools/RESUMABLE_UPLOAD_RUNBOOK.md` +
  `tools/resumable_upload_chunks.py`), which needs sandbox egress to `www.googleapis.com`.
  **Probe first**: `curl -s -m 5 -o /dev/null -w '%{http_code}' https://www.googleapis.com` →
  if `000`, stop and tell the user — never compress/split, never claim an incomplete upload.
- After every generation batch: zip the batch to `/tmp` and upload as `chapterXX_media_backup_*.zip`
  (prune insurance).

## 7. Troubleshooting — if something goes wrong, fix it like this

| # | Symptom | Cause | Fix |
|---|---|---|---|
| 1 | build exits 1 "sub-shot image missing: chXX_sNN.png" | an image was never generated | generate ALL assets before building — the tool validates everything upfront |
| 2 | build exits 1 "max shot dwell 15.2s exceeds --max-dwell 15.00" | TTS ran longer than planned | measure all mp3s; split the over-long shot into 2 virtual cuts (same image, different fx/fy/zoom0/motion); rebalance weights. NEVER `--allow-long-dwell` |
| 3 | durations differ from committed timing JSON | TTS is stochastic run-to-run | always re-measure mp3s; the measured mp3s are the only ground truth |
| 4 | build log empty while running | python stdout block-buffered under start_process | poll `get_process_output wait_for=exit`; do not wait on log patterns |
| 5 | media/.venv vanished after a turn | sandbox prune at restart | recreate venv every turn; media: restore from Drive backups or regenerate with identical prompts (pixels will differ!); keep manifests for verification |
| 6 | A/V delta 0.12s after hand-splitting | split cut mid-GOP | use `tools/split_episode_for_delivery.py` (segment-exact rebuild at shot starts) |
| 7 | QA duration looks wrong/mid-stream | parser read the first `out_time_us` | read the LAST `out_time_us` of the progress dump |
| 8 | frame count off by one | `-loop 1 -t hold` renders N-1 frames | `-t hold+0.5` plus `-frames:v N` (the build tool already does this) |
| 9 | zoompan renders extremely slowly | zoompan filter cost | use animated scale+crop (tool's method) |
| 10 | upload_file refuses the master | >100 MB hard cap | verified chunks at shot starts, or resumable runbook (see §6) |
| 11 | chunk PUT fails with SSLZeroReturnError / curl `000` | sandbox egress blocks Google | stop; deliver chunks; give the user the paste-ready resumable prompt for an open-egress session |
| 12 | `pip` PEP 668 externally-managed | system python | always use `.venv` |
| 13 | nested same-quote f-strings SyntaxError | python 3.11 quirk | avoid nested same-quote f-strings |
| 14 | voice sounds different after regeneration | session voice_id is not portable | reuse committed MP3s; otherwise re-audition against `voice_profiles/` reference and ask before substituting |
| 15 | git `merge --ff-only` fails on untracked shadowing | untracked files overlap the merge | verify content by sha256, then `git reset --hard` ONLY with user authorization |

## 8. Constants (every number that matters)

- Dwell gate **15.00 s** (max image hold); visible motion every shot: push_in zoom0→zoom0×1.06, pull_out reversed (~6%).
- Weights: 2-shot beat 0.5/0.5 · 3-shot beat 0.34/0.33/0.33 · dwell = beat_seconds × weight.
- Generation caps: **10 images/turn, 3 images/min, 10 audio clips/turn**, 1500 chars per TTS call.
- Chapter spec (ch02 is the template): **13 beats · 31 images (1.7× of 18) · 37 sub-shots · ~5,300 chars ≈ 6:45–6:50**.
- Video 1920×1080@25fps H.264+AAC 48kHz stereo 192k · frames = round(audio_s×25).
- Upload: connector cap 100 MB/file · resumable chunk 256 KiB (final may be smaller) · complete ONLY on `X-Goog-Upload-Status: final` · session URI valid 7 days · never print session URLs.
- Delivery chunks ≤99,000,000 bytes, cuts snap to shot starts, each verified (decode + A/V delta + duration).

## 9. Current state & history pointers

- **ch01** (complete): v2 master 116,797,820 B sha256 `bd4d67a2…e8270d1`, runtime **6:48.84**, QA PASS
  (A/V 0.00 s, 10,221 frames). Deliverables on Drive (chunks `r2_chunk1of2/2of2`, media backup zip,
  18 PNGs + 13 MP3s individual). Media pruned locally — checksums in
  `manifests/chapter01_asset_manifest.json` + `manifests/chapter01_rebuild_manifest.json` + `quality/*`.
- **ch02** (COMPLETE — Episode 2 "Midnight Super Pill"): master `outputs/final/chapter02_hindi_v1.mp4`
  100,795,991 B sha256 `3313d9aa…deae8aa`, runtime **410.56 s = 6:50.5** (>= ch01 ✓), 37 shots,
  max dwell 14.40 s, QA PASS (A/V 0.016 s, 10,264 frames). Tail-hold note: 2.0 s silence appended to
  b13 (original archived `ch02_b13_speech_only.mp3`), b13 weights 0.28/0.28/0.44 — NO speed change.
  Delivery chunks on Drive: `chapter02_hindi_v1_chunk1of2.mp4` (`1Di0LmLhAsGG4F9tRNUbPybMojAySCTNG`,
  50,454,366 B, 205.68 s) + `chapter02_hindi_v1_chunk2of2.mp4` (`1c3PEF-9xrdxBAt1TX1-6dZbU847eXaGa`,
  50,345,403 B, 204.88 s) — rejoin: concat demuxer `-c copy`. Media backup zips on Drive incl.
  `chapter02_media_backup_final_2026-12-16.zip` (45 files). Checksums: `manifests/chapter02_asset_manifest.json`.
- History: `history/DECISION_LOG.md`, `history/SESSION_HISTORY.md`. Build math: `PRODUCTION_MATH.md`.
