#!/bin/sh
# usage: PH_DIR=scans PROPS_DIR=props SFX_DIR=sounds JP_FONT=font.ttf KEMAR=kemar.npz render.sh WORKDIR
# PY needs: bpy, opencv-python-headless, scipy, pillow, OpenEXR.  APY (sound) needs: numpy, scipy.  Resumable: finished frames are skipped.
# PH_DIR / PROPS_DIR: see ../danchi-corridor.  SFX_DIR: licensed library recordings, names in audio3d.py.  KEMAR: python kemar.py kemar.npz
set -e; D=$(cd "$(dirname "$0")" && pwd); W=$1; PY=${PY:-python3}; APY=${APY:-$PY}; N=$($APY -c "import sys; sys.path.insert(0,'$D'); import motion; print(motion.N)")
mkdir -p "$W"; $APY "$D/audio3d.py" "$SFX_DIR" "${VOX_DIR:-$D/voices}" "$KEMAR" "$W/mix.wav"
for s in 24 8 2 1; do $PY "$D/scene.py" "$W/frames" 0 $N --step $s --w ${WIDTH:-576} --spp ${SPP:-12}; done      # evenly spaced frames first: problems show early
$PY "$D/post.py" "$W/frames" "$W/vacuum_3am.mp4" --audio "$W/mix.wav"
