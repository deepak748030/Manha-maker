# The Legendary Eye Master! I Create the Heavens and Earth With My Own Eyes — isolated manhua project

- **Project ID:** `legendary-eye-master`
- **Primary language:** Hindi
- **State:** New project scaffold. No project-specific assets have been generated or approved; the shared Hindi narrator reference is available where supported.

## First steps
1. Confirm `series_name` is the verified official manhua title, or the official source-novel title requested by the user. Preserve exact official wording and add its source URL to `PROJECT.yaml`; ask if title, adaptation or transliteration is ambiguous. Derive the project slug from that name; do not invent a recap/protagonist-based title.
2. Read this folder's `AGENTS.md` and complete `PROJECT.yaml` with source/translation/style details.
2. Create a project-specific character Bible, character IDs and approved visual anchors before generating story images.
3. Put each chapter under `chapters/`; keep its script, beats, selected prompts, images/audio references, QA and feedback together.
4. For Hindi narration, use the shared user-approved reference in `../../voice_profiles/approved_hindi_narrator/` where the current tool supports it. Voice IDs are session-specific: re-audition against the sample in a new session and ask before substituting. For another language or unsupported tool, ask before choosing a replacement. A checksum-identical project-local sample copy is optional for a standalone handoff; update `PROJECT.yaml` if you make one.
5. Record every user correction in `feedback/` and update `corrections/` before the next generation batch.
6. Keep all story-specific media, manifests, feedback and Drive URLs inside this project namespace. The shared approved Hindi voice reference in the repository root is the sole cross-project asset exception.
7. After each video render, complete the synchronization and decode checklist in `quality/` before delivery.

## Resource-safe generation
Use batches of at most 10 image outputs and 10 audio clips per turn, respecting lower platform limits. After a cap, failed output, or ambiguous result, stop and ask before retrying or proceeding. Stay within the user-provided 2 GB RAM / 20 GB workspace storage budget; avoid unnecessary copies of large source media.
