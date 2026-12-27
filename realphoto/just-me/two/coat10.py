"""a long hooded raincoat sewn round the body (rest: arms half down): one even net of cloth, open at the hem, the cuffs and the face. -> coat.npz"""
import bpy,sys,os,math,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); from man import *
from mathutils.kdtree import KDTree
VX=float(os.environ.get('VX','.0125')); HOOD=os.environ.get('HOOD','1')=='1'; OUT=os.path.join(HERE,'coat.npz' if HOOD else 'coat_b.npz')
sm=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def mesh(n,V,F): me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(V).tolist(),[],[list(map(int,f)) for f in F]); me.update(); o=bpy.data.objects.new(n,me); bpy.context.scene.collection.objects.link(o); return o
bpy.ops.wm.read_factory_settings(use_empty=True)
g=lambda *k:W0[:,[i for i,n in enumerate(BN) if n.startswith(k)]].sum(1)
hand=g('wrist','finger','metacarpal'); fore=g('lowerarm'); upa=g('upperarm','shoulder01'); hd=g('head','neck','jaw','eye','oris','levator','special','temporalis','risorius','tongue','orbicularis','oculi'); leg=g('upperleg','lowerleg','foot','toe')
o=mesh('b',V0,F0); N=np.array([v.normal[:] for v in o.data.vertices]); arm=np.clip(fore+upa+hand,0,1); off=.020+.004*upa+.010*fore*1.0+.012*hand; off=np.where(hd>.5,.024,off); off=off*(1-.6*np.clip(leg,0,1))
A=V0+N*off[:,None]; P=[(A,F0)]
def ring(R,n=64):
    """R: (z, half width, half depth, middle y, how deep the folds are)"""
    v=[]; th=np.arange(n)/n*2*np.pi
    for z,a,b,y,f in R: k=1+f*(np.sin(7*th+1.)*.6+np.sin(4*th+.3)*.5+np.sin(11*th+2.)*.25); v+=[(a*k_*math.cos(t),y+b*k_*math.sin(t),z) for t,k_ in zip(th,k)]
    m=len(R); f=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(m-1) for j in range(n)]; v+=[(0,R[0][3],R[0][0]),(0,R[-1][3],R[-1][0])]; f+=[(j,m*n,(j+1)%n) for j in range(n)]+[((m-1)*n+j,(m-1)*n+(j+1)%n,m*n+1) for j in range(n)]; return np.array(v),f
P.append(ring([(1.40,.17,.10,.03,0),(1.25,.215,.150,.02,0),(1.10,.225,.165,.01,.01),(.98,.245,.185,.01,.03),(.80,.275,.215,.0,.055),(.62,.310,.245,.0,.08),(.40,.345,.275,.0,.10)]))
H=V0[hd>.5]; ys=H[:,1].min(); zt=H[:,2].max()
if HOOD:
    hv=np.nonzero(hd>.5)[0]
    for sh,s_ in (((0,-.030,.004),1.0),((0,-.062,.002),.98),((0,.022,-.006),1.02)):          # a hood that is a size too big and reaches out over the face
        c=H.mean(0); X=A.copy(); X[hv]=(X[hv]-c)*np.array([1.06,1.06,1.03])*s_+c+sh; P.append((X,F0))
    P.append(ring([(1.640,.10,.10,-.01,0),(1.605,.150,.135,-.005,0),(1.565,.185,.150,.0,0),(1.52,.195,.145,.005,0),(1.47,.18,.12,.01,0)]))
else: P.append(ring([(1.640,.085,.085,.0,0),(1.600,.115,.105,.0,0),(1.56,.165,.135,.0,0),(1.50,.19,.13,.005,0)]))
bpy.data.objects.remove(o); O=[]
for i,(v,f) in enumerate(P):
    q=mesh('p%d'%i,v,f); m=q.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.008; O.append(q)
dg=bpy.context.evaluated_depsgraph_get(); J=[bpy.data.meshes.new_from_object(q.evaluated_get(dg)) for q in O]; V=[];F=[];n=0                       # every part closed by itself first
for me in J: v=np.array([x.co[:] for x in me.vertices]); V.append(v); F+=[[k+n for k in p.vertices] for p in me.polygons]; n+=len(v)
[bpy.data.objects.remove(q) for q in O]; q=mesh('u',np.vstack(V),F); m=q.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=VX*.55; s=q.modifiers.new('s','SMOOTH'); s.factor=.6; s.iterations=26; m=q.modifiers.new('r2','REMESH'); m.mode='VOXEL'; m.voxel_size=VX; s=q.modifiers.new('s2','SMOOTH'); s.factor=.5; s.iterations=6; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(q.evaluated_get(dg)); V=np.array([x.co[:] for x in me.vertices]); F=np.array([(list(p.vertices)+[p.vertices[-1]])[:4] for p in me.polygons]); print('net',len(V),len(F))
# cut it open
C=V[F].mean(1); cut=C[:,2]<.475
for q in SS: a=ARM[q]; s=(C-a['w'])@a['fa']; lat=np.linalg.norm((C-a['w'])-s[:,None]*a['fa'],axis=1); cut|=(s>.050)&(lat<.16)&(C[:,0]*(1 if q=='l' else -1)>.25)
if HOOD: cut|=(C[:,1]<ys-.030-.10*(C[:,2]-1.76))&(C[:,2]>1.615)&(C[:,2]<zt+.012)&(np.abs(C[:,0])<.115)
else: cut|=(C[:,2]>1.605)
F=F[~cut]
def largest(F,n):
    p=np.arange(n)
    def f(i):
        while p[i]!=i: p[i]=p[p[i]]; i=p[i]
        return i
    for a in F:
        r=f(a[0])
        for b in a[1:]: p[f(b)]=r
    l=np.array([f(a[0]) for a in F]); u,c=np.unique(l,return_counts=True); print('parts',sorted(c.tolist())[-5:]); return F[l==u[np.argmax(c)]]
F=largest(F,len(V)); u,i=np.unique(F,return_inverse=True); F=i.reshape(F.shape); V=V[u]
# edges ironed
E=np.vstack([F[:,[0,1]],F[:,[1,2]],F[:,[2,3]],F[:,[3,0]]]); E=E[E[:,0]!=E[:,1]]; Es=np.sort(E,1); ue,ct=np.unique(Es,axis=0,return_counts=True); bd=ue[ct==1]; nb=[[] for _ in V]; [(nb[a].append(b),nb[b].append(a)) for a,b in bd]; bi=[i for i in range(len(V)) if len(nb[i])==2]
for _ in range(14): X=V.copy(); X[bi]=.5*V[bi]+.5*np.array([V[nb[i]].mean(0) for i in bi]); V=X
# which bones it follows: those of the body under it, softened
kd=KDTree(len(V0)); [kd.insert(v,i) for i,v in enumerate(V0)]; kd.balance(); W=np.zeros((len(V),W0.shape[1]),'f4'); Wb=W0.copy(); ix=lambda *k:[i for i,n in enumerate(BN) if n.startswith(k)]
for u_ in ('.L','.R'): h=[i for i in ix('wrist','finger','metacarpal') if BN[i].endswith(u_)]; Wb[:,BI['lowerarm02'+u_]]+=Wb[:,h].sum(1); Wb[:,h]=0
h=[i for i in ix('jaw','eye','oris','levator','special','temporalis','risorius','tongue','orbicularis','oculi')]; Wb[:,BI['head']]+=Wb[:,h].sum(1); Wb[:,h]=0
for i,v in enumerate(V):
    for co,j,d in kd.find_n(v,6): W[i]+=Wb[j]/(d+.004)**2
W/=W.sum(1,keepdims=True); low=1-sm(V[:,2],.86,1.06); ar=np.zeros(len(V)); ar=W[:,ix('upperarm','lowerarm')].sum(1); L=sm(V[:,0],-.16,.16); T=np.zeros_like(W); T[:,BI['root']]=.45; T[:,BI['upperleg02.L']]=.55*L; T[:,BI['upperleg02.R']]=.55*(1-L); k=(low*(1-ar))[:,None].astype('f4'); W=W*(1-k)+T*k
adj=[[] for _ in V]; [(adj[a].append(b),adj[b].append(a)) for a,b in ue]; mx=max(map(len,adj)); AJ=np.array([a+[i]*(mx-len(a)) for i,a in enumerate(adj)])
for _ in range(14): W=.5*W+.5*W[AJ].mean(1)
o=np.argsort(-W,1)[:,:8]; w=np.take_along_axis(W,o,1); w/=w.sum(1,keepdims=True); arm=W[:,ix('upperarm','lowerarm')].sum(1); np.savez_compressed(OUT,V=V,F=F,o=o,w=w.astype('f4'),head=W[:,ix('head','neck')].sum(1),arm=arm,edge=np.array(bi))
from view import draw; import cv2
im=[]
for e in ((0,-3,0),(-3,-.8,.3),(1.5,3,.6)): a=np.full((640,380,3),40,np.uint8); draw(a,V,F,np.array(e)+[0,0,1.1],(0,0,1.12),330); im.append(a)
a=np.full((640,480,3),40,np.uint8); draw(a,V0,F0,(-.7,-1.5,1.9),(0,-.05,1.68),1200,col=(120,150,220)) if 0 else None; draw(a,V,F,(-.7,-1.5,1.9),(0,-.05,1.66),1100); im.append(a); cv2.imwrite('v_coat%s.png'%('' if HOOD else '_b'),np.hstack(im)); print('coat',len(V),'points',len(F),'faces, nose',ys.round(3),'top',V[:,2].max().round(3))
