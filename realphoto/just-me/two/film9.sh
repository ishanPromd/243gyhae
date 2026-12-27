# waits for the pictures of the short test, keeps two render programs alive, finishes and joins everything
cd "$(dirname "$0")"; PY=../v/bin/python
left() { $PY - <<'P'
import os; F=[int(x) for x in open('fl.txt').read().strip().split(',')]
print(sum(not os.path.exists('fr9/%05d.npz'%i) and not (os.path.exists('fr9/%05d.npz.lock'%i) and open('fr9/%05d.npz.lock'%i).read().strip()=='skip') for i in F))
P
}
while :; do n=$(left); [ "$n" = 0 ] && break; r=$(pgrep -fc "^../v/bin/python -W ignore rend9.py fr9")
  if [ "$r" -lt 2 ]; then for l in fr9/*.lock; do [ -s "$l" ] || { [ $(($(date +%s)-$(stat -c %Y $l))) -gt 120 ] && rm -f $l; }; done; (FL=$(cat fl.txt) TH=2 PYTHONUNBUFFERED=1 nice -n 3 $PY -W ignore rend9.py fr9 432 768 6 > fr9.x$(date +%s).log 2>&1 &); sleep 40; fi
  echo "$(date +%T) left $n" >> film9.log; sleep 20; done
sleep 3; rm -f tp_*.mp4; for k in 0 1 2 3 4 5 6 7; do echo $k; done | xargs -P 4 -I{} sh -c "CT=1 $PY -W ignore fin9.py {} 8 tp_{}.mp4 >> film9.log 2>&1"
for k in 0 1 2 3 4 5 6 7; do echo "file tp_$k.mp4"; done > tp.txt
ffmpeg -v error -y -f concat -safe 0 -i tp.txt -i snd9t.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags +faststart -shortest just_me_short_test2.mp4; ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 just_me_short_test2.mp4
