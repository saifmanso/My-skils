---
name: science_retention_predictor
description: Predict, before uploading, whether a finished science/educational lesson video will hold viewers - score it 0-100, show the second-by-second keep/drop curve (per 30 s section for long videos), and name the exact weakest second + how to fix it. Use whenever the user asks if a lesson video will keep viewers / where viewers will drop off / to check a finished lesson before upload - for Maven Toon lesson videos (Yemen, Far East, forest systems, Islamic civilization), whiteboard lessons, and any educational video, 30 s to 20 min, any aspect ratio. Do NOT use for the "In this town" Manso story Shorts (that is video_retention_predictor) or for making/editing the video itself.
---

# Science Retention Predictor

Analyzes a **finished** lesson video *before* it is uploaded and predicts
where viewers will keep watching and where they will leave - so the weak
moment gets fixed before publishing instead of discovered in YouTube Studio
afterwards.

This is the science/learning sibling of `video_retention_predictor` (same
engine: ffmpeg + faster-whisper + numpy + Pillow, all local). The difference
is the rubric: a lesson is not a story. It is scored on teaching rules, not
story rules - a hook in the first 10 seconds, intro -> steps -> example ->
recap, one idea at a time, learning pace with pauses after hard points,
questions for the viewer, and clear audio and captions. No gag, no
cliffhanger, no "Help somebody" end card.

## When to use it

- A lesson video just finished rendering and is about to be uploaded - run
  the predictor first.
- Saif asks "will this lesson keep viewers?", "where will they drop off?",
  "check this lesson before I upload it".
- After a lesson underperforms: run it on the published file to find the
  leak second, then compare with the Studio retention graph.

## How to run it

```bash
python3 ~/workspace/custom-skills/science_retention_predictor/scripts/predict.py \
  ~/workspace/maven-toon-projects/<project>/final.mp4 --project ~/workspace/maven-toon-projects/<project> --lang ar
```

- `--project` is optional: if omitted, the script guesses it from the video's
  own folder (a folder with `plan.json` / `words.json` counts as a project).
- `--out DIR` overrides the output folder (default: `<project>/science_retention/`).
- `--lang ar` for Arabic narration (default `en`). Most of Saif's lessons are
  Arabic - pass `--lang ar` whenever there is no `words.json`. Only matters
  when the script has to transcribe because no `words.json` exists.
- Exit code 0 means score >= 70 (safe to upload); exit code 1 means < 70
  (fix the top issue first).

It needs only system python3 + numpy + Pillow + ffmpeg. The transcription
fallback uses the Maven Toon venv python + the local whisper-small model
(`~/workspace/models/whisper-small`) via
`/opt/muse/assets/audio/transcribe_chunks.py` - no network, no video
generation, no cloud AI. A 2-minute lesson with `words.json` present finishes
in ~1-2 minutes; a 10-minute lesson without a plan takes ~20 minutes end
to end (transcription runs ~1.3x realtime on CPU and dominates - measured
~17 min of whisper for a 10-min lesson + ~3-5 min of analysis). It fits in this machine's 6 GB RAM (frames are
analyzed one at a time at 270x480; a 20-minute video extracts 1200 frames,
~100-200 MB on disk in `frames/`).

## What it outputs (in the output folder)

| File | What it is |
|---|---|
| `retention_report.md` | The report: score, verdict, curve, weakest second, fixes, accuracy check |
| `retention_report.json` | Same data, machine-readable (curve array, measurements, sections) |
| `curve.png` | Keep/drop bar chart - per second, or per 30 s section if the video is over 4 min |
| `contact_sheet.png` | One frame every 5 s (every 30 s if over 3 min), bordered by its curve colour |
| `transcript.txt` | Full transcript - for the ACCURACY check (see below) |
| `frames/` | The 1 fps frames used for the analysis |

## How to read the result

1. **Score 0-100** - how well the lesson follows the teaching rules. 85+
   strong (upload), 70-84 good (fix the top 1-2 items), 50-69 risky (fix
   before upload), under 50 weak (rework the hook/structure first).
2. **Curve** - one value per second (short videos) or one average per 30 s
   section (long videos over 4 min, with a sections table in the report).
   Green (>= 55) means keep watching, red means likely drop. A silent tail
   after the last word is grey ("outro", not scored).
3. **Weakest second** - the single lowest-scoring lesson second. That is the
   moment to fix first.
4. **Fixes** - concrete, ordered worst-first, each with the exact second and
   what to change (e.g. "no recap at the end - close with a 10-second
   summary that repeats the key points").
5. **The accuracy check (do this by eye)** - open `transcript.txt` and
   compare every fact, number, and name against the book / source. **The
   script cannot verify scientific correctness.** A wrong fact scores 0 no
   matter how good the pacing is.
6. **The visual check (do this by eye)** - open `contact_sheet.png` next to
   the script and check that the picture LITERALLY shows what the narration
   explains at the hook (0-10 s), each step, the example, and the recap -
   especially any diagram, map, or animation. The script measures pixels and
   sound; it cannot judge meaning.

## The scoring rubric (summary)

Full rubric with thresholds and the reasoning behind each weight:
`references/rubric.md`.

| Check | Points | What it measures |
|---|---|---|
| Hook (first 10 s) | 20 | Voice starts at once, a question / phenomenon / surprising fact in the first 10 s, something moves, caption visible |
| Structure | 20 | Concept introduced -> explained step by step -> daily-life example -> recap/summary at the end |
| Clarity | 15 | Short sentences (one idea each), hard terms explained when first used, key term repeated |
| Pacing | 15 | Learning pace 2.0-3.0 words/s, breathing pauses (0.8-2.0 s) after hard points, a scene change every ~6-20 s, no static stretch >= 8 s |
| Engagement | 10 | Questions / "think" moments, and talking directly to the viewer ("you") |
| Visual | 10 | Any common aspect ratio, bright, no dark seconds, colourful |
| Audio | 10 | -14 LUFS +/- 1, captions on >= 90% of spoken seconds |

## How this differs from the story predictor

| | Story (`video_retention_predictor`) | Science (this skill) |
|---|---|---|
| Hook window | first 2 s | first 10 s |
| Narration pace | 2.8-4.0 words/s (fast, enthusiastic) | 2.2-3.0 words/s (slower, learning pace) |
| Pauses | every gap > 0.8 s is a fault | 0.8-2.0 s pauses are good ("breathing room"); only > 2.5 s is dead air |
| Static stretch | >= 4 s with no framing beat | >= 8 s with no scene change (framing beats fire ~every second, so they cannot signal a static shot) |
| Ending | cliffhanger line + silent end card | recap/summary (a "secret reveal" closing counts as partial credit only) |
| Format | 1080x1920 @ 30 fps only | any common aspect ratio |
| Curve | per second | per second under 4 min, per 30 s section over 4 min |
| Extra | - | accuracy check: transcript vs the book (human, not scored) |

## The honesty rule

**The score is a prediction, never a guarantee.** No tool can promise a video
will go viral - the score only measures how well the video follows rules
that worked before. Say that to Saif every time a score is reported, and
never present a high score as "this will definitely spread". A 95 can still
flop and a 70 can still take off; retention is a probability, not a promise.

## Limits (say these out loud, don't hide them)

- The score is calibrated on Saif's Maven Toon lessons (Arabic narration,
  painted sets). On other styles (talking-head, gameplay, whiteboard) the
  motion and scene thresholds are less meaningful - treat the score as a
  rough guide. (A 10-min whiteboard lesson is in `examples/` - it scored
  84/100, but its motion stats are degenerate: MAD median 0, avg scene 50.5 s.)
- Scene-cut detection finds almost nothing on animation. Pacing comes from
  `plan.json` scene boundaries when available; without a plan it is
  approximate (visual regimes stand in for scenes).
- The caption check is exact only with `plan.json`. Without it, captions are
  assumed to follow speech and the report says so - verify on the contact
  sheet.
- Structure markers (intro / steps / example / recap) are keyword matching
  on the transcript, in Arabic and English. They are approximate: a lesson
  can have a real example the script misses, or a "step" word that is not a
  real step. The report lists what was detected - check it against the
  transcript when a structure score looks wrong.
- "Picture shows what the narration explains" is a human judgement (see the
  visual check above). The script flags the seconds; the agent checks them.
- **Accuracy is never scored.** The script cannot tell a right fact from a
  wrong one. The accuracy check in the report is a human step - do not skip
  it, and never report a score as if it meant the lesson is correct.
- The transcription fallback is whisper-small on CPU: good for clear
  narration, weaker on heavy dialect or music-over-speech. If `words.json`
  exists it is always used instead.
- It analyzes the file you point it at. If the file is an old render, the
  score describes the old render - always run it on the final `final.mp4`.
