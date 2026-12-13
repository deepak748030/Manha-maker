#!/usr/bin/env python3
"""Create an isolated manhua project folder from the repository template."""
from __future__ import annotations
import argparse, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / 'templates' / 'manhua_project'
PROJECTS = ROOT / 'projects'
SLUG_RE = re.compile(r'^[a-z0-9]+(?:-[a-z0-9]+)*$')
DIRS = [
    'assets/characters', 'assets/images', 'assets/audio', 'assets/thumbnails',
    'audio/voice_profile', 'chapters', 'characters/anchors', 'corrections',
    'docs', 'feedback', 'history', 'manifests', 'metadata', 'outputs/drafts',
    'outputs/final', 'prompts', 'quality', 'source_archive', 'tools',
]
def yaml_escape(value: str) -> str:
    return value.replace('\\', '\\\\').replace('"', '\\"').replace('\n', ' ')


def voice_status(language: str) -> str:
    key = language.strip().casefold()
    if key in {'hindi', 'hi', 'hi-in', 'hindi (india)'}:
        return ('Shared user-approved Hindi reference; confirm current tool support and re-audition '
                'against the sample in this session. Ask before any substitute.')
    if not key or key in {'unspecified', 'unknown'}:
        return ('Shared user-approved Hindi reference is available, but project language/tool support '
                'is unverified. Confirm before use; re-audition in a new session and ask before substituting.')
    return (f'Shared Hindi reference only; support for {language!r} is unverified. '
            'Ask before using it or selecting a different voice.')


def render(template: Path, target: Path, values: dict[str, str]) -> None:
    text = template.read_text(encoding='utf-8')
    for key, value in values.items():
        text = text.replace(key, value)
    target.write_text(text, encoding='utf-8')


def main() -> None:
    ap = argparse.ArgumentParser(description='Scaffold a new isolated manhua project. No assets are copied.')
    ap.add_argument('--name', required=True, help='Verified official manhua title or requested official source-novel title')
    ap.add_argument('--slug', required=True, help='Unique lowercase ASCII slug derived from the official title/transliteration')
    ap.add_argument('--language', default='unspecified', help='Primary narration language')
    args = ap.parse_args()
    name = ' '.join(args.name.split())
    slug = args.slug.strip()
    language = ' '.join(args.language.split())
    if not name:
        raise SystemExit('--name cannot be blank')
    if not SLUG_RE.fullmatch(slug):
        raise SystemExit('--slug must use lowercase letters/numbers separated by single hyphens')
    PROJECTS.mkdir(parents=True, exist_ok=True)
    existing = {p.name.casefold() for p in PROJECTS.iterdir() if p.is_dir()}
    if slug.casefold() in existing:
        raise SystemExit(f'Project slug already exists: {slug}')
    target = (PROJECTS / slug).resolve()
    try:
        target.relative_to(PROJECTS.resolve())
    except ValueError:
        raise SystemExit('Refusing a project path outside projects/')
    if target.exists():
        raise SystemExit(f'Target already exists: {target}')
    values = {'{{slug}}': slug, '{{series_name}}': name, '{{language}}': language}
    yaml_values = {
        '{{slug}}': slug,
        '{{series_name}}': yaml_escape(name),
        '{{language}}': yaml_escape(language),
        '{{voice_profile_status}}': yaml_escape(voice_status(language)),
    }
    target.mkdir(parents=False)
    for rel in DIRS:
        (target / rel).mkdir(parents=True, exist_ok=True)
    for rel in ('README.md', 'AGENTS.md'):
        render(TEMPLATE / rel, target / rel, values)
    render(TEMPLATE / 'PROJECT.yaml', target / 'PROJECT.yaml', yaml_values)
    render(TEMPLATE / 'continuity_state_template.json', target / 'characters/continuity_state_template.json', values)
    notes = {
        'chapters/README.md': '# Chapters\n\nKeep each chapter script, beats, selected prompts, asset map, timing and QA in its own numbered folder. Do not mix chapter or series files.\n',
        'characters/CHARACTER_BIBLE.md': '# Character Bible\n\nAdd stable character IDs, verified descriptions, approved visual anchors, wardrobe states and continuity rules before image generation.\n',
        'corrections/README.md': '# Corrections\n\nStore structured, scene-specific correction records here. Apply them before the next batch and retain prior versions.\n',
        'feedback/FEEDBACK_REGISTER.md': '# Feedback Register\n\nAppend user feedback, what changed, which scenes/assets were affected, verification evidence and a prevention rule. Keep this project-specific.\n',
        'history/SESSION_HISTORY.md': '# Session History\n\nAppend visible decisions, actions, errors and outcomes. Preserve earlier entries.\n',
        'manifests/README.md': '# Manifests\n\nRecord per-file paths, sizes and SHA-256 values. Keep Drive links here only after verifying the exact destination file.\n',
        'quality/README.md': '# Quality assurance\n\nStore visual and audio/video sync QA reports here. Run full decode and sync checks after every render.\n',
        'outputs/README.md': '# Outputs\n\nKeep drafts and final exports clearly separated. Never overwrite an approved final without explicit user permission.\n',
        'assets/README.md': '# Assets\n\nKeep only this project’s approved and candidate images/audio references here; label selected vs rejected/candidate items.\n',
    }
    for rel, text in notes.items():
        (target / rel).write_text(text, encoding='utf-8')
    render(TEMPLATE / 'audio/voice_profile/README.md', target / 'audio/voice_profile/README.md', values)
    print(f'Created isolated project: {target}')
    print(f'Project ID: {slug}; language: {language}; no media or other-project assets copied.')
    print('Next: complete PROJECT.yaml, read AGENTS.md, define characters/voice/continuity, then run tools/validate_multi_manhua_repo.py.')

if __name__ == '__main__':
    main()
