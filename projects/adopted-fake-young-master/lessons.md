# Lessons — recurring errors, corrections, rules (per MASTER AUTOMATION PROMPT V1.0 §10)

| # | Repeated error | Proven correction | Rule for future |
|---|---|---|---|
| 1 | DUPLICATE CHARACTER (e.g. CH140 s04, CH142 s36 — two identical Wen faces) | "EXACTLY ONE instance of X — appears EXACTLY ONCE, no duplicate, no second copy, single face" + separate sentence per figure + "EXACTLY N PEOPLE, exactly N faces" | Every multi-person prompt gets the strict-count sentence; self-QA every image for duplicates |
| 2 | WARDROBE MIXUP (CH142 s15–s30 v1 — Wen drawn in home shirt instead of anchor suit; user rejected) | ALWAYS view anchor image of EVERY present character BEFORE generating the batch | User standing order: verify hair design, colour, clothes, face before EVERY batch; new character → register in characters/ immediately |
| 3 | CHARACTER DRIFT (Qiming drawn as frail grandpa, Xinlan drawn as 40s bob) | Prompt DESCRIBES the viewed anchor image exactly; user locks override stale cast.json | Qiming = stern early-60s, thick swept-back silver-grey hair, dark eyebrows, white goatee, white shirt + charcoal vest. Xinlan = LATE-50s auburn curls, pearl studs + pearl necklace, soft pink cardigan |
| 4 | STYLE DRIFT (heavy ink / chibi / borders / square) | Every prompt: 16:9 widescreen lead + FULL-BLEED no border + ch136_s44.jpg as FINAL ref + STYLE ANCHOR sentence | Never switch style/method without user permission |
| 5 | FLOATING CUTOUT figures | "CRITICAL SHADOW FIX: grounded shadows — NO floating cutout silhouettes" | Keep in every prompt |
| 6 | SNAPSHOT RESET loses uncommitted work (×12) | `git fetch origin arena/e64a95c9-manha-maker && git reset --hard origin/arena/e64a95c9-manha-maker` | Commit + push EVERY turn |
| 7 | MODERATION blocks on impact frames | Never depict impact instant — aftermath-only, comic starburst, open-palm separation, flank escort | CH140–142 zero blocks with these formulas |
| 8 | PER-TURN gen limit 10 | Blocked gens still count; don't exceed 10/turn | Plan batches ≤10; if regen needed after 10 spent, ask user to continue |
| 9 | (tate.pdf V1.0 applied) Missing memory files | lessons.md + project_state.md + logs/production_log.md + checkpoints/latest.md created | Update project_state.md + checkpoints/latest.md at every 50-image checkpoint |
