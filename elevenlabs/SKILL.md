---
name: elevenlabs
description: Generate lifelike AI voices with ElevenLabs for video narration, in Arabic and Egyptian dialect. Use when the user asks for a voice, narration, voice cloning, voice design, sound effects, music, dubbing, speech-to-speech or transcription for a video.
---

# ElevenLabs Voice

## Use it for Saif's videos

- Generate narration with ElevenLabs instead of the built-in TTS voices, which Saif dislikes for Arabic.

- The voice is FunLab quality because FunLab uses ElevenLabs, so the same account voices work here once the API key is connected.

- Never put an API key in a file, a command argument, an environment variable or a log. The key lives in the registered connection `custom.elevenlabs` and helpers get it through the connector.

## Before you generate anything

- Check the connector first at `~/workspace/custom-connectors/custom.elevenlabs/CONNECTOR.md`. If it says the connection is still pending, stop and tell the user the only missing step is entering his ElevenLabs API key on the secure card.

- List the voices on the account before you pick one, because the public default voices are English only and the Arabic voices live in the account library.

```text
python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py list-voices
```

- Read each voice name, gender, accent and language and pick the closest match to the request. For Saif's lessons the target is a young Egyptian male teacher voice, enthusiastic, clear and medium pace.

- If no Arabic voice is in the list, search the public library for one before you give up, and tell the user the exact search words you tried.

## Generate narration

- Write the script first with full tashkeel, because the voice pronounces fully vowelled Arabic far more correctly than unvowelled text.

- Keep the script in Egyptian dialect only, with no English and no fusha, unless the user asks for another register.

- Generate one voice for the whole narration, never a different voice per sentence, unless the user asks for a dialogue.

- Use model `eleven_multilingual_v2` for Arabic lessons, because it is the high quality multilingual model, and save the output as MP3 or WAV at 48000 Hz mono for video work.

```text
python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py tts \
  --voice-id <voice_id> --model eleven_multilingual_v2 \
  --text-file script_tashkeel.txt --out voice.mp3
```

- Split a long script into short chunks at sentence boundaries and generate one file per chunk, because one very long call can drift in pacing and a failed chunk is cheap to redo.

- Check the finished audio before you use it. Confirm the file exists, check its duration with `ffprobe`, and transcribe a sample with the `transcribe_recordings` skill when pronunciation matters.

- Match the video loudness after the voice is in, with the `audio_cleanup` skill, to minus 14 LUFS.

## Voice settings

- Keep stability near 0.5 and similarity boost near 0.75 for narration, because lower stability sounds more lively and higher stability sounds flatter.

- Keep speed at 1.0 for lessons and raise it only when the user asks for a faster read, because a fast Arabic read garbles the on-screen words.

- Change one setting at a time and regenerate the same sentence, because changing several at once hides which one fixed the problem.

## Voice cloning and voice design

- Clone a voice only from audio the user owns or has permission to clone, and only with his explicit go-ahead, because cloning someone else's voice without permission is not acceptable.

- Instant cloning needs at least 30 seconds of clean audio, and professional cloning needs 30 minutes or more and a Creator plan or higher.

- Design a new voice from a text description when no library voice fits, save the best of the three previews, and keep the description that produced it.

## Sound effects and music

- Generate sound effects from a short plain prompt, such as a whoosh at a scene change or a ding at a payoff, and keep each effect under 5 seconds unless the scene needs more.

- Generate music only when the user asks for it, and mix it about 14 dB under the voice so the narration stays clear.

## Dubbing and speech to speech

- Dub a finished video only when the user asks for it, because dubbing translates the whole audio and preserves the speaker, which is a bigger job than fresh narration.

- Use speech to speech to change a recording into another voice while keeping the performance, and never present the result as the original speaker.

## Available connectors

- [ElevenLabs](~/workspace/custom-connectors/custom.elevenlabs/CONNECTOR.md) for the API, voices and generation.

- [Descript](/opt/hatch/connectors/descript/CONNECTOR.md) for editing an existing audio project.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Websites

- [ElevenLabs](https://elevenlabs.io/) for the voice library, pricing and the dashboard where the API key is created.

- [ElevenLabs API docs](https://elevenlabs.io/docs/api-reference/text-to-speech) for the text-to-speech endpoint, models and voice settings.

## Alternatives for better results

- When no key is connected yet, use the FunLab audio file the user supplies, because that is the same ElevenLabs voice from his own account.

- When the user has no key and no FunLab file, use the offline `piper_tts` skill as a free fallback and tell him plainly that its Arabic voice is fusha and weaker than ElevenLabs.

- When the user wants a voice that sounds like a specific person, offer cloning only with his permission and a clean sample he owns.

- Source skill adapted from the ElevenLabs platform skill by jakerains at https://github.com/neversight/learn-skills.dev/blob/HEAD/data/skills-md/jakerains/agentskills/elevenlabs/SKILL.md, and from the official ElevenLabs MCP server at https://pypi.org/project/elevenlabs-mcp/
