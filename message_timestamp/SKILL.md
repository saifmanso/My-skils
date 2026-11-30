---
name: message_timestamp
description: Append a small-font send-time stamp (hour and minute, Africa/Cairo) to the bottom of EVERY message you send to the user. Use this skill for every single reply, in every chat, even when no other skill applies and even for one-line answers — no message goes out without its timestamp line.
---

# Message Timestamp

Saif wants to see exactly when each of your messages was sent, in small font, right under the message.

## Rule

At the very end of **every** message you send to Saif — Main chat, side chats, any chat — add one last line, on its own, in small font, with the hour and minute the message was sent:

## Format (updated 2026-11-27 at Saif's request)

Saif wants the time as SMALL as possible — plain text was too big, and `<sub>` was still too big. So the timestamp uses **Unicode superscript digits**, which render tiny in every client without any HTML:

```
⁴:²⁰ ᵖᵐ
```

Digit map: `0→⁰ 1→¹ 2→² 3→³ 4→⁴ 5→⁵ 6→⁶ 7→⁷ 8→⁸ 9→⁹`, colon stays `:`. am/pm markers are superscript too: `am → ᵃᵐ`, `pm → ᵖᵐ` (ᵃ U+1D43, ᵐ U+1D50, ᵖ U+1D56).
So `2:02 PM` becomes `²:⁰² ᵖᵐ`, `9:05 AM` becomes `⁹:⁰⁵ ᵃᵐ`, `12:53 PM` becomes `¹²:⁵³ ᵖᵐ`, `12:30 AM` becomes `¹²:³⁰ ᵃᵐ`.

12-hour clock, Cairo time, hour and minute only, no seconds, no date, no emoji, no extra text, no HTML — just the superscript time on its own line, as the last line of the message.

## Time source

- Use the most recent time tag in your context (the `[Day YYYY-MM-DD HH:MM:SS TZ]` tag on the current turn or the latest handoff) — that is the time the message is being sent, in the user's timezone (Africa/Cairo).
- Format: **12-hour clock** `h:MM` + am/pm (set 2026-11-26 — Saif asked for 12-hour, not 24-hour). Convert from the 24-hour tag: 00:xx → 12:xx am, 01–11 → same hour am, 12:xx → 12:xx pm, 13–23 → hour−12 pm. Hour and minute only, no seconds, no date.
- If the reply took a long time to prepare (long build, delegated work), use the time of the turn that delivers the reply, not the time of the user's original message.

## Placement

- The timestamp is the **last line of the message text**.
- If the message has multiple bubbles (`<message_break/>`), the timestamp goes once, at the very end of the last bubble.
- If the message ends with a widget embed token (`[[hatch_widget:...]]`) or an attachment line, put the timestamp line **before** that token/attachment, so the token stays last and the widget still renders.
- Never put the timestamp inside a code block, inside widget HTML, or inside a file/document you create — only in chat messages.

## Rendering

- `<sub>...</sub>` is the small-font markup. If a client ever strips the tag and shows the time at normal size, that is still acceptable — the time must always be there; small is preferred, missing is not.
- Do not add any other text to the timestamp line (no "sent at", no date). Just the clock emoji and the time.
- Never skip it: not for short replies, not for error messages, not for replies that are only a link or a file. Every message, every time.

## Why this exists

Saif asked for it directly (2026-11-26): he wants the send time visible under every message, the way messaging apps show message times. He had earlier asked the Muse team for built-in message timestamps (2026-11-23) — this skill is the local workaround until the app shows them natively.
