# Science retention prediction: final.mp4

**Score: 91/100 - STRONG - upload it**

> A prediction, not a guarantee. No tool can promise a video will go viral - this score measures how well the lesson follows proven teaching rules (a fast hook, intro -> steps -> example -> recap, one idea at a time, learning pace with pauses after hard points, questions for the viewer, clear audio and captions).

## Curve

`#` = keep watching (green), `.` = likely drop (red), `C` = outro (silent tail, not scored)

  0s |############################################################|
 60s |############################################################|
120s |CC|
     0         1         2         3         4         5         6         7         8         9         0         1         2 

Weakest second: **74s** (score 68/100). Bottom 5: 74s (68), 92s (68), 106s (68), 102s (72), 114s (72)

## Checks

| Check | Points | Note |
|---|---|---|
| Hook (first 10 s) | 20/20 | voice starts 0.00s, question/fact in first 10 s: yes |
| Structure | 18/20 | intro: yes, steps: yes, example: yes, recap: reveal |
| Clarity | 15/15 | avg 6.8 words/sentence, 3 term(s) explained, key term "سبأ" x3 |
| Pacing | 10/15 | 1.97 words/s (238 words, words.json), 0 breathing pause(s), 0 dead-air gap(s), avg scene 9.3s, 0 static stretch(es) |
| Engagement | 8/10 | 1 question(s), direct address: yes (1) |
| Visual | 10/10 | 1080x1920 @ 30.0 fps, brightness mean 129, colour median 43 |
| Audio | 10/10 | loudness -14.01 LUFS, captions 121/121 spoken seconds (exact, from plan.json) |

## Fixes (worst first)

1. **[MEDIUM, 0s]** narration pace 1.97 words/s (want 2.0-3.0 for learning - slower than a story) - speed the voice up slightly
2. **[LOW, 113s]** ending is a "secret reveal" only - add a short summary after it that repeats the key points

## Measurements

- Duration 121.40 s, 238 words, 1.97 words/s
- Loudness -14.01 LUFS, true peak -1.73 dBTP
- Silences: [(120.82, 121.41)]
- Breathing pauses (0.8-2.0 s, good for learning): none
- Static stretches (>=8 s, no scene change + low motion): none
- Frame motion MAD: median 39.2, p25 25.2 (0-255 scale, 1 fps frames)
- Last word ends 120.72 s; outro 0.58 s
- Key term: "سبأ" (x3); avg sentence 6.8 words

## Accuracy check (do this by eye - the script CANNOT do it)

The score says nothing about whether the SCIENCE is right. Open `transcript.txt` and compare every fact, number, and name against the book / source:

- Key term to verify: "سبأ" (appears 3 times) - is every statement about it correct?
- Numbers, dates, and names in the lesson: check each one against the book.
- If anything is wrong, fix the script and re-render - a wrong fact scores 0 no matter how good the pacing is.

## Visual check (do this by eye)

Open `contact_sheet.png` next to the script and check that the picture LITERALLY shows what the narration explains at the hook (0-10 s), each step, the example, and the recap - especially any diagram, map, or animation. The script measures pixels and sound; it cannot judge meaning. If the picture and the words disagree at a key second, that second is a drop risk no matter what the score says.