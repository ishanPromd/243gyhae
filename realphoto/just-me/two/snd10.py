"""3D sound of the run: every sound hangs on a real point of the scene and is heard from where his eyes are, turned with his head.
python snd10.py LIBDIR - KEMAR.npz OUTBASE -> OUTBASE.wav (headphones/phones), OUTBASE_51.wav (six speakers), OUTBASE_side.npz (for the check)"""
import sys,os,types,math,subprocess,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import act9 as P; from act9 import ease,ss; import one9 as N1; import end9 as E
LIB,_,KEM_,OUT_=sys.argv[1:5]; W0,W1=[float(x) for x in os.environ['WIN'].split(',')]
T00=W0; P.DUR=P.L_(W1); T0=P.X0-T00; M=types.SimpleNamespace(DUR=P.DUR+T0+.2,AT={}); src=open(os.environ['A3']).read(); sys.argv=['x',LIB,'-',KEM_]; exec(src[src.index('import os, subprocess'):src.index('Q = np.arange(0')].replace('import motion as M','')); from scipy.signal import oaconvolve; t=t-T0; _add=add; L_=P.L_; B=P.B
def add(bus,at,s,g=1.): _add(bus,at+T0,s,g)
Z=lambda:np.zeros(n); lv=lambda x,d=-20:x*db(d)/(rms(x[np.abs(x)>.02*np.abs(x).max()])+1e-9); nm=lambda x:x/(np.abs(x).max()+1e-9)
# ---- his head: position and direction for every moment ----
CR=100; _tc=np.arange(int(M.DUR*CR)+2)/CR-T0; EYE=np.array([P.eye(min(x,P.DUR)) for x in _tc]); GZ=np.array([P.gaze(min(x,P.DUR))[:2] for x in _tc]); _w=np.hanning(9); _w/=_w.sum(); GZ=np.stack([np.convolve(np.pad(GZ[:,i],4,'edge'),_w,'valid') for i in (0,1)],1)
ins=np.array([1-float(ease(x+P.X0,E.OUT-.10,.42)) for x in _tc]); opn=np.array([max(.62*float(np.clip((x+P.X0-P.HIT3)/.02,0,1)),min(1.,E.dooropen(x+P.X0)/45.) if x+P.X0>E.DOOR-.05 else 0.) for x in _tc]); up=lambda v:np.interp(t,_tc,v)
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
# ---------- where things are ----------
F=lambda f:f-P.X0; L=P.L_; Le=lambda F_:P.L_(F_-P.SH); import end9 as E; HIT1,HIT2,HIT3,THROW,DROP,GLV1,GLV2,WHL,SN2,GRR,HV,CLICK,RISE,GRABF,PULL1,PULL2,CUT,LAND,GONE,DIE,NEAR=P.HIT1,P.HIT2,P.HIT3,P.THROW,P.DROP,P.GLV1,P.GLV2,P.WHL,P.SN2,P.GRR,P.HV,P.CLICK,P.RISE,P.GRABF,P.PULL1,P.PULL2,P.CUT,P.LAND,P.GONE,P.DIE,P.NEAR; APP=os.environ.get('APP','A'); CLX=os.environ.get('CLX','3')
FW=N1.FW                                                          # his last steps to the car are the same walk
_R=np.array([N1.roady(min(x+P.X0,GONE-.01)) if x+P.X0<112. else N1.roady(min(FW(x+P.X0),N1.STILL-1.0))+N1._FD[1] if x+P.X0<N1.TO else float(N1._RY(min(x+P.X0,LAND))) for x in _tc]); my=lambda x:float(np.interp(x,_tc,_R))
FOOT=lambda s:(lambda x:np.array([P.XM-s*.10,my(x),.05])); PIPE=lambda x:np.array([P.XM-.42,my(x)+1.0,.05]); HOOD=(-.25,1.75,1.0); GLS=(-.25,.78,1.18); HOLE=(-.24,.72,1.20); EARL=(-.52,-.10,1.12); TRK=lambda dy,z=1.:(lambda x:(lambda q:np.array([q[0],q[1]+dy,z]))(P.truck(x)))
ST=[(a,s) for a,s,y in N1.steps_()]; ST2=[(a-N1.FW0+N1.TO,s) for a,s in ST if N1.FW0-1.9<a<N1.FW0+.05]
# ---------- voices ----------
tick('voices')
smooth=lambda x,r=.40,ms=60:x*(lambda e:(np.maximum(e,.06*e.max())/e.max())**(-r))(np.sqrt(np.maximum(uniform_filter1d(x**2,int(ms/1000*SR)|1),0)+1e-12))
line=lambda k:(lambda q:smooth(filt(vox('vox/%s.mp3'%q[0],q[1],q[2]),70,'high',2)))(P.VO[k])
car=lambda x:np.tanh((filt(filt(x,[170,6800],'band',1),95,'high',2)+.35*filt(x,[1600,3200],'band',1))*2)/2
LV=dict(d1=-19.5,d2=-19.5,d3=-19.5,d4=-19.,d5=-20.5,d6=-18.5,d7=-19.,d8=-19.,d9=-13.5,d10=-12.5,n1=-18.5,n2=-18.,n3=-17.5,n4=-17.5,n5=-18.5,n6=-14.5,n7=-13.,n8=-15.5,n8b=-15.,n8c=-14.5,n9=-11.5,b1=-18.,b2=-19.5,b3=-18.,d1b=-20.,d11=-14.5,n10=-8.)
me=Z(); ni=Z()
for k in P.VO:
    if k not in LV or k=='n10': continue
    x=lv(line(k),LV[k]); add(me if k[0]=='d' else ni,P.B[k],x if k[0]=='d' else car(x))
g8=lambda a,b,d:lv(smooth(filt(vox('vox/q8_1.mp3',a,b),70,'high',2)),d)
me=me+put(L(PULL1+.02),g8(.10,.62,-14))+put(L(PULL2-.05),g8(1.0,1.42,-15))
ky=nm(load('keys'))
add(ni,L(38.72),car(cut(ky,4.2,5.32,.02,.03)),db(-15)); add(ni,L(43.02),car(cut(ky,2.1,2.75,.02,.03)),db(-21))              # she types: something on her screen does not fit
for s in (-1,1): obj('nina',ni*.62,SPKR(s),3.2,.40,True,.24,muf=.5)
x=lv(line('n10'),LV['n10']); obj('last',put(P.B['n10'],car(x)*1.25),SPKR(-1),2.2,.80,True,.35,muf=.45)              # her voice from the open car, twenty metres away in the rain
r=oaconvolve((me*up(ins))[:,None]*np.ones(2),CAB,axes=0)[:n]*.20; head('me',me+.3*filt(me,260,'low',1),.30); b_('me')[:]+=r; b6('me')[:,4:6]+=r*.5
# ---------- the truck: far behind, over him on the left, far in front ----------
tick('truck')
en=bedcut(load('truck2'),1.); en/=rms(en); obj('truck',en*db(-13)*env([(-200,-90),(Le(48.),-90),(Le(49.5),-44),(Le(52.),-19),(Le(54.),-9),(Le(57.),-4),(Le(58.4),0),(Le(59.2),2),(Le(60),0),(Le(62),-4),(Le(66),-10),(Le(70),-24),(Le(72.5),-80),(60,-90)]),TRK(16.,1.3),14.,.95,wet=.12,muf=.50,lfe=.9,side=3.)
sp=bedcut(load('spray'),8.); sp/=rms(sp); obj('truck',filt(sp,[300,7000],'band',1)*db(-14.5)*env([(-200,-90),(Le(54.5),-60),(Le(56.8),-20),(Le(58.6),-6),(Le(59),0),(Le(59.9),2),(Le(62),-4),(Le(66),-16),(Le(69),-60),(60,-90)]),TRK(1.,.6),11.,.95,wet=.1,muf=.42,side=3.)
x=nm(sec('truckby',1.21,6.6,.05,1.2)); obj('truck',put(L(P.PASS-3.10),x*db(.5)),TRK(9.,1.2),9.,.35,wet=.15,muf=.42,lfe=.5,side=3.); x=nm(sec('truckaway',5.2,14.2,.6,3.5)); obj('truck',put(L(P.PASS-.2),x*db(-6)),TRK(2.,1.),16.,.55,wet=.2,muf=.45,side=2.)
y=filt(bedcut(load('lfe',False),3),75,'low',2); y/=rms(y); y=y*env([(-200,-90),(Le(55.5),-60),(Le(57.6),-28),(Le(58.6),-16),(Le(58.9),-8.5),(Le(59.35),-12.),(Le(59.7),-11.5),(Le(59.95),-8.5),(Le(60.4),-17),(Le(61.6),-36),(Le(63),-80),(60,-90)])[:,None]; b_('truck')[:]+=y; b6('truck')[:,3]+=y.mean(1)*1.2
for a_,g,px in ((58.88,-2.5,-.45),(58.98,-6.,-.10),(59.42,-13,-.35),(59.90,-3.5,-.25),(60.02,-8,.20)): obj('truck',put(Le(a_),filt(nm(sec('run_puddle',2.10,2.62,.004,.25)),[180,7000],'band',1)*db(g)),(px,.9,1.15),1.,.5,True,.3)              # water thrown against the glass
low=lambda x,f,o=2:filt(x,f,'low',o); kick=lambda x,g,a=1.2:body(nm(x),a)*db(g)
# the car is hit by the air: a deep soft blow on the whole left side, the springs groan each time it swings over, the cabin rattles
_f0=np.arange(Le(58.),Le(62.5),.002); _ro=np.array([P.sway(x)[1] for x in _f0]); _vr=np.abs(np.gradient(_ro,.002)); u_=np.interp(np.arange(n)/SR-T0,_f0,_vr/(_vr.max()+1e-9),left=0,right=0).astype('f4')
w_=bedcut(load('windrain'),22.); w_/=rms(w_); obj('truck',low(w_,420)*u_*db(-2.),(-1.1,.1,1.1),1.6,.6,True,wet=.2,muf=.6,lfe=.5)
for a_,g in ((58.90,13.),(59.93,11.5)): obj('truck',put(Le(a_)-.02,low(kick(sec('bodythud',8.77,10.2,.006,.6),g+1.),420)),(-.95,.1,.95),1.4,.4,True,lfe=1.); obj('truck',put(Le(a_)-.02,low(kick(sec('hooddeep',0,2.0,.006,.9),g-3.),300)),(-.95,.5,.8),1.4,.4,True,lfe=.8)
_tp=[_f0[i] for i in range(1,len(_ro)-1) if (_ro[i]-_ro[i-1])*(_ro[i+1]-_ro[i])<=0 and abs(_ro[i])>.30]
for i,a_ in enumerate(_tp): am_=abs(float(np.interp(a_,_f0,_ro))); u,v=((40.52,41.3),(39.42,40.2),(43.16,43.9),(37.4,38.2))[i%4]; obj('truck',put(a_-.10,low(nm(sec('suspcreak',u,v,.05,.3)),2400,1)*db(-17+3.4*am_)),((-.5 if i%2 else .5),(1.2 if i%3 else -1.1),.45),.9,.35,True,wet=.35,lfe=.3)
for a_,u,g in ((58.92,2.2,-21),(59.55,2.9,-24),(59.94,2.4,-22),(60.6,3.0,-28)): obj('truck',put(Le(a_),lv(sec('rattle',u,u+1.0,.02,.6),g)),(.15,.75,.95),.8,.5,True)
for a_,u,g in ((59.02,6.6,-26),(59.52,2.45,-28),(60.05,6.7,-28)): obj('truck',put(Le(a_),lv(sec('seat',u,u+.8,.04,.3),g)),(-.37,-.25,.75),.6,.4,True)
# ---------- the man: heavy steps and an old pipe pulled over wet asphalt, one jerk per step ----------
tick('man')
BO=onsets('boots',.42,.10)
for i,(a_,s) in enumerate(ST+ST2):
    y_=my(L(a_)); q=1. if s in (1,'r') else -1.
    if y_>9.2: continue                                                                  # he sits in a closed car in the rain: far away nobody hears a boot
    k=BO[(i*7)%len(BO)]; x=lv(sec('boots',max(0,k-.01),k+.34,.004,.12),-20); g=float(np.interp(y_,[4.,9.2],[-3.,-14.])); obj('steps',put(L(a_)-.012,filt(x,260,'low',2)*db(g+4)),FOOT(q),5.,.9,wet=.05,muf=.30)
S3=bedcut(load('steel3'),1.5,.8); S3/=rms(S3); S1=load('steel1'); S2=load('steel2'); tp=np.array([N1.tipspeed(x+P.X0) if P.WALK-.3<x+P.X0<GONE else N1.tipspeed_front(x+P.X0)*P.ease(x+P.X0,115.45,.5) if 115.4<x+P.X0<N1.TO+.1 else 0. for x in _tc]); tp=np.convolve(tp,np.hanning(9)/np.hanning(9).sum(),'same'); a=up(np.clip(tp/.95,0,1.5)); d=S3*a**1.15+.55*filt(S3,1500,'high',1)*a**2.2
ev=[(S1,.98,1.62),(S2,.10,1.55),(S1,2.80,4.45),(S2,7.43,9.1),(S1,5.74,8.3),(S2,19.18,21.6)]
rs=[a_ for a_,s in ST if s not in (1,'r')] or [a_ for a_,s in ST]
for i,a_ in enumerate(rs[::2]): S_['_e'],u,v=ev[i%6][0],*ev[i%6][1:]; x=cut(S_['_e'],u,min(v,u+1.0),.05,.35); x=x/rms(x); add(d,L(a_)+.08,x,.85)              # now and then an edge catches the road and it cries out
IN_=lambda x,f1,f2:filt(filt(x,f1,'low',1),f2,'low',2)+.35*filt(x,[180,420],'band',1)              # through closed windows and doors: the edge is gone, the groan stays
nr=up(np.clip((14.-_R)/9.,0,1)); d=IN_(d,900,2400)*(1-nr)+IN_(d,1500,3600)*nr; obj('steel',d*db(-19.5)*env([(-200,-1.5),(L(75),-1.5),(L(88),0.),(L(94),1.),(L(110),1.),(L(115),-11.),(60,-11.)]),PIPE,8.,.82,wet=.12,muf=.26)
x=cut(S2,13.15,16.7,.35,.6); obj('steel',put(Le(66.2),IN_(x/rms(x),900,2200)*db(-18.5)),(P.XM-.3,P.SPY,.1),8.,.70,wet=.5,muf=.32)              # the first sign: one long quiet scrape far in front
# ---------- he goes round the car: the end of the steel runs slowly along the metal, one side after the other ----------
rg_=np.random.default_rng(21)
def along(F0_,F1_,p0,p1,src,u,g,hi=1.):
    d_=F1_-F0_; x=cut(src,u,u+d_,.14,.20); x/=rms(x); y=cut(src,u+.7,u+.7+d_*.55,.10,.15); y=np.interp(np.arange(len(x))*len(y)/len(x),np.arange(len(y)),y); y/=rms(y); kn=np.arange(0,d_+.3,.17); m=np.interp(np.arange(len(x))/SR,kn,rg_.uniform(.30,1.,len(kn))); m=uniform_filter1d(m,int(.03*SR))
    z=(hi*IN_(x,1700,4000)+.9*filt(y,[110,520],'band',1)+.35*filt(x,[2300,3400],'band',1)*m)*m; p0,p1=np.array(p0,float),np.array(p1,float); obj('steel',put(L(F0_),z*db(g)),lambda q:p0+(p1-p0)*float(np.clip((q-L(F0_))/d_,0,1)),.9,.75,True,wet=.40,lfe=.15)
along(107.40,108.60,(.86,2.0,.85),(.98,1.25,.9),S2,2.2,-21.5); along(108.95,110.20,(1.02,.9,.9),(1.02,-.5,.9),S2,4.1,-18.5); along(111.95,112.90,(.75,-2.2,.9),(-.55,-2.3,.9),S2,8.6,-18.); along(113.15,114.35,(-1.0,-1.5,.9),(-1.0,-.40,.95),S2,15.2,-15.); along(114.58,115.08,(-.93,-.22,1.02),(-.92,.04,1.06),S1,6.35,-12.,.8)
# ---------- the lights die ----------
tick('lights')
for a_,g in ((DIE,-9),(DIE+.22,-14),(DIE+.40,-12),(DIE+.74,-5.5)): obj('car',put(L(a_)-.02,nm(sec('relay',.0,.26,.002,.08))*db(g)),(-.30,.75,.75),.8,.5,True,.3)
q_=np.arange(int(1.3*SR))/SR; x=np.sin(2*np.pi*np.cumsum(420*np.exp(-q_/.42)+38)/SR)*np.exp(-q_/.45)*np.minimum(1,q_/.01); obj('car',put(L(DIE+.74),x*db(-24)),(0.,.9,.8),.8,.5,True,.3)
hz=load('hazard'); TK=(0.,1.41,2.82,4.23); TF=(.325,1.035,1.735,2.445)
_q=np.arange(L(W0),L(min(W1,E.HIT)),.004); _h=np.array([P.hazard(x) for x in _q]); on=_q[1:][(_h[1:]>.3)&(_h[:-1]<=.3)]; of=_q[1:][(_h[1:]<=.3)&(_h[:-1]>.3)]; quiet=lambda x:-3. if x>L(LAND) else 0.
for i,a_ in enumerate(on): obj('hazard',put(a_-.03,nm(cut(hz,TK[i%4],TK[i%4]+.12,.002,.05))*db(-19.5+quiet(a_))),(-.35,.62,.80),.6,.9,True,.25)
for i,a_ in enumerate(of): obj('hazard',put(a_-.03,nm(cut(hz,TF[i%4],TF[i%4]+.11,.002,.05))*db(-22.5+quiet(a_))),(-.35,.62,.80),.6,.9,True,.25)
def wipe(t0,g): obj('wiper',put(t0-.10,lv(sec('wipe',.05,1.85,.01,.08),-20)*db(g+22)),lambda x:(np.interp(x,[t0,t0+.8,t0+1.6],[.62,-.55,.62]),1.0,1.2),1.,.4,True,.3)
for a_ in P.WIPES_F: wipe(L(a_),-19)
# ---------- he lands on the car ----------
tick('hits')
kick=lambda x,g,a=1.2:body(nm(x),a)*db(g)
def bang(t0,x,p,ref=1.2,wet=.5,lfe=.8,cab=True): obj('hit',put(t0,x),p,ref,.5,cab,wet=wet,lfe=lfe)
low=lambda x,f,o=2:filt(x,f,'low',o)
PO=[.17,1.67,3.39,5.56,7.53]; ring=lambda i:sec('pole',PO[i]-.01,PO[i]+1.3,.002,.8)
# he gets onto the car, one thing after the other: the pole knocks on the metal, a palm, a boot on the bumper, the push, and then all his weight
W_=L(N1.HND); bang(W_-.03,low(nm(cut(ring(2),0,.6,.002,.35)),1500)*db(-12.),(-.56,2.24,1.05),1.1,.35,.2); bang(W_-.01,low(kick(sec('slap2',.02,.45,.003,.2),-1.),1300),(-.01,2.2,1.0),1.1,.4,.4); bang(W_,low(nm(sec('hoodmove',2.08,2.62,.01,.15)),1000)*db(-8.),(-.30,2.2,1.0),1.1,.3,.5)
W_=L(N1.BMP); bang(W_-.015,low(kick(sec('bodythud',2.80,4.0,.002,.5),-1.),620),(-.42,2.5,.6),1.3,.4,.9); bang(W_+.02,low(nm(sec('susprattle',4.18,5.1,.02,.3)),2000,1)*db(-11.),(-.40,2.2,.5),1.,.35,.5)
W_=L(P.SHV_); bang(W_,low(nm(sec('suspcreak',39.42,40.3,.04,.3)),2400,1)*db(-9.),(-.45,1.3,.45),.9,.35,.5); bang(W_+.02,filt(lv(sec('jacket',.3,1.0,.05,.3),-20),2600,'low',1)*db(-1.),(-.25,2.5,1.2),1.1,.4,0.); bang(W_+.10,low(nm(sec('hoodmove',14.2,14.55,.01,.15)),1200)*db(-7.),(-.2,2.2,1.0),1.1,.3,.5)
# a great weight comes down on the bonnet: one knee, the other knee, the hands; no crash, a deep soft blow, then the springs groan and swing out
bang(L(LAND)+.075,low(kick(sec('bodythud',2.80,4.0,.002,.5),1.5),620),(-.40,2.0,1.0),1.4,.45,.9); bang(L(LAND)+.135,low(kick(sec('slap2',.02,.45,.003,.2),-3.),1200),(-.05,1.70,1.02),1.3,.4,.3); bang(L(LAND)+.10,low(nm(cut(ring(3),0,.8,.002,.4)),1700)*db(-9.),(-.60,1.8,1.05),1.1,.35,.2)
W_=L(LAND); bang(W_-.05,low(kick(sec('bodythud',8.77,10.2,.003,.5),1.),700),HOOD,1.4,.4,1.); bang(W_-.03,low(kick(sec('hooddeep',0,2.6,.002,1.),4.5),1300),HOOD,1.4,.5,1.); bang(W_+.10,low(kick(sec('hoodjump',22.68,24.4,.004,.6),-3.),1500),(-.05,1.6,1.0),1.4,.45,.8)
for a_,u,v,g,p in ((.02,4.18,5.1,-7.,(-.30,1.2,.55)),(.36,40.52,41.35,-9.,(-.55,1.3,.45)),(.74,39.42,40.3,-13.,(.45,1.3,.45)),(1.10,43.16,43.9,-16.,(-.5,1.2,.45)),(1.50,37.4,38.2,-18.,(.4,1.2,.45))): bang(W_+a_,low(nm(sec('susprattle' if u<10 else 'suspcreak',u,v,.02,.3)),2600,1)*db(g),p,.9,.35,.5)
bang(W_+.05,lv(sec('rattle',2.2,3.6,.03,.9),-23),(.15,.75,.95),.8); bang(W_+.05,lv(sec('seat',2.45,3.6,.03,.3),-21),(-.37,-.25,.75),.6,.3,0.); bang(L(LAND+.52),low(nm(sec('slap2',.02,.4,.004,.15)),900)*db(-10.),(.02,1.42,1.06),.9,.3,.3); bang(L(LAND+.66),low(nm(sec('hoodmove',11.72,12.4,.02,.2)),1500,1)*db(-11.),(-.2,1.6,1.05),1.1,.35,.5)              # the palm goes nearer, the metal gives under his knees
for a_,u,v,g,px in ((LAND+1.30,4.38,4.95,-11,-.3),(HIT1+.95,6.62,7.4,-12,-.1),(HIT1+1.55,3.7,4.2,-14,-.4),(HIT2+1.2,8.05,8.7,-11,-.1),(HIT2+2.1,8.78,9.4,-12,-.35),(HIT2+3.1,10.18,10.75,-11,-.1)): bang(L(a_),filt(nm(sec('hoodmove',u,v,.01,.15)),1700,'low',1)*db(g),(px,1.75,1.0),1.1,.35,.4)              # the metal gives under his boots
def swing(t0,g): obj('hit',put(t0-.24,sec('whoosh',0,.45,.01,.08,-20)*db(g)),lambda x:(-.25,1.35,np.interp(x,[t0-.25,t0],[2.0,1.25])),1.4,.5,wet=.1,muf=.5)
# first blow: a knock on a car window, dull and heavy; nothing breaks, nothing rings
W_=L(HIT1); swing(W_,0); bang(W_-.012,kick(filt(low(sec('carhit',12.93,13.7,.002,.3),1900),330,'high',2),2.5,1.2),GLS,1.0,.5,.6); bang(W_-.012,kick(filt(low(sec('carhit',7.72,8.5,.002,.3),1700),380,'high',2),-1.,1.2),GLS,1.0,.5,.5); bang(W_-.012,kick(low(sec('carhit',12.93,14.2,.002,.5),2600,1),4.5,1.3),GLS,1.1,.5,1.); bang(W_-.012,kick(low(sec('paneshake',3.98,4.9,.002,.4),1800,1),3.,1.3),GLS,1.1,.45,1.); bang(W_-.010,kick(low(sec('bodythud',2.80,4.0,.002,.5),900),0.),HOOD,1.3,.4,.9); bang(W_+.02,low(nm(ring(0)),700)*db(-15),(-.25,1.0,1.3),1.,.3,0.); bang(W_+.05,lv(sec('rattle',2.2,3.2,.01,.6),-25),(.15,.75,.95),.8)
# second blow: deeper, it runs through the whole pane, the glass goes on cracking
W_=L(HIT2); swing(W_,2); bang(W_-.012,kick(sec('win_in',4.43,5.3,.002,.4),5.,1.5),GLS,1.1,.55,1.); bang(W_-.012,kick(sec('carhit',11.38,12.6,.002,.5),4.,1.3),GLS,1.1,.5,1.); bang(W_-.012,nm(sec('windshield',4.42,6.4,.002,.6))*db(1.5),GLS,1.,.5,.6); bang(W_-.01,kick(sec('win_hits',2.82,3.7,.002,.4),1.5),GLS,1.1,.4,.6); bang(W_-.01,kick(sec('bonnet',.31,1.2,.002,.3),0.),HOOD,1.3,.5,.7); bang(W_-.005,filt(nm(ring(1)),260,'high',1)*db(-7),GLS,1.,.4,0.)
bang(W_+.04,nm(sec('debris',1.0,2.8,.02,1.1))*db(-9),(-.23,.80,1.1),1.,.3,0.)
for a_,u,v,g in ((.45,2.55,4.2,-12),(1.6,3.0,4.1,-17),(2.6,2.6,3.6,-15.5),(3.45,2.9,3.8,-13)): bang(W_+a_,filt(nm(sec('windshield',u,v,.12,.4)),3200,'high',1)*db(g),GLS,1.,.3,0.)
# third blow: everything at once
W_=L(HIT3); swing(W_,4); bang(W_-.012,kick(sec('win_hits',11.22,12.4,.002,.5),6.5,1.5),GLS,1.2,.55,1.); bang(W_-.012,kick(sec('carhit',15.50,17.4,.002,.6),4.5,1.3),GLS,1.1,.5,1.); bang(W_-.015,nm(sec('sledge',.35,2.0,.002,.7))*db(4.),GLS,1.2,.5,.5); bang(W_-.01,filt(nm(sec('bigwin',.08,3.6,.002,1.2)),200,'high',1)*db(3.),GLS,1.2,.4,0.); bang(W_-.01,filt(nm(sec('carwin',15.50,17.2,.002,.8)),160,'high',1)*db(4.5),(-.30,.35,1.1),1.,.4,0.); bang(W_-.012,kick(sec('hooddeep',0,2.2,.002,.9),4.5),HOOD,1.4,.4,1.); bang(W_-.005,filt(nm(ring(2)),240,'high',1)*db(-5),GLS,1.,.4,0.)
for a_,p,u,g in ((.10,(-.62,.25,.85),1.3,-3),(.17,(.05,.25,.75),2.6,-4),(.30,(-.37,.05,.72),3.6,-9),(.50,(-.20,.70,.98),4.6,-14)): bang(W_+a_,nm(sec('debris',u,u+1.5,.01,.9))*db(g),p,.7,.25,0.)              # the pieces rain down round him: door, console, his lap, the dashboard
# he throws the steel away: it turns through the air to the left, and a moment later it drops on the road out there: tong ... tang, tang
W_=L(THROW); obj('hit',put(W_-.16,low(sec('whoosh',0,.45,.01,.08,-19),1500,1)),lambda x:(np.interp(x,[W_-.16,W_+.3],[-.35,-2.4]),1.4,1.55),1.2,.6,wet=.1,muf=.6)
W_=L(DROP); sl2=lambda x,k:np.interp(np.arange(int(len(x)/k))*k,np.arange(len(x)),x); ROAD=(-3.9,1.7,.05)
def tube(am,seed):
    """the low voice of the thing itself: a steel tube of 1.1 m bends at 225, 620, 1215 and 2010 times a second; the wet road stops it soon"""
    r=np.random.default_rng(seed); t_=np.arange(int(.9*SR))/SR; y=np.zeros(len(t_))
    for f,a1,dc in zip((225.,620.,1215.,2010.),am,(.30,.24,.15,.08)): y+=a1*(np.sin(2*np.pi*f*t_+r.uniform(0,6))+.55*np.sin(2*np.pi*f*1.011*t_+r.uniform(0,6)))*np.exp(-t_/dc)
    return (y*np.clip(t_/.0015,0,1)).astype('f4')
for a_,am,g,sd_ in ((0.,(1.,1.,.22,.05),-6.,1),(.42,(.45,1.,.45,.12),-8.,2),(.71,(.35,1.,.50,.12),-10.,3),(.98,(.2,.8,.4,.1),-17.,4)): obj('pipe',put(W_+a_,nm(tube(am,sd_))*db(g+1.5)),ROAD,2.2,.75,wet=.45,muf=.30)
for a_,n_,u,v,k,g in ((0.,'pipesmall',.07,.85,.52,-6.),(0.,'pipedrop',2.985,3.40,.60,-6.),(.42,'pipesmall',.32,.9,.60,-6.),(.42,'pipedrop',3.43,3.86,.60,-5.),(.71,'pipesmall',.07,.6,.64,-7.),(.72,'pipedrop',3.865,4.4,.64,-7.),(.98,'pipedrop',6.38,7.1,.66,-14.)): x=sl2(nm(sec(n_,u,v,.002,.12)),k); x=filt(filt(x,1700,'low',1),3200,'low',2)+.5*low(x,420); obj('pipe',put(W_+a_,nm(x)*db(g+1.5)),ROAD,2.2,.75,wet=.40,muf=.60)
x=sl2(ACT(sec('steel1',2.80,3.5,.08,.3)),.7); obj('pipe',put(W_+1.75,filt(x,1100,'low',2)*db(-25)),lambda q:(np.interp(q,[W_+1.7,W_+2.7],[-3.9,-4.4]),1.9,.05),2.2,.75,wet=.35,muf=.55)              # it rolls out
# he does not hurry. Two wet gloves come down on the dashboard, one after the other; he leans in through the hole, the bonnet gives under his knees, crumbs of glass crack under his arms
for W_,x_,g in ((L(GLV1),.02,0.),(L(GLV2),-.62,1.5)): bang(W_-.012,kick(low(sec('slap2',.02,.5,.003,.2),1500),g+3.,1.2),(x_,.95,1.04),.9,.45,.7); bang(W_-.010,kick(low(sec('bodythud',2.80,3.6,.002,.4),500),g-.5),(x_,.95,1.0),1.,.4,.9); bang(W_+.02,filt(nm(sec('crunch',2.0 if x_>-.3 else 3.1,2.9 if x_>-.3 else 3.9,.004,.35)),700,'high',1)*db(g-9),(x_,.93,1.05),.8,.35,0.); bang(W_+.05,lv(sec('rattle',2.2,3.0,.01,.5),-27),(.15,.75,.95),.8)
for a_,u,v,g,px,py in ((GLV2+.75,.67,1.5,-13,-.30,.95),(WHL-1.0,4.3,5.3,-14,-.10,.92),(CLICK+2.9,2.2,3.0,-19,-.20,.95),(HV[0][0]+.20,3.1,4.2,-12,-.45,.80),(HV[1][0]+.25,.85,1.5,-12,-.05,.80)): bang(L(a_),nm(sec('crunch',u,v,.05,.3))*db(g),(px,py,1.08),.9,.35,0.)
for a_,u,v,g in ((GLV1-.35,11.72,12.5,-8),(GLV2+.55,2.6,3.2,-12),(WHL-.9,14.2,14.55,-13),(GRABF-.10,.44,1.0,-8),(HV[1][0]+.10,11.72,12.4,-10)): bang(L(a_),low(nm(sec('hoodmove',u,v,.02,.2)),1700,1)*db(g),(-.2,1.4,1.05),1.1,.35,.6)
# the right glove comes slowly to his face: a wet sleeve over the edge of the glass, then the leather creaks each time the fingers open, a hand's width in front of his eyes
_ga=P_A=None
import pose10 as _Q; _ga=_Q.Bank('A'); GH=lambda x:np.asarray(_ga(float(np.clip(x+P.X0,GLV1,CUT)))['H']['r'][0],float)+np.array([.08,-.10,0.])
obj('hands',put(L(131.40),filt(lv(sec('jacket',.3,1.3,.2,.4),-20)*db(-3),3800,'low',1)),GH,.45,.5,True,.15); obj('hands',put(L(131.95),filt(lv(sec('cloth',8.75,9.45,.12,.3),-20)*db(-5),5000,'low',1)),GH,.45,.5,True,.15)
for a_,u,v,g in ((132.62,.4,1.2,-3.),(133.72,1.6,2.4,0.),(134.72,3.2,4.0,-3.),(136.98,4.6,5.4,1.)): obj('grab',put(L(a_),lv(sec('leather',u,v,.06,.25),-23+g)),GH,.35,.5,True,.12)
GJ=[1.17,2.37,3.11,4.44,6.83,9.88]
for a_,i,g,x_ in ((SN2+.01,1,5.,.07),(GRR+.05,4,4.,-.08)): obj('grab',put(L(a_)-.015,kick(sec('grabj',GJ[i]-.02,GJ[i]+.6,.003,.2),g)),eyeoff(x_,.18,-.20),.25,.5,True,.15); obj('grab',put(L(a_)-.012,kick(low(sec('slap',.68,1.0,.002,.12),900),-1.)),eyeoff(x_,.15,-.22),.25,.4,True,.1)
for i,(a_,k_) in enumerate(HV):
    u,v=((.2,1.0),(1.6,2.4),(3.2,4.0),(4.6,5.4),(6.2,7.0),(1.8,2.6),(3.4,4.2),(.4,1.2),(7.6,8.4))[i]; obj('grab',put(L(a_)-.03,lv(sec('leather',u,v,.03,.25),-17+3*k_)),eyeoff(.10*(-1)**i,.30,-.12),.30,.5,True,.12); obj('grab',put(L(a_)+.02,lv(sec('jacket',.3,1.0,.02,.25),-19+3*k_)),eyeoff(0.,.12,-.20),.25,.5,True,.1); bang(L(a_)+.05,lv(sec('seat',*((6.6,7.4) if i%2 else (2.45,3.3)),.02,.3),-20+3*k_),(-.37,-.25,.8),.5,.3,.3); bang(L(a_)+.09,kick(low(sec('thuds',0. if i%2 else 2.82,.9 if i%2 else 3.7,.002,.4),600),-8.+3*k_),(-.37,-.15,.75),.5,.3,.7)              # the belt holds him with a jolt
    if i in (1,3,4,6): bang(L(a_)+.10,low(nm(sec('suspcreak',(40.52,39.42,43.16,37.4)[i%4],(41.3,40.2,43.9,38.2)[i%4],.03,.3)),2200,1)*db(-14),(-.5,1.2,.45),.9,.3,.4)
def hb(t0,a,b,g,p): x=ACT(filt(sec('hisbreath',a,b,.25,.35),[90,5200],'band',1)); obj('behind',put(L(t0),x*db(g)),p,.6,.6,True,.12)
HDP=lambda x:np.asarray(_ga(float(np.clip(x+P.X0,HIT3,CUT)))['P'][_Q.IX['Head']],float)+np.array([0.,-.08,.05])
hb(127.95,10.05,12.6,-15,HDP); hb(131.35,17.25,19.2,-18,HDP); hb(133.55,10.05,12.0,-19,HDP); hb(136.75,24.95,26.2,-18,HDP)
# ---------- behind him: a belt opens, leather, a breath, then the hands ----------
tick('behind')
obj('belt',put(L(CLICK)-.012,nm(sec('unbuckle',.0,.55,.001,.08))*db(5.)),(-.06,-.72,.66),.8,.5,True,.30); obj('belt',put(L(CLICK)+.17,ACT(sec('unbuckle',1.36,2.0,.02,.15))*db(-17)),(-.40,-.80,.95),.8,.5,True,.2)
sl_=lambda x,k:np.interp(np.arange(int(len(x)/k))*k,np.arange(len(x)),x)
for t0,a,b,g in ((CLICK+.75,.1,.9,-24),(RISE+.05,.1,1.0,-25),(RISE+.85,.9,1.88,-24)): obj('behind',put(L(t0),filt(sl_(ACT(sec('creak',a,b,.08,.25)),.72),2600,'low',1)*db(g)),(-.10,-.80,.90),.5,.5,True,.2)
hb(RISE+.75,24.95,27.0,-20.5,lambda x:np.array([np.interp(x,[L(RISE+1.),L(RISE+2.)],[-.05,-.40]),-.55,1.22]))
W_=L(GRABF); obj('grab',put(W_-.015,kick(filt(sec('slap',.68,1.0,.002,.12),350,'high',1),6.)),(-.38,-.02,1.0),.25,.5,True,.15)
for a_,i,g,s in ((-.02,0,6.5,-.16),(.06,2,4.5,.14)): obj('grab',put(W_+a_,kick(sec('grabj',GJ[i]-.02,GJ[i]+.7,.003,.2),g)),eyeoff(s,.05,-.20),.24,.5,True,.15)
obj('grab',put(W_+.02,lv(sec('leather',7.6,8.4,.01,.1),-11)),lambda x:P.eye(min(x,P.DUR))+np.array([np.interp(x,[W_,W_+.2],[.2,.03]),np.interp(x,[W_,W_+.2],[.0,.13]),-.06]),.16,.5,True,.05)              # the glove slides over his mouth
for t0,i,g in ((PULL1,3,3.),(PULL2,5,3.)): obj('grab',put(L(t0)-.02,kick(sec('grabj',GJ[i]-.02,GJ[i]+.8,.003,.25),g)),eyeoff(.0,-.10,-.20),.25,.5,True,.2); bang(L(t0)+.02,kick(sec('thuds',2.82,3.7,.002,.4),2.),(-.37,-.22,.95),.4,.4,.9); bang(L(t0)+.03,lv(sec('seat',6.6,7.5,.02,.3),-15),(-.37,-.25,.8),.4,.3,.3); obj('grab',put(L(t0)+.04,lv(sec('jacket',.3,1.0,.02,.25),-16)),eyeoff(.0,.05,-.2),.25,.5,True,.1)
# ---------- his hands and clothes ----------
tick('hands')
CL=((8.75,9.45),(5.9,6.6),(2.1,2.9),(9.5,10.3),(4.1,4.9)); cn=0; HP=dict(w=(-.46,.42,.93),wt=(-.10,.45,1.0),wl=(-.15,.42,.93),wi=(-.15,.42,.93),low=(-.45,.33,.80),arm=(-.02,.05,.72),talk=(-.08,.33,.98),talk2=(-.08,.33,.98),thigh=(-.22,.12,.66),door=(-.68,.15,.85),guard=(-.10,.36,1.12),shield=(-.50,.35,1.15),palm=(-.50,.40,1.1),palm2=(-.50,.36,1.05),push=(-.35,.40,1.05),push2=(-.35,.45,1.09),cover=(-.35,.23,1.10),froz=(-.37,.30,.98),froz2=(-.37,.26,.97),claw=(-.25,.15,1.05),gr=(-.25,.35,1.0),gl=(-.50,.35,1.0))
for K_ in (P.RKP,P.LKP):
    for (a_,x_),(e_,y_) in zip(K_,K_[1:]):
        if x_==y_ or e_<L(40.2) or a_>L(CUT) or x_ not in HP or y_ not in HP: continue
        p0,p1=np.array(HP[x_]),np.array(HP[y_]); d_=max(.12,np.linalg.norm(p1-p0)); v_=d_/max(e_-a_,.08); g=float(np.clip(-36+7*np.log2(v_/.45),-41,-21)); c0,c1=CL[cn%5]; cn+=1; L_n=min(c1-c0,max(.32,(e_-a_)*.95)); obj('hands',put(a_+.06*(e_-a_),filt(lv(sec('cloth',c0,c0+L_n,.07,.14),-20)*db(g+22),5200,'low',1)),(p0+p1)/2,.6,.5,True,.22)
        if y_ in ('w','wl','wt','low'): obj('hands',put(e_-.06,lv(sec('hands',25.2,25.75,.02,.15),-20)*db(-14 if a_>L(94) else -18)),p1,.6,.5,True,.25)
        if y_ in ('thigh','arm','door'): obj('hands',put(e_-.05,filt(lv(sec('slap',.68,1.0,.004,.12),-20),1000,'low',1)*db(-17)),p1,.6,.5,True,.25)
for t0,a,b,g in ((62.6-P.SH,6.6,7.3,-35),(74.6,2.45,3.3,-34),(95.5,6.6,7.3,-31),(100.9,2.45,3.3,-28),(HIT1+.03,6.6,7.3,-22),(HIT2+.03,2.45,3.3,-21),(HIT3+.05,6.6,7.5,-18)): obj('hands',put(L(t0),filt(lv(sec('seat',a,b,.04,.3),-20),4200,'low',1)*db(g+22)),(-.37,-.25,.75),.6,.4,True,.3)
# ---------- his breath and heart: from the moment he is really afraid ----------
tick('breath and heart')
br=load('breath'); BP=[1.33,2.43,3.51,4.62,5.72,6.80,7.89,10.07,11.14,12.21]; busy=np.convolve((np.abs(me)>2e-3)[::480].astype(float),np.ones(25),'same')>0; free=lambda a_:not busy[int(np.clip((a_+T0)*100,0,len(busy)-1))]
x=Z(); a_=L(94.9); i=0
while a_<L(PULL2+.5):
    f_=a_+P.X0; per=float(np.interp(f_,[95,100,101.4,103,108,114.5,115.4,116.5,117.6,LAND,LAND+.1,HIT1,HIT2,HIT3,CLICK],[2.1,1.55,1.3,1.6,1.7,1.9,2.2,1.5,9.,9.,.95,.85,.8,.62,.58])); g=float(np.interp(f_,[95,100,101.2,103,108,114.,116.4,117.5,LAND-.01,LAND+.1,HIT3,CLICK],[-15,-10,-7,-9,-12,-15,-13,-8,-20,-2.5,-1.,0.]))
    if f_>GRABF+.25: break                                                               # a hand is over his mouth
    if free(a_+.2) and g>-19: add(x,a_-.12,lv(cut(br,BP[i%10]-.12,BP[i%10]-.12+min(.95,per*.8),.04,.15),-20),db(g))
    a_+=per; i+=1
add(x,L(LAND+.14)-.12,lv(cut(br,3.39,3.85,.03,.12),-20),db(1.)); head('breath',x*.95)
hh=load('heart'); HB=[.04,1.27,2.5,3.73,4.95,6.18,7.4]; a_=L(90.2); h=Z(); i=0
while a_<L(E.HIT)-.30:
    f_=a_+P.X0; g=float(np.interp(f_,[90,94,97,100.9,102,107,112,115.4,116.5,117.3,LAND-.05,LAND+.1,HIT1,HIT2,HIT3-.1,HIT3+.2,CLICK-.05,CLICK+.1,CLICK+1.6,GRABF-.05,GRABF+.1,CUT,E.OUT+.4,E.GO+.5,E.SLIP,E.LAND2+.1,150.5,E.TOUCH-.1,E.TOUCH+.05,E.FRONT,157.,159.2,160.8,162.4],[-34,-24,-16,-9,-12,-17,-16,-12,-8,-4,-2,-7,-8,-7,-4,-9,-7,-1.5,-6,-3,-3,-4,-10,-11,-9,-3,-7,-7,-.5,-4,-4,-2,1.,3.])); add(h,a_-.03,nm(cut(hh,HB[i%7]-.03,HB[i%7]+.30,.01,.08)),db(g)); a_+=60/float(np.interp(f_,[90,94,97,101,103,112,115.5,116.7,LAND,LAND+.1,HIT3,CLICK,GRABF,E.SLIP,E.LAND2+1.,E.TOUCH,E.UPB+.6,156.,158.,160.,162.4],[74,84,98,118,104,92,96,116,122,140,158,164,176,182,160,158,146,132,140,164,212])); i+=1
h=body(filt(h,600,'low',1),1.4)*.80; head('heart',h); b6('heart')[:,3]+=filt(h,120,'low',2)*.8
# ---------- the rain ----------
tick('rain')
hush=env([(-200,0),(Le(62.8),0),(Le(64.6),-1.5),(L(115.2),-1),(L(116.9),-5),(L(LAND)-.35,-10),(L(LAND)-.03,-10),(L(LAND)+.3,0),(L(CLICK)-.15,0),(L(CLICK)-.03,-8),(L(CLICK)+.45,-8),(L(CLICK)+.9,-2),(L(GRABF)-.4,-7),(L(GRABF),-3),(60,-3)]); ho=up(np.array([ease(x+P.X0,HIT3+.01,.10) for x in _tc]))
oo=up(1-ins); ro=bedcut(load('roof',False),5); ro/=rms(ro); r_=ro*(db(-27.5)*hush*(1-.97*oo))[:,None]; b_('rain')[:]+=r_; b6('rain')[:,[0,1]]+=r_*.7; b6('rain')[:,[4,5]]+=r_[:,::-1]*.8; dp_=bedcut(load('drips',False),6); dp_/=rms(dp_); r_=dp_*(db(-31)*hush*(1-.97*oo))[:,None]; b_('rain')[:]+=r_; b6('rain')[:,[0,1]]+=r_*.6; b6('rain')[:,[4,5]]+=r_[:,::-1]*.7
ra=load('rain_asphalt'); rl=load('rain_leaves'); ra/=rms(ra); rl/=rms(rl)
for i,az in enumerate((-150,-90,-30,30,90,150)): q_=math.radians(az); obj('rain',bedcut(ra,3+i*12.3)*db(-34.)*(.35+.4*ho+1.5*oo)*hush,lambda x,q_=q_:P.eye(min(x,P.DUR))+np.array([math.sin(q_)*3,math.cos(q_)*3,-1.5]),3.,0.,wet=.0,side=2.)
for i,(x0,dy) in enumerate(((-9.,6.),(-9.,-7.),(6.5,6.),(6.5,-7.))): obj('rain',bedcut(rl,2+i*19.)*db(-33.)*(.25+.45*ho+1.1*oo)*hush,(x0,dy,2.6),7.,.5,wet=.05,side=3.)
wr=bedcut(load('windrain'),12); wr/=rms(wr); wr2=bedcut(load('windrain'),52); wr2/=rms(wr2)
for x_,p,g in ((wr,(-.42,.75,1.2),-17.5),(wr2,(.02,.75,1.2),-17.5)): obj('rain',x_*db(g)*ho*(1-.94*oo)*env([(-200,0),(L(HIT3),4),(L(HIT3+1.0),-1.),(L(HIT3+2.4),0.),(L(CLICK)-.15,-1),(L(CLICK)-.02,-9),(L(CLICK)+.45,-8),(L(CLICK)+.9,-2.5),(L(GRABF)-.3,-7),(L(GRABF),0),(60,0)]),p,.85,.6,True,.15)              # the storm comes in through the hole
# ---------- fear under it all ----------
tick('fear')
d=bedcut(load('hdrone',False),6); d/=rms(d); e=env([(-200,-80),(Le(63),-70),(Le(65.5),-48),(L(74),-43),(L(82),-39),(L(93.5),-36),(L(DIE+.75),-31),(L(101.2),-28),(L(GONE),-26),(L(GONE)+.05,-60),(L(105),-46),(L(113),-37),(L(115.7),-33),(L(116.6),-29),(L(117.7),-27),(L(LAND)-.10,-60),(L(LAND)+.05,-27),(L(LAND+1.6),-33),(L(HIT2),-31),(L(HIT3)-.35,-27),(L(HIT3)-.05,-60),(L(HIT3)+.1,-26),(L(CLICK)-.3,-30),(L(CLICK)-.05,-60),(L(CLICK)+.5,-44),(L(RISE),-33),(L(GRABF)-.12,-27),(L(GRABF)-.05,-80),(L(GRABF)+.02,-25),(L(CUT),-24),(L(141.3),-30),(L(E.SLIP)-.05,-25),(L(E.LAND2)-.06,-60),(L(E.LAND2)+.05,-29),(L(E.TOUCH)-.1,-26),(L(E.TOUCH)-.03,-70),(L(E.TOUCH)+.9,-60),(L(E.UPB),-33),(L(E.FRONT),-28),(L(157.5),-30),(L(160.2),-60),(60,-90)])
y=filt(d,650,'low',1)*e[:,None]; b_('dread')[:]+=y; b6('dread')[:,[0,1]]+=y*.6; b6('dread')[:,[4,5]]+=y*.8; b6('dread')[:,3]+=filt(y.mean(1),110,'low',2)*.8
def swell(t1,g,L_=9.9):
    x=sec('strings',10.4-L_,10.4,min(2.5,L_*.3),.004); x=lv(filt(x,[220,3600],'band',1),-20)*np.linspace(.08,1,len(x))**1.7; x=put(t1-len(x)/SR,x*db(g)); b_('dread')[:]+=x[:,None]*np.array([1.,.8]); b6('dread')[:,4]+=x*.8; b6('dread')[:,5]+=x*.65; b6('dread')[:,:2]+=x[:,None]*.4
swell(L(GONE),-10.,6.5)              # it grows and stops dead
l_=bedcut(load('lfe',False),3); l_/=rms(l_); y=filt(l_,70,'low',2)*env([(-200,-90),(L(96.),-60),(L(101.3),-29),(L(GONE)+.03,-90),(L(LAND)-.01,-90),(L(LAND)+.02,-24),(L(HIT1)-.3,-46),(L(HIT3)-.02,-50),(L(HIT3)+.02,-22),(L(CLICK)-.3,-38),(L(CLICK),-90),(L(CLICK)+.8,-40),(L(GRABF)-.01,-34),(L(GRABF)+.02,-25),(L(CUT),-24),(L(141.5),-34),(L(E.LAND2)-.05,-34),(L(E.LAND2)+.02,-24),(L(150.),-38),(L(E.TOUCH)+.01,-26),(L(E.TOUCH)+1.4,-44),(L(157.),-32),(L(160.4),-60),(60,-90)])[:,None]; b_('dread')[:]+=y; b6('dread')[:,3]+=y.mean(1)
bA,bB,rk=[load(k_) for k_ in ('boomA','boomB','rock')]; on_=lambda x:x[max(0,int(np.argmax(np.abs(x)>.25*np.abs(x).max()))-int(.006*SR)):]
bA,bB,rk=[body(nm(on_(x)),1.) for x in (bA,bB,rk)]
for a_,x,g in ((DIE+.76,bB,-15),(LAND,bA,-5.),(HIT1,bB,-8),(HIT2,bB,-6.5),(HIT3,bA,-4),(HIT3,rk,-8),(GLV1,bB,-17),(GLV2,bB,-15),(GRABF+.01,bA,-4.),(GRABF+.01,rk,-5),(PULL1+.02,bB,-8),(PULL2+.02,bB,-7),(CUT,bA,-9.),(E.FALL-.02,bB,-13),(E.LAND2,bA,-9.5),(E.LAND2,rk,-13),(E.TOUCH+.01,bA,-6.5),(E.UPB+.42,bB,-10.),(E.FRONT+.20,bB,-12.)): x=put(L(a_)-.006,x,g); b_('dread')[:]+=x[:,None]; b6('dread')[:,3]+=x*.9; b6('dread')[:,:2]+=x[:,None]*.4
# ---------- the two sounds the director chooses: when the man is seen for the first time, and all through the attack ----------
tick('chosen')
loud=lambda x:(lambda y,m:max(rms(y[i:i+m]) for i in range(0,max(1,len(y)-m),m//4)))((lambda X,f:np.fft.irfft(X*np.clip(f/150,0,1)**1.2*np.where(f>1500,1.3,1.),len(x)))(np.fft.rfft(x.mean(1) if x.ndim>1 else x),np.fft.rfftfreq(len(x),1/SR)),SR//2)
def st2(n_,a,b,fi,fo): x=load(n_,False)[int(a*SR):int(b*SR)].copy(); e=np.ones(len(x)); i,o=max(1,int(fi*SR)),int(fo*SR); e[:i]*=np.linspace(0,1,i); e[-o:]*=np.linspace(1,0,o)**1.5; return x*e[:,None]
def film(t0,x,g,k_='score'):
    i=int((t0+T0)*SR); x=x/loud(x)*db(g)
    if i>=n or i+len(x)<=0: return
    if i<0: x=x[-i:]; i=0
    m=min(len(x),n-i); x=x[:m]; b_(k_)[i:i+m]+=x; q=b6(k_); q[i:i+m,:2]+=x*.7; q[i:i+m,4:6]+=x[:,::-1]*.55; q[i:i+m,3]+=filt(x.mean(1),110,'low',2)*.7
AP=dict(A=('ap_evil',0,5.4,.06,.002,1.5),B=('ap_swell',5.2,14.5,8.65,1.2,3.),C=('ap_strings',0,5.6,1.95,.05,1.5),D=('ap_water',5.6,13.8,10.45,.8,1.2),E=('ap_breath',0,8.8,2.1,.3,2.),F=('ap_scream',1.2,11.,4.78,.6,3.))
q=AP[APP]; film(Le(63.72)-(q[3]-q[1]),st2(q[0],q[1],q[2],q[4],q[5]),-13.5)
u=max(q[1],q[3]-.45); film(L(118.72)-(q[3]-u),st2(q[0],u,min(q[2],q[3]+2.2),min(.12,q[4]),1.4),-13.)              # the light comes back and he is at the glass: the same sound, short
def slow2(x,k): i=np.arange(int(len(x)/k))*k; return np.stack([np.interp(i,np.arange(len(x)),x[:,c]) for c in (0,1)],1).astype('f4')
film(L(LAND)+.05,st2('cl_drone',0.,CUT-LAND-.05,1.2,.03),-19.); film(L(CUT)-8.1,st2('cl_horn',0.,8.1,.5,.03),-14.)
# out on the road the same drone goes on, deeper; the horns grow once more and stop when his head meets the boots
dl_=E.TOUCH-CUT-.02; x=slow2(st2('cl_drone',0.,min(24.,dl_*.92),.05,.03),.92); film(L(CUT)-.02,x,-20.5); x=slow2(st2('cl_horn',0.,8.1,.8,.03),.90); film(L(E.TOUCH)-len(x)/SR,x,-15.); x=slow2(st2('cl_drone',14.,20.,1.2,2.2),.84); film(L(E.FRONT)-.6,x,-25.)
# ---------- the end: out of the car, down the road, the two of them ----------
if W1>139.9:
    tick('the end'); EV=np.load('g1ev.npz'); GF_=EV['F']; at_=lambda A_:(lambda x:np.array([np.interp(x+P.X0,GF_,A_[:,c]) for c in range(3)])); G1=at_(EV['root']); G1F=lambda x:np.array([*G1(x)[:2],.05]); G1H=lambda x:G1(x)+np.array([0,-.15,.72]); G1T=at_(EV['tip'])
    me_=lambda dx=0.,dy=0.,z=.04:(lambda x:(lambda e,h:np.array([e[0]+math.cos(h)*dx+math.sin(h)*dy,e[1]-math.sin(h)*dx+math.cos(h)*dy,z]))(P.eye(min(x,P.DUR)),math.radians(E.heading(x+P.X0))))
    r_=np.random.default_rng(11); mx2=lambda x,y:np.pad(x,(0,max(0,len(y)-len(x))))+np.pad(y,(0,max(0,len(x)-len(y))))
    # his own belt, the handle, the door flies open against its stop
    obj('belt',put(L(E.BUC+.07)-.012,nm(sec('unbuckle',.0,.55,.001,.08))*db(-3.)),(-.08,.0,.64),.8,.5,True,.3); obj('belt',put(L(E.BUC+.20),ACT(sec('unbuckle',1.36,2.0,.02,.15))*db(-13)),(-.62,-.15,1.05),.8,.5,True,.2)
    DP=(-.80,.35,.90); obj('road',put(L(E.HANDLE+.14)-.004,nm(sec('door_open',.10,.42,.004,.1))*db(-8)),DP,.8,.5,True,.3); obj('road',put(L(E.DOOR)-.02,nm(sec('door_open',.58,1.12,.004,.15))*db(-2)),DP,.9,.5,True,.3)
    obj('road',put(L(E.DOOR)+.02,low(kick(sec('bodythud',2.80,3.8,.002,.4),-3.),900)),DP,1.,.5,True,.4,lfe=.6); obj('road',put(L(E.DOOR)+.40,low(kick(sec('thuds',2.82,3.6,.002,.3),-5.),1500)),(-1.25,1.0,.8),1.2,.5,wet=.3,lfe=.4); obj('road',put(L(E.DOOR)+.41,lv(sec('rattle',2.2,3.0,.01,.5),-25)),(-1.2,.9,.8),1.,.5,wet=.2)
    # the jacket slides out of the fists
    for a_,i,g in ((E.HANDLE+.22,3,1.),(E.OUT-.10,1,3.)): obj('grab',put(L(a_),kick(sec('grabj',GJ[i]-.02,GJ[i]+.7,.003,.25),g)),eyeoff(.12,.10,-.25),.3,.5,True,.15)
    for a_,u,v,g in ((E.HANDLE+.05,.3,1.0,-19),(E.OUT-.02,1.4,2.3,-16),(E.OUT+.35,.3,1.1,-19)): obj('hands',put(L(a_),lv(sec('jacket',u,v,.03,.3),g)),eyeoff(0,.1,-.3),.3,.5,wet=.1)
    # knee, palms, elbow on wet asphalt
    obj('road',put(L(E.FALL)-.26,low(kick(sec('fall',3.31,3.62,.002,.15),-6.),1800)),me_(.1,-.3),1.,.6,wet=.25,lfe=.5); obj('road',put(L(E.FALL)-.01,low(kick(sec('fall',8.70,9.9,.002,.5),1.),3200,1)),me_(-.1,.2),1.,.6,wet=.3,lfe=.8)
    for a_,u,g,dx in ((-.02,1.28,-5,-.25),(.05,2.16,-6,.25),(-.24,3.05,-9,.1)): obj('road',put(L(E.FALL+a_)-.02,nm(sec('run_puddle',u,u+.36,.006,.2))*db(g)),me_(dx,.25),.9,.6,wet=.25)
    x=lv(sec('gravel',2.0,2.9,.05,.4),-27); obj('road',put(L(E.FALL)+.25,x),me_(0,0),.8,.5,wet=.2); obj('road',put(L(142.05),lv(sec('gravel',4.2,4.9,.03,.3),-27)),me_(0,-.4),.8,.5,wet=.2)
    # the man on the bonnet slides down, his boots meet the road, the steel is taken up
    CAR_=(-.5,1.9,.95); obj('road',put(L(141.55),low(nm(sec('hoodmove',.44,1.0,.02,.2)),1900,1)*db(-8)),CAR_,1.6,.6,wet=.3); obj('road',put(L(142.25),low(nm(sec('hoodmove',11.72,12.5,.03,.3)),2200,1)*db(-5)),CAR_,1.8,.6,wet=.3); obj('road',put(L(142.62),low(nm(sec('suspcreak',40.52,41.35,.03,.3)),2600,1)*db(-9)),CAR_,1.6,.6,wet=.3,lfe=.3)
    obj('steps',put(L(142.86),low(kick(sec('hoodjump',17.40,18.3,.004,.4),-1.),2400,1)),(-1.7,1.5,.05),2.4,.75,wet=.3,lfe=.6); obj('steps',put(L(143.03),low(kick(sec('hoodjump',19.82,20.5,.004,.3),-5.),2400,1)),(-1.75,.9,.05),2.4,.75,wet=.3,lfe=.4)
    obj('steel',put(L(143.10),nm(cut(S1,.98,1.62,.01,.2))*db(-10)),(-2.2,1.4,.05),3.,.75,wet=.4); obj('steel',put(L(143.12),filt(nm(cut(ring(4),0,.9,.002,.5)),160,'high',1)*db(-11)),(-2.2,1.4,.15),3.,.75,wet=.4)
    # the steel jumps over the road behind the running man: every time its end comes down it rings short and hard, then it screams on
    hp=np.interp(_tc+P.X0,GF_,EV['hop'],left=0,right=0); v_=np.interp(_tc+P.X0,GF_,EV['v'],left=0,right=0); a=np.clip(v_/3.8,0,1.3)**.85*np.where(hp<.004,1.,.10); a=up(np.convolve(a,np.hanning(5)/np.hanning(5).sum(),'same')); S4=bedcut(load('steel3'),6.5,.8); S4/=rms(S4); fast=up(np.clip((v_-1.4)/2.,0,1)); d=(S4*a+.8*filt(S4,1700,'high',1)*a**1.6)*(1.-.0*fast)
    obj('steel',d*db(-10.),G1T,3.2,.95,wet=.32)
    evs=[(S1,1.0,1.55),(S2,.30,.95),(S2,7.5,8.2),(S1,2.9,3.6),(S2,19.3,20.1)]
    for i,F0_ in enumerate(EV['land']):
        s_=float(np.interp(F0_,GF_,EV['v'])); g=np.interp(s_,[.8,4.],[-15,-3.])+r_.uniform(-2,1); x=cut(ring(i%5),0,.34+.1*(i%3),.001,.22); x=filt(nm(x),190,'high',1)*db(g); obj('steel',put(L(F0_)-.004,x+low(x,700)*.6),G1T,3.2,.95,wet=.35)
        if i%3==1 and s_>2: q=evs[(i//3)%5]; obj('steel',put(L(F0_)+.03,nm(cut(q[0],q[1],q[2],.03,.25))*db(g-5)),G1T,3.2,.95,wet=.35)
    RA_=[1.84,2.12,2.69,2.96,3.25,3.53,3.79,4.07,4.37,4.69,4.95,5.24]; PU_=[.82,1.30,2.18,2.64,3.07,4.01,4.49,6.33]
    for i,(F0_,sd_) in enumerate(zip(EV['st'],EV['sd'])):                                     # his boots: heavy, wet, a little behind the beat of Daniel's own steps
        run_=F0_<148.4; k=BO[(i*7)%len(BO)]; x=lv(sec('boots',max(0,k-.01),k+.34,.004,.14),-15 if run_ else -17); y=kick(sec('stomp',(39.17,40.83,13.65,15.45)[i%4],(39.17,40.83,13.65,15.45)[i%4]+.35,.003,.2),-6. if run_ else -9.); obj('steps',put(L(F0_)-.012,mx2(filt(x,5200,'low',1),low(y,900))),G1F,2.6,.95,wet=.28,lfe=.5)
        obj('steps',put(L(F0_)-.006,nm(sec('run_puddle',PU_[i%8]-.02,PU_[i%8]+.3,.005,.18))*db(-13 if run_ else -19)),G1F,2.6,.95,wet=.25)
    cr_=lv(sec('coatrun',4.0,9.6,.2,.4),-27); obj('steps',put(L(143.2),filt(cr_,4200,'low',1)),G1,2.6,.9,wet=.2); hb(145.05,24.95,26.2,-13,G1H); hb(146.65,17.25,18.9,-10,G1H); hb(150.6,10.05,12.4,-15,G1H); hb(152.0,17.25,18.4,-15,G1H)
    # Daniel runs
    for i,(F0_,sd_) in enumerate(E.STR):
        k=RA_[(i*5)%12]; x=nm(sec('run_asphalt',k-.03,k+.23,.004,.1)); obj('hands',put(L(F0_)-.03,(filt(x,4800,'low',1)+.5*low(x,300))*db(-9.5+r_.uniform(-1.5,1))),me_(sd_*.1,.1),1.5,.6,wet=.22,lfe=.35); k=PU_[(i*3)%8]
        if i%2 or i%5==0: obj('hands',put(L(F0_)-.01,nm(sec('run_puddle',k-.02,k+.32,.005,.2))*db(-14+r_.uniform(-3,1))),me_(sd_*.15,.2),1.5,.6,wet=.2)
    head('hands',put(L(E.GO)+.05,filt(lv(sec('coatrun',9.2,14.4,.3,.25),-31),5200,'low',1)),.2)
    RUNV=[(139.86,'q8_2',2.76,3.16,-16),(140.36,'q8_1',4.86,5.20,-14.5),(E.FALL-.02,'q8_1',3.34,3.64,-16),(142.02,'q9_2',.55,.92,-20),(142.52,'q9_1',.55,5.36,-19.5),(E.SLIP+.04,'q8_2',.96,1.36,-14.5),(148.86,'q9_2',.55,4.10,-18.5),(E.TOUCH+.10,'q9_1',2.14,2.46,-17.5),(E.UPB+.62,'q9_2',2.92,3.24,-21)]
    va=lambda f,a_,b_,d_:lv(smooth(filt(vox('vox/%s.mp3'%f,a_,b_),70,'high',2),.55),d_)
    for t0,f,u_,w_,d_ in RUNV: head('me',put(L(t0),va(f,u_,w_,d_)),.30)
    # he slips: the sole slides, his back and his elbows hit the road, the air is pressed out of him
    obj('road',put(L(E.SLIP)-.05,lv(sec('gravel',6.0,6.5,.01,.2),-19)),me_(0,.5),1.2,.6,wet=.25); obj('road',put(L(E.SLIP)-.02,nm(sec('run_puddle',3.03,3.5,.004,.3))*db(-3.)),me_(0,.5),1.2,.6,wet=.3)
    obj('road',put(L(E.LAND2)-.10,low(kick(sec('bodythud',8.77,10.2,.003,.5),3.),1500,1)),me_(0,-.3),1.2,.5,wet=.35,lfe=1.); obj('road',put(L(E.LAND2)-.02,low(kick(sec('fall',3.29,4.6,.002,.5),4.),3600,1)),me_(0,-.2),1.2,.5,wet=.35,lfe=1.); obj('road',put(L(E.LAND2)-.03,nm(sec('run_puddle',2.60,3.05,.004,.3))*db(-3.)),me_(.1,-.2),1.2,.5,wet=.3); head('me',put(L(E.LAND2)+.01,g8(1.0,1.42,-13)),.2)
    # backwards: heels, wet jeans, palms
    CS=((2.1,2.9),(5.9,6.6),(8.75,9.45),(9.5,10.3),(4.1,4.9),(2.1,2.9)); GS=(1.0,2.0,3.1,4.2,5.3,7.0)
    for i,(a_,d_) in enumerate(E.PUSH): obj('hands',put(L(a_)+.02,filt(lv(sec('cloth',*CS[i],.05,.25),-18),4200,'low',1)),me_(0,.45),.9,.5,wet=.15); obj('hands',put(L(a_)-.02,filt(lv(sec('gravel',GS[i],GS[i]+.42,.02,.16),-20),5200,'low',1)),me_(.1 if i%2 else -.1,1.0),1.,.6,wet=.2); obj('hands',put(L(a_)+.16,nm(sec('run_puddle',PU_[i]-.01,PU_[i]+.22,.004,.12))*db(-15)),me_(-.36 if i%2 else .36,-.1),.7,.6,wet=.15); obj('hands',put(L(a_)+.17,low(nm(sec('slap',.68,1.0,.002,.12)),1500)*db(-12)),me_(-.36 if i%2 else .36,-.1),.7,.6,wet=.15)
    obj('steel',put(L(153.42),filt(nm(cut(ring(1),0,.6,.002,.4)),170,'high',1)*db(-16)),G1T,2.6,.9,wet=.35)              # the steel comes to rest beside his boots
    # his head meets something that should not be there
    BT=lambda x:P.eye(min(x,P.DUR))+np.array([.02,-.16,-.10]); G2H=(-2.37,float(E.eye(E.TOUCH)[1])-.45,1.62); obj('hit',put(L(E.TOUCH)-.012,low(kick(sec('thuds',2.82,3.7,.002,.3),5.),1100)),BT,.25,.3,wet=.12,lfe=.8); obj('hit',put(L(E.TOUCH)-.01,low(nm(sec('slap2',.02,.45,.003,.2)),1300)*db(-6)),BT,.25,.3,wet=.1); obj('behind',put(L(E.TOUCH)+.10,lv(sec('leather',.4,1.2,.03,.3),-19)),BT,.25,.3,wet=.1)
    hb(E.UPB+.10,10.05,12.0,-7.5,G2H); obj('behind',put(L(E.UPB)+.55,lv(sec('leather',3.2,4.0,.06,.3),-23)),G2H,.8,.5,wet=.15)
    # the steel goes up: it leaves the road with a short scrape, two gloves close round it, the wet coat pulls tight
    OV=(-2.30,float(E.eye(E.FRONT+.5)[1])+1.35,1.5); obj('steel',put(L(155.55),nm(cut(S1,5.80,6.75,.08,.3))*db(-15)),(OV[0]-.4,OV[1],.05),2.,.8,wet=.3)
    for a_,u,v,g in ((156.05,1.6,2.4,-19),(157.35,4.6,5.4,-20),(158.7,6.2,7.0,-22)): obj('grab',put(L(a_),lv(sec('leather',u,v,.06,.25),g)),OV,1.4,.6,wet=.2)
    for a_,u,v,g in ((156.3,.3,1.3,-24),(158.0,1.4,2.4,-26)): obj('grab',put(L(a_),filt(lv(sec('jacket',u,v,.15,.4),g),4200,'low',1)),OV,1.4,.6,wet=.2)
    a_=157.75; i=0
    while a_<161.0: head('breath',put(L(a_)-.12,lv(cut(br,BP[i%10]-.12,BP[i%10]+.42,.04,.15),-21)*db(np.interp(a_,[157.7,161.],[0,-6]))),.1); a_+=np.interp(a_,[157.7,161.],[.62,.50]); i+=1
    # one sound, and black
    q_=np.arange(int(1.6*SR))/SR; sub_=np.sin(2*np.pi*(34*q_+22*(.09*(1-np.exp(-q_/.09)))))*np.exp(-q_/.30)*np.minimum(1,q_/.002)
    fin=Z()
    for x,g,o in ((bA,0.,0),(rk,-2.,0),(kick(sec('bodythud',8.77,10.2,.002,.5),0.),0.,.012),(low(kick(sec('fall',3.29,4.6,.002,.5),0.),1500,1),-1.,.01),(low(kick(sec('sledge',.35,1.6,.002,.6),0.),1400),-6.,.012),(low(kick(sec('hooddeep',0,2.2,.002,.9),0.),900),-3.,.02),(sub_,1.,0)): fin+=put(L(E.HIT)-o,x,g)
    q_=t-L(E.HIT); fin=np.tanh(fin*1.1)*np.where(q_<.35,1,np.exp(-np.maximum(q_-.35,0)/.22)); b_('final')[:]+=fin[:,None]; r=oaconvolve(fin[:,None]*np.ones(2),WOOD,axes=0)[:n]*.18*np.exp(-np.maximum(q_,0)/.5)[:,None]; b_('final')[:]+=r; q6=b6('final'); q6[:,:3]+=fin[:,None]*np.array([.7,.7,.5]); q6[:,4:6]+=fin[:,None]*.45; q6[:,3]+=filt(fin,110,'low',2)
    for o,b_i,g in ((0.,.0,-9.),(.43,.36,-16.)): x=filt(nm(cut(hh,HB[2]-.03+b_i,HB[2]+.16+b_i,.01,.08)),420,'low',1); x=body(x,1.2)*db(g); x=put(L(E.HIT)+2.0+o,x); b_('end')[:]+=x[:,None]; b6('end')[:,:3]+=x[:,None]*np.array([.6,.6,.5]); b6('end')[:,3]+=filt(x,120,'low',2)*.7
# ---------- kept for the mixing desk ----------
W_=os.environ['OUTD']; os.makedirs(W_,exist_ok=True)
for k in list(BUS):
    x,y=BUS[k],b6(k); q=np.array([max(np.abs(x[i:i+4800]).max(),np.abs(y[i:i+4800]).max()) for i in range(0,n,4800)]); z_=np.flatnonzero(q>3e-6)
    if not len(z_): continue
    i0,i1=int(z_[0])*4800,min(n,(int(z_[-1])+1)*4800); np.savez(f'{W_}/{k}.npz',off=i0,two=x[i0:i1].astype('f2'),six=y[i0:i1].astype('f2'))
np.savez(W_+'/voice.npz',me=me.astype('f4'),ni=ni.astype('f4')); tick('ready')
