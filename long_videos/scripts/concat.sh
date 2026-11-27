#!/bin/bash
# concat.sh — join numbered scene clips + narration into one long video.
# Usage: ./concat.sh <clips_dir> <narration.mp3> <output.mp4>
# clips_dir holds scene_01.mp4, scene_02.mp4, ... in cut order.
# The narration is the audio track; clip audio (if any) is dropped.
# Output is normalized to -14 LUFS.
set -e
CLIPS="$1"
NARR="$2"
OUT="$3"
if [ -z "$CLIPS" ] || [ -z "$NARR" ] || [ -z "$OUT" ]; then
  echo "usage: $0 <clips_dir> <narration.mp3> <output.mp4>" >&2
  exit 1
fi
LIST="$(mktemp)"
trap 'rm -f "$LIST"' EXIT
for f in "$CLIPS"/scene_*.mp4; do
  echo "file '$f'" >> "$LIST"
done
ffmpeg -y -v error \
  -f concat -safe 0 -i "$LIST" -i "$NARR" \
  -map 0:v -map 1:a \
  -c:v libx264 -pix_fmt yuv420p -r 30 \
  -c:a aac -af loudnorm=I=-14:TP=-1.5:LRA=11 \
  -movflags +faststart "$OUT"
echo "wrote $OUT"
