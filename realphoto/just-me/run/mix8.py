"""3D sound of the run: every sound hangs on a real point of the scene and is heard from where his eyes are, turned with his head.
python snd7.py LIBDIR - KEMAR.npz OUTBASE -> OUTBASE.wav (headphones/phones), OUTBASE_51.wav (six speakers), OUTBASE_side.npz (for the check)"""
import sys,os,types,math,subprocess,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import act8 as P; from act8 import ease,ss
LIB,_,KEM_,OUT_=sys.argv[1:5]; T00=50.; T0=P.X0-T00; M=types.SimpleNamespace(DUR=P.DUR+T0+.2,AT={}); src=open(os.environ['A3']).read(); sys.argv=['x',LIB,'-',KEM_]; exec(src[src.index('import os, subprocess'):src.index('Q = np.arange(0')].replace('import motion as M','')); from scipy.signal import oaconvolve; t=t-T0; _add=add; L_=P.L_; B=P.B
def add(bus,at,s,g=1.): _add(bus,at+T0,s,g)
Z=lambda:np.zeros(n); lv=lambda x,d=-20:x*db(d)/(rms(x[np.abs(x)>.02*np.abs(x).max()])+1e-9); nm=lambda x:x/(np.abs(x).max()+1e-9)
# ---- his head: position and direction for every moment ----

import glob
CK=float(os.environ.get('CK','-1.5')); W_='/dev/shm/b8'; BUS={os.path.basename(f)[:-6]:np.load(f).astype('f4') for f in sorted(glob.glob(W_+'/*.2.npy'))}; BUS6={k:np.load(f'{W_}/{k}.6.npy').astype('f4') for k in BUS}; v=np.load(W_+'/voice.npz'); me,ni=v['me'].astype(float),v['ni'].astype(float)
TR=dict(driver=-.5,nina=0,other=-1,me=0,car=-9.5,survey=1.5); duck=env([(-50,0),(P.ASK-.05,0),(P.ASK+.10,-5.5),(P.YES+.62,-5.5),(P.YES+.85,0),(P.SURV-.1,0),(P.SURV+.2,-3.),(P.FIVE-.3,-4.),(P.FIVE-.15,-7),(P.FIVE+.75,-7),(P.AWAY+.3,-1),(P.SAW-.1,-1.5),(P.SAW+4,-2.5),(40,-2.5)])[:,None]          # he strains to hear what comes out of his car
vd_=np.clip(uniform_filter1d((np.abs(me)+np.abs(ni))>1e-4,int(.25*SR),mode='nearest').astype(float),0,1) if False else np.convolve(((np.abs(me)+np.abs(ni))>2e-3)[::480].astype(float),np.ones(31)/31,'same').repeat(480)[:n]; vd_=np.pad(vd_,(0,n-len(vd_)),'edge'); vk=(1-.22*np.clip(vd_*2,0,1)*(t<0))[:,None]
for k in ('feet','breath','rain','heart','cloth','dread','hazard','steps','truck'):
    if k in BUS: BUS[k]*=duck*vk; BUS6[k]*=duck*vk
ck=env([(-50,0),(P.BLOW1-.04,0),(P.BLOW1-.02,CK),(P.BLOW1+.55,CK),(P.BLOW1+1.1,0),(40,0)])[:,None]; BUS['bat']=BUS['bat']*ck; BUS6['bat']=BUS6['bat']*ck          # the windshield breaks: as hard as the jump on the hood
end=np.interp(t,[-T0,-T0+.02,P.BLACK-.012,P.BLACK+.006,40],[0,1,1,0,0])[:,None]
for k in BUS:
    if k!='dread': BUS[k]*=end; BUS6[k]*=end
fo=np.interp(t,[P.DUR-.35,P.DUR],[1,0])[:,None]; mix=sum(BUS[k]*db(TR.get(k,0)) for k in BUS)*fo; m6=sum(BUS6[k]*db(TR.get(k,0)) for k in BUS6)*fo; fd=env([(-50,1.2),(P.RUSH,1.2),(P.SLAM1,0),(2.5,0),(3.5,-1.5),(14.5,-2.),(17,0),(40,0)])[:,None]; mix=filt(mix,30,'high',2)*fd; m6=m6*fd
np.savez(OUT_+'_new.npz',mix=mix.astype('f4'),m6=m6.astype('f4'))
S10=lambda x,c:np.array([20*np.log10(rms(x[int(i*.1*SR):int((i+1)*.1*SR),c])+1e-6) for i in range(int(len(x)/SR*10))],'f4')
np.savez_compressed(OUT_+'_side.npz',**{k:np.stack([S10(BUS[k],0),S10(BUS[k],1)]) for k in BUS}); print('buses',{k:round(20*np.log10(rms(BUS[k])+1e-9),1) for k in BUS})
