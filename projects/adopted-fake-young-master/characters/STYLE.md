# Visual continuity • v1
Use this guide for both character portraits and chapter scenes. Identity comes from approved images, not the model's memory. Any `{field}` must be filled before generation. If a face is missing, ask for a reference; never invent a replacement. A user correction beats this baseline.

## Reference order
1. Inspect the clean uploaded master. Record age range, complexion in neutral light, face width, eye spacing, iris, brow, nose, jaw, hairline, fringe clusters, asymmetric features, silhouette, height ratios and outfit swatches. Do not infer hidden details as facts. Label unknowns.
2. Character design only when requested: two assets per character, one close-up with all hair and some clothing and one continuous multi-angle full-body mirror view. Use the inspected original and approved master where available. Never mirror asymmetric features on the actual subject.
3. Do not generate individual angles. For chapter scenes attach the close-up first; use a relevant single-view crop for proportions only. Never reproduce the fitting room or multiple views in a scene.

## Art direction — append verbatim to both prompts
Single full-bleed landscape 16:9 modern Chinese urban manhua still. Precise tapered near-black ink contours, outer silhouette heavier than inner features, clean hair masses with selective strand accents, almond eyes with small catchlights, adult anatomy, clear hand silhouettes. Two-step cel shadows with crisp edges, restrained reflected light, soft gradients only in backgrounds and light falloff. Preserve natural skin undertones and white balance. Clear facial planes, detailed but quiet architectural perspective. No photographic skin, 3D gloss, painted texture, chibi, exaggerated muscles, neon wash, alternate hairstyles, text, panels, logos, watermarks, speech bubbles, numbers or glyphs. No unnecessary people, devices, documents or props. Only required banknotes may carry printed denomination numerals, fine lettering, borders and security patterns. Exclude yellow hoodie and light-brown bob lookalikes.

Working palette targets (not sampled identity colors): ink #191C26, hoodie #23242A, charcoal #383D46, ivory #F4EEE5. Neutral anchor backdrop #D9DFE5 with broad soft key upper left. Hotel: amber #E8AA59, walnut #724129. Clinic/mediation: pale blue glass #C6DFEF and steel #647E98. Station exterior: amber lamp screen left #F4AF58, blue glass right #416B95, slate #303946. Color lighting affects edge and shadow, not intrinsic hair/skin. Compare against Ch63 S03, corrected S11, S14, S31, S37, S39 by context.

## MC anchor prompt
Su Xun (Su Xun, शॉन), young adult Chinese man, exact same person as attached identity master {version}. Match {measured face traits}; preserve the distinct tousled black fringe, hair volume, brow shape, eyelid angle, jaw taper, neck and shoulder proportions. Plain matte black pullover hoodie, hood resting down, dark straight trousers, no added accessories. {view}, {crop}, neutral relaxed expression, natural posture, eye-level portrait perspective without wide-angle distortion. Uniform neutral backdrop, soft key and gentle fill. Rotate the subject, not the light. Preserve asymmetric details. No other people or scenery.

For other subjects replace the entire MC identity and costume block with that cast member's own approved facts, never mix faces.

## Scene prompt
{chapter/beat}. Exactly {cast IDs mapped to reference files and versions}. {identity locks and clothing for each}. {one visible action and expression}. {foreground, left/right positions, gaze targets, seating, distance, empty space}. {location, time, light direction, fixed doors and props}. {camera height, shot size, movement-safe margins}. Carry forward {previous state}; change only {scripted change}. {scene exclusions}. Gu and Su Xun are allies, no romantic framing or contact. Append art direction above.

## Acceptance gate
Compare rendered still at full size with master, nearest angle and adjacent approved scene: facial landmarks, hairline, apparent age, build, palette, costume seams, hands, eyelines, screen axis, background geography, exclusions and 1360×765 final frame. Log differences and adjust the causal clause before any authorized retake. Record prompt, reference versions, output hash and user approval separately. Never promote drafts automatically; style prompts reduce drift but do not guarantee identical renders.
