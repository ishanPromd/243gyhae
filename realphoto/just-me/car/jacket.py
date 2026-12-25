"""the work jacket: a real cloth simulation from the back seat to his lap to the passenger seat -> jacket.npz (points of every frame, faces, pattern coordinates)"""
import sys,bpy,math,numpy as np,os,time; import tl6 as T; X2=lambda a,b:a[...,0]*b[...,1]-a[...,1]*b[...,0]; from mathutils import Vector as V
FPS=30; T0=T.REACH+.75; T1=T.AT['n07']+2.6; I0,I1=int(T0*FPS),int(T1*FPS); R0=T.REACH; TG=R0+2.75; LAP=R0+3.95; TOSS=T.AT['n07']+.25; REL=TOSS+.72
def pattern(h=.0165):
    """front and back of a jacket cut as one flat shape, sewn along the edge"""
    P=np.array([(-.10,.33),(-.29,.29),(-.66,-.13),(-.55,-.24),(-.285,.02),(-.29,-.36),(.29,-.36),(.285,.02),(.55,-.24),(.66,-.13),(.29,.29),(.10,.33),(.05,.300),(-.05,.300)]); import cv2
    k=400; im=np.zeros((400,640),np.uint8); cv2.fillPoly(im,[np.round((P*[1,-1]+[.8,.45])*k).astype(np.int32)],1); xs=np.arange(-.7,.7,h); ys=np.arange(-.4,.36,h*.866); G=[(x+(j%2)*h/2,y) for j,y in enumerate(ys) for x in xs]; dt=cv2.distanceTransform(im,cv2.DIST_L2,5); G=np.array([g for g in G if dt[int((.45-g[1])*k),int((g[0]+.8)*k)]>h*k*.55]); E=[]
    for a,b in zip(P,np.roll(P,-1,0)): n=max(1,int(round(np.linalg.norm(b-a)/h))); E+= [a+(b-a)*i/n for i in range(n)]
    E=np.array(E); Q=np.vstack([E,G]); from scipy.spatial import Delaunay; t=Delaunay(Q).simplices; c=Q[t].mean(1); ok=np.array([im[min(399,max(0,int((.45-y)*k))),min(639,max(0,int((x+.8)*k)))]>0 for x,y in c]); t=t[ok]; a=Q[t]; ar=np.abs(X2(a[:,1]-a[:,0],a[:,2]-a[:,0])); t=t[ar>1e-6]; s=np.sign(X2(Q[t][:,1]-Q[t][:,0],Q[t][:,2]-Q[t][:,0])); t[s<0]=t[s<0][:,::-1]; n=len(Q); ne=len(E); m=np.r_[np.arange(ne),np.arange(n,n+len(G))]; t2=m[t][:,::-1]; Vv=np.vstack([np.c_[Q,np.r_[np.zeros(ne),np.full(len(G),.010)]],np.c_[G,np.full(len(G),-.010)]]); return Vv,np.vstack([t,t2]),np.r_[np.zeros(n),np.ones(len(G))]
def box(n,a,b,r=.03):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=n; o.scale=[y-x for x,y in zip(a,b)]; o.location=[(x+y)/2 for x,y in zip(a,b)]; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); m=o.modifiers.new('b','BEVEL'); m.width=r; m.segments=3; coll(o); return o
def coll(o): c=o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=.008; o.collision.thickness_inner=.05; o.collision.cloth_friction=40; o.collision.damping=.6
def capsule(n,a,b,r):
    a,b=V(a),V(b); bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=r); o=bpy.context.object; o.name=n
    for v in o.data.vertices: v.co.z+=(b-a).length*(.5 if v.co.z>0 else -.5)
    o.matrix_world=__import__('mathutils').Matrix.Translation((a+b)/2)@(b-a).to_track_quat('Z','Y').to_matrix().to_4x4(); coll(o); return o
def stage(X,F,i0,i1,pins,seats=True):
    """pins: list of (indices, path(t)->position offset)"""
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.fps=FPS; s.frame_start=i0; s.frame_end=i1
    box('bench',(-.70,-1.30,.2),(.70,-.52,.50),.05); box('benchback',(-.70,-1.5,.4),(.70,-.98,1.2),.08); box('cons',(-.115,-.26,.3),(.125,.85,.632),.02); box('floor',(-.8,-1.3,.0),(.8,1.3,.24),.01)
    for x,n in ((-.40,'d'),(.40,'p')): box('cush'+n,(x-.27,-.10,.2),(x+.27,.58,.485),.06); box('back'+n,(x-.24,-.34,.4),(x+.24,-.10,1.18),.07)
    for g in (-1,1): capsule('th%d'%g,(-.385+g*.10,.10,.55),(-.385+g*.15,.52,.585),.085); capsule('sh%d'%g,(-.385+g*.15,.55,.56),(-.385+g*.13,.76,.30),.06)
    capsule('belly',(-.385,.0,.60),(-.385,-.05,.85),.13)
    me=bpy.data.meshes.new('J'); me.from_pydata(X.tolist(),[],F.tolist()); o=bpy.data.objects.new('J',me); s.collection.objects.link(o); vg=o.vertex_groups.new(name='pin')
    for k,(ix,path) in enumerate(pins):
        vg.add([int(j) for j in ix],1.,'REPLACE'); g=o.vertex_groups.new(name='h%d'%k); g.add([int(j) for j in ix],1.,'REPLACE'); e=bpy.data.objects.new('e%d'%k,None); s.collection.objects.link(e)
        for i in range(i0,i1+1): e.location=path(i/FPS); e.keyframe_insert('location',frame=i)
        s.frame_set(i0); h=o.modifiers.new('h%d'%k,'HOOK'); h.object=e; h.vertex_group='h%d'%k; h.matrix_inverse=__import__('mathutils').Matrix.Translation(-V(path(i0/FPS)))
    c=o.modifiers.new('cloth','CLOTH'); q=c.settings; q.quality=6; q.mass=.35; q.air_damping=1.2; q.tension_stiffness=18; q.compression_stiffness=18; q.shear_stiffness=8; q.bending_stiffness=1.1; q.tension_damping=8; q.bending_damping=.8
    if pins: q.vertex_group_mass='pin'
    k=c.collision_settings; k.use_collision=True; k.distance_min=.006; k.collision_quality=3; k.use_self_collision=True; k.self_distance_min=.005; c.point_cache.frame_start=i0; c.point_cache.frame_end=i1; out=[]
    for i in range(i0,i1+1):
        s.frame_set(i); ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); v=np.zeros(len(X)*3); ev.data.vertices.foreach_get('co',v); out.append(v.reshape(-1,3).copy())
    return np.array(out)
def pth(P):
    P=[(t,np.array(p,float)) for t,p in P]
    def f(t):
        ts=[p[0] for p in P]; A=np.array([p[1] for p in P]); q=[np.array([np.interp(t+u,ts,A[:,j]) for j in range(3)]) for u in np.linspace(-.10,.10,7)]; return tuple(np.mean(q,0))
    return f
if __name__=='__main__':
    X,F,side=pattern(); print('jacket',len(X),len(F),'frames',I0,I1); t0=time.time(); UV=X[:,:2].copy()
    # lay it over the edge of the bench, one sleeve hanging, and let it fall into its own shape
    a=1.25; R=np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1]]); Y=X*[.93,.93,1]; Y[:,2]+=.03*np.sin(Y[:,0]*21)+.03*np.sin(Y[:,1]*17+1); Y=Y@R.T; Y=Y+[.20,-.80,.56]; A=stage(Y,F,0,34,[]); print('fallen',round(time.time()-t0,1),flush=True); X0=A[-1]
    # the hand takes hold near the collar / near side
    gp=np.array([.16,-.60,.56]); d=np.linalg.norm(X0-gp,axis=1); c=np.argmin(d+ (X0[:,2]<X0[:,2].max()-.12)*.2); g0=X0[c]; pinA=np.flatnonzero(np.linalg.norm(X0-g0,axis=1)<.034); print('grip',g0.round(3),len(pinA))
    P1=pth([(T0,g0),(TG,g0),(TG+.25,g0+[0,.06,.12]),(TG+.60,(-.02,-.22,.90)),(TG+.95,(-.20,.18,.88)),(LAP,(-.28,.27,.79)),(LAP+.4,(-.29,.27,.765))]); i1=int((LAP+.5)*FPS); B1=stage(X0,F,I0,i1,[(pinA,P1)]); print('lap',round(time.time()-t0,1),flush=True)
    X1=B1[-1]; ga=X1[pinA].mean(0); b=np.array([-.50,.26,.74]); c=np.argmin(np.linalg.norm(X1-b,axis=1)+(X1[:,2]<.62)*.3); g1=X1[c]; pinB=np.setdiff1d(np.flatnonzero(np.linalg.norm(X1-g1,axis=1)<.034),pinA); t=i1/FPS; n5=T.AT['n05']; d6=T.AT['d06']; d7=T.AT['d07']; pa=np.array(P1(t))
    P2a=pth([(t,pa),(t+.35,pa+[.02,.02,.03]),(t+.7,pa+[-.02,.04,-.01]),(t+1.1,pa+[.03,.01,.04]),(t+1.5,pa+[.01,.03,.0]),(t+2.0,pa+[.02,.02,.035]),(t+2.5,pa+[.0,.03,.01]),(d6+2.3,pa+[.01,.02,.02]),(d7,pa+[.01,.02,.02]),(d7+.6,pa+[.02,.03,.05]),(d7+1.4,pa+[.02,.02,.02]),(TOSS,pa+[.02,.02,.02])]); P2b=pth([(t,g1),(t+.4,g1+[.0,.03,.045]),(t+.9,g1+[.03,.02,.02]),(t+1.4,g1+[-.01,.03,.05]),(t+2.1,g1+[.01,.02,.03]),(d6+2.3,g1+[0,.02,.03]),(d7+.5,g1+[.01,.02,.055]),(d7+1.5,g1+[0,.02,.02]),(TOSS,g1+[0,.02,.02])])
    i2=int(TOSS*FPS); B2=stage(X1,F,i1,i2,[(pinA,P2a),(pinB,P2b)]); print('search',round(time.time()-t0,1),flush=True); X_2=B2[-1]; p0=np.array(P2a(TOSS))
    P3=pth([(TOSS,p0),(TOSS+.22,p0+[.06,.02,.13]),(TOSS+.48,(.16,.26,.93)),(REL,(.42,.27,.84)),(REL+1,(.42,.27,.84))]); i3=int(REL*FPS); B3=stage(X_2,F,i2,i3,[(pinA,P3)]); print('toss',round(time.time()-t0,1),flush=True); B4=stage(B3[-1],F,i3,I1,[]); print('rest',round(time.time()-t0,1),flush=True)
    Q=np.concatenate([B1,B2[1:],B3[1:],B4[1:]]); assert len(Q)==I1-I0+1,(len(Q),I1-I0+1); np.savez('jacket.npz',Q=Q.astype('f4'),F=F,UV=UV,side=side,I0=I0,pinA=pinA,pinB=pinB,marks=np.array([i1,i2,i3])); print('span',Q.min((0,1)).round(2),Q.max((0,1)).round(2))
