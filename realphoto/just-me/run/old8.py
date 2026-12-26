"""the sound of the first half (0-62 s) again, from fresh sound files, in stereo and for six speakers. python old8.py OUT.npz"""
import sys,os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); F6=os.path.join(HERE,'../film'); LIB=os.path.join(HERE,'snd8/lib'); out=sys.argv[1]; TD=62.
A3='../../../blender/vacuum-3am/audio3d.py'; os.environ['A3']=A3; s=open(F6+'/snd6.py').read(); s=s[:s.index("G_=dict(car=0,ear=0")]
s=s.replace("HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE);","HERE=%r; sys.path.insert(0,HERE);"%F6).replace("M=types.SimpleNamespace(DUR=T.DUR,AT={})","M=types.SimpleNamespace(DUR=%r,AT={})"%TD)
s=s.replace("Z=lambda:np.zeros(n);","""_ld=load; _nz=np.random.default_rng(1).normal(size=(SR*190,2)).astype('<f4')*1e-7; FREE=set()
def load(k,*a):
    if os.path.exists(os.path.join(SFX_,k+'.mp3')): return _ld(k,*a)
    FREE.add(k); return _nz if a and a[0] is False else _nz[:,0]
Z=lambda:np.zeros(n);""",1)
s=s.replace("S_={k[:-4]:","class _D(dict):\n    def __missing__(q,k): FREE.add(k); return _nz[:,0]\nS_=_D({k[:-4]:",1).replace("not in('roof.mp3','drips.mp3','rain.mp3','coat.mp3','drone.mp3')}","not in('roof.mp3','drips.mp3','rain.mp3','coat.mp3','drone.mp3','truckidle.mp3','evaway.mp3','rain_asphalt.mp3','rain_leaves.mp3')})",1)
s=s.replace("BUS[k]=np.memmap(f'{_BD}/{k}.f32','<f4','w+',shape=(n,2))","BUS[k]=np.zeros((n,2),'f4')").replace("os.makedirs(_BD,exist_ok=True)","BUS6={}; PL={}",1)
s=s.replace("bus(k)[a:a+m]+=y+wet*w*db(-.8*side*far)","v_=y+wet*w*db(-.8*side*far); bus(k)[a:a+m]+=v_; PL.setdefault(k,np.zeros((n,2),'f4'))[a:a+m]+=v_; six(k)[a:a+m]+=x[a:a+m,None]*pan51(np.broadcast_to(np.asarray(az,float),(m,))[:m] if np.ndim(az)==0 else np.asarray(az,float)[:m]); six(k)[a:a+m,4:6]+=.5*wet*w; six(k)[a:a+m,:2]+=.35*wet*w",1)
s=s.replace("from scipy.signal import oaconvolve as fftconvolve","""from scipy.signal import oaconvolve as fftconvolve
SPK=[(-30,0),(30,1),(0,2),(110,5),(-110,4)]
def six(k): return BUS6.setdefault(k,np.zeros((n,6),'f4'))
def pan51(az):
    S=sorted(SPK); A_=np.array([q[0] for q in S]+[S[0][0]+360.]); I=[q[1] for q in S]+[S[0][1]]; a=(az+110)%360-110; G_=np.zeros((len(a),6))
    for i in range(5): m=(a>=A_[i])&(a<=A_[i+1]); u=(a[m]-A_[i])/(A_[i+1]-A_[i])*np.pi/2; G_[m,I[i]]+=np.cos(u); G_[m,I[i+1]]+=np.sin(u)
    return G_""",1)
sys.argv=['x',LIB,os.path.join(HERE,'voices'),os.path.join(HERE,'kemar.npz'),'/dev/null.wav']; g={'__name__':'old','__file__':F6+'/snd6.py'}; exec(compile(s,'snd6','exec'),g)
B,B6,PL,n,filt,rms=[g[k] for k in ('BUS','BUS6','PL','n','filt','rms')]; keep={'truck','push','rattle','spray'}; S2={0:np.zeros((n,2)),1:np.zeros((n,2))}; S6={0:np.zeros((n,6)),1:np.zeros((n,6))}
for k in B:
    j=int(k in keep); S2[j]+=B[k]; d=B[k]-PL.get(k,0); s6=S6[j]
    if k in B6: s6+=B6[k]
    if np.abs(d).max()>1e-6:
        if k in ('me','other','heart','fear'): c=d.mean(1); s6[:,2]+=.8*c; s6[:,0]+=.35*c; s6[:,1]+=.35*c
        else: s6[:,:2]+=.8*d; s6[:,4:6]+=.6*d
        if k in ('push','dread','weight'): s6[:,3]+=.8*filt(d.mean(1),110,'low',2)
    a,b=int(1*48000),int(50*48000); print(k,'dB',round(20*np.log10(rms(B[k][a:b])+1e-9),1),'pass',round(20*np.log10(rms(B[k][50*48000:52*48000])+1e-9),1))
S2[0]=filt(S2[0],30,'high',2); S2[1]=filt(S2[1],30,'high',2); print('silent stand-ins (only used later than 51 s):',sorted(g['FREE'])); print('loudness of the first 51 s',g['loudness']((S2[0]+S2[1])[:int(51*48000)]),'peak',np.abs(S2[0]+S2[1])[:51*48000].max())
np.savez(out,rest=S2[0].astype('f4'),keep=S2[1].astype('f4'),rest6=S6[0].astype('f4'),keep6=S6[1].astype('f4'))
