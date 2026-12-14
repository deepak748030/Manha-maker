# Decision log — legendary-eye-master

## 2026-12-14 — project creation and chapter-1 kickoff
- Scaffolded with `tools/create_manhua_project.py`. Official title verified ("The Legendary Eye Master! I Create the Heavens and Earth With My Own Eyes", alt 超神瞳术师！我靠双眼开天辟地).
- Recorded the user's style correction: the previous MC art matched the character but not the reference **quality, colour and texture**. Response: a locked style block (see `chapters/01/chapter01_asset_plan.json`) plus exactly 6 reusable reference plates in `characters/anchors/style_refs/`, re-supplied on every batch (user rule: max 6 before/with any scene generation).
- Locked the narration rule: every clip must measure <= 12.0 s; longer beats split into two clips rather than sped up.
- Batch caps recorded from the user: 10 images + 10 audio per turn; failed generations do not count; a new batch only starts after the user sends "continue".
- Planned 16:9 1080p25 master, 12-minute chapter-1 target, built with `tools/build_episode_video.py` (max dwell 12 s) and gated by `tools/verify_av_sync.py`.
