#!/usr/bin/env python3
"""Build a SHA-256 manifest for the original Sterling project media/source tree."""
from __future__ import annotations
import argparse, csv, hashlib, json, os
from collections import Counter, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DEFAULT_ROOT = os.environ.get('STERLING_ROOT', '/home/user/output/sterling_part2')
TEXT_EXTS = {'.py', '.json', '.txt', '.md', '.csv', '.ffconcat', '.ffmeta', '.yaml', '.yml', '.toml', '.cfg', '.ini', '.sh', '.xml'}

def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def kind(path: Path) -> str:
    ext = path.suffix.lower()
    if ext in {'.png', '.jpg', '.jpeg', '.webp', '.gif'}: return 'image'
    if ext in {'.mp3', '.wav', '.m4a', '.aac', '.flac', '.ogg'}: return 'audio'
    if ext in {'.mp4', '.mov', '.mkv', '.webm'}: return 'video'
    if ext in {'.zip', '.tar', '.gz', '.7z'}: return 'archive'
    if ext in TEXT_EXTS: return 'text_or_code'
    return 'other'

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=DEFAULT_ROOT, help='Original project root to scan')
    ap.add_argument('--csv', default=str(REPO / 'manifests/source_media_manifest.csv'))
    ap.add_argument('--summary', default=str(REPO / 'manifests/workspace_inventory.json'))
    args = ap.parse_args()
    root = Path(args.root).expanduser().resolve()
    if not root.is_dir(): raise SystemExit(f'Project root not found: {root}')
    all_files = sorted(p for p in root.rglob('*') if p.is_file())
    excluded_files = [p for p in all_files if '__pycache__' in p.parts or p.suffix.lower() == '.pyc']
    excluded_set = set(excluded_files)
    files = [p for p in all_files if p not in excluded_set]
    out_csv = Path(args.csv); out_csv.parent.mkdir(parents=True, exist_ok=True)
    counts, sizes = Counter(), defaultdict(int)
    total = 0
    with out_csv.open('w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['relative_path','original_workspace_path','bytes','sha256','category','extension'])
        writer.writeheader()
        for i, p in enumerate(files, 1):
            size = p.stat().st_size; cat = kind(p); ext = p.suffix.lower() or '[none]'
            writer.writerow({'relative_path':p.relative_to(root).as_posix(),'original_workspace_path':str(p),'bytes':size,'sha256':sha256(p),'category':cat,'extension':ext})
            counts[cat] += 1; sizes[cat] += size; total += size
            if i % 100 == 0: print(f'hashed {i}/{len(files)} files', flush=True)
    summary = {
        'root': str(root), 'file_count': len(files), 'total_bytes': total,
        'total_gib': round(total / (1024**3), 4),
        'full_tree_file_count': len(all_files),
        'full_tree_total_bytes': sum(p.stat().st_size for p in all_files),
        'excluded_file_count': len(excluded_files),
        'excluded_total_bytes': sum(p.stat().st_size for p in excluded_files),
        'excluded_files': [{'relative_path': p.relative_to(root).as_posix(), 'bytes': p.stat().st_size, 'sha256': sha256(p)} for p in excluded_files],
        'counts_by_category': dict(counts),
        'bytes_by_category': dict(sizes),
        'manifest_csv': str(out_csv),
        'hash': 'SHA-256 per manifest file',
        'excluded': ['generated __pycache__ directories and *.pyc bytecode; listed in this inventory but not in the source/media SHA-256 CSV']
    }
    Path(args.summary).write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(summary, ensure_ascii=False, indent=2))

if __name__ == '__main__': main()
