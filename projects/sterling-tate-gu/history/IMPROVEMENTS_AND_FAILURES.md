# Errors, improvements and prevention notes

- **Skipped image options:** several earlier thumbnail image-generation calls were skipped with no selected file. Treat the path as nonexistent unless the tool confirms a selection/save. A selected fresh v5 image now exists and is the current thumbnail.
- **Text in generated art:** exact title/language text should be checked, not assumed. If generated lettering is wrong or missing, overlay it deterministically after selection; do not regenerate an otherwise approved scene only to fix typography.
- **Fresh vs edited thumbnail:** the user explicitly rejected merely updating the old 51–55 thumbnail and asked for a fresh generation. The current final is from the new selected image, not the old corrected edit.
- **Wheelchair drift:** use the powered-wheelchair reference for construction, not the manual-chair appearance screenshot. Add powered-chair details in each prompt and inspect every chair-visible scene.
- **Wardrobe drift:** hotel sleepwear is localized to hotel scenes. Once Sean enters the Gu family home, use the charcoal hoodie/dark trousers; inspect whole sequences, not isolated frames.
- **Phone physics:** the Chapter 51 scene 010 issue came from exposing a screen to the camera when the rear of the phone should face the viewer. Specify device orientation as separate clauses and inspect the final angle.
- **Character-role swaps/repeated compositions:** verify roles, seating/standing, order and framing against neighbor scenes. Use unique visual beats and a final map; don't run parallel prompts with an image reference that has not finished generating.
- **Planning estimates can be wrong:** Chapter 52 had an earlier 7:30/68×4-second plan; actual TTS duration and the final rebuild superseded it. Measure audio first and use variable beat holds.
- **Corrected master consistency:** rebuild affected chapters, then recompile the full range and rerun full decode + sync + boundary checks. Preserve the previous master and all backups.
- **Uploads:** normal `upload_file` cannot handle the 271 MB MP4; the connector’s resumable flow worked with 256 KiB chunks and final status header. Keep the session URI out of logs/repo.
- **GitHub privacy/size:** private screenshots and raw media should not be committed by accident. `private_archive/` is Git-ignored; the 3.19 GB source tree is represented by a hash manifest and Drive links, not a ZIP or normal Git commit.
