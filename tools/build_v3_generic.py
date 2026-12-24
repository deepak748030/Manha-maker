#!/usr/bin/env python3
"""Generic V3 sentence-synced build with MIN-4s-PER-IMAGE rule. Usage: build_v3_generic.py ch02"""
import json, subprocess, os, re, sys, imageio_ffmpeg
FFMPEG = imageio_ffmpeg.get_ffmpeg_exe()
CH = sys.argv[1]  # e.g. ch02
ROOT = "projects/richest-man-divine-grade-reconstruct-system"
V3 = f"{ROOT}/production/V3_COMBINED"
CHU = CH.upper()  # CH02
IMG_DIR = f"{V3}/03_IMAGES"; AUD = f"{V3}/04_AUDIO"; OUT = f"{ROOT}/outputs/final"
CLIPS = f"{V3}/05_BUILD/clips_{CH}"; os.makedirs(CLIPS, exist_ok=True); os.makedirs(OUT, exist_ok=True)
W, H, FPS = 1920, 1080, 25; MIN_HOLD = 4.0; FLOOR = 408.84
# sentence list from disk (source of truth) + image map
sents = []
for line in open(f"{V3}/02_SENTENCE_PLAN/{CH.lower()}_sentences.txt", encoding="utf-8").read().strip().split("\n"):
    m = re.match(r"S(\d+) \[b(\d+)\] (.*)", line)
    sents.append((int(m.group(1)), int(m.group(2)), m.group(3)))
MAP = json.load(open(f"{V3}/02_SENTENCE_PLAN/{CH.lower()}_sentence_image_map.json", encoding="utf-8"))["map"]
# measure narration beats
durs = {}
for i in range(1,14):
    f = f"{AUD}/{CHU}V3_B{i:02d}.mp3"
    out = subprocess.run(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",f],capture_output=True,text=True).stdout.strip()
    durs[i] = float(out)
tot_audio = round(sum(durs.values()),2)
print("audio durations:", durs); print("audio total:", tot_audio)
# sentence windows per beat via silencedetect (constrained greedy cuts, min_gap)
def pick_cuts(sils, n, dur, min_gap=0.7):
    cands = sorted(sils, key=lambda x:-x[2]); chosen = []
    for s,e,d in cands:
        if len(chosen) >= n-1: break
        t = e
        if t < 0.4 or t > dur-0.4: continue
        if all(abs(t-c) >= min_gap for c in chosen): chosen.append(t)
    cuts = sorted([0.0] + chosen + [dur])
    if len(cuts) != n+1: cuts = [round(dur*k/n,3) for k in range(n+1)]
    cuts[0]=0.0; cuts[-1]=dur
    return cuts
by_beat = {}
for sid, bi, txt in sents: by_beat.setdefault(bi, []).append((sid, txt))
plan = []; gstart = 0.0
for i in range(1,14):
    f = f"{AUD}/{CHU}V3_B{i:02d}.mp3"
    p = subprocess.run(["ffmpeg","-i",f,"-af","silencedetect=noise=-35dB:d=0.22","-f","null","-"],capture_output=True,text=True)
    starts = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", p.stderr)]
    ends = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", p.stderr)]
    sils = [(s,e,e-s) for s,e in zip(starts,ends)]
    n = len(by_beat[i])
    cuts = pick_cuts(sils, n, durs[i]) if n>1 else [0.0, durs[i]]
    for k,(sid,stxt) in enumerate(by_beat[i]):
        gs = gstart+cuts[k]; ge = gstart+cuts[k+1]
        imgs = MAP.get("S%03d"%sid, ["NEED"])
        if imgs == ["MERGED_INTO_S060"]: imgs = []
        plan.append({"beat":i,"sentence":"S%03d"%sid,"text":stxt,"gstart":round(gs,3),"gend":round(ge,3),"dur":round(ge-gs,3),"images":imgs})
    gstart += durs[i]
# min sentence window repair (<1.2s)
MIN_S = 1.2
for idx, p in enumerate(plan):
    if p["dur"] < MIN_S and p["dur"] > 0:
        need = MIN_S - p["dur"]
        for j in (idx-1, idx+1):
            q = plan[j] if 0 <= j < len(plan) else None
            if q and q["beat"] == p["beat"] and q["dur"] > MIN_S + 0.3:
                take = min(need, q["dur"] - MIN_S - 0.2)
                if j < idx: q["gend"]=round(q["gend"]-take,3); p["gstart"]=round(p["gstart"]-take,3)
                else: q["gstart"]=round(q["gstart"]+take,3); p["gend"]=round(p["gend"]+take,3)
                q["dur"]=round(q["gend"]-q["gstart"],3); p["dur"]=round(p["gend"]-p["gstart"],3)
                need = MIN_S - p["dur"]
                if need <= 0.01: break
# tail-hold if short of floor
total_audio = plan[-1]["gend"]
tail_pad = 0.0
if total_audio < FLOOR:
    tail_pad = round(FLOOR - total_audio + 0.5, 3)
    plan[-1]["gend"] = round(plan[-1]["gend"]+tail_pad,3); plan[-1]["dur"]=round(plan[-1]["dur"]+tail_pad,3); plan[-1]["tail_pad"]=tail_pad
print("planned total:", plan[-1]["gend"], "| tail_pad:", tail_pad)
# GROUP sentences into visual units >= MIN_HOLD (starting at sentence boundaries)
units = []; cur = None
for p in plan:
    if cur is None: cur = {"start": p["gstart"], "end": p["gend"], "sentences": [p]}
    else: cur["end"] = p["gend"]; cur["sentences"].append(p)
    if cur["end"] - cur["start"] >= MIN_HOLD: units.append(cur); cur = None
if cur is not None:
    if units: units[-1]["end"] = cur["end"]; units[-1]["sentences"].extend(cur["sentences"])
    else: units.append(cur)
shots = []
for u in units:
    D = u["end"] - u["start"]
    imgs = []
    for p in u["sentences"]:
        for im in p["images"]:
            if im not in imgs and im not in ("NEED","MERGED_INTO_S060"): imgs.append(im)
    if not imgs: imgs = ["CH01V3_S081"]  # never happens; fallback
    K = len(imgs)
    if D / K < MIN_HOLD: K = max(1, int(D // MIN_HOLD))
    if K == 0: K = 1
    seg = D / K
    for k in range(K):
        s = u["start"] + k*seg
        shots.append({"image": f"{IMG_DIR}/{imgs[k]}.png", "start": round(s,3), "end": round(s+seg,3), "dur": round(seg,3)})
total = round(plan[-1]["gend"],3)
print(f"UNITS: {len(units)} | SHOTS: {len(shots)} | TOTAL: {total}s = {total/60:.2f}min | min hold: {min(s['dur'] for s in shots):.2f}s | max: {max(s['dur'] for s in shots):.2f}s")
assert total >= FLOOR
assert min(s["dur"] for s in shots) >= MIN_HOLD - 0.01, "shot below 4s!"
assert max(s["dur"] for s in shots) <= 15.0, "shot above 15s — generate more images for that unit!"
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
vid = f"{OUT}/{CH}_v3_video_only.mp4"
run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", vid])
alst = f"{V3}/05_BUILD/audio_list_{CH}.txt"
beats = [f"{AUD}/{CHU}V3_B{b:02d}.mp3" for b in range(1,14)]
open(alst, "w").write("".join(f"file '{os.path.abspath(b)}'\n" for b in beats))
if tail_pad > 0:
    run([FFMPEG, "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", f"{tail_pad:.3f}", "-c:a", "libmp3lame", "-q:a", "2", f"{AUD}/{CHU}V3_tail_pad.mp3"])
    open(alst, "a").write(f"file '{os.path.abspath(AUD+'/'+CHU+'V3_tail_pad.mp3')}'\n")
wav = f"{OUT}/{CH}_v3_narration.wav"
run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", alst, "-ar", "48000", "-ac", "2", wav])
vframes = clip_frames(vid); vdur = vframes / FPS
run([FFMPEG, "-y", "-i", wav, "-af", "apad", "-t", f"{vdur:.3f}", "-c:a", "pcm_s16le", "-ar", "48000", "-ac", "2", wav + ".trim.wav"])
os.replace(wav + ".trim.wav", wav)
final = f"{OUT}/{CH}_v3_hindi_min4s.mp4"
run([FFMPEG, "-y", "-i", vid, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2", "-movflags", "+faststart", final])
json.dump({"total":total,"shots":len(shots),"min_hold":min(s['dur'] for s in shots),"max_hold":max(s['dur'] for s in shots),"tail_pad":tail_pad}, open(f"{V3}/{CH}_v3_build_stats.json","w"))
print("FINAL:", final, "| video:", vdur, "| frames:", vframes)
