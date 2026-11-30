# Verify Video Audio Sync Before Delivery

## Regenerate timings after any audio change

- Regenerate the word timings from the new audio file after you speed up, trim, replace or re-record the narration.

- Never reuse timings made from the audio before the change, because a speed change moves every word and the old timings will point at the wrong seconds.

- Treat captions from the offline aligner as approximate, and check them by ear instead of trusting them as exact.

## Check sync by playing the finished file

- Play the finished file with sound from start to finish before you send it, and do not pass it on timing file numbers alone.

- Pick at least three anchor words, one near the start, one in the middle and one near the end, and watch each one as you hear it.

- Fail the file when you hear a word before its caption appears or before the picture shows what the word describes, even when the timing file says the offset is small.

- Name the exact second and the exact word for every sync fault you find, and fix that spot instead of guessing at the whole file.

## Send only the exact rebuilt file

- Read the rebuilt file name, duration, file size and modified time before you send it, and compare them with the rebuild log.

- Send the exact rebuilt path, and keep the rebuilt file under a distinct name so it cannot be confused with the old file.

- Never send the old final file after a rebuild, and never reuse a link or an upload made from the old file.

## Handle a sync complaint that comes back

- Treat a sync complaint after a rebuild as unresolved, and do not tell the user the sync is fixed until a new playback check passes.

- Ask the user for the exact second and the exact word where the audio leads or lags, then play that spot in the file you actually sent.

- Rebuild from the fault you found, then repeat the full playback check on the new file before you send it again.

- Never resend the same build after a sync complaint, and say plainly when you cannot play the file with sound in this session instead of claiming the sync is fixed.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Run the retention predictor on the same finished file as a separate retention check, because it scores holding power and does not replace a sync check.

- Ask the user to watch the rebuilt file and name the exact second where the audio leads or lags, when playback with sound is not possible in this session.

- Fix only the faulty scene and rejoin the video, then repeat the playback check on the whole joined file, because a local fix can move the sync of the scenes after it.
