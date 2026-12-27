"""all sounds to one track, then the three pieces of the short test: python mix9.py LIBDIR KEMAR OUTBASE"""
import sys,os,types,glob,numpy as np
from scipy.io import wavfile
LIB,KEM_,OUT_=sys.argv[1:4]; import act9 as P; T00=57.; P.DUR=P.L_(139.2); T0=P.X0-T00; M=types.SimpleNamespace(DUR=P.DUR+T0+.2,AT={}); src=open(os.environ['A3']).read(); sys.argv=['x',LIB,'-',KEM_]; exec(src[src.index('import os, subprocess'):src.index('# ---------------- listener')].replace('import motion as M','')); t=t+T00
W_='/dev/shm/b9'; KS=[os.path.basename(f)[:-6] for f in sorted(glob.glob(W_+'/*.2.npy'))]; v=np.load(W_+'/voice.npz'); act=(np.abs(v['me'])+np.abs(v['ni']))>2e-3
TR=dict(truck=0,steps=4,steel=0,nina=0,me=0,hit=0,grab=0,behind=0,belt=0,rain=0,dread=0,heart=0,breath=0,hands=0,hazard=0); [TR.__setitem__(k_,float(v_)) for k_,v_ in (q.split('=') for q in os.environ.get('TR','').split(',') if q)]
g=np.convolve(act[::480].astype(float),np.ones(31)/31,'same').repeat(480)[:n]; g=np.pad(g,(0,n-len(g)),'edge'); vk=(1-.26*np.clip(g*2,0,1))[:,None].astype('f4'); del v,act
C=P.CUT; ip=lambda x,y_:np.interp(t,x,y_)[:,None].astype('f4'); mix=np.zeros((n,2),'f4'); m6=np.zeros((n,6),'f4'); lev={}; sd={}
S10=lambda x:np.array([20*np.log10(rms(x[int(i*.1*SR):int((i+1)*.1*SR)])+1e-6) for i in range(int(len(x)/SR*10))],'f4')
for k in KS:                                                                          # one kind of sound after the other: little memory
    q=ip([C-.01,C+.01],[1,.16]) if k=='rain' else ip([C-.01,C+.02,C+2.4],[1,.62,0]) if k=='dread' else np.float32(1) if k=='nina' else ip([C-.010,C+.008],[1,0]); q=q*np.float32(db(TR.get(k,0)))
    if k in ('steel','steps','breath','rain','heart','hands','dread','hazard','truck','wiper','behind'): q=q*vk
    x=np.load(f'{W_}/{k}.2.npy').astype('f4')*q; mix+=x; sd[k]=np.stack([S10(x[:,0]),S10(x[:,1])]); lev[k]=round(20*np.log10(rms(x)+1e-9),1); x=np.load(f'{W_}/{k}.6.npy').astype('f4'); x*=q; m6+=x; del x
mix=filt(mix,30,'high',2); np.savez_compressed(OUT_+'_side.npz',**sd,mix=np.stack([S10(mix[:,0]),S10(mix[:,1])]))
PARTS=[(float(os.environ.get("S0","59.4")),71.50),(88.80,102.0),(115.80,138.45)]; GAP=.45; fi,fo=.35,.40; tot=sum(b-a for a,b in PARTS)+GAP*2; N=int(round(tot*SR)); Y,Y6=np.zeros((N,2)),np.zeros((N,6)); p=0.; at=[]
for a,b in PARTS:
    i0=int((a-T00)*SR); m_=int((b-a)*SR); sg=float(db({0:3.,1:2.}.get(len(at),0.))); w=sg*np.interp(np.arange(m_)/SR,[0,fi,b-a-fo,b-a],[0,1,1,0])[:,None]; j=int(p*SR); Y[j:j+m_]+=mix[i0:i0+m_]*w; Y6[j:j+m_]+=m6[i0:i0+m_]*w; at.append((round(p,3),a,b)); p+=b-a+GAP
LU=float(os.environ.get('LU','-15.5')); g=1.
for _ in range(7): y=limit(Y*g,db(-1.2)); g*=db(min(LU-loudness(y),6))
y=limit(Y*g,db(-1.2)); z=limit(Y6*g*db(-3),db(-3.)); wavfile.write(OUT_+'.wav',SR,(np.clip(y,-1,1)*32767).astype('<i2')); wavfile.write(OUT_+'_51.wav',SR,(np.clip(z,-1,1)*32767).astype('<i2'))
print('LUFS',round(loudness(y),2),'parts',[(q,round(loudness(y[int(q[0]*SR):int((q[0]+q[2]-q[1])*SR)]),1)) for q in at],'gain',round(20*np.log10(g),1),'six',np.abs(z).max(0).round(2)); print(lev)
