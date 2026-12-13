# Sterling/Tate/Gu maintenance tools

These tools and their defaults are **specific to this project**. Do not reuse this project's paths, manifest or cleanup list for another manhua. Each new `projects/<slug>/` must maintain its own manifests and QA logs.

- `build_asset_manifest.py --root <path>` — SHA-256 hashes all non-cache source files and writes the CSV plus a full inventory with cache paths/sizes/hashes.
- `build_scene_indexes.py --root <path>` — creates the flattened beat/timing and prompt indexes from this project's source JSONs.
- `estimate_runtime.py --text-file <script> [--speed 1.15]` — planning estimate from the 51–55 measured sample; actual TTS durations control final timing.
- `verify_handoff_copies.py` — checks byte-identical copies against this project's source/upload SHA-256 records.
- `validate_handoff.py` — checks this completed handoff's required docs, metadata link/title/tag limit, QA status and no-ZIP constraint.
- `verify_av_sync.py <video.mp4> --tolerance-frames 1 --report <path.json>` — runs a full FFmpeg decode and measures audio/video stream start/end differences with `ffprobe`. Requires `ffprobe`; if unavailable or timing fields are missing, it exits `UNVERIFIED` rather than guessing. Human listening/spot checks are still required.
- `cleanup_temp_uploads.py` — this historical handoff's narrow cleanup tool; only checks/removes its 10 allow-listed temporary upload/download images. It refuses unlisted files/hash mismatches and never touches production media. Do not repurpose it for another project's cleanup.

## Resource and batch safety
User-provided working limits: 10 image outputs and 10 audio clips per turn, 2 GB RAM and 20 GB total storage. After a cap, failure or ambiguous result, stop and ask before retrying or starting another batch; retry only failed outputs after approval.

## Examples (run from this project folder)
```
python tools/build_scene_indexes.py --root /home/user/output/sterling_part2
python tools/build_asset_manifest.py --root /home/user/output/sterling_part2
python tools/verify_handoff_copies.py --source-root /home/user/output/sterling_part2
python tools/verify_av_sync.py /path/to/render.mp4 --tolerance-frames 1 --report qa/render_sync.json
python tools/validate_handoff.py
python tools/cleanup_temp_uploads.py                  # verify only; current cleanup already complete
```
