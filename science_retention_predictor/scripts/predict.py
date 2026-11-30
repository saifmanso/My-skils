#!/usr/bin/env python3
"""Pre-upload retention predictor for SCIENCE / EDUCATIONAL videos.

Analyzes a finished lesson video *before* upload and predicts, second by
second (per 30 s section for long videos), where viewers will keep watching
and where they will leave - so the weak moment gets fixed before publishing
instead of discovered in YouTube Studio afterwards.

    python3 predict.py VIDEO.mp4 [--project DIR] [--out DIR] [--lang ar]

Outputs in --out (default: <project>/science_retention/ or
<video-stem>_science_retention/):
    retention_report.md    human-readable report (score, curve, weakest second, fixes)
    retention_report.json  machine-readable measurements + per-second curve
    curve.png              keep/drop bar chart (per second, or per 30 s section if > 4 min)
    contact_sheet.png      one frame every 5 s (every 30 s if > 3 min), bordered by curve colour
    transcript.txt         full transcript - for the ACCURACY check (see below)
    frames/                the 1 fps frames used for the analysis

What it measures (all local, deterministic, no network, no video generation):
    - ffprobe: duration, resolution, fps, audio presence (ANY aspect ratio
      is accepted - lessons can be vertical, horizontal, or square)
    - ffmpeg loudnorm: integrated loudness (target -14 LUFS) + true peak
    - ffmpeg silencedetect: dead-air gaps; 0.8-2.0 s pauses are counted as
      "breathing room" (good for learning), only > 2.5 s is dead air
    - per-second RMS energy from the decoded audio track
    - 1 fps frames (270x480): brightness, colourfulness, frame-to-frame
      motion (MAD); scene changes (not framing beats) are the visual-change
      signal, because Maven Toon framing beats fire ~every second
    - word timings: from the Maven Toon project's words.json / plan.json
      when available, else faster-whisper (transcribe_chunks.py, whisper-small)
    - lesson structure from the transcript: concept intro -> step-by-step
      order -> daily-life example -> recap/summary at the end
    - clarity proxies: average sentence length, terms explained when first
      used, key-term repetition

The score is a prediction built from teaching rules for Saif's lessons
(hook in the first 10 s, one idea at a time, learning pace ~2.2-3.0 words/s,
pauses after hard points, questions for the viewer, a recap at the end). It
is NOT a guarantee that a video will go viral - no tool can promise that.
A lesson built to the rules should score 85+; below 70 means fix the top
issue before uploading.

ACCURACY: the script CANNOT verify scientific correctness. The report has an
explicit human accuracy check: compare transcript.txt against the book /
source before uploading. A wrong fact scores 0 no matter how good the pacing
is.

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
        # Timeout 3600 s: a 10-min lesson needs ~16 min of whisper-small on CPU
        # (~1.3x realtime); the story skill's 900 s only ever saw 90 s videos.
        # The helper resumes from cached chunk JSONs, so a re-run is cheap.
        rc, out, err = run([venv_py, helper, '--input', video, '--model', model,
                            '--output-dir', tdir, '--language', lang, '--chunk-seconds', '60'],
                           timeout=3600)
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

# --- science-lesson markers (Arabic + English). All matching is substring
# matching on the lowercased transcript, so attached prefixes ('وبعد', 'فمثلا')
# still match. Markers are approximate by design - the rubric says so.
HOOK_MARKERS = ('?', '؟', 'why', 'what', 'how', 'did you know', 'imagine',
                'look at', 'watch', 'تخيل', 'ليه', 'ازاي', 'إزاي', 'هل',
                'عارف', 'شوف', 'بص', 'سؤال', 'بيحصل', 'حصل')
SUPERLATIVE_MARKERS = ('أغنى', 'أكبر', 'أصغر', 'أول', 'أغرب', 'أطول', 'أقوى',
                       'أهم', 'أشهر', 'أخطر', 'أسرع', 'biggest', 'first',
                       'only', 'never', 'best', 'worst', 'secret', 'السر')
INTRO_MARKERS = ('means', 'is a', 'is the', 'called', 'we will learn',
                 'we learn', 'today', 'lesson', 'يعني', 'هنتعلم', 'هنعرف',
                 'النهاردة', 'الدرس')
STEP_MARKERS = ('first', 'second', 'third', 'then', 'next', 'after that',
                'finally', 'أول', 'ثاني', 'ثالث', 'بعد', 'ثم', 'تاني',
                'بعدين', 'أخيراً', 'أخيرا')
COUNT_WORDS = ('two', 'three', 'four', 'five', 'six', 'اتنين', 'تلاتة',
               'ثلاث', 'أربع', 'خمس', 'ستة', 'خمسة')
EXAMPLE_MARKERS = ('مثال', 'مثلاً', 'مثلا', 'for example', 'تخيل', 'imagine',
                   'على سبيل المثال', 'فمثلا', 'in real life', 'في حياتك')
RECAP_MARKERS = ('الخلاصة', 'في النهاية', 'افتكر', 'نلخص', 'اختصار',
                 'in short', 'remember', 'to sum up', 'finally',
                 'in conclusion', 'الملخص')
QUESTION_MARKERS = ('?', '؟', 'فكر', 'تفتكر', 'تخيل', 'think', 'guess',
                    'can you', 'جرب', 'إيه رأيك', 'what do you think')
DIRECT_ADDRESS = ('انت', 'إنت', 'انتوا', 'you', 'your', 'yours', 'عندك',
                  'حياتك', 'في حياتك')
DEFINITION_MARKERS = ('يعني', 'means', 'is called', 'يسموه', 'بيسموه',
                      'اسمه', 'معناها', 'هو ', 'is a', 'is the')
AR_STOPWORDS = set('في على من إلى و ال كان كانت مع دي ده اللي عند بعد قبل كل هو هي لما لو أن إن ما لا لم لن ثم أو أم عن بين تحت فوق عندها عندهم كده كدا بس ليه إزاي ازاي'.split())
EN_STOPWORDS = set('the a an and of to in is are was were it its this that with for on as by at from be been has have had will would can could should'.split())

def _key_term(words):
    """Most frequent content word (stopwords removed) - the lesson's key term."""
    from collections import Counter
    c = Counter()
    for w in words:
        t = w['w'].strip('.,؟?!…:;()"\'').lower()
        if len(t) < 3 or t in AR_STOPWORDS or t in EN_STOPWORDS:
            continue
        c[t] += 1
    if not c:
        return '', 0
    term, count = c.most_common(1)[0]
    return term, count

def _n_sentences(words):
    """Sentence count: a sentence ends on a word ending with . ؟ ? ! …"""
    n = sum(1 for w in words if w['w'] and w['w'][-1] in '.؟?!…')
    return max(1, n)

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
    # fps=1 can drop the final partial second, leaving the feature arrays
    # one short of ceil(duration) - pad them to n with the last value so
    # every per-second index is valid (the missing bit is < 1 s of video).
    for k in ('brightness', 'colour', 'mad', 'capbright'):
        if len(feat[k]) < n:
            feat[k] = np.pad(feat[k], (0, n - len(feat[k])), mode='edge')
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
    # Learning pace: 0.8-2.0 s pauses are "breathing room" after a hard
    # point (good); only >= 2.0 s of silence in a second is dead air.
    silent_dead = np.zeros(n, dtype=bool)
    silent_pause = np.zeros(n, dtype=bool)
    for a, b in sil:
        for s in range(n):
            if _overlap(a, b, s, s + 1) >= 0.7:
                if b - a >= 2.0:
                    silent_dead[s] = True
                elif b - a >= 0.8:
                    silent_pause[s] = True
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

    # ---- recap + outro (lessons end with a summary, not a cliffhanger card)
    last_word_end = max((w['e'] for w in words), default=0.0)
    tail_sil = [(a, b) for a, b in sil if b > dur - 2.0]
    outro_start = None
    if tail_sil:
        a, b = tail_sil[0]
        outro_start = max(last_word_end, a)
    outro_len = (dur - outro_start) if outro_start is not None else 0.0
    # Recap = summary markers in the last 15% of the words, or a "secret
    # reveal" (a question in the last 10% followed by an answer sentence -
    # worth partial credit only: it is a takeaway, not a real summary).
    tail_words = ' '.join(w['w'] for w in words if w['s'] >= dur * 0.85).lower()
    recap_full = any(m in tail_words for m in RECAP_MARKERS)
    recap_reveal = ('?' in tail_words or '؟' in tail_words) and len(tail_words.split()) >= 4
    recap = 'full' if recap_full else ('reveal' if recap_reveal else 'none')
    log('end: last word %.2f s, outro start %s, outro %.2f s, recap=%s'
        % (last_word_end, ('%.2f' % outro_start) if outro_start is not None else 'none',
           outro_len, recap))

    # ---- hook (first 10 s: a question, a phenomenon, or a surprising fact -
    # learning content tolerates a longer hook than a story's 2 s, but it
    # still needs one fast)
    first10_text = ' '.join(w['w'] for w in words if w['s'] < 10.0).lower()
    hook_q = any(k in first10_text for k in HOOK_MARKERS)
    hook_super = any(k in first10_text for k in SUPERLATIVE_MARKERS)
    hook_rule = hook_q or hook_super
    hook_motion = float(np.max(mad[1:10])) if n > 1 else 0.0
    hook_visual = bool(beat[:10].any()) or hook_motion >= p25_mad
    voice_start = words[0]['s'] if words else None

    # ---- pacing / narration aggregates
    wps = len(words) / max(1e-9, last_word_end - (words[0]['s'] if words else 0))
    # Learning pace: 0.8-2.0 s pauses are "breathing room" after a hard
    # point (good); > 2.5 s is dead air (bad). A story treated every gap
    # > 0.8 s as a fault - here only dead air is.
    gaps = []          # dead-air gaps (> 2.5 s)
    breathing = []     # thinking pauses (0.8-2.0 s)
    for a, b in zip(words[:-1], words[1:]):
        g = b['s'] - a['e']
        if g > 2.5:
            gaps.append((round(a['e'], 2), round(g, 2)))
        elif g > 0.8:
            breathing.append((round(a['e'], 2), round(g, 2)))
    # Acoustic silences count too: whisper word timings are evenly spread
    # across segments, so they hide real pauses; silencedetect sees them.
    # (Deduped by start time - the same pause can appear in both sources.)
    for a, b in sil:
        if b > last_word_end:
            continue  # outro tail silence is not a mid-lesson pause
        d = b - a
        if d > 2.5:
            gaps.append((round(a, 2), round(d, 2)))
        elif d >= 0.8:
            breathing.append((round(a, 2), round(d, 2)))
    def _dedupe(pairs):
        out = []
        for t, d in sorted(pairs):
            if not out or t - out[-1][0] > 0.5:
                out.append((t, d))
        return out
    gaps, breathing = _dedupe(gaps), _dedupe(breathing)
    beats_per_min = len(beats) / dur * 60 if dur else 0
    # static stretches (learning): no SCENE change for >= 8 s AND low motion.
    # Framing beats fire ~every second in Maven Toon plans, so they cannot
    # signal a static shot - scene boundaries are the real visual changes.
    scene_change = np.zeros(n, dtype=bool)
    for e in events:
        if 0 <= int(math.floor(e)) < n:
            scene_change[int(math.floor(e))] = True
    stretches = []
    run_start = None
    for s in range(n):
        no_change = not any(scene_change[max(0, s - 8):s + 1])
        static = no_change and (s == 0 or mad[s] < p25_mad)
        if static and run_start is None:
            run_start = s
        if (not static or s == n - 1) and run_start is not None:
            end = s - 1 if not static else s
            if end - run_start + 1 >= 8:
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
    # ---- lesson structure (intro -> steps -> example -> recap) + clarity + engagement
    full_text = ' '.join(w['w'] for w in words).lower()
    first15 = ' '.join(w['w'] for w in words if w['s'] < dur * 0.15).lower()
    key_term, key_count = _key_term(words)
    intro = any(m in first15 for m in INTRO_MARKERS + SUPERLATIVE_MARKERS + COUNT_WORDS + HOOK_MARKERS)
    steps = any(m in full_text for m in STEP_MARKERS) or any(m in full_text for m in COUNT_WORDS)
    example = False
    example_t = None
    for w in words:
        wl = w['w'].lower()
        # 'زي' counts as an example only after 10 s: an early 'زي بعض'
        # ("not all alike") is not an example, a mid-lesson 'زي بلقيس' is.
        if any(m in wl for m in EXAMPLE_MARKERS) or (w['s'] > 10.0 and 'زي' in wl):
            example = True
            example_t = w['s']
            break
    n_sent = _n_sentences(words)
    avg_sent = len(words) / max(1, n_sent)
    # Whisper transcripts (Arabic especially) usually carry no punctuation,
    # so "one sentence" for a 10-min video means "not measurable", not a
    # 1000-word sentence. Only trust the sentence count when punctuation exists.
    sent_ok = not (n_sent == 1 and len(words) > 50)
    n_defs = sum(1 for m in DEFINITION_MARKERS if m in full_text)
    n_questions = full_text.count('?') + full_text.count('؟')
    think = any(m in full_text for m in QUESTION_MARKERS)
    n_address = sum(1 for m in DIRECT_ADDRESS if m in full_text)
    # average scene length: the visual-change rate for learning (framing
    # beats fire ~every second, so beats/min is meaningless here)
    n_scenes = len(scenes) if scenes else len(sets)
    avg_scene_len = dur / max(1, n_scenes)
    spoken_seconds = int(speech.sum())
    caption_seconds = int((caption & speech).sum())

    # ---- per-second curve (lesson seconds only; silent outro excluded)
    outro_from = int(math.floor(outro_start)) if outro_start is not None else n
    curve = []
    for s in range(n):
        if s >= outro_from:
            curve.append(None)  # outro: silent tail, not a lesson second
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
        if 1 <= words_in_sec[s] <= 3:
            sc += 5  # steady learning pace (not the story skill's >= 3 "fast" bonus)
        if silent_dead[s]:
            sc -= 25
        elif silent_pause[s]:
            sc += 3  # a short thinking pause after a hard point - good for learning
        if not speech[s] and not caption[s]:
            sc -= 10
        curve.append(int(max(0, min(100, round(sc)))))
    story_curve = [c for c in curve if c is not None]
    # ---- sections (long videos only: 30 s buckets with an average score)
    sections = []
    if dur > 240:
        for start in range(0, n, 30):
            vals = [c for c in curve[start:start + 30] if c is not None]
            if not vals:
                continue
            if start < 10:
                label = 'hook'
            elif start >= dur * 0.85:
                label = 'recap'
            elif example_t is not None and start <= example_t < start + 30:
                label = 'example'
            else:
                label = 'explain'
            sections.append({'start': start, 'end': min(n, start + 30),
                             'avg': round(sum(vals) / len(vals)), 'label': label})
    full_seconds = [s for s in range(len(curve)) if curve[s] is not None and s + 1 <= dur]
    weakest = min(full_seconds, key=lambda s: curve[s])
    bottom5 = sorted(full_seconds, key=lambda s: curve[s])[:5]

    # ---- rubric (0-100) - science / learning profile
    sub = {}
    # Hook (20): question / phenomenon / surprising fact in the first 10 s
    hook = 0
    if voice_start is not None and voice_start <= 0.5:
        hook += 6
    elif voice_start is not None and voice_start <= 1.0:
        hook += 3
    if hook_q or hook_super:
        hook += 8
    elif any(m in first10_text for m in INTRO_MARKERS):
        hook += 4
    elif any(m in first10_text for m in COUNT_WORDS) or any(ch.isdigit() for ch in first10_text):
        hook += 4  # a number alone ("five types") is a hook, just a weaker one
    if hook_visual:
        hook += 3
    if caption[:10].any():
        hook += 3
    sub['hook_10s'] = hook
    # Structure (20): intro -> steps -> example -> recap
    structure = 0
    structure += 5 if intro else 0
    structure += 5 if steps else 0
    structure += 5 if example else 0
    structure += 5 if recap == 'full' else (3 if recap == 'reveal' else 0)
    sub['structure'] = structure
    # Clarity (15): one idea at a time, terms explained, key term repeated
    clarity = 0
    if sent_ok:
        clarity += 5 if 0 < avg_sent <= 20 else (3 if avg_sent <= 28 else 0)
    else:
        clarity += 3  # sentence length not measurable (no punctuation in transcript)
    clarity += 5 if n_defs >= 2 else (3 if n_defs == 1 else 0)
    clarity += 5 if key_count >= 3 else (3 if key_count == 2 else 0)
    sub['clarity'] = clarity
    # Pacing (15): slow learning pace, breathing pauses, scene length, no long static
    pacing = 0
    if words:
        pacing += 6 if 2.0 <= wps <= 3.0 else (3 if 1.7 <= wps <= 3.5 else 0)
    pacing += 3 if len(breathing) >= 2 and not gaps else (
        2 if len(breathing) == 1 and not gaps else (1 if not gaps else 0))
    pacing += 3 if 6 <= avg_scene_len <= 20 else (2 if 3 <= avg_scene_len <= 40 else 0)
    pacing += max(0, 3 - len(stretches))
    sub['pacing'] = pacing
    # Engagement (10): questions / think moments + talking to the viewer
    engage = 0
    engage += 5 if (n_questions >= 1 or think) else 0
    engage += 5 if n_address >= 2 else (3 if n_address == 1 else 0)
    sub['engagement'] = engage
    # Visual (10): any common format, bright, no dark seconds, colourful
    vis = 0
    fmt_ok = (info['width'], info['height']) in ((1080, 1920), (1920, 1080), (1280, 720),
                                                 (1080, 1080), (720, 1280)) and info['fps'] and 24 <= info['fps'] <= 31
    vis += 3 if fmt_ok else 0
    vis += 3 if 60 <= bright.mean() <= 250 else 1  # whiteboards sit near 239 - normal, not blown out
    dark = int((bright < 40).sum())
    vis += 2 if dark == 0 else (1 if dark <= 2 else 0)
    vis += 2 if np.median(colour) >= 25 else 1
    sub['visual'] = vis
    # Audio (10): loudness + caption coverage
    audio = 0
    if lufs is not None:
        audio += 5 if abs(lufs - TARGET_LUFS) <= 1.0 and (tp is None or tp <= -1) else (
            3 if abs(lufs - TARGET_LUFS) <= 2.0 else 0)
    if caption_exact:
        cov = caption_seconds / max(1, spoken_seconds)
        audio += 5 if cov >= 0.9 else (3 if cov >= 0.7 else 0)
    else:
        audio += 3  # not verifiable without plan.json - check the contact sheet
    sub['audio'] = audio
    score = sum(sub.values())

    # ---- fixes (worst first)
    fixes = []
    if hook < 20:
        fixes.append(('high', 0, 'weak hook (%d/20): first 10 s are "%s" - open with a question, '
                     'a phenomenon, or a surprising fact ("Did you know...?", "Why does...?") '
                     'before any setup' % (hook, first10_text[:60] or '(no speech)')))
    for a, b in stretches:
        fixes.append(('high' if b - a >= 12 else 'medium', a,
                      'static stretch %d-%ds (%ds, no scene change, low motion) - add a diagram, '
                      'a zoom on the key drawing, or a cut to the example' % (a, b, b - a + 1)))
    for t, g in gaps:
        fixes.append(('high' if g >= 4 else 'medium', int(t),
                      'dead air %.1fs at %ds - trim it or bridge it ("so, what does that mean?")'
                      % (g, int(t))))
    if words and not (2.0 <= wps <= 3.0):
        fixes.append(('medium', 0, 'narration pace %.2f words/s (want 2.0-3.0 for learning - slower '
                      'than a story) - %s'
                      % (wps, 'slow the voice down / add pauses after hard points' if wps > 3.0
                         else 'speed the voice up slightly')))
    if lufs is not None and abs(lufs - TARGET_LUFS) > 1.0:
        fixes.append(('medium', 0, 'loudness %.1f LUFS (target -14) - re-run loudnorm on the mix' % lufs))
    if caption_exact and spoken_seconds and caption_seconds / spoken_seconds < 0.9:
        missing = [s for s in range(n) if speech[s] and not caption[s]]
        fixes.append(('high', missing[0] if missing else 0,
                      'captions missing on %d spoken seconds (e.g. %s) - check the caption burn'
                      % (len(missing), ','.join(str(s) for s in missing[:6]))))
    if not intro:
        fixes.append(('medium', 0, 'no clear concept intro in the first 15%% - state the one idea of '
                      'the lesson in the first 10 s ("Today: why ...")'))
    if not steps:
        fixes.append(('medium', int(dur // 3),
                      'no step-by-step order detected - number the steps ("first...", "second...") '
                      'so the viewer can follow'))
    if not example:
        fixes.append(('medium', int(dur // 2),
                      'no daily-life example - add one ("like when you...") so the idea sticks'))
    if recap == 'none':
        fixes.append(('medium', max(0, int(dur) - 8),
                      'no recap at the end - close with a 10-second summary that repeats the key points'))
    elif recap == 'reveal':
        fixes.append(('low', max(0, int(dur) - 8),
                      'ending is a "secret reveal" only - add a short summary after it that repeats '
                      'the key points'))
    if n_defs == 0:
        fixes.append(('medium', 0, 'no term is explained when first used - add one line per hard term '
                      '("X means ...")'))
    if sent_ok and avg_sent > 20:
        fixes.append(('medium', 0, 'sentences average %.0f words (want <= 20) - split long sentences '
                      'into short ones, one idea each' % avg_sent))
    if n_questions == 0 and not think:
        fixes.append(('low', int(dur // 2),
                      'no question or "think" moment - ask the viewer something mid-lesson '
                      '("What do you think happens if...?")'))
    if n_address == 0:
        fixes.append(('low', 0, 'the lesson never talks to the viewer - use "you" '
                      '("when you see this, ...")'))
    if dark:
        fixes.append(('low', int(np.argmin(bright)),
                      'darkest second %ds (brightness %.0f) - check the lighting on that shot'
                      % (int(np.argmin(bright)), bright.min())))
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
        'word_gaps': gaps, 'breathing_pauses_list': breathing,
        'static_stretches': stretches,
        'caption_seconds': caption_seconds, 'spoken_seconds': spoken_seconds,
        'caption_exact': caption_exact,
        'outro_len': round(outro_len, 2), 'recap': recap,
        'intro': intro, 'steps': steps, 'example': example, 'hook_rule': hook_rule,
        'key_term': key_term, 'key_term_count': key_count,
        'avg_sentence_words': round(avg_sent, 1), 'sent_ok': sent_ok, 'definitions': n_defs,
        'questions': n_questions, 'breathing_pauses': len(breathing),
        'direct_address': n_address, 'avg_scene_len': round(avg_scene_len, 1),
        'transcript': ' '.join(w['w'] for w in words),
        'sections': sections,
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
    return 'WEAK - rework the hook / structure first'


def curve_ascii(curve):
    """One character per second: # green (keep), . red (drop), C end card."""
    return ''.join('C' if c is None else ('#' if c >= GREEN_AT else '.') for c in curve)


def write_report(res, out_dir):
    name = os.path.basename(res['video'])
    lines = []
    lines.append('# Science retention prediction: %s' % name)
    lines.append('')
    lines.append('**Score: %d/100 - %s**' % (res['score'], verdict(res['score'])))
    lines.append('')
    lines.append('> A prediction, not a guarantee. No tool can promise a video will go viral - '
                 'this score measures how well the lesson follows proven teaching rules (a fast '
                 'hook, intro -> steps -> example -> recap, one idea at a time, learning pace '
                 'with pauses after hard points, questions for the viewer, clear audio and '
                 'captions).')
    lines.append('')
    lines.append('## Curve')
    lines.append('')
    if res['duration'] > 240:
        lines.append('Long video (%.0f s) - the curve below is per **30-second section**. '
                     '`curve.png` shows the same sections as bars.' % res['duration'])
        lines.append('')
        lines.append('| Section | Avg | What happens here |')
        lines.append('|---|---|---|')
        for sec in res.get('sections', []):
            lines.append('| %d-%ds | %d/100 | %s |' % (sec['start'], sec['end'], sec['avg'], sec['label']))
        lines.append('')
        lines.append('Per-second detail is in `retention_report.json` (`curve` array).')
        lines.append('')
    else:
        lines.append('`#` = keep watching (green), `.` = likely drop (red), `C` = outro (silent tail, not scored)')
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
    lines.append('| Hook (first 10 s) | %d/20 | voice starts %s, question/fact in first 10 s: %s |'
                 % (res['subscores']['hook_10s'],
                    ('%.2fs' % res['voice_start']) if res['voice_start'] is not None else 'no speech',
                    'yes' if res['hook_rule'] else 'no'))
    lines.append('| Structure | %d/20 | intro: %s, steps: %s, example: %s, recap: %s |'
                 % (res['subscores']['structure'],
                    'yes' if res['intro'] else 'no', 'yes' if res['steps'] else 'no',
                    'yes' if res['example'] else 'no', res['recap']))
    lines.append('| Clarity | %d/15 | avg %s words/sentence, %d term(s) explained, key term "%s" x%d |'
                 % (res['subscores']['clarity'],
                    ('%.1f' % res['avg_sentence_words']) if res.get('sent_ok', True) else 'n/a (no punctuation)',
                    res['definitions'], res['key_term'] or '?', res['key_term_count']))
    lines.append('| Pacing | %d/15 | %.2f words/s (%d words, %s), %d breathing pause(s), %d dead-air gap(s), '
                 'avg scene %.1fs, %d static stretch(es) |'
                 % (res['subscores']['pacing'], res['words_per_sec'], res['words'], res['word_source'],
                    res['breathing_pauses'], len(res['word_gaps']), res['avg_scene_len'],
                    len(res['static_stretches'])))
    lines.append('| Engagement | %d/10 | %d question(s), direct address: %s |'
                 % (res['subscores']['engagement'], res['questions'],
                    'yes (%d)' % res['direct_address'] if res['direct_address'] else 'no'))
    lines.append('| Visual | %d/10 | %sx%s @ %s fps, brightness mean %.0f, colour median %.0f |'
                 % (res['subscores']['visual'], res['width'], res['height'], res['fps'],
                    res['brightness_mean'], res['colour_median']))
    lines.append('| Audio | %d/10 | loudness %s LUFS, captions %d/%d spoken seconds (%s) |'
                 % (res['subscores']['audio'], res['lufs'], res['caption_seconds'],
                    res['spoken_seconds'],
                    'exact, from plan.json' if res['caption_exact'] else 'approximate - verify on the contact sheet'))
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
    lines.append('- Breathing pauses (0.8-2.0 s, good for learning): %s' % (res['breathing_pauses_list'] or 'none'))
    lines.append('- Static stretches (>=8 s, no scene change + low motion): %s' % (res['static_stretches'] or 'none'))
    lines.append('- Frame motion MAD: median %.1f, p25 %.1f (0-255 scale, 1 fps frames)' % (res['mad_median'], res['mad_p25']))
    lines.append('- Last word ends %.2f s; outro %.2f s' % (res['last_word_end'], res['outro_len']))
    lines.append('- Key term: "%s" (x%d); avg sentence %.1f words' % (res['key_term'] or '?', res['key_term_count'], res['avg_sentence_words']))
    lines.append('')
    lines.append('## Accuracy check (do this by eye - the script CANNOT do it)')
    lines.append('')
    lines.append('The score says nothing about whether the SCIENCE is right. Open `transcript.txt` '
                 'and compare every fact, number, and name against the book / source:')
    lines.append('')
    lines.append('- Key term to verify: "%s" (appears %d times) - is every statement about it correct?'
                 % (res['key_term'] or '?', res['key_term_count']))
    lines.append('- Numbers, dates, and names in the lesson: check each one against the book.')
    lines.append('- If anything is wrong, fix the script and re-render - a wrong fact scores 0 '
                 'no matter how good the pacing is.')
    lines.append('')
    lines.append('## Visual check (do this by eye)')
    lines.append('')
    lines.append('Open `contact_sheet.png` next to the script and check that the picture LITERALLY '
                 'shows what the narration explains at the hook (0-10 s), each step, the example, '
                 'and the recap - especially any diagram, map, or animation. The script measures '
                 'pixels and sound; it cannot judge meaning. If the picture and the words disagree '
                 'at a key second, that second is a drop risk no matter what the score says.')
    path = os.path.join(out_dir, 'retention_report.md')
    with open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    return path


def write_transcript(res, out_dir):
    """Full transcript as plain text - for the accuracy check: compare it
    against the book / source. The script cannot verify scientific correctness."""
    path = os.path.join(out_dir, 'transcript.txt')
    with open(path, 'w', encoding='utf-8') as f:
        f.write(res.get('transcript', ''))
    return path


def draw_curve(res, out_dir):
    """Keep/drop bar chart. Short videos: one bar per second. Long videos
    (> 240 s): one bar per 30 s section (average), so the chart stays readable."""
    from PIL import Image, ImageDraw
    curve = res['curve']
    n = len(curve)
    if n > 240:
        vals, labels = [], []
        for start in range(0, n, 30):
            chunk = [c for c in curve[start:start + 30] if c is not None]
            vals.append(sum(chunk) / len(chunk) if chunk else None)
            labels.append(start)
        W, H = max(600, len(vals) * 40), 220
        img = Image.new('RGB', (W, H), (255, 255, 255))
        d = ImageDraw.Draw(img)
        d.line([(0, H - 30 - 55 * 1.6), (W, H - 30 - 55 * 1.6)], fill=(200, 200, 200))
        for i, c in enumerate(vals):
            x0 = i * 40 + 2
            if c is None:
                d.rectangle([x0, 20, x0 + 30, H - 30], fill=(170, 170, 170))
                continue
            top = H - 30 - c * 1.6
            d.rectangle([x0, top, x0 + 30, H - 30], fill=(46, 160, 67) if c >= GREEN_AT else (220, 60, 60))
        for i, s in enumerate(labels):
            d.text((i * 40 + 2, H - 22), '%ds' % s, fill=(0, 0, 0))
        d.text((8, 4), 'Retention %d/100 - per-30s sections, green = keep, red = drop' % res['score'], fill=(0, 0, 0))
    else:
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
        d.text((8, 4), 'Retention %d/100 - green = keep, red = drop, grey = outro' % res['score'], fill=(0, 0, 0))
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
        project or os.path.splitext(video)[0] + '_science_retention',
        'science_retention' if project else '')
    out_dir = out_dir.rstrip('/')
    os.makedirs(out_dir, exist_ok=True)
    res = analyze(video, project, out_dir, args.lang)
    md = write_report(res, out_dir)
    tr = write_transcript(res, out_dir)
    js = os.path.join(out_dir, 'retention_report.json')
    with open(js, 'w', encoding='utf-8') as f:
        json.dump({k: v for k, v in res.items() if k != 'frames_dir'}, f, ensure_ascii=False, indent=1)
    curve_png = draw_curve(res, out_dir)
    sheet = draw_contact_sheet(res, out_dir, every=(30 if res['duration'] > 180 else 5))
    print()
    print('SCORE: %d/100 - %s' % (res['score'], verdict(res['score'])))
    print('weakest second: %ds (score %d/100)' % (res['weakest_second'], res['weakest_score']))
    print('recap: %s (intro=%s, steps=%s, example=%s)' % (res['recap'], res['intro'], res['steps'], res['example']))
    print('top fix: %s' % (res['fixes'][0]['text'] if res['fixes'] else 'none'))
    print('report: %s' % md)
    print('json:   %s' % js)
    print('curve:  %s' % curve_png)
    print('sheet:  %s' % sheet)
    print('transcript (accuracy check): %s' % tr)
    return 0 if res['score'] >= 70 else 1


if __name__ == '__main__':
    sys.exit(main())
