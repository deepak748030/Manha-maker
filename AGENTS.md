**New chat:** Follow [START.md](START.md) for session keys, questions, compact tables and provenance. [Only startup prompt](PROMPTS.md).
# Single series only: God Liya Hua Nakli Waaris: Mujhe Bas Yahan Se Bhaagna Hai!
**Every session:** Read [request/reply history](SESSION_LOG.md) and [count-driven planning](PLANNING.md). Append each public request and reply as described there. Latest explicit user correction wins.

**[Mandatory Arena start, Drive links and reference checks](ARENA.md)** — restore and visually compare ten verified finals before scene generation. Follow its scoped production retake and delivery rules.

Every new chapter N automatically requires four matching files before rendering: `chapterN_beats.json`, `Chapter_N_Hindi_Narration.txt`, `Chapter_N_BeatSync_Summary.md`, `chapterN_preproduction_status.json`. Substitute N throughout. On Drive delivery verify all four in the sibling Chapter N folder; never duplicate.
Read projects/adopted-fake-young-master/STORY.md and the recurring-cast policy in PRODUCTION_PROMPT.md every session. Use Hinglish titles and Romanized names only; no Chinese script in repository text. Only character references may enter Git as images.
**Mandatory every session:** Before chapter or image work read `projects/adopted-fake-young-master/PRODUCTION_PROMPT.md` in full. Apply it as the user workflow, including the reference gate and batch stop. Reading these instructions is NOT a request to generate anything.
Before work check git status --short and inspect relevant folders. From projects/adopted-fake-young-master read PROJECT.yaml, AGENTS.md, characters/cast.json, characters/STYLE.md and relevant chapter summary, beats and review. Check the actual latest anchors and adjacent final frames, not just descriptions. Run python tools/check_series.py from repo root. Never silently substitute a visual identity. Only this series belongs here.

## Generation/resource limits
- User-provided operating cap: no more than **10 image outputs and 10 audio clips per turn**. Never exceed the lower of this user cap and the platform's current cap.
- User-provided environment budget: **2 GB RAM and 20 GB total storage**. Keep a per-project storage budget, avoid duplicating large media, and prefer manifests/checksums plus verified external storage for large assets.
- Work in bounded batches. At a generation cap, on a failed generation, or when a result is missing/ambiguous, stop and ask a clear question before retrying or proceeding to the next batch. Rendered visual rejects have standing retake approval under ARENA.md; tool failures still require confirmation. Do not regenerate successful outputs or silently skip an unresolved failure.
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
