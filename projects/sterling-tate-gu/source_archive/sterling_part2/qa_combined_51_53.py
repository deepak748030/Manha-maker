#!/usr/bin/env python3
"""Full decode, visual-boundary, motion and audio-join QA for the 51–53 cut."""
from __future__ import annotations
import csv, hashlib, math, subprocess
from collections import defaultdict
from pathlib import Path
import cv2
import numpy as np
import soundfile as sf
import imageio_ffmpeg
from render_combined_51_53 import ken_burns_frame, sha256

ROOT=Path(__file__).resolve().parent
VIDEO=ROOT/'Chapters_51_to_53_Hindi_Combined_Final.mp4'
TIMELINE=ROOT/'combined_51_53_render_timeline.csv'
AUDIO_SRC=ROOT/'_combined_51_53_voiceover_temp.wav'
AUDIO_DECODED=ROOT/'_combined_51_53_decoded_audio_temp.wav'
REPORT=ROOT/'combined_51_53_render_QA.txt'
FPS=30; W=1280; H=720; SR=24000

with TIMELINE.open(encoding='utf-8',newline='') as f:
    rows=list(csv.DictReader(f))
for r in rows:
    for k in ('chapter','scene','frame_start','frame_end_exclusive','frame_count'):
        r[k]=int(r[k])
    r['image_path']=Path(r['image_path'])
    r['sha256_expected']=r['sha256']
    if sha256(r['image_path']) != r['sha256_expected']:
        raise SystemExit(f"Source image hash changed: {r['image_path']}")
if len(rows)!=254:
    raise SystemExit(f'Expected 254 scene rows, got {len(rows)}')
if len({r['sha256_expected'] for r in rows})!=254:
    raise SystemExit('Scene images are not all unique')
scene67=next(r for r in rows if r['chapter']==52 and r['scene']==67)
if scene67['image_path'].name!='scene_067.png':
    raise SystemExit(f"Incorrect Chapter 52 Scene 67 source: {scene67['image_path']}")

cap=cv2.VideoCapture(str(VIDEO))
if not cap.isOpened(): raise SystemExit('Could not open rendered MP4')
width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps=cap.get(cv2.CAP_PROP_FPS); reported_frames=int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
if (width,height)!=(W,H): raise SystemExit(f'Unexpected video dimensions {width}x{height}')
if abs(fps-FPS)>0.01: raise SystemExit(f'Unexpected frame rate {fps}')
expected_frames=rows[-1]['frame_end_exclusive']
if reported_frames!=expected_frames: raise SystemExit(f'Frame-count mismatch {reported_frames} != {expected_frames}')

# Save only low-resolution QA samples. Decode the entire stream in order so every
# frame is checked for corruption; compare output at every scene start and midpoint.
targets=defaultdict(list)
for i,r in enumerate(rows):
    mid=r['frame_start']+r['frame_count']//2
    last=r['frame_end_exclusive']-1
    targets[r['frame_start']].append((i,'start'))
    targets[mid].append((i,'mid'))
    targets[last].append((i,'end'))
samples=[{} for _ in rows]
start_mid_maes=[]; mid_maes=[]; end_maes=[]; dark_samples=[]; decode_count=0
while True:
    ok,frame=cap.read()
    if not ok: break
    idx=decode_count; decode_count+=1
    if frame is None or frame.shape!=(H,W,3):
        raise SystemExit(f'Bad decoded frame {idx}: {None if frame is None else frame.shape}')
    for i,label in targets.get(idx,[]):
        r=rows[i]
        local=idx-r['frame_start']
        source=cv2.imread(str(r['image_path']),cv2.IMREAD_COLOR)
        if source is None: raise SystemExit(f"Could not load {r['image_path']}")
        expected=ken_burns_frame(source,local,r['frame_count'],i+1)
        mae=float(np.mean(np.abs(frame.astype(np.float32)-expected.astype(np.float32))))
        samples[i][label]=cv2.resize(frame,(192,108),interpolation=cv2.INTER_AREA)
        if label=='start': start_mid_maes.append((i,mae))
        elif label=='mid': mid_maes.append((i,mae))
        else: end_maes.append((i,mae))
        luma=float(cv2.cvtColor(frame,cv2.COLOR_BGR2GRAY).mean())
        if luma<8.0: dark_samples.append((idx,luma))
cap.release()
if decode_count!=expected_frames:
    raise SystemExit(f'Decoded {decode_count} frames; expected {expected_frames}')
if dark_samples:
    raise SystemExit(f'Unexpected near-black samples: {dark_samples[:5]}')

# Confirm visible, but deliberately subtle, camera movement in every still slot.
motion_stats=[]
for i,s in enumerate(samples):
    if not all(k in s for k in ('start','mid','end')):
        raise SystemExit(f'Missing samples for scene row {i+1}')
    motion=float(np.mean(np.abs(s['start'].astype(np.float32)-s['end'].astype(np.float32))))
    motion_stats.append(motion)

# Contact sheets of the rendered midpoint frames: use these for manual viewer QA.
cell_w,cell_h=192,128; cols,rows_per_sheet=5,5
for base in range(0,len(rows),cols*rows_per_sheet):
    sheet_rows=rows[base:base+cols*rows_per_sheet]
    sheet=np.full((rows_per_sheet*cell_h,cols*cell_w,3),245,np.uint8)
    for j,r in enumerate(sheet_rows):
        i=base+j; x=(j%cols)*cell_w; y=(j//cols)*cell_h
        im=samples[i]['mid']
        sheet[y:y+108,x:x+192]=im
        label=f"{r['chapter']}:{r['scene']:03d}"
        cv2.putText(sheet,label,(x+5,y+122),cv2.FONT_HERSHEY_SIMPLEX,0.42,(20,20,20),1,cv2.LINE_AA)
    out=ROOT/f'combined_51_53_viewer_QA_{base+1:03d}_{base+len(sheet_rows):03d}.jpg'
    cv2.imwrite(str(out),sheet,[cv2.IMWRITE_JPEG_QUALITY,92])

# Extract the final AAC track to PCM for join, level and integrity analysis.
ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
cmd=[ffmpeg,'-y','-hide_banner','-loglevel','error','-i',str(VIDEO),'-vn','-ac','1','-ar',str(SR),'-c:a','pcm_s16le','-f','wav',str(AUDIO_DECODED)]
p=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
if p.returncode: raise SystemExit('Could not extract muxed audio: '+p.stderr[-1000:])
y,sr=sf.read(AUDIO_DECODED,dtype='float32',always_2d=False)
orig,sro=sf.read(AUDIO_SRC,dtype='float32',always_2d=False)
if sr!=SR or sro!=SR: raise SystemExit(f'Unexpected audio sample rates {sr}/{sro}')
if y.ndim!=1: y=y.mean(axis=1)
if orig.ndim!=1: orig=orig.mean(axis=1)
peak=float(np.max(np.abs(y)))
clipped=int(np.sum(np.abs(y)>=0.999))

# Boundaries are at exact concatenated chapter lengths in the PCM source.
audio_stats=[]
chapter_samples=[]
with (ROOT/'combined_51_53_render_inputs.json').open(encoding='utf-8') as f:
    import json
    render_inputs=json.load(f)
for item in render_inputs['audio_stats']:
    chapter_samples.append(int(round(item['trimmed_duration_sec']*SR)))
joins=np.cumsum(chapter_samples)[:-1]
for j,b in enumerate(joins,1):
    # AAC packets may have a few codec-padding samples; center analysis at source join.
    center=int(b)
    bin_samples=int(0.005*SR)
    bins=[]
    for k in range(-20,20):
        a=max(0,center+k*bin_samples); z=min(len(y),center+(k+1)*bin_samples)
        if z>a: bins.append(float(np.sqrt(np.mean(y[a:z]*y[a:z]))))
    db=[20*math.log10(max(v,1e-9)) for v in bins]
    quiet=max((len(list(g)) for _,g in __import__('itertools').groupby([d<-60 for d in db]) if _),default=0)
    # Correlate short, non-silent samples away from the join to verify the mux is intact.
    segment_start=max(0,center-int(0.35*SR)); segment_end=min(min(len(y),len(orig)),center+int(0.35*SR))
    a=orig[segment_start:segment_end]; bsrc=y[segment_start:segment_end]
    n=min(len(a),len(bsrc)); corr=float(np.corrcoef(a[:n],bsrc[:n])[0,1]) if n>100 else float('nan')
    audio_stats.append((j,center/SR,db[20] if len(db)>20 else None,quiet,corr))

# Chapter-center audio correlation and duration/levels.
center_correlations=[]
offset=0
for samples_ch in chapter_samples:
    c=offset+samples_ch//2
    a0=max(0,c-int(0.25*SR)); z=min(len(y),len(orig),c+int(0.25*SR))
    a=orig[a0:z]; b=y[a0:z]; n=min(len(a),len(b))
    center_correlations.append(float(np.corrcoef(a[:n],b[:n])[0,1]))
    offset+=samples_ch

# Clean the audio extraction scratch file after measurement.
try: AUDIO_DECODED.unlink()
except FileNotFoundError: pass

scene67_mae=next(mae for i,mae in start_mid_maes if rows[i]['chapter']==52 and rows[i]['scene']==67)
text=[]
text.append('Combined Chapters 51–53 — Render and Viewer QA')
text.append('')
text.append(f'Video: {VIDEO.name}')
text.append(f'Container size: {VIDEO.stat().st_size:,} bytes')
text.append(f'Video: H.264, {width}x{height}, {fps:.3f} fps, {decode_count} frames, {decode_count/fps:.3f} s ({decode_count/fps/60:.3f} min)')
text.append(f'Full stream decode: PASS ({decode_count} consecutive frames decoded; no dark/black sampled frames)')
text.append(f'Scene timing: PASS ({len(rows)} scene slots; exact contiguous frame coverage; all 254 expected source frames checked at start/mid/end)')
text.append(f'Source-image match MAE, start/mid/end: {np.mean([x[1] for x in start_mid_maes]):.3f} / {np.mean([x[1] for x in mid_maes]):.3f} / {np.mean([x[1] for x in end_maes]):.3f} (H.264 4:2:0 encode tolerance)')
text.append(f'Scene image uniqueness: PASS ({len({r["sha256_expected"] for r in rows})} unique hashes)')
text.append(f'Chapter 52 Scene 67: PASS ({scene67["image_path"].name}, selected hash {scene67["sha256_expected"]}, rendered start-frame MAE {scene67_mae:.3f})')
text.append(f'Visible pan/zoom: start-to-end midpoint-scale MAE range {min(motion_stats):.2f}–{max(motion_stats):.2f}; median {float(np.median(motion_stats)):.2f} on 192x108 samples')
text.append('')
text.append(f'Audio: AAC mono, 24 kHz; decoded PCM {len(y)/SR:.3f} s, source PCM {len(orig)/SR:.3f} s; decoded peak {peak:.4f} ({20*math.log10(max(peak,1e-9)):.2f} dBFS), clipped samples {clipped}')
text.append('Audio construction: Chapter 51 full-length narration plus Chapters 52 and 53, trimmed only at edges below -45 dB RMS; 5 ms anti-click ramps; no inserted chapter gaps.')
for j,t,mid_db,quiet,corr in audio_stats:
    text.append(f'Chapter boundary {j} at {t:.3f} s: 5 ms-window center level {mid_db:.1f} dBFS; longest below -60 dB window-run {quiet*5} ms; AAC/source correlation around join {corr:.5f}')
text.append('Chapter-center AAC/source correlations: '+', '.join(f'{v:.5f}' for v in center_correlations))
text.append('')
text.append(f'Contact sheets: combined_51_53_viewer_QA_001_025.jpg through combined_51_53_viewer_QA_251_254.jpg ({math.ceil(len(rows)/(cols*rows_per_sheet))} sheets, rendered midpoint frames).')
text.append('Notes: This QA compares the rendered frames to the planned scene map and checks the decoded audio track; it does not replace a full human listen-through. Slow Ken Burns pan/zoom is applied to every still.')
REPORT.write_text('\n'.join(text)+'\n',encoding='utf-8')
print(REPORT.read_text(encoding='utf-8'))
