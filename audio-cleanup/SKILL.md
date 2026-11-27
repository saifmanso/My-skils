---
name: audio_cleanup
description: Clean up voice audio for videos with ffmpeg, including loudness normalization to minus 14 LUFS, noise removal and high-pass filtering, plus ElevenLabs voice isolation when its key is connected. Use after any FunLab, ElevenLabs, Piper or recorded voice is generated, before it goes into a video.
---

# Audio Cleanup

## When to use it

- Clean every voice file before it goes into a video, because raw TTS and phone recordings are usually too quiet, too loud or hissy next to music.

- Use this skill after the voice is generated, never as a substitute for a good voice, because cleanup cannot fix a mispronounced word or a wrong voice.

## Normalize loudness with ffmpeg

- Match the video loudness target of minus 14 LUFS with a true peak of minus 1.5 dB, because that is the loudness the video tools expect.

- Run one ffmpeg command that removes low rumble, reduces steady noise and normalizes in a single pass.

```text
ffmpeg -y -i voice.mp3 -af "highpass=f=80,afftdn=nf=-25,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -ac 1 voice-clean.wav
```

- Tested on 2026-11-23 on a 39 second FunLab MP3: the cleaned WAV kept the full 39.04 seconds and measured minus 15.06 LUFS with a true peak of minus 1.50 dBTP, which is close to the target. Run a second loudnorm pass when the measurement is more than 2 LU away from minus 14.

- Measure the result before you deliver it.

```text
ffmpeg -i voice-clean.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -
```

- Read `output_i` for the integrated loudness and `output_tp` for the true peak, and repeat the normalize step when either is far from the target.

## Remove background noise

- Prefer the ffmpeg `afftdn` filter in the command above for steady hiss, because it needs no extra install and runs on CPU.

- Use a gentle noise floor of minus 25 dB first, because a stronger setting eats the voice and makes it sound underwater.

- When the recording has loud background noise, such as a fan or street sound, use the ElevenLabs voice isolator instead, because it separates the voice from the noise instead of only lowering the hiss.

## Isolate a voice with ElevenLabs

- Use the ElevenLabs `isolate_audio` tool when the key is connected, because it removes background noise from a recording while keeping the voice.

- Keep the original file beside the cleaned one, because isolation cannot be undone and a bad result needs the original.

- This step is untested without a key, so label it as untested until the first real call succeeds.

## Mix voice and music

- Mix music about 14 dB under the voice, because the narration must stay clear over the music.

- Check the mix by listening to the first 30 seconds, because a music bed that sounds fine alone can still drown the voice.

## Available connectors

- [ElevenLabs](~/workspace/custom-connectors/custom.elevenlabs/CONNECTOR.md) for voice isolation once its key is connected.

- [Descript](/opt/hatch/connectors/descript/CONNECTOR.md) for editing an existing audio project.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- When the voice already sounds clean, skip the noise filter and run only loudnorm, because every extra filter risks hurting the voice.

- When the voice is a phone recording with echo, re-record it instead of cleaning it, because cleanup cannot remove echo.

- When the user wants the voice louder in the video, raise the video mix level instead of re-normalizing the file, because re-normalizing twice degrades it.
