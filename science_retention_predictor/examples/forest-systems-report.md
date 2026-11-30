# Science retention prediction: final.mp4

**Score: 74/100 - GOOD - fix the top 1-2 items first**

> A prediction, not a guarantee. No tool can promise a video will go viral - this score measures how well the lesson follows proven teaching rules (a fast hook, intro -> steps -> example -> recap, one idea at a time, learning pace with pauses after hard points, questions for the viewer, clear audio and captions).

## Curve

`#` = keep watching (green), `.` = likely drop (red), `C` = outro (silent tail, not scored)

  0s |##########################CC|
     0         1         2       

Weakest second: **22s** (score 67/100). Bottom 5: 22s (67), 14s (76), 17s (76), 9s (84), 21s (84)

## Checks

| Check | Points | Note |
|---|---|---|
| Hook (first 10 s) | 16/20 | voice starts 0.00s, question/fact in first 10 s: no |
| Structure | 13/20 | intro: yes, steps: yes, example: no, recap: reveal |
| Clarity | 8/15 | avg 5.8 words/sentence, 0 term(s) explained, key term "الاستوائية" x2 |
| Pacing | 12/15 | 2.19 words/s (58 words, words.json), 0 breathing pause(s), 0 dead-air gap(s), avg scene 4.5s, 0 static stretch(es) |
| Engagement | 5/10 | 1 question(s), direct address: no |
| Visual | 10/10 | 1080x1920 @ 30.0 fps, brightness mean 144, colour median 44 |
| Audio | 10/10 | loudness -14.01 LUFS, captions 27/27 spoken seconds (exact, from plan.json) |

## Fixes (worst first)

1. **[HIGH, 0s]** weak hook (16/20): first 10 s are "الغابات مش كلها زي بعض. فيه خمس أنواع في آسيا وأوروبا. الغاب" - open with a question, a phenomenon, or a surprising fact ("Did you know...?", "Why does...?") before any setup
2. **[MEDIUM, 0s]** no term is explained when first used - add one line per hard term ("X means ...")
3. **[MEDIUM, 13s]** no daily-life example - add one ("like when you...") so the idea sticks
4. **[LOW, 0s]** the lesson never talks to the viewer - use "you" ("when you see this, ...")
5. **[LOW, 19s]** ending is a "secret reveal" only - add a short summary after it that repeats the key points

## Measurements

- Duration 27.20 s, 58 words, 2.19 words/s
- Loudness -14.01 LUFS, true peak -2.04 dBTP
- Silences: [(26.38, 27.2)]
- Breathing pauses (0.8-2.0 s, good for learning): none
- Static stretches (>=8 s, no scene change + low motion): none
- Frame motion MAD: median 28.5, p25 21.1 (0-255 scale, 1 fps frames)
- Last word ends 26.52 s; outro 0.68 s
- Key term: "الاستوائية" (x2); avg sentence 5.8 words

## Accuracy check (do this by eye - the script CANNOT do it)

The score says nothing about whether the SCIENCE is right. Open `transcript.txt` and compare every fact, number, and name against the book / source:

- Key term to verify: "الاستوائية" (appears 2 times) - is every statement about it correct?
- Numbers, dates, and names in the lesson: check each one against the book.
- If anything is wrong, fix the script and re-render - a wrong fact scores 0 no matter how good the pacing is.

## Visual check (do this by eye)

Open `contact_sheet.png` next to the script and check that the picture LITERALLY shows what the narration explains at the hook (0-10 s), each step, the example, and the recap - especially any diagram, map, or animation. The script measures pixels and sound; it cannot judge meaning. If the picture and the words disagree at a key second, that second is a drop risk no matter what the score says.