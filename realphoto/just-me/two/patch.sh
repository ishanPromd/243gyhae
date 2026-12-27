# finish the repaired wiper pictures (64 small pieces, same borders as the 8 big ones) and join the film again: bash patch.sh OUT.mp4 p p p ...
cd "$(dirname "$0")"; PY=../v/bin/python; O=$1; shift; [ -f no36 ] || set -- "$@" 36; printf '%s\n' "$@" | xargs -P 4 -I{} sh -c "CT=1 $PY -W ignore fin9.py {} 64 pw/p_{}.mp4 >> finp.log 2>&1"
$PY - "$@" <<'Q'
import sys,subprocess as S
N=int(S.run([sys.executable,'fin9.py','list'],stdout=S.PIPE,text=True).stdout.split()[0]); F=lambda k,n:N*k//n; ps=sorted(int(x) for x in sys.argv[1:]); L=[]
for k in range(8):
    q=[p for p in ps if p//8==k]
    if not q: L.append(f'tp_{k}.mp4'); continue
    a0=F(k,8); cur=a0
    for p in q+[None]:
        b=F(p,64) if p is not None else F(k+1,8)
        if b>cur: o=f'pw/s_{cur}.mp4'; S.run(['ffmpeg','-v','error','-y','-i',f'tp_{k}.mp4','-vf',f'select=between(n\\,{cur-a0}\\,{b-1-a0}),setpts=N/30/TB','-r','30','-c:v','libx264','-preset','veryfast','-crf','8','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],check=True); L.append(o)
        if p is not None: L.append(f'pw/p_{p}.mp4'); cur=F(p+1,64)
open('tq.txt','w').write(''.join(f'file {x}\n' for x in L)); print(N,L)
Q
ffmpeg -v error -y -f concat -safe 0 -i tq.txt -i snd9t.wav -map 0:v -map 1:a -c:v libx264 -preset slow -crf 17 -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 320k -movflags +faststart -shortest $O; ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 $O
