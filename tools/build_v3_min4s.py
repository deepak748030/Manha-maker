#!/usr/bin/env python3
"""CH01 V3 rebuild with user's MIN-4s-PER-IMAGE rule.
Sentences grouped into visual units >=4s (starting at sentence boundaries); unit images distributed equally,
each holding >=4s. Total narration timeline unchanged. Zero image repeats. --allow-long-dwell never."""
import json, subprocess, os, re, imageio_ffmpeg
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
ROOT = "projects/richest-man-divine-grade-reconstruct-system"
V3 = f"{ROOT}/production/V3_COMBINED"
plan = json.load(open(f"{V3}/ch01_v3_sync_plan.json", encoding="utf-8"))["plan"]
IMG_DIR = f"{V3}/03_IMAGES"; AUD = f"{V3}/04_AUDIO"; OUT = f"{ROOT}/outputs/final"
CLIPS = f"{V3}/05_BUILD/clips4s"; os.makedirs(CLIPS, exist_ok=True)
W, H, FPS = 1920, 1080, 25; MIN_HOLD = 4.0

for p in plan:
    if p["sentence"] == "S053": p["images"] = ["CH01V3_S056", "CH01V3_S082"]
    if p["sentence"] == "S077": p["images"] = ["CH01V3_S081", "CH01V3_S083"]
# min-duration repair of sentence windows (same as before, keeps audio alignment ~exact)
MIN_S = 1.2
for idx, p in enumerate(plan):
    if p["dur"] < MIN_S:
        need = MIN_S - p["dur"]
        for j in (idx-1, idx+1):
            q = plan[j] if 0 <= j < len(plan) else None
            if q and q["beat"] == p["beat"] and q["dur"] > MIN_S + 0.3:
                take = min(need, q["dur"] - MIN_S - 0.2)
                if j < idx: q["gend"] = round(q["gend"]-take,3); p["gstart"] = round(p["gstart"]-take,3)
                else: q["gstart"] = round(q["gstart"]+take,3); p["gend"] = round(p["gend"]+take,3)
                q["dur"] = round(q["gend"]-q["gstart"],3); p["dur"] = round(p["gend"]-p["gstart"],3)
                need = MIN_S - p["dur"]
                if need <= 0.01: break
# GROUP sentences into visual units >= MIN_HOLD (starting at sentence boundaries)
units = []
cur = None
for p in plan:
    if cur is None:
        cur = {"start": p["gstart"], "end": p["gend"], "sentences": [p]}
    else:
        cur["end"] = p["gend"]; cur["sentences"].append(p)
    if cur["end"] - cur["start"] >= MIN_HOLD:
        units.append(cur); cur = None
if cur is not None:
    if units:
        units[-1]["end"] = cur["end"]; units[-1]["sentences"].extend(cur["sentences"])
    else:
        units.append(cur)
# build shots: distribute unit images equally, each >= MIN_HOLD
shots = []
for u in units:
    D = u["end"] - u["start"]
    imgs = []
    for p in u["sentences"]:
        for im in p["images"]:
            if im not in imgs: imgs.append(im)
    K = len(imgs)
    if D / K < MIN_HOLD:
        K = max(1, int(D // MIN_HOLD))
    seg = D / K
    for k in range(K):
        s = u["start"] + k*seg
        shots.append({"image": f"{IMG_DIR}/{imgs[k]}.png", "start": round(s,3), "end": round(s+seg,3), "dur": round(seg,3)})
total = round(plan[-1]["gend"],3)
print(f"UNITS: {len(units)} | SHOTS: {len(shots)} | TOTAL: {total}s = {total/60:.2f}min | min hold: {min(s['dur'] for s in shots):.2f}s | max hold: {max(s['dur'] for s in shots):.2f}s")
assert total >= 408.84
assert min(s["dur"] for s in shots) >= MIN_HOLD - 0.01, "shot below 4s!"

def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    if p.returncode != 0: raise SystemExit("FAILED: " + " ".join(cmd)[:150] + "\n" + p.stderr[-600:])
    return p
def clip_frames(f):
    try:
        p = subprocess.run([FFMPEG, "-i", f, "-map", "0:v", "-progress", "pipe:1", "-f", "null", "-"], capture_output=True, text=True)
        fr = re.findall(r"frame=(\d+)", p.stdout); return int(fr[-1]) if fr else -1
    except Exception: return -1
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
        print(f"shot {i:03d} REUSED"); return clip
    run([FFMPEG, "-y", "-loop", "1", "-framerate", str(FPS), "-t", f"{hold+0.5:.3f}", "-i", shot["image"], "-vf", vf, "-frames:v", str(N), "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", clip])
    print(f"shot {i:03d} {shot['dur']:.2f}s rendered"); return clip
clips = [render(s, i) for i, s in enumerate(shots)]
lst = f"{CLIPS}/list.txt"
open(lst, "w").write("".join(f"file '{os.path.abspath(c)}'\n" for c in clips))
vid = f"{OUT}/ch01_v3_video_only.mp4"
run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid])
alst = f"{V3}/05_BUILD/audio_list.txt"
wav = f"{OUT}/ch01_v3_narration.wav"
vframes = clip_frames(vid); vdur = vframes / FPS
run([FFMPEG, "-y", "-i", wav, "-af", "apad", "-t", f"{vdur:.3f}", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", wav + ".trim.wav"])
os.replace(wav + ".trim.wav", wav)
final = f"{OUT}/ch01_v3_hindi_min4s.mp4"
run([FFMPEG, "-y", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", final])
print("FINAL:", final, "| video:", vdur, "| frames:", vframes)
