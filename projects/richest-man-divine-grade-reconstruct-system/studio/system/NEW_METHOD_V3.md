# NEW_METHOD_V3.md — USER-DRIVEN REBUILD METHOD (2026-12-24) — SUPERSEDES v2 build approach
User feedback (verbatim intent): "chapter 1 ka end chapter 2 ke start se match nahi kar raha... images repeat nahi honi chahhiye... video and audios sahi se image se sync nahi hai... jitni image ho utna achha jitni jyada images bna sko utna badiya... video direct 20 chapter ki iksaath banana... aisa nahi hona chahhiye ki chapter 1 ka end chapter 2 ke start se match na ho... aisa lagta hai abhi jaise chapter change pe story kat gayi hai"

## 1. SENTENCE-LEVEL SYNC (fixes "video and audios sahi se image se sync nhi hai")
- Narration beats are sliced at SENTENCE boundaries (ffmpeg silencedetect on pauses; fallback = regenerate that beat per-sentence).
- EVERY sentence gets its OWN UNIQUE IMAGE. Image dwell = EXACT duration of its sentence audio. Image appears exactly when its words are spoken.

## 2. ZERO IMAGE REPEATS (fixes "images repeat nhi honi chahhiye... jitni jyada images utna badiya")
- No virtual cuts. No reused crops. Every shot in the video = a distinct generated image (sentence count = image count). More images is better.

## 3. SEAMLESS CHAPTER CHAINING (fixes "chapter change pe story kat gayi hai")
- Episode-ending lines ("आगे की कहानी अगले एपिसोड में!", "कहानी अभी बाकी है।") are REPLACED with smooth connective bridges into the next chapter's opening.
- Narration person/tenor unified across ALL chapters: third person past, protagonist "श्याऊई" (ch01 b09-b13 first-person "मैं" rewritten to third person, story content unchanged).
- Visual tone continuity at chapter boundaries (no jarring warm->dark jump without a bridging sentence/image).

## 4. COMBINED MULTI-CHAPTER VIDEO (user: "video direct 20 chapter ki iksaath banana")
- Chapters are produced sequentially and assembled into ONE continuous combined video (target: chapters 1-20 together; if the total exceeds practical size, consecutive combined parts with seamless joins — never story breaks).
- Delivery to Drive via RESUMABLE UPLOAD (user-provided proven method, see §6) for files >100MB.

## 5. STANDING RULES THAT REMAIN (never dropped)
- Colors/art style EXACTLY as approved ("color waghra aise hi rehne chahhiye") + verbatim style tail.
- Eye rule (LARGE dark pupils, dark brown irises, natural eyelids, never tiny pinprick, never zombie). Teacher attire rule (shitai maroon blazer; dong formal white shirt+pen+navy tie+charcoal suit). Role-appropriate clothing. Registry-locked cores.
- Voice-00 narration. Gate B inspection of EVERY image (reject->preserve->regen). Runtime reported in minutes; never shorter than 6:48.84 per chapter. Max dwell rule now naturally satisfied (sentence images are short). --allow-long-dwell BANNED.
- NOTHING permanently deleted ("kuch bhi delete wagehra nhi hona chahiye") — superseded outputs are ARCHIVED (ARCHIVE_SUPERSEDED_V2/), never destroyed. User's "sb delete karke again bnaao chapter 1 se" is executed as: old deliverables superseded/archived, complete fresh rebuild from chapter 1.

## 6. DRIVE RESUMABLE UPLOAD (user-provided proven 3-step method, 2026-12-24)
User states this uploaded 408 MB and 1,124 MB files successfully (overrides earlier "resumable blocked" note — TEST at delivery time):
- Step 1: Drive connector `initiate_resumable_upload` with file_name, mime_type, parent_id, file_size (exact bytes via stat -c '%s'), description -> returns session URI (7-day valid, pre-authorized).
- Step 2: bash + curl PUT in 100MB chunks (104857600, multiple of 256KiB; last chunk smaller) to the session URI with Content-Range headers.
- Step 3: complete only on `X-Goog-Upload-Status: final`; never print the session URI in chat; verify Drive-side size + link afterwards. Never compress/re-encode. Deliverable stays ONE untouched file.

## 7. MINIMUM IMAGE HOLD = 4 SECONDS (user rule, 2026-12-24 — "yaad rakhna")
User: "kai jagah image bahut fast change ho rahi hai minimum per image change time is 4 second kar do"
- EVERY image shot in ANY video must hold >= 4.0 seconds. No rapid image flashing.
- Sentence-sync adaptation: short sentences (<4s) are GROUPED into visual units (>=4s, starting at sentence boundaries); within a unit, its unique images are distributed equally, each holding >=4s. Images that cannot fit without dropping below 4s are unused (more images remain available for long segments).
- Long segments (one image would hold >8s) split across their sentences' images (each >=4s) — maximizing image count while respecting the 4s minimum.
- CH01 V3 (delivered earlier with sub-4s sentence cuts) MUST be rebuilt under this rule and redelivered. CH02/CH03 builds apply it from the start.
