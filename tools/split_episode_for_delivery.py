#!/usr/bin/env python3
"""Split a finished episode master into verified, playable delivery chunks.

Lesson promoted from the 2026-12-13 Drive delivery: a master larger than the
per-upload cap (100 MB on the user's Drive path) is delivered as N playable
chunks cut at exact shot boundaries, never as byte-split files.

Method (in order):
  1. stream-copy split at cut points snapped to shot starts from the timing JSON
     (fast, lossless when the cut lands on a keyframe);
  2. verify every chunk: full decode, A/V duration delta <= 0.05 s, and a
     duration that matches its planned window within 0.08 s;
  3. if any chunk fails (e.g. a stream-copy cut lands mid-GOP and shifts A/V or
     pulls in extra frames), rebuild that chunk frame-exactly: concat of the
     shot clips that cover the window plus a sample-exact slice of the episode
     narration wav, then verify again.

Each chunk is independently playable; concatenating the chunks in order
reproduces the full episode content. Cuts snap to shot starts, so beat starts
(story boundaries) are always among the candidates.

Usage:
    python tools/split_episode_for_delivery.py \
        --master outputs/final/chapter01_hindi_v1.mp4 \
        --timing quality/chapter01_timing.json \
        --out-prefix outputs/final/chapter01_hindi_v1_chunk \
        --narration-wav outputs/final/narration_full.wav \
        --max-bytes 99000000
"""
from __future__ import annotations

import argparse
import json
import math
import re
import subprocess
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


def media_duration(ffmpeg, path):
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", run([ffmpeg, "-hide_banner", "-i", str(path)]).stderr)
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def progress_last_us(p):
    m = re.findall(r"out_time_us=(\d+)", p.stdout)
    return int(m[-1]) / 1e6 if m else None


def verify(ffmpeg, path, want):
    dec = run([ffmpeg, "-v", "error", "-i", str(path), "-map", "0", "-f", "null", "-"])
    pv = run([ffmpeg, "-i", str(path), "-map", "0:v", "-progress", "pipe:1", "-f", "null", "-"])
    pa = run([ffmpeg, "-i", str(path), "-map", "0:a", "-progress", "pipe:1", "-f", "null", "-"])
    v, a = progress_last_us(pv), progress_last_us(pa)
    dec_s = dec.stderr.strip() or "none"
    ok = dec_s == "none" and v and a and abs(v - a) <= 0.05 and abs(v - want) <= 0.08
    return {"bytes": Path(path).stat().st_size, "video_s": v, "audio_s": a,
            "av_delta_s": round(abs((v or 0) - (a or 0)), 4), "want_s": want,
            "decode": dec_s, "pass": bool(ok)}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--master", required=True)
    ap.add_argument("--timing", required=True, help="timing JSON written by build_episode_video.py")
    ap.add_argument("--out-prefix", required=True, help="chunk name prefix; final names are <prefix><k>of<n>.mp4")
    ap.add_argument("--narration-wav", help="episode narration wav for exact rebuild (default: <master-stem>_narration.wav beside the master)")
    ap.add_argument("--max-bytes", type=int, default=99_000_000, help="max chunk size in bytes (default under the 100 MB upload cap)")
    args = ap.parse_args()

    ffmpeg = find_ffmpeg()
    master = Path(args.master)
    timing = json.loads(Path(args.timing).read_text(encoding="utf-8"))
    proj = master.resolve().parents[2]  # outputs/final/x.mp4 -> project root
    total = media_duration(ffmpeg, master)
    size = master.stat().st_size

    beats = timing["beats"]
    shots = timing["shots"]
    shot_starts = sorted({round(s["start_seconds"], 3) for s in shots} - {0.0})

    n_want = max(2, math.ceil(size / args.max_bytes))
    n = min(n_want, len(shot_starts) + 1)
    if n < n_want:
        print("note: only {} interior shot starts available; using {} chunks".format(len(shot_starts), n))

    # snap ideal cuts to the nearest shot start (beat starts are always candidates)
    cuts = [0.0]
    for k in range(1, n):
        ideal = total * k / n
        snapped = min(shot_starts, key=lambda t: abs(t - ideal))
        if snapped <= cuts[-1] + 0.2:
            candidates = [t for t in shot_starts if t > cuts[-1] + 0.2]
            snapped = candidates[0] if candidates else total - 1.0
        cuts.append(snapped)
    cuts.append(total)

    wav = Path(args.narration_wav) if args.narration_wav else master.parent / (master.stem + "_narration.wav")
    if not wav.is_file():
        found = sorted(master.parent.glob("*_narration.wav"))
        wav = found[0] if len(found) == 1 else wav

    parts = []
    for k in range(1, n + 1):
        start, end = cuts[k - 1], cuts[k]
        out = Path("{}{}of{}.mp4".format(args.out_prefix, k, n))
        run([ffmpeg, "-y", "-ss", "{:.3f}".format(start), "-i", str(master),
             "-t", "{:.3f}".format(end - start), "-c", "copy", "-movflags", "+faststart", str(out)])
        parts.append((out, start, end))

    results = [{"part": str(p), **verify(ffmpeg, p, e - s)} for p, s, e in parts]
    if not all(r["pass"] for r in results):
        # frame-exact rebuild from segments (cuts are shot starts, so coverage is exact)
        for (out, start, end), r in zip(parts, results):
            if r["pass"]:
                continue
            shot_subs = [s for s in shots if s["start_seconds"] >= start - 0.02 and s["end_seconds"] <= end + 0.02]
            if not shot_subs or not wav.is_file():
                r["rebuild"] = "impossible: no shot coverage or narration wav missing ({})".format(wav)
                continue
            vlist = out.parent / (out.stem + "_shots.txt")
            vlist.write_text("".join("file '{}'\n".format((proj / s["clip_file"]).resolve()) for s in shot_subs))
            vpart = out.parent / (out.stem + "_v.mp4")
            apart = out.parent / (out.stem + "_a.wav")
            run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(vlist), "-c", "copy", str(vpart)])
            run([ffmpeg, "-y", "-ss", "{:.6f}".format(start), "-i", str(wav),
                 "-t", "{:.6f}".format(end - start), "-c:a", "pcm_s16le", str(apart)])
            run([ffmpeg, "-y", "-i", str(vpart), "-i", str(apart),
                 "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                 "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(out)])
            r.update(verify(ffmpeg, out, end - start))
            r["rebuild"] = "segment-exact rebuild used"

    report = {"master": str(master), "master_bytes": size, "total_s": total, "chunks": n,
              "cut_points_s": cuts, "results": results,
              "all_pass": all(r["pass"] for r in results)}
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not report["all_pass"]:
        raise SystemExit("chunk verification FAILED")


if __name__ == "__main__":
    main()
