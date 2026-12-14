#!/usr/bin/env python3
"""Verify a rendered episode: full decode, A/V sync, stream specs, join frames.

Lesson promoted from the 2026-12-13 session: an early QA script read the FIRST
out_time_us of a -progress dump and reported a bogus 324 s A/V delta on a master
that was actually frame-exact. Always take the LAST value. A one-frame duration
delta (0.04 s at 25 fps) is an acceptable technical tolerance; anything larger
must stop delivery until fixed and re-verified.

Checks performed:
  - full decode with error collection (-v error ... -f null)
  - container duration header
  - video and audio stream durations (last out_time_us of a -progress dump)
  - A/V duration delta vs --tolerance (default 0.04 s)
  - frame count vs duration x fps (when --fps given)
  - stream headers (codec, resolution, sample rate, channels)
  - optional: first/last/evenly-spaced frames to quality/joins for human review

Exit code 0 = PASS, 1 = FAIL. A JSON report is printed to stdout.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def find_ffmpeg() -> str:
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError:
        p = run(["ffmpeg", "-version"])
        if p.returncode == 0:
            return "ffmpeg"
    raise SystemExit("ffmpeg not found: pip install imageio-ffmpeg")


def progress_last_us(p):
    m = re.findall(r"out_time_us=(\d+)", p.stdout)
    return int(m[-1]) / 1e6 if m else None


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("video", help="rendered mp4 to verify")
    ap.add_argument("--tolerance", type=float, default=0.04, help="max A/V duration delta in seconds (default 0.04 = one frame at 25 fps)")
    ap.add_argument("--fps", type=float, help="expected frame rate; enables frame-count check")
    ap.add_argument("--joins", type=int, default=0, help="extract N evenly spaced frames for human review")
    ap.add_argument("--joins-dir", default="quality/joins", help="where to write review frames")
    args = ap.parse_args()

    ffmpeg = find_ffmpeg()
    video = Path(args.video)
    if not video.is_file():
        raise SystemExit("video not found: {}".format(video))

    probe = run([ffmpeg, "-hide_banner", "-i", str(video)]).stderr
    dec = run([ffmpeg, "-v", "error", "-i", str(video), "-map", "0", "-f", "null", "-"])
    pv = run([ffmpeg, "-i", str(video), "-map", "0:v", "-progress", "pipe:1", "-f", "null", "-"])
    pa = run([ffmpeg, "-i", str(video), "-map", "0:a", "-progress", "pipe:1", "-f", "null", "-"])
    v_dur, a_dur = progress_last_us(pv), progress_last_us(pa)
    fm = re.findall(r"frame=(\d+)", pv.stdout)
    frames = int(fm[-1]) if fm else None

    mh = re.search(r"Duration: ([\d:.]+)", probe)
    header = mh.group(1) if mh else None
    streams = [l.strip() for l in probe.splitlines() if l.strip().startswith("Stream")]
    decode_errors = dec.stderr.strip() or "none"
    delta = round(abs((v_dur or 0) - (a_dur or 0)), 4)

    expected_frames = round((v_dur or 0) * args.fps) if args.fps else None
    frame_ok = expected_frames is None or (frames is not None and abs(frames - expected_frames) <= 1)

    checks = {
        "full_decode_errors": decode_errors,
        "decode_pass": decode_errors == "none",
        "container_duration_header_s": header,
        "video_stream_duration_s": v_dur,
        "audio_stream_duration_s": a_dur,
        "av_duration_delta_s": delta,
        "av_delta_pass": delta <= args.tolerance,
        "frame_count": frames,
        "expected_frames": expected_frames,
        "frame_count_pass": frame_ok,
        "tolerance_target_s": args.tolerance,
        "stream_headers": streams,
    }

    if args.joins > 0:
        jdir = Path(args.joins_dir)
        jdir.mkdir(parents=True, exist_ok=True)
        total = v_dur or 0
        points = [0.0] + [total * (i + 1) / (args.joins + 1) for i in range(args.joins)] + [max(total - 0.1, 0)]
        names = ["frame_first"] + ["join_{:02d}".format(i + 1) for i in range(args.joins)] + ["frame_last"]
        for t, n in zip(points, names):
            run([ffmpeg, "-y", "-ss", "{:.3f}".format(t), "-i", str(video), "-frames:v", "1", str(jdir / (n + ".png"))])
        checks["review_frames_dir"] = str(jdir)

    passed = checks["decode_pass"] and checks["av_delta_pass"] and checks["frame_count_pass"]
    checks["result"] = "PASS" if passed else "FAIL"
    print(json.dumps(checks, ensure_ascii=False, indent=2))
    sys.exit(0 if passed else 1)


if __name__ == "__main__":
    main()
