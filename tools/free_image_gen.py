"""Generate chapter scene stills via a free hosted image API (Pollinations, no key).

Usage: python tools/free_image_gen.py --chapter 129 --batch 1 [--batch all]
Reads chapters/<N>/prompts_gen.json, writes chapters/<N>/scenes/ch<N>_sXX.jpg.
Free-tier tool (goFreeAlts-style swap): no Arena image calls, no credentials.
Retries with backoff, validates image magic bytes, normalises output to JPG.
Exit code 1 if any requested scene failed after all attempts.
"""
import argparse
import io
import json
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path('projects/adopted-fake-young-master/chapters')
UA = 'Mozilla/5.0 (X11; Linux x86_64) free-image-gen/1.0'
PROVIDERS = ['flux', 'turbo']          # pollinations models, tried in rotation
BACKOFF = [10, 20, 35, 50]             # seconds between attempts
SCENE_GAP = 3                          # seconds between scenes (free-tier politeness)


def build_url(prompt: str, seed: int, model: str) -> str:
    q = urllib.parse.quote(prompt, safe='')
    return (f'https://image.pollinations.ai/prompt/{q}'
            f'?width=1280&height=720&seed={seed}&model={model}&nologo=true')


def fetch(url: str, timeout: int = 180):
    req = urllib.request.Request(url, headers={'User-Agent': UA})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.headers.get('Content-Type', ''), resp.read()


def image_kind(data: bytes):
    if len(data) < 15000:
        return None
    if data[:3] == b'\xff\xd8\xff':
        return 'jpg'
    if data[:8] == b'\x89PNG\r\n\x1a\n':
        return 'png'
    if data[:4] == b'RIFF' and data[8:12] == b'WEBP':
        return 'webp'
    return None


def save_as_jpg(data: bytes, kind: str, dest: Path) -> bool:
    from PIL import Image
    try:
        img = Image.open(io.BytesIO(data))
        if img.mode != 'RGB':
            img = img.convert('RGB')
        if img.width < 1000 or img.height < 560:
            print(f'  ! undersized {img.width}x{img.height}, rejecting')
            return False
        dest.parent.mkdir(parents=True, exist_ok=True)
        img.save(dest, 'JPEG', quality=92)
        return dest.stat().st_size > 20000
    except Exception as exc:  # noqa: BLE001 - report and let caller retry
        print(f'  ! convert failed: {exc}')
        return False


def generate(entry: dict, dest: Path) -> bool:
    seed = entry['seed']
    for attempt in range(len(BACKOFF) + 4):
        model = PROVIDERS[attempt % len(PROVIDERS)]
        url = build_url(entry['prompt'], seed, model)
        try:
            ctype, data = fetch(url)
            kind = image_kind(data)
            if kind and save_as_jpg(data, kind, dest):
                print(f"  ok {dest.name} ({model}, attempt {attempt + 1}, {dest.stat().st_size} bytes)")
                return True
            print(f'  attempt {attempt + 1} ({model}): bad payload ct={ctype!r} len={len(data)}')
        except Exception as exc:  # noqa: BLE001
            print(f'  attempt {attempt + 1} ({model}): {exc}')
        time.sleep(BACKOFF[min(attempt, len(BACKOFF) - 1)])
    return False


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--chapter', type=int, required=True)
    ap.add_argument('--batch', required=True, help='batch number 1..N or "all"')
    args = ap.parse_args()

    croot = ROOT / str(args.chapter)
    plan = json.loads((croot / 'prompts_gen.json').read_text())
    entries = plan['entries']
    if args.batch != 'all':
        b = int(args.batch)
        entries = [e for e in entries if e['batch'] == b]
    if not entries:
        print(f'No entries for batch {args.batch}')
        return 1

    scenes = croot / 'scenes'
    done = failed = skipped = 0
    for i, entry in enumerate(entries):
        dest = scenes / Path(entry['file']).name
        if dest.exists() and dest.stat().st_size > 20000:
            skipped += 1
            continue
        print(f"[{i + 1}/{len(entries)}] {entry['scene_id']} seed={entry['seed']}")
        if generate(entry, dest):
            done += 1
        else:
            failed += 1
            print(f"  FAILED {entry['scene_id']}")
        if i < len(entries) - 1:
            time.sleep(SCENE_GAP)

    print(f'SUMMARY chapter={args.chapter} batch={args.batch} '
          f'generated={done} skipped_existing={skipped} failed={failed}')
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
