# CHECKPOINT - CH158 COMPLETE (2026-12-22)

- Session: NakliWaaris-ACF9C21B9922 | Branch: arena/e64a95c9-manha-maker
- Snapshot recovery (proven x13): git fetch origin arena/e64a95c9-manha-maker && git reset --hard origin/arena/e64a95c9-manha-maker

## CH158 COMPLETE 50/50
- "Char Ghante Ka Intezaar" - 50 beats / 317s - section14 COUNT=50 BYTES=4666126 MISSING=0
- Commits: prep bd89f5c | B1 9e03641 | B2 57e8a57 | B3 fc191cc | B4 5d6103a | B5 9a38f42 | FINAL bdf0861 (this checkpoint commit follows FINAL)
- Blocks: GATE ARRIVAL s01-s05 (servants line, Wushou revered, Youcai guides in, Xun blocked at waiting hall; gate plaque ABSOLUTELY BLANK zero characters) -> FOUR-HOUR WAIT s06-s20 (guard pity, trays pass Xun by untouched, blank-watch s10 ZERO numerals/marks, Youcai discovers him, deep-bow apology, chhatha-bhai condition) -> BEDROOM DIAGNOSIS s21-s40 (STEEL HAIRPIN frozen-hover CLEAR GAP above Deqiang forehead s29, NO contact, NO wrist-grip; Wushou shattered pride; s26 v1 mod-blocked, Batch-4 softened lift-and-hold regen FIXED) -> MOOD REFUSAL s41-s50 (Xun flips: mood off, money/apology refused, door-exit last look; s49 Deqiang finger stir atop blanket, Antai frozen hovering NO contact; s50 FINAL Xun solo door glance-back last line)
- NEW LOCKS (no anchors): YOUCAL early-20s neat black side-swept hair slate-blue mandarin jacket — lock-def chapters/158/scenes/ch158_s03.jpg (ref from s14 on). ANTAI ~65 silver-grey low bun maroon dress plain studs — lock-def chapters/158/scenes/ch158_s23.jpg (ref from s24 on). DEQIANG elderly patient lying still pale plain sleepwear/blanket. GUARD generic middle-aged plain dark-grey staff jacket NO badge/logo/insignia. SERVANTS generic plain dark staff clothes.
- Drive ids CH158: folder 1vn9RvBqlKfqm0d8rJyQ-7CLOOu-EAUiH; BeatSync 1u23I4ELsleSlPxDzYyI1LE2c6q_l9fUh; Narration 1_0vzjIbQxUS0SviwrVJ2vAV1acCkLZMK; beats json 1tBEVNcp476W7krKNYVCLCv76PSBeACmQ; preproduction 1oDwhSsKU_TbnVI3XKwO6qwd4WdOl6D-l; Master Prompt PDF 1b9M4VO-Wzz2FUETbj-v6QLJG3IDovtlM
- Source: shuhaige.net/362440/125415012.html (+_2)

## CH158 LESSONS (apply from CH159)
1. SOFTENED PROP TABLEAU: aggressive snatch/grab/blazing wording mod-blocked s26 v1 (5-person hairpin tableau, not saved); calm "just lifted ONE hairpin up and holding raised still frozen mid-gesture, gentle lift-and-hold, no contact, patient far side still" wording rendered clean + QA PASS. Reuse for held-prop multi-person tableaux — mod risk scales with aggressive verbs + crowd refs.
2. Hairpin continuity held whole arc: on table s21 -> held raised s26/s27 -> hovering CLEAR GAP above forehead s29 (no touch verified) -> lowered s31 -> back on table s32 (exactly 2 hands/1 hairpin clause). Keep explicit hand/prop counts in STRICT ANATOMY for every prop beat.
3. New-character jpg locks work scene-after-scene (Youcai s03, Antai s23); several prompts carried "YOUCAL" typo yet renders stayed on-lock (ref image dominates) — nonetheless spell correctly going forward.
4. AUDIT every QA against locked beat map character-by-character before PASS; generation SUCCESS alone never = PASS. Verify ALL ref paths with ls before a batch. Defects held, regen FIRST next batch. File-swap salvage OK when a unique-prop frame lands on a wrong adjacent beat.

## STANDING RULES (unchanged)
- 16:9 full-bleed single unified frame, NO split-panel/diptych/insets. Wordless: NO bubbles/text/letters/numerals/logos anywhere incl. skin, walls (COMPLETELY BLANK — even tiny glyph marks = defect), screens (abstract glow/waves only), jars bare smooth no label stickers even blank, watch faces blank dial. Never quote spoken dialogue/names literally in prompts. Never slap/contact wording — frozen air-gap + decorative starburst only. OTS beats -> front-side medium. EXACT counts per beat map; solos EXACTLY ONE PERSON. Plain cups/dishes/bottles/trays. Fully clothed. QA read_file EVERY scene + beat-map character audit; defects held, regen next batch FIRST.
- Refs: per-character anchor + style anchor chapters/136/scenes/ch136_s44.jpg ALWAYS final; Xun scenes also chapters/131/scenes/ch131_s01.jpg; Wushou chapters/132/scenes/ch132_s09.jpg; Qingyu ref chapters/155/scenes/ch155_s33.jpg (no anchor folder). Full character locks in lessons.md / RENDER_PROGRESS.
- Commit pattern: append RENDER_PROGRESS + production_log -> tools/session.py record KEY --note -> git add -f scenes+logs+session jsonl -> commit [NakliWaaris-ACF9C21B9922] ... -> push origin arena/e64a95c9-manha-maker -> verify ls-remote. End production turns via ask_user, recommended option FIRST.

## NEXT: CH159 PREP
1. Google Drive: search "Chapter 159" -> folder + BeatSync + Narration (+beats json/preproduction if present). ALSO read the PDF Master Prompt file in Drive (standing user instruction). read_file_text FULL BeatSync + Narration; record beats/seconds/title/source line.
2. Verify every needed character anchor exists (ls characters/anchors/<char>/v01/...) and view any NEW character close; define lock for new characters at first appearance scene, use that scene jpg as later ref.
3. mkdir -p chapters/159/scenes + .gitkeep. Append beat map + staging to RENDER_PROGRESS.md + production_log.md BEFORE generating anything. session.py record prep note. Commit + push.
4. Batches of 10/turn (B1 s01-s10 ... B5 s41-s50): generate -> read_file QA all + beat-map audit -> hold defects for next-batch regen FIRST -> commit+push each batch.
5. FINAL: section14 verify COUNT=50 BYTES=<sum> MISSING=0 (bash loop s01..s50), FINAL commit, REWRITE this checkpoint (CH159 COMPLETE + CH160 prep steps), checkpoint commit, push, verify remote.
