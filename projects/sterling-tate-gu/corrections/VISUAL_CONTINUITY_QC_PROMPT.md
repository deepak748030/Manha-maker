# Visual continuity & image-QC prompt (Chapters 51–55)

Use this project prompt whenever creating, regenerating, or placing chapter scene images. Treat the latest user-approved references and the story beat as authoritative. A reference image may be used for only the traits stated below; do not copy unrelated people, clothing, actions, or props from it.

## Core instructions
- Keep character identity, age presentation, face, hair, build, wardrobe, recurring mobility aids, and other props consistent across every shot in which they appear.
- Follow the story beat and location. Do not carry a wardrobe or prop from a prior location into a new location when the story/user guidance calls for a change.
- Before accepting generated frames, inspect the whole chapter contact sheet and compare repeated characters/props side by side. Check correct scene order, exact frame placement, story accuracy, character count, clothing, hands/feet, mobility aids, no duplicate scenes, no stray text/logos/watermarks, and full-bleed 16:9 framing.
- Regenerate a bad frame rather than leaving a continuity error in the final render. Update its prompt/manifest and then rebuild/recheck the chapter and combined video.

## Mobility-aid continuity: Gu Tianwei (Chapter 54)
- When Gu Tianwei is shown using a wheelchair, it must be the **same black/charcoal powered electric wheelchair** in every scene: compact black seat/back and armrests, visible joystick control on the same armrest, enclosed/solid motorized rear wheel housings, small front casters, and footrests.
- Do **not** substitute a manual wheelchair with large spoked rear wheels/hand rims, a different wheelchair frame, or a different control layout. The wheelchair may be absent only when the story beat shows Tianwei standing or seated in ordinary furniture.
- Reference scope: `/home/user/uploads/Screenshot_20261213_175249.jpg` is the visual anchor for the powered-chair design only (ignore its people and clothing). `/home/user/uploads/Screenshot_20261213_175240.jpg` may guide Gu Tianwei's face, glasses, beige knit sweater, and tan trousers only; its manual/spoked wheelchair is **not** the chair design to copy.
- Regenerate and match the chair in Chapter 54 scenes 001, 010, 011, 012, 013, 014, and 018. Check all chair-visible frames against the same design anchor before assembly.

## Phone orientation continuity
- Smartphone orientation must obey the camera angle and the characters' eyelines. When characters are viewing the display and the audience sees the rear of the phone, show the back casing and rear-camera module toward the audience; the screen must face inward toward the characters and must not be visible from that angle.
- Only show the display when the shot's viewpoint physically faces it. Never expose both the phone back and its screen, mirror the device, or float screen content outside the phone.
- Chapter 51 scene 010 uses this correction: the family is watching Gu Tianwei's video, but the viewer sees the central man's phone back and rear camera, not the screen. Reference: `/home/user/uploads/Screenshot_20261213_180219.jpg`.

## Shawn wardrobe continuity
- Chapter 53 hotel-morning scenes 003–037: preserve the previously approved hotel sleepwear look where the beat remains in the hotel—bare torso, dark navy/charcoal floral knee-length sleep shorts, and dark house slippers. Do not apply this hotel-only outfit to later home scenes.
- Chapter 53 at the Gu family home, scenes 038–045: Shawn must be fully clothed—use his established charcoal hoodie and dark long trousers, with appropriate footwear. No bare torso, underwear, or otherwise unclothed appearance inside the family home.
- For other chapters/locations, follow that chapter's established wardrobe anchor and the story beat; do not generalize the Chapter 53 hotel outfit.

## Still-image video motion preference
- For the full Chapters 51–55 video, add restrained Ken Burns-style motion to still illustrations: very slow, small left/right and up/down pans with a gentle zoom. Keep the movement smooth and low-amplitude, with no jitter, sudden jumps, excessive zoom, skewing, or exposed borders. Preserve full-bleed framing and keep narration timing/speed unchanged.
- Apply the movement consistently across scenes—including unchanged chapters—so the whole master has the same subtle motion treatment.

## Current user-feedback log
- 2026-12-10: User flagged the recurring electric wheelchair changing design. Standardize it as the same powered electric model, using the two uploaded screenshots within the reference scopes above; place corrected frames at the right scene indices.
- 2026-12-10: User flagged Shawn appearing without a shirt at the Gu family home. Keep the hotel sleepwear only for the hotel scenes; fully dress Shawn in scenes 038–045 at the home.

- 2026-12-10: User flagged the Chapter 51 scene 010 smartphone angle. Keep the display facing the family and show the phone back/rear camera to the viewer; do not show the screen from behind.

- 2026-12-10: User requested subtle left/right/up/down movement (gentle pan/zoom) across the full video, along with the new corrected images.

## Required final checks for this correction pass
1. Review every regenerated candidate beside its source frame and the relevant character/prop anchor.
2. Verify the exact frame-to-scene mapping before replacing the production frames.
3. Rebuild Chapter 51 scene 010 and Chapters 53 and 54, then rebuild the Chapters 51–55 master in story order.
4. Decode the final master fully, verify 1080p/1.15x/audio-video duration, and review all changed scenes, motion smoothness, and chapter transitions.
5. Keep the earlier master intact; give the corrected master a clear versioned filename and update the Drive link only after the corrected render passes QA.

## Completed correction pass (2026-12-10)
- Replaced Chapter 51 scene 010 phone orientation; corrected Shawn's Gu-home wardrobe in Chapter 53 scenes 038–041 and 043–045; standardized Gu Tianwei's electric wheelchair in Chapter 54 scenes 001, 010–014, and 018.
- Rendered the complete Chapters 51–55 master with subtle smooth pan/zoom motion. Full decode passed; 160 scene midpoints and 18 joins/endpoints were sampled; measured A/V delta is 0.04 seconds (one 25 fps frame).
- Current local deliverable: `/home/user/output/sterling_part2/full_51_55/Chapters_51-55_Hindi_Full_1080p_1.15x_UserCorrections_v2.mp4`. The earlier Drive master was left unchanged; no new Drive upload was made.
