#!/usr/bin/env python3
"""Build Chapter 01 Hindi master — v2.1 (2026-12-13).

v2.1: sub-shot split tightened so NO shot dwells >15s (user feedback); existing
already-rendered shot clips are reused when their frame count matches; final video
frame count is pinned exactly to the measured narration length (A/V delta <= 1 frame).
Speed 1.0x. 1920x1080, 25 fps, H.264 + AAC stereo 48 kHz.
"""
import hashlib, json, re, subprocess, sys
from pathlib import Path
import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()
PROJ = Path(__file__).resolve().parents[2]
CH = PROJ / "chapters" / "01"
OUT = PROJ / "outputs" / "final"
OUT.mkdir(parents=True, exist_ok=True)
QUAL = PROJ / "quality"; (QUAL / "joins").mkdir(parents=True, exist_ok=True)
FPS, W, H = 25, 1920, 1080

def run(cmd): return subprocess.run(cmd, capture_output=True, text=True)

def media_duration(path):
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.\d+)", run([FF, "-hide_banner", "-i", str(path)]).stderr)
    return int(m.group(1))*3600 + int(m.group(2))*60 + float(m.group(3))

def clip_frames(path):
    p = run([FF, "-i", str(path), "-map", "0:v", "-progress", "pipe:1", "-f", "null", "-"])
    m = re.findall(r"frame=(\d+)", p.stdout)
    return int(m[-1]) if m else 0

def progress_last_us(p):
    m = re.findall(r"out_time_us=(\d+)", p.stdout)
    return int(m[-1])/1e6 if m else None

data = json.loads((CH / "chapter01_beats.json").read_text(encoding="utf-8"))
beats = data["beats"]
txt = (CH / "Chapter_01_Hindi_Narration.txt").read_text(encoding="utf-8")
texts = [t.strip() for t in re.split(r"\[BEAT \d+\]\s*", txt)[1:]]
assert len(texts) == 13
for b, t in zip(beats, texts):
    b["narration"] = t
    b["chars_with_spaces"] = len(t)
    b["chars_without_spaces"] = len(t.replace(" ", ""))
    b["words"] = len(t.split())
    b["audio_seconds_measured"] = round(media_duration(PROJ / b["audio_file"]), 3)

# tighten sub-shots for b09-b13 (max dwell <= 15 s)
SUB5 = {
 "b09":[("chapters/01/scenes/ch01_s09.png",0.5,0.5,1.0,"pull_out",0.34),("chapters/01/scenes/ch01_s09.png",0.35,0.55,1.3,"push_in",0.33),("chapters/01/scenes/ch01_s09.png",0.5,0.32,1.3,"push_in",0.33)],
 "b10":[("chapters/01/scenes/ch01_s09.png",0.72,0.5,1.3,"push_in",0.30),("chapters/01/scenes/ch01_s10.png",0.5,0.5,1.05,"pull_out",0.38),("chapters/01/scenes/ch01_s10.png",0.6,0.45,1.3,"push_in",0.32)],
 "b11":[("chapters/01/scenes/ch01_s10.png",0.42,0.45,1.3,"push_in",0.26),("chapters/01/scenes/ch01_s11.png",0.42,0.40,1.35,"push_in",0.26),("chapters/01/scenes/ch01_s11.png",0.66,0.42,1.3,"push_in",0.24),("chapters/01/scenes/ch01_s11.png",0.5,0.28,1.1,"pull_out",0.24)],
 "b12":[("chapters/01/scenes/ch01_s11.png",0.5,0.72,1.35,"push_in",0.36),("chapters/01/scenes/ch01_s09.png",0.72,0.48,1.3,"pull_out",0.34),("chapters/01/scenes/ch01_s09.png",0.5,0.5,1.15,"push_in",0.30)],
 "b13":[("chapters/01/scenes/ch01_s11.png",0.5,0.5,1.0,"pull_out",0.27),("chapters/01/scenes/ch01_s11.png",0.45,0.66,1.35,"push_in",0.25),("chapters/01/scenes/ch01_s11.png",0.66,0.42,1.3,"push_in",0.24),("chapters/01/scenes/ch01_s11.png",0.35,0.55,1.15,"pull_out",0.24)],
}
for b in beats:
    if b["beat_id"] in SUB5:
        b["sub_shots"] = [dict(image_file=i, fx=fx, fy=fy, zoom0=z, motion=m, weight=w) for (i,fx,fy,z,m,w) in SUB5[b["beat_id"]]]

tot_src = sum(b["audio_seconds_measured"] for b in beats)
tot_chars = sum(b["chars_with_spaces"] for b in beats)
target_total = round(tot_src * FPS)

# flatten shots; split beats into old-half (b01-b08, clips reused) and new-half (b09-b13, re-render)
shots = []
for b in beats:
    ws = sum(s["weight"] for s in b["sub_shots"])
    for s in b["sub_shots"]:
        shots.append({**s, "beat_id": b["beat_id"], "hold_seconds": b["audio_seconds_measured"] * s["weight"] / ws})
split = next(i for i, s in enumerate(shots) if s["beat_id"] == "b09")
old, new = shots[:split], shots[split:]

def allocate(items, frames_total):
    cum, runsum = [], 0.0
    for s in items:
        runsum += s["hold_seconds"]
        cum.append(round(runsum * FPS))
    off = frames_total - cum[-1]
    cum[-1] += off
    prev = 0
    for i, s in enumerate(items):
        s["frames"] = cum[i] - prev; prev = cum[i]

# old-half: reproduce previous allocation (round(25 * cumulative hold)); verify/reuse clips
runsum = 0.0; cum = []
for s in old:
    runsum += s["hold_seconds"]; cum.append(round(runsum * FPS))
prev = 0
for i, s in enumerate(old):
    s["frames"] = cum[i] - prev; prev = cum[i]
old_actual = 0
for i, s in enumerate(old, 1):
    clip = CH / "scenes" / f"shot_{i:02d}_{s['beat_id']}.mp4"
    s["clip_file"] = str(clip.relative_to(PROJ))
    if clip.exists():
        n = clip_frames(clip)
        if n == s["frames"]:
            s["reused"] = True; old_actual += n; continue
    s["reused"] = False; old_actual += s["frames"]
print("old-half reused frames:", old_actual)
allocate(new, target_total - old_actual)

def render(s, i):
    N, hold = s["frames"], s["hold_seconds"]
    z0 = s["zoom0"] if s["motion"] == "push_in" else s["zoom0"] * 1.06
    z1 = s["zoom0"] * 1.06 if s["motion"] == "push_in" else s["zoom0"]
    zexpr = f"{z0:.4f}+({z1-z0:.4f})*t/{max(hold,0.01):.3f}"
    vf = (f"scale=3840:2160:force_original_aspect_ratio=increase,crop=3840:2160,"
          f"scale=w='3840*({zexpr})':h='2160*({zexpr})':eval=frame,"
          f"crop=3840:2160:x='(in_w-3840)*{s['fx']}':y='(in_h-2160)*{s['fy']}',"
          f"scale=1920:1080:flags=lanczos,setsar=1")
    clip = CH / "scenes" / f"shot_{i:02d}_{s['beat_id']}.mp4"
    s["clip_file"] = str(clip.relative_to(PROJ))
    p = run([FF, "-y", "-loop", "1", "-framerate", "25", "-t", f"{hold:.3f}", "-i", str(PROJ / s["image_file"]),
             "-vf", vf, "-frames:v", str(N), "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
             "-pix_fmt", "yuv420p", str(clip)])
    if p.returncode != 0:
        print(p.stderr[-900:]); sys.exit(1)
    print(f"shot {i:02d} rendered: {s['beat_id']} {N}f {hold:.2f}s")

for j, s in enumerate(new, split + 1):
    render(s, j)

shots = old + new
lst = CH / "scenes" / "shots.txt"
lst.write_text("".join("file '" + str((CH / "scenes" / Path(s["clip_file"]).name).resolve()) + "'\n" for s in shots))
p = run([FF, "-y", "-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy", str(OUT / "video_noaudio.mp4")])
assert p.returncode == 0, p.stderr[-800:]

wav = OUT / "narration_full.wav"
if not wav.exists():
    alst = CH / "audio" / "list.txt"
    alst.write_text("".join("file '" + str((PROJ / b["audio_file"]).resolve()) + "'\n" for b in beats))
    p = run([FF, "-y", "-f", "concat", "-safe", "0", "-i", str(alst), "-ar", "48000", "-ac", "2", str(wav)])
    assert p.returncode == 0, p.stderr[-800:]
aud_total = media_duration(wav)

final = OUT / "chapter01_hindi_v1.mp4"
p = run([FF, "-y", "-i", str(OUT / "video_noaudio.mp4"), "-i", str(wav),
         "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
         "-ar", "48000", "-ac", "2", "-movflags", "+faststart", str(final)])
assert p.returncode == 0, p.stderr[-800:]

probe = run([FF, "-hide_banner", "-i", str(final)]).stderr
dec = run([FF, "-v", "error", "-i", str(final), "-map", "0", "-f", "null", "-"])
pv = run([FF, "-i", str(final), "-map", "0:v", "-progress", "pipe:1", "-f", "null", "-"])
pa = run([FF, "-i", str(final), "-map", "0:a", "-progress", "pipe:1", "-f", "null", "-"])
v_dur, a_dur = progress_last_us(pv), progress_last_us(pa)
frames = clip_frames(final)

for i, b in enumerate(beats[1:], 1):
    t = shots[sum(len(x["sub_shots"]) for x in beats[:i])]["start_seconds"] if False else None
# beat-boundary join frames
bstarts, acc = [], 0.0
for b in beats[:-1]:
    acc += b["audio_seconds_measured"]; bstarts.append(round(acc * FPS) / FPS)
for i, t in enumerate(bstarts, 1):
    run([FF, "-y", "-ss", str(t), "-i", str(final), "-frames:v", "1", str(QUAL / "joins" / f"join_{i:02d}.png")])
run([FF, "-y", "-ss", "0", "-i", str(final), "-frames:v", "1", str(QUAL / "joins" / "frame_first.png")])
run([FF, "-y", "-sseof", "-0.1", "-i", str(final), "-frames:v", "1", str(QUAL / "joins" / "frame_last.png")])

def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
prev = 0
for s in shots:
    s["start_seconds"] = round(prev / FPS, 3); prev += s["frames"]; s["end_seconds"] = round(prev / FPS, 3)

timing = {
 "manhua_id": "richest-man-divine-grade-reconstruct-system", "chapter_id": "ch01",
 "build_recipe": {"resolution": f"{W}x{H}", "fps": FPS, "speed": "1.0x (time not reduced)",
                  "kenburns": "per sub-shot ~6% zoom push/pull with crop focus", "audio": "AAC stereo 48 kHz 192k"},
 "narration_totals": {"chars_with_spaces": tot_chars,
                      "chars_without_spaces": sum(b["chars_without_spaces"] for b in beats),
                      "words": sum(b["words"] for b in beats)},
 "timing_basis": "measured TTS segment durations (ground truth)",
 "measured_chars_per_second": round(tot_chars / tot_src, 3),
 "source_audio_seconds_total": round(tot_src, 3),
 "shot_count": len(shots),
 "max_shot_dwell_seconds": round(max(s["hold_seconds"] for s in shots), 2),
 "beats": [{k: b[k] for k in ("beat_id","chars_with_spaces","words","audio_seconds_measured","audio_file","sub_shots")} for b in beats],
 "shots": [{k: s[k] for k in ("beat_id","image_file","fx","fy","zoom0","motion","weight","frames","hold_seconds","start_seconds","end_seconds","clip_file")} for s in shots],
}
(QUAL / "chapter01_timing.json").write_text(json.dumps(timing, ensure_ascii=False, indent=2))

qa = {
 "full_decode_errors": dec.stderr.strip() or "none",
 "container_duration_header_s": re.search(r"Duration: ([\d:.]+)", probe).group(1),
 "video_stream_duration_s": v_dur, "audio_stream_duration_s": a_dur,
 "av_duration_delta_s": round(abs((v_dur or 0) - (a_dur or 0)), 4),
 "frame_count": frames, "expected_frames": target_total, "fps": FPS,
 "tolerance_target_s": 0.04,
 "stream_headers": [l.strip() for l in probe.splitlines() if l.strip().startswith("Stream")],
 "human_listen_through": "not performed by agent; beginning/joins/end frames extracted for visual check",
 "outputs": {"video": "outputs/final/chapter01_hindi_v1.mp4",
             "video_sha256": sha(final), "video_bytes": final.stat().st_size},
}
(QUAL / "chapter01_QA.json").write_text(json.dumps(qa, ensure_ascii=False, indent=2))
print(json.dumps({"totals": timing["narration_totals"], "source_s": timing["source_audio_seconds_total"],
                  "shots": len(shots), "max_dwell": timing["max_shot_dwell_seconds"],
                  "aud_s": round(aud_total, 3), "qa": qa}, ensure_ascii=False, indent=2))
