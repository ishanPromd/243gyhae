"""the two of them after Daniel is out of the car (F > 140.2), as numbers. Ghost 1: half in the car, then running after him with the pole behind, slowing down to a walk, standing over him, the pole going up and coming down (run, stop and blow are recorded movements: c35_22, c104_56, c79_01). Ghost 2: in the car, then already there where Daniel's head comes to rest."""
import one9 as N; from one9 import *; from bones9 import clip as clp,feet; import end9 as E; from scipy.ndimage import gaussian_filter1d as gf
HZ=60; FC=140.12                                                                        # up to here the old plan
# ================= in the car =================
_A0=_B0=None
def cp(s): return dict(s,D=s['D'].copy(),P=s['P'].copy(),H=dict(s['H']))
def car1(F):
    """the jacket is torn out of his fists; he turns his head after Daniel, his right arm goes out over the wheel to the open door"""
    global _A0
    s=cp(N.attack(FC)) if F>FC else cp(N.attack(F))
    if F<=FC: return s
    D,P=s['D'],s['P']; k=ease(F,140.55,.8); m=ease(F,141.35,.9); q=F-FC; sw=.012*math.sin(q*2.6)
    turnhead(D,-.85*k-.10*m+.03*noise(F,.7,8),-.10*k,.16*k+.05*math.sin(q*1.7)); spine_(D,(0,0,1),-.20*k,(0,.2,.3,.5,0,0)); P[:]=fk(D,P[0]+np.array([-.05*k+sw,-.03*k,-.01*k]))
    for x in SD: legs_kneel(D,P,x,P[0])
    H0=s['H']; p0,y0,z0,f0=H0['r']; o=ease(F,140.42,.14); g=ease(F,140.62,.55); r=ease(F,141.5,.8); p=np.asarray(p0)*(1-g)+g*np.array([-.60,.40,1.10])+np.array([-.05,-.05,.04])*r*g+jj(F,.004,2.2,12); ik(D,P,'r',p,(-.5,.5,.6)); fd=nz(P[IX['hand_r']]-P[IX['lowerarm_r']]); y=nz(np.asarray(y0)*(1-g)+g*nz(fd+np.array([0,0,-.12+.10*r]))); z=np.asarray(z0)*(1-g)+g*nz(np.array([-.10,.25,-.96])); z=nz(z-y*(z@y)); f=FP(f0)*(1-o)+FP('reach')*o; f=f*(1-r)+fmix('reach','claw',.6)*r; s['H']['r']=(P[IX['hand_r']].copy(),y,z,f)
    p0,y0,z0,f0=H0['l']; g=ease(F,140.70,.6); yd=nz(np.array([-.25,-.96,-.10])); p1,y1,z1=N.palmat((-.10,.66,1.055),yd,np.array([0,-.12,-1.])); p=np.asarray(p0)*(1-g)+p1*g+np.array([0,.02,.05])*math.sin(A.pi*g); y=nz(np.asarray(y0)*(1-g)+y1*g); z=np.asarray(z0)*(1-g)+z1*g; z=nz(z-y*(z@y)); ik(D,P,'l',p,(.9,.35,.2)); s['H']['l']=(P[IX['hand_l']].copy(),y,z,FP(f0)*(1-g)+FP('flat')*g); s['pipe']=None; s['rod']={}; return s
def car2(F):
    """the one behind the seat leans after him: round the side of the seat, one arm out towards the door"""
    s=cp(N.two(min(F,FC)))
    if F<=FC: return s
    D,P=s['D'],s['P']; k=ease(F,140.50,.75); q=F-FC; hip=P[0]+np.array([-.16*k,.05*k+.006*math.sin(q*2.1),-.02*k]); spine_(D,(0,1,0),-.12*k,(0,.3,.3,.4,0,0)); spine_(D,(0,0,1),.32*k,(0,.2,.3,.5,0,0)); turnhead(D,.62*k,.10*k,-.10*k+.03*math.sin(q*1.3)); P[:]=fk(D,hip); H0=s['H']
    p0,y0,z0,f0=H0['r']; o=ease(F,140.36,.16); g=ease(F,140.52,.6); p=np.asarray(p0)*(1-g)+g*np.array([-.30,-.02,1.17])+jj(F,.004,2.,5); y=nz(np.asarray(y0)*(1-g)+g*np.array([-.80,.56,-.20])); z=np.asarray(z0)*(1-g)+g*np.array([-.10,-.2,-.97]); z=nz(z-y*(z@y)); ik(D,P,'r',p,(.6,-.2,.6)); s['H']['r']=(P[IX['hand_r']].copy(),y,z,FP(f0)*(1-o)+FP('reach')*o)
    p0,y0,z0,f0=H0['l']; g=ease(F,140.60,.65); p=np.asarray(p0)*(1-g)+g*np.array([-.56,.17,1.10])+jj(F,.004,2.3,8); ik(D,P,'l',p,(-.5,-.4,.6)); fd=nz(P[IX['hand_l']]-P[IX['lowerarm_l']]); y=nz(np.asarray(y0)*(1-g)+g*nz(fd+np.array([0,.10,-.10]))); z=np.asarray(z0)*(1-g)+g*np.array([-.25,-.1,-.96]); z=nz(z-y*(z@y)); o=ease(F,140.40,.18); s['H']['l']=(P[IX['hand_l']].copy(),y,z,FP(f0)*(1-o)+fmix('reach','claw',.5)*o); return s
# ================= after him =================
def turned(n,i0,i1):
    """a recorded piece, turned so that he moves towards -y: turns, height of the hips, speed (pictures 60 a second)"""
    D,H,S=clp(n); v=(H[i1-1,:2]-H[i0,:2]); a=-math.pi/2-math.atan2(v[1],v[0]); Z=Zt(a); return Z[None,None]@D[i0:i1],H[i0:i1,2],np.linalg.norm(np.gradient(gf(H[:,:2],3.,axis=0),1/60,axis=0),axis=1)[i0:i1]
def dist(a,b): return (1-np.abs((r2q(a)*r2q(b)).sum(-1)))
WGH=np.ones(len(BO)); WGH[[IX[x+s] for x in ('thigh_','calf_','foot_') for s in SD]]=3.
def loop(D,z,v,lo,hi):
    """one stride that can be repeated without a jump"""
    best=min(((float((dist(D[i],D[i+p])*WGH).sum()+(z[i]-z[i+p])**2*4),i,p) for p in range(lo,hi) for i in range(0,len(D)-p-9)),key=lambda q:q[0]); _,i,p=best; b=8; C=D[i:i+p].copy(); Cz=z[i:i+p].copy(); k=(np.arange(b)+.5)/b; k=k*k*(3-2*k)
    C[:b]=mix(D[i+p:i+p+b],D[i:i+b],k[:,None,None]); Cz[:b]=z[i+p:i+p+b]*(1-k)+z[i:i+b]*k; return C,Cz,float(v[i:i+p].mean()),best
def run_():
    """the whole way as arrays from T0 on: turns, hips (x, y, z)"""
    D,z,v=turned('c35_22',14,78); C,Cz,vr,b=loop(D,z,v,34,54); S,sz,sv=turned('c104_56',6,150); p=len(C)
    T0,T1=143.0,153.75; TS=147.62; n0=int((TS-T0)*60); RT=1.10                              # TS: he begins to slow down
    q=min(((float((dist(C[i],S[j])*WGH).sum()+(Cz[i]-sz[j])**2*4),i,j) for i in range(p) for j in range(0,22)),key=lambda x:x[0]); _,ie,j0=q
    ph=(ie+(np.arange(n0+1)-n0)*RT)%p; a=ph.astype(int); k=(ph-a)[:,None,None]; R=mix(C[a],C[(a+1)%p],k); Rz=Cz[a]*(1-k[:,0,0])+Cz[(a+1)%p]*k[:,0,0]; Rv=np.full(n0+1,vr*RT)
    # the walk to melt into: a slow step at about one metre a second
    best=None
    for j in range(j0+62,j0+92):
        for i in range(150,150+80):
            c=float((dist(S[j],N.WD_[i])*WGH).sum()+(sz[j]-N.WX_[i,2])**2*4)
            if best is None or c<best[0]: best=(c,j,i)
    c,j1,iw=best; b=16; kk=np.linspace(0,1,b); kk=kk*kk*(3-2*kk); wv=np.linalg.norm(np.gradient(N.WX_[:,:2],1/60,axis=0),axis=1); wv=gf(wv,4.); n2=int((T1-T0)*60)
    St,Sz,Sv=S[j0:j1].copy(),sz[j0:j1].copy(),sv[j0:j1].copy(); X=np.concatenate([R,St[1:]]); Z_=np.r_[Rz,Sz[1:]]; V=np.r_[Rv,Sv[1:]]
    m=min(b,len(St)-1); k=(np.arange(m)+1)/(m+1); k=k*k*(3-2*k); X[n0+1:n0+1+m]=mix(C[(ie+np.arange(1,m+1))%p],St[1:m+1],k[:,None,None]); Z_[n0+1:n0+1+m]=Cz[(ie+np.arange(1,m+1))%p]*(1-k)+Sz[1:m+1]*k; V[n0+1:n0+1+m]=vr*RT*(1-k)+Sv[1:m+1]*k
    n1=len(X); W=N.WD_[iw:iw+n2]; w=mix(S[j1:j1+b],W[:b],kk[:,None,None]); X=np.concatenate([X,w,W[b:]])[:n2]; Z_=np.r_[Z_,sz[j1:j1+b]*(1-kk)+N.WX_[iw:iw+b,2]*kk,N.WX_[iw+b:iw+n2,2]][:n2]; V=np.r_[V,sv[j1:j1+b]*(1-kk)+wv[iw:iw+b]*kk,wv[iw+b:iw+n2]][:n2]; V=gf(V,3.); T=T0+np.arange(len(X))/60
    print('loop',b,'speed',round(vr*RT,2),'join run-stop',q,'join stop-walk',best,'walk from',round(T[n1],2),'pictures',len(X)); y=-np.r_[0,np.cumsum(V[:-1])]/60; return T,X,Z_,V,y,n0,n1
_R=None
YEND=E.YT+1.36                                                                             # where he comes to stand over him
def way():
    """turns, hips, pole over the whole way, prepared once"""
    global _R
    if _R is not None: return _R
    T,X,z,V,y,n0,n1=run_(); y=y-np.interp(153.35,T,y)+YEND; f=np.clip((V-1.1)/2.6,0,1); f=gf(f,6.); x=np.interp(T,[143.,146.5,148.5,151.,153.7],[-1.72,-1.95,-2.12,-2.22,-2.25]); O=[];Ds=[]
    F_=feet(X,z)[...,2].min((1,2)); off=gf(np.minimum(F_,.05),8.); on=np.arange(len(T))>=n0+20; z=z-np.where(on,F_,0)*np.clip((np.arange(len(T))-n0-20)/20,0,1); lo=(F_*(~on)+1*on).min(); z=z-lo*(1-np.clip((np.arange(len(T))-n0-20)/20,0,1))
    ph=np.cumsum(V)/60/1.45*math.pi
    for i,F in enumerate(T):
        D=X[i].copy(); lean_(D,F,1.,.5*f[i]); spine_(D,(1,0,0),.13*f[i],(.10,.30,.30,.30,-.4,-.5)); turnhead(D,0.,-.10*f[i]-.05,.05*math.sin(F*1.3)); root=np.array([x[i],y[i],z[i]]); P=fk(D,root); sh=P[IX['upperarm_r']]; b=.19+.10*f[i]; La=.700; a_=math.radians(23-6*f[i]); h=np.array([-math.sin(a_),math.cos(a_)]); c=np.array([sh[0]-.075-.02*f[i],sh[1]+b,0]); q=c[:2]-sh[:2]; c[2]=sh[2]-math.sqrt(La**2-float(q@q)); O.append([*c,*h,f[i]]); Ds.append((D,root))
    O=np.array(O); O[:,:3]=np.stack([gf(O[:,k],2.5) for k in range(3)],1); tip=[]
    r=np.random.default_rng(5); hop=np.zeros(len(T)); t=0.
    while t<T[-1]-T[0]:                                                                    # running, the end of the steel jumps over the road and comes down again and again
        i=int(t*60); g=f[min(i,len(f)-1)]; L=r.uniform(.12,.26)*(.35+.65*g); A_=r.uniform(.4,1.)*.075*g; n=int(L*60)+2; u=np.linspace(0,1,n); e=min(len(hop),i+n); hop[i:e]=np.maximum(hop[i:e],(4*u*(1-u)*A_)[:e-i]); t+=L*(1. if g>.2 else 1.6)
    _R=(T,Ds,O,hop,V,n0,n1); return _R
def after(F):
    T,Ds,O,hop,V,_,_=way(); u=(F-T[0])*60; a=int(np.clip(u,0,len(T)-2)); k=float(np.clip(u-a,0,1)); D=mix(Ds[a][0],Ds[a+1][0],k); root=Ds[a][1]*(1-k)+Ds[a+1][1]*k; o=O[a]*(1-k)+O[a+1]*k; hp_=hop[a]*(1-k)+hop[a+1]*k; P=fk(D,root); H={}; f=o[5]
    for s in SD:                                                                          # no sole under the road
        fo=IX['foot_'+s]; lo=(P[fo]+(D[fo]@N.SOLE_.T).T)[:,2].min()
        if lo<0: R=D[fo].copy(); legik(D,P,s,P[fo]+[0,0,-lo],D[IX['thigh_'+s]]@np.array([0,-1.,0]),R)
    c=o[:3]; l=math.sqrt(TIPW**2-(c[2]-.022-hp_)**2); tip=np.array([*(c[:2]+nz(o[3:5])*l),.022+hp_]); d=nz(tip-c); H['r']=(*hold(D,P,'r',c,d,-1,(-.35,.9,.1)),'rod')
    w=P[IX['hand_l']]; fo=nz(w-P[IX['lowerarm_l']]); n=nz(np.cross(fo,[0,1.,0])); z=nz(-n+fo*(n@fo)); g=ease(F,E.LOOK2+.10,.40)*(1-ease(F,E.SLIP+.10,.45))                        # his free hand reaches for Daniel's back
    if g>0: p=np.array(w)*(1-g)+g*(P[IX['upperarm_l']]+np.array([-.10,-.60,-.02])+jj(F,.02,3.,4)); y=nz(fo*(1-g)+g*np.array([-.12,-.97,.12])); z=z*(1-g)+g*np.array([0,-.15,-.98]); z=nz(z-y*(z@y)); ik(D,P,'l',p,(.6,.1,-.7)); H['l']=(P[IX['hand_l']].copy(),y,z,fmix('rest','claw',.85*g))
    else: H['l']=(w.copy(),fo,z,fmix('rest','fist',.5*f))
    return dict(D=D,P=P,H=H,wide=1,pipe=(c-d*NEARE,c+d*TIPW),rod={'r':(c,d,-1,1.)})
N.SOLE_=np.array([[0,.075,-.09],[0,-.185,-.09]])
# ================= over him =================
_D9,_H9,_=clp('c79_01'); _H9=_H9@Zt(-math.radians(N._fa)).T; TC=N.TC[1]; TM2=1.12; BK2=LPW-TM2
WU=N.PC([E.LIFT-1.2,E.LIFT,156.2,158.4,160.4,161.6,E.HIT-.34,E.HIT-.27,E.HIT],[-1.30,-1.22,-1.02,-.66,-.44,-.385,-.36,-.33,0.])                   # slowly up, up there he waits, down in a third of a second
PD=[(-1.30,(-.42,.80,-.42)),(-1.02,(-.45,.86,-.22)),(-.80,(-.50,.72,.34)),(-.60,(-.60,.46,.64)),(-.44,(-.62,.26,.74)),(-.36,(-.66,.28,.70)),(-.25,(-.56,.34,.75)),(-.14,(-.30,.18,.93)),(-.07,(-.06,-.30,.95)),(0,(0,-.86,-.51)),(.1,(0,-.86,-.51))]; _pd2=N.PC([q[0] for q in PD],np.array([q[1] for q in PD])); D0=nz(_pd2(0.))
_tg=E.eye(E.HIT)+np.array([.02,0,.03]); _c0=(N.CP[TC,IX['hand_l']]+N.CP[TC,IX['hand_r']])/2+np.array([0,-.06,0]); ZH=float(_H9[TC,2])+.055
_h0=_tg-D0*.93-_c0; ROOTH=np.array([_h0[0],_h0[1],ZH])                                     # where his hips stand so that the steel comes down on the lens
FT_={s:fk(CD[TC-40:TC-39],np.zeros((1,3)))[0][IX['foot_'+s]]+_H9[TC-40]*[1,1,0]-_H9[TC]*[1,1,0]+ROOTH*[1,1,0] for s in SD}
def over(F):
    w=float(WU(np.clip(F,E.LIFT-1.2,E.HIT+.02))); x=TC+60*w; D,c=cl(x); D=D.copy(); a=int(x); k=x-a; h=(_H9[a]*(1-k)+_H9[a+1]*k)-_H9[TC]; br=math.sin(F*1.9); root=ROOTH+np.array([h[0],h[1],h[2]])+np.array([.012*math.sin(F*.9),.008*math.sin(F*1.3),.004*br]); q=ease(F,E.HIT-.30,.30)
    spine_(D,(1,0,0),.05*(1-q)+.10*q+.012*br); P=fk(D,root); t=ROOTH; dz=root[2]-t[2]; dn=E.eye(F)-P[IX['Head']]; an=math.atan2(-dn[2],math.hypot(dn[0],dn[1])); hx=D[IX['Head']]@np.array([0,-1.,0]); now=math.atan2(-hx[2],math.hypot(hx[0],hx[1])); turnhead(D,.05*noise(F,.5,4),(an*.80-now)*.85*(1-.4*q),.16*ease(F,156.8,1.6)*(1-ease(F,160.6,.8))+.03*noise(F,.4,2)); P=fk(D,root)
    for s in SD: an_=FT_[s].copy(); an_[2]=.088; legik(D,P,s,an_,D[IX['thigh_'+s]]@np.array([0,-1.,0]),Zt(g_(s)*.22)[...] if False else rot((0,0,1),g_(s)*.20))
    d=nz(_pd2(w)+.02*np.array([noise(F,.9,1),noise(F,.8,2),0])*(1-q)); c=(P[IX['hand_l']]+P[IX['hand_r']])/2+np.array([0,-.06,0])
    for s in SD: pass
    lo=.030
    for e in (TM2,-BK2):
        zz=c[2]+d[2]*e
        if zz<lo: c=c+np.array([0,0,lo-zz])*(.5 if e>0 else 1.); 
    H={}; H['r']=(*hold(D,P,'r',c+d*.15,d,1,(-.9,.1,-.4)),'rod'); H['l']=(*hold(D,P,'l',c-d*.15,d,1,(.9,.1,-.4)),'rod'); return dict(D=D,P=P,H=H,wide=1,pipe=(c-d*BK2,c+d*TM2),rod={'r':(c+d*.15,d,1,1.),'l':(c-d*.15,d,1,1.)})
# ================= the other one is already there =================
def there(F):
    """he stands quite still in the dark behind Daniel's head, hands hanging, and slowly bows his head"""
    e=E.eye(E.TOUCH); D=np.repeat(Zt(math.pi)[None],len(BO),0); X=(1,0,0); sw=math.sin(F*1.1); b=ease(F,E.UPB+.20,1.5)
    for q,k in (('spine_01',.25),('spine_02',.5),('spine_03',.8),('neck_01',1.6),('Head',2.4)): D[IX[q]]=rot(X,-(.06+.14*b)*k+.006*sw*k)@Zt(math.pi)
    for s in SD:
        for q in ('clavicle_','upperarm_','lowerarm_','hand_'): D[IX[q+s]]=D[IX['spine_03']]
    D[IX['Head']]=rot((0,1,0),.10*b)@D[IX['Head']]; root=np.array([e[0]+.03,YB2,.955+.055]); P=fk(D,root); H={}
    for s in SD:
        g=-g_(s); an=np.array([root[0]+g*.135,YB2+(.03 if s=='l' else -.04),.088]); legik(D,P,s,an,(g*.12,1.,0),rot((0,0,1),math.pi+g*-.16))
        a=P[IX['upperarm_'+s]]; p=a+np.array([g*.10,.09+.01*sw,-.545]); ik(D,P,s,p,(g*.4,-.9,.0)); w=P[IX['hand_'+s]].copy(); f=nz(w-P[IX['lowerarm_'+s]]); y=nz(f+np.array([0,.12,-.1])); z=np.array([-g*.9,-.15,0]); z=nz(z-y*(z@y)); H[s]=(w,y,z,fmix('rest','claw',.35+.25*ease(F,E.UPB+.6,.8)))
    return dict(D=D,P=P,H=H,pipe=None)
YB2=float(E.eye(E.TOUCH)[1])-.52                                                          # so far behind his eyes the ankles stand: the tips of the boots touch his head
RGA=[(139.4,142.75),(143.1,153.6),(E.LIFT-.55,E.HIT+.05)]; RGB=[(139.4,142.75),(152.3,155.3)]
def one(F):
    if F<142.8: return car1(F)
    if F<153.65: return after(F) if F>143.05 else None
    return over(F) if E.LIFT-.7<F<E.HIT+.1 else None
def two(F):
    if F<142.8: return car2(F)
    return there(F) if 152.2<F<155.4 else None
if __name__=='__main__':
    T,Ds,O,hop,V,n0,n1=way(); print('YEND',round(YEND,2),'YB2',round(YB2,2),'hips over him',ROOTH.round(2),'eye',E.eye(E.HIT).round(2),'feet',{s:FT_[s].round(2).tolist() for s in SD})
    for F in np.arange(144.3,153.6,.35): s=after(F); print(round(F,2),'y',s['P'][0].round(2),'Daniel',round(E.eye(F)[1],2),'away',round(s['P'][0][1]-E.eye(F)[1],2),'speed',round(float(np.interp(F,T,V)),2),'fist',s['pipe'][0].round(2),'end',s['pipe'][1].round(2),'soles',min((s['P'][IX['foot_'+q]]+(s['D'][IX['foot_'+q]]@N.SOLE_.T).T)[:,2].min() for q in SD).round(3))
    for F in (154.4,155,156,157,158,159,160,161,162,162.3,162.4,162.5,162.6): s=over(F); print(F,'hip',s['P'][0].round(2),'head',s['P'][IX['Head']].round(2),'pipe',s['pipe'][0].round(2),s['pipe'][1].round(2),'feet',s['P'][IX['foot_l']].round(2),s['P'][IX['foot_r']].round(2))
