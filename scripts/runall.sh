#!/bin/bash
# Renders the whole timeline in 4 parallel parts, joins them, lays the mixed audio on top.
# usage: scripts/runall.sh <mix.m4a> <out.mp4>   (run from the project folder)
set -e
SK="$(cd "$(dirname "$0")" && pwd)"
export NODE_PATH=$(npm root -g)
D=$(python3 -c "import json;print(json.load(open('timeline.json'))['dur'])")
Q=$(python3 -c "print(round($D/4,2))")
mkdir -p seg
node "$SK/render.js" 0 $Q seg/a.mp4 & node "$SK/render.js" $Q $(python3 -c "print(2*$Q)") seg/b.mp4 &
node "$SK/render.js" $(python3 -c "print(2*$Q)") $(python3 -c "print(3*$Q)") seg/c.mp4 & node "$SK/render.js" $(python3 -c "print(3*$Q)") $D seg/d.mp4 &
wait
printf "file 'a.mp4'\nfile 'b.mp4'\nfile 'c.mp4'\nfile 'd.mp4'\n" > seg/list.txt
ffmpeg -v error -y -f concat -safe 0 -i seg/list.txt -c copy seg/vid.mp4
ffmpeg -v error -y -i seg/vid.mp4 -i "$1" -map 0:v -map 1:a -c copy -shortest -movflags +faststart "$2"
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height -of compact "$2"
