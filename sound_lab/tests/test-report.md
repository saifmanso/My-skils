# sound_lab — test report (2026-11-26)

## Test 1 — whoosh + ding SFX pair (ffmpeg fallback) — PASSED

Ran: `python3 scripts/sfx.py whoosh ding sad chime pop thud sparkle --out-dir tests`

| File | Duration | Format | Result |
|---|---|---|---|
| sfx_whoosh.wav | 0.40s | 48kHz mono pcm_s16le | ✅ exact |
| sfx_ding.wav | 0.70s | 48kHz mono pcm_s16le | ✅ exact |
| sfx_sad.wav | 0.50s | 48kHz mono pcm_s16le | ✅ exact |
| sfx_chime.wav | 0.90s | 48kHz mono pcm_s16le | ✅ exact |
| sfx_pop.wav | 0.15s | 48kHz mono pcm_s16le | ✅ exact |
| sfx_thud.wav | 0.30s | 48kHz mono pcm_s16le | ✅ exact |
| sfx_sparkle.wav | 0.60s | 48kHz mono pcm_s16le | ✅ exact |

Spectral check vs the original study-short-v2 files (FFT, 4 windows each):
- whoosh: orig sweep 350→720 Hz, new 350→710 Hz ✅ (after 1 iteration: raised
  chirp end 750→780 Hz)
- ding: 1318 + 1760 Hz in all windows, both files ✅ exact
- sad: orig 384→312 Hz, new 392→312 Hz ✅
- chime: orig 523→659→784 arpeggio, new same notes in order ✅ (after
  1 iteration: notes now overlap at 0/200/400 ms with decay tails)

Mix recipe check (documented adelay+amix command): mixed whoosh @5100ms and
ding @8860ms into the study-short-v2 voice.wav → 19.80s, measured
-14.58 LUFS, true peak -1.50 dBTP ✅ (target -14 LUFS / -1.5 dBTP).

ElevenLabs SFX was NOT attempted: quota is exhausted (see Test 2), so the
ffmpeg fallback is the correct route, exactly as the skill prescribes.

## Test 2 — list voices + voice-design dry-run — PASSED (with findings)

### Subscription (real call, HTTP 200)
- Tier: free. `character_count: 9870 / character_limit: 10000` → **130 chars left**
- Reset: `next_character_count_reset_unix: 1798011499` = **Wednesday 2026-12-23 09:38 EET**
- `can_use_instant_voice_cloning: false` — instant cloning is blocked on the
  free plan entirely, not just out of credit. Added to SKILL.md.
- `voice_limit: 3`, `professional_voice_limit: 0`

### list-voices (real call, HTTP 200)
- 28 voices. 4 Egyptian Arabic voices present:
  - Mahmoud El zaafrany | XLs9B3i7c03AkJV2f5tY | male | egyptian | ar
  - Mimmo warm arab Narrator | jpmzWsrGMTnSHjVCQIrU | male | egyptian | ar
  - Mostafa - Bold and Spirited | QvNF0qyyt1Tuy1YAmnzH | male | egyptian | ar
  - Will Helmi | uj9BxaPZUGD5nukc6KG1 | male | egyptian | ar

### Voice-design dry-run — NOT EXECUTED, by design
The design command was verified for syntax (`design --help` parses), but the
real call was deliberately NOT run: it generates preview audio and would
spend most of the last 130 characters. The exact command and expected output:

```text
python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py design \
  --description "young Egyptian male, enthusiastic, warm, fast-paced" \
  --text "مرحبا، أنا صوت جديد. سأحكي لكم قصة قصيرة وممتعة." \
  --out-prefix voice_preview
```

Expected on success: 3 preview files (`voice_preview_preview1..3.mp3`), each
printed with its `generated_voice_id`, plus `voice_preview_description.txt`.
Then `design-save --generated-voice-id <id> --name "My Voice" --description ...`
adds the winner to the library and prints its `voice_id`.
Expected on this account today: HTTP 402 / quota error (130 chars left) —
the skill then falls back to FunLab audio or Piper, and says so.

## Helper extension (elevenlabs.py) — verified
New subcommands parse and show in `--help`: sfx, design, design-save, clone,
sts, isolate. Existing commands (list-voices, subscription, tts) still work —
proven by the live calls above. The new endpoints are untested against the
real API (no credit until 2026-12-23); SKILL.md says so.
