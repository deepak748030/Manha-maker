#!/usr/bin/env python3
"""Build one chapter episode video from a sub-shot plan plus narration audio.

Promoted from the richest-man Chapter 1 build (2026-12-13 session). Lessons baked in:

- Pacing: never hold a single image for 24-34 s. Every narration beat carries 2-4
  sub-shots (a distinct generated image, or a "virtual cut" = same image with a
  different crop focus and Ken Burns direction). Enforced via --max-dwell (default
  15 s per shot).
- Timing ground truth is the MEASURED TTS segment duration, never the text length.
  Record per-beat measured seconds in the timing JSON.
- Pin video to audio: total video frames = round(audio_seconds * fps), distributed
  over shots with cumulative rounding so no frames are lost at seams.
- Every clip gets +0.5 s of input-time margin before -frames:v: a 1-frame input
  shortfall was the only source of A/V delta we ever measured.
- Stream durations are read from the LAST out_time_us of a -progress dump; the
  first value is mid-stream and will silently corrupt QA numbers.
- Reuse already-rendered clips when their measured frame count matches the plan.

Expected chapter layout (pass the chapter directory via --chapter):

    <chapter>/  (e.g. projects/<slug>/chapters/01/)
        <name>_beats.json     beats: [{"beat_id", "narration"?, "audio_file",
                               "sub_shots": [{"image_file", "fx", "fy", "zoom0",
                               "motion": "push_in"|"pull_out", "weight"}]}]
        <name>.txt            optional [BEAT n] blocks; overrides JSON narration
        scenes/               source images (paths in JSON are project-relative)
        audio/                per-beat narration clips (project-relative)

Outputs (project-relative): outputs/final/<out>.mp4, quality/<out>_timing.json,
quality/<out>_QA.json, quality/joins/*.png and scenes/shot_*.mp4 intermediates.
Audio is concatenated verbatim (1.0x); the narration time is never reduced.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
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


def media_duration(ffmpeg, path):
    p = run([ffmpeg, "-hide_banner", "-i", str(path)])
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", p.stderr)
    if not m:
        raise SystemExit("no duration for {}: {}".format(path, p.stderr[-300:]))
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))


def progress_last_us(p):
    """Duration from a -progress dump. Always use the LAST out_time_us value."""
    m = re.findall(r"out_time_us=(\d+)", p.stdout)
    return int(m[-1]) / 1e6 if m else None


def clip_frames(ffmpeg, path):
    p = run([ffmpeg, "-i", str(path), "-map", "0:v", "-progress", "pipe:1", "-f", "null", "-"])
    m = re.findall(r"frame=(\d+)", p.stdout)
    return int(m[-1]) if m else 0


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--chapter", required=True, help="chapter directory, e.g. projects/<slug>/chapters/01")
    ap.add_argument("--beats", help="beats JSON (default: the unique *_beats.json in the chapter dir)")
    ap.add_argument("--narration", help="optional narration txt with [BEAT n] blocks (overrides JSON narration)")
    ap.add_argument("--output-name", help="base name for outputs (default: beats filename stem minus '_beats')")
    ap.add_argument("--width", type=int, default=1920)
    ap.add_argument("--height", type=int, default=1080)
    ap.add_argument("--fps", type=int, default=25)
    ap.add_argument("--tolerance", type=float, default=0.04, help="max A/V duration delta in seconds (0.04 = one frame at 25 fps)")
    ap.add_argument("--max-dwell", type=float, default=15.0, help="max seconds a single image may dwell")
    ap.add_argument("--allow-long-dwell", action="store_true", help="proceed even if a shot exceeds --max-dwell")
    ap.add_argument("--crf", type=int, default=19)
    args = ap.parse_args()

    ffmpeg = find_ffmpeg()
    chap = Path(args.chapter).resolve()
    if not chap.is_dir():
        raise SystemExit("chapter dir not found: {}".format(chap))
    proj = chap.parents[1]  # chapters/<nn> -> project root

    beats_path = Path(args.beats) if args.beats else None
    if beats_path is None:
        found = sorted(chap.glob("*_beats.json"))
        if len(found) != 1:
            raise SystemExit("expected exactly one *_beats.json in {}, found {}".format(chap, len(found)))
        beats_path = found[0]
    data = json.loads(beats_path.read_text(encoding="utf-8"))
    beats = data["beats"]
    if not beats:
        raise SystemExit("beats JSON has no beats")

    # narration text: optional [BEAT n] file overrides the JSON values
    if args.narration:
        txt = Path(args.narration).read_text(encoding="utf-8")
        texts = [t.strip() for t in re.split(r"\[BEAT \d+\]\s*", txt)[1:]]
        if len(texts) != len(beats):
            raise SystemExit("narration has {} beats, JSON has {}".format(len(texts), len(beats)))
        for b, t in zip(beats, texts):
            b["narration"] = t

    # validate plan + measure narration audio (ground truth)
    for b in beats:
        if not b.get("beat_id") or not b.get("audio_file") or not b.get("sub_shots"):
            raise SystemExit("beat missing beat_id/audio_file/sub_shots: {}".format(b))
        for s in b["sub_shots"]:
            if s.get("motion") not in ("push_in", "pull_out"):
                raise SystemExit("sub-shot motion must be push_in or pull_out: {}".format(s))
            if float(s.get("zoom0", 0)) < 1.0:
                raise SystemExit("sub-shot zoom0 must be >= 1.0: {}".format(s))
            if not (proj / s["image_file"]).is_file():
                raise SystemExit("sub-shot image missing: {}".format(s["image_file"]))
        b["chars_with_spaces"] = len(b.get("narration", ""))
        b["chars_without_spaces"] = len(b.get("narration", "").replace(" ", ""))
        b["words"] = len(b.get("narration", "").split())
        b["audio_seconds_measured"] = round(media_duration(ffmpeg, proj / b["audio_file"]), 3)

    tot_src = sum(b["audio_seconds_measured"] for b in beats)
    tot_chars = sum(b["chars_with_spaces"] for b in beats)
    target_total = round(tot_src * args.fps)

    # flatten to shots and split each beat's duration by weight
    shots = []
    for b in beats:
        wsum = sum(float(s["weight"]) for s in b["sub_shots"])
        for s in b["sub_shots"]:
            shots.append({
                "beat_id": b["beat_id"], "image_file": s["image_file"],
                "fx": float(s["fx"]), "fy": float(s["fy"]), "zoom0": float(s["zoom0"]),
                "motion": s["motion"], "weight": float(s["weight"]),
                "hold_seconds": b["audio_seconds_measured"] * float(s["weight"]) / wsum,
            })

    max_dwell = max(s["hold_seconds"] for s in shots)
    if max_dwell > args.max_dwell and not args.allow_long_dwell:
        raise SystemExit(
            "pacing policy: max shot dwell {:.2f}s exceeds --max-dwell {:.2f}s. "
            "Add sub-shots (distinct angles or virtual cuts) or pass --allow-long-dwell.".format(max_dwell, args.max_dwell))

    # cumulative frame rounding: the last shot absorbs the rounding so the
    # video total equals round(audio * fps) exactly
    cum, runsum = [], 0.0
    for s in shots:
        runsum += s["hold_seconds"]
        cum.append(round(runsum * args.fps))
    cum[-1] = target_total
    prev = 0
    for i, s in enumerate(shots):
        s["frames"] = cum[i] - prev
        s["start_seconds"] = round(prev / args.fps, 3)
        prev = cum[i]
        s["end_seconds"] = round(prev / args.fps, 3)

    clips_dir = chap / "scenes"
    clips_dir.mkdir(parents=True, exist_ok=True)

    def render(s, i):
        N, hold = s["frames"], s["hold_seconds"]
        z0 = s["zoom0"] if s["motion"] == "push_in" else s["zoom0"] * 1.06
        z1 = s["zoom0"] * 1.06 if s["motion"] == "push_in" else s["zoom0"]
        zexpr = "{:.4f}+({:.4f})*t/{:.3f}".format(z0, z1 - z0, max(hold, 0.01))
        bw, bh = args.width * 2, args.height * 2
        vf = ("scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh},"
              "scale=w='{bw}*({z})':h='{bh}*({z})':eval=frame,"
              "crop={bw}:{bh}:x='(in_w-{bw})*{fx}':y='(in_h-{bh})*{fy}',"
              "scale={w}:{h}:flags=lanczos,setsar=1").format(bw=bw, bh=bh, z=zexpr, fx=s["fx"], fy=s["fy"], w=args.width, h=args.height)
        clip = clips_dir / "shot_{:02d}_{}.mp4".format(i, s["beat_id"])
        p = run([ffmpeg, "-y", "-loop", "1", "-framerate", str(args.fps), "-t", "{:.3f}".format(hold + 0.5),
                 "-i", str(proj / s["image_file"]), "-vf", vf, "-frames:v", str(N),
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", str(args.crf), "-pix_fmt", "yuv420p", str(clip)])
        if p.returncode != 0:
            raise SystemExit("ffmpeg failed on shot {}:\n{}".format(i, p.stderr[-900:]))
        return clip

    for i, s in enumerate(shots, 1):
        clip = clips_dir / "shot_{:02d}_{}.mp4".format(i, s["beat_id"])
        if clip.is_file() and clip_frames(ffmpeg, clip) == s["frames"]:
            s["reused"] = True
        else:
            s["reused"] = False
            render(s, i)
        s["clip_file"] = str(clip.relative_to(proj))
        print("shot {:02d} {}: {}f {:.2f}s {}".format(i, s["beat_id"], s["frames"], s["hold_seconds"], "reused" if s["reused"] else "rendered"))

    out_name = args.output_name or (beats_path.stem.replace("_beats", "") + "_v1")
    out_dir = proj / "outputs" / "final"
    qual = proj / "quality"
    joins = qual / "joins"
    for d in (out_dir, qual, joins):
        d.mkdir(parents=True, exist_ok=True)

    # video concat
    lst = clips_dir / "shots_list.txt"
    lst.write_text("".join("file '{}'\n".format((clips_dir / Path(s["clip_file"]).name).resolve()) for s in shots))
    p = run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(out_dir / (out_name + "_video.mp4"))])
    if p.returncode != 0:
        raise SystemExit("concat failed:\n" + p.stderr[-800:])

    # narration concat (verbatim, 1.0x)
    alst = chap / "audio" / "audio_list.txt"
    alst.parent.mkdir(parents=True, exist_ok=True)
    alst.write_text("".join("file '{}'\n".format((proj / b["audio_file"]).resolve()) for b in beats))
    wav = out_dir / (out_name + "_narration.wav")
    p = run([ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(alst), "-ar", "48000", "-ac", "2", str(wav)])
    if p.returncode != 0:
        raise SystemExit("audio concat failed:\n" + p.stderr[-800:])

    final = out_dir / (out_name + ".mp4")
    p = run([ffmpeg, "-y", "-i", str(out_dir / (out_name + "_video.mp4")), "-i", str(wav),
             "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
             "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(final)])
    if p.returncode != 0:
        raise SystemExit("mux failed:\n" + p.stderr[-800:])

    # QA: full decode + A/V durations (LAST out_time_us) + frames
    probe = run([ffmpeg, "-hide_banner", "-i", str(final)]).stderr
    dec = run([ffmpeg, "-v", "error", "-i", str(final), "-map", "0", "-f", "null", "-"])
    pv = run([ffmpeg, "-i", str(final), "-map", "0:v", "-progress", "pipe:1", "-f", "null", "-"])
    pa = run([ffmpeg, "-i", str(final), "-map", "0:a", "-progress", "pipe:1", "-f", "null", "-"])
    v_dur, a_dur = progress_last_us(pv), progress_last_us(pa)
    frames = clip_frames(ffmpeg, final)
    delta = round(abs((v_dur or 0) - (a_dur or 0)), 4)

    # join frames at beat boundaries + first/last
    acc, bstarts = 0.0, []
    for b in beats[:-1]:
        acc += b["audio_seconds_measured"]
        bstarts.append(round(acc * args.fps) / args.fps)
    for i, t in enumerate(bstarts, 1):
        run([ffmpeg, "-y", "-ss", str(t), "-i", str(final), "-frames:v", "1", str(joins / "join_{:02d}.png".format(i))])
    run([ffmpeg, "-y", "-ss", "0", "-i", str(final), "-frames:v", "1", str(joins / "frame_first.png")])
    run([ffmpeg, "-y", "-sseof", "-0.1", "-i", str(final), "-frames:v", "1", str(joins / "frame_last.png")])

    timing = {
        "output_name": out_name,
        "chapter": str(chap.relative_to(proj)),
        "build_recipe": {"resolution": "{}x{}".format(args.width, args.height), "fps": args.fps,
                         "speed": "1.0x (narration time never reduced)",
                         "kenburns": "per sub-shot ~6% zoom push/pull with crop focus",
                         "audio": "AAC stereo 48 kHz 192k"},
        "narration_totals": {"chars_with_spaces": tot_chars,
                             "chars_without_spaces": sum(b["chars_without_spaces"] for b in beats),
                             "words": sum(b["words"] for b in beats)},
        "timing_basis": "measured TTS segment durations (ground truth)",
        "measured_chars_per_second": round(tot_chars / tot_src, 3) if tot_src else None,
        "source_audio_seconds_total": round(tot_src, 3),
        "shot_count": len(shots),
        "max_shot_dwell_seconds": round(max_dwell, 2),
        "beats": [{k: b[k] for k in ("beat_id", "chars_with_spaces", "words", "audio_seconds_measured", "audio_file", "sub_shots") if k in b} for b in beats],
        "shots": [{k: s[k] for k in ("beat_id", "image_file", "fx", "fy", "zoom0", "motion", "weight", "frames", "hold_seconds", "start_seconds", "end_seconds", "clip_file")} for s in shots],
    }
    (qual / (out_name + "_timing.json")).write_text(json.dumps(timing, ensure_ascii=False, indent=2))

    qa = {
        "full_decode_errors": dec.stderr.strip() or "none",
        "container_duration_header_s": (re.search(r"Duration: ([\d:.]+)", probe) or [None, "?"])[1] if re.search(r"Duration: ([\d:.]+)", probe) else None,
        "video_stream_duration_s": v_dur,
        "audio_stream_duration_s": a_dur,
        "av_duration_delta_s": delta,
        "av_sync_pass": delta <= args.tolerance and (dec.stderr.strip() or "none") == "none" and frames == target_total,
        "frame_count": frames,
        "expected_frames": target_total,
        "fps": args.fps,
        "tolerance_target_s": args.tolerance,
        "stream_headers": [l.strip() for l in probe.splitlines() if l.strip().startswith("Stream")],
        "human_listen_through": "not performed by tool; beginning/joins/end frames extracted for human check",
        "outputs": {"video": "outputs/final/{}.mp4".format(out_name),
                    "video_sha256": sha256(final),
                    "video_bytes": final.stat().st_size},
    }
    (qual / (out_name + "_QA.json")).write_text(json.dumps(qa, ensure_ascii=False, indent=2))
    print(json.dumps({"output": qa["outputs"], "narration_totals": timing["narration_totals"],
                      "source_audio_seconds_total": timing["source_audio_seconds_total"],
                      "shot_count": len(shots), "max_dwell_s": timing["max_shot_dwell_seconds"],
                      "av_duration_delta_s": delta, "av_sync_pass": qa["av_sync_pass"]}, ensure_ascii=False, indent=2))
    if not qa["av_sync_pass"]:
        raise SystemExit("QA FAILED: see quality/{}_QA.json".format(out_name))


if __name__ == "__main__":
    main()
