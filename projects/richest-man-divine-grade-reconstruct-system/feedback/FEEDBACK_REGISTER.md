# Feedback Register

Append user feedback, what changed, which scenes/assets were affected, verification evidence and a prevention rule. Keep this project-specific.

## 2026-12-16 — zombie eyes on new character (ch03 Dong) — REJECTED (user)
- Feedback: "uski ankh ka pupil har image mai bahut hi small kyo dikh raha zombie like lag raha fix karo and retake lo"
- Change: eye rule v3 — every character description must state LARGE dark pupils with rich dark irises filling most of the eye + "never tiny pinprick pupils, never bulging all-white zombie eyes". Recorded in CHARACTER_CONSISTENCY_RULES.md #4 + registry + corrections/.
- Affected: ch03 s05..s09 (all Dong shots). Prevention: vague eye wording ("small sly narrow eyes") banned; rule applied in every prompt of every chapter.

## 2026-12-16 — teacher dressed like a student (ch03 Dong) — REJECTED (user)
- Feedback: "Jo teacher bnaya hai wo student ki tarah clothes pehine hai fix karo teacher ki tarah lgna chahhiye har image mai"
- Change: CHAR_007 outfit v4 locked = formal teacher attire (crisp white shirt + neatly knotted navy tie + dark charcoal suit jacket + dress trousers + black belt/shoes). Teacher/student role-clothing rule added (CHARACTER_CONSISTENCY_RULES.md #3).
- Affected: all Dong appearances (ch03). Prevention: role-appropriate clothing mandatory; doc §5 codifies it ("A professor should look appropriately professional; a student should wear established student clothing").

## 2026-12-16 — teacher clothes change between images — REJECTED (user)
- Feedback: "Teacher ke clothes kyo change ho jaa rahe ye fix karo"
- Change: word-for-word locked outfit strings per character/outfit-state; retake batches must complete fully before delivery (mixed old/new sets = defect).
- Prevention: CHARACTER_CONSISTENCY_RULES.md #5/#7.

## 2026-12-16 — master system doc + fresh start + keep colors (user)
- Feedback: "[doc link] iss file mai ji hai read karke understand karke use karo and start se start karo color waghra aise hi rehne chahhiye"
- Change: Elite Manhwa Studio Master V2.0 adopted as production system; fresh production from CHAPTER_01 in new Drive folder 15h82JjuASNYfZHJ-LdBhVR0-1VZy5_7U; colors/art style/designs FROZEN to approved existing look; old production preserved, nothing deleted.
- Prevention: studio/system/* + CHARACTER_REGISTRY + this register are the permanent record; every session loads them first (doc §4).

## 2026-12-24 — ask questions via Arena question UI (user)
- Feedback: "arena qusstion puchhna ye nhi qyestion jisme option milte hai... mainly mai 1 hi select karunga to choly quastion bna ke puchho jo abhi option diye aise end na karna then continue jab mai skectt karunga"
- Change: all questions (incl. session-end "What should I do next?") must use the Arena ask_user tool with tappable options; user mostly picks 1 = Continue; after selection, continue immediately. Recorded in PRODUCTION_RULES.md §5.
- Prevention: never end a turn with plain-text numbered options; always ask_user.

## 2026-12-24 — User: minimum per-image change time 4 seconds
- Feedback: "abse next mai kai jagah image bahut fast change ho rahi hai minimum per image change time is 4 second kar do chalo continue karo ye bhi yaad rakhna"
- Action: standing rule added (NEW_METHOD_V3.md §7); CH01 V3 rebuild queued under 4s rule; CH02/CH03 builds will enforce >=4s per image.
