#!/usr/bin/env bash
# PNG sequence + soundtrack -> 1080x1920 H.264 MP4, 30 fps, 48 kHz: binaural stereo (AAC), and a second file with 5.1 (AC-3).
# usage: scripts/export_video.sh [frames_dir] [out.mp4]
set -euo pipefail
cd "$(dirname "$0")/.."
FRAMES="${1:-output/frames_final}"
OUT="${2:-output/still_on_duty.mp4}"
WANT=1128                                                   # film/config.py: FRAMES
COUNT=$(ls "$FRAMES" | grep -cE '^[0-9]{4}\.png$')
[ "$COUNT" -eq "$WANT" ] || { echo "expected $WANT frames in $FRAMES, found $COUNT"; exit 1; }
W=$(ffprobe -v error -show_entries stream=width -of csv=p=0 "$FRAMES/0001.png")
# Frames below 1080 px wide are enlarged with Lanczos; fine grain hides the interpolation and stops
# banding in the dark sky. Native 1080 frames only get the grain.
if [ "$W" -lt 1080 ]; then VF="scale=1080:1920:flags=lanczos,unsharp=5:5:0.45:3:3:0.0,noise=c0s=4:c0f=t+u"; else VF="noise=c0s=3:c0f=t+u"; fi
ffmpeg -hide_banner -v error -stats -y -framerate 30 -start_number 1 -i "$FRAMES/%04d.png" -i output/still_on_duty.wav \
  -vf "$VF,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
  -c:v libx264 -preset medium -crf 18 -maxrate 20M -bufsize 40M -profile:v high -level 4.2 -r 30 -g 60 \
  -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv \
  -c:a aac -b:a 320k -ar 48000 -ac 2 -t 37.6 -movflags +faststart "$OUT"
# the same picture with the 5.1 mix, for a television or home cinema with surround loudspeakers
if [ -f output/still_on_duty_51.wav ]; then
  ffmpeg -hide_banner -v error -y -i "$OUT" -channel_layout "5.1(side)" -i output/still_on_duty_51.wav -map 0:v -map 1:a -c:v copy \
    -c:a ac3 -b:a 640k -ar 48000 -t 37.6 -movflags +faststart "${OUT%.mp4}_51.mp4"
fi
ffprobe -v error -show_entries stream=codec_name,width,height,r_frame_rate,sample_rate,channels,duration -of compact "$OUT"
