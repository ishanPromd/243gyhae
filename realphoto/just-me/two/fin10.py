"""the finished pictures of the whole film, piece by piece. Film picture k = 30 a second from the very beginning; the new pictures are number i = k-225.
python fin10.py FIRST LAST OUT.mp4 (k); python fin10.py list"""
import sys,os,subprocess,numpy as np; ar=sys.argv; sys.argv=['x']; os.environ.setdefault('FR','fr9'); os.environ.setdefault('FB','fb9'); os.environ.setdefault('BW','432'); os.environ.setdefault('BH','768')
import act9 as A,end9 as E
SH_=int(A.OT*30); X0,X1=1391,1408; KB=int(round(E.HIT*30))+SH_; KE=int(round(E.END*30))+SH_                          # the old and the new pictures melt while he turns his head back from the door; black from KB on
if ar[1]=='list': print('first new',X0,'black',KB,'end',KE,'=',KE/30,'s'); sys.exit()
a,b=int(ar[1]),int(ar[2]); import comp9 as C; W,H=C.W,C.H
old=None
if a<X1:
    old=subprocess.Popen(['ffmpeg','-v','error','-i','open_b.mp4','-vf','crop=1074:1910:3:10,scale=1080:1920:flags=lanczos,eq=gamma=1.13','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE); [old.stdout.read(W*H*3) for _ in range(a-1239)]
P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','14','-g','30','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',ar[3]+'.tmp.mp4'],stdin=subprocess.PIPE)
for k in range(a,b):
    if k>=KB: P.stdin.write(bytes(W*H*3)); continue
    f=C.frame(k-SH_) if k>=X0 else None
    if k<X1:
        q=np.frombuffer(old.stdout.read(W*H*3),'u1').reshape(H,W,3).astype('f4')/255; u=float(np.clip((k-X0+1)/(X1-X0+1),0,1)); u=u*u*(3-2*u); f=((q**2.2)*(1-u)+((f.astype('f4')/255)**2.2 if f is not None else 0)*u)**(1/2.2); f=(f.clip(0,1)*255+.5).astype('u1')
    P.stdin.write(f.tobytes())
P.stdin.close(); P.wait(); os.replace(ar[3]+'.tmp.mp4',ar[3]); print('done',a,b)
