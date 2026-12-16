"""Print a Drive fetch list or verify local copies. No network or writes."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / 'projects/adopted-fake-young-master'


def recent(target):
    folders = json.loads((PROJECT / 'drive.json').read_text())
    frames = []
    for folder in sorted((p for p in (PROJECT / 'chapters').iterdir()
                          if p.is_dir() and p.name.isdigit() and int(p.name) <= target),
                         key=lambda p: int(p.name)):
        manifest = folder / 'images.json'
        plan = json.loads((folder / f'chapter{folder.name}_beats.json').read_text())
        beats = plan['beats']
        if manifest.exists():
            rows = json.loads(manifest.read_text())
            if len(rows) != len(beats):
                raise ValueError(f'Incomplete manifest {folder.name}')
        else:
            rows = []
            for beat in beats:
                attempts = beat.get('attempts', [])
                if attempts and (beat.get('user_approved') or attempts[-1]['qa'] == 'accepted'):
                    rows.append(dict(attempts[-1], name=Path(beat['image_path']).name))
        for row in rows:
            frames.append((folder, row, folders.get(folder.name)))
    if len(frames) < 10:
        raise ValueError('Need ten reviewed frames; check chapter and manifests')
    return frames[-10:]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('chapter', type=int)
    parser.add_argument('--verify', action='store_true')
    args = parser.parse_args()
    errors = []
    for folder, row, url in recent(args.chapter):
        name = row['name']
        if Path(name).name != name or not name.startswith(f'ch{folder.name}_s'):
            raise ValueError(name)
        print(name, url or 'local only', row['bytes'], row['sha256'])
        if args.verify:
            for path in (folder / 'scenes' / name, ROOT / 'google_drive' / name):
                if (path.is_file() and path.stat().st_size == row['bytes'] and
                        hashlib.sha256(path.read_bytes()).hexdigest() == row['sha256']):
                    print('  verified:', path.relative_to(ROOT))
                    break
            else:
                errors.append(name)
    if errors:
        raise SystemExit('Missing or mismatched: ' + ', '.join(errors))


if __name__ == '__main__':
    main()
