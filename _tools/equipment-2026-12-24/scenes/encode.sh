#!/bin/sh
# encode.sh <frames dir> <scene> <poster frame no> : frames -> equipment/eq-<scene>.{mp4,webm,webp,anim.webp}
F=$1/$2/$2-%04d.png; O=$(cd "$(dirname "$0")/../../.." && pwd)/equipment/eq-$2
ffmpeg -v error -y -framerate 18 -i "$F" -c:v libx264 -crf 16 -preset slow -tune animation -pix_fmt yuv420p -movflags +faststart $O.mp4
ffmpeg -v error -y -framerate 18 -i "$F" -c:v libvpx-vp9 -crf 24 -b:v 0 -row-mt 1 -cpu-used 3 -pix_fmt yuv420p $O.webm
ffmpeg -v error -y -i "$(printf "$F" $3)" -c:v libwebp -quality 92 $O.webp
ffmpeg -v error -y -framerate 18 -i "$F" -vf fps=9,scale=640:-2 -c:v libwebp_anim -quality 74 -loop 0 $O.anim.webp
ls -l $O.* | awk '{print $5,$9}'
