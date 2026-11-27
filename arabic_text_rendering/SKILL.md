# Arabic Text Rendering

## Check for Raqm first

- Check whether Pillow can shape Arabic itself before you render anything.

- Run `from PIL import features` and `features.check('raqm')` in the Python you will use to render.

- Treat a True result as Raqm present and a False result as Raqm absent, and pick the matching method below.

## Render with Raqm when it is present

- Pass the raw Arabic string exactly as written to `draw.text` and `draw.textbbox`.

- Never reshape the string with `arabic_reshaper` and never reorder it with `python-bidi` when Raqm is present.

- Shaping the string yourself and then letting Raqm shape it again applies the same transform twice, and the text comes out backwards with the words swapped and the letters in reverse order.

- This exact bug shipped in a 20 second video on 2026-11-21 and the user caught it from a screenshot, so treat the check above as required and not optional.

- Use a font that holds Arabic glyphs, such as Noto Sans Arabic Bold at `/usr/share/fonts/truetype/noto/NotoSansArabic-Bold.ttf`, and confirm the file exists before you render.

## Render without Raqm when it is absent

- Reshape the string with `arabic_reshaper.reshape` and then reorder it with `bidi.algorithm.get_display`.

- Draw the result left to right with Pillow, since the reshaped string is already in visual order.

- Install both packages first when they are missing, for example in a virtual environment, and confirm the import works before you render.

## Lay out right to left rows

- Put the first item of any ordered row on the right and the last item on the left.

- Lay out chips, examples, steps and numbers by iterating the list in reverse when you place them left to right, so the first item lands rightmost.

- Keep each item paired with its own colour or style while you reverse the order.

- Avoid the bullet character U+2022 in Noto Sans Arabic because it renders as an empty box, and use a plain space or a dash instead.

## Place text so it is not clipped

- Draw centred text with `anchor="mm"` so Arabic ascenders and diacritics sit inside the space you planned.

- Measure with `draw.textbbox` using the same anchor you draw with, and build any pill or box around that exact ink box plus padding.

- Leave room above a large word for its tallest marks, and check that a small line above it does not overlap the word.

## Verify the render before you deliver it

- Read the rendered image with `muse.read` and read every word right to left before you send anything to the user.

- Run the pixel check in `scripts/render_arabic_slide.py` or the same logic by hand, and confirm the topmost ink of a title starting with Alef with Hamza sits on the right half of the image.

- Extract a frame from the finished video and read that frame too, since a correct slide can still be assembled into a wrong video.

- Fix the render and recheck it when any word reads backwards, and never tell the user it is fixed until the check passes.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Use Canva for designed slides when the user asks for a designed look, and read the finished design back before you deliver it.
