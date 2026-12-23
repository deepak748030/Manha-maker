# Image Generation — SYSTEM PROMPT + QA CHECKLIST (Ch71–77 pipeline)

> Ye file har chapter render se PEHLE padho. Do hisse hain:
> 1. **SYSTEM PROMPT** — har image ke liye dena wala prompt skeleton
> 2. **QA CHECKLIST** — image generate hone KE BAAD me kya kya check karna hota hai

---

## 1. SYSTEM PROMPT (image generation ke liye)

Har `generate_image` call me `prompt` me ye skeleton use hota hai (ch71 style ref HAMESHA images[0]):

```text
16:9 modern urban manhua, precise ink cel shading, key light from the left. Same art style, line weight and shading as the attached chapter 71 reference image. <SETTING — beat ke geography se>, bright daylight, stone entrance steps, official glass doors. <CAMERA VARIANT>, <ONE single unified continuous scene, no panel divider, no split screen, no speech bubbles — two-shots ke liye>.
<solo only when the beat is genuinely solo: EXACT identity string from CHARACTER_BIBLE/anchors + EXACT same person as the attached identity reference, one single continuous full-bleed image>
<shared scene: show every present speaker/interlocutor from the beat on-screen; X on LEFT facing right, Y on RIGHT facing left, both EXACT same people as their attached identity references. For an intentional close-up/OTS, keep the listener visibly recognizable in-frame; do not remove a conversation partner just to make a solo portrait>
<ACTING — scene-specific action, posture, expression and gaze for EVERY visible person; explicitly name each torso direction, head angle and exact gaze target; match eyelines across the correct screen direction, no default frontal stare unless intended; no quoted dialogue, NO name-plates>
no devices, no lettering, no text, no captions, no subtitles, no speech bubbles, no unlisted people, no flashback, no thought inserts. Keep the entire environment and background geography crisply legible; no default bokeh, shallow-DOF, portrait-mode or arbitrary background blur. Blur only a localized moving effect when explicitly required by the beat.
```

**images arrays:**
| Type | images |
|---|---|
| solo | `[ch71_s01.jpg, character_anchor]` |
| two-shot | `[ch71_s01.jpg, LEFT_anchor, RIGHT_anchor]` |

**Anchors (identity truth):** `projects/adopted-fake-young-master/characters/anchors/`
- xun/ MC: `su_xun/v01/front.png` — messy black hair, mole under anatomical LEFT eye (picture-right), black hoodie, COHESION (hair never wig-separated)
- muyan: `su_muyan/v01/close.png` — ivory blouse + long straight black hair
- "yellow-blond" = su_wen ONLY

**Hard rules:** ≤10 image calls AND ≤10 outputs/turn (failed count); style ref = ch71_s01.jpg hamesha images[0]; quoted dialogue NEVER; speech-bubbles clause hamesha; anti-repeat (s27 gaunt, s45 blond, s31 mole formula — prior fixes stand).

---

## 2. QA CHECKLIST — image generate hone KE BAAD kya dekhna hai

Har image par YE checks karo (speed order me, character/identity level — "bs character check"):

### A. IDENTITY (sabse important — yahan gadbad sabse zyada hoti hai)
| # | Check | Kaise |
|---|---|---|
| A1 | **Sahi character?** | Reference anchor se face compare — age, hair, outfit same? |
| A2 | **Mole position (xun only)** | EXACTLY ONE mole, picture-RIGHT side (anatomical LEFT eye ke neeche). 0 mole = FAIL, 2 mole = FAIL, LEFT side = FAIL |
| A3 | **Hair COHESION** | Hair scalp se juda lagna chahiye — wig jaisa alag nahi. Strand-merge check |
| A4 | **Outfit canon** | Beat ke `outfits` field se match (xun = black hoodie har shot; muyan = ivory blouse) |
| A5 | **Blond rule** | Koi bhi blond sirf su_wen ho — xun/muyan kabhi blond nahi |

### B. COMPOSITION
| # | Check | Kaise |
|---|---|---|
| B1 | **Two-shot positions** | beat ke `positions` field: LEFT/RIGHT sahi? (galat side = retake) |
| B2 | **Single scene?** | Koi panel divider / split screen nahi — ONE unified image |
| B3 | **No text garbage** | Lettering, captions, logos, speech bubbles = FAIL (quoted dialogue se aata hai — prompt me quotes mat do) |
| B4 | **No extra people** | Cast ke bahar koi 3rd character = FAIL |
| B5 | **Anatomy** | Hands/fingers (extra finger = FAIL), face perspective |

### C. STYLE + BEAT
| # | Check | Kaise |
|---|---|---|
| C1 | **Style match** | ch71_s01 reference se line weight/shading match? |
| C2 | **Beat acting** | Beat ka `action`/`narration_hi` image me dikh raha hai? (emotion/pose) |
| C3 | **Camera/geography** | beat ke `camera` + `geography` se match? |

### D. VERDICT PROTOCOL
- **Quick look = wrong character/mole/text** → RETAKE immediately (same prompt, transient fail = simple retry)
- **Attachment-read bug** (read_file wrong image dikhaye) → Pillow color-sig se verify — sig sahi hai to mat retake
- **User verdict hamesha wins** — meri QA se reject ho to subtle flaw dhundho (s27, s45 precedents)
- QA reads image-call count me nahi ginte

---

_Seen: Ch68 rejection criteria forever · speed = character/identity check only · planning files (Drive+repo) kabhi regenerate nahi_
