#!/usr/bin/env python3
"""Render Chapter 53 stills on the measured narration timeline, then mux voiceover."""
from __future__ import annotations

import csv
import subprocess
from pathlib import Path

import imageio_ffmpeg
from PIL import Image

ROOT = Path(__file__).resolve().parent
IMAGE_DIR = ROOT / "borderless_1280x720"
TIMELINE = ROOT / "chapter53_render_timeline.csv"
AUDIO = ROOT / "Chapter_53_Hindi_Voiceover_Draft.mp3"
VIDEO_ONLY = ROOT / "Chapter_53_video_only_tmp.mp4"
OUTPUT = ROOT / "Chapter_53_Review_Draft_V1.mp4"
LOG = ROOT / "chapter53_ffmpeg_render.log"
WIDTH, HEIGHT, FPS = 1280, 720, 30


def main() -> None:
    with TIMELINE.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    if len(rows) != 108:
        raise SystemExit(f"Expected 108 timeline entries, found {len(rows)}")
    frame_total = sum(int(row["frame_count"]) for row in rows)
    if frame_total != 12871:
        raise SystemExit(f"Unexpected CFR frame total: {frame_total}")

    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    encode_cmd = [
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pixel_format", "rgb24", "-video_size", f"{WIDTH}x{HEIGHT}",
        "-framerate", str(FPS), "-i", "pipe:0", "-an",
        "-c:v", "libx264", "-preset", "medium", "-crf", "18",
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-movflags", "+faststart",
        str(VIDEO_ONLY),
    ]
    print(f"Encoding {frame_total} CFR frames ({frame_total / FPS:.6f}s) to H.264…", flush=True)
    with LOG.open("wb") as log:
        proc = subprocess.Popen(encode_cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log)
        try:
            assert proc.stdin is not None
            for row in rows:
                scene = int(row["scene"])
                count = int(row["frame_count"])
                path = IMAGE_DIR / f"scene_{scene:03d}.png"
                with Image.open(path) as im:
                    im = im.convert("RGB")
                    if im.size != (WIDTH, HEIGHT):
                        raise SystemExit(f"Bad frame dimensions for {path}: {im.size}")
                    frame = im.tobytes()
                for _ in range(count):
                    proc.stdin.write(frame)
            proc.stdin.close()
            rc = proc.wait()
        except BaseException:
            try:
                if proc.stdin and not proc.stdin.closed:
                    proc.stdin.close()
            finally:
                proc.kill()
                proc.wait()
            raise
    if rc != 0:
        tail = LOG.read_text(errors="replace")[-5000:]
        raise SystemExit(f"Silent-video encode failed (exit {rc}):\n{tail}")

    mux_cmd = [
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(VIDEO_ONLY), "-i", str(AUDIO),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
        "-ar", "24000", "-ac", "1", "-movflags", "+faststart",
        "-metadata", "title=Chapter 53 Hindi Review Draft V1",
        str(OUTPUT),
    ]
    print("Muxing the Hindi narration as mono AAC…", flush=True)
    with LOG.open("ab") as log:
        result = subprocess.run(mux_cmd, stdout=subprocess.DEVNULL, stderr=log)
    if result.returncode != 0:
        tail = LOG.read_text(errors="replace")[-5000:]
        raise SystemExit(f"Audio mux failed (exit {result.returncode}):\n{tail}")
    print(f"Created {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)", flush=True)


if __name__ == "__main__":
    main()
