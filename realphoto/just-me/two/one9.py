"""the two who are not friends, as numbers: how every bone, hand and the steel pipe stands at every moment. F = film seconds (see act9). No Blender."""
from dress import *; import act9 as A,man as MN; from act9 import ease,noise,rad
from scipy.interpolate import PchipInterpolator as PC
LP=1.15; RP_=.021; TIP=LP-.10; TM=.80; BK=LP-TM                                                            # the pipe: length, radius, from the fist to its far end
def glassz(y): return 1.010+(1.165-y)*(1.380-1.010)/(1.165-.335)
NG=nz(np.array([0,.4458,1.])); sdg=lambda p:float((np.asarray(p)-np.array([0,1.165,1.010]))@NG); CLR=.026                    # height over the glass (outside +); the thick sleeve of the pipe touches at CLR
jj=lambda F,a,f,q:a*np.array([noise(F,f,q),noise(F,f*1.1,q+3),noise(F,f*.9,q+6)])
Zt=lambda a:rot((0,0,1),a)
def handframe(d,f,thumb,g):
    """a fist round a rod: d along the rod, f where the forearm points, thumb +1: the thumb lies towards d; g: -1 his right hand, +1 his left -> fingers, palm"""
    d=nz(d); y=f-d*(f@d); y=nz(y) if np.linalg.norm(y)>.05 else nz(np.cross(d,[1,.1,.2])); z=np.cross(d,y)*thumb*(1 if g<0 else -1); return y,nz(z)
def hold(D,P,s,c,d,thumb,pole,it=3):
    """the fist of side s closes round the rod at point c (rod direction d)"""
    g=g_(s); e,w=IX['lowerarm_'+s],IX['hand_'+s]; c=np.array(c,float)
    for _ in range(it): f=nz(c-P[e]); y,z=handframe(d,f,thumb,g); ik(D,P,s,c-y*MN.RODY-z*MN.RODZ,pole)
    return P[w].copy(),y,z
FP=MN.HV_; fmix=lambda a,b,k:FP(a)*(1-k)+FP(b)*k
def spine_(D,ax,an,share=(0,.25,.35,.4,.15,.15)):
    """bends the back: an radians in all, spread over hips, three spine bones, neck, head; everything above goes with it"""
    c=0.
    for b,k in zip(('pelvis','spine_01','spine_02','spine_03','neck_01','Head'),share): c+=k*an; D[IX[b]]=rot(ax,c)@D[IX[b]]
    top=rot(ax,an*sum(share[:4]))
    for s in SD:
        for b in ('clavicle_','upperarm_','lowerarm_','hand_'): D[IX[b+s]]=top@D[IX[b+s]]
    if share[0]:
        for s in SD: pass
    return D
def turnhead(D,yaw=0.,pitch=0.,roll=0.):
    R=rot((0,0,1),yaw)@rot((1,0,0),pitch)@rot((0,1,0),roll); D[IX['Head']]=R@D[IX['Head']]; D[IX['neck_01']]=mix(D[None,IX['neck_01']],(R@D[IX['neck_01']])[None],.5)[0]; return D
# ================= on the road =================
_w=np.load(os.path.join(HERE,'walk.npz')); WD_,WX_,WW_=_w['D'].astype(float),_w['X'].astype(float),_w['w']; WX_[:,0]-=np.linspace(WX_[0,0],WX_[-1,0],len(WX_)); NW=len(WD_)
RATE=1.36
_gap=np.linalg.norm(fk(WD_,WX_)[:,IX['foot_l']]-fk(WD_,WX_)[:,IX['foot_r']],axis=1); _i0=int(np.argmin(_gap[30:300]))+30     # he starts from where his feet stand together
def clock(F): u=np.maximum(np.asarray(F,float)-A.WALK,0); return np.minimum(_i0+60*RATE*np.where(u<.8,u*u/1.6,u-.4),NW-2)
def wi(F): i=clock(F); a=int(i); k=float(i-a); return a,k
def roady(F):
    """how far away he is"""
    a,k=wi(F); y=A.SPY+(WX_[a,1]*(1-k)+WX_[a+1,1]*k)-WX_[_i0,1]
    return y
STILL=A.GONE-.35                                                                       # he never changes place: one long slow walk
def body_road(F):
    Fw=min(F,STILL+.02); a,k=wi(Fw); D=mix(WD_[a],WD_[a+1],k); y=roady(Fw); x=A.XM+.50*float(ss_(np.array(A.SPY-y),0,30.))+WX_[a,0]*(1-k)+WX_[a+1,0]*k; z=WX_[a,2]*(1-k)+WX_[a+1,2]*k
    st=1-ease(F,A.WALK,.8) if F<A.WALK+1 else ease(F,STILL,.3) if F>STILL else 0.
    spine_(D,(0,1,0),-.10+.02*math.sin(F*1.3)*st); spine_(D,(1,0,0),(.03*math.sin(F*1.9))*st-.04)                         # the weight pulls his right shoulder down
    if F>STILL-.55: k=ease(F,STILL-.55,.75); turnhead(D,0.,-.42*k,.22*k)                                                 # right in front of the car: his head comes up, to one side
    P=fk(D,np.array([x,y,z])); return D,P
def _pre():
    """the pipe is dragged: its end follows the fist over the road like a trailer"""
    T=np.arange(A.SPAWN-1,A.GONE+.3,1/60); tip=None; o=[]
    for F in T:
        D,P=body_road(F); sh=P[IX['upperarm_r']]; sw=P[IX['foot_l']][1]-P[IX['foot_r']][1]; c=sh+np.array([-.075,.12+.10*np.clip(sw,-.5,.5),-.665]); c[2]=max(c[2],.60); h=math.sqrt(max(.05,TIP**2-(c[2]-.035)**2))
        if tip is None or abs(tip[1]-c[1])>2.5: tip=np.array([c[0]-.16,c[1]+h])
        v=tip-c[:2]; v/=np.linalg.norm(v); v=v+.05*np.array([-.60,.80]); v/=np.linalg.norm(v); tip=c[:2]+v*h; o.append([*c,*tip])
    return T,np.array(o)
_PT,_PO=_pre()
def road(F):
    D,P=body_road(F); q=np.array([np.interp(F,_PT,_PO[:,i]) for i in range(5)]); v=tipspeed(F); hop=.010*abs(noise(F,8.,3))*min(1,v/.4); tip=np.array([q[3]+.012*noise(F,5.,1)*min(1,v/.4),q[4],.022+hop]); d=nz(tip-q[:3]); H={}
    H['r']=(*hold(D,P,'r',q[:3],d,-1,(-.5,.8,.1)),'rod'); w=P[IX['hand_l']]; f=nz(w-P[IX['lowerarm_l']]); n=nz(np.cross(f,[0,1.,0])); H['l']=(w.copy(),f,nz(-n+f*(n@f)),'rest')
    return dict(D=D,P=P,H=H,wide=1,pipe=(q[:3]-d*(LP-TIP),q[:3]+d*TIP),rod={'r':(q[:3],d,-1,1.)})
def tipspeed(F): v=np.linalg.norm(np.gradient(_PO[:,3:5],1/60,axis=0),axis=1); v=np.where(v>3,0,v); return float(np.interp(F,_PT,v))
def steps_():
    """when a foot comes down on the road, and where: (film second, side, x, y, dragged)"""
    o=[]; T=np.arange(A.WALK,A.GONE,1/60); W=np.array([[np.interp(clock(F),np.arange(NW),WW_[:,k].sum(1)) for k in (0,1)] for F in T])
    for k in (0,1):
        on=True
        for i in range(1,len(T)):
            if on and W[i,k]<.15: on=False
            elif not on and W[i,k]>.5: on=True; o.append((float(T[i]),SD[k],roady(T[i])))
    return sorted(o)
# ================= on the bonnet =================
CD,_,_=clip('c79_01'); CH=None
def _face():
    global CD
    P=fk(CD,np.zeros((len(CD),3))); v=(P[60:360,IX['upperarm_l']]-P[60:360,IX['upperarm_r']]).mean(0); a=math.atan2(v[1],v[0]); CD=Zt(-a)[None,None]@CD; return math.degrees(a)
_fa=_face(); CP=fk(CD,np.zeros((len(CD),3))); CC=(CP[:,IX['hand_l']]+CP[:,IX['hand_r']])/2+np.array([0,-.06,0]); _v=np.linalg.norm(np.gradient(CC,1/60,axis=0),axis=1)
TC=[int(np.argmax(_v[90:140]))+90,int(np.argmax(_v[320:360]))+320]                        # the moment of the highest speed of the two recorded blows
CON=[np.array([-.27,.80,0]),np.array([-.23,.765,0]),np.array([-.27,.735,0])]                # where the end of the pipe meets the glass
for c in CON: c[2]=glassz(c[1]); c+=NG*CLR
DIRC=nz(np.array([-.05,-.99,-.09])); RO=np.array([0,.03,.17])                                                     # direction of the pipe at that moment (from the fists to its end)
def cl(i,off=0): a=int(np.clip(i,0,len(CD)-2)); k=float(np.clip(i-a,0,1)); return mix(CD[a],CD[a+1],k),CC[a]*(1-k)+CC[a+1]*k
ROOT=[C_-DIRC*TM-CC[t]+RO for C_,t in zip(CON,(TC[0],TC[1],TC[1]))]                     # his hips stand where the blow meets the glass
# the pipe during a blow: moments of the recorded blow (seconds before the contact) -> direction
PD=[(-1.10,(-.62,.30,-.70)),(-.80,(-.80,.30,-.10)),(-.55,(-.45,.55,.62)),(-.33,(-.10,.88,.46)),(-.20,(-.02,.80,.60)),(-.11,(0,.42,.91)),(-.05,(-.02,-.02,1.)),(0,tuple(DIRC)),(.12,tuple(DIRC))]
_pd=PC([q[0] for q in PD],np.array([q[1] for q in PD])); pdir=lambda u:nz(_pd(np.clip(u,-1.10,.12)))
_T=lambda K,f=1:PC([k[0] for k in K],np.array([k[1] for k in K],float))
HM=_T([(-2.0,(0,0,0)),(-1.12,(-.03,.085,-.085)),(-.62,(-.02,.120,.060)),(-.34,(.0,.110,.105)),(-.12,(.01,.045,.075)),(0,(0,0,0)),(.09,(0,-.055,-.060)),(.30,(0,-.045,-.050)),(1.3,(0,0,0)),(2.,(0,0,0))])          # his hips: he sinks back, rises, and throws his whole weight behind the steel
EX=_T([(-2.0,0),(-1.12,.13),(-.62,-.16),(-.34,-.25),(-.13,-.06),(0,.12),(.09,.27),(.45,.17),(1.3,0),(2.,0)])                    # his back: folded, arched, folded over the blow
WARP=[PC([-1.80,-.72,-.27,0],[-1.05,-.42,-.31,0]),PC([-1.80,-.72,-.27,0],[-1.05,-.42,-.31,0]),PC([-1.95,-.86,-.27,0],[-1.05,-.42,-.31,0])]; AMP=(.85,1.0,1.25)          # slow up, a moment of nothing, then down
STUCK=.46                                                                               # the second time the end of the steel sticks in the broken glass this long
def bonnet(y): return float(np.interp(y,[1.17,1.25,1.4,1.6,1.8,2.0,2.2,2.3],[1.036,1.034,1.024,1.004,.981,.951,.907,.86]))
def above(c,d,L):
    """the end of the steel does not go through the bonnet"""
    for _ in range(3):
        e=c+d*L
        if 1.17<e[1]<2.3 and abs(e[0])<.75 and e[2]<bonnet(e[1])+.030: d=nz(d+np.array([0,0,(bonnet(e[1])+.030-e[2])/L]))
    return d
def swing(n,F):
    """blow n (0,1,2) at film second F -> posture, hips, middle of the fists, pipe"""
    T0=(A.HIT1,A.HIT2,A.HIT3)[n]; u=F-T0; tc=TC[0] if n==0 else TC[1]; w=float(WARP[n](max(u,-1.95 if n==2 else -1.80))) if u<0 else 0.; D,c=cl(tc+60*w); D=D.copy(); d=pdir(w); q=max(u,0.); v=float(np.clip(u,-2.,2.)); a=AMP[n]
    hm=HM(v)*a; r=ROOT[n]+hm; spine_(D,(1,0,0),float(EX(v))*a); fr=ease(F,T0-.16,.14); c=c+ROOT[n]-RO+hm*(1-fr); r[2]=1.40-.05*math.log1p(math.exp((1.40-r[2])/.05))
    if n==0 and u>0: b=math.sin(A.pi*min(1,q/.46))*math.exp(-q/.32); c=c+NG*.15*b+np.array([0,.06,0])*b; d=nz(d+np.array([0,.06,.22])*b); r=r+np.array([0,.028,.012])*math.exp(-q/.10)*math.sin(q*24)            # the glass holds: the steel jumps back, he feels it in his arms
    if n==1 and u>0: b=ease(q,STUCK,.20); tr=(1-b)*ease(q,.16,.05); c=c+np.array([noise(F,17.,1),noise(F,19.,2),noise(F,15.,3)])*.005*tr; c=c+(NG*.17+np.array([.0,.10,0]))*b*(1-.45*ease(q,STUCK+.28,.6)); d=nz(d+np.array([0,.06,.20])*b); r=r+np.array([0,.055,.02])*b*(1-ease(q,STUCK+.3,.8))
    if u>=0 and q<.5: c=c+np.array([noise(F,23.,4),noise(F,21.,5),noise(F,25.,6)])*.007*math.exp(-q/.07)
    s_=sdg(c+d*TM); low=CLR-(.018 if n==2 and u>0 else .014*(1-ease(q,STUCK,.12)) if n==1 and u>-.02 else 0.); c=c+NG*max(0.,low-s_); return D,r,c,d                                                                # never into the car: the second time one centimetre into the broken glass
def crouch(F):
    """how he lands: folded, one fist and the pipe on the metal"""
    D,c=cl(TC[1]+17); r=ROOT[0]+np.array([0,.10,-.06]); return D,r,c+r+np.array([-.02,.05,-.12]),nz(np.array([-.35,-.90,-.02]))
def perch(F):
    """the first thing the light shows: he kneels on the bonnet, his face almost at the glass, one glove flat on it"""
    q=F-A.LAND; n=ease(F,A.LAND+.45,.55); hip=np.array([-.17,1.66,1.24])+np.array([.02*math.sin(q*5.),0,-.05*math.exp(-q/.30)*math.cos(q*7.)]); nk=np.array([-.300,1.13-.09*n,1.255-.03*n])+jj(F,.006,1.6,4); v=nz(nk-hip); an=math.atan2(-v[1],v[2]); D=np.repeat(np.eye(3)[None],len(BO),0)
    for b,k in (('pelvis',.72),('spine_01',.86),('spine_02',1.0),('spine_03',1.10),('neck_01',.70)): D[IX[b]]=rot((1,0,0),an*k)
    for s in SD:
        for b in ('clavicle_','upperarm_','lowerarm_','hand_'): D[IX[b+s]]=D[IX['spine_03']]
    D[IX['Head']]=rot((1,0,0),.30); turnhead(D,.10-.22*n,-.05,-.12+.42*n); hip=hip+(nk-fk(D,hip)[IX['neck_01']]); return D,hip,np.array([-.67,1.205,1.115]),nz(np.array([.94,.33,-.07]))
_PG=np.array([.030,.700,glassz(.700)])+NG*.008; _PY=nz(np.array([.06,-.90,.402])); PALM=(_PG-_PY*.095+NG*.034,_PY,-NG)
def blend(a,b,k): return mix(a[0],b[0],k),a[1]*(1-k)+b[1]*k,a[2]*(1-k)+b[2]*k,nz(a[3]*(1-k)+b[3]*k+.35*math.sin(A.pi*k)*(np.array([-.3,.1,3.]) if a[3][0]>.5 else np.array([-1.,0,.2])*(a[3]@b[3]<.2)))
# ---- after the third blow: he stays folded over it, straightens, throws the steel away, comes in slowly on his hands, and stops: face to face. Nobody moves. Then both at once ----
T3=A.HIT3; TH=A.THROW; G0=A.GRABF
_B=[(T3+.10,(-.24,2.08,1.330),(-.23,1.62,1.680),0.),(T3+.50,(-.22,2.05,1.330),(-.24,1.57,1.665),.03),(TH-.24,(-.19,2.00,1.395),(-.13,1.83,1.985),-.50),(TH-.06,(-.19,1.98,1.400),(-.17,1.78,1.980),-.05),(TH+.07,(-.195,1.95,1.390),(-.25,1.73,1.960),.42),(TH+.55,(-.20,1.88,1.345),(-.22,1.57,1.870),.10),(A.GLV1,(-.20,1.70,1.265),(-.17,1.23,1.555),-.20),(A.GLV2,(-.21,1.60,1.240),(-.26,1.075,1.420),.17),
 (131.25,(-.20,1.475,1.225),(-.235,.925,1.275),-.09),(132.15,(-.20,1.385,1.215),(-.262,.815,1.188),.05),(A.WHL,(-.20,1.365,1.212),(-.272,.795,1.180),.10),(133.6,(-.20,1.36,1.212),(-.268,.790,1.178),.06),(134.9,(-.20,1.35,1.212),(-.262,.780,1.176),-.03),(136.5,(-.20,1.315,1.208),(-.285,.735,1.158),-.08),(G0-.42,(-.20,1.315,1.210),(-.285,.735,1.160),-.06),(G0-.17,(-.20,1.335,1.215),(-.280,.765,1.172),.0),(G0+.02,(-.20,1.275,1.212),(-.285,.690,1.140),.06),(G0+.14,(-.20,1.255,1.210),(-.290,.660,1.128),-.05),(139.1,(-.20,1.24,1.208),(-.285,.655,1.126),.08),(A.CUT+.6,(-.20,1.22,1.206),(-.29,.640,1.124),-.06)]
_hip,_nk,_yw=_T([(b[0],b[1]) for b in _B]),_T([(b[0],b[2]) for b in _B]),_T([(b[0],b[3]) for b in _B])
# his head: turn (+ to his left), nod (+ down), tilt. It hangs, comes up when he throws, stays on Daniel, tilts, and goes past him to the back seat
HD=_T([(T3+.10,(0,.10,.0)),(T3+.42,(.02,.16,.04)),(T3+.80,(.0,-.16,.10)),(TH-.10,(.18,-.02,.05)),(TH+.16,(-.32,.02,-.06)),(TH+.80,(-.02,.0,.06)),(A.GLV1,(.03,.02,-.05)),(131.2,(-.05,-.02,.12)),(132.2,(.0,-.03,.10)),(A.CLICK-.05,(.0,-.03,.12)),(A.CLICK+.75,(.02,-.03,.34)),(134.45,(.02,-.03,.36)),(135.3,(-.24,-.10,.12)),(136.3,(-.20,-.09,.06)),(136.75,(.0,-.03,-.20)),(G0-.2,(.02,-.04,-.26)),(G0,(.0,-.10,-.05)),(138.5,(.10,-.06,.18)),(139.1,(-.12,-.10,-.16)),(A.CUT,(.10,-.10,.14))])
def body_in(F):
    h=A.heave(F-A.X0); br=math.sin(F*2.35)*(.35+.65*ease(F,T3+.2,.4)); hip=_hip(F)+np.array([0,.040,.006])*h+jj(F,.004,.9,3); nk=_nk(F)+np.array([.014*math.sin(F*5.3),.075,.030])*h+jj(F,.006,1.1,1)+np.array([0,.002,.009])*br; v=nz(nk-hip); an=math.atan2(-v[1],v[2]); D=np.repeat(np.eye(3)[None],len(BO),0); k=ease(F,TH+.3,1.4)
    for b,q in (('pelvis',.80),('spine_01',.93),('spine_02',1.04),('spine_03',1.04-.03*k),('neck_01',.70-.12*k)): D[IX[b]]=rot((1,0,0),an*q)
    D[IX['Head']]=rot((1,0,0),an*(.30-.10*k)+.04); y=float(_yw(F))+.10*h*math.sin(F*2.1); Tw=rot(v,y); T2=rot(v,y*.5)
    for b,T_ in (('spine_01',T2),('spine_02',Tw),('spine_03',Tw)): D[IX[b]]=T_@D[IX[b]]
    for s in SD:
        for b in ('clavicle_','upperarm_','lowerarm_','hand_'): D[IX[b+s]]=D[IX['spine_03']]
    a=HD(F); turnhead(D,a[0]+.03*noise(F,.7,8),a[1]-.10*h+.012*br,a[2]+.03*noise(F,.6,4)); P0=fk(D,hip); return D,hip+(nk-P0[IX['neck_01']])*.92
def jhold(F,s):
    """where his fist (s) holds the jacket: the cloth, his wrist, fingers, palm"""
    q=1. if s=='l' else -1.; T=A.torso(F-A.X0)['sh']; C=T+np.array([q*.074,.180,-.052+(.018 if s=='l' else 0)]); y=nz((-q*.16,-.84,-.46)); z=np.array([0,-.46,-.88]); z=nz(z-y*(z@y)); return C,C-y*.112-z*.040,y,z
# what his gloves touch: dash and lower edge (first the left, then the right), then the top of the steering wheel
DZ=1.044; RIMT=np.array([-.400,.6035,1.0360]); _down=lambda x,tilt=0.:(nz(np.array([x,-.97,-.10-tilt])),np.array([0,-.12,-1.]))
def palmat(C,y,z): z=nz(np.array(z)-y*(np.array(z)@y)); return np.array(C)-y*.088-z*.034,y,z
def lerp3(a,b,k): return a*(1-k)+b*k
def attack(F):
    D1,r1,c1,d1=swing(2,F); D2,hip=body_in(F); m=ease(F,T3+.06,.50); D=mix(D1,D2,m); P=fk(D,r1*(1-m)+hip*m); H={}; pipe=None
    kb=ease(F,T3+.10,.60); kb=ROOT[0]*(1-kb)+hip*kb
    for s in SD: legs_kneel(D,P,s,kb)
    # ---- the steel: both fists, then only the right one; up past his shoulder, away to the side
    g0=c1+d1*.13; K=[(T3+.10,g0,d1),(T3+.55,g0+np.array([.0,.03,.02]),nz(d1+np.array([0,.05,.10]))),(TH-.42,(-.40,1.50,1.66),(-.30,-.30,.90)),(TH-.24,(-.36,1.62,1.90),(.10,.30,.95)),(TH-.10,(-.56,1.50,1.86),(-.52,.12,.84)),(TH,(-.80,1.42,1.70),(-.93,.10,.35)),(TH+.10,(-.97,1.44,1.52),(-1.,.15,-.05))]; hp,hd=_T([(a,b) for a,b,_ in K]),_T([(a,c) for a,_,c in K]); rod={}
    if F<TH:
        c,d=hp(F),nz(hd(F)); s_=sdg(c+d*(TM-.13)); c=c+NG*max(0.,CLR-s_)*(1 if F<TH-.4 else 0); H['r']=(*hold(D,P,'r',c,d,1,(-.9,.2,-.3)),'rod'); pipe=(c-d*(BK+.13),c+d*(TM-.13)); rod['r']=(c,d,1,1.)
    else:
        w_=1-ease(F,TH-.01,.12); rod.update({'r':(hp(F),nz(hd(min(F,TH+.10))),1,w_)} if w_>0 else {}); q=F-TH; c0,d0=hp(TH),nz(hd(TH)); mid=c0+d0*(TM-.13-BK-.13)/2+np.array([-4.4*q,.25*q,1.35*q-4.905*q*q]); d=rot((0,1.,.15),-5.5*q)@d0
        if F<A.DROP+.03 and mid[2]>.03: pipe=(mid-d*LP/2,mid+d*LP/2)
        C,p1,y1,z1=jhold(F,'r'); yd,zd=_down(.10); L0,_,_=palmat((-.535,1.005,DZ),yd,zd); yw=nz(np.array([.10,-.90,.42])); zw=np.array([.05,-.42,-.90]); zw=nz(zw-yw*(zw@yw)); W=_T([(TH,hp(TH)),(TH+.10,hp(TH+.10)),(TH+.40,(-.70,1.42,1.36)),(TH+.85,(-.60,1.30,1.30)),(A.GLV2-.22,L0+[-.02,.10,.17]),(A.GLV2,L0),(131.35,L0+[.0,-.012,0]),(131.75,(-.560,.830,1.150)),(132.3,(-.545,.560,1.125)),(A.WHL+.3,(-.520,.390,1.105)),(A.CLICK,(-.512,.368,1.100)),(134.8,(-.508,.360,1.098)),(136.2,(-.470,.300,1.095)),(G0-.45,(-.465,.292,1.095)),(G0-.17,(-.480,.330,1.115)),(G0+.5,(-.48,.33,1.11))])
        u=ease(F,G0-.15,.16); p=W(min(F,G0-.15))*(1-u)+p1*u+np.array([0,.02,.05])*math.sin(A.pi*u)+jj(F,.0035,2.6,12)*ease(F,131.8,.5); k1=ease(F,A.GLV2-.35,.34); k2=ease(F,131.45,.9); ya=nz(np.array([-.40,-.75,-.50])); za=np.array([.55,.10,-.83]); y=nz(lerp3(lerp3(lerp3(ya,yd,k1),yw,k2),y1,u)); z=lerp3(lerp3(lerp3(za,zd,k1),zw,k2),z1,u); z=nz(z-y*(z@y)); ik(D,P,'r',p,(-.9,.45,.10))
        wv=np.zeros(17)                                                                       # the glove stops in front of his face; the fingers open wide and move slowly, one after another
        for i in range(4): wv[3*i:3*i+3]=np.array([.20,.34,.24])*sum(g_*math.exp(-((F-b-.16*(3-i))/.24)**2) for b,g_ in ((133.75,1.),(134.75,.6),(137.0,1.1)))
        f=fmix('rod','reach',ease(F,TH-.03,.16)); f=f*(1-ease(F,A.GLV2-.12,.16))+FP('flat')*ease(F,A.GLV2-.12,.16); f=f*(1-ease(F,131.4,.4))+FP('rest')*ease(F,131.4,.4); o=ease(F,132.0,1.0); f=f*(1-o)+fmix('flat','claw',.42)*o+wv; o=ease(F,G0-.19,.07); f=f*(1-o)+FP('reach')*o; o=ease(F,G0-.03,.10); f=f*(1-o)+(FP('fist')*.93)*o; H['r']=(P[IX['hand_r']].copy(),y,z,f)
    # ---- the other hand lets go of the steel, hangs, and comes down on the edge first
    C,p1,y1,z1=jhold(F,'l'); yd,zd=_down(-.12); L0,_,_=palmat((.060,1.010,DZ),yd,zd); ye=nz(np.array([.42,-.90,-.09])); L1,_,_=palmat((.285,.865,DZ-.012),ye,zd); gl=c1-d1*.13; fl=hold(D,P,'l',gl,d1,1,(.9,.1,-.4)) if F<T3+.75 else None; rod.update({'l':(gl,d1,1,1-ease(F,T3+.42,.30))} if F<T3+.72 else {}); W=_T([(T3+.45,gl if fl is None else fl[0]),(T3+.85,(.05,1.50,1.28)),(TH+.05,(.09,1.60,1.32)),(TH+.50,(.08,1.50,1.32)),(A.GLV1-.24,L0+[.02,.12,.20]),(A.GLV1,L0),(131.02,L0+[0,-.008,0]),(131.34,(L0+L1)/2+[.0,.0,.075]),(131.70,L1),(G0-.19,L1),(G0+.5,L1)]); k0=ease(F,T3+.45,.30)
    u=ease(F,G0-.19,.20); yd=nz(yd+(ye-yd)*ease(F,131.08,.5)); p=W(float(np.clip(F,T3+.45,G0-.19)))*(1-u)+p1*u+np.array([0,.02,.05])*math.sin(A.pi*u); k1=ease(F,A.GLV1-.40,.38); ya=nz(np.array([.05,-.55,-.83])); za=np.array([-.75,-.45,-.30]); y=nz(lerp3(lerp3(ya,yd,k1),y1,u)); z=lerp3(lerp3(za,zd,k1),z1,u)
    if fl is not None: p=fl[0]*(1-k0)+p*k0; y=nz(lerp3(fl[1],y,k0)); z=lerp3(fl[2],z,k0)
    z=nz(z-y*(z@y)); ik(D,P,'l',p,(.9,.35,-.05)); f=fmix('rod','rest',ease(F,T3+.44,.25)); o=ease(F,A.GLV1-.30,.28); f=f*(1-o)+FP('flat')*o; o=ease(F,131.0,.2)*(1-ease(F,131.5,.2)); f=f+.35*o*np.r_[np.tile([.3,.6,.4],4),np.zeros(5)]; o=ease(F,131.7,.5)*(1-ease(F,G0-.2,.05)); f=f+o*np.r_[np.tile([.10,.34,.30],4),np.zeros(5)]; o=ease(F,G0-.19,.07); f=f*(1-o)+FP('reach')*o; o=ease(F,G0-.03,.10); f=f*(1-o)+FP('fist')*.93*o; H['l']=(P[IX['hand_l']].copy(),y,z,f)
    return dict(D=D,P=P,H=H,pipe=pipe,rod=rod)
def hits(F):
    H={}
    if F<A.HIT1+.35:
        a=perch(F); b=swing(0,F); k=ease(F,A.LAND+.62,.95); s_=blend(a,b,k) if k<1 else b; q=max(0.,F-A.LAND); w=np.array([.035*math.sin(q*6.),.02*math.sin(q*5.+1),-.05*math.exp(-q/.30)])*math.exp(-q/.8); s_=(s_[0],s_[1]+w,s_[2]+w,s_[3])          # his knees give a little when the car swings under him
    elif F<A.HIT2+.90: k=ease(F,A.HIT1+.35,1.25); s_=blend(swing(0,F),swing(1,F),k) if k<1 else swing(1,F)
    elif F<A.HIT3+.10: k=ease(F,A.HIT2+.90,1.75); s_=blend(swing(1,F),swing(2,F),k) if k<1 else swing(2,F); by=math.sin(A.pi*float(np.clip((F-A.HIT2-.7)/2.0,0,1)))**2; s_=(s_[0],s_[1]+by*np.array([.035*math.sin(F*2.1),.02*math.sin(F*1.3),.014*math.sin(F*3.4)]),s_[2]+by*np.array([.035*math.sin(F*2.1),0,.022*math.sin(F*3.4)]),s_[3])                         # he takes his time, heavy
    else: s_=None
    if s_ is not None:
        D,r,c,d=s_; d=above(c,d,TM); D=D.copy(); r=r+jj(F,.006,1.3,2); im=sum(math.exp(-((F-h-.05)/.09)**2) for h in (A.HIT1,A.HIT2)); turnhead(D,.05*noise(F,.7,4),-.18+.16*im,.10*noise(F,.5,2)); P=fk(D,r)
        for s in SD: legs_kneel(D,P,s,ROOT[0])
        H['r']=(*hold(D,P,'r',c+d*.13,d,1,(-.9,.1,-.4)),'rod'); H['l']=(*hold(D,P,'l',c-d*.13,d,1,(.9,.1,-.4)),'rod'); kp=ease(F,A.LAND+.66,.55); rod={'r':(c+d*.13,d,1,1.),'l':(c-d*.13,d,1,kp**2 if F<A.HIT1-.4 else 1.)}
        if F<A.HIT1-.4 and kp<1: p,y,z,_=H['l']; p=PALM[0]*(1-kp)+p*kp+NG*.10*math.sin(A.pi*kp); y=nz(PALM[1]*(1-kp)+y*kp); z=PALM[2]*(1-kp)+z*kp; ik(D,P,'l',p,(.9,.45,-.25)); H['l']=(P[IX['hand_l']].copy(),y,z,fmix('flat','rod',ease(F,A.LAND+.95,.26)))
        lo=CLR-(.014 if 0<=F-A.HIT2<STUCK+.12 else 0.); c=c+NG*max(0.,lo-.004-sdg(c+d*TM)); return dict(D=D,P=P,H=H,pipe=(c-d*BK,c+d*TM),rod=rod)
    return attack(F)
def legs_kneel(D,P,s,base=None):
    g=g_(s); h=P[IX['thigh_'+s]]; b=h if base is None else np.array([base[0]+g*.117,base[1],0]); an=np.array([b[0]+g*.05,max(b[1]+.02,1.75)+.26,1.00]); an[2]=.93+.055*float(np.clip((2.02-b[1])/.16,0,1)); legik(D,P,s,an,(g*.12,-1.,-.25),rot((1,0,0),1.15))
FA=117.25; BOW=116.95; CL=117.50                                                         # his last step before the car; he bends down; he pulls himself up
_fe=body_road(STILL+.02)[1][0]; _FD=np.array([-.33-_fe[0],2.95-_fe[1],0]); FRONT=[(115.0,0,0)]
def front(F):
    """no jump: the last steps of the same slow walk, then he bends down and his fists come down on the bonnet"""
    Fw=STILL+F-FA; ln=ease(F,BOW,.56); D,P=body_road(Fw); D=D.copy(); q=np.array([np.interp(Fw,_PT,_PO[:,i]) for i in range(5)]); br=math.sin(F*2.4); k0=ease(F,FA-.3,.4); spine_(D,(1,0,0),.02*br*k0+.86*ln); turnhead(D,.05*noise(F,.7,2)*k0,-.62*ln+.02*br*k0,.26*ln)
    r=P[0]+_FD+np.array([0,0,-.03*ln]); P=fk(D,r); q[[0,3]]+=_FD[0]; q[[1,4]]+=_FD[1]; v=tipspeed(Fw); hop=.010*abs(noise(F,8.,3))*min(1,v/.4); tip=np.array([q[3]+.012*noise(F,5.,1)*min(1,v/.4),q[4],.022+hop]); d=nz(tip-q[:3]); c=q[:3]; H={}
    kp=ease(F,BOW-.06,.56); c=c*(1-kp)+np.array([-.62,2.24,1.03])*kp+np.array([-.05,0,.07])*math.sin(A.pi*kp); d=nz(d*(1-kp)+nz(np.array([-.93,-.36,.05]))*kp+np.array([-.45,0,0])*math.sin(A.pi*kp))          # he lifts the steel in a bow and lays it on the metal
    H['r']=(*hold(D,P,'r',c,-d,1,nz(np.array([-.5,.8,.1])*(1-kp)+np.array([-.6,.6,.4])*kp)),'rod'); w=P[IX['hand_l']]; f=nz(w-P[IX['lowerarm_l']]); n=nz(np.cross(f,[0,1.,0])); z=nz(-n+f*(n@f)); kl=ease(F,BOW+.08,.40)
    y=nz(f*(1-kl)+np.array([-.15,-.97,-.12])*kl); z=z*(1-kl)+np.array([0,-.12,-.99])*kl; z=nz(z-y*(z@y))
    if kl>0: ik(D,P,'l',w*(1-kl)+np.array([-.04,2.22,1.00])*kl+np.array([.02,.05,.10])*math.sin(A.pi*kl),nz((P[IX['lowerarm_l']]-P[IX['upperarm_l']])*(1-kl)*3+np.array([.6,.5,.5])*kl))
    H['l']=(P[IX['hand_l']].copy(),y,z,fmix('rest','flat',kl)); return dict(D=D,P=P,H=H,wide=1,pipe=(c+d*TIP,c-d*(LP-TIP)),rod={'r':(c,-d,1,1.)})
UP=A.LAND+.62
def climb(F):
    """he pulls himself up in one heavy movement: hands, one knee, the other knee; the glove finds the glass last"""
    a=front(min(F,CL+.12)); b=hits(max(F,A.LAND+.001)); u=F-CL; k=ease(F,CL,.62); D=mix(a['D'],b['D'],k); spine_(D,(1,0,0),.22*math.sin(A.pi*k)); hip=a['P'][0]*(1-k)+b['P'][0]*k+np.array([0,.02,.13])*math.sin(A.pi*k); P=fk(D,hip); H={}; fa,fb=fk(a['D'],a['P'][0]),fk(b['D'],b['P'][0])
    for i in (IX['upperarm_l'],IX['upperarm_r']): P[i]=P[i]+(a['P'][i]-fa[i])*(1-k)+(b['P'][i]-fb[i])*k
    for s,t0 in (('r',.06),('l',.20)):
        i=IX['foot_'+s]; q=ease(F,CL+t0,.44); an=a['P'][i]*(1-q)+b['P'][i]*q+np.array([g_(s)*.10,.10,.10])*math.sin(A.pi*q); kn=nz(a['P'][IX['calf_'+s]]-(a['P'][IX['thigh_'+s]]+a['P'][i])/2+1e-6); kb=nz(b['P'][IX['calf_'+s]]-(b['P'][IX['thigh_'+s]]+b['P'][i])/2+1e-6); legik(D,P,s,an,nz(kn*(1-q)+kb*q+np.array([g_(s)*.5*math.sin(A.pi*q),0,0])),mix(a['D'][i][None],b['D'][i][None],q)[0])
    (e0,e1),(f0,f1)=a['pipe'],b['pipe']; kp=ease(F,CL+.14,.56); m=((e0+e1)*(1-kp)+(f0+f1)*kp)/2+np.array([0,0,.05])*math.sin(A.pi*kp); d=nz((e1-e0)*(1-kp)+(f1-f0)*kp); pipe=(m-d*LP/2,m+d*LP/2); s0=float((a['rod']['r'][0]-e0)@nz(e1-e0)); s1=float((b['rod']['r'][0]-f0)@nz(f1-f0)); c=pipe[0]+d*(s0*(1-kp)+s1*kp); H['r']=(*hold(D,P,'r',c,d,1,nz(np.array([-.6,.6,.4])*(1-kp)+np.array([-.9,.1,-.4])*kp)),'rod')
    pa,ya,za,_=a['H']['l']; pb,yb,zb,fb=b['H']['l']; mid=np.array([.03,1.42,bonnet(1.42)+.062]); t1,t2=A.LAND-.02,A.LAND+.60; k1=ease(F,CL+.10,t1-CL-.10); k2=ease(F,t1+.10,t2-t1-.10); p=(pa*(1-k1)+mid*k1+np.array([.03,0,.12])*math.sin(A.pi*k1))*(1-k2)+np.asarray(pb)*k2+np.array([.04,.05,.09])*math.sin(A.pi*k2); y=nz(np.asarray(ya)*(1-k2)+np.asarray(yb)*k2); z=np.asarray(za)*(1-k2)+np.asarray(zb)*k2; z=nz(z-y*(z@y)); ik(D,P,'l',p,nz(np.array([.6,.5,.5])*(1-k2)+np.array([.9,.45,-.25])*k2)); H['l']=(P[IX['hand_l']].copy(),y,z,FP('flat')*(1-k2)+FP(fb)*k2)
    return dict(D=D,P=P,H=H,pipe=pipe,rod={'r':(c,d,1,1.)})
def one(F):
    """the one on the road, or None"""
    if F<A.SPAWN or A.GONE<=F<FRONT[0][0]: return None
    return road(F) if F<A.GONE else front(F) if F<CL else climb(F) if F<UP else hits(F)
# ================= behind the seat =================
def two(F):
    """the one on the back seat: a tall dark shape comes up in the mirror; two arms come round the seat"""
    if F<A.RISE-.05: return None
    r=ease(F,A.RISE,1.35); g=ease(F,A.GRABF-.17,.24); pl=pull(F); lookd=.05*math.sin(F*1.1); h=A.heave(F-A.X0)
    q0=ease(F,A.RISE+1.05,.72); hip=np.array([-.30+.06*g+.27*(1-q0),-.82+.05*r+.10*g-.06*pl+.02*h,.60-.50*(1-r)]); an=.10+.16*r+.20*g-.16*pl+.05*h; sd=.34*(1-r)-.08*q0*(1-g); D=np.repeat(Zt(math.pi)[None],len(BO),0); X=(1,0,0)                                        # he faces forward (+y): bending forward is a turn about -x
    for b,q in (('pelvis',.4),('spine_01',.6),('spine_02',.8),('spine_03',1.),('neck_01',.7),('Head',.35)): D[IX[b]]=rot((0,1,0),sd*q)@rot(X,-an*q)@Zt(math.pi)
    for s in SD:
        for b in ('clavicle_','upperarm_','lowerarm_','hand_'): D[IX[b+s]]=D[IX['spine_03']]
    D[IX['Head']]=rot((0,1,0),.10+lookd)@D[IX['Head']]; P=fk(D,hip); H={}; T=A.torso(F-A.X0); sh=T['sh']; e=A.eye(F-A.X0); t0=A.GRABF-.27
    # his right arm (+x, between the seats) goes round the head and shuts the mouth; his left (-x, along the door) closes on the shoulder. Both arrive with the hands of the other one
    rest=np.array([.02,-.50,.70]); K=[(t0-.6,rest),(t0,rest+[.02,.03,.06]),(t0+.13,e+[.250,.010,-.055]),(t0+.27,e+[.112,.165,-.130]),(t0+.42,e+[.100,.146,-.142])]; p=_T(K)(float(np.clip(F,t0-.6,t0+.42))) if F<t0+.42 else e+np.array([.100,.146,-.142]); p=p+pl*np.array([0,-.006,.004]); b=ease(F,t0+.10,.15); y=nz(np.array([-.20,.84,.50])*(1-b)+b*np.array([-.955,.20,.12])); z=np.array([-.55,-.25,-.8])*(1-b)+b*np.array([-.18,-.97,.10]); z=nz(z-y*(z@y)); ik(D,P,'r',p,(.9,-.15,.30)); c=ease(F,t0+.22,.13); H['r']=(P[IX['hand_r']].copy(),y,z,fmix('reach','clamp',c))
    rest=np.array([-.60,-.55,.70]); ch=sh+np.array([-.150,.118,.092]); K=[(t0-.6,rest),(t0,rest+[0,.03,.06]),(t0+.14,(-.625,-.13,1.10)),(t0+.27,ch)]; p=_T(K)(float(np.clip(F,t0-.6,t0+.27))) if F<t0+.27 else ch; p=p+pl*np.array([0,-.014,.018]); b=ease(F,t0+.10,.16); y=nz(np.array([.10,.86,.45])*(1-b)+b*np.array([.36,.62,-.70])); z=np.array([.1,-.2,-1.])*(1-b)+b*np.array([.06,-.76,-.64]); z=nz(z-y*(z@y)); ik(D,P,'l',p,(-.9,-.1,.35)); c=ease(F,t0+.23,.10); H['l']=(P[IX['hand_l']].copy(),y,z,fmix('reach','claw',c))
    return dict(D=D,P=P,H=H,pipe=None)
def pull(F): return ease(F,A.PULL1,.17)*(1-.55*ease(F,A.PULL1+.24,.20))+.85*ease(F,A.PULL2,.17)*(1-.5*ease(F,A.PULL2+.24,.22))
def fists(F):
    """where the jacket is held, and how firmly"""
    if F<A.GRABF-.04: return []
    T=A.torso(F-A.X0)['sh']; h=A.heave(F-A.X0); o=[(jhold(F,s)[0],ease(F,A.GRABF-.02,.12),h,(0,.050,.012)) for s in SD]
    k=ease(F,A.GRABF+.0,.14); o+=[(T+np.array([-.135,.125,.030]),k,pull(F),(0,-.010,.032))]; return o
if __name__=='__main__':
    print('clip faces',round(_fa,1),'contact frames',TC,'hips',[r.round(2).tolist() for r in ROOT]); print('road',[(F,round(roady(F),1)) for F in (70,75,80,85,90,94,95,96,97,98,99,100,101)]); print('steps',[(round(a,2),s,round(y,1)) for a,s,y in steps_()][:40]); print('tip speed',np.round([tipspeed(F) for F in np.arange(75,80,.25)],2))
