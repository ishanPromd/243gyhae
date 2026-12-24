# python sound.py SFXDIR -> snd.wav
import sys
import subprocess,numpy as np; from scipy.io import wavfile; from scipy.signal import butter,sosfilt
SR=48000; D=10.; n=int(D*SR); db=lambda x:10**(x/20)
def ld(k): a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{sys.argv[1]}/{k}.mp3','-f','f32le','-ac','2','-ar',str(SR),'-'],capture_output=True).stdout,'f4').reshape(-1,2).astype(float); return a
F=lambda x,f,t='low',o=2: sosfilt(butter(o,f,t,fs=SR,output='sos'),x,axis=0)
nm=lambda a:a/np.abs(a).max(); env=lambda a,i,o:a*np.minimum(1,np.arange(len(a))/(i*SR+1))[:,None]*np.minimum(1,np.arange(len(a))[::-1]/(o*SR+1))[:,None]
M=np.zeros((n,2))
def add(a,t,g,pan=0.):
    i=int(t*SR); a=a[:max(0,n-i)]; M[i:i+len(a)]+=a*db(g)*np.array([np.sqrt((1-pan)/2),np.sqrt((1+pan)/2)])*1.41
def room(a,wet=.35,T=1.8):
    r=np.random.default_rng(5); L=int(T*SR); h=F(r.normal(size=(L,2))*np.exp(-np.arange(L)/SR*6.9/T)[:,None],2600); h/=np.sqrt((h**2).sum(0)); N=len(a)+L; return np.concatenate([a,np.zeros((L,2))])*(1-wet)+np.fft.irfft(np.fft.rfft(a,N,axis=0)*np.fft.rfft(h,N,axis=0),N,axis=0)*wet
w=ld('wind'); w=w[int(20*SR):int(20*SR)+n]; w=w/np.sqrt((w**2).mean()); t=np.arange(n)/SR; swell=np.interp(t,[0,2,3.3,4.6,6.3,6.5,7.05,7.2,10],[-33,-32,-31,-29,-27,-36,-36,-27,-25]); M+=w*db(1)**1*(10**(swell/20))[:,None]
ck=nm(ld('clunk')); bm=nm(ld('boom')); bz=ld('buzz'); bz=nm(bz)
for i,(at,g,lp,p) in enumerate(((2.2,-21,1400,-.15),(3.3,-17,2200,-.3),(4.5,-13,3800,.2),(6.35,-7,9000,0))):         # each lamp drops out nearer
    add(room(F(np.interp(np.arange(int(len(ck)*1.6))/1.6,np.arange(len(ck)),ck[:,0])[:,None].repeat(2,1),lp),.5-.09*i),at,g,p); add(room(F(bm,170+40*i),.3),at+.01,[-19,-15,-11,-7][i])
for a,b,g in ((3.42,.15,-24),(4.66,.16,-20),(5.75,.1,-18),(6.02,.12,-17),(7.04,.14,-9)): add(env(bz[int(.3*SR):int((.3+b)*SR)],.004,.02),a,g)
hm=ld('tube'); hm=hm[int(10*SR):int(16.35*SR)]; hm=hm/np.sqrt((hm**2).mean()); add(env(F(hm,[90,3000],'band'),.4,.01),0,-41)
bo=ld('bowed'); bo=bo/np.sqrt((bo**2).mean()); s=bo[int(6*SR):int(12.35*SR)]; s=s*np.interp(np.arange(len(s))/SR,[0,2.2,3.3,4.5,6.35],[0,.10,.22,.45,1.])[:,None]; add(env(s,.5,.02),0,-19)
br=nm(ld('braam')); add(env(br[:int(2.9*SR)],.002,1.6),7.05,-7); su=nm(ld('suck')); e=int(np.argmax(np.abs(su).max(1))); su=su[max(0,e-int(1.2*SR)):e]; add(env(su,.3,.004),7.05-len(su)/SR,-14)
gs=nm(ld('gasp')); g1=gs[int(.385*SR):int(.62*SR)]; add(env(nm(g1),.01,.06),4.93,-17); add(env(nm(g1),.006,.06),7.17,-8)
pn=ld('panic')
for i,(a,b) in enumerate(((.63,1.08),(1.66,2.10),(2.68,3.12),(3.88,4.40))): q=pn[int(a*SR):int(b*SR)]; add(env(q/np.sqrt((q**2).mean()),.04,.1),7.85+i*.56,-25)
sc=nm(ld('scuff')); [add(env(sc[int(.1*SR):int(.4*SR)],.005,.1),7.14+d,-15) for d in (.34,.60,.86)]
hb=ld('heart'); pk=int(np.argmax(np.abs(hb[:int(3*SR)]).max(1))); b1=nm(hb[max(0,pk-int(.05*SR)):pk+int(.34*SR)]); tt=7.32
while tt<9.9: add(env(F(b1,900),.004,.08),tt,-9); tt+=.40+.0*tt
M*=np.minimum(1,(n-np.arange(n))/(.12*SR))[:,None]; wavfile.write('snd.wav',SR,(M/np.abs(M).max()*.89*32767).astype('<i2'))
