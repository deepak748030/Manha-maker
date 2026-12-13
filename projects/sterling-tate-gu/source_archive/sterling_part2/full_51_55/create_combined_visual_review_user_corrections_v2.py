#!/usr/bin/env python3
"""Extract one midpoint per scene and near-boundary frames for a combined-video visual pass."""
from __future__ import annotations
import json
import math
import shutil
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

BASE = Path('/home/user/output/sterling_part2')
ROOT = BASE / 'full_51_55'
VIDEO = ROOT / 'Chapters_51-55_Hindi_Full_1080p_1.15x_UserCorrections_v2.mp4'
TIMING_FILES = [
    BASE/'ch051/rebuild_54style/chapter51_scene_timing_user_feedback.json',
    BASE/'ch052/rebuild_54style/chapter52_scene_timing.json',
    BASE/'ch053/rebuild_54style/chapter53_scene_timing_user_feedback.json',
    BASE/'ch054/chapter54_scene_timing.json',
    BASE/'ch055/chapter55_scene_timing.json',
]
FPS = 25
SPEED = 1.15
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
FRAME_DIR = ROOT / 'visual_review_frames_user_corrections_v2'
FRAME_DIR.mkdir(parents=True, exist_ok=True)
for old in FRAME_DIR.glob('sample_*.jpg'):
    old.unlink()

# Collect exact scene midpoints from the existing chapter beat schedules, then map them
# through the same 1.15x timeline used by the final render.
scene_samples = []
chapter_duration = {}
chapter_offset_source = 0.0
for expected_ch, timing_path in zip([51, 52, 53, 54, 55], TIMING_FILES):
    timing = json.loads(timing_path.read_text(encoding='utf-8'))
    if int(timing['chapter']) != expected_ch:
        raise RuntimeError(f'Unexpected chapter in {timing_path}: {timing.get("chapter")}')
    beats = timing['beats']
    if not beats:
        raise RuntimeError(f'No beats in {timing_path}')
    prev_end = 0.0
    for beat in beats:
        start = float(beat['start_seconds'])
        end = float(beat['end_seconds'])
        if abs(start-prev_end) > 0.03 or end <= start:
            raise RuntimeError(f'Non-contiguous beat timing in chapter {expected_ch}: {beat}')
        prev_end = end
        midpoint_source = chapter_offset_source + (start+end)/2
        output_seconds = midpoint_source/SPEED
        scene_id = str(beat['scene']).replace('scene_', '')
        scene_samples.append({
            'kind': 'scene', 'chapter': expected_ch, 'scene': scene_id,
            'source_midpoint_seconds': round(midpoint_source, 6),
            'output_time_seconds': round(output_seconds, 6),
            'frame_index': round(output_seconds*FPS),
        })
    chapter_duration[expected_ch] = prev_end
    chapter_offset_source += prev_end

if len(scene_samples) != 160:
    raise RuntimeError(f'Expected 160 scene samples, got {len(scene_samples)}')

# Include the opening, ending, and four views around each inter-chapter join.
transition_samples = [
    {'kind': 'endpoint', 'label': 'Opening', 'output_time_seconds': 0.12, 'frame_index': round(0.12*FPS)},
    {'kind': 'endpoint', 'label': 'Final frame', 'output_time_seconds': 1483.84, 'frame_index': round(1483.84*FPS)},
]
source_boundary = 0.0
for ch in [51, 52, 53, 54]:
    source_boundary += chapter_duration[ch]
    b = source_boundary/SPEED
    for offset, position in [(-0.48, 'before cut'), (-0.04, 'last-side'), (0.04, 'first-side'), (0.48, 'after cut')]:
        t = b+offset
        transition_samples.append({
            'kind': 'chapter_join', 'label': f'Ch{ch}→{ch+1} {position}',
            'boundary_seconds': round(b, 6), 'output_time_seconds': round(t, 6),
            'frame_index': round(t*FPS),
        })

samples = scene_samples + transition_samples
for s in samples:
    s['frame_index'] = max(0, s['frame_index'])
# Merge targets that round to the same CFR frame; all labels still point to one extracted image.
# Decode sequentially once, saving only the requested frames. This avoids creating a very
# large filter expression or doing one expensive random seek per sample.
import cv2
unique_indices = sorted({s['frame_index'] for s in samples})
cap = cv2.VideoCapture(str(VIDEO), cv2.CAP_FFMPEG)
if not cap.isOpened():
    raise RuntimeError(f'OpenCV could not open {VIDEO}')
index_to_file = {}
targets = set(unique_indices)
frame_idx = 0
while frame_idx <= unique_indices[-1]:
    ok, frame = cap.read()
    if not ok:
        cap.release()
        raise RuntimeError(f'Video decode stopped at frame {frame_idx}, wanted through {unique_indices[-1]}')
    if frame_idx in targets:
        resized = cv2.resize(frame, (400, 225), interpolation=cv2.INTER_AREA)
        path = FRAME_DIR/f'sample_{frame_idx:05d}.jpg'
        if not cv2.imwrite(str(path), resized, [int(cv2.IMWRITE_JPEG_QUALITY), 92]):
            cap.release()
            raise RuntimeError(f'Could not write {path}')
        index_to_file[frame_idx] = path
    frame_idx += 1
cap.release()
if sorted(index_to_file) != unique_indices:
    raise RuntimeError(f'Expected {len(unique_indices)} extracted frames, got {len(index_to_file)}')

# Use one captioned sheet per 24 consecutive scenes (4 columns by 6 rows).
font_path = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
font = ImageFont.truetype(font_path, 16) if Path(font_path).exists() else ImageFont.load_default()
cell_w, image_h, caption_h, cols, rows = 400, 225, 28, 4, 6
margin, gap = 12, 8
cell_h = caption_h+image_h
scene_sheets = []
for page, start in enumerate(range(0, len(scene_samples), cols*rows), 1):
    group = scene_samples[start:start+cols*rows]
    width = margin*2 + cols*cell_w + (cols-1)*gap
    height = margin*2 + rows*cell_h + (rows-1)*gap
    sheet = Image.new('RGB', (width, height), '#20242a')
    draw = ImageDraw.Draw(sheet)
    for i, s in enumerate(group):
        x = margin + (i%cols)*(cell_w+gap)
        y = margin + (i//cols)*(cell_h+gap)
        caption = f"Ch{s['chapter']}  Scene {s['scene']}   {s['output_time_seconds']:.2f}s"
        draw.text((x+4, y+5), caption, font=font, fill='white')
        im = Image.open(index_to_file[s['frame_index']]).convert('RGB')
        sheet.paste(im, (x, y+caption_h))
        draw.rectangle((x, y+caption_h, x+cell_w-1, y+caption_h+image_h-1), outline='#87909b', width=1)
    out = ROOT/f'combined_scene_review_user_corrections_v2_{page:02d}.jpg'
    sheet.save(out, quality=88, optimize=True)
    scene_sheets.append(str(out))

# A larger grid isolates the four chapter joins and both endpoints.
join_items = transition_samples
cols2, rows2 = 3, math.ceil(len(join_items)/3)
cellw2, imh2, caph2 = 480, 270, 30
w2 = margin*2+cols2*cellw2+(cols2-1)*gap
h2 = margin*2+rows2*(imh2+caph2)+(rows2-1)*gap
join_sheet = Image.new('RGB', (w2, h2), '#20242a')
draw = ImageDraw.Draw(join_sheet)
for i, s in enumerate(join_items):
    x = margin+(i%cols2)*(cellw2+gap)
    y = margin+(i//cols2)*(imh2+caph2+gap)
    draw.text((x+4,y+6), f"{s['label']}  {s['output_time_seconds']:.2f}s", font=font, fill='white')
    im = Image.open(index_to_file[s['frame_index']]).convert('RGB').resize((cellw2,imh2), Image.Resampling.LANCZOS)
    join_sheet.paste(im,(x,y+caph2))
    draw.rectangle((x,y+caph2,x+cellw2-1,y+caph2+imh2-1),outline='#87909b',width=1)
join_path = ROOT/'combined_chapter_joins_review_user_corrections_v2.jpg'
join_sheet.save(join_path,quality=90,optimize=True)

summary = {
    'video': str(VIDEO), 'sample_count': len(scene_samples),
    'chapters': [51,52,53,54,55], 'fps': FPS, 'speed': SPEED,
    'scene_sample_method': 'one frame at the scheduled midpoint of every scene after 1.15x timeline mapping',
    'scene_review_sheets': scene_sheets,
    'join_sample_count': len(join_items), 'join_review_sheet': str(join_path),
    'unique_extracted_frame_count': len(unique_indices),
}
(ROOT/'combined_visual_review_manifest_user_corrections_v2.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print(json.dumps(summary,ensure_ascii=False,indent=2))
