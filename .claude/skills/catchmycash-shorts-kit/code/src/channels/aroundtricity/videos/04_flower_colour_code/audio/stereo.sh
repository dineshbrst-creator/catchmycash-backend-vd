#!/bin/bash
# the number plates click out in stereo: Sector 16 (upper street) on the left, Sector 27 (lower street) on the right
cd "$(dirname "$0")"
ffmpeg -v error -y -i sfx_plate_out.mp3 -af "pan=stereo|c0=0.95*c0|c1=0.28*c0" -c:a pcm_s16le sfx_plate_left.wav
ffmpeg -v error -y -i sfx_plate_out.mp3 -af "asetrate=44100*0.94,aresample=44100,pan=stereo|c0=0.28*c0|c1=0.95*c0" -c:a pcm_s16le sfx_plate_right.wav
