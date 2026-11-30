# Science retention prediction: final.mp4

**Score: 84/100 - GOOD - fix the top 1-2 items first**

> A prediction, not a guarantee. No tool can promise a video will go viral - this score measures how well the lesson follows proven teaching rules (a fast hook, intro -> steps -> example -> recap, one idea at a time, learning pace with pauses after hard points, questions for the viewer, clear audio and captions).

## Curve

`#` = keep watching (green), `.` = likely drop (red), `C` = outro (silent tail, not scored)

  0s |############################################################|
 60s |##########################CCC|
     0         1         2         3         4         5         6         7         8        

Weakest second: **67s** (score 63/100). Bottom 5: 67s (63), 28s (67), 60s (71), 41s (72), 63s (72)

## Checks

| Check | Points | Note |
|---|---|---|
| Hook (first 10 s) | 20/20 | voice starts 0.00s, question/fact in first 10 s: yes |
| Structure | 13/20 | intro: yes, steps: yes, example: no, recap: reveal |
| Clarity | 13/15 | avg 7.1 words/sentence, 1 term(s) explained, key term "spoon" x14 |
| Pacing | 10/15 | 3.35 words/s (290 words, words.json), 0 breathing pause(s), 0 dead-air gap(s), avg scene 8.9s, 0 static stretch(es) |
| Engagement | 8/10 | 3 question(s), direct address: yes (1) |
| Visual | 10/10 | 1080x1920 @ 30.0 fps, brightness mean 131, colour median 55 |
| Audio | 10/10 | loudness -14.03 LUFS, captions 87/87 spoken seconds (exact, from plan.json) |

## Fixes (worst first)

1. **[MEDIUM, 0s]** narration pace 3.35 words/s (want 2.2-3.0 for learning - slower than a story) - slow the voice down / add pauses after hard points
2. **[MEDIUM, 44s]** no daily-life example - add one ("like when you...") so the idea sticks
3. **[LOW, 80s]** ending is a "secret reveal" only - add a short summary after it that repeats the key points

## Measurements

- Duration 88.70 s, 290 words, 3.35 words/s
- Loudness -14.03 LUFS, true peak -1.73 dBTP
- Silences: [(86.84, 88.7)]
- Breathing pauses (0.8-2.0 s, good for learning): none
- Static stretches (>=8 s, no scene change + low motion): none
- Frame motion MAD: median 35.2, p25 23.3 (0-255 scale, 1 fps frames)
- Last word ends 86.66 s; outro 1.86 s
- Key term: "spoon" (x14); avg sentence 7.1 words

## Accuracy check (do this by eye - the script CANNOT do it)

The score says nothing about whether the SCIENCE is right. Open `transcript.txt` and compare every fact, number, and name against the book / source:

- Key term to verify: "spoon" (appears 14 times) - is every statement about it correct?
- Numbers, dates, and names in the lesson: check each one against the book.
- If anything is wrong, fix the script and re-render - a wrong fact scores 0 no matter how good the pacing is.

## Visual check (do this by eye)

Open `contact_sheet.png` next to the script and check that the picture LITERALLY shows what the narration explains at the hook (0-10 s), each step, the example, and the recap - especially any diagram, map, or animation. The script measures pixels and sound; it cannot judge meaning. If the picture and the words disagree at a key second, that second is a drop risk no matter what the score says.