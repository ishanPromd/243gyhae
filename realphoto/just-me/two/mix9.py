"""all sounds to one track, then the three pieces of the short test: python mix9.py LIBDIR KEMAR OUTBASE"""
import sys,os,types,glob,numpy as np
from scipy.io import wavfile
LIB,KEM_,OUT_=sys.argv[1:4]; import act9 as P; T00=54.; P.DUR=P.L_(P.CUT+2.95); T0=P.X0-T00; M=types.SimpleNamespace(DUR=P.DUR+T0+.2,AT={}); src=open(os.environ['A3']).read(); sys.argv=['x',LIB,'-',KEM_]; exec(src[src.index('import os, subprocess'):src.index('# ---------------- listener')].replace('import motion as M','')); t=t+T00
W_='/dev/shm/b9'; KS=[os.path.basename(f)[:-6] for f in sorted(glob.glob(W_+'/*.2.npy'))]; v=np.load(W_+'/voice.npz'); act=(np.abs(v['me'])+np.abs(v['ni']))>2e-3
TR=dict(truck=-2.5,steps=0,pipe=0,score=0,steel=0,nina=0,me=0,hit=.8,grab=0,behind=0,belt=7,rain=0,dread=0,heart=0,breath=0,hands=0,hazard=0); [TR.__setitem__(k_,float(v_)) for k_,v_ in (q.split('=') for q in os.environ.get('TR','').split(',') if q)]
g=np.convolve(act[::480].astype(float),np.ones(31)/31,'same').repeat(480)[:n]; g=np.pad(g,(0,n-len(g)),'edge'); vk=(1-.26*np.clip(g*2,0,1))[:,None].astype('f4'); del v,act
C=P.CUT; ip=lambda x,y_:np.interp(t,x,y_)[:,None].astype('f4'); mix=np.zeros((n,2),'f4'); m6=np.zeros((n,6),'f4'); hx=np.zeros((n,2),'f4'); h6=np.zeros((n,6),'f4'); lev={}; sd={}; HB_=('hit','grab')
S10=lambda x:np.array([20*np.log10(rms(x[int(i*.1*SR):int((i+1)*.1*SR)])+1e-6) for i in range(int(len(x)/SR*10))],'f4')
for k in KS:                                                                          # one kind of sound after the other: little memory
    q=ip([C-.01,C+.01],[1,.16]) if k=='rain' else ip([C-.01,C+.02,C+2.0],[1,.62,0]) if k=='dread' else np.float32(1) if k=='nina' else ip([C-.010,C+.008],[1,0]); q=q*np.float32(db(TR.get(k,0)))
    if k=='score': q=q*ip([P.HIT1,P.HIT1+1.2],[1,1.45])                                  # the horns must be felt under the fight
    if k in ('hit','dread','rain','grab','heart','breath','score','behind'): e_=.24 if k in ('hit','grab') else .45; q=q*(ip([P.DROP-.16,P.DROP-.03,P.DROP+.44,P.DROP+.52],[1,e_,e_,1]) if k=='hit' else ip([P.DROP-.16,P.DROP-.03,P.DROP+.85,P.DROP+1.35],[1,e_,e_,1]))              # for a moment the storm lets us hear the steel fall on the road out there
    if k in ('steel','steps','breath','rain','heart','hands','dread','hazard','truck','wiper','behind','score'): q=q*vk
    x=np.load(f'{W_}/{k}.2.npy').astype('f4')*q; mix+=x*(k not in HB_); hx+=x*(k in HB_); sd[k]=np.stack([S10(x[:,0]),S10(x[:,1])]); lev[k]=round(20*np.log10(rms(x)+1e-9),1); x=np.load(f'{W_}/{k}.6.npy').astype('f4'); x*=q; m6+=x*(k not in HB_); h6+=x*(k in HB_); del x
# the blows are pressed against their own ceiling, each one higher than the one before; everything else makes room for a moment
G0=db(-7.6); HT=[(P.LAND,1.5,.62,3.),(P.HIT1,1.9,.60,3.5),(P.HIT2,2.6,.82,4.5),(P.HIT3,3.6,1.15,7.),(P.GLV1,1.4,.60,2.),(P.GRABF,2.9,1.0,5.5),(P.PULL1,1.9,.85,3.),(P.PULL2,1.9,.85,3.)]; q=[P.LAND-1]; dr=[1.4]; ce=[.62]; du=np.zeros(n,'f4')
for f,a,c,w in HT: q+=[f-.03,f-.012]; dr+=[dr[-1],a]; ce+=[ce[-1],c]; e=t-f; du=np.maximum(du,np.where((e>-.012),np.exp(-np.maximum(e-.10,0)/.16),0)*w)
D_=np.interp(t,q,dr)[:,None]*G0; C_=np.interp(t,q,ce)[:,None]; duck=(10**(-du/20))[:,None].astype('f4'); print('blows before',{k:round(float(np.abs(hx[int((f-T00)*SR)-900:int((f-T00)*SR)+4800]*G0).max()),2) for k,f in (('land',P.LAND),('h1',P.HIT1),('h2',P.HIT2),('h3',P.HIT3),('grab',P.GRABF))})
hx=filt(hx,30,'high',2); mix=(mix*duck+(C_*np.tanh(hx*D_/C_)/G0).astype('f4')); m6=m6*duck+(C_*np.tanh(h6*D_/C_)/G0).astype('f4'); del hx,h6
mix=filt(mix,30,'high',2); np.savez_compressed(OUT_+'_side.npz',**sd,mix=np.stack([S10(mix[:,0]),S10(mix[:,1])]))
PARTS=[(float(os.environ.get("S0","54.8")),71.50),(88.80,102.0),(115.80,P.CUT+2.35)]; GAP=.45; fi,fo=.35,.40; tot=sum(b-a for a,b in PARTS)+GAP*2; N=int(round(tot*SR)); Y,Y6=np.zeros((N,2)),np.zeros((N,6)); p=0.; at=[]
for a,b in PARTS:
    i0=int((a-T00)*SR); m_=int((b-a)*SR); sg=float(db({0:4.5,1:3.5}.get(len(at),0.))); w=sg*np.interp(np.arange(m_)/SR,[0,fi,b-a-fo,b-a],[0,1,1,0])[:,None]; j=int(p*SR); Y[j:j+m_]+=mix[i0:i0+m_]*w; Y6[j:j+m_]+=m6[i0:i0+m_]*w; at.append((round(p,3),a,b)); p+=b-a+GAP
LU=float(os.environ.get('LU','-15.5')); g=1.
for _ in range(7): y=limit(Y*g,db(-1.2)); g*=db(min(LU-loudness(y),6))
y=limit(Y*g,db(-1.2)); z=limit(Y6*g*db(-3),db(-3.)); wavfile.write(OUT_+'.wav',SR,(np.clip(y,-1,1)*32767).astype('<i2')); wavfile.write(OUT_+'_51.wav',SR,(np.clip(z,-1,1)*32767).astype('<i2'))
print('LUFS',round(loudness(y),2),'parts',[(q,round(loudness(y[int(q[0]*SR):int((q[0]+q[2]-q[1])*SR)]),1)) for q in at],'gain',round(20*np.log10(g),1),'six',np.abs(z).max(0).round(2)); print(lev)
