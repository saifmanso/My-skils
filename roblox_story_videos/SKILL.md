# Roblox Story Videos

## Study the reference channel first

- Open the reference channel's videos page with `browser.browse` and pick its 5 most viewed story videos.

- For each video collect the title, duration, view count, and transcript, plus what the thumbnails show about character poses, camera framing, and setting.

- Write down the style rules you actually saw, such as how often shots change, how characters act with their bodies, how the camera varies, what changes inside the frame, and how captions look.

- Link each video by title and URL and never retell its story in detail.

- Note whether the channel posts Shorts or long videos, since the pacing rules come from the format you studied.

## Map the story to clips

- Get the narration audio and the scene images from the user before you plan anything.

- Transcribe the narration locally with faster-whisper to get exact timings.
  - Run `cd ~/workspace/video-aksam-alkalam && ./venv/bin/python /opt/muse/assets/audio/transcribe_chunks.py --input <audio> --model ~/workspace/models/whisper-small --output-dir <dir> --language en` and read `transcript.txt` in the output dir.

- Split the story into beats, one beat per idea, and assign each beat a scene image and a time range from the transcript.

- Keep every clip 5 to 10 seconds long and split a long beat into two clips from the same image with different prompts.

- Reuse a scene image twice only when the story returns to that place, and give each use a different action.

- Write the cut order as a plain list of clip numbers and check that it follows the narration from start to finish.

- Label any timing you estimated from word speed as approximate and snap it to the real voice during assembly.

## Write the image-to-video prompts

- Write every prompt in English so Kling, Runway, and Pika read it well.

- Start each prompt with the shot size and the camera move, then the whole-body action, then the change inside the frame.

- Make the characters act with their whole bodies, since blocky Roblox faces barely change, and use poses like running, tumbling, freezing, leaning away, or nodding slowly.

- Vary the camera across clips, using an extreme close-up on a face, a medium close-up on a prop, a wide shot for the place, a high angle from above, and a low angle looking up.

- Put one visible change inside each clip, such as a counter ticking down, a sign slamming down, or a character shrinking.

- End every prompt with the style line `blocky Roblox-style 3D cartoon, vertical 9:16, comedic timing, no on-screen text`.

- Save the prompts, the narration lines, and the cut order in one pack file under `~/workspace/<story>-v3/` so the user can copy each prompt as-is.

## Generate the clips outside Muse

- Never call video generation for this account, since it is blocked in Egypt and retrying will not change that.

- Hand the user the pack file and tell them to run each prompt with its scene image in Kling, Runway, or Pika.

- Tell the user to regenerate only the single clip that came out wrong, with the same prompt, instead of redoing the whole set.

- Ask the user to send the finished clips back for assembly.

## Assemble the final video

- Stitch the clips in cut order over the narration audio with ffmpeg and export vertical 9:16.

- Add big word-by-word captions in the middle-lower frame, changing with each spoken word and synced to the transcript.

- Keep light music underneath at a low level, the same way the reference channel does.

- Extract frames from the finished video and read them to check the captions, the sync, and that no frame is blank or cut off.

- Verify the caption timing against the transcript before you deliver, since the word caption step is untested on a full video.

## Gneef style, the default reference

- Use these rules when the user says Gneef or names no other channel, and replace them with the rules you measured from any other channel.

- Change the shot every 7 to 9 seconds and never stretch one framing.

- Let the characters move with their whole bodies and let the joke come from the rule of the world applied literally.

- Hold the deadpan beat after the punchline and let the last shot linger.

- Keep the narrator in first person with short direct sentences and a quiet joke after the climax.

- A worked example of the full method lives at `~/workspace/atchoo-v3/gneef-style-pack.md`.

## Available connectors

- [Canva](/opt/hatch/connectors/canva/CONNECTOR.md) for thumbnails and title cards when the user wants a designed look.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Offer a Ken Burns version from the still images with ffmpeg when the user wants a quick draft before the animated clips exist, and say plainly that it is moving pictures, not real animation.

- Offer the pack as a document when the user wants to run the prompts on their own phone.

- Use the [Whiteboard Videos](~/workspace/custom-skills/whiteboard_videos/SKILL.md) skill when the user wants a lesson video instead of a story video.
