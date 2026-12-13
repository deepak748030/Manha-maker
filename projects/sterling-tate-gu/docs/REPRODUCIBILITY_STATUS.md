# Reproducibility status and remaining boundaries

## Preserved in this repo
- Exact Hindi scripts/narration texts, beat/timing JSONs, scene image-prompt JSONs, correction JSONs, visual QC prompt, production statuses, QA reports, build code, corrected title/description/tags and visible decision/tool history.
- Character anchors, previous thumbnail reference, final thumbnail/source generation, and contact sheets.
- SHA-256 inventory for the original 51–55 project tree; see `manifests/source_media_manifest.csv` and `manifests/workspace_inventory.json`.
- A flattened 160-row narration/timing index and 170-row prompt index.
- User-uploaded screenshots and the downloaded Drive style-reference thumbnail are archived in `private_archive/user_uploads/` after SHA-256 verification. This folder is inside the repo but deliberately Git-ignored by default due to private UI/session details and third-party reference art. Only the 10 temporary upload/download staging duplicates were removed after archive verification; see `manifests/cleanup_report.json`.

## Preserved outside this repo
- Original production tree remains at `/home/user/output/sterling_part2`; fresh inventory counted 2,095 files / 3,185,676,546 bytes. The SHA-256 CSV covers 2,087 non-cache files / 3,185,574,553 bytes; the other 8 files are generated Python bytecode caches (101,993 bytes), itemized in `workspace_inventory.json`. No raw frame, voiceover, chapter video, backup or correction file was deleted.
- Final corrected full video, current thumbnail and metadata file are in Drive, with links in `manifests/drive_manifest.json`.

## What a fresh Arena session still needs for bit-exact rebuild
- The raw selected frame images and per-scene audio segments referenced in the source manifest are not all in GitHub or the `manhua/part 51-55` Drive folder. The final MP4 contains the complete approved viewing result, but does not expose original per-beat PNG/MP3 source files as separate assets.
- To rebuild every frame/voiceover exactly, transfer those raw files separately or upload a structured media store to Drive/Git LFS. Current repo records each non-cache source path, size and SHA-256 so that a transfer can be verified.
- Prompts alone cannot guarantee bit-for-bit regeneration from generative tools. For exact continuity, use the approved master/selected frame/audio assets as ground truth.

## Technical QA boundary
The final master has full automated decode and sync QA PASS (0.04 s A/V delta). A human end-to-end listen-through was not performed. Report this accurately in any future handoff.
