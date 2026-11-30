#!/usr/bin/env python3
"""Pre-upload retention predictor for finished vertical videos.

Analyzes a finished 1080x1920 MP4 *before* upload and predicts, second by
second, where viewers will keep watching and where they will drop off.

    python3 predict.py VIDEO.mp4 [--project DIR] [--out DIR] [--lang en]

Outputs in --out (default: <project>/retention/ or <video-stem>_retention/):
    retention_report.md    human-readable report (score, curve, weakest second, fixes)
    retention_report.json  machine-readable measurements + per-second curve
    curve.png              per-second keep/drop bar chart (green/red)
    contact_sheet.png      one frame every 5 s, bordered by its curve colour

What it measures (all local, deterministic, no network, no video generation):
    - ffprobe: duration, resolution, fps, audio presence
    - ffmpeg loudnorm: integrated loudness (target -14 LUFS) + true peak
    - ffmpeg silencedetect: dead-air gaps (noise -40 dB, min 0.5 s)
    - per-second RMS energy from the decoded audio track
    - 1 fps frames (270x480): brightness, colourfulness, frame-to-frame
      motion (MAD), caption-band brightness
    - word timings: from the Maven Toon project's words.json / plan.json
      when available, else faster-whisper (transcribe_chunks.py, whisper-small)
    - pacing: framing beats + scene changes from plan.json when available,
      else ffmpeg scene detection (weak on animation - reported as approximate)
    - locations: distinct sets from plan.json scenes, else brightness/colour
      regime clustering (approximate)

The score is a prediction built from Saif's own proven rules (hook in the
first 2 s, cuts every 2-3 s, fast enthusiastic narration, burned-in captions,
3-4 locations, one gag, cliffhanger + silent end card). It is NOT a guarantee
that a video will go viral - no tool can promise that. A video built to the
rules should score 85+; below 70 means fix the top issue before uploading.

Runs on system python3 (needs numpy + Pillow). The transcription fallback
shells out to the Maven Toon venv python + whisper-small model.
"""
import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys

import numpy as np

TARGET_LUFS = -14.0
FRAME_W, FRAME_H = 270, 480


def log(msg):
    print(msg, flush=True)


def run(cmd, timeout=600):
    """Run a command, return (returncode, stdout, stderr) as text."""
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                       text=True, encoding='utf-8', errors='replace', timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def ffmpeg_exe():
    """Same resolution order as maven_toon's engine.words.ffmpeg_exe()."""
    for env in ('MAVEN_TOON_FFMPEG', 'TOON2D_FFMPEG'):
        exe = os.environ.get(env)
        if exe and os.path.exists(exe):
            return exe
    found = shutil.which('ffmpeg')
    if found:
        return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except Exception:
        raise SystemExit('ffmpeg not found: install ffmpeg or set MAVEN_TOON_FFMPEG')


def probe(video, ff):
    """Duration / resolution / fps / audio presence. Prefers ffprobe, falls
    back to parsing `ffmpeg -i` like maven_toon's engine.qa._probe()."""
    fp = shutil.which('ffprobe')
    if fp:
        _, out, _ = run([fp, '-v', 'error', '-show_format', '-show_streams', '-of', 'json', video])
        try:
            data = json.loads(out)
        except Exception:
            data = {}
        v = next((s for s in data.get('streams', []) if s.get('codec_type') == 'video'), {})
        a = next((s for s in data.get('streams', []) if s.get('codec_type') == 'audio'), {})
        dur = float(data.get('format', {}).get('duration') or v.get('duration') or 0)
        fps = None
        if v.get('r_frame_rate'):
            try:
                n, d = v['r_frame_rate'].split('/')
                fps = float(n) / float(d)
            except Exception:
                pass
        return {'duration': dur, 'width': v.get('width'), 'height': v.get('height'),
                'fps': fps, 'has_audio': bool(a)}
    _, _, err = run([ff, '-hide_banner', '-i', video])
    m = re.search(r'(\d{3,4})x(\d{3,4})', err)
    fps = re.search(r'([\d.]+) fps', err)
    d = re.search(r'Duration: (\d+):(\d+):([\d.]+)', err)
    dur = int(d.group(1)) * 3600 + int(d.group(2)) * 60 + float(d.group(3)) if d else 0
    return {'duration': dur, 'width': int(m.group(1)) if m else None,
            'height': int(m.group(2)) if m else None,
            'fps': float(fps.group(1)) if fps else None,
            'has_audio': 'Audio:' in err}


def loudness(video, ff):
    """EBU R128 integrated loudness via ffmpeg loudnorm (same approach as
    maven_toon's engine.audio._loudnorm_measure). Returns (lufs, tp) or (None, None)."""
    _, _, err = run([ff, '-nostdin', '-hide_banner', '-i', video, '-af',
                     'loudnorm=I=%.1f:TP=-1.5:LRA=11:print_format=json' % TARGET_LUFS,
                     '-f', 'null', '-'])
    m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', err, re.S)
    if not m:
        return None, None
    try:
        j = json.loads(m.group(0))
        return float(j['input_i']), float(j['input_tp'])
    except Exception:
        return None, None


def silences(video, ff, noise_db=-40, min_dur=0.5):
    """Silence intervals [(start, end)] from ffmpeg silencedetect."""
    _, _, err = run([ff, '-nostdin', '-v', 'info', '-i', video, '-af',
                     'silencedetect=noise=%ddB:d=%.2f' % (noise_db, min_dur),
                     '-f', 'null', '-'])
    starts = re.findall(r'silence_start:\s*([\d.]+)', err)
    ends = re.findall(r'silence_end:\s*([\d.]+)\s*\|\s*silence_duration:\s*([\d.]+)', err)
    out = []
    for i, s in enumerate(starts):
        if i < len(ends):
            out.append((float(s), float(ends[i][0])))
    return out


def audio_probes(video, ff, duration, sr=16000):
    """One ffmpeg decode producing loudness + silence intervals + per-second
    RMS. Falls back to three separate passes if the combined graph fails."""
    n = int(math.ceil(duration))
    rms = np.full(n, -80.0)

    def _rms_from_pcm(raw):
        x = np.frombuffer(raw, dtype=np.float32)
        for s in range(n):
            seg = x[s * sr:(s + 1) * sr]
            if len(seg):
                v = float(np.sqrt(np.mean(seg.astype(np.float64) ** 2)))
                rms[s] = 20 * math.log10(v + 1e-12)
        return rms

    try:
        p = subprocess.run(
            [ff, '-nostdin', '-v', 'info', '-nostats', '-i', video, '-filter_complex',
             '[0:a]asplit=3[a1][a2][a3];'
             '[a1]loudnorm=I=%.1f:TP=-1.5:LRA=11:print_format=json[ln];'
             '[a2]silencedetect=noise=-40dB:d=0.5[sd]' % TARGET_LUFS,
             '-map', '[ln]', '-f', 'null', '-', '-map', '[sd]', '-f', 'null', '-',
             '-map', '[a3]', '-ac', '1', '-ar', str(sr), '-f', 'f32le', 'pipe:1'],
            stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600)
        err = p.stderr.decode('utf-8', errors='replace')
        lufs = tp = None
        m = re.search(r'\{[^{}]*"input_i"[^{}]*\}', err, re.S)
        if m:
            j = json.loads(m.group(0))
            lufs, tp = float(j['input_i']), float(j['input_tp'])
        starts = re.findall(r'silence_start:\s*([\d.]+)', err)
        ends = re.findall(r'silence_end:\s*([\d.]+)\s*\|\s*silence_duration:\s*([\d.]+)', err)
        sil = [(float(s), float(ends[i][0])) for i, s in enumerate(starts) if i < len(ends)]
        if lufs is None or not p.stdout:
            raise ValueError('combined audio probe produced no loudness/PCM')
        return lufs, tp, sil, _rms_from_pcm(p.stdout)
    except Exception as e:
        log('audio probe (combined) failed (%s) - falling back to separate passes' % e)
        lufs, tp = loudness(video, ff)
        sil = silences(video, ff)
        return lufs, tp, sil, per_second_rms(video, ff, duration, sr)


def per_second_rms(video, ff, duration, sr=16000):
    """Per-second RMS level (dBFS) of the mono audio track, decoded to float32."""
    p = subprocess.run([ff, '-nostdin', '-v', 'error', '-i', video, '-vn',
                        '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    x = np.frombuffer(p.stdout, dtype=np.float32)
    n = int(math.ceil(duration))
    rms = np.full(n, -80.0)
    for s in range(n):
        seg = x[s * sr:(s + 1) * sr]
        if len(seg):
            v = float(np.sqrt(np.mean(seg.astype(np.float64) ** 2)))
            rms[s] = 20 * math.log10(v + 1e-12)
    return rms


def scene_cuts(video, ff, threshold=0.35):
    """Hard-cut times via ffmpeg scene detection (metadata print). NOTE: on
    painted animation with constant camera moves this finds almost nothing -
    real cuts come from the plan's framing beats. Returned list is marked
    approximate and only used when no plan.json exists."""
    _, _, err = run([ff, '-nostdin', '-nostats', '-v', 'info', '-i', video, '-vf',
                     "scale=%d:%d,select='gt(scene,%.2f)',metadata=print:key=lavfi.scene_score"
                     % (FRAME_W, FRAME_H, threshold), '-f', 'null', '-'])
    cuts, pending_time = [], None
    for line in err.splitlines():
        m = re.search(r'pts_time:\s*([\d.]+)', line)
        if m:
            pending_time = float(m.group(1))
        if 'lavfi.scene_score' in line and pending_time is not None:
            if pending_time > 0.5:
                cuts.append(pending_time)
            pending_time = None
    return sorted(set(round(c, 2) for c in cuts))

# ---------------------------------------------------------------- frames

def extract_frames(video, ff, out_dir, duration):
    """1 fps frames at FRAME_W x FRAME_H. Returns list of (second, path)."""
    os.makedirs(out_dir, exist_ok=True)
    run([ff, '-nostdin', '-v', 'error', '-y', '-i', video, '-vf',
         'fps=1,scale=%d:%d' % (FRAME_W, FRAME_H), '-f', 'image2',
         os.path.join(out_dir, 'f_%04d.png')])
    n = int(math.ceil(duration))
    files = sorted(f for f in os.listdir(out_dir) if f.endswith('.png'))
    return [(i, os.path.join(out_dir, files[i])) for i in range(min(n, len(files)))]


def frame_features(frames):
    """Per-second visual features from the 1 fps frames.

    Returns dict with, per second: brightness (mean L 0-255), colourfulness
    (Hasler-Susstrunk), MAD vs previous second (mean abs pixel diff), and
    caption-band bright-pixel % (rows 62-78% of height - where Maven Toon
    burns captions; recorded for transparency, NOT used to score captions,
    because scene content dominates that band).
    """
    from PIL import Image
    n = len(frames)
    bright = np.zeros(n)
    colour = np.zeros(n)
    mad = np.zeros(n)
    capbright = np.zeros(n)
    prev = None
    for i, (_, path) in enumerate(frames):
        a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32)
        L = 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]
        bright[i] = float(L.mean())
        rg = a[..., 0] - a[..., 1]
        yb = 0.5 * (a[..., 0] + a[..., 1]) - a[..., 2]
        colour[i] = float(np.sqrt(rg.std() ** 2 + yb.std() ** 2) + 0.3 * abs(rg.mean() - yb.mean()))
        h = L.shape[0]
        band = L[int(h * 0.62):int(h * 0.78), :]
        capbright[i] = float((band > 200).mean() * 100)
        if prev is not None:
            mad[i] = float(np.abs(a - prev).mean())
        prev = a
    return {'brightness': bright, 'colour': colour, 'mad': mad, 'capbright': capbright}


# ---------------------------------------------------------------- words

def load_project_words(project):
    """Word timings from a Maven Toon project: words.json or plan.json words.
    Format: [{w, s, e, sent}]. Returns (words, source) or (None, None)."""
    if not project:
        return None, None
    for name in ('words.json', 'plan.json'):
        path = os.path.join(project, name)
        if not os.path.exists(path):
            continue
        try:
            data = json.load(open(path, encoding='utf-8'))
        except Exception:
            continue
        words = data if isinstance(data, list) else data.get('words')
        if words:
            return [{'w': w.get('w', ''), 's': float(w['s']), 'e': float(w['e'])}
                    for w in words if 's' in w and 'e' in w], name
    return None, None


def transcribe_fallback(video, out_dir, lang):
    """Transcribe with the local faster-whisper helper (whisper-small, CPU
    int8) and rebuild word timings from its chunk receipts. Returns a word
    list [{w, s, e}] or []."""
    venv_py = os.path.expanduser('~/workspace/custom-skills/maven_toon/.venv/bin/python')
    helper = '/opt/muse/assets/audio/transcribe_chunks.py'
    model = os.path.expanduser('~/workspace/models/whisper-small')
    tdir = os.path.join(out_dir, 'transcript')
    if not (os.path.exists(venv_py) and os.path.exists(helper) and os.path.exists(model)):
        log('transcribe: venv python, helper or whisper-small model missing - skipping transcription')
        return []
    if not os.path.exists(os.path.join(tdir, 'complete.json')):
        os.makedirs(tdir, exist_ok=True)
        log('transcribe: running faster-whisper (small, CPU) - a 90 s video takes ~1-3 min')
        rc, out, err = run([venv_py, helper, '--input', video, '--model', model,
                            '--output-dir', tdir, '--language', lang, '--chunk-seconds', '60'],
                           timeout=900)
        if rc != 0:
            log('transcribe: failed (%s)' % (err.strip().splitlines() or ['?'])[-1][:200])
            return []
    words = []
    for name in sorted(f for f in os.listdir(tdir) if f.startswith('chunk-') and f.endswith('.json')):
        try:
            chunk = json.load(open(os.path.join(tdir, name), encoding='utf-8'))
        except Exception:
            continue
        for seg in chunk.get('segments', []):
            toks = seg['text'].split()
            if not toks:
                continue
            span = max(0.01, seg['end'] - seg['start'])
            for k, tok in enumerate(toks):
                t0 = seg['start'] + span * k / len(toks)
                t1 = seg['start'] + span * (k + 1) / len(toks)
                words.append({'w': tok, 's': round(t0, 3), 'e': round(t1, 3)})
    # final chunk's pending words carry exact timings
    try:
        last = sorted(f for f in os.listdir(tdir) if f.startswith('chunk-') and f.endswith('.json'))[-1]
        chunk = json.load(open(os.path.join(tdir, last), encoding='utf-8'))
        for w in chunk.get('pending_words', []):
            words.append({'w': w['text'], 's': float(w['start']), 'e': float(w['end'])})
    except Exception:
        pass
    words.sort(key=lambda w: w['s'])
    return words


# ---------------------------------------------------------------- plan

def load_plan(project):
    """plan.json when present: scenes (t0/t1/set/beats), captions, story.
    Returns dict or None."""
    if not project:
        return None
    path = os.path.join(project, 'plan.json')
    if not os.path.exists(path):
        return None
    try:
        return json.load(open(path, encoding='utf-8'))
    except Exception:
        return None


def caption_coverage(captions, duration):
    """Fraction of the video covered by burned-in caption chunks (plan.json).
    Returns (covered_seconds, fraction)."""
    if not captions:
        return 0.0, 0.0
    covered = sum(max(0.0, min(c.get('e', 0), duration) - c.get('s', 0)) for c in captions)
    return covered, covered / max(1e-9, duration)

# ---------------------------------------------------------------- scoring

HOOK_RULE_WORDS = ('town', 'everyone', 'every ', 'always', 'never', 'gets a',
                   'birthday', 'power', 'superpower', '?')
TURN_MARKERS = ('then one morning', 'everything changed', 'and then', 'but then',
                'suddenly', 'until', 'that night', 'the next day', 'one day')

GREEN_AT = 55  # per-second curve: >= this means "keep watching"


def _overlap(a0, a1, b0, b1):
    return max(0.0, min(a1, b1) - max(a0, b0))


def analyze(video, project, out_dir, lang='en'):
    ff = ffmpeg_exe()
    info = probe(video, ff)
    dur = info['duration']
    if dur <= 0:
        raise SystemExit('could not read duration of %s' % video)
    n = int(math.ceil(dur))
    log('video: %.2f s, %sx%s @ %s fps, audio=%s' % (dur, info['width'], info['height'], info['fps'], info['has_audio']))

    # ---- audio measurements (one decode: loudness + silences + per-second RMS)
    lufs, tp = (None, None)
    sil = []
    rms = np.full(n, -80.0)
    if info['has_audio']:
        lufs, tp, sil, rms = audio_probes(video, ff, dur)
        log('loudness: %s LUFS, true peak %s dBTP' % (lufs, tp))
        log('silence intervals (>=0.5 s): %s' % ([(round(a, 2), round(b, 2)) for a, b in sil] or 'none'))
    else:
        log('no audio track')

    # ---- frames
    frames_dir = os.path.join(out_dir, 'frames')
    frames = extract_frames(video, ff, frames_dir, dur)
    feat = frame_features(frames)
    bright, colour, mad = feat['brightness'], feat['colour'], feat['mad']
    med_mad = float(np.median(mad[1:])) if n > 1 else 0.0
    p25_mad = float(np.percentile(mad[1:], 25)) if n > 1 else 0.0
    log('frames: %d, MAD median %.1f p25 %.1f, brightness mean %.0f, colour median %.0f'
        % (len(frames), med_mad, p25_mad, bright.mean(), np.median(colour)))

    # ---- words (project first, whisper fallback)
    words, word_src = load_project_words(project)
    if words:
        log('words: %d from %s' % (len(words), word_src))
    else:
        words = transcribe_fallback(video, out_dir, lang)
        word_src = 'whisper-small' if words else 'none'
        log('words: %d from %s' % (len(words), word_src))

    # ---- plan (beats, scenes, captions, story)
    plan = load_plan(project)
    captions = plan.get('captions', []) if plan else []
    beats = []
    scenes = []
    if plan:
        for s in plan.get('scenes', []):
            scenes.append({'t0': float(s['t0']), 't1': float(s['t1']), 'set': s.get('set', '?')})
            for b in s.get('beats', []):
                beats.append(float(b['t']))
        log('plan: %d scenes, %d beats, %d captions' % (len(scenes), len(beats), len(captions)))
    else:
        beats = scene_cuts(video, ff)
        log('no plan.json: %d hard cuts found (weak on animation - approximate)' % len(beats))

    # ---- per-second arrays
    speech = np.zeros(n, dtype=bool)
    words_in_sec = np.zeros(n, dtype=int)
    for w in words:
        s0 = max(0, int(math.floor(w['s'])))
        s1 = min(n - 1, int(math.floor(w['e'] - 1e-6)))
        for s in range(s0, s1 + 1):
            speech[s] = True
        words_in_sec[s0] += 1
    caption = np.zeros(n, dtype=bool)
    caption_exact = bool(captions)
    if captions:
        for c in captions:
            s0 = max(0, int(math.floor(c.get('s', 0))))
            s1 = min(n - 1, int(math.floor(c.get('e', 0) - 1e-6)))
            for s in range(s0, s1 + 1):
                caption[s] = True
    else:
        caption = speech.copy()  # approximate: assume captions follow speech
    beat = np.zeros(n, dtype=bool)
    for t in beats:
        if 0 <= int(math.floor(t)) < n:
            beat[int(math.floor(t))] = True
    silent = np.zeros(n, dtype=bool)
    for a, b in sil:
        for s in range(n):
            if _overlap(a, b, s, s + 1) >= 0.7:
                silent[s] = True
    # novelty events: scene boundaries (a new set/shot), NOT framing beats -
    # beats fire ~every second, so they carry no novelty information. Without
    # a plan, big brightness/colour jumps stand in for scene changes.
    events = sorted(set([s['t0'] for s in scenes if s['t0'] > 0.5]))
    if not plan:
        for s in range(1, n):
            if abs(bright[s] - bright[s - 1]) > 15 or abs(colour[s] - colour[s - 1]) > 10:
                events.append(float(s))
    events = sorted(set(events))

    def novelty_at(s):
        past = [e for e in events if e <= s]
        if not past:
            return 1.0 if s < 5 else 0.0
        d = s - past[-1]
        return 1.0 if d <= 5 else (0.5 if d <= 8 else 0.0)

    # ---- end card + cliffhanger
    last_word_end = max((w['e'] for w in words), default=0.0)
    tail_sil = [(a, b) for a, b in sil if b > dur - 2.0]
    card_start = None
    if tail_sil:
        a, b = tail_sil[0]
        card_start = max(last_word_end, a)
    card_len = (dur - card_start) if card_start is not None else 0.0
    last_frame = frames[-1][1] if frames else None
    card_flat = False
    if last_frame:
        # A plain end card is dominated by ONE luminance (white card + a line
        # of text): most pixels sit within +-10 of the modal value. A story
        # frame spreads across the whole range. std alone is too strict -
        # a line of dark text on white already gives std ~35.
        from PIL import Image
        a = np.asarray(Image.open(last_frame).convert('L')).astype(np.float32)
        hist, _ = np.histogram(a, bins=32, range=(0, 256))
        card_flat = bool(hist.max() / max(1, hist.sum()) > 0.6)
    # Cliffhanger = the FINAL line before the card, not any question in the
    # last 8 s ("And my spoon?" mid-story is not a cliffhanger). Use the last
    # 4 s of words: it must mention tomorrow or end with a question.
    tail_text = ' '.join(w['w'] for w in words if w['s'] >= max(0, (card_start or dur) - 4)).lower().strip()
    cliffhanger = ('tomorrow' in tail_text) or tail_text.endswith('?')
    log('end: last word %.2f s, card start %s, card %.2f s, flat=%s, cliffhanger=%s'
        % (last_word_end, ('%.2f' % card_start) if card_start is not None else 'none',
           card_len, card_flat, cliffhanger))

    # ---- hook
    first2_text = ' '.join(w['w'] for w in words if w['s'] < 2.0).lower()
    hook_rule = any(k in first2_text for k in HOOK_RULE_WORDS)
    hook_visual = bool(beat[:2].any()) or (n > 1 and mad[1] >= p25_mad)
    voice_start = words[0]['s'] if words else None

    # ---- pacing / narration aggregates
    wps = len(words) / max(1e-9, last_word_end - (words[0]['s'] if words else 0))
    gaps = []
    for a, b in zip(words[:-1], words[1:]):
        if b['s'] - a['e'] > 0.8:
            gaps.append((round(a['e'], 2), round(b['s'] - a['e'], 2)))
    beats_per_min = len(beats) / dur * 60 if dur else 0
    # static stretches: no beat AND low motion for >= 4 s in a row
    stretches = []
    run_start = None
    for s in range(n):
        static = (not beat[s]) and (s == 0 or mad[s] < p25_mad)
        if static and run_start is None:
            run_start = s
        if (not static or s == n - 1) and run_start is not None:
            end = s - 1 if not static else s
            if end - run_start + 1 >= 4:
                stretches.append((run_start, end))
            run_start = None
    sets = []
    sets_approx = False
    for s in scenes:
        if s['set'] not in sets:
            sets.append(s['set'])
    if not plan:
        # Approximate locations from visual regimes: consecutive seconds with
        # a similar brightness/colour bucket form one regime; regimes lasting
        # >= 5 s count as a location, and adjacent regimes with the same
        # bucket merge. Buckets are deliberately coarse (60 brightness / 40
        # colour) so a single room with wobbling light does not fake extra
        # locations - calibrated on spoons: 4 regimes vs 3 real sets
        # (night street splits out as its own visual regime).
        regs = []
        cur = None
        for s in range(n):
            r = (int(bright[s] // 60), int(colour[s] // 40))
            if cur and cur['r'] == r:
                cur['end'] = s
            else:
                cur = {'r': r, 'start': s, 'end': s}
                regs.append(cur)
        regs = [r for r in regs if r['end'] - r['start'] + 1 >= 5]
        merged = []
        for r in regs:
            if merged and merged[-1]['r'] == r['r']:
                merged[-1]['end'] = r['end']
            else:
                merged.append(dict(r))
        sets = ['%d-%ds' % (r['start'], r['end'] + 1) for r in merged]
        sets_approx = True
    second_half = ' '.join(w['w'] for w in words if w['s'] > dur / 2).lower()
    turn = any(m in second_half for m in TURN_MARKERS)
    spoken_seconds = int(speech.sum())
    caption_seconds = int((caption & speech).sum())

    # ---- per-second curve (story seconds only; end card excluded)
    card_from = int(math.floor(card_start)) if card_start is not None else n
    curve = []
    for s in range(n):
        if s >= card_from:
            curve.append(None)  # end card: silent on purpose
            continue
        sc = 15.0
        if speech[s]:
            sc += 30
        if caption[s]:
            sc += 12
        if beat[s]:
            sc += 12
        if s >= 1 and mad[s] >= med_mad:
            sc += 12
        sc += 8 * novelty_at(s)
        if -35 <= rms[s] <= -8:
            sc += 6
        if words_in_sec[s] >= 3:
            sc += 5
        if silent[s]:
            sc -= 25
        if not speech[s] and not caption[s]:
            sc -= 10
        curve.append(int(max(0, min(100, round(sc)))))
    story_curve = [c for c in curve if c is not None]
    weakest = min(range(len(curve)), key=lambda s: curve[s] if curve[s] is not None else 101)
    bottom5 = sorted([s for s in range(len(curve)) if curve[s] is not None],
                     key=lambda s: curve[s])[:5]

    # ---- rubric (0-100)
    sub = {}
    hook = 0
    if voice_start is not None and voice_start <= 0.2:
        hook += 8
    elif voice_start is not None and voice_start <= 0.5:
        hook += 4
    if hook_rule:
        hook += 7
    elif '?' in first2_text or any(ch.isdigit() for ch in first2_text):
        hook += 3
    if hook_visual:
        hook += 5
    if caption[:2].any():
        hook += 5
    sub['hook_2s'] = hook
    pacing = 0
    if plan:
        pacing += 10 if 40 <= beats_per_min <= 70 else (5 if 25 <= beats_per_min <= 90 else 0)
    else:
        pacing += 5  # cannot measure framing beats without plan.json
    pacing += max(0, 10 - 2 * len(stretches))
    sub['pacing'] = pacing
    narr = 0
    if words:
        narr += 6 if 2.8 <= wps <= 4.0 else (3 if 2.0 <= wps <= 4.5 else 0)
        narr += max(0, 5 - len(gaps))
    if lufs is not None:
        narr += 4 if abs(lufs - TARGET_LUFS) <= 1.0 and (tp is None or tp <= -1) else (
            2 if abs(lufs - TARGET_LUFS) <= 2.0 else 0)
    sub['narration'] = narr
    if caption_exact:
        sub['captions'] = round(10 * caption_seconds / max(1, spoken_seconds))
    else:
        sub['captions'] = 5  # not verifiable without plan.json - check the contact sheet
    story = 0
    story += 5 if len(sets) >= 3 else (3 if len(sets) == 2 else 0)
    story += 5 if turn else 0
    story += 3 if cliffhanger else 0
    story += 2 if card_len >= 1.0 and card_flat else (1 if card_len >= 0.3 else 0)
    sub['story'] = story
    vis = 0
    vis += 4 if 60 <= bright.mean() <= 180 else 2
    dark = int((bright < 40).sum())
    vis += 4 if dark == 0 else (2 if dark <= 2 else 0)
    vis += 4 if np.median(colour) >= 25 else 2
    vis += 3 if (info['width'], info['height']) == (1080, 1920) and info['fps'] and abs(info['fps'] - 30) < 0.5 else 0
    sub['visual'] = vis
    score = sum(sub.values())

    # ---- fixes (worst first)
    fixes = []
    if hook < 25:
        fixes.append(('high', 0, 'weak hook (%d/25): first words are "%s" - open with the weird rule in the first 2 s, '
                     'e.g. "In this town, ..." before any setup' % (hook, first2_text[:60] or '(no speech)')))
    for a, b in stretches:
        fixes.append(('high' if b - a >= 6 else 'medium', a,
                      'static stretch %d-%ds (%ds, no cut/beat, low motion) - add a reaction shot, a cut to '
                      'another character, or a push-in' % (a, b, b - a + 1)))
    for t, g in gaps:
        fixes.append(('high' if g >= 1.5 else 'medium', int(t),
                      'dead air %.1fs at %ds - trim it or bridge it with a reaction shot' % (g, int(t))))
    if words and not (2.8 <= wps <= 4.0):
        fixes.append(('medium', 0, 'narration pace %.2f words/s (want 2.8-4.0, fast and enthusiastic) - %s'
                      % (wps, 'speed the voice up' if wps < 2.8 else 'slow the voice down slightly')))
    if lufs is not None and abs(lufs - TARGET_LUFS) > 1.0:
        fixes.append(('medium', 0, 'loudness %.1f LUFS (target -14) - re-run loudnorm on the mix' % lufs))
    if caption_exact and spoken_seconds and caption_seconds / spoken_seconds < 0.9:
        missing = [s for s in range(n) if speech[s] and not caption[s]]
        fixes.append(('high', missing[0] if missing else 0,
                      'captions missing on %d spoken seconds (e.g. %s) - check the caption burn'
                      % (len(missing), ','.join(str(s) for s in missing[:6]))))
    if len(sets) < 3:
        fixes.append(('medium', 0, 'only %d location(s) (%s) - the rule is 3-4 different locations per video'
                      % (len(sets), ', '.join(sets) or 'unknown')))
    if not turn:
        fixes.append(('medium', int(dur // 2),
                      'no clear turn in the second half - add a "then everything changed" beat before the payoff'))
    if not cliffhanger:
        fixes.append(('medium', max(0, int(dur) - 6),
                      'no cliffhanger line at the end - close with "What will happen tomorrow in this town?"'))
    if card_len < 1.0:
        fixes.append(('low' if card_len >= 0.3 else 'medium', max(0, int(dur) - 2),
                      'end card only %.2fs of silence (want 1.5s silent "Help somebody today" card)' % card_len))
    if dark:
        fixes.append(('low', int(np.argmin(bright)),
                      'darkest second %ds (brightness %.0f) - check the lighting on that shot' % (int(np.argmin(bright)), bright.min())))
    fixes.sort(key=lambda f: ({'high': 0, 'medium': 1, 'low': 2}[f[0]], f[1]))

    return {
        'video': os.path.abspath(video), 'project': os.path.abspath(project) if project else None,
        'duration': dur, 'width': info['width'], 'height': info['height'], 'fps': info['fps'],
        'has_audio': info['has_audio'], 'lufs': lufs, 'true_peak': tp,
        'words': len(words), 'word_source': word_src, 'words_per_sec': round(wps, 2) if words else 0,
        'voice_start': voice_start, 'last_word_end': round(last_word_end, 2),
        'beats_per_min': round(beats_per_min, 1), 'beats': len(beats),
        'sets': sets, 'sets_approx': sets_approx, 'scenes': len(scenes),
        'silences': [(round(a, 2), round(b, 2)) for a, b in sil],
        'word_gaps': gaps, 'static_stretches': stretches,
        'caption_seconds': caption_seconds, 'spoken_seconds': spoken_seconds,
        'caption_exact': caption_exact,
        'card_len': round(card_len, 2), 'card_flat': card_flat, 'cliffhanger': cliffhanger,
        'turn': turn, 'hook_rule': hook_rule,
        'brightness_mean': round(float(bright.mean()), 1),
        'colour_median': round(float(np.median(colour)), 1),
        'mad_median': round(med_mad, 1), 'mad_p25': round(p25_mad, 1),
        'subscores': sub, 'score': score,
        'curve': curve, 'weakest_second': int(weakest),
        'weakest_score': curve[weakest],
        'bottom5': [(int(s), curve[s]) for s in bottom5],
        'fixes': [{'severity': a, 'second': int(b), 'text': c} for a, b, c in fixes],
        'frames_dir': frames_dir,
    }

# ---------------------------------------------------------------- outputs

def verdict(score):
    if score >= 85:
        return 'STRONG - upload it'
    if score >= 70:
        return 'GOOD - fix the top 1-2 items first'
    if score >= 50:
        return 'RISKY - fix before upload'
    return 'WEAK - rework the hook / pacing first'


def curve_ascii(curve):
    """One character per second: # green (keep), . red (drop), C end card."""
    return ''.join('C' if c is None else ('#' if c >= GREEN_AT else '.') for c in curve)


def write_report(res, out_dir):
    name = os.path.basename(res['video'])
    lines = []
    lines.append('# Retention prediction: %s' % name)
    lines.append('')
    lines.append('**Score: %d/100 - %s**' % (res['score'], verdict(res['score'])))
    lines.append('')
    lines.append('> A prediction, not a guarantee. No tool can promise a video will go viral - '
                 'this score measures how well the video follows the proven rules (hook in the '
                 'first 2 s, cuts every 2-3 s, fast narration, captions, 3-4 locations, one gag, '
                 'cliffhanger + silent end card).')
    lines.append('')
    lines.append('## Second-by-second curve')
    lines.append('')
    lines.append('`#` = keep watching (green), `.` = likely drop (red), `C` = end card (silent on purpose)')
    lines.append('')
    n = len(res['curve'])
    for start in range(0, n, 60):
        chunk = res['curve'][start:start + 60]
        lines.append('%3ds |%s|' % (start, curve_ascii(chunk)))
    lines.append('     ' + ''.join(str((s // 10) % 10) if s % 10 == 0 else ' ' for s in range(n)))
    lines.append('')
    lines.append('Weakest second: **%ds** (score %d/100). Bottom 5: %s'
                 % (res['weakest_second'], res['weakest_score'],
                    ', '.join('%ds (%d)' % (s, c) for s, c in res['bottom5'])))
    lines.append('')
    lines.append('## Checks')
    lines.append('')
    lines.append('| Check | Points | Note |')
    lines.append('|---|---|---|')
    lines.append('| Hook (first 2 s) | %d/25 | voice starts %s, rule in first words: %s |'
                 % (res['subscores']['hook_2s'],
                    ('%.2fs' % res['voice_start']) if res['voice_start'] is not None else 'no speech',
                    'yes' if res['hook_rule'] else 'no'))
    lines.append('| Pacing | %d/20 | %d beats (%.1f/min), %d static stretch(es) |'
                 % (res['subscores']['pacing'], res['beats'], res['beats_per_min'], len(res['static_stretches'])))
    lines.append('| Narration | %d/15 | %.2f words/s (%d words, %s), loudness %s LUFS, gaps >0.8s: %d |'
                 % (res['subscores']['narration'], res['words_per_sec'], res['words'], res['word_source'],
                    res['lufs'], len(res['word_gaps'])))
    lines.append('| Captions | %d/10 | %d/%d spoken seconds captioned (%s) |'
                 % (res['subscores']['captions'], res['caption_seconds'], res['spoken_seconds'],
                    'exact, from plan.json' if res['caption_exact'] else 'approximate - verify on the contact sheet'))
    lines.append('| Story | %d/15 | %d location(s): %s%s; turn in 2nd half: %s; cliffhanger: %s; end card %.2fs %s |'
                 % (res['subscores']['story'], len(res['sets']), ', '.join(res['sets']) or '?',
                    ' (approx. visual regimes)' if res.get('sets_approx') else '',
                    'yes' if res['turn'] else 'no', 'yes' if res['cliffhanger'] else 'no',
                    res['card_len'], '(flat card)' if res['card_flat'] else '(not a flat card)'))
    lines.append('| Visual | %d/15 | %sx%s @ %s fps, brightness mean %.0f, colour median %.0f |'
                 % (res['subscores']['visual'], res['width'], res['height'], res['fps'],
                    res['brightness_mean'], res['colour_median']))
    lines.append('')
    lines.append('## Fixes (worst first)')
    lines.append('')
    if res['fixes']:
        for i, f in enumerate(res['fixes'], 1):
            lines.append('%d. **[%s, %ds]** %s' % (i, f['severity'].upper(), f['second'], f['text']))
    else:
        lines.append('None - nothing found to fix.')
    lines.append('')
    lines.append('## Measurements')
    lines.append('')
    lines.append('- Duration %.2f s, %d words, %.2f words/s' % (res['duration'], res['words'], res['words_per_sec']))
    lines.append('- Loudness %s LUFS, true peak %s dBTP' % (res['lufs'], res['true_peak']))
    lines.append('- Silences: %s' % (res['silences'] or 'none'))
    lines.append('- Static stretches (>=4 s, no beat + low motion): %s' % (res['static_stretches'] or 'none'))
    lines.append('- Frame motion MAD: median %.1f, p25 %.1f (0-255 scale, 1 fps frames)' % (res['mad_median'], res['mad_p25']))
    lines.append('- Last word ends %.2f s; end card %.2f s' % (res['last_word_end'], res['card_len']))
    lines.append('')
    lines.append('## Visual check (do this by eye)')
    lines.append('')
    lines.append('Open `contact_sheet.png` (one frame every 5 s) next to the script and check '
                 'that the picture LITERALLY shows what the narration says at the hook (0-2 s), '
                 'the turn, and the punchline. The script cannot judge meaning - only you can.')
    path = os.path.join(out_dir, 'retention_report.md')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    return path


def draw_curve(res, out_dir):
    """Per-second bar chart: green >= 55, red below, grey = end card."""
    from PIL import Image, ImageDraw
    curve = res['curve']
    n = len(curve)
    W, H = max(600, n * 12), 220
    img = Image.new('RGB', (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    d.line([(0, H - 30 - 55 * 1.6), (W, H - 30 - 55 * 1.6)], fill=(200, 200, 200))
    for s, c in enumerate(curve):
        x0 = s * 12 + 2
        if c is None:
            d.rectangle([x0, 20, x0 + 8, H - 30], fill=(170, 170, 170))
            continue
        top = H - 30 - c * 1.6
        d.rectangle([x0, top, x0 + 8, H - 30], fill=(46, 160, 67) if c >= GREEN_AT else (220, 60, 60))
    for s in range(0, n, 10):
        d.text((s * 12 + 2, H - 22), str(s), fill=(0, 0, 0))
    d.text((8, 4), 'Retention %d/100 - green = keep, red = drop, grey = end card' % res['score'], fill=(0, 0, 0))
    path = os.path.join(out_dir, 'curve.png')
    img.save(path)
    return path


def draw_contact_sheet(res, out_dir, every=5):
    """Frames every `every` seconds in a grid, each bordered by its curve colour."""
    from PIL import Image, ImageDraw
    frames_dir = res['frames_dir']
    files = sorted(f for f in os.listdir(frames_dir) if f.endswith('.png'))
    picks = [(i, files[i]) for i in range(0, min(len(files), len(res['curve'])), every)]
    if not picks:
        return None
    tw, th = 135, 240
    cols = 6
    rows = (len(picks) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * tw, rows * (th + 18)), (255, 255, 255))
    d = ImageDraw.Draw(sheet)
    for k, (s, name) in enumerate(picks):
        im = Image.open(os.path.join(frames_dir, name)).resize((tw, th))
        x, y = (k % cols) * tw, (k // cols) * (th + 18)
        c = res['curve'][s] if s < len(res['curve']) else None
        col = (170, 170, 170) if c is None else ((46, 160, 67) if c >= GREEN_AT else (220, 60, 60))
        sheet.paste(im, (x, y))
        d.rectangle([x, y, x + tw - 1, y + th - 1], outline=col, width=4)
        d.text((x + 4, y + th + 2), '%ds %s' % (s, ('%d' % c) if c is not None else 'card'), fill=(0, 0, 0))
    path = os.path.join(out_dir, 'contact_sheet.png')
    sheet.save(path)
    return path


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('video', help='finished MP4 to analyze (e.g. manso-spoons/final.mp4)')
    ap.add_argument('--project', default=None, help='Maven Toon project dir (plan.json / words.json)')
    ap.add_argument('--out', default=None, help='output dir (default: <project>/retention/ or <video-stem>_retention/)')
    ap.add_argument('--lang', default='en', help='narration language for the transcription fallback (default en)')
    args = ap.parse_args(argv)
    video = os.path.abspath(args.video)
    project = os.path.abspath(args.project) if args.project else None
    if not project:
        # guess: the video's own directory often IS the project (final.mp4 lives there)
        cand = os.path.dirname(video)
        if os.path.exists(os.path.join(cand, 'plan.json')) or os.path.exists(os.path.join(cand, 'words.json')):
            project = cand
    out_dir = os.path.abspath(args.out) if args.out else os.path.join(
        project or os.path.splitext(video)[0] + '_retention', 'retention' if project else '')
    out_dir = out_dir.rstrip('/')
    os.makedirs(out_dir, exist_ok=True)
    res = analyze(video, project, out_dir, args.lang)
    md = write_report(res, out_dir)
    js = os.path.join(out_dir, 'retention_report.json')
    with open(js, 'w', encoding='utf-8') as f:
        json.dump({k: v for k, v in res.items() if k != 'frames_dir'}, f, ensure_ascii=False, indent=1)
    curve_png = draw_curve(res, out_dir)
    sheet = draw_contact_sheet(res, out_dir)
    print()
    print('SCORE: %d/100 - %s' % (res['score'], verdict(res['score'])))
    print('weakest second: %ds (score %d/100)' % (res['weakest_second'], res['weakest_score']))
    print('top fix: %s' % (res['fixes'][0]['text'] if res['fixes'] else 'none'))
    print('report: %s' % md)
    print('json:   %s' % js)
    print('curve:  %s' % curve_png)
    print('sheet:  %s' % sheet)
    return 0 if res['score'] >= 70 else 1


if __name__ == '__main__':
    sys.exit(main())
