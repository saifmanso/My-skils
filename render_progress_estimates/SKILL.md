# Render Progress Estimates

## Measure the real rate before you estimate

- Time a short sample of the actual render on this machine before you give any finish time, and count the frames it completes in that sample.

- Work out the measured seconds per frame from that sample, then multiply by the frames that remain to get the remaining time.

- Never quote a nominal rate from a skill doc as this machine's rate, since the Maven 3D doc quotes 40 to 60 ms per frame on a GPU while the same renders ran at 6 to 14 seconds per frame here.

- Count total frames from the video length times the frame rate, and count done frames from the output folder or the renderer log, not from a guess.

- Measure again whenever the resolution, frame rate, worker count, or scene changes, since each change makes the old rate wrong.

## Report progress the same way every time

- Answer every progress question with the percent done, the time elapsed, and the time remaining, all three together.

- State the measured rate and the expected finish time beside the percent, so the user can see what the estimate rests on.

- Recompute from the frames done since your last check before you answer again, and never repeat an old percent when the render has moved on.

- Say plainly when the percent has not moved for several minutes, give the new measured rate, and say what you are doing about the stall.

## Keep the estimate honest when plans change

- Give a new measured estimate after any change to resolution, frame rate, or length, and name the change that moved it.

- Offer a smaller or slower frame rate version with its own measured estimate when the full version will finish too late, instead of stretching one estimate to fit the deadline.

- Never claim a render will finish at a set time unless the measured rate supports it, and say the estimate is rough when the sample was short.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Use the [Maven 3D](~/workspace/custom-skills/maven_3d/SKILL.md) skill for the 3D render itself and the [Maven Toon](~/workspace/custom-skills/maven_toon/SKILL.md) skill for the 2D cartoon render, since this skill covers only the estimate around them.

- Use the [Roblox Story Videos](~/workspace/custom-skills/roblox_story_videos/SKILL.md) skill when the clips come from an outside generator, since its packs have no local frame rate to measure.

- Render one still first and get the user's approval before a long render, since a wrong character costs more time than any estimate saves.
