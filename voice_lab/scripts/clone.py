#!/usr/bin/env python3
"""Clone a voice with Chatterbox Multilingual (zero-shot, from a short reference clip).

Usage:
    python scripts/clone.py --reference voices/twin/reference.wav --lang en \
        --text "Hello, Manso." --out voices/twin/sample.mp3
    python scripts/clone.py --reference ref.wav --lang ar --text-file script.txt \
        --out clone.mp3 --exaggeration 0.5 --cfg 0.5
    python scripts/clone.py --check        # load the model, print OK, exit

Notes:
- Reference clip: 10-30 s, ONE speaker, clean (no music, no background noise).
- Split long text at sentence boundaries: one short call per sentence, then join.
  One long call can repeat a clause at the tail.
- Every generated file carries the Resemble Perth neural watermark (synthetic audio).
- Runs on CPU in this skill's .venv; slow — keep each call to a sentence or two.
"""
import argparse
import os
import sys

# Sandbox fix (same as the ElevenLabs connector): httpx cannot parse the
# bracketed IPv6 entries in this sandbox's NO_PROXY list, so HuggingFace
# downloads fail with "Invalid port". Clear it before importing anything
# that uses httpx (chatterbox -> huggingface_hub). The HTTP proxy itself
# stays, so downloads still work.
os.environ["NO_PROXY"] = ""
os.environ["no_proxy"] = ""

import torch
import torchaudio


def load_model():
    from chatterbox.mtl_tts import ChatterboxMultilingualTTS
    return ChatterboxMultilingualTTS.from_pretrained(device="cpu")


def main():
    ap = argparse.ArgumentParser(description="Clone a voice with Chatterbox Multilingual")
    ap.add_argument("--reference", help="reference audio clip (10-30 s, one clean speaker)")
    ap.add_argument("--lang", default="en", choices=["ar", "en"],
                    help="language of the text to speak")
    ap.add_argument("--text", help="text to speak")
    ap.add_argument("--text-file", help="file with the text to speak")
    ap.add_argument("--out", help="output audio file (.wav or .mp3)")
    ap.add_argument("--exaggeration", type=float, default=0.5,
                    help="emotion exaggeration 0-1 (default 0.5)")
    ap.add_argument("--cfg", type=float, default=0.5,
                    help="cfg weight 0-1 (default 0.5)")
    ap.add_argument("--check", action="store_true", help="load model and exit")
    args = ap.parse_args()

    model = load_model()
    if args.check:
        print("CHATTERBOX MODEL OK sr=%d" % model.sr)
        return 0

    if not args.reference or not os.path.isfile(args.reference):
        print("error: --reference must be an existing audio file", file=sys.stderr)
        return 2
    text = args.text
    if args.text_file:
        with open(args.text_file, encoding="utf-8") as f:
            text = f.read().strip()
    if not text:
        print("error: give --text or --text-file", file=sys.stderr)
        return 2
    if not args.out:
        print("error: give --out", file=sys.stderr)
        return 2

    wav = model.generate(text, language_id=args.lang,
                         audio_prompt_path=args.reference,
                         exaggeration=args.exaggeration, cfg_weight=args.cfg)
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    torchaudio.save(args.out, wav, model.sr)
    print("wrote %s (%.1fs @ %d Hz)" % (args.out, wav.shape[-1] / model.sr, model.sr))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
