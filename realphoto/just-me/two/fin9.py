"""the finished pictures of the short test. python fin9.py k n OUT.mp4 : piece k of n; python fin9.py list : lengths"""
import sys,os,subprocess,numpy as np; ar=sys.argv; sys.argv=['x']; os.environ.setdefault('FR','fr9'); os.environ.setdefault('BW','432'); os.environ.setdefault('BH','768')
import act9 as A
S0=float(os.environ.get('S0','59.4')); PARTS=[(S0,71.50),(88.80,102.0),(115.80,A.CUT+2.35)]; GAP=.45; FI,FO=.35,.40; J=[]; p=0.
tot=sum(b-a for a,b in PARTS)+GAP*2; N=int(round(tot*30))
for i in range(N):
    t=i/30.; p=0.; hit=None
    for a,b in PARTS:
        if p<=t<p+b-a-1e-6: u=t-p; hit=(int(np.floor((a+u)*30+.5+1e-4)),float(np.interp(u,[0,FI,b-a-FO,b-a],[0,1,1,0])))
        p+=b-a+GAP
    J.append(hit)
if ar[1]=='list': print(N,tot,sum(x is None for x in J)); sys.exit()
k,n=int(ar[1]),int(ar[2]); import comp9 as C; Q=J[N*k//n:N*(k+1)//n]; CUT=int(round(A.CUT*30)); W,H=C.W,C.H
P=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','14','-g','30','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',ar[3]+'.tmp.mp4'],stdin=subprocess.PIPE)
def black(i):
    I=np.zeros((H,W,3),'f4'); o=C.overlay(C.tl(i))
    if o: c,al,s,y0=o; I[y0:y0+140]=I[y0:y0+140]*(1-al)+c*al
    return (I*255).astype('u1')
for q in Q:
    if q is None: P.stdin.write(bytes(W*H*3)); continue
    i,w=q; f=C.frame(i) if i<CUT else black(i); P.stdin.write((f if w>=1 else (f*w).astype('u1')).tobytes())
P.stdin.close(); P.wait(); os.replace(ar[3]+'.tmp.mp4',ar[3]); print('done',k)
