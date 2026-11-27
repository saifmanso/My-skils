---
name: sound_lab
description: Generate sound effects for videos and clone or design voices with ElevenLabs. Use whenever the user asks for a sound effect (whoosh, ding, chime, pop, thud, sparkle, or any SFX for a scene), wants to clone a voice, design a new voice from a description, change a recording into another voice (speech-to-speech), or needs audio for a video when ElevenLabs is out of credits. Also use when a video needs SFX mixed in at word timings, or when the user says "make a sound" or "imitate a voice".
---

# Sound Lab

Make sound effects and voices for Saif's videos (Roblox story videos,
cartoon Shorts, ads). Two engines: ElevenLabs API when it can deliver,
ffmpeg synthesis when it cannot. Never promise ElevenLabs audio without
checking quota first — his credit is exhausted until 23 December 2026.

## The rules that never bend

- **Voice cloning consent.** Clone a voice ONLY from audio Saif owns or has
  permission to clone, and ONLY with his explicit go-ahead each time.
  NEVER clone a real person's voice — a YouTuber, a narrator, a celebrity,
  a teacher — without their permission. If he asks for a specific person's
  voice, ask whose it is and whether he has permission; if the answer is
  no, offer voice design instead (a new voice from a description).
- **Speech-to-speech honesty.** Changing a recording into another voice
  keeps the performance, not the speaker. Never present the result as the
  original speaker, and never use it to fake what someone said.
- **No key anywhere.** The ElevenLabs API key lives in the registered
  connection `custom.elevenlabs` and reaches the helper through the
  connector. Never put a key in a file, a command argument, an environment
  variable or a log.
- **Tell him which engine made it.** Every delivery says plainly whether
  the audio came from ElevenLabs, FunLab, Piper, or ffmpeg, because the
  quality difference matters to him.

## Step 0 — check quota first (every time)

Before any ElevenLabs call, check what the account can still do:

```text
python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py subscription
python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py list-voices
```

Read `character_count` vs `character_limit` and the plan. If the quota is
exhausted (it is, until 23 December 2026) or the call returns 402, do NOT
retry ElevenLabs — go straight to the fallback below and say so plainly.
The free plan also blocks Egyptian voices via the API, so even with credit,
an Egyptian voice may refuse: that is a plan limit, not a bug.
Also check `can_use_instant_voice_cloning`: on the free plan it is
`false` — instant cloning is blocked entirely, not just out of credit.
Only a paid plan unlocks it.

## Fallback ladder (when ElevenLabs cannot deliver)

| Need | Fallback | Where |
|---|---|---|
| Narration voice | The FunLab audio file Saif supplies (same ElevenLabs voice, from his own account) | He sends the file; mux it in |
| Narration voice, no file | Piper TTS, free offline, fusha Jordanian voice | `~/workspace/custom-skills/piper-tts/` |
| Sound effects | ffmpeg synthesis, no credits needed | `scripts/sfx.py` in this skill |
| Noisy recording | ffmpeg `afftdn` + highpass (see `audio_cleanup`) | `~/workspace/custom-skills/audio-cleanup/` |

## Sound effects via ElevenLabs

Generate from a short plain prompt, one effect per call. Keep each effect
under 5 seconds unless the scene needs more.

```text
python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py sfx \
  --text "a soft whoosh as a scene changes" --duration 2 --out sfx_whoosh.mp3
```

`--duration` is seconds (0.5–22). `--prompt-influence` (0–1, default 0.3)
controls how literally the prompt is followed; raise it only when the
result ignores the prompt. SFX spends credits like TTS does, so check
quota first.

## Sound effects via ffmpeg (no credits, always works)

```text
python3 ~/workspace/custom-skills/sound_lab/scripts/sfx.py whoosh ding --out-dir ./sfx
python3 ~/workspace/custom-skills/sound_lab/scripts/sfx.py --list
```

Effects and what they are (all 48000 Hz mono WAV, peak-limited to -1 dB):

| Effect | Length | Sound |
|---|---|---|
| `whoosh` | 0.40s | rising chirp 300 → 780 Hz, scene change |
| `ding` | 0.70s | 1318 + 1760 Hz, exponential decay, payoff moment |
| `sad` | 0.50s | descending sine 400 → 300 Hz, sad beat |
| `chime` | 0.90s | arpeggio 523 → 659 → 784 Hz, happy ending |
| `pop` | 0.15s | quick blip 900 → 250 Hz, appearing object |
| `thud` | 0.30s | low 90 Hz thump, landing / door |
| `sparkle` | 0.60s | bright arpeggio 1568 → 2093 → 2637 Hz, magic / idea |

These reproduce the SFX first made for the Maven Toon study-short v2
(`~/workspace/maven-toon-projects/study-short-v2/sfx_*.wav`); the four
originals were verified by spectral analysis on 2026-11-26.

### The exact ffmpeg recipes (for when the script is not enough)

Whoosh — linear chirp, phase `2*pi*(f0*t + (f1-f0)*t^2/(2*d))`:

```text
ffmpeg -y -f lavfi -i "aevalsrc='sin(2*PI*(300*t+600*t*t))':s=48000:d=0.4" \
  -filter_complex "[0:a]afade=t=in:st=0:d=0.05,afade=t=out:st=0.25:d=0.15[aout];[aout]alimiter=limit=0.89[out]" \
  -map "[out]" -t 0.4 -ar 48000 -ac 1 sfx_whoosh.wav
```

Ding — two sines with exponential decay:

```text
ffmpeg -y -f lavfi -i "aevalsrc='(sin(2*PI*1318*t)+sin(2*PI*1760*t))*0.5*exp(-4*t)':s=48000:d=0.7" \
  -filter_complex "[0:a]afade=t=out:st=0.5:d=0.2[aout];[aout]alimiter=limit=0.89[out]" \
  -map "[out]" -t 0.7 -ar 48000 -ac 1 sfx_ding.wav
```

Sad — descending sine:

```text
ffmpeg -y -f lavfi -i "aevalsrc='sin(2*PI*(400*t-100*t*t))':s=48000:d=0.5" \
  -filter_complex "[0:a]afade=t=in:st=0:d=0.05,afade=t=out:st=0.35:d=0.15[aout];[aout]alimiter=limit=0.89[out]" \
  -map "[out]" -t 0.5 -ar 48000 -ac 1 sfx_sad.wav
```

Chime — three sine notes at 0 / 200 / 400 ms, each ringing ~0.5s, mixed:

```text
ffmpeg -y -f lavfi -i "sine=frequency=523:duration=0.5:sample_rate=48000" \
  -f lavfi -i "sine=frequency=659:duration=0.5:sample_rate=48000" \
  -f lavfi -i "sine=frequency=784:duration=0.5:sample_rate=48000" \
  -filter_complex "[0:a]afade=t=out:st=0.35:d=0.15[a0];[1:a]adelay=200,afade=t=out:st=0.55:d=0.15[a1];[2:a]adelay=400,afade=t=out:st=0.75:d=0.15[a2];[a0][a1][a2]amix=inputs=3:normalize=0[aout];[aout]alimiter=limit=0.89[out]" \
  -map "[out]" -t 0.9 -ar 48000 -ac 1 sfx_chime.wav
```

### Mixing SFX into a voice track

Mix each effect at the word timing it belongs to (the `words.json` timings
from `toon.py words`, or Whisper timings). Delay + mix, then normalize:

```text
ffmpeg -y -i voice.wav -i sfx_whoosh.wav -i sfx_ding.wav -filter_complex \
  "[1:a]adelay=5100|5100[whoosh];[2:a]adelay=8860|8860[ding]; \
   [0:a][whoosh][ding]amix=inputs=3:normalize=0, loudnorm=I=-14:TP=-1.5:LRA=11" \
  -ar 48000 -ac 1 voice_with_sfx.wav
```

Delays are in milliseconds. Keep the SFX quieter than the voice — if an
effect drowns a word, lower its volume with `volume=0.6` on its branch
before the mix.

## Voice cloning

Instant cloning needs 30+ seconds of clean audio (one speaker, no music,
no background noise). Professional cloning needs 30+ minutes and a Creator
plan or higher. The helper warns when the sample is under 30 seconds.
**Free-plan block (checked 2026-11-26):** the account's subscription
returns `can_use_instant_voice_cloning: false` — instant cloning is
unavailable on the free plan at all, even with credit. Do not attempt a
clone on this account until the plan is upgraded; offer voice design
(which also needs credit) or the FunLab route instead, and say why.

```text
python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py clone \
  --name "My Voice" --files sample1.wav sample2.wav --description "young male, Egyptian"
```

The command prints the new `voice_id` — save it next to the sample, and
note whose voice it is and that Saif approved the clone. Then generate
narration with that voice id through the `elevenlabs` skill's `tts`
command. Cloning itself does not spend narration credits, but every
generation with the cloned voice does.

## Voice design (no sample needed)

When no library voice fits, describe the voice in words. The API returns
up to 3 previews — listen to all three, keep the best one, and keep the
description that produced it.

```text
# 1. Preview — saves voice_preview_preview1..3.mp3 + voice_preview_description.txt
python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py design \
  --description "young Egyptian male, enthusiastic, warm, fast-paced" \
  --text "مرحبا، أنا صوت جديد. سأحكي لكم قصة قصيرة وممتعة." \
  --out-prefix voice_preview

# 2. Save the winner to the library (only after Saif picks one)
python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py design-save \
  --generated-voice-id <id from the preview> --name "My Voice" \
  --description "young Egyptian male, enthusiastic, warm, fast-paced"
```

Design previews are generated audio, so they spend credits too — check
quota first. A good description names age, gender, accent, energy, and
pace ("young Egyptian male, enthusiastic, warm, fast-paced"), not just
"a nice voice".

## Speech-to-speech

Change a recording into another voice while keeping the performance
(timing, emotion, emphasis). The input should be a clean recording;
music or noise in it comes out in the result.

```text
python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py sts \
  --voice-id <voice_id> --audio-file performance.wav --out performance_new_voice.mp3
```

Default model is `eleven_multilingual_sts_v2` (right for Arabic);
use `eleven_english_sts_v2` for English only. Never present the result
as the original speaker — if it goes into a video, the voice on screen
is the target voice, not the person who recorded it.

## Noise removal

For a noisy recording, prefer the ElevenLabs isolator when the key works:

```text
python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py isolate \
  --audio-file noisy.mp3 --out clean.mp3
```

Keep the original file — isolation cannot be undone. When ElevenLabs
cannot deliver, use the ffmpeg `afftdn` + highpass recipe in the
`audio_cleanup` skill instead.

## Verify before delivery (every time)

1. The file exists and is not 0 bytes.
2. Duration is sensible: `ffprobe -v error -show_entries format=duration -of csv=p=0 file.wav` — an SFX should be under 5 seconds unless the scene needs more; a narration should match the script length.
3. For anything going into a video, loudness-match to -14 LUFS with the
   `audio_cleanup` skill (`loudnorm=I=-14:TP=-1.5:LRA=11`, 48000 Hz mono)
   and measure the result before delivering it.
4. Listen to the first seconds when pronunciation, timing, or the voice
   itself matters — a file that exists is not proof it sounds right.

## Related skills

- [ElevenLabs Voice](~/workspace/custom-skills/elevenlabs/SKILL.md) — narration, voice list, TTS settings.
- [Piper TTS](~/workspace/custom-skills/piper-tts/SKILL.md) — free offline fallback voice (fusha, Jordanian).
- [Audio Cleanup](~/workspace/custom-skills/audio-cleanup/SKILL.md) — loudness to -14 LUFS, noise removal, mixing voice and music.
- [Maven Toon](~/workspace/custom-skills/maven_toon/SKILL.md) — where SFX get mixed into cartoon Shorts at word timings.
- [Transcribe Recordings](~/workspace/custom-skills/transcribe-recordings/SKILL.md) — check a generated voice actually said the right words.

## Connector

- [ElevenLabs](~/workspace/custom-connectors/custom.elevenlabs/CONNECTOR.md) — the API helper, quota checks, error recovery (402 = out of credits, do not retry; 429 = wait once, then stop).
