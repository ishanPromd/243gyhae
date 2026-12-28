# finished pictures -> one film with sound. film10.sh pics FIRST LAST STEP AT_ONCE | film10.sh join
cd "$(dirname "$0")"; PY=../v/bin/python; mkdir -p seg out
case $1 in
pics) for a in $(seq $2 $4 $(($3-1))); do b=$((a+$4)); [ $b -gt $3 ] && b=$3; echo "$a $b"; done | xargs -P $5 -L1 bash -c 'o=$(printf seg/%05d.mp4 $0); [ -s $o ] || CT=1 ../v/bin/python -W ignore fin10.py $0 $1 $o >> fin10.log 2>&1 || echo "FAILED $0" >> fin10.log';;
head) ffmpeg -v error -y -i ../n7/seg/000000.mp4 -frames:v 1239 -c:v libx264 -preset veryfast -crf 13 -g 30 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 seg/00000.mp4;;
join) ls seg/[0-9]*.mp4 | grep -v tmp | sort | sed "s/.*/file '&'/" > film.txt; ffmpeg -v error -y -f concat -safe 0 -i film.txt -i filmt.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 8M -maxrate 13M -bufsize 22M -pix_fmt yuv420p -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags +faststart -t 173.7 out/Just_Me.mp4 && ffmpeg -v error -y -i out/Just_Me.mp4 -i film_51.wav -map 0:v -map 1:a -c:v copy -c:a eac3 -b:a 640k -t 173.7 -movflags +faststart out/Just_Me_Dolby51.mp4; ls -la out;;
esac
