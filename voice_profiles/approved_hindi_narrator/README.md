# Shared approved voice profile — Hindi narrator

This is the **only deliberate cross-project shared reference asset** in the repository. It exists to honor the user's request for one consistent narrator across chapters and, where language/tool support allows, across all manhua. Story-specific scripts, characters, images, prompts, feedback and outputs remain isolated in each `projects/<slug>/` folder.

- Profile details and sample SHA-256: `PROFILE.json`.
- Approved short reference: `approved_voice_reference.wav` (17.56 seconds, Hindi, 24 kHz mono).
- The current-session ID `voice-13` is not portable. In future sessions, audition against this reference and ask before any substitute.
- `voice-12` was auto-assigned after a skipped choice and is not approved.

Each project may keep an identical copy of the approved reference under its own `audio/voice_profile/` for a self-contained handoff. Verify the checksum against this profile. Do not add any other shared manhua data here.
