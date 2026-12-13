# Scene-data index

The canonical per-beat data lives in `source_archive/sterling_part2/ch051/` through `ch055/`:
- `chapter*_beats.json` — story/narration beats where present.
- `chapter*_image_prompts*.json` — shared style and per-scene prompt text.
- `chapter*_scene_timing*.json` — voice duration, start/end and selected image/audio paths.
- `chapter*_narration_beats.json` — beat narration structure for Chapters 54–55.
- `*_QA_report*.json` — QA/rebuild outcomes.

The package includes a flattened `scene_timing_index.csv` (160 beats) and `scene_prompt_index.csv` (170 prompt records). They retain exact scene text, prompt text and original workspace paths to make search and transfer easier. The prompt index includes candidate/fix variants; check `prompt_source` before treating a prompt as selected. These CSVs are indexes, not replacements for the JSON source files.

`scene_continuity_template.json` provides a per-scene checklist for face/wardrobe, seat and position, props, left/right reference frame, driver-seat/road side and camera geography. Fill only what the source/user established; ask about unknowns before generating.
