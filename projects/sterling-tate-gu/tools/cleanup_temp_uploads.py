#!/usr/bin/env python3
"""Verify archived temp upload images and remove only their temporary originals."""
from __future__ import annotations
import argparse, hashlib, json
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
CHECKS = REPO / 'manifests/upload_copy_checksums.json'
REPORT = REPO / 'manifests/cleanup_report.json'
ALLOWED_DIRS = {Path('/home/user/uploads').resolve(), Path('/home/user/google_drive').resolve()}
IMAGE_EXTS = {'.jpg', '.jpeg', '.png', '.webp', '.gif'}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def verify_archived(record: dict) -> dict:
    src = Path(record['source']).resolve()
    dst = (REPO / record['repo']).resolve()
    try:
        dst.relative_to(REPO)
    except ValueError:
        raise SystemExit(f'Abort: archive path escapes repo: {dst}')
    if src.parent not in ALLOWED_DIRS:
        raise SystemExit(f'Abort: unexpected source directory: {src}')
    if src.suffix.lower() not in IMAGE_EXTS:
        raise SystemExit(f'Abort: non-image in temp directory: {src}')
    if not dst.is_file():
        raise SystemExit(f'Abort: archived copy missing: {dst}')
    expected = record['sha256']
    dst_hash = sha256(dst)
    if dst_hash != expected:
        raise SystemExit(f'Abort: archived copy does not match recorded SHA-256: {dst}')
    result = {'temporary_source': str(src), 'archived_copy': str(dst), 'bytes': dst.stat().st_size, 'sha256': dst_hash}
    if src.exists():
        src_hash = sha256(src)
        if src.stat().st_size != dst.stat().st_size or src_hash != dst_hash:
            raise SystemExit(f'Abort: SHA/size mismatch: {src} vs {dst}')
        result['source_status'] = 'present_and_verified'
    else:
        result['source_status'] = 'already_removed'
    return result


def main() -> None:
    ap = argparse.ArgumentParser(description='Only deletes verified temporary image copies, never production media.')
    ap.add_argument('--confirm-cleanup', action='store_true', help='Required to actually delete the temporary files')
    args = ap.parse_args()
    if not CHECKS.is_file():
        raise SystemExit(f'Missing verification file: {CHECKS}')
    records = json.loads(CHECKS.read_text(encoding='utf-8'))
    sources = {Path(r['source']).resolve(): r for r in records}
    actual = set()
    for directory in ALLOWED_DIRS:
        if directory.exists():
            actual.update(p.resolve() for p in directory.rglob('*') if p.is_file())
    expected_sources = set(sources)

    # Idempotent success: after a completed cleanup, re-verify only the safe archived copies.
    if not actual and all(not p.exists() for p in expected_sources):
        if REPORT.is_file():
            previous = json.loads(REPORT.read_text(encoding='utf-8'))
            if previous.get('status') == 'verified_and_removed_temporary_copies':
                verified = [verify_archived(r) for r in records]
                if all(x['source_status'] == 'already_removed' for x in verified):
                    print(f'Already cleaned. Re-verified {len(verified)} archived copies; no files removed.')
                    return
        raise SystemExit('Abort: temp originals are missing and no completed cleanup report proves this script removed them.')

    if actual != expected_sources:
        extra = sorted(str(p) for p in actual - expected_sources)
        missing = sorted(str(p) for p in expected_sources - actual)
        raise SystemExit(f'Abort: temp upload dirs changed. Unlisted={extra}; missing={missing}')

    verified = [verify_archived(r) for r in records]
    if not args.confirm_cleanup:
        print(f'Verified {len(verified)} copies. No files removed. Re-run with --confirm-cleanup to remove only these temporary originals.')
        return

    report = {
        'status': 'verified_pending_removal',
        'utc_time': datetime.now(timezone.utc).isoformat(),
        'removed_count': 0,
        'verified_archives': verified,
        'preserved': 'All files in /home/user/output/sterling_part2, repo archive copies, Drive originals, root review sheets, and other project folders are outside the deletion scope.'
    }
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    removed = []
    for source in sorted(expected_sources):
        source.unlink()
        removed.append(str(source))
    for directory in ALLOWED_DIRS:
        if directory.exists() and not any(directory.iterdir()):
            directory.rmdir()
    report.update({
        'status': 'verified_and_removed_temporary_copies',
        'completed_utc_time': datetime.now(timezone.utc).isoformat(),
        'removed_count': len(removed),
        'removed_paths': removed,
        'verified_archives': [{**x, 'source_status': 'removed_after_verification'} for x in verified]
    })
    REPORT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    print(f'Removed {len(removed)} verified temporary upload copies; report: {REPORT}')


if __name__ == '__main__':
    main()
