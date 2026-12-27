# bash sheet9.sh NAME "F F F .." : small trial pictures of these film seconds, two programs side by side
cd "$(dirname "$0")"; n=$1; rm -rf s_$n; mkdir s_$n; L=$(python3 -c "print(*[round(float(x)*30) for x in '$2'.split()],sep=',')"); W=${3:-324}; H=${4:-576}; P=${5:-5}
R=$(python3 -c "print(','.join(reversed('$L'.split(','))))"); (FL=$L TH=2 ../v/bin/python -W ignore rend9.py s_$n $W $H $P > s_$n.a.log 2>&1 &); FL=$R TH=2 ../v/bin/python -W ignore rend9.py s_$n $W $H $P > s_$n.b.log 2>&1
for i in $(seq 60); do ls s_$n/*.lock >/dev/null 2>&1 || break; sleep 1; done; grep -h Error s_$n.*.log | head -3
echo $L | tr ',' ' ' > s_$n.txt
