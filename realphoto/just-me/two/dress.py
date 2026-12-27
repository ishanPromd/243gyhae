"""coat, hood, trousers, shoes and gloves on the moving bones: every point follows the bones near it. Numbers only."""
from bones9 import *
from scipy.spatial.transform import Rotation as Rn
def ss_(z,a,b): return sm(z,a,b)
class Garment:
    """points X in the standing pose, W: up to 4 bones each"""
    def __init__(s,X,w):
        """w: list of (bone, weight array)"""
        s.X=X; B=np.zeros((len(X),len(BO)),'f4')
        for b,k in w: B[:,IX[b]]+=k
        o=np.argsort(-B,1)[:,:4]; s.I=o; s.W=np.take_along_axis(B,o,1); s.W/=s.W.sum(1,keepdims=True)+1e-9; s.L=[X-J0[o[:,k]] for k in range(4)]
    def put(s,D,P):
        o=np.zeros_like(s.X)
        for k in range(4): i=s.I[:,k]; o+=s.W[:,k,None]*(np.einsum('nij,nj->ni',D[i],s.L[k])+P[i])
        return o
def spine(z):
    """share of hips, three spine bones by height"""
    a,b,c=ss_(z,.98,1.10),ss_(z,1.10,1.24),ss_(z,1.24,1.40); return [('pelvis',1-a),('spine_01',a*(1-b)),('spine_02',b*(1-c)),('spine_03',c)]
def heavy(X,arm):
    """on the road he wears it open and full of water: no waist, broad shoulders, wide sleeves, a deep hood"""
    X=X.copy(); z=X[:,2]; b=(arm<.02)&(co.K==0) if (co.K==0).any() else (arm<.02)&(co.K!=2); Z=np.arange(.40,1.50,.04); hx,hy=[],[]
    for q in Z: m=b&(np.abs(z-q)<.035); hx.append(np.percentile(np.abs(X[m,0]),97) if m.sum()>5 else np.nan); hy.append(np.percentile(np.abs(X[m,1]),97) if m.sum()>5 else np.nan)
    hx,hy=np.array(hx),np.array(hy); ok=~np.isnan(hx); hx,hy=np.interp(Z,Z[ok],hx[ok]),np.interp(Z,Z[ok],hy[ok]); os.environ.get('DBG') and print(np.stack([Z,hx,hy],1).round(3))
    tx=np.interp(Z,[.44,.60,.80,1.00,1.20,1.34,1.44],[.375,.345,.305,.268,.242,.235,.0]); ty=np.interp(Z,[.44,.60,.80,1.00,1.20,1.34,1.44],[.265,.245,.215,.190,.172,.150,.0]); fx=np.interp(z,Z,np.maximum(1,tx/hx)); fy=np.interp(z,Z,np.maximum(1,ty/hy)); k=(1-ss_(arm,.0,.35))*(co.K!=2); th=np.arctan2(X[:,1],X[:,0]); fd=1+(.018+.035*np.clip((1.2-z)/.7,0,1))*np.sin(6*th+.7+1.5*z)+.02*np.clip((1.2-z)/.7,0,1)*np.sin(11*th+2.)
    X[:,0]*=1+(fx*fd-1)*k; X[:,1]*=1+(fy*fd-1)*k
    for g in (-1,1):
        a,e,w=[np.array(q,float) for q in co.J[g]]; m=(arm>0)&(np.sign(co.V[:,0])==g); P=X[m]; best=None
        for p,q in ((a,e),(e,w)): t=np.clip(((P-p)@(q-p))/((q-p)@(q-p)),0,1); c=p+t[:,None]*(q-p); r=np.linalg.norm(P-c,axis=1); best=(r,c) if best is None else (np.minimum(best[0],r),np.where((r<best[0])[:,None],c,best[1]))
        X[m]=best[1]+(P-best[1])*(1+.34*ss_(arm[m],.05,.6))[:,None]
    h=co.K==2; c=np.array([0,.01,co.neck[2]+.08]); X[h]=(X[h]-c)*[1.16,1.12,1.03]+c; return X
def coat(wide=False):
    X=co.V.copy(); n=len(X); arm=np.zeros(n); fo=np.zeros(n); side=np.where(X[:,0]>0,1,-1)
    for g in (-1,1): m,u,f=co.w[g]; arm[m]=u; fo[m]=f
    # a long raincoat: everything below the waist is drawn down to the knees, wider and in folds; the hood is a size too big
    k=np.clip((1.02-X[:,2])/(1.02-.759),0,1)*(1-arm)*(co.K!=1); th=np.arctan2(X[:,1],X[:,0]); fl=1+.26*k**1.1+.050*k*np.sin(7*th+1.)+.030*k*np.sin(13*th+.5); X[:,0]*=fl; X[:,1]*=1+(fl-1)*1.35; X[:,2]=np.where(k>0,1.02-k*(1.02-.44)-.012*k*np.sin(5*th),X[:,2]); h=co.K==2; c=np.array([0,.01,co.neck[2]+.10]); X[h]=(X[h]-c)*[1.13,1.10,1.07]+c
    if wide: X=heavy(X,arm)
    z=X[:,2]
    hood=co.K==2; h=np.where(hood,ss_(z,co.neck[2]-.02,co.neck[2]+.11),0.); body=(1-arm); w=[(b,k*body*(1-h)) for b,k in spine(z)]
    leg=.80*ss_(-z,-.98,-.62)*body; L=ss_(X[:,0],-.13,.13)                                # the lower edge of the coat goes a little with the thighs
    w=[(b,k*(1-leg)) for b,k in w]+[('thigh_l',leg*L),('thigh_r',leg*(1-L)),('Head',h*body)]
    for s in SD: q=(side==g_(s)); w+=[('upperarm_'+s,arm*(1-fo)*q),('lowerarm_'+s,arm*fo*q)]
    g_c=Garment(X,w); g_c.skirt=k; return g_c
class LegsG:
    def __init__(s):
        import people_legs as PL; v,f=PL.trousers(); s.f=f; g=np.where(v[:,0]>0,1,-1); z=v[:,2]; wh=ss_(-z,-1.00,-.82); wk=ss_(-z,-.56,-.44); wa=ss_(-z,-.13,-.07); w=[('pelvis',1-wh)]
        for q in SD: m=(g==g_(q)); w+=[('thigh_'+q,wh*(1-wk)*m),('calf_'+q,wk*(1-wa)*m),('foot_'+q,wa*m)]
        s.G=Garment(v,w)
def ik(D,P,s,hand,pole=None,keep=.0):
    """bring wrist s to a place: the whole arm turns from the shoulder, the elbow bends. D (B,3,3), P (B,3) are changed. pole: where the elbow points (world direction)"""
    a,e,w=[IX[b+s] for b in ('upperarm_','lowerarm_','hand_')]; L1=np.linalg.norm(OFF[e]); L2=np.linalg.norm(OFF[w]); A=P[a]; T=np.array(hand,float); d=T-A; r=np.linalg.norm(d)
    if r>.97*(L1+L2):                                                                   # too far: the shoulder comes along a little
        k=min(r-.97*(L1+L2),.09); A=A+d/r*k; d=T-A; r=np.linalg.norm(d)
    r=min(r,.995*(L1+L2)); d=nz(d); h=(P[e]-P[a]) if pole is None else np.array(pole,float); h=h-d*(h@d); h=nz(h) if np.linalg.norm(h)>1e-6 else nz(np.cross(d,[1,0,.1])); ca=(L1*L1+r*r-L2*L2)/(2*L1*r); ca=max(-1,min(1,ca)); E=A+d*L1*ca+h*L1*math.sqrt(1-ca*ca); H=A+d*r
    u0=nz(P[e]-P[a]) if np.linalg.norm(P[e]-P[a])>0 else d; D[a]=turn(nz(D[a]@OFF[e]),nz(E-A))@D[a]; D[e]=turn(nz(D[e]@OFF[w]),nz(H-E))@D[e]; R=turn(nz(D[w]@OFF[w]),nz(H-E))@D[w]; D[w]=R; P[a],P[e],P[w]=A,E,H
def legik(D,P,s,foot,pole=(0,-1.,0.),R=None):
    """bring ankle s to a place, knee towards pole"""
    a,e,w,b=[IX[q+s] for q in ('thigh_','calf_','foot_','ball_')]; L1=np.linalg.norm(OFF[e]); L2=np.linalg.norm(OFF[w]); A=P[a]; d=np.array(foot,float)-A; r=min(np.linalg.norm(d),.998*(L1+L2)); d=nz(d); h=np.array(pole,float); h=nz(h-d*(h@d)); ca=max(-1,min(1,(L1*L1+r*r-L2*L2)/(2*L1*r))); E=A+d*L1*ca+h*L1*math.sqrt(1-ca*ca); H=A+d*r; D[a]=turn(nz(D[a]@OFF[e]),nz(E-A))@D[a]; D[e]=turn(nz(D[e]@OFF[w]),nz(H-E))@D[e]
    # knees bend like hinges: keep the shin's own turn in line with the thigh
    x=np.cross(nz(E-A),h); 
    for i,dr in ((a,nz(E-A)),(e,nz(H-E))):
        c=D[i]@np.array([1.,0,0]); c=nz(c-dr*(c@dr)); t=nz(np.cross(h,dr)) if abs(h@dr)<.98 else c; t=nz(t-dr*(t@dr)); t=t if t@c>0 else -t; D[i]=turn2(dr,c,t)@D[i]
    if R is not None: D[w]=np.array(R,float)
    P[e],P[w]=E,H; P[b]=H+D[w]@OFF[b]; D[b]=D[w]
def turn2(ax,a,b):
    an=math.atan2(np.cross(a,b)@ax,a@b); return rot(ax,an)
