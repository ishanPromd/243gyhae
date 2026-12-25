"""what Daniel does, second by second: his head and his two hands. Everything here is time (tl.py) -> pose. metres in the car: x right, y ahead, z up."""
import sys,numpy as np,math,json,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../car')]; import tl as T,hand6 as H6
A,E=T.AT,T.END; FPS=T.FPS; nz=lambda v:np.asarray(v,float)/np.linalg.norm(v)
EYE=np.array([-.37,0,1.165]); EYE1=np.array([-.20,.05,1.185]); WHC=np.array([-.3857,.5545,.8643]); WHN=np.array([0,-.9615,.2748]); WHU=np.array([0,.2748,.9615]); RIM=.1785
ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1)); mj=lambda x:(lambda q:q*q*q*(10-15*q+6*q*q))(np.clip(x,0,1))
# ---------- hands ----------
FP=dict(rest=([(.30,.42,.22),(.36,.48,.25),(.40,.52,.28),(.42,.52,.30)],(.25,.05,.15,.15),0),
 grip=([(.75,1.05,.55),(.80,1.10,.60),(.84,1.12,.62),(.88,1.10,.62)],(.55,.10,.30,.35),0),
 loose=([(.50,.80,.40),(.58,.92,.46),(.64,.98,.50),(.68,.98,.52)],(.38,.05,.22,.25),.02),
 tight=([(.98,1.28,.72),(1.02,1.30,.74),(1.05,1.32,.76),(1.08,1.30,.76)],(.78,.12,.45,.55),0),
 tapi=([(.18,.45,.25),(.58,.92,.46),(.64,.98,.50),(.68,.98,.52)],(.38,.05,.22,.25),.02),
 point=([(.12,.16,.10),(.95,1.25,.7),(1.05,1.35,.7),(1.1,1.35,.7)],(.65,.05,.35,.45),0),
 open=([(.02,.10,.05),(.0,.10,.05),(.02,.12,.06),(.05,.14,.08)],(-.1,-.15,.0,.0),.09),
 soft=([(.16,.30,.16),(.17,.32,.17),(.20,.36,.19),(.26,.40,.22)],(.16,.02,.10,.14),.035),
 softt=([(.02,.20,.10),(.06,.22,.12),(.20,.36,.19),(.26,.40,.22)],(.16,.02,.10,.14),.035),
 talk=([(.22,.40,.22),(.32,.50,.28),(.42,.58,.32),(.50,.62,.36)],(.05,-.05,.10,.12),.05),
 hang=([(.38,.46,.24),(.44,.52,.28),(.50,.56,.30),(.54,.58,.32)],(.22,.06,.14,.16),.02),
 flat=([(.10,.18,.08),(.10,.16,.08),(.12,.18,.10),(.16,.20,.12)],(.05,-.05,.05,.10),.05),
 claw=([(.45,.60,.35),(.50,.66,.38),(.55,.70,.40),(.55,.68,.40)],(.45,.0,.25,.30),.05),
 phone=([(.19,.28,.135),(.225,.324,.162),(.252,.351,.18),(.27,.351,.18)],(.10,.20,.20,.30),.02))
def fin(n): c,t,s=FP[n]; return np.r_[np.array(c,float).ravel(),t,s]
def FT(f): return dict(curl=f[:12].reshape(4,3),thumb=f[12:16],spread=f[16])
_HN={}
def H(p,y,z,f='rest',e=None,tip=0,side=1):
    """tip 1: p is where the index fingertip is; 2: p is what the closed hand holds; 0: the wrist"""
    f=fin(f) if isinstance(f,str) else f; p=np.array(p,float); y=nz(y); z=np.array(z,float); zz=nz(z-y*(z@y)); M=np.stack([np.cross(y,zz),y,zz],1)
    if tip==1:
        if side not in _HN: _HN[side]=H6.Hand(side)
        _HN[side].pose(**FT(f)); p=p-M@_HN[side].tips[0]
    elif tip==2: p=p-y*.090-zz*.028
    return dict(p=p,y=y,z=zz,f=f,e=np.array(e if e is not None else (side*.45,-.25,-.85),float))
def W(side,phi,f='grip',beta=.6,along=0.):
    a=math.radians(phi); eo=math.sin(a)*np.array([1.,0,0])+math.cos(a)*WHU; y=math.sin(beta)*eo-math.cos(beta)*WHN; z=-math.cos(beta)*eo-math.sin(beta)*WHN; return H(WHC+RIM*eo-y*.082-z*.026,y,z,f,side=side)
def off(h,d,f=None): q=dict(h); q['p']=h['p']+np.array(d,float); q['f']=h['f'] if f is None else fin(f); return q
START=np.array([-.043,.409,.642]); LOCKB=np.array([-.785,.395,.714]); PHONE=np.array([.080,.470,.632]); SHIFT=np.array([-.048,.560,.665]); HANDLE=np.array([-.770,.455,.822]); HOME=np.array([.022,.690,.800])
RP=dict(w=W(1,64),wl=W(1,66,'loose'),wt=W(1,64,'tight'),wi=W(1,66,'tapi'),low=W(1,108,'loose',.5), up=off(W(1,64),(.02,-.09,.02),'loose'),
 st0=H(START+[0,-.01,.05],(-.38,.90,-.20),(-.05,-.22,-.97),'point',tip=1),st1=H(START,(-.38,.90,-.20),(-.05,-.22,-.97),'point',tip=1),
 back0=H((.02,-.10,.92),(.25,-.95,-.10),(-.2,-.1,-1),'rest',(.5,.2,-.6)),back1=H((.17,-.42,.66),(.15,-.85,-.55),(-.1,.5,-.85),'open',(.6,.3,-.4)),back2=H((.19,-.44,.59),(.10,-.80,-.62),(-.1,.55,-.83),'flat',(.6,.3,-.4)),back3=H((.19,-.44,.57),(.10,-.75,-.66),(-.1,.62,-.78),'tight',(.6,.3,-.4)),
 thigh=H((-.232,.265,.702),(-.10,.985,-.12),(-.12,-.12,-1),'soft',(.75,-.35,-.45)),thup=H((-.226,.255,.760),(-.12,.95,.10),(-.15,.10,-1),'soft',(.75,-.35,-.45)),knee=H((-.222,.365,.708),(-.08,.95,-.26),(-.12,-.25,-1),'soft',(.75,-.35,-.45)),
 arm=H((-.030,.255,.695),(-.16,.955,-.22),(-.10,-.22,-1),'hang',(.55,-.40,-.60)),armt=H((-.030,.255,.695),(-.16,.955,-.22),(-.10,-.22,-1),'softt',(.55,-.40,-.60)),armd=H((-.030,.255,.695),(-.16,.955,-.22),(-.10,-.22,-1),'soft',(.55,-.40,-.60)),
 talk=H((-.170,.330,.815),(-.30,.88,.34),(-.62,-.22,.66),'talk',(.65,-.30,-.60)),talk2=H((-.140,.345,.790),(-.10,.95,.22),(-.45,-.10,.88),'talk',(.65,-.30,-.60)),
 dsp0=H(HOME+[0,-.05,.0],(-.06,.93,.32),(0,.32,-.95),'point',tip=1),dsp1=H(HOME,(-.06,.93,.32),(0,.32,-.95),'point',tip=1),
 wipe0=H((-.27,.62,1.10),(-.35,.62,.70),(-.1,.90,-.45),'flat',(.6,-.1,-.6)),wipe1=H((-.05,.60,1.09),(.30,.62,.70),(-.1,.90,-.45),'flat',(.6,-.1,-.6)),
 ph0=H(PHONE+[.0,-.115,.075],(.02,.88,-.42),(-.05,-.45,-.88),'open'),ph1=H(PHONE+[.0,-.105,.046],(.02,.93,-.30),(-.05,-.32,-.94),'phone'),
 ph2=H((-.20,.27,.93),(-.18,.62,.76),(-.55,-.62,.45),'phone'),ear=H((-.205,.075,1.035),(-.20,-.30,.93),(-.96,.10,-.16),'phone',(.62,.40,-.62)),ear2=H((-.198,.090,1.025),(-.20,-.26,.94),(-.96,.10,-.16),'phone',(.62,.45,-.60)),
 drop=H((-.12,.38,.80),(.1,.8,-.5),(-.6,-.4,-.7),'open'),out=H((-.62,.40,.95),(-.6,.8,.0),(0,0,-1),'claw',(.5,.0,-.7)))
LP=dict(w=W(-1,-68),wl=W(-1,-70,'loose'),wt=W(-1,-68,'tight'),wi=W(-1,-70,'tapi'),low=W(-1,-112,'loose',.5),up=off(W(-1,-68),(-.02,-.08,.05),'loose'),slap=off(W(-1,-68),(-.01,-.05,.045),'flat'),
 thigh=H((-.530,.255,.702),(.10,.985,-.12),(.12,-.12,-1),'soft',(-.75,-.35,-.45),side=-1),knee=H((-.535,.355,.708),(.08,.95,-.26),(.12,-.25,-1),'soft',(-.75,-.35,-.45),side=-1),
 door=H((-.715,.235,.768),(.06,.955,-.24),(.10,-.22,-1),'hang',(-.55,-.40,-.55),side=-1),doort=H((-.715,.235,.768),(.06,.955,-.24),(.10,-.22,-1),'softt',(-.55,-.40,-.55),side=-1),
 lk0=H(LOCKB+[.03,-.02,.06],(-.16,.95,-.24),(-.05,-.25,-.96),'point',tip=1,side=-1),lk1=H(LOCKB,(-.16,.95,-.24),(-.05,-.25,-.96),'point',tip=1,side=-1),
 shield=H((-.585,.215,1.05),(.30,.05,.95),(-.95,.20,.24),'open',side=-1),palm=H((-.52,.36,1.03),(-.05,.05,1.),(-.15,1.,.0),'open',side=-1),palm2=H((-.50,.30,1.00),(-.02,.0,1.),(-.05,1.,-.1),'claw',side=-1),
 clu0=H((-.425,.80,1.00),(.10,.86,-.50),(0,-.50,-.86),'point',tip=1,side=-1,e=(-.8,-.1,-.4)),clu1=H((-.425,.815,.965),(.10,.86,-.50),(0,-.50,-.86),'point',tip=1,side=-1,e=(-.8,-.1,-.4)),
 hd0=H((-.66,.30,.86),(-.45,.88,.0),(-.85,-.40,-.2),'claw',side=-1),hd1=H((-.70,.35,.835),(-.40,.90,.0),(-.88,-.38,-.2),'tight',side=-1),hd2=H((-.86,.42,.86),(-.75,.65,.0),(-.60,-.70,-.2),'tight',side=-1),out=H((-.95,.40,.95),(-.9,.4,.0),(0,0,-1),'claw',side=-1))
JK=None
def jack():
    """where the jacket is held (from the cloth simulation)"""
    global JK
    if JK is None:
        d=np.load(os.path.join(HERE,'../car/jacket.npz')); Q=d['Q']; JK=dict(I0=int(d['I0']),n=len(Q),a=Q[:,d['pinA']].mean(1),b=Q[:,d['pinB']].mean(1),marks=d['marks'])
    return JK
def jh(side,t,f):
    j=jack(); i=np.clip(t*FPS-j['I0'],0,j['n']-1); k=int(i); u=i-k; q=j['a' if side>0 else 'b']; g=q[k]*(1-u)+q[min(k+1,j['n']-1)]*u; return g
R0=T.REACH; TG=R0+2.75; LAP=R0+3.95; TOSS=A['n07']+.25; REL=TOSS+.72; ST1,ST2=A['d03']+.75,A['d03']+1.55; k_=T.CLICK
tap=lambda a,b,t,n,d=.20:[(t+i*d+q,x) for i in range(n) for q,x in ((.0,a),(d*.45,b))]+[(t+n*d,a)]                          # a restless finger
RK=[(0,'thigh'),(A['d01']+.05,'thigh'),(A['d01']+.50,'talk2'),(A['d01']+1.05,'talk2'),(A['d01']+1.65,'thigh'),(A['d02']+.35,'thigh'),(A['d02']+1.15,'arm'),(A['n03']+.35,'arm'),(A['n03']+.60,'armd'),*tap('armd','armt',A['n03']+.70,5,.23),(A['d03']-.30,'armd'),(ST1-.28,'st0'),(ST1,'st1'),(ST1+.22,'st0'),(ST2-.22,'st0'),(ST2,'st1'),(ST2+.30,'st0'),(ST2+1.05,'arm'),(A['d03']+4.05,'arm'),(A['d03']+4.55,'talk'),(A['d03']+5.10,'talk'),(A['d03']+5.75,'thigh'),(R0-.30,'thigh'),(R0+.35,'back0'),(R0+1.15,'back0'),
 (R0+1.85,'back1'),(R0+2.15,'back2'),(R0+2.55,'back3'),(TG,'J'),(REL,'J'),(REL+.12,'J'),(REL+.85,'arm'),(A['d08']+.25,'arm'),(A['d08']+.85,'thigh'),(A['d08']+1.45,'thigh'),(A['d08']+1.68,'thup'),(A['d08']+1.84,'thigh'),(T.PASS-.75,'thigh'),(T.PASS-.10,'wl'),(T.PASS+.12,'wt'),(T.PASS+1.3,'wt'),(T.PASS+1.9,'wl'),(T.LAMP+.7,'wl'),(T.LAMP+1.5,'arm'),(A['d11']-.35,'arm'),(A['d11']+.25,'wipe0'),(A['d11']+.60,'wipe1'),(A['d11']+.95,'wipe0'),(A['d11']+1.35,'wipe1'),(A['d11']+2.15,'thigh'),(A['d12']+1.25,'thigh'),(A['d12']+1.70,'wt'),(A['n12']+1.5,'wt'),(A['n12']+2.2,'thigh'),
 (A['n13']+.4,'thigh'),(A['n13']+1.1,'knee'),(A['d13']+.6,'knee'),(A['n14']+.55,'knee'),(A['n14']+1.10,'ph0'),(A['n14']+1.32,'ph1'),(A['n14']+1.55,'ph1'),(T.EAR-.30,'ph2'),(T.EAR+.35,'ear'),(A['d14'],'ear'),(A['d14']+.6,'ear2'),(E['n18']+.2,'ear2'),(E['n18']+.6,'ear'),(E['n21'],'ear'),(E['n21']+1.2,'ear2'),(T.BREATH-.4,'ear2'),(T.BREATH-.1,'ear'),(E['d24']+.2,'ear'),(E['d24']+.6,'ear2'),(k_-.02,'ear2'),(k_+.14,'ear'),(T.RUN-.55,'ear'),(T.RUN-.18,'drop'),(T.RUN+.35,'out'),(T.RUN+.9,'out')]
LK=[(0,'low'),(A['d01']+1.30,'low'),(A['d01']+1.62,'up'),(A['d01']+1.85,'slap'),(A['d01']+2.0,'wl'),(A['d01']+2.7,'wl'),(A['d01']+3.5,'door'),(A['n04']+.0,'door'),(A['n04']+.7,'thigh'),(R0-.1,'thigh'),(R0+.55,'low'),(TG+.5,'low'),(LAP+.05,'J'),(TOSS-.05,'J'),(TOSS+.5,'thigh'),(A['n07']+2.0,'thigh'),(A['n07']+2.8,'door'),(A['n08']+.45,'door'),(T.LOCK-.24,'lk0'),(T.LOCK,'lk1'),(T.LOCK+.25,'lk0'),(T.LOCK+.95,'door'),
 (T.PASS-2.0,'door'),(T.PASS-1.2,'low'),(T.PASS-.18,'low'),(T.PASS+.12,'shield'),(T.PASS+.62,'shield'),(T.PASS+1.35,'w'),(T.LAMP+.8,'w'),(T.LAMP+1.5,'low'),(A['d11']+2.5,'low'),(A['d11']+3.3,'door'),(A['d12']+.9,'door'),(A['d12']+1.65,'wt'),(A['n12']+.5,'wt'),(A['n12']+1.15,'lk0'),(A['n12']+1.38,'lk1'),(A['n12']+1.6,'lk0'),(A['n12']+2.4,'door'),(A['n15']+.2,'door'),(A['n15']+1.0,'thigh'),(E['n18']+.45,'thigh'),(A['d17']-.10,'clu0'),(A['d17']+.10,'clu1'),(A['d17']+.24,'clu0'),(A['d17']+.40,'clu1'),(A['d17']+.62,'clu0'),(A['d17']+1.45,'low'),(A['d18']-.3,'low'),(A['d18']+.4,'thigh'),(A['n21']+.3,'thigh'),(A['n21']+1.1,'knee'),(E['n21']+.4,'knee'),(E['n21']+1.3,'wl'),(A['d21']-.4,'wl'),(A['d21']+.3,'thigh'),(T.BREATH-.2,'thigh'),(T.BREATH+.35,'wt'),
 (T.SEEN-.02,'wt'),(T.SEEN+.16,'palm'),(T.HIT[0]-.1,'palm'),(T.HIT[0]+.12,'palm2'),(T.HIT[1]+.35,'palm2'),(T.HIT[1]+1.0,'wt'),(k_+.0,'wt'),(k_+.16,'up'),(k_+.7,'w'),(T.KNOCK[0],'w'),(T.KNOCK[0]+.16,'shield'),(T.KNOCK[2]+.05,'shield'),(T.RUN-.55,'hd0'),(T.RUN-.25,'hd1'),(T.OPEN,'hd1'),(T.OPEN+.40,'hd2'),(T.OPEN+.8,'out')]
for K_ in (RK,LK):
    for (a_,x_),(b_,y_) in zip(K_,K_[1:]): assert b_>a_,(x_,y_,round(a_,2),round(b_,2))
def slerp(A_,B_,k):
    R=A_.T@B_; a=math.acos(max(-1,min(1,(np.trace(R)-1)/2)))
    if a<1e-5: return A_
    ax=np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])/(2*math.sin(a)) if a<3.1 else np.array([1.,0,0]); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); q=a*k; return A_@(np.eye(3)+math.sin(q)*K+(1-math.cos(q))*K@K)
def frm(h): z=h['z']; y=h['y']; z=nz(z-y*(z@y)); return np.stack([np.cross(y,z),y,z],1)
def get(n,side,t):
    if n=='J':                                                                           # thumbs up while he holds it, flat on the cloth when he feels how warm it is
        g=jh(side,t,None); lap=float(ss((t-TG-.4)/.5)); flat=float(ss((t-A['d06']-1.45)/.3)*(1-ss((t-TOSS+.25)/.2))) if side>0 else 0.; m=lambda a,b,k:np.array(a,float)*(1-k)+np.array(b,float)*k
        if side>0: y=m(m((.10,-.75,-.66),(-.36,.90,-.05),lap),(-.46,.88,.10),flat); z=m(m((-.1,.62,-.78),(-.80,-.25,-.50),lap),(-.10,-.05,-1.),flat); f=m(m(fin('tight'),fin('grip')*.75+fin('claw')*.25,lap),fin('flat'),flat)
        else: y=np.array((.36,.90,-.05)); z=np.array((.80,-.25,-.50)); f=fin('grip')*.7+fin('claw')*.3
        r=.10*lap*(1-flat)*math.sin(t*3.1+side) if t<TOSS-.3 else 0.; z=z+np.array([0,0,r]); return H(g+np.array([(.022 if side>0 else -.045)*lap,0,.012+.012*flat]),y,z,f,side=side,tip=2)
    q=(RP if side>0 else LP)[n]; return q
def hand(side,t):
    """pose of one hand at time t; None: this hand has left the car"""
    K=RK if side>0 else LK
    if t>=K[-1][0]: return None
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<=b: break
    p,q=get(x,side,t),get(y,side,t)
    if x==y and x!='J' and p is q: return dict(p,still=True)
    if x=='J' and y=='J': return p
    u=float(mj((t-a)/(b-a))); g=slerp(frm(p),frm(q),u); d=np.linalg.norm(q['p']-p['p']); pp=p['p']*(1-u)+q['p']*u+np.array([0,-.10*d,.16*d])*math.sin(math.pi*u)*(1 if d>.12 else 0); fu=float(mj((t-a)/(b-a)*1.25)) ; return dict(p=pp,y=g[:,1],z=g[:,2],f=p['f']*(1-fu)+q['f']*fu,e=p['e']*(1-u)+q['e']*u)
_hand=hand; _E0=np.array([-.37,0,1.165])
def hand(side,t):
    """a phone held to the ear goes where the ear goes: hand and phone turn with the head"""
    h=_hand(side,t)
    if side<0 or h is None or not T.EAR-.31<t<T.RUN+.3: return h
    K=RK; a,x,b,y=next(((a,x,b,y) for (a,x),(b,y) in zip(K,K[1:]) if t<=b),(K[-1][0],K[-1][1],K[-1][0]+1,K[-1][1])); u=float(mj((t-a)/(b-a))); w=(1-u)*(x in('ear','ear2'))+u*(y in('ear','ear2'))
    if w<=0: return h
    hd=head(t); ya=math.radians(hd[0])*w; pi_=math.radians(hd[1]+8.5)*w; f=np.array([math.sin(ya)*math.cos(pi_),math.cos(ya)*math.cos(pi_),math.sin(pi_)]); r=np.array([math.cos(ya),-math.sin(ya),0.]); R=np.stack([r,f,np.cross(r,f)],1); o=np.asarray(hd[4],float)
    h=dict(h); h['p']=(1-w)*h['p']+w*(o+R@(h['p']-_E0)); h['y']=R@h['y']; h['z']=R@h['z']; return h
def body(t):
    """shoulders: middle between them, turn, tilt"""
    tw=IP(t,[(0,0),(R0-.05,0),(R0+.60,-1.22),(TG+.25,-1.25),(TG+.95,-.10),(LAP,0),(T.PASS-.1,0),(T.PASS+.16,.10),(T.PASS+.8,.06),(T.PASS+1.8,0),(T.SEEN,0),(T.SEEN+.16,-.04),(T.SEEN+2,0),(T.RUN-.3,0),(T.RUN+.1,.45),(T.RUN+.6,.9)]); x=IP(t,[(0,0),(R0,0),(R0+.60,.17),(R0+1.9,.19),(R0+2.15,.215),(TG+.2,.19),(TG+.95,.02),(LAP,0),(T.PASS-.1,0),(T.PASS+.16,.06),(T.PASS+1.2,.02),(T.PASS+2.,0),(T.KNOCK[0],0),(T.KNOCK[0]+.16,.07),(T.RUN-.5,.02),(T.RUN,-.05),(T.RUN+.45,-.45),(T.RUN+.9,-.9)]); y=IP(t,[(0,0),(R0,0),(R0+.60,.10),(R0+2.1,.045),(TG+.2,.07),(LAP-.25,0),(A['d10']-.2,0),(A['d10']+.6,.07),(A['d11']+.1,.085),(A['d11']+1.6,.085),(A['d11']+2.6,.05),(A['d11']+3.4,0),(A['d17']-.75,0),(A['d17']-.08,.135),(A['d17']+.66,.135),(A['d17']+1.6,0),(T.SEEN,.02),(T.SEEN+.14,-.05),(T.SEEN+1.2,-.03),(A['d24']+.5,0),(T.RUN,0)]); z=IP(t,[(0,0),(R0,0),(R0+.65,.0),(R0+2.1,-.05),(TG+.3,0),(T.SEEN,0),(T.SEEN+.14,.025),(T.SEEN+1.2,.01),(T.CLICK,.01),(T.CLICK+.15,.03),(T.RUN,0)]); return np.array([-.385+x,-.085+y,.930+z]),tw,.25*tw*(-.3 if tw<0 else 0)
def IP(t,P):
    for (a,x),(b,y) in zip(P,P[1:]):
        if t<=b: return x+(y-x)*float(ss((t-a)/(b-a))) if t>a else x
    return P[-1][1]
# ---------- head ----------
P_=T.PASS; C_=T.CLICK; K_=T.KNOCK; S0_=T.SEEN; Z0=(0,0,0)
# (moment he starts to look, azimuth, height, lens, lean (right, ahead, up), tilt, how long the turn takes or None)
GZ=[(-1,-2,-21,900,(0,.03,-.01),0,None),(.35,3,-9,900,Z0,0,.62),(2.2,17,-16,930,(0,.02,0),0,None),(3.45,-34,-8,880,(-.01,.0,.0),-2,.62),(4.75,1,-8,900,Z0,0,None),(6.35,-1,-19,900,(0,.02,-.01),0,None),(8.35,5,-8,900,Z0,0,None),(9.50,45,-23,890,(.03,.0,.0),3,.44),(10.55,29,2,1000,(.02,.02,.01),0,None),(12.25,17,-16,930,(0,.01,0),0,None),
 (14.45,27,-37,930,(.03,.03,-.02),2,None),(17.3,-1,-19,960,(0,.04,-.01),0,None),(18.9,3,-9,900,(0,-.01,0),0,None),(20.3,17,-15,920,Z0,0,None),(22.45,48,-15,900,(.03,.0,0),3,None),(23.35,6,-11,900,Z0,0,None),
 (R0-.21,157,-21,840,Z0,2,1.15),(R0+.98,167,-8,900,Z0,0,.62),(R0+1.48,152,-32,900,(.01,-.03,-.02),2,.75),(R0+2.30,148,-37,960,(.02,-.06,-.05),3,.60),(TG+.10,2,-45,880,(0,.02,-.02),0,1.15),
 (R0+5.15,16,-16,900,Z0,0,None),(R0+6.1,-1,-50,960,(0,.05,-.05),-2,None),(A['n06']+.05,3,-10,900,Z0,0,None),(A['d07']-.05,60,-13,880,(.05,-.01,0),4,.95),(A['d07']+1.95,18,-23,1000,(.02,.05,-.01),0,None),
 (TOSS-.12,47,-30,880,(.02,0,0),0,None),(TOSS+1.15,17,-16,950,(.01,.03,0),0,None),(A['d08']+.12,2,17,860,(0,-.05,-.01),0,.62),(A['d08']+1.55,3,-9,900,(0,-.02,0),0,None),(T.LOCK-1.0,-37,-31,900,(-.03,.02,-.02),-3,None),(T.LOCK+.62,3,-9,900,Z0,0,None),
 (P_-3.15,29,4,1150,(.02,.03,.01),0,None),(P_-1.45,-38,-7,930,(-.01,.0,0),0,.85),(P_-.42,-60,-3,870,(-.01,-.02,.01),-2,.62),(P_+.26,-26,-4,870,(.05,-.02,.0),2,.80),(P_+1.05,1,-7,900,(0,0,0),0,1.0),
 (T.LIGHTS+.08,-1,-19,930,(0,.03,0),0,None),(T.LAMP+.30,2,-5,960,(0,.08,0),0,.50),(A['d10']+.9,1,-4,1020,(0,.10,.0),0,.9),(A['n10']+.1,15,-13,930,(0,.03,0),0,None),(A['d11']-.05,6,-3,960,(.02,.09,.0),2,None),(A['d11']+2.2,1,-5,1000,(0,.10,0),0,None),
 (A['n11']+.6,16,-15,930,(0,.02,0),0,None),(T.WIPE1-.05,0,-6,980,(0,.07,0),0,None),(A['d12']+1.55,0,-6,900,(0,-.03,0),0,None),(A['d12']+2.5,-38,-20,900,(-.02,0,0),-2,None),(A['n12']-.3,2,-7,920,Z0,0,None),(A['n12']+.72,-38,-31,900,(-.03,.02,-.02),-3,None),(A['n12']+1.9,2,-7,920,Z0,0,None),
 (A['n13']+.25,17,-16,940,(0,.02,0),0,None),(A['d13']+.7,3,-9,900,Z0,0,None),(A['n14']+.45,34,-35,900,(.04,.02,-.02),3,None),(A['n14']+1.75,4,-9,900,(-.01,0,0),4,.75),(A['n15']+1.05,-19,-6,920,(0,.02,.0),2,.42),(A['n15']+2.2,4,-9,900,(-.01,0,0),4,.42),(A['d14']+.2,2,-7,910,(0,0,0),4,None),(A['n16']+.95,28,2,980,(0,.02,.0),5,None),(A['d15']+.5,3,-9,900,Z0,4,None),
 (A['n17']+1.15,42,-24,900,(.02,0,0),3,None),(A['d16']+.35,3,-9,900,Z0,4,None),(A['n18']+1.70,0,-19,1130,(0,.09,-.02),3,.55),(A['d17']+1.3,2,-10,930,(0,.02,0),4,.6),(A['n19']+2.2,0,-19,1130,(0,.08,-.02),3,.6),(A['n19']+4.1,2,-7,920,Z0,4,.6),
 (A['n20']+.8,-9,-25,930,(0,.02,-.01),3,.7),(A['d19']+.4,3,-8,930,Z0,4,.6),(A['n21']+1.9,19,-3,960,(0,.0,0),4,1.6),(A['d20']-.35,-3,-27,930,(0,.02,-.02),3,.8),(A['d21']-.35,0,-19,1150,(0,.10,-.02),3,.7),(A['n22']+1.1,0,-18,1230,(0,.11,-.02),3,2.4),
 (T.BREATH+.28,2,-9,930,(0,-.01,.01),2,.35),(T.BREATH+1.15,33,-8,930,(.02,-.01,0),1,1.35),(A['n23']+.18,2,-7,920,(0,-.02,.0),3,.40),(A['n23']+2.0,-16,-5,930,(0,.04,0),3,.45),(A['d22']-.35,17,-5,930,(0,.04,0),3,.55),(A['d22']+.95,3,-6,960,(0,.07,0),3,.45),
 (S0_+.02,3,-1,850,(0,-.08,.02),0,.17),(S0_+.55,4,-5,900,(0,-.06,.01),1,.6),(T.HIT[0],4,-3,890,(0,-.08,.01),0,.16),(T.HIT[1],3,-3,900,(0,-.08,.01),0,.16),(A['n24']+.2,4,-5,930,(0,-.05,0),3,.7),(A['d24']+.45,14,-1,960,(0,-.03,0),3,.9),(A['d24']+1.45,29,4,1160,(.01,.02,.01),3,.8),
 (C_+.05,-1,-19,980,(0,.0,.01),2,.22),(K_[0]-.02,-62,-4,850,(.05,-.02,.0),0,.42),(T.RUN-.72,-50,-23,870,(-.02,.0,-.01),-3,.28),(T.OPEN-.05,-66,-6,840,(-.05,.0,.0),-9,.22),(T.OPEN+.24,13,-17,850,(.05,.02,-.05),8,.56),(T.OPEN+.85,8,-10,870,(.0,.0,-.01),-2,.55),(T.OPEN+1.5,8,-10,870,Z0,0,.5),
 (T.SHUT+.25,4,-10,890,(0,.0,.01),0,1.0),(T.PICK-.45,33,-35,900,(.03,.01,-.01),0,.55),(T.PICK+.45,9,-41,900,(.0,.0,-.01),0,.55),(T.BUCKLE+.55,3,-9,900,(0,0,.01),0,.7),(A['o01']-1.0,29,4,1130,(.01,.02,.01),0,.8),(A['n28']+.2,3,-8,910,(0,0,.01),0,.9),(A['n28']+3.0,17,-16,950,(0,.02,0),0,.9),(A['o02']-.5,3,-8,920,(0,0,.01),0,.8),
 (T.DEAD+.05,17,-16,960,(0,.02,0),0,.5),(T.START-.50,27,-36,930,(.03,.03,-.02),0,.5),(T.START+.75,3,-8,900,(0,0,0),0,.6),(A['r01']+.35,17,-17,1180,(.01,.06,.0),0,.7),(A['o03']-1.0,4,-9,930,(0,0,0),0,.8),(A['o03']+.35,17,-17,1120,(.01,.04,.0),0,.6),(T.ROLL+1.05,2,-7,900,(0,0,0),0,.6)]
GZ.sort(key=lambda q:q[0])
def _calm(q):
    """he looks around like a tired man in a seat, not like an owl: smaller turns, hardly any tilt, hardly any zoom"""
    t,ya,pi,f,l,ro,d=q; back=R0-.3<t<TG+.05; near=P_-1.5<t<P_+.3; ya=ya if back or near else ya if abs(ya)<=18 else math.copysign(18+(abs(ya)-18)*.72,ya); pi=pi if back else -9+(pi+9)*.86; f=900+(f-900)*.45; return (t,ya,pi,f,tuple(x*.8 for x in l) if not back else l,ro*.3,d)
GZ=[_calm(q) for q in GZ]; SLOW=1.55
def _dur(a,b,d0=None):
    d=math.hypot(b[1]-a[1],(b[2]-a[2])); n=.42+.0125*d                                    # 20 degrees take two thirds of a second, 45 a whole one
    if d0 is None: return n
    return max(d0,min(n,d0*SLOW)) if not (S0_-.05<b[0]<T.HIT[1]+.1 or T.OPEN-.8<b[0]<T.OPEN+1.6 or R0-.3<b[0]<TG+.2) else d0*(1.25 if b[0]<S0_+.1 and b[0]>S0_-.05 else 1.)
_G=[]
for a,b in zip(GZ,GZ[1:]): _G.append((b[0],_dur(a,b,b[6]),np.array([b[1]-a[1],b[2]-a[2],b[3]-a[3],*[y-x for x,y in zip(a[4],b[4])],b[5]-a[5]],float)))
_B=np.array([GZ[0][1],GZ[0][2],GZ[0][3],*GZ[0][4],GZ[0][5]],float)
VO=None
def voice(t):
    """how loud Daniel (0) and Nina (1) speak at this moment, 0..1"""
    global VO
    if VO is None: f=os.path.join(HERE,'voice.npz'); VO=dict(np.load(f)) if os.path.exists(f) else dict(d=np.zeros(9999),n=np.zeros(9999))
    i=min(int(t*FPS),len(VO['d'])-1); return float(VO['d'][i]),float(VO['n'][i])
def wob(t,a,ph): return a*(math.sin(t*.61+ph)+.6*math.sin(t*1.04+ph*2.3)+.35*math.sin(t*2.3+ph*3.1))
EV=[]                                                                                    # knocks to the body: (time, yaw, pitch, roll [deg], sideways, ahead, up [m], Hz, fading time)
for q in ((A['d01']+1.86,0,.35,0,0,0,.002,6,.10),(ST1,0,-.25,0,0,0,-.001,6,.08),(ST2,0,-.4,0,0,0,-.002,6,.08),(T.LOCK,.1,.25,0,0,0,.001,8,.09),(TG+.95,.5,-.6,.4,0,0,-.004,2.6,.25),(T.HIT[0],.2,.9,.3,0,-.004,.006,5.5,.2),(T.HIT[1],-.3,.8,-.3,0,-.004,.006,5.5,.2),(S0_+.05,-.6,1.2,.6,0,-.012,.008,2.2,.45),*((k,-.6,.3,.5,.006,0,.002,8.,.13) for k in K_),(C_+.02,.4,.8,-.3,0,0,.004,4.,.2),(T.OPEN+.42,1.6,-1.8,2.2,0,0,-.012,1.6,.5),(T.SIT+.75,-1.2,1.4,1.4,0,0,.010,1.5,.55),(T.SHUT,.8,.7,-.5,0,0,.003,4.5,.25),(T.START+.35,.15,.3,.1,0,0,.002,8,.3),(T.ROLL+.2,0,.6,0,0,-.006,0,1.2,.7)): EV.append(q)
def tr(t):
    """the truck: hum, push of the air, rattle -> (strength of the shaking, sway)"""
    q=t-P_
    if not -4<q<3.6: return 0.,0.
    g=.35*math.exp(-((q+.9)/1.1)**2)+1.*math.exp(-((q-.28)/.34)**2)+.22*math.exp(-max(0,q-.5)/.8)*(q>.5); return g*1.45,(math.exp(-max(0,q)/.55)*math.sin(2*math.pi*1.55*(q+.05)) if q>-.05 else 0.)
def fear(t): return IP(t,[(0,.0),(A['d12'],.0),(A['n13'],.15),(E['n18'],.35),(E['n21'],.55),(T.BREATH,.9),(A['n23'],.7),(S0_,.7),(S0_+.1,1.6),(A['d24'],1.0),(C_,1.),(C_+.1,1.6),(T.OPEN+.6,1.2),(T.OPEN+1.5,0),(T.DUR,0)])
ALK=None
def alk(t):
    """less of it where the rendered arms leave no room (written by alk6.py)"""
    global ALK
    if ALK is None: f=os.path.join(HERE,'alk.npy'); ALK=np.load(f) if os.path.exists(f) else np.ones(9999)
    return float(ALK[min(int(t*FPS+.5),len(ALK)-1)])
def alive(t):
    """nobody holds his head like a tripod: he shifts his weight, leans a little, follows sounds -> yaw, pitch, tilt [deg], sideways, ahead [m]"""
    s=lambda f,p:math.sin(2*math.pi*f*t+p); return .70*s(.29,.4)+.42*s(.47,2.)+.16*s(.83,1.),.62*s(.23,1.1)+.40*s(.53,.3)+.14*s(.91,2.6),.16*s(.19,2.2)+.10*s(.41,.9),.0045*s(.21,.2)+.002*s(.49,1.7),.0050*s(.17,1.9)+.002*s(.44,.4)
def head(t):
    """-> azimuth, height, tilt [deg], lens [px], place of the eye [m], share of the look-back station 0..1"""
    v=_B.copy()
    for t0,d,dl in _G:
        if t<=t0: break
        x=(t-t0)/d; k=float(mj(x)); 
        if 1.<x<3.2 : k+=.022*math.sin((x-1.)/2.2*2*math.pi)*(1-(x-1.)/2.2)*min(1,30/(abs(dl[0])+abs(dl[1])+30))*1.6
        v=v+dl*k
    ya,pi,f,dx,dy,dz,ro=v; dv,nv=voice(t); fr=fear(t); gone=ss((t-T.OPEN-1.1)/.6)*(1-ss((t-T.SIT-.2)/1.)); him=t>T.SHUT; al=(1-gone)*(.55 if him else 1.)
    br=math.sin(2*math.pi*t*(.27+.0*fr)); q2=math.sin(2*math.pi*t*.62+1.); br=br*(1-min(1,fr))+q2*min(1,fr)*1.25
    ya+=al*(wob(t,.36,0)+dv*.55*math.sin(t*3.1)); pi+=al*(wob(t,.30,2)+.16*br-.85*dv*(.5+.5*math.sin(t*4.3+1.))); ro+=al*(wob(t,.14,4)+dv*.22*math.sin(t*2.3+2)); dx+=al*wob(t,.0035,1.3); dy+=al*wob(t,.004,3.3); dz+=al*(.0022*br)
    a0,a1,a2,a3,a4=alive(t); lq=al*(.6 if him else 1.)*alk(t); ya+=lq*a0; pi+=lq*a1; ro+=lq*a2; dx+=lq*a3; dy+=lq*a4
    if fr>0: g=min(1.6,fr)**1.5*al; ya+=g*.10*math.sin(t*57)+g*.07*math.sin(t*41+1); pi+=g*.11*math.sin(t*63+2)
    for t0,n,am in ((A['d02']+.1,1.6,.6),(A['d15']-.05,1.7,1.9),(A['d16']-.02,1.7,1.7),(A['d18']+.05,1.6,1.4),(A['d20']+.0,1.4,1.2)):          # shakes his head for no
        x=(t-t0)/n*2.6
        if 0<x<2.6: ya+=am*math.sin(2*math.pi*x*1.0)*math.sin(math.pi*x/2.6)
    for t0,am in ((A['d14']+.05,2.2),(A['d19']+.0,1.6),(E['n07']-.5,1.6),(A['d09']+.05,1.8),(E['n12']-.25,1.5),(A['o01']+.05,1.4),(A['o02']+.05,1.2)):                              # nods for yes
        x=(t-t0)/.62
        if 0<x<1: pi-=am*math.sin(math.pi*x)**2
    if A['d08']+.3<t<E['d08']+.6: x=(t-A['d08']-.3)/2.; dz+=.010*math.sin(math.pi*min(1,x))          # a deep breath
    for t0,a,b,c,sx,sy,sz,hz,d in EV:
        if t>t0: q=t-t0; w=math.exp(-q/d)*math.sin(2*math.pi*hz*q); ya+=a*w; pi+=b*w; ro+=c*w; dx+=sx*w; dy+=sy*w; dz+=sz*w
    g,sw=tr(t)
    if g: ya+=g*(.16*math.sin(t*83)+.10*math.sin(t*131+1)); pi+=g*(.24*math.sin(t*97+.4)+.13*math.sin(t*151)); ya+=.9*sw; ro+=.7*sw; dx+=.020*sw
    if t>T.START+.3: ya+=.018*math.sin(t*171); pi+=.024*math.sin(t*147)
    st=float(ss((t-(R0+.20))/.30)*(1-ss((t-(TG+.62))/.30)))                               # which of the two rendered head positions carries the picture
    y_,p_=math.radians(ya),math.radians(pi); nk=.045; e=EYE+np.array([dx,dy,dz])+np.array([math.sin(y_)*nk*1.0,(math.cos(y_)*math.cos(p_)-1)*nk,math.sin(p_)*nk*.8]); mv=float(ss((t-(R0-.12))/.95)*(1-ss((t-(TG+.20))/.95))); e=e+(EYE1-EYE-np.array([math.sin(math.radians(150))*nk,(math.cos(math.radians(150))-1)*nk,-.02]))*mv
    return ya,pi,ro,f,e,st
if __name__=='__main__':
    m=np.array([np.r_[head(i/FPS)[:4],head(i/FPS)[4],head(i/FPS)[5]] for i in range(int(T.DUR*FPS))]); w=np.hypot(np.diff(m[:,0]),np.diff(m[:,1]))*FPS; print('yaw',m[:,0].min().round(1),m[:,0].max().round(1),'pitch',m[:,1].min().round(1),m[:,1].max().round(1),'deg/s max',w.max().round(),'median',np.median(w).round(1)); d0=m[:,4:7]-EYE; d1=m[:,4:7]-EYE1; k=m[:,7]; print('offset from station 0',np.abs(d0[k<.01]).max(0).round(3),'station 1',np.abs(d1[k>.99]).max(0).round(3)); mid=(k>.3)&(k<.7); print('during change',d0[mid].round(3)[:3],d1[mid].round(3)[:3]); r=[x for x in range(5,len(w)) if w[x-5:x].max()<2.]; print('frames nearly still',len(r),'of',len(w))
