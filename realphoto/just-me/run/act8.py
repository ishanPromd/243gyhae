"""the plan of the whole second half on one clock. t = 0 is the start of the running test (act7), film time = t + X0.
Before 0: the truck has passed and stops, its driver walks back, drags the bat, jumps on the bonnet. After 12.8: his own car rolls past him."""
import sys,os,math,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); FILM=os.path.join(HERE,'../film')
import act7 as O; from act7 import *; from act7 import _P,_c
sys.path[:0]=[FILM,os.path.join(HERE,'../car')]
FPS=30; X0F=2968; X0=X0F/FPS; F0=1536; DUR=35.2                                             # the test starts at film frame X0F; F0: the first film frame drawn the new way
L_=lambda film:film-X0                                                                  # film clock -> this clock
f_=L_
# ---- moments before the test (film seconds) ----
SW=L_(52.72); WIPES=[L_(51.854),L_(70.0),L_(79.6)]; WDUR=1.62; OFFL=L_(52.854); BRK=L_(51.62); STOPT=L_(55.05); TDOOR=L_(57.55); LAMP=L_(59.4); TSHUT=L_(58.75)
B=dict(d10a=55.75,n10a=58.25,d10b=59.35,d10c=61.35,n11a=64.0,d11a=65.75,d12a=71.6,n12a=73.45,n13=76.75,d13=79.45,n16=81.35,d15=83.45,n17=84.3,d16=86.3,n18=87.55,n24=93.75,d24=95.70); B={k:L_(v) for k,v in B.items()}
TK=dict(d10a=('stop_1',.19,2.42),n10a=('stop_1',2.73,3.60),d10b=('stop_1',3.99,5.55),d10c=('stop_1',6.15,8.55),n11a=('stop_1',8.95,10.42),d11a=('stop_1',10.42,13.30),d12a=('drag_1',3.95,5.52),n12a=('drag_1',5.95,8.62),n24=('bonnet_1',.15,1.95),d24=('bonnet_1',2.30,5.36),n13=('s4_1',.144,2.544),d13=('s4_1',2.869,4.148),n16=('s5_1',5.378,7.167),d15=('s5_1',7.456,7.849),n17=('s5_1',8.166,9.867),d16=('s5_1',10.38,10.80),n18=('s5_1',11.246,14.80),
 r01=('s14_1',.066,4.268),o03=('s14_1',5.355,6.148),m02=('saw_1',.20,4.05),d30=('mycar_1',.20,1.40))
STAND=L_(84.7); STARE=L_(85.3); RUSH=L_(91.62); LEAP=L_(92.72); SLAM1=L_(93.02); BLOW1=L_(95.35); GLANCE=L_(90.2); UPL=L_(92.45)
# ---- moments after the test ----
HALT=15.6; ROLLBY=19.6; SURV=17.35; FIVE=22.55; AWAY=23.55; COMES=27.1; SAW=28.0; MYC=32.55; BLACK=34.35
B.update(r01=SURV,o03=FIVE,m02=SAW,d30=MYC); BEND={k:B[k]+TK[k][2]-TK[k][1] for k in B}
import act as OA                                                                        # the acting of the first half: the change from one way of drawing to the other happens inside the same movement
_od={}
def old(t):
    k=round(t*240)
    if k not in _od: h=OA.head(t+X0); _od[k]=(np.array([h[0],h[1],h[2],h[3]],float),np.array(h[4],float))
    return _od[k]
# ---- the eyes before the test ----
_g0,_e0=old(SW)
def seq(t,K,d0=.6):
    v=np.array(K[0][1],float)
    for a,x,*d in K[1:]:
        if t<=a: break
        k=ease(t,a,d[0] if d else d0); v=v*(1-k)+np.array(x,float)*k
    return v
GP=[(SW,(2.,-6.3,0,900)),(f_(52.95),(0,-18.5,0,930),.55),(f_(54.0),(2,-4.6,.2,985),.60),(f_(56.7),(1,-4.4,0,1030),.9),(B['n10a']-.10,(15,-15,.4,930),.55),(B['d10b']-.15,(2,-5,0,960),.55),(f_(61.15),(6,-3.6,.6,960),.55),(f_(62.6),(1,-4.6,0,1090),.8),(B['n11a']+.45,(16,-16,.5,930),.60),(B['d11a']+.15,(4,-9,0,910),.55),(f_(67.7),(-34,-17,-.8,900),.75),(f_(68.9),(2,-7,0,930),.65),(WIPES[1]-.45,(8,-13,.3,920),.45),(WIPES[1]+.35,(0,-4.8,0,1000),.55),(B['d12a']+.30,(.5,-4.3,0,1290),1.0),
    (B['n12a']+.55,(14,-14,.4,930),.6),(B['n12a']+1.75,(-37,-29,-1.,900),.60),(B['n13']-.05,(2,-6,0,930),.60),(B['n13']+1.25,(16,-15,.5,940),.6),(B['d13']+.62,(0,-4.5,0,1120),.7),(B['n16']+1.15,(30,4.5,1.,1010),.6),(B['d15']+.35,(1,-5,0,1080),.55),(STARE+.62,(1,-4,0,930),.42),(B['d16']+.45,(3,-3.5,1.,1080),.9),(B['n18']+1.55,(0,-5,0,1000),.7),(GLANCE,(-1.5,-19.5,.6,1170),.55),
    (UPL,(3,-3.5,0,960),.27),(SLAM1+.01,(5,3.5,1.2,860),.16),(SLAM1+.75,(7,2.5,.8,900),.5),(B['n24']+1.0,(16,-9,0,900),.5),(B['d24']-.62,(9,6.5,0,900),.32),(BLOW1+.02,(-9,6.,-2.8,850),.13),(BLOW1+.55,(12,5.5,1.,930),.45),(f_(97.35),(17,3,.6,1040),.6),(f_(98.35),(15,5,0,1080),.5)]
EP=[(SW,tuple(_e0)),(f_(53.9),(-.35,.050,1.158),.9),(B['n10a'],(-.36,.0,1.164),.8),(f_(62.4),(-.35,.075,1.156),.9),(B['n11a']+.5,(-.36,.0,1.164),.9),(f_(67.6),(-.385,.0,1.160),.7),(f_(69.2),(-.37,.0,1.164),.7),(B['d12a']-.1,(-.35,.115,1.152),1.0),(B['n12a']+1.6,(-.395,.02,1.158),.7),(B['n13'],(-.37,.0,1.164),.7),(B['d13']+.5,(-.355,.07,1.158),.8),(B['n16']+1.1,(-.35,.02,1.166),.6),(STARE+.55,(-.375,-.055,1.170),.5),(GLANCE,(-.375,.060,1.150),.6),(UPL,(-.37,.0,1.162),.3),
    (SLAM1+.01,(-.372,-.100,1.176),.17),(SLAM1+.8,(-.37,-.070,1.168),.6),(BLOW1+.02,(-.395,-.120,1.160),.14),(BLOW1+.7,(-.37,-.075,1.164),.6),(f_(98.2),(-.37,-.06,1.165),.6)]
EVP=[(OFFL,0,.25,0,0,0,0,6,.08),(SLAM1,.5,-3.4,1.2,0,.012,-.022,3.4,.30),(SLAM1+.36,-.4,1.3,-.8,0,.004,-.010,3.8,.22),(f_(94.25),.2,.7,.3,0,0,-.005,4.2,.2),(BLOW1,-.8,2.0,1.2,.004,-.012,.007,5.6,.17),(BLOW1+.95,.2,.8,.4,0,0,-.005,4.5,.2)]          # blows that go through the car
def shakep(t):
    v=np.zeros(6)
    for a,ya,p,r,x,y,z,hz,td in EVP:
        q=t-a
        if 0<=q<td*6: v+=np.array([ya,p,r,x,y,z])*math.exp(-q/td)*math.sin(2*pi*hz*q)
    return v
def fearp(t): return float(np.interp(t,[f_(70),f_(72),f_(80),f_(85.3),f_(92.4),SLAM1,SLAM1+.1,BLOW1,BLOW1+.1,0.],[0,.12,.2,.45,.5,.5,1.4,1.0,1.5,1.]))
def _calmp(t):
    """he is alive: he breathes, shifts a little, follows his own talking"""
    q=t+X0; a=OA.alive(q); br=math.sin(2*pi*q*.27); f=fearp(t); w=OA.wob
    return np.array([.62*a[0]+w(q,.30,0)+.25*f*noise(t,3.3,5),.62*a[1]+w(q,.26,2)+.15*br+.22*f*noise(t,3.9,6),.6*a[2]+w(q,.12,4),.7*a[3]+w(q,.003,1.3),.7*a[4]+w(q,.0035,3.3),.0022*br+.0012*f*noise(t,3.6,3)])
def _talk(t):
    k=sum(ease(t,B[l]-.05,.15)*(1-ease(t,BEND[l],.15)) for l in ('d10a','d10b','d10c','d11a','d12a','d13','d15','d16','d24')); return k*np.array([.5*math.sin(t*3.1),-.55*(.5+.5*math.sin(t*4.3+1.)),.2*math.sin(t*2.3+2)])
_d0=np.array([_g0[0]-2.,_g0[1]+6.3,_g0[2],_g0[3]-900])
def gazep(t):
    if t<=SW: return old(t)[0]
    v=seq(t,GP); c=_calmp(t); s=shakep(t); k=float(np.clip(1050/v[3],.5,1)); n=np.zeros(4); u=ease(t,SW,.6); n[:3]=(c[:3]+_talk(t))*k*u+s[:3]; g=v+n+_d0*(1-u); w=1-ease(t,-.55,.55)
    return g if w>=1 else g*w+(1-w)*O.gaze(t)
def eyep(t):
    if t<=SW: return old(t)[1]
    v=seq(t,EP); c=_calmp(t); s=shakep(t); w=1-ease(t,-.55,.55); u=ease(t,SW,.6); e=v+c[3:]*u+s[3:]; return e if w>=1 else e*w+(1-w)*O.eye(t)
# ---- after the test: he jumps to the side of the road, his own car rolls past, the driver of the truck comes ----
SX=-6.02; SY=54.3                                                                       # where he comes to stand: the verge on the left
_tp=np.arange(12.2,DUR+1.5,1/120); _p0=O.path(12.2)
def _post():
    v=np.interp(_tp,[12.2,12.8,13.4,14.1,14.9,15.6,16.2],[5.35,5.4,5.5,5.0,2.6,.7,0.]); y=_p0[1]+np.r_[0,np.cumsum(v[:-1])]/120; y=y+(SY-y[-1])*np.clip((_tp-12.9)/2.7,0,1); x=PchipInterpolator([12.2,12.5,12.9,13.5,14.2,14.9,15.6,16.3,18.,20.,23.,26.,28.,33.,37.],[_p0[0],O.path(12.5)[0],-2.55,-3.1,-4.55,-5.75,-6.08,-6.02,-6.0,-6.05,-6.02,-5.95,-5.98,-5.92,-5.92])(_tp)
    y=y+np.interp(_tp,[16.2,18.5,22,24.5,27,29,34],[0,.05,-.02,.22,.30,.22,.28]); g=np.hanning(31); g/=g.sum(); return [np.convolve(np.pad(q,15,'edge'),g,'valid') for q in (x,y)]
_xp,_yp=_post()
def pathq(t): k=ease(t,12.25,.5); p=np.array([np.interp(t,_tp,_xp),np.interp(t,_tp,_yp),0.]); q=O.path(min(t,13.9)); q[2]=0.; return q*(1-k)+p*k
def _phq():
    t=np.arange(12.,DUR+1,1/240); f=np.interp(t,[12,13.2,14.1,14.9,15.5,15.9,16.2],[3.05,3.05,2.9,2.2,1.5,.6,0]); p=np.cumsum(f)/240/2; return t,p-np.interp(12.,t,p)+O.phase(12.)
_TQ,_PQ=_phq(); _ph7=O.phase; phase=lambda t:_ph7(t) if t<12. else float(np.interp(t,_TQ,_PQ))
def _strq():
    o=[]
    for s,of in ((-1,0.),(1,.5)):
        q=_PQ+of; k=np.floor(q); i=np.nonzero(np.diff(k)>0)[0]; o+=[(float(_TQ[j]),s) for j in i if _TQ[j]>12.01]
    return sorted(o)
STR=sorted([q for q in O.STR if q[0]<=12.01]+_strq()); SHUF=[(17.9,-1),(18.35,1),(24.1,1),(24.5,-1),(27.05,-1),(27.4,1),(31.9,1)]                     # small steps on the spot
runk=lambda t:O.runk(t) if t<13 else 1-ease(t,14.7,1.3)
GQ=[(12.8,(1.,-3.,0,800)),(13.05,(-172,-3.5,-3.,900),.40),(13.62,(-40,-19,4.,800),.36),(14.45,(-28,-33,3.,800),.42),(15.35,(-4,-40,-2.,800),.55),(16.05,(128,-8,-4.,850),.72),(17.0,(149,-4.6,-2.,930),.55),(18.35,(133,-7,0,930),1.0),(ROLLBY-.75,(98,-8.5,1.,960),1.15),(20.7,(90,-6.9,.5,1330),.9),(FIVE-.35,(86.6,-5.3,0,1800),.8),(AWAY+.15,(66,-5,1.,950),.8),(24.6,(29,-3.4,.5,930),1.1),(25.7,(21,-2.6,0,1010),1.1),(COMES,(152,-9,-2.,900),.62),(28.6,(156,-3.5,-1.,930),.8),(30.05,(156,-2.5,0,1000),.6),(BEND['m02']+.12,(24,-2.4,1.,960),.72),(33.2,(23,-3.,0,1130),1.2)]
EVQ=[(15.62,1.,2.2,-1.5,2.4,.30)]
def joltq(t):
    z=p=r=0.
    for a,sd in STR:
        q=t-a
        if 0<=q<.45: e=math.exp(-q/.075)*max(.25,runk(a)); z+=-.013*e*math.sin(2*pi*7.5*q); p+=-.55*e*math.sin(2*pi*6.8*q+.3); r+=sd*.35*e*math.sin(2*pi*5.5*q)
    for a,sd in SHUF:
        q=t-a
        if 0<=q<.6: e=math.exp(-q/.12)*.30; z+=-.013*e*math.sin(2*pi*5*q); p+=-.5*e*math.sin(2*pi*4.5*q); r+=sd*.35*e*math.sin(2*pi*3.5*q)
    return z,p,r
pant=lambda t:float(np.interp(t,[15.2,16.,20,26,33],[0,1.,.75,.45,.35])); _pr=np.arange(15,DUR+2,1/60); _pi=np.cumsum(np.interp(_pr,[15,18,24,34],[1.25,1.05,.75,.62]))/60; pantp=lambda t:float(np.interp(t,_pr,_pi))
def gazeq(t):
    k=ease(t,12.8,.25); v=seq(t,GQ); r=runk(t); ph=2*pi*phase(t); z,p,ro=joltq(t); n=np.zeros(4); q=float(np.clip(1050/v[3],.45,1)); st=1-r
    n[0]=r*(1.5*math.sin(ph+.6))+.5*noise(t,.45,1)+r*.7*noise(t,1.1,2)+st*(.42*noise(t,.62,5)); n[1]=r*(.85*math.cos(2*ph+1.1))+p+.4*noise(t,.5,3)+r*.5*noise(t,1.3,4)+st*pant(t)*.75*math.sin(2*pi*pantp(t)); n[2]=r*(1.25*math.sin(ph+.1))+ro+.4*noise(t,.35,7)
    for a,ya,pp,rr,hz,td in EVQ:
        u=t-a
        if 0<=u<td*6: n[:3]+=np.array([ya,pp,rr])*math.exp(-u/td)*math.sin(2*pi*hz*u)
    g=v+n*q; return g if k>=1 else g*k+(1-k)*O.gaze(min(t,13.))
BENDK=lambda t:ease(t,15.25,.6)*(1-ease(t,15.95,.75))                                      # hands on his knees for a moment
HQ=[(12.8,[O.heading(12.8)]),(13.5,[-22.],.6),(14.7,[-12.],.6),(15.75,[88.],1.0),(17.,[104.],.8),(19.2,[88.],1.2),(24.2,[50.],1.2),(COMES-.05,[122.],.8),(BEND['m02']+.1,[52.],.9)]
def headingq(t): return float(seq(t,HQ)[0])
def gz_(x): d=abs(x+2.35)-3.45; s=lambda a,b:(lambda q:q*q*(3-2*q))(min(1,max(0,(d-a)/(b-a)))); return 0. if d<0 else -.03*s(0,.5)-.22*s(1.0,2.6)+.20*s(3.,4.6)
def eyeq(t):
    p=pathq(t); r=runk(t); ph=phase(t); h=heading(t); z,_,_=joltq(t); R=np.array([math.cos(rad(h)),-math.sin(rad(h)),0]); F=np.array([math.sin(rad(h)),math.cos(rad(h)),0]); g=float(gz_(p[0])); up=PELV(ph)+.50*math.cos(.17)+.235; st=1.655+.004*math.sin(2*pi*pantp(t))*pant(t); p[2]=g+up*r+(1-r)*st+z; b=BENDK(t); p=p+R*(.018*r*math.sin(2*pi*ph+.2)+.010*(1-r)*noise(t,.23,1))+F*(.010*r*math.sin(4*pi*ph)+.008*(1-r)*noise(t,.19,2)+.30*b); p[2]-=.27*b
    k=ease(t,12.6,.5); return p if k>=1 else O.eye(min(t,13.2))*(1-k)+p*k
# ---- one plan ----
def gaze(t): return gazep(t) if t<0 else O.gaze(t) if t<12.8 else gazeq(t)
def eye(t): return eyep(t) if t<0 else O.eye(t) if t<12.8 else eyeq(t+0.)
def heading(t): return O.heading(t) if t<12.8 else headingq(t)
def lean(t): return O.lean(t) if t<13 else float(seq(t,[(13.,[O.lean(13.)]),(14.6,[-.05],1.0),(15.25,[-.62],.6),(16.0,[-.04],.75)])[0])
_T0=O.torso(0.)
def torso(t):
    if t<0:
        e=eye(t); s=np.array([-.385,-.085,.930])+(e-np.array([-.37,-.06,1.165]))*[.8,.75,.7]; h=.16*np.clip(gaze(t)[0],-60,60); k=ease(t,-.6,.6); return dict(sh=s*(1-k)+k*_T0['sh'],L=.33,h=h*(1-k)+k*_T0['h'],hb=0.,roll=0.,pel=_T0['pel'])
    if t<12.8: return O.torso(t)
    e=eye(t); h=heading(t); L=lean(t); r=runk(t); ph=2*pi*phase(t); g=gaze(t)[0]; d=(g-h+180)%360-180; tw=r*(7.*math.sin(ph))+.22*np.clip(d,-150,150); hh=h+tw; F=np.array([math.sin(rad(hh)),math.cos(rad(hh)),0.]); a=-L; Fb=np.array([math.sin(rad(h)),math.cos(rad(h)),0.]); sh=e-F*.085-np.array([0,0,.235]); pel=sh-Fb*(.50*math.sin(a))-np.array([0,0,.50*math.cos(a)]); return dict(sh=sh,L=L,h=hh,hb=h,roll=rad(1.8)*r*math.sin(ph),pel=pel)
# ---- his car ----
def headl(t): return (1. if t<OFFL else 0.) if t<0 else O.headl(t) if t<14 else 1.
_cv=[(12.0,5.2),(12.8,6.1),(13.6,7.6),(14.6,8.0),(16.2,6.6),(17.8,4.3),(19.2,2.2),(20.2,.7),(20.75,0.),(23.45,0.),(24.3,3.0),(25.8,8.2),(28.,13.),(31,17.),(40,20.)]
_ct=np.arange(12.,40,1/240); _cy=np.r_[0,np.cumsum(np.interp(_ct,[q[0] for q in _cv],[q[1] for q in _cv])[:-1])]/240; _c7=O.cary
_k=(SY+.25-_c7(12.4))/float(np.interp(21.6,_ct,_cy)-np.interp(12.4,_ct,_cy))                # the open window is beside him when the voice asks
def cary(t):
    if t<12.4: return _c7(t)
    y=_c7(12.4)+_k*(np.interp(t,_ct,_cy)-np.interp(12.4,_ct,_cy)); k=ease(t,12.4,.4); return float(_c7(min(t,13.9))*(1-k)+k*y) if k<1 else float(y)
_cxy=PchipInterpolator([-50,14,24,34,44,54,64,78,95,130,400],[0,0,-.10,-1.05,-2.60,-3.35,-3.45,-3.30,-2.6,-1.6,-1.6])
def carpos(t):
    """place and direction (degrees to the right) of his car"""
    y=cary(t)
    if t<12.4: return 0.,y,0.
    x=float(_cxy(y)); d=float(_cxy(y+1.4)-_cxy(y-1.4))/2.8; k=ease(t,12.4,.6); return x*k,y,math.degrees(math.atan(d))*k
def dooropen(t): return O.dooropen(t) if 0<t<12 else 0.
hazard=O.hazard
def wphase(t):
    """the wipers: 0 at rest, 1 upright"""
    for a in WIPES:
        if a<=t<=a+WDUR: p=(t-a)/WDUR*2; return .5*(1-math.cos(pi*(p if p<1 else 2-p)))
    return 0.
# ---- the truck ----
def truck(t):
    """where its back end is: x, y, and how bright its brake lights are"""
    if t<BRK: y=24-22*(BRK-t); b=0.
    elif t<STOPT: y=24+38*(1-(1-(t-BRK)/(STOPT-BRK))**2); b=1.
    else: y=62.; b=1.-.62*ease(t,TDOOR-.7,.2)
    return -2.45+1.85*float(ss((y-16)/38.)),y,b
# ---- the driver of the truck on his way back ----
def _walk():
    t=np.arange(L_(58),.01,1/240); v=np.interp(t,[LAMP-.6,LAMP+.4,L_(62),L_(70),L_(76),STAND-1.2,STAND,RUSH,RUSH+.55,LEAP,SLAM1],[0.,1.6,2.0,2.05,2.2,2.1,0.,0.,3.6,5.6,5.6]); y=np.r_[0,np.cumsum(v[:-1])]/240; Y0,Y1,Y2=63.4,6.9,3.05; i=np.searchsorted(t,STAND); j=np.searchsorted(t,LEAP); d1=y[i]; d2=y[j]-y[i]; s=np.where(t<STAND,Y0-(Y0-Y1)*y/d1,Y1-(Y1-Y2)*(y-d1)/d2); vv=np.abs(np.gradient(s,1/240)); st=np.interp(vv,[0,1.2,2.2,4.,6.5],[1.2,1.32,1.62,2.3,2.9]); p=np.cumsum(vv/st)/240; return t,s,vv,p
_WT,_WY,_WV,_WP=_walk(); my=lambda t:float(np.interp(t,_WT,_WY)); mv=lambda t:float(np.interp(t,_WT,_WV)); mp=lambda t:float(np.interp(t,_WT,_WP))
_mx=PchipInterpolator([0,2,3.4,9,20,40,58,64],[.10,.10,.12,-.10,-.95,-1.75,-2.35,-2.50]); mx=lambda y:float(_mx(np.clip(y,0,64)))
def _steps(P,T,lo,hi):
    o=[]
    for s,of in ((-1,0.),(1,.5)):
        k=np.floor(P+of); i=np.nonzero(np.diff(k)>0)[0]; o+=[(float(T[j]),s) for j in i if lo<T[j]<hi]
    return sorted(o)
MSTEP=_steps(_WP,_WT,LAMP-.5,LEAP+.02)
def _walk2():
    """after the test he runs after Daniel"""
    t=np.arange(20.,DUR+1,1/240); v=np.interp(t,[20,25.6,26.6,27.5,28.0],[3.1,3.0,2.4,.9,0.]); y=np.cumsum(v)/240; s=y-y[-1]; p=np.cumsum(v/np.interp(v,[0,1.2,3.],[.9,1.2,2.2]))/240; return t,s,v,p
_W2T,_W2Y,_W2V,_W2P=_walk2(); MEND=(-4.75,51.95); m2y=lambda t:MEND[1]+float(np.interp(t,_W2T,_W2Y)); m2v=lambda t:float(np.interp(t,_W2T,_W2V)); m2p=lambda t:float(np.interp(t,_W2T,_W2P)); MSTEP2=_steps(_W2P,_W2T,21.5,28.)
WH=_c([28,24,14,3,-5,-10,-8,6,20,29,29,28]); WK=_c([5,15,16,9,6,9,30,58,60,32,6,5]); WD=_c([0,-5,2,7,10,8,-12,-15,-4,1,1,0])
def gait(ph,v):
    """hip, knee, ankle of both legs [rad] for walking (v about 2 m/s) up to running, and how high the hips are"""
    r=float(ss((v-2.7)/1.2)); a=float(ss(v/.9)); o=[]
    for q in (ph,ph+.5): o.append([rad(((1-r)*float(w(q%1))+r*float(u(q%1)))*a) for w,u in ((WH,HIP),(WK,KNE),(WD,DOR))])
    low=max(.43*math.cos(h)+.41*math.cos(h-k)+.09*math.cos(h-k+d) for h,k,d in o); return o,low+.035*r*(1+math.cos(4*pi*ph))
# ---- Daniel's hands before the test: (moment they are there, name of the posture in the first half's list) ----
RKP=[(SW-3,'wt'),(SW-.2,'wt'),(SW+.45,'wl'),(f_(54.1),'wl'),(f_(54.9),'arm'),(f_(56.3),'arm'),(f_(56.8),'talk'),(f_(57.6),'talk'),(f_(58.3),'arm'),(B['d10b']-.1,'arm'),(B['d10b']+.35,'talk'),(B['d10b']+1.35,'talk'),(B['d10b']+2.2,'thigh'),(B['d11a']+.2,'thigh'),(B['d11a']+.8,'talk2'),(B['d11a']+1.9,'talk2'),(B['d11a']+2.6,'thigh'),(WIPES[1]-.65,'thigh'),(WIPES[1]-.18,'wi'),(WIPES[1]+.35,'wl'),(B['n12a']+.6,'wl'),(B['n12a']+1.3,'arm'),(B['d13']+.2,'arm'),(B['d13']+.6,'talk'),(B['d13']+1.2,'talk'),(B['d13']+1.8,'thigh'),(B['d15']-.6,'thigh'),(B['d15']+.0,'knee'),
    (STARE+.02,'knee'),(STARE+.42,'wt'),(B['n18']+.6,'wt'),(B['n18']+1.3,'wl'),(UPL+.1,'wl'),(UPL+.3,'wt'),(SLAM1-.02,'wt'),(SLAM1+.20,'guard'),(SLAM1+.75,'guard'),(SLAM1+1.35,'wt'),(BLOW1-.10,'wt'),(BLOW1+.12,'guard'),(BLOW1+.95,'guard'),(-1.5,'guard2'),(-.45,'test'),(.2,'test')]
LKP=[(SW-3,'w'),(SW+1.2,'w'),(SW+2.0,'low'),(f_(57.0),'low'),(f_(57.9),'door'),(f_(63.4),'door'),(f_(64.2),'thigh'),(f_(67.2),'thigh'),(f_(67.75),'door'),(f_(68.15),'door'),(f_(68.9),'low'),(B['d12a']+.1,'low'),(B['d12a']+.7,'wl'),(B['n12a']+1.35,'wl'),(B['n12a']+2.05,'lk0'),(B['n12a']+2.27,'lk1'),(B['n12a']+2.5,'lk0'),(B['n12a']+3.2,'door'),(B['n16']+.4,'door'),(B['n16']+1.1,'low'),(STARE-.02,'low'),(STARE+.30,'shield'),(STARE+1.9,'shield'),(STARE+2.7,'wl'),(GLANCE,'wl'),(UPL+.1,'wl'),(UPL+.3,'wt'),(SLAM1-.03,'wt'),(SLAM1+.16,'palm'),(SLAM1+.55,'palm2'),(SLAM1+1.2,'wt'),(BLOW1-.10,'wt'),(BLOW1+.08,'shield'),(BLOW1+.75,'palm'),(-1.9,'palm2'),(-.75,'test'),(.2,'test')]
CLICKT=B['n12a']+2.27; UNBK=L_(97.02); BELT=1.33                       # he presses the lock button; he opens his own belt; the belt behind him opens
for K_ in (RKP,LKP):
    for (a,x),(b,y) in zip(K_,K_[1:]): assert b>a,(x,y,round(a+X0,2),round(b+X0,2))
if __name__=='__main__':
    print('car speed factor',round(_k,2));
    for a in (59.4,62,66,70,72,76,80,84,85,92,92.7,93): print('man at',a,round(my(a-X0),1),round(mv(a-X0),2),end=' | ')
    print(); T=np.arange(F0,X0F+int(DUR*FPS))/FPS-X0; G=np.array([gaze(t) for t in T]); E=np.array([eye(t) for t in T]); w=np.abs(np.diff(G[:,:2],axis=0)).max(1)*FPS; v=np.linalg.norm(np.diff(E,axis=0),axis=1)*FPS
    for i in range(0,len(T),15): print(f'{T[i]+X0:6.2f} {T[i]:6.2f} eye {E[i].round(3)} yaw {G[i,0]:6.1f} p {G[i,1]:5.1f} r {G[i,2]:4.1f} f {G[i,3]:5.0f} turn {w[min(i,len(w)-1)]:4.0f} v {v[min(i,len(v)-1)]:.2f} {np.round(carpos(T[i]),2) if T[i]>12 else ""}')
    for i in np.argsort(-w)[:14]: print('fast',round(T[i],2),round(w[i]),end=' ')
    j=np.linalg.norm(np.diff(E,2,axis=0),axis=1)*900; print('\nhardest jolts of the eyes m/s2',[(round(T[i+1],2),round(j[i])) for i in np.argsort(-j)[:14]]); j=np.abs(np.diff(G[:,:2],2,axis=0)).max(1); print('kinks in the look',[(round(T[i+1],2),round(j[i],1)) for i in np.argsort(-j)[:14]])
