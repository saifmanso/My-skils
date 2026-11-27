---
name: voice_library
description: A catalog of 38 human-sounding voices Saif can pick from for his videos (Roblox stories, cartoon Shorts, ads, lessons). Use whenever he asks for a voice, wants to hear voice options, wants a different voice for a video, asks "what voices do you have", or needs a voice for a specific role (teacher, storyteller, skeptic, friend, girl, energetic). Covers 10 free built-in TTS voices and 28 ElevenLabs voices (4 Egyptian Arabic), all generated directly by Muse. Always use this skill for voice picking instead of guessing a voice.
---

# Voice Library

A catalog of **38 voices** Saif can choose from for his videos. Two sources, both generated directly by Muse:

1. **Built-in TTS (10 voices)** — free, no credit needed. The everyday choice: use these for samples and for full videos while ElevenLabs credit is out. They speak Arabic text but with a non-Egyptian accent.
2. **ElevenLabs API (28 voices)** — the human-quality voices, generated directly through the ElevenLabs API. The higher-quality option once credit returns. 4 of them are Egyptian Arabic.

The full catalog lives in `references/voices.md` — read it whenever you need the complete list, an id, or a character description.

## ⚠️ Credit rule — read this first, every time

- **ElevenLabs has only 130 characters left. Credit resets Wednesday 2026-12-23 09:38 EET.**
- Before generating ANYTHING with ElevenLabs, check the subscription first:
  ```text
  python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py subscription
  ```
- **Never spend ElevenLabs credit on samples.** Sample with the free built-in TTS voices instead.
- If credit is out, say so plainly and use the free TTS voices (or Piper, see `piper_tts`) — never silently burn the last characters.
- When credit returns, ElevenLabs voices are the human-quality choice, especially the 4 Egyptian ones.

## How to pick a voice

Ask what the video needs, then match the role/mood — don't make Saif scroll the whole list:

| Saif's need | First suggestion |
|---|---|
| Arabic lesson, calm teacher | **Helio** (free) or **Mahmoud El zaafrany** (ElevenLabs) |
| Egyptian story / Roblox narration | **Mostafa** or **Mimmo** (ElevenLabs); **Casper 1.2x** (free) if no credit |
| Energetic Short, fast and excited | **Atlas** (free) or **Liam** (ElevenLabs) |
| Girl voice | **Aria** (free) or **Sarah** / **Jessica** (ElevenLabs) |
| Dialogue: skeptic vs friend | Skeptic = **Ronan** (free) or **Callum**; Friend = **Helio** (free) or **George** |
| Deep / serious narrator | **Brian** or **Adam** (ElevenLabs); **Tender Cushion** (free) |
| Warm grandpa / storyteller | **George** (ElevenLabs) or **Briggs** (free) |
| Cheeky / fun girl character | **Rumi** (free) or **Laura** (ElevenLabs) |

### Top picks shortlist (start here)

**Egyptian Arabic — ElevenLabs (the human-quality picks):**
- Mahmoud El zaafrany (`XLs9B3i7c03AkJV2f5tY`) — male, Egyptian
- Mimmo warm arab Narrator (`jpmzWsrGMTnSHjVCQIrU`) — male, Egyptian, warm narrator
- Mostafa - Bold and Spirited (`QvNF0qyyt1Tuy1YAmnzH`) — male, Egyptian, bold
- Will Helmi (`uj9BxaPZUGD5nukc6KG1`) — male, Egyptian

**Free TTS — proven on Arabic:**
- Helio (`avocado_v2:MAI_03`) — calm, friendly teacher. Used in all Azhar lessons. Most neutral for lessons.
- Casper 1.2x (`avocado_v2:casper_1_2x`) — fast, enthusiastic storyteller. Sounds American, not Egyptian.
- Atlas (`avocado_v2:atlas`) — enthusiastic. Fast Arabic can mumble and break caption timing — use for short lines.
- Aria (`avocado_v2:MAI_01`) — girl voice. Used in the first Azhar redos.
- Ronan (`avocado_v2:ronan`) — deep, casual. Good skeptic voice.

## Let him hear before he chooses

Generate a **1-line sample** in the voice so Saif can hear it and pick. Always sample with the **free** TTS voices first:

```text
/opt/hatch/bin/tts speak --output sample-helio.mp3 --language ar --voice avocado_v2:MAI_03 --speed 104 --text-stdin
```

- Pass the sample text via stdin (one short Arabic line, e.g. "أهلاً يا أبطال، النهاردة هنسمع قصة جديدة وممتعة جداً.").
- Speeds that worked before: Helio 104, Atlas 135, Casper 1.2x 120, Aria 104, Ronan 135.
- Verify the file exists and check its duration with `ffprobe` before sending it.
- Offer 2–3 samples at most at a time — don't dump the whole catalog on him.
- If he wants to hear an ElevenLabs voice and credit is available, generate the same line with that voice (see below). If credit is out, say so and offer the free equivalent instead.

## Generate full narration

### With free built-in TTS (no credit needed) — use this first

Same `tts speak` command as the samples, with the full script via stdin. Note honestly: these voices speak Arabic but with a non-Egyptian accent (Casper sounds American). Helio is the most neutral for lessons.

### With ElevenLabs API (human quality, needs credit) — once credit returns

```text
python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py tts \
  --voice-id <voice_id> --model eleven_multilingual_v2 \
  --text-file script_tashkeel.txt --out voice.mp3
```

- Write the script first **with full tashkeel** — the voice pronounces fully vowelled Arabic far more correctly.
- Keep the script in Egyptian dialect only, no English and no fusha, unless he asks for another register.
- Split a long script into short chunks at sentence boundaries — one file per chunk.
- Never put the API key anywhere. It lives in the registered connection `custom.elevenlabs` and the helper gets it through the connector.

### After generating

- Check the finished audio: file exists, duration with `ffprobe`, and transcribe a sample with the `transcribe_recordings` skill when pronunciation matters.
- Match video loudness after the voice is in, with the `audio_cleanup` skill, to −14 LUFS.

## Voice cloning and sound effects — not this skill

- Cloning a voice, designing a new voice, or making sound effects: use the `sound_lab` skill.
- Cloning is only ever from audio Saif owns or has permission to clone, with his explicit go-ahead each time. Never clone a real person's voice (a YouTuber, a narrator, a celebrity) without their permission. Instant cloning is blocked on the free ElevenLabs plan anyway.
- Full narration/voice-generation technique: see the `elevenlabs` skill.
- Free offline fallback voice: see the `piper_tts` skill (fusha, weaker Egyptian).

## Related skills

- [ElevenLabs Voice](~/workspace/custom-skills/elevenlabs/SKILL.md) — narration technique, voice listing, generation.
- [Sound Lab](~/workspace/custom-skills/sound_lab/SKILL.md) — sound effects, voice cloning, voice design, speech-to-speech.
- [Piper TTS](~/workspace/custom-skills/piper-tts/SKILL.md) — free offline fallback voice.
- [Audio Cleanup](~/workspace/custom-skills/audio-cleanup/SKILL.md) — loudness to −14 LUFS.
- Full catalog: [references/voices.md](references/voices.md)
