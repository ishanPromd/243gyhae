import numpy as np,sys
from scipy.io import wavfile
sr,y=wavfile.read(sys.argv[1]); y=y/32768.; T=lambda F:26.2+F-115.8
def L(F,w=.12,o=0): i=int((T(F)+o)*sr); x=y[i:i+int(w*sr)]; return round(10*np.log10((x**2).mean()+1e-9),1)
def md(F,w=.2): i=int(T(F)*sr); x=y[i:i+int(w*sr)].mean(1); X=np.abs(np.fft.rfft(x))**2; f=np.fft.rfftfreq(len(x),1/sr); return round(10*np.log10(X[(f>400)&(f<6000)].sum()*2/len(x)**2+1e-12),1)
for n,F in (('land',116.6),('hit1',118.3),('hit2',121.0),('hit3',125.1),('rest',125.72),('click',128.5),('grab',134.35),('pull1',134.62),('pull2',135.4),('cut',136.1)): print('%-6s before %6.1f at %6.1f after %6.1f on a phone speaker %6.1f'%(n,L(F,.3,-.35),L(F,.15,-.01),L(F,.3,.15),md(F)))
print('screams',[max(L(a+q,.3) for q in np.arange(0,1.6,.1)) for a in (118.7,121.3,123.0,126.1,136.2)])
