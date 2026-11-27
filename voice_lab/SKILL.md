---
name: voice_lab
description: Make voices without FunLab — Muse creates them. Design a new human-like voice from a description, or imitate someone's voice from a short audio clip (target: close enough to recognize, about 75% similar). Use whenever Saif asks for a new voice, a voice for a character (the twin, a monster, a teacher, a friend), says "make me a voice", "اعمل صوت", "قلد صوت", "صوت شبيه للبشر", or wants a voice that sounds human without opening FunLab. Always use this skill for voice creation instead of guessing a voice or sending him to FunLab.
---

# Voice Lab — Muse makes the voices

Saif's rule (2026-11-26): **no FunLab — Muse makes the voices.** Two jobs in this skill:

1. **A new human-like voice** — designed from a description (age, gender, accent, energy, pace) or built from a free base voice + tuning.
2. **Imitate a voice (~75%)** — clone a voice from a short reference clip so it sounds like the same person: same pitch, tone and accent, recognizable on first listen. "75%" is Saif's bar, not a guaranteed score — if a clone sounds below that, say so plainly and try a cleaner reference or another engine. Saif himself is the judge: he listens and rates it.

## The rules that never bend

- **Consent.** Imitate ONLY a voice Saif owns or has permission to use: his own voice, a person who agreed, or a fictional character. NEVER a real YouTuber, narrator, celebrity, or teacher without their permission. If he names a specific person, ask whose it is and whether he has permission; if the answer is no, offer voice design instead (a new voice from a description).
- **No FunLab in this skill.** Never send him to FunLab to make a voice — that is the old way. The voices here are made by Muse, with the engines below.
- **Tell him which engine made it.** Every delivery says plainly whether the audio came from built-in TTS, Chatterbox, Piper, or ElevenLabs, because the quality difference matters to him.
- **No key anywhere.** The ElevenLabs key lives in the registered connection `custom.elevenlabs` and reaches the helper through the connector. Never put a key in a file, a command argument, an environment variable, or a log.
- **Never spend ElevenLabs credit on samples.** Sample with the free engines first.

## Step 0 — check what the engines can do (every time)

```text
python3 ~/workspace/custom-connectors/custom.elevenlabs/bin/elevenlabs.py subscription
```

- **ElevenLabs has only 130 characters left. Credit resets Wednesday 2026-12-23 09:38 EET.** Voice design and generation spend credits like TTS does, so until the reset, ElevenLabs routes are effectively OFF unless Saif explicitly says otherwise. If a call returns 402, do NOT retry.
- **Instant cloning on ElevenLabs is blocked on the free plan** (`can_use_instant_voice_cloning: false`, checked 2026-11-26). Do not attempt a clone there until the plan is upgraded.

## Method 1 — Character voice from a free base voice (works now, no credit)

Pick a base voice from the `voice_library` catalog, then shape it into a character:

```text
/opt/hatch/bin/tts speak --output base.mp3 --language en --voice <voice_id> --speed <speed> --text-stdin
```

- Base voices that worked before: **Ronan** (`avocado_v2:ronan`, deep, casual), **Chipper** (`avocado_v2:qvd_00052`, fast storyteller), **Helio** (`avocado_v2:MAI_03`, calm teacher), **Aria** (`avocado_v2:MAI_01`, girl voice), **Atlas** (`avocado_v2:atlas`, enthusiastic), **Casper 1.2x** (`avocado_v2:casper_1_2x`, fast, excited).
- Speeds that worked: Helio 104, Atlas 135, Casper 1.2x 120, Aria 104, Ronan 135. Slower (85–95) sounds deeper and calmer; faster (120–140) sounds younger and more excited.
- Then shift the pitch with ffmpeg — this is what turns a base voice into a *different* voice:

```text
# deeper by ~12% (monster, twin, villain, grandpa): pitch down, duration kept.
# NOTE: the tts output is 24000 Hz mono — resample to 48000 FIRST, or the
# pitch math below is wrong (asetrate is absolute, not relative to the input).
ffmpeg -y -i base.mp3 -filter_complex \
  "[0:a]aresample=48000,asetrate=42240,aresample=48000,atempo=1.1364,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map "[a]" -ar 48000 -ac 1 character.mp3
# higher by ~12% (kid, cheeky girl, excited friend): pitch up, duration kept
ffmpeg -y -i base.mp3 -filter_complex \
  "[0:a]aresample=48000,asetrate=53760,aresample=48000,atempo=0.8929,loudnorm=I=-14:TP=-1.5:LRA=11[a]" \
  -map "[a]" -ar 48000 -ac 1 character.mp3
```

- Keep the pitch shift between 0.85 and 1.15 — further than that sounds robotic or chipmunk-like, not human.
- Built-in TTS voices speak Arabic with a non-Egyptian accent and English clearly. Say so honestly when it matters; the Egyptian human-like voices need ElevenLabs credit.

### Example — the twin's voice (first voice made in this skill)

Manso narrates with Chipper (fast, bright). His twin is the same person, darker: base **Ronan**, speed 95, pitch down 12% (resample to 48000 first, then `asetrate=42240`, `atempo=1.1364`). Sample line: "Hello, Manso. I've been waiting in the mirror." Saved as a profile (see below) so every future twin line uses the same recipe.

## Method 2 — Imitate a voice from a clip (~75% target)

**Engine: Chatterbox Multilingual** (open source, MIT, zero-shot cloning from a ~10 s clip, Arabic + English). It runs in this skill's own venv on CPU — slow, but it works on this machine for short lines.

> ⚠️ **DOES NOT RUN ON THIS MACHINE (verified 2026-11-26, two attempts):** the model loads and starts generating, but the process is killed by the Linux OOM killer both times (6 GB cell limit) — once with a 12 s reference + 20-word text, once with a 6 s reference + 13-word text, even while the model files are fully cached. Token generation also crawls (~1–12 s/token, slowing as memory pressure grows). **Do not retry Chatterbox here without a stronger machine / GPU.** Fall back to Method 1 (character voice) or Method 3, and say so plainly. The install itself is complete (chatterbox-tts 0.1.7 + deps in `.venv`, model cached in `~/.cache/huggingface`), so on a machine with 16 GB+ RAM it should work — just not here.

```text
~/workspace/custom-skills/voice_lab/.venv/bin/python -c "import chatterbox; print('ok')"
```

- **Reference clip:** 10–30 seconds, ONE speaker, clean — no music, no background noise, no other voices. A phone recording in a quiet room is fine. Saif sends the clip; save it as `voices/<name>/reference.wav` (16 kHz or higher, mono is fine).
- **Generate** (script in `scripts/clone.py`, reads the reference + text, writes the clone):

```text
~/workspace/custom-skills/voice_lab/.venv/bin/python scripts/clone.py \
  --reference voices/<name>/reference.wav --lang ar \
  --text "النص هنا" --out voices/<name>/sample.mp3
```

- Split long text at sentence boundaries — one short call per sentence, then join. One long call can repeat a clause at the tail.
- **Verify the imitation (every time):** (1) the file exists and is not 0 bytes; (2) duration is sensible (`ffprobe`); (3) transcribe it with the `transcribe_recordings` skill — the words must be right; (4) **Saif listens and rates it** — play the reference and the clone back to back and ask him: does it sound like the same person? If he says no, try a cleaner/longer reference first, then another engine. Never claim "75%" from a number — the rating is his ears.
- Every Chatterbox file carries the Resemble Perth neural watermark, so the audio is identifiably synthetic — tell Saif that once when he first uses a clone.
- **If Chatterbox cannot run here** (too slow, out of memory): say so plainly and fall back to Method 1 (character voice) or Method 3. Do not pretend a Method 1 voice is a clone.

## Method 3 — Voice design on ElevenLabs (credit-gated)

Design a brand-new voice from a description, no sample needed. See the `sound_lab` skill for the full commands (`design` for previews, `design-save` for the winner). **Only when credit is available** — check Step 0 first. A good description names age, gender, accent, energy, and pace ("young Egyptian male, enthusiastic, warm, fast-paced"), not just "a nice voice". Listen to all 3 previews, keep the best one, and save the description that produced it in the voice profile.

## Save every voice as a profile

Every voice made here gets a folder `voices/<name>/` with:

- `profile.json` — name, engine (`tts-tuned`, `chatterbox`, `elevenlabs-design`), base voice + speed + pitch (Method 1), or reference file + description (Methods 2–3), language, and what it is for (twin, monster, teacher…).
- `reference.wav` — the clip it was imitated from (Method 2 only).
- `sample.mp3` — the approved sample Saif heard.
- `notes.txt` — one line: what Saif said about it ("sounds like him", "too deep", "use for the twin").

The catalog `voices.json` at the skill root lists every profile with its recipe, so a later video reuses the exact same voice instead of inventing a new one each time. Never invent a voice twice — check the catalog first.

## Full narration with a made voice

1. Saif approves the sample first — never generate a full script in a voice he has not heard.
2. Generate the full script with the profile's exact recipe (same base voice, speed, pitch, or same reference clip).
3. Match loudness to −14 LUFS with the `audio_cleanup` skill before it goes into a video.
4. Transcribe a sample of the result when pronunciation matters.

## When this skill is NOT the right one

- **Picking** an existing voice from the catalog: use `voice_library`.
- **Sound effects**: use `sound_lab` (it also owns the ElevenLabs design/clone commands this skill calls).
- **FunLab audio Saif supplies**: that is still his route when he wants it — this skill is for when he asks Muse to make the voice instead.
- **Offline cloning on a stronger machine / GPU**: see `offline_arabic_tts` (XTTS-v2, F5-TTS) — this skill's Chatterbox runs here, on CPU, for short lines.

## Related skills

- [Voice Library](~/workspace/custom-skills/voice_library/SKILL.md) — the 38-voice catalog to pick base voices from.
- [Sound Lab](~/workspace/custom-skills/sound_lab/SKILL.md) — ElevenLabs voice design, cloning, SFX, speech-to-speech.
- [ElevenLabs Voice](~/workspace/custom-skills/elevenlabs/SKILL.md) — narration technique and TTS settings.
- [Piper TTS](~/workspace/custom-skills/piper-tts/SKILL.md) — free offline fallback voice (fusha, weaker Egyptian).
- [Audio Cleanup](~/workspace/custom-skills/audio-cleanup/SKILL.md) — loudness to −14 LUFS, noise removal.
- [Offline Arabic TTS](~/workspace/custom-skills/offline-arabic-tts/SKILL.md) — XTTS-v2 / Chatterbox / F5-TTS on a stronger machine.
- [Transcribe Recordings](~/workspace/custom-skills/transcribe-recordings/SKILL.md) — check a generated voice actually said the right words.
