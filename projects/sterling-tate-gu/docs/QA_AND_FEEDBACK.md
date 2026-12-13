# QA gates and carried-forward feedback

## Must-pass technical checks
- Full video decode: no FFmpeg decode errors.
- 16:9 frame, correct resolution/FPS/codec, expected total frame count, non-empty audio/video.
- Measure audio/video stream start offsets, end/duration difference and drift (for 25 fps, ≤0.04 s / one frame target). Check actual start, chapter joins, representative dialogue/action moments and ending; listen to those points. Full decode/duration alone is not proof of perceptual sync.
- Each scene boundary corresponds to the selected image/audio beat; check joins, endpoints and representative frames in every chapter.
- No unintended black corners/borders after pan/zoom; motion remains subtle/smooth.
- Check chapter order/markers and final duration. Record test results in JSON and a human-readable note.
- Distinguish automated QA from a human listen-through and say explicitly if the latter was not done.

## Visual and story checks
- Correct characters and roles, stable face/identity/hair/skin tone, story-accurate wardrobe, props and location across adjacent scenes. Do not change clothes unless the story says so.
- Preserve who sits where, driver-seat/road side, left/right orientation, screen direction and vehicle geography; specify the reference frame for left/right. Keep a per-scene continuity state and update it only when the story or user requires a change.
- Gu Tianwei chair stays powered electric, never manual/spoked.
- Shawn’s home wardrobe is the charcoal hoodie/dark trousers; do not import hotel sleepwear into Gu-home scenes.
- Chapter 51 scene 010 phone direction is physically correct: rear/camera to viewer, hidden display to family.
- One distinct frame for each selected beat; no accidental reuse or near-identical run of wide shots.
- Thumbnail composition is rich/full; faces remain readable; exact title and HINDI tag are readable on mobile.

## 51–55 correction history (authoritative JSON also included)
1. Chapter 51 scene 010: replaced an image with the phone display visible from the back angle. The approved correction shows the phone rear/camera to the audience and hides the screen toward the family.
2. Chapter 54 scenes 001, 010–014 and 018: replaced inconsistent manual/spoked chairs with the consistent powered electric chair. Use the electric-wheelchair reference for chair construction and the separate Gu Tianwei appearance anchor for face/glasses/beige knit/tan trousers.
3. Chapter 53 scenes 038–045 (except sepia flashback 042): corrected Shawn to be fully dressed in the Gu family home. Hotel sleepwear belongs only to hotel scenes.
4. Earlier visual audit: Chapters 51 scenes 035–036 and Chapter 52 scenes 005, 026–029 had Shawn identity/outfit mismatches; Chapter 53 scene 039 had Gu Qingwan wardrobe drift. Corrected frames are recorded in the source JSON.
5. Previous planning estimates can be stale: Chapter 52’s earlier 7:30/68×4s plan was superseded by actual voice runtime and the final 30-beat rebuild.
6. Thumbnail: user repeatedly specified both labels. Fresh final must show `PART 51–55` upper-right and `HINDI` lower-left like the 45–50 reference; do not merely describe the fix without presenting/saving the image.

## Improvement loop
When a user flags an issue:
1. Save the exact user instruction and affected chapter/scene/file in `corrections/FEEDBACK_REGISTER.md` and JSON.
2. Preserve the old frame/video as a backup; create a new candidate with an explicit version name.
3. Visually inspect the candidate against the user reference and neighboring scenes.
4. Update the scene map/assembler input, render only the affected chapter when safe, then rebuild the full master if required.
5. Run the full QA gate again; never claim a path exists after a generation option was skipped.
6. Append the fix and prevention rule to `history/SESSION_HISTORY.md` and `history/DECISION_LOG.md`.
7. Work in batches of at most 10 image outputs and 10 audio clips per turn (respect lower tool caps), within 2 GB RAM / 20 GB storage. At a cap, failed output or ambiguity, stop and ask before retrying or starting the next batch; regenerate only failed items after approval.
8. Keep this correction in `projects/sterling-tate-gu/`. Share only generic workflow lessons with other manhua; never copy story/character/wardrobe/seat or visual assets across project slugs.
