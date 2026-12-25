# CHECKPOINT - CH156 COMPLETE (2026-12-22)

- Session: NakliWaaris-ACF9C21B9922 | Branch: arena/e64a95c9-manha-maker
- Snapshot recovery (proven x12): git fetch origin arena/e64a95c9-manha-maker && git reset --hard origin/arena/e64a95c9-manha-maker

## CH156 COMPLETE 50/50
- "Tumhe Usse Uncle Bolna Hai!" - 50 beats / 347s - section14 COUNT=50 BYTES=5626183 MISSING=0
- Commits: prep 5c8bc1b | B1 7782cc4 | B2 79234cd | B3 e7f8e2e | B4 95d97fe | B5 ebcab19 | FINAL 2c1a2f8 (this checkpoint commit follows FINAL)
- Blocks: BANQUET s01-s20 (Qingyu crush/object daydream -> Pingsheng UNCLE decree -> Haibo-Africa joke, Haibo MENTIONED ONLY never rendered) -> XUN-QINGWAN s21-s32 (quiet tenderness: normal-pasand, darwaza-khula, chhota-bhaiya, frozen-pal) -> EVENING SU HOUSE s33-s50 (Xun home-entry lamp, sisters sofa ambush navy/cream/sage pajamas, wrong-room argument, fake-izzat-cry, lock-rule + chup-rule, Wanqing heartbeat FINAL)
- Drive ids CH156: folder 1ubjDJBrUvFwHjL7yE4aNRzFNWn8NYz1R; BeatSync 1cWnUZzrRFJwOFj9mZpE0A0VElz5rYxaG; Narration 1nXGNLIf7xXJ5v0hVmzuc8oMsNaL9rHVS; beats json 1zyUZUN2AKevBXxDNomlWoSL_u6p6FKVp; preproduction 1FZx4nUCGKn8_oyHW6zYB5kYAuQzqM0w_

## CH156 LESSONS (apply from CH157)
1. AUDIT QA AGAINST LOCKED BEAT MAP character-by-character BEFORE declaring PASS. B3 prompts invented from summary caused 4 character swaps (s23/s28/s29/s30) - caught on beat-map re-read, held, regen B4 resolved. Always paste-read RENDER_PROGRESS beat map before generating a batch.
2. Walls COMPLETELY BLANK - even tiny oval/hook glyph marks are a defect. s37 v1 held (3 oval wall marks), regen clean with reinforced clause: NO hooks/ovals/dots/marks/picture fittings anywhere on walls. Ban marks explicitly, not just text.
3. File-swap salvage is legitimate when a unique-prop frame lands on the wrong beat (B3: door frame moved s24->s26 darwaza-khula, s24/s26 both then PASS).
4. Verify ALL ref paths with ls before a generation batch (path typo = wasted generation). 10 generations/turn cap INCLUDING failures/mod-blocks.

## STANDING RULES (unchanged)
- 16:9 full-bleed single unified frame, NO split-panel/diptych/insets. Wordless: NO bubbles/text/letters/numerals/logos anywhere incl. skin, walls, screens (abstract glow/waves only), jars bare smooth no label stickers even blank. Never quote spoken dialogue/names literally in prompts. Never write slap/contact wording - frozen air-gap palm + decorative starburst only. OTS beats -> front-side medium. EXACTLY counts per beat map; solos EXACTLY ONE PERSON. Plain cups/dishes/bottles. Fully clothed. QA read_file EVERY scene + beat-map character audit; defects held, regen next batch FIRST.
- Refs: per-character anchor + style anchor chapters/136/scenes/ch136_s44.jpg ALWAYS final; Xun scenes also chapters/131/scenes/ch131_s01.jpg; Qingyu ref chapters/155/scenes/ch155_s33.jpg (no anchor folder). Full character locks in lessons.md / RENDER_PROGRESS.
- Commit pattern: append RENDER_PROGRESS + production_log -> tools/session.py record KEY --note -> git add -f scenes+logs+session jsonl -> commit [NakliWaaris-ACF9C21B9922] ... -> push origin arena/e64a95c9-manha-maker -> verify ls-remote. End production turns via ask_user, recommended option FIRST.

## NEXT: CH157 PREP
1. Google Drive: search "Chapter 157" -> folder + BeatSync + Narration (+beats json/preproduction if present). read_file_text FULL BeatSync + Narration; record beats/seconds/title/source line.
2. Verify every needed character anchor exists (ls characters/anchors/<char>/v01/...) and view any NEW character close; define lock for new characters at first appearance scene, use that scene jpg as later ref.
3. mkdir -p chapters/157/scenes + .gitkeep. Append beat map + staging to RENDER_PROGRESS.md + production_log.md BEFORE generating anything. session.py record prep note. Commit + push.
4. Batches of 10/turn (B1 s01-s10 ... B5 s41-s50): generate -> read_file QA all + beat-map audit -> hold defects for next-batch regen FIRST -> commit+push each batch.
5. FINAL: section14 verify COUNT=50 BYTES=<sum> MISSING=0 (bash loop s01..s50), FINAL commit, REWRITE this checkpoint (CH157 COMPLETE + CH158 prep steps), checkpoint commit, push, verify remote.
