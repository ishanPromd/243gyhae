"""the plan of the new second half on one clock. F = seconds of the new film (the back end of the truck is beside the front of the car at 60.0); t = F - X0, so everything inside the car is t < 0."""
import sys,os,math,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); FILM=os.path.join(HERE,'../n6/film_b'); sys.path[:0]=[FILM,os.path.join(HERE,'../n6/car')]
import act7 as O; from act7 import *
import act as OA
FPS=30; X0F=4200; X0=X0F/FPS; F0=1145; OT=7.5; OPN=39.45; L_=f_=lambda F:F-X0
# ---- moments (film seconds) ----
SH=106/30; HOLD=67.0; PASS=60.-SH; SPAWN=61.72-SH; WIPES_F=[62.75-SH,81.3,103.4,114.95]; WDUR=1.62; WALK=71.9; DIE=94.2; GONE=101.665; NEAR=117.36; LAND=117.98; HIT1=120.16; HIT2=122.98; HIT3=127.21; THROW=HIT3+1.34; DROP=THROW+.70; GLV1=129.80; GLV2=130.36; WHL=132.62; CLICK=133.10; RISE=134.95; GRABF=138.05; SN2=GRR=GRABF; PULL1=138.50; PULL2=139.15; CUT=139.90
HV=[(138.22,1.1),(138.80,1.25),(139.45,1.35)]                # the one in front pulls: when, how hard. Between them the one behind pulls back
WIPES=[L_(w) for w in WIPES_F]
# ---- the voices: name -> (take, from, to in the take, film second at which 'from' plays) ----
VO=dict(d11=('s5_2',3.75,6.75,154.95),n10=('s5_2',6.82,9.70,157.85),b1=('q1_1',3.10,6.52,39.97),b2=('q1_1',6.52,10.36,43.39),b3=('q1_1',10.62,14.62,47.49),d1=('s1_2',0.,3.80,67.60-SH),d1b=('sn_4',4.06,6.84,68.36),n1=('s1_2',3.90,5.10,71.45),d2=('s1_2',5.25,7.05,72.75),d3=('ra_1',.05,4.95,76.05),n2=('ra_1',4.98,8.90,81.90),d4=('ra_1',8.90,10.40,85.95),n3=('ra_1',11.18,15.60,88.95),d5=('s2_2',0.,1.47,95.45),n4=('s2_2',1.70,4.50,96.95),d6=('s2_2',4.62,6.10,99.90),d7=('s2_2',6.40,9.25,102.5),n5=('q4_2',3.45,4.80,106.0),d8=('q4_2',5.20,6.96,110.3),
 n6=('s3_1',0.,1.98,120.60),d9=('s3_1',2.25,3.88,123.28),n7=('s3_1',4.02,6.60,124.72),d10=('q6_3',.05,2.28,129.86),n8=('q6_3',2.50,3.40,133.44),n8b=('q6_3',3.74,5.80,134.34),n8c=('q6_3',6.28,7.84,136.46),n9=('s5_2',.05,3.30,138.45))
B={k:L_(v[3]) for k,v in VO.items()}; BEND={k:L_(v[3]+v[2]-v[1]) for k,v in VO.items()}
def seq(t,K,d0=.6):
    v=np.array(K[0][1],float)
    for a,x,*d in K[1:]:
        if t<=a: break
        k=ease(t,a,d[0] if d else d0); v=v*(1-k)+np.array(x,float)*k
    return v
# ---- where he looks (yaw to the right, pitch up, roll, focal length) and where his eyes are ----
GF=[(0,(2.9,-9.0,0,900)),(39.98,(16,-14.5,.3,940),.60),(42.0,(5,-14.5,.2,1230),.65),(44.80,(37,-19,.9,900),.70),(46.02,(3.5,-14.5,0,1010),.60),(47.45,(14.5,-13.5,.3,940),.60),(49.35,(1.5,-5.0,0,940),.80),(55.45-SH,(27.0,7.8,1.0,1020),.50),(56.05-SH,(35.5,12.2,.9,1500),.80),(57.55-SH,(-3,-4.6,-.2,900),.55),(58.36-SH,(-37,-3.2,-1.2,850),.50),(59.12-SH,(-25,-2.6,-.6,870),.55),(59.86-SH,(-9.5,-3.6,.3,920),.70),(61.0-SH,(-1.8,-4.,0,1060),.8),(62.5-SH,(-1.7,-3.0,0,1740),2.3),(68.05,(-1.7,-3.05,0,1800),1.5),(71.55,(14,-14.,.4,960),.55),(72.7,(-1.6,-3.3,0,1560),.65),(75.4,(-1.6,-3.1,0,1760),1.6),(82.35,(15,-14,.4,940),.6),(84.6,(-1.3,-3.5,0,1360),.7),(87.45,(13,-12,.2,950),.55),(89.55,(-1.3,-3.4,0,1440),.65),(94.75,(-3,-18,0,960),.35),(95.55,(-1.2,-3.7,0,1240),.45),
 (99.6,(-1.0,-3.4,0,1020),.8),(100.85,(-.9,-1.5,.2,960),.5),(101.95,(-.5,-5.5,0,960),.7),(103.0,(-20,-6,-.6,900),.6),(104.1,(9,-5,.3,900),.7),(105.6,(12,-13,.3,930),.6),(107.0,(3,-5,0,930),.6),(107.9,(24,-6,.5,900),.6),(109.3,(58,-10,1.2,860),.7),(111.4,(30,4.2,1.,1000),.7),(113.1,(-46,-9,-1.4,860),.7),(114.4,(-62,-6,-2.4,850),.8),(115.45,(-.3,-3.8,0,940),.65),(116.62,(-.8,-2.0,.1,1010),.40),(117.30,(-.7,-.6,.2,1030),.35),
 (LAND+.03,(.8,2.5,1.2,890),.20),(LAND+.62,(.5,6.8,.2,930),.45),(HIT1+.015,(-5,3.,-2.3,885),.11),(HIT1+.42,(1.2,5.8,.3,950),.45),(HIT2+.015,(6,.5,3.2,850),.11),(HIT2+.50,(.5,5.,.4,930),.5),(HIT3-.32,(-1.,5.5,-.6,900),.3),(HIT3+.05,(-9,-1.5,-5.,860),.14),(HIT3+.22,(-7.,7.5,-1.5,890),.20),(HIT3+.80,(1.,6.6,.4,930),.5),(THROW+.06,(-11,5.,-1.2,900),.36),(DROP+.12,(-6.,3.,-.6,930),.4),(GLV1+.03,(6.,-3.5,1.4,900),.24),(GLV2+.03,(-6.5,-3.5,-1.2,890),.26),(130.95,(.6,4.,.2,930),.5),(131.75,(1.,3.6,.3,980),.8),(132.0,(-2.6,.6,.6,930),.7),(WHL+.10,(-1.2,2.0,.1,960),.7),(CLICK+.07,(6.5,.5,2.2,900),.28),(CLICK+.62,(1.,3.6,.2,930),.42),(RISE+.34,(28.5,8.4,1.4,1080),.50),(RISE+.92,(31.2,12.3,1.0,1700),.60),(136.52,(1.2,3.2,-.6,900),.30),
 (GRABF+.03,(5,-16,3.,830),.17),(PULL1+.02,(-3,11,-5.5,790),.20),(HV[1][0]+.02,(2.,-8,2.5,800),.20),(PULL2+.02,(4,14,6.,790),.20),(HV[2][0]+.02,(-4,-7,-5,800),.20)]
EF=[(0,(-.37,.0,1.165)),(40.0,(-.36,.03,1.160),.8),(41.95,(-.352,.095,1.152),.8),(44.75,(-.345,.02,1.160),.7),(45.85,(-.365,.140,1.148),.6),(47.5,(-.36,.03,1.160),.9),(55.5-SH,(-.352,.045,1.166),.6),(57.55-SH,(-.36,.03,1.160),.6),(58.42-SH,(-.345,.005,1.163),.5),(59.9-SH,(-.365,.02,1.160),.8),(62.3-SH,(-.345,.105,1.152),1.6),(71.5,(-.36,.03,1.160),.7),(72.8,(-.345,.095,1.153),.7),(75.4,(-.340,.130,1.150),1.3),(82.3,(-.365,.02,1.161),.8),(89.4,(-.35,.085,1.156),1.0),(94.7,(-.355,.05,1.158),.4),(99.3,(-.365,.0,1.165),1.0),(100.9,(-.375,-.055,1.170),.4),(102.4,(-.36,.05,1.158),.8),(107.6,(-.37,.0,1.162),.8),(109.4,(-.39,.0,1.162),.7),(111.4,(-.365,.02,1.160),.7),(113.2,(-.33,.0,1.162),.7),(114.5,(-.30,-.02,1.160),.8),(115.45,(-.355,.02,1.160),.65),(116.62,(-.36,.035,1.160),.4),
 (LAND+.03,(-.37,-.045,1.165),.20),(LAND+.65,(-.37,-.060,1.135),.5),(HIT1+.015,(-.385,-.105,1.130),.12),(HIT1+.6,(-.37,-.070,1.112),.6),(HIT2+.015,(-.36,-.125,1.118),.12),(HIT2+.6,(-.37,-.080,1.100),.6),(HIT3+.03,(-.400,-.130,1.090),.15),(HIT3+.38,(-.385,-.112,1.098),.25),(HIT3+1.0,(-.375,-.105,1.110),.6),(GLV1,(-.385,-.128,1.108),.28),(131.2,(-.380,-.140,1.104),1.0),(WHL,(-.385,-.150,1.100),.6),(CLICK+.05,(-.372,-.138,1.102),.3),(RISE+.32,(-.362,-.125,1.106),.6),(136.52,(-.385,-.150,1.104),.3),(GRABF+.03,(-.375,-.118,1.106),.12),(PULL1+.02,(-.385,-.128,1.162),.18),(HV[1][0]+.02,(-.375,-.090,1.120),.22),(PULL2+.02,(-.365,-.122,1.180),.18),(HV[2][0]+.02,(-.390,-.085,1.135),.22)]
GP=[(L_(a),b,*c) for a,b,*c in GF]; EP=[(L_(a),b,*c) for a,b,*c in EF]
# blows that go through the car: when, turn, pitch, roll, x, y, z, how fast it swings, how long
EVF=[(LAND,.5,-1.5,1.0,0,.006,-.010,5.2,.16),(HIT1,-.7,1.7,1.0,.004,-.010,.005,7.0,.12),(HIT2,1.0,2.4,-1.5,-.004,-.013,.007,6.4,.15),(HIT3,-1.4,3.2,2.1,.006,-.015,.009,5.8,.18),(GLV1,.3,-.5,.5,0,.002,-.002,6.,.10),(GLV2,-.3,-.5,-.5,0,.002,-.002,6.,.10),(GRABF+.02,-.8,-1.8,-1.2,0,.009,-.005,6.,.13),(GRABF+.13,.6,-1.6,1.,0,.004,-.004,6.,.10),(PULL1+.16,1.2,-2.4,2.2,0,.012,-.006,5.,.16),(PULL2+.16,-1.6,-2.6,-2.6,.004,.012,-.006,5.,.16)]
EVP=[(L_(e[0]),*e[1:]) for e in EVF]
# ---- the car on its springs: weight on the front lets the nose go down and swing; pitch (nose up +), roll (right side down +), height ----
HND_,BMP_,SHV_=116.88,117.03,117.47                                                              # hands on the metal, boot on the bumper, the push
WGT=[(HND_,(-.16,.02,-.003),.10),(BMP_,(-.62,-.10,-.011),.12),(SHV_,(-.95,-.22,-.017),.12),(LAND,(-1.15,.10,-.020),.05),(GLV1-.1,(-.80,.06,-.022),.9),(CUT+.4,(-.75,.12,-.022),.1)]                                   # a heavy man on the bonnet: how deep it stays [deg, deg, m]
KICK=[(HND_,(-.35,.22,-.005)),(BMP_,(-.85,-.55,-.014)),(SHV_,(-.55,-.40,-.010)),(LAND,(-2.20,.95,-.036)),(LAND+.34,(-.30,-.55,-.004)),(LAND+.62,(-.22,.42,-.003)),(HIT1-.45,(-.25,.1,-.003)),(HIT1,(-.55,.35,-.006)),(HIT2,(-.75,-.45,-.008)),(HIT3,(-1.0,.6,-.010)),(HIT3+.42,(.5,.3,.004)),(THROW,(.25,.75,-.003)),(GLV1,(-.45,-.40,-.007)),(GLV2,(-.40,.45,-.006)),(GRABF,(-.8,.4,-.010)),*[(a+.05,(.30*k,(.55 if i%2 else -.55)*k,-.004*k)) for i,(a,k) in enumerate(HV)],(PULL1+.05,(-.5,.5,-.006)),(PULL2+.05,(-.5,-.6,-.006))]
def _ride():
    dt=1/480; T=np.arange(HND_-.1,CUT+.5,dt); w=2*pi*np.array([1.45,1.65,1.35]); z=np.array([.20,.17,.22]); x=np.zeros(3); v=np.zeros(3); O=np.zeros((len(T),3)); K=sorted(KICK); j=0
    for i,F in enumerate(T):
        s=np.zeros(3)
        for (a,p,d) in WGT: k=ease(F,a,d); s=s*(1-k)+np.array(p)*k
        while j<len(K) and F>=K[j][0]: v+=np.array(K[j][1])*w; j+=1                      # a blow: a sudden speed, big enough to swing this far
        v+=(-(w*w)*(x-s)-2*z*w*v)*dt; x=x+v*dt; O[i]=x
    return T,O
_RT,_RO=_ride(); _RL=_RO-np.array([np.convolve(np.pad(_RO[:,i],(96,95),'edge'),np.ones(192)/192,'valid')[:len(_RO)] for i in range(3)]).T
TRL=19.                                                                                  # the truck is this long
TRP=58.88-SH                                                                                # its nose is beside him
def trk(t):
    """the shaking of the finished "Just Me", kept as it was: hum, push of the air, rattle -> (strength of the rattle, the one soft push). Only as long as this longer, slower truck needs to pass"""
    q=t-L_(TRP)
    if not -4<q<4.6: return 0.,0.
    g=.35*math.exp(-((q+.9)/1.1)**2)+1.*math.exp(-((q-.56)/.66)**2)+.22*math.exp(-max(0,q-1.1)/.8)*float(ss((q-.8)/.4)); return g*1.45,(math.exp(-max(0,q)/.55)*math.sin(2*pi*1.55*(q+.05)) if q>-.05 else 0.)
def sway(t): return np.array([0.,.7*trk(t)[1],0.,0.,0.])
def ride(t): F=t+X0; r=np.zeros(5); r[:3]=[np.interp(F,_RT,_RO[:,i],left=0.) for i in range(3)]; return r      # how the car stands
def world(t):
    """a point of the road -> where it is as seen from inside the moving car (4x4)"""
    p,r,h,x,y=ride(t); a,b,c=math.radians(p),math.radians(r),-math.radians(y); T_=lambda *q:np.block([[np.eye(3),np.array(q,float)[:,None]],[np.zeros((1,3)),np.ones((1,1))]]); m=np.eye(4)
    Rx=np.array([[1,0,0,0],[0,math.cos(a),-math.sin(a),0],[0,math.sin(a),math.cos(a),0],[0,0,0,1.]]); Ry=np.array([[math.cos(b),0,math.sin(b),0],[0,1,0,0],[-math.sin(b),0,math.cos(b),0],[0,0,0,1.]]); Rz=np.array([[math.cos(c),-math.sin(c),0,0],[math.sin(c),math.cos(c),0,0],[0,0,1,0],[0,0,0,1.]])
    return np.linalg.inv(T_(x,0,.45+h)@Rz@Rx@Ry@T_(0,0,-.45))
def lag(t): F=t+X0-.03; return np.array([np.interp(F,_RT,_RL[:,i],left=0.,right=0.) for i in range(3)])      # what his head does not follow at once
def heave(t):
    """how far the one in front has him pulled forward just now (0..1.3)"""
    F=t+X0; return max(k*float(ease(F,a,.13)*(1-ease(F,a+.24,.46))) for a,k in HV)
def shakep(t):
    v=np.zeros(6)
    for a,ya,p,r,x,y,z,hz,td in EVP:
        q=t-a
        if 0<=q<td*6: v+=np.array([ya,p,r,x,y,z])*math.exp(-q/td)*math.sin(2*pi*hz*q)
    g,sw=trk(t); t0_=t
    if g:                                                      # the truck: the whole car trembles
        t=t+SH
        v+=np.array([g*(.16*math.sin(t*83)+.10*math.sin(t*131+1))+.9*sw,g*(.24*math.sin(t*97+.4)+.13*math.sin(t*151)),.7*sw,.020*sw,0,0])
    t=t0_; r=lag(t); h=heave(t); i=sum(t+X0>a for a,_ in HV)%2*2-1; v+=np.array([1.4*h*i,-.75*r[0]-4.2*h,.7*r[1]+2.6*h*i,.012*h*i,.096*h,-.85*r[2]-.018*h]); return v
def trk_near(F): return float(np.interp(F,[q-SH for q in (55.6,57.4,58.5,58.9,59.3,59.9,60.5,61.6,63.)],[0,.12,.45,1.,1.,1.,.7,.25,0]))
def fearp(t): k=float(ease(t+X0,HOLD,4.3)); return _fear(t+SH)*(1-k)+_fear(t)*k
def _fear(t): return float(np.interp(t+X0,[66,72,82,90,95,100.6,102,107,114,116.5,117.2,LAND,LAND+.1,HIT1,HIT1+.1,HIT3,HIT3+.1,CLICK,CLICK+.6,GRABF,GRABF+.1,140],[0,.10,.18,.35,.45,.75,.5,.5,.75,.55,.8,.8,1.35,1.,1.4,1.1,1.6,1.6,1.45,1.5,1.75,1.75]))
SAY=('b2','d1','d1b','d2','d3','d4','d5','d6','d7','d8','d9','d10')
def _talk(t):
    k=sum(ease(t,B[l]-.05,.15)*(1-ease(t,BEND[l],.15)) for l in SAY); t=t+SH if t+X0<68.1 else t; return k*np.array([.5*math.sin(t*3.1),-.55*(.5+.5*math.sin(t*4.3+1.)),.2*math.sin(t*2.3+2)])
def _calmp(t):
    k=float(ease(t+X0,HOLD,4.3)); return _calm(t+SH) if k<=0 else _calm(t) if k>=1 else _calm(t+SH)*(1-k)+_calm(t)*k
def _calm(t):
    q=t+X0; a=OA.alive(q); f=fearp(t); w=OA.wob; still=0.; br=math.sin(2*pi*(q*.27+.10*max(0,q-116.6)))*(1+.9*float(np.clip(f-.5,0,1)))*(1-.8*still); c=1-.75*still
    return np.array([(.62*a[0]+w(q,.30,0)+.25*f*noise(t,3.3,5))*c,(.62*a[1]+w(q,.26,2)+.22*f*noise(t,3.9,6))*c+.15*br,(.6*a[2]+w(q,.12,4))*c,.7*a[3]+w(q,.003,1.3),.7*a[4]+w(q,.0035,3.3),.0022*br+.0012*f*noise(t,3.6,3)])
_od={}
def old(t):
    k=round(t*240)
    if k not in _od: h=OA.head(t+X0+OT); _od[k]=(np.array([h[0],h[1],h[2],h[3]],float),np.array(h[4],float))
    return _od[k]
def gazep(t):
    F=t+X0
    if F>=OPN+.75: return _gaze(t)
    if F<=OPN: return old(t)[0]
    k=float(ease(F,OPN,.75)); return old(t)[0]*(1-k)+_gaze(t)*k                             # out of the first engine's movement into this one, without a stop
def eyep(t):
    F=t+X0
    if F>=OPN+.75: return _eye(t)
    if F<=OPN: return old(t)[1]
    k=float(ease(F,OPN,.75)); return old(t)[1]*(1-k)+_eye(t)*k
def _gaze(t):
    v=seq(t,GP); c=_calmp(t); s=shakep(t); k=float(np.clip(1050/v[3],.5,1)); n=np.zeros(4); n[:3]=(c[:3]+_talk(t))*k+s[:3]*float(np.clip(1100/v[3],.6,1)); return v+n
def _eye(t):
    s=shakep(t)[3:]; h=.096*heave(t); v=seq(t,EP)+_calmp(t)[3:]+s-[0,h,0]
    if t+X0<CUT+.5: d=v[1]+.112; v[1]=v[1] if d>0 else -.112-.012*math.tanh(-d/.012)              # the back of his head is against the seat: no further
    v[1]+=h; return v
gaze=gazep; eye=eyep
_T0=O.torso(0.)
def torso(t):
    e=eye(t); s=np.array([-.385,-.085,.930])+(e-np.array([-.37,-.06,1.165]))*[.8,.75,.7]; return dict(sh=s,L=.33,h=.16*np.clip(gaze(t)[0],-60,60),hb=0.,roll=0.,pel=_T0['pel'])
heading=lambda t:0.; lean=lambda t:.33; runk=lambda t:0.; phase=lambda t:.3; pantp=lambda t:0.; STR=[]; SHUF=[]
# ---- the car ----
DIEL=[(94.2,.35),(94.42,1.),(94.55,.12),(94.66,.75),(94.80,.0)]                           # the headlights flicker and die (film second, how bright from then on)
def headl(t):
    F=t+X0; v=1.
    for a,b in DIEL:
        if F>=a: k=1-math.exp(-(F-a)/.035); v=v*(1-k)+b*k
    return v if v>.004 else 0.
def cary(t): return 0.
def carpos(t): return 0.,0.,0.
def dooropen(t): return 0.
HP=1/1.42
SKIP=-10**6
def hazard(t):
    x=(t+.18)*1.42+(SH*1.42-5)*(1-float(ease(t+X0,HOLD,4.3))); k=math.floor(x+1e-9); x-=k
    if k==SKIP: return 0.
    return float(ss(x/.10)*(1-ss((x-.50)/.14)))
def dark(F0_,F1_):
    """middles of the dark halves of the blinking between two film seconds"""
    o=[]; k=math.floor((F0_-X0+.18)*1.42)
    while True:
        F=(k+.82)/1.42-.18+X0; k+=1
        if F>F1_: return o
        if F>=F0_: o.append(F)
def wphase(t):
    for a in WIPES:
        if a<=t<=a+WDUR: p=(t-a)/WDUR*2; return .5*(1-math.cos(pi*(p if p<1 else 2-p)))
    return 0.
def truck(t):
    """where its back end is: x, y, and how bright its brake lights are"""
    F=t+X0; y=17.*(F-PASS); return -2.45+1.75*float(ss((y-20)/60.)),y,0.
BRK=L_(200.); STOPT=L_(201.); TDOOR=L_(300.); LAMP=L_(400.); STAND=RUSH=L_(500.); BLOW1=L_(HIT1); SLAM1=L_(LAND); GLANCE=UPL=L_(600.); OFFL=L_(DIE)
HALT=ROLLBY=SURV=FIVE=AWAY=COMES=SAW=MYC=999.; BLACK=L_(CUT); SW=-999.; UNBK=999.; BELT=L_(CLICK)
# ---- the one on the road ----
SPY=29.0; XM=-.70

# ---- his hands ----
RKP=[(L_(37),'thigh'),(L_(44.60),'thigh'),(L_(45.10),'talk2'),(L_(45.90),'talk2'),(L_(46.75),'arm'),(L_(49.5),'arm'),(L_(50.4),'thigh'),(L_(57.55-SH),'thigh'),(L_(58.10-SH),'wl'),(L_(61.3-SH),'wl'),(L_(62.5-SH),'thigh'),(L_(67.6-SH),'thigh'),(L_(68.3-SH),'talk'),(L_(69.9-SH),'talk'),(L_(70.8-SH),'thigh'),(L_(76.0),'thigh'),(L_(76.7),'wl'),(L_(81.0),'wl'),(L_(81.25),'wi'),(L_(81.8),'wl'),(L_(82.6),'arm'),(L_(85.9),'arm'),(L_(86.4),'talk2'),(L_(87.3),'talk2'),(L_(88.2),'arm'),(L_(94.3),'arm'),(L_(94.75),'wi'),(L_(95.0),'wi'),(L_(95.4),'wt'),(L_(102.6),'wt'),(L_(103.3),'wl'),(L_(107.5),'wl'),(L_(108.2),'arm'),(L_(116.55),'arm'),(L_(117.05),'wt'),(L_(HIT1-.05),'wt'),(L_(HIT1+.15),'guard'),(L_(HIT1+.8),'guard'),(L_(HIT1+1.5),'push'),(L_(HIT2-.02),'push'),(L_(HIT2+.14),'guard'),(L_(HIT2+.9),'guard'),(L_(HIT2+1.6),'push'),(L_(HIT3-.02),'push'),(L_(HIT3+.17),'cover'),(L_(HIT3+.24),'cover'),(L_(HIT3+.50),'push'),(L_(GLV1-.05),'push'),(L_(GLV1+.65),'froz'),(L_(CLICK+.9),'froz'),(L_(RISE),'froz2'),(L_(136.5),'froz2'),(L_(137.2),'froz'),(L_(GRABF-.27),'froz'),(L_(GRABF-.07),'duck'),(L_(GRABF+.16),'duck'),(L_(GRABF+.32),'ogr'),(L_(GRABF+.49),'gr'),(L_(PULL1+.14),'gr'),(L_(PULL1+.46),'claw'),(L_(CUT+2),'claw')]
LKP=[(L_(37),'lk1'),(L_(38.107),'lk1'),(L_(38.357),'lk0'),(L_(39.057),'door'),(L_(45.70),'door'),(L_(46.32),'clu0'),(L_(46.47),'clu1'),(L_(46.62),'clu0'),(L_(46.80),'clu1'),(L_(46.96),'clu0'),(L_(47.85),'w'),(L_(60.5-SH),'w'),(L_(61.4-SH),'low'),(L_(72.3),'low'),(L_(73.2),'door'),(L_(80.8),'door'),(L_(81.7),'thigh'),(L_(89.8),'thigh'),(L_(90.8),'wl'),(L_(95.2),'wl'),(L_(95.6),'wt'),(L_(100.6),'wt'),(L_(100.95),'shield'),(L_(102.0),'shield'),(L_(102.8),'wl'),(L_(112.6),'wl'),(L_(113.3),'low'),(L_(116.60),'low'),(L_(117.15),'wt'),(L_(HIT1-.05),'wt'),(L_(HIT1+.13),'shield'),(L_(HIT1+.9),'palm'),(L_(HIT2-.05),'palm2'),(L_(HIT2+.12),'shield'),(L_(HIT2+.8),'shield'),(L_(HIT2+1.5),'palm'),(L_(HIT3+.0),'palm2'),(L_(HIT3+.17),'cover'),(L_(HIT3+.24),'cover'),(L_(HIT3+.52),'push'),(L_(GLV1+.05),'push'),(L_(GLV1+.80),'froz'),(L_(CLICK+1.),'froz'),(L_(RISE+.1),'froz2'),(L_(136.4),'froz2'),(L_(137.1),'froz'),(L_(GRABF-.27),'froz'),(L_(GRABF-.07),'duck'),(L_(GRABF+.16),'duck'),(L_(GRABF+.34),'ogl'),(L_(GRABF+.52),'gl'),(L_(CUT+2),'gl')]
for K_ in (RKP,LKP):
    for (a,x),(b,y) in zip(K_,K_[1:]): assert b>a,(x,y,round(a+X0,2),round(b+X0,2))
import sys as _sy,end9 as E9
E9.install(_sy.modules[__name__])                                                          # the last part: out of the car and down the road
if __name__=='__main__':
    T=np.arange(58.5,CUT,1/FPS); G=np.array([gaze(L_(q)) for q in T]); E=np.array([eye(L_(q)) for q in T]); w=np.abs(np.diff(G[:,:2],axis=0)).max(1)*FPS
    for i in range(0,len(T),30): print(f'{T[i]:6.2f} eye {E[i].round(3)} yaw {G[i,0]:6.1f} p {G[i,1]:5.1f} r {G[i,2]:4.1f} f {G[i,3]:5.0f} turn {w[min(i,len(w)-1)]:4.0f}')
    j=np.linalg.norm(np.diff(E,2,axis=0),axis=1)*900; print('hardest jolts',[(round(T[i+1],2),round(j[i])) for i in np.argsort(-j)[:12]]); print('fastest turns',[(round(T[i],2),round(w[i])) for i in np.argsort(-w)[:12]])
