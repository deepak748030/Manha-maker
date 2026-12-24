# IMAGE_GENERATION_RULES.md — art direction + gates (doc §8/§9/§10 + user directives)

## 1. Locked art direction (user: "color waghra aise hi rehne chahhiye" — colors stay exactly as approved)
EVERY image prompt MUST end with this tail, VERBATIM, no variation:
> modern Chinese urban webtoon manhua digital art style, clean bold lineart, vibrant cel shading, cinematic lighting, 16:9 landscape composition, no text, no letters, no logos, no watermark

The colour palette of the already-approved images (warm skin tones, vibrant but controlled cel shading,
clean bold lineart, cinematic light) is FROZEN. Do not restyle, do not desaturate, do not shift hue,
do not make "generic AI-looking replacement characters". 16:9 landscape always (video assembly).

## 2. Prompt anatomy (every scene image)
1. Scene description (who, where, what, emotion, camera per storyboard).
2. Each present character's LOCKED core from `characters/CHARACTER_REGISTRY.md` (verbatim: face/hair/
   eyes-with-large-dark-pupils + locked outfit string for that outfit state).
3. Environment + props + lighting + composition.
4. Locked style tail (above).
No readable text anywhere: system UI / timers / charts = glowing abstract geometric shapes only.

## 3. Shot variety (doc §8)
Wide establishing, medium, medium close-up, close-up, over-the-shoulder, low/high angle, dynamic,
reaction shots — match intensity to the story beat. No two sub-shots may be the same framing; the
180-degree rule and room geography must stay consistent between connected shots.

## 4. Batch procedure (doc §10) — 10 images per batch (hard tool cap = 10/turn, retakes included)
Prepare scenes → verify source → pull character references → verify environment continuity → write
prompts → consistency check (Gate A) → generate ≤10 → inspect EVERY image individually (Gate B:
limbs/fingers, duplicate faces, distorted eyes/mouths, broken anatomy, floating objects, hand-object
interaction, cropping, perspective, clothing match, pupil rule) → approve or reject each → regenerate
REJECTED ONLY (max 2 retries per image, then record) → upload approved to Drive `06_FINAL_IMAGES/` →
rejected to `07_REJECTED_IMAGES/` (never delete) → update batch manifest → commit → push.
Never skip a failed scene, never mark an incomplete batch complete, never overwrite a good image
without a recorded reason.

## 5. Defect records
Every failure: scene id, reason, original prompt, correction prompt, attempts, final status → logged in
`studio/production/QUALITY_CONTROL_LOG.md` + `feedback/FEEDBACK_REGISTER.md` (user feedback) and
`corrections/` (defect analysis). "Never accept a defective image simply because its background looks
good."
