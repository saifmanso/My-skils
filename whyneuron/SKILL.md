---
name: whyneuron
description: Make videos in the exact format of Ahmed's YouTube channel WhyNeuron (@WhyNeuron) — 30-second animated answers to everyday science questions about the human body and brain. Use when Saif or Ahmed wants a new WhyNeuron episode, a "why does my body do X" Short, or a science answer video in that channel's style. English only, faceless, one calm narrator, AI-generated images with motion, big on-screen text, sources cited in the description.
---

# WhyNeuron

Make videos for **WhyNeuron** — Saif's brother Ahmed's YouTube channel
(https://www.youtube.com/@WhyNeuron — note the spelling: **WhyNeuron**,
neuron with a `u`; Saif's spelling @whynewron 404s and is wrong).

- **Tagline:** "One why at a time. 30-second animated answers to everyday
  science questions — and why your body does what it does."
- **State (27 Nov 2026):** 5 subscribers, 3 videos, 1,222 total views,
  joined 25/11/2026 — brand new. Most-viewed video: "Why can't you tickle
  yourself?" (1,146 views). The visual style is still experimental (the
  tickle question was told twice: once photographic, once line-drawn), so
  the skill locks the *formula* and the *identity*, not one exact look.
- **Language:** English only — narration, on-screen text, titles,
  descriptions, hashtags. No Arabic anywhere.
- **Faceless:** no talking head, no presenter on camera. One calm
  explanatory English narrator over AI-generated images + big animated
  on-screen text + burned-in captions.

## The fixed formula (every episode, no exceptions)

One episode = **ONE "why?" question** about the human body/brain, told in
exactly five beats:

| # | Beat | What it is | Short (30 s) | Long (~3 min) |
|---|---|---|---|---|
| 1 | **Question** | The title is the question: "Why do we…?" / "Why can't you…?" | The title | The title |
| 2 | **Hook** | A direct question or a paradox, in the first seconds. Make the viewer test it on themselves. | 0–5 s | 0–10 s |
| 3 | **Mechanism** | ONE scientific mechanism in simple language — one molecule, one brain region, one muscle. Name it, say what it does. | 5–15 s | 10–60 s |
| 4 | **Study** | ONE study or experiment **WITH NUMBERS** — a year, a %, a count, a duration. This is the proof beat; without a real number, the episode is not done. | 15–25 s | 60–150 s (2–3 studies/mechanisms) |
| 5 | **Closing line** | One striking line that restates the opening in new words. It is the line people quote. No subscribe ask, ever. | 25–30 s | Last 10 s |

Real examples from the channel (study these, never copy them):

- **Tickle (Episode 1):** Hook "Try tickling yourself. Feels different
  when someone else does it, right?" → mechanism: the brain predicts your
  own touch, the cerebellum helps → study: brain scans show a weaker
  response to self-touch; a robot experiment — adding a small delay made
  self-touch ticklish again → closing: "Same touch. Different story."
- **Sleep (2:49):** Hook "Tonight, your body shuts you down." → mechanism:
  adenosine builds up all day, caffeine blocks its receptors → 90-minute
  sleep cycles → study: 2013 mouse-brain study, space between brain cells
  widens ~60% in sleep, spinal fluid washes out waste incl. beta-amyloid →
  memory consolidation (deep sleep replays the day, REM locks it in;
  cramming without sleep fails) → dreams: "Nobody knows yet" + theories →
  cost of sleep loss (attention collapse, microsleeps) → closing, returning
  to the opening: "Your brain isn't resting. It's working the night shift,
  so you can work the day one."

## Question selection

- **Good questions:** everyday body/brain puzzles anyone has felt —
  goosebumps, yawning, hiccups, sneezing in sunlight, why we cry, why
  fingers wrinkle in water, why we get "brain freeze", why we forget why
  we walked into a room, why we shiver, why our stomach growls.
- **One question per episode.** If a question needs two mechanisms, it is
  a long video, not a Short — or it is two episodes.
- **The question must have a real mechanism AND a real study.** If no
  study with numbers exists, pick another question. Never invent one.
- **NEVER reuse the channel's existing questions:** tickling yourself and
  sleep are DONE. The sample episode in `examples/` is goosebumps — after
  it is used, it joins the done list. A question bank with done/available
  lists lives in `references/question-bank.md`.

## Research + source rules (hard)

- Every fact comes from a **primary source**: PubMed / PMC papers first,
  BBC Future or a university explainer second. Search and read the paper
  (at least the abstract) before writing a word.
- **Every number in the script must be traceable to a source** — the year,
  the %, the count, the sample size. Write the source next to the number
  in the working notes, and link it in the video description.
- If the science genuinely does not know the answer, say so on screen:
  "Nobody knows yet" + the leading theories. Never fill a gap with a
  guess, and never present a theory as a fact.
- The description ALWAYS cites the sources (links) + the tagline + the
  hashtag set (see "Description template" below).
- Keep the mechanism to **one** named thing per Short (one molecule, one
  region, one muscle). If the paper names three, pick the one that carries
  the story and mention the others only in the long version.

## Script specs (Short)

- **70–80 words, 28–32 s spoken** at ~2.5 words/s. Calm explanatory
  pace — slower than a story Short, faster than a lecture. Count the words
  and time the narration before building (see `references/assembly.md`).
  Measured: the 74-word sample episode runs 32.6 s at speed 105 and
  28.4 s at speed 115 — if the real narration runs over 33 s, cut words
  (paradox beat first); never speed the voice past 115.
- **Narration:** one calm English narrator, single voice, no dialogue, no
  characters. Final voice: FunLab AI audio supplied by Saif/Ahmed, or
  `voice_lab` when asked — same voice rule as every other video project.
- **Words:** plain English, one hard term at a time, explained the moment
  it appears ("a tiny muscle — the arrector pili"). No jargon pile-ups.
- **Numbers on screen:** every number in the study beat appears as big
  on-screen text at the moment it is spoken (e.g. "1,198", "60%", "90 min").
- **No subscribe ask.** The closing line is the ending.

## Script specs (long, ~3 min)

Same question, same five beats, expanded: hook (10 s) → mechanism 1 +
everyday analogy → study 1 with numbers → mechanism 2 → study 2 → the
"nobody knows yet" beat if one exists → cost/stakes of getting it wrong →
closing line that restates the opening. 400–500 words, ~2:45–3:00 spoken.
The long version is a *deeper* telling of the same question, not a
different question.

## Visual identity

Full spec in `references/visual-identity.md`. In short:

- **Palette:** dark navy/black backgrounds, glowing cyan neurons and
  brains, orange/yellow accents, big bold white text with keyword coloring.
- **Images:** AI-generated cinematic stills (Saif's tools: Krea, Canva —
  see "Production limits" below), one image per beat, slow push-in / pan
  (Ken Burns) — the motion is in the edit, not in the image.
- **On-screen text:** big, bold, white, bottom-center, one idea at a time;
  the key term or number in cyan or orange. Burned-in captions follow the
  narration word by word.
- **Thumbnail:** dark navy, one glowing brain/neuron image, huge white
  question text ("WHY DO WE SLEEP?"), one orange accent word.

## Description template

```
<One-line summary of the answer>

<Episode line, e.g. Episode 4 of WhyNeuron — 30-second science answers.>

Sources:
- <Paper 1, Author Year, Journal — link>
- <Paper 2 — link>

One why at a time.

#science #neuroscience #sciencefacts #brainfacts #didyouknow #education #shorts #<question-hashtag>
```

- Title format: the question itself — "Why do we get goosebumps?"
  (+ " #Shorts" is NOT in the title; Shorts are detected automatically).
- Episode numbering: "Episode N of WhyNeuron". Tickle was Episode 1.
  Confirm the next number with Ahmed before publishing — the sleep video
  and the tickle retelling were never numbered on screen.
- **AI disclosure: set to YES at upload** ("altered or synthetic content")
  — the visuals are AI-generated, and YouTube already labels all three
  published videos "created with AI". This is the opposite of the Manso
  channel (hand-built cartoons → "No"); do not mix the two rules up.

## Production pipeline

1. Pick a question from `references/question-bank.md` (or a new one that
   passes the question rules) and confirm it is not on the done list.
2. Research: find the mechanism + the study with numbers; save links.
3. Write the script to the formula; count words; verify the beats
   (hook → mechanism → study → closing). Time the narration.
4. Image prompts per beat (`references/visual-identity.md`) → generate
   stills with Saif's image tools.
5. Assemble with ffmpeg per `references/assembly.md` (Ken Burns motion +
   narration + burned-in captions, 1080x1920 @ 30 fps for Shorts,
   1920x1080 for long, −14 LUFS).
6. Upload checklist: title = the question, description from the template
   with real source links, hashtags, episode number confirmed, **AI
   disclosure YES**, comments ON, best frame as thumbnail.

## Production limits (say these out loud, don't hide them)

- **Video generation is NOT available for this account in Egypt (403,
  lasting restriction — do not retry via any tool).** Videos are built from
  AI-generated *images* + motion in the edit (Ken Burns, text animation),
  assembled locally with ffmpeg. That is the whole visual method — there
  is no AI video clip step, and the skill never pretends otherwise.
- The skill cannot verify that an image matches the narration's meaning —
  check each still against its beat by eye before assembly.
- The channel is two days old with three videos; the visual style is
  still settling (photographic vs line-drawn). Keep the palette and the
  formula fixed, and let the image style evolve — but never change the
  formula to chase a style.
- A Short lives or dies on the hook + the one number. If the study has no
  memorable number, the episode is a long video or it is dropped.
