"""3D sound of the run: every sound hangs on a real point of the scene and is heard from where his eyes are, turned with his head.
python snd7.py LIBDIR - KEMAR.npz OUTBASE -> OUTBASE.wav (headphones/phones), OUTBASE_51.wav (six speakers), OUTBASE_side.npz (for the check)"""
import sys,os,types,math,subprocess,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import act8 as P; from act8 import ease,ss
LIB,_,KEM_,OUT_=sys.argv[1:5]; T00=50.; T0=P.X0-T00; M=types.SimpleNamespace(DUR=P.DUR+T0+.2,AT={}); src=open(os.environ['A3']).read(); sys.argv=['x',LIB,'-',KEM_]; exec(src[src.index('import os, subprocess'):src.index('Q = np.arange(0')].replace('import motion as M','')); from scipy.signal import oaconvolve; t=t-T0; _add=add; L_=P.L_; B=P.B
def add(bus,at,s,g=1.): _add(bus,at+T0,s,g)
Z=lambda:np.zeros(n); lv=lambda x,d=-20:x*db(d)/(rms(x[np.abs(x)>.02*np.abs(x).max()])+1e-9); nm=lambda x:x/(np.abs(x).max()+1e-9)
# ---- his head: position and direction for every moment ----
CR=100; _tc=np.arange(int(M.DUR*CR)+2)/CR-T0; EYE=np.array([P.eye(min(x,P.DUR)) for x in _tc]); GZ=np.array([P.gaze(min(x,P.DUR))[:2] for x in _tc]); _w=np.hanning(9); _w/=_w.sum(); GZ=np.stack([np.convolve(np.pad(GZ[:,i],4,'edge'),_w,'valid') for i in (0,1)],1)
ins=np.array([1-ease(x,P.OUT-.02,.42) for x in _tc]); opn=np.array([min(1.,P.dooropen(x)/40.) for x in _tc]); up=lambda v:np.interp(t,_tc,v)
def rel(pos):
    """world point(s) at 100 Hz -> angle to the right, angle up, distance, as he hears it"""
    p=np.array([pos(x) for x in _tc]) if callable(pos) else np.broadcast_to(np.array(pos,float),(len(_tc),3)); d=p-EYE; D=np.linalg.norm(d,axis=1); az=np.degrees(np.arctan2(d[:,0],d[:,1]))-GZ[:,0]; az=(az+180)%360-180; el=np.degrees(np.arcsin(np.clip(d[:,2]/np.maximum(D,1e-6),-1,1))); c=np.cos(np.radians(az)); el=np.clip(el-GZ[:,1]*c*.8,-40,85); return np.unwrap(np.radians(az))*57.29578,el,np.maximum(D,.12)
def tail(L,rt,lo,hi,sd,pre):
    r=np.random.default_rng(sd); k=int(L*SR); q=np.arange(k)/SR; y=filt(r.normal(size=(k,2)),[lo,hi],'band',1)*np.exp(-q*6.9/rt)[:,None]*np.clip((q-pre)/.02,0,1)[:,None]; return y/np.sqrt((y**2).sum(0))
CAB=tail(.16,.10,180,4200,5,.0); 
def wood():
    r=np.random.default_rng(9); y=.55*tail(1.3,1.05,220,3000,8,.012)
    for _ in range(26): d=r.uniform(.022,.14); a=int(d*SR); s=r.uniform(-.8,.8); g=.30*r.uniform(.4,1)*(.03/d)**.6; q=filt(np.r_[1.,np.zeros(200)],r.uniform(1800,4200),'low',1); y[a:a+201]+=g*q[:,None]*np.array([1-s,1+s])
    return y
WOOD=wood(); BUS={}; BUS6={}; SPK=[(-30,0),(30,1),(0,2),(110,5),(-110,4)]
def b_(k): return BUS.setdefault(k,np.zeros((n,2),'f4'))
def b6(k): return BUS6.setdefault(k,np.zeros((n,6),'f4'))
def pan51(az):
    """equal-power between the two nearest of L R C Ls Rs"""
    S=sorted(SPK); A=np.array([s[0] for s in S]+[S[0][0]+360.]); I=[s[1] for s in S]+[S[0][1]]; a=(az+110)%360-110; G=np.zeros((len(a),6))
    for i in range(5): m=(a>=A[i])&(a<=A[i+1]); u=(a[m]-A[i])/(A[i+1]-A[i])*np.pi/2; G[m,I[i]]+=np.cos(u); G[m,I[i+1]]+=np.sin(u)
    return G
def obj(k,x,pos,ref=1.,roll=.75,cabin=False,wet=.22,lfe=0.,side=4.,muf=1.):
    """a sound at a point. ref: distance at which it has its own loudness; cabin: it is inside the car; muf: how much of the car's muffling it gets. Only the stretch in which it sounds is worked out"""
    nz=np.flatnonzero(np.abs(x)>1e-7)
    if len(nz)<2: return
    a,b=max(0,nz[0]-400),min(n,nz[-1]+int(1.4*SR)); ts=t[a:b]; i0,i1=max(0,int(a/SR*CR)-2),min(len(_tc),int(b/SR*CR)+4); tc=_tc[i0:i1]; ey,gz_=EYE[i0:i1],GZ[i0:i1]
    p=np.array([pos(q) for q in tc]) if callable(pos) else np.broadcast_to(np.array(pos,float),(len(tc),3)); d=p-ey; D=np.linalg.norm(d,axis=1); az=np.degrees(np.arctan2(d[:,0],d[:,1]))-gz_[:,0]; az=(az+180)%360-180; el=np.degrees(np.arcsin(np.clip(d[:,2]/np.maximum(D,1e-6),-1,1))); c=np.cos(np.radians(az)); el=np.clip(el-gz_[:,1]*c*.8,-40,85); az=np.unwrap(np.radians(az))*57.29578; D=np.maximum(D,.12)
    U=lambda v:np.interp(ts,tc,v); d=U(D); x=x[a:b]; y=np.interp(ts-(d-d[min(400,len(d)-1)] if d.max()>4 else 0)/343.,ts,x) if d.max()>4 else x.copy()
    g=np.minimum((ref/d)**roll,3.); y=y*g
    if d.max()>4: hi=np.clip((d-4)/40,0,1); y=y*(1-hi)+filt(y,2600,'low',1)*hi
    i_,o_=U(ins[i0:i1]),U(opn[i0:i1]); th=(i_*(1-.80*o_)) if not cabin else (1-i_)*(1-.92*o_); th=th*muf
    if th.max()>1e-3: lp=filt(y,900,'low',1); y=y*(1-th)+(lp*.85+y*.10)*th
    az_,el_=U(az),U(el); e=ears(y,-az_,el_)[:b-a]; q=np.sin(np.radians(az_))*np.cos(np.radians(el_)); far=np.stack([np.clip(q,0,1),np.clip(-q,0,1)],1); lo=filt(e,900,'low',1); e=(e*(1-.6*far)+lo*.6*far)*db(-side*far)*db(1.2*(1-far)*np.abs(q)[:,None]); b_(k)[a:b]+=e
    b6(k)[a:b]+=y[:,None]*pan51(az_)
    if lfe: b6(k)[a:b,3]+=filt(y,110,'low',3)*lfe
    for IRR,m in ((CAB,i_ if not cabin else np.maximum(i_,.4)),(WOOD,(1-i_))):
        v=y*m
        if not wet or np.abs(v).max()<1e-6: continue
        r=oaconvolve(v[:,None]*np.ones(2),IRR,axes=0)[:min(n-a,b-a+len(IRR))]*wet; b_(k)[a:a+len(r)]+=r
        for c,(l_,r_) in ((.5,(0,1)),(.75,(4,5))): b6(k)[a:a+len(r),l_]+=c*r[:,0]; b6(k)[a:a+len(r),r_]+=c*r[:,1]
def head(k,x,w=0.,c=.8):                                                               # his own body: in the middle of the head
    b_(k)[:]+=x[:,None]*np.ones(2); b6(k)[:,2]+=x*c; b6(k)[:,0]+=x*.35; b6(k)[:,1]+=x*.35
    if w: r=oaconvolve((x*(1-up(ins)))[:,None]*np.ones(2),WOOD,axes=0)[:n]*w; b_(k)[:]+=r; b6(k)[:,4:6]+=r*.7
S_={}; 
def sec(k,a,b,fi=.004,fo=.05,d=None):
    if k not in S_: S_[k]=load(k)
    y=cut(S_[k],a,b,fi,fo); return y if d is None else (lv(y,d))
def put(t0,x,g=0.): a=Z(); add(a,t0,x,db(g)); return a
def vox(f,a,b): 
    k='v_'+f
    if k not in S_: S_[k]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',os.path.join(HERE,f),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
    return cut(S_[k],a,b,.012,.05)
eyeoff=lambda dx,dy,dz:(lambda x:(lambda y:P.eye(min(x,P.DUR))+np.array([math.cos(y)*dx+math.sin(y)*dy,-math.sin(y)*dx+math.cos(y)*dy,dz]))(math.radians(P.heading(min(x,P.DUR)))))        # a point that goes with his body

import time; _T0=time.time(); tick=lambda n_:print(n_,round(time.time()-_T0,1),flush=True)
CPOS=lambda p:(lambda x:(lambda q:(lambda c,s_:np.array([q[0]+c*p[0]+s_*p[1],q[1]-s_*p[0]+c*p[1],p[2]]))(math.cos(math.radians(q[2])),math.sin(math.radians(q[2]))))(P.carpos(min(x,P.DUR))))      # a point of his car, wherever it drives
XM=lambda q:-3.3+(P.MEND[0]+3.3)*float(P.ss((q-34)/(P.MEND[1]-34)))
def feetm(x):
    if x<P.LEAP: y=P.my(x); return np.array([P.mx(y),y,.05])
    y=P.m2y(min(x,P.DUR)); return np.array([XM(y),y,.05])
def man(x):
    if x<P.LEAP: return feetm(x)+[0,0,1.62]
    if x<P.SLAM1: k=(x-P.LEAP)/(P.SLAM1-P.LEAP); a=feetm(P.LEAP-.01)+[0,0,1.62]; return a*(1-k)+k*np.array([.10,1.75,1.45])
    if x>20: return feetm(x)+[0,0,1.66]
    return np.array([.10,1.60,1.55])*(1-ease(x,P.OUT+.25,.6))+ease(x,P.OUT+.25,.6)*np.array([.05,1.75,2.10]) if x<P.LOOK1-.55 else np.array([1.25,1.45,1.62])
TRKP=lambda dy,z=1.:(lambda x:(lambda q:np.array([q[0],q[1]+dy,z]))(P.truck(min(x,-.01))))
SPKR=lambda s:CPOS((s*.62,.55,.62)); REAR=(-.30,-.98,1.02); REARL=(-.62,-.86,1.10)
def onsets(k,gap=.25,th=.18):
    """where the single steps of a recording begin"""
    if k not in S_: S_[k]=load(k)
    e=np.sqrt(uniform_filter1d(S_[k]**2,int(.008*SR))); e/=e.max(); o=[]; i=0
    while i<len(e):
        if e[i]>th: o.append(i/SR); i+=int(gap*SR)
        else: i+=48
    return o
ACT=lambda x:x/(rms(x[np.abs(x)>.02*np.abs(x).max()])+1e-9)
# ---------- voices ----------
tick('voices ----------')
VD={k:('vox/%s.mp3'%k if os.path.exists(os.path.join(HERE,'vox/%s.mp3'%k)) else 'voices/%s.mp3'%k) for k in {v[0] for v in P.TK.values()}}
smooth=lambda x,r=.40,ms=60:x*(lambda e:(np.maximum(e,.06*e.max())/e.max())**(-r))(np.sqrt(uniform_filter1d(x**2,int(ms/1000*SR)|1)+1e-12))
line=lambda k:(lambda q:smooth(filt(vox(VD[q[0]],q[1],q[2]),70,'high',2)))(P.TK[k])
car=lambda x:np.tanh((filt(filt(x,[170,6800],'band',1),95,'high',2)+.35*filt(x,[1600,3200],'band',1))*2)/2
LV=dict(d10a=-19.5,d10b=-20,d10c=-19.5,d11a=-20,d12a=-19,d13=-20,d15=-20,d16=-20.5,d24=-15.5,d30=-16.5,n10a=-18.5,n11a=-18.5,n12a=-18.,n13=-18.5,n16=-18.5,n17=-18.5,n18=-17.5,n24=-15.5,r01=-10.,o03=-9.,m02=-11.5)
me=Z(); ni=Z(); nn=np.zeros(int(P.X0F+P.DUR*30)+2)
for k in P.TK:
    if k not in B or k not in LV: continue
    x=lv(line(k),LV[k])
    if k[0]=='d': add(me,B[k],x)
    elif k[0]=='n':
        add(ni,B[k],car(x)); e=np.sqrt(uniform_filter1d(x**2,int(.05*SR))); f0=(B[k]+P.X0)*30
        for f in range(int(f0),int(f0+len(x)/SR*30)+1):
            u=int((f-f0)/30*SR)
            if 0<=u<len(e) and f<len(nn): nn[f]=max(nn[f],e[u]/e.max())
    elif k[0]=='m': obj('driver',put(B[k],x),man,2.2,.45,wet=.30)
    elif k[0]=='o': obj('other',put(B[k],x+.45*filt(x,220,'low',2)),CPOS((-.36,.02,1.12)),2.6,.55,True,.16,muf=.10)
    elif k[0]=='r':
        for s in (-1,1): obj('survey',put(B[k],car(x)*.8),SPKR(s),2.4,.65,True,.20,muf=.16)
np.savez(os.path.join(HERE,'voice8.npz'),n=nn.astype('f4'))
obj('driver',put(.45,lv(vox('vox/behind_1.mp3',.05,2.5),-13.)),man,1.3,.4,wet=.30,muf=.55)
obj('driver',put(4.10,np.r_[lv(vox('vox/run_2.mp3',.20,.80),-15.5),lv(vox('vox/run_2.mp3',1.12,1.72),-15.5)][:int(1.12*SR)]),man,2.5,.45,wet=.42)
vd='voices/s12_1.mp3'; x=lv(vox(vd,.10,1.27),-12.5); nina=put(P.ASK,car(x)); yes=put(P.YES,lv(vox(vd,2.17,2.83),-11.))
for s in (-1,1): obj('nina',nina*.8+ni*.62,SPKR(s),3.2,.40,True,.24,muf=.5)
obj('other',yes+.5*filt(yes,220,'low',2),lambda x:(-.30,-.15,1.10),3.4,.42,True,.26,muf=.45)
me=me+put(P.GRAB+.03,lv(vox('vox/grab_2.mp3',.58,.95),-17))+put(P.GRAB+.32,lv(vox('vox/grab_1.mp3',1.02,1.30),-17))+put(2.66,lv(vox('vox/grab_1.mp3',1.56,2.16),-18)); head('me',me+.3*filt(me,260,'low',1),.18); r=oaconvolve((me*up(ins))[:,None]*np.ones(2),CAB,axes=0)[:n]*.20; b_('me')[:]+=r; b6('me')[:,4:6]+=r*.5
# ---------- the truck stops ----------
tick('the truck stops ----------')
F=lambda f:f-P.X0                                                                    # a moment of the film
ti=bedcut(load('truckidle'),4); ti/=rms(ti); rev=np.interp(t,[F(50.5),F(51.9),F(53.5),P.STOPT,P.STOPT+1.2],[1.55,1.5,1.25,1.1,1.]); obj('truck',ti*db(-20.5)*env([(F(51.0),-70),(F(52.4),2),(P.STOPT,1),(P.STOPT+1.5,0),(40,0)])*(.85+.15*rev),TRKP(9.,1.2),10.,.62,wet=.12,muf=.55,lfe=.35,side=3.)
obj('truck',put(P.STOPT-1.72,filt(sec('truckbrake',11.55,14.2,.25,.7),200,'high',1)/.37*db(2.)),TRKP(1.),10.,.55,wet=.10,muf=.52)       # the old brakes squeal ...
obj('truck',put(P.STOPT+.30,nm(sec('airbrake',.0,1.6,.002,.5))*db(-2.)),TRKP(3.),10.,.55,wet=.30,muf=.50); obj('truck',put(P.STOPT+1.15,nm(sec('airbrake',4.2,5.4,.01,.3))*db(-9.)),TRKP(3.),10.,.55,wet=.30,muf=.50)          # ... and the air goes out
obj('truck',put(P.TDOOR-.03,nm(sec('cabdoor',2.84,4.1,.004,.3))*db(-4)),TRKP(12.,1.9),10.,.55,wet=.4,muf=.50); obj('truck',put(P.TSHUT-.06,body(nm(sec('cabdoor',5.28,6.4,.004,.3)),1.)*db(1)),TRKP(12.,1.9),10.,.55,wet=.4,muf=.50)
# ---------- his boots, and the bat behind him ----------
tick('his boots, and the bat behi')
BO=onsets('boots',.42,.10); RA=onsets('run_asphalt',.2,.2); GR=onsets('gravel',.25,.2); FEET=lambda s:(lambda x:feetm(x)+np.array([s*.12,0,0]))
for i,(a_,s) in enumerate([q for q in P.MSTEP if q[0]<P.LEAP]):
    v=float(P.mv(a_)); 
    if v<.35: continue
    k=BO[(i*7)%len(BO)]; run=v>2.6; x=lv(sec('boots',max(0,k-.01),k+.30,.004,.1),-17+4*run); obj('steps',put(a_-.01,x+.5*filt(x,190,'low',2)),FEET(s),3.,.62,wet=.12,muf=.55)
    w=[.43,.95,1.31,2.20,2.66,3.11,4.51,6.34,7.76][(i*4)%9]; obj('steps',put(a_-.02,lv(sec('run_puddle',w-.03,w+.24,.004,.12),-20+6*run)),FEET(s),3.,.62,wet=.1,muf=.50)
def drag():
    """one long scrape out of the single ones, without a gap: nails and wood on wet asphalt"""
    P_=[('batdrag2',3.98,7.40),('batdrag',2.85,5.25),('batdrag2',8.15,11.75),('batdrag',6.1,8.65),('batdrag2',.05,3.05),('batdrag',9.5,11.95),('batdrag2',12.75,15.6),('batdrag',.05,2.1),('batdrag',12.75,15.2)]; a=Z(); q=P.TSHUT+1.6; i=0
    while q<P.STAND+.4: f,u,v=P_[i%9]; x=ACT(sec(f,u,v,.18,.22)); add(a,q,x); q+=v-u-.20; i+=1
    return a
dv=np.array([P.mv(x) if x<P.STAND+.3 else 0. for x in _tc]); dp=np.array([.62+.55*max(0,math.cos(2*math.pi*(2*P.mp(x)-.18))) if x<P.STAND+.3 else 0. for x in _tc]); dr=drag()*up(np.clip(dv/1.9,0,1.2)*dp); dr=dr+.5*filt(dr,[1800,6500],'band',1); BATP=lambda x:feetm(x)+np.array([.32,.62,.0])
obj('bat',dr*db(-15.5),BATP,5.5,.80,wet=.14,muf=.44)
obj('bat',put(P.L_(88.35),lv(sec('coatrun',2.,2.7,.05,.25),-30)),man,3.,.5,muf=.5); obj('bat',put(P.L_(89.05),lv(filt(sec('slap',.68,1.0,.004,.12),900,'low',1),-23)),man,3.,.5,muf=.5)          # it goes up on his shoulder
# ---------- he comes over the bonnet ----------
tick('he comes over the bonnet --')
S1=P.SLAM1; HOOD=(.10,1.90,1.0); obj('bat',put(P.LEAP-.02,sec('whoosh',0,.45,.01,.08,-21)),man,1.8,.5,muf=.5)
obj('bat',put(S1-.055,body(nm(sec('hoodjump',22.67,24.4,.004,.6)),1.4)*db(2.5)),HOOD,1.3,.5,True,wet=.55,lfe=1.); obj('bat',put(S1-.03,body(nm(sec('bonnet',.29,1.25,.002,.3)),1.3)*db(-1.)),(-.25,1.75,1.0),1.3,.5,True,wet=.5,lfe=.6); obj('bat',put(S1+.075,nm(sec('hoodmove',10.86,11.6,.002,.2))*db(-6)),(-.35,1.55,1.05),1.2,.5,True,wet=.4)
obj('bat',put(S1+.02,lv(sec('rattle',2.2,3.4,.004,.5),-22)),(.15,.75,.95),.8,.5,True); obj('bat',put(S1+.33,nm(sec('nailscratch',.02,.68,.03,.12))*db(-13.5)),(-.30,1.45,1.02),1.1,.6,True,wet=.35)          # the nails over the paint as he pulls the bat up
for a_,c0,c1,g,px in ((S1+.62,2.08,2.62,-15,.25),(S1+.95,4.38,4.95,-14,-.1),(-4.62,6.62,7.4,-13.5,.3),(-4.05,3.7,4.2,-17,-.2),(-2.55,8.05,8.7,-14.5,.25),(-1.85,8.78,9.4,-14,-.1),(-1.05,10.18,10.75,-14.5,.2),(-.35,11.72,12.5,-13.5,.1),(1.02,.44,1.0,-17,.2),(1.62,2.6,3.2,-17,-.1),(2.86,14.2,14.9,-15,.1),(3.30,4.38,4.95,-16,.3)): obj('bat',put(a_,filt(nm(sec('hoodmove',c0,c1,.01,.15)),1500,'low',1)*db(g+3)),(px,1.85,1.0),1.1,.5,True,wet=.35,lfe=.3)
GL=(.02,1.02,1.22); H1=P.BLOW1
obj('bat',put(H1-.19,sec('whoosh',0,.45,.01,.08,-22)),lambda x:(-.25,1.45,1.7),muf=.6); obj('bat',put(H1-.02,nm(sec('windshield',4.42,6.4,.002,.5))*db(2.)),GL,.95,.6,True,wet=.5,lfe=.9); obj('bat',put(H1-.02,body(nm(sec('bonnet',.31,1.2,.002,.3)),1.2)*db(-3.5)),(.1,1.2,1.1),1.2,.6,True,lfe=.6); obj('bat',put(H1+.45,filt(nm(sec('windshield',2.55,3.15,.05,.2)),3500,'high',1)*db(-15)),(.1,.95,1.15),1.,.75,True)          # the glass goes on cracking
obj('bat',put(P.HIT-.19,sec('whoosh',0,.45,.01,.08,-24)),lambda x:(-.25,1.45,1.7)); obj('bat',put(P.HIT-.02,nm(sec('windshield',.33,2.0,.002,.5))*db(1.5)),GL,.95,.6,True,wet=.5,lfe=.8); obj('bat',put(P.HIT-.02,body(nm(sec('bonnet',.31,1.2,.002,.3)),1.2)*db(-3)),(.1,1.7,.98),1.2,.6,lfe=.6,muf=.8)
obj('bat',put(P.HIT+.62,filt(nm(sec('windshield',2.55,4.2,.1,.5)),3500,'high',1)*db(-13)),(.1,.95,1.15),1.,.75,True)
# the glass itself: a car window breaking, recorded inside a car, and the small cracks that run on through the windshield
for a_,g1,g2 in ((H1,12.,6.),(P.HIT,8.,2.)):
    obj('glass',put(a_-.02,filt(nm(sec('carwin',15.51,17.0,.002,.7)),180,'high',1)*np.exp(-np.maximum(0,np.arange(int(1.49*SR))/SR-.12)*1.6)*db(g1)),GL,.95,.6,True,wet=.35); x=nm(sec('debris',1.0,3.0,.02,1.2))*np.exp(-np.arange(2*SR)/SR*1.5); obj('glass',put(a_+.05,x*db(g2)),(.10,.98,1.18),1.,.6,True,wet=.3)
obj('bat',put(P.BANG-.17,sec('whoosh',0,.45,.01,.08,-23)),(1.1,1.5,1.5),3.,.5); obj('bat',put(P.BANG-.02,body(nm(sec('bonnet',.32,1.27,.002,.3)),1.)*db(1)),(.75,1.25,1.05),4.,.5,wet=.6,lfe=.5); obj('bat',put(P.BANG-.01,nm(sec('windshield',2.16,3.2,.002,.4))*db(-12)),(.75,1.25,1.05),3.2,.5,wet=.6)
# ---------- the one behind him: a breath, leather, a belt that opens ----------
tick('the one behind him: a breat')
def hb(t0,a,b,g): x=ACT(filt(sec('hisbreath',a,b,.25,.35),[90,5600],'band',1)); obj('behind',put(t0,x*db(g)),REARL,.5,.5,True,.10)
hb(F(69.05),10.05,12.6,-40); hb(F(77.95),0.6,3.0,-44); hb(F(88.95),17.25,19.2,-38); hb(F(91.15),24.95,27.0,-31)
sl_=lambda x,k:np.interp(np.arange(int(len(x)/k))*k,np.arange(len(x)),x)
for t0,a,b,g in ((F(66.0)-.4,.1,.9,-44),(F(80.75),.9,1.88,-41),(F(87.05),.1,.9,-36),(F(90.55),.5,1.88,-37)): obj('behind',put(t0,filt(sl_(ACT(sec('creak',a,b,.08,.25)),.72),2600,'low',1)*db(g)),REAR,.5,.5,True,.2)
obj('belt',put(P.BELT-.012,nm(sec('unbuckle',.0,.55,.001,.08))*db(5.)),(-.10,-.80,.62),.8,.5,True,.30); obj('belt',put(P.BELT+.16,ACT(sec('unbuckle',1.36,2.0,.02,.15))*db(-19)),(-.45,-.85,.95),.8,.5,True,.2)
head('belt',filt(put(P.UNBK-.012,nm(sec('unbuckle',.0,.55,.001,.08))*db(-15)),5000,'low',1),0.,.5)                                                # his own belt
q=np.arange(int(.40*SR))/SR; dg=(np.sin(2*np.pi*880*q)+.5*np.sin(2*np.pi*1318.5*q))*np.exp(-q/.10)*np.minimum(1,q/.003)
for i in range(3): [obj('chime',put(P.BELT+.28*(2*i+1),car(dg*db(-27))),SPKR(s),1.6,.4,True,.2) for s in (-1,1)]          # the car tells that a belt is open
SHR=eyeoff(.17,-.10,-.20); obj('grab',put(P.GRAB-.05,sec('grab',*P.CUTG,.006,.12,-12)),SHR,.25,.5,True,.15); obj('grab',put(P.GRAB+.34,sec('grab',*P.CUTG2,.01,.12,-15)),SHR,.25,.5,True,.15); obj('grab',put(P.GRAB-.01,body(filt(nm(sec('slap2',.02,.4,.002,.15)),600,'low',2),1.2)*db(-9)),SHR,.25,.5,True,.1)
DR=(-.78,.10,.92); DEDGE=lambda x:(lambda a:(-.80-1.02*math.sin(a),.80-1.02*math.cos(a),.95))(math.radians(P.dooropen(min(x,P.DUR)))); obj('door',put(P.DOOR-.64+.02,nm(sec('door_open',.0,1.15,.005,.1))*db(-5)),DR,.6,.6,True,.3)
obj('door',put(P.DOOR+.40,filt(nm(sec('bonnet',.32,.8,.003,.2)),500,'low',1)*db(-15)),(-1.0,.7,.8),1.,.6); sh=nm(sec('door_shut',*P.CUTS,.003,.5)); obj('door',put(P.SLAM-P.SHPK,body(sh,1.)*db(-.5)),DEDGE,4.2,.5,wet=.7,lfe=.6)
# ---------- what Daniel does in the seat ----------
tick('what Daniel does in the sea')
CL=((8.75,9.45),(5.9,6.6),(2.1,2.9),(9.5,10.3),(4.1,4.9)); cn=0; HP=dict(w=(-.46,.42,.93),wt=(-.05,.45,1.0),wl=(-.10,.42,.93),wi=(-.10,.42,.93),low=(-.45,.33,.80),arm=(.02,.05,.72),talk=(-.05,.33,.98),talk2=(-.05,.33,.98),thigh=(-.22,.12,.66),knee=(-.20,.25,.66),door=(-.68,.15,.85),guard=(-.10,.36,1.12),guard2=(-.02,.27,.98),shield=(-.50,.35,1.15),palm=(-.50,.40,1.1),palm2=(-.50,.36,1.05),lk0=(-.65,.40,.95),lk1=(-.72,.48,.95),test=(-.3,.4,1.0))
for K_ in (P.RKP,P.LKP):
    for (a_,x_),(e_,y_) in zip(K_,K_[1:]):
        if x_==y_ or e_<F(52.6) or x_ not in HP or y_ not in HP: continue
        p0,p1=np.array(HP[x_]),np.array(HP[y_]); d_=max(.12,np.linalg.norm(p1-p0)); sp=d_/max(e_-a_,.08); g=float(np.clip(-37+7*np.log2(sp/.45),-42,-25)); c0,c1=CL[cn%5]; cn+=1; L_n=min(c1-c0,max(.32,(e_-a_)*.95)); obj('hands',put(a_+.06*(e_-a_),filt(lv(sec('cloth',c0,c0+L_n,.07,.14),-20)*db(g+22),5200,'low',1)),(p0+p1)/2,.6,.5,True,.22)
        if y_ in ('thigh','knee','arm','door'): obj('hands',put(e_-.05,filt(lv(sec('slap',.68,1.0,.004,.12),-20),1000,'low',1)*db(-17)),p1,.6,.5,True,.25)
        if y_ in ('w','wl','wt','low'): obj('hands',put(e_-.06,lv(sec('hands',25.2,25.75,.02,.15),-20)*db(-17+4*(e_>P.LEAP))),p1,.6,.5,True,.25)
bt=lambda t0,g,p,a=.12:obj('hands',put(t0-.015,nm(sec('button',a,a+.30,.003,.08))*db(g)),p,.6,.5,True,.3)
bt(P.CLICKT,-23,HP['lk1'],2.15)
for i,(px,py) in enumerate(((-.80,.45),(.80,.45),(.80,-.60),(-.80,-.60))): obj('lock',put(P.CLICKT+.05+.075*i,nm(sec('lock',.98,1.45,.004,.1))*db((-14,-15,-15,-14)[i])),(px,py,.95),.8,.5,True,.3)          # the four locks, once around him
obj('hands',put(P.OFFL-.02,nm(sec('ignition',.80,.95,.003,.04))*db(-24)),(-.30,.6,.85),.6,.5,True,.3)
for t0,a,b,g in ((F(52.9),6.6,7.3,-34),(F(58.0),2.45,3.3,-36),(F(63.0),6.6,7.3,-36),(F(74.6),2.45,3.3,-32),(F(82.2),6.6,7.3,-35),(P.GLANCE,2.45,3.3,-34),(S1+.03,2.45,3.6,-20),(H1+.03,6.6,7.3,-22),(-1.0,2.45,3.3,-25)): obj('hands',put(t0,filt(lv(sec('seat',a,b,.04,.3),-20),4200,'low',1)*db(g+22)),(-.37,-.25,.75),.6,.4,True,.3)
def wipe(t0,g): obj('wiper',put(t0-.10,lv(sec('wipe',.05,1.85,.01,.08),-20)*db(g+22)),lambda x:(np.interp(x,[t0,t0+.8,t0+1.6],[.62,-.55,.62]),1.0,1.2),1.,.4,True,.3)
for q,g in zip(P.WIPES,(-20,-22,-21)): wipe(q,g)
# ---------- his feet, hands, clothes, outside ----------
tick('his feet, hands, clothes, o')
STEP_=[1.85,2.13,2.40,2.70,2.97,3.26,3.54,3.83,4.12,4.42,4.70,5.00,5.29,8.49,9.21]; PU=[.43,.95,1.31,2.20,2.66,3.11,4.51,6.34,7.76]
FT=[(P.OUT+.16,-1,.6),(P.OUT+.40,1,.75)]+[(a,s,1.) for a,s in P.STR]+[(a,s,.34) for a,s in P.SHUF]; near=min(P.STR,key=lambda q:abs(q[0]-P.PUD))[0]
for i,(a_,s,v) in enumerate(FT):
    p=eyeoff(s*.11,.12,-1.55); gv=float(P.ss((-P.eye(a_)[0]-4.75)/.5)); q=1-.85*gv
    k=STEP_[(i*4)%len(STEP_)]; x=lv(sec('run_asphalt',k-.045,k+.21,.004,.09),-15); x=x+.8*filt(x,170,'low',2); obj('feet',put(a_-.045,x*v*q*db(1.2*math.sin(i*2.4))),p,1.55,.5,wet=.20)
    w=PU[(i*2)%len(PU)]; big=a_==near; obj('feet',put(a_-.03,(lv(sec('run_puddle',2.17,2.62,.004,.2),-10) if big else lv(sec('run_puddle',w-.03,w+.24,.004,.12),-19.5))*v*q),p,1.55,.5,wet=.25)          # wet road under every step, one deep puddle
    if gv>.02: k=GR[(i*5)%len(GR)]; obj('feet',put(a_-.012,lv(sec('gravel',max(0,k-.012),k+.26,.004,.09),-15.5)*v*gv),p,1.55,.5,wet=.18)          # the stones beside the road
for a_,s,g in ((P.FALL,-1,-4),(P.FALL+.05,1,-6)): obj('feet',put(a_-.03,nm(sec('slap2',.01,.7,.002,.3))*db(g-3)),eyeoff(s*.2,.35,-.5),.6,.5)
obj('feet',put(P.FALL-.04,body(filt(sec('fall',*P.CUTF,.004,.3,-14),1500,'low',1),1.)),eyeoff(0,-.3,-.45),.5,.5,lfe=.4)
jk=bedcut(load('coatrun'),1.); jk=jk/rms(jk); head('cloth',jk*env([(-50,-75),(P.GRAB,-60),(P.GRAB+.05,-31),(P.OUT,-33),(P.UP,-30),(P.GO,-35),(5.,-37.5),(14.2,-37.5),(15.4,-34),(15.9,-46),(17.,-60),(40,-60)])*.9)
for a_,g in ((P.HALT-.35,-15),(P.HALT-.28,-16)): obj('feet',put(a_,lv(filt(sec('slap',.68,1.1,.003,.14),1500,'low',1),g)),eyeoff(.12,.3,-.75),.6,.5)          # hands on his knees
# ---------- his breath and heart: only from the moment the man stands in front of him ----------
tick('his breath and heart: only ')
br=load('breath'); BP=[1.33,2.43,3.51,4.62,5.72,6.80,7.89,10.07,11.14,12.21]
def breath(t0,p,g,L=.95): return put(t0-.12,lv(cut(br,p-.12,p-.12+L,.04,.15),-20),g)
x=breath(S1+.12,3.51,-7,.42)+breath(S1+.95,1.33,-9,.62)+breath(-4.35,2.43,-9,.62)+breath(-3.38,5.72,-6,.40)
for i,a_ in enumerate((-.02-.0,)): x=x+breath(a_,6.80,-10,.40)
x=x+breath(.62,1.33,-8,.6)+breath(1.64,3.51,-6,.38)+breath(3.08,4.62,-3.5,.62); a_=3.98; i=0
while a_<P.HALT-.3: x=x+breath(a_,BP[i%10],[-2.,-2.5][i%2],.74); a_+=2/P.STEP*np.interp(a_,[4,6.,9.],[1.02,1.,.95]); i+=1                                       # one breath every two steps
pp=np.array([P.pantp(x_) for x_ in _tc])
for j in range(int(np.interp(P.HALT-.3,_tc,pp))+1,int(pp[-1])+1): a_=float(np.interp(j,pp,_tc)); x=x+breath(a_,BP[(i+j)%10],float(np.interp(a_,[P.HALT,17.2,19,23,28,33],[-1.,-4.,-7.5,-10,-13,-17])),.80)
x=x*np.interp(t,[0,P.LOOK1+.2,P.LOOK1+.5,P.BACK1-.1,P.BACK1+.3,40],[1,1,.55,.55,1.,1.]); head('breath',x*.9)
hh=load('heart'); HB=[.04,1.27,2.5,3.73,4.95,6.18,7.4]; a_=P.STARE+.5; h=Z(); i=0
while a_<P.BLACK-.2: g=np.interp(a_,[P.STARE,P.STARE+4,P.RUSH,S1,S1+.3,-1.,1.5,P.GRAB,P.GRAB+.1,P.OUT+.5,P.GO,P.LOOK1+.3,P.LOOK1+.6,P.SLAM,P.BACK1+.3,P.LIGHTS,P.LOOK2,14,P.HALT,P.ROLLBY,P.FIVE,P.AWAY+1,30],[-26,-19,-15,-13,-6,-9,-8,-7,-3,-9,-14,-14,-8,-8,-15,-12,-10,-10,-9,-8,-7,-13,-24]); q=cut(hh,HB[i%7]-.03,HB[i%7]+.30,.01,.08); add(h,a_-.03,nm(q),db(g)); a_+=60/np.interp(a_,[P.STARE,P.RUSH,S1,-1,2,4,14,17,24,30],[82,92,132,122,140,150,172,150,122,98]); i+=1
h=body(filt(h,600,'low',1),1.4)*.75; head('heart',h); b6('heart')[:,3]+=filt(h,120,'low',2)*.7
# ---------- his car ----------
tick('his car ----------')
hz=load('hazard'); TK=(0.,1.41,2.82,4.23); TF=(.325,1.035,1.735,2.445); HZP=CPOS((-.35,.62,.80))
for i in range(int(-T0*1.42)-1,int(P.DUR*1.42)+2):
    a0=i/1.42-.18
    if P.hazard(min(P.DUR,a0+.10))<.3 or a0>P.AWAY+4: continue
    lo=0 if a0<S1 else -1; obj('hazard',put(a0,nm(cut(hz,TK[i%4],TK[i%4]+.12,.002,.05))*db(-21+lo)),HZP,.6,.9,True,.25,muf=.6 if a0>13 else 1.); obj('hazard',put(a0+.36,nm(cut(hz,TF[i%4],TF[i%4]+.11,.002,.05))*db(-24+lo)),HZP,.6,.9,True,.25,muf=.6 if a0>13 else 1.)
CARP=CPOS((0.,1.6,.6)); obj('car',put(P.LIGHTS-.03,nm(sec('relay',.0,.26,.002,.08))*db(-1)),CARP,9.,.5,wet=.6); obj('car',put(P.LIGHTS+.16,nm(sec('relay',.25,.48,.002,.08))*db(-4)),CARP,9.,.5,wet=.6)
yc=np.array([P.cary(min(x,P.DUR)) for x in _tc]); sp=up(np.abs(np.gradient(yc,1/CR))); ev=load('ev'); ea=load('evaway'); mo=Z(); add(mo,9.32,ACT(cut(ev,1.95,7.0,.08,.6))); a_=13.6
while a_<P.DUR: L=min(6.5,P.DUR+.1-a_); add(mo,a_,ACT(filt(cut(ea,16.6,16.6+L,.6,.7),160,'high',1))); a_+=5.8
obj('car',mo*db(-15)*np.interp(sp,[0,.15,.5,2,5,9,14],[.16,.25,.7,1.,1.25,1.3,1.3])*(t>9.2),CARP,7.,.6,wet=.35)
ty=filt(bedcut(load('rain_asphalt'),40),[500,5200],'band',1); ty/=rms(ty)
for s in (-1,1): obj('car',ty*db(-22.5)*np.clip(sp/4.5,0,1.7)*(t>9)*(1+.25*np.sin(2*np.pi*np.cumsum(sp)/SR/2.1)),CPOS((s*.8,1.5,.1)),5.,.75,wet=.3)      # tyres on the wet road
for i,f_ in enumerate((659.3,784.,987.8,1174.7,1318.5)): x=np.sin(2*np.pi*f_*q)*np.exp(-q/.11)*np.minimum(1,q/.004); [obj('survey',put(P.FIVE+.45+i*.085,car(x*db(-14))),SPKR(s),2.4,.65,True,.2,muf=.16) for s in (-1,1)]          # five stars
# ---------- the man with the bat again ----------
tick('the man with the bat again ')
for i,(a_,s) in enumerate(P.MSTEP2): v=float(P.m2v(a_)); k=BO[(i*5)%len(BO)]; x=lv(sec('boots',max(0,k-.01),k+.30,.004,.1),-15); obj('steps',put(a_-.01,(x+.5*filt(x,190,'low',2))*np.clip(v/2.5,.35,1)),FEET(s),3.,.7,wet=.25); w=PU[(i*4)%9]; obj('steps',put(a_-.02,lv(sec('run_puddle',w-.03,w+.24,.004,.12),-18)*np.clip(v/2.5,.3,1)),FEET(s),3.,.7,wet=.25)
x=Z()
for i,a_ in enumerate((26.2,27.15,27.9-.75+.4,30.05-.15,31.6,32.9)): add(x,a_-.12,lv(cut(br,BP[(i*3+1)%10]-.12,BP[(i*3+1)%10]+.62,.04,.15),-20),db((-1,1,-2,-5,-6,-9)[i])*.72)
x=sl_(x,1.0); obj('driver',filt(x,3600,'low',1),man,1.6,.6,wet=.2)
# ---------- the rain, all round him ----------
tick('the rain, all round him ---')
o_=1-up(ins); st=np.interp(t,[F(50),F(60),F(84),S1,0,40],[-5.5,-6.,-5.,-2.5,0,0]); hush=env([(-50,0),(P.LEAP-.10,0),(P.LEAP+.05,-9),(S1-.03,-9),(S1,0),(P.BELT-.10,0),(P.BELT-.02,-6),(P.BELT+.30,-6),(P.BELT+.5,0),(40,0)])
ro=load('roof',False); ro=bedcut(ro,5); ro/=rms(ro); r_=ro*(db(-27.5+st)*hush*(up(ins)*(1-.15*up(opn))))[:,None]; b_('rain')[:]+=r_; b6('rain')[:,[0,1]]+=r_*.7; b6('rain')[:,[4,5]]+=r_[:,::-1]*.8; dp_=bedcut(load('drips',False),6); dp_/=rms(dp_); r_=dp_*(db(-31+st)*hush*up(ins))[:,None]; b_('rain')[:]+=r_; b6('rain')[:,[0,1]]+=r_*.6; b6('rain')[:,[4,5]]+=r_[:,::-1]*.7
ra=load('rain_asphalt'); rl=load('rain_leaves'); ra/=rms(ra); rl/=rms(rl); cal=np.interp(t,[14,17,24,40],[1,.8,.62,.55])*np.interp(t,[S1-1,0],[.55,1])
for i,az in enumerate((-150,-90,-30,30,90,150)): q_=math.radians(az); obj('rain',bedcut(ra,3+i*12.3)*db(-33.)*(.25+.75*o_)*cal,lambda x,q_=q_:P.eye(min(x,P.DUR))+np.array([math.sin(q_)*3,math.cos(q_)*3,-1.5]),3.,0.,wet=.0,side=2.)
for i,(x0,dy) in enumerate(((-9.,6.),(-9.,-7.),(6.5,6.),(6.5,-7.))): obj('rain',bedcut(rl,2+i*19.)*db(-32.5)*(.18+.82*o_)*cal,lambda x,x0=x0,dy=dy:(x0,P.eye(min(x,P.DUR))[1]+dy,2.6),7.,.5,wet=.05,side=3.)      # leaves: a wall of rain on each side of the road
# ---------- fear under it all ----------
tick('fear under it all ---------')
d=load('hdrone',False); d=bedcut(d,6); d/=rms(d); e=env([(-50,-75),(F(66),-70),(F(71.4),-50),(F(76),-46),(F(82),-45),(P.STARE-.05,-41),(P.STARE+.2,-37),(F(88),-36),(P.RUSH,-33),(P.LEAP-.05,-29),(P.LEAP+.02,-80),(S1-.01,-80),(S1+.05,-28),(-4.5,-35),(H1,-34),(H1+.1,-31),(-2,-35),(P.HIT,-34),(P.GRAB-.25,-32),(P.GRAB-.05,-31),(P.GRAB+.05,-28),(P.OUT,-33),(P.GO,-40),(P.LOOK1+.2,-37),(P.ASK+.9,-32),(P.YES-.12,-30),(P.YES-.06,-80),(P.SLAM+.4,-80),(P.BACK1+.5,-40),(P.LIGHTS-.05,-36),(P.LIGHTS+.05,-31),(P.LOOK2,-33),(P.LOOK2+.6,-29),(13.,-31),(P.HALT,-37),(P.SURV,-41),(P.ROLLBY,-36),(P.FIVE-.35,-30),(P.FIVE-.2,-80),(P.FIVE+1.4,-80),(P.AWAY+2,-46),(P.SAW+2.,-44),(P.SAW+3.2,-34),(P.MYC-.1,-36),(P.MYC,-70),(40,-90)]); y=filt(d,650,'low',1)*e[:,None]; b_('dread')[:]+=y; b6('dread')[:,[0,1]]+=y*.6; b6('dread')[:,[4,5]]+=y*.8; b6('dread')[:,3]+=filt(y.mean(1),110,'low',2)*.8
x=sec('strings',.45,10.4,2.5,.004); x=lv(filt(x,[220,3600],'band',1),-20)*np.linspace(.10,1,len(x))**1.6; x=put(P.LEAP+.02-len(x)/SR,x*db(-7.5)); b_('dread')[:]+=x[:,None]*np.array([1.,.8]); b6('dread')[:,4]+=x*.8; b6('dread')[:,5]+=x*.65; b6('dread')[:,:2]+=x[:,None]*.4          # grows for ten seconds and stops dead when he jumps
l_=load('lfe',False); l_=bedcut(l_,3); l_/=rms(l_); y=filt(l_,70,'low',2)*env([(-50,-70),(P.STAND,-60),(P.STARE+.2,-30),(P.RUSH,-33),(P.LEAP,-28),(P.LEAP+.03,-90),(S1,-90),(S1+.02,-26),(-4,-60),(40,-90)])[:,None]; b_('dread')[:]+=y; b6('dread')[:,3]+=y.mean(1)
bo=body(nm(load('boom2')),1.); mt=sec('metal',91.,96.5,1.2,2.2); obj('dread',put(F(68.7),lv(filt(mt,[90,2200],'band',1),-20)*db(-9)),(14.,-9.,3.),16.,.5,wet=.8,muf=.45)
for a_,g in ((P.STARE+.1,-20),(S1,-9),(H1,-14),(P.HIT,-13),(P.GRAB+.01,-10.5),(P.LIGHTS+.02,-9),(P.FIVE+.62,-15),(P.BLACK+.02,-8)): x=put(a_-.55,bo,g) if a_!=S1 else put(S1-.02,bo[int(.53*SR):]*np.minimum(1,np.arange(len(bo)-int(.53*SR))/96.),g); b_('dread')[:]+=x[:,None]; b6('dread')[:,3]+=x*.8; b6('dread')[:,:2]+=x[:,None]*.4
# ---------- kept for the mixing desk (mix8.py) ----------
W_='/dev/shm/b8'; os.makedirs(W_,exist_ok=True)
for k in BUS: np.save(f'{W_}/{k}.2.npy',np.asarray(BUS[k],'f2')); np.save(f'{W_}/{k}.6.npy',np.asarray(b6(k),'f2'))
np.savez(W_+'/voice.npz',me=me.astype('f4'),ni=ni.astype('f4')); tick('ready')
