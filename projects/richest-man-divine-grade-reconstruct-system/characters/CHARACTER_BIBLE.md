# Character Bible — Richest Man: Divine-Grade Reconstruct System

Style reference: modern Chinese urban webtoon/manhua digital art (clean bold lineart, vibrant cel shading, cinematic lighting), matching the visual world of the reference recap video https://youtu.be/HwN8_QNihns. All images 16:9 landscape for video assembly. Images must contain **no readable text/letters/logos/watermarks** (system UI is shown as glowing geometric shapes only).

## shaoyi — Protagonist (श्याऊई)

- **Display name:** श्याऊई (called "श्याऊई" in the reference recap video; source-novel translations also render the lead as "Xue Zha Lin"/"Lin"). Hindi narration uses **श्याऊई** consistently.
- **Age/look:** young Chinese man about 19 years old, slim athletic build, youthful face.
- **Face/identity (LOCKED):** short messy black hair with side-swept fringe, dark brown eyes, straight eyebrows, fair skin, clean-shaven. Face must not drift between scenes.
- **Approved anchors:**
  - `characters/anchors/shaoyi_full_body.png` — full body, standing, hands in hoodie pockets.
  - `characters/anchors/shaoyi_face_closeup.png` — head-and-shoulders, neutral-determined expression.
- **Outfit state "default" (LOCKED for all of Chapter 1):** light gray zip-up hoodie worn open (hood down, drawstrings visible) over a plain white t-shirt, dark navy jeans, plain white sneakers without logos. The narration's "जैकेट" = this gray hoodie; no wardrobe change occurs in Chapter 1 (he goes to school in it).
- **Props (per scene):** medicine strips/pill bottles (s01), vanishing pills glow (s02), holographic system panel (s03, s07), two glowing capsules (s04), bicycle (s06 riding, s07 standing beside), dream luxury car (s08), medicine packet gift (s10/s11), blank exam paper + pen (s12 crops), English notebook (s13 crops).
- **Personality beats:** ordinary struggling student, quick-thinking, excitable, bold when motivated, comic timing with mom.

## jihan — श्याओ जिहान (secondary lead, s10/s11/s13)

- **Display name:** श्याओ जिहान (Xiao Jihan). Class topper, ~18, orphaned in childhood, extremely shy, low confidence.
- **Identity/look (LOCKED for her appearances):** long straight dark hair (worn to hide face), oversized round old-fashioned glasses, loose navy school uniform. In s11 her hair slips aside and glasses are OFF on the desk: revealed look = milk-white skin, delicate lotus-like narrow face, large dark eyes — stunningly beautiful (the class wrongly calls her "बदसूरत लड़की").
- **Outfit states:** `uniform-glasses` (s10 background, s13) / `uniform-revealed` (s11 close-ups only, glasses on desk).
- **Behavior:** coughs in s09 (cold), blushing tomato-red around shaoyi, moves shyly, runs away after the notebook gift (s13).
- **Anchor status:** no standalone anchor generated yet (episode 1 batch cap). Appearance is fixed by scene images `ch01_s10.png`, `ch01_s11.png`, `ch01_s13.png` (crop reference). **TODO next batch: generate `jihan_face_closeup.png` + `jihan_full_body.png` anchors before Episode 2.**

## teacher — खड़ूस क्लास टीचर (minor, s09/s12 crops)

- Strict middle-aged Chinese woman, hair in tight bun, small glasses, formal dark blouse; holds a thick bundle of exam papers in s09.

## friend — ली हुई कुन (mention/background only)

- shaoyi's best friend, teenage boy, navy school uniform, tousled hair. Visible in classroom background (s09/s10); dialogue is off-screen in narration.

## mom / dad — as previously defined (mom in s05 only; dad off-screen).

## Continuity rules (Chapter 1)

1. shaoyi wears the default outfit in every scene; no changes without story support.
2. The two capsules: one swallowed at home (b05), one stored in bag → offered as "medicine packet" to jihan (b10/b11).
3. Bicycle: s06 (riding) and s07 (standing); then parked — not in classroom scenes.
4. Geography: bedroom (s01–s04) → apartment window (s05) → street (s06–s07) → dream space (s08) → classroom day-1 (s09–s13).
5. Holographic system UI = translucent blue glowing geometric panels/rings/molecule diagrams; NEVER readable text.
6. No brand logos anywhere (plain sneakers, unbranded car).
7. Jihan's reveal (s11) is a one-scene state: after it she is back in `uniform-glasses` (s13).

## Sub-shot policy (per user feedback 2026-12-13)

- No single image may dwell > ~15 s. Every narration beat is split into 2–3 sub-shots: distinct generated angles where available (suffix b/c images) plus virtual cuts (different crop focus + Ken Burns direction) of the same high-res image.
- Ken Burns motion must be clearly visible (~8% zoom with slight pan; alternating push-in/pull-out), never static.
