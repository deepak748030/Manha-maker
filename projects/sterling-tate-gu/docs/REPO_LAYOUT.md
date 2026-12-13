# Sterling/Tate/Gu project layout

This entire tree is nested at `projects/sterling-tate-gu/` inside the multi-manhua repository. `PROJECT.yaml` and this unique slug fence it from other series.

```
projects/sterling-tate-gu/
├── PROJECT.yaml, README.md, AGENTS.md, CHANGELOG.md
├── docs/                    Runbook, math, QA, tools, Drive/GitHub boundaries
├── prompts/                 Master prompt, image rules, voice preference, thumbnail prompt
├── history/                 Decisions, session/tool actions, failures and improvements
├── feedback/                Feedback routing; current detailed register remains in corrections/
├── audio/voice_profile/     Approved Hindi sample copy + voice-profile notes (checksum-matched to root profile)
├── characters/              Character Bible, continuity template, JSON index, anchors and references
├── corrections/             Persistent QC prompt, user correction JSONs/register
├── project/part-51-55/      Chapter scripts/beats/prompts/timing/QA, metadata, scene indexes
├── project/reference-part-45-50/  Previous title/description/tag style baseline
├── src/sterling_part2/      15 Python scripts copied from the original source tree
├── source_archive/          Byte-preserved text/JSON/code/prompts/QA source archive
├── assets/                  Thumbnail iterations/final, references and QA contact sheets
├── private_archive/         Raw user-upload copies; Git-ignored by default
├── drive/                   Verified Drive folder and deliverable notes
├── manifests/               Source-media SHA-256, inventory, copy verification and cleanup
└── tools/                   Project-specific manifest, index, runtime, cleanup and QA scripts
```

The repository root owns only global instructions, templates, scaffolding/validation tools and shared dependencies. Another manhua must live in a different `projects/<slug>/` folder. No ZIP was created. Large raw media remains outside this project tree; see `docs/GITHUB_AND_MEDIA.md` and `docs/REPRODUCIBILITY_STATUS.md`.
