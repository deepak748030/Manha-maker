#!/usr/bin/env python3
"""Validate that manhua project data stays in unique, self-contained namespaces."""
from __future__ import annotations
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ROOT / 'projects'
REQUIRED_FILES = ['README.md', 'AGENTS.md', 'PROJECT.yaml']
REQUIRED_DIRS = ['assets', 'characters', 'corrections', 'docs', 'feedback', 'history', 'manifests', 'prompts', 'source_archive']
PROJECT_ID_RE = re.compile(r'^project_id:\s*["\']?([^"\'\s#]+)')
NAME_RE = re.compile(r'^series_name:\s*["\']?(.+?)["\']?\s*(?:#.*)?$')
ROOT_ALLOWED = {'README.md', 'AGENTS.md', '.gitignore', 'requirements.txt', 'projects', 'templates', 'tools', 'voice_profiles', '.git', '.github', '.venv', 'README_old.md'}


def fields(path: Path) -> tuple[str | None, str | None]:
    project_id = name = None
    for line in path.read_text(encoding='utf-8').splitlines():
        if project_id is None:
            m = PROJECT_ID_RE.match(line.strip())
            if m: project_id = m.group(1)
        if name is None:
            m = NAME_RE.match(line.strip())
            if m: name = m.group(1).strip().strip('"\'')
    return project_id, name


def main() -> None:
    errors = []
    if not PROJECTS.is_dir():
        raise SystemExit('FAIL: missing projects/ directory')
    unexpected = sorted(p.name for p in ROOT.iterdir() if p.name not in ROOT_ALLOWED)
    if unexpected: errors.append(f'project-specific or unexpected items at root: {unexpected}')
    dirs = sorted(p for p in PROJECTS.iterdir() if p.is_dir())
    ids = set()
    for d in dirs:
        for file in REQUIRED_FILES:
            if not (d / file).is_file(): errors.append(f'{d.name}: missing {file}')
        for subdir in REQUIRED_DIRS:
            if not (d / subdir).is_dir(): errors.append(f'{d.name}: missing {subdir}/')
        cfg = d / 'PROJECT.yaml'
        if not cfg.is_file(): continue
        pid, name = fields(cfg)
        if not pid: errors.append(f'{d.name}: PROJECT.yaml missing project_id')
        elif pid != d.name: errors.append(f'{d.name}: project_id {pid!r} must match folder slug')
        elif pid.casefold() in ids: errors.append(f'duplicate project_id: {pid}')
        else: ids.add(pid.casefold())
        if not name: errors.append(f'{d.name}: PROJECT.yaml missing series_name')
        if not (d / 'project').is_dir() and not (d / 'chapters').is_dir():
            errors.append(f'{d.name}: expected project/ or chapters/ content directory')
    if not dirs: errors.append('projects/ contains no manhua project')
    gitignore = ROOT / '.gitignore'
    if gitignore.is_file() and '/projects/*/private_archive/' not in gitignore.read_text(encoding='utf-8'):
        errors.append('.gitignore must exclude each project private_archive/')
    if errors:
        print('\n'.join('FAIL: ' + e for e in errors))
        raise SystemExit(1)
    print(f'PASS: {len(dirs)} isolated manhua project(s): ' + ', '.join(d.name for d in dirs))
    print('PASS: unique project IDs, required per-project folders, root isolation and private-archive ignore rule.')

if __name__ == '__main__': main()
