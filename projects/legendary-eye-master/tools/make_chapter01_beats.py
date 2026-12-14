#!/usr/bin/env python3
"""Build the chapter beats JSON for legendary-eye-master from the Hindi script.

Rules enforced here (project policy, 2026-12-14):
  * Every narration clip must measure <= 12.0 s; over-length beats are reported
    and must be split (never sped up).
  * Each beat gets 2 sub-shots (distinct crop focus + Ken Burns direction), so
    no rendered shot ever dwells near the 15 s dwell cap.
  * Image choice follows the shot plan in chapters/01/chapter01_asset_plan.json;
    a beat without an assigned image is reported, never silently invented.

Usage:
  python tools/make_chapter01_beats.py                 # full beats json
  python tools/make_chapter01_beats.py --only 1-10     # smoke test subset
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path

PROJ = Path(__file__).resolve().parents[1]
CHAP = PROJ / "chapters" / "01"
SCRIPT = CHAP / "Chapter_01_Narration_Hindi.txt"
AUDIO = CHAP / "audio"
MAX_CLIP = 12.0

MC_FULL = "characters/anchors/core/Ye_Xiao_anchor_full.png"
MC_FACE = "characters/anchors/core/Ye_Xiao_anchor_face.png"
S_AWAKEN = "chapters/01/scenes/scene_010_awakening_platform.png"
S_MOCK = "chapters/01/scenes/scene_012_hall_mockery.png"
S_LASTSEAT = "chapters/01/scenes/scene_008_mc_last_seat.png"
S_RAIN = "chapters/01/scenes/scene_040_rain_system_panel.png"
S_FLAME = "chapters/01/scenes/scene_053_golden_flame_eye.png"
S_SISTER = "chapters/01/scenes/scene_009_sister_dawn.png"
S_SHRINE = "chapters/01/scenes/scene_028_elder_shrine.png"
S_POST = "chapters/01/scenes/scene_033_training_post_frustration.png"

# beat -> primary image (second image optional for a true cut)
PLAN = {
    1: (MC_FULL, S_AWAKEN), 2: (MC_FULL, S_RAIN), 3: (MC_FULL, S_FLAME),
    4: (S_AWAKEN, MC_FULL), 5: (S_AWAKEN, S_LASTSEAT),
    6: (S_LASTSEAT, MC_FULL), 7: (S_LASTSEAT, S_SISTER), 8: (S_SISTER, MC_FACE),
    9: (S_SISTER, MC_FACE), 10: (S_LASTSEAT, MC_FACE), 11: (S_LASTSEAT, S_SISTER),
    12: (S_MOCK, MC_FACE),
    13: (S_MOCK, MC_FACE), 14: (S_MOCK, MC_FACE), 15: (S_MOCK, S_LASTSEAT),
    16: (MC_FACE, S_LASTSEAT),
    17: (S_AWAKEN, S_SHRINE), 18: (S_AWAKEN, S_SHRINE), 19: (S_AWAKEN, S_MOCK),
    20: (S_AWAKEN, S_MOCK), 21: (S_MOCK, MC_FACE), 22: (S_LASTSEAT, S_AWAKEN),
    23: (S_LASTSEAT, MC_FACE), 24: (MC_FACE, S_AWAKEN),
    25: (S_AWAKEN, MC_FACE), 26: (S_AWAKEN, MC_FACE), 27: (MC_FACE, S_AWAKEN),
    28: (MC_FACE, S_AWAKEN), 29: (S_MOCK, MC_FACE), 30: (S_MOCK, MC_FACE),
    31: (S_MOCK, MC_FACE), 32: (S_POST, MC_FACE), 33: (S_POST, S_MOCK),
    34: (S_POST, MC_FACE), 35: (MC_FACE, S_POST), 36: (S_POST, S_AWAKEN),
    37: (S_RAIN, MC_FACE), 38: (S_RAIN, MC_FACE), 39: (S_RAIN, MC_FACE),
    40: (MC_FACE, S_RAIN), 41: (S_RAIN, MC_FACE), 42: (S_RAIN, MC_FACE),
    43: (MC_FACE, S_RAIN), 44: (MC_FACE, S_RAIN), 45: (S_RAIN, MC_FACE),
    46: (S_RAIN, MC_FACE), 47: (MC_FACE, S_RAIN), 48: (MC_FACE, S_RAIN),
    49: (S_FLAME, S_RAIN), 50: (MC_FACE, S_FLAME), 51: (S_FLAME, MC_FACE),
    52: (S_FLAME, MC_FACE), 53: (S_FLAME, MC_FACE), 54: (S_FLAME, S_RAIN),
    55: (S_FLAME, S_RAIN), 56: (MC_FACE, S_FLAME), 57: (S_FLAME, MC_FACE),
    58: (S_SHRINE, S_AWAKEN), 59: (S_SHRINE, S_MOCK), 60: (S_SHRINE, MC_FACE),
    61: (MC_FACE, S_MOCK), 62: (MC_FACE, S_FLAME), 63: (S_FLAME, S_AWAKEN),
    64: (S_AWAKEN, MC_FACE), 65: (S_SISTER, MC_FACE), 66: (S_SISTER, MC_FACE),
    67: (S_SHRINE, S_AWAKEN), 68: (MC_FULL, S_FLAME),
}

# two sub-shot looks per beat, alternating so consecutive beats never repeat a framing
LOOKS = [
    ({"fx": 0.5, "fy": 0.28, "zoom0": 1.10, "motion": "push_in", "weight": 0.6},
     {"fx": 0.32, "fy": 0.62, "zoom0": 1.02, "motion": "pull_out", "weight": 0.4}),
    ({"fx": 0.68, "fy": 0.42, "zoom0": 1.04, "motion": "pull_out", "weight": 0.5},
     {"fx": 0.5, "fy": 0.2, "zoom0": 1.14, "motion": "push_in", "weight": 0.5}),
    ({"fx": 0.5, "fy": 0.5, "zoom0": 1.00, "motion": "push_in", "weight": 0.55},
     {"fx": 0.72, "fy": 0.3, "zoom0": 1.08, "motion": "pull_out", "weight": 0.45}),
]


def duration(path: Path) -> float:
    import imageio_ffmpeg
    ff = imageio_ffmpeg.get_ffmpeg_exe()
    p = subprocess.run([ff, "-hide_banner", "-i", str(path)], capture_output=True, text=True)
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", p.stderr)
    if not m:
        raise SystemExit(f"no duration for {path}")
    return round(int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)), 3)


def parse_script() -> dict[int, str]:
    text = SCRIPT.read_text(encoding="utf-8")
    out = {}
    for num, body in re.findall(r"^\[BEAT (\d+)\]\s*(.+)$", text, re.M):
        out[int(num)] = body.strip()
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", help="beat range such as 1-10")
    ap.add_argument("--out", default="chapter01_beats.json")
    args = ap.parse_args()

    script = parse_script()
    lo, hi = 1, 10**6
    if args.only:
        a, b = args.only.split("-")
        lo, hi = int(a), int(b)

    beats, problems = [], []
    for n in sorted(script):
        if not (lo <= n <= hi):
            continue
        audio = AUDIO / f"beat_{n:02d}.mp3"
        if not audio.is_file():
            problems.append(f"beat {n}: missing audio {audio.name}")
            continue
        secs = duration(audio)
        if secs > MAX_CLIP:
            problems.append(f"beat {n}: {secs}s exceeds the {MAX_CLIP}s clip rule -> split it")
            continue
        if n not in PLAN or any(not (PROJ / p).is_file() for p in PLAN[n]):
            problems.append(f"beat {n}: no generated image assigned")
            continue
        img_a, img_b = PLAN[n]
        look = LOOKS[(n - 1) % len(LOOKS)]
        sub = []
        for k, shot in enumerate(look):
            sub.append({"image_file": (img_a if k == 0 else img_b), **shot})
        beats.append({
            "beat_id": f"b{n:02d}",
            "narration": script[n],
            "audio_file": f"chapters/01/audio/beat_{n:02d}.mp3",
            "audio_seconds_expected": secs,
            "sub_shots": sub,
        })

    data = {
        "chapter": 1,
        "series": "The Legendary Eye Master! I Create the Heavens and Earth With My Own Eyes",
        "narration_language": "Hindi",
        "clip_rule_seconds": MAX_CLIP,
        "pacing": "2 sub-shots per beat; ~6% Ken Burns per shot; no image dwells near the 15 s cap",
        "beats": beats,
    }
    out = CHAP / args.out
    out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    total = sum(b["audio_seconds_expected"] for b in beats)
    print(json.dumps({
        "output": str(out.relative_to(PROJ)),
        "beats": len(beats),
        "shots": sum(len(b["sub_shots"]) for b in beats),
        "measured_seconds": round(total, 2),
        "longest_clip_s": max((b["audio_seconds_expected"] for b in beats), default=0),
        "problems": problems,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
