#!/bin/bash
# join the parts, add the sound: finish.sh PARTSDIR MIX.wav OUT.mp4
set -e; : > "$1/list.txt"; for p in 0 270 520 720; do echo "file 'p$p.mp4'" >> "$1/list.txt"; done
ffmpeg -v error -y -f concat -safe 0 -i "$1/list.txt" -i "$2" -map 0:v -map 1:a -c:v libx264 -preset medium -crf 18 -maxrate 14M -bufsize 20M -profile:v high -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -g 60 -c:a aac -b:a 320k -ar 48000 -shortest -movflags +faststart "$3"
