# Richest Man: Divine-Grade Reconstruct System — project-specific instructions

This folder is the only source of truth for project `richest-man-divine-grade-reconstruct-system`. Its `series_name` must be the verified official manhua title or the official source-novel title requested by the user; preserve exact official wording and record a source URL. Ask if title/adaptation/transliteration is ambiguous; never invent a recap or protagonist-based title. Do not import any other manhua's characters, assets, scripts, prompts or feedback into it.

## Before generating
- Read `PROJECT.yaml`, `characters/CHARACTER_BIBLE.md`, the current chapter script and all entries in `corrections/` and `feedback/`.
- Assign stable character IDs. Lock each approved face/appearance/anchor and record allowed wardrobe states. Add new characters to this project's Bible before generating them.
- Track each scene's character positions, seats, left/right orientation, prop locations, camera angle, driving side and current clothing in a project-local continuity state. Change these only when the source story requires it or the user approves it.
- Use the shared approved Hindi profile at `../../voice_profiles/approved_hindi_narrator/` for Hindi narration where the current tool supports it. Re-audition against the approved sample in a new session because voice IDs are session-specific; ask before substituting. For another language or unsupported tool, ask the user before selecting a replacement. An optional project-local sample copy must be checksum-identical to the shared reference. Never treat an auto-assigned voice as approved.

## Batch limits and questions
- Do not exceed the repository-wide limit of 10 image outputs and 10 audio clips in one turn, or any lower platform limit.
- After each cap or any failed/ambiguous generation, stop and ask whether to retry failed items or continue. Retry only failed items after approval; do not regenerate successful assets.
- Keep resource use within the user-provided 2 GB RAM and 20 GB storage budget. Keep large media external if needed and maintain checksums/verified links.

## QA and feedback
- After every render, check full decode and audio/video sync, stream starts/durations, frame rate/count, audio sample rate/channels, scene boundaries and chapter joins; listen to the beginning, joins and ending. Record measured tolerance and fix any failure before delivery.
- Append corrections and outcomes to this project's `feedback/`, `corrections/`, `history/` and `quality/`; never overwrite earlier feedback.
- Do not claim perfect sync, an approved voice, Drive presence or exact image/audio reproduction without verification.

## STUDIO SYSTEM (adopted 2026-12-16)
This repo is the production studio for "Richest Man: Divine-Grade Reconstruct System". The governing
production system is `projects/richest-man-divine-grade-reconstruct-system/studio/system/MASTER_SYSTEM_PROMPT.md`
("Elite Manhwa Studio Master V2.0", user-supplied). Persistent memory layers live in
`projects/richest-man-divine-grade-reconstruct-system/studio/{system,story,production,recovery}/`;
character database in `characters/CHARACTER_REGISTRY.md` + `CHARACTER_INDEX.json`. Fresh production
CHAPTER_01 lives in `production/CHAPTER_01/` with its Drive mirror folder 15h82JjuASNYfZHJ-LdBhVR0-1VZy5_7U.
Old ch01-ch03 production preserved in `chapters/` (never delete). Rules: `studio/system/PRODUCTION_RULES.md`.
