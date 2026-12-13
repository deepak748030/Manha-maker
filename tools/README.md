# Repository-wide tools

These scripts operate only on project folder structure; project media operations live inside each project's `tools/` folder.

- `create_manhua_project.py --name "Series Title" --slug series-title --language "Hindi"` creates an isolated project namespace from the template. It refuses an existing slug and never copies another project's media.
- `validate_multi_manhua_repo.py` verifies unique project IDs, required project-local structure and no project-specific asset directories at repository root.

Run from the repository root. For project-specific render, manifest, cleanup or QA tools, `cd projects/<slug>/` and read that project's `tools/README.md`.
