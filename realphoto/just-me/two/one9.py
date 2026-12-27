"""the two who are not friends, as numbers: how every bone, hand and the steel pipe stands at every moment. F = film seconds (see act9). No Blender."""
from dress import *; import act9 as A; from act9 import ease,noise,rad
from scipy.interpolate import PchipInterpolator as PC
LP=1.15; RP_=.021; TIP=LP-.10                                                            # the pipe: length, radius, from the fist to its far end
def glassz(y): return 1.010+(1.165-y)*(1.380-1.010)/(1.165-.335)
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
for c in CON: c[2]=glassz(c[1])
DIRC=nz(np.array([-.05,-.95,-.27]))                                                     # direction of the pipe at that moment (from the fists to its end)
def cl(i,off=0): a=int(np.clip(i,0,len(CD)-2)); k=float(np.clip(i-a,0,1)); return mix(CD[a],CD[a+1],k),CC[a]*(1-k)+CC[a+1]*k
ROOT=[C_-DIRC*(TIP-.13)-CC[t] for C_,t in zip(CON,(TC[0],TC[1],TC[1]))]                     # his hips stand where the blow meets the glass
# the pipe during a blow: seconds before the contact -> direction
PD=[(-1.10,(-.62,.30,-.70)),(-.80,(-.80,.30,-.10)),(-.55,(-.45,.55,.62)),(-.33,(-.10,.88,.46)),(-.20,(-.02,.80,.60)),(-.11,(0,.42,.91)),(-.05,(-.02,-.25,.97)),(0,tuple(DIRC)),(.12,tuple(DIRC))]
_pd=PC([q[0] for q in PD],np.array([q[1] for q in PD])); pdir=lambda u:nz(_pd(np.clip(u,-1.10,.12)))
def swing(n,F):
    """blow n (0,1,2) at film second F -> posture, middle of the fists, pipe"""
    T0=(A.HIT1,A.HIT2,A.HIT3)[n]; u=F-T0; tc=TC[0] if n==0 else TC[1]; w=u if u<0 else 0.; D,c=cl(tc+60*w); c=c+ROOT[n]; d=pdir(w); q=max(u,0.)
    if u>0 and n<2: b=.045*math.sin(min(1,q/.16)*A.pi)+.0*q; c=c-d*b*.6+np.array([0,.02,.05])*b*8*.5; d=nz(d+np.array([0,0,b*1.6]))            # steel springs back from the glass
    if u>0 and n==2: g=ease(q,0,.16); c=c+g*np.array([-.01,-.24,-.06]); d=nz(d*(1-g)+g*np.array([-.06,-.955,-.29]))                                 # this time it goes through
    return D,ROOT[n],c,d
def crouch(F):
    """how he lands: folded, one fist and the pipe on the metal"""
    D,c=cl(TC[1]+17); r=ROOT[0]+np.array([0,.10,-.06]); return D,r,c+r+np.array([-.02,.05,-.12]),nz(np.array([-.35,-.90,-.02]))
def blend(a,b,k): return mix(a[0],b[0],k),a[1]*(1-k)+b[1]*k,a[2]*(1-k)+b[2]*k,nz(a[3]*(1-k)+b[3]*k+.35*math.sin(A.pi*k)*np.array([-1.,0,.2])*(a[3]@b[3]<.2))
def lean_(d,r):
    """crawling posture: the back towards d (unit vector from hips to neck), standing man bent forward"""
    D=np.repeat(np.eye(3)[None],len(BO),0); return D
KN=dict(l=np.array([.13,2.02,1.00]),r=np.array([-.30,2.06,1.00]))
inn_=lambda F:.035*ease(F,A.CLICK+1.1,.65)+.035*ease(F,A.CLICK+2.75,.6)+.030*ease(F,A.CLICK+4.3,.7)+.075*ease(F,A.GRABF+.06,.20)-.045*ease(F,A.GRABF+.50,.25)+.060*ease(F,A.GRABF+.84,.20)                      # how far he has pulled himself on since the belt opened
def crawl(F):
    """through the hole: he hangs on the pipe that sticks in the headrest and pulls himself in, jerk by jerk"""
    u=F-A.REST; k=.42*ease(u,.05,.55)+.30*ease(u,.80,.38)+.28*ease(u,1.62,.36); br=.012*math.sin(F*5.2); C_=ease(F,A.CLICK+.05,.8)
    hip=np.array([-.22,1.86,1.22])*(1-k)+k*np.array([-.19,1.36,1.385]); nk=np.array([-.21,1.39,1.40])*(1-k)+k*np.array([-.20,.875,1.205+.006*math.sin(F*2.1)]); nk=nk+jj(F,.010,2.6,1)*(1-.8*C_); G_=ease(F,A.GRABF-.05,.15); br=.013*math.sin((F-A.CLICK)*4.1)*C_*(1-G_); inn=inn_(F)          # the belt has opened: he listens, then goes on, slowly; when the gloves take him he lunges too
    nk=nk+np.array([.028*math.sin(F*13)*G_,-inn,br-.035*G_+.012*math.sin(F*19)*G_]); hip=hip+np.array([.012*math.sin(F*13+1)*G_,-inn*.8,0]); v=nz(nk-hip); an=math.atan2(-v[1],v[2])              # bent forward from the vertical
    D=np.repeat(np.eye(3)[None],len(BO),0); X=(1,0,0); R=lambda a:rot(X,a)
    for b,q in (('pelvis',.72),('spine_01',.86),('spine_02',1.0),('spine_03',1.10),('neck_01',.70),('Head',.0)): D[IX[b]]=R(an*q if b!='Head' else .30+.38*k)
    tw=.22*math.sin(u*3.7)*(1-k*.6)*(1-C_)+.10; Tw=rot(v,tw)
    for b in ('spine_02','spine_03'): D[IX[b]]=Tw@D[IX[b]]
    for s in SD:
        for b in ('clavicle_','upperarm_','lowerarm_','hand_'): D[IX[b+s]]=D[IX['spine_03']]
    sh=ease(u,1.2,.6)*.35; D[IX['clavicle_l']]=rot((0,0,1),-sh)@D[IX['clavicle_l']]          # the reaching shoulder comes forward
    lk=ease(F,A.CLICK+.25,1.1); turnhead(D,.10*math.sin(F*1.7)*(1-lk)+.16*math.sin(F*11)*G_+.05*noise(F,.6,8)*lk,-.10-.10*lk-.10*G_,.16+.20*math.sin(F*.9)*(1-lk)*.5-.38*lk+.55*ease(F,A.CLICK+3.2,1.5)+.12*math.sin(F*8.3)*G_)
    P=fk(D,hip); return D,hip,P
TIPR=np.array([-.512,-.205,1.120]); HR0=np.array([-.345,.775,1.265])                      # where the pipe ends up: in the headrest beside his ear
late=lambda F,S:S+.12*math.log1p(math.exp(min(60.,(F-S)/.12)))                              # the blow does not begin before S, and begins softly
def hits(F):
    H={}
    if F<A.HIT1+.10:
        a=crouch(F); b=swing(0,F); k=ease(F,A.LAND+.30,.62); s_=blend(a,b,k) if F<A.HIT1-.4 else b
        q=F-A.LAND; dz=-.13*math.exp(-q/.16)*math.sin(min(q,.5)*11.)*(q>0) if q>0 else (-q)*3.6+4.9*q*q; s_=(s_[0],s_[1]+[0,(-q)*1.7 if q<0 else 0,dz],s_[2]+[0,(-q)*1.7 if q<0 else 0,dz],s_[3])
    elif F<A.HIT2+.10: k=ease(F,A.HIT1+.18,1.42); s_=blend(swing(0,F),swing(1,late(F,A.HIT2-1.05)),k) if k<1 else swing(1,late(F,A.HIT2-1.05))
    elif F<A.HIT3+.18: k=ease(F,A.HIT2+.20,2.75); s_=blend(swing(1,F),swing(2,late(F,A.HIT3-1.05)),k) if k<1 else swing(2,late(F,A.HIT3-1.05)); by=math.sin(A.pi*float(np.clip((F-A.HIT2-.30)/2.9,0,1)))**2; s_=(s_[0],s_[1]+by*np.array([.030*math.sin(F*2.1),.02*math.sin(F*1.3),.014*math.sin(F*3.4)]),s_[2]+by*np.array([.030*math.sin(F*2.1),0,.022*math.sin(F*3.4)]),s_[3])                         # he takes his time, heavy breath
    else: s_=None
    if s_ is not None:
        D,r,c,d=s_; D=D.copy(); r=r+jj(F,.006,1.3,2); turnhead(D,.05*noise(F,.7,4),-.18,.10*noise(F,.5,2)); P=fk(D,r)
        for s in SD: legs_kneel(D,P,s)
        H['r']=(*hold(D,P,'r',c+d*.13,d,1,(-.9,.1,-.4)),1.); H['l']=(*hold(D,P,'l',c-d*.13,d,1,(.9,.1,-.4)),1.); return dict(D=D,P=P,H=H,pipe=(c+d*.13-d*(LP-TIP)-d*.20,c+d*.13+d*TIP-d*.13-d*.0))
    k=ease(F,A.HIT3+.16,A.REST-A.HIT3-.16-.02)**1.4; D1,r1,c1,d1=swing(2,A.HIT3+.18); D2,hp,P2=crawl(F); m=ease(F,A.HIT3+.18,.62); D=mix(D1,D2,m); r=r1*(1-m)+hp*m; P=fk(D,r); d0=d1; g0=c1+d1*.13; d2=nz(TIPR-HR0); j=.35*math.sin(A.pi*min(1,k)); hr=g0*(1-k)+HR0*k+np.array([0,.10,.05])*j; d=nz(d0*(1-k)+d2*k); L_g=(TIP-.13)*(1-k)+k*float(np.linalg.norm(TIPR-HR0))
    wob=math.exp(-max(0,F-A.REST)/.09)*math.sin(max(0,F-A.REST)*62)*.02 if F>A.REST else 0.; tug=.012*sum(math.exp(-((F-A.REST-q)/.10)**2) for q in (.35,1.0,1.8)); hr=hr+np.array([wob,0,-tug]); tip=hr+d*L_g if k<1 else TIPR; d=nz(tip-hr)
    for s in SD: legs_kneel(D,P,s)
    H['r']=(*hold(D,P,'r',hr+d*inn_(F)*1.15,d,1,(-.8,-.1,.3)),1.)
    # the free hand: over the edge of the glass, on the dashboard, then for his face
    Q=[(A.HIT3+.16,g0-d1*.26,(0,-.6,-.8),(-1,0,-.1),1.),(A.REST+.18,(.10,.98,1.24),(-.1,-.85,-.5),(-.2,.45,-.85),.45),(A.REST+.62,(-.02,.70,1.055),(-.25,-.95,-.05),(0,.05,-1.),.25),(A.REST+1.05,(-.02,.68,1.05),(-.25,-.95,-.05),(0,.05,-1.),.45),(A.REST+1.42,(-.20,.40,1.14),(-.30,-.94,-.12),(-.15,-.25,-.95),.08),(A.REST+1.72,(-.24,.30,1.13),(-.32,-.94,.02),(-.30,-.30,-.9),.30),(A.REST+2.02,(-.30,.215,1.080),(-.25,-.96,.04),(-.35,-.25,-.9),.06),(A.CLICK-.1,(-.305,.205,1.075),(-.25,-.96,.04),(-.35,-.25,-.9),.12),(A.CLICK+.9,(-.285,.285,1.075),(-.25,-.96,-.02),(-.30,-.25,-.92),.34),(A.CLICK+1.9,(-.280,.300,1.070),(-.25,-.96,-.05),(-.28,-.2,-.93),.40)]
    y1,z1=(-.25,-.96,.0),(-.30,-.22,-.92); Q+=[(A.CLICK+2.6,(-.300,.262,1.085),y1,z1,.16),(A.CLICK+3.15,(-.300,.264,1.080),y1,z1,.32),(A.CLICK+3.85,(-.310,.232,1.085),y1,z1,.12),(A.CLICK+4.6,(-.310,.236,1.082),y1,z1,.26),(A.GRABF-.03,(-.318,.208,1.088),y1,z1,.08)]          # finger by finger nearer to his face
    y2,z2=(-.12,-.97,-.20),(-.25,.10,-.96); Q+=[(A.GRABF+.27,(-.365,.205,1.030),y2,z2,.0),(A.GRABF+.58,(-.345,.285,1.050),y2,z2,.62),(A.GRABF+.88,(-.385,.205,1.000),y2,z2,.0),(A.GRABF+1.16,(-.375,.250,1.000),y2,z2,.70),(A.GRABF+2.5,(-.385,.262,.990),y2,z2,.70)]          # he claws for the jacket too, misses, gets it
    i=max(0,min(len(Q)-2,next((n for n in range(len(Q)) if F<Q[n][0]),len(Q))-1)); a,b=Q[i],Q[i+1]; u=ease(F,a[0],b[0]-a[0]); p=np.array(a[1],float)*(1-u)+np.array(b[1],float)*u+jj(F,.006*(1-.6*ease(F,A.CLICK,.5)),3.1,5)+(np.array([0,0,.07])*math.sin(A.pi*u) if i in(0,1,3) else 0); y=nz(np.array(a[2],float)*(1-u)+np.array(b[2],float)*u); z=np.array(a[3],float)*(1-u)+np.array(b[3],float)*u; z=nz(z-y*(z@y)); ik(D,P,'l',p,(.35,.1,-.6)); H['l']=(P[IX['hand_l']].copy(),y,z,a[4]*(1-u)+b[4]*u); return dict(D=D,P=P,H=H,pipe=(hr-d*(LP-L_g),tip))
def legs_kneel(D,P,s):
    g=g_(s); h=P[IX['thigh_'+s]]; an=np.array([h[0]+g*.05,max(h[1]+.02,1.75)+.26,1.00]); an[2]=min(1.0,.985); legik(D,P,s,an,(g*.12,-1.,-.25),rot((1,0,0),1.15))
def one(F):
    """the one on the road, or None"""
    if F<A.SPAWN or A.GONE<=F<A.LAND-.32: return None
    return road(F) if F<A.GONE else hits(F)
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
        q=1. if s=='r' else -1.; rest=np.array([-.30+q*.24,-.55,.66]); over=np.array([-.375+q*.215,-.10,1.115]); ch=sh+np.array([q*.105,.150,.045]); a=ease(F,t0,.15); b=ease(F,t0+.10,.13); c=ease(F,t0+.20,.10); p=rest*(1-a)+over*a; p=p*(1-b)+ch*b; p=p+np.array([0,.02,.05])*math.sin(A.pi*b)+pl*np.array([0,-.012,.020])
        y=nz(np.array([-q*.15,.85,.45])*(1-b)+b*np.array([-q*.42,.62,-.66])); z=np.array([0,-.2,-1.])*(1-b)+b*np.array([-q*.10,-.80,-.62]); z=nz(z-y*(z@y)); ik(D,P,s,p,(q*.9,-.1,.35)); H[s]=(P[IX['hand_'+s]].copy(),y,z,.05*(1-c)+.62*c)
    return dict(D=D,P=P,H=H,pipe=None)
def pull(F): return ease(F,A.PULL1,.17)*(1-.55*ease(F,A.PULL1+.30,.35))+.8*ease(F,A.PULL2,.17)*(1-.5*ease(F,A.PULL2+.3,.4))
def fists(F):
    """where the jacket is held, and how firmly"""
    if F<A.GRABF+.02: return []
    T=A.torso(F-A.X0)['sh']; k=ease(F,A.GRABF+.02,.14); return [(T+np.array([q*.085,.165,-.015]),k,pull(F)) for q in (1,-1)]
if __name__=='__main__':
    print('clip faces',round(_fa,1),'contact frames',TC,'hips',[r.round(2).tolist() for r in ROOT]); print('jumps',[(round(a,2),b) for a,b in A.JUMP]); print('road',[(F,round(roady(F),1)) for F in (70,75,80,85,90,94,95,96,97,98,99,100,101)]); print('steps',[(round(a,2),s,round(y,1)) for a,s,y in steps_()][:40]); print('tip speed',np.round([tipspeed(F) for F in np.arange(75,80,.25)],2))
