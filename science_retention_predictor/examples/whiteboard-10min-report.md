# Science retention prediction: irab-al-fail-whiteboard-10min.mp4

**Score: 84/100 - GOOD - fix the top 1-2 items first**

> A prediction, not a guarantee. No tool can promise a video will go viral - this score measures how well the lesson follows proven teaching rules (a fast hook, intro -> steps -> example -> recap, one idea at a time, learning pace with pauses after hard points, questions for the viewer, clear audio and captions).

## Curve

Long video (606 s) - the curve below is per **30-second section**. `curve.png` shows the same sections as bars.

| Section | Avg | What happens here |
|---|---|---|
| 0-30s | 81/100 | hook |
| 30-60s | 80/100 | explain |
| 60-90s | 80/100 | explain |
| 90-120s | 80/100 | explain |
| 120-150s | 80/100 | explain |
| 150-180s | 80/100 | explain |
| 180-210s | 80/100 | explain |
| 210-240s | 80/100 | explain |
| 240-270s | 80/100 | explain |
| 270-300s | 80/100 | explain |
| 300-330s | 80/100 | explain |
| 330-360s | 80/100 | explain |
| 360-390s | 80/100 | explain |
| 390-420s | 80/100 | explain |
| 420-450s | 80/100 | explain |
| 450-480s | 80/100 | explain |
| 480-510s | 80/100 | explain |
| 510-540s | 80/100 | explain |
| 540-570s | 80/100 | recap |
| 570-600s | 80/100 | recap |
| 600-607s | 78/100 | recap |

Per-second detail is in `retention_report.json` (`curve` array).

Weakest second: **94s** (score 74/100). Bottom 5: 94s (74), 158s (74), 247s (74), 299s (74), 313s (74)

## Checks

| Check | Points | Note |
|---|---|---|
| Hook (first 10 s) | 20/20 | voice starts 0.00s, question/fact in first 10 s: yes |
| Structure | 20/20 | intro: yes, steps: yes, example: yes, recap: full |
| Clarity | 13/15 | avg n/a (no punctuation) words/sentence, 2 term(s) explained, key term "النون" x22 |
| Pacing | 9/15 | 1.72 words/s (1044 words, whisper-small), 11 breathing pause(s), 0 dead-air gap(s), avg scene 50.5s, 0 static stretch(es) |
| Engagement | 10/10 | 0 question(s), direct address: yes (2) |
| Visual | 9/10 | 1280x720 @ 30.0 fps, brightness mean 239, colour median 21 |
| Audio | 3/10 | loudness -23.6 LUFS, captions 607/607 spoken seconds (approximate - verify on the contact sheet) |

## Fixes (worst first)

1. **[MEDIUM, 0s]** narration pace 1.72 words/s (want 2.0-3.0 for learning - slower than a story) - speed the voice up slightly
2. **[MEDIUM, 0s]** loudness -23.6 LUFS (target -14) - re-run loudnorm on the mix

## Measurements

- Duration 606.31 s, 1044 words, 1.72 words/s
- Loudness -23.6 LUFS, true peak -0.91 dBTP
- Silences: [(13.76, 14.4), (15.29, 16.17), (23.83, 24.4), (25.62, 26.12), (28.31, 28.82), (56.45, 57.0), (65.84, 66.35), (68.89, 69.85), (71.55, 72.32), (73.28, 74.18), (75.65, 76.44), (82.0, 82.71), (85.58, 86.4), (87.55, 88.37), (89.93, 90.5), (91.86, 92.6), (94.11, 94.87), (95.74, 96.4), (96.96, 97.53), (104.93, 105.46), (158.36, 159.03), (172.64, 173.15), (223.66, 224.4), (226.75, 227.27), (231.54, 232.17), (233.86, 234.43), (236.55, 237.2), (240.55, 241.16), (242.53, 243.09), (244.95, 245.6), (247.38, 247.96), (275.8, 276.48), (279.79, 280.45), (285.87, 286.4), (296.31, 296.85), (299.5, 300.27), (306.49, 307.36), (313.28, 314.06), (318.49, 319.06), (322.43, 323.21), (325.49, 326.29), (327.76, 328.56), (332.78, 333.65), (336.02, 336.61), (337.62, 338.48), (340.94, 341.54), (342.72, 343.57), (347.3, 347.93), (355.89, 356.57), (363.08, 363.71), (369.19, 369.89), (373.87, 374.39), (377.42, 378.03), (398.95, 399.79), (401.5, 402.26), (402.87, 403.53), (404.64, 405.3), (408.78, 409.45), (411.41, 412.07), (412.85, 413.36), (415.13, 415.81), (417.48, 418.07), (419.89, 420.5), (422.43, 422.98), (428.64, 429.17), (435.37, 436.01), (442.72, 443.29), (449.94, 450.51), (459.05, 459.75), (461.36, 462.04), (463.17, 463.71), (465.29, 465.86), (467.11, 467.81), (468.75, 469.29), (470.85, 471.6), (473.84, 474.51), (476.57, 477.18), (478.94, 479.58), (480.85, 481.58), (483.65, 484.16), (486.28, 486.85), (487.8, 488.35), (489.55, 490.11), (491.23, 491.76), (492.99, 493.52), (494.63, 495.33), (496.42, 496.93), (497.71, 498.31), (499.69, 500.21), (502.15, 502.77), (505.0, 505.53), (507.79, 508.31), (510.62, 511.14), (514.54, 515.13), (517.96, 518.51), (519.49, 520.0), (521.5, 522.04), (525.28, 525.8), (528.87, 529.38), (532.83, 533.35), (536.89, 537.47), (547.93, 548.59), (550.8, 551.53), (552.76, 553.39), (555.61, 556.44), (559.88, 560.56), (568.17, 568.89), (577.13, 577.74), (580.54, 581.05), (582.26, 582.77), (589.03, 589.56), (590.34, 590.89), (598.0, 598.51), (601.82, 602.34), (603.15, 603.7)]
- Breathing pauses (0.8-2.0 s, good for learning): [(15.29, 0.88), (68.89, 0.96), (73.28, 0.91), (85.58, 0.82), (87.55, 0.81), (306.49, 0.86), (332.78, 0.87), (337.62, 0.86), (342.72, 0.84), (398.95, 0.84), (555.61, 0.83)]
- Static stretches (>=8 s, no scene change + low motion): none
- Frame motion MAD: median 0.0, p25 0.0 (0-255 scale, 1 fps frames)
- Last word ends 606.23 s; outro 0.00 s
- Key term: "النون" (x22); avg sentence 1044.0 words

## Accuracy check (do this by eye - the script CANNOT do it)

The score says nothing about whether the SCIENCE is right. Open `transcript.txt` and compare every fact, number, and name against the book / source:

- Key term to verify: "النون" (appears 22 times) - is every statement about it correct?
- Numbers, dates, and names in the lesson: check each one against the book.
- If anything is wrong, fix the script and re-render - a wrong fact scores 0 no matter how good the pacing is.

## Visual check (do this by eye)

Open `contact_sheet.png` next to the script and check that the picture LITERALLY shows what the narration explains at the hook (0-10 s), each step, the example, and the recap - especially any diagram, map, or animation. The script measures pixels and sound; it cannot judge meaning. If the picture and the words disagree at a key second, that second is a drop risk no matter what the score says.