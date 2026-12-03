#!/bin/bash
# mix.wav -> loudness-normalised AAC at -14 LUFS (Instagram/YouTube target)
# usage: finish_audio.sh mix.wav mix.m4a
ffmpeg -v error -y -i "$1" -af "loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89" -ar 48000 -c:a aac -b:a 192k "$2"
ffmpeg -i "$2" -af ebur128 -f null - 2>&1 | grep -A1 "Integrated loudness" | tail -1
