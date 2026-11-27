---
name: long_videos
description: Make a LONG video (1 minute to 20+ minutes) from short clips when the video generator stops at 5-10 seconds per clip. Use whenever the user says their video stops at 10 seconds, their clips cut off after 10 seconds, they want a long video, a full story video, a long cartoon like Manso, a long lesson video, or any video longer than a single clip can be. Splits the script into 5-10 second scenes, makes each scene separately, then stitches them together with ffmpeg plus narration and word-by-word captions. Always use this skill for long videos instead of trying to generate one long clip, because no generator makes a long clip.
---

# Long Videos

## The core idea

No video generator makes a long clip. Kling, Runway, Pika, and most other
generators cap one clip at about 5-10 seconds. A long video is never one
clip — it is many short scenes stitched together in order.

If a video stops at 10 seconds, the fix is not a better prompt. The fix is
splitting the video into scenes and assembling them. That is the whole skill.

## Pick the engine first

Pick one engine per video, based on the style. Do not mix engines inside
one video unless the user asks for it.

1. **Cartoon, like Manso** — render locally with
   [Maven Toon](~/workspace/custom-skills/maven_toon/SKILL.md). No clip cap
   at all: scenes are drawn frame by frame and joined. Best for cartoon
   stories, Shorts, and anything that needs the same characters in every
   scene.
2. **AI clips (realistic or 3D)** — generate one 5-10 second clip per scene
   with Kling, Runway, or Pika, from a still image plus a prompt, then
   assemble. Follow the clip rules in
   [Roblox Story Videos](~/workspace/custom-skills/roblox_story_videos/SKILL.md):
   one idea per clip, whole-body action, one visible change per clip.
3. **Lesson or talking video** — slides or whiteboard frames plus narration.
   Use [Whiteboard Videos](~/workspace/custom-skills/whiteboard_videos/SKILL.md)
   for lessons, or still images with slow zoom (Ken Burns) for a quick draft.

If the engine is missing on this machine, say so plainly and use one of the
others. Never pretend a single generated clip can be long.

## Workflow

### 1. Write the script and the narration

- Write the full script first, then the narration text. One narration line
  per scene, short direct sentences.
- Get the narration audio before planning the cuts: the user supplies it
  (FunLab / ElevenLabs audio), or make it with a TTS voice. Keep the voice
  the same for the whole video.
- Transcribe the narration with faster-whisper to get exact word timings.
  Those timings drive the cuts and the captions.

### 2. Split the script into scenes

- One scene = one idea = 5-10 seconds. Never plan a scene longer than
  10 seconds.
- Split a long beat into two scenes from the same place, with a different
  action or camera angle in each.
- Vary the shots across scenes: wide shot for the place, medium shot for
  the action, close-up on a face or a prop, high angle from above, low
  angle looking up. Change the shot every 7-9 seconds at most.
- Put one visible change inside each scene: a sign slamming down, a
  counter ticking, a character shrinking, a door opening. The picture must
  literally show what the narration says in that scene.
- Write the cut order as a plain numbered list and check that it follows
  the narration from start to finish. Label any timing estimated from word
  speed as approximate and snap it to the real voice during assembly.

**Example cut list (60-second story, 8 scenes):**

```
1.  0:00-0:07  street, wide — Manso walks into town, hook line
2.  0:07-0:15  street, medium — he waves, a spoon floats past
3.  0:15-0:23  kitchen, close-up — spoon taps the window
4.  0:23-0:31  kitchen, wide — spoons rise off the table
5.  0:31-0:39  school, medium — classmates stare at the spoons
6.  0:39-0:47  school, close-up — Manso asks the spoon a question
7.  0:47-0:54  street, wide — spoons carry him home
8.  0:54-1:00  street, close-up — punchline + cliffhanger line
```

### 3. Make each scene

- **Maven Toon:** one project per video, scenes in `storyboard.json`,
  `toon.py words|plan|stills|render|join|check`. Render, then join.
- **AI clips:** one prompt per scene, in English. Start with the shot size
  and camera move, then the whole-body action, then the change inside the
  frame, then the style line (e.g. `blocky Roblox-style 3D cartoon,
  vertical 9:16, comedic timing, no on-screen text`). The user runs the
  prompts in Kling, Runway, or Pika and sends the finished clips back.
  Regenerate only the single clip that came out wrong, with the same
  prompt, instead of redoing the whole set.
- **Stills / whiteboard:** one frame per idea, text appearing line by line,
  never letter by letter.

### 4. Assemble with ffmpeg

Join the scenes in cut order over the narration audio, add captions, add
music quietly underneath. `scripts/concat.sh` does the join step:

```sh
# clips/ holds scene_01.mp4 ... scene_08.mp4 in cut order
./scripts/concat.sh clips/ narration.mp3 joined.mp4
```

It concatenates the clips, lays the narration over them, and normalizes
the audio to -14 LUFS. Then burn the captions in:

```sh
# words.ass holds one word per event, timed from the transcript
ffmpeg -y -i joined.mp4 -vf "ass=words.ass" -c:a copy final.mp4
```

- Keep the output 1080x1920 vertical for Shorts, or 1920x1080 horizontal
  for long lessons. Do not mix orientations inside one video.
- Keep light music underneath at a low level, never over the voice.
- Hook in the first 2-3 seconds: the weirdest moment first, then explain.

### 5. Check before delivering

- Extract frames from the finished video and read them: captions readable,
  in sync, no blank frame, no face or word cut off at the edges.
- Verify the caption timing against the transcript.
- Check the duration matches the script and the audio is -14 LUFS.
- If a scene is wrong, fix only that scene and re-join. Never re-render
  the whole video for one bad scene.

## Limits — say these plainly

- One generated clip never exceeds ~10 seconds. Long means many clips.
- Video generation is blocked for this account in Egypt (403, lasting).
  Generate clips outside Muse (the user runs them in Kling / Runway /
  Pika), or render locally with Maven Toon.
- Local rendering takes time: roughly 6 seconds per frame at 720p for 3D,
  much faster for 2D cartoon frames. A 60-second video is hundreds of
  frames — tell the user the time honestly before starting.
- A talking-head or lesson video is faster to make than a cartoon: prefer
  whiteboard / slides when speed matters more than animation.

## When to use a different skill

- Short video (under 60 seconds, one idea): use the engine skill directly
  (Maven Toon, Maven Reels, whiteboard) instead of this one.
- Already have a reference channel to copy: use
  [Roblox Story Videos](~/workspace/custom-skills/roblox_story_videos/SKILL.md)
  for the study-the-channel part, then come back here to assemble.
- Only need the voice: use [Voice Lab](~/workspace/custom-skills/voice_lab/SKILL.md)
  for character voices.
