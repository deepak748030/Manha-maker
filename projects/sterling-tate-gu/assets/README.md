# Asset layout

- `references/` — canonical 45–50 thumbnail style reference.
- `thumbnails/iterations/` — earlier selected/edited 51–55 thumbnail iterations; historical only.
- `thumbnails/final/` — selected fresh full-resolution PNG plus final 1920×1080 JPG.
- `quality-review/` — chapter contact sheets and visual-audit review sheets.
- `../characters/anchors/` — character/mobility-aid anchors organized separately.
- `../private_archive/user_uploads/` — raw user-upload copies and downloaded reference. This folder is Git-ignored for privacy/provenance; the temporary copies in `/home/user/uploads/` and `/home/user/google_drive/` were removed only after size/SHA-256 verification and package validation. See `../manifests/cleanup_report.json`.

Raw chapter scene frames/audio/video are preserved in the original Arena project tree and listed in `manifests/source_media_manifest.csv`; they are not all copied here because the complete source tree is about 3.19 GB. The final master, thumbnail and metadata are on Drive.
