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
def coat():
    X=co.V.copy(); n=len(X); arm=np.zeros(n); fo=np.zeros(n); side=np.where(X[:,0]>0,1,-1)
    for g in (-1,1): m,u,f=co.w[g]; arm[m]=u; fo[m]=f
    # a long raincoat: everything below the waist is drawn down to the knees, wider and in folds; the hood is a size too big
    k=np.clip((1.02-X[:,2])/(1.02-.759),0,1)*(1-arm)*(co.K!=1); th=np.arctan2(X[:,1],X[:,0]); fl=1+.26*k**1.1+.050*k*np.sin(7*th+1.)+.030*k*np.sin(13*th+.5); X[:,0]*=fl; X[:,1]*=1+(fl-1)*1.35; X[:,2]=np.where(k>0,1.02-k*(1.02-.44)-.012*k*np.sin(5*th),X[:,2]); h=co.K==2; c=np.array([0,.01,co.neck[2]+.10]); X[h]=(X[h]-c)*[1.13,1.10,1.07]+c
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
