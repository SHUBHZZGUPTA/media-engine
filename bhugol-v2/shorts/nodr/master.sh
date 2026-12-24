#!/bin/bash
# -14 LUFS static master of <audio_dir>/mix_final.wav -> <audio_dir>/master.wav (one gain + true-peak limiter at -1 dBTP)
set -e; A=$1
I=$(ffmpeg -hide_banner -nostats -i $A/mix_final.wav -af ebur128=peak=true -f null - 2>&1 | awk '/Integrated loudness/{f=1} f&&/I:/{print $2; exit}')
G=$(python3 -c "print(round(-14.0-($I),2))")
ffmpeg -y -loglevel error -i $A/mix_final.wav -af "volume=${G}dB,alimiter=limit=0.891:attack=5:release=60:level=disabled" -ar 48000 $A/master.wav
ffmpeg -hide_banner -nostats -i $A/master.wav -af ebur128 -f null - 2>&1 | awk '/Integrated loudness/{f=1} f&&/I:/{print "    I:         " $2 " LUFS"; exit}'
