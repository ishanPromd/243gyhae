# puts the film together: bash film8.sh parts | join
cd "$(dirname "$0")"; mkdir -p seg
case $1 in
first) ffmpeg -v error -y -f concat -safe 0 -i <(for f in ../parts/0{0000,0150,0300,0450,0600,0750,0900,1050,1200,1350}.mp4; do echo "file '$(realpath $f)'"; done) -vf "crop=1074:1910:3:10,scale=1080:1920:flags=lanczos,eq=gamma=1.13" -frames:v 1500 -c:v libx264 -preset veryfast -crf 13 -g 30 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 seg/000000.tmp.mp4 && mv seg/000000.tmp.mp4 seg/000000.mp4;;
join) o=${2:-out/film}; ls seg/0*.mp4 | grep -v tmp | sort | sed "s/.*/file '..\/&'/" > out/list.txt; ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i snd8/s.wav -map 0:v -map 1:a -c:v libx264 -preset medium -b:v 8M -maxrate 13M -bufsize 22M -pix_fmt yuv420p -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af "aresample=192000,alimiter=limit=0.80:attack=1:release=60:level=false,aresample=48000" -c:a aac -b:a 320k -movflags +faststart -t 134.13 $o.mp4 && ffmpeg -v error -y -i $o.mp4 -i snd8/s_51.wav -map 0:v -map 1:a -c:v copy -c:a eac3 -b:a 640k -ac 6 -channel_layout 5.1 -movflags +faststart -t 134.13 ${o}_Dolby51.mp4;;
esac
