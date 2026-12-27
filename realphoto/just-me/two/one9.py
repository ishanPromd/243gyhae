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
_w=np.load(os.path.join(HERE,'walk_n.npz')); WK_=_w['lk'].astype(float); WD_,WX_,WW_=_w['D'].astype(float),_w['X'].astype(float),_w['w']; WX_[:,0]-=np.linspace(WX_[0,0],WX_[-1,0],len(WX_)); NW=len(WD_)
RATE=1.0
_i0=40                                                                                  # he stands; the recording sets off by itself
def clock(F): u=np.maximum(np.asarray(F,float)-A.WALK,0); return np.minimum(_i0+60*RATE*np.where(u<.8,u*u/1.6,u-.4),NW-2)
def wi(F): i=clock(F); a=int(i); k=float(i-a); return a,k
def roady(F):
    """how far away he is"""
    a,k=wi(F); y=A.SPY-.20+(WX_[a,1]*(1-k)+WX_[a+1,1]*k)-WX_[_i0,1]
    return y
STILL=A.GONE+.05                                                                        # he never changes place and never stops: one long slow walk
LPW=1.45; NEARE=.10; TIPW=LPW-NEARE                                                      # on the road the pole is held at its very end; so long it is
def lean_(D,F,go,surge=0.):
    """he pulls something heavy with one hand and does not hurry: nearly upright, that shoulder a little lower and behind, a small bow at every tug"""
    spine_(D,(0,1,0),-.045*go,(.10,.25,.30,.35,.0,.0)); spine_(D,(0,0,1),-.075*go-.03*surge,(.12,.25,.32,.31,0,-.8)); spine_(D,(1,0,0),.045*go+.025*surge,(.22,.25,.28,.25,-.4,-.4)); return D
def road_i(F):
    """which picture of the recorded walk, and how far he is walking (0..1)"""
    Fw=min(F,STILL); a,k=wi(Fw); return a,k,float(ease(F,A.WALK+.3,1.4))
def body_road(F,sg=None):
    a,k,go=road_i(F); D=mix(WD_[a],WD_[a+1],k); y=roady(min(F,STILL)); x=A.XM+.50*float(ss_(np.array(A.SPY-y),0,30.))+WX_[a,0]*(1-k)+WX_[a+1,0]*k; z=WX_[a,2]*(1-k)+WX_[a+1,2]*k; st=1-go; root=np.array([x,y,z]); P0=fk(D,root); an={s:P0[IX['foot_'+s]].copy() for s in SD}; Rf={s:D[IX['foot_'+s]].copy() for s in SD}; lk=WK_[a]*(1-k)+WK_[a+1]*k
    for j_,s in enumerate(SD): an[s]+=np.array([lk[j_,0]+g_(s)*.032*go,lk[j_,1],0])                                       # a carrying foot stays where it stands; the feet a hand apart
    lean_(D,F,go,surge(F) if sg is None else sg); spine_(D,(0,1,0),.012*math.sin(F*1.3)*st); spine_(D,(1,0,0),.014*math.sin(F*1.9)*st)
    k=ease(F,A.GONE-1.0,.9)*(F<A.GONE+.2)
    if k>0: turnhead(D,0.,-.26*k,.05*k)                                                                                  # right in front of the car, still walking: his head comes up
    root[2]-=.006*go; P=fk(D,root)
    for s in SD: legik(D,P,s,an[s],D[IX['thigh_'+s]]@np.array([0,-1.,0]),Rf[s])          # the legs are the recorded ones
    return D,P
def _pre():
    """the pole is heavy: it slides behind him nearly evenly, the arm that pulls it gets a little longer and shorter with every step -> fist, end of the pole, how far the arm is pulled back, its speed over the road"""
    T=np.arange(A.SPAWN-1,A.GONE+.3,1/60); go=np.array([road_i(F)[2] for F in T]); Y=-np.array([roady(min(F,STILL)) for F in T]); v=np.gradient(smooth(Y[:,None],9)[:,0],1/60); g=np.hanning(97); g/=g.sum(); m=np.convolve(np.pad(v,(48,48),'edge'),g,'valid'); u=np.clip(m+.25*(v-m),0,None)
    w=np.cumsum(v-u)/60; w-=np.convolve(np.pad(w,(120,120),'edge'),np.ones(241)/241,'valid'); AA=.09+.10*go+np.clip(1.6*w,-.05,.05)*go; AA=smooth(AA[:,None],7)[:,0]; sg=np.clip((AA-.14)/.10,0,1)*go; o=[]
    for i,F in enumerate(T):
        D,P=body_road(F,float(sg[i])); sh=P[IX['upperarm_r']]; b=AA[i]; ph=math.radians(23+2.5*noise(F,.11,7)); h=np.array([-math.sin(ph),math.cos(ph)]); La=.700+.012*np.clip((b-.12)/.12,0,1); sd=.075; c=np.array([sh[0]-sd,sh[1]+b,0]); q=c[:2]-sh[:2]; c[2]=max(.52,sh[2]-math.sqrt(La**2-float(q@q))); l=math.sqrt(TIPW**2-(c[2]-.022)**2); o.append([*c,*(c[:2]+h*l),b,sg[i]])
    o=np.array(o); o[:,3]=smooth(o[:,3:4],31)[:,0]; o[:,0]=smooth(o[:,0:1],9)[:,0]
    return T,o
def surge(F): return float(np.interp(F,_PT,_PO[:,6]))
_PT,_PO=_pre(); _PV=np.linalg.norm(np.gradient(_PO[:,3:5],1/60,axis=0),axis=1)
def pole_road(F,off=np.zeros(3),Fs=None):
    """the pole while it is dragged: fist, direction to its far end"""
    q=np.array([np.interp(F,_PT,_PO[:,i]) for i in range(5)]); v=tipspeed(F); Fs=F if Fs is None else Fs; r=min(1,v/.5); hop=.004*abs(noise(Fs,5.,3))*r; tip=np.array([q[3]+.003*noise(Fs,3.,1)*r,q[4],.022+hop])+off; c=q[:3]+off; return c,nz(tip-c)
def road(F):
    D,P=body_road(F); c,d=pole_road(F); H={}; H['r']=(*hold(D,P,'r',c,d,-1,(-.35,.9,.1)),'rod'); w=P[IX['hand_l']]; f=nz(w-P[IX['lowerarm_l']]); n=nz(np.cross(f,[0,1.,0])); H['l']=(w.copy(),f,nz(-n+f*(n@f)),'rest')
    return dict(D=D,P=P,H=H,wide=1,pipe=(c-d*NEARE,c+d*TIPW),rod={'r':(c,d,-1,1.)})
def tipspeed(F): return float(np.interp(F,_PT,_PV))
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
    """on hands and knees on the bonnet: he comes a little closer, his head turns to one side"""
    q=F-A.LAND; n=ease(F,A.LAND+.45,.7); hip=np.array([-.25,2.04-.03*n,1.41+.01*math.sin(q*3.)]); v=nz(np.array([-.03,-.94-.02*n,.32-.03*n])+jj(F,.010,1.2,4)); an=math.atan2(-v[1],v[2]); D=np.repeat(np.eye(3)[None],len(BO),0)
    for b,k in (('pelvis',.80),('spine_01',.92),('spine_02',1.04),('spine_03',1.10),('neck_01',.72)): D[IX[b]]=rot((1,0,0),an*k)
    for s in SD:
        for b in ('clavicle_','upperarm_','lowerarm_','hand_'): D[IX[b+s]]=D[IX['spine_03']]
    D[IX['Head']]=rot((0,1,0),.10*math.sin(F*1.7)+.16+.16*n)@rot((1,0,0),.24-.06*n); d=nz(np.array([.88,-.44,.045])); return D,hip,np.array([-.560,1.50,bonnet(1.50)+.056])-d*.13,d
_PG=np.array([.015,1.385,bonnet(1.385)+.004]); _PY=nz(np.array([-.10,-.99,.05])); _PZ=np.array([0,-.06,-1.]); _PZ=nz(_PZ-_PY*(_PZ@_PY)); PALM=(_PG-_PY*.088-_PZ*.034,_PY,_PZ); _p1=np.array([.0,1.700,bonnet(1.70)+.004]); PAL1=_p1-_PY*.088-_PZ*.034
def blend(a,b,k): return mix(a[0],b[0],k),a[1]*(1-k)+b[1]*k,a[2]*(1-k)+b[2]*k,nz(a[3]*(1-k)+b[3]*k+.35*math.sin(A.pi*k)*(np.array([-.3,.1,3.]) if a[3][0]>.5 else np.array([-1.,0,.2])*(a[3]@b[3]<.2)))
# ---- after the third blow: he stays folded over it, straightens, throws the steel away, comes in slowly on his hands, and stops: face to face. Nobody moves. Then both at once ----
T3=A.HIT3; TH=A.THROW; G0=A.GRABF
_B=[(T3+.10,(-.24,2.08,1.330),(-.23,1.62,1.680),0.),(T3+.50,(-.22,2.05,1.330),(-.24,1.57,1.665),.03),(TH-.24,(-.19,2.00,1.395),(-.13,1.83,1.985),-.50),(TH-.06,(-.19,1.98,1.400),(-.17,1.78,1.980),-.05),(TH+.07,(-.195,1.95,1.390),(-.25,1.73,1.960),.42),(TH+.55,(-.20,1.88,1.345),(-.22,1.57,1.870),.10),(A.GLV1,(-.20,1.70,1.265),(-.17,1.23,1.555),-.20),(A.GLV2,(-.21,1.60,1.240),(-.26,1.075,1.420),.17),
 (131.25,(-.20,1.475,1.225),(-.235,.925,1.275),-.09),(132.15,(-.20,1.385,1.215),(-.262,.815,1.188),.05),(A.WHL,(-.20,1.365,1.212),(-.272,.795,1.180),.10),(133.6,(-.20,1.36,1.212),(-.268,.790,1.178),.06),(134.9,(-.20,1.35,1.212),(-.262,.780,1.176),-.03),(136.5,(-.20,1.315,1.208),(-.285,.735,1.158),-.08),(G0-.42,(-.20,1.315,1.210),(-.285,.735,1.160),-.06),(G0-.15,(-.20,1.350,1.222),(-.280,.800,1.196),.10),(G0+.02,(-.20,1.250,1.212),(-.285,.665,1.132),-.02),(G0+.12,(-.20,1.225,1.208),(-.290,.615,1.112),-.07),(139.1,(-.20,1.24,1.208),(-.285,.655,1.126),.08),(A.CUT+.6,(-.20,1.22,1.206),(-.29,.640,1.124),-.06)]
_hip,_nk,_yw=_T([(b[0],b[1]) for b in _B]),_T([(b[0],b[2]) for b in _B]),_T([(b[0],b[3]) for b in _B])
# his head: turn (+ to his left), nod (+ down), tilt. It hangs, comes up when he throws, stays on Daniel, tilts, and goes past him to the back seat
HD=_T([(T3+.10,(0,.10,.0)),(T3+.42,(.02,.16,.04)),(T3+.80,(.0,-.16,.10)),(TH-.10,(.18,-.02,.05)),(TH+.16,(-.32,.02,-.06)),(TH+.80,(-.02,.0,.06)),(A.GLV1,(.03,.02,-.05)),(131.2,(-.05,-.02,.12)),(132.2,(.0,-.03,.10)),(A.CLICK-.05,(.0,-.03,.12)),(A.CLICK+.75,(.02,-.03,.34)),(134.45,(.02,-.03,.36)),(135.3,(-.24,-.10,.12)),(136.3,(-.20,-.09,.06)),(136.75,(.0,-.03,-.20)),(G0-.2,(.02,-.04,-.26)),(G0,(.0,-.10,-.05)),(138.5,(.10,-.06,.18)),(139.1,(-.12,-.10,-.16)),(A.CUT,(.10,-.10,.14))])
def tear(F,d=0.):
    """how hard he tears just now, with the side that pulls: + his left shoulder goes back, - his right one"""
    return sum((-.45 if i%2 else -1)*k*float(ease(F-d,a,.13)*(1-ease(F-d,a+.22,.40))) for i,(a,k) in enumerate(A.HV))
def brace(F): return sum(k*math.exp(-((F-a+.055)/.055)**2) for a,k in A.HV)
def body_in(F):
    h=A.heave(F-A.X0); ts=tear(F); hl=A.heave(F-.075-A.X0); bc=brace(F); br=math.sin(F*2.35)*(.35+.65*ease(F,T3+.2,.4)); hip=_hip(F)+np.array([.010*ts,.052*h-.012*bc,.010*h])+jj(F,.004,.9,3); nk=_nk(F)+np.array([.034*ts,.092*h-.034*bc,.034*h-.012*bc])+jj(F,.006,1.1,1)+np.array([0,.002,.009])*br; v=nz(nk-hip); an=math.atan2(-v[1],v[2]); D=np.repeat(np.eye(3)[None],len(BO),0); k=ease(F,TH+.3,1.4)
    for b,q in (('pelvis',.80),('spine_01',.93),('spine_02',1.04),('spine_03',1.04-.03*k),('neck_01',.70-.12*k)): D[IX[b]]=rot((1,0,0),an*q)
    D[IX['Head']]=rot((1,0,0),an*(.30-.10*k)+.04); y=float(_yw(F))+.20*ts; Tw=rot(v,y); T2=rot(v,y*.5)
    for b,T_ in (('spine_01',T2),('spine_02',Tw),('spine_03',Tw)): D[IX[b]]=T_@D[IX[b]]
    for s in SD:
        for b in ('clavicle_','upperarm_','lowerarm_','hand_'): D[IX[b+s]]=D[IX['spine_03']]
    a=HD(F); turnhead(D,a[0]+.03*noise(F,.7,8)-.24*ts,a[1]+.34*(h-hl)-.10*hl+.10*bc+.012*br,a[2]+.03*noise(F,.6,4)+.15*tear(F,.08)); P0=fk(D,hip); return D,hip+(nk-P0[IX['neck_01']])*.92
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
        a=perch(F); b=swing(0,F); k=ease(F,A.LAND+.86,.86); s_=blend(a,b,k) if k<1 else b; q=max(0.,F-A.LAND); w=np.array([.035*math.sin(q*6.),.02*math.sin(q*5.+1),-.05*math.exp(-q/.30)])*math.exp(-q/.8); s_=(s_[0],s_[1]+w,s_[2]+w,s_[3])          # his knees give a little when the car swings under him
    elif F<A.HIT2+.90: k=ease(F,A.HIT1+.35,1.25); s_=blend(swing(0,F),swing(1,F),k) if k<1 else swing(1,F)
    elif F<A.HIT3+.10: k=ease(F,A.HIT2+.90,1.75); s_=blend(swing(1,F),swing(2,F),k) if k<1 else swing(2,F); by=math.sin(A.pi*float(np.clip((F-A.HIT2-.7)/2.0,0,1)))**2; s_=(s_[0],s_[1]+by*np.array([.035*math.sin(F*2.1),.02*math.sin(F*1.3),.014*math.sin(F*3.4)]),s_[2]+by*np.array([.035*math.sin(F*2.1),0,.022*math.sin(F*3.4)]),s_[3])                         # he takes his time, heavy
    else: s_=None
    if s_ is not None:
        D,r,c,d=s_; d=above(c,d,TM); D=D.copy(); r=r+jj(F,.006,1.3,2); im=sum(math.exp(-((F-h-.05)/.09)**2) for h in (A.HIT1,A.HIT2)); turnhead(D,.05*noise(F,.7,4),-.18+.16*im,.10*noise(F,.5,2)); P=fk(D,r)
        for s in SD: legs_kneel(D,P,s,ROOT[0])
        H['r']=(*hold(D,P,'r',c+d*.13,d,1,(-.9,.1,-.4)),'rod'); Pq=P.copy(); Dq=D.copy(); H['l']=(*hold(D,P,'l',c-d*.13,d,1,(.9,.1,-.4)),'rod'); kp=ease(F,A.LAND+.92,.50); rod={'r':(c+d*.13,d,1,1.),'l':(c-d*.13,d,1,kp**2 if F<A.HIT1-.4 else 1.)}
        if F<A.HIT1-.4 and kp<1:
            p,y,z,_=H['l']
            for b_ in ('clavicle_l','upperarm_l','lowerarm_l','hand_l'): P[IX[b_]]=Pq[IX[b_]]; D[IX[b_]]=Dq[IX[b_]]      # (the first try must not move his shoulder)
            p=PALM[0]*(1-kp)+p*kp+np.array([.02,0,.10])*math.sin(A.pi*kp); y=nz(PALM[1]*(1-kp)+y*kp); z=PALM[2]*(1-kp)+z*kp; ik(D,P,'l',p,(.9,.45,-.25)); H['l']=(P[IX['hand_l']].copy(),y,z,fmix('flat','rod',ease(F,A.LAND+1.16,.24)))
        lo=CLR-(.014 if 0<=F-A.HIT2<STUCK+.12 else 0.); c=c+NG*max(0.,lo-.004-sdg(c+d*TM)); return dict(D=D,P=P,H=H,pipe=(c-d*BK,c+d*TM),rod=rod)
    return attack(F)
def legs_kneel(D,P,s,base=None):
    g=g_(s); h=P[IX['thigh_'+s]]; b=h if base is None else np.array([base[0]+g*.117,base[1],0]); an=np.array([b[0]+g*.05,max(b[1]+.02,1.75)+.26,1.00]); an[2]=.93+.055*float(np.clip((2.02-b[1])/.16,0,1)); legik(D,P,s,an,(g*.12,-1.,-.25),rot((1,0,0),1.15))
FRONT=[(115.0,0,0)]
# ---- onto the car: the end of the slow walk, both hands on the metal, a boot on the bumper, he sinks, pushes off, and his whole weight comes down on the bonnet. The movement of back and legs is recorded (a man on a ledge, c81_15, played backwards) ----
_KD,_KH,_=clip('c81_15'); _KD=Zt(math.pi/2)[None,None]@_KD
TO=116.40; HND=116.88; BMP=117.03; UP=A.LAND+.55                                        # his right boot leaves the road for the last time; hands on the metal; boot on the bumper
def _toeoff():
    T=np.arange(97.,100.6,1/60); w=np.array([np.interp(clock(F),np.arange(NW),WW_[:,1].sum(1)) for F in T]); q=[T[i] for i in range(1,len(T)-20) if w[i]<.15<=w[i-1] and w[i:i+20].max()<.3]; return min(q,key=lambda x:abs(x-98.7))
FW0=_toeoff(); FW=lambda F:FW0+F-TO; _sl=body_road(FW0)[1]; _FD=np.array([-.20-_sl[IX['foot_l']][0],3.14-_sl[IX['foot_l']][1],0]); LF0=_sl[IX['foot_l']]+_FD
_KR=PC([TO,116.62,HND,117.10,117.30,117.48,117.64,117.80,A.LAND,A.LAND+.40],[15.60,15.10,14.62,14.20,13.92,13.50,13.20,12.98,12.80,12.66])
_RY=PC([TO-.1,TO+.12,116.70,HND,117.10,117.28,117.44,117.60,117.78,A.LAND,A.LAND+.12,A.LAND+.36,UP+.1],[3.40,3.28,3.17,3.02,2.94,2.92,2.80,2.59,2.36,2.22,2.17,2.10,2.06])      # his hips: how far away ...
_RZ=PC([TO,116.70,HND,117.10,117.27,117.42,117.58,117.74,117.86,A.LAND,A.LAND+.11,A.LAND+.36,UP+.1],[1.01,1.00,.965,.905,.880,1.03,1.27,1.465,1.500,1.445,1.355,1.405,1.41])                                  # ... and how high: sinks, shoots up, falls on his knees, gives way, comes up again
def krec(F):
    r=float(_KR(np.clip(F,TO,A.LAND+.40)))*60; a=int(r); k=r-a; D=mix(_KD[a],_KD[a+1],k); return D
def tilt_(D,P,k,to):
    """turns the whole trunk round the hips towards a direction (hips to neck)"""
    v=nz(P[IX['neck_01']]-P[0]); R=turn(v,nz(v*(1-k)+nz(np.array(to,float))*k)); 
    for b in BO:
        if not b.startswith(('thigh','calf','foot','ball')): D[IX[b]]=R@D[IX[b]]
    return D
_TD=_T([(TO,(-.04,-.30,.95)),(116.70,(-.05,-.50,.86)),(HND,(-.04,-.76,.65)),(117.10,(-.03,-.86,.50)),(117.28,(-.02,-.88,.46)),(117.46,(.0,-.80,.60)),(117.64,(.01,-.76,.65)),(117.82,(.0,-.86,.51)),(A.LAND,(-.03,-.93,.36)),(A.LAND+.12,(-.04,-.96,.27)),(A.LAND+.40,(-.03,-.95,.30)),(UP+.1,(-.03,-.94,.32))])
def onto(F):
    kw=ease(F,TO+.02,.34); H={}
    if F<HND+.05: Dw,Pw=body_road(min(FW(F),STILL-1.0)); Pw=Pw+_FD
    if F>TO:
        D=krec(F); an=float(np.degrees(math.atan2(*(fk(D,np.zeros(3))[IX['thigh_l']]-fk(D,np.zeros(3))[IX['thigh_r']])[[1,0]]))); D=Zt(-math.radians(an)*.75)[None]@D; hip=np.array([-.20-.05*float(ease(F,117.3,.6)),float(_RY(F)),float(_RZ(F))]); D=tilt_(D,fk(D,hip),.92,_TD(F))
    else: D=Dw; hip=Pw[0]
    if kw<1 and F>TO: D=mix(Dw,D,kw); hip=Pw[0]*(1-kw)+hip*kw
    q=max(0.,F-A.LAND); look=ease(F,TO+.05,.5); hd=rot((0,1,0),.10*math.sin(F*1.7)+.16*ease(F,A.LAND+.2,.5))@rot((1,0,0),.34-.10*ease(F,117.3,.4)+.42*math.exp(-q/.10)*(q>0)*(1-math.exp(-q/.03))); D=D.copy()
    D[IX['Head']]=mix(D[IX['Head']][None],hd[None],.85*look)[0]; D[IX['neck_01']]=mix(D[IX['neck_01']][None],D[IX['Head']][None],.45*look)[0]; P=fk(D,hip)
    # ---- the boots: left on the road until the push is over, right one on the bumper
    aw={s:(Pw[IX['foot_'+s]] if kw<1 else None) for s in SD}; kn={s:np.array([hip[0]+g_(s)*.167,2.500,.955]) for s in SD}
    l0=LF0+np.array([0,-.10,.10])*ease(F,117.02,.28); kl=ease(F,117.30,A.LAND-117.30-.01); L=(aw['l'] if F<TO+.05 else l0)*(1-kl)+kn['l']*kl+np.array([.06,.05,.16])*math.sin(A.pi*kl)
    r0=LF0*0+_sl[IX['foot_r']]+_FD; bm=np.array([-.42,2.50,.575]); kr=ease(F,TO,BMP-TO); ku=ease(F,117.66,A.LAND-117.66-.01); R_=(aw['r'] if F<=TO else r0)*(1-kr)+bm*kr+np.array([-.03,.03,.16])*math.sin(A.pi*kr); R_=R_*(1-ku)+kn['r']*ku+np.array([-.03,.09,.06])*math.sin(A.pi*ku)
    for s,a_,k_ in (('l',L,kl),('r',R_,ku)):
        g=g_(s); f0=Dw[IX['foot_'+s]] if F<=TO else mix(Dw[IX['foot_'+s]][None],np.eye(3)[None],kw)[0] if kw<1 else np.eye(3); f1=rot((1,0,0),-.45) if s=='l' else np.eye(3); kf=ease(F,117.02,.28) if s=='l' else 1.; Rf=mix(mix(f0[None],f1[None],kf),rot((1,0,0),1.15)[None],k_)[0]; legik(D,P,s,a_,(g*(.10+.25*math.sin(A.pi*k_)),-1.,-.10-.15*k_),Rf)
    # ---- the pole: comes along the road, stands in the wet while his fist lies on the metal, flies with him, falls across the bonnet
    c0,d0=pole_road(min(FW(F),STILL-1.0),_FD); k=ease(F,TO+.10,HND+.04-TO-.10); b1=np.array([-.560,2.235,bonnet(2.235)+.058]); b2=np.array([-.560,1.700,bonnet(1.70)+.056]); c=c0*(1-k)+b1*k+np.array([-.04,.0,.13])*math.sin(A.pi*k); u=ease(F,117.58,A.LAND+.01-117.58); c=c*(1-u)+b2*u+np.array([-.10,0,.24])*math.sin(A.pi*u)
    dg_=nz(np.array([-.52,.60,-.70])); d=nz(d0*(1-k)+dg_*k); 
    if True: s_=c+d*TIPW; d=nz(np.array([*(s_-c)[:2],0])*1.+np.array([0,0,-(c[2]-.022)/max(.2,math.sqrt(max(.05,TIPW**2-(c[2]-.022)**2)))*np.linalg.norm((s_-c)[:2])]))
    d2=nz(np.array([-.88,.44,-.045])); u2=ease(F,117.52,A.LAND+.03-117.52); d=nz(d*(1-u2)+d2*u2+np.array([-.2,0,.30])*math.sin(A.pi*u2)); q_=F-A.LAND-.03; d=nz(d+np.array([0,0,.05*math.exp(-q_/.12)*abs(math.sin(q_*22))])) if q_>0 else d
    w_=np.array([noise(F,21.,4),noise(F,19.,5),0])*.006*math.exp(-q/.10)*(q>0); c=c+w_; ph=nz(np.array([-.35,.9,.1])*(1-k)+np.array([-.75,.45,.30])*k)
    H['r']=(*hold(D,P,'r',c,d,-1,ph),'rod')
    # ---- the free hand: comes down flat, holds him, leaves the metal when he flies, comes down again
    if F<HND+.05: Dq,Pq=Dw,Pw; w0=Pq[IX['hand_l']]; f0=nz(w0-Pq[IX['lowerarm_l']]); n=nz(np.cross(f0,[0,1.,0])); z0=nz(-n+f0*(n@f0))
    else: w0=np.array([.2,2.8,.9]); f0=np.array([0,-.5,-.86]); z0=np.array([-.9,0,-.2])
    yb=nz(np.array([-.14,-.985,-.10])); zb=np.array([0,-.12,-.99]); p1,yb,zb=palmat((-.005,2.205,bonnet(2.205)+.004),yb,zb); p2,y2,z2=PALM; k=ease(F,TO+.06,HND-TO-.06); p=w0*(1-k)+p1*k+np.array([.03,-.02,.17])*math.sin(A.pi*k); u=ease(F,117.60,A.LAND-.01-117.60); p=p*(1-u)+PAL1*u+np.array([.05,0,.20])*math.sin(A.pi*u); v=ease(F,A.LAND+.22,.26); p=p*(1-v)+p2*v+np.array([.02,0,.07])*math.sin(A.pi*v); y=nz(nz(f0*(1-k)+yb*k)*(1-u)+y2*u); z=(z0*(1-k)+zb*k)*(1-u)+z2*u; z=nz(z-y*(z@y))
    ik(D,P,'l',p,nz(np.array([.35,.9,.1])*(1-k)+np.array([.75,.40,.30])*k)); fl=max(k*(1-math.sin(A.pi*u)),u)*(1-.6*math.sin(A.pi*v)); H['l']=(P[IX['hand_l']].copy(),y,z,fmix('rest','flat',fl))
    s_=dict(D=D,P=P,H=H,wide=1,pipe=(c+d*TIPW,c-d*NEARE),rod={'r':(c,d,-1,1.)})
    return s_
def tipspeed_front(F): return tipspeed(FW(F)) if F<TO+.1 else 0.
def settle(F):
    """after the fall on his knees: melts into the posture before the first blow"""
    a=onto(F); k=ease(F,A.LAND+.14,UP-A.LAND-.14)
    if k<=0: return a
    b=hits(F); m=lambda x,y:np.asarray(x)*(1-k)+np.asarray(y)*k; H={}
    for s in SD: p,q=a['H'][s],b['H'][s]; y=nz(m(p[1],q[1])); z=m(p[2],q[2]); H[s]=(m(p[0],q[0]),y,nz(z-y*(z@y)),m(FP(p[3]),FP(q[3])))
    (c0,d0,_,_),(c1,d1,_,_)=a['rod']['r'],b['rod']['r']; up=np.array([0,0,.05])*math.sin(A.pi*k)**2; P=m(a['P'],b['P']); return dict(D=mix(a['D'],b['D'],k),P=P,H=H,wide=1,pipe=tuple(m(x,y)+up for x,y in zip(a['pipe'],b['pipe'])),rod={'r':(m(c0,c1)+up,nz(m(-np.asarray(d0),d1)),1,1.)})
def one(F):
    """the one on the road, or None"""
    if F<A.SPAWN or A.GONE<=F<FRONT[0][0]: return None
    return road(F) if F<A.GONE else settle(F) if F<UP else hits(F)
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
