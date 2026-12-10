#!/bin/bash
# Banner clips: same size and look, lighter files (VP9 crf 38 / H.264 crf 26). Only touches files over 800 KB; keeps the smaller result.
cd "$(dirname "$0")/../.."
T=$(mktemp -d)
for f in $(ls */*-hero.webm */*/*-hero.webm 2>/dev/null); do
  [ $(stat -c%s $f) -lt 800000 ] && continue
  ffmpeg -loglevel error -y -i $f -an -c:v libvpx-vp9 -crf 38 -b:v 0 -row-mt 1 -deadline good -cpu-used 2 -g 240 $T/o.webm && [ $(stat -c%s $T/o.webm) -lt $(stat -c%s $f) ] && cp $T/o.webm $f && echo "webm $f $(stat -c%s $f)"
done
for f in $(ls */*-hero.mp4 */*/*-hero.mp4 2>/dev/null); do
  [ $(stat -c%s $f) -lt 800000 ] && continue
  ffmpeg -loglevel error -y -i $f -an -c:v libx264 -crf 26 -preset slow -pix_fmt yuv420p -movflags +faststart $T/o.mp4 && [ $(stat -c%s $T/o.mp4) -lt $(stat -c%s $f) ] && cp $T/o.mp4 $f && echo "mp4 $f $(stat -c%s $f)"
done
rm -rf $T
