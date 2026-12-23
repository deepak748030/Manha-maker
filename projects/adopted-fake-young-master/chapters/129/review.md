# Chapter 129 — production continuity and prompt corrections

## Source package and state

Chapter title in the supplied plan: **Chengye Ke Gussa Ki Shuruaat**. The active source folder is [Chapter 129 Drive folder](https://drive.google.com/drive/folders/11KwIPeEtc7ArIy3089zT9U1YCz0blfEK). It contains the four planned files: `chapter129_beats.json`, `Chapter_129_Hindi_Narration.txt`, `Chapter_129_BeatSync_Summary.md`, and `chapter129_preproduction_status.json` (50 scenes, 388 seconds estimated, no audio; status preproduction). The two-part chapter text is an unofficial public-reader transcription/adaptation, not independently verified by the publisher; see [part 1](https://www.shuhaige.net/362440/125414955.html), [part 2](https://www.shuhaige.net/362440/125414955_2.html), and [publisher listing](https://fanqienovel.com/page/7410614643342724121). The Drive planning files remain the source of story order; generated stills are not uploaded without a specific request.

The user asked to start Chapter 129 and renewed the standing rule: show everyone actually participating in a shared exchange, use a solo only when the beat calls for it, and do not blur the background without a story reason.

## Reference gate — first batch (S01–S10)

Inspected the ten latest local Chapter 128 finals, `ch128_s41.jpg`–`ch128_s50.jpg`, in story order. The temple continuity for this chapter is established by S46–S50; S50 is the closest preceding temple two-shot and is the environmental continuity image for the opening calibration still. S41–S45 depict a different room/sequence and are not to be attached as scene-layout references for the temple. Exact hashes:

- `chapters/128/scenes/ch128_s46.jpg` — `90d353bef2e2afb2949e9f94d1fdd79f49a13a2984b376d141ae5eebe2b40414`
- `chapters/128/scenes/ch128_s47.jpg` — `d757568851e817c40e646beeeca5e148e7f9a441190f91f2e4947ed1f7e11586`
- `chapters/128/scenes/ch128_s48.jpg` — `a4191ff1d30f8c56fe5efa62baf7aed0b4401218fe6a3afd6b8a24b441ff8b03`
- `chapters/128/scenes/ch128_s49.jpg` — `e1ff1e4b8f344fc3942469a821f0149423d089caff3192b288c5a250df9c5738`
- `chapters/128/scenes/ch128_s50.jpg` — `b6750301d18faee7e7b6d30f07fdf0e29ae31fff34bdb56951323c51fbd97408`

Character masters inspected:

- `characters/anchors/su_qiming/v01/close.png` — SHA-256 `ed86d037bf5d87b172a7192ef42aaf5529b95f80c6b14e07d56227f4735539e9`. Silver swept-back hair, strong brows, lined older face, white moustache/goatee, dark vest over white shirt; use the actual anchor, not a generic elderly face.
- `characters/anchors/qin_xinlan/v01/close.png` — SHA-256 `678be74ae3d4b0019d644ac960dac39a2158587a25c631f187202ec5af963b7c`. Short softly waved light-brown/auburn hair, pearl earrings/necklace, pale blouse and pink cardigan; retain this established look.
- Ch128 S50 establishes the temple entrance, gray stone steps/pillars, moss, forested surroundings, dusk palette, and left/right continuity: Qiming on frame-left, Xinlan on frame-right. Keep these clear and sharp; do not transplant the bedroom location from S41–S45.

The helper `python tools/arena_refs.py 129` could not build its list because old empty chapter directories (starting at 101) have no local beat manifests. The actual latest ten finals were therefore checked directly from the Chapter 128 workspace images, in story order; their hashes are recorded above. The series checker now reports manifest-less folders and continues, but the reference helper still needs a manifest-based repair before it can discover recent media-only chapters automatically.

## Cast/camera fixes to apply over the source plan for S01–S10

The source plan uses single-person cast/prompt entries for several shots that are explicitly two-shots or shared dialogue. Since Qiming and Xinlan are physically together at the temple throughout this opening, the rendered working cast for these shared beats is **both `su_qiming` and `qin_xinlan`**. Their expressions and gaze must make the exchange readable. No new person or implied sage is depicted.

| Scene | Working composition and action | Visibility lock |
|---|---|---|
| S01 | Wide temple establishing two-shot; Qiming calls respectfully toward the entrance; Xinlan waits beside him, both looking toward the dark doorway. | Both visible; Qiming frame-left, Xinlan frame-right. |
| S02 | Medium two-shot; the repeated calls receive no answer; Qiming holds his calling posture, Xinlan watches the doorway. | Both visible and reacting to the same silence. |
| S03 | Quiet two-person reaction; birds/forest stillness, their hopeful expressions fade. | Both faces remain legible; do not crop Xinlan out. |
| S04 | Medium OTS/two-shot as Xinlan complains to Qiming; Qiming remains a recognizable listener in frame. | Both visible; Xinlan addresses Qiming, not camera. |
| S05 | Continue the same exchange in a closer two-shot; Xinlan's frustration and Qiming's alarm are both readable. | No isolated solo insert for this shared line. |
| S06 | Qiming briefly covers Xinlan's mouth to stop her; show both people and the one clear contact point. | Both faces/hands visible; anatomically clear; no extra hand. |
| S07 | Xinlan pulls free and argues back, facing Qiming. | Both visible; keep their positions and eyelines consistent. |
| S08 | Qiming snaps at her; close two-shot or OTS that retains Xinlan's reaction. | Do not turn the line into a Qiming-only portrait. |
| S09 | Qiming warns Xinlan; her listening reaction stays in frame. | Both visible, with clean eye-lines. |
| S10 | Qiming blames her if their son is not found; Xinlan absorbs the accusation. | Both visible; emotional focus may favor Qiming, but no interlocutor is omitted. |

For each rendered prompt append `STYLE.md` art direction verbatim and specify full-frame 16:9, detailed sharp temple/background, no artificial bokeh or shallow-DOF. For each character, state body/head orientation and gaze target explicitly; no default frontal gaze. No readable writing, signage, speech bubbles, extra people, or the unseen sage. Close-ups later in the chapter may be solo only when the beat is an intentional isolated reaction or detail.

## Render/review ledger — batch 1

Generated scenes remain in the existing ignored `scenes/` folder; they are not committed or uploaded by default. The generated dimensions are 1376×768, matching Ch128 source finals (rather than the prompt template's outdated 1360×765 target).

| Scene | Attempt | Reference set | Result / QA | SHA-256 | Next action |
|---|---:|---|---|---|---|
| S01 | 1 | Qiming close, Xinlan close, Ch128 S50 | Needs correction: Qiming's gaze fell toward Xinlan instead of the temple entrance. Preserved as `_qa_backup/ch129_s01_v1.jpg`. | `970cd9f19f0a1ce7cc007cb7a3f702cd365d94d26c9ec2433f6e9a358e669a1d` | Superseded |
| S01 | 2 | Qiming close, Xinlan close, Ch128 S50 | Needs correction: gaze still turned toward Xinlan. Preserved as `_qa_backup/ch129_s01_v2.jpg`. | `28a18c03aa7a85a34c3cccd6b1a7548f91028f055b628fff38d92ba42746db42` | Superseded |
| S01 | 3 | Qiming close, Xinlan close, Ch128 S50 | Internally accepted calibration: both figures in-frame, bodies/heads in profile toward the entrance, shared eyeline on doorway, sharp environment. User approval not claimed. | `413a0b9dfe9f4595b40229cc1ef821c0d5c0adb91f0383939bf1342c7c276c69` | Keep as current S01 |
| S02 | 1 | Qiming close, Xinlan close, Ch128 S50, S01 | Pending visual fix: apparent partial/cropped figure fragments at top edge; inspect and correct before accepting. | `dbaf9f5ed63dba1fce0d424d0f348a5d747e67fabda2a8c4843d994cf273534a` | Fix first |
| S03 | 1 | Qiming close, Xinlan close, Ch128 S50, S01 | Pending: same top-edge fragments; gaze appears to drift to partner rather than the silent doorway. | `ba5558cf703be551795cd9c9ad2213d3ede09a05c978fda0a0c27881acc56e2f` | Fix first |
| S04 | 1 | Qiming close, Xinlan close, Ch128 S50, S01 | Pending: apparent top-edge fragments; shared conversation and partner eyelines otherwise present. | `242999994195963d7ebf21b134b1865a536ae6a3df75fe61cf043c3189b235ae4` | Fix first |
| S05 | 1 | Qiming close, Xinlan close, Ch128 S50, S01 | Pending: apparent top-edge fragments; shared conversation and partner eyelines otherwise present. | `01fe54a91e9af9b854779b1df285fb36f242ab025124f5f70defab2002576f11` | Fix first |
| S06 | 1 | Qiming close, Xinlan close, Ch128 S50, S01 | Pending: apparent top-edge fragments; both people and the one hand-to-mouth contact are visible. | `f146bc48fc5ba06fccf199e5b9ce1e1e8a50f16cd3b0a1b15eb06871667c3e5f` | Fix first |
| S07 | 1 | Qiming close, Xinlan close, Ch128 S50, S01 | Pending: apparent top-edge fragments; both people and the release/reply interaction are visible. | `48abf2fe085f95e293cc810a75490397085aecd9d81bf7c9e92a19e51e19dce8` | Fix first |
| S08 | 1 | Qiming close, Xinlan close, Ch128 S50, S01 | Pending: apparent top-edge fragments; both people and connected eyelines are present. | `e9ec09d93c5e4ac453ef9036eff9e01c5f87447fbba534abe3a05d72f6921070` | Fix first |
| S09 | 1 | Qiming close, Xinlan close, Ch128 S50, S01 | Pending: apparent top-edge fragments; both people and warning/listener interaction are present. | `b36906112992e8dbf409e7ace8f54b9cf1ad0c10717513144b1c695ce14f1e37` | Fix first |

Technical check: S01–S09 files exist, decode as JPEG, and match 1376×768; SHA-256 values are recorded above. Visual status: S01 v3 kept; S02–S09 are not accepted because of the top-edge artifact (S03 also needs gaze correction). First batch is incomplete, so S10 has not been generated. The image-call cap of 10 was reached this turn (S01 v2/v3 plus S02–S09). **Next action:** correct S02–S09 first, then generate S10 when the next batch continuation is authorized. **Drive scene upload:** not requested.
