"""a recorded movement on the common skeleton: Clip(file) -> t, G[joint] (n,4,4) in metres, z up, he looks towards -y; Skin() -> the body that goes with it"""
import os,sys,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); from q import glb,acc,qmat
C=np.array([[1.,0,0,0],[0,0,-1.,0],[0,1.,0,0],[0,0,0,1.]])
def trs(n,cnt,ch,t):
    q=np.tile(np.array(n.get('rotation',[0,0,0,1.])),(cnt,1)); x=np.tile(np.array(n.get('translation',[0,0,0.])),(cnt,1)); s=np.array(n.get('scale',[1,1,1.]))
    if 'rotation' in ch: a,v=ch['rotation']; f=np.cumprod(np.r_[1,np.where((v[1:]*v[:-1]).sum(1)<0,-1,1)]); v=v*f[:,None]; q=np.stack([np.interp(t,a,v[:,k]) for k in range(4)],1); q/=np.linalg.norm(q,axis=1)[:,None]
    if 'translation' in ch: a,v=ch['translation']; x=np.stack([np.interp(t,a,v[:,k]) for k in range(3)],1)
    M=np.tile(np.eye(4),(cnt,1,1)); M[:,:3,:3]=qmat(q)*s[None,None,:]; M[:,:3,3]=x; return M
class Clip:
    def __init__(s,f,fps=60.):
        p=f if os.path.exists(f) else os.path.join(HERE,'../mocap/eng',f+'.glb'); j,B=glb(p); N=j['nodes']; par={c:i for i,n in enumerate(N) for c in n.get('children',[])}; T={}; tm=0
        for c in j['animations'][0]['channels']: q=j['animations'][0]['samplers'][c['sampler']]; t=acc(j,B,q['input'])[:,0]; tm=max(tm,t[-1]); T.setdefault(c['target']['node'],{})[c['target']['path']]=(t,acc(j,B,q['output']))
        s.t=np.arange(0,tm,1/fps); G={}
        def go(i):
            if i not in G: M=trs(N[i],len(s.t),T.get(i,{}),s.t); G[i]=(go(par[i])@M) if i in par else M
            return G[i]
        s.G={N[i].get('name',str(i)):C@go(i) for i in range(len(N))}; s.par={N[c]['name']:N[p]['name'] for c,p in par.items()}
    def P(s,n): return s.G[n][:,:3,3]
class Skin:
    def __init__(s,f='DragLeftLeg_FW'):
        j,B=glb(os.path.join(HERE,'../mocap/eng',f+'.glb')); sk=j['skins'][0]; s.names=[j['nodes'][i]['name'] for i in sk['joints']]; s.ib=acc(j,B,sk['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1); V=[];F=[];J=[];W=[];s.part=[];n=0
        for m in j['meshes']:
            for p in m['primitives']: a=p['attributes']; v=acc(j,B,a['POSITION']); V.append(v); F.append(acc(j,B,p['indices']).astype(int).reshape(-1,3)+n); J.append(np.rint(acc(j,B,a['JOINTS_0'])*(1 if j['accessors'][a['JOINTS_0']].get('normalized') is None else 1)).astype(int)); W.append(acc(j,B,a['WEIGHTS_0'])); s.part+= [m['name']]*len(v); n+=len(v)
        s.V=np.vstack(V); s.F=np.vstack(F); s.J=np.vstack(J); s.W=np.vstack(W); s.W/=s.W.sum(1,keepdims=True); s.part=np.array(s.part)
    def mats(s,c,i): return np.stack([c.G[n][i] for n in s.names])@s.ib
    def pose(s,M,V=None,J=None,W=None):
        V,J,W=(s.V if V is None else V),(s.J if J is None else J),(s.W if W is None else W); A=(M[J]*W[...,None,None]).sum(1); return np.einsum('nij,nj->ni',A[:,:3,:3],V)+A[:,:3,3]
def draw(img,V,F,cam,col=(200,200,200)):
    """quick shaded picture. cam: (yaw deg, centre xyz, pixels per metre)"""
    import cv2; ya,c,k=cam; a=np.radians(ya); R=np.array([[np.cos(a),np.sin(a),0],[0,0,-1.],[-np.sin(a),np.cos(a),0]]); h,w=img.shape[:2]; q=(V-np.array(c))@R.T; p=q[:,:2]*k+[w/2,h/2]; T=q[F]; nr=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); nr/=np.linalg.norm(nr,axis=1)[:,None]+1e-9; z=T[:,:,2].mean(1); sh=.25+.75*np.abs(nr@np.array([.35,-.5,.79])); pp=np.round(p[F]*8).astype(np.int32)
    for i in np.argsort(-z): cv2.fillConvexPoly(img,pp[i],[float(x*sh[i]) for x in col],cv2.LINE_8,3)
if __name__=='__main__':
    import cv2; from concurrent.futures import ProcessPoolExecutor as PP
    S=Skin(); print('joints',len(S.names),'verts',len(S.V),'parts',{k:(S.part==k).sum() for k in set(S.part)}); 
    def sheet(a):
        n,ts=a; c=Clip(n); rows=[]; h=c.P('pelvis')
        for ya in (0,90):
            r=[]
            for t in ts:
                i=min(int(t*60),len(c.t)-1); im=np.full((300,190,3),40,np.uint8); draw(im,S.pose(S.mats(c,i)),S.F,(ya,(h[i,0],h[i,1],.95),140)); cv2.putText(im,f'{t:.2f}',(4,14),0,.42,(0,255,255),1); r.append(im)
            rows.append(np.hstack(r))
        im=np.vstack(rows); cv2.putText(im,n,(60,16),0,.5,(80,255,80),1); cv2.imwrite(f'sh_{n}.png',im); fc=c.P('pelvis'); v=np.linalg.norm(np.gradient(fc[:,:2],c.t,axis=0),axis=1); return n,round(c.t[-1],1),'speed',np.percentile(v,[10,50,90]).round(2),'pelvis z',fc[:,2].min().round(2),fc[:,2].max().round(2)
    jobs=[(n,np.arange(8)*float(d)+float(a)) for n,a,d in (q.split(':') for q in sys.argv[1:])]
    with PP(4) as ex:
        for r in ex.map(sheet,jobs): print(*r)
