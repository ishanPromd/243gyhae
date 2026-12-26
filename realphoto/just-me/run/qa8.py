"""checks the finished film: python qa8.py film.mp4 -> number of pictures, repeated pictures, dark stretches, sudden jumps"""
import sys,subprocess,numpy as np
f=sys.argv[1]; w,h=108,192; p=subprocess.Popen(['ffmpeg','-v','error','-i',f,'-an','-vf',f'scale={w}:{h}','-pix_fmt','rgb24','-f','rawvideo','-'],stdout=subprocess.PIPE); P=[]
while len(b:=p.stdout.read(w*h*3))==w*h*3: P.append(np.frombuffer(b,'u1').reshape(h,w,3).astype('f4'))
P=np.array(P); n=len(P); d=np.abs(np.diff(P,axis=0)).mean((1,2,3)); m=P.mean((1,2,3)); print('pictures',n,'seconds',round(n/30,2))
print('repeated',[i+1 for i in np.where(d<.02)[0]][:60]); print('dark (<2)',[i for i in np.where(m<2)[0]][:5],int((m<2).sum()))
med=np.array([np.median(np.r_[d[max(0,i-6):i],d[i+1:i+7]]) for i in range(len(d))]); j=[(i+1,round(float(d[i]),1),round(float(med[i]),1)) for i in range(len(d)) if d[i]>4*med[i]+4]; print('jumps',j)
fl=[(i+1,round(float(m[i]-(m[i-1]+m[i+1])/2),1)) for i in range(1,n-1) if abs(m[i]-(m[i-1]+m[i+1])/2)>2.5]; print('single flashes',fl[:60])
