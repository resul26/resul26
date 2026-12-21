#!/usr/bin/env bash
# Render every short: score, movie, check. Usage: ./render_all.sh [s1 s2 ...]
set -e
for s in ${@:-s1 s2 s3 s4 s5}; do
  SHORT=$s python score.py
  SHORT=$s python film.py movie --width 1080 --samples 2 --shutter 0.46 -j 4 --wav out/${s}_score.wav -o out/${s}.mp4
  SHORT=$s python check.py out/${s}.mp4 --sheet out/${s}_proof.jpg
done
