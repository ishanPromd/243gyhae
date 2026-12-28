# keeps two render programs alive over the pictures of a list that have their cloth. bash go.sh LIST
shopt -s nullglob; cd "$(dirname "$0")"; PY=../v/bin/python
left() { $PY - "$1" <<'P'
import os,sys; F=[int(x) for x in open(sys.argv[1]).read().strip().split(',')]
print(sum(not os.path.exists('fr9/%05d.npz'%i) and not (os.path.exists('fr9/%05d.npz.lock'%i) and open('fr9/%05d.npz.lock'%i).read().strip()=='skip') for i in F))
P
}
while :; do n=$(left $1); [ "$n" = 0 ] && break; r=$(pgrep -fc "^../v/bin/python -W ignore rend9.py fr9"); a=$(free -m | awk 'NR==2{print $7}')
  if [ "$r" -lt 2 ] && [ "$a" -gt 5600 ]; then for l in fr9/*.lock; do [ -s "$l" ] || { [ $(($(date +%s)-$(stat -c %Y $l))) -gt 150 ] && rm -f $l; }; done; (FL=$(cat $1) TH=2 PYTHONUNBUFFERED=1 nice -n 3 $PY -W ignore rend9.py fr9 432 768 6 > fr9.x$(date +%s).log 2>&1 &); sleep 40; fi
  echo "$(date +%T) left $n" >> go.log; sleep 15; done; echo "$(date +%T) done $1" >> go.log
