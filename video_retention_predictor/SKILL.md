---
name: video_retention_predictor
description: Predict, before uploading, whether a finished video will hold viewers - score it 0-100, show the second-by-second keep/drop curve, and name the exact weakest second + how to fix it. Use whenever the user asks if a video will go viral / will people keep watching / where viewers will drop off / to check a finished video before upload / for a retention prediction or a "will this spread" check on a finished MP4 - especially for the "In this town" Manso Shorts, and whenever the daily upload flow needs a pre-upload gate. Do NOT use for making or editing the video itself (that is maven_toon / maven_reels), only for analyzing a finished file.
---

# Video Retention Predictor

Analyzes a **finished** vertical video file *before* it is uploaded and predicts
where viewers will keep watching and where they will leave - so the weak moment
gets fixed before publishing instead of discovered in YouTube Studio afterwards.

Modeled on the free Claude Code tool from the Short Saif sent (analyzes a video
second by second, scores it 0-100, shows exactly which second viewers drop off
at). This version is built for **his** videos and runs locally on this machine.

## When to use it

- A Manso "In this town" video just finished rendering (`toon.py join` done)
  and is about to be uploaded - run the predictor first.
- Saif asks "will this video go viral?", "will people keep watching?", "where
  will they drop off?", "check this video before I upload it".
- After a video underperforms: run it on the published file to find the leak
  second, then compare with the Studio retention graph.

## How to run it

```bash
python3 ~/workspace/custom-skills/video_retention_predictor/scripts/predict.py \
  ~/workspace/maven-toon-projects/<project>/final.mp4 --project ~/workspace/maven-toon-projects/<project>
```

- `--project` is optional: if omitted, the script guesses it from the video's
  own folder (a folder with `plan.json` / `words.json` counts as a project).
- `--out DIR` overrides the output folder (default: `<project>/retention/`).
- `--lang ar` for Arabic narration (default `en`). Only matters when the script
  has to transcribe because no `words.json` exists.
- Exit code 0 means score >= 70 (safe to upload); exit code 1 means < 70
  (fix the top issue first).

It needs only system python3 + numpy + Pillow + ffmpeg. The transcription
fallback uses the Maven Toon venv python + the local whisper-small model
(`~/workspace/models/whisper-small`) via
`/opt/muse/assets/audio/transcribe_chunks.py` - no network, no video
generation, no cloud AI. A 90 s video with `words.json` present finishes in
~1-2 minutes; with transcription, ~2-4 minutes. It fits in this machine's
6 GB RAM (frames are analyzed one at a time at 270x480).

## What it outputs (in the output folder)

| File | What it is |
|---|---|
| `retention_report.md` | The report: score, verdict, curve, weakest second, fixes |
| `retention_report.json` | Same data, machine-readable (curve array, measurements) |
| `curve.png` | Per-second bar chart, green = keep, red = drop, grey = end card |
| `contact_sheet.png` | One frame every 5 s, bordered by its curve colour |
| `frames/` | The 1 fps frames used for the analysis |

## How to read the result

1. **Score 0-100** - how well the video follows Saif's proven rules. 85+
   strong (upload), 70-84 good (fix the top 1-2 items), 50-69 risky (fix
   before upload), under 50 weak (rework the hook/pacing first).
2. **Curve** - one value per second. Green (>= 55) means keep watching, red
   means likely drop. The end-card seconds are grey: silent on purpose.
3. **Weakest second** - the single lowest-scoring story second. That is the
   moment to fix first.
4. **Fixes** - concrete, ordered worst-first, each with the exact second and
   what to change (e.g. "static stretch 34-38 s, no cut/beat - add a reaction
   shot").
5. **The visual check (do this by eye)** - open `contact_sheet.png` next to
   the script and check that the picture LITERALLY shows what the narration
   says at the hook (0-2 s), the turn, and the punchline. The script measures
   pixels and sound; it cannot judge meaning. If the picture and the words
   disagree at a key second, that second is a drop risk no matter what the
   score says.

## The scoring rubric (summary)

Full rubric with thresholds and the reasoning behind each weight:
`references/rubric.md`.

| Check | Points | What it measures |
|---|---|---|
| Hook (first 2 s) | 25 | Voice starts at once, the weird rule is in the first words, something moves on screen, caption visible |
| Pacing | 20 | Framing beats 40-70/min (a cut/beat every 2-3 s), no static stretch >= 4 s |
| Narration | 15 | 2.8-4.0 words/s (fast, enthusiastic), no dead-air gap > 0.8 s, -14 LUFS +/- 1, true peak <= -1 dBTP |
| Captions | 10 | Burned-in captions on >= 90% of spoken seconds (exact from `plan.json`; approximate otherwise) |
| Story | 15 | 3-4 locations, a clear turn in the second half, cliffhanger line + 1.5 s silent "Help somebody today" end card |
| Visual | 15 | Brightness in range, no dark seconds, colourful, 1080x1920 @ 30 fps |

## The honesty rule

**The score is a prediction, not a guarantee.** No tool can promise a video
will go viral - the score only measures how well the video follows rules that
worked before. Say that to Saif every time a score is reported, and never
present a high score as "this will definitely spread". A 95 can still flop
and a 70 can still take off; retention is a probability, not a promise.

## How the daily Manso cron can use it (note only - do not change the cron)

After `toon.py join` finishes a video and before the upload step, the cron can
run:

```bash
python3 ~/workspace/custom-skills/video_retention_predictor/scripts/predict.py \
  ~/workspace/maven-toon-projects/<project>/final.mp4 --project ~/workspace/maven-toon-projects/<project>
```

- If the score is >= 70, upload as normal and attach the score to the daily log.
- If the score is < 70, hold that video, report the weakest second + top fix
  in the daily log, and publish the next ready video from the store instead.
  The held video goes back for a fix; it is never uploaded unreviewed.

## Limits (say these out loud, don't hide them)

- The score is calibrated on Maven Toon 2D cartoons (painted sets, constant
  camera moves). On other styles (talking-head, gameplay, whiteboard) the
  motion thresholds are less meaningful - treat the score as a rough guide.
- Scene-cut detection finds almost nothing on animation (there are no hard
  cuts, only camera moves). Pacing comes from `plan.json` framing beats when
  available; without a plan it is approximate.
- The caption check is exact only with `plan.json`. Without it, captions are
  assumed to follow speech and the report says so - verify on the contact
  sheet.
- "Picture shows what the narration says" is a human judgement (see the
  visual check above). The script flags the seconds; the agent checks them.
- The transcription fallback is whisper-small on CPU: good for English
  narration, weaker on heavy dialect or music-over-speech. If `words.json`
  exists it is always used instead.
- It analyzes the file you point it at. If the file is an old render, the
  score describes the old render - always run it on the final `final.mp4`.
