# Sterling/Tate/Gu — Hindi Manhwa Pipeline (Project `sterling-tate-gu`)

This is one isolated manhua project inside the multi-project repository at `/home/user/sterling-manhwa-production-repo/projects/sterling-tate-gu/`. It contains the completed Chapters 51–55 handoff and project-specific workflow, prompts, character continuity, corrections and QA. Do not put another manhua's characters or assets in this folder; see the root [`README.md`](../../README.md) and [`AGENTS.md`](../../AGENTS.md) for repository-wide separation rules.

## Read first
1. [`AGENTS.md`](AGENTS.md) — standing project rules.
2. [`docs/START_HERE.md`](docs/START_HERE.md) — source-of-truth map and next-session checklist.
3. [`docs/MASTER_HANDOFF_PROMPT.md`](docs/MASTER_HANDOFF_PROMPT.md) — paste into a new Arena session after giving it this repo.
4. [`history/DECISION_LOG.md`](history/DECISION_LOG.md) and [`corrections/FEEDBACK_REGISTER.md`](corrections/FEEDBACK_REGISTER.md) — user decisions and non-repeatable corrections.
5. [`manifests/source_media_manifest.csv`](manifests/source_media_manifest.csv) — SHA-256, sizes and original paths for 2,087 non-cache source/media files; [`manifests/workspace_inventory.json`](manifests/workspace_inventory.json) reconciles and hashes the eight excluded Python bytecode caches.
6. [`docs/FINAL_AUDIT.md`](docs/FINAL_AUDIT.md) — inventory reconciliation, copy verification, cleanup and package status.
7. [`docs/VIDEO_PRODUCTION_TOOLCHAIN.md`](docs/VIDEO_PRODUCTION_TOOLCHAIN.md) — verified local master assembly/QA recipe and evidence limits for the unrecorded YouTube URL extraction tool.

## Current project state
- Corrected master: Chapters 51–55, Hindi, 1920×1080, H.264/AAC, 25 fps, 1.15×. Technical QA: full decode PASS; A/V duration delta 0.04 s. Full-program listen-through was **not** performed.
- Final master is stored in Drive under `manhua/part 51-55` (link below). The earlier 45–50 master remains unchanged.
- The fresh 51–55 thumbnail has `PART 51–55` at upper right and `HINDI` at lower left. The old 45–50 thumbnail remains the style reference.
- Metadata uses the previous part’s title pattern with only the range updated, plus an English paragraph and a Hinglish paragraph in Latin script. The 45–50 video link is included.

## Drive deliverables
- [manhua / part 51-55 folder](https://drive.google.com/drive/folders/1nloIRfmsq9pkxanR_tUeK3R2tS5NJgsJ)
- [Corrected 51–55 video master](https://drive.google.com/file/d/114sgmzBVCZiAurwYNr4nseTUne-GBwBR/view?usp=drivesdk)
- [Final 51–55 thumbnail](https://drive.google.com/file/d/1y-_g_3h3joZ3RRGK4N76chSjafQ6bhLe/view?usp=drivesdk)
- [51–55 title / description / tags](https://drive.google.com/file/d/1SXxy9oxXuXDhLFcKskb0v1cjFQj4mUyJ/view?usp=drivesdk)
- Previous video (45–50): https://youtu.be/uhzM38DsknQ?si=ZfWhOwefWUE4n8w0

## Important portability boundary
This repo contains the text/code/JSON prompt and QA archive, user correction records, selected thumbnail/reference files, and a SHA-256 manifest of all non-cache files in the original production tree. The original frame images, narration clips, intermediate renders and candidate assets remain preserved at `/home/user/output/sterling_part2` in the current Arena workspace; they were **not** copied wholesale because the complete tree is about 3.19 GB and normal GitHub uploads have per-file limits. The CSV covers 2,087 files / 3,185,574,553 bytes; the workspace inventory reconciles the complete 2,095-file / 3,185,676,546-byte tree, including eight generated `.pyc` caches omitted from the SHA-256 CSV. A fresh session must receive those raw assets separately (or regenerate them) to rebuild every frame/audio segment exactly. The final video itself is already in Drive.

Temporary conversation-upload copies were copied and SHA-256 verified into `private_archive/user_uploads/` before their original temp copies were removed. That archive is intentionally Git-ignored because screenshots include private UI/source-reference material. The essential lessons from them are written into `docs/USER_UPLOADS_INDEX.md` and `corrections/FEEDBACK_REGISTER.md`.

## Separate ZIP handoff
At the user's explicit request, the separate handoff archive is named `multi-manhua-production-repo-handoff-2026-12-10.zip`; its dedicated Drive destination is [manhua / multi-manhua-repo-handoff](https://drive.google.com/drive/folders/1IA4aeHsoAkDfe4g7AgEqi17bkaKKPpuG). Its scope is all files not excluded by the repository-root `.gitignore`, including the approved narrator reference; Git-ignored private screenshots, raw narration/candidate audio and other ignored media are excluded. The repo directory itself remains unzipped. This is a Git-eligible handoff archive, **not** a full backup of the 3.19 GB original frame/audio source tree. See [`docs/GITHUB_AND_MEDIA.md`](docs/GITHUB_AND_MEDIA.md) and [`docs/FINAL_AUDIT.md`](docs/FINAL_AUDIT.md).
