# AUDIO_PRODUCTION_RULES.md (doc §11 + user rules)
- Narration voice of record: profile `approved-hindi-narrator-2026-12-10` (see `voice_profiles/approved_hindi_narrator/PROFILE.json`); approved reference sample `approved_voice_reference.wav` (17.56s/24kHz, sha256 347f935b...). Session voice `voice-00` selected by user 2026-12-13; voice-12 NOT approved. Ask before any substitution.
- Register a voice via add_voice in any fresh session BEFORE generate_speech. Max 10 clips/turn.
- Hindi narration: natural, clear, emotionally appropriate, correctly attributed; dramatic pauses where suitable; THIRD person past for this series ("श्याऊई ने..."), dialogues in single quotes. Protagonist name canon: श्याऊई (typo "लीन ई"/"शाऊई" = fix before TTS).
- TTS lengths vary run-to-run: ALWAYS re-measure generated mp3s (ffprobe) and re-derive dwells from measured audio — never estimate.
- Scene-to-audio mapping is mandatory (beats JSON). Keep narration / dialogue / SFX / music in separate folders; no copyrighted music.
