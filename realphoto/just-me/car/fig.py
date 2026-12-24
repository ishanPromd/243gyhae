"""the people: a tailored hooded coat and a body, posed with plain linear algebra (numpy), written into Blender meshes every frame"""
import numpy as np,os,math
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
HD=os.path.dirname(os.path.realpath(__file__)); nz=lambda v:np.asarray(v,float)/np.linalg.norm(v); sm=lambda x,a,b:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
def rot(ax,a): ax=nz(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def turn(a,b):                                                                           # shortest turn from direction a to b
    a,b=nz(a),nz(b); c=np.cross(a,b); s=np.linalg.norm(c); return np.eye(3) if s<1e-6 else rot(c,math.atan2(s,a@b))
SC=2.8; OFF=np.array([0,.02,.268])                                                        # coat units -> metres; the man is about 1.85 m with his hood
class Coat:
    """V rest vertices (x right, y back, z up; he looks towards -y)"""
    def __init__(s,hood=True):
        h=np.load(os.path.join(HD,'hood.npz')); V=[];F=[];K=[];BG=[];n=0
        for k in ('Object_4','Object_5','Object_9'):
            v,f=h[k+'.v'],h[k+'.f']; A=coo_matrix((np.ones(len(f)*2),(np.r_[f[:,0],f[:,1]],np.r_[f[:,1],f[:,2]])),shape=(len(v),)*2); c,l=connected_components(A,False); mx=np.zeros(c); np.maximum.at(mx,l,np.abs(v[:,0])); mz=np.full(c,9.); np.minimum.at(mz,l,v[:,2]); kind=np.where(mx>.082,1,np.where((mz>.598),2,0))[l]; V.append(v);F.append(f+n);K.append(kind); BG.append((np.bincount(l)>900)[l]); n+=len(v)
        V=np.vstack(V);F=np.vstack(F);K=np.concatenate(K)
        big=np.concatenate(BG); from scipy.spatial import cKDTree; sleeve=np.abs(V[:,0])>.075; K=np.where(big,K,K[big][cKDTree(V[big]).query(V)[1]])            # small loose pieces belong to whatever they lie on
        s.gap=np.zeros(len(V)); m=K==1; s.gap[m]=cKDTree(V[K!=1]).query(V[m])[0]*SC
        if not hood: keep=K!=2; F=F[keep[F].all(1)]
        s.V=V*SC*[1,1,1]+[0,-.02*SC,0]+[0,0,OFF[2]-.27]; s.F=F; s.K=K; s.Z0=0.
        s.V[:,2]+=1.84-s.V[:,2].max() if hood else 1.84-(.736*SC+OFF[2]-.27)
        q=lambda x,y,z:np.array([x*SC,(y-.02)*SC,z*SC+OFF[2]-.27+1.84-(.736*SC+OFF[2]-.27)]); s.J={}
        for g in (-1,1): s.J[g]=(q(g*.058,.026,.600),q(g*.094,.030,.487),q(g*.101,.018,.362))
        s.neck=q(0,.022,.598); s.hip=q(0,.02,.33); s.top=q(0,.02,.62)
        s.w={}
        for g in (-1,1):
            a,e,w=s.J[g]; m=(s.K==1)&(np.sign(s.V[:,0])==g); u=nz(e-a); t=(s.V[m]-a)@u; L=np.linalg.norm(e-a); up=np.maximum(sm(s.gap[m],.0,.10),sm(t,.085,.20)); t2=(s.V[m]-e)@nz(nz(w-e)+u); fo=sm(t2,-.055,.055); s.w[g]=(m,up,fo)
        z=s.V[:,2]; s.bend=sm(z,s.hip[2]-.05,s.top[2])
        for g in (-1,1): m,up,fo=s.w[g]; s.bend[m]=s.bend[m]*(1-up)+up
    def pose(s,root=(0,0,0),yaw=0.,lean=0.,side=0.,twist=0.,hand={},elb={},head=(0,0,0),drop=0.):
        """hand[g]: wrist target in the man's own frame (x right on the picture, y back, z up); returns vertices + for each hand (position, turn)"""
        X=s.V.copy(); H={}
        for g in (-1,1):
            a,e,w=s.J[g]; L1,L2=np.linalg.norm(e-a),np.linalg.norm(w-e); T=np.array(hand.get(g,w),float); d=T-a; D=min(np.linalg.norm(d),(L1+L2)*.995); d=nz(d); T=a+d*D; ca=(L1*L1+D*D-L2*L2)/(2*L1*D); h=np.array(elb.get(g,(g*.5,.35,-.8)),float); h=h-d*(h@d); h=nz(h); E=a+d*L1*ca+h*L1*math.sqrt(max(0,1-ca*ca)); R1=turn(e-a,E-a); R2=turn(R1@(w-e),T-E)@R1; m,up,fo=s.w[g]; v=s.V[m]; p1=(v-a)@R1.T+a; p2=(v-e)@R2.T+E; q=p1*(1-fo[:,None])+p2*fo[:,None]; X[m]=v*(1-up[:,None])+q*up[:,None]; H[g]=(T,R2)
        if any(head): R=rot((1,0,0),head[0])@rot((0,0,1),head[1])@rot((0,1,0),head[2]); m=s.K==2; k=sm(s.V[m][:,2],s.neck[2],s.neck[2]+.13)[:,None]; X[m]=X[m]*(1-k)+((X[m]-s.neck)@R.T+s.neck)*k
        # lean from the hips, more at the top than at the hem
        def body(P,b):
            P=np.atleast_2d(P); b=np.broadcast_to(b,(len(P),)); o=P.copy(); Q=P-s.hip
            for ax,an in (((1,0,0),lean),((0,1,0),side),((0,0,1),twist)):
                if an:
                    A=b*an; c,sn=np.cos(A)[:,None],np.sin(A)[:,None]; ax_=np.array(ax,float); Q=Q*c+np.cross(ax_,Q)*sn+ax_*(Q@ax_)[:,None]*(1-c)
            return Q+s.hip
        X=body(X,s.bend); RL=rot((0,0,1),twist)@rot((0,1,0),side)@rot((1,0,0),lean); H={g:(body(T,1.)[0],RL@R) for g,(T,R) in H.items()}; s.HR=RL@(rot((1,0,0),head[0])@rot((0,0,1),head[1])@rot((0,1,0),head[2])); s.HN=body(s.neck,1.)[0]
        Ry=rot((0,0,1),yaw); mv=lambda P:P@Ry.T+np.asarray(root,float)+[0,0,-drop]; s.HR=Ry@s.HR; s.HN=mv(s.HN); return mv(X),{g:(mv(T),Ry@R) for g,(T,R) in H.items()}
class Body:
    def __init__(s):
        b=np.load(os.path.join(HD,'body.npz')); k=[k for k in b.files if k.endswith('.v')][0]; s.V=b[k]*.01; s.V[:,1]-=.02; s.F=b[k[:-2]+'.f']
    def part(s,m): F=s.F[m[s.F].all(1)]; u,i=np.unique(F,return_inverse=True); return s.V[u].copy(),i.reshape(-1,3)
    def head(s): v,f=s.part(s.V[:,2]>1.46); return v,f                                    # rest: neck base about (0,.0,1.50)
    def hand(s,g):
        """a hand in its own frame: wrist at 0, fingers along -z, palm towards the body"""
        v,f=s.part((np.sign(s.V[:,0])==g)&(np.abs(s.V[:,0])>.40)&(s.V[:,2]<1.05)); c=v.mean(0); w=v[np.argsort(np.abs(v[:,0]))[:30]].mean(0); tip=v[np.argsort(v[:,2])[:20]].mean(0); R=turn(tip-w,(0,0,-1)); return (v-w)@R.T,f
def curl(v,l0,a,r=.03,g=1,point=False):
    """close the fingers around something of radius r that lies across the palm. g: which hand; point: the index finger stays straight"""
    q=v.copy(); p=-g*v[:,0]; w=.25+.75*sm(v[:,1],-.062,-.036); w=np.where(point,w*(.10+.90*sm(v[:,1],-.022,-.010)),w); l=-v[:,2]-l0; m=l>0; A=a*w[m]; an=np.minimum(l[m]/r,A); rest=np.maximum(l[m]-A*r,0); R=np.maximum(r-p[m],.006); q[m,2]=-(l0+R*np.sin(an)+rest*np.cos(an)); q[m,0]=-g*(r-R*np.cos(an)+rest*np.sin(an)); return q
def grip(f,palm=None,thumb=None,g=1):
    """turn a hand: fingers along f, and either the palm or the thumb side towards a direction"""
    f=nz(f)
    if palm is not None: p=np.asarray(palm,float); p=nz(p-f*(p@f)); x=-g*p; z=-f; return np.stack([x,np.cross(z,x),z],1)
    t=np.asarray(thumb,float); t=nz(t-f*(t@f)); y=-t; z=-f; return np.stack([np.cross(y,z),y,z],1)
