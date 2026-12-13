#!/usr/bin/env python3
"""Compile Chapters 51–55 exactly once, speed up to 1.15x, upscale to 1080p, and QA sync."""
from __future__ import annotations
import json
import math
import re
import subprocess
from pathlib import Path
import imageio_ffmpeg

BASE = Path('/home/user/output/sterling_part2')
OUT_DIR = BASE / 'full_51_55'
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT = OUT_DIR / 'Chapters_51-55_Hindi_Full_1080p_1.15x_UserCorrections_v2.mp4'
REPORT = OUT_DIR / 'Chapters_51-55_Hindi_Full_1080p_1.15x_UserCorrections_v2_QA.json'
FFMETA = OUT_DIR / 'chapter_markers_user_corrections_v2.ffmeta'
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 25
SPEED = 1.15

# Use the corrected, full-decode-passed Chapter 51–53 rebuilds and the established 54/55 finals.
chapters = [
    {'chapter': 51, 'file': BASE / 'ch051/rebuild_54style/Chapter_51_Hindi_Rebuild_UserCorrections.mp4', 'duration': 389.64, 'scenes': 37},
    {'chapter': 52, 'file': BASE / 'ch052/rebuild_54style/Chapter_52_Hindi_Rebuild.mp4', 'duration': 300.44, 'scenes': 30},
    {'chapter': 53, 'file': BASE / 'ch053/rebuild_54style/Chapter_53_Hindi_Rebuild_UserCorrections.mp4', 'duration': 447.72, 'scenes': 45},
    {'chapter': 54, 'file': BASE / 'ch054/Chapter_54_Hindi_Final_UserCorrections.mp4', 'duration': 267.24, 'scenes': 22},
    {'chapter': 55, 'file': BASE / 'ch055/Chapter_55_Hindi_Final.mp4', 'duration': 301.44, 'scenes': 26},
]

assert [c['chapter'] for c in chapters] == [51, 52, 53, 54, 55]
for c in chapters:
    if not c['file'].is_file() or c['file'].stat().st_size == 0:
        raise FileNotFoundError(c['file'])

source_total = sum(c['duration'] for c in chapters)
target_exact = source_total / SPEED
# Constant-frame-rate delivery: round up to the next 25 fps frame so the last narration is not clipped.
target_duration = math.ceil(target_exact * FPS - 1e-9) / FPS

# Embedded MP4 chapter markers help navigation and make the chapter order explicit.
meta = [';FFMETADATA1', 'title=Chapters 51-55 Hindi Full 1080p 1.15x User Corrections v2']
source_cursor = 0.0
for idx, c in enumerate(chapters):
    start_ms = round((source_cursor / SPEED) * 1000)
    source_cursor += c['duration']
    end_ms = round((source_cursor / SPEED) * 1000)
    if idx == len(chapters) - 1:
        end_ms = round(target_duration * 1000)
    meta.extend([
        '[CHAPTER]',
        'TIMEBASE=1/1000',
        f'START={start_ms}',
        f'END={end_ms}',
        f"title=Chapter {c['chapter']}",
    ])
    c['output_start_seconds'] = round(start_ms / 1000, 6)
    c['output_end_seconds'] = round(end_ms / 1000, 6)
FFMETA.write_text('\n'.join(meta) + '\n', encoding='utf-8')

# Normalize each chapter to an exact matching video/audio duration, concatenate in order,
# then apply the same 1.15x speed change to both picture and narration.
fc = []
for i, c in enumerate(chapters):
    d = c['duration']
    fc.append(
        f'[{i}:v]trim=duration={d:.6f},setpts=PTS-STARTPTS,fps={FPS},'
        f'scale=1920:1080:flags=lanczos,setsar=1[v{i}]'
    )
    fc.append(
        f'[{i}:a]aresample=48000,'
        f'aformat=sample_fmts=fltp:sample_rates=48000:channel_layouts=stereo,'
        f'asetpts=PTS-STARTPTS,apad=pad_dur=0.10,atrim=duration={d:.6f}[a{i}]'
    )
concat_inputs = ''.join(f'[v{i}][a{i}]' for i in range(len(chapters)))
fc.append(f'{concat_inputs}concat=n={len(chapters)}:v=1:a=1[vcat][acat]')
fc.append(
    f"[vcat]setpts=PTS/{SPEED},fps={FPS},"
    f"zoompan=z='1.04+0.005*sin(on/180)':"
    f"x='(iw-iw/zoom)/2+((iw-iw/zoom)/2)*sin(on/150)':"
    f"y='(ih-ih/zoom)/2+((ih-ih/zoom)/2)*cos(on/220)':"
    f"d=1:s=1920x1080:fps={FPS},setsar=1[vout]"
)
fc.append(
    f'[acat]atempo={SPEED},apad=pad_dur=0.06,'
    f'atrim=duration={target_duration:.6f},aresample=48000[aout]'
)
filter_complex = ';'.join(fc)

cmd = [FFMPEG, '-hide_banner', '-y']
for c in chapters:
    cmd += ['-i', str(c['file'])]
cmd += [
    '-f', 'ffmetadata', '-i', str(FFMETA),
    '-filter_complex', filter_complex,
    '-map', '[vout]', '-map', '[aout]',
    '-map_metadata', '5', '-map_chapters', '5',
    '-c:v', 'libx264', '-preset', 'fast', '-crf', '20',
    '-profile:v', 'high', '-level:v', '4.1', '-pix_fmt', 'yuv420p',
    '-fps_mode', 'cfr', '-r', str(FPS),
    '-c:a', 'aac', '-b:a', '160k', '-ar', '48000', '-ac', '2',
    '-metadata', 'comment=Chapters 51-55 in order; 1.15x speed; narration tempo matched to video',
    '-t', f'{target_duration:.6f}', '-movflags', '+faststart', str(OUTPUT),
]
run = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
if run.returncode:
    raise RuntimeError(f"Compilation failed ({run.returncode}):\n{run.stderr[-8000:]}")

# Full-file decode, stream/duration inspection, video-frame count, and decoded-audio sample count.
full_decode = subprocess.run(
    [FFMPEG, '-hide_banner', '-v', 'error', '-i', str(OUTPUT), '-f', 'null', '-'],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
)
if full_decode.returncode or full_decode.stderr.strip():
    raise RuntimeError(f"Full-video decode failed: {full_decode.stderr[-4000:]}")

info = subprocess.run(
    [FFMPEG, '-hide_banner', '-i', str(OUTPUT), '-f', 'null', '-'],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
)
info_text = info.stderr
m = re.search(r'Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)', info_text)
if not m:
    raise RuntimeError('Unable to parse compiled MP4 duration')
hh, mm, ss = m.groups()
container_duration = int(hh) * 3600 + int(mm) * 60 + float(ss)
video_stream = next((x.strip() for x in info_text.splitlines() if 'Video:' in x), '')
audio_stream = next((x.strip() for x in info_text.splitlines() if 'Audio:' in x), '')
chapter_markers_found = len(re.findall(r'Chapter #\d+:', info_text))

frames = subprocess.run(
    [FFMPEG, '-hide_banner', '-i', str(OUTPUT), '-map', '0:v:0', '-an', '-f', 'null', '-'],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
)
frame_hits = re.findall(r'frame=\s*(\d+)', frames.stderr)
frame_count = int(frame_hits[-1]) if frame_hits else None
video_duration = frame_count / FPS if frame_count is not None else None

pcm = subprocess.Popen(
    [FFMPEG, '-hide_banner', '-v', 'error', '-i', str(OUTPUT), '-map', '0:a:0',
     '-ac', '2', '-ar', '48000', '-f', 's16le', '-acodec', 'pcm_s16le', 'pipe:1'],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE,
)
byte_count = 0
assert pcm.stdout is not None
while True:
    chunk = pcm.stdout.read(1024 * 1024)
    if not chunk:
        break
    byte_count += len(chunk)
pcm_stderr = pcm.stderr.read().decode('utf-8', errors='replace') if pcm.stderr else ''
pcm_code = pcm.wait()
if pcm_code:
    raise RuntimeError(f'Final audio decode failed: {pcm_stderr[-2000:]}')
audio_duration = byte_count / (48000 * 2 * 2)

if frame_count is None:
    raise RuntimeError('Could not count final video frames')
if abs(video_duration - target_duration) > 0.041:
    raise RuntimeError(f'Video length {video_duration:.3f}s outside target {target_duration:.3f}s')
if abs(audio_duration - target_duration) > 0.06:
    raise RuntimeError(f'Audio length {audio_duration:.3f}s outside target {target_duration:.3f}s')
if abs(video_duration - audio_duration) > 0.041:
    raise RuntimeError(f'Audio/video sync delta {abs(video_duration-audio_duration):.3f}s exceeds one frame')
if '1920x1080' not in video_stream:
    raise RuntimeError(f'Final output is not 1080p: {video_stream}')

report = {
    'result': 'PASS',
    'output': str(OUTPUT),
    'video_bytes': OUTPUT.stat().st_size,
    'source_order': [c['chapter'] for c in chapters],
    'chapter_count': len(chapters),
    'source_durations_seconds': {str(c['chapter']): c['duration'] for c in chapters},
    'source_total_seconds': round(source_total, 6),
    'requested_speed': SPEED,
    'effective_speed_from_video_frames': round(source_total / video_duration, 6),
    'target_exact_seconds': round(target_exact, 6),
    'target_cfr_seconds': round(target_duration, 6),
    'container_duration_seconds': round(container_duration, 6),
    'video_frame_count': frame_count,
    'fps': FPS,
    'video_duration_seconds': round(video_duration, 6),
    'decoded_audio_duration_seconds': round(audio_duration, 6),
    'audio_video_delta_seconds': round(abs(video_duration-audio_duration), 6),
    'video_stream': video_stream,
    'audio_stream': audio_stream,
    'embedded_chapter_markers': chapter_markers_found,
    'full_decode': 'PASS',
    'chapter_ranges': [
        {**{k: v for k, v in c.items() if k != 'file'}, 'source_file': str(c['file'])}
        for c in chapters
    ],
    'visual_audit_manifest': str(BASE / 'ch51_55_visual_corrections.json'),
    'motion_profile': 'Subtle smooth Ken Burns pan/zoom across the full master: small horizontal and vertical sine-wave drift with about 4 percent zoom; no shake; both picture and narration remain at 1.15x.',
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2))
