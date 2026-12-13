# Project namespaces

Each manhua lives in a distinct directory named with a stable lowercase ASCII slug: `projects/<slug>/`. The folder name must match `project_id` in that project's `PROJECT.yaml`.

Current project:
- `sterling-tate-gu/` — Sterling/Tate/Gu, Hindi recap project, Parts 51–55 handoff.

For each new title, first verify its official manhua name or (if that is the name the user specifies) its source novel title from a reliable source. Preserve the official wording as `series_name`, record the source URL in `PROJECT.yaml`, and derive the ASCII slug from that title/transliteration. If titles/adaptations or transliteration are unclear, ask; never invent a descriptive or protagonist-based project name. Then run `python tools/create_manhua_project.py --name "<official title>" --slug <title-derived-slug>`. Do not rename the existing Sterling project. Never add a second title's characters, source pages, narration, images, prompts, episode notes, Drive links or feedback to an existing slug. Even if titles share character names or similar scenes, keep their files and IDs separate.

Generic process guidance belongs in repository-root `AGENTS.md`, `tools/`, or `templates/`. Story-specific knowledge belongs under its own `projects/<slug>/` directory. The only deliberate cross-project shared media exception is the user-approved narrator reference in root `voice_profiles/`; each project may keep a checksum-identical copy for standalone use. Run `python tools/validate_multi_manhua_repo.py` after changes.
