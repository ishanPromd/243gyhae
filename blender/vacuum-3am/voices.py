"""Voice chain: raw takes -> hushed man, girlfriend on a phone speaker, vacuum on its small plastic speaker. Mono 48 kHz, loudness-matched.
python voices.py RAWDIR OUTDIR     RAWDIR holds m1 m2 m3 m4 (man), g1 g2 g3 g4 (girlfriend), v1 v2 v3 (vacuum) as .wav or .mp3.
To use other voices (ElevenLabs, a real actor) drop files with those names in RAWDIR, then put the printed lengths into LINES in motion.py."""
import sys,os,glob,subprocess,numpy as np,soundfile as sf,pyworld as pw
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
from scipy.ndimage import uniform_filter1d
T=sys.argv[1]; O=sys.argv[2]; SR=48000
bp=lambda x,f,k,o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),x)
def peq(x,f0,g,q):
    A=10**(g/40);w=2*np.pi*f0/SR;a=np.sin(w)/2/q;b=np.array([1+a*A,-2*np.cos(w),1-a*A]);c=np.array([1+a/A,-2*np.cos(w),1-a/A])
    from scipy.signal import lfilter; return lfilter(b/c[0],c/c[0],x)
def load(p):
    x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
    e=np.sqrt(uniform_filter1d(x**2,960)); on=np.where(e>.012*e.max()*3)[0]; a=max(0,on[0]-int(.03*SR)); b=min(len(x),on[-1]+int(.10*SR)); x=x[a:b].copy(); k=int(.01*SR); x[:k]*=np.linspace(0,1,k); x[-4*k:]*=np.linspace(1,0,4*k); return x
def comp(x,th,ratio,att=.004,rel=.09):
    e=np.abs(x); env=np.zeros_like(e); ca,cr=np.exp(-1/att/SR),np.exp(-1/rel/SR); v=0.
    for i,q in enumerate(e): v=max(q,(ca if q>v else cr)*v+(1-(ca if q>v else cr))*q); env[i]=v
    l=20*np.log10(env+1e-6); g=np.where(l>th,(th-l)*(1-1/ratio),0); return x*10**(g/20)
def norm(x,db=-20):
    e=uniform_filter1d(x**2,int(.05*SR)); act=e>e.max()*.02; return x*10**(db/20)/np.sqrt((x[act]**2).mean())
def whisper(x):
    y=x.astype(np.float64); f0,t=pw.harvest(y,SR,f0_floor=60,f0_ceil=350); sp=pw.cheaptrick(y,f0,t,SR); ap=np.ones_like(sp)*(1-1e-9)
    f=np.linspace(0,SR/2,sp.shape[1]); tilt=10**(np.interp(f,[0,300,700,2000,5000,9000,24000],[-14,-10,-3,3,5,2,-8])/10); return pw.synthesize(np.zeros_like(f0),sp*tilt,ap,SR)[:len(x)]
def man(x,mix):
    w=whisper(x); w=np.pad(w,(0,len(x)-len(w))); y=(1-mix)*norm(x)+mix*1.0*norm(w)
    y=bp(y,85,'high'); y=peq(y,200,1.5,.8); y=peq(y,3200,2.5,.9); y=peq(y,7200,-2.5,2.); y=comp(norm(y),-24,2.6); return norm(y)
def gal(x):
    y=bp(bp(norm(x),260,'high',3),5200,'low',4); y=peq(y,900,2.5,1.); y=peq(y,2700,4,1.1); y=comp(norm(y),-22,3.); y=np.tanh(y*3.2)/3.2; return norm(bp(y,6000,'low',3))
def vac(x):
    y=bp(bp(norm(x),330,'high',3),6500,'low',3); y=peq(y,1300,4,1.6); y=peq(y,3400,4,2.)
    k=int(.012*SR); ir=np.zeros(k); ir[0]=1; ir[int(.0011*SR)]=.45; ir[int(.0023*SR)]=-.28; ir[int(.0052*SR)]=.16; y=fftconvolve(y,ir)[:len(x)]          # plastic shell
    y=comp(norm(y),-20,3.); return norm(np.tanh(y*2.6)/2.6)
KEYS=['m1','m2','m3','m4','g1','g2','g3','g4','v1','v2','v3']
for k in KEYS:
    x=load(sorted(glob.glob(f'{T}/{k}.*'))[0]); y=man(x,{'m1':.40,'m2':.42,'m3':.62,'m4':.62}[k]) if k[0]=='m' else gal(x) if k[0]=='g' else vac(x)
    sf.write(f'{O}/{k}.wav',y,SR,subtype='PCM_16'); print(k,round(len(y)/SR,2),'peak',round(20*np.log10(np.abs(y).max()),1))
