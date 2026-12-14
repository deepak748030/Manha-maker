# Chapter production ledger — The Legendary Eye Master

Target agreed 2026-12-14: **Chapters 1–15, minimum 1 hour total runtime**, final edit + full sync only after all chapters have their assets.

## Hard numbers (measured, not guessed)
- Approved narrator measure: **10.95 Hindi chars/s** → 88–100 chars per beat ≈ 8–11 s.
- Per-turn caps: **10 images + 10 narration clips** (user rule; failed generations do not count).
- 1 hour of narration ≈ 3,600 s ≈ **~38 turns of 10 clips** (≈ 3,900 chars per turn).
- Scale budget: ~2 images per beat for 15 chapters ≈ **750 images** (≈ 75 turns) unless the per-turn image cap is raised.
- Therefore: **turn 1 = images, turn 2 = clips**, alternating; no turn goes idle.

## Status

| Chapter | Script | Images | Audio | Length (measured) |
|---|---|---|---|---|
| 01 — जागी हुई नज़र | ✅ 120 beats | 13 done / ~30 planned | 20/120 | 50.5 s measured so far |
| 02 — नक़ल की नज़र | ✅ 55 beats | 9/10 done | 0/55 | ~4:30 planned |
| 03–15 | outline only | — | — | planned in `OUTLINE.md` |

## Beat → image assignment rule
`tools/make_chapter01_beats.py` maps beats to committed images. When a chapter's images are complete, extend the same map (2 sub-shots per beat, alternating framings so consecutive beats never repeat a crop).
