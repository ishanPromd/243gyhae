"""the two who are not friends, as numbers: how every bone, hand and the steel pipe stands at every moment. F = film seconds (see act9). No Blender."""
from dress import *; import act9 as A; from act9 import ease,noise,rad
from scipy.interpolate import PchipInterpolator as PC
LP=1.15; RP_=.021; TIP=LP-.10; TM=.92; BK=LP-TM                                                            # the pipe: length, radius, from the fist to its far end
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
    for _ in range(it): f=nz(c-P[e]); y,z=handframe(d,f,thumb,g); ik(D,P,s,c-y*.088-z*.030,pole)
    return P[w].copy(),y,z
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
RATE=1.25
_gap=np.linalg.norm(fk(WD_,WX_)[:,IX['foot_l']]-fk(WD_,WX_)[:,IX['foot_r']],axis=1); _i0=int(np.argmin(_gap[30:300]))+30     # he starts from where his feet stand together
def clock(F): u=np.maximum(np.asarray(F,float)-A.WALK,0); return np.minimum(_i0+60*RATE*np.where(u<.8,u*u/1.6,u-.4),NW-2)
def wi(F): i=clock(F); a=int(i); k=float(i-a); return a,k
def roady(F):
    """how far away he is"""
    a,k=wi(F); y=A.SPY+(WX_[a,1]*(1-k)+WX_[a+1,1]*k)-WX_[_i0,1]
    for q,Y in A.JUMP:
        if F>=q: a0,k0=wi(q); y=Y+(WX_[a,1]*(1-k)+WX_[a+1,1]*k)-(WX_[a0,1]*(1-k0)+WX_[a0+1,1]*k0)
    return y
STILL=A.JUMP[-1][0]
def body_road(F):
    Fw=min(F,STILL+.02); a,k=wi(Fw); D=mix(WD_[a],WD_[a+1],k); y=roady(Fw); x=A.XM+.50*float(ss_(np.array(A.SPY-y),0,30.))+WX_[a,0]*(1-k)+WX_[a+1,0]*k; z=WX_[a,2]*(1-k)+WX_[a+1,2]*k
    st=1-ease(F,A.WALK,.8) if F<A.WALK+1 else ease(F,STILL,.3) if F>STILL else 0.
    spine_(D,(0,1,0),-.10+.02*math.sin(F*1.3)*st); spine_(D,(1,0,0),(.03*math.sin(F*1.9))*st-.04)                         # the weight pulls his right shoulder down
    if F>STILL-.01: turnhead(D,0.,-.42,.22)                                                 # right in front of the car: his head comes up, to one side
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
    H['r']=(*hold(D,P,'r',q[:3],d,-1,(-.5,.8,.1)),1.); w=P[IX['hand_l']]; f=nz(w-P[IX['lowerarm_l']]); n=nz(np.cross(f,[0,1.,0])); H['l']=(w.copy(),f,nz(-n+f*(n@f)),.35)
    return dict(D=D,P=P,H=H,wide=1,pipe=(q[:3]-d*(LP-TIP),q[:3]+d*TIP))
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
DIRC=nz(np.array([-.05,-.95,-.27]))                                                     # direction of the pipe at that moment (from the fists to its end)
def cl(i,off=0): a=int(np.clip(i,0,len(CD)-2)); k=float(np.clip(i-a,0,1)); return mix(CD[a],CD[a+1],k),CC[a]*(1-k)+CC[a+1]*k
ROOT=[C_-DIRC*TM-CC[t] for C_,t in zip(CON,(TC[0],TC[1],TC[1]))]                     # his hips stand where the blow meets the glass
# the pipe during a blow: seconds before the contact -> direction
PD=[(-1.10,(-.62,.30,-.70)),(-.80,(-.80,.30,-.10)),(-.55,(-.45,.55,.62)),(-.33,(-.10,.88,.46)),(-.20,(-.02,.80,.60)),(-.11,(0,.42,.91)),(-.05,(-.02,-.25,.97)),(0,tuple(DIRC)),(.12,tuple(DIRC))]
_pd=PC([q[0] for q in PD],np.array([q[1] for q in PD])); pdir=lambda u:nz(_pd(np.clip(u,-1.10,.12)))
def swing(n,F):
    """blow n (0,1,2) at film second F -> posture, middle of the fists, pipe"""
    T0=(A.HIT1,A.HIT2,A.HIT3)[n]; u=F-T0; tc=TC[0] if n==0 else TC[1]; w=u if u<0 else 0.; D,c=cl(tc+60*w); c=c+ROOT[n]; d=pdir(w); q=max(u,0.)
    if u>0 and n<2: b=math.sin(A.pi*min(1,q/.42))*math.exp(-q/.30); c=c+NG*.13*b+np.array([0,.05,0])*b; d=nz(d+np.array([0,.06,.20])*b)            # the glass holds: steel springs back
    s_=sdg(c+d*TM); low=CLR-(.018 if n==2 and u>0 else 0.); c=c+NG*max(0.,low-s_); return D,ROOT[n],c,d                                                                # never behind the glass
def crouch(F):
    """how he lands: folded, one fist and the pipe on the metal"""
    D,c=cl(TC[1]+17); r=ROOT[0]+np.array([0,.10,-.06]); return D,r,c+r+np.array([-.02,.05,-.12]),nz(np.array([-.35,-.90,-.02]))
def perch(F):
    """the first thing the light shows: he kneels on the bonnet, his face almost at the glass, one glove flat on it"""
    q=F-A.LAND; n=ease(F,A.LAND+.55,.55); hip=np.array([-.17,1.66,1.24])+np.array([.02*math.sin(q*5.),0,-.05*math.exp(-q/.30)*math.cos(q*7.)]); nk=np.array([-.300,1.13-.09*n,1.235-.03*n])+jj(F,.006,1.6,4); v=nz(nk-hip); an=math.atan2(-v[1],v[2]); D=np.repeat(np.eye(3)[None],len(BO),0)
    for b,k in (('pelvis',.72),('spine_01',.86),('spine_02',1.0),('spine_03',1.10),('neck_01',.70)): D[IX[b]]=rot((1,0,0),an*k)
    for s in SD:
        for b in ('clavicle_','upperarm_','lowerarm_','hand_'): D[IX[b+s]]=D[IX['spine_03']]
    D[IX['Head']]=rot((1,0,0),.30); turnhead(D,.10-.22*n,-.05,-.12+.42*n); hip=hip+(nk-fk(D,hip)[IX['neck_01']]); return D,hip,np.array([-.60,1.20,1.17]),nz(np.array([-.86,.40,.10]))
_PG=np.array([.030,.700,glassz(.700)])+NG*.012; _PY=nz(np.array([.06,-.90,.402])); PALM=(_PG-_PY*.095+NG*.028,_PY,-NG)
def blend(a,b,k): return mix(a[0],b[0],k),a[1]*(1-k)+b[1]*k,a[2]*(1-k)+b[2]*k,nz(a[3]*(1-k)+b[3]*k+.35*math.sin(A.pi*k)*np.array([-1.,0,.2])*(a[3]@b[3]<.2))
# ---- after the third blow: the steel flies away, and he comes in with both hands, at once ----
_T=lambda K,f=1:PC([k[0] for k in K],np.array([k[1] for k in K],float))
T3=A.HIT3; _B=[(T3+.10,(-.20,1.86,1.28),(-.24,1.42,1.50),.0),(A.THROW-.12,(-.20,1.82,1.27),(-.20,1.38,1.50),-.30),(A.THROW+.04,(-.20,1.76,1.29),(-.28,1.30,1.46),.38),(A.SN1,(-.20,1.60,1.345),(-.22,1.105,1.310),-.22),(A.SN2,(-.20,1.40,1.385),(-.22,.885,1.195),-.16),(A.GRR,(-.20,1.335,1.388),(-.24,.82,1.165),.12),
 (129.5,(-.20,1.28,1.388),(-.255,.765,1.145),.05),(130.4,(-.20,1.25,1.388),(-.26,.730,1.138),-.10),(131.5,(-.20,1.225,1.386),(-.262,.705,1.133),.10),(132.8,(-.20,1.20,1.384),(-.268,.680,1.130),-.12),(134.2,(-.20,1.185,1.382),(-.270,.665,1.128),.08),(135.4,(-.20,1.17,1.380),(-.275,.645,1.126),-.10),(136.9,(-.20,1.15,1.378),(-.28,.625,1.125),.12),(A.CUT+.6,(-.20,1.14,1.376),(-.28,.615,1.125),-.05)]
_B=[(a_,h_,(n_[0],n_[1]+float(np.interp(a_,[A.THROW,A.GRR,134.2,137.],[0,.065,.072,.085])),n_[2]-float(np.interp(a_,[A.THROW,A.GRR],[0,.060]))),y_) for a_,h_,n_,y_ in _B]          # the top of his hood goes in under the edge of the roof
_hip,_nk,_yw=_T([(b[0],b[1]) for b in _B]),_T([(b[0],b[2]) for b in _B]),_T([(b[0],b[3]) for b in _B])
def body_in(F):
    h=A.heave(F-A.X0); hip=_hip(F)+np.array([0,.030,.004])*h+jj(F,.005,2.,3); nk=_nk(F)+np.array([.010*math.sin(F*5.3),.050,.022])*h+jj(F,.011,2.3,1); v=nz(nk-hip); an=math.atan2(-v[1],v[2]); D=np.repeat(np.eye(3)[None],len(BO),0); k=ease(F,A.THROW,.6)
    for b,q in (('pelvis',.72),('spine_01',.86),('spine_02',1.0),('spine_03',1.10),('neck_01',.70)): D[IX[b]]=rot((1,0,0),an*q)
    D[IX['Head']]=rot((1,0,0),.28+.34*k); Tw=rot(v,float(_yw(F))+.16*h*math.sin(F*2.1))
    for b in ('spine_02','spine_03'): D[IX[b]]=Tw@D[IX[b]]
    for s in SD:
        for b in ('clavicle_','upperarm_','lowerarm_','hand_'): D[IX[b+s]]=D[IX['spine_03']]
    turnhead(D,.14*math.sin(F*1.9)+.05*noise(F,1.1,8),-.10-.16*h,.22*math.sin(F*1.15+.6)+.10*noise(F,.8,4)); P0=fk(D,hip); return D,hip+(nk-P0[IX['neck_01']])*.92
def jhold(F,s):
    """where his fist (s) holds the jacket: the cloth, his wrist, fingers, palm"""
    q=1. if s=='l' else -1.; T=A.torso(F-A.X0)['sh']; up=.062*ease(F,A.HV[3][0]+.62,.26) if s=='l' else .050*ease(F,A.HV[5][0]+.55,.26); C=T+np.array([q*.066,.180,-.060+up]); y=nz((-q*.12,-.86,-.44)); z=np.array([0,-.44,-.90]); return C,C-y*.092-nz(z-y*(z@y))*.030,y,z
def attack(F):
    D1,r1,c1,d1=swing(2,T3+.10); D2,hip=body_in(F); m=ease(F,T3+.10,.34); D=mix(D1,D2,m); P=fk(D,r1*(1-m)+hip*m); H={}; pipe=None
    for s in SD: legs_kneel(D,P,s)
    g0=c1+d1*.13; K=[(T3+.10,g0,d1),(A.THROW-.15,(-.30,1.40,1.66),(-.10,-.22,.97)),(A.THROW-.05,(-.58,1.42,1.62),(-.74,-.05,.67)),(A.THROW,(-.80,1.38,1.54),(-.95,.12,.28)),(A.THROW+.10,(-.98,1.28,1.44),(-1.,.2,-.05))]; hp,hd=_T([(a,b) for a,b,_ in K]),_T([(a,c) for a,_,c in K])
    if F<A.THROW:
        c,d=hp(F),nz(hd(F)); s_=sdg(c+d*(TM-.13)); c=c+NG*max(0.,CLR-s_); H['r']=(*hold(D,P,'r',c,d,1,(-.9,.2,-.3)),1.); pipe=(c-d*(BK+.13),c+d*(TM-.13))
    else:
        q=F-A.THROW; c0,d0=hp(A.THROW),nz(hd(A.THROW)); mid=c0+d0*(TM-.13-BK-.13)/2+np.array([-4.4*q,.25*q,1.35*q-4.905*q*q]); d=rot((0,1.,.15),-5.5*q)@d0
        if F<A.DROP+.03 and mid[2]>.03: pipe=(mid-d*LP/2,mid+d*LP/2)
        C,p1,y1,z1=jhold(F,'r'); W=_T([(A.THROW,hp(A.THROW)-d0*.0),(A.THROW+.10,hp(A.THROW+.10)),(A.THROW+.42,(-.62,1.02,1.40)),(A.GRR-.16,(-.50,.52,1.16)),(A.GRR+.5,(-.50,.40,1.12))]); u=ease(F,A.GRR-.24,.24); p=W(min(F,A.GRR+.5))*(1-u)+p1*u; re=math.exp(-((F-A.HV[5][0]-.62)/.13)**2); p=p+np.array([0,.055,.025])*re+jj(F,.004,3.3,9); f=nz(np.array([-.05,-.95,-.10])); y=nz(f*(1-u)+y1*u); z=np.array([.25,-.10,-.95])*(1-u)+z1*u; k=(.10+.72*ease(F,A.GRR-.03,.09))*(1-.75*re); ik(D,P,'r',p,(-.8,.1,-.45)); H['r']=(P[IX['hand_r']].copy(),y,z,k)
    # the other hand does not wait: over the edge of the glass, a snatch that just misses, the next one has him
    C,p1,y1,z1=jhold(F,'l'); W=_T([(T3+.10,c1-d1*.13),(T3+.22,(-.14,1.38,1.52)),(A.SN1-.22,(-.12,1.02,1.40)),(A.SN1,(-.245,.315,1.075)),(A.SN1+.14,(-.225,.375,1.110)),(A.SN2-.12,(-.27,.30,1.085)),(A.SN2+.6,(-.27,.26,1.05))]); u=ease(F,A.SN2-.14,.16); p=W(min(F,A.SN2+.6))*(1-u)+p1*u; re=math.exp(-((F-A.HV[3][0]-.72)/.13)**2); p=p+np.array([.01,.060,.035])*re+jj(F,.004,3.1,5); f=nz(np.array([-.18,-.96,-.14])); y=nz(f*(1-u)+y1*u); z=np.array([-.25,-.10,-.95])*(1-u)+z1*u; k=1.-.94*ease(F,T3+.10,.10)+.80*ease(F,A.SN1-.03,.07)*(1-ease(F,A.SN1+.10,.12))+.76*ease(F,A.SN2-.02,.08); k=k*(1-.75*re); ik(D,P,'l',p,(.75,.1,-.5)); H['l']=(P[IX['hand_l']].copy(),y,z,min(1.,k)); return dict(D=D,P=P,H=H,pipe=pipe)
late=lambda F,S:S+.12*math.log1p(math.exp(min(60.,(F-S)/.12)))                              # the blow does not begin before S, and begins softly
def hits(F):
    H={}
    if F<A.HIT1+.10:
        a=perch(F); b=swing(0,late(F,A.HIT1-1.05)); k=ease(F,A.LAND+1.08,.72); s_=blend(a,b,k) if k<1 else b; q=max(0.,F-A.LAND); w=np.array([.035*math.sin(q*6.),.02*math.sin(q*5.+1),-.05*math.exp(-q/.30)])*math.exp(-q/.8); s_=(s_[0],s_[1]+w,s_[2]+w,s_[3])          # his knees give a little when the car swings under him
    elif F<A.HIT2+.10: k=ease(F,A.HIT1+.18,1.42); s_=blend(swing(0,F),swing(1,late(F,A.HIT2-1.05)),k) if k<1 else swing(1,late(F,A.HIT2-1.05))
    elif F<A.HIT3+.10: k=ease(F,A.HIT2+.20,2.75); s_=blend(swing(1,F),swing(2,late(F,A.HIT3-1.05)),k) if k<1 else swing(2,late(F,A.HIT3-1.05)); by=math.sin(A.pi*float(np.clip((F-A.HIT2-.30)/2.9,0,1)))**2; s_=(s_[0],s_[1]+by*np.array([.030*math.sin(F*2.1),.02*math.sin(F*1.3),.014*math.sin(F*3.4)]),s_[2]+by*np.array([.030*math.sin(F*2.1),0,.022*math.sin(F*3.4)]),s_[3])                         # he takes his time, heavy breath
    else: s_=None
    if s_ is not None:
        D,r,c,d=s_; D=D.copy(); r=r+jj(F,.006,1.3,2); turnhead(D,.05*noise(F,.7,4),-.18,.10*noise(F,.5,2)); P=fk(D,r)
        for s in SD: legs_kneel(D,P,s)
        H['r']=(*hold(D,P,'r',c+d*.13,d,1,(-.9,.1,-.4)),1.); H['l']=(*hold(D,P,'l',c-d*.13,d,1,(.9,.1,-.4)),1.); kp=ease(F,A.LAND+1.02,.50)
        if F<A.HIT1-.4 and kp<1: p,y,z,_=H['l']; p=PALM[0]*(1-kp)+p*kp+NG*.10*math.sin(A.pi*kp); y=nz(PALM[1]*(1-kp)+y*kp); z=PALM[2]*(1-kp)+z*kp; ik(D,P,'l',p,(.9,.45,-.25)); H['l']=(P[IX['hand_l']].copy(),y,z,.02+.98*kp**2)
        c=c+NG*max(0.,CLR-.018-sdg(c+d*TM)); return dict(D=D,P=P,H=H,pipe=(c-d*BK,c+d*TM))
    return attack(F)
def legs_kneel(D,P,s):
    g=g_(s); h=P[IX['thigh_'+s]]; an=np.array([h[0]+g*.05,max(h[1]+.02,1.75)+.26,1.00]); an[2]=min(1.0,.985); legik(D,P,s,an,(g*.12,-1.,-.25),rot((1,0,0),1.15))
FRONT=[(115.0,4.15,0.),(A.dark(A.NEAR-.1,A.NEAR+.5)[0],2.95,1.)]                               # in the light he stands before the car; one flash later he touches it
def front(F):
    y,ln=next((y,l) for a,y,l in FRONT[::-1] if F>=a); D,P=body_road(STILL+1.2); D=D.copy(); q0=np.array([np.interp(A.GONE-.02,_PT,_PO[:,i]) for i in range(5)]); p0=body_road(A.GONE-.02)[1][0]; br=math.sin(F*2.4)
    spine_(D,(1,0,0),.02*br+.86*ln); turnhead(D,.05*noise(F,.7,2),-.62*ln+.02*br,.26*ln); x=-.33; r=np.array([x,y,P[0][2]-.03*ln]); P=fk(D,r); q=q0.copy(); q[[0,3]]+=x-p0[0]; q[[1,4]]+=y-p0[1]; tip=np.array([q[3],q[4],.022]); d=nz(tip-q[:3]); c=q[:3]; H={}
    (c:=np.array([-.62,2.24,1.03]),d:=nz(np.array([-.93,-.36,.05]))) if ln else 0              # both fists already on the bonnet, the steel lies between them and the glass
    H['r']=(*hold(D,P,'r',c,d,-1,(-.6,.6,.4)),1.); w=P[IX['hand_l']]
    if ln: ik(D,P,'l',(-.04,2.22,1.00),(.6,.5,.5)); H['l']=(P[IX['hand_l']].copy(),(-.15,-.97,-.12),(0,-.12,-.99),.12)
    else: f=nz(w-P[IX['lowerarm_l']]); n=nz(np.cross(f,[0,1.,0])); H['l']=(w.copy(),f,nz(-n+f*(n@f)),.35)
    return dict(D=D,P=P,H=H,wide=1,pipe=(c-d*(LP-TIP),c+d*TIP))
def one(F):
    """the one on the road, or None"""
    if F<A.SPAWN or A.GONE<=F<FRONT[0][0]: return None
    return road(F) if F<A.GONE else front(F) if F<A.LAND else hits(F)
# ================= behind the seat =================
def two(F):
    """the one on the back seat: a tall dark shape comes up in the mirror; two arms come round the seat"""
    if F<A.RISE-.05: return None
    r=ease(F,A.RISE,1.35); g=ease(F,A.GRABF-.20,.24); pl=pull(F); lookd=.05*math.sin(F*1.1)
    q0=ease(F,A.RISE+1.20,.72); hip=np.array([-.30+.06*g+.27*(1-q0),-.80+.05*r+.10*g-.05*pl,.60-.50*(1-r)]); an=.10+.16*r+.20*g-.10*pl; sd=.34*(1-r)-.08*q0*(1-g); D=np.repeat(Zt(math.pi)[None],len(BO),0); X=(1,0,0)                                        # he faces forward (+y): bending forward is a turn about -x
    for b,q in (('pelvis',.4),('spine_01',.6),('spine_02',.8),('spine_03',1.),('neck_01',.7),('Head',.35)): D[IX[b]]=rot((0,1,0),sd*q)@rot(X,-an*q)@Zt(math.pi)
    for s in SD:
        for b in ('clavicle_','upperarm_','lowerarm_','hand_'): D[IX[b+s]]=D[IX['spine_03']]
    D[IX['Head']]=rot((0,1,0),.10+lookd)@D[IX['Head']]; P=fk(D,hip); H={}; T=A.torso(F-A.X0); sh=T['sh']
    # his right arm (+x, between the seats) and his left (-x, along the door) come over the shoulders and close on the jacket
    for s,t0 in (('r',A.GRABF-.17),('l',A.GRABF-.06)):
        q=1. if s=='r' else -1.; rest=np.array([-.30+q*.24,-.55,.66]); over=np.array([-.375+q*.215,-.10,1.115]); ch=sh+np.array([q*.128,.135,.072]); a=ease(F,t0,.15); b=ease(F,t0+.10,.13); c=ease(F,t0+.20,.10); p=rest*(1-a)+over*a; p=p*(1-b)+ch*b; p=p+np.array([0,.02,.05])*math.sin(A.pi*b)+pl*np.array([0,-.012,.020])
        if s=='r':                                                                       # one hand over his face, down on his mouth; it stays there and pulls
            e=A.eye(F-A.X0); o2=e+np.array([.235,.03,-.03]); fc=e+np.array([.105,.165,-.055]); mo=e+np.array([.115,.125,-.118]); b=ease(F,t0+.09,.13); c=ease(F,t0+.27,.16); p=rest*(1-a)+o2*a; p=p*(1-b)+fc*b; p=p*(1-c)+mo*c; y=nz(np.array([-.25,.80,.55])*(1-b)+b*np.array([-.95,.22,.12-.10*c])); z=np.array([-.5,-.3,-.8])*(1-b)+b*np.array([-.15,-.97,.02+.25*c]); z=nz(z-y*(z@y)); ik(D,P,s,p,(.9,-.1,.35)); H[s]=(P[IX['hand_'+s]].copy(),y,z,.05+.30*c); continue
        y=nz(np.array([-q*.15,.85,.45])*(1-b)+b*np.array([-q*.42,.62,-.66])); z=np.array([0,-.2,-1.])*(1-b)+b*np.array([-q*.10,-.80,-.62]); z=nz(z-y*(z@y)); ik(D,P,s,p,(q*.9,-.1,.35)); H[s]=(P[IX['hand_'+s]].copy(),y,z,.05*(1-c)+.62*c)
    return dict(D=D,P=P,H=H,pipe=None)
def pull(F): return ease(F,A.PULL1,.17)*(1-.55*ease(F,A.PULL1+.30,.35))+.8*ease(F,A.PULL2,.17)*(1-.5*ease(F,A.PULL2+.3,.4))
def fists(F):
    """where the jacket is held, and how firmly"""
    if F<A.SN2-.04: return []
    T=A.torso(F-A.X0)['sh']; h=A.heave(F-A.X0); o=[(jhold(F,s)[0],ease(F,t0-.02,.12)*(1-.6*math.exp(-((F-re)/.13)**2)),h,(0,.050,.012)) for s,t0,re in (('l',A.SN2,A.HV[3][0]+.72),('r',A.GRR,A.HV[5][0]+.62))]
    if F>A.GRABF+.02: k=ease(F,A.GRABF+.02,.14); o+=[(T+np.array([q*.135,.125,.030]),k,pull(F),(0,-.010,.032)) for q in (-1,)]
    return o
if __name__=='__main__':
    print('clip faces',round(_fa,1),'contact frames',TC,'hips',[r.round(2).tolist() for r in ROOT]); print('jumps',[(round(a,2),b) for a,b in A.JUMP]); print('road',[(F,round(roady(F),1)) for F in (70,75,80,85,90,94,95,96,97,98,99,100,101)]); print('steps',[(round(a,2),s,round(y,1)) for a,s,y in steps_()][:40]); print('tip speed',np.round([tipspeed(F) for F in np.arange(75,80,.25)],2))
