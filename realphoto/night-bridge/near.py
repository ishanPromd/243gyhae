"""Everything the phone light touches: the stranger, the lead, an empty collar and the snow, path traced with Mitsuba (no Blender). One float file per frame: colour + depth.
python near.py OUTDIR FIRST LAST STEP [--w 648] [--spp 12]      or  --frames 458,560"""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mitsuba as mi; mi.set_variant('llvm_ad_rgb'); import numpy as np,trimesh; from scipy.ndimage import map_coordinates,gaussian_filter
from man import *; from glb import mesh; import bmotion as M
FY=33.; G0=-.06                                              # half the field of view; he stands a little deep in the snow
def rot(y,p,r):
    c,s=np.cos,np.sin; return np.array([[c(y),0,s(y)],[0,1,0],[-s(y),0,c(y)]])@np.array([[1,0,0],[0,c(p),-s(p)],[0,s(p),c(p)]])@np.array([[c(r),-s(r),0],[s(r),c(r),0],[0,0,1]])
def cam(t):
    y,p,r=np.radians(M.look(t)); A=np.diag([1,-1,-1.])@rot(y,p+np.radians(3),r)@np.diag([-1,-1,1.]); T=np.eye(4); T[:3,:3]=A; T[:3,3]=M.eye(t); return T
# ---- snow ----
r_=np.random.default_rng(6); TX=[(lambda a:a/a.std())(gaussian_filter(r_.normal(size=(512,512)),s,mode='wrap')) for s in (9,4,2,1.0)]
def nz(i,x,z,cell): return map_coordinates(TX[i],[(z/cell)%512,(x/cell)%512],order=1,mode='wrap')
def axis(parts): o=[parts[0][0]]; [o.extend(np.linspace(a,b,int(round((b-a)/h))+1)[1:]) for a,b,h in parts]; return np.array(o)
XS=axis([(-9,-2,.14),(-2,-.62,.028),(-.62,.62,.0058),(.62,2,.028),(2,9,.14)]); ZS=axis([(-16,-3,.16),(-3,-.6,.035),(-.6,.55,.014),(.55,2.75,.0058),(2.75,4.2,.03)]); XX,ZZ=np.meshgrid(XS,ZS)
H0=.030*nz(0,XX,ZZ,.060)+.0050*nz(1,XX+3,ZZ,.030)+.0016*nz(2,XX,ZZ+5,.010)+.0011*nz(3,XX,ZZ,.0065)+.0009*r_.normal(size=XX.shape); H0+=.008*np.clip(nz(2,XX+9,ZZ,.009)-1.1,0,2)          # drifts, crust, crumbs
PM=np.zeros(XX.shape,'f4')                                                          # where the snow is pressed: denser, greyer
def press(H,x,z,ang,fn,depth,k=1.,size=.2,mk=None):
    m=(np.abs(XX-x)<size)&(np.abs(ZZ-z)<size); c,s=np.cos(ang),np.sin(ang); u=(XX[m]-x)*c-(ZZ[m]-z)*s; v=(XX[m]-x)*s+(ZZ[m]-z)*c; d=fn(u,v)                          # signed distance, metres
    n=.004*nz(2,XX[m]*2,ZZ[m]*2,.006); H[m]+=k*(-depth*sst(-(d+n),-.003,.011)+.011*np.exp(-((d-.012)/.011)**2)*(1+.5*nz(2,XX[m],ZZ[m],.007))); mk=PM if mk is None else mk; mk[m]=np.maximum(mk[m],k*sst(-(d+n),-.002,.006)); return H
el=lambda u,v,x,y,a,b:(np.sqrt(((u-x)/a)**2+((v-y)/b)**2)-1)*min(a,b)
def paw(u,v,s=1.62):
    u,v=u/s,v/s; d=np.minimum(el(u,v,0,-.024,.031,.021),el(u,v,0,-.010,.017,.018))
    for x,y in ((-.036,.010),(-.0145,.034),(.0145,.034),(.036,.010)): d=np.minimum(d,el(u,v,x,y,.0115,.0175)); d=np.minimum(d,el(u,v,x*1.05,y+.024,.0032,.006)+.001)
    return d*s
boot=lambda u,v: smin(smin(el(u,v,.004,.055,.054,.098),el(u,v,0,-.085,.040,.062),.012),el(u,v,0,-.02,.036,.075),.012)+.0012*np.sin(v*190+u*40)
PX=[(.085 if i%2 else -.085)+[.01,-.01,.0,.012,-.008,.0,.01][i] for i in range(7)]; PZ=[1.12,1.30,1.48,1.65,1.82,1.99,2.15]; PA=[.10,-.12,.06,-.05,.12,-.10,.03]
for x,z,a in ((-.09,.80,.2),(.09,.92,-.1),(-.075,.60,.1),(.085,.66,-.2)): press(H0,x,z,a,paw,.066)       # where it has been standing
for x,z,a in ((.31,1.34,.25),(-.33,1.72,-.2),(.27,2.27,.12),(-.17,2.36,-.10),(.20,2.78,.1),(-.19,2.92,-.1)): press(H0,x,z,a,boot,.058,size=.26)          # his own stumble
for x,z in ((-.115,.03),(.135,.03)): press(H0,x,z,0,lambda u,v:el(u,v,0,.03,.075,.17),.05,size=.32)
def ground(t):
    H=H0; mk=PM
    for i,tp in enumerate(M.PRINTS):
        if t>tp:
            if H is H0: H=H0.copy(); mk=PM.copy()
            k=float(np.clip((t-tp)/.10,0,1)); press(H,PX[i],PZ[i],PA[i],paw,.070,k*(2-k),mk=mk)
    return H,mk
_i=np.arange(XX.size).reshape(XX.shape); FG=np.concatenate([np.stack([_i[:-1,:-1],_i[1:,:-1],_i[1:,1:]],-1).reshape(-1,3),np.stack([_i[:-1,:-1],_i[1:,1:],_i[:-1,1:]],-1).reshape(-1,3)]).astype('u4')
def gmesh(H):
    V=np.stack([XX,H,ZZ],-1).reshape(-1,3); gz,gx=np.gradient(H,ZS,XS); N=np.stack([-gx,np.ones_like(H),-gz],-1).reshape(-1,3); N/=np.linalg.norm(N,axis=1,keepdims=True); return V.astype('f4'),N.astype('f4')
# ---- lead, collar ----
def lead_state(t):
    """where the collar hangs in the air (nobody in it) and how hard it pulls"""
    z=.90+.06*np.sin(t*.9); z+=sum((PZ[i]-(PZ[i-1] if i else .98))*M.st(t,tp-.10,2.4,.75) for i,tp in enumerate(M.PRINTS)); pull=.5+.5*np.sin(t*2.1)*np.sin(t*1.3+1); jerk=sum(np.exp(-abs(t-a)*7)*np.sin((t-a)*30) for a in (24.9,26.05,26.62,27.62,28.68,29.5) if t>a)
    x=.02*np.sin(t*1.7)+.018*np.sin(t*4.1)*M.fear(t); y=.545+.012*np.sin(t*3.1)+.018*jerk-.05*M.ease(t,28,30); q=float(np.clip((t-M.SNAP+.10)/.30,0,1))**1.6; return np.array([x-.02*q,y+.62*q,z+.02*jerk+.42*q]),pull,jerk
def tube(P,w,h,up):
    P=np.asarray(P,float); T=np.gradient(P,axis=0); T/=np.linalg.norm(T,axis=1,keepdims=True); S=np.cross(T,up); S/=np.linalg.norm(S,axis=1,keepdims=True); U=np.cross(S,T); a=np.linspace(0,2*np.pi,13)[:-1]; c=np.sign(np.cos(a))*np.abs(np.cos(a))**.5; s=np.sign(np.sin(a))*np.abs(np.sin(a))**.5
    V=(P[:,None]+S[:,None]*(c*w/2)[None,:,None]+U[:,None]*(s*h/2)[None,:,None]); n=len(P); V=V.reshape(-1,3); i=np.arange(n-1)[:,None]*12+np.arange(12)[None]; j=np.arange(n-1)[:,None]*12+(np.arange(12)[None]+1)%12
    return V,np.concatenate([np.stack([i,j,i+12],-1).reshape(-1,3),np.stack([j,j+12,i+12],-1).reshape(-1,3)])
def pack(V,F,name): m=trimesh.Trimesh(V,F,process=False); return dict(name=name,V=np.asarray(V,'f4'),F=np.asarray(F,'u4'),N=np.asarray(m.vertex_normals,'f4'),uv=None,img=None,nm=None)
CN=np.array([.12,.945,.30]); CN/=np.linalg.norm(CN)                                                                # the way an invisible neck points
def collar():
    a=np.linspace(0,2*np.pi,97)[:-1]; e1=np.array([1,0,0.])-CN*CN[0]; e1/=np.linalg.norm(e1); e2=np.cross(CN,e1); ring=lambda r,s=1.12: (np.cos(a)*r)[:,None]*e1+(np.sin(a)*r*s)[:,None]*e2; o=[]
    R0=.088; w=.040; h=.0050; prof=[(-w/2,-h/2),(-w/2,h/2),(-w*.3,h*.62),(w*.3,h*.62),(w/2,h/2),(w/2,-h/2)]; V=np.concatenate([ring(R0+q[1])+CN*q[0] for q in prof]); n=96; k=len(prof); F=[]
    for i in range(k):
        for j in range(n): A,B,C_,D_=i*n+j,((i+1)%k)*n+j,((i+1)%k)*n+(j+1)%n,i*n+(j+1)%n; F+=[[A,C_,B],[A,D_,C_]]
    o.append((pack(V,F,'strap'),'leather')); T=trimesh.creation
    fr=lambda ax,pos,ex: np.vstack([np.column_stack([np.cross(ax,ex),ex,ax,pos]),[0,0,0,1]])
    dn=-e2 if e2[1]>0 else e2; up=-dn; dn,up=(dn,up) if up[2]<0 else (up,dn)
    nape=up*(R0*1.12+.012); m=T.torus(.0125,.0021,major_sections=32,minor_sections=10); m.apply_transform(fr(e1,nape,CN)); o.append((pack(m.vertices,m.faces,'dring'),'steel'))
    b=np.array([np.cos(.9)*R0,0,0])*1+0; bp=(np.cos(-.75)*e1*R0+np.sin(-.75)*e2*R0*1.12); bn=bp/np.linalg.norm(bp); tx=np.cross(CN,bn)
    for off,ext in (((0,.018),(.036,.004,.004)),((0,-.018),(.036,.004,.004))): m=T.box((.004,.027,.004)); m.apply_transform(fr(bn,bp+bn*.006+tx*off[1]*.8,tx)); o.append((pack(m.vertices[m.faces].reshape(-1,3),np.arange(len(m.faces)*3).reshape(-1,3),'bk'),'steel'))
    for off in (.017,-.017): m=T.box((.004,.031,.004)); m.apply_transform(fr(bn,bp+bn*.006+CN*off,CN)); o.append((pack(m.vertices[m.faces].reshape(-1,3),np.arange(len(m.faces)*3).reshape(-1,3),'bk'),'steel'))
    tg=dn*(R0*1.12+.004)+np.array([0,-.036,.004]); m=T.cylinder(.0150,.0018,sections=40); m.apply_transform(fr(np.array([.35,-.30,.887]),tg,np.array([.93,0,-.367]))); o.append((pack(m.vertices[m.faces].reshape(-1,3),np.arange(len(m.faces)*3).reshape(-1,3),'tag'),'brass'))
    return o,nape
COL,NAPE=collar(); MAT=dict(leather={'type':'principled','base_color':{'type':'rgb','value':[.050,.030,.020]},'roughness':.55,'specular':.4},steel={'type':'roughconductor','alpha':.18},brass={'type':'roughconductor','material':'Cu','alpha':.22},web={'type':'principled','base_color':{'type':'rgb','value':[.30,.020,.022]},'roughness':.8,'specular':.2})
def lead_geo(h,c):
    n=c+NAPE; d=(h-n)/np.linalg.norm(h-n); hook=n+d*.055; s=np.linspace(0,1,60)[:,None]; P=hook+(h-hook)*s+np.array([0,-1,0])*(.028*np.sin(np.pi*s)); w=tube(P,.019,.0028,np.array([.25,1,.1])); k=tube(n+d*np.linspace(.008,.062,14)[:,None],.009,.007,np.array([0,1,.1])); return w,k
def setv(prm,key,V,N=None):
    prm[f'{key}.positions']=mi.TensorXf(np.ascontiguousarray(V.astype('f4')))
    if N is not None: prm[f'{key}.normals']=mi.TensorXf(np.ascontiguousarray(N.astype('f4')))
def setl(prm,LK,p):
    p=[float(v) for v in p]
    if 'l.position' in LK: prm['l.position']=mi.Point3f(*p)
    else: prm['l.to_world']=mi.Transform4f().translate(p)
def build(w,h,spp,prm_only=False):
    P0,h0=parts(fwd=(34,4)); P1,h1=parts(fwd=(43,4)); sh=shapes(P0,np.array([0,G0,0])); c,_,_=lead_state(20.); (lv,lf),(kv,kf)=lead_geo(h0+[0,G0,0],c); V,N=gmesh(H0)
    sh['snow']=mesh(dict(name='snow',V=V,F=FG,N=N,uv=None,attr=PM.ravel()),mi.load_dict({'type':'blendbsdf','weight':{'type':'mesh_attribute','name':'vertex_snow'},'a':{'type':'diffuse','reflectance':{'type':'rgb','value':[.82,.85,.90]}},'c':{'type':'diffuse','reflectance':{'type':'rgb','value':[.34,.375,.43]}}}))
    sh['lead']=mesh(pack(lv,lf,'lead'),mi.load_dict({'type':'twosided','b':MAT['web']})); sh['hook']=mesh(pack(kv,kf,'hook'),mi.load_dict({'type':'twosided','b':MAT['steel']}))
    for i,(p,m) in enumerate(COL): q=dict(p); q['V']=(p['V']+c).astype('f4'); sh[f'col{i}']=mesh(q,mi.load_dict({'type':'twosided','b':MAT[m]}))
    return P0,h0,P1,h1,sh
def sensor(T,w,h,spp): return {'type':'perspective','fov':2*FY,'fov_axis':'y','near_clip':.02,'to_world':mi.ScalarTransform4f(T),'film':{'type':'hdrfilm','width':w,'height':h,'pixel_format':'rgb','component_format':'float32','rfilter':{'type':'gaussian'}},'sampler':{'type':'independent','sample_count':spp}}
def headpose(t):
    """he listens with his head on one side, and looks down at his dog when he answers"""
    roll=5*M.ease(t,17.9,18.7)-5*M.ease(t,20.9,21.8)-3*M.ease(t,24.0,24.5); pitch=1.2*np.sin(t*7.)*(17.8<t<20.0)*np.sin((t-17.8)*2)+13*M.ease(t,24.15,24.85); yaw=2.*np.sin(t*.7)-5*M.ease(t,24.15,24.85); return R('y',yaw)@R('x',pitch)@R('z',roll)
if __name__=='__main__':
    A=sys.argv; OUT=A[1]; os.makedirs(OUT,exist_ok=True); g=lambda k,d:int(A[A.index(k)+1]) if k in A else d; w=g('--w',648); hh=int(w*16/9); spp=g('--spp',16)
    fr=[int(v) for v in A[A.index('--frames')+1].split(',')] if '--frames' in A else list(range(int(A[2]),int(A[3]),int(A[4]))); P0,h0,P1,h1,sh=build(w,hh,spp)
    sc=mi.load_dict({'type':'scene','i':{'type':'aov','aovs':'dd:depth','img':{'type':'path','max_depth':4}},**sh,'l':{'type':'point','to_world':mi.ScalarTransform4f().translate([0,1.5,2.]),'intensity':{'type':'rgb','value':[1.0,1.0,1.02]}},'s':sensor(cam(16.),w,hh,spp)}); prm=mi.traverse(sc); LK=[k for k in prm.keys() if k.startswith('l.')]; assert 'l.to_world' in LK or 'l.position' in LK,LK
    names=[f'man{i}' for i in range(len(P0))]; HD=[i for i,(p,_,_) in enumerate(P0) if p['name'] in ('Object_1','w','eye','iris') or 'Material21892' in p['name']]; ARM=[i for i,(p,_,_) in enumerate(P0) if p['name'] in ('Object_0','glove1')]; piv=np.array([0,1.52,-.02]); lastg=-1
    for f in fr:
        o=f'{OUT}/{f:04d}.npy'
        if os.path.exists(o) and os.path.getsize(o)>1000: continue
        t=f/M.FPS; T0=time.time(); X=cam(t); prm['s.to_world']=mi.Transform4f(X); setl(prm,LK,X[:3,3]+X[:3,:3]@np.array([-.045,.030,.0])); c,pull,jk=lead_state(t); k=np.clip(.35+.45*pull+.5*jk,0,1.2) if t>16 else .4; sway=np.array([.006*np.sin(t*1.1),0,.005*np.sin(t*.8+1)])
        for i in ARM: a,b=P0[i][0],P1[i][0]; setv(prm,names[i],a['V']+(b['V']-a['V'])*k+sway*np.clip(a['V'][:,1:2]/1.4,0,1)+[0,G0,0],a['N']+(b['N']-a['N'])*k)
        Q=headpose(t)
        for i in HD: a=P0[i][0]; ww=(sst(a['V'][:,1],1.42,1.60) if a['name']=='Object_1' else np.ones(len(a['V'])))[:,None]; v=a['V']-piv; setv(prm,names[i],v+(v@Q.T-v)*ww+piv+sway+[0,G0,0],a['N']+(a['N']@Q.T-a['N'])*ww)
        hand=h0+(h1-h0)*k+sway*.7+[0,G0,0]; (lv,_),(kv,_)=lead_geo(hand,c)
        setv(prm,'lead',lv); setv(prm,'hook',kv)
        for i,(p,_) in enumerate(COL): setv(prm,f'col{i}',p['V']+c)
        n=sum(min(5,int((t-tp)*30)+1) for tp in M.PRINTS if t>tp)
        if n!=lastg: H_,mk=ground(t); V,N=gmesh(H_); setv(prm,'snow',V,N); prm['snow.vertex_snow']=mi.TensorXf(mk.reshape(-1,1).astype('f4')); lastg=n
        prm.update(); I=np.array(mi.render(sc,seed=f)); np.save(o,I[...,:4].astype('f2')); print(f,round(time.time()-T0,2),flush=True)
