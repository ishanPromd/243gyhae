# renders pieces again, four at a time. re.sh FIRST..
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 CVT=1; echo "start $(date +%H:%M:%S)" > re.log
for a in $@; do printf '%d\n' $a; done | xargs -P 4 -I{} bash -c 'p=$(printf %05d {}); ../../v/bin/python film6.py part {} $(({}+150)) ../parts/$p.mp4 > ../parts/$p.log 2>&1 && echo "$(date +%H:%M:%S) {} ok" >> re.log || echo "{} FAILED" >> re.log'
echo done >> re.log
