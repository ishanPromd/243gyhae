"""The stranger: real garment models (jacket with hood, jeans, shoes) dressed on nothing, arms posed, gloves and a scarf modelled here, snow on his shoulders. Metres, y up, facing +z."""
import numpy as np,trimesh,os,mitsuba as mi
from glb import load,mesh,bitmap
from skimage.measure import marching_cubes
D=os.environ.get('GLB','glb'); sst=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def R(ax,deg):
    a=np.radians(deg); c,s=np.cos(a),np.sin(a); return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax])
KS=.1253; Y0=.80; NX=.90; toM=lambda P:(P-[0,7.4,-.25])*KS+[0,Y0,0]
SH=np.array([2.1,12.85,-.55]); AD=np.array([.723,-.690,0]); AN=np.array([.690,.723,0]); EL=SH+AD*2.35
def arm(P,N,side,down,fwd,elbow,inn=0.):
    """bend one sleeve of the jacket (jacket units); returns new P,N and the transform at the cuff"""
    m=np.array([side,1,1.]); p=P*m; n=N*m; s=(p-SH)@AD; q=(p-SH)@AN; w=sst(s,-.9,.9)*sst(q,-1.5,-.85)*(p[:,0]>.9); we=w*sst(s,1.7,3.0)
    def f(p,n,w,we):
        o=np.zeros_like(p); on=np.zeros_like(n)
        A=R('x',-fwd)@R('y',inn)@R('z',-down); B=R('x',-elbow)
        for i in range(len(p)):
            a=w[i]; Rw=R('x',-fwd*a)@R('y',inn*a)@R('z',-down*a); el=SH+Rw@(EL-SH); v=Rw@(p[i]-SH)+SH; Re=R('x',-elbow*we[i]); o[i]=Re@(v-el)+el if a>.5 else v; on[i]=Re@(Rw@n[i])
        return o,on
    k=np.nonzero(w>1e-3)[0]; o,on=f(p[k],n[k],w[k],we[k]); p[k]=o; n[k]=on; A=R('x',-fwd)@R('y',inn)@R('z',-down); el=SH+A@(EL-SH); B=R('x',-elbow); cuff=B@(SH+A@(AD*4.15)+0-el)+el; d=B@(A@AD); return p*m,n*m,toM((cuff*m)[None])[0],d*m
def sub(p,k=1):
    V=np.concatenate([p['V'],p['N'],p['uv']],1)
    F=p['F'].astype(np.int64)
    for _ in range(k): V,F=trimesh.remesh.subdivide(V[:, :],F) if V.shape[1]==3 else _sub(V,F)
    q=dict(p); q['V'],q['N'],q['uv']=V[:,:3].astype('f4'),V[:,3:6].astype('f4'),V[:,6:].astype('f4'); q['N']/=np.linalg.norm(q['N'],axis=1,keepdims=True)+1e-9; q['F']=F.astype('u4'); return q
def _sub(V,F):
    e=np.sort(np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]),1); u,i=np.unique(e,axis=0,return_inverse=True); i=i.reshape(3,-1).T+len(V); return np.concatenate([V,(V[u[:,0]]+V[u[:,1]])/2]),np.concatenate([np.stack([F[:,0],i[:,0],i[:,2]],1),np.stack([F[:,1],i[:,1],i[:,0]],1),np.stack([F[:,2],i[:,2],i[:,1]],1),i])
def sdf_mesh(fn,lo,hi,h):
    g=[np.arange(a,b,h) for a,b in zip(lo,hi)]; X=np.stack(np.meshgrid(*g,indexing='ij'),-1); v,f,n,_=marching_cubes(fn(X).astype('f4'),0,spacing=(h,)*3); return v+np.array(lo),f[:,::-1],n
smin=lambda a,b,k: -np.log(np.exp(-a/k)+np.exp(-b/k)+1e-300)*k
def cap(X,a,b,r): a,b=np.array(a,float),np.array(b,float); t=np.clip(((X-a)@(b-a))/((b-a)@(b-a)),0,1)[...,None]; return np.linalg.norm(X-a-t*(b-a),axis=-1)-r
def glove(curl=1.):
    """a leather-gloved hand, wrist at 0, fingers along +y, palm facing -z, thumb to +x"""
    def fn(X):
        d=cap(X,(-.012,.02,0),(-.014,.075,0),.022); d=smin(d,cap(X,(.014,.02,0),(.018,.072,0),.022),.006); d=smin(d,cap(X,(0,-.05,0),(0,.01,0),.029),.008)
        for i,(x,l) in enumerate(((-.033,.72),(-.012,.92),(.010,1.),(.031,.92))):
            k=(x,.082-.006*abs(i-1.7),0); a=np.radians(70*curl); p1=(x,k[1]+.040*l*np.cos(a),-.040*l*np.sin(a)-.004); b=a+np.radians(85*curl); p2=(x*.95,p1[1]+.026*l*np.cos(b),p1[2]-.026*l*np.sin(b)); c=b+np.radians(55*curl); p3=(x*.92,p2[1]+.020*l*np.cos(c),p2[2]-.020*l*np.sin(c))
            f=np.minimum(np.minimum(cap(X,k,p1,.0112),cap(X,p1,p2,.0106)),cap(X,p2,p3,.0100)); d=smin(d,f,.0028)
        d=smin(d,np.minimum(cap(X,(.028,.03,-.008),(.045,.055,-.030),.0125),cap(X,(.045,.055,-.030),(.020,.078,-.050),.0112)),.004); r=np.sin(X[...,1]*260)*np.sin(X[...,0]*190+X[...,2]*120)*.0005; return d+r
    return sdf_mesh(fn,(-.075,-.06,-.085),(.085,.15,.05),.0026)
def align(y,z):
    y=y/np.linalg.norm(y); z=z-y*(z@y); z/=np.linalg.norm(z); return np.stack([np.cross(y,z),y,z],1)
def snowmask(V,N,seed=3,lo=.50):
    r=np.random.default_rng(seed); f=np.concatenate([np.full(24,16.),np.full(24,60.),np.full(30,210.),np.full(30,520.)]); k=r.normal(size=(len(f),3)); k*=(f/np.linalg.norm(k,axis=1))[:,None]; ph=r.uniform(0,6.28,len(f)); w=np.concatenate([np.full(24,.30),np.full(24,.24),np.full(30,.20),np.full(30,.17)]); a=np.zeros(len(V))
    for i in range(len(f)): a+=w[i]*np.sin(V@k[i]+ph[i])
    return sst((N[:,1]-lo)*2.2+.55*a-.22,-.10,.38)*sst(V[:,1],.75,1.0)
def cloth(p,gain,snow=None,tint=(1,1,1),rough=.9):
    d={'type':'principled','base_color':bitmap(p['img'],True,2048,np.array(tint,'f4')*gain),'roughness':rough,'specular':.25,'sheen':.3}
    if p.get('nm') is not None: d={'type':'normalmap','normalmap':bitmap(p['nm'],False,2048),'b':d}
    return d
def hood(P):
    P=P.copy(); k=sst(P[:,1],13.0,14.2); P[:,1]=np.where(P[:,1]>13.3,13.3+(P[:,1]-13.3)*.84,P[:,1]); P[:,0]*=1+.10*k; P[:,2]=(P[:,2]+.1)*(1+.10*k)-.1; return P
def wool(col,rough=1.): return {'type':'principled','base_color':{'type':'rgb','value':col},'roughness':rough,'sheen':.8,'specular':.15}
def head():
    """a head deep in the hood: wool hat down to the brows, scarf up to the eyes"""
    o=[]; piv=np.array([0,1.50,.0]); X=R('x',6); off=np.array([0,.150,-.020]); g=lambda V:(V-piv)@X.T+piv+off; EY=1.5665
    p=[p for p in load(f'{D}/e078184.glb') if 'Material21892' in p['name']][0]; skin=dict(p); skin['V']=g(p['V'].astype(float)).astype('f4'); skin['N']=(p['N']@X.T).astype('f4')
    o.append((skin,{'type':'principled','base_color':bitmap(p['img'],True,1024,np.array([.40,.33,.29],'f4')),'roughness':.6,'specular':.35},None))
    q=sub(p,2); L=q['V'].astype(float); N=q['N'].astype(float); an=np.arctan2(L[:,0],L[:,2]-.03)
    def garment(d,keep,col): 
        F=q['F'][keep[q['F']].any(1)]; V=L+N*d[:,None]; m=trimesh.Trimesh(V,F,process=False); o.append((dict(name='w',V=g(V).astype('f4'),F=F.astype('u4'),N=(np.asarray(m.vertex_normals)@X.T).astype('f4'),uv=None,img=None,nm=None),wool(col),None))
    cut=EY-.0165-.010*np.clip(np.abs(L[:,0])/.05,0,1.5)**2+.0016*np.sin(L[:,0]*130); k=sst(cut+.003-L[:,1],0,.006); fold=np.sin(L[:,1]*120+2.2*np.sin(L[:,0]*17+1)+1.5*np.sin(L[:,2]*24)); knit=np.sin((L[:,1]+.02*an)*1500)*np.sin(an*150)
    garment(k*(.0135+.0045*fold+.0011*knit)+(1-k)*-.006,L[:,1]<cut+.004,[.055,.050,.050])
    cu=EY+.0165+.004*np.clip(np.abs(L[:,0])/.05,0,1.5)**2; k=sst(L[:,1]-cu+.003,0,.005); garment(k*(.0095+.0022*np.sin(an*46)+.004*sst(cu+.032-L[:,1],0,.004))+(1-k)*-.006,L[:,1]>cu-.004,[.018,.022,.032])
    for sx in (-1,1):                                                                   # eyes: narrowed against the light
        r=.0122; u=np.linspace(0,np.pi,25); v=np.linspace(0,2*np.pi,33)[:-1]; U,W=np.meshgrid(u,v,indexing='ij'); n=np.stack([np.sin(U)*np.cos(W),np.sin(U)*np.sin(W),np.cos(U)],-1).reshape(-1,3); id_=lambda i,j:i*32+j%32
        F=np.array([[id_(i,j),id_(i+1,j),id_(i+1,j+1)] for i in range(24) for j in range(32)]+[[id_(i,j),id_(i+1,j+1),id_(i,j+1)] for i in range(24) for j in range(32)]); c=np.array([sx*.0312,EY+.0005,.0870]); iris=(n[:,2]>np.cos(np.arcsin(.0062/r)))
        o.append((dict(name='eye',V=g(n*r+c).astype('f4'),F=F.astype('u4'),N=(n@X.T).astype('f4'),uv=None,img=None,nm=None),{'type':'principled','base_color':{'type':'rgb','value':[.20,.17,.155]},'roughness':.12,'specular':.6},None)); F2=F[iris[F].any(1)]
        o.append((dict(name='iris',V=g(n*(r+.0004)+c).astype('f4'),F=F2.astype('u4'),N=(n@X.T).astype('f4'),uv=None,img=None,nm=None),{'type':'principled','base_color':{'type':'rgb','value':[.012,.010,.009]},'roughness':.08,'specular':.7},None))
    def fn(P):                                                                           # the rest of the scarf, wound twice round the neck
        d=9.; 
        for y,rx,rz,t,z0,ph in ((1.585,.086,.080,.030,-.005,0.),(1.545,.098,.094,.032,.002,1.7),(1.512,.090,.088,.030,.0,3.)):
            a=np.arctan2(P[...,0],P[...,2]-z0); yy=y+.010*np.sin(a*2+ph)-.012*np.cos(a); rr=np.sqrt((P[...,0]/rx)**2+((P[...,2]-z0)/rz)**2); e=np.sqrt(((rr-1)*rx)**2+((P[...,1]-yy)*.85)**2)-t*(1+.14*np.sin(a*5+ph*2)+.07*np.sin(a*11+ph)); d=smin(d,e+.0022*np.sin((P[...,1]+.01*a)*420+3*np.sin(a*3)),.004)
        return d
    v,f,n=sdf_mesh(fn,(-.15,1.46,-.14),(.15,1.64,.16),.0032); o.append((dict(name='scarf',V=v.astype('f4'),F=f.astype('u4'),N=n.astype('f4'),uv=None,img=None,nm=None),wool([.055,.050,.050]),snowmask(v,n,9)*.55)); return o
def parts(down=(41,42),fwd=(34,4),elbow=(16,14),inn=(12,0)):
    """-> list of (arrays, bsdf dict, snow mask) and the point where the lead leaves the hand"""
    out=[]; J=load(f'{D}/a0ba031e.glb'); hand=None
    for p in J:
        p=sub(p,2); P,N=p['V'].astype(float),p['N'].astype(float); cu=[]
        if p['name']=='Object_0':
            for i,side in enumerate((1,-1)): P,N,c,d=arm(P,N,side,down[i],fwd[i],elbow[i],inn[i]); cu.append((c,d,side))
            for c,d,side in cu:
                v,f,n=glove(1. if side==1 else .55); v*=.90; A=align(d,np.array([0,.9,.45]) if side==1 else np.array([side*1.,0,.15]));
                if side==-1: v[:,0]*=1
                v=v@A.T+c*[NX,1,1]-d*.022; n=n@A.T; out.append((dict(name='glove%d'%side,V=v.astype('f4'),F=f.astype('u4'),N=n.astype('f4'),uv=None,img=None,nm=None),{'type':'principled','base_color':{'type':'rgb','value':[.016,.014,.013]},'roughness':.62,'specular':.3},snowmask(v,n)*.35))
                if side==1: hand=c*[NX,1,1]+d*.045+np.array([0,-.012,.035])
        P=toM(hood(P) if p['name']=='Object_1' else P); P[:,0]*=1 if p['name']=='Object_1' else NX; sn=snowmask(P,N)
        if p['name']=='Object_1': c=P-[0,1.66,.0]; c/=np.linalg.norm(c,axis=1,keepdims=True); sn=sn*sst((c*N).sum(1),.15,.5)
        else: sn=sn*(1-sst(P[:,1],1.50,1.53)*(np.hypot(P[:,0],P[:,2])<.14))
        P=P+N*(sn*.0045)[:,None]; p['V'],p['N']=P.astype('f4'),N.astype('f4'); out.append((p,cloth(p,.50,tint=(.80,.90,1.)),sn))
    for p in load(f'{D}/4fc7bc06.glb'):
        if 'M_Jeans' in p['name']: p=sub(p,2); P=(p['V']-[0,.89,1.5])*.0104; P[:,0]*=1.08; p['V']=P.astype('f4'); out.append((p,cloth(p,.30,tint=(.80,.92,1.1)),sst(snowmask(P*1.3+[0,1.2,0],np.stack([0*P[:,0],.9-P[:,1]*2.4,0*P[:,0]],1),5),.1,.9)*.9))
    return out+head(),hand      # a head deep in the hood, a knitted scarf pulled up over the nose
def bs(d,snow):
    if d['type']=='mask': return mi.load_dict(d)
    s={'type':'diffuse','reflectance':{'type':'rgb','value':[.80,.82,.86]}}; return mi.load_dict({'type':'twosided','b':d}) if snow is None else mi.load_dict({'type':'blendbsdf','weight':{'type':'mesh_attribute','name':'vertex_snow'},'a':{'type':'twosided','b':d},'c':{'type':'twosided','b':s}})
def shapes(pr,off=np.zeros(3),yaw=0.):
    o={}
    for i,(p,d,sn) in enumerate(pr): q=dict(p); q['V']=(p['V']@R('y',yaw).T+off).astype('f4'); q['N']=(p['N']@R('y',yaw).T).astype('f4'); q['attr']=sn; o[f'man{i}']=mesh(q,bs(d,sn))
    return o
