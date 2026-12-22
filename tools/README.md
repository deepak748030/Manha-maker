# Repository-wide tools

- `build_episode_video.py --chapter projects/adopted-fake-young-master/chapters/<nn>` builds one chapter episode from a sub-shot beats JSON plus per-beat narration audio: 1920x1080 25 fps H.264 + AAC, 1.0x narration, animated Ken Burns per sub-shot, exact A/V frame pinning, reuse of already-rendered clips, and timing/QA JSON output. It refuses a plan where any single image dwells longer than `--max-dwell` (default 15 s) unless `--allow-long-dwell` is passed.
- `verify_av_sync.py <video>` is the post-render QA gate: full decode, video/audio stream durations, A/V delta vs `--tolerance` (default 0.04 s), frame-count check and optional review frames. Exit 0 = PASS. Stream durations are read from the **last** `out_time_us` of a progress dump — the first value is mid-stream and produced a bogus 324 s delta once.
- `split_episode_for_delivery.py` splits a master larger than the per-upload cap into playable chunks cut at exact shot starts, verifies every chunk (decode + A/V delta + duration), and falls back to a frame-exact segment rebuild (shot-clip concat + sample-exact narration-wav slice) whenever a stream-copy cut misbehaves.
- `resumable_upload_chunks.py` streams a **single** >100 MB file into a Google Drive resumable upload session in 256 KiB chunks (no compress, no re-encode, no split files): `X-Goog-Upload-Command/Offset/Total-Size` headers, `X-Goog-Upload-Status` as the completion source of truth, resume support, and session-URI redaction. **Requires sandbox egress to `www.googleapis.com` — probe first.** Full method, verification status and security rules: `tools/RESUMABLE_UPLOAD_RUNBOOK.md`.


## Episode standards promoted from production sessions (2026-12-13)

- **Pacing:** never hold one static image for 24-34 s. Split each narration beat into 2-4 sub-shots (a distinct generated angle, or a virtual cut: same image, different crop focus and Ken Burns direction) so no image dwells longer than ~15 s, and give every shot visible motion (~6% zoom push/pull).
- **Timing ground truth:** the measured TTS segment duration is the only ground truth; text-length estimates (Hindi measured ≈ 13.5 Unicode chars/s in one episode) are planning aids only. Record per-beat measured seconds in a `quality/<name>_timing.json`.
- **Narration time is never reduced** (no speed-up, no cuts) unless the user explicitly asks.
- **A/V sync:** pin total video frames to `round(audio_seconds * fps)` with cumulative per-shot rounding; give each clip +0.5 s of input-time margin before `-frames:v`; target A/V duration delta ≤ one frame (0.04 s at 25 fps) and report the measured value honestly.
- **Commit policy (user rule):** generated scene images, audio, rendered video and QA frames are NOT committed — only each character's anchor/reference images. Keep checksum manifests in the project instead.
- **Delivery:** masters over the upload cap go out as verified chunks at shot boundaries (`split_episode_for_delivery.py`), each independently playable; concatenating them in order reproduces the episode.


## Image Lab (browser image generation)

`python tools/web_gen_server.py --port 8000 --job jobs/ch120.json` (needs Pillow), then open the preview.

- `/` — APIs that work without a login (AI Horde models, Pollinations). **Start** fills every missing scene from the viewer's browser.
- **Websites** tab (`/sites`, `web_sites.js`) — websites with no API, opened in a frame inside the same page. The page hands out each scene's prompt (800 characters or less) and reference art; the image made on the site is given back (drop, Ctrl+V or file) and saved as `web_gen/<out>/websites/<scene>.jpg`. Some sites refuse to be framed; nothing here can override that.
- `tools/image_sites.psv` — the site list. `volume` and `limit` are what each site (or a third party) claims; only `checked=tested` rows were used to make an image. `opened` means the page was loaded and read, `own` a search snippet, `listing` someone else's claim.
- `web_gen/site_status.json` — the user's ✅/❌ verdict per site.
