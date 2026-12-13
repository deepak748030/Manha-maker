#!/usr/bin/env python3
"""Assemble the fresh Chapter 53 beat media and verify the resulting MP4."""
from __future__ import annotations
import json
import re
import subprocess
from pathlib import Path
import imageio_ffmpeg

ROOT = Path('/home/user/output/sterling_part2/ch053/rebuild_54style')
BEATS_FILE = ROOT / 'chapter53_beats.json'
VIDEO_FILE = ROOT / 'Chapter_53_Hindi_Rebuild_UserCorrections.mp4'
TIMING_FILE = ROOT / 'chapter53_scene_timing_user_feedback.json'
QA_FILE = ROOT / 'chapter53_QA_report_user_feedback.json'
IMAGE_LIST = ROOT / 'chapter53_images_user_feedback.ffconcat'
AUDIO_LIST = ROOT / 'chapter53_audio_user_feedback.ffconcat'
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FPS = 25

beats_doc = json.loads(BEATS_FILE.read_text(encoding='utf-8'))
beats = beats_doc['beats']
assert len(beats) == 45, f"Expected 45 beats, got {len(beats)}"


def duration_from_ffmpeg(path: Path) -> float:
    proc = subprocess.run(
        [FFMPEG, '-hide_banner', '-i', str(path), '-f', 'null', '-'],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    )
    text = proc.stderr
    match = re.search(r'Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)', text)
    if not match:
        raise RuntimeError(f"Could not read duration for {path}: {text[-1000:]}")
    hh, mm, ss = match.groups()
    return int(hh) * 3600 + int(mm) * 60 + float(ss)


rows = []
for beat in beats:
    scene = beat['scene']
    image = ROOT / 'frames' / f'scene_{scene}.png'
    audio = ROOT / 'audio_segments' / f'scene_{scene}.mp3'
    if not image.is_file() or image.stat().st_size == 0:
        raise FileNotFoundError(f'Missing/empty image: {image}')
    if not audio.is_file() or audio.stat().st_size == 0:
        raise FileNotFoundError(f'Missing/empty narration: {audio}')
    audio_duration = duration_from_ffmpeg(audio)
    image_hold = round(audio_duration * FPS) / FPS
    if abs(image_hold - audio_duration) > 0.0201:
        raise RuntimeError(f'Scene {scene}: duration cannot align to {FPS} fps: {audio_duration}')
    rows.append({
        'scene': scene,
        'text': beat['text'],
        'image_file': str(image),
        'audio_file': str(audio),
        'audio_duration_seconds': round(audio_duration, 6),
        'duration_seconds': round(image_hold, 6),
    })

# FFconcat image durations create variable beat-matched holds. The final image is
# repeated once because the concat demuxer needs a following entry to honor its hold.
image_lines = ['ffconcat version 1.0']
for row in rows:
    image_lines.extend([
        f"file '{row['image_file']}'",
        f"duration {row['duration_seconds']:.6f}",
    ])
image_lines.append(f"file '{rows[-1]['image_file']}'")
IMAGE_LIST.write_text('\n'.join(image_lines) + '\n', encoding='utf-8')

AUDIO_LIST.write_text(
    'ffconcat version 1.0\n' + ''.join(f"file '{row['audio_file']}'\n" for row in rows),
    encoding='utf-8',
)

cursor = 0.0
for row in rows:
    row['start_seconds'] = round(cursor, 6)
    cursor += row['duration_seconds']
    row['end_seconds'] = round(cursor, 6)

TOTAL = cursor
TIMING_FILE.write_text(json.dumps({
    'chapter': 53,
    'timing_method': 'Each fresh image holds for the measured duration of its matching fresh voice-10 narration beat; variable cuts, no fixed interval.',
    'fps': FPS,
    'total_duration_seconds': round(TOTAL, 6),
    'scene_count': len(rows),
    'beats': rows,
}, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')

cmd = [
    FFMPEG, '-hide_banner', '-y',
    '-f', 'concat', '-safe', '0', '-i', str(IMAGE_LIST),
    '-f', 'concat', '-safe', '0', '-i', str(AUDIO_LIST),
    '-map', '0:v:0', '-map', '1:a:0',
    '-vf', 'scale=1280:720:flags=lanczos,setsar=1,fps=25',
    '-c:v', 'libx264', '-preset', 'faster', '-crf', '20', '-pix_fmt', 'yuv420p',
    '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2', '-fps_mode', 'cfr', '-r', str(FPS),
    '-t', f'{TOTAL:.6f}', '-movflags', '+faststart', str(VIDEO_FILE),
]
run = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
if run.returncode:
    raise RuntimeError(f"FFmpeg assembly failed ({run.returncode}):\n{run.stderr[-5000:]}")

# Full decode is the primary corruption check. The same pass reports the output streams.
decode = subprocess.run(
    [FFMPEG, '-hide_banner', '-v', 'error', '-i', str(VIDEO_FILE), '-f', 'null', '-'],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
)
if decode.returncode or decode.stderr.strip():
    raise RuntimeError(f"Full-decode QA failed ({decode.returncode}): {decode.stderr[-3000:]}")

info = subprocess.run(
    [FFMPEG, '-hide_banner', '-i', str(VIDEO_FILE), '-f', 'null', '-'],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
)
info_text = info.stderr
container_match = re.search(r'Duration:\s*(\d+):(\d+):(\d+(?:\.\d+)?)', info_text)
if not container_match:
    raise RuntimeError(f'Could not parse output container duration: {info_text[-2000:]}')
hh, mm, ss = container_match.groups()
container_duration = int(hh) * 3600 + int(mm) * 60 + float(ss)
video_stream = next((line.strip() for line in info_text.splitlines() if 'Video:' in line), '')
audio_stream = next((line.strip() for line in info_text.splitlines() if 'Audio:' in line), '')

# Count decoded video frames at 25 fps to confirm output duration and verify no black tail.
frame_run = subprocess.run(
    [FFMPEG, '-hide_banner', '-i', str(VIDEO_FILE), '-map', '0:v:0', '-an', '-f', 'null', '-'],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
)
frame_counts = re.findall(r'frame=\s*(\d+)', frame_run.stderr)
frame_count = int(frame_counts[-1]) if frame_counts else None
video_duration = frame_count / FPS if frame_count is not None else None

# Decode final AAC to PCM and count samples without writing an intermediate audio file.
pcm = subprocess.Popen(
    [FFMPEG, '-hide_banner', '-v', 'error', '-i', str(VIDEO_FILE), '-map', '0:a:0',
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
return_code = pcm.wait()
if return_code:
    raise RuntimeError(f'Audio sample-count decode failed: {pcm_stderr[-2000:]}')
audio_duration = byte_count / (48000 * 2 * 2)

if frame_count is None:
    raise RuntimeError('Could not count output video frames')
if abs(video_duration - TOTAL) > 0.041:
    raise RuntimeError(f'Video frame duration {video_duration:.3f}s differs from target {TOTAL:.3f}s')
if abs(audio_duration - TOTAL) > 0.10:
    raise RuntimeError(f'Audio decode duration {audio_duration:.3f}s differs from target {TOTAL:.3f}s')

report = {
    'chapter': 53,
    'result': 'PASS',
    'video': str(VIDEO_FILE),
    'video_bytes': VIDEO_FILE.stat().st_size,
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
    'variable_holds_seconds': [row['duration_seconds'] for row in rows],
    'final_frame_padding_seconds': 0.0,
}
QA_FILE.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps(report, ensure_ascii=False, indent=2))
