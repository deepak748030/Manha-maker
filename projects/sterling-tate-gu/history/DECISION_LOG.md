# User decision log (append-only)

## Project continuity and QA
- Chapters 51–55 corrected full master is the authoritative completed video; earlier master must remain unchanged. The corrected full master was not to be re-uploaded unless the user explicitly requested it.
- Visual constraints: electric wheelchair consistency for Gu Tianwei; no manual/spoked substitution; Shawn’s charcoal hoodie/dark trousers at the Gu home; hotel sleepwear only in hotel scenes; Chapter 51 scene 010 phone rear/camera to viewer with display hidden toward the family.
- Persistent visual guidance and the user-feedback correction JSON must be kept and extended after each new correction.
- Full technical decode and A/V QA passed; full-program human listen-through was not performed.

## Thumbnail decisions
- User supplied `YouTube_Thumbnail_45-50.jpg` as style reference. New 51–55 thumbnail should be stronger/fuller rather than sparse.
- Explicit labels: `PART 51–55` and `HINDI` bottom-left as in reference.
- User later clarified to generate a fresh image rather than only update the previous image. Fresh selected generation is `youtube_thumbnail_new_base_v5.png` (option 1), with final 1920×1080 JPG `YouTube_Thumbnail_51-55_NEW.jpg`.
- Previous generated/edited versions are iterations and must not be treated as the current final.

## Metadata decisions
- Keep prior title exactly and change only the part range: `I Punched My Own Father to Be Thrown Out, But My Family Won’t Let Me Go! | Part 51–55 | Hindi`.
- Keep English description paragraph; replace the Devanagari paragraph with Hinglish written in Latin letters. Other tags, timestamps, and previous-link content remain in place.
- Add the user’s YouTube link as the previous video (Parts 45–50): `https://youtu.be/uhzM38DsknQ?si=ZfWhOwefWUE4n8w0`.

## Drive/repo decisions
- User explicitly asked for Drive hierarchy `manhua/part 51-55` and upload of the metadata file, thumbnail, and video. The corrected 51–55 master was therefore uploaded to that new folder; no earlier master was overwritten.
- User wants a GitHub-ready folder tree, **no ZIP**, with code/prompts/history/corrections/character refs and enough context for a new Arena session.
- Cleanup scope selected by user: archive user-uploaded images into the organized repo and verify copies before removing only temporary copies.
- Media strategy selected: code/docs/prompts/history in the repo, oversized media referenced from Drive/manifest. Existing raw source images/audio stay preserved in the original workspace; do not delete them.
- Repository is prepared for the user to upload to GitHub; no GitHub push/commit was made by the assistant.

## Multi-manhua, resource and continuity requirements (2026-12-10)
- User requires this repository to support multiple manhua, with a separate `projects/<slug>/` namespace for every title. Scripts, characters, reference images, prompts, narration, chapter data, feedback, QA, history and manifests must not mix across manhua.
- User-provided budgets: maximum 10 image outputs and 10 audio clips per turn, 2 GB RAM and 20 GB total workspace storage. After reaching a limit, a failure or ambiguity, stop and ask before retrying or moving to the next batch; retry only failed outputs after approval.
- User wants one consistent approved voice across all chapters and, where supported, all manhua. Voice IDs are session-specific; preserve the approved profile/sample and never treat a skipped or auto-assigned voice as approved. The first audition choice was skipped and auto-assigned `voice-12`; the user did not choose it, so it remains unapproved and was not used.
- In a later fresh Hindi audition, the user selected `voice-13` and explicitly approved the 17.56-second reference. The approved sample, SHA-256 and shared scope are recorded in `audio/voice_profile/README.md`, `prompts/VOICE_SELECTION.md` and root `voice_profiles/approved_hindi_narrator/PROFILE.json`. `voice-13` is session-specific; re-audition against the approved sample and ask before substituting in a future session.
- Character faces/identity and story-accurate clothing must stay exact; do not invent an outfit change when the story does not change it. Track character seat/position, car driver/road side, left/right orientation, camera/prop direction and geography from shot to shot.
- After every video render, perform full-decode and measured audio/video sync checks (stream starts, duration/end drift, frame/sample rates, chapter joins), listen to key points, fix failures and report the measured tolerance. Do not claim perfect sync without evidence.
- User asks the process to improve from feedback: log each correction/failure and prevention rule in the correct project, re-read it before the next batch, and share only generic workflow improvements across manhua.
