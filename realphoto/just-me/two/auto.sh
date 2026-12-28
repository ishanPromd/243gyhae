# Finishes the film alone. Can be started again at any time: it only does what is still missing. bash auto.sh   (log: auto.log)
cd "$(dirname "$0")"; PY=../v/bin/python; say() { echo "$(date +%T) $*" | tee -a auto.log; }
left() { $PY - <<'Q'
import os
print(sum(not os.path.exists('fr9/%05d.npz'%int(i)) and not (os.path.exists('fr9/%05d.npz.lock'%int(i)) and open('fr9/%05d.npz.lock'%int(i)).read().strip()=='skip') for i in open('all_list.txt').read().split(',')))
Q
}
say "1 pictures, left $(left)"
while [ "$(left)" != 0 ]; do pgrep -f "bash go.sh" >/dev/null || (bash go.sh all_list.txt >/dev/null 2>&1 &); sleep 20; done
say "2 the walking man in every picture"
box() { $PY -c "import os;print(','.join(str(i) for i in range(2151,2664) if not os.path.exists('fb9/%05d.npz'%i)))"; }
while :; do L=$(box); [ -z "$L" ] && break; find fb9 -name '*.lock' -delete; for k in 1 2; do FL=$L TH=2 $PY -W ignore box9.py fb9 576 1024 6 persist > box10_$k.log 2>&1 & done; wait; done
if [ -s extra_list.txt ]; then say "2b the second man's coat"; while ! grep -q "done extra_list.txt" go.log; do pgrep -f "bash go.sh" >/dev/null || (bash go.sh extra_list.txt >/dev/null 2>&1 &); sleep 15; done; fi
say "3 the last pieces"
pkill -f "bash fq.sh"; sleep 1; pkill -f "fin10.py"; sleep 1; rm -f seg/*.tmp.mp4
[ -f refine.ok ] || { rm -f seg/04419.mp4; touch refine.ok; }
for r in 1 2 3; do for k in $(cat pieces.txt); do o=$(printf seg/%05d.mp4 $k); [ -s $o ] || { e=$((k+60)); [ $e -gt 5190 ] && e=5211; echo "$k $e $o"; }; done | xargs -r -P 4 -L1 bash -c 'CT=1 ../v/bin/python -W ignore fin10.py $0 $1 $2 >> fin10.log 2>&1'; done
n=0; for f in seg/[0-9]*.mp4; do case $f in *tmp*) ;; *) n=$((n+$(ffprobe -v error -show_entries stream=nb_frames -of csv=p=0 $f)));; esac; done; say "pictures in all pieces: $n (must be 5211)"
say "4 join"; [ -s filmt.wav ] && bash film10.sh join
say "5 measure"; bash ../n6/final.sh $PWD/out/Just_Me.mp4 > final10.txt 2>&1
ffmpeg -v error -y -i out/Just_Me.mp4 -vf "select=not(mod(n\,45)),scale=135:-1,tile=20x6" -frames:v 1 pt/pz/sheet.jpg
ffmpeg -v error -y -ss 76 -i out/Just_Me.mp4 -vf "select=not(mod(n\,12)),crop=540:500:270:700,scale=270:-1,tile=10x6" -frames:v 1 pt/pz/walk.jpg
say "READY out/Just_Me.mp4 out/Just_Me_Dolby51.mp4"; cat final10.txt
