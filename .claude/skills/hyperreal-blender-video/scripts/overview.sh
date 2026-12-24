#!/bin/sh
# Contact sheet of a frame folder through the phone look: overview.sh FRAMES_DIR OUT.jpg [every_nth=20]
# Set POST to your post.py (default: the example's) and PY to the Python that has its modules.
set -e; D=$(cd "$(dirname "$0")" && pwd); F=$(cd "$1" && pwd); N=${3:-20}; T=$(mktemp -d); mkdir "$T/in"
i=0; for f in "$F"/*.exr; do b=$(basename "$f" .exr); n=$(echo "$b" | sed 's/^0*//'); [ $(( ${n:-0} % N )) -eq 0 ] && { ln -s "$f" "$T/in/"; i=$((i+1)); }; done
"${PY:-python3}" "${POST:-$D/../example/post.py}" "$T/in" "$T/out" --stills
ffmpeg -y -loglevel error -pattern_type glob -i "$T/out/*.jpg" -vf "scale=300:-1,tile=6x$(( (i + 5) / 6 ))" -frames:v 1 "$2"; rm -r "$T"; echo "$i frames -> $2"
