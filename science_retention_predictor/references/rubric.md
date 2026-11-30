# Scoring rubric — science_retention_predictor

The score is a checklist of teaching rules for Saif's lessons, not a magic
virality formula. A lesson built to the rules should score 85+. Below 70
means fix the top issue before uploading. The score is a prediction, never
a guarantee. **Accuracy is never scored** - see the accuracy section at the
end.

## Weights

| Check | Points | Why it matters |
|---|---|---|
| Hook (first 10 s) | 20 | A lesson that starts with setup loses the viewer before the idea lands. A question, a phenomenon, or a surprising fact buys the first minute. |
| Structure | 20 | Intro -> steps -> example -> recap is the shape a viewer can follow and remember. A lesson without a recap is forgotten by tomorrow. |
| Clarity | 15 | One idea per sentence, terms explained when they first appear, and the key term repeated - that is what makes a lesson learnable instead of just watchable. |
| Pacing | 15 | Learning pace is slower than story pace, with pauses after hard points. A rushed lesson and a frozen lesson both lose people. |
| Engagement | 10 | A question or a "think" moment turns a viewer into a student. Talking to the viewer ("you") keeps them in the room. |
| Visual | 10 | Bright, colourful, readable - in any aspect ratio. Lessons are watched on phones and on classroom screens. |
| Audio | 10 | Clear narration at -14 LUFS and captions on nearly every spoken second. |

## Sub-scores in detail

### Hook (20) - first 10 seconds
- Voice starts <= 0.5 s: 6 (<= 1.0 s: 3, later: 0). Learning allows a
  slightly slower start than a story's 0.2 s, but dead air at the start is
  still dead air.
- Hook content in the first 10 s: 8 for a question (`?`/`؟`, "why", "how",
  "did you know", "تخيل", "ليه", "ازاي", "هل") or a superlative/surprising
  fact ("أغنى", "أكبر", "أول", "أغرب", "biggest", "first", "only", "never",
  "secret", "السر") or a number; 4 for a plain definition/intro marker
  ("means", "is a", "يعني", "هنتعلم", "النهاردة"); 0 otherwise.
- Something moves on screen in the first 10 s: 3 (a framing beat, or frame
  motion at/above the video's motion p25).
- A caption is visible in the first 10 s: 3.

### Structure (20) - intro -> steps -> example -> recap
- Intro (5): the first 15% of the words contains an intro/definition
  marker, a superlative, a count word, or a question - i.e. the concept is
  named and framed, not just mentioned.
- Steps (5): sequencing markers anywhere in the transcript ("first",
  "second", "then", "next", "أول", "ثاني", "بعد", "ثم", "تاني", "بعدين")
  or a count word ("five", "three", "خمس", "تلاتة") signalling an
  enumeration. A lesson that lists "five types" counts as steps.
- Example (5): an example marker ("مثال", "مثلاً", "for example", "تخيل",
  "imagine", "في حياتك") or "زي" (like) after 10 s. An early "زي بعض"
  ("not all alike") is NOT an example - the word only counts after 10 s.
- Recap (5): full summary markers in the last 15% of the words ("الخلاصة",
  "في النهاية", "افتكر", "نلخص", "in short", "remember", "to sum up") = 5.
  A "secret reveal" closing (a question in the last 10% followed by an
  answer sentence, e.g. "والسر؟ ...") = 3 - it is a takeaway, not a real
  summary. Nothing = 0.

### Clarity (15)
- Sentence length (5): average <= 20 words/sentence = 5, <= 28 = 3, else 0.
  Sentences are split on words ending with `.` `؟` `?` `!` `…`.
- Terms explained (5): >= 2 definition markers ("يعني", "means", "is
  called", "يسموه", "بيسموه", "اسمه", "معناها") = 5; 1 = 3; 0 = 0.
  Approximation: a lesson can explain a term by showing it rather than
  saying "means" - the agent should check this by eye when the score is 0.
- Key-term repetition (5): the most frequent content word (stopwords
  removed) appears >= 3 times = 5; 2 = 3; 1 = 0. Repetition is how a key
  term sticks.

### Pacing (15)
- Narration pace (6): 2.0-3.0 words/s = 6; 1.7-2.0 or 3.0-3.5 = 3; else 0.
  Arabic narration runs slower than English (words carry more), so the
  target is lower than the story skill's 2.8-4.0. Calibrated on Saif's own
  lessons: yemen-full runs 1.97 words/s (just under the band), forest-systems 2.19.
- Breathing pauses (3): >= 2 pauses of 0.8-2.0 s and no dead air = 3;
  1 pause = 2; 0 pauses and no dead air = 1; any dead-air gap = 0.
  A pause after a hard point is good for learning - the story skill treated
  every gap > 0.8 s as a fault; this one does not.
- Scene length (3): average scene 6-20 s = 3; 3-6 or 20-40 s = 2; else 0.
  Scenes come from `plan.json` (or visual regimes without a plan). Framing
  beats are NOT used here: they fire ~every second in Maven Toon plans, so
  beats/min is meaningless for lessons.
- Static stretches (3): 3 minus 1 per stretch, min 0. A stretch is >= 8 s
  with no scene change AND frame motion below the video's motion p25.

### Engagement (10)
- Questions / think moments (5): >= 1 question (`?`/`؟`) or think marker
  ("فكر", "تفتكر", "تخيل", "think", "guess", "can you", "جرب") = 5; else 0.
- Direct address (5): >= 2 direct-address words ("انت", "إنت", "انتوا",
  "you", "your", "عندك", "حياتك") = 5; 1 = 3; 0 = 0.

### Visual (10)
- Format (3): any common aspect ratio (1080x1920, 1920x1080, 1280x720,
  1080x1080, 720x1280) at 24-31 fps = 3; else 0. Lessons are not
  vertical-only.
- Mean brightness 60-180: 3 (else 1).
- No second with mean brightness < 40: 2 (1-2 dark seconds: 1, more: 0).
- Median colourfulness >= 25: 2 (else 1).

### Audio (10)
- Loudness (5): 5 if |LUFS + 14| <= 1 and true peak <= -1 dBTP; 3 if within
  2 LUFS; 0 otherwise. Silent track: 0 with a note.
- Captions (5): exact when `plan.json` captions exist: 5 for >= 90%
  coverage, 3 for >= 70%, 0 below. Without a plan: 3 flat, marked
  "not verifiable from the file alone" - the agent must check the contact
  sheet: captions should be visible in the lower band in every spoken second.

## Per-second curve (0-100 per second, green >= 55)

```
15 base
+30 speech in this second
+12 caption in this second
+12 framing beat / cut in this second
+12 frame motion at/above the video's median MAD
+ 8 novelty: a scene boundary within the last 5 s (4 if within 8 s).
  Scene boundaries only - framing beats fire ~every second and carry no
  novelty information.
+ 6 narration RMS in the normal band (-35..-8 dBFS)
+ 5 steady second (1-3 words starting in it - learning pace, not the story
  skill's >= 3 "fast" bonus)
+ 3 thinking pause (this second is part of a 0.8-2.0 s silence - breathing
  room after a hard point)
-25 dead-air second (part of a silence >= 2.0 s - not the outro)
-10 dead second (no speech and no caption)
clamped to 0..100. Outro seconds (silent tail after the last word) are excluded (grey).
```

The weakest second is the lowest-scoring lesson second. The bottom 5 are
listed in the report.

For videos over 4 minutes the curve is also aggregated into 30 s sections
(average score per section, labelled hook / explain / example / recap) - the
report shows a sections table and `curve.png` draws one bar per section.

## Calibration notes (measured on real videos, 2026-11-27)

Measured on `yemen-full/final.mp4` (121.4 s, 238 words, Arabic): **91/100 STRONG**, weakest second 74 s (68/100).
- Narration 1.97 words/s - deliberately slow, clear teaching pace, a hair under the 2.0 band (costs 3 of the 6 pace points - the top fix).
- 13 scenes, avg scene length ~9.3 s - inside the 6-20 s target.
- 121 framing beats (60/min) - confirms beats/min is useless for lessons;
  scene boundaries are the signal.
- Structure detected: intro yes ("أغنى" superlative in the first words),
  steps yes ("بعد سبأ جت حمير"), example yes ("زي بلقيس"), recap = reveal
  only ("والسر؟ ..." at the end, no real summary) - a real finding: Saif's
  lessons close with a takeaway line instead of a recap.
- Key term "سبأ" x3, avg sentence ~8 words - short, clear sentences.

Measured on `forest-systems/final.mp4` (27.2 s, 58 words, Arabic): **74/100 GOOD**, weakest second 22 s (67/100).
- A list lesson ("five types"): count word "خمس" counts as steps; "زي بعض"
  in the first 2 s correctly does NOT count as an example. A bare number in the
  first 10 s is worth partial hook credit (4/8) - without it the hook scored 12/20.
- Same closing pattern: "والسر؟ ..." reveal, no full recap. Two calibration fixes
  landed here: the reveal window is the last 15% (not 10% - the reveal starts at
  ~85% in a 27 s video) and the pace band is 2.0-3.0 (was 2.2-3.0). Before the
  fixes this video scored 64/100 RISKY.
- Real gaps the score catches: no example, no term explained, no real recap.

Measured on `manso-spoons/final.mp4` in science mode (88.7 s, 290 words,
English story): **84/100 GOOD** vs 97/100 STRONG in story mode - one verdict
band lower. The gap is the point: fast pace (3.35 words/s, costs 3 pace points),
no daily-life example, no real recap (reveal only), no breathing pauses. The
two rubrics measure different things: a great story is a decent lesson, not a
perfect one.

Measured on `irab-al-fail-whiteboard-10min.mp4` (606.31 s, 1044 words, Arabic
grammar whiteboard, NO plan - whisper fallback): **84/100 GOOD**, weakest
second 94 s (74/100). Proved the long-form path: per-30-s sections table
(21 sections, all ~80/100), contact sheet every 30 s.
- Hook 20/20, structure 20/20 (intro + steps + example + full recap all
  detected from the whisper transcript - the lesson opens "أهلاً يسيف... أول
  سؤال يعني إيه فعل" and closes with a recap).
- Audio 3/10: loudness -23.6 LUFS (quiet - the real fix, re-run loudnorm).
  Pace 1.72 words/s (just under the 2.0 band - top fix, speed up slightly).
- Whisper transcripts have NO punctuation, so sentence length is not
  measurable - the script now gives neutral 3/5 instead of 0 + a bogus
  "split long sentences" fix, and the report shows "n/a (no punctuation)".
- Breathing pauses come from acoustic silences too (11 found, 0.8-1.0 s),
  because whisper word timings are evenly spread and hide real pauses.
  Outro-tail silences are excluded (they are not mid-lesson pauses).
- Brightness band is 60-250 (was 60-180): a whiteboard at mean 239 is
  normal, not blown out. Motion is degenerate on whiteboard (MAD median 0.0,
  avg scene 50.5 s) - the score leans on structure/pace/audio instead.
- Two bugs found and fixed on this video: the 900 s whisper timeout (a 10-min
  lesson needs ~17 min of transcription - now 3600 s, and the transcriber
  resumes from cached chunks), and an IndexError when `fps=1` drops the final
  partial second (feature arrays are now padded to ceil(duration)). The
  weakest-second pick also excludes the final partial second (second 606 of
  606.31 s was flagged before the fix - noise, not a real drop).

## What the script cannot judge (human checks)

- **Scientific accuracy.** The script cannot tell a right fact from a wrong
  one. `transcript.txt` + the book is the check. Never report a score as if
  it meant the lesson is correct.
- Whether the picture LITERALLY shows what the narration explains (semantic
  match) - especially diagrams, maps, and animations. Use `contact_sheet.png`
  + the transcript for the hook, each step, the example, and the recap.
- Whether a term is really explained, or only named. Definition markers are
  a proxy - a lesson can explain by showing. Check by eye when the clarity
  score is 0.
- Whether an example is a real daily-life example or just the word "like".
  The "زي after 10 s" rule is a heuristic.
- Whether the thumbnail/title will get the click. This tool starts at second
  0 of the video, after the click.
