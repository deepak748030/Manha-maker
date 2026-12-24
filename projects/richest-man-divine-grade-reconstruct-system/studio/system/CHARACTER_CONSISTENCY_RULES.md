# CHARACTER_CONSISTENCY_RULES.md — identity lock (doc §5 + user corrections)

1. **Permanent registry:** every character has a unique CHAR_xxx id — see
   `characters/CHARACTER_REGISTRY.md` + `CHARACTER_INDEX.json`. Before ANY image: identify characters in
   scene, pull their locked core + outfit state + emotional state + story status.
2. **Never change accidentally:** face, hair, eye colour, skin tone, body proportions, defining
   features. Never substitute a similar-looking character, never redesign the MC "for variety".
3. **Role-appropriate clothing (user corrections 2026-12-16):**
   - Students wear established student clothing (school uniform / hoodie as registered).
   - **Teachers must look like teachers in EVERY image** — formal professional attire, never
     student-like casual clothes. (User rejected a gray-shirt/loose-tie teacher look as "student jaisa";
     fix = formal teacher attire locked in the registry.)
   - Do not invent professions/backgrounds unsupported by the source.
4. **Eye rule (user correction 2026-12-16 — REJECTED zombie look):** every character's eye description
   must state LARGE dark pupils with visible irises filling most of the eye, natural eyelids, and must
   include "never tiny pinprick pupils, never bulging all-white zombie eyes". Shocked variants: "eyes
   wide with shock but keeping large dark pupils". Root cause of the defect was vague wording like
   "small sly narrow eyes" — banned. See `corrections/` for the defect records.
5. **Locked outfit strings:** one word-for-word outfit string per character/outfit-state, reused
   verbatim in every prompt of that state. Record documented outfit changes only when story-supported.
6. **New character protocol (doc §5):** source inspection → appearance + role → approved reference
   sheet → register CHAR_xxx id → save reference in Drive `03_CHARACTER_REFERENCES/` → update
   CHARACTER_REGISTRY.md + CHARACTER_INDEX.json → use registered design in all future scenes.
7. **Clothing may change only when the story supports it**; a mixed old/new render set on disk is
   itself a defect — finish every retake batch completely before delivery.
