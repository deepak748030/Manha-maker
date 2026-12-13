#!/usr/bin/env python3
"""Full-decode a rendered video and check audio/video stream timing tolerances.

Requires ffprobe for per-stream timing. Uses system ffmpeg, then imageio-ffmpeg
as a fallback for the complete decode. A PASS is a measured technical tolerance,
not a substitute for listening to dialogue/action sync.
"""
from __future__ import annotations
import argparse, json, shutil, subprocess, sys
from pathlib import Path


def executable_ffmpeg() -> str | None:
    found = shutil.which('ffmpeg')
    if found: return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        return None


def run(cmd: list[str]) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, check=False)


def seconds(stream: dict, key: str, fallback: float = 0.0) -> float:
    value = stream.get(key)
    if value in (None, '', 'N/A'): return fallback
    try: return float(value)
    except (TypeError, ValueError): return fallback


def rate(value: str | None) -> float | None:
    if not value or value in ('0/0', 'N/A'): return None
    try:
        a, b = value.split('/', 1)
        return float(a) / float(b) if float(b) else None
    except Exception:
        try: return float(value)
        except Exception: return None


def main() -> None:
    ap = argparse.ArgumentParser(description='Full decode + measured stream-start/duration sync check.')
    ap.add_argument('video', type=Path, help='Rendered video file')
    ap.add_argument('--tolerance-frames', type=float, default=1.0, help='Allowed A/V delta in video frames (default: 1)')
    ap.add_argument('--report', type=Path, help='Optional JSON report path')
    args = ap.parse_args()
    path = args.video.expanduser().resolve()
    if not path.is_file() or path.stat().st_size == 0:
        raise SystemExit(f'FAIL: video missing or empty: {path}')
    if args.tolerance_frames <= 0:
        raise SystemExit('tolerance-frames must be positive')
    ffprobe = shutil.which('ffprobe')
    if not ffprobe:
        raise SystemExit('UNVERIFIED: ffprobe is unavailable; install/provide ffprobe and rerun. Do not claim measured A/V sync from container duration alone.')
    probe = run([ffprobe, '-v', 'error', '-show_entries', 'format=duration:stream=codec_type,codec_name,start_time,duration,avg_frame_rate,r_frame_rate,nb_frames,width,height,sample_rate,channels,channel_layout', '-of', 'json', str(path)])
    if probe.returncode:
        raise SystemExit('FAIL: ffprobe failed: ' + probe.stderr.strip())
    data = json.loads(probe.stdout)
    streams = data.get('streams', [])
    video = next((s for s in streams if s.get('codec_type') == 'video'), None)
    audio = next((s for s in streams if s.get('codec_type') == 'audio'), None)
    if video is None or audio is None:
        raise SystemExit('FAIL: expected both video and audio streams')
    fps = rate(video.get('avg_frame_rate')) or rate(video.get('r_frame_rate'))
    if not fps:
        raise SystemExit('UNVERIFIED: could not determine video frame rate')
    if any(s.get('start_time') in (None, '', 'N/A') for s in (video, audio)):
        raise SystemExit('UNVERIFIED: stream start_time is missing; do not infer sync from container duration')
    v_start = seconds(video, 'start_time')
    a_start = seconds(audio, 'start_time')
    v_duration = seconds(video, 'duration')
    a_duration = seconds(audio, 'duration')
    if v_duration <= 0 or a_duration <= 0:
        raise SystemExit('UNVERIFIED: stream durations are missing or non-positive; do not infer sync from format duration')
    tolerance = args.tolerance_frames / fps
    start_delta = abs(v_start - a_start)
    end_delta = abs((v_start + v_duration) - (a_start + a_duration))
    duration_delta = abs(v_duration - a_duration)
    ffmpeg = executable_ffmpeg()
    if not ffmpeg:
        raise SystemExit('UNVERIFIED: ffmpeg unavailable for full decode; install/provide ffmpeg and rerun')
    decode = run([ffmpeg, '-xerror', '-v', 'error', '-i', str(path), '-f', 'null', '-'])
    decoded = decode.returncode == 0
    passed = decoded and start_delta <= tolerance + 1e-6 and end_delta <= tolerance + 1e-6
    report = {
        'result': 'PASS' if passed else 'FAIL',
        'file': str(path), 'bytes': path.stat().st_size,
        'full_decode': 'PASS' if decoded else 'FAIL',
        'video': {k: video.get(k) for k in ['codec_name','start_time','duration','avg_frame_rate','r_frame_rate','nb_frames','width','height']},
        'audio': {k: audio.get(k) for k in ['codec_name','start_time','duration','sample_rate','channels','channel_layout']},
        'video_fps': fps,
        'start_offset_seconds': start_delta,
        'stream_duration_delta_seconds': duration_delta,
        'timeline_end_delta_seconds': end_delta,
        'tolerance_frames': args.tolerance_frames,
        'tolerance_seconds': tolerance,
        'human_listen_review': 'required separately; not performed by this script',
        'decode_stderr': decode.stderr[-4000:] if decode.stderr and not decoded else ''
    }
    if args.report:
        out = args.report.expanduser().resolve(); out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if not passed: raise SystemExit(1)

if __name__ == '__main__': main()
