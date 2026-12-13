# Shared and project-local voice profile reference

The repository's only deliberate cross-project media asset is the user-approved Hindi narrator profile at `../../../../voice_profiles/approved_hindi_narrator/` (from this file). `PROJECT.yaml` points to its profile and short reference sample. Use it for Hindi narration only where the current language/tool supports it.

Voice IDs are session-specific. In a new session, audition against the approved sample and ask before substituting. Do not treat skipped or automatic voice assignments as approval. The shared Hindi approval does not approve a different language/accent or an unsupported voice model.

A checksum-identical copy under this project's `audio/voice_profile/` is optional for standalone handoff. If you add one, verify SHA-256 against the root `PROFILE.json` and update `PROJECT.yaml` to record its local path. Keep all project-specific narration and other audio inside this project; never add unrelated cross-project assets here.
