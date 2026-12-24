# PRODUCTION_RULES.md — standing rules (Elite Manhwa Studio Master V2.0 + user directives)

Source of truth for how this manga is produced. The master system prompt is
`MASTER_SYSTEM_PROMPT.md` (verbatim user-supplied doc, adopted 2026-12-16).

## 1. Non-negotiable user directives (highest priority)
1. **Nothing is ever deleted** ("kuch bhi delete wagehra nhi hona chahiye"). Old assets stay;
   rejected images go to `07_REJECTED_IMAGES/`, never trash.
2. **Colors / art direction stay exactly as approved** (user 2026-12-16: "color waghra aise hi
   rehne chahhiye"). The locked style tail + colour palette of the existing approved images must be
   reproduced in every new image. Never restyle, never shift palette.
3. **Video files NEVER go into Git.** Anything else MAY be committed (scene PNGs, narration MP3s,
   prompts, records) — and MUST be committed+ pushed every turn as workspace-reset insurance
   (3 base-clone resets happened 2026-12-16; uncommitted work dies at turn boundaries).
4. **Git:** commit + push to working branch `arena/33c0fd1d-manha-maker` every turn. PR/merge ONLY on
   explicit user instruction.
5. **Runtime:** always report in MINUTES. Never shorter than the previously approved episode
   (ch01 floor = 6:48.84). Never reduce time, never change speed. Extend tail hold (silence pad,
   original archived) only if an episode comes out short.
6. **No single image dwells > 15 s** in the video. Split with virtual cuts (distinct crop + Ken Burns
   direction). `--allow-long-dwell` is BANNED.
7. **Drive delivery:** folder named after the manga; upload in chunks (≤ 99,000,000 B per chunk,
   shot-boundary cuts). NEVER compress/re-encode/split-to-shrink a video. Files > 100 MB can never use
   `upload_file`; resumable upload needs open egress to www.googleapis.com (blocked in Arena sandbox —
   see tools/RESUMABLE_UPLOAD_RUNBOOK.md); if unusable, say so honestly — never claim an incomplete
   upload.
8. **Autonomous work:** user sends "Continue" — keep building precisely, no routine questions.
9. **Every character must look their role** (user: "student hai ya teacher?" / "teacher ki tarah
   lagna chahhiye"). See CHARACTER_CONSISTENCY_RULES.md.

## 2. Pipeline per chapter (production unit = individual chapter)
Story analysis → character verification/registry → storyboard → image prompts (Gate A) →
10-image batches (generate → inspect → approve/reject → regenerate rejected only → upload → manifest →
commit → push) → Hindi narration (voice profile `approved-hindi-narrator-2026-12-10`, session voice
`voice-00`) in 10-clip batches → measure real mp3 durations → patch dwells via virtual cuts →
build (1920×1080 25 fps, crf 19, tolerance 0.04, max-dwell 15.0) → Gate C QA (`verify_av_sync.py`) →
Drive chunks (≤ 99,000,000 B) → manifest + DECISION_LOG + playbook + dashboard → commit + push.

## 3. Tool/environment facts (verified)
- Image cap: ≤ 10 `generate_image` calls per turn (cap counts retakes too).
- Speech cap: ≤ 10 `generate_speech` clips per turn. Register voice first via `add_voice` if a session
  has none; the approved reference is `voice_profiles/approved_hindi_narrator/`.
- Build: `.venv` dies on resets → `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`;
  verify `ffmpeg -version`. Build intermediates land in `chapters/<nn>/scenes/shot_*.mp4`.
- `fetch_page` on the source recap video is flaky — story facts already captured in repo.
- GitHub egress can be intermittently down (TLS/000) — commits stay safe locally, push next turn.
- Never trust a status file blindly — verify the actual asset (doc §4).

## 4. Art direction (locked — "colors aise hi")
Locked style tail, VERBATIM, on EVERY image prompt:
"modern Chinese urban webtoon manhua digital art style, clean bold lineart, vibrant cel shading,
cinematic lighting, 16:9 landscape composition, no text, no letters, no logos, no watermark"

## 5. Question format (user directive 2026-12-24 — overrides doc §22 wording)
When asking the user anything (including the doc §22 "What should I do next?" session-end question), ALWAYS use the Arena `ask_user` tool with predefined options (e.g. "Yes — Continue the next recommended production task (recommended)" / "No — Stop production"). NEVER end a turn with plain-text "1. Yes 2. No" options. The user mainly selects 1 (Continue) — after their selection, immediately continue production in the same turn flow. Ask only at genuine checkpoints/session-ends; keep building autonomously otherwise.
