"""the join of the old first half and the new second half, while the light of the truck leaves the car: python first8.py -> seg/001500.mp4 (pictures 1500-1551)"""
import subprocess,numpy as np,comp8 as C
W,H=1080,1920; a,b,x0,x1=1500,1552,1536,1551
p=subprocess.Popen(['ffmpeg','-v','error','-i','../parts/01500.mp4','-vf','crop=1074:1910:3:10,scale=1080:1920:flags=lanczos,eq=gamma=1.13','-frames:v',str(b-a),'-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE); o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','13','-g','30','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','seg/001500.tmp.mp4'],stdin=subprocess.PIPE)
for i in range(a,b):
    q=np.frombuffer(p.stdout.read(W*H*3),'u1').reshape(H,W,3).astype('f4')/255; k=float(np.clip((i-1518)/26,0,1)); k=k*k*(3-2*k); q=q**(1+.30*k)*(1-.10*k)                            # his eyes lose the white light of the truck
    u=float(np.clip((i-x0)/(x1-x0),0,1)); u=u*u*(3-2*u)
    if u>0: n=C.frame(i).astype('f4')/255; q=((q**2.2)*(1-u)+(n**2.2)*u)**(1/2.2)
    o.stdin.write((q.clip(0,1)*255+.5).astype('u1').tobytes())
o.stdin.close(); o.wait(); import os; os.replace('seg/001500.tmp.mp4','seg/001500.mp4'); print('ok')
