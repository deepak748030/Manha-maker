# QUALITY_CONTROL_LOG.md (doc §13 gates; updated 2026-12-24)
## Defect register (all user-reported, 2026-12-16)
1. ZOMBIE PUPILS (ch03 Dong, v1): bulging all-white sclera + tiny pinprick pupils. Root cause: "small sly narrow eyes" wording. Fix: eye rule v3 (large dark pupils...) — see corrections/ch03_teacher_outfit_and_eyes_correction.md. Prevention: eye rule mandatory in EVERY character description (registry + prompts).
2. TEACHER LOOKED LIKE STUDENT (ch03 Dong, v3): gray shirt + loosened tie read as student (user: "student ki tarah clothes pehine hai... teacher ki tarah lagna chahhiye har image mai"). Fix: v4 formal teacher attire locked in registry CHAR_007 (white shirt + neat navy tie + charcoal suit jacket). Prevention: role-appropriate clothing rule (CHARACTER_CONSISTENCY_RULES #3).
3. CLOTHES DRIFT BETWEEN IMAGES (ch03): mixed old/new render sets on disk + stochastic drift. Fix: locked word-for-word outfit strings + finish retake batches completely. Prevention: rules #5 + #7.
4. v4 retake PNGs LOST (2026-12-16): workspace reset wiped /tmp staging before commit. Prevention: commit+push EVERY turn (now rule).
## Gates for fresh production
Gate A (prompts vs registry/storyboard) — enforced in CH01_IMAGE_PROMPTS.md; Gate B (per-image anatomy/consistency) — every image inspected individually before upload; Gate C — verify_av_sync.py + full playback inspection per chapter. Never approve blindly.

## 2026-12-24 — fresh CH01 batch 01 Gate B
- s01/s02/s04 PASS: locked shaoyi design, large dark pupils incl. shocked face (eye rule verified), palette frozen OK, anatomy OK.
- s05 (mom window) REJECTED: model added prominent background people on the street (startled boy in white tee + 2 men) — violates doc §6 (no unnecessary background people) and risks confusion with MC. Rejected copy preserved at production/CHAPTER_01/07_REJECTED_IMAGES/CH01_SC005_REJECTED_v1_background_people.png. Regen with 'street below empty of people, no other people' next turn.

## 2026-12-24 — fresh CH01 batch 02 + regens (Gate B)
- s05 regen (empty street) PASS; s04b REJECTED v1 (golden capsules vs blue-white in s04 — glow-color continuity defect, same beat) -> regenerated blue-white PASS; golden v1 preserved from git dff7b3e in 07_REJECTED_IMAGES.
- s09 classroom PASS: teacher = maroon blazer+bun+glasses (role-perfect), jihan glasses-on coughing, li huichun grinning, shaoyi entering — 4 registry characters correct.
- s11 REVEAL PASS (hero shot): jihan lotus face+blush+glasses on desk, both large dark pupils, warm glow.
- PROCESS NOTE: rejected s04b v1 was overwritten at regen time before copy; recovered from git history — rule strengthened: ALWAYS copy to 07_REJECTED_IMAGES BEFORE regenerating.

## 2026-12-24 — fresh CH01 Gate B COMPLETE (18/18 ALL PASS) + audio batch 1
- s05c v1 REJECTED (golden glow vs blue-white continuity) -> preserved -> regenerated blue-white PASS. Total rejected+fixed: 3 (s05 bg-people, s04b golden, s05c golden) — all preserved in 07_REJECTED_IMAGES.
- Narration b01-b10 generated with voice-00 (established narration verbatim); measured: {"b01": 24.984, "b02": 15.336, "b03": 19.704, "b04": 23.808, "b05": 33.096, "b06": 20.088, "b07": 23.856, "b08": 33.264, "b09": 34.944, "b10": 37.704} sum=266.78s.
- TOOLING: sandbox had NO ffmpeg/ffprobe after reset; installed static builds via npm registry (@ffmpeg-installer/linux-x64 + @ffprobe-installer/linux-x64) into /usr/local/bin — on default PATH. apt denied, python SSL CA broken for github downloads — npm registry route works.

## 2026-12-24 — fresh CH02 batch 1 Gate B
- 10/10 individually inspected: ALL PASS, 0 rejects. Locked prompts worked first try: blue-white pill glow (SC001/SC001B), jihan state A registry-perfect (SC005/SC005B/SC006B), shaoyi locked hoodie everywhere, large dark pupils everywhere, no readable text (abstract math scribbles only, story-supported), anatomy clean.

## 2026-12-24 — fresh CH02 batch 2 Gate B + batch 3 start
- Batch 2: 9/10 PASS. SC007 REJECTED v1: jihan's iris rendered VIOLET in the ECU (registry = dark brown; user eye-color strictness) -> preserved in 07_REJECTED_IMAGES BEFORE regenerating -> v2 with explicit 'DARK BROWN IRIS (never violet, never purple)' -> PASS (verified).
- Shitai teacher attire rule VERIFIED in 3/3 batch-2 images (SC009 entry, SC009B close, SC010B lion roar) — maroon blazer + bun + glasses every time.
- Lingling debut registry-perfect (SC007B, SC008). Lihuichun tousled+uniform perfect (SC010).
- Batch 3 first 9 generated (SC011..SC014); Gate B pending; SC014B/SC014C remaining.

## 2026-12-24 — fresh CH02 GATE B COMPLETE (31/31 ALL PASS)
- Batch 3 (11 images) individually inspected: ALL PASS. Highlights: pen-cap-in-teeth story beat exact (SC013); jihan tomato-red blush registry-exact (SC013B); shitai teacher attire verified in SC011B/SC011C/SC012/SC014/SC014B (5 more — now 8/8 teacher images perfect); SC014C jihan sparkle ending shot with large dark brown pupils.
- Full tally: 31/31 PASS, 1 rejected+fixed+preserved (SC007 violet iris -> dark brown v2).

## 2026-12-24 — fresh CH03 batch 1 Gate B
- 10/10 individually inspected: ALL PASS, 0 rejects.
- DONG DEBUT (SC005 + SC005B) — USER RULES 100% VERIFIED: formal teacher attire (white shirt buttoned to collar + pen in chest pocket + navy tie + charcoal suit jacket + dark trousers + black belt) in BOTH images; LARGE dark pupils + natural eyelids (no zombie, no pinprick); sly look conveyed via thin arched sly brows + sour smirk (NOT narrow eyes). The user's two standing corrections are now fully implemented.
- Shitai attire perfect in SC001/SC003/SC003B/SC004/SC004B (5/5); jihan state A perfect (SC002/SC002B/SC003); shaoyi locked hoodie everywhere.

## 2026-12-24 — V3 batch 3 Gate B (S021-S030)
- PASS: S021-S026 (6/6) — bike energy, superhero ride, capsule, ecstatic joy, system call, transformation diagrams all story-exact.
- REJECTED: S027-S030 (4) — model added an unregistered character in wrong clothes (xianxia robe / dark jacket) instead of pure holographic scenes. ROOT CAUSE: abstract prompts lacked explicit 'no people, no person, no character, no human figure, empty scene'. All 4 preserved BEFORE regen. FIX MANDATORY for future abstract prompts.
- Running tally: 26 Gate B PASS, 4 rejected+preserved (regen queued next turn, cap was full).

## 2026-12-24 — V3 S027-S030 regens + S031-S036
- S027-S030 v2 REGENS: 4/4 GATE B PASS — 'no people, no person, no character, no human figure, empty scene' fix 100% verified (pure holographic scenes, story-exact).
- S031-S036 generated (car dream + classroom entry); S032 spot-checked PASS (old-car->luxury-car transformation, no logos); S031/S033-S036 Gate B pending.
- Running tally: 31 Gate B PASS, 4 rejected->fixed->PASS. CH01 images 36/77.

## 2026-12-24 — V3 SELF-CAUGHT SYNC DRIFT + FIX
- While verifying sentence->image alignment, caught MY OWN generation drift: several images were assigned to wrong sentence numbers (same class of error the user reported). All 36 generated images are GOOD and story-consistent — the ASSIGNMENT was wrong.
- FIX: built ch01_sentence_image_map.json — the sentence is the source of truth; each sentence maps to the image(s) that actually depict it; multiple unique images per sentence allowed (more images = better, zero repeats). Result: 37 sentences covered by 41 unique images, 40 sentences NEED new images (S017,S018,S019,S023,S030,S039,S042,S043,S046-S077).
- This mapping file is now the build source of truth — guarantees 'image exactly when its words are spoken'.

## 2026-12-24 — V3 MAPPING VERIFIED AGAINST DISK (critical process fix)
- Sentence->image mapping was re-verified line-by-line against ch01_sentences.txt (the on-disk file, NOT memory). FINDING: all generated images were prompted from the correct sentence content — only the mapping bookkeeping had drifted (memory vs file). Mapping is now authoritative.
- Status: 71/77 sentences covered by 73 unique images; only S072-S077 need generation (ending block).
- PROCESS RULE REINFORCED: sentence->image assignments must ALWAYS be verified against the sentence file on disk, never from memory.
