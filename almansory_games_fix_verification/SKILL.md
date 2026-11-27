# Verify an Almansory Games Fix Live on Mobile Before Announcing It

## Reproduce the bug the way the user hits it

- Reproduce the reported bug in a live browser task on a phone sized viewport before you change any code.

- Play through the exact failing step on the live site at https://almansory-games.manso.workers.dev and record what you saw in that live test.

- Treat a desktop test as a partial check only and do not use it to rule out a mobile only bug.

## Audit the same bug across every game

- Search the server code for the same failure pattern in every game before you say you checked all games.

- Check filtered views as well as full state because a broadcast can crash when a helper reads a field that the filtered view hides.

- List the games you actually checked and the result for each one instead of giving a general claim that all games are clear.

## Verify the live deploy before you announce it

- Confirm the deployed version matches the fix you just made before you test the live site.

- Test the exact failing step again in a live browser task on a phone sized viewport after the deploy and record the result.

- Tell the user the fix works only after that live mobile test passes and say what you tested when you report it.

- Call `credentials.request_api_access` with the registered Cloudflare details only when a deploy is ready, follow the guidance it returns to present the capture link, then end the reply. Never ask the user to paste a token in chat and never store a token.

## Available connectors

- Use `muse.connector_search` to find other connectors and `muse.skill_search` to find related skills.

- If nothing here fits, look on the web for a maintained API or MCP server and set it up with [Custom Connectors and MCPs](/opt/muse/skills/custom-connector-setup/SKILL.md), or build a custom connector.

## Alternatives for better results

- Ask the user to try the exact failing step on their phone when a live browser task cannot reproduce the touch behaviour they reported.

- Keep the fix local and unannounced when the live mobile test fails and use the failure to find the next root cause.
