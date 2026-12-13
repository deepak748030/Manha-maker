# User feedback register — carry-forward rules

This is the concise operational form of the user’s visual, metadata and packaging instructions. Full structured records are in `ch51_55_user_feedback_corrections.json` and `ch51_55_visual_corrections.json`.

## Visual corrections already applied in the 51–55 master
- **Chapter 51, scene 010 — phone orientation:** show rear casing and camera module to the viewer; display faces inward to the family, hidden from the camera.
- **Chapter 54, scenes 001, 010, 011, 012, 013, 014 and 018 — wheelchair:** use the consistent black/charcoal powered electric chair, not a manual/spoked chair. The appearance-only reference for Gu Tianwei is separate from the wheelchair-design reference.
- **Chapter 53, scenes 038–041, 043–045 — wardrobe:** Shawn must be fully clothed in the charcoal hoodie and dark trousers in Gu-family-home scenes. Keep hotel sleepwear only in the hotel sequence. Scene 042 is a sepia flashback and has no Shawn.
- Earlier visual audit replacements: Ch. 51 scenes 035–036 (Sean/Shawn identity), Ch. 52 scenes 005 and 026–029 (identity/outfit), Ch. 53 scene 039 (Gu Qingwan outfit). Use the final user-feedback rebuild frames, not old candidates.

## Voice selection preference
- `Screenshot_20261210_230607.jpg` requests the **second audition sample (~17 seconds)** rather than the selected 15-second one and asks for a resend for confirmation. Some screenshot text is obscured; see `prompts/VOICE_SELECTION.md` and do not infer missing words. The actual file `Screenshot_20261210_130927.jpg` is the manhua illustration reference, not the audition UI.
- The user selected a fresh Hindi audition and explicitly approved `audio/voice_profile/approved_voice_reference.wav` (17.56 seconds, 24 kHz mono; SHA-256 `347f935b8d8507532922f951eba8f0e400c9a7db69eb1b0192a6a65a592a0dde`). Use the shared profile `approved-hindi-narrator-2026-12-10` across chapters and, where supported, across all manhua. `voice-13` is session-specific; in a new session, re-audition against the reference and ask before substituting.
- `voice-12` was an auto-assignment after a skipped choice; the user did not select it and it was not used. Never treat skipped/automatic voice assignment as approval.

## Thumbnail feedback (latest final)
- Use the 45–50 thumbnail as a style reference, but make the 51–55 thumbnail fresh and fuller, not sparse.
- Exact labels: `PART 51–55` at upper-right and `HINDI` at lower-left, styled like the reference (yellow/black-outline title; white/black-outline language badge).
- Final new selected thumbnail is `assets/thumbnails/final/YouTube_Thumbnail_51-55.jpg`. A prior corrected version is preserved as an iteration, not the current final.

## Title/description/tags feedback
- Keep the existing Part 45–50 title wording exactly and only change the part range: `I Punched My Own Father to Be Thrown Out, But My Family Won’t Let Me Go! | Part 51–55 | Hindi`.
- Description has an English paragraph plus a Hinglish paragraph in Latin letters (Hindi meaning, like the user’s Roman-script chat). Do not use Devanagari for the Hinglish paragraph unless asked.
- Include the user-confirmed previous video link for Chapters 45–50: `https://youtu.be/uhzM38DsknQ?si=ZfWhOwefWUE4n8w0`.
- Keep hashtags/tags relevant and the YouTube tags field under 500 characters.

## File/Drive scope feedback
- No ZIP. Use a clean folder tree suited to GitHub.
- Archive all temporary user-upload copies, checksum-verify them, then remove the temp copies only. Preserve all production frames/audio/scripts and all feedback data.
- Store code/docs/prompts/history in the repo; keep oversized media referenced in Drive/manifest. This repo is not a complete copy of every raw frame/audio file.
- The user explicitly authorized upload of the corrected 51–55 master to the new Drive location; that did not authorize replacing any earlier video.
