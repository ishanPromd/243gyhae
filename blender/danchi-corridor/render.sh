#!/bin/sh
# usage: PH_DIR=scans SFX_DIR=sounds [PROPS_DIR=props] JP_FONT=font.ttf render.sh WORKDIR
# python needs: bpy, opencv-python-headless, scipy, pillow, OpenEXR.  Resumable: finished frames are skipped.
# PH_DIR   Poly Haven 1k scans (CC0): <name>_diff_1k.jpg / _rough_1k.jpg / _disp_1k.png
# SFX_DIR  licensed library recordings, see audio_real.py for names. Without it the synthesised audio.py is used.
set -e; D=$(cd "$(dirname "$0")" && pwd); W=$1; PY=${PY:-python3}
$PY "$D/scene.py" "$W/frames" 0 360 --step 4 --w ${WIDTH:-540} --spp ${SPP:-12}   # coarse pass first: problems show early
$PY "$D/scene.py" "$W/frames" 0 360 --w ${WIDTH:-540} --spp ${SPP:-12}
if [ -n "$SFX_DIR" ]; then $PY "$D/audio_real.py" "$SFX_DIR" "$W/audio.wav"; else $PY "$D/audio.py" "$W/audio.wav"; fi
$PY "$D/post.py" "$W/frames" "$W/danchi_corridor.mp4" --audio "$W/audio.wav"
