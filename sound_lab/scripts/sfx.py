#!/usr/bin/env python3
"""Synthesize sound effects with ffmpeg (no API key, no credits needed).

Reproduces the SFX first used in the Maven Toon study-short v2 project
(~/workspace/maven-toon-projects/study-short-v2/sfx_*.wav), verified by
spectral analysis of those files on 2026-11-26:
  whoosh  0.40s  rising chirp  ~350 -> ~730 Hz
  ding    0.70s  1318 + 1760 Hz, exponential decay
  sad     0.50s  descending sine ~390 -> ~310 Hz
  chime   0.90s  arpeggio 523 -> 659 -> 784 Hz (0.3s each)

Extra effects (same style, new):
  pop     0.15s  quick blip 900 -> 250 Hz
  thud    0.30s  low 90 Hz thump, fast decay
  sparkle 0.60s  bright arpeggio 1568 -> 2093 -> 2637 Hz

Usage:
  python3 sfx.py whoosh ding --out-dir ./sfx
  python3 sfx.py --list
  python3 sfx.py whoosh --out whoosh.wav

Output: 48000 Hz mono WAV, peak-normalized to -1 dB, ready to mix into
a voice track with adelay+amix at word timings (see SKILL.md).
"""

import argparse
import subprocess
import sys
from pathlib import Path

SR = 48000


def run(cmd):
    subprocess.run(cmd, check=True, capture_output=True, text=True)


def mono_wav(out, afilter, duration, inputs):
    """Build one effect from lavfi inputs + a filtergraph, write WAV.
    The graph must end with a stream labelled [aout]; we limit it to
    -1 dB and map it explicitly."""
    cmd = ["ffmpeg", "-y"]
    for src in inputs:
        cmd += ["-f", "lavfi", "-i", src]
    cmd += [
        "-filter_complex", afilter + ";[aout]alimiter=limit=0.89[out]",
        "-map", "[out]",
        "-t", str(duration), "-ar", str(SR), "-ac", "1",
        str(out),
    ]
    run(cmd)


def whoosh(out):
    # Linear chirp 300 -> 780 Hz over 0.4s.
    # phase = 2*pi*(f0*t + (f1-f0)*t^2/(2*d)), (f1-f0)/(2*d) = 600
    mono_wav(out, "[0:a]afade=t=in:st=0:d=0.05,afade=t=out:st=0.25:d=0.15[aout]",
             0.4, ["aevalsrc='sin(2*PI*(300*t+600*t*t))':s=48000:d=0.4"])


def ding(out):
    # 1318 + 1760 Hz (E6 + A6), exponential decay, 0.7s.
    expr = ("(sin(2*PI*1318*t)+sin(2*PI*1760*t))*0.5*exp(-4*t)")
    mono_wav(out, "[0:a]afade=t=out:st=0.5:d=0.2[aout]",
             0.7, [f"aevalsrc='{expr}':s=48000:d=0.7"])


def sad(out):
    # Descending sine 400 -> 300 Hz over 0.5s; (f1-f0)/(2*d) = -100.
    mono_wav(out, "[0:a]afade=t=in:st=0:d=0.05,afade=t=out:st=0.35:d=0.15[aout]",
             0.5, ["aevalsrc='sin(2*PI*(400*t-100*t*t))':s=48000:d=0.5"])


def chime(out):
    # Arpeggio C5 523 -> E5 659 -> G5 784, notes at 0 / 200 / 400 ms,
    # each ringing ~0.5s with decay so the last note carries the tail.
    srcs = [
        "sine=frequency=523:duration=0.5:sample_rate=48000",
        "sine=frequency=659:duration=0.5:sample_rate=48000",
        "sine=frequency=784:duration=0.5:sample_rate=48000",
    ]
    graph = ("[0:a]afade=t=out:st=0.35:d=0.15[a0];"
             "[1:a]adelay=200,afade=t=out:st=0.55:d=0.15[a1];"
             "[2:a]adelay=400,afade=t=out:st=0.75:d=0.15[a2];"
             "[a0][a1][a2]amix=inputs=3:normalize=0[aout]")
    mono_wav(out, graph, 0.9, srcs)


def pop(out):
    # Quick blip 900 -> 250 Hz, 0.15s.
    mono_wav(out, "[0:a]afade=t=out:st=0.08:d=0.07[aout]",
             0.15, ["aevalsrc='sin(2*PI*(900*t-2166.7*t*t))':s=48000:d=0.15"])


def thud(out):
    # Low 90 Hz thump with fast decay, 0.3s.
    mono_wav(out, "[0:a]afade=t=out:st=0.15:d=0.15[aout]",
             0.3, ["aevalsrc='sin(2*PI*90*t)*exp(-9*t)':s=48000:d=0.3"])


def sparkle(out):
    # Bright arpeggio 1568 -> 2093 -> 2637 Hz, 0.2s each, 0.6s total.
    srcs = [
        "sine=frequency=1568:duration=0.25:sample_rate=48000",
        "sine=frequency=2093:duration=0.25:sample_rate=48000",
        "sine=frequency=2637:duration=0.25:sample_rate=48000",
    ]
    graph = ("[0:a]afade=t=out:st=0.12:d=0.13[a0];"
             "[1:a]adelay=200,afade=t=out:st=0.32:d=0.13[a1];"
             "[2:a]adelay=400,afade=t=out:st=0.5:d=0.1[a2];"
             "[a0][a1][a2]amix=inputs=3:normalize=0[aout]")
    mono_wav(out, graph, 0.6, srcs)


EFFECTS = {
    "whoosh": (whoosh, 0.40),
    "ding": (ding, 0.70),
    "sad": (sad, 0.50),
    "chime": (chime, 0.90),
    "pop": (pop, 0.15),
    "thud": (thud, 0.30),
    "sparkle": (sparkle, 0.60),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("effects", nargs="*", help="effect names")
    parser.add_argument("--out-dir", default=".", help="output directory")
    parser.add_argument("--out", help="output file (single effect only)")
    parser.add_argument("--list", action="store_true")
    args = parser.parse_args()
    if args.list:
        for name, (_, dur) in EFFECTS.items():
            print(f"{name}: {dur}s")
        return
    if not args.effects:
        parser.error("give at least one effect name (or --list)")
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in args.effects:
        if name not in EFFECTS:
            print(f"unknown effect: {name} (try --list)", file=sys.stderr)
            sys.exit(1)
        fn, _ = EFFECTS[name]
        out = Path(args.out) if args.out and len(args.effects) == 1 else out_dir / f"sfx_{name}.wav"
        fn(out)
        print(f"wrote {out}")


if __name__ == "__main__":
    main()
