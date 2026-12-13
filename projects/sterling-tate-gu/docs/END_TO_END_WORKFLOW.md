# End-to-end production workflow

This is the repeatable production sequence distilled from the chapter scripts, beat plans, assemblers, QA files and user corrections. The original files are preserved under `source_archive/sterling_part2/`. Run it only within this project namespace (`projects/sterling-tate-gu/`); for another manhua, scaffold a different `projects/<slug>/` and never mix its media, characters, prompts or feedback with this one. Repository-wide batch/resource/continuity rules are in `../../../AGENTS.md`.

## 0. Intake and source lock
- Confirm the target project slug from `PROJECT.yaml` before opening assets. Identify exact chapter range, source/translation status, target language, requested output format, upload target and whether a new master may be uploaded. Never infer the manhua from a reused character or filename.
- Read current `AGENTS.md`, character bible, feedback register, latest visual QC prompt and chapter-specific source files.
- Confirm which script is final; drafts and superseded files must not be silently used.
- Record explicit constraints and required approvals in the decision log before production.

## 1. Script and narration planning
- Preserve story meaning; adapt the Hindi narration naturally and maintain names/spellings consistently.
- Working cap supplied by the user: no more than 10 image outputs and 10 audio clips per turn, within current tool limits; working environment budget: 2 GB RAM and 20 GB total storage. Use small batches and avoid duplicate large media.
- After reaching a cap, any failure, or ambiguity, stop and ask whether to retry failed items or continue. Retry only failed outputs after approval; do not start the next batch until the current batch is complete or the user explicitly says otherwise.
- Use the shared user-approved Hindi profile `approved-hindi-narrator-2026-12-10` across chapters and, where language/tool support permits, across all manhua. The profile and sample live in root `voice_profiles/approved_hindi_narrator/`; this project keeps a checksum-identical local sample. Project-local copies are optional for other series. Session IDs are not portable: re-audition against the approved sample in a new session and ask before substituting. A skipped/auto-assigned voice is not approval.
- Count Unicode characters (with spaces and without), words, paragraphs and planned beats. Show these counts and a runtime estimate before long production work when required by the established approval point.
- Use the historical 51–55 estimate only as a rough prior: about 13.24 Unicode characters/second at source speed for the five completed scripts. Actual TTS timings vary; synthesize/measure audio and use that as ground truth.
- For speech-generation tools, check the current per-call limit, split at sentence boundaries, maintain the selected voice, and avoid adding silence to hide timing gaps. Record chunk boundaries and any approved crossfades.

## 2. Beat plan and image timing
- Split at meaningful action, reaction, location, prop or emotional changes. One scene/illustration per beat; do not force every beat to the same duration.
- Store each beat’s exact narration text, scene ID, image prompt/file, audio file, duration, start/end, character(s), outfit/props and continuity notes in machine-readable timing JSON.
- Track a continuity state per scene: each character's face/ID, clothes, seat/position, orientation, props, camera/screen direction, vehicle driver-seat/road side and geography. If the story does not specify a change, preserve the previous state; describe left/right relative to the character/vehicle/camera explicitly.
- In the final 51–55 workflow, one fresh image holds for the measured runtime of its matching narration beat. Variable cuts, no fixed interval.
- For 51–55 the selected final counts are 37, 30, 45, 22 and 26 beats. Earlier plans (such as the Chapter 52 68×4-second estimate) are superseded by the actual-duration rebuild and must not be treated as final.

## 3. Character and image generation
- Retrieve the relevant anchors under `characters/anchors/source_refs/` and the prompt/continuity JSON for that chapter.
- Write one clear image prompt per beat: character identity, appearance, clothing, action, camera framing, setting, lighting, emotional expression, exact prop orientation, 16:9 landscape and continuity anchors.
- Generate one standalone image per tool call. Keep image generation text-free if exact overlay lettering is required; use deterministic typography after selection.
- Track every requested output as `pending`, `success`, `failed` or `user-skipped`. At the per-turn cap, stop; ask before retries or the next batch. Regenerate only failed items after approval, and never create replacement images/audio for outputs that already succeeded.
- If options are presented, wait for the user’s selection. After selection, continue with the rest of the request; never treat a skipped option as an existing file.
- Inspect each selected frame. Reject duplicates, wrong wheelchair type, swapped roles, wardrobe drift, bad aspect ratio, impossible phone/screen orientation, visible unintended logos/text, malformed hands/faces or sparse framing.
- Save prompts, selections, rejected-candidate reasons, file checksums and user corrections.

## 4. Audio/video assembly
- Use actual audio segment durations to build per-beat image holds. Preserve narration alignment; do not add silent padding unless the user approves it.
- Keep each chapter’s assets/naming structured by chapter and scene number. Store the final selection map separately from exploratory candidates.
- Compile chapters in numeric order. For the 51–55 master: 1920×1080, 25 fps, H.264, AAC stereo 48 kHz, 1.15× on picture and audio, subtle low-amplitude continuous Ken Burns movement (about 4% zoom, smooth pan, no shake/borders).
- Use `build_full_51_55_1080p_1.15x_user_corrections_v2.py` as the exact historical build record. It currently uses an absolute `/home/user/output/sterling_part2` base path; a fresh environment must set/port paths without changing timing/encoding behavior.

## 5. QA gates — mandatory after every render
- Verify inputs exist and are non-empty; verify expected order and beat count.
- Full-decode the final video; check video/audio stream start times, durations and drift, resolution, frame rate, duration, audio codec/rate/channel layout and frame count. Use `tools/verify_av_sync.py` when `ffprobe` is available; if it is unavailable, do not claim unmeasured sync precision.
- Compare audio/video duration and start offset to within one frame (25 fps: 0.04 s; tighter if requested). Inspect sync at the beginning, chapter joins, representative dialogue/action moments and ending; listen to those points. Fix any drift or offset and rerun the full checks.
- Check chapter markers/timestamps, joins, endpoints, scene-boundary frames and continuous motion without black edges.
- Inspect visual samples per chapter and compare every user correction plus the continuity state (faces/clothes, driver side, left/right, seats/positions, props and geography). Use contact sheets only as review aids; the final frame/timing maps and corrected master are authoritative.
- State separately whether a human listen-through was done. For 51–55, technical full decode/sync checks passed at 0.04 s A/V delta, but a full-program listen-through was not performed.
- Store JSON QA reports, concise summaries, checksums and measured sync/tolerance results beside the final build. Never state “perfectly synced” without measurement and listening evidence.

## 6. Thumbnail and metadata
- Thumbnail: 16:9, rich/full composition, readable faces, matching gold/blue webtoon style of the 45–50 reference. Title upper-right: `PART 51–55` in yellow with thick black outline. Language tag lower-left: `HINDI` in white with thick black outline. Do not leave a sparse frame.
- Exact text should be added as typography after the selected background is chosen; verify spelling, placement, readability at 1280×720 and safe margins.
- Use the old title pattern as specified by the user; for Part 51–55 it is: `I Punched My Own Father to Be Thrown Out, But My Family Won’t Let Me Go! | Part 51–55 | Hindi`.
- Description: English and optional Hinglish in Latin script, accurate to the chapters; the second paragraph should be transliterated Hindi when requested. Add previous-video link, chapter timestamps, a short CTA and relevant hashtags.
- Keep YouTube’s tags field under 500 characters. Keep old part metadata unchanged; make a distinct file per range.

## 7. Drive handoff
- Folder pattern: `manhua/part <range>/`, then place the metadata file, thumbnail and authorized final video inside.
- Verify the folder listing after upload and record file IDs/links in the Drive manifest.
- Preserve old uploads. Never replace an existing master unless explicitly requested. For large videos, use the connector’s resumable upload; required chunk size is 256 KiB except the final chunk, and use the upload-status response header to verify completion.

## 8. Continuous improvement and project isolation
- After every user correction, failed generation, or QA issue, append what happened, affected files/scenes, chosen fix, verification and a prevention rule to this project's `feedback/`, `corrections/` and `history/`.
- Re-read the updated rule before the next generation batch. Reuse only general workflow lessons across manhua; keep each series' characters, clothing, story positions, prompts, media and corrections inside its own `projects/<slug>/` namespace.
- Do not count an automatic/failed output as complete. Ask before retrying a failed item or starting a new batch after a limit.
