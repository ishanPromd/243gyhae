"""picture of the sound: python look_s.py FILE.wav OUT.png A B"""
import sys,numpy as np,cv2; from scipy.io import wavfile; from scipy.signal import stft
f,o,a,b=sys.argv[1:5]; a,b=float(a),float(b); sr,x=wavfile.read(f); x=x[int(a*sr):int(b*sr)].astype('f4')/32768; m=x[:,:2].mean(1); n=4096; hop=max(480,int(len(m)/1500)); F,T,Z=stft(m,sr,nperseg=n,noverlap=n-hop); D=20*np.log10(np.abs(Z)+1e-7); fr=np.geomspace(30,16000,300); I=np.stack([np.interp(fr,F,D[:,i]) for i in range(D.shape[1])],1)[::-1]; I=np.clip((I+95)/70,0,1); I=cv2.applyColorMap((I*255).astype('u1'),cv2.COLORMAP_INFERNO); I=cv2.resize(I,(1500,360)); h=int(sr*.02); e=np.array([[np.abs(x[i:i+h,c]).max() for c in (0,1)] for i in range(0,len(x)-h,h)]); W=np.zeros((160,1500,3),'u1')
for i in range(1500): q=e[min(len(e)-1,int(i*len(e)/1500))]; W[80-int(78*q[0]):80,i]=(120,220,120); W[80:80+int(78*q[1]),i]=(220,160,90)
J=np.vstack([I,W]); st=max(1,round((b-a)/20))
for s in np.arange(np.ceil(a),b,st): p=int((s-a)/(b-a)*1500); J[:,p]=J[:,p]//2+60; cv2.putText(J,f'{s:.0f}',(p+2,14),0,.45,(255,255,255),1)
cv2.imwrite(o,J)
