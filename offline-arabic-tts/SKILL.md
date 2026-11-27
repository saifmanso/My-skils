---
name: offline_arabic_tts
description: Survey and use open-weight Arabic TTS engines that clone voices without a cloud API key, including Coqui XTTS-v2, Chatterbox Multilingual and F5-TTS. Use when the user wants a free voice clone or an offline Arabic voice and ElevenLabs has no key connected.
---

# Offline Arabic TTS

## What this covers

- Open-weight TTS engines that run on the user's own machine, clone a voice from a short reference clip, and speak Arabic with no cloud API key.

- None of these is installed here yet, because each one needs PyTorch and a 500 MB to 2 GB model download, and this machine has only 1.5 CPUs and 6 GB of RAM. They belong on a stronger machine or a GPU, and the install commands below are for that machine.

- Never clone a voice the user does not own or does not have permission to clone.

## Coqui XTTS-v2

- Voice cloning from a 3 second audio clip, in 17 languages including Arabic, under the Coqui Public Model License, from https://github.com/coqui-ai/TTS and https://docs.coqui.ai/en/latest/models/xtts.html

- The model is about 1.8 GB. It runs on CPU but is slow there, and a GPU is strongly recommended.

- Install and list languages on the stronger machine.

```text
pip install TTS
tts --model_name tts_models/multilingual/multi-dataset/xtts_v2 --list_language_idx
```

- Generate Arabic with a reference clip of the target voice.

```text
tts --model_name tts_models/multilingual/multi-dataset/xtts_v2 \
  --text "النص العربي هنا" --language_idx ar \
  --speaker_wav reference.wav --out_path voice.wav
```

- Split long Arabic text at clause boundaries and generate one chunk at a time, because one long call can repeat a clause at the tail.

## Chatterbox Multilingual

- Zero-shot voice cloning from a roughly 10 second reference clip, in 23 languages including Arabic, MIT license, from https://github.com/resemble-ai/chatterbox and `pip install chatterbox-tts`

- The multilingual model is about 500 MB, with smaller Turbo and Nano variants. It is the first open source TTS with an emotion exaggeration control, tuned with `exaggeration` and `cfg_weight`.

- Generate Arabic with a reference clip on the stronger machine.

```text
pip install chatterbox-tts
```

```python
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
model = ChatterboxMultilingualTTS.from_pretrained(device="cuda")
wav = model.generate("النص العربي هنا", language_id="ar", audio_prompt_path="reference.wav")
```

- Every generated file carries the Resemble Perth neural watermark, so tell the user the audio is identifiably synthetic.

## F5-TTS

- Flow-matching TTS with zero-shot cloning, Arabic listed among its supported languages, code under MIT at https://github.com/SWivid/F5-TTS

- The weights carry a different license from the code, so check the weight license before you use it in a published video.

- It is benchmarked on a datacenter GPU and is not a good fit for a small CPU machine, so treat it as a research option, not a first choice.

## Dubbing with these engines

- Dubbing a whole video is a separate job from fresh narration, because it translates the audio and keeps the timing.

- For a desktop dubbing app that bundles these engines, pyVideoTrans at https://github.com/jianchang512/pyvideotrans supports F5-TTS and Chatterbox as dubbing channels with cloning, but it is a Windows desktop program, not a Muse skill, so do not install it here.

- Prefer the ElevenLabs skill for dubbing when its key is connected, because its dubbing API keeps the speaker and the emotion in 32 languages.

## Available connectors

- [ElevenLabs](~/workspace/custom-connectors/custom.elevenlabs/CONNECTOR.md) for the cloud voice, cloning, sound effects, music and dubbing once its key is connected.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- When the user wants the best Arabic voice today, prefer his FunLab audio file or the ElevenLabs skill, because both beat these offline engines on Egyptian dialect.

- When the user has no key and no FunLab file and wants a voice now, prefer the installed `piper_tts` skill, because it already runs on this machine.

- When the user has a stronger machine or a GPU, install Chatterbox Multilingual first, because it is MIT licensed, the smallest of the three, and the only one with emotion control.
