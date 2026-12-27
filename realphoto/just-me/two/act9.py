"""the plan of the new second half on one clock. F = seconds of the new film (the back end of the truck is beside the front of the car at 60.0); t = F - X0, so everything inside the car is t < 0."""
import sys,os,math,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); FILM=os.path.join(HERE,'../n6/film'); sys.path[:0]=[FILM,os.path.join(HERE,'../n6/car')]
import act7 as O; from act7 import *
import act as OA
FPS=30; X0F=4200; X0=X0F/FPS; F0=1716; L_=f_=lambda F:F-X0
# ---- moments (film seconds) ----
PASS=60.; SPAWN=61.72; WIPES_F=[62.75,81.3,103.4,116.68]; WDUR=1.62; WALK=74.4; DIE=94.2; GONE=101.45; LAND=116.6; HIT1=118.30; HIT2=121.00; HIT3=125.10; REST=125.72; CLICK=128.50; RISE=132.40; GRABF=134.35; PULL1=134.62; PULL2=135.40; CUT=136.10
WIPES=[L_(w) for w in WIPES_F]
# ---- the voices: name -> (take, from, to in the take, film second at which 'from' plays) ----
VO=dict(d1=('s1_2',0.,3.80,67.60),n1=('s1_2',3.90,5.10,71.45),d2=('s1_2',5.25,7.05,72.75),d3=('ra_1',.05,4.95,76.05),n2=('ra_1',4.98,8.90,81.90),d4=('ra_1',8.90,10.40,85.95),n3=('ra_1',11.18,15.60,88.95),d5=('s2_2',0.,1.47,95.45),n4=('s2_2',1.70,4.50,96.95),d6=('s2_2',4.62,6.10,99.90),d7=('s2_2',6.40,9.25,102.5),n5=('q4_2',3.45,4.80,106.0),d8=('q4_2',5.20,6.96,110.3),
 n6=('s3_1',0.,1.98,118.68),d9=('s3_1',2.25,3.88,121.28),n7=('s3_1',4.02,6.60,122.78),d10=('q6_3',.05,2.28,126.02),n8=('q6_3',2.50,7.84,128.92),n9=('s5_2',.05,3.30,135.05))
B={k:L_(v[3]) for k,v in VO.items()}; BEND={k:L_(v[3]+v[2]-v[1]) for k,v in VO.items()}
def seq(t,K,d0=.6):
    v=np.array(K[0][1],float)
    for a,x,*d in K[1:]:
        if t<=a: break
        k=ease(t,a,d[0] if d else d0); v=v*(1-k)+np.array(x,float)*k
    return v
# ---- where he looks (yaw to the right, pitch up, roll, focal length) and where his eyes are ----
GF=[(0,(2.,-6.,0,930)),(58.75,(-19,-3.5,-.6,900),.6),(60.02,(-7,-4.2,.4,930),.9),(61.0,(-1.8,-4.,0,1060),.8),(62.5,(-1.7,-3.0,0,1740),2.3),(71.55,(14,-14.,.4,960),.55),(72.7,(-1.6,-3.3,0,1560),.65),(75.4,(-1.6,-3.1,0,1760),1.6),(82.35,(15,-14,.4,940),.6),(84.6,(-1.3,-3.5,0,1360),.7),(87.45,(13,-12,.2,950),.55),(89.55,(-1.3,-3.4,0,1440),.65),(94.75,(-3,-18,0,960),.35),(95.55,(-1.2,-3.7,0,1240),.45),
 (99.6,(-1.0,-3.4,0,1020),.8),(100.85,(-.9,-1.5,.2,960),.5),(101.95,(-.5,-5.5,0,960),.7),(103.0,(-20,-6,-.6,900),.6),(104.1,(9,-5,.3,900),.7),(105.6,(12,-13,.3,930),.6),(107.0,(3,-5,0,930),.6),(107.9,(24,-6,.5,900),.6),(109.3,(58,-10,1.2,860),.7),(111.4,(30,4.2,1.,1000),.7),(113.1,(-46,-9,-1.4,860),.7),(114.4,(-62,-6,-2.4,850),.8),(115.7,(0,-4.2,0,930),.65),
 (LAND+.01,(1.5,3.5,1.4,870),.15),(LAND+.55,(.5,7.5,.2,930),.6),(HIT1+.015,(-6,2.5,-2.6,880),.11),(HIT1+.42,(1.5,5.5,.3,950),.45),(HIT2+.015,(6,.5,3.2,850),.11),(HIT2+.50,(.5,5.,.4,930),.5),(HIT3-.32,(-1.,5.5,-.6,900),.3),(HIT3+.05,(-17,-7.,-7.,840),.16),(HIT3+.40,(2.5,1.5,-2.5,880),.22),(REST+.0,(7,.5,5.5,860),.10),(REST+.40,(2.5,1.5,-1.5,880),.42),(127.6,(.5,.2,.5,900),.6),(CLICK+.06,(-.5,-.6,.2,910),.30),(130.3,(-1.,-.2,0,930),1.3),(131.95,(29.5,8.6,1.2,1150),.65),(132.60,(31.6,12.6,1.0,1900),.80),
 (GRABF+.02,(6,-30,3.,820),.17),(PULL1+.02,(-3,13,-5.5,790),.20),(PULL1+.42,(-8,-12,2.5,800),.33),(PULL2+.02,(4,16,6.,790),.20),(PULL2+.35,(-30,-6,-5,800),.35)]
EF=[(0,(-.36,.03,1.160)),(58.8,(-.375,.0,1.163),.7),(62.3,(-.345,.105,1.152),1.6),(71.5,(-.36,.03,1.160),.7),(72.8,(-.345,.095,1.153),.7),(75.4,(-.340,.130,1.150),1.3),(82.3,(-.365,.02,1.161),.8),(89.4,(-.35,.085,1.156),1.0),(94.7,(-.355,.05,1.158),.4),(99.3,(-.365,.0,1.165),1.0),(100.9,(-.375,-.055,1.170),.4),(102.4,(-.36,.05,1.158),.8),(107.6,(-.37,.0,1.162),.8),(109.4,(-.39,.0,1.162),.7),(111.4,(-.365,.02,1.160),.7),(113.2,(-.33,.0,1.162),.7),(114.5,(-.30,-.02,1.160),.8),(115.8,(-.355,.02,1.160),.7),
 (LAND+.01,(-.37,-.060,1.165),.15),(LAND+.7,(-.37,-.060,1.130),.7),(HIT1+.015,(-.385,-.110,1.128),.12),(HIT1+.6,(-.37,-.070,1.112),.6),(HIT2+.015,(-.36,-.125,1.118),.12),(HIT2+.6,(-.37,-.080,1.100),.6),(HIT3+.03,(-.405,-.130,1.085),.15),(HIT3+.4,(-.38,-.125,1.090),.3),(REST+.0,(-.325,-.145,1.085),.10),(REST+.5,(-.355,-.150,1.088),.5),(CLICK+.05,(-.360,-.145,1.092),.3),(131.9,(-.365,-.140,1.100),.8),(GRABF+.03,(-.375,-.120,1.110),.12),(PULL1+.02,(-.385,-.122,1.172),.18),(PULL1+.45,(-.40,-.090,1.130),.32),(PULL2+.02,(-.36,-.118,1.190),.18),(PULL2+.4,(-.42,-.085,1.150),.35)]
GP=[(L_(a),b,*c) for a,b,*c in GF]; EP=[(L_(a),b,*c) for a,b,*c in EF]
# blows that go through the car: when, turn, pitch, roll, x, y, z, how fast it swings, how long
EVF=[(LAND,.6,-3.8,1.3,0,.012,-.026,3.3,.30),(LAND+.34,-.4,1.3,-.8,0,.004,-.010,3.8,.22),(HIT1,-.8,2.0,1.2,.004,-.012,.006,6.2,.14),(HIT2,1.0,2.6,-1.6,-.004,-.014,.008,6.0,.17),(HIT3,-1.4,3.4,2.2,.006,-.016,.010,5.6,.20),(REST,1.2,1.2,-2.4,-.010,-.006,.004,7.0,.13),(126.9,.3,-1.,.6,0,.004,-.006,4.,.2),(127.9,-.3,-.9,-.6,0,.004,-.006,4.,.2),(GRABF+.13,.6,-1.6,1.,0,.004,-.004,6.,.10),(PULL1+.16,1.2,-2.4,2.2,0,.012,-.006,5.,.16),(PULL2+.16,-1.6,-2.6,-2.6,.004,.012,-.006,5.,.16)]
EVP=[(L_(e[0]),*e[1:]) for e in EVF]
def shakep(t):
    v=np.zeros(6)
    for a,ya,p,r,x,y,z,hz,td in EVP:
        q=t-a
        if 0<=q<td*6: v+=np.array([ya,p,r,x,y,z])*math.exp(-q/td)*math.sin(2*pi*hz*q)
    if -1.6+L_(PASS)<t<L_(PASS)+2.2:                                                      # the truck: the whole car trembles
        k=trk_near(t+X0); n=noise; v+=k*np.array([.10*n(t,9.,1),.22*n(t,11.,2),.16*n(t,8.,3),.0012*n(t,10.,4),.0010*n(t,12.,5),.0022*n(t,13.,6)])
    return v
def trk_near(F): return float(np.interp(F,[57.6,58.7,59.2,59.9,60.5,61.6,63.],[0,.35,1.,1.,.75,.3,0]))
def fearp(t): return float(np.interp(t+X0,[66,72,82,90,95,100.6,102,107,114,116.5,LAND,LAND+.1,HIT1,HIT1+.1,HIT3,HIT3+.1,CLICK,CLICK+.6,131,GRABF,GRABF+.1,140],[0,.10,.18,.35,.45,.75,.5,.5,.75,.55,.6,1.3,1.,1.4,1.1,1.6,1.5,.75,.85,1.0,1.7,1.7]))
SAY=('d1','d2','d3','d4','d5','d6','d7','d8','d9','d10')
def _talk(t):
    k=sum(ease(t,B[l]-.05,.15)*(1-ease(t,BEND[l],.15)) for l in SAY); return k*np.array([.5*math.sin(t*3.1),-.55*(.5+.5*math.sin(t*4.3+1.)),.2*math.sin(t*2.3+2)])
def _calmp(t):
    q=t+X0; a=OA.alive(q); f=fearp(t); w=OA.wob; still=ease(q,CLICK,.35)*(1-ease(q,131.6,.6)); br=math.sin(2*pi*(q*.27+.10*max(0,q-116.6)))*(1+.9*float(np.clip(f-.5,0,1)))*(1-.8*still); c=1-.75*still
    return np.array([(.62*a[0]+w(q,.30,0)+.25*f*noise(t,3.3,5))*c,(.62*a[1]+w(q,.26,2)+.22*f*noise(t,3.9,6))*c+.15*br,(.6*a[2]+w(q,.12,4))*c,.7*a[3]+w(q,.003,1.3),.7*a[4]+w(q,.0035,3.3),.0022*br+.0012*f*noise(t,3.6,3)])
def gazep(t):
    v=seq(t,GP); c=_calmp(t); s=shakep(t); k=float(np.clip(1050/v[3],.5,1)); n=np.zeros(4); n[:3]=(c[:3]+_talk(t))*k+s[:3]*float(np.clip(1100/v[3],.6,1)); return v+n
def eyep(t):
    v=seq(t,EP)+_calmp(t)[3:]+shakep(t)[3:]
    if t+X0<CUT+.5: d=v[1]+.112; v[1]=v[1] if d>0 else -.112-.012*math.tanh(-d/.012)              # the back of his head is against the seat: no further
    return v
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
def hazard(t): x=((t+.18)*1.42)%1.; return float(ss(x/.10)*(1-ss((x-.50)/.14)))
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
JUMP=[(q,y) for q,y in zip(dark(96.2,101.2)[::2],(12.5,9.5,7.0,4.9))]                      # in the dark halves of the blinking he is suddenly nearer
# ---- his hands ----
RKP=[(L_(50),'wl'),(L_(61.3),'wl'),(L_(62.5),'thigh'),(L_(67.6),'thigh'),(L_(68.3),'talk'),(L_(69.9),'talk'),(L_(70.8),'thigh'),(L_(76.0),'thigh'),(L_(76.7),'wl'),(L_(81.0),'wl'),(L_(81.25),'wi'),(L_(81.8),'wl'),(L_(82.6),'arm'),(L_(85.9),'arm'),(L_(86.4),'talk2'),(L_(87.3),'talk2'),(L_(88.2),'arm'),(L_(94.3),'arm'),(L_(94.75),'wi'),(L_(95.0),'wi'),(L_(95.4),'wt'),(L_(102.6),'wt'),(L_(103.3),'wl'),(L_(107.5),'wl'),(L_(108.2),'arm'),(L_(LAND-.02),'arm'),(L_(LAND+.20),'guard'),(L_(LAND+.7),'guard'),(L_(LAND+1.2),'wt'),(L_(HIT1-.05),'wt'),(L_(HIT1+.15),'guard'),(L_(HIT1+.8),'guard'),(L_(HIT1+1.5),'push'),(L_(HIT2-.02),'push'),(L_(HIT2+.14),'guard'),(L_(HIT2+.9),'guard'),(L_(HIT2+1.6),'push'),(L_(HIT3-.02),'push'),(L_(HIT3+.24),'cover'),(L_(HIT3+.62),'cover'),(L_(REST+.35),'push'),(L_(126.6),'push'),(L_(127.0),'push2'),(L_(127.5),'push'),(L_(CLICK-.05),'push'),(L_(CLICK+.35),'froz'),(L_(GRABF+.05),'froz'),(L_(PULL1+.06),'froz2'),(L_(PULL1+.36),'claw'),(L_(CUT+1),'claw')]
LKP=[(L_(50),'w'),(L_(60.5),'w'),(L_(61.4),'low'),(L_(72.3),'low'),(L_(73.2),'door'),(L_(80.8),'door'),(L_(81.7),'thigh'),(L_(89.8),'thigh'),(L_(90.8),'wl'),(L_(95.2),'wl'),(L_(95.6),'wt'),(L_(100.6),'wt'),(L_(100.95),'shield'),(L_(102.0),'shield'),(L_(102.8),'wl'),(L_(112.6),'wl'),(L_(113.3),'low'),(L_(LAND-.02),'low'),(L_(LAND+.17),'palm'),(L_(LAND+.8),'palm2'),(L_(LAND+1.4),'wt'),(L_(HIT1-.05),'wt'),(L_(HIT1+.13),'shield'),(L_(HIT1+.9),'palm'),(L_(HIT2-.05),'palm2'),(L_(HIT2+.12),'shield'),(L_(HIT2+.8),'shield'),(L_(HIT2+1.5),'palm'),(L_(HIT3+.0),'palm2'),(L_(HIT3+.22),'cover'),(L_(HIT3+.42),'cover'),(L_(REST+.05),'low'),(L_(REST+.45),'low'),(L_(REST+.90),'push'),(L_(127.2),'push'),(L_(127.6),'push2'),(L_(CLICK-.05),'push2'),(L_(CLICK+.35),'froz'),(L_(GRABF+.10),'froz'),(L_(PULL1+.10),'froz2'),(L_(PULL1+.42),'claw'),(L_(CUT+1),'claw')]
for K_ in (RKP,LKP):
    for (a,x),(b,y) in zip(K_,K_[1:]): assert b>a,(x,y,round(a+X0,2),round(b+X0,2))
if __name__=='__main__':
    print('jumps',JUMP,'dark',np.round(dark(94,102),2)); T=np.arange(58.5,CUT,1/FPS); G=np.array([gaze(L_(q)) for q in T]); E=np.array([eye(L_(q)) for q in T]); w=np.abs(np.diff(G[:,:2],axis=0)).max(1)*FPS
    for i in range(0,len(T),30): print(f'{T[i]:6.2f} eye {E[i].round(3)} yaw {G[i,0]:6.1f} p {G[i,1]:5.1f} r {G[i,2]:4.1f} f {G[i,3]:5.0f} turn {w[min(i,len(w)-1)]:4.0f}')
    j=np.linalg.norm(np.diff(E,2,axis=0),axis=1)*900; print('hardest jolts',[(round(T[i+1],2),round(j[i])) for i in np.argsort(-j)[:12]]); print('fastest turns',[(round(T[i],2),round(w[i])) for i in np.argsort(-w)[:12]])
