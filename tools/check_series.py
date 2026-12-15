"""Check single-series layout, external manifests and approved character assets."""
import hashlib
import subprocess
import json
from pathlib import Path

projects = Path(__file__).resolve().parents[1] / 'projects'
root = projects / 'adopted-fake-young-master'


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


check([p for p in projects.iterdir() if p.is_dir()] == [root], 'Unexpected project')
characters = root / 'characters'
cast = json.loads((characters / 'cast.json').read_text())['cast']
for key, person in cast.items():
    check(person['relation'] and person['name'], key)
    if person['status'] == 'approved':
        check(person.get('approval') and person.get('anchors'), key)
    if person.get("anchors"):
        folder = characters / 'anchors' / key
        for name, sha in person['anchors'].items():
            path = (folder / name).resolve()
            check(folder.resolve() in path.parents and digest(path) == sha, name)

for folder in sorted((root / 'chapters').iterdir()):
    if not folder.is_dir():
        continue
    n = folder.name
    beats = json.loads((folder / f'chapter{n}_beats.json').read_text())['beats']
    if not (folder / 'images.json').exists():
        status = json.loads((folder / f'chapter{n}_preproduction_status.json').read_text())
        check(status['status'] == 'preproduction' and len(beats) == status['scene_count'] > 0, n)
        narration = (folder / f'Chapter_{n}_Hindi_Narration.txt').read_text().strip()
        summary = (folder / f'Chapter_{n}_BeatSync_Summary.md').read_text()
        check(narration == '\n\n'.join(b['narration_hi'] for b in beats), n)
        elapsed = 0
        for i, b in enumerate(beats, 1):
            check(b['beat_id'] == f'b{i:02}' and b['image_path'] == f'scenes/ch{n}_s{i:02}.jpg', n)
            check(b['start_sec'] == elapsed and b['target_duration_sec'] > 0, n)
            elapsed += b['target_duration_sec']
            check(b['end_sec'] == elapsed and b['narration_hi'].replace('\n\n', ' ') in summary, n)
            check(b['prompt'] and set(b['cast']) <= cast.keys(), n)
        check(elapsed == status['total_target_sec'], n)
        print(n, len(beats), 'planned beats OK')
        continue
    rows = json.loads((folder / 'images.json').read_text())
    check(len(rows) == len(beats) > 0, n)
    for i, (row, beat) in enumerate(zip(rows, beats), 1):
        path = folder / beat['image_path']
        check(row['name'] == path.name == f'ch{n}_s{i:02}.jpg', path)
        check(row['sha256'] == beat['sha256'] and row['bytes'] > 0, path)
        if path.exists():
            check(path.stat().st_size == row['bytes'] and digest(path) == row['sha256'], path)
    print(n, len(rows), 'manifest entries OK')

# Include staged files; ignore local production media.
registered = {(characters / 'anchors' / key / name).resolve()
              for key, person in cast.items() for name in person.get('anchors', {})}
repo = projects.parent
for raw in subprocess.check_output(['git', 'ls-files', '-z'], cwd=repo).split(b'\0'):
    if not raw:
        continue
    path = repo / raw.decode()
    if path.suffix.lower() in {'.png', '.jpg', '.jpeg', '.gif', '.webp', '.avif', '.svg', '.bmp', '.tiff'}:
        check(path.resolve() in registered, f'Not a registered reference: {path}')
