#!/usr/bin/env bash
# One command from the built scene to the finished full-size film. Run it again whenever it stops: finished work is skipped.
# usage: PY=/path/to/python [BLEND=output/still_on_duty.blend] [PRIOR=output/frames_container] scripts/make_social.sh
# PY must have bpy, numpy and opencv-python-headless. PRIOR is optional: a second, half-size render of the same film.
set -euo pipefail
cd "$(dirname "$0")/.."
PY="${PY:-python3}"; BLEND="$(realpath "${BLEND:-output/still_on_duty.blend}")"; PRIOR="${PRIOR:-}"
SRC=output/frames_social; OUT=output/frames_steady; FILM=output/still_on_duty.mp4; WANT=1128
count() { find "$1" -maxdepth 1 -name '[0-9][0-9][0-9][0-9].png' 2>/dev/null | wc -l; }
mkdir -p "$SRC"; find "$SRC" -name '*.tmp.png' -delete
if [ "$(count $SRC)" -lt $WANT ]; then "$PY" scripts/render_frames.py --profile social --blend "$BLEND" --out "$PWD/$SRC" --frames 1-$WANT; fi
[ "$(count $SRC)" -eq $WANT ] || { echo "frames missing: $(count $SRC) of $WANT"; exit 1; }
if [ -n "$PRIOR" ]; then "$PY" scripts/steady.py $SRC $OUT --prior "$PRIOR"; else "$PY" scripts/steady.py $SRC $OUT; fi
scripts/export_video.sh $OUT $FILM
echo "pictures in the film: $(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 $FILM) (want $WANT)"
ffmpeg -hide_banner -nostats -i $FILM -vn -af ebur128=peak=true -f null - 2>&1 | grep -E '^ +(I|Peak):'
echo "FILM READY: $FILM"
