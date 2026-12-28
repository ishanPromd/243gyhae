"""the whole film's sound: the finished opening (without the old truck) and the two new halves on one clock.
python mix10.py LIBDIR KEMAR OUTBASE -> OUTBASE.wav (headphones, phones), OUTBASE_51.wav (six speakers), OUTBASE_side.npz"""
import sys,os,types,glob,numpy as np
from scipy.io import wavfile
LIB,KEM_,OUT_=sys.argv[1:4]; import act9 as P,end9 as E; OT=P.OT; F0,F1=38.,E.END+.2; M=types.SimpleNamespace(DUR=F1-F0,AT={}); src=open(os.environ['A3']).read(); sys.argv=['x',LIB,'-',KEM_]; exec(src[src.index('import os, subprocess'):src.index('# ---------------- listener')].replace('import motion as M','')); t=t+F0
WA,WB=38.,86.; XA,XB=87.65,88.45                                                     # the second half takes over in a pause of the talk
KS=sorted({os.path.basename(f)[:-4] for d in ('sA','sB') for f in glob.glob(d+'/*.npz') if 'voice' not in f})
def bus(k,w):
    y=np.zeros((n,2 if w=='two' else 6),'f4')
    for d,W0,c in (('sA',WA,(1,0)),('sB',WB,(0,1))):
        f=f'{d}/{k}.npz'
        if not os.path.exists(f): continue
        z=np.load(f); x=z[w].astype('f4'); i=int(z['off'])+int(round((W0-F0)*SR)); m=min(len(x),n-i); g=np.interp(t[i:i+m],[XA,XB],c); g=np.sin(g*np.pi/2)[:,None].astype('f4'); y[i:i+m]+=x[:m]*g
    return y
TR=dict(truck=-2.5,steps=0,pipe=0,score=0,steel=0,nina=0,me=0,hit=.8,grab=0,behind=0,belt=7,rain=0,dread=0,heart=0,breath=0,hands=0,hazard=0,road=0,last=0,final=6,end=5); [TR.__setitem__(k_,float(v_)) for k_,v_ in (q.split('=') for q in os.environ.get('TR','').split(',') if q)]
v=bus('me','two').sum(1); v2=bus('nina','two').sum(1); act=(np.abs(v)+np.abs(v2))>4e-3; g=np.convolve(act[::480].astype(float),np.ones(31)/31,'same').repeat(480)[:n]; g=np.pad(g,(0,n-len(g)),'edge'); vk=(1-.26*np.clip(g*2,0,1))[:,None].astype('f4'); del v,v2,act
ip=lambda x,y_:np.interp(t,x,y_)[:,None].astype('f4'); mix=np.zeros((n,2),'f4'); m6=np.zeros((n,6),'f4'); hx=np.zeros((n,2),'f4'); h6=np.zeros((n,6),'f4'); lev={}; sd={}; HB_=('hit','grab','road','final')
S10=lambda x:np.array([20*np.log10(rms(x[int(i*.1*SR):int((i+1)*.1*SR)])+1e-6) for i in range(int(len(x)/SR*10))],'f4')
LEVEL=ip([38.,87.,90.,101.6,113.,117.3,170.],[db(q) for q in (4.5,4.5,3.5,3.5,2.,0.,0.)])                                          # the quiet part of the film stands a little nearer
SIL=ip([157.4,158.6,159.8,160.7,161.1,170.],[1.,.60,.18,.03,0.,0.])                                                        # everything goes away, only his heart stays
for k in KS:
    q=np.float32(1); q=q*np.float32(db(TR.get(k,0)))
    if k=='score': q=q*ip([P.HIT1,P.HIT1+1.2],[1,1.45])
    if k in ('hit','dread','rain','grab','heart','breath','score','behind'): e_=.24 if k in ('hit','grab') else .45; q=q*(ip([P.DROP-.16,P.DROP-.03,P.DROP+.44,P.DROP+.52],[1,e_,e_,1]) if k=='hit' else ip([P.DROP-.16,P.DROP-.03,P.DROP+.85,P.DROP+1.35],[1,e_,e_,1]))
    if k in ('steel','steps','breath','rain','heart','hands','dread','hazard','truck','wiper','behind','score'): q=q*(vk if k!='heart' else np.where(t[:,None]>157.5,1,vk).astype('f4'))
    if k not in ('heart','last','final','end'): q=q*SIL
    if k=='heart': q=q*ip([157.6,161.,162.4],[1.,1.25,1.5])                                                                    # and in the silence it is all that is left
    if k not in ('final','end'): q=q*ip([E.HIT-.012,E.HIT-.002],[1,0])
    x=bus(k,'two')*q; mix+=x*(k not in HB_); hx+=x*(k in HB_); sd[k]=np.stack([S10(x[:,0]),S10(x[:,1])]); lev[k]=round(20*np.log10(rms(x)+1e-9),1); x=bus(k,'six')*q; m6+=x*(k not in HB_); h6+=x*(k in HB_); del x
# the blows are pressed against their own ceiling, each one higher than the one before; everything else makes room for a moment
G0=db(-7.6); HT=[(P.LAND,1.5,.62,3.),(P.HIT1,1.9,.60,3.5),(P.HIT2,2.6,.82,4.5),(P.HIT3,3.6,1.15,7.),(P.GLV1,1.4,.60,2.),(P.GRABF,2.9,1.0,5.5),(P.PULL1,1.9,.85,3.),(P.PULL2,1.9,.85,3.),(E.DOOR,1.7,.75,2.),(E.FALL,1.8,.80,2.5),(E.SLIP,1.6,.65,1.),(E.LAND2,2.4,.95,4.5),(E.TOUCH,2.0,.75,4.),(E.HIT,5.0,1.75,0.)]; q=[P.LAND-1]; dr=[1.4]; ce=[.62]; du=np.zeros(n,'f4')
for f,a,c,w in HT: q+=[f-.03,f-.012]; dr+=[dr[-1],a]; ce+=[ce[-1],c]; e=t-f; du=np.maximum(du,np.where((e>-.012),np.exp(-np.maximum(e-.10,0)/.16),0)*w)
D_=np.interp(t,q,dr)[:,None]*G0; C_=np.interp(t,q,ce)[:,None]; duck=(10**(-du/20))[:,None].astype('f4')
print('blows before',{k:round(float(np.abs(hx[int((f-F0)*SR)-900:int((f-F0)*SR)+4800]*G0).max()),2) for k,f in (('land',P.LAND),('h1',P.HIT1),('h2',P.HIT2),('h3',P.HIT3),('grab',P.GRABF),('door',E.DOOR),('fall',E.FALL),('back',E.LAND2),('boots',E.TOUCH))})
hx=filt(hx,30,'high',2); mix=(mix*duck+(C_*np.tanh(hx*D_/C_)/G0).astype('f4'))*LEVEL; m6=(m6*duck+(C_*np.tanh(h6*D_/C_)/G0).astype('f4'))*LEVEL; del hx,h6
mix=filt(mix,30,'high',2)
# ---- the opening
o2=np.load('../n6/out/open2.npy'); o6=np.load('../n6/out/open6.npy'); T6=F1+OT; N=int(T6*SR); Y,Y6=np.zeros((N,2),'f4'),np.zeros((N,6),'f4'); u=np.arange(N)/SR; JA,JB=39.44+OT,40.0+OT; f_=lambda c:np.sin(np.pi/2*np.interp(u,[JA,JB],c))[:,None].astype('f4')
v_=lambda x,a,b:20*np.log10(np.sqrt((np.sort(np.square(x[int(a*SR):int(b*SR)]).mean(1))[int(-.35*(b-a)*SR):]).mean())+1e-9)
OG=float(os.environ.get('OG','99')); a_,b_=v_(o2,3.,44.),v_(mix,2.,13.); OG=b_-a_ if OG>90 else OG; print('loud part of the opening',round(a_,1),'of the first new part',round(b_,1),'-> opening',round(OG,1),'dB')
i0=int(round((F0+OT)*SR)); fn,fo=f_([0,1]),f_([1,0]); m=min(len(o2),N); Y[:m]+=o2[:m]*fo[:m]*db(OG); Y6[:m]+=o6[:m]*fo[:m]*db(OG); m=min(n,N-i0); Y[i0:i0+m]+=mix[:m]*fn[i0:i0+m]; Y6[i0:i0+m]+=m6[:m]*fn[i0:i0+m]; del mix,m6
S=int((E.END+OT)*SR); Y,Y6=Y[:S],Y6[:S]; Y[:int(.02*SR)]*=np.linspace(0,1,int(.02*SR))[:,None]
np.savez_compressed(OUT_+'_side.npz',**sd,mix=np.stack([S10(Y[:,0]),S10(Y[:,1])]))
LU=float(os.environ.get('LU','-15.5')); g=1.
for _ in range(6): y=limit(Y*g,db(-1.2)); g*=db(min(LU-loudness(y),6))
y=limit(Y*g,db(-1.2)); z=limit(Y6*g*db(-3),db(-3.)); wavfile.write(OUT_+'.wav',SR,(np.clip(y,-1,1)*32767).astype('<i2')); wavfile.write(OUT_+'_51.wav',SR,(np.clip(z,-1,1)*32767).astype('<i2'))
seg=((0,20),(20,46),(47,59),(75,96),(96,109),(123,148),(148,156),(156,168)); print('LUFS',round(loudness(y),2),'parts (film seconds)',[(a,b,round(loudness(y[int(a*SR):int(b*SR)]),1)) for a,b in seg],'gain',round(20*np.log10(g),1),'peak',round(20*np.log10(np.abs(y).max()),2),'six',np.abs(z).max(0).round(2)); print(lev)
