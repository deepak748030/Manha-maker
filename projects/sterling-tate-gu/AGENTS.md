# Agent instructions for this project

Before doing any work in a fresh session, read `README.md`, `docs/START_HERE.md`, `docs/MASTER_HANDOFF_PROMPT.md`, `characters/CHARACTER_BIBLE.md`, `corrections/FEEDBACK_REGISTER.md`, `history/DECISION_LOG.md`, and `manifests/drive_manifest.json`.

## Non-negotiable continuity and preservation rules
- Treat the latest user correction as authoritative. Never silently revert or discard earlier user feedback.
- Preserve prior masters and uploaded outputs. Do not replace, delete, or re-upload a video unless the user explicitly asks. The corrected 51–55 master was explicitly uploaded to a new Drive folder; the 45–50 master remains unchanged.
- Gu Tianwei’s chair is a powered electric wheelchair with a consistent black/charcoal design, joystick, enclosed motor-wheel housings and small casters. Do not substitute a manual/spoked wheelchair.
- Chapter 51 scene 010: the phone’s rear casing/camera module faces the viewer; the display faces inward toward the family and is not visible from this angle.
- Shawn is fully dressed in his charcoal hoodie and dark trousers in Gu-family-home scenes. Hotel sleepwear is limited to hotel scenes.
- Keep character identity, hairstyle, clothing, scene geography and character roles consistent. Use the supplied anchors and read the saved correction JSON before prompting.
- One distinct image per narrative beat; avoid repeated frames, unintended extra characters, sparse thumbnail layouts and text glitches.
- Exact thumbnail text should be typeset after image generation when needed: `PART 51–55` upper-right in bold yellow/black-outline style; `HINDI` lower-left in white/black-outline style, following the 45–50 reference.
- For metadata, preserve the previous part’s title wording and change only the part range unless the user asks otherwise. Description may be English plus Hinglish in Latin letters. Keep the supplied 45–50 YouTube link as the previous-video link.
- Never delete production images/audio or feedback files as “cleanup.” Current approved cleanup only covers temporary copies in `/home/user/uploads` and `/home/user/google_drive`, after verified archival. Original production media remains intact.

## Reproducible production behavior
- Follow `docs/END_TO_END_WORKFLOW.md` and the chapter-specific prompt/timing/QA files in `source_archive/sterling_part2/`.
- Estimate runtime from actual TTS audio and scene timing, not only character count. Present character count, duration estimate, and scene count before production when a new chapter plan requires user approval.
- Historical production records use alias `voice-10`. The user has now approved the shared Hindi reference `audio/voice_profile/approved_voice_reference.wav` (17.56 seconds; profile `approved-hindi-narrator-2026-12-10`). Current-session ID `voice-13` is not portable; in a new session, audition against the approved reference before generating speech. The original screenshot request was for the second ~17-second option; see `prompts/VOICE_SELECTION.md`.
- Compile in chapter order, keep video and audio tempo aligned, and run full decode, resolution/frame-rate, chapter-boundary, and A/V-sync checks. Use the QA gates in `docs/QA_AND_FEEDBACK.md`.
- Preserve all candidates and rejected versions with a clear status; mark rejected/superseded assets so they are never used accidentally.

## Tools and session portability
- Tool availability and connector IDs can change by Arena session. Inspect tools/connectors in the new session before use; never invent Drive IDs or assume a voice ID will persist.
- For Google Drive, discover the connector tools first, use only returned tool names/schema, and use IDs/links from `manifests/drive_manifest.json`.
- Image and speech generation are model/session-dependent. A prompt and selected output are preserved here, but generative results are not guaranteed bit-for-bit identical. Do not claim otherwise; keep the approved final files as ground truth.
- Maintain a concise decision/action log. Preserve visible user instructions and outcomes; do not store or expose hidden chain-of-thought.

## Multi-manhua, resource and continuity rules
- This folder is only project `sterling-tate-gu`. Any other manhua must be created under a separate `projects/<slug>/` with its own character Bible/anchors, scripts, prompts, media, QA, corrections, feedback, history, manifests and Drive links. Never mix series-specific data.
- User-provided caps: no more than 10 image outputs and 10 audio clips per turn; working budget 2 GB RAM and 20 GB total workspace storage. Respect lower current tool limits and avoid duplicating large media.
- At a cap, failure or ambiguity, stop and ask before retrying or starting the next batch. Retry only failed outputs after approval; never redo successful images/audio or silently skip a failed item.
- User wants the same approved voice across chapters and, where supported, across all manhua. Use the checksum-verified shared profile `approved-hindi-narrator-2026-12-10` in the root `voice_profiles/` directory and this project's identical `audio/voice_profile/approved_voice_reference.wav`. `voice-13` is session-specific. Earlier `voice-10` is a legacy source alias. Skipped auto-assignment `voice-12` is not approved and must not be used.
- Keep face/identity traits and source-accurate clothes stable. If the story does not call for a change, do not change clothing, character seat/position, vehicle driver/road side, left/right orientation, props or camera geography. Specify whether left/right is relative to the vehicle, character or camera.
- After every render, check full decode, stream start times, durations/drift, frame/sample rates, joins and representative dialogue/action moments; listen at the start, joins and ending. Record measured tolerance (one frame at 25 fps is 0.04 s) and results; fix failures before delivery. Never claim perfect sync without evidence.
- Append every user correction or QA failure, affected scene/assets, fix, verification and prevention rule to this project's feedback/corrections/history. Apply the updated rule before the next batch. Only generic process lessons may cross project boundaries.
