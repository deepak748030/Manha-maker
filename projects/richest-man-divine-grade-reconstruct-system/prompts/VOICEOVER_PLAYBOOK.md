# VOICEOVER PLAYBOOK — exact narrator reproduction

The voiceover is a **verbatim Hindi narration** read by ONE approved narrator. There is no hidden
"voice prompt": the beat text in `chapters/XX/Chapter_XX_Hindi_Narration.txt` IS the script, and the
voice is a fixed identity. Reproducing it exactly = reusing the committed MP3s.

## Ground truth
- `chapters/01/audio/ch01_b01..b13.mp3` and `chapters/02/audio/ch02_b01..b13.mp3` are the approved
  narration audio. If a file exists, **use it as-is** — never regenerate (TTS is stochastic: new
  runs change pacing, pitch and bytes; beat durations shift and the timing plan goes stale).
- Checksums for external verification: `manifests/chapter01_asset_manifest.json`,
  `manifests/chapter02_asset_manifest.json`.

## Narration writing style (script = "prompt")
- Hindi, first person (the protagonist narrates), past tense, recap-drama tone — matches the source
  recap (https://www.youtube.com/watch?v=HwN8_QNihns).
- 13 beats per episode, each **340–470 characters** (incl. spaces). Episode total ≈ 5,200–5,400
  chars ≈ 6:45–6:50 spoken. Dialogue in single quotes ('...'), character names per
  `EXACT_CLONE_PLAYBOOK.md` §1. Beat blocks formatted `[BEAT N]` + blank line.
- Story shape: cold open → escalation → comedic/dramatic peak → hook line ending
  ("...कहानी अभी बाकी है।").
- Duration heuristic: ≈ 0.076 s/char, but **measured mp3 durations are the only ground truth**.

## Voice registration in a NEW session (session voice_ids are not portable)
1. Read `voice_profiles/approved_hindi_narrator/` (repo root): `PROFILE.json`
   (profile_id `approved-hindi-narrator-2026-12-10`, language `hi-IN`, user-approved 2026-12-10,
   original session id `voice-13`, `voice_id_portable: false`) and the approved reference sample
   `approved_voice_reference.wav` (17.56 s, 24 kHz mono, sha256
   `347f935b8d8507532922f951eba8f0e400c9a7db69eb1b0192a6a65a592a0dde`). ch01 + ch02 were voiced in
   the production session as `voice-00` (same approved narrator), so the committed MP3s and this
   reference WAV together define the exact voice.
2. Call `add_voice` with:
   - `language`: `'hi'`
   - `voice_identity`: `{"use_case": "narration", "gender": "masculine"}`
   - `text`: the audition text stored in `voice_profiles/` (≈30–45 words of the actual narration,
     so the audition doubles as a preview)
3. The tool returns two candidates; the user listens and picks. **A voice is only approved when the
   user picks it** — never auto-assign.
4. **Compare the chosen voice against the reference sample in `voice_profiles/`** (timbre, pace,
   energy). If neither candidate matches the established narrator, call `add_voice` again with
   `voice_identity.index` incremented to audition a fresh pair. Do not substitute silently — ask.

## Synthesis
```
generate_speech(
  file_path = "projects/<slug>/chapters/XX/audio/chXX_bNN.mp3",
  text      = <exact [BEAT N] text from the narration file>,
  voice_id  = <registered this session>,
  language  = "hi"
)
```
- Caps: **10 clips per turn**, 1500 chars per call (beats fit comfortably). `language='hi'` is
  required when the text is Hindi.
- Synthesize beats in order b01…b13; one mp3 per beat; keep the same `voice_id` for every clip in
  the episode (and across episodes of the same series).

## QA for audio
- After synthesis, measure each mp3 (ffprobe via `imageio_ffmpeg.get_ffmpeg_exe()`) and record the
  table in the project history; feed the numbers into the sub-shot weight plan
  (`EXACT_CLONE_PLAYBOOK.md` §2.5).
- Listen-check a sample: beginning, middle, end. No clipping, no dropped clips (an absent result is
  never "completed").
