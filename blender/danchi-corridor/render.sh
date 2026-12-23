#!/bin/sh
# usage: render.sh WORKDIR   (python with bpy, opencv-python-headless, scipy, pillow, OpenEXR; JP_FONT = any Japanese .ttf)
# Resumable: finished frames are skipped.
set -e; D=$(cd "$(dirname "$0")" && pwd); W=$1; PY=${PY:-python3}
$PY "$D/scene.py" "$W/frames" 0 360 --w 540 --spp 12
$PY "$D/audio.py" "$W/audio.wav"
$PY "$D/post.py" "$W/frames" "$W/danchi_corridor.mp4" --audio "$W/audio.wav"
