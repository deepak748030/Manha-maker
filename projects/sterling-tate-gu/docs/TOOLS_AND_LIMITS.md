# Arena tools, connector usage, resource limits and QA

Tool availability varies by Arena session. This file records the project workflow and the user-provided operating budgets; it is not a guarantee that every tool/model/connector will exist in a later session.

## Project isolation
- This is project `sterling-tate-gu`, nested at `projects/sterling-tate-gu/`. Confirm `PROJECT.yaml` and this folder before handling any assets.
- A different manhua must use a separate `projects/<slug>/` with its own character Bible, prompts, generated images/audio, chapter data, feedback, history, manifests and Drive links. Never reuse or merge this project's story data into another manhua.
- The root `AGENTS.md` and `tools/` apply across the repository; this file and local `tools/` are Sterling/Tate/Gu-specific.

## User-provided resource limits and batch behavior
- Maximum **10 image outputs and 10 audio clips per turn**, subject to any lower current Arena/platform limit.
- Working environment budget: **2 GB RAM** and **20 GB total workspace storage**. Avoid duplicate large files, process bounded batches, and use manifests plus verified external storage for bulky source media.
- After hitting a per-turn cap, after any failed/ambiguous image or audio generation, or before advancing with incomplete results, stop and ask the user whether to retry failed items or continue. Retry only failed items after approval. Do not regenerate successful results, silently skip failures, or start the next batch until the current one is complete or the user explicitly approves another plan.

## Google Drive
- In a new session, discover connector tools first (for example, list the `google_drive` tools). Use only tool names/schema returned there.
- Use IDs from `manifests/drive_manifest.json` or a fresh Drive result; never invent IDs.
- `list_files`/`search_files` locate folders/files; `read_file_text` reads text; `download_file` retrieves regular binary files; `create_file` creates folders; `upload_file` uploads one file; `update_file_content` replaces text-file content; `get_file` verifies metadata.
- Normal `upload_file` is limited to 100 MB. For a larger video, use `initiate_resumable_upload`, stream 256 KiB chunks except the last, and check `X-Goog-Upload-Status` (`active`/`final`). Never store a signed session URI in the repo.
- Verify the target folder listing after uploads. Keep the 45–50 master/metadata separate from 51–55.

## Image generation and continuity
- Use one standalone image per `generate_image` call. For an image deliverable, offer options unless the user has said not to; after a user selection, continue without another approval pause.
- If the user skips all options, no selected file exists. Do not claim the output path was saved.
- Use only this project's character anchors and explicit negative constraints. Do not ask for a collage/contact sheet as one generated image.
- Track per scene: stable character ID/face, clothing, seat/position, props, camera angle, screen direction, vehicle driver side/road side and scene geography. If the story does not narrate a change, do not invent one. Define left/right relative to the character, vehicle or camera.
- Keep exact identity and story-appropriate wardrobe. A returning character's face must not drift; clothes stay the same unless the story says otherwise. Preserve who sits where and which side a character/driver occupies from shot to shot.
- For exact title text (PART range, HINDI), deterministic Pillow/vector typography is safer than relying on generated letters.

## Voice and speech generation
- `add_voice` must precede `generate_speech` for any fresh session voice. Only the user's selected candidate is approved; an automatic assignment after a skipped choice is **not** approval.
- Source production records use alias `voice-10` for earlier chapters and the final 51–55 narration. The user wants one consistent approved voice across all manhua projects where language/tool support allows. The approved profile is `approved-hindi-narrator-2026-12-10` in root `voice_profiles/approved_hindi_narrator/`; this project's reference copy is `audio/voice_profile/approved_voice_reference.wav` (17.56 seconds, 24 kHz mono). Session ID `voice-13` is not portable; re-audition against the sample in a new session and never silently switch voices.
- Screenshot check: the actual audition UI file is `Screenshot_20261210_230607.jpg` (second ~17-second sample requested instead of the selected 15-second one; resend a sample for confirmation). `Screenshot_20261210_130927.jpg` is a manhua illustration reference, not the audition UI. Some wording in the audition screenshot is obscured; do not guess it.
- The first audition was skipped and auto-assigned `voice-12`; the user did **not** choose it, so it is not approved and was not used. A later fresh audition returned `voice-13`; the user selected it and explicitly approved the 17.56-second confirmation sample. See `prompts/VOICE_SELECTION.md` for checksum and portability details.
- `generate_speech` accepts up to 1,500 characters per call and at most 10 clips per turn. Split at sentence boundaries, use the same approved voice across chunks, measure actual durations and join only with approved timing/crossfade. Actual durations beat character-rate estimates.

## Local workspace and post-render sync QA
- `read_file` opens text/images; `write_file` and `edit_file` update project docs; `bash` runs short one-shot inventory/validation/render scripts; use process tools only for long-running services.
- Preserved video scripts use `imageio_ffmpeg.get_ffmpeg_exe()` and encode with FFmpeg. Their historical `/home/user/output/sterling_part2` paths must be configured for a different workspace without changing verified render settings.
- After **every** render, run full decode and inspect stream start times, video/audio durations, frame rate/count, resolution, sample rate/channels and A/V offset/drift. Use `tools/verify_av_sync.py` with `ffprobe` when available; if unavailable, say the measurement is unverified rather than infer “perfect” sync from container duration.
- Compare sync at the start, chapter joins, representative action/dialogue moments and end; listen to those points and fix drift before delivery. Target A/V difference ≤1 video frame (25 fps = 0.04 s) or stricter if requested. Record measured offset and tolerance in the QA JSON. Human listen-through is separate from full decode.
- The existing 51–55 final master passed full decode and measured 0.04 s A/V duration delta (one 25-fps frame); a full human program listen-through was not done.

## Improvement and honesty
- When a user flags an issue, record the exact instruction, affected scene/assets, fix, verification and prevention rule in this project's feedback/corrections/history. Re-read it before the next batch.
- Share only generic workflow lessons across projects; keep manhua-specific character/story facts separate.
- A prompt is not a guarantee of identical generative output. Keep approved output assets as ground truth.
- A technical full-decode pass does not equal a full human listen-through. Do not claim verified Drive presence, approved voice or perfect sync without evidence.
- Record concise decisions and outcomes, not hidden chain-of-thought.
