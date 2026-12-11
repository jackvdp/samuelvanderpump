#!/usr/bin/env bash
# Turn rendered frames (blender/renders/<cut>/*.png) into web files in public/films.
#   hero        -> public/films/hero/{1600,800}/NNN.webp  (scroll-scrubbed sequence)
#   loops       -> public/films/<cut>.mp4 + <cut>.jpg poster
set -euo pipefail
cd "$(dirname "$0")/.."
R=blender/renders
OUT=public/films
mkdir -p "$OUT"

if [ -d "$R/hero" ]; then
  for w in 1600 800; do
    mkdir -p "$OUT/hero/$w"
    ffmpeg -loglevel error -y -start_number 0 -i "$R/hero/%04d.png" \
      -vf "scale=$w:-2:flags=lanczos" -c:v libwebp -quality 70 -compression_level 6 -start_number 0 \
      "$OUT/hero/$w/%03d.webp"
  done
fi

for cut in fx podcast television charity; do
  [ -d "$R/$cut" ] || continue
  ffmpeg -loglevel error -y -framerate 24 -start_number 0 -i "$R/$cut/%04d.png" \
    -c:v libx264 -preset slow -crf 24 -pix_fmt yuv420p -movflags +faststart -an "$OUT/$cut.mp4"
  ffmpeg -loglevel error -y -i "$R/$cut/0000.png" -q:v 4 "$OUT/$cut.jpg"
done

du -sh "$OUT"/* 2>/dev/null
