---
name: piper_tts
description: Generate speech offline with Piper, a free CPU-only neural TTS engine with no API key and no cloud. Use as a free fallback when ElevenLabs has no key connected yet, for short Arabic or English narration.
---

# Piper Offline TTS

## When to use it

- Use Piper only as a free offline fallback, because its Arabic is fusha and weaker than ElevenLabs and it has no Egyptian dialect voice.

- Use it when the user has no ElevenLabs key connected and no FunLab audio file, and he wants a voice now instead of waiting.

- Never present Piper audio as ElevenLabs quality, because it is not.

## What is installed

- Engine `piper-tts` 1.8.0 in `~/workspace/custom-skills/piper-tts/.venv/`, MIT license, from https://github.com/rhasspy/piper

- Arabic voice `ar_JO-kareem-medium.onnx` (61 MB) in `~/workspace/custom-skills/piper-tts/voices/`, male, Jordanian Arabic. It is the only Arabic voice Piper ships. There is no Egyptian Arabic voice and no Arabic female voice.

- Tested on 2026-11-23: one fully vowelled Arabic sentence synthesized in 3.5 seconds on CPU and produced a 4.96 second WAV. A Whisper check of the output garbled the Egyptian dialect words, so treat its Egyptian dialect pronunciation as weak and always listen before you use it in a video.

## Generate speech

- Write the text with full tashkeel, because Piper reads vowelled Arabic far more correctly than unvowelled text.

- Split a long script into short sentences and generate one WAV per sentence, because one long call can drift and a failed sentence is cheap to redo.

- Generate with the installed venv and the Kareem medium model.

```text
~/workspace/custom-skills/piper-tts/.venv/bin/python -m piper \
  -m ~/workspace/custom-skills/piper-tts/voices/ar_JO-kareem-medium.onnx \
  -c ~/workspace/custom-skills/piper-tts/voices/ar_JO-kareem-medium.onnx.json \
  -i script.txt -f voice.wav
```

- Convert the WAV to 48000 Hz mono for video work and normalize it with the `audio_cleanup` skill to minus 14 LUFS.

## Settings

- Keep the defaults first and change `--length-scale` only when the read is too fast or too slow, because a smaller value speeds the voice up and a larger value slows it down.

- Keep `--noise-scale` at its default unless the voice sounds flat, because raising it adds variety and raising it too far adds noise.

## Available connectors

- [ElevenLabs](~/workspace/custom-connectors/custom.elevenlabs/CONNECTOR.md) for the better cloud voice once its key is connected.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- When the user can wait, prefer his FunLab audio file or the ElevenLabs skill, because both sound far more Egyptian and natural than Piper.

- When the lesson is short and the user wants it now, use Piper and tell him plainly that the voice is fusha and robotic next to FunLab.

- Source skill adapted from the Piper Local Neural TTS Engine skill at https://github.com/hinvec/security-scanned-skills/blob/HEAD/skills/piper-local-neural-tts-engine/SKILL.md, engine at https://github.com/rhasspy/piper, voices at https://huggingface.co/rhasspy/piper-voices
