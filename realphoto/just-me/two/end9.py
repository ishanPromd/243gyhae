"""the end of the film: out of the car, down the road, the fall, the two of them. Movement of Daniel only, as numbers (F = film seconds, t = F-140). act9 calls install() last."""
import math,numpy as np; from act7 import ease,ss,lerpk,noise,HIP,KNE,DOR,LT,LS,ANK,PELV,leg; from scipy.interpolate import PchipInterpolator as PC
pi=math.pi; rad=math.radians; X0=140.; L_=lambda F:F-X0
# ---- moments (film seconds) ----
BUC=139.80; HANDLE=140.14; DOOR=140.46; OUT=140.66; FALL=141.36; LOOKC=141.46; GO=142.34; LOOK1=144.50; BACK1=145.72; LOOK2=146.90; SLIP=147.78; LAND2=148.30; CRAWL=149.0; TOUCH=152.56; BOOTS=152.74; UPB=153.30; FRONT=154.72; LIFT=154.9; HIT=162.60; END=166.2
BEG=139.62                                                                               # from here on this plan takes over
def seq(F,K,d0=.6):
    v=np.array(K[0][1],float)
    for a,x,*d in K[1:]:
        if F<=a: break
        k=ease(F,a,d[0] if d else d0); v=v*(1-k)+np.array(x,float)*k
    return v
# ---- the steps ----
def _ph():
    T=np.arange(141.,150.,1/240); f=np.interp(T,[GO-.05,GO+.35,GO+1.1,LOOK1,LOOK1+.4,BACK1,BACK1+.5,LOOK2,SLIP],[0,2.2,2.75,2.85,2.65,2.65,2.9,2.95,2.8]); f[T>SLIP]=0; return T,np.cumsum(f)/240/2+.30
_TP,_PH=_ph(); phase=lambda F:float(np.interp(F,_TP,_PH))
def _strikes():
    o=[]
    for s,of in ((-1,0.),(1,.5)):
        q=_PH+of; k=np.floor(q); i=np.nonzero(np.diff(k)>0)[0]; o+=[(float(_TP[j]),s) for j in i if GO+.02<_TP[j]<SLIP]
    return sorted(o)
STR=_strikes(); runk=lambda F:ease(F,GO-.10,.55)*(1-ease(F,SLIP-.05,.16))
# ---- where his eyes travel ----
K=[(139.4,-.385,-.10,1.13),(139.95,-.39,-.11,1.12),(140.20,-.42,-.04,1.11),(140.46,-.52,.04,1.07),(140.70,-.82,.06,1.00),(140.93,-1.25,.03,.90),(141.14,-1.66,.02,.74),(141.36,-1.98,.09,.585),(141.62,-2.10,.12,.60),(141.95,-2.15,.12,.655),(142.25,-2.20,.03,.74),(142.52,-2.28,-.35,1.02),(142.85,-2.36,-1.25,1.36),(143.20,-2.40,-2.50,1.58)]
_V=[(143.2,3.75),(143.9,4.2),(LOOK1,4.2),(145.0,3.6),(BACK1,3.6),(146.3,4.15),(LOOK2,4.1),(147.4,3.6),(SLIP,3.5),(160,3.5)]
_tr=np.arange(143.20,150.,1/120); _yr=-2.50-np.r_[0,np.cumsum(np.interp(_tr,[v[0] for v in _V],[v[1] for v in _V])[:-1])]/120; ys=lambda F:float(np.interp(F,_tr,_yr)); YS=ys(SLIP); Y2=YS-1.35            # where he slips, where his head comes down
_xr=PC([143.2,144.2,145.2,146.2,147.2,SLIP,150.],[-2.40,-2.30,-2.42,-2.55,-2.42,-2.38,-2.38])(_tr)
XE=-2.40
PUSH=[(149.00,.38),(149.62,.42),(150.24,.44),(150.86,.44),(151.48,.44),(152.10,.40)]       # six pushes backwards: when, how far
def _crawl(F): return sum(d*float(ss((F-a)/.42)) for a,d in PUSH)
YT=Y2-.06-_crawl(200.)                                                                     # his eyes when his head meets the boots
_i=np.searchsorted(_tr,[SLIP]); _j=np.arange(24,int(_i[0])-6,24)
_kt=np.r_[[k[0] for k in K],_tr[_j],SLIP]; _kx=np.r_[[k[1] for k in K],_xr[_j],_xr[_i]]; _ky=np.r_[[k[2] for k in K],_yr[_j],_yr[_i]]; _kz=np.r_[[k[3] for k in K],np.full(len(_j)+1,1.655)]
Q=[(SLIP+.16,-2.40,YS-.52,1.42),(SLIP+.33,-2.42,YS-1.00,.90),(LAND2,XE,Y2+.03,.325),(LAND2+.10,XE,Y2-.02,.345),(LAND2+.30,XE,Y2-.05,.335),(LAND2+.75,XE,Y2-.06,.50),(149.25,XE,Y2-.06,.565),(153.,XE,Y2-.06,.565),(170.,XE,Y2-.06,.565)]
_kt=np.r_[_kt,[q[0] for q in Q]]; _kx=np.r_[_kx,[q[1] for q in Q]]; _ky=np.r_[_ky,[q[2] for q in Q]]; _kz=np.r_[_kz,[q[3] for q in Q]]
_gt=np.arange(139.4,169.,1/240); _g=np.hanning(int(.13*240)|1); _g/=_g.sum(); _pp=np.stack([np.convolve(np.pad(PC(_kt,q)(_gt),len(_g)//2,'edge'),_g,'valid') for q in (_kx,_ky,_kz)],1)
def path(F):
    p=np.array([np.interp(F,_gt,_pp[:,i]) for i in range(3)])
    if F>148.9: p[1]-=_crawl(F); p[2]+=sum(.030*math.sin(pi*min(1,max(0,(F-a)/.46))) for a,_ in PUSH)-.035*float(ease(F,TOUCH,.10))*(1-float(ease(F,TOUCH+.12,.4)))
    if F>TOUCH: p=p+np.array([.0,.17,-.05])*float(ease(F,BOOTS+.10,.55))+np.array([.02,-.05,-.055])*float(ease(F,FRONT,.5))+np.array([0,-.01,-.045])*float(ease(F,155.8,4.5))+np.array([.05,-.04,-.05])*float(ease(F,HIT-.28,.26))
    return p
SHK=[(DOOR+.03,.7),(141.12,.8),(FALL,1.7),(SLIP+.02,.5),(LAND2,3.0),(LAND2+.13,1.2),*[(a+.36,.35) for a,_ in PUSH],(TOUCH,1.1),(FRONT+.35,.3)]
def jolts(F):
    z=p=r=0.
    for a,sd in STR:
        q=F-a
        if 0<=q<.45: e=math.exp(-q/.075); z+=-.013*e*math.sin(2*pi*7.5*q); p+=-.55*e*math.sin(2*pi*6.8*q+.3); r+=sd*.35*e*math.sin(2*pi*5.5*q)
    for a,m in SHK:
        q=F-a
        if 0<=q<.6: e=math.exp(-q/.10); z+=-.018*m*e*math.sin(2*pi*5.5*q); p+=-1.6*m*e*math.sin(2*pi*5.*q); r+=1.1*m*e*math.sin(2*pi*4.*q)
    return z,p,r
# his breath: fast and high after the run, then he hardly breathes
_bt=np.arange(139.,168.,1/60); _bi=np.cumsum(np.interp(_bt,[142,148,152,155,158,162],[1.5,2.2,2.0,1.9,1.6,1.2]))/60; breath=lambda F:math.sin(2*pi*float(np.interp(F,_bt,_bi))); bra=lambda F:float(np.interp(F,[148.6,149.3,154,160,162],[0,1.,1.,.8,.4]))
# ---- the way his body faces: he falls out to the left, turns over, runs back along the road; slipping he spins round and lies with his feet towards the car ----
HD=[(139.,(0.,)),(OUT-.24,(-58.,),.45),(FALL-.30,(-104.,),.42),(LOOKC+.02,(-186.,),.50),(GO,(-181.,),.6),(LOOK1+.05,(-187.,),.4),(BACK1,(-180.,),.4),(LOOK2+.02,(-190.,),.4),(SLIP-.04,(-357.,),.66),(BOOTS,(-368.,),.4),(FRONT,(-360.,),.4)]
heading=lambda F:float(seq(F,HD)[0])
LN=[(139.,(.33,)),(HANDLE,(.18,),.3),(OUT-.1,(-.45,),.35),(FALL-.28,(-1.12,),.30),(LOOKC+.05,(-.72,),.45),(GO-.15,(-.50,),.40),(GO+.15,(-.17,),.8),(SLIP-.02,(.45,),.28),(SLIP+.22,(1.28,),.30),(LAND2+.25,(.98,),.6),(BOOTS+.05,(.86,),.4),(FRONT,(1.02,),.5),(156.,(1.08,),4.)]
lean=lambda F:float(seq(F,LN)[0])
lie=lambda F:ease(F,SLIP+.10,.42)                                                         # 1: on the ground, on his back
# ---- where he looks: yaw, pitch, roll, focal length ----
GZ=[(139.,(-4,-7,-5,800)),(BUC-.03,(25,-41,2.5,830),.17),(HANDLE-.03,(-44,-25,-4.,800),.19),(DOOR-.02,(-74,-17,-7.,770),.23),(OUT+.10,(-80,-34,-9.,770),.26),(FALL-.22,(-106,-50,5.,770),.27),(LOOKC,(-272,13,-4.,900),.42),(LOOKC+.44,(-271,15,-2.,1060),.35),(GO-.10,(-181,-6,2.,800),.42),(143.35,(-179,-8.5,-.5,790),.6),
    (LOOK1,(-349,-4.0,4.,940),.42),(LOOK1+.38,(-354.5,-2.6,2.5,1560),.42),(BACK1,(-181,-12,-2.,790),.40),(BACK1+.55,(-180,-10,0,820),.4),(LOOK2,(-352,-2.,4.,930),.38),(LOOK2+.34,(-357,1.0,2.5,1400),.36),(SLIP-.02,(-354,9,16.,800),.22),(SLIP+.20,(-350,40,-10.,780),.24),(LAND2-.05,(-355,33,6.,780),.12),(LAND2+.26,(-359.5,9,1.5,840),.46),(149.6,(-359,8.5,0,960),1.2),(151.0,(-360,10.,.5,1000),1.5),(TOUCH-.02,(-359,14,2.,860),.12),
    (BOOTS,(-505,-41,-7.,820),.42),(UPB,(-514,-6,-4.,800),.60),(UPB+.42,(-520,44,-3.,790),.72),(FRONT,(-361,22,3.,820),.34),(155.6,(-360,25,1.,830),1.0),(157.6,(-360.5,31,-1.,850),2.4),(160.2,(-359.5,36,.5,870),1.8),(HIT-.26,(-352,31,-8.,800),.24)]
def gaze(F):
    v=seq(F,GZ,.4); w=v.copy(); r=runk(F); ph=2*pi*phase(F); z,p,ro=jolts(F); st=1-r; l=lie(F); f=.6+.4*math.exp(-max(0,F-156.)/4.)
    v[0]+=r*(1.5*math.sin(ph+.6))+.5*noise(F,.45,1)+r*.7*noise(F,1.1,2)+st*(.33*noise(F,3.3,5))*f+l*.7*noise(F,.8,9); v[1]+=r*(.85*math.cos(2*ph+1.1))+p+.4*noise(F,.5,3)+st*.28*noise(F,3.9,6)*f+r*.5*noise(F,1.3,4)+l*(.6*noise(F,.7,8)+.42*bra(F)*breath(F)); v[2]+=r*(1.25*math.sin(ph+.1))+ro+.4*noise(F,.35,7)
    k=float(np.clip(1150/w[3],.38,1)); v[:3]=w[:3]+(v[:3]-w[:3])*k; return v
def eye(F):
    p=path(F); r=runk(F); ph=phase(F); h=heading(F); z,_,_=jolts(F); R=np.array([math.cos(rad(h)),-math.sin(rad(h)),0]); Fw=np.array([math.sin(rad(h)),math.cos(rad(h)),0]); zz=PELV(ph)+.50*math.cos(.17)+.235; p[2]=p[2]*(1-r)+r*zz+z*(1-.5*lie(F)); s=1-r
    p=p+R*(.018*r*math.sin(2*pi*ph+.2))+Fw*(.010*r*math.sin(4*pi*ph))+s*np.array([.002*noise(F,3.1,1),.002*noise(F,2.7,2),.0025*noise(F,3.6,3)])+np.array([0,.004,.006])*breath(F)*bra(F); p[2]=max(p[2],.27); return p
def torso(F):
    e=eye(F); h=heading(F); L=lean(F); r=runk(F); ph=2*pi*phase(F); g=gaze(F)[0]; d=(g-h+180)%360-180; l=lie(F); tw=r*(7.*math.sin(ph))+.22*np.clip(d,-150,150)*ease(F,OUT,.4)*(1-.55*l)+.10*np.clip(d,-60,60)*(1-ease(F,OUT,.4)); hh=h+tw; Fv=np.array([math.sin(rad(hh)),math.cos(rad(hh)),0.]); a=-L; Fb=np.array([math.sin(rad(h)),math.cos(rad(h)),0.])
    nk=ease(F,OUT-.1,.4)*(1-ease(F,GO,.6)); sh=e-Fv*(.085+.10*nk+.045*l)-np.array([0,0,.235-.09*nk-.045*l]); sh[2]=max(sh[2],.175) if l>.5 else sh[2]; pel=sh-Fb*(.50*math.sin(a))-np.array([0,0,.50*math.cos(a)]); pel[2]=max(pel[2],.135); return dict(sh=sh,L=L,h=hh,hb=h,roll=rad(1.8)*r*math.sin(ph),pel=pel)
def dooropen(F): q=float(ease(F,DOOR-.02,.42))*64.; u=max(0.,F-DOOR-.42); return q+3.5*math.exp(-u/.12)*math.sin(u*26)
# ---- his legs: thigh, shin, foot (from straight down, forward +), first the left ----
SKT=.12
def _reach(y,z,dy,dz):
    """hip (y,z) -> ankle: thigh and shin angle with the knee up"""
    v=np.array([dy-y,dz-z]); r=min(np.linalg.norm(v),.995*(LT+LS-.02)); f=math.atan2(v[0],-v[1]); l2=LS-.02; A=math.acos(max(-1,min(1,(LT*LT+r*r-l2*l2)/(2*LT*r)))); B=math.acos(max(-1,min(1,(l2*l2+r*r-LT*LT)/(2*l2*r)))); return f+A,f-B
def _foot(i,F):
    """where the heel of foot i is on the road while he pushes himself away: it stays, then is drawn in again"""
    y0=Y2-.06+.50+.36+(.10 if i else -.04); q=[(a+(.52 if k%2==i else 9.),d) for k,(a,d) in enumerate(PUSH)]; y=y0; up=0.; back=0.
    for k,(a,d) in enumerate(PUSH):
        if k%2==i: s=a-.26; u=float(ease(F,s,.24)); y-=u*(.84 if k>1 else .40); up+=.07*math.sin(pi*u)
    return y,.085+up
def legs(F):
    r=runk(F); ph=phase(F); st=seq(F,[(139.,(1.61,1.58,.80,.92)),(OUT-.05,(1.25,1.05,.35,.15),.45),(FALL-.25,(1.55,.75,-.35,-.75),.3),(LOOKC,(1.45,.95,-.75,-.95),.4),(GO-.25,(1.35,.25,.05,-.60),.35),(SLIP-.03,(1.05,1.75,.30,1.10),.20),(SLIP+.20,(1.75,2.05,1.15,.85),.26)]); ft=[-.05*(1-ease(F,OUT,.3))-.5*ease(F,OUT,.3)*(1-ease(F,SLIP-.05,.2))+.25*ease(F,SLIP,.2)]*2; l=ease(F,LAND2-.02,.45)
    if l>0:
        T=torso(F); g=[]
        for i in (0,1): y,z=_foot(i,F); fw=np.array([math.sin(rad(T['hb'])),math.cos(rad(T['hb']))]); g.append(_reach(0,T['pel'][2],(y-T['pel'][1])*1.,z))
        s2=np.array([g[0][0],g[1][0],g[0][1],g[1][1]]); st=st*(1-l)+s2*l; ft=[f*(1-l)+.30*l for f in ft]
    a=[leg(ph),leg(ph+.5)]; th=[(1-r)*st[i]+r*a[i][0] for i in (0,1)]; sk=[(1-r)*st[2+i]+r*a[i][1] for i in (0,1)]; ft=[(1-r)*ft[i]+r*a[i][2] for i in (0,1)]; ou=.012*r+(1-r)*(.10+.12*l); return th,sk,ft,ou
def install(A):
    """hands the plan over to act9"""
    g0,e0,t0,w0=A.gaze,A.eye,A.torso,A.ride; k_=lambda F:ease(F,BEG,.30)
    def bl(f,old):
        def h(t):
            F=t+X0
            if F<=BEG: return old(t)
            return f(F) if F>=BEG+.30 else old(t)*(1-k_(F))+f(F)*k_(F)
        return h
    A.gaze=A.gazep=bl(gaze,g0); A.eye=A.eyep=bl(eye,e0)
    def tor(t):
        F=t+X0
        if F<=BEG: return t0(t)
        b=torso(F); k=ease(F,BEG,.55)
        if k>=1: return b
        a=t0(t); return {n:a[n]*(1-k)+b[n]*k for n in a}
    A.torso=tor; A.heading=lambda t:heading(t+X0) if t+X0>BEG else 0.; A.lean=lambda t:lean(t+X0) if t+X0>BEG else .33; A.runk=lambda t:runk(t+X0); A.phase=lambda t:phase(t+X0) if t+X0>BEG else .3; A.dooropen=lambda t:dooropen(t+X0) if t+X0>DOOR-.05 else 0.; A.STR=[(L_(a),s) for a,s in STR]
    A.ride=lambda t:w0(t)*(1-float(ease(t+X0,140.25,.9))); A.heave0=A.heave; A.heave=lambda t:A.heave0(t)*(1-float(ease(t+X0,BEG,.3)))
    for n,v in dict(GRAB=BUC,HANDLE=HANDLE,DOOR=DOOR,OUT=OUT,FALL=FALL,UP=GO-.3,GO=GO,LOOK1=LOOK1,BACK1=BACK1,LOOK2=LOOK2,BACK2=SLIP,SLAM=999.+X0,LIGHTS=999.+X0,BLACK=HIT).items(): setattr(A,n,L_(v))
if __name__=='__main__':
    T=np.arange(BEG+.3,HIT+.01,1/30); E=np.array([eye(F) for F in T]); G=np.array([gaze(F) for F in T]); v=np.linalg.norm(np.diff(E,axis=0),axis=1)*30; w=np.abs(np.diff(G[:,:2],axis=0)).max(1)*30
    for i in range(0,len(T),12): q=torso(T[i]); th,sk,ft,_=legs(T[i]); print(f'{T[i]:6.2f} eye {E[i].round(2)} yaw {G[i,0]:6.1f} p {G[i,1]:5.1f} f {G[i,3]:5.0f} v {v[min(i,len(v)-1)]:.1f} turn {w[min(i,len(w)-1)]:4.0f} sh {q["sh"].round(2)} pel {q["pel"].round(2)} head {q["hb"]:.0f} thigh {np.degrees(th).round()} shin {np.degrees(sk).round()}')
    print('top speed',v.max().round(1),T[v.argmax()].round(2),'fastest look',w.max().round(),T[w.argmax()].round(2),'slip at y',YS,'touch',YT,'steps',len(STR))
