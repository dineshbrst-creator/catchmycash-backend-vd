#!/bin/bash
# score.sh <Original_score.wav>: the kit's own score (mono, 22 kHz, very quiet) -> louder, a little wider, stereo 48 kHz, silent in the quiet beat 74.78-75.28
cd "$(dirname "$0")"; ffmpeg -v error -y -i "$1" -filter_complex "[0:a]aresample=48000:resampler=soxr,highpass=f=45,volume=17dB,asplit=2[a][b];[a]aecho=1:0.9:31|67:0.20|0.12[l];[b]aecho=1:0.9:41|83:0.20|0.12[r];[l][r]join=inputs=2:channel_layout=stereo,alimiter=limit=0.8:level=disabled,apad=whole_dur=86,atrim=0:86,volume='if(between(t,74.78,75.28),0.12,1)':eval=frame[o]" -map "[o]" -c:a libmp3lame -b:a 256k score_stereo.mp3
