"""a whole human body with real joints and finger bones (MakeHuman, CC0), 1.86 m, heavy. Numbers only, no Blender.
World: z up, he looks towards -y, his left is +x. Rest: arms half down."""
import os,json,gzip,math,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); MH=os.path.join(HERE,'../pk/anny_x/anny/data/mpfb2'); CACHE=os.path.join(HERE,'man.npz')
nz=lambda v:np.asarray(v,float)/np.linalg.norm(v)
def rot(ax,a):
    x,y,z=nz(ax); c,s=math.cos(a),math.sin(a); C=1-c; return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
def turn(a,b):
    """shortest turn from a to b"""
    a,b=nz(a),nz(b); v=np.cross(a,b); c=float(a@b)
    if c<-.99999: w=nz(np.cross(a,[1,0,0]) if abs(a[0])<.9 else np.cross(a,[0,1,0])); return rot(w,math.pi)
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
TG=[('macrodetails/caucasian-male-young',1.),('macrodetails/universal-male-young-maxmuscle-averageweight',.45),('macrodetails/universal-male-young-averagemuscle-averageweight',.25),('macrodetails/universal-male-young-averagemuscle-maxweight',.15),('macrodetails/universal-male-young-maxmuscle-maxweight',.15),
    ('hands/l-hand-scale-incr',.35),('hands/r-hand-scale-incr',.35),('torso/measure-shoulder-dist-incr',.45),('arms/measure-upperarm-length-incr',.85),('arms/measure-lowerarm-length-incr',.10)]
def build():
    V=[];F=[];g=''
    for l in open(os.path.join(MH,'3dobjs/base.obj')):
        if l.startswith('v '): V.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('g '): g=l.split()[1]
        elif l.startswith('f ') and g=='body': F.append([int(q.split('/')[0])-1 for q in l.split()[1:]])
    V=np.array(V)
    for n,k in TG:
        for l in gzip.open(os.path.join(MH,'targets',n+'.target.gz'),'rt'):
            if l[:1] in '#\n' : continue
            i,*d=l.split(); V[int(i)]+=k*np.array([float(x) for x in d])
    r=json.load(open(os.path.join(MH,'rigs/standard/rig.default.json'))); r=r.get('bones',r); w=json.load(open(os.path.join(MH,'rigs/standard/weights.default.json')))['weights']; G=json.load(open(os.path.join(MH,'mesh_metadata/basemesh_vertex_groups.json')))
    def rng(v): return np.concatenate([np.arange(a,b+1) for a,b in (v if isinstance(v[0],list) else [v])])
    def pt(e):
        s=e['strategy']
        if s=='CUBE': return V[rng(G[e['cube_name']])].mean(0)
        if s=='VERTEX': return V[e['vertex_index']]
        return V[e['vertex_indices']].mean(0)
    N=[]
    def add(b):
        if b in N: return
        if r[b]['parent']: add(r[b]['parent'])
        N.append(b)
    for b in r: add(b)
    H=np.array([pt(r[b]['head']) for b in N]); T=np.array([pt(r[b]['tail']) for b in N]); par=np.array([N.index(r[b]['parent']) if r[b]['parent'] else -1 for b in N])
    W=np.zeros((len(V),len(N)),'f4')
    for i,b in enumerate(N):
        for v,k in w.get(b,[]): W[int(v),i]=k
    m=np.array([[1.,0,0],[0,0,-1.],[0,1.,0]]); V,H,T=V@m.T,H@m.T,T@m.T; b=V[:13380]; k=1.86/(b[:,2].max()-b[:,2].min()); z0=b[:,2].min(); 
    for X in (V,H,T): X*=k; X[:,2]-=z0*k
    y0=V[:13380][(V[:13380,2]>.9)&(V[:13380,2]<1.0),1].mean()
    n=13380; W=W[:n]; W/=W.sum(1,keepdims=True)+1e-9; F=[f for f in F if max(f)<n]; q=np.array([f if len(f)==4 else f+[f[2]] for f in F])
    np.savez_compressed(CACHE,V=V[:n],F=q,W=W,H=H,T=T,N=np.array(N),par=par); print('bones',len(N),'faces',len(q),'scale',k)
if not os.path.exists(CACHE): build()
_z=np.load(CACHE); V0,F0,W0,JH,JT,BN,PAR=_z['V'],_z['F'],_z['W'],_z['H'],_z['T'],[str(x) for x in _z['N']],_z['par']; BI={b:i for i,b in enumerate(BN)}
# ---- the body on the bones of the film (bones9.BO): D turns, P places, H hands ----
SS=('l','r'); U={'l':'.L','r':'.R'}; j0=lambda b:JH[BI[b]]
SPM=dict(root='pelvis',spine05='pelvis',spine04='spine_01',spine03='spine_02',spine02='spine_02',spine01='spine_03',neck01='neck_01',neck02='neck_01',neck03='neck_01',head='Head')
def frame3(d,h):
    """d exact, h as near as possible: columns h, d, h x d"""
    d=nz(d); h=np.asarray(h,float); h=nz(h-d*(h@d)); return np.stack([h,d,np.cross(h,d)],1)
def rv(R):
    c=(np.trace(R)-1)/2; a=math.acos(max(-1.,min(1.,c)))
    if a<1e-6: return np.zeros(3)
    if a>3.1: w,v=np.linalg.eigh((R+R.T)/2); return v[:,-1]*a
    return np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])*a/(2*math.sin(a))
def er(v): a=np.linalg.norm(v); return np.eye(3) if a<1e-9 else rot(v/a,a)
def part(A,B,k): return A@er(rv(A.T@B)*k)
def twist(R,ax):
    """how far R turns about ax (radians), the rest is swing"""
    ax=nz(ax); q=rv(R); a=np.linalg.norm(q)
    if a<1e-9: return 0.
    w=math.cos(a/2); p=(q/a*math.sin(a/2))@ax; t=2*math.atan2(p,w); return (t+math.pi)%(2*math.pi)-math.pi
ARM={}
for q in SS:
    a,e,w=j0('upperarm01'+U[q]),j0('lowerarm01'+U[q]),j0('wrist'+U[q]); ua,fa=nz(e-a),nz(w-e); h=nz(np.cross(ua,fa)); y0=nz(j0('finger3-1'+U[q])-w); v=j0('finger2-1'+U[q])-j0('finger5-1'+U[q]); z0=nz(np.cross(y0,v) if q=='l' else np.cross(v,y0)); ARM[q]=dict(a=a,e=e,w=w,ua=ua,fa=fa,h=h,y=y0,z=z0,Fu=frame3(ua,h),Ff=frame3(fa,h),Mh=np.stack([np.cross(y0,z0),y0,z0],1),L1=np.linalg.norm(e-a),L2=np.linalg.norm(w-e),th=nz(v))
FD={}
for q in SS:
    for k in range(1,6):
        P=[JH[BI[f'finger{k}-{j}{U[q]}']] for j in (1,2,3)]+[JT[BI[f'finger{k}-3{U[q]}']]]; A=ARM[q]; r=[]
        for j in range(3):
            d=nz(P[j+1]-P[j])
            if k==1: tg=nz(A['z']*.55-A['th']*.80-A['y']*.10); r.append(nz(np.cross(d,tg)))
            else: r.append(nz(np.cross(d,A['z'])))
        FD[q,k]=(P,r)
RODY,RODZ=.097,.051                                                                     # where a pipe lies in the closed hand, from the wrist: along the fingers, out of the palm
# fingers: for index..little three bends; thumb: across the palm, then three bends; spread
HP=dict(rest=([(.18,.30,.16),(.24,.36,.20),(.30,.42,.22),(.34,.44,.24)],(.15,.10,.12,.10),.02),
        flat=([(-.10,.06,.02),(-.08,.06,.02),(-.08,.06,.02),(-.06,.08,.02)],(-.25,-.10,.0,-.05),.16),
        reach=([(.02,.28,.16),(.06,.30,.18),(.10,.34,.20),(.14,.40,.24)],(-.15,.0,.10,.12),.14),
        clamp=([(.05,.55,.40),(.08,.60,.42),(.12,.66,.46),(.18,.74,.50)],(-.05,.05,.25,.30),.06),
        claw=([(.18,.72,.48),(.22,.76,.50),(.26,.80,.52),(.30,.84,.54)],(.05,.10,.35,.40),.12),
        rod=([(.86,.56,.66),(.90,.66,.92),(.88,.68,.90),(.95,.62,.78)],(.93,.19,.0,.90),.0),
        fist=([(1.12,1.38,.78),(1.20,1.42,.80),(1.26,1.42,.80),(1.30,1.38,.80)],(.60,.38,.55,.55),.0))
HV_=lambda n:np.r_[np.array(HP[n][0],float).ravel(),np.array(HP[n][1],float),HP[n][2]] if isinstance(n,str) else np.asarray(n,float)
def solve(D,P,H,IX):
    """turn R and place p of all bones. H[s]=(wrist, finger direction, palm direction, finger pose)"""
    n=len(BN); R=np.zeros((n,3,3)); p=np.zeros((n,3)); done=np.zeros(n,bool)
    def put(b,r,at=None):
        i=BI[b]; R[i]=r; j=PAR[i]; p[i]=at if at is not None else p[j]+R[j]@(JH[i]-JH[j]); done[i]=True
    put('root',D[IX['pelvis']],P[IX['pelvis']]+D[IX['pelvis']]@(j0('root')-j0('spine05')))
    for b in ('spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head'): put(b,part(D[IX['neck_01']],D[IX['Head']],.5) if b=='neck03' else part(D[IX['spine_03']],D[IX['neck_01']],.5) if b=='neck01' else D[IX[SPM[b]]])
    for q in SS:
        A=ARM[q]; u=U[q]; C=D[IX['clavicle_'+q]]; a,e=P[IX['upperarm_'+q]],P[IX['lowerarm_'+q]]; w,y,z,f=H[q]; ud,fd=nz(e-a),nz(w-e); h=np.cross(ud,fd); h=nz(h) if np.linalg.norm(h)>1e-3 else C@A['h']
        Ru=frame3(ud,h)@A['Fu'].T; Rf=frame3(fd,h)@A['Ff'].T; y=nz(y); z=np.asarray(z,float); z=nz(z-y*(z@y)); Rh=np.stack([np.cross(y,z),y,z],1)@A['Mh'].T; Rn=turn(C@A['ua'],ud)@C; tw=twist(Rf.T@Rh,A['fa'])
        put('clavicle'+u,C); put('shoulder01'+u,part(C,Rn,.30)); put('upperarm01'+u,part(Rn,Ru,.45),a); R1=part(Rn,Ru,.85); put('upperarm02'+u,R1,a+Ru@(j0('upperarm02'+u)-A['a'])); put('lowerarm01'+u,Rf@rot(A['fa'],.18*tw),e); put('lowerarm02'+u,Rf@rot(A['fa'],.62*tw),e+Rf@(j0('lowerarm02'+u)-A['e'])); put('wrist'+u,Rh,np.asarray(w,float))
        f=HV_(f); c=f[:12].reshape(4,3); th=f[12:16]; sp=f[16]
        for k in range(1,5): put(f'metacarpal{k}{u}',Rh@rot(A['y'],(1 if q=='l' else -1)*(.0,.0,.04,.10)[k-1]*min(1.,c[k-1,0])))
        for k in range(1,6):
            J,ax=FD[q,k]
            if k==1: r=Rh@rot(A['y'],(-1 if q=='l' else 1)*-.9*th[0]); bend=th[1:4]
            else: r=Rh@rot(A['z'],(1 if q=='l' else -1)*sp*(k-3)*.55); bend=c[k-2]
            for j in range(3): r=r@rot(ax[j],bend[j]); put(f'finger{k}-{j+1}{u}',r)
        hip,kn,an=P[IX['thigh_'+q]],P[IX['calf_'+q]],P[IX['foot_'+q]]; t0=nz(j0('lowerleg01'+u)-j0('upperleg01'+u)); s0=nz(j0('foot'+u)-j0('lowerleg01'+u)); Dt,Dc=D[IX['thigh_'+q]],D[IX['calf_'+q]]; td,sd=nz(kn-hip),nz(an-kn); Rt=turn(Dt@t0,td)@Dt; Rs=turn(Dc@s0,sd)@Dc
        put('pelvis'+u,D[IX['pelvis']]); put('upperleg01'+u,part(turn(D[IX['pelvis']]@t0,td)@D[IX['pelvis']],Rt,.6),hip); put('upperleg02'+u,Rt,hip+Rt@(j0('upperleg02'+u)-j0('upperleg01'+u))); put('lowerleg01'+u,Rs,kn); put('lowerleg02'+u,Rs,kn+Rs@(j0('lowerleg02'+u)-j0('lowerleg01'+u))); put('foot'+u,D[IX['foot_'+q]],an)
    for i in range(n):
        if not done[i]: j=PAR[i]; R[i]=R[j]; p[i]=p[j]+R[j]@(JH[i]-JH[j]); done[i]=True
    return R,p
class Skin:
    """points that hang on the bones"""
    def __init__(s,V,W,k=6):
        o=np.argsort(-W,1)[:,:k]; w=np.take_along_axis(W,o,1); s.w=(w/(w.sum(1,keepdims=True)+1e-9)).astype('f4'); s.o=o; s.V=V; s.L=[(V-JH[o[:,i]]) for i in range(k)]
    def put(s,R,p):
        x=np.zeros_like(s.V)
        for i in range(s.o.shape[1]): j=s.o[:,i]; x+=s.w[:,i,None]*(np.einsum('nij,nj->ni',R[j],s.L[i])+p[j])
        return x
def limits(q,D,P,H,IX):
    """how unnatural the arm of side q is: (forearm twist, wrist bend) in degrees"""
    A=ARM[q]; a,e=P[IX['upperarm_'+q]],P[IX['lowerarm_'+q]]; w,y,z,_=H[q]; ud,fd=nz(e-a),nz(np.asarray(w)-e); h=nz(np.cross(ud,fd)); Rf=frame3(fd,h)@A['Ff'].T; y=nz(y); z=np.asarray(z,float); z=nz(z-y*(z@y)); Rh=np.stack([np.cross(y,z),y,z],1)@A['Mh'].T; Q=Rf.T@Rh; t=twist(Q,A['fa']); S=Q@rot(A['fa'],-t); return math.degrees(t),math.degrees(np.linalg.norm(rv(S)))
if __name__=='__main__':
    for b in ('root','spine05','spine04','spine03','spine02','spine01','neck01','neck02','neck03','head','clavicle.L','shoulder01.L','upperarm01.L','upperarm02.L','lowerarm01.L','lowerarm02.L','wrist.L','finger1-1.L','finger1-2.L','finger1-3.L','finger3-1.L','finger3-2.L','finger3-3.L','metacarpal2.L','pelvis.L','upperleg01.L','upperleg02.L','lowerleg01.L','lowerleg02.L','foot.L','toe1-1.L'): print(b,JH[BI[b]].round(3),JT[BI[b]].round(3))
