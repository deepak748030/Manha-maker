# Multi-Manhua Production Workspace

This repository is a **container for multiple separate manhua projects**. Each series gets its own namespaced directory under `projects/<slug>/`; do not put another series' scripts, characters, prompts, audio, images, feedback or manifests into an existing project's folder.

## Current project

- [`projects/sterling-tate-gu/README.md`](projects/sterling-tate-gu/README.md) — completed Hindi recap handoff for Sterling/Tate/Gu, Parts 51–55, with Drive links and reproducibility notes.
- [`projects/sterling-tate-gu/docs/VIDEO_PRODUCTION_TOOLCHAIN.md`](projects/sterling-tate-gu/docs/VIDEO_PRODUCTION_TOOLCHAIN.md) — verified local assembly/QA recipe and an explicit note that the prior YouTube URL-to-frame/transcript tool is not identified in the preserved record.

## Start another manhua

1. Confirm the title from a reliable source: use the official manhua title, or the official source-novel title when that is the canonical title the user wants. Preserve the exact title in its original/official wording; record a source URL in `PROJECT.yaml`. If adaptations or title/transliteration are ambiguous, ask rather than inventing a name.
2. Derive a unique, stable lowercase ASCII slug from that title (transliteration where appropriate); confirm it with the user if unsure.
3. Scaffold a new, isolated project folder:
   ```bash
   python tools/create_manhua_project.py --name "<official manhua or novel title>" --slug <title-derived-slug> --language "Hindi"
   ```
4. Read `templates/manhua_project/README.md` and the generated project `AGENTS.md` before adding files.
5. Keep that series' character Bible/anchors, chapter data, prompts, audio, visuals, feedback, QA, history and manifests entirely inside its project folder.
6. Run `python tools/validate_multi_manhua_repo.py` after adding or moving a project.
7. Build each chapter episode with `python tools/build_episode_video.py --chapter projects/<slug>/chapters/<nn>` (sub-shot pacing plan in the beats JSON; max ~15 s dwell per image), then gate delivery with `python tools/verify_av_sync.py <output.mp4> --fps 25`.
8. For masters over the upload cap, deliver verified chunks with `python tools/split_episode_for_delivery.py` (cuts at shot boundaries; each chunk independently playable).

## Global operating limits and safety

- Working limits supplied by the user: **up to 10 image outputs and 10 audio clips per turn**, **2 GB RAM**, **20 GB total workspace storage**. Treat these as hard budgets; check current platform limits if they change.
- After each capped batch, any failed generation, or any unclear scene state, stop and ask before retrying/regenerating or starting the next batch. Retry only failed items after user approval; do not duplicate successful outputs.
- Reuse one user-approved voice profile across all projects where the voice tool/language supports it. The current approved Hindi reference is in `voice_profiles/approved_hindi_narrator/`; its session ID is not portable. Keep an identical project-local copy if needed, and re-audition against the reference in a new session. Never treat an auto-assigned or skipped voice as approved.
- Every render must get post-render audio/video sync QA before delivery: full decode, stream timing/duration/start offsets, frame/sample rate checks, chapter seams, and human spot listening. Report measured sync tolerance honestly; do not call it “perfect” without evidence.
- Preserve project boundaries and user source data. No ZIP unless explicitly requested; no deleting production media without verified copies and explicit authorization.

## Repository layout

- `projects/` — one self-contained namespace per manhua.
- `voice_profiles/` — the single explicitly shared user-approved narrator reference, not story-specific media.
- `templates/manhua_project/` — scaffold/template for a new series.
- `tools/` — repo-wide project scaffold, isolation validator, and the episode build/QA/delivery tools (`build_episode_video.py`, `verify_av_sync.py`, `split_episode_for_delivery.py`).
- `requirements.txt` — shared Python dependencies; project-specific dependencies belong inside that project's directory.

No GitHub commit/push was made by the assistant at the time of the original 2026-12-10 handoff (correction: the repository now receives regular commits and pull requests). Upload the **repository root** if you want the multi-manhua layout and template; upload only one `projects/<slug>/` folder if you want to hand off a single series.
