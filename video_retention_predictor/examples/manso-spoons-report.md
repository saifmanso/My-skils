# Retention prediction: final.mp4

**Score: 97/100 - STRONG - upload it**

> A prediction, not a guarantee. No tool can promise a video will go viral - this score measures how well the video follows the proven rules (hook in the first 2 s, cuts every 2-3 s, fast narration, captions, 3-4 locations, one gag, cliffhanger + silent end card).

## Second-by-second curve

`#` = keep watching (green), `.` = likely drop (red), `C` = end card (silent on purpose)

  0s |############################################################|
 60s |##########################CCC|
     0         1         2         3         4         5         6         7         8        

Weakest second: **28s** (score 67/100). Bottom 5: 28s (67), 41s (67), 67s (68), 37s (71), 39s (71)

## Checks

| Check | Points | Note |
|---|---|---|
| Hook (first 2 s) | 25/25 | voice starts 0.00s, rule in first words: yes |
| Pacing | 20/20 | 83 beats (56.1/min), 0 static stretch(es) |
| Narration | 15/15 | 3.35 words/s (290 words, words.json), loudness -14.03 LUFS, gaps >0.8s: 0 |
| Captions | 10/10 | 87/87 spoken seconds captioned (exact, from plan.json) |
| Story | 12/15 | 3 location(s): street, kitchen, classroom; turn in 2nd half: yes; cliffhanger: no; end card 1.86s (flat card) |
| Visual | 15/15 | 1080x1920 @ 30.0 fps, brightness mean 131, colour median 55 |

## Fixes (worst first)

1. **[MEDIUM, 82s]** no cliffhanger line at the end - close with "What will happen tomorrow in this town?"

## Measurements

- Duration 88.70 s, 290 words, 3.35 words/s
- Loudness -14.03 LUFS, true peak -1.73 dBTP
- Silences: [(86.84, 88.7)]
- Static stretches (>=4 s, no beat + low motion): none
- Frame motion MAD: median 35.2, p25 23.3 (0-255 scale, 1 fps frames)
- Last word ends 86.66 s; end card 1.86 s

## Visual check (do this by eye)

Open `contact_sheet.png` (one frame every 5 s) next to the script and check that the picture LITERALLY shows what the narration says at the hook (0-2 s), the turn, and the punchline. The script cannot judge meaning - only you can.