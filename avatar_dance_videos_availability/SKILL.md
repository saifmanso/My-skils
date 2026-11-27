# Check Avatar Dance Availability Before Promising

## Check availability before you promise

- Call `avatar.edit` to check eligibility and availability before you tell the user that dancing videos can be made for the current avatar.

- Do not promise moving videos, dancing videos, or new videos for the current avatar until the tool returns an accepted result.

- Treat availability as unknown for a new avatar shape until you check that shape, even when dancing videos worked for an earlier shape.

## Report a failed request once

- Report a failed `avatar.edit` call or an unavailable result once, using only the status or counts the tool returned.

- Do not present asking again in the same chat as a fix for the same avatar and the same request after a failure or an unavailable result.

- Retry the same request only when the avatar has changed or a later tool result shows new availability.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- When dancing videos are unavailable for the current avatar, offer the default dances the tool returns instead of promising a later retry.
