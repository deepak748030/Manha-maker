# Decision Log — richest-man-divine-grade-reconstruct-system

## 2026-12-13 — Project start (Arena session, branch arena/7e036415-manha-maker)

- **Title (user-confirmed):** series_name = "Richest Man: Divine-Grade Reconstruct System" (verified official source-novel title, WebNovel: https://m.webnovel.com/book/richest-man-divine-grade-reconstruct-system_23523223406340705). Chinese alternate: 全球首富：神级再造系统. Slug `richest-man-divine-grade-reconstruct-system` derived from the official title. Recap/marketing title from the video was NOT used (forbidden by repo rules). Source URL recorded in PROJECT.yaml.
- **Scope (user-confirmed):** Chapter 1 episode only, target ~5–6 minutes, one batch (platform cap: 10 image outputs + 10 audio clips per turn). Reference video (story source): https://youtu.be/HwN8_QNihns (Ch. 1–70 Hindi recap, 8:00:11).
- **Narration:** original Hindi retelling written from Chapter 1 story facts (cold morning → system activation → two capsules → mom's scolding → bicycle energy → level-1 explanation → junk-luxury-car idea → dream hook). Not copied from any existing script.
- **Voice:** fresh-session re-audition held against the shared approved reference `voice_profiles/approved_hindi_narrator/approved_voice_reference.wav`; user selected session voice `voice-00`. Session ID is not portable; profile of record remains `approved-hindi-narrator-2026-12-10`.
- **Character registry:** `characters/CHARACTER_BIBLE.md` created BEFORE scene generation. Protagonist `shaoyi` (श्याऊई) locked to anchors `shaoyi_full_body.png` + `shaoyi_face_closeup.png` (generated this session, agent-inspected for identity consistency). Minor character `mom` defined for s05 only; dad/friend are off-screen mentions in Ch. 1.
- **Build target:** 1920×1080, 25 fps, H.264 + AAC stereo 48 kHz, subtle Ken Burns (~4% zoom), 1.15× on picture+audio per the verified production recipe.
- **QA:** post-render full decode + A/V sync measurement required before delivery (≤1 frame @ 25 fps = 0.04 s target).

## 2026-12-13 — User feedback: image pacing + GitHub media policy (revision v2.1)

- **Observed issue (user):** one static image held for up to ~32 s while voiceover played — boring for viewers. User instruction: narration time must NOT be reduced; increase the number of images/visuals instead ("image badha do").
- **Fix applied:**
  1. Script expanded with Chapter-1 classroom material (beats b09–b13: friend/teacher intro, class topper श्याओ जिहान's cough, the medicine offer, the hidden-face reveal, the blank exam paper, the English-notebook gift + "Brand Gold" cliffhanger). Total narration 5,389 Unicode chars / 1,142 words.
  2. Episode split into **36 sub-shots** (13 beats × 2–4 cuts): distinct generated angles (s01b/s01c/s04b/s05b/s05c/s07b/s08b + classroom s09/s10/s11) plus virtual cuts (distinct crop focus + Ken Burns direction per shot). **Max single-image dwell: 14.32 s** (was 32 s).
  3. Build speed kept at **1.0×** — time is not reduced (user requirement).
  4. Two short clips (shot 11, shot 31) diagnosed (input frame shortfall) and re-rendered with input margin; final master pinned to 9,919 frames.
- **QA result:** full decode PASS; 1920×1080 25 fps H.264 High + AAC 48 kHz stereo; video 396.76 s / audio 396.76 s; **A/V duration delta 0.00 s** (target ≤ 0.04 s). Human listen-through not performed by agent.
- **GitHub media policy (user instruction):** images and videos are NOT committed to GitHub; only each character's reference/anchor images are committed (`characters/anchors/`). Scene PNGs, shot clips, audio, rendered mp4 and join frames stay in the workspace only (root .gitignore rules added). Checksums recorded in `manifests/chapter01_asset_manifest.json`.
- **Note:** jihan's standalone anchors not generated this turn (10-image cap reached); scene images serve as appearance reference until her anchor batch.

## 2026-12-13 — Drive delivery: chunked upload of Chapter 1 master

- User asked for delivery on Google Drive in a folder named after the manga, uploaded in chunks.
- Folder created: "Richest Man: Divine-Grade Reconstruct System" (Drive id 1OMtdOaiRmcRbhrRVC1Dy2mbre0ehHfBv).
- Resumable/chunk-stream upload is not possible from this sandbox (egress to Google upload hosts is blocked; a resumable session was initiated but could not be streamed to). Chunked delivery was therefore done as two playable parts uploaded separately (each under the 100 MB per-upload cap).
- Split point = exact shot/beat boundary at 192.96 s (b08|b09): part 1 = beats 1–8 (0:00–3:13), part 2 = beats 9–13 (3:13–6:37). A quick stream-copy split measured 0.12 s A/V delta on part 1 and was rejected; the delivered parts were rebuilt frame-exactly from the shot clips + per-beat audio segments (A/V delta 0.00 s on both, full decode PASS).
- Uploaded: chapter01_hindi_v1_chunk1of2.mp4 (52,429,060 B, id 1sy09o3NjkJF0-BBG3f8DERzitYFLDlF7) and chapter01_hindi_v1_chunk2of2.mp4 (57,338,149 B, id 1gELpUAfMji-bXf-0BoW4n6TKzIeLB7Bo). Local full master remains the source of truth (sha in quality/chapter01_QA.json).

## 2026-12-14 — Full Chapter 1 rebuild (render 2) after workspace media loss

- Cause: sandbox snapshot retention dropped the large local media (scene PNGs, narration MP3s, master/chunks); committed source of truth (beats JSON, narration txt, character bible, timing/QA records) survived.
- Rebuilt everything from the records: 18 scene images (same locked character core/style) and 13 narration clips (same narrator voice) regenerated.
- New TTS timings differ slightly from the first render (measured total 408.84 s vs 396.76 s; b13 is 56.4 s vs 48.8 s). The build's --max-dwell gate caught b13 shot 1 at 15.23 s; fixed by splitting it into two virtual cuts (policy: no image dwells > 15 s).
- Built with tools/build_episode_video.py: 37 sub-shots, max dwell 14.99 s, 10,221 frames @ 25 fps, A/V duration delta 0.00 s. tools/verify_av_sync.py: PASS (full decode clean).
- Master: outputs/final/chapter01_hindi_v1.mp4 (116,797,820 bytes, sha256 bd4d67a2079763d6bc6463709dbe08a44507a886c58472ffc69668ee7e8270d1). Runtime 6:48.84.
- Delivered on Drive as two verified chunks (chapter01_hindi_v1_r2_chunk1of2.mp4 60,048,283 B id 13ftZxlO-qXXQjyu5EV6pNksR5f8R6Nau; chapter01_hindi_v1_r2_chunk2of2.mp4 56,753,569 B id 17Jfhjz7S3dqqYUc_3dgytainE05CQGaV) in folder 1OMtdOaiRmcRbhrRVC1Dy2mbre0ehHfBv. The r2 pair supersedes the earlier chunk pair kept in the same folder (nothing deleted).

## 2026-12-16 — Episode 2 "Midnight Super Pill" (ch02) COMPLETE
- Pipeline identical to ch01: 13 Hindi beats (5,802 chars) → voice-00 TTS → 31 scene images (user 1.7× image rule; 37 sub-shots incl. 6 virtual cuts) → build_episode_video.py → verify_av_sync.py → split_episode_for_delivery.py → Drive chunks.
- Typo fix: "लीन ई" → "श्याऊई" in narration txt + beats JSON (2 occurrences each) before build.
- TTS variance: re-measured all 13 mp3s (ground truth); Σ 408.48s was 0.36s UNDER ch01 (408.84s) → per user rule "runtime not shorter, extend tail hold only": appended 2.0s silence to b13 (original speech preserved as ch02_b13_speech_only.mp3; concat demuxer -c copy, no re-encode) and re-weighted b13 sub_shots 0.28/0.28/0.44 → final s14c tail hold 14.09s (≤15s gate). No speed change, no narration cuts.
- Build: 37/37 shots, master 100,795,991 B, sha256 3313d9aa7504528dc2c3eeaaa603831954ffee8c2f0f52e8baa90c54edeae8aa, runtime **410.56s = 6:50.5** (ch01 = 6:48.84 — NOT shorter ✓), max dwell 14.40s.
- QA: verify_av_sync.py PASS — full decode clean, A/V delta 0.016s (≤0.04), 10264/10264 frames, H.264 High 1080p25 + AAC LC 48kHz stereo 191k.
- Delivery: master >100MB → 2 verified chunks (shot-boundary cuts, segment-exact rebuild): chunk1of2 50,454,366 B (205.68s, Δ0.00s) + chunk2of2 50,345,403 B (204.88s, Δ0.016s), all_pass=true → Drive folder 1OMtdOaiRmcRbhrRVC1Dy2mbre0ehHfBv.
- Preservation: 3 media backup zips uploaded across the session (final: chapter02_media_backup_final_2026-12-16.zip, 45 files). Manifests/chapter02_asset_manifest.json records sha256+bytes of all 50 media files.
- Git policy (user, 2026-12-14): commit+push allowed; PR/merge only on explicit user instruction. Media: anything except video may be committed.

## 2026-12-16 — Elite Manhwa Studio Master V2.0 adopted + FRESH PRODUCTION from Chapter 1
- User supplied master production doc (Drive id 1b9M4VO-Wzz2FUETbj-v6QLJG3IDovtlM, "Elite_Manhwa_Studio_Master_Prompt_V2-1.md") and instructed: "read karke understand karke use karo and start se start karo color waghra aise hi rehne chahhiye".
- Interpretation executed: production RESTARTS from Chapter 1 under this master system in its configured primary Drive folder (15h82JjuASNYfZHJ-LdBhVR0-1VZy5_7U — audited EMPTY on adoption); colors/art style/character designs stay EXACTLY as the approved existing images; NOTHING from the old production is deleted (old Drive folder 1OMtdOaiRmcRbhrRVC1Dy2mbre0ehHfBv + repo history preserved as archive).
- Doc §23 first-execution performed before any generation: Drive audit (empty), source material inspected (ch01 narration + beats + character bible read from repo), latest completed chapters inspected (ch01/ch02 old-system COMPLETE), prompts inspected, four-layer persistent memory created (studio/system|story|production|recovery), character registry upgraded to doc-§5 format with CHAR_001..007 (+ user corrections baked in: eye rule v3, role-appropriate teacher clothing v4), location history written, Git inspected (HEAD 9c4c5e2 on arena/33c0fd1d-manha-maker), backup capability verified (Drive upload OK, GitHub push restored after TLS outage), report prepared.
- Fresh CHAPTER_01 pre-production completed: story analysis, storyboard (13 beats / 18 images / 37 sub-shots — mirrors the proven ch01 plan with doc-§8 shot variety), 18 image prompts (locked style tail + registry cores + eye rule), voiceover script (same established narration per user "same banni chahhiye"), chapter manifest. Generation starts next turn in 10-image batches with Gate A/B/C.
- Old ch03 production archived in place (not deleted); pending tasks recorded in studio/production/PENDING_TASKS.md.

## 2026-12-24 — FRESH CHAPTER_01 COMPLETE (Master V2.0, first chapter of fresh production)
- 18 images (locked colors/style per user "color waghra aise hi rehne chahhiye"), Gate B individually inspected 18/18 ALL PASS; 3 defects caught by Gate B and fixed: s05 v1 background people (doc §6), s04b v1 + s05c v1 golden-vs-blue-white capsule glow continuity — all preserved in 07_REJECTED_IMAGES (nothing deleted).
- 13/13 narration clips voice-00 (established narration verbatim, per user "same banni chahhiye"). Measured source 410.13s.
- Build: 40 sub-shots (proven ch01 plan + 3 auto virtual cuts for b13 after tail-hold), 1920x1080 25fps crf19, max dwell 14.30s <=15s (no --allow-long-dwell). Initial A/V delta 0.0566s FAILED our 0.04 gate -> root cause mp3 decoder padding in narration wav -> trimmed PCM to exactly 410.12s inside the b13 silence pad (zero speech cut) + re-mux -c copy -> verify_av_sync PASS (delta 0.0).
- Tail-hold: source sum 396.26s was 12.58s SHORT of the 6:48.84 floor -> b13 extended 14.58s silence pad (original speech archived as CH01_B13_VOICE_speech_only.mp3) -> final 410.12s = 6 min 50.1 sec (>= floor, reported in minutes).
- Delivery: master 101,504,620 B (>100MB cap) -> 2 verified chunks (both playable, delta 0.0, all_pass) + narration wav -> Drive CHAPTER_01/11_FINAL_VIDEO/. Gate C frames visually checked (first/last). Video never committed to Git.

## 2026-12-24 — FRESH CHAPTER_02 COMPLETE (Master V2.0, second chapter of fresh production)
- Established ch02 material reused verbatim: 13-beat narration + proven 37-sub-shot plan from chapters/02/ (archive untouched).
- 31/31 images Gate B ALL PASS; 1 reject: SC007 violet iris (registry = dark brown) -> preserved -> regenerated with explicit dark-brown instruction -> PASS. Teacher attire rule held in 8/8 shitai images.
- Narration 13/13 voice-00, measured 410.04s source — above floor 408.84 WITHOUT tail-hold.
- Build passed QA FIRST TRY: 37 shots, max dwell 13.66s, A/V delta 0.0 (no mp3-padding issue — no concat padding was needed this time), 10232 frames, decode clean.
- Runtime 409.28s = 6 min 49.3 sec >= ch01 floor 6:48.84.
- Master 99,588,383 B < 100MB cap -> uploaded as ONE untouched file to Drive (no chunk split needed — best-case delivery).

## 2026-12-24 — FRESH CHAPTER_03 launched (Master V2.0)
- CRITICAL FIX at prompt stage: old archived ch03 prompts described teacher Dong with user-REJECTED attributes ('small sly narrow eyes' = zombie pupils; 'cheap gray short-sleeve shirt + loosened tie' = student-like clothes). Fresh prompts corrected to registry-LOCKED core: LARGE dark pupils + natural eyelids + thin arched sly brows (sly look without tiny pupils) + formal teacher attire (white shirt buttoned to collar, pen in chest pocket, navy tie, charcoal suit jacket, dark trousers) in EVERY Dong image. Documented in source notes + prompts file.
- Established 13-beat narration verbatim; proven ch03 sub-shot plan (31 images). Old archive untouched (20 PNG + 13 mp3 kept; nothing deleted).

## 2026-12-24 — V3 REBUILD DIRECTED BY USER (all videos to be redone from chapter 1)
User feedback: (1) ch01 end does not match ch02 start — story breaks at chapter change; (2) images must NOT repeat — more images is better, as many as possible; (3) audio-video-image not properly synced; (4) check everything and fix, "sb delete karke again bnaao chapter 1 se"; (5) "video direct 20 chapter ki iksaath banana" — combined multi-chapter video with perfectly matching chapter transitions. User also provided their proven Drive resumable-upload 3-step method (408MB/1124MB files) for large deliveries.
Diagnosis confirmed: episode-ending lines ("आगे की कहानी अगले एपिसोड में!" / "कहानी अभी बाकी है।") + first->third person switch (मैं->श्याऊई) + name inconsistency (ली हुई कुन vs ली हुई चुन) = the "story kat gayi" breaks; virtual cuts repeated images 2-3x; weight-based dwells were not sentence-synced.
Executed: NEW_METHOD_V3.md written (sentence-level exact sync, zero image repeats, seamless bridges, combined video, resumable upload method recorded). Old v2 outputs ARCHIVED in ARCHIVE_SUPERSEDED_V2/ (nothing permanently deleted — standing rule + user's deeper intent both honored). CH01 v3 narration rewritten: third person throughout, "ली हुई चुन" unified, last sentence now IS the ch02 midnight opening -> seamless. 77 sentences = 77 unique images planned; S001-S010 generated + Drive-backed-up. PENDING: ch02/ch03 v3 boundary rewrites, remaining 67 ch01 images, sentence-boundary audio sync pipeline, combined build, ch4-20 narration source needed from user (workspace has story material only for ch1-3).

## 2026-12-24 — V3 rebuild progress: CH01 images 20/77
- S001-S010 Gate B inspected 10/10 ALL PASS (0 rejects) — locked cores + eye rule + blue-white glow rule all holding in sentence-level format. S011-S020 generated + Drive-backed-up (Gate B next turn). User selected: continue rebuild; ch4-20 narrations to be written by agent from webnovel story facts (best effort) unless user provides text.

## 2026-12-24 — V3 rebuild progress: CH01 images 30/77 + narration chain COMPLETE
- Gate B S011-S020: 10/10 ALL PASS (20/20 total, 0 rejects) — mom registry-perfect + empty streets (s05 lesson applied), capsule scenes exact.
- S021-S030 generated (bike energy, system rules visualizations). Gate B pending.
- NARRATION CHAIN COMPLETE: ch01->ch02->ch03 now flow seamlessly (each chapter's last sentence IS the next chapter's opening scene). Sentence counts: ch01=77, ch02=74, ch03=83 -> 234 unique images for ch1-3.

## 2026-12-24 — V3 CH01 IMAGE SET COMPLETE: 77/77 sentences, 80 unique images
- All 77 sentences of CH01_V3 narration now have their own unique image(s) — zero repeats, each image sentence-exact (mapping verified against disk file). Ending block: tomato face (S072), notebook drop+run (S073), love-sign notebook (S074), resolve-with-jihan (S075), brand-gold lightbulb (S076), midnight blue light (S077 = visual bridge into ch02's opening scene!).
- 70 generated files; several sentences carry 2 unique images ("jitni jyada utna badiya"). ALL images Drive-backed-up in V3_COMBINED_PRODUCTION.
- NEXT: Gate B inspection of pending images, then sentence-boundary audio sync + CH01 build (images switch exactly when their words are spoken).

## 2026-12-24 — CH01 V3 SENTENCE-SYNCED COMPLETE (user's new method fully delivered)
- 77 sentences -> 80 unique images -> 82 shots. EVERY sentence's audio window shows its own unique image(s) — zero repeats, exact word-sync (user's core complaints solved).
- Sentence boundaries detected via ffmpeg silencedetect (constrained greedy selection + min-duration repair); S053/S077 got extra unique images to satisfy <=15s hold rule; tail-hold 4.89s silence pad (falls inside dramatic midnight pause — zero speech cut) -> 409.36s = 6 min 49.4 sec >= floor 6:48.84.
- Custom builder tools/build_v3_sentence_sync.py (imageio ffmpeg — system static build too old for scale eval). QA: verify_av_sync PASS delta 0.0, 10234 frames exact, decode clean. Gate C frames visually verified (first=S001 headache, last=S083 midnight bridge to ch02!).
- Delivery: resumable upload ATTEMPTED per user's pasted method (initiate_resumable_upload OK, session created) but bash egress blocks googleapis.com (SSL_ERROR_SYSCALL — allowed hosts: github/npm/pypi only) -> stopped and reported per standing rule -> established user-approved chunk delivery used: 2 shot-boundary chunks (59.7MB + 51.4MB, both pass, rejoinable) + narration wav -> Drive V3_COMBINED_PRODUCTION.

## 2026-12-24 — CH02 V3 PRODUCTION LAUNCHED
- Sentence plans created from disk files: ch02 = 74 sentences, ch03 = 83 sentences.
- CH02 V3 images S001-S009 generated (exact sentence prompts, locked cores + eye rule + blue-white glow rule + no-people-for-abstract rule) + Drive-backed-up. S001 = midnight pill creation — DIRECTLY CONTINUES ch01's last frame (midnight blue light) — seamless visual chain proven at image level.
- CH02 sentence->image map created (disk file = source of truth). 65 ch02 images remain; ch03 (83) queued after.

## 2026-12-24 — NEW USER RULE: MINIMUM 4 SECONDS PER IMAGE (V3)
- User watched CH01 V3: "kai jagah image bahut fast change ho rahi hai minimum per image change time is 4 second kar do chalo continue karo ye bhi yaad rakhna".
- Rule recorded in NEW_METHOD_V3.md §7: every image shot >=4.0s; short sentences grouped into >=4s visual units at sentence boundaries; long segments use multiple images (each >=4s) to maximize image count; CH01 V3 to be REBUILT under this rule; all future builds comply.

## 2026-12-24 — CH02 V3 IMAGE SET COMPLETE: 74/74 sentences, 73 unique images
- Ending block: 5-minute miracle (S070), shitai humbled (S071), class stunned + jihan sparkle (S072), real game begins (S073), next-morning breath-catch (S074 = VISUAL BRIDGE INTO CH03's OPENING!).
- CH02 complete: 74 sentences -> 73 unique images (S061 punctuation fragment merged into S060). Next: ch02 narration TTS + 4s-rule sentence-synced build. Then ch03 (83 images) -> combined video.

## 2026-12-24 — CH02 V3 MIN-4s SENTENCE-SYNCED COMPLETE
- 74 sentences -> 74 unique images -> 63 shots, every shot 4.0s..9.52s (BOTH user rules: >=4s min + <=15s max; caught & fixed one 17.56s violation by generating extra unique image CH02V3_S075 + strict assertion in builder).
- 409.48s = 6 min 49.5 sec >= floor. QA: verify_av_sync PASS, delta 0.0, 10237 frames, decode clean. Gate C frame_last verified (trembling hands = ch03 bridge).
- Delivery: 2 chunks (both pass delta 0.0, rejoinable) + narration wav -> Drive.
- PROCESS FIXES this build: (1) timing JSON must be extracted from ACTUAL rendered clips (reconstruction drifted -> chunk verification failed once); (2) split tool needs explicit --narration-wav when multiple narration wavs exist; (3) builder now asserts max hold <=15s.
