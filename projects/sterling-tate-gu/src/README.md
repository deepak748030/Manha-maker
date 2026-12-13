# Source code index

`src/sterling_part2/` contains copies of all 15 Python source files under the original `output/sterling_part2` tree. These are preserved as historical source and may use absolute `/home/user/output/sterling_part2` paths. See `source_archive/sterling_part2/` for their companion JSON/text inputs and `docs/END_TO_END_WORKFLOW.md` for how the pipeline is intended to run.

Important scripts include:
- `build_full_51_55_1080p_1.15x_user_corrections_v2.py` — exact corrected master build and QA logic.
- `ch051/rebuild_54style/assemble_chapter51_user_feedback.py` — Chapter 51 corrected assembly.
- `ch052/rebuild_54style/assemble_chapter52.py` — Chapter 52 assembly.
- `ch053/rebuild_54style/assemble_chapter53_user_feedback.py` — Chapter 53 corrected assembly.
- `ch054/rebuild_chapter54_user_feedback.py` — Chapter 54 corrected build.
- `full_51_55/verify_compilation_user_corrections_v2.py` — full master verification.
- `full_51_55/create_combined_visual_review_user_corrections_v2.py` — review-sheet creation.

The source videos, audio segments and scene images are not embedded in this repo. Do not run a build until the input assets are available and verified.
