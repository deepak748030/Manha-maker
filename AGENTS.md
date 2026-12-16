# Global agent rules for the multi-manhua repository

## Isolation is mandatory
- Every new manhua gets its own unique `projects/<slug>/` directory. Use the verified official manhua title, or the official source-novel title when that is the canonical name the user wants, as `series_name`; preserve official wording and record the source URL. Do not invent a protagonist-based or recap/marketing title. Derive a stable ASCII slug from the official title and ask if title/adaptation/transliteration is ambiguous. Existing project names are not retroactively renamed without authorization.
- Never copy, rename, reuse or reference another project's raw characters, images, narration, prompt history, audio, chapter data, or feedback as if it belonged to this project. Only reuse generic process templates unless the user explicitly authorizes shared assets.
- Keep each project's `PROJECT.yaml`, `AGENTS.md`, character Bible/anchors, chapter scripts, prompts, generated media, corrections, feedback, QA, history, manifests and Drive links inside that project's folder.
- Before work, read the target project's `PROJECT.yaml` and `AGENTS.md`; do not infer a project from a filename alone. Use project-local output paths and project IDs in reports/manifests.
- Do not place project-specific files at repository root. Use `tools/create_manhua_project.py` for new series and `tools/validate_multi_manhua_repo.py` to check the boundary.

## Generation/resource limits
- User-provided operating cap: no more than **10 image outputs and 10 audio clips per turn**. Never exceed the lower of this user cap and the platform's current cap.
- User-provided environment budget: **2 GB RAM and 20 GB total storage**. Keep a per-project storage budget, avoid duplicating large media, and prefer manifests/checksums plus verified external storage for large assets.
- Work in bounded batches. At a generation cap, on a failed generation, or when a result is missing/ambiguous, stop and ask a clear question before retrying or proceeding to the next batch. Regenerate only failed items after user approval. Do not regenerate successful outputs or silently skip an unresolved failure.
- If an image/audio tool fails, record the failed item and retry count; do not count an absent result as completed. Only start the next batch after the current batch is complete or the user explicitly approves a different plan.

## Same-voice policy
- Maintain one user-approved voice profile across all chapters and, where the voice/language model supports it, across all manhua projects. Do not silently switch voices between clips or projects.
- Session-specific `voice_id` values are not portable. Store the approved global profile in `voice_profiles/`; a project may keep an identical checksum-verified sample/description in its `audio/voice_profile/` for standalone handoff. This user-approved narrator reference is the only deliberate cross-project shared asset; all story-specific data stays isolated. Re-audition against it and ask before substituting in a new session. A skipped/auto-assigned voice is **not** user approval.
- If the user wants a different language/accent or the exact same voice is unavailable, explain the limitation and ask before substituting.

## Character, clothing and spatial continuity
- For each project, make a character registry and visual anchors before producing scenes. Reuse the same approved face/identity traits for a returning character; do not let face, age, skin tone, hair, body type or identifying features drift.
- Match clothing to the source story. Do not invent wardrobe changes. If consecutive scenes do not narrate a change, keep the outfit consistent; record explicit story-driven outfit changes in the continuity state.
- Track scene geography: each character's position, seat, orientation, nearby props and screen direction. Do not move someone from a front seat to a rear seat, or swap left/right, without a story event or user approval.
- For driving, explicitly state which side the steering wheel/driver seat is on, which side of the road the vehicle uses, and whether “left/right” is relative to the vehicle or camera. Keep that configuration consistent across shots unless the source requires a change.
- Before image generation, compare the prompt with the character Bible, previous-scene state, current outfit and the source passage. After generation, inspect the image against those facts.

## Rendering and synchronization QA
- After every video render, run a full decode and verify video/audio stream start times, durations, frame rate/count, resolution, sample rate/channels, and audio/video offset/drift. Inspect chapter joins and a representative sample, then listen to the beginning, joins and ending.
- Target measured A/V offset within one video frame (e.g. 0.04 s at 25 fps) or stricter if the user specifies it. A one-frame duration delta can be an acceptable technical tolerance, but do not call sync “perfect” unless measured evidence and review support the claim.
- If sync or decode checks fail, stop delivery, diagnose, fix and rerun the checks. Record the measurement and tolerance in the project QA report. If `ffprobe` or another required tool is unavailable, say so and do not claim unverified precision.
- Read stream durations from the **last** `out_time_us` of an ffmpeg `-progress` dump (the first value is mid-stream and corrupts QA numbers). Use `tools/verify_av_sync.py` as the standard gate.

## Episode pacing and delivery standards
- Never hold one static image for 24–34 s. Split each narration beat into 2–4 sub-shots — a distinct generated angle, or a virtual cut (same image, different crop focus and Ken Burns direction) — so no single image dwells longer than ~15 s, and give every shot visible motion (~6% zoom push/pull). `tools/build_episode_video.py` enforces `--max-dwell`.
- Measured TTS segment durations are the only timing ground truth; record them in `quality/<name>_timing.json` together with per-shot frame counts and start/end times. Do not reduce narration time (no speed-up, no cuts) unless the user explicitly asks.
- Pin video to audio: total frames = round(audio_seconds × fps) with cumulative per-shot rounding; give each clip +0.5 s input-time margin before `-frames:v`. A one-frame input shortfall is enough to break A/V sync.
- Commit only character anchor/reference images to Git. Generated scene images, audio, rendered video and QA frames stay out of the repository; keep size + SHA-256 manifests in the project so any external copy can be verified (user policy, 2026-12-13).
- Deliver masters over the upload cap as verified playable chunks cut at shot starts (`tools/split_episode_for_delivery.py`), never as byte-split files. Verify every chunk (full decode, A/V delta, duration) before handoff.
- When the user requires ONE single file on Drive (no compress/re-encode/split) for a master over 100 MB, use the resumable-upload runbook: `tools/RESUMABLE_UPLOAD_RUNBOOK.md` + `tools/resumable_upload_chunks.py`. Hard prerequisite: sandbox egress to `www.googleapis.com` (probe first). If the method is not usable in the current environment, stop and say so — never silently fall back to compress/split and never claim an upload that did not finish (`X-Goog-Upload-Status: final` plus a Drive-side size check are both required).

## Feedback and history
- Keep project-specific feedback in that project's `feedback/` and `corrections/`; do not merge another manhua's character/story feedback into it.
- After each user correction or QA failure, record the observed issue, precise correction, evidence, affected scene/assets and prevention rule. Update the project continuity state before generating the next batch.
- Promote only genuinely generic workflow lessons to repository-level templates. Preserve history; append corrections rather than overwriting prior decisions.
- Do not fabricate missing history, perfect sync, approvals, Drive presence or identical generative results.

## Data safety
- Preserve source assets. Before removing only authorized temporary duplicates, verify their archived copies by size and SHA-256 and record the exact deletion scope.
- No ZIP, overwrite, upload/publish or destructive cleanup unless the user has authorized it. Never commit tokens, OAuth credentials, session URLs or private screenshot archives.

## User policy update — 2026-12-14 (supersedes the 2026-12-13 media line above; history preserved)
- Media in Git: the user granted that **anything except video may be committed** ("character images bhi
  repo mai daal skte ho ya kuch bhi daal skte ho video nhi daalna"). Scene PNGs and narration MP3s MAY
  be committed for exact-clone reproducibility; **never commit `.mp4` video, narration `.wav`, shot
  clips or QA frames**. When unsure, keep media local and ask first.
- Git workflow: `commit` + `push` to the working branch is allowed. **Never open a PR or merge into
  main without the user's explicit instruction.**
- Continue-mode operation: the user may send only "Continue"; work autonomously through the project's
  documented pipeline, one bounded batch at a time, with Drive backups after every media batch.
- Exact-clone playbook (any Arena session must read before producing episodes of the flagship series):
  `projects/richest-man-divine-grade-reconstruct-system/EXACT_CLONE_PLAYBOOK.md`.
