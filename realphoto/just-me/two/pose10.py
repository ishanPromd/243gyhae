"""all postures of the two, prepared once: elbows where they are comfortable (forearm and wrist never turn further than a real one), shoulders that come along. python pose10.py -> pose_A.npz pose_B.npz"""
import sys,os; from one9 import *; from man import ARM,frame3,rv as rv1; HZ=60
RG=dict(A=[(61.5,71.7),(88.5,A.GONE-.01),(115.0,A.CUT+.4)],B=[(A.RISE-.04,A.CUT+.4)])
nzv=lambda v:v/(np.linalg.norm(v,axis=-1,keepdims=True)+1e-12)
def fr3(d,h): d=nzv(d); h=nzv(h-d*(h*d).sum(-1,keepdims=True)); return np.stack([h,d,np.cross(h,d)],-1)
def ang(R): return np.arccos(np.clip((np.trace(R,axis1=-2,axis2=-1)-1)/2,-1,1))
def twi(R,ax):
    """turn about ax, and the rest"""
    w=np.sqrt(np.maximum(0,1+np.trace(R,axis1=-2,axis2=-1)))/2; v=np.stack([R[...,2,1]-R[...,1,2],R[...,0,2]-R[...,2,0],R[...,1,0]-R[...,0,1]],-1)/(4*np.maximum(w,1e-4))[...,None]; t=2*np.arctan2(v@ax,w); t=(t+np.pi)%(2*np.pi)-np.pi; return t,2*np.arccos(np.clip(np.sqrt(w*w+(v@ax)**2),0,1))
def carry(e,a,b):
    """e, taken along by the smallest turn from direction a to direction b"""
    v=np.cross(a,b); c=(a*b).sum(-1,keepdims=True); return e*c+np.cross(v,e)+v*(v*e).sum(-1,keepdims=True)/np.maximum(1+c,.02)
def frames(d,C):
    """from where the elbow's angle is counted: never turns over by itself, whatever way the arm points"""
    e=np.zeros_like(d); y=C[0]@np.array([0.,1.,.01]); e[0]=nz(np.cross(d[0],y))
    for i in range(1,len(d)): x=carry(e[i-1],d[i-1],d[i]); e[i]=nz(x-d[i]*(x@d[i]))
    return d,e
from scipy.ndimage import gaussian_filter1d as gf
NP=48; PH=np.arange(NP)/NP*2*np.pi; NR=36; RH=np.arange(NR)/NR*2*np.pi; dg=np.degrees
def cost(q,a,w,y,z,C,hint,ph,ref):
    """how unnatural an arm is for elbows all around -> cost (N,len(ph)), forearm turn, wrist, upper arm turn, frames"""
    M=ARM[q]; g=g_(q); L1,L2=M['L1'],M['L2']; d=w-a; r=np.linalg.norm(d,axis=1); r2=np.minimum(r,.997*(L1+L2)); d=nzv(d); ca=np.clip((L1*L1+r2*r2-L2*L2)/(2*L1*r2),-1,1); sa=np.sqrt(1-ca**2); e1=carry(ref[1],ref[0],d); e1=nzv(e1-d*(e1*d).sum(1,keepdims=True)); e2=np.cross(d,e1); h=np.cos(ph)[None,:,None]*e1[:,None]+np.sin(ph)[None,:,None]*e2[:,None]; E=a[:,None]+d[:,None]*(L1*ca)[:,None,None]+h*(L1*sa)[:,None,None]
    ud,fd=nzv(E-a[:,None]),nzv(w[:,None]-E); ax=np.cross(ud,fd); sm_=np.linalg.norm(ax,axis=-1); ax=np.where((sm_>.02)[...,None],nzv(ax),nzv(np.cross(ud,-h))); Rf=fr3(fd,ax)@M['Ff'].T; y=nzv(y); z=nzv(z-y*(z*y).sum(1,keepdims=True)); Rh=np.stack([np.cross(y,z),y,z],-1)@M['Mh'].T; Q=np.swapaxes(Rf,-1,-2)@Rh[:,None]; t,sw=twi(Q,M['fa'])
    Ru=fr3(ud,ax)@M['Fu'].T; n0=np.einsum('nij,j->ni',C,M['ua']); c=(n0[:,None]*ud).sum(-1); v=np.cross(np.broadcast_to(n0[:,None],ud.shape),ud); K=np.zeros(v.shape[:-1]+(3,3)); K[...,0,1]=-v[...,2];K[...,0,2]=v[...,1];K[...,1,0]=v[...,2];K[...,1,2]=-v[...,0];K[...,2,0]=-v[...,1];K[...,2,1]=v[...,0]; Rn=(np.eye(3)+K+K@K/np.maximum(1+c,.05)[...,None,None])@C[:,None]; tu,_=twi(np.swapaxes(Rn,-1,-2)@Ru,M['ua'])
    el=np.einsum('nji,npj->npi',C,E-a[:,None]); inn=np.clip(-(el[...,0]*g)-.02,0,1)/.05                                                        # an elbow does not go through the ribs
    hd=nzv(hint-a-d*((hint-a)*d).sum(1,keepdims=True)); ho=1-(h*hd[:,None]).sum(-1); K_=(np.clip(np.abs(dg(t))-45,0,None)/18)**2+.25*(dg(t)/60)**2+(np.clip(dg(sw)-38,0,None)/14)**2+.3*(dg(sw)/50)**2+(np.clip(np.abs(dg(tu)+10)-60,0,None)/25)**2+.12*(dg(tu)/60)**2+3*inn**2+.5*ho
    return K_,dg(t),dg(sw),dg(tu),(a,d,L1*ca,L1*sa,e1,e2,np.maximum(0,r-(L1+L2)))
def circ(n,deg): x=np.arange(n)*2*np.pi/n; D_=np.abs(x[:,None]-x[None]); D_=np.minimum(D_,2*np.pi-D_); return (D_/np.radians(deg))**2*.5
def comfy(q,a,w,y,z,C,hint):
    """a,w: shoulder and wrist (N,3); y,z: hand; C: chest (N,3,3); hint: elbow as first drawn -> elbows"""
    K_,t,sw,tu,(a,d,la,lh,e1,e2,far)=cost(q,a,w,y,z,C,hint,PH,frames(nzv(w-a),C)); N=len(a); J=np.zeros((N,NP),int); S=K_[0].copy(); T_=circ(NP,6.)
    for i in range(1,N): X=S[None]+T_; J[i]=X.argmin(1); S=X.min(1)+K_[i]
    k=np.zeros(N,int); k[-1]=S.argmin()
    for i in range(N-1,0,-1): k[i-1]=J[i,k[i]]
    f=gf(np.unwrap(PH[k]),3.,mode='nearest'); h=np.cos(f)[:,None]*e1+np.sin(f)[:,None]*e2; i=np.arange(N); return a+d*la[:,None]+h*lh[:,None],t[i,k],sw[i,k],tu[i,k],far
OBL=np.radians(30.)                                                                      # a pipe lies slantwise in a fist, up to this much
def rodhand(q,c,d,th,E,ro,u1):
    """the fist of side q round the rod (c, d), rolled by ro round it, for an elbow at E -> wrist, fingers, palm"""
    g=g_(q); u2=np.cross(d,u1); y=np.cos(ro)[...,None]*u1+np.sin(ro)[...,None]*u2; z=np.cross(d,y)*(th*(1 if g<0 else -1))[:,None]; f=nzv(c-y*MN.RODY-z*MN.RODZ-E); a=np.arcsin(np.clip((f*d).sum(1),-1,1)); a=np.sign(a)*np.minimum(np.abs(a)*.5,OBL); y2=y*np.cos(a)[:,None]+d*np.sin(a)[:,None]; return c-y2*MN.RODY-z*MN.RODZ,y2,z
def grip(q,a,c,d,th,C,hint,use):
    """elbow and roll of the fist round the rod, together, over the whole time -> roll"""
    st=2; ii=np.arange(0,len(a),st); a,c,d,th,C,hint=[x[ii] for x in (a,c,d,th,C,hint)]; N=len(a); u=np.zeros((N,3)); x=np.array([0,0,-1.]) if abs(d[0,2])<.9 else np.array([0,-1.,0])
    for i in range(N): x=nz(x-d[i]*(x@d[i])); u[i]=x
    p2=PH[::2]; n2=len(p2); E=hint; ref=frames(nzv(c-a),C)
    for it in range(2):
        K_=np.stack([cost(q,a,*rodhand(q,c,d,th,E,np.full(N,r),u),C,hint,p2,ref)[0] for r in RH],1)                       # (N, roll, elbow)
        K_=K_*np.where(use[ii],1.,.02)[:,None,None]; T1=circ(NR,3.*st); T2=circ(n2,6.*st); J1=np.zeros((N,NR,n2),int); J2=np.zeros((N,NR,n2),int); S=K_[0].copy()
        for i in range(1,N): X=S[:,None,:]+T2[None]; J2[i]=X.argmin(2); X=X.min(2); Y=X[None]+T1[:,:,None]; J1[i]=Y.argmin(1); S=Y.min(1)+K_[i]
        r_,e_=np.unravel_index(S.argmin(),S.shape); R_=np.zeros(N,int); E_=np.zeros(N,int); R_[-1],E_[-1]=r_,e_
        for i in range(N-1,0,-1): r1=J1[i,R_[i],E_[i]]; e1=J2[i,r1,E_[i]]; R_[i-1],E_[i-1]=r1,e1
        ro=gf(np.unwrap(RH[R_]),3.,mode='nearest'); w,y,z=rodhand(q,c,d,th,E,ro,u); _,_,_,_,(A_,d_,la,lh,e1,e2,_)=cost(q,a,w,y,z,C,hint,p2[:1],ref); f=gf(np.unwrap(p2[E_]),2.,mode='nearest'); E=A_+d_*la[:,None]+(np.cos(f)[:,None]*e1+np.sin(f)[:,None]*e2)*lh[:,None]
    N0=np.arange(len(use)); it=lambda X:np.stack([np.interp(N0,ii,X[:,k]) for k in range(X.shape[1])],1); return np.interp(N0,ii,ro),nzv(it(u)),it(E)
LOG={}; DRAG=lambda a:a<110 or 142.9<a<152                                              # the stretches in which he drags the pole behind him
def fillin(L):
    """where nothing is held, the last value stays"""
    o=[]; l=next((x for x in L if x is not None),np.array([0,0,1.]))
    for x in L: l=l if x is None else x; o.append(np.array(l,float))
    return np.array(o)
def bank(n,rg,verbose=1):
    fn=one if n=='A' else two; O=[]
    for a_i,(a,b) in enumerate(rg):
        T=np.arange(math.ceil(a*HZ),math.floor(b*HZ)+1)/HZ; S=[fn(F) for F in T]; ok=[s is not None for s in S]; T=T[ok]; S=[s for s in S if s]; D=np.array([s['D'] for s in S]); P=np.array([s['P'] for s in S]); H={}
        for q in SD:
            rd=[s.get('rod',{}).get(q) for s in S]; rw=np.array([0. if r is None else r[3] for r in rd])[:,None]; rc,rdv=[fillin([None if r is None else r[j] for r in rd]) for j in (0,1)]; rth=np.array([1. if r is None else r[2] for r in rd])
            w,y,z=[np.array([s['H'][q][j] for s in S],float) for j in range(3)]; f=np.array([MN.HV_(s['H'][q][3]) for s in S]); ia,ie,iw,ic=[IX[k+q] for k in ('upperarm_','lowerarm_','hand_','clavicle_')]; M=ARM[q]; C=D[:,ic]; ct=P[:,ic]; a0=ct+np.einsum('nij,j->ni',C,OFF[ia]); a=P[:,ia]; d=w-a; r=np.linalg.norm(d,axis=1); up=np.clip(np.einsum('nji,nj->ni',C,d)[:,2]/.62,0,1); ex=np.clip((r/(M['L1']+M['L2'])-.72)/.28,0,1)*.040*(0. if DRAG(T[0]) else 1.); v=np.einsum('nij,j->ni',C,np.array([0,0,1.])); a=a+gf(d/r[:,None]*(ex*np.clip((.055-np.linalg.norm(a-a0,axis=1))/.04,0,1))[:,None]+v*(up*.045)[:,None],2.5,axis=0,mode='nearest')
            C2=np.array([turn(nz(x),nz(y_))@c for x,y_,c in zip(a0-ct,a-ct,C)]); hint=P[:,ie]
            if rw.max()>0:
                ro,u1,E=grip(q,a,rc,rdv,rth,C,hint,rw[:,0]>.3); u1=nzv(u1-rdv*(u1*rdv).sum(1,keepdims=True)); wr,yr,zr=rodhand(q,rc,rdv,rth,E,ro,u1); w=w*(1-rw)+wr*rw; y=nzv(y*(1-rw)+yr*rw); z=z*(1-rw)+zr*rw; z=nzv(z-y*(z*y).sum(1,keepdims=True)); hint=hint*(1-rw)+E*rw
            if rw.max()>0 and DRAG(T[0]):                                                      # the arm that drags the pole is long, its shoulder is not pulled out of its place
                d=w-a; r=np.linalg.norm(d,axis=1); a=a-d/r[:,None]*gf(np.clip(.975*(M['L1']+M['L2'])-r,0,.06),4.,mode='nearest')[:,None]; C2=np.array([turn(nz(x),nz(y_))@c for x,y_,c in zip(a0-ct,a-ct,C)])
            E,tw,sw,tu,far=comfy(q,a,w,y,z,C,hint)
            LOG[n,q,a_i]=(T,tw,sw,tu); P[:,ia]=a; P[:,ie]=E; P[:,iw]=w; D[:,ic]=C2; H[q]=(w,y,z,f)
            if verbose:
                for lab,m in (('',slice(None)),): print(n,q,f'{T[0]:.1f}-{T[-1]:.1f}','forearm turn',np.percentile(np.abs(tw),(50,95,100)).round(),'wrist',np.percentile(sw,(50,95,100)).round(),'upper arm turn',np.percentile(np.abs(tu),(50,95,100)).round(),'too far',far.max().round(3),'worst at',T[np.argmax(np.maximum(np.abs(tw)-75,sw-55))].round(2),'far at',T[np.argmax(far)].round(2))
        pp=np.array([np.r_[s['pipe'][0],s['pipe'][1]] if s.get('pipe') is not None else np.full(6,np.nan) for s in S]); O.append(dict(T=T,D=D,P=P,H=np.stack([np.concatenate([H[q][0],H[q][1],H[q][2],H[q][3]],1) for q in SD],1),pipe=pp))
    if __name__=='__main__': np.savez_compressed(f'pose_{n}.npz',**{k:np.concatenate([o[k] for o in O]).astype('f8' if k=='T' else 'f4') for k in O[0]})
    return O
class Bank:
    def __init__(s,n,O=None): z=np.load(os.path.join(HERE,f'pose_{n}.npz')) if O is None else {k:np.concatenate([o[k] for o in O]) for k in O[0]}; s.T,s.D,s.P,s.H,s.pp=[z[k].astype(float) for k in ('T','D','P','H','pipe')]
    def __call__(s,F):
        i=int(np.searchsorted(s.T,F,'right'))-1
        if i<0 and s.T[0]-F<.02: i=0; F=s.T[0]
        if i<0 or F-s.T[i]>.02: return None
        j=min(i+1,len(s.T)-1); k=0. if s.T[j]-s.T[i]>.02 or i==j else (F-s.T[i])/(s.T[j]-s.T[i]); m=lambda X:X[i]*(1-k)+X[j]*k; h=m(s.H); p=m(s.pp); return dict(D=mix(s.D[i],s.D[j],k),P=m(s.P),H={q:(h[n,:3],h[n,3:6],h[n,6:9],h[n,9:]) for n,q in enumerate(SD)},pipe=None if np.isnan(p).any() else (p[:3],p[3:]))
if __name__=='__main__':
    import time; t0=time.time(); [bank(n,RG[n]) for n in (sys.argv[1:] or 'AB')]; print(round(time.time()-t0,1),'s')
