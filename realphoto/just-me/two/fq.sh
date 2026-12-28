# finishes pieces one after the other as soon as all their pictures are rendered: bash fq.sh LIST_OF_PIECE_STARTS
cd "$(dirname "$0")"; todo="$*"
ok() { ../v/bin/python - $1 <<'Q'
import os,sys; a=int(sys.argv[1])-225; A=[int(x) for x in open('all_list.txt').read().split(',')]; t=lambda i:os.path.exists('fr9/%05d.npz'%i) or (os.path.exists('fr9/%05d.npz.lock'%i) and open('fr9/%05d.npz.lock'%i).read().strip()=='skip'); w=lambda i:not(2142<=i<=2672) or os.path.exists('fb9/%05d.npz'%i) or os.path.exists('fr9/%05d.npz'%i) or os.path.exists('fb9/done')
sys.exit(0 if all(t(i) for i in A if a-9<=i<=a+69) and all(w(i) for i in range(max(a,2151),min(a+60,2664))) else 1)
Q
}
while [ -n "$todo" ]; do n=""; d=0; for k in $todo; do o=$(printf seg/%05d.mp4 $k); [ -s $o ] && continue; if [ $d = 0 ] && ok $k; then e=$((k+60)); [ $e -gt 5211 ] && e=5211; CT=1 nice -n 5 ../v/bin/python -W ignore fin10.py $k $e $o >> fin10.log 2>&1 || echo "FAILED $k" >> fin10.log; d=1; else n="$n $k"; fi; done; todo=$n; [ $d = 0 ] && sleep 20; done; echo all pieces done
