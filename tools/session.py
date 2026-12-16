"""Start one handoff per chat; record reviewed staged Git blobs before each commit."""
import argparse
import json
import re
import secrets
import subprocess
from pathlib import Path


def git(*args):
    return subprocess.check_output(['git', *args]).decode().strip()


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('action', choices=['start', 'record'])
parser.add_argument('key', nargs='?')
parser.add_argument('--note', help='Public scope, outcome and next step')
args = parser.parse_args()
branch = git('branch', '--show-current')
head = git('rev-parse', 'HEAD')
base = Path(git('rev-parse', '--show-toplevel')) / 'sessions'
base.mkdir(exist_ok=True)
if args.action == 'start':
    if args.key or args.note:
        parser.error('start generates its own key')
    key = 'NakliWaaris-' + secrets.token_hex(6).upper()
    path = base / (key + '.jsonl')
    event = dict(key=key, branch=branch, start_commit=head)
    with path.open('x', encoding='utf8') as out:
        print(json.dumps(event), file=out)
else:
    key = args.key or ''
    if not re.fullmatch('NakliWaaris-[A-F0-9]{12}', key) or not args.note:
        parser.error('record requires a key and --note')
    path = base / (key + '.jsonl')
    first = json.loads(path.read_text().splitlines()[0])
    if first['branch'] != branch or first['key'] != key:
        parser.error('Wrong branch or session')
    files = {}
    raw = subprocess.check_output(['git', 'diff', '--cached', '--raw', '--no-abbrev',
                                   '--no-renames', '-z', 'HEAD', '--', ':!sessions/'])
    fields = raw.decode().split('\0')[:-1]
    for header, name in zip(fields[::2], fields[1::2]):
        _, _, before, after, status = header.split()
        files[name] = dict(status=status, before=before, after=after)
    with path.open('a', encoding='utf8') as out:
        print(json.dumps(dict(parent=head, note=args.note, staged=files), ensure_ascii=False), file=out)
print(key)
