# all pictures to one film with sound. bash finish.sh OUT.mp4 [pieces at once]
cd "$(dirname "$0")"; PY=../v/bin/python; n=${2:-4}; rm -f tp_*.mp4
seq 0 7 | xargs -P $n -I{} sh -c "CT=1 $PY -W ignore fin9.py {} 8 tp_{}.mp4 >> fin.log 2>&1"
for k in 0 1 2 3 4 5 6 7; do echo "file tp_$k.mp4"; done > tp.txt
ffmpeg -v error -y -f concat -safe 0 -i tp.txt -i snd9t.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags +faststart -shortest $1; ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 $1
