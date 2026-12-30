"""audiokit: frame-accurate sound mix at 48 kHz (1 frame at 24 fps = 2000 samples).
    from audiokit import *
    init(432,'raw_dir'); bed_('484190',[(0,-36),(150,-36),(152,-90)]); put(24,clip('123',0,.2),-6,10,'123','cut lands'); master('mix.wav','cue_sheet.csv',silent=[(150,168)])
Files in raw_dir are <id>.mp3. Synthetic helpers need no files: tick foot thud chirp noise.
"""
import csv,subprocess,os,numpy as np
SR=48000;FPS=24;rg=np.random.default_rng(4);mix=bed=None;LOG=[];_c={};RAW='.'
def init(frames,raw='.'):
    global mix,bed,RAW
    RAW=raw;mix=np.zeros((frames*2000,2));bed=np.zeros((frames*2000,2));LOG.clear()
def load(i):
    if i not in _c:_c[i]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{RAW}/{i}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
    return _c[i]
def bp(x,lo=0,hi=24000,soft=.25):
    S=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);g=np.ones(len(f))
    if lo:g*=1/(1+(lo/np.maximum(f,1))**4)
    if hi<24000:g*=1/(1+(f/hi)**4)
    return np.fft.irfft(S*g,len(x))
def fades(x,a=.003,b=.012):
    x=x.copy();a=max(1,int(a*SR));b=max(1,int(b*SR));a=min(a,len(x)//2);b=min(b,len(x)//2);x[:a]*=np.linspace(0,1,a);x[-b:]*=np.linspace(1,0,b)**1.5;return x
def clip(i,t0=0,t1=None,pitch=1,lo=0,hi=24000,drive=0,fi=.003,fo=.012,dur=None):
    """slice, varispeed (pitch may be a list = curve), filter, drive, fades, peak 1"""
    x=load(i)[int(t0*SR):None if t1 is None else int(t1*SR)]
    P=np.atleast_1d(pitch).astype(float)
    if len(P)>1 or P[0]!=1:
        n=int(dur*SR) if dur else int(len(x)/P.mean());r=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(P)),P);pos=np.cumsum(r);pos=pos[pos<len(x)-2];x=np.interp(pos,np.arange(len(x)),x)
    elif dur:x=x[:int(dur*SR)]
    if lo or hi<24000:x=bp(x,lo,hi)
    x=x/(abs(x).max()+1e-9)
    if drive:x=np.tanh(x*drive)/np.tanh(drive)
    x=fades(x,fi,fo);return x/(abs(x).max()+1e-9)
def put(f,x,db,pan=0,aid='X',why='',end=None):
    """pan -35..35 per cent; end = last frame allowed (hard stop with 4 ms fade)"""
    s=int(round(f*2000));x=x[:len(mix)-s]
    if end is not None:x=fades(x[:max(1,int((end-f)*2000))],.0005,.006)
    p=pan/100;L_,R_=np.cos((1+p)*np.pi/4)*2**.5,np.sin((1+p)*np.pi/4)*2**.5;g=10**(db/20);mix[s:s+len(x),0]+=x*g*L_;mix[s:s+len(x),1]+=x*g*R_
    LOG.append((round(f,2),f'{f/FPS:.3f}',s,aid,db,pan,why))
def noise(d,lo,hi,dec):
    n=int(d*SR);return bp(rg.normal(size=n+4000),lo,hi)[2000:2000+n]*np.exp(-np.arange(n)/SR/dec)
def tick(f0=1900):
    t=np.arange(int(.045*SR))/SR;x=np.sin(2*np.pi*f0*t*(1-1.5*t))*np.exp(-t/.007)+.35*noise(.045,1500,7000,.004);return x/abs(x).max()
def foot():
    t=np.arange(int(.11*SR))/SR;x=noise(.11,450,2600,.016)*.9;x/=abs(x).max();x+=.55*np.sin(2*np.pi*(150-500*t)*t)*np.exp(-t/.025);x[int(.018*SR):]+=.45*noise(.11,900,3800,.012)[:len(x)-int(.018*SR)];return fades(x/abs(x).max(),.001,.02)
def thud():
    t=np.arange(int(.3*SR))/SR;x=np.sin(2*np.pi*(95-90*t)*t)*np.exp(-t/.07)+.25*noise(.3,200,1500,.015);return fades(np.tanh(1.8*x/abs(x).max()),.001,.03)
def chirp():
    o=[]
    for a in(0,1,0):
        t=np.arange(int(.06*SR))/SR;o+=[np.sin(2*np.pi*((3300+500*a)*t+9000*t*t))*np.sin(np.pi*t/.06)**2,np.zeros(int(.045*SR))]
    return np.concatenate(o)
def auto(x,K_):
    t=np.arange(len(x))/2000;f,g=zip(*K_);return x*10**(np.interp(t,f,g)/20)
def mid(x,amt,lo=190,hi=1500,d=9):
    """harmonics of a low hit, so that a phone speaker can play it"""
    h=bp(np.tanh(d*x)+.35*np.abs(np.tanh(d*x)),lo,hi);h/=abs(h).max()+1e-9;h*=np.abs(x)**.35*np.exp(-np.arange(len(x))/SR/.16);y=x*.62+amt*h/(abs(h).max()+1e-9);y=fades(y,.001,.03);return y/abs(y).max()

def bed_(i,keys,lo=200,hi=7000,why='ambience bed'):
    """loop a file under the scene; keys = (frame, rms dB); -90 = off"""
    x=bp(np.resize(load(i),len(bed)),lo,hi);x/=np.sqrt(np.mean(x**2))+1e-9;bed[:]+=auto(x,keys)[:,None];LOG.append((0,'0.000',0,i,keys[0][1],0,why))
def write(p,y):subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',p],input=y.astype(np.float32).tobytes(),check=True)
def lufs(p):
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[1];v=lambda k:float(r.split(k)[1].split()[0]);return v('I:'),v('LRA:'),v('Peak:')
def limit(y,ceil=10**(-2.4/20)):
    p=np.abs(y).max(1);w=240;q=np.lib.stride_tricks.sliding_window_view(np.pad(p,(w,w)),2*w+1).max(1);g=np.minimum(1,ceil/np.maximum(q,1e-9));k=np.hanning(2*w+1);k/=k.sum();g=np.convolve(np.pad(g,(w,w),mode='edge'),k,'valid');return y*g[:,None]
def master(out,cues=None,silent=(),target=-14):
    x=bed+mix
    for a,b in silent:x[int(a*2000):int(b*2000)]=0
    x[-900:]*=np.linspace(1,0,900)[:,None];raw=out+'.raw.wav';g=1.
    for _ in range(8):
        write(raw,limit(x*g));I,LRA,TP=lufs(raw)
        if abs(I-target)<.15:break
        g*=10**((target-I)/20)
    os.replace(raw,out);print('LUFS',I,'LRA',LRA,'true peak',TP)
    if cues:
        with open(cues,'w',newline='') as f:q=csv.writer(f);q.writerow('frame,time_s,sample_48k,asset,gain_db,pan_pct,visible_cause'.split(','));q.writerows(sorted(LOG,key=lambda r:r[0]))
