# Maven 3D — Linux setup notes (this VM, 2026-11-26)

Skill installed at `~/workspace/custom-skills/maven_3d/` from
`~/workspace/user/files/maven-3d-skill_0_kfgw.zip` (Maven 3D v1.0).
The upstream docs use Windows paths (`D:/reels/...`); the adaptations below
make it run on this Ubuntu 24.04 VM.

## What works (verified 2026-11-26)
- `new.py` project creation (blank + `--from dragons-en`).
- `voice.py` with `engine: "file"` (drop a recording at `vo/raw.wav`) and
  word-timing alignment: test project matched 37/38 words, 10.41 s, 3.76 w/s.
- `build.py shots` — 11 stills at 1080x1920, visually verified (blocky
  Roblox-style town, captions correct).
- Frame rendering via Playwright + Chromium (SwiftShader, CPU).
- `mix.py` (voice + local SFX cues, ducking) and loudnorm master
  (-13.6 LUFS / -1.8 dBTP on the test clip) and 60 fps x264 encode.
- Test output: `~/workspace/maven-3d-projects/test-dragons/test-2s.mp4`
  (1080x1920 @ 60 fps, h264 + AAC, 2.0 s, valid).

## Environment
- Python: use the maven_toon venv — it has numpy, pillow, faster-whisper,
  plus scipy 1.18.1, soundfile 0.14.0, edge-tts (installed 2026-11-26):
  `~/workspace/custom-skills/maven_toon/.venv/bin/python`
- Node v24.22.1, system ffmpeg 8.1.2 at /usr/bin/ffmpeg.
- Playwright: `npm install` done in the skill folder, but the pinned
  playwright **1.64.1 was bumped to 1.65.1** in package.json, because 1.64.1
  wants chromium-1248 and that download fails here; 1.65.1 matches the
  already-installed chromium-1255 (`~/.cache/ms-playwright/`).

## Env vars to set when running the scripts
```
export MAVEN_EDGE_PY=/home/hatch/workspace/custom-skills/maven_toon/.venv/bin/python
export MAVEN_WHISPER=/home/hatch/workspace/custom-skills/maven_3d/scripts/whisper-cli
export MAVEN_SFX_LIB=/path/to/sfx/library   # only if a shared SFX library is built
```

## Whisper shim
`scripts/whisper-cli` is a local stand-in for whisper.cpp's whisper-cli:
it transcribes with faster-whisper (small model, cached) and writes the
whisper.cpp JSON format voice.py expects. voice.py is pointed at it via
`MAVEN_WHISPER`. The real whisper.cpp binary + ggml-large-v3-turbo model
were NOT installed (1.5 GB model + build); the shim is sufficient for
clean narration audio.

## Known blockers / limits
1. **Edge TTS is blocked here.** `edge_tts` fails with
   `SSL: WRONG_VERSION_NUMBER` to speech.platform.bing.com:443 (aiohttp;
   plain curl reaches the host). So the skill's default Arabic voice
   (ar-SA-HamedNeural) and its Edge English fallback do NOT work on this VM.
   Use `engine: "file"` (Saif's FunLab audio) or the system TTS CLI instead.
2. **Kokoro is not installed.** It is the default English engine
   (`am_liam` @ 1.18). Not needed while `engine: "file"` is used.
3. **No shared SFX library.** The skill expects `MAVEN_SFX_LIB`
   (default `D:/reels/assets-shared/sfx`). The examples' cues.json
   references `LIB:` sounds that don't exist here. For a real project,
   either build a local SFX library and set the env var, or write cues
   using only project-local `sfx/*.mp3` files (Mixkit downloads are
   allowed by the skill; never synthesize effects).
4. **Render speed (SwiftShader, no GPU): ~13.6-15.2 s/frame at 1080x1920.**
   A 65 s film needs ~7,800 frames at fps 120 (~30 h), ~3,900 at fps 60
   (~15 h), ~15,600 at fps 240 (~60 h). Plan ATCHOO renders as very long
   background jobs, or run them on a machine with a real GPU.
   Frames run ~500 MB per 10 s at 240 fps (skill's own estimate); at fps 60
   it is roughly a quarter of that.

## Test project
`~/workspace/maven-3d-projects/test-dragons/` (from `--from dragons-en`,
config changed to `engine: "file"`, `fps: 60`, cues trimmed to local sfx
files only). Voice was a system-TTS Atlas render used as `vo/raw.wav`.
