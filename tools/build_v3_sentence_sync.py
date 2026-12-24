#!/usr/bin/env python3
"""V3 sentence-exact synced build: every sentence's audio window shows its own unique image(s)."""
import json, subprocess, os, re

ROOT = "projects/richest-man-divine-grade-reconstruct-system"
V3 = f"{ROOT}/production/V3_COMBINED"
plan_doc = json.load(open(f"{V3}/ch01_v3_sync_plan.json", encoding="utf-8"))
plan = plan_doc["plan"]
IMG_DIR = f"{V3}/03_IMAGES"
AUD = f"{V3}/04_AUDIO"
OUT = f"{ROOT}/outputs/final"
CLIPS = f"{V3}/05_BUILD/clips"
os.makedirs(CLIPS, exist_ok=True); os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1920, 1080, 25
import imageio_ffmpeg
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()

for p in plan:
    if p["sentence"] == "S053": p["images"] = ["CH01V3_S056", "CH01V3_S082"]
    if p["sentence"] == "S077": p["images"] = ["CH01V3_S081", "CH01V3_S083"]
MIN_DUR = 1.2
for idx, p in enumerate(plan):
    if p["dur"] < MIN_DUR:
        need = MIN_DUR - p["dur"]
        for j in (idx-1, idx+1):
            q = plan[j] if 0 <= j < len(plan) else None
            if q and q["beat"] == p["beat"] and q["dur"] > MIN_DUR + 0.3:
                take = min(need, q["dur"] - MIN_DUR - 0.2)
                if j < idx: q["gend"] = round(q["gend"]-take,3); p["gstart"] = round(p["gstart"]-take,3)
                else: q["gstart"] = round(q["gstart"]+take,3); p["gend"] = round(p["gend"]+take,3)
                q["dur"] = round(q["gend"]-q["gstart"],3); p["dur"] = round(p["gend"]-p["gstart"],3)
                need = MIN_DUR - p["dur"]
                if need <= 0.01: break
shots = []
for p in plan:
    n = len(p["images"]); seg = p["dur"]/n
    if seg > 15.0:
        raise SystemExit(f"HOLD>15s: {p['sentence']} {seg:.2f}s with {n} images")
    for k, im in enumerate(p["images"]):
        s = p["gstart"] + k*seg; e = s + seg
        shots.append({"image": f"{IMG_DIR}/{im}.png", "start": round(s,3), "end": round(e,3), "dur": round(seg,3), "sentence": p["sentence"]})
total = round(plan[-1]["gend"],3)
print(f"SHOTS: {len(shots)} | TOTAL: {total}s = {total/60:.2f}min | max hold: {max(s['dur'] for s in shots):.2f}s")
assert total >= 408.84, "RUNTIME BELOW FLOOR"

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0:
        raise SystemExit("FAILED: " + " ".join(cmd)[:200] + "\n" + p.stderr[-800:])
    return p

def clip_frames(f):
    try:
        p = subprocess.run([FFMPEG, "-i", f, "-map", "0:v", "-progress", "pipe:1", "-f", "null", "-"], capture_output=True, text=True)
        fr = re.findall(r"frame=(\d+)", p.stdout)
        return int(fr[-1]) if fr else -1
    except Exception:
        return -1

def render(shot, i):
    N = max(1, round(shot["dur"] * FPS)); hold = N / FPS
    z0, z1 = (1.0, 1.06) if i % 2 == 0 else (1.06, 1.0)
    zexpr = f"{z0:.4f}+({z1-z0:.4f})*t/{max(hold,0.01):.3f}"
    bw, bh = W*2, H*2
    vf = (f"scale={bw}:{bh}:force_original_aspect_ratio=increase,crop={bw}:{bh},"
          f"scale=w='{bw}*({zexpr})':h='{bh}*({zexpr})':eval=frame,"
          f"crop={bw}:{bh}:x='(in_w-{bw})*0.5':y='(in_h-{bh})*0.45',"
          f"scale={W}:{H}:flags=lanczos,setsar=1")
    clip = f"{CLIPS}/shot_{i:03d}.mp4"
    if os.path.isfile(clip) and clip_frames(clip) == N:
        print(f"shot {i:03d} {shot['sentence']} REUSED"); return clip
    run([FFMPEG, "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{hold+0.5:.3f}",
         "-i", shot["image"], "-vf", vf, "-frames:v", str(N),
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", clip])
    print(f"shot {i:03d} {shot['sentence']} {N}f {hold:.2f}s rendered")
    return clip

clips = [render(s, i) for i, s in enumerate(shots)]
lst = f"{CLIPS}/list.txt"
open(lst, "w").write("".join(f"file '{os.path.abspath(c)}'\n" for c in clips))
vid = f"{OUT}/ch01_v3_video_only.mp4"
run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid])
alst = f"{V3}/05_BUILD/audio_list.txt"
beats = [f"{AUD}/CH01V3_B{b:02d}.mp3" for b in range(1,14)]
open(alst, "w").write("".join(f"file '{os.path.abspath(b)}'\n" for b in beats))
if plan[-1].get("tail_pad"):
    pad = plan[-1]["tail_pad"]
    run([FFMPEG, "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{pad:.3f}", "-c:a", "libmp3lame", "-q:a", "2", f"{AUD}/tail_pad.mp3"])
    open(alst, "a").write(f"file '{os.path.abspath(AUD+'/tail_pad.mp3')}'\n")
wav = f"{OUT}/ch01_v3_narration.wav"
run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", alst, "-ar", "48000", "-ac", "2", wav])
vframes = clip_frames(vid); vdur = vframes / FPS
run([FFMPEG, "-y", "-i", wav, "-af", "apad", "-t", f"{vdur:.3f}", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", wav + ".trim.wav"])
os.replace(wav + ".trim.wav", wav)
final = f"{OUT}/ch01_v3_hindi_sentence_sync.mp4"
run([FFMPEG, "-y", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", final])
print("FINAL:", final, "| video:", vdur, "| frames:", vframes)
