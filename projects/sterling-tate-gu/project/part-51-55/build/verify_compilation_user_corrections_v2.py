#!/usr/bin/env python3
"""Non-destructive full-decode and audio/video sync verification for the combined file."""
from __future__ import annotations
import json
import re
import subprocess
from pathlib import Path
import imageio_ffmpeg

BASE = Path('/home/user/output/sterling_part2')
ROOT = BASE / 'full_51_55'
VIDEO = ROOT / 'Chapters_51-55_Hindi_Full_1080p_1.15x_UserCorrections_v2.mp4'
REPORT = ROOT / 'Chapters_51-55_Hindi_Full_1080p_1.15x_UserCorrections_v2_QA.json'
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 25
SPEED = 1.15
CHAPTERS = [
    {'chapter': 51, 'source_file': str(BASE/'ch051/rebuild_54style/Chapter_51_Hindi_Rebuild_UserCorrections.mp4'), 'source_duration_seconds': 389.64, 'scene_count': 37},
    {'chapter': 52, 'source_file': str(BASE/'ch052/rebuild_54style/Chapter_52_Hindi_Rebuild.mp4'), 'source_duration_seconds': 300.44, 'scene_count': 30},
    {'chapter': 53, 'source_file': str(BASE/'ch053/rebuild_54style/Chapter_53_Hindi_Rebuild_UserCorrections.mp4'), 'source_duration_seconds': 447.72, 'scene_count': 45},
    {'chapter': 54, 'source_file': str(BASE/'ch054/Chapter_54_Hindi_Final_UserCorrections.mp4'), 'source_duration_seconds': 267.24, 'scene_count': 22},
    {'chapter': 55, 'source_file': str(BASE/'ch055/Chapter_55_Hindi_Final.mp4'), 'source_duration_seconds': 301.44, 'scene_count': 26},
]
if not VIDEO.is_file() or VIDEO.stat().st_size == 0:
    raise FileNotFoundError(VIDEO)

full = subprocess.run([FFMPEG, '-hide_banner', '-v', 'error', '-i', str(VIDEO), '-f', 'null', '-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
if full.returncode or full.stderr.strip():
    raise RuntimeError(f'Full decode failed: {full.stderr[-4000:]}')

info = subprocess.run([FFMPEG, '-hide_banner', '-i', str(VIDEO), '-f', 'null', '-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
text = info.stderr
m = re.search(r'Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)', text)
if not m:
    raise RuntimeError('Could not read container duration')
hh, mm, ss = m.groups()
container_duration = int(hh)*3600 + int(mm)*60 + float(ss)
video_stream = next((line.strip() for line in text.splitlines() if 'Video:' in line), '')
audio_stream = next((line.strip() for line in text.splitlines() if 'Audio:' in line), '')
chapter_markers = []
seen_markers = set()
for line in text.splitlines():
    cm = re.search(r'Chapter #\d+:\d+: start ([0-9.]+), end ([0-9.]+)', line)
    if cm:
        marker = (float(cm.group(1)), float(cm.group(2)))
        if marker not in seen_markers:
            seen_markers.add(marker)
            chapter_markers.append({'start_seconds': marker[0], 'end_seconds': marker[1]})

fr = subprocess.run([FFMPEG, '-hide_banner', '-i', str(VIDEO), '-map', '0:v:0', '-an', '-f', 'null', '-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
counts = re.findall(r'frame=\s*(\d+)', fr.stderr)
if not counts:
    raise RuntimeError('Could not count video frames')
frame_count = int(counts[-1])
video_duration = frame_count / FPS

p = subprocess.Popen([FFMPEG, '-hide_banner', '-v', 'error', '-i', str(VIDEO), '-map', '0:a:0', '-ac', '2', '-ar', '48000', '-f', 's16le', '-acodec', 'pcm_s16le', 'pipe:1'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
byte_count = 0
assert p.stdout is not None
while True:
    buf = p.stdout.read(1024*1024)
    if not buf:
        break
    byte_count += len(buf)
err = p.stderr.read().decode('utf-8', errors='replace') if p.stderr else ''
rc = p.wait()
if rc:
    raise RuntimeError(f'Audio decode failed: {err[-2000:]}')
audio_duration = byte_count/(48000*2*2)
source_total = sum(c['source_duration_seconds'] for c in CHAPTERS)
effective_speed = source_total/video_duration
sync_delta = abs(video_duration-audio_duration)
expected = source_total/SPEED

if '1920x1080' not in video_stream:
    raise RuntimeError(f'Not 1080p: {video_stream}')
if len(chapter_markers) != 5:
    raise RuntimeError(f'Expected 5 chapter markers, found {len(chapter_markers)}')
if abs(video_duration-expected) > 0.05:
    raise RuntimeError(f'Video duration {video_duration:.3f}s differs from expected {expected:.3f}s')
if abs(effective_speed-SPEED) > 0.001:
    raise RuntimeError(f'Effective speed {effective_speed:.6f} differs from 1.15x')
if sync_delta > 0.041:
    raise RuntimeError(f'Audio/video sync offset {sync_delta:.3f}s exceeds one 25fps frame')

# Generate the accelerated chapter ranges from original chapter runtimes.
cursor = 0.0
ranges = []
for c in CHAPTERS:
    start = cursor/SPEED
    cursor += c['source_duration_seconds']
    end = cursor/SPEED
    ranges.append({**c, 'start_seconds': round(start, 6), 'end_seconds': round(end, 6)})
ranges[-1]['end_seconds'] = round(video_duration, 6)

report = {
    'result': 'PASS',
    'output': str(VIDEO),
    'video_bytes': VIDEO.stat().st_size,
    'source_order': [c['chapter'] for c in CHAPTERS],
    'total_scene_count': sum(c['scene_count'] for c in CHAPTERS),
    'source_total_seconds': round(source_total, 6),
    'requested_speed': SPEED,
    'effective_speed_from_frames': round(effective_speed, 6),
    'expected_duration_seconds': round(expected, 6),
    'container_duration_seconds': round(container_duration, 6),
    'video_frame_count': frame_count,
    'fps': FPS,
    'video_duration_seconds': round(video_duration, 6),
    'decoded_audio_duration_seconds': round(audio_duration, 6),
    'audio_video_delta_seconds': round(sync_delta, 6),
    'video_stream': video_stream,
    'audio_stream': audio_stream,
    'embedded_chapter_markers': chapter_markers,
    'full_decode': 'PASS',
    'chapter_ranges': ranges,
    'visual_audit_manifest': str(BASE/'ch51_55_user_feedback_corrections.json'),
    'motion_profile': 'Smooth subtle Ken Burns pan/zoom across the entire master: about 4 percent zoom with low-amplitude horizontal/vertical drift; 1.15x on picture and narration.',
    'combined_render_visual_review': json.loads((ROOT/'combined_visual_review_manifest_user_corrections_v2.json').read_text(encoding='utf-8')),
    'audio_video_sync_assessment': {
        'result': 'PASS' if sync_delta <= (1/FPS)+1e-6 else 'FAIL',
        'measured_delta_seconds': round(sync_delta, 6),
        'one_frame_tolerance_seconds': round(1/FPS, 6),
        'full_decode': 'PASS',
        'review_note': 'The complete output was decoded; scene midpoint and chapter-join samples were reviewed.',
    },
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2))
