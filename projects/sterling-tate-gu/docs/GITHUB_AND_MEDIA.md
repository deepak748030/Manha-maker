# GitHub upload and media boundaries

## Recommended repository contents
Commit the structured handoff: Markdown docs, master prompt, exact chapter scripts/timelines/prompt JSONs/QA, build code, corrections, metadata text, selected thumbnail/reference assets, manifests and small review aids. The repository directory itself has no archive file. At the user's explicit request, a separate ZIP named `multi-manhua-production-repo-handoff-2026-12-10.zip` is packaged from all files not ignored by the root `.gitignore`, including the approved voice reference.

The ZIP scope is intentionally the **Git-eligible handoff**, not every hidden/ignored workspace file: it excludes `private_archive/` (private screenshots/session URL), unapproved/raw narration audio, other `.gitignore`-excluded media/caches and the original 3.19 GB source-media tree that is outside the repo. Drive destination folder: [manhua / multi-manhua-repo-handoff](https://drive.google.com/drive/folders/1IA4aeHsoAkDfe4g7AgEqi17bkaKKPpuG). Verify the uploaded name/size from the folder listing; no GitHub commit or push is being made.

## Keep large binary production media in Drive or a deliberate LFS plan
- Fresh complete inventory of the 51–55 original tree: **2,095 files / 3,185,676,546 bytes** (about 2.97 GiB). This includes 8 generated Python `.pyc` caches (101,993 bytes).
- `manifests/source_media_manifest.csv` records SHA-256 and byte size for all **2,087 non-cache files / 3,185,574,553 bytes**. `manifests/workspace_inventory.json` reconciles both counts and lists the excluded caches. The earlier 2,095-file count is therefore consistent; the difference was cache bytecode, not lost media.
- Final corrected MP4: **271,294,657 bytes** (over GitHub’s normal single-file limit); already in the Drive folder.
- Raw chapter frames, candidate images and voiceover clips remain preserved in the current Arena workspace at `/home/user/output/sterling_part2`; non-cache files are listed with hashes in `manifests/source_media_manifest.csv` but are not all copied into this repo.
- The local master’s SHA-256 is recorded in `manifests/drive_manifest.json` and the source-media CSV. Drive filename/size were verified; the remote file was not re-downloaded for an independent SHA-256 comparison.
- If you later choose Git LFS, review GitHub’s current storage/bandwidth quotas first. Do not add large source media blindly to normal Git history.

## Current portability limit — be transparent
This repo is a context/code/prompt/QA handoff, not a bit-exact backup of every generated frame/audio clip. The final output can be retrieved from Drive. To recreate the exact selected frames and voiceover in a new Arena session, the raw media listed in the manifest must also be transferred or re-generated. Generative image/audio tools are not guaranteed to return bit-identical results from the same prompt.

## Private archive guard
`private_archive/` contains the archived raw conversation uploads. It is intentionally in `.gitignore`: one screenshot contains an Arena browser/session URL, and some other images are external source/reference art. The important user decisions and visual corrections are transcribed in the public docs. If the GitHub repository is private and you decide to include raw screenshots, review them first and force-add only what you intend. Do not expose tokens, session URLs, OAuth files or Drive upload-session URIs.

## Simple local Git setup (optional)
This project is nested at `projects/sterling-tate-gu/`. To upload the full multi-manhua repository, run Git from the **repository root**, not this subfolder:
```
cd ../..
git init                         # only if the root is not already a Git repo
git add README.md AGENTS.md projects templates tools .gitignore requirements.txt
git status --short
```
Review `git status` before committing. The per-project `private_archive/` folders and large media are Git-ignored and should not appear in the staged list. No commit or GitHub push has been made by this assistant.
