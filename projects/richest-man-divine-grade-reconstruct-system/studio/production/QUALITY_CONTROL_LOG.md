# QUALITY_CONTROL_LOG.md (doc §13 gates; updated 2026-12-24)
## Defect register (all user-reported, 2026-12-16)
1. ZOMBIE PUPILS (ch03 Dong, v1): bulging all-white sclera + tiny pinprick pupils. Root cause: "small sly narrow eyes" wording. Fix: eye rule v3 (large dark pupils...) — see corrections/ch03_teacher_outfit_and_eyes_correction.md. Prevention: eye rule mandatory in EVERY character description (registry + prompts).
2. TEACHER LOOKED LIKE STUDENT (ch03 Dong, v3): gray shirt + loosened tie read as student (user: "student ki tarah clothes pehine hai... teacher ki tarah lagna chahhiye har image mai"). Fix: v4 formal teacher attire locked in registry CHAR_007 (white shirt + neat navy tie + charcoal suit jacket). Prevention: role-appropriate clothing rule (CHARACTER_CONSISTENCY_RULES #3).
3. CLOTHES DRIFT BETWEEN IMAGES (ch03): mixed old/new render sets on disk + stochastic drift. Fix: locked word-for-word outfit strings + finish retake batches completely. Prevention: rules #5 + #7.
4. v4 retake PNGs LOST (2026-12-16): workspace reset wiped /tmp staging before commit. Prevention: commit+push EVERY turn (now rule).
## Gates for fresh production
Gate A (prompts vs registry/storyboard) — enforced in CH01_IMAGE_PROMPTS.md; Gate B (per-image anatomy/consistency) — every image inspected individually before upload; Gate C — verify_av_sync.py + full playback inspection per chapter. Never approve blindly.
