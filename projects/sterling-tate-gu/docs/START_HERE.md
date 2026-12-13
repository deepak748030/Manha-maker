# Start here — new Arena session

This folder is the isolated `sterling-tate-gu` manhua project inside the repository's `projects/<slug>/` structure. Confirm `PROJECT.yaml` before using assets. Never mix this series' data with another manhua.

## Load this order
1. Repository-root `../../../AGENTS.md` when the full multi-manhua repo is available.
2. This project's `PROJECT.yaml` and `AGENTS.md`.
3. `docs/MASTER_HANDOFF_PROMPT.md`.
4. `history/DECISION_LOG.md`.
5. `corrections/FEEDBACK_REGISTER.md`, its JSON files and `feedback/README.md`.
6. `characters/CHARACTER_BIBLE.md`.
7. `project/part-51-55/README.md`, `docs/PRODUCTION_MATH.md` and `docs/END_TO_END_WORKFLOW.md`.
8. `docs/TOOLS_AND_LIMITS.md`, `docs/VIDEO_PRODUCTION_TOOLCHAIN.md`, `docs/GITHUB_AND_MEDIA.md` and `docs/FINAL_AUDIT.md`.
9. `manifests/drive_manifest.json`, `manifests/source_media_manifest.csv` and `manifests/workspace_inventory.json`.
10. Exact chapter script, beat, prompt, timing and QA files in `source_archive/sterling_part2/`.

## Source-of-truth precedence
1. Latest explicit user feedback and current correction files.
2. Corrected master and its QA report (production result, not an older review draft).
3. Final/rebuild scripts and their `*_user_feedback` timing/QA variants.
4. Original chapter narration/script and selected scene prompt/timing JSON.
5. Earlier drafts, candidates, contact sheets and old metadata are historical only; do not silently use them as final.

## What is final for 51–55
- Master: `Chapters_51-55_Hindi_Full_1080p_1.15x_UserCorrections_v2.mp4` in Drive folder `manhua/part 51-55`.
- Video QA: PASS for full decode and measured technical sync; 1920×1080, 25 fps, 1.15×; A/V duration delta 0.04 s. A full human listen-through was not performed.
- Thumbnail: `YouTube_Thumbnail_51-55.jpg` in the same Drive folder, based on a newly generated image; `PART 51–55` is upper-right, `HINDI` lower-left.
- Metadata: `YouTube_Title_Description_Tags_51-55.txt` in the same folder. Latest title uses the exact old title wording with range changed to 51–55; second paragraph is Hinglish in Latin script.
- Previous video link in metadata: `https://youtu.be/uhzM38DsknQ?si=ZfWhOwefWUE4n8w0` (user confirmed this covers Parts 45–50).

## Before any generation batch
- Keep within the user-provided limits of 10 image outputs and 10 audio clips per turn, 2 GB RAM and 20 GB total workspace storage; honor lower current platform limits.
- At a cap, failed output or ambiguous scene state, stop and ask before retrying or starting the next batch. Retry only failed items after approval; do not re-run successful outputs.
- Maintain the shared user-approved profile `approved-hindi-narrator-2026-12-10` across chapters and, where supported, across manhua; its 17.56-second reference is in `audio/voice_profile/approved_voice_reference.wav`. Session ID `voice-13` is not portable. `voice-12` was an auto-assignment after a skipped choice and is **not approved**. In a new session, audition against the approved reference before generating.
- Preserve character identity, story-accurate clothing, seat/position, driver/road side, props and left/right orientation unless the story explicitly changes them.

## Before continuing to another chapter
- Check whether the user wants a new chapter, revision or upload. Do not infer scope from Drive contents.
- If a new session has no source media, report it. The CSV lists 2,087 non-cache original paths/sizes/SHA-256 values; the workspace inventory reconciles the full tree including 8 excluded `.pyc` caches. Do not claim raw files are in this repo or Drive unless transferred and verified.
- After every render, measure A/V start/duration/drift, full-decode, inspect chapter joins and listen to key points. Record tolerance and results; do not claim “perfect” sync without evidence.
- Discover available Arena tools/connectors in that session. Voice IDs, Drive IDs and generation results are not portable by assumption.
- Append new approvals/corrections to `history/DECISION_LOG.md`, `history/SESSION_HISTORY.md`, `corrections/FEEDBACK_REGISTER.md` and the relevant JSON/file; do not erase history.
