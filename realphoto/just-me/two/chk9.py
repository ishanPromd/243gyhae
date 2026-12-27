import subprocess,numpy as np,act9 as A
sr=48000; x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','snd9t.wav','-f','f32le','-ac','2','-ar','48000','-'],stdout=subprocess.PIPE).stdout,'f4').reshape(-1,2); print('length',len(x)/sr,'peak dB',20*np.log10(np.abs(x).max()).round(2))
P=((54.8,71.5,0.),(88.8,101.6,17.15),(115.8,142.25,30.4))
import re; s=open('mix9.py').read(); m=re.search(r'PARTS=.*',s); print(m.group(0)[:160])
def vt(F):
    for a,b,o in P:
        if a<=F<=b: return o+F-a
def bands(F,d,B=((30,120),(120,400),(400,1200),(1200,3000),(3000,6000),(6000,14000))):
    i=int(vt(F)*sr); y=x[i:i+int(d*sr)]; X=np.abs(np.fft.rfft(y*np.hanning(len(y))[:,None],axis=0))**2; f=np.fft.rfftfreq(len(y),1/sr); return [round(10*np.log10(X[(f>=a)&(f<b)].sum()/len(y)**2*8+1e-12).item(),1) for a,b in B]
for n,F,d in (('appear before',63.2,.4),('appear',63.72,.5),('land before',117.5,.4),('land',A.LAND-.03,.4),('H1',A.HIT1-.02,.35),('H2',A.HIT2-.02,.35),('H3',A.HIT3-.02,.5),('drop before',A.DROP-.2,.18),('drop tong',A.DROP,.25),('tang',A.DROP+.42,.2),('tang2',A.DROP+.71,.2),('after',A.DROP+1.3,.1),('click',A.CLICK-.01,.12),('end-',A.CUT-.5,.4),('cut+',A.CUT+.05,.4)): print(f'{n:14}',bands(F,d))
# left-right of drop
for n,F,d in (('drop',A.DROP,.3),('throw',A.THROW,.3),('h1',A.HIT1,.3)): i=int(vt(F)*sr); y=x[i:i+int(d*sr)]; print(n,'L-R dB',round(20*np.log10(np.sqrt((y[:,0]**2).mean()/(y[:,1]**2).mean())),1))
