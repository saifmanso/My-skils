# WhyNeuron — assembly

How a finished episode is built on this machine. No video generation
exists for this account (403 in Egypt, lasting) — the video is
**AI-generated stills + motion in the edit**, assembled with ffmpeg.

## Inputs

- Narration MP3 (one calm English voice; FunLab audio supplied by
  Saif/Ahmed, or `voice_lab` when asked).
- One still image per beat (1080x1920 for Shorts, 1920x1080 for long),
  generated with Saif's image tools (Krea, Canva).
- Word timings for the captions (from the narration: forced alignment or
  the TTS word timings; without timings, split the script into beats and
  show one caption line per beat).

## Pipeline (ffmpeg, all local)

1. **Motion per still (Ken Burns):** slow zoom-in or pan across the beat's
   duration. Standard recipe (adjust zoom start/end per beat):

   ```bash
   ffmpeg -loop 1 -i beat1.png -vf \
     "scale=2160:3840,zoompan=z='min(zoom+0.0004,1.15)':d=150:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=1080x1920:fps=30" \
     -t 5 -c:v libx264 -pix_fmt yuv420p beat1.mp4
   ```

   `d` = frames at 30 fps (5 s → 150). Zoom in for the hook, pan across
   for the mechanism diagram, slow zoom-out for the closing line. Never
   a fast zoom — calm channel, calm moves.
2. **Captions:** burned in with `subtitles`/`drawtext` per word or per
   short phrase, bottom-center, bold white with dark outline, key
   term/number in cyan or orange. One caption line per beat minimum;
   word-by-word if timings exist.
3. **Concat** the beat clips in order, add the narration, mix a very low
   bed (optional, quiet, never over the voice).
4. **Voice cleanup + loudness:** clean the narration FIRST with the
   `audio_cleanup` recipe, then mux — do not loudnorm the mixed file
   and expect −14:

   ```bash
   ffmpeg -y -i narration.mp3 -af "highpass=f=80,afftdn=nf=-25,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -ac 1 voice-clean.wav
   ffmpeg -i voice-clean.wav -af loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json -f null -
   ```

   If the measurement is more than 2 LU away from −14, run the
   loudnorm pass a second time on the cleaned file. Accept within
   ±2 LU (the house tolerance); a quiet narration with pauses will
   not measure exactly −14 because the true-peak limiter caps the
   gain — that is normal, do not force it louder.
5. **Mux + output:** Shorts `1080x1920 @ 30 fps`, H.264, `final.mp4`.
   Long `1920x1080 @ 30 fps`. Measure the finished file before upload
   (integrated loudness + true peak).

## Verified (smoke test, 2026-11-27)

`examples/smoke-test/final-smoke-test.mp4` — 5 Pillow placeholder
stills → zoompan beat clips → concat → cleaned narration → mux:
**1080x1920, 28.4 s, −15.99 LUFS / −1.08 dBTP** (within the ±2 LU
tolerance). The recipe runs end-to-end on this machine. One lesson the
test caught: the placeholder stills had labels baked into them, and the
baked text collided with the drawtext captions — which is exactly why
the visual-identity rule bans baked-in text on stills. Real stills
come from Krea/Canva with NO text; all text is added in the edit.

## Verification before upload

- **Word count + timing:** count the script words; time the narration.
  Short = 90–100 words, ~30 s spoken. If the narration runs over 33 s,
  cut words — never speed the voice up past natural calm pace.
- **Formula check:** hook in the first 5 s → ONE mechanism named →
  ONE study WITH numbers → closing line that restates the opening.
  If any beat is missing, the episode is not done.
- **Source check:** every number in the script has a source link in the
  description draft. Open the links; a dead or mismatched link blocks
  the upload.
- **Visual check (by eye):** each still literally shows what its beat's
  narration says. Wrong picture = re-generate, never ship it.
- **Pre-upload gate:** run `video_retention_predictor` on the finished
  file if useful — but note its rubric is tuned for Manso story Shorts
  (gag, cliffhanger, end card), so read its score as a pacing/hook
  signal only, not a verdict on a science episode. The
  `science_retention_predictor` skill (if present) is the right gate for
  science content.

## Upload checklist

- Title = the question. Description = template with real source links.
- Episode number confirmed with Ahmed.
- **AI disclosure: YES** (visuals are AI-generated).
- Auto-captions OFF (only the burned-in captions show).
- Thumbnail = best frame / designed thumb per `visual-identity.md`.
- Comments ON.
