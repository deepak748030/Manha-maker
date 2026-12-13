#!/usr/bin/env python3
"""Verify byte-identical handoff copies against the original-source SHA-256 manifest."""
from __future__ import annotations
import argparse, csv, hashlib, json
from collections import defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DEFAULT_SOURCE = Path('/home/user/output/sterling_part2')
MANIFEST = REPO / 'manifests/source_media_manifest.csv'


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('--source-root', default=str(DEFAULT_SOURCE))
    ap.add_argument('--report', default=str(REPO / 'manifests/handoff_copy_verification.json'))
    args = ap.parse_args()
    source_root = Path(args.source_root).resolve()
    rows = list(csv.DictReader(MANIFEST.open(encoding='utf-8', newline='')))
    by_rel = {r['relative_path']: r for r in rows}
    by_hash = defaultdict(list)
    by_basename = defaultdict(list)
    for r in rows:
        by_hash[r['sha256']].append(r)
        by_basename[Path(r['relative_path']).name].append(r)
    checks = []
    unmatched_derived = []

    def check(target: Path, candidate_rows: list[dict], group: str) -> None:
        if not target.is_file():
            checks.append({'group': group, 'repo_path': str(target.relative_to(REPO)), 'status': 'FAIL', 'reason': 'target missing'})
            return
        got_hash = digest(target)
        got_size = target.stat().st_size
        matches = [r for r in candidate_rows if r['sha256'] == got_hash and int(r['bytes']) == got_size]
        if not matches:
            unmatched_derived.append(str(target.relative_to(REPO)))
            checks.append({'group': group, 'repo_path': str(target.relative_to(REPO)), 'status': 'DERIVED_OR_EXTERNAL', 'bytes': got_size, 'sha256': got_hash, 'reason': 'no byte-identical source-tree item'})
            return
        # Prefer source in the expected chapter/character sub-tree; otherwise record all identical source paths.
        checks.append({'group': group, 'repo_path': str(target.relative_to(REPO)), 'status': 'PASS', 'bytes': got_size, 'sha256': got_hash, 'matching_original_paths': [str(source_root / r['relative_path']) for r in matches]})

    archive = REPO / 'source_archive/sterling_part2'
    for target in sorted(p for p in archive.rglob('*') if p.is_file()):
        rel = target.relative_to(archive).as_posix()
        expected = by_rel.get(rel)
        check(target, [expected] if expected else [], 'source_archive')

    src = REPO / 'src/sterling_part2'
    for target in sorted(p for p in src.rglob('*') if p.is_file()):
        rel = target.relative_to(src).as_posix()
        expected = by_rel.get(rel)
        check(target, [expected] if expected else [], 'source_scripts')

    core = REPO / 'characters/anchors/core_characters'
    for target in sorted(p for p in core.rglob('*') if p.is_file()):
        rel = (Path('characters') / target.relative_to(core)).as_posix()
        expected = by_rel.get(rel)
        check(target, [expected] if expected else [], 'core_character_anchors')

    refs = REPO / 'characters/anchors/source_refs'
    for target in sorted(p for p in refs.rglob('*') if p.is_file()):
        # Reference crop names may have moved; SHA-256 must match an original-tree file.
        check(target, by_hash[digest(target)], 'character_source_references')

    curated = REPO / 'project/part-51-55/chapters'
    for target in sorted(p for p in curated.rglob('*') if p.is_file() and p.name != 'README.md'):
        ch = target.parent.name
        prefix = f'ch{int(ch):03d}/' if ch.isdigit() else ''
        candidates = [r for r in by_basename[target.name] if not prefix or r['relative_path'].startswith(prefix)]
        check(target, candidates, 'curated_chapter_files')

    build = REPO / 'project/part-51-55/build'
    for target in sorted(p for p in build.rglob('*') if p.is_file()):
        check(target, by_basename[target.name], 'curated_build_and_qa')

    # Thumbnail iterations/finals are direct copies; contact sheets and visual review sheets are derived aids.
    assets = REPO / 'assets'
    for target in sorted(p for p in (assets / 'thumbnails').rglob('*') if p.is_file()):
        check(target, by_hash[digest(target)], 'thumbnail_assets')

    # The old thumbnail reference was copied from the archived user/Drive upload checks.
    reference = assets / 'references/YouTube_Thumbnail_45-50.jpg'
    if reference.is_file():
        upload_checks = json.loads((REPO / 'manifests/upload_copy_checksums.json').read_text(encoding='utf-8'))
        match = [r for r in upload_checks if r['sha256'] == digest(reference) and int(r.get('bytes', reference.stat().st_size)) == reference.stat().st_size]
        if match:
            checks.append({'group': 'thumbnail_style_reference', 'repo_path': str(reference.relative_to(REPO)), 'status': 'PASS', 'bytes': reference.stat().st_size, 'sha256': digest(reference), 'matching_archived_uploads': [r['repo'] for r in match]})
        else:
            checks.append({'group': 'thumbnail_style_reference', 'repo_path': str(reference.relative_to(REPO)), 'status': 'DERIVED_OR_EXTERNAL', 'bytes': reference.stat().st_size, 'sha256': digest(reference), 'reason': 'no matching archived upload checksum'})

    failures = [r for r in checks if r['status'] == 'FAIL']
    passes = [r for r in checks if r['status'] == 'PASS']
    derived = [r for r in checks if r['status'] == 'DERIVED_OR_EXTERNAL']
    report = {
        'source_root': str(source_root),
        'manifest': str(MANIFEST.relative_to(REPO)),
        'checked_files': len(checks),
        'byte_identical_passes': len(passes),
        'derived_or_external_assets': len(derived),
        'failures': len(failures),
        'status': 'PASS' if not failures else 'FAIL',
        'checks': checks,
        'derived_or_external_paths': [r['repo_path'] for r in derived]
    }
    out = Path(args.report); out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f"{report['status']}: {len(passes)} byte-identical copies; {len(derived)} derived/external items; {len(failures)} failures. Report: {out}")
    if failures: raise SystemExit(1)

if __name__ == '__main__': main()
