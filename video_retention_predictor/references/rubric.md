# Scoring rubric — video_retention_predictor

The score is a checklist of Saif's own proven rules for the "In this town"
Shorts, not a magic virality formula. A video built to the rules should score
85+. Below 70 means fix the top issue before uploading. The score is a
prediction, never a guarantee.

## Weights

| Check | Points | Why it matters |
|---|---|---|
| Hook (first 2 s) | 25 | Shorts live or die in the first 2 seconds. A viewer decides to scroll before the story starts. |
| Pacing | 20 | A cut / framing beat every 2-3 s keeps the eye busy. Long static stretches are where people leave. |
| Narration | 15 | Fast, enthusiastic narration (2.8-4.0 words/s) at -14 LUFS carries the video; dead air kills it. |
| Captions | 10 | Most Shorts are watched muted. No captions on a spoken second = that second is lost. |
| Story | 15 | 3-4 locations, one clear turn, and a cliffhanger ending are what make a story rewatchable. |
| Visual | 15 | Bright, colourful, correct format. Dark or murky seconds read as a broken video. |

## Sub-scores in detail

### Hook (25)
- Voice starts <= 0.2 s: 8 (<= 0.5 s: 4, later: 0). No dead air before the first word.
- The weird rule is in the first 2 s of words: 7. Detected by rule markers
  (`town`, `everyone`, `always`, `never`, `gets a`, `birthday`, `power`,
  `superpower`, `?`). A question or a number alone gives 3.
- Something moves on screen in the first 2 s: 5 (a framing beat, or frame
  motion at/above the video's motion p25).
- A caption is visible in the first 2 s: 5.

### Pacing (20)
- Framing beats 40-70/min (from `plan.json`): 10. 25-40 or 70-90: 5. Outside: 0.
  Without `plan.json`: 5 flat, marked approximate (hard-cut detection finds
  almost nothing on animation).
- No static stretch: 10 minus 2 per stretch. A stretch is >= 4 s in a row with
  no beat AND frame motion below the video's motion p25.

### Narration (15)
- Pace 2.8-4.0 words/s: 6. 2.0-2.8 or 4.0-4.5: 3. Outside: 0.
- No word gap > 0.8 s mid-video: 5 minus 1 per gap (min 0).
- Loudness: 4 if |LUFS + 14| <= 1 and true peak <= -1 dBTP; 2 if within 2 LUFS;
  0 otherwise. Silent track: 0 with a note.

### Captions (10)
- Exact when `plan.json` captions exist: 10 x (captioned spoken seconds /
  spoken seconds).
- Without a plan: 5 flat, marked "not verifiable from the file alone" - the
  agent must check the contact sheet: captions should be visible in the lower
  band in every spoken second.

### Story (15)
- Locations: 5 for >= 3 distinct sets, 3 for 2, 0 for 1 (from `plan.json`
  scenes; without a plan this is 0 with a note).
- Turn in the second half: 5. Detected by markers (`then one morning`,
  `everything changed`, `and then`, `but then`, `suddenly`, `until`,
  `that night`, `the next day`, `one day`).
- Ending: cliffhanger line is the FINAL line before the end card (last 4 s
  of words): it must mention `tomorrow` or end with a question: 3. (Any
  question earlier in the story does not count - "And my spoon?" mid-story
  is not a cliffhanger.) Silent end card: 2 for >= 1.0 s of silence with a
  flat tail frame, 1 for 0.3-1.0 s, 0 otherwise. "Flat" means the tail frame
  is dominated by one luminance: the modal 1/32 histogram bin holds > 60%
  of pixels (a white card with a line of text passes; std alone is too
  strict - the text itself gives std ~35). (Spec: 1.5 s silent
  "Help somebody today" card.)

### Visual (15)
- Mean brightness 60-180: 4 (else 2).
- No second with mean brightness < 40: 4 (1-2 dark seconds: 2, more: 0).
- Median colourfulness >= 25: 4 (else 2).
- 1080x1920 at 30 fps: 3.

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
+ 5 fast second (>= 3 words starting in it)
-25 silent second (not the end card)
-10 dead second (no speech and no caption)
clamped to 0..100. End-card seconds are excluded (grey).
```

The weakest second is the lowest-scoring story second. The bottom 5 are listed
in the report.

## Calibration notes (measured on real videos, 2026-11-27)

Measured on `manso-spoons/final.mp4` (87.16 s, 290 words, 3.33 words/s):
- Frame motion (MAD between 1 fps frames at 270x480): median 35.2, p25 ~25,
  p90 56.5, max 112.7 on a 0-255 scale. Animation moves constantly (camera
  push-ins), so motion is measured **relative to the video's own median**,
  never against an absolute threshold - an absolute threshold like "MAD > 2"
  would mark every second as moving.
- Caption-band bright-pixel % is NOT used to detect captions: scene content
  (white shirts, bright sets) dominates the band (median 15.5%, range
  2.6-46.6%). Caption presence comes from `plan.json` instead.
- Hard-cut scene detection (`select='gt(scene,0.35)'`) found ~0 cuts on this
  animation. Do not use it as the pacing signal; use `plan.json` beats.
- Loudness measured -14.03 LUFS / -1.73 dBTP on the finished file (on target).
- Locations without `plan.json` are counted from coarse visual regimes
  (brightness bucket 60 / colour bucket 40, regimes >= 5 s, adjacent
  same-bucket regimes merged). Calibrated on spoons: 4 regimes vs 3 real sets
  (night street splits out as its own visual regime). Finer buckets (30/20,
  >= 3 s) over-segmented to 11 "locations" on the same video and were rejected.
- Only silence >= 0.5 s at -40 dB was the end-card tail (86.84 s onward).
- Word gaps: none > 0.5 s. Beats: 83 (57.1/min). Sets: street, kitchen,
  classroom (3). Captions: 100% coverage.

## What the script cannot judge (human checks)

- Whether the picture LITERALLY shows what the narration says (semantic
  match). Use `contact_sheet.png` + the transcript for the hook, the turn,
  and the punchline.
- Whether a joke lands, or whether a story idea is original. The score
  measures craft, not taste.
- Whether the thumbnail/title will get the click. This tool starts at second
  0 of the video, after the click.
