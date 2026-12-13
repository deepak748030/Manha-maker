#!/usr/bin/env python3
"""Build one continuous, gently animated Chapter 51–53 Hindi review video.

Uses the latest Chapter 51 selected-image order, Chapter 52 final scene map, and
Chapter 53 measured 108-slot map. Chapter voiceovers are edge-trimmed at silence,
concatenated without inserted gaps, and the stills receive a subtle Ken Burns drift.
"""
from __future__ import annotations

import csv
import hashlib
import math
import subprocess
from pathlib import Path

import cv2
import imageio_ffmpeg
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parent
CH51 = ROOT / "ch051"
CH52 = ROOT / "ch052"
CH53 = ROOT / "ch053"
FPS = 30
WIDTH, HEIGHT = 1280, 720
AUDIO_SR = 24000
OUTPUT = ROOT / "Chapters_51_to_53_Hindi_Combined_Motion_Review_V1.mp4"
TIMELINE = ROOT / "combined_51_53_render_timeline.csv"
AUDIO_WAV = ROOT / "_combined_51_53_voiceover_temp.wav"
LOG = ROOT / "_combined_51_53_ffmpeg.log"
QA_REPORT = ROOT / "combined_51_53_render_QA.txt"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_mono_24k(path: Path) -> np.ndarray:
    x, sr = sf.read(path, dtype="float32", always_2d=False)
    if x.ndim == 2:
        x = x.mean(axis=1)
    if sr != AUDIO_SR:
        # Exact rational resampling; gcd keeps the polyphase factors small.
        import math as _math
        g = _math.gcd(int(sr), AUDIO_SR)
        x = resample_poly(x, AUDIO_SR // g, int(sr) // g).astype(np.float32)
    return np.asarray(x, dtype=np.float32)


def trim_edge_silence(x: np.ndarray, sr: int = AUDIO_SR, db_threshold: float = -45.0):
    """Trim only leading/trailing low-level padding; preserve all internal pauses."""
    win = max(1, int(round(sr * 0.01)))  # 10 ms RMS windows
    full = len(x)
    env = []
    for i in range(0, full, win):
        block = x[i:min(i + win, full)]
        if len(block):
            env.append(float(np.sqrt(np.mean(block * block))))
    threshold = 10.0 ** (db_threshold / 20.0)
    active = [i for i, v in enumerate(env) if v > threshold]
    if not active:
        raise ValueError("Audio appears silent")
    start = active[0] * win
    end = min(full, (active[-1] + 1) * win)
    # If activity touches the clip edge, do not trim that edge.
    if active[0] == 0:
        start = 0
    if active[-1] == len(env) - 1:
        end = full
    return x[start:end].copy(), start / sr, (full - end) / sr, threshold


def fade_edges(x: np.ndarray, sr: int = AUDIO_SR, fade_ms: float = 5.0) -> np.ndarray:
    """Apply tiny ramps at clip joins to prevent clicks, without adding silence."""
    y = x.copy()
    n = min(len(y) // 2, int(round(sr * fade_ms / 1000.0)))
    if n > 1:
        y[:n] *= np.linspace(0.0, 1.0, n, dtype=np.float32)
        y[-n:] *= np.linspace(1.0, 0.0, n, dtype=np.float32)
    return y


def load_image_rows():
    # Chapter 51: reproduce the accepted 78-image order from the latest V3 edit.
    p51map = CH51 / "chapter51_selected_scene_map.csv"
    with p51map.open(encoding="utf-8", newline="") as f:
        selected51 = list(csv.DictReader(f))
    if len(selected51) != 78:
        raise ValueError(f"Expected 78 Chapter 51 selected images, got {len(selected51)}")

    # Chapter 52: 68-slot selection; row 067 now points to the corrected phone-back image.
    p52map = CH52 / "chapter52_final_scene_map.csv"
    with p52map.open(encoding="utf-8-sig", newline="") as f:
        selected52 = list(csv.DictReader(f))
    if len(selected52) != 68:
        raise ValueError(f"Expected 68 Chapter 52 selected images, got {len(selected52)}")

    p53map = CH53 / "chapter53_scene_map.csv"
    with p53map.open(encoding="utf-8-sig", newline="") as f:
        selected53 = list(csv.DictReader(f))
    if len(selected53) != 108:
        raise ValueError(f"Expected 108 Chapter 53 scenes, got {len(selected53)}")

    # Fail fast on stale or substituted scene assets; chapter 52 scene 67 is the
    # explicitly corrected selected image, not the pre-fix frame in the uploaded V2.
    for item in selected51:
        path = CH51 / "borderless_1280x720" / item["selected_image"]
        if sha256(path) != item["selected_sha256"]:
            raise ValueError(f"Chapter 51 map hash mismatch: {path}")
    for item in selected52:
        path = CH52 / "borderless_1280x720" / item["selected_image"]
        if sha256(path) != item["sha256"]:
            raise ValueError(f"Chapter 52 map hash mismatch: {path}")
    scene67 = next(item for item in selected52 if int(item["slot"]) == 67)
    if scene67["selected_image"] != "scene_067.png":
        raise ValueError(f"Chapter 52 scene 67 is not using the corrected selected asset: {scene67['selected_image']}")

    return selected51, selected52, selected53


def build_audio():
    source_paths = [
        CH51 / "Chapter_51_Long_Voiceover_Draft.mp3",
        CH52 / "Chapter_52_Hindi_Voiceover_Draft.mp3",
        CH53 / "Chapter_53_Hindi_Voiceover_Draft.mp3",
    ]
    labels = ["51", "52", "53"]
    segments = []
    audio_stats = []
    for label, path in zip(labels, source_paths):
        raw = read_mono_24k(path)
        trimmed, head, tail, threshold = trim_edge_silence(raw)
        trimmed = fade_edges(trimmed)
        segments.append(trimmed)
        audio_stats.append({
            "chapter": label,
            "source": str(path),
            "source_duration_sec": len(raw) / AUDIO_SR,
            "trimmed_duration_sec": len(trimmed) / AUDIO_SR,
            "head_trim_sec": head,
            "tail_trim_sec": tail,
            "threshold_dbfs": -45.0,
        })
    # Hard-concatenate the trimmed samples. There is no inserted silence or pause.
    audio = np.concatenate(segments).astype(np.float32)
    sf.write(AUDIO_WAV, audio, AUDIO_SR, subtype="PCM_16")
    return audio_stats, len(audio) / AUDIO_SR


def make_local_rows(selected51, selected52, selected53, audio_stats):
    durations = {r["chapter"]: r["trimmed_duration_sec"] for r in audio_stats}
    trims = {r["chapter"]: r["head_trim_sec"] for r in audio_stats}
    rows = []

    # Ch51 uses the 4-second image cadence from V3, clipped to the active narration.
    d51 = durations["51"]
    for item in selected51:
        slot = int(item["slot"])
        src_start, src_end = (slot - 1) * 4.0, slot * 4.0
        start = max(0.0, src_start - trims["51"])
        end = min(d51, src_end - trims["51"])
        if end > start:
            image = CH51 / "borderless_1280x720" / item["selected_image"]
            rows.append({"chapter": 51, "scene": slot, "image_path": image,
                         "local_start": start, "local_end": end,
                         "source_match_mae": item.get("source_frame_match_mae", "")})

    # Ch52 uses 4-second slots from its approved map; audio edge trim shifts the cuts.
    d52, shift52 = durations["52"], trims["52"]
    for item in selected52:
        slot = int(item["slot"])
        src_start, src_end = (slot - 1) * 4.0, slot * 4.0
        start = max(0.0, src_start - shift52)
        end = min(d52, src_end - shift52)
        if end > start:
            image = CH52 / "borderless_1280x720" / item["selected_image"]
            rows.append({"chapter": 52, "scene": slot, "image_path": image,
                         "local_start": start, "local_end": end,
                         "source_match_mae": ""})

    # Ch53 uses the measured 108-slot timing map; trim only silence at each chapter edge.
    d53, shift53 = durations["53"], trims["53"]
    for item in selected53:
        slot = int(item["scene"])
        src_start, src_end = float(item["start_sec"]), float(item["end_sec"])
        start = max(0.0, src_start - shift53)
        end = min(d53, src_end - shift53)
        if end > start:
            image = Path(item["image_path"])
            rows.append({"chapter": 53, "scene": slot, "image_path": image,
                         "local_start": start, "local_end": end,
                         "source_match_mae": ""})

    # Make each chapter contiguous; cumulative audio length is the only chapter offset.
    offset = 0.0
    for chapter in (51, 52, 53):
        cr = [r for r in rows if r["chapter"] == chapter]
        if not cr:
            raise ValueError(f"No scenes for chapter {chapter}")
        expected = durations[str(chapter)]
        cr.sort(key=lambda r: r["scene"])
        if abs(cr[0]["local_start"]) > 0.002 or abs(cr[-1]["local_end"] - expected) > 0.03:
            raise ValueError(f"Chapter {chapter} scene timeline does not cover its trimmed audio")
        for prev, cur in zip(cr, cr[1:]):
            if abs(prev["local_end"] - cur["local_start"]) > 0.002:
                raise ValueError(f"Gap/overlap in chapter {chapter} before scene {cur['scene']}")
        for r in cr:
            r["global_start"] = offset + r["local_start"]
            r["global_end"] = offset + r["local_end"]
        offset += expected
    rows.sort(key=lambda r: (r["chapter"], r["scene"]))
    return rows, offset


def assign_frames(rows, total_duration):
    def frame_boundary(seconds: float) -> int:
        return int(math.floor(seconds * FPS + 0.5))
    previous = 0
    for row in rows:
        start = frame_boundary(row["global_start"])
        end = frame_boundary(row["global_end"])
        # Enforce contiguous CFR coverage after rounding.
        if start != previous:
            start = previous
        if end <= start:
            end = start + 1
        row["frame_start"] = start
        row["frame_end_exclusive"] = end
        row["frame_count"] = end - start
        row["sha256"] = sha256(row["image_path"])
        row["motion"] = "slow_pan_zoom"
        previous = end
    expected = frame_boundary(total_duration)
    if previous != expected:
        rows[-1]["frame_end_exclusive"] += expected - previous
        rows[-1]["frame_count"] = rows[-1]["frame_end_exclusive"] - rows[-1]["frame_start"]
        previous = expected
    if previous != expected:
        raise ValueError(f"Timeline frame count mismatch {previous} != {expected}")
    return expected


def write_timeline(rows):
    with TIMELINE.open("w", encoding="utf-8", newline="") as f:
        fields = ["chapter", "scene", "local_start_sec", "local_end_sec", "global_start_sec", "global_end_sec",
                  "frame_start", "frame_end_exclusive", "frame_count", "image_path", "sha256", "motion"]
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({
                "chapter": r["chapter"], "scene": r["scene"],
                "local_start_sec": f"{r['local_start']:.6f}", "local_end_sec": f"{r['local_end']:.6f}",
                "global_start_sec": f"{r['global_start']:.6f}", "global_end_sec": f"{r['global_end']:.6f}",
                "frame_start": r["frame_start"], "frame_end_exclusive": r["frame_end_exclusive"],
                "frame_count": r["frame_count"], "image_path": str(r["image_path"]),
                "sha256": r["sha256"], "motion": r["motion"],
            })


def ken_burns_frame(image: np.ndarray, frame_index: int, frame_count: int, motion_index: int) -> np.ndarray:
    if image.shape[1] != WIDTH or image.shape[0] != HEIGHT:
        raise ValueError(f"Unexpected source dimensions {image.shape}")
    t = 0.0 if frame_count <= 1 else frame_index / (frame_count - 1)
    eased = 0.5 - 0.5 * math.cos(math.pi * t)
    delta = 0.035
    zoom = 1.0 + delta * (eased if motion_index % 2 == 0 else 1.0 - eased)
    crop_w = max(1, int(round(WIDTH / zoom)))
    crop_h = max(1, int(round(HEIGHT / zoom)))
    range_x, range_y = WIDTH - crop_w, HEIGHT - crop_h
    pattern = motion_index % 4
    px = eased if pattern in (0, 2) else 1.0 - eased
    py = 1.0 - eased if pattern in (0, 3) else eased
    x = int(round(range_x * px))
    y = int(round(range_y * py))
    crop = image[y:y + crop_h, x:x + crop_w]
    if crop.shape[1] == WIDTH and crop.shape[0] == HEIGHT:
        return crop
    return cv2.resize(crop, (WIDTH, HEIGHT), interpolation=cv2.INTER_CUBIC)


def render(rows, frame_total):
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    cmd = [
        ffmpeg, "-y", "-hide_banner", "-loglevel", "error",
        "-f", "rawvideo", "-pixel_format", "bgr24", "-video_size", f"{WIDTH}x{HEIGHT}",
        "-framerate", str(FPS), "-i", "pipe:0", "-i", str(AUDIO_WAV),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "128k", "-ar", str(AUDIO_SR), "-ac", "1",
        "-video_track_timescale", "15360", "-movflags", "+faststart",
        "-metadata", "title=Chapters 51 to 53 Hindi Combined Motion Review V1",
        str(OUTPUT),
    ]
    print(f"Rendering {len(rows)} moving scene slots / {frame_total} frames ({frame_total / FPS:.3f}s)…", flush=True)
    with LOG.open("wb") as log:
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=log)
        try:
            assert proc.stdin is not None
            for idx, row in enumerate(rows, 1):
                image = cv2.imread(str(row["image_path"]), cv2.IMREAD_COLOR)
                if image is None or image.shape[:2] != (HEIGHT, WIDTH):
                    raise ValueError(f"Could not load 1280x720 image: {row['image_path']}")
                if idx == 1 or idx % 25 == 0 or idx == len(rows):
                    print(f"Scene {idx}/{len(rows)}: ch{row['chapter']} slot {row['scene']:03d} ({row['frame_count']} frames)", flush=True)
                for f in range(row["frame_count"]):
                    frame = ken_burns_frame(image, f, row["frame_count"], idx)
                    proc.stdin.write(frame.tobytes())
            proc.stdin.close()
            rc = proc.wait()
        except BaseException:
            try:
                if proc.stdin and not proc.stdin.closed:
                    proc.stdin.close()
            finally:
                proc.kill()
                proc.wait()
            raise
    if rc != 0:
        tail = LOG.read_text(errors="replace")[-6000:]
        raise SystemExit(f"FFmpeg render failed (exit {rc}):\n{tail}")
    print(f"Created {OUTPUT} ({OUTPUT.stat().st_size:,} bytes)", flush=True)


def main():
    selected51, selected52, selected53 = load_image_rows()
    audio_stats, _ = build_audio()
    rows, total_duration = make_local_rows(selected51, selected52, selected53, audio_stats)
    frame_total = assign_frames(rows, total_duration)
    write_timeline(rows)
    unique_hashes = len({r["sha256"] for r in rows})
    print("Audio trims:")
    for item in audio_stats:
        print(f"  ch{item['chapter']}: {item['source_duration_sec']:.3f}s -> {item['trimmed_duration_sec']:.3f}s; head -{item['head_trim_sec']:.3f}s, tail -{item['tail_trim_sec']:.3f}s")
    print(f"Timeline: {len(rows)} scenes, {unique_hashes} unique image hashes, {total_duration:.3f}s total")
    render(rows, frame_total)
    # Compact machine-readable render inputs for the separate QA step.
    (ROOT / "combined_51_53_render_inputs.json").write_text(
        __import__("json").dumps({"fps": FPS, "width": WIDTH, "height": HEIGHT,
                                  "frame_total": frame_total, "duration_sec": total_duration,
                                  "scene_count": len(rows), "audio_stats": audio_stats,
                                  "unique_image_hashes": unique_hashes}, indent=2),
        encoding="utf-8")


if __name__ == "__main__":
    main()
