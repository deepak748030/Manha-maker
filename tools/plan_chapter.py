"""Package researched beats without replacing a previous chapter. Run from repo root."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

root = Path('projects/adopted-fake-young-master')
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('chapter', type=int)
parser.add_argument('count', type=int)
parser.add_argument('--draft', type=Path, help='Create from researched JSON; omit to audit an existing plan')
args = parser.parse_args()
n = args.chapter
folder = root / 'chapters' / str(n)
files = [f'chapter{n}_beats.json', f'chapter{n}_preproduction_status.json',
         f'Chapter_{n}_Hindi_Narration.txt', f'Chapter_{n}_BeatSync_Summary.md']
if min(n, args.count) < 1:
    parser.error('Positive chapter and image count required')
plan = json.loads((args.draft or folder / files[0]).read_text())
beats = plan['beats']
if plan['chapter'] != n or len(beats) != args.count:
    parser.error('Chapter/count mismatch; revise the beats, never pad or truncate')
if args.draft:
    if folder.exists():
        parser.error('Existing chapter protected; audit without --draft')
    if not plan['source'] or not plan['title'] or not plan['listing']:
        parser.error('Missing source or title')
    cast = json.loads((root / 'characters/cast.json').read_text())['cast']
    elapsed = 0
    sections = []
    for i, b in enumerate(beats, 1):
        key = f'{i:02}'
        scene = f'ch{n}_s{key}'
        if not all(b.get(k) for k in 'action narration_hi camera geography props motion prompt source_status'.split()):
            parser.error(f'Incomplete beat {i}')
        if b['url'] not in plan['source'] or any(c not in cast or not b['positions'].get(c) or not b['outfits'].get(c) for c in b['cast']):
            parser.error(f'Invalid source, cast or continuity in beat {i}')
        duration = b.get('target_duration_sec', max(3, round(len(b['narration_hi'].split()) / 2.55 + 0.7)))
        if type(duration) is not int or duration <= 0:
            parser.error(f'Invalid duration in beat {i}')
        b.update(beat_id='b'+key, scene_id=scene, image_path=f'scenes/{scene}.jpg',
                 audio_path=f'audio/b{key}.wav', start_sec=elapsed, end_sec=elapsed+duration,
                 target_duration_sec=duration)
        sections.append(f"### b{key} · {elapsed}–{elapsed+duration}s · {scene}\n\n{b['narration_hi']}\n\n{b['camera']} · {b['geography']} · {b['props']}")
        elapsed += duration
    meta = {k: plan[k] for k in ('chapter','title','source','listing','design')}
    meta.update(status='preproduction', scene_count=len(beats), total_target_sec=elapsed,
                images_generated=0, timing='estimated, no audio')
    texts = [json.dumps(x, ensure_ascii=False, indent=2) for x in (dict(meta, beats=beats), meta)]
    texts.append('\n\n'.join(b['narration_hi'] for b in beats))
    texts.append('\n\n'.join([f"# {n} · {meta['title']}", f'{len(beats)} stills · {elapsed}s estimated, no audio', *meta['source'], meta['listing'], *sections]))
    with tempfile.TemporaryDirectory(dir=root) as temp:
        for name, text in zip(files, texts):
            (Path(temp)/name).write_text(text+'\n')
        (Path(temp)/'scenes').mkdir()
        Path(temp).rename(folder)
subprocess.run([sys.executable, 'tools/check_series.py'], check=True)
links = json.loads((root/'drive.json').read_text())
print('Drive destination:', links.get(f'{n}_active', links.get(str(n), 'Resolve under '+links['parent'])))
for name in files:
    path = folder/name
    data = path.read_bytes()
    print(path, len(data), hashlib.md5(data).hexdigest())
