# Voice selection and narration handoff

- Production status/timing JSONs for Chapters 45/46 and 51–55 record the historical narrator alias `voice-10`. This is a source-history clue, not a portable tool ID.
- User-uploaded audition screenshot `Screenshot_20261210_230607.jpg` asks to use the **second sample (~17 seconds)** instead of the selected 15-second one, and resend a sample for confirmation. Some of the message is obscured; do not guess missing words. File cross-check: `Screenshot_20261210_130927.jpg` is the manhua illustration reference, not the audition UI.
- A skipped audition previously auto-assigned `voice-12`. The user did **not** choose it; it is not approved and was not used.
- A fresh Hindi audition returned `voice-13`; the user selected this voice and explicitly approved the confirmation sample. Approved reference: `audio/voice_profile/approved_voice_reference.wav`, 17.56 seconds, 24 kHz mono, SHA-256 `347f935b8d8507532922f951eba8f0e400c9a7db69eb1b0192a6a65a592a0dde`.
- The approved shared profile is `approved-hindi-narrator-2026-12-10`; see root `voice_profiles/approved_hindi_narrator/PROFILE.json`. `voice-13` itself is session-specific. In a later session, use the reference sample to re-audition and ask before substituting; maintain the same approved voice across chapters and, where supported, across all manhua.
- Preserve the approved Hindi script exactly after user approval. Split speech at sentence boundaries to fit current tool limits, use one approved voice across all chunks, then record actual chunk durations. Actual audio duration controls image timing.
- The final 51–55 narration MP3 segments remain in the original workspace media inventory, not wholesale in this Git handoff. See `manifests/source_media_manifest.csv`.
