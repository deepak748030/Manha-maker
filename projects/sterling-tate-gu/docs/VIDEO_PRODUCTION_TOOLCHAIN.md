# Video production toolchain — verified workflow and limits

## What this handoff can verify

This document describes the **51–55 local-video assembly and QA workflow** preserved in this repository. It does **not** identify a tool that takes a YouTube URL and extracts every frame plus a transcript. A scan of the preserved scripts, manifests, requirements and current workflow docs found no YouTube downloader, URL-ingestion script, ASR/transcription package, or recorded name for such a service. Therefore this handoff does not attribute that YouTube extraction step to a guessed tool or invent a GitHub link for it. If you provide the exact tool/app name, screenshot or URL, add its verified instructions separately.

The preserved build starts from local chapter MP4s and pre-existing selected frames/audio/scripts. The full original media tree is outside this repository at `/home/user/output/sterling_part2`; its files and hashes are indexed in `manifests/source_media_manifest.csv`. A clean handoff checkout alone cannot reproduce the exact edit without those inputs.

## Public source repositories actually used by the preserved assembly code

- **`imageio-ffmpeg`** — Python wrapper/bundled FFmpeg executable used by the build scripts via `imageio_ffmpeg.get_ffmpeg_exe()`: <https://github.com/imageio/imageio-ffmpeg>
- **FFmpeg** — media filtering, encoding and full-decode engine invoked by those scripts. Official source repository: <https://git.ffmpeg.org/ffmpeg.git>; GitHub mirror: <https://github.com/FFmpeg/FFmpeg>.
- **Project-specific Python build and QA code** is preserved under `src/sterling_part2/` and `tools/` in this project.

The saved requirements are in repository-root `requirements.txt` (Python 3.10+ recommended). The final-master build depends on `imageio-ffmpeg`; optional Pillow/requests dependencies support local image work and upload helpers. The Arena image/speech generation capabilities used in this workspace are hosted, session-dependent tools; this repository has no public source repository or portable session ID for them. The approved Hindi voice reference and its re-audition policy are documented separately under `audio/voice_profile/`.

## Exact preserved 51–55 compilation recipe

**Build script:** `src/sterling_part2/build_full_51_55_1080p_1.15x_user_corrections_v2.py`

It reads these five local chapter renders in numeric order:

1. `ch051/rebuild_54style/Chapter_51_Hindi_Rebuild_UserCorrections.mp4`
2. `ch052/rebuild_54style/Chapter_52_Hindi_Rebuild.mp4`
3. `ch053/rebuild_54style/Chapter_53_Hindi_Rebuild_UserCorrections.mp4`
4. `ch054/Chapter_54_Hindi_Final_UserCorrections.mp4`
5. `ch055/Chapter_55_Hindi_Final.mp4`

The script normalizes picture/audio streams, concatenates the chapters, applies **1.15×** to both picture and narration, adds a restrained continuous pan/zoom, writes 25 fps 1920×1080 H.264 video plus 48 kHz stereo AAC, embeds chapter markers, then runs FFmpeg full-decode and duration/frame/audio checks. The completed 51–55 master has a recorded technical PASS and 0.04 s A/V duration delta (one frame at 25 fps); a full human listen-through was not performed. See `project/part-51-55/qa/final_master_QA.json` and `docs/FINAL_AUDIT.md`.

### Safe use in another workspace

1. Read the root and project `AGENTS.md`, `docs/START_HERE.md`, this file, the correction register, chapter scripts, input manifest and QA report.
2. Transfer the required source videos/media from the manifest; verify paths and checksums. The script's default `BASE` is the historical absolute path `/home/user/output/sterling_part2`.
3. Create a **new, versioned copy** of the script and set `BASE`, input paths, `OUT_DIR`, `OUTPUT`, `REPORT` and `FFMETA` to the new workspace and a new output name. Do not point the new `OUTPUT` at an approved master.
4. Install the repository dependencies with `python -m pip install -r requirements.txt`, confirm the `imageio-ffmpeg` executable is available, then inspect the inputs and all output paths before running the copied script.
5. Run the new script, inspect the produced report, and run the project's `tools/verify_av_sync.py <new-video.mp4> --tolerance-frames 1 --report <new-report.json>` where `ffprobe` is available. If timing cannot be measured, record it as unverified. Listen to the start, chapter joins, representative dialogue/action moments and ending; automated decode is not a substitute for human review.
6. Keep the original final master untouched. Follow this project's rule to make a new clearly named output and only upload to the user-approved Drive location.

**Overwrite warning:** the historical build script points at the original output filename and invokes FFmpeg with `-y` (overwrite). Do not run it unchanged against the preserved production folder or any approved master. Use a separately reviewed copy and a new output path. No render was run as part of documenting this workflow.

## YouTube URL → frames/transcript remains unverified

This repo does not contain the requested URL-to-frame/transcript tool's name, GitHub link, install command or exact prior usage. The local FFmpeg assembly/QA code above is not that extraction tool. Do not treat the FFmpeg or `imageio-ffmpeg` links as a substitute for the missing YouTube extractor. Add the exact tool and rights/usage notes only after its identity is confirmed.
