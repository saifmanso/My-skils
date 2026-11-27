# Whiteboard Videos

## Write the script first

- Take the lesson from the official textbook before you write anything and check every name, date, and number against it.

- Write the script in simple Egyptian Arabic and keep the school terms exactly as they appear in the book.

- Write the narration script with full tashkeel (diacritics) on every word before you synthesize the voice, so the voice pronounces every name and term correctly — except with the girl voice Aria (avocado_v2:MAI_01): full tashkeel makes Aria get stuck repeating words, so for Aria use no tashkeel or only light tashkeel, and test a segment before recording the whole script.

- Split the script into short spoken chunks and give each chunk one idea only.

- Write one idea per frame and keep each frame to one title line plus two to four short lines at most.

- Use the [Fun Teaching for All Subjects](~/workspace/custom-skills/fun_teaching_all_subjects/SKILL.md) skill for daily examples, small steps, and a check question after each point.

- Use the [Atta Zaki Style](~/workspace/custom-skills/atta_zaki_style/SKILL.md) skill when the lesson should sound like Mr Atta Zaki Shehto, with a question before each fact and an exam question after it.

- End the script with a short summary of every point in order and a homework line.

## Design clean white frames

- Use a plain white background at 1280 by 720 for every frame.

- Write in dark ink and use black for the body text and one dark colour for the title and the key words.

- Use a large readable font and leave plenty of white space around the text.

- Put the title at the top and the lines below it in reading order, with the first line on the right for Arabic.

- Add one simple drawing, map, or picture only when it makes the idea clearer, and keep it small and next to the words it explains.

- Use the image_search skill to find a clear picture or diagram for an idea before you build the frame.

## Reveal the text line by line

- Reveal the text line by line as if a hand is writing it on the board.

- Build each slide step by step and never show the whole slide at once at the start.

- Start each slide with the title only and reveal each item one by one in time with the voice that explains it, the way Mr Atta builds a page item by item.

- Never reveal the text letter by letter, since that is slow and it makes a long video take far too long to build.

- Show each new line when the voice starts its matching sentence and hold the finished frame while the voice speaks.

- Keep the reveal simple with a fade or a wipe for each line and use no complex animation.

- Keep the frame on screen for the whole spoken chunk and change it only when the idea changes.

## Render Arabic correctly

- Read the [Arabic Text Rendering](~/workspace/custom-skills/arabic_text_rendering/SKILL.md) skill before you render any Arabic frame.

- Check first whether Pillow can shape Arabic itself with `features.check('raqm')` and pick the matching method.

- Pass the raw Arabic string exactly as written when Raqm is present and never reshape it with `arabic_reshaper` and never reorder it with `python-bidi` in that case.

- Reshape with `arabic_reshaper` and reorder with `python-bidi` only when Raqm is absent.

- Use a font that holds Arabic glyphs, such as Noto Sans Arabic Bold, and confirm the font file exists before you render.

- Read every rendered frame with `muse.read` and read every word right to left before you assemble the video.

- Extract a frame from the finished video and read that frame too, since a correct slide can still be assembled into a wrong video.

- Fix the render and recheck it when any word reads backwards, and never tell the user it is fixed until the check passes.

## Record an enthusiastic voice

- Use the spoken_audio skill for narration and the generate_podcast skill for a longer narrated lesson.

- Speak as an enthusiastic Egyptian teacher who is happy to explain and talks directly to the student.

- Keep the pace a little faster than normal narration and keep every word clear.

- Raise your tone for a question and make it firm for the answer, with a short pause after each question.

- Repeat the key words with the same energy every time and never let the repeat sound tired.

- Listen to the first minute before you deliver it and redo the voice if it sounds bored or robotic.

## Build the video step by step

- Split the script into chunks and render one frame for each chunk.

- Synthesize the narration in chunks and save the duration of each chunk.

- Assemble the video so each frame stays on screen for the exact duration of its spoken chunk.

- Use a simple clean edit with the frames in time with the voice and no extra visual clutter.

- Keep the finished video in MP4 at 1280 by 720 and save the script beside it.

## Check before you deliver

- Check that the voice is lively, clear, and easy to hear.

- Check that the Arabic on screen is not reversed.

- Check that every fact matches the textbook.

- Check that the text and the voice stay in sync and that no frame is blank or cut off.

- Check that the video ends with a summary and homework.

- Tell the user plainly what you could not verify when a point is still unconfirmed.

## Available connectors

- [Canva](/opt/hatch/connectors/canva/CONNECTOR.md) for designed slides and video visuals when the user asks for a designed look.

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Offer a short practice question after the lesson when the user wants to test himself.

- Offer the script as a document when the user wants to read the lesson or revise it.

- Use the documents skill to build a revision sheet or a presentation from the same script when the user asks for one.
