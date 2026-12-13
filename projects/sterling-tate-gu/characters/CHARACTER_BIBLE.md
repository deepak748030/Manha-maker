# Character and continuity bible

Use the images in `characters/anchors/` as appearance references; the exact prompt JSONs in `source_archive/sterling_part2/ch05*/` also name the relevant anchors. A clothing/prop correction overrides an old generated frame.

## Core 51–55 cast

### Sean / Shawn Sterling
- Same protagonist; Hindi scripts use शॉन, metadata convention is `Sean Sterling`, and some image prompts spell it `Shawn`. Keep this as one person; do not accidentally create a second character.
- Young adult, around 21–22 in the story, East Asian appearance, tousled black hair, light-to-medium skin. Visual anchor: `characters/anchors/source_refs/ch054/refs/sean_hoodie_anchor.png` and core `characters/anchors/core_characters/Sean_Sterling/`.
- After changing from the hotel sequence, his family-home look is charcoal/dark hoodie, dark trousers and suitable footwear. The hotel morning sleepwear/bare torso is permitted only in the hotel scene; never carry it into the Gu family home.
- He is capable, calm/confident, wry and direct; preserve the established face, hair and build. Avoid unexpected suit changes or darker skin tone seen in rejected earlier frames.

### Gu Tianwei
- Elderly Gu patriarch; salt-and-pepper/silver hair, glasses, beige knit sweater, tan trousers; clean-shaven appearance in established references.
- **Wheelchair continuity is critical:** the same compact black/charcoal powered electric wheelchair, padded black seat/back, joystick on the same armrest, enclosed solid motor-wheel housings, small front casters and footrests. Never a manual chair with large spoked rear wheels/hand rims.
- The uploaded manual-chair image is for Gu Tianwei’s face/clothing only. The separate powered-chair reference controls the chair design.

### Gu Qingwan
- Adult woman, mature/composed, dark hair in a low bun; established look is a cream blazer with muted sage/teal blouse. Keep the same outfit through scenes unless the story explicitly changes time/location.
- Anchor: `characters/anchors/source_refs/ch054/refs/gu_qingwan_anchor.png` (and Chapter 55 duplicate anchor).

### Gu Pingsheng
- Mature/suited Gu family son, father of the family structure with an age/role distinct from Sean. Dark suit/three-piece suit in established references. Do not swap seating/role positions with Gu Tianwei.
- Anchor: `characters/anchors/source_refs/ch054/refs/gu_pingsheng_anchor.png`.

### Tate family
- Henry Tate: elderly silver-haired, moustached patriarch, cane, stern/disappointed when Tate family scenes require it; anchor `core_characters/Tate_Family/henry_solo_clean.png`.
- Grant Tate: adult man, dark suit, often mediates between Henry and his younger brother; anchor `core_characters/Tate_Family/grant_tate_clean.png`.
- Tiffany Tate: young woman, long dark hair with the established pearl headband in the earlier Tate scenes; cream outfit in several scenes. Avoid substituting pearl clips for the canonical headband where continuity matters; anchor `core_characters/Tate_Family/tiffany_front_clean.png` and other Tate references.
- The younger brother/son is a separate role from Grant; use the specific chapter prompt and anchor, do not merge or swap them.

### Other recurring references
- Su Xinru: her messages to Sean are part of the hotel/closing sequence of Chapters 52–55; use the source script for characterization rather than inventing appearance details.
- Tang Shuyu: held at the Tang home and tries to reach Sean in Chapter 55; keep the sequence and character roles faithful to the script.
- Grace, Summer, Helen, Julian, Richard, Victoria and Lily anchors are in `core_characters/` for continuity in earlier/future parts. Do not force them into 51–55 unless the script requires them.

## General continuity rules
- Keep the same visual identity and palette across adjacent beats. Use anchors for appearance only, not as background copies.
- Respect camera geography and screen/phone orientation. No unreadable UI/text on device screens unless explicitly requested.
- Do not introduce duplicate faces/people. Each face should map to a named story role.
- Do not add logos, watermarks or decorative text to story frames.

## Scene-state continuity — mandatory for every manhua
- Carry the approved face/character ID from reference to reference; do not change face shape, age, hair, skin tone or body type without a story-supported cause.
- Track clothing per character and scene. If the story does not say clothing/time/location changed, preserve the previous outfit exactly; do not invent a change for visual variety.
- Record seating and blocking: who is in each vehicle seat, who stands/sits, position relative to others, facing direction, prop location and camera angle. Do not move a character from front to back or left to right unless the story explicitly moves them.
- For cars, record driver-seat side, vehicle orientation and road-driving side explicitly; define left/right relative to the vehicle or camera so consecutive images cannot mirror-flip the setup.
- Maintain a continuity-state record per scene using `project/part-51-55/scene-data-index/scene_continuity_template.json`. The template is a checklist; fill only facts supported by the source/user feedback.
- Keep these character anchors and constraints inside `projects/sterling-tate-gu/`; another manhua must use a different project slug and its own anchors/continuity state.
