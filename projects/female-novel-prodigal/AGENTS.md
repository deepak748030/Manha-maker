# New-project rules (female-novel-prodigal)

- Keep separate from adopted-fake-young-master: different cast.json, drafts under this project, Drive parent is "New manhua" (1xJC2D2vKlyRjY2zw3HIR_Eq3fEiLSxvG).
- Per chapter: fetch full source text first (check listing title/URL), clean ASCII design note, write exactly 50 beats + 10 blocks, verify target chapter alone (unknown cast, CJK/Cyrillic/Devanagari in hi, internal/cross similarity >0.7) before packing.
- Name/title in Roman Hinglish only; no Chinese script in hi, prompts, or packed outputs.
- Pack with: python3 tools/pack_planning.py <draft.json> female-novel-prodigal
- Drive child folder must use MIME application/vnd.google-apps.folder, name Chapter_<NNN> zero-padded; upload 4 files; list-verify 4/4 and record webViewLink in drive.json.
- If QQ chapter is subscription-locked (preview + login/subscribe wall), stop at that chapter, do not reconstruct/invent; ask user for TXT/EPUB upload or mirror link.
- No images/audio in planning phase unless user asks.
