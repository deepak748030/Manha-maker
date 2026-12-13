# Manifest guide

- `source_media_manifest.csv` — one row for each of the 2,087 non-cache files in the original `/home/user/output/sterling_part2` tree. Fields: relative path, original workspace path, bytes, SHA-256, broad category and extension. Raw media are not implicitly copied to this repo or Drive just because a row exists.
- `workspace_inventory.json` — complete 2,095-file/3,185,676,546-byte inventory. Its eight generated `.pyc` cache files are excluded from the CSV but listed here with path, size and SHA-256.
- `drive_manifest.json` — verified Drive folder/file names, IDs, URLs, MIME types and sizes. The master SHA-256 field is the preserved local source hash; the remote MP4 was not re-downloaded for a separate hash comparison.
- `copy_staging_report.json` — initial copy scope and supplemental counts.
- `upload_copy_checksums.json` — expected SHA-256 values and repo paths for nine user uploads plus one downloaded Drive reference.
- `handoff_copy_verification.json` — 268 byte-identical checks for copies of original-source files and the archived thumbnail reference.
- `cleanup_report.json` — exact temporary staging paths removed after their repo archive copies were verified; no production-media deletion.

To regenerate the source/media checksums and scene indexes, see `../tools/README.md`. Any source path that does not exist in a new session must be transferred and verified before rebuild; do not infer it is on Drive.
