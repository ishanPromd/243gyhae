"""3D sound of "Just Me": you sit in the driver's seat. python snd.py SFXDIR VOICEDIR KEMAR.npz OUT.wav
Nothing dangerous is ever in front of you: it is behind your left shoulder until 2:30, and then it sits where you sit."""
import sys,os,types,numpy as np,json
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import tl as T,act; SFX_,VO_,KEM_,OUT_=sys.argv[1:5]; A,E=T.AT,T.END
M=types.SimpleNamespace(DUR=T.DUR,AT={}); src=open(os.environ.get('A3',os.path.join(HERE,'../../blender/vacuum-3am/audio3d.py'))).read(); sys.argv=['x',SFX_,'-',KEM_]; exec(src[src.index('import os, subprocess'):src.index('Q = np.arange(0')].replace('import motion as M',''))
Z=lambda:np.zeros(n); nm=lambda x:x/(np.abs(x).max()+1e-9); lv=lambda x,d=-20:x*db(d)/(rms(x[np.abs(x)>.02*np.abs(x).max()])+1e-9); slow=lambda x,k:np.interp(np.arange(int(len(x)/k))*k,np.arange(len(x)),x)
def cabin():                                                               # inside a car: many reflections, all within a few milliseconds
    r=np.random.default_rng(5); k=int(.16*SR); q=np.arange(k)/SR; ir=np.zeros((k,2))
    for d,g,p in ((.0021,.40,.5),(.0029,.34,-.6),(.0043,.28,.2),(.0061,.22,-.3),(.0088,.15,.5),(.0117,.10,-.5)): ir[int(d*SR)]+=g*np.array([1-p,1+p])
    ir=filt(ir,4200,'low',1); tl=filt(r.normal(size=(k,2)),[180,3200],'band',1)*np.exp(-q*6.9/.10)[:,None]*np.minimum(1,q/.004)[:,None]; return ir+.32*tl/np.sqrt((tl**2).sum(0))
IR=cabin(); BUS={}; _BD=OUT_[:-4]+'_tmp'; os.makedirs(_BD,exist_ok=True)
def bus(k):                                                                 # the tracks live on disk, so the pictures keep the memory
    if k not in BUS: BUS[k]=np.memmap(f'{_BD}/{k}.f32','<f4','w+',shape=(n,2))
    return BUS[k]
from scipy.signal import oaconvolve as fftconvolve
_h=np.array([act.head(i/30)[:2] for i in range(int(T.DUR*30)+2)]); YAW=np.interp(t,np.arange(len(_h))/30,_h[:,0]); PIT=np.interp(t,np.arange(len(_h))/30,_h[:,1]+9); TRK=dict(truck=.28,rattle=.4,spray=.4,car=.5,me=0.,other=0.,fear=0.,breath=.35,click=.35,dread=.4)          # how much the world turns when he turns his head
def place(k,x,az,el,wet=.35,side=7.):
    q=TRK.get(k,.55)
    if q: az=np.broadcast_to(np.asarray(az,float),(n,))-q*YAW; el=np.clip(np.broadcast_to(np.asarray(el,float),(n,))-.4*q*PIT,-80,80)
    place_(k,x,az,el,wet,side)
def place_(k,x,az,el,wet=.35,side=7.):                                      # az: + = right, 180 = behind you; side: how much the head hides the sound from the far ear [dB]
    nz=np.flatnonzero(np.abs(x)>1e-7)
    if len(nz)<2: return
    if np.ndim(az)==0 and np.ndim(el)==0: a,b=max(0,nz[0]-3000),min(n,nz[-1]+12000)
    else: a,b=max(0,nz[0]-3000),min(n,nz[-1]+12000); az=np.broadcast_to(az,(n,))[a:b]; el=np.broadcast_to(el,(n,))[a:b]
    y=ears(x[a:b],-np.asarray(az,float),el)[:b-a]; m=len(y); q=np.sin(np.radians(np.broadcast_to(np.asarray(az,float),(m,) if np.ndim(az)==0 else np.shape(az))[:m]))
    far=np.stack([np.clip(q,0,1),np.clip(-q,0,1)],1); lo=filt(y,900,'low',1); y=(y*(1-.75*far)+lo*.75*far)*db(-side*far)*db(1.5*(1-far)*np.abs(q)[:,None])                 # close to the head: the far ear gets less, and duller
    w=fftconvolve(x[a:b,None]*np.ones(2),IR,axes=0)[:m]; bus(k)[a:a+m]+=y+wet*w*db(-.8*side*far)
S_={k[:-4]:load(k[:-4]).astype('<f4') for k in os.listdir(SFX_) if k.endswith('.mp3') and k not in('roof.mp3','drips.mp3','rain.mp3','coat.mp3','drone.mp3')}
G=lambda k,a,b,fi=.01,fo=.05,d=-20:lv(cut(S_[k],a,b,fi,fo),d)
def at(k,t0,x,g,az,el=0,wet=.35,lp=None,side=7.): a=Z(); x=filt(x,lp,'low',2) if lp else x; add(a,t0,x,db(g+20)); place(k,a,az,el,wet,side)
def wide(x,k): m=x.mean(1,keepdims=True); return m+(x-m)*k
# ---------- voices ----------
def takes():
    c={}
    def v(l):
        f=T.C[l]['take']
        if f not in c: c[f]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',os.path.join(VO_,f+'.mp3'),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
        P=[cut(c[f],a,b,.012,.03) for a,b in T.C[l]['cut']]; return np.concatenate(sum([[p]+([np.zeros(int(T.GAP*SR))] if l=='d24' and i==0 else []) for i,p in enumerate(P)],[]))
    return v
v=takes(); smooth=lambda x,r=.45,ms=60:x*(lambda e:(np.maximum(e,.06*e.max())/e.max())**(-r))(np.sqrt(uniform_filter1d(x**2,int(ms/1000*SR)|1)+1e-12))        # gentle levelling: whispers stay audible on a phone
LV={'d17':-22,'d20':-20.5,'n19':-19,'d21':-21,'d22':-22,'d23':-19,'d24':-20.5,'n10':-21,'n25':-16.5,'n26':-16,'n29':-22,'o01':-20,'o02':-20,'o03':-19.5,'m01':-17,'n13':-20.5,'n15':-21,'n16':-21,'n17':-21,'n18':-19.5,'n20':-18.5,'n21':-16.8,'n22':-20.5}
car=lambda x:np.tanh((filt(filt(x,[170,6800],'band',1),95,'high',2)+.35*filt(x,[1600,3200],'band',1))*2)/2              # the car's own speakers
def ear(x): y=filt(filt(x,[330,3600],'band',2),300,'high',1); y=y+.6*filt(y,[1700,2900],'band',1); return np.tanh(y*3)/3
K,ER,FL=Z(),Z(),Z(); H=Z(); O=Z(); W=Z()
for l in A:
    x=lv(smooth(filt(v(l),70,'high',2)),LV.get(l,-20)); w=l[0]
    if w=='d': add(H,A[l],x)
    elif w=='o': add(O,A[l],x)
    elif w=='m': add(W,A[l],x)
    elif w=='r' or A[l]<T.EAR: add(K,A[l],car(x))
    elif T.OPEN<A[l]<T.PICK: add(FL,A[l],ear(x))
    else: add(ER,A[l],ear(x))
ln=filt(np.random.default_rng(3).normal(size=n),[300,3400],'band',1); ln/=rms(ln)                                     # the line itself: very soft hiss of an open call
K+=car(ln)*env([(0,-54),(T.EAR-.3,-54),(T.EAR-.28,-90),(T.DUR,-90)]); ER+=ear(ln)*env([(0,-90),(T.EAR,-90),(T.EAR+.02,-52),(T.OPEN,-52),(T.OPEN+.05,-90),(T.PICK,-90),(T.PICK+.05,-52),(T.DEAD,-52),(T.DEAD+.004,-90),(T.DUR,-90)])
ky=nm(S_['keys'])
for t0,a_,b_,g in ((E['d02']+.35,.3,1.8,-27),(E['n03']+1.6,2.0,3.5,-29),(E['d03']-1.4,4.0,5.6,-28),(A['n07']-1.1,.3,1.6,-27),(E['n12']+.05,4.0,4.0+T.TYPE_END-E['n12']-.05,-24)): add(K,t0,car(cut(ky,a_,b_,.02,.012)),db(g+14))
for az in (-32,32): place('car',K*.72,az,-18,.55)
def in_ear(x): bus('ear')[:,1]+=x; bus('ear')[:,0]+=.17*filt(np.r_[np.zeros(30),x[:-30]],1500,'low',1)                 # pressed to your right ear
in_ear(ER); place('floor',filt(FL,2600,'low',1)*db(-5),35,-65,.9)
bus('me')[:]+=(body(H+.35*filt(H,260,'low',1),.0)*.92)[:,None]; place('me',H*np.interp(t,[0,T.REACH,T.REACH+.8,T.LAP if hasattr(T,'LAP') else act.LAP,act.LAP+.8,T.DUR],[.30,.30,.55,.55,.30,.30]),0,-10,.6,5.)                             # your own voice: always in the middle of your head
o=O+.75*filt(O,240,'low',2); bus('other')[:]+=body(O+.45*filt(O,240,'low',1),.0)[:,None]*.80; place('other',o*.42,-14,-8,.30,5.)                            # he sits where you sat: now this voice is inside your head
g1=filt(W,1050,'low',1)+.10*W; place('man',g1*1.5,np.interp(t,[A['m01'],A['m01']+.7,E['m01']],[5,3,1]),2,.42,8.)                        # through the windshield
# ---------- rain and the car ----------
def bed(k,a): x=bedcut(load(k,False),a); return x/rms(x)
calm=env([(0,0),(E['n18'],0),(E['n18']+1.2,-2),(E['d20'],-3),(E['n22'],-4),(T.BREATH-.4,-8),(T.BREATH+2,-8),(T.WIPE2,-3),(T.SEEN,0),(T.CLICK-.6,-3),(T.CLICK-.1,-10),(T.CLICK+.7,-9),(T.RUN,-2),(T.DUR,0)])
ins=env([(0,0),(T.OPEN,0),(T.OPEN+.25,-2),(T.SHUT-.03,-2),(T.SHUT+.02,0),(T.BLACK,0),(T.BLACK+.02,-90),(T.BLACK+.25,-90),(T.DUR,-14)]); bus('rain')[:]+=((wide(bed('roof',3),2.2)*db(-40)+wide(filt(bed('drips',6),5200,'low',1),2.6)*db(-42.5))*(calm*ins)[:,None])
out=env([(0,-90),(T.OPEN-.02,-90),(T.OPEN+.22,-27),(T.SHUT-.25,-28),(T.SHUT+.02,-90),(T.DUR,-90)]); r=bed('rain',8)+.5*bed('coat',5); r[:,1]=filt(r[:,1],1500,'low',1); bus('outside')[:]+=r*out[:,None]*np.array([1.18,.34])
HZ=.706; hz=S_['hazard']; tk=[cut(hz,a,a+.12,.002,.05) for a in (0,1.41,2.82,4.23)]; tf=[cut(hz,a,a+.11,.002,.05) for a in (.325,1.035,1.735,2.445)]; h=Z()
for i in range(int(T.ROLL/HZ)): q=np.interp(i*HZ,[0,2,A['n18'],E['n18'],A['d17'],T.CLICK,T.SHUT,T.BUCKLE,T.DEAD],[-7,-10,-12,-7,-9,-9,-10,-8,-9]); add(h,i*HZ,nm(tk[i%4]),db(q-19)); add(h,i*HZ+.33,nm(tf[i%4]),db(q-22))
place('hazard',h,6,-28,.5)

# ---------- what his hands do ----------
R0,TG,LAP,ST1,ST2=act.R0,act.TG,act.LAP,act.ST1,act.ST2; k_=T.CLICK; DS=lambda p:(lambda q:(float(np.degrees(np.arctan2(q[0],q[1]))),float(np.degrees(np.arctan2(q[2],np.hypot(q[0],q[1]))))))(np.array(p,float)-act.EYE)
sl=lambda *a,**k:None                                                                                    # (sleeves follow the hands by themselves now, see below)
CL=((8.75,9.45),(5.9,6.6),(2.1,2.9),(9.5,10.3),(4.1,4.9)); cn=0
for sd,K_ in ((1,act.RK),(-1,act.LK)):                                                                    # every way a hand goes: the sleeve on the way, the soft landing at the end
    for (a_,x_),(b_,y_) in zip(K_,K_[1:]):
        if y_=='armt': at('hands',b_-.01,filt(nm(cut(S_['tap'],.78,.92,.002,.05)),2600,'low',1),-33-(cn%2)*2,*DS(act.RP['arm']['p']+[-.03,.12,-.03]),.3); cn+=1
        if x_==y_ or 'J' in (x_,y_): continue
        p0,p1=act.hand(sd,a_+.002),act.hand(sd,b_-.002)
        if p0 is None or p1 is None: continue
        p0,p1=np.array(p0['p']),np.array(p1['p']); d_=np.linalg.norm(p1-p0); sp=d_/(b_-a_)
        if d_<.09: continue
        g_=float(np.clip(-39+7*np.log2(sp/.45),-46,-28)); az_,el_=DS((p0+p1)/2); c0,c1=CL[cn%5]; cn+=1; L_=min(c1-c0,max(.32,(b_-a_)*.95)); at('hands',a_+.06*(b_-a_),G('cloth',c0,c0+L_,.07,.14),g_,az_,el_,.25,5200)
        q_=DS(p1); w_=float(np.clip((sp-.2)*6,0,6))
        if y_ in ('thigh','knee') : at('hands',b_-.05,filt(G('slap',.68,1.0,.004,.12),1100,'low',1),-41+w_,*q_,.25)
        if y_ in ('arm','armd','door'): at('hands',b_-.05,filt(G('slap',.68,1.0,.004,.12),700,'low',1),-41+w_,*q_,.3)
        if y_ in ('w','wl','low','wt'): at('hands',b_-.06,G('hands',25.2,25.75,.02,.15),-41+w_,*q_,.3)
at('hands',A['d08']+1.80,filt(G('slap',.68,1.1,.003,.14),1500,'low',1),-30,*DS(act.RP['thigh']['p']),.3)                 # "Great." the hand falls on his leg
btn=lambda t0,g,p,a=.12:(at('hands',t0-.015,nm(cut(S_['button'],a,a+.30,.003,.08)),g,*DS(p),.35))
at('hands',A['d01']+1.84,G('slap',.68,1.15,.002,.12),-23,-20,-24,.4); at('rattle',A['d01']+1.86,lv(cut(S_['rattle'],3.,3.35,.004,.25)),-41,24,-22)
sl(A['d02']-.40,-38,-25); sl(A['d02']+.55,-40,-25); sl(A['d03']-.35,-36,30)
sl(3.60,-42,-70,-25); sl(9.48,-41,30,-35); at('jacket',9.55,G('seat',6.6,7.2,.08,.3),-41,175,-50,.3,3400); sl(A['n15']+1.05,-43,-60,-25)
for q in (ST1,ST2): btn(q,-25,act.START); at('relay',q+.10,G('ignition',.80,.95,.003,.04),-35,10,-25,.5)
sl(ST2+.25,-38,30); sl(A['d03']+2.95,-37,-25); sl(A['d03']+4.15,-38,30)
at('jacket',R0+.02,G('seat',2.45,3.6,.08,.3),-30,170,-45,.3,3800); sl(R0+.05,-29,100,-20,5.9,7.3); at('jacket',R0+1.55,G('cloth',2.1,3.3,.05,.2),-30,150,-35,.25); at('jacket',R0+2.05,G('jacket',.0,1.05,.05,.15),-25,150,-38); at('jacket',TG-.10,G('jacket',1.5,2.9,.05,.25),-23,np.interp(t,[TG,TG+1.0],[140,12]),np.interp(t,[TG,TG+1.],[-38,-50]))
at('jacket',LAP-.08,G('throw',1.15,1.5,.003,.15),-27,0,-65,.3); at('jacket',A['d05']+.55,G('cloth',4.1,5.6,.10,.3),-33,8,-58); at('jacket',A['d06']+1.45,G('cloth',9.0,10.6,.15,.4),-34,5,-58,.25,4200); at('jacket',T.TYPE_END*0+act.TOSS-.12,G('jacket',2.9,4.0,.05,.2),-26,np.interp(t,[act.TOSS,act.REL+.1],[10,62]),-45); at('jacket',act.REL+.10,G('throw',.0,.42,.002,.2),-21,66,-42,.4)
sl(A['d08']+.25,-39); sl(A['d08']+.6,-40,-25); sl(T.LOCK-.75,-36,-60,-35); btn(T.LOCK-.09,-25,act.LOCKB,2.15); sl(T.LOCK+.45,-39,-40)
at('hands',T.PASS+.08,G('hands',25.2,26.0,.02,.15),-27,0,-30,.3); sl(T.PASS-.10,-28,-55,0,5.9,6.6); at('jacket',T.PASS+.02,G('seat',6.6,7.3,.04,.3),-30,175,-50,.3,3800); sl(T.PASS+.7,-37,-30)
at('jacket',T.LAMP+.35,G('seat',2.45,3.3,.12,.3),-37,175,-55,.3,3000)
for q,a0,a1,g,sp in ((A['d11']+.24,-8,20,-26,1.),(A['d11']+.60,20,-8,-28,1.05),(A['d11']+.95,-8,22,-27,.97)): at('hands',q,slow(G('glass',2.35,2.72,.03,.10),sp),g,np.interp(t,[q,q+.38],[a0,a1]),-4,.4,6500)
sl(A['d11']-.25,-34,10,-15); sl(A['d11']+1.4,-37)
at('hands',A['d12']+1.75,G('hands',13.0,13.6,.03,.2),-32,0,-30,.3); btn(A['n12']+1.38,-26,act.LOCKB,2.15); at('lock',A['n12']+1.44,G('lock',.98,1.30,.004,.1),-27,-80,-12,.25,side=9); sl(A['n12']+.6,-37,-55)
for q,a_ in ((A['d17']+.09,.80),(A['d17']+.39,1.60)): at('hands',q,nm(cut(S_['tap'],a_-.02,a_+.12,.002,.05)),-25,-8,-14,.4)
sl(A['n14']+.6,-34,35); at('hands',A['n14']+1.30,G('phone',1.78,2.05,.004,.08),-29,*DS(act.PHONE),.3); sl(A['n14']+1.6,-31,40,-20)
sl(T.SEEN+.0,-24,15,-20,5.9,6.7); at('jacket',T.SEEN+.05,G('seat',2.45,3.3,.03,.3),-27,178,-40,.3,4200); sl(T.HIT[0]+.02,-30,15,-20); sl(T.HIT[1]+.02,-32,15,-20)
sl(k_+.03,-27,30,-25,5.9,6.6); at('jacket',k_+.10,G('seat',6.6,7.3,.03,.3),-31,170,-50,.3,3800); sl(T.KNOCK[0]+.02,-27,-50,0,5.9,6.7); at('run',T.RUN-.30,G('phone',5.78,6.1,.002,.12),-21,38,-55,.4); sl(T.RUN-.5,-27,-50,-25,5.9,6.7)
for i,(az,g) in enumerate(((-80,-19),(80,-19),(118,-20),(-118,-20))): at('lock',T.LOCK-.05+.075*i,G('lock',.98,1.45,.004,.1),g,az,-12,.25,side=9)          # front left, front right, back right, back left: it runs once around you
at('relay',T.LIGHTS-.02,G('ignition',.80,.95,.003,.04),-25,10,-20,.5)
def wipe(t0,g): a=Z(); add(a,t0-.10,G('wipe',.05,1.85,.01,.08),db(g+20)); place('wiper',a,np.interp(t,[t0,t0+.8,t0+1.6],[62,-58,62]),12,.3)
wipe(T.WIPE0,-21); wipe(T.WIPE1,-24); wipe(T.WIPE2,-19); wipe(T.WIPE3,-25)
at('foot',T.WIPE2-1.9,G('run',.29,.55,.01,.1),-39,17,-8,.2,1100); at('foot',T.WIPE2-1.1,G('run',.67,.90,.01,.1),-36,8,-8,.2,1100)      # two steps in front of the car, if you listen for them
at('torch',T.TORCH-.03,nm(cut(S_['torch'],.27,.42,.001,.04)),-27,10,-4,.2,5200)
for i,q in enumerate(T.HIT): at('hood',q,G('hood',.30,1.15,.002,.2),-15-i,(13,-11)[i],-12,.35,3600)
for i,q in enumerate(T.KNOCK): at('knock',q,nm(cut(S_['knock'],.46,.72,.002,.08)),-17+i*.8,-86,2,.3,side=9)                  # on your own window, at your left ear
# ---------- behind you ----------
at('behind',E['d07']+.12,slow(G('seat',2.45,3.3,.15,.3),.8),-43,-118,0,.2,2600)                                          # nobody notices this one the first time
at('behind',A['n19']-.9,slow(G('seat',6.6,7.3,.2,.3),.8),-41,-118,0,.2,3000)
x=slow(G('nose',2.0,3.02,.10,.22),.72); at('breath',T.BREATH,x+.5*filt(x,300,'low',2),-26,-112,4,.06,side=11)
at('click',T.CLICK-.012,nm(cut(S_['unbuckle'],.0,.20,.001,.06)),-18.5,-116,-14,.18,side=10); at('click',T.CLICK+.10,G('unbuckle',1.36,1.78,.02,.1),-29,-112,0,.2,side=9); at('behind',T.CLICK+1.0,G('seat',2.45,3.6,.1,.3),-31,-116,0,.2,side=9)
# ---------- he runs ----------
at('run',T.RUN,nm(cut(S_['unbuckle'],.0,.20,.001,.06)),-22,72,-45,.2); at('run',T.OPEN-.06,G('dooropen',.03,.6,.004,.08),-13,-86,-6,.3,side=10); at('run',T.OPEN+.10,G('drop',.37,.75,.003,.08),-20,58,-62,.4); at('run',T.OPEN-.2,G('jacket',.0,1.0,.02,.2),-21,-62,-10,.2)
a=Z(); x=G('run',7.4,12.9,.03,.8); add(a,T.OPEN+.45,x*np.interp(np.arange(len(x))/SR,[0,1,3,5.5],[1,.62,.22,.05]),db(1)); a=.35*a+.65*filt(a,1800,'low',1); place('run',a,np.interp(t,[T.OPEN,T.OPEN+1.5,T.OPEN+5],[-88,-52,-12]),-5,.04)
a=Z(); x=filt(cut(S_['chime'],.66,1.06,.004,.22),2300,'low',1); [add(a,T.OPEN+.45+1.02*i,lv(x,-30)) for i in range(int((T.SHUT-T.OPEN-.8)/1.02)+1)]; place('chime',a,-24,-20,.45)          # ding ... ding ... ding
# ---------- he sits down where you sat ----------
a=Z(); add(a,T.SIT,slow(G('seat',2.45,3.6,.1,.2),.85),db(-9)); add(a,T.SIT+.75,G('sit',.05,1.6,.03,.3),db(-5)); place('him',a,np.interp(t,[T.SIT-.3,T.SIT+.5,T.SIT+.9,T.SIT+1.6],[140,40,-25,0]),np.interp(t,[T.SIT,T.SIT+.6,T.SIT+1.6],[-5,-10,-60]),.25,9.)
at('him',T.SHUT-.88,G('doorclose',.0,1.38,.05,.1),-13,-86,-6,.3,side=9); at('him',T.PICK-.25,G('jacket',.0,.75,.05,.2),-27,66,-45,.25); at('him',T.PICK,G('drop',.39,.55,.002,.05),-30,66,-50,.3)
at('him',T.BUCKLE-.55,G('beltpull',.14,.62,.05,.05),-27,-70,-10,.3); at('him',T.BUCKLE-.03,nm(cut(S_['buckle'],.09,.45,.001,.08)),-20,68,-40,.3)
gl=lambda t0,g,az,el,a,b:at('him',t0,G('glove',a,b,.05,.15),g,az,el,.2,6500,6)
gl(T.SIT+1.55,-33,-10,-40,15.0,16.2); gl(T.SHUT-.5,-34,-50,-30,2.0,2.7); gl(T.PICK-.35,-31,35,-45,3.,3.8); at('him',T.PICK-.02,G('phone',1.78,2.05,.004,.08),-24,*DS(act.PHONE),.3); gl(T.PICK+.2,-34,25,-30,6.1,6.8); gl(T.BUCKLE-.8,-33,-45,-10,10.,10.9); gl(T.BUCKLE+.3,-35,-20,-30,12.2,12.8)
for q in range(3): at('him',A['n28']+2.09+q*.36,nm(cut(S_['drum'],(.02,.62,1.18)[q],(.02,.62,1.18)[q]+.26,.003,.1)),-27-q,-22,-22,.35)          # his fingers drum on the wheel, then stop
gl(T.DEAD+.05,-34,30,-40,3.8,4.4); at('him',T.DEAD+.24,G('phone',5.78,6.05,.002,.1),-28,*DS(act.PHONE),.3); gl(T.START-.35,-33,35,-45,6.5,7.0); btn(T.START,-22,act.START); gl(E['r01']+.2,-33,30,-40,14.,14.6); at('him',A['o03']-.16,nm(cut(S_['shift'],.03,.6,.002,.05)),-20,*DS(act.SHIFT),.4); at('him',A['o03']+.43,nm(cut(S_['tap'],.80,.94,.002,.05)),-22,24,-22,.4)
u=Z(); q=np.arange(int(.55*SR))/SR; [add(u,A['o03']+.48+i*.085,np.sin(2*np.pi*f_*q)*np.exp(-q/.11)*np.minimum(1,q/.004),db(-31)) for i,f_ in enumerate((659.3,784.,987.8,1174.7,1318.5))]; [place('car',car(u)*.8,az,-18,.5) for az in (-32,32)]
x=slow(G('nose',2.0,3.02,.10,.22),.72); at('him',E['o02']+.15,x,-33,0,-30,.05,side=4)
u=Z(); hu=S_['hangup']; add(u,T.DEAD+.10,lv(cut(hu,.19,.54,.004,.01),-31)); add(u,T.DEAD+.10+.51,lv(cut(hu,.70,1.05,.004,.01),-31)); in_ear(ear(u))
p=load('pull',False); p=p*(rms(p)/np.sqrt((p**2).mean(0)));                 # your own engine is straight ahead
eng=np.zeros((n,2)); L1=T.ROLL-T.START+.6; x=cut(p,.45,.45+L1,.01,.6); add(eng,T.START,x/rms(x),1.); x=cut(p,7.6,7.6+T.BLACK-T.ROLL+.3,.5,.01); add(eng,T.ROLL,x/rms(x),db(5))
bus('engine')[:]+=filt(eng,1500,'low',1)*env([(0,-27),(A['r01']-.2,-27),(A['r01'],-31),(T.ROLL-.2,-31),(T.ROLL+.3,-26),(T.BLACK-.2,-19),(T.BLACK,-19),(T.BLACK+.006,-90),(T.DUR,-90)])[:,None]
del W,O,K,ER,FL,ln,h,r,eng,o,calm,out,ky,g1
# ---------- the truck: far behind you, at your left ear, far ahead ----------
P=T.PASS; sec=lambda k,a,b,fi=.02,fo=.05:cut(S_[k],a,b,fi,fo); y_=(t-P)*26.-7.; TAZ=np.degrees(np.arctan2(-3.1,y_)); TAZ=np.where(TAZ>0,TAZ-360,TAZ); D_=np.hypot(3.1,y_)          # az: -180 behind, -90 level with you, 0 ahead
def ride(k,x0,pk,g,lp=None,wet=.12,side=8.,el=-4,pre=None):                                 # pk: where the recording is loudest; it is laid on the moment of passing
    a=Z(); x=x0*db(g); add(a,P+.27-pk,filt(x,lp,'low',1) if lp else x); place('truck',a if pre is None else a*pre,TAZ,el,wet,side)
pkof=lambda x:np.argmax(uniform_filter1d(x**2,int(.12*SR)))/SR
x=nm(sec('truck1',.05,9.2,.4,1.6)); ride('t1',x,pkof(x),-2.5,5200)
x=nm(sec('truck3',11.6,25.2,1.5,1.0)); k_=pkof(x); ride('t3',x+.8*filt(x,240,'low',1),k_,-13,2600)
x=nm(sec('truck2',.1,17.,1.2,2.5)); k_=pkof(x); ride('t2',filt(x,[30,900],'band',1),k_,-6.5,900,.2)                     # engine and tyres you feel more than hear
x=sec('horn',.9,6.9,.1,.5); x=nm(x); a=Z(); add(a,P+.05-pkof(x),filt(x,3300,'low',1)*db(-11)); place('truck',a,TAZ,0,.25,8.)
q=t-P; sh=.30*np.exp(-((q+.9)/1.1)**2)+1.*np.exp(-((q-.28)/.36)**2)+.20*np.exp(-np.maximum(0,q-.5)/.8)*(q>.5)
a=Z(); add(a,P-4.,lv(sec('rattle',2.,11.,.5,1.),-20)*db(20-24.)); a*=sh; place('rattle',a,24,-22,.4,6.); a=Z(); add(a,P-4.,lv(sec('rattle',14.,23.,.5,1.),-20)*db(20-26.)); a*=sh; place('rattle',a,-78,-18,.3,8.)              # dashboard and your door
q=np.arange(int(1.5*SR))/SR; wh=np.sin(2*np.pi*(30*q+5*(1-np.exp(-q/.10))))*np.exp(-q/.34)*np.minimum(1,q/.03); add(bus('push'),P-.02,body(wh,1.4)[:,None]*db(-7)*np.array([1.12,.78]))                      # the wall of air
l_=load('lfe',False); l_=bedcut(l_,3); l_=l_/rms(l_); q=t-P; bus('push')[:]+=filt(l_,90,'low',2)*(db(-19)*np.exp(-((q-.2)/.8)**2)+db(-32)*np.exp(-((q+1.2)/1.8)**2))[:,None]*np.array([1.1,.8])
a=Z(); add(a,P+.13,lv(sec('spray',20.,21.6,.02,.7),-20)*db(20-15.)); place('spray',a,np.interp(t,[P+.1,P+.45,P+1.2],[-62,-10,34]),14,.35,6.); a=Z(); add(a,P+.22,lv(sec('spray',54.,56.,.03,1.1),-20)*db(20-20.)); place('spray',a,np.interp(t,[P+.2,P+.9],[40,-20]),30,.4,5.)
at('push',P+.36,G('creak',.5,1.5,.05,.3),-31,-70,-20,.3,2500)
# ---------- horror: things that are there ----------
dr=load('hdrone',False); dr=bedcut(dr,4); dr=dr/rms(dr); cr=lambda pts:env([(0,-80)]+pts+[(T.DUR,-90)])
g_=cr([(T.LAMP+1,-80),(T.LAMP+5,-47),(A['n13']-.3,-44),(E['n18']-.2,-42),(E['n18']+2.2,-34),(A['n21'],-36),(A['d20']-.2,-31),(E['n22'],-28),(T.BREATH-.52,-26),(T.BREATH-.47,-90),(T.BREATH+2.4,-90),(A['n23']+1.2,-42),(T.WIPE2,-34),(T.SEEN,-27),(E['m01'],-31),(E['d24'],-30),(T.CLICK-.72,-26),(T.CLICK-.67,-90),(T.CLICK+1.0,-90),(T.RUN,-29),(T.OPEN+.3,-40),(T.SIT,-90),(T.BUCKLE+1,-90),(A['n28'],-46),(A['o02']-.6,-33),(A['o02']-.55,-90)])
w1=np.sin(2*np.pi*t/23.); bus('dread')[:]+=filt(wide(dr,1.8),700,'low',1)*g_[:,None]*np.stack([db(2.5*w1),db(-2.5*w1)],1)                      # it leans slowly from one side to the other
bus('dread')[:]+=filt(l_,70,'low',2)*env([(0,-40),(T.TITLE[0],-26),(3.5,-60),(E['n18']-.1,-60),(E['n18']+.35,-19),(E['n18']+3.,-46),(A['d20'],-30),(T.BREATH-.52,-21),(T.BREATH-.47,-90),(T.SEEN-.1,-60),(T.SEEN+.25,-17),(T.SEEN+3,-30),(T.CLICK-.72,-26),(T.CLICK-.67,-90),(T.CLICK+1.5,-90),(T.RUN,-24),(T.OPEN+1,-60),(T.START-.1,-60),(T.START+.4,-33),(T.BLACK-.3,-24),(T.BLACK,-90),(T.DUR,-90)])[:,None]
x=sec('strings',.45,10.4,2.5,.004); add(bus('dread'),T.BREATH-.49-len(x)/SR,np.stack([lv(filt(x,[220,3600],'band',1),-20)*np.linspace(.12,1,len(x))**1.6]*2,1)*db(20-25.)*np.array([1.,.8]))              # it grows for ten seconds and stops dead
for t0,a_,b_,g,a0,a1 in ((T.TYPE_END-1.6,91.0,96.5,-31,150,120),(E['n18']+.6,14.0,20.5,-29,-150,-128),(E['d17']+.4,126.0,131.5,-31,165,140),(T.DEAD-6.4,49.,55.,-36,140,95)):                   # something metal, far away in the trees
    a=Z(); add(a,t0,lv(filt(sec('metal',a_,b_,1.2,2.2),[90,2200],'band',1),-20)*db(20+g)); place('far',a,np.interp(t,[t0,t0+b_-a_],[a0,a1]),6,1.1,6.)
def hb(t0,a_,b_,g): x=lv(filt(sec('hisbreath',a_,b_,.25,.35),[90,5200],'band',1)); at('breath',t0,x,g,-114,3,.05,side=11)
hb(A['n14']-1.7 if A['n14']>T.EAR else T.EAR+3.,10.,13.,-43); hb(E['n18']+.9,30.,33.,-39); hb(E['n21']+.1,50.,52.5,-39); hb(E['d21']+.1,70.,72.4,-38)
for t0,a_,b_,g in ((T.LAMP+6.4,.1,.9,-43),(T.EAR+2.6,.9,1.88,-41),(E['n20']+.05,.1,.9,-39),(E['d24']+.25,.5,1.88,-33)): at('behind',t0,slow(G('creak',a_,b_,.08,.25),.72),g,-120,-6,.2,2400,9)
bo=sec('boom',.0,3.4,.003,1.2); bo=nm(bo); add(bus('dread'),T.TITLE[0],np.stack([bo]*2,1)*db(-15)); add(bus('dread'),T.SEEN+.02,np.stack([bo]*2,1)*db(-9)); add(bus('dread'),T.CLICK+1.35,np.stack([filt(bo,300,'low',1)]*2,1)*db(-14)); add(bus('dread'),T.BLACK+.004,np.stack([bo]*2,1)[:int((T.DUR-T.BLACK)*SR)]*db(-7))
sw=nm(sec('swell',4.5,11.9,1.5,.02)); add(bus('dread'),T.SEEN-.02-len(sw)/SR+.6,np.stack([sw]*2,1)*db(-22)); a=Z(); add(a,T.SEEN+.01,lv(sec('scrape',.13,3.3,.004,1.2),-20)*db(20-24)); place('dread',a,np.interp(t,[T.SEEN,T.SEEN+1.5],[8,70]),5,.8,5.)
# ---------- your body, only after you have seen the man ----------
def br(t0,a_,b_,g,sp=1.): bus('fear')[:]+=0; a=Z(); add(a,t0,slow(G('scared',a_,b_,.06,.12),sp),db(g+20)); place('fear',a,0,-25,.1)
br(E['m01']-.55,1.7,3.0,-31); br(E['n24']-.9,3.6,4.3,-34); br(E['d24']+.12,5.3,5.95,-32); br(T.CLICK+.35,8.0,9.6,-29); br(E['n25']-2.0,9.8,11.0,-28)
hh=Z(); x=T.SEEN+.12; th=lambda L,f:np.sin(2*np.pi*f*np.arange(int(L*SR))/SR*(1-.25*np.arange(int(L*SR))/SR/L))*np.exp(-np.arange(int(L*SR))/SR/(L*.27))*shape(int(L*SR),.006,.03)
while x<T.OPEN: f=np.interp(x,[T.SEEN,T.SEEN+1.5,A['d24'],E['d24'],T.CLICK+.1,T.RUN],[.7,.55,.30,.35,.95,.95]); add(hh,x,th(.20,54),db(-21+10*f)); add(hh,x+.19-.03*f,th(.17,64),db(-25+10*f)); x+=60/(80+60*f)
bus('heart')[:]+=body(filt(hh,700,'low',2),1.2)[:,None]
# ---------- almost no music: a weight that is switched off whenever you should listen ----------
d=load('drone',False); d=bedcut(d,3); d=d/rms(d); bus('weight')[:]+=filt(d,420,'low',2)*env([(0,-70),(T.LIGHTS,-70),(T.LAMP+2,-52),(A['n13'],-48),(E['n18'],-44),(E['n18']+1.5,-39),(A['n21'],-40),(A['d20'],-35),(E['n22'],-33),(T.BREATH-.5,-32),(T.BREATH-.45,-90),(T.BREATH+2.2,-90),(A['n23']+1,-46),(T.WIPE2,-38),(T.SEEN,-34),(E['d24'],-38),(T.CLICK-.7,-30),(T.CLICK-.65,-90),(T.CLICK+.9,-90),(T.RUN,-32),(T.OPEN,-90),(T.BUCKLE+1,-90),(A['n28'],-50),(A['o02']-.5,-36),(A['o02']-.45,-90),(T.ROLL,-90),(T.BLACK,-90),(T.DUR,-90)])[:,None]
q=np.arange(int(.9*SR))/SR; hit=np.sin(2*np.pi*(44*q+9*(1-np.exp(-q/.05))))*np.exp(-q/.22)*np.minimum(1,q/.004); add(bus('weight'),T.SEEN,body(hit,1.6)[:,None]*db(-8))
G_=dict(car=0,ear=0,me=0,other=1,man=2,rain=0,outside=0,hazard=0); mix=0
for k in BUS: BUS[k]*=db(G_.get(k,0)); mix=mix+np.asarray(BUS[k],float)
mix=filt(mix,30,'high',2); mix[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None]; g=1.
for _ in range(7): y=limit(mix*g,db(CEIL)); l_=loudness(y); g*=db(min(-16-l_,6))
wavfile.write(OUT_,SR,(np.clip(y,-1,1)*32767).astype('<i2')); print('LUFS',round(loudness(y),2),'peak',round(20*np.log10(np.abs(y).max()),2),'gain',round(20*np.log10(g),1)); np.savez_compressed(OUT_[:-4]+'_side.npz',**{k:np.array([[20*np.log10(rms(BUS[k][int(i*.1*SR):int((i+1)*.1*SR),c]*g)+1e-6) for i in range(int(T.DUR*10))] for c in (0,1)],np.float32) for k in BUS}); np.savez_compressed(OUT_[:-4]+'_bus.npz',**{k:np.array([20*np.log10(rms(BUS[k][int(i*.25*SR):int((i+1)*.25*SR)]*g)+1e-6) for i in range(int(T.DUR*4))],np.float32) for k in BUS},all=np.array([[20*np.log10(rms(y[int(i*.25*SR):int((i+1)*.25*SR),c])+1e-6) for i in range(int(T.DUR*4))] for c in (0,1)],np.float32))
