"""the ghost on the road: a real recorded walk (a man dragging his bad leg) on the coat, legs and gloves; the feet never slide. Numbers only, no Blender.
World: x right, y ahead of the car, z up. He walks towards the car (-y)."""
import os,sys,math,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../n6/car')]
from mrig import Clip,Skin,C; import fig; from fig import rot,nz,sm,turn
SD=('l','r'); BO=['pelvis','spine_01','spine_02','spine_03','neck_01','Head']+[b+'_'+s for s in SD for b in ('clavicle','upperarm','lowerarm','hand','thigh','calf','foot','ball')]
PAR={'spine_01':'pelvis','spine_02':'spine_01','spine_03':'spine_02','neck_01':'spine_03','Head':'neck_01'}
for s in SD: PAR.update({'clavicle_'+s:'spine_03','upperarm_'+s:'clavicle_'+s,'lowerarm_'+s:'upperarm_'+s,'hand_'+s:'lowerarm_'+s,'thigh_'+s:'pelvis','calf_'+s:'thigh_'+s,'foot_'+s:'calf_'+s,'ball_'+s:'foot_'+s})
IX={b:i for i,b in enumerate(BO)}; PI=np.array([IX[PAR[b]] if b in PAR else -1 for b in BO])
# ---- his own proportions (the coat, 1.85 m), standing with hanging arms, looking at -y; right side is -x ----
co=fig.Coat(); g_=lambda s:1 if s=='l' else -1; J0={}
import man as MN; _j=lambda n:MN.JH[MN.BI[n]]; _d=lambda *v:nz(np.array(v,float))
J0.update(pelvis=_j('spine05'),spine_01=_j('spine04'),spine_02=_j('spine03'),spine_03=_j('spine01'),neck_01=_j('neck01'),Head=_j('head'))
for s in SD:                                                                            # his arms and legs hang down; lengths of the real bones
    g=g_(s); u=MN.U[s]; a=_j('upperarm01'+u); A_=MN.ARM[s]; e=a+A_['L1']*_d(g*.12,.01,-.95); w=e+A_['L2']*_d(g*.06,-.10,-.99); h=_j('upperleg01'+u); l1=np.linalg.norm(_j('lowerleg01'+u)-h); l2=np.linalg.norm(_j('foot'+u)-_j('lowerleg01'+u)); k=h+l1*_d(g*.02,.01,-.43); f=k+l2*_d(g*.005,.02,-.41)
    J0.update({'clavicle_'+s:_j('clavicle'+u),'upperarm_'+s:a,'lowerarm_'+s:e,'hand_'+s:w,'thigh_'+s:h,'calf_'+s:k,'foot_'+s:f,'ball_'+s:f+np.array([0,-.145,-.055])})
J0=np.array([J0[b] for b in BO],float); OFF=np.array([J0[i]-J0[PI[i]] if PI[i]>=0 else J0[i]*0 for i in range(len(BO))])
SOLE=np.array([[0,.075,-.09],[0,-.185,-.09]])                                           # heel and tip of the shoe from the ankle
def smat(x): return x/np.linalg.norm(x,axis=-2,keepdims=True)
def clip(n):
    """turns of every bone against his standing pose: D (frames, bones, 3, 3), path of the hips (frames, 3) scaled to his legs"""
    p=os.path.join(HERE,'clip_%s.npz'%n)
    if os.path.exists(p): z=np.load(p); return z['D'],z['H'],z['S']
    S=Skin(); Mr=np.linalg.inv(S.ib); c=Clip(n); C3=C[:3,:3]; R0={b:smat(C3@Mr[S.names.index(b)][:3,:3]) for b in BO}; D=np.stack([smat(c.G[b][:,:3,:3])@R0[b].T for b in BO],1)
    for s in SD:                                                                        # the recording's rest pose has the arms spread: bring them down to the coat's sleeves
        g=g_(s); a,e,w=[J0[IX[b+s]] for b in ('upperarm_','lowerarm_','hand_')]; out=np.array([g,0,0.])
        for b,d in (('upperarm_',e-a),('lowerarm_',w-e),('hand_',w-e)): D[:,IX[b+s]]=D[:,IX[b+s]]@turn(out,d).T
    H=c.P('pelvis').copy(); H*=.95/.915; V=np.stack([np.stack([np.linalg.norm(np.gradient(c.P(b+s),1/60,axis=0),axis=1) for b in ('foot_','ball_')],1) for s in SD],1); np.savez_compressed(p,D=D.astype('f4'),H=H.astype('f4'),S=V.astype('f4')); return D,H,V   # S: how fast heel and ball of each foot move over the floor
def fk(D,root):
    """joint positions from turns: D (..., bones, 3, 3), root (..., 3)"""
    P=np.zeros(D.shape[:-2]+(3,)); P[...,0,:]=root
    for i in range(1,len(BO)): p=PI[i]; P[...,i,:]=P[...,p,:]+np.einsum('...ij,j->...i',D[...,p,:,:],OFF[i])
    return P
def r2q(M):
    from scipy.spatial.transform import Rotation as R; return R.from_matrix(M.reshape(-1,3,3)).as_quat().reshape(M.shape[:-2]+(4,))
def q2r(q):
    from scipy.spatial.transform import Rotation as R; return R.from_quat(q.reshape(-1,4)).as_matrix().reshape(q.shape[:-1]+(3,3))
def mix(A,B,k):
    """between two postures"""
    a,b=r2q(A),r2q(B); b=np.where((a*b).sum(-1,keepdims=True)<0,-b,b); q=a*(1-k)+b*k; return q2r(q/np.linalg.norm(q,axis=-1,keepdims=True))
def smooth(x,n):
    g=np.hanning(n+2)[1:-1]; g/=g.sum(); return np.stack([np.convolve(np.pad(x[:,i],n//2,'edge'),g,'valid') for i in range(x.shape[1])],1)
def straight(D,H,S,i0,i1):
    """cut out a straight part and turn it so that he walks towards -y all the time"""
    X=smooth(H[:,:2],91); v=np.gradient(X,axis=0); h=np.unwrap(np.arctan2(v[:,1],v[:,0])); g=np.hanning(61); g/=g.sum(); h=np.convolve(np.pad(h,30,'edge'),g,'valid'); a=-pi_/2-h; c,s=np.cos(a),np.sin(a); Z=np.zeros((len(a),3,3)); Z[:,0,0]=c; Z[:,0,1]=-s; Z[:,1,0]=s; Z[:,1,1]=c; Z[:,2,2]=1; return Z[i0:i1,None]@D[i0:i1],H[i0:i1,2],S[i0:i1]
pi_=math.pi
def feet(D,z):
    """how high the soles are, and where, with the hips at x=y=0"""
    R=np.zeros((len(D),3)); R[:,2]=z; P=fk(D,R); o=[]
    for s in SD: i=IX['foot_'+s]; o.append(P[:,i,None,:]+np.einsum('nij,kj->nki',D[:,i],SOLE))
    return np.stack(o,1)                                                                # (n, foot, heel/tip, 3)
def ground(D,z,S):
    """put him on the ground and move him so that the foot that carries him (the one that stood still in the recording) stays where it is"""
    F=feet(D,z); g=np.hanning(9); g/=g.sum(); W=np.exp(-(S/.16)**2)+1e-5; W/=W.sum((1,2),keepdims=True); low=(F[...,2]*W).sum((1,2)); low=np.minimum(low,F[...,2].min((1,2))+.012); low=np.convolve(np.pad(low,4,'edge'),g,'valid'); z=z-low; F[...,2]-=low[:,None,None]
    dv=np.diff(F[...,:2],axis=0); w=(W[1:]+W[:-1])/2; v=-(dv*w[...,None]).sum((1,2)); g=np.hanning(7); g/=g.sum(); v=np.stack([np.convolve(np.pad(v[:,i],3,'edge'),g,'valid') for i in (0,1)],1); X=np.r_[np.zeros((1,2)),np.cumsum(v,0)]; return np.c_[X,z],F[...,2].min(2),W
def chain(parts,bl=26):
    """several parts after each other; at every change the best matching moment is looked for and the postures melt into each other"""
    D,z,S=parts[0]
    for E,y,T in parts[1:]:
        L=min(len(E)//2,150); a=r2q(D[-L:]); b=r2q(E[:L]); c=1-np.abs(np.einsum('ibq,jbq->ijb',a,b)); W=np.ones(len(BO)); W[[IX[x+s] for x in ('thigh_','calf_','foot_') for s in SD]]=3; cost=(c*W).sum(2)+4*(z[-L:,None]-y[None,:L])**2; cost[:, :]+=0
        i,j=np.unravel_index(np.argmin(cost[:L-bl,:L-bl]),(L-bl,L-bl)); i0=len(D)-L+i; k=np.linspace(0,1,bl)[:,None,None]; k=k*k*(3-2*k); M=mix(D[i0:i0+bl],E[j:j+bl],k); kz=k[:,0,0]; Z=z[i0:i0+bl]*(1-kz)+y[j:j+bl]*kz; print('join cost',cost[i,j].round(3)); D=np.concatenate([D[:i0],M,E[j+bl:]]); z=np.concatenate([z[:i0],Z,y[j+bl:]]); q=k[:,0]*np.ones((1,1)); S=np.concatenate([S[:i0],S[i0:i0+bl]*(1-kz)[:,None,None]+T[j:j+bl]*kz[:,None,None],T[j+bl:]])
    return D,z,S
if __name__=='__main__':
    D,H,S=clip('c105_25'); a=straight(D,H,S,int(16.75*60),int(24.2*60)); b=straight(D,H,S,int(5.75*60),int(11.85*60)); W,z,S=chain([a,b]*7); X,hs,w=ground(W,z,S); t=np.arange(len(W))/60; print('walk',t[-1].round(1),'s',(-X[-1,1]).round(1),'m sideways',X[:,0].min().round(2),X[:,0].max().round(2),'speed',(-X[-1,1]/t[-1]).round(2)); F=feet(W,X[:,2]); F[...,:2]+=X[:,None,None,:2]; sp=np.linalg.norm(np.diff(F[...,:2],axis=0),axis=-1)*60; c=(w[1:]>.2)
    for k in (0,1): print('slip of foot',SD[k],'on the ground (m/s)',np.percentile(sp[:,k][c[:,k]],[50,90]).round(3),'share on ground',c[:,k].any(1).mean().round(2))
    np.savez_compressed(os.path.join(HERE,'walk.npz'),D=W.astype('f4'),X=X.astype('f4'),hs=hs.astype('f4'),w=w.astype('f4'))
    st=[]                                                                               # when a foot comes down: it starts to carry
    for k in (0,1):
        q=w[:,k].sum(1); on=q[0]>.5
        for i in range(1,len(q)):
            if on and q[i]<.15: on=False
            elif not on and q[i]>.5: on=True; st.append((round(float(t[i]),2),SD[k]))
    print('steps',sorted(st))
