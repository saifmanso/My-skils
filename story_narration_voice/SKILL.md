# Story Narration Voice

## Write the narration like the Gneef narrator

- Open with the impossible rule in the first 15 seconds, in the form `In this town ...` or `In this world ...`.

- State the rule plainly, then show 2 or 3 absurd everyday details of life under it, such as a postman on a pogo stick or a pizza left on the roof.

- Give the narrator a personal stake, such as a friend taken, a parent missing, or only a few steps left.

- Add a ticking clock or a visible counter, such as a countdown, a time of night, or a number that flips.

- Solve the story with a loophole in the rule itself, never with outside force, such as walking on hands when only footsteps are counted.

- End by flipping the whole world, not just the hero, and close with one quiet deadpan line after the climax.

- Write in first person with short direct sentences and present tense, and let the narrator speak to the viewer with a rhetorical question now and then.

- Count aloud when a counter matters, and pause right before the punchline so it lands.

- Quote other characters in the narrator's own voice instead of giving each one a separate voice.

- Keep one idea per sentence and cut any sentence the story can live without.

## Produce the voice

- Use the FunLab audio file the user supplies as the default, since he types the script in FunLab, picks an AI voice, and sends the file.

- Never ask the user to record his own voice, since he dislikes it.

- Generate the voice yourself only when he asks for it, and read the [ElevenLabs](~/workspace/custom-skills/elevenlabs/SKILL.md) skill first for the exact commands.

- Check the connector at `~/workspace/custom-connectors/custom.elevenlabs/CONNECTOR.md` before you generate anything, and stop and tell him plainly when the key is missing or his plan blocks the voice he wants.

- List the voices on the account before you pick one, and pick a young male storyteller voice, lively and clear, close to the reference narrator.

- Use model `eleven_multilingual_v2` for narration, keep stability near 0.5 and similarity boost near 0.75, and keep speed at 1.0 unless he asks for a faster read.

- Split a long script into short chunks at sentence boundaries and generate one file per chunk, because a failed chunk is cheap to redo.

- Generate a short test chunk first and check the pace and the pronunciation before you run the full script.

- Never clone the voice of a YouTube narrator or any other person, and pick a similar library voice instead.

## Check the voice before assembly

- Confirm each audio file exists and check its duration with `ffprobe`.

- Transcribe a sample with the `transcribe_recordings` skill when a name or a punchline must be pronounced exactly right.

- Match the loudness to minus 14 LUFS with the `audio_cleanup` skill after the voice is in.

- Tell the user plainly when a fallback voice sounds wrong, and never present Piper or Casper as equal to FunLab.

- Keep the same voice for the whole narration, and use one voice only, unless he asks for a dialogue.

## Fallbacks when ElevenLabs is unavailable

- Use the FunLab audio file he supplies, since it is the same ElevenLabs voice from his own account.

- Use the offline `piper_tts` skill as a free fallback when he has no key and no FunLab file, and tell him plainly that its voice is fusha and weaker than ElevenLabs.

- Use Casper only when he asks for a faster and more enthusiastic read, and warn him that it sounds somewhat American rather than Egyptian.

- Use the built-in TTS voice Helio only as a last resort for Arabic, since he dislikes the built-in voices.

## Available connectors

- [ElevenLabs](~/workspace/custom-connectors/custom.elevenlabs/CONNECTOR.md) for the API, voices and generation.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Use the [Roblox Story Videos](~/workspace/custom-skills/roblox_story_videos/SKILL.md) skill for the visual side of the same video, since this skill covers only the voice.

- Use the [Spoken Audio](/opt/muse/skills/spoken-audio/SKILL.md) skill when the user wants the narration as a voice note instead of a video voice.

- Offer sound effects at scene changes, such as a whoosh or a ding, mixed well under the voice, when the user wants the story to feel bigger.

- A worked example of narration lines mapped to clip timings lives at `~/workspace/atchoo-v3/gneef-style-pack.md`.
