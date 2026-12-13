#!/usr/bin/env python3
"""Rebuild corrected Chapter 54 frames against the existing narration timing."""
from __future__ import annotations
import json
import re
import subprocess
from pathlib import Path
import imageio_ffmpeg

ROOT = Path('/home/user/output/sterling_part2/ch054')
TIMING = ROOT / 'chapter54_scene_timing.json'
WORK = ROOT / 'regen_user_feedback'
VIDEO = ROOT / 'Chapter_54_Hindi_Final_UserCorrections.mp4'
REPORT = ROOT / 'chapter54_QA_report_user_feedback.json'
IMAGE_LIST = WORK / 'chapter54_images_user_feedback.ffconcat'
AUDIO_LIST = WORK / 'chapter54_audio_user_feedback.ffconcat'
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 25

meta = json.loads(TIMING.read_text(encoding='utf-8'))
beats = meta['beats']
assert len(beats) == 22, f'Expected 22 Chapter 54 beats, found {len(beats)}'
rows = []
for beat in beats:
    scene_num = beat['scene'].split('_')[-1]
    image = WORK / 'frames_canvas' / f'scene_{scene_num}.png'
    audio = ROOT / 'audio_segments' / f'scene_{scene_num}.mp3'
    if not image.is_file() or image.stat().st_size == 0:
        raise FileNotFoundError(image)
    if not audio.is_file() or audio.stat().st_size == 0:
        raise FileNotFoundError(audio)
    rows.append((scene_num, image, audio, float(beat['duration_seconds'])))

WORK.mkdir(parents=True, exist_ok=True)
img_lines = ['ffconcat version 1.0']
for scene, image, _audio, duration in rows:
    img_lines += [f"file '{image}'", f'duration {duration:.6f}']
img_lines.append(f"file '{rows[-1][1]}'")
IMAGE_LIST.write_text('\n'.join(img_lines) + '\n', encoding='utf-8')
AUDIO_LIST.write_text('ffconcat version 1.0\n' + ''.join(f"file '{audio}'\n" for _scene, _image, audio, _duration in rows), encoding='utf-8')
TOTAL = float(meta['total_duration_seconds'])

cmd = [
    FFMPEG, '-hide_banner', '-y',
    '-f', 'concat', '-safe', '0', '-i', str(IMAGE_LIST),
    '-f', 'concat', '-safe', '0', '-i', str(AUDIO_LIST),
    '-map', '0:v:0', '-map', '1:a:0',
    '-vf', 'scale=1280:720:flags=lanczos,setsar=1,fps=25',
    '-c:v', 'libx264', '-preset', 'faster', '-crf', '20', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-fps_mode', 'cfr', '-r', '25',
    '-t', f'{TOTAL:.6f}', '-movflags', '+faststart', str(VIDEO),
]
run = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
if run.returncode:
    raise RuntimeError(f'Chapter 54 assembly failed ({run.returncode}):\n{run.stderr[-6000:]}')

dec = subprocess.run([FFMPEG, '-hide_banner', '-v', 'error', '-i', str(VIDEO), '-f', 'null', '-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
if dec.returncode or dec.stderr.strip():
    raise RuntimeError(f'Full-decode QA failed: {dec.stderr[-3000:]}')
info = subprocess.run([FFMPEG, '-hide_banner', '-i', str(VIDEO), '-f', 'null', '-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
text = info.stderr
m = re.search(r'Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)', text)
if not m: raise RuntimeError('Could not parse container duration')
hh, mm, ss = m.groups()
container_duration = int(hh)*3600 + int(mm)*60 + float(ss)
video_stream = next((x.strip() for x in text.splitlines() if 'Video:' in x), '')
audio_stream = next((x.strip() for x in text.splitlines() if 'Audio:' in x), '')
frames_run = subprocess.run([FFMPEG, '-hide_banner', '-i', str(VIDEO), '-map', '0:v:0', '-an', '-f', 'null', '-'], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
frames = re.findall(r'frame=\s*(\d+)', frames_run.stderr)
frame_count = int(frames[-1]) if frames else None
video_duration = frame_count / FPS if frame_count else None
if frame_count is None or abs(video_duration - TOTAL) > 0.041:
    raise RuntimeError(f'Frame-duration check failed: {video_duration} vs {TOTAL}')

pcm = subprocess.Popen([FFMPEG, '-hide_banner', '-v', 'error', '-i', str(VIDEO), '-map', '0:a:0', '-ac', '2', '-ar', '48000', '-f', 's16le', '-acodec', 'pcm_s16le', 'pipe:1'], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
byte_count = 0
assert pcm.stdout is not None
while True:
    block = pcm.stdout.read(1024*1024)
    if not block: break
    byte_count += len(block)
err = pcm.stderr.read().decode('utf-8', errors='replace') if pcm.stderr else ''
code = pcm.wait()
if code: raise RuntimeError(f'Audio decode failed: {err[-2000:]}')
audio_duration = byte_count / (48000*2*2)
if abs(audio_duration - TOTAL) > 0.10:
    raise RuntimeError(f'Audio duration {audio_duration:.3f}s differs from {TOTAL:.3f}s')
if '1280x720' not in video_stream:
    raise RuntimeError(f'Unexpected video format: {video_stream}')

report = {
    'chapter': 54,
    'result': 'PASS',
    'video': str(VIDEO),
    'video_bytes': VIDEO.stat().st_size,
    'target_duration_seconds': round(TOTAL, 6),
    'container_duration_seconds': round(container_duration, 6),
    'video_frame_count': frame_count,
    'video_fps': FPS,
    'video_duration_seconds': round(video_duration, 6),
    'decoded_audio_duration_seconds': round(audio_duration, 6),
    'scene_count': len(rows),
    'video_stream': video_stream,
    'audio_stream': audio_stream,
    'full_decode': 'PASS',
    'changed_scenes': ['001','010','011','012','013','014','018'],
}
REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2))
