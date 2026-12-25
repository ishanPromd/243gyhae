"""a bare hand with real joints. canonical frame, metres: wrist at 0, fingers +y, palm looks to +z, thumb at +x (right hand) or -x (left hand)"""
import numpy as np,os
HERE=os.path.dirname(os.path.abspath(__file__)); D=np.load(os.path.join(HERE,'hand0.npz')); SC=.146
def rot(ax,a):
    ax=np.asarray(ax,float); ax=ax/np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+np.sin(a)*K+(1-np.cos(a))*K@K
nz=lambda v:np.asarray(v,float)/np.linalg.norm(v)
N=[str(x) for x in D['names']]; ix=lambda s:next(i for i,n in enumerate(N) if n.startswith(s))
_J=D['J']; _U=np.array([0,0,1.]); _T=nz((_J[ix('INDEX_BASE')]-_J[ix('PINK_BASE')])*[1,1,0]); _P=np.cross(_T,_U); _R=np.stack([_T,_U,_P])
V0=(D['v']-_J[2])@_R.T*SC; J0=(_J-_J[2])@_R.T*SC; W0=D['W']; _k=np.clip((-.004-V0[:,1])/.030,0,1)[:,None]; V0=V0*(1-_k*[.34,0,.34]); PAR=D['par']; F0=D['F']; UV=D['uv']
_q,_i,_k=np.unique(np.round(D['v'],4),axis=0,return_index=True,return_inverse=True); V0,W0,F0=V0[_i],W0[_i],_k.reshape(-1)[F0]; _g=(F0[:,0]!=F0[:,1])&(F0[:,1]!=F0[:,2])&(F0[:,0]!=F0[:,2]); F0,UV=F0[_g],UV[_g]; _g=(V0[F0][...,1]>-.026).any(1); F0,UV=F0[_g],UV[_g]          # seams closed, the end of the stump is inside the sleeve
FG=[[ix(f+k) for k in ('_BASE','_MID','_TOP')] for f in ('INDEX','MIDDLE_F','RING','PINK')]; TH=[ix('THUMB'+k) for k in ('_BASE','_MID','_TOP')]
class Hand:
    """side +1 right, -1 left"""
    def __init__(s,side): s.g=side; s.f=F0 if side>0 else F0[:,::-1]; s.uv=UV if side>0 else UV[:,::-1]
    def pose(s,curl,thumb=(0,0,0,0),spread=0.,bend=(0,0),B=None):
        """curl: 4 fingers x 3 joints [rad]; thumb: (across the palm, away from the palm, bend 1, bend 2); bend: wrist (up/down, sideways)"""
        n=len(N); L=[np.eye(3)]*n; X=np.array([1.,0,0])
        for k,(q,a) in enumerate(zip(FG,curl)):
            for i,j in enumerate(q):
                c=J0[j+1] if i<2 else J0[j]+(J0[j]-J0[q[1]]); d=nz(c-J0[j]); ax=nz(np.cross(d,[0,0,1.])); R=rot(ax,a[i]); 
                if i==0: R=rot([0,0,1.],(-(1.5-k))*spread)@R
                L[j]=R
        t=nz(J0[TH[1]]-J0[TH[0]]); pad=nz(np.array([-.75,.15,.62])); L[TH[0]]=rot([0,1.,0],-thumb[0])@rot([0,0,1.],-thumb[1])
        for j,a in ((TH[1],thumb[2]),(TH[2],thumb[3])): d=nz(J0[j+1]-J0[j]); L[j]=rot(np.cross(d,pad),a)
        G=[None]*n; O=[None]*n
        for j in range(n):
            p=PAR[j]
            if p<0: G[j]=np.eye(3); O[j]=J0[j]
            else: O[j]=O[p]+G[p]@(J0[j]-J0[p]); G[j]=G[p]@L[j]
        B=rot([1.,0,0],-bend[0])@rot([0,0,1.],-bend[1]) if B is None else (np.diag([s.g,1,1])@B@np.diag([s.g,1,1]))                                  # the forearm stump turns against the hand
        for j in (0,1): G[j]=B; O[j]=B@J0[j]
        v=np.zeros_like(V0)
        for j in range(n):
            w=W0[:,j:j+1]
            if w.max()>0: v+=w*((V0-J0[j])@G[j].T+O[j])
        s.tips=np.array([O[q[2]]+G[q[2]]@((J0[q[2]]-J0[q[1]])*.8) for q in FG+[TH]]); 
        if s.g<0: v=v*[-1,1,1]; s.tips=s.tips*[-1,1,1]
        return v
flat=lambda a,b,c:[(a,b,c)]*4
P=dict(rest=dict(curl=[(.30,.42,.22),(.36,.48,.25),(.40,.52,.28),(.42,.52,.30)],thumb=(.25,.05,.15,.15)),
 grip=dict(curl=[(.75,1.05,.55),(.80,1.10,.60),(.84,1.12,.62),(.88,1.10,.62)],thumb=(.55,.10,.30,.35)),
 tight=dict(curl=[(.95,1.25,.70),(1.0,1.28,.72),(1.02,1.30,.74),(1.05,1.28,.74)],thumb=(.75,.12,.45,.55)),
 point=dict(curl=[(.12,.14,.08),(.95,1.25,.7),(1.05,1.35,.7),(1.1,1.35,.7)],thumb=(.65,.05,.35,.45)),
 open=dict(curl=[(.02,.10,.05),(.0,.10,.05),(.02,.12,.06),(.05,.14,.08)],thumb=(-.1,-.15,.0,.0),spread=.09),
 pinch=dict(curl=[(.78,.62,.30),(.85,.75,.40),(.80,.85,.45),(.75,.85,.45)],thumb=(.85,.15,.30,.20)),
 phone=dict(curl=[(.55,.75,.35),(.62,.85,.45),(.68,.90,.50),(.72,.90,.50)],thumb=(.10,-.05,.20,.35)))
def mix(a,b,k):
    a=P[a] if isinstance(a,str) else a; b=P[b] if isinstance(b,str) else b; g=lambda d,n,z:np.array(d.get(n,z),float); return {n:g(a,n,z)*(1-k)+g(b,n,z)*k for n,z in (('curl',np.zeros((4,3))),('thumb',np.zeros(4)),('spread',0.),('bend',(0,0)))}
