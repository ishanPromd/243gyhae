# bash snd10.sh A|B : one half of the film's sound
cd "$(dirname "$0")"; export A3=/home/user/243gyhae/blender/vacuum-3am/audio3d.py OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
[ "$1" = A ] && export WIN=38,90 || export WIN=86,167; export OUTD=s$1; mkdir -p s$1; rm -f s$1/*.npz; nice -n 6 ../v/bin/python -W ignore snd10.py lib - ../tts/kemar.npz snd10$1 > snd10$1.log 2>&1; tail -3 snd10$1.log
