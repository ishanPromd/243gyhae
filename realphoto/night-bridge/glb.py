import trimesh,numpy as np,mitsuba as mi,os
from PIL import Image
def load(path,flip=None):
    """GLB -> list of (V,F,UV,N,base image|color,normal image,rough,name) in world space (y up)"""
    sc=trimesh.load(path,process=False); out=[]
    if isinstance(sc,trimesh.Trimesh): sc=trimesh.Scene(sc)
    for node in sc.graph.nodes_geometry:
        T,g=sc.graph[node]; m=sc.geometry[g]
        if not hasattr(m,'faces') or len(m.faces)==0: continue
        V=trimesh.transform_points(m.vertices,T); N=np.asarray(m.vertex_normals)@np.linalg.inv(T[:3,:3]); N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9
        uv=getattr(m.visual,'uv',None); mat=getattr(m.visual,'material',None); img=getattr(mat,'baseColorTexture',None) if mat is not None else None; col=getattr(mat,'baseColorFactor',None) if mat is not None else None
        nm=getattr(mat,'normalTexture',None) if mat is not None else None; mr=getattr(mat,'metallicRoughnessTexture',None) if mat is not None else None
        if img is None and mat is not None and hasattr(mat,'image'): img=mat.image
        col=(np.asarray(col[:3],float)/(255 if np.asarray(col).dtype==np.uint8 or max(col)>1 else 1)) if col is not None else np.array([.6]*3)
        out.append(dict(V=V.astype('f4'),F=np.asarray(m.faces,'u4'),uv=None if uv is None else np.asarray(uv,'f4'),N=N.astype('f4'),img=img,col=col,nm=nm,mr=mr,name=g))
    return out
def ply(p,path):
    uv=p['uv'] if p['uv'] is not None else np.zeros((len(p['V']),2),'f4'); K=['x','y','z','nx','ny','nz','u','v']; v=[p['V'],p['N'],uv[:,:1],1-uv[:,1:]]
    v=np.concatenate(v,1).astype('<f4')
    f=np.empty(len(p['F']),dtype=[('n','u1'),('i','<u4',3)]); f['n']=3; f['i']=p['F']
    with open(path,'wb') as h: h.write(('ply\nformat binary_little_endian 1.0\nelement vertex %d\n'%len(v)+''.join(f'property float {k}\n' for k in K)+'element face %d\nproperty list uchar uint vertex_indices\nend_header\n'%len(f)).encode()); h.write(v.tobytes()); h.write(f.tobytes())
    return path
_n=[0]
def mesh(p,bsdf):
    d=os.environ.get('PLYDIR','/tmp'); _n[0]+=1; f=ply(p,f'{d}/m{os.getpid()}_{_n[0]}.ply'); m=mi.load_dict({'type':'ply','filename':f,'b':bsdf}); os.remove(f)
    if p.get('attr') is not None: m.add_attribute('vertex_snow',mi.TensorXf(np.ascontiguousarray(np.asarray(p['attr'],'f4').reshape(-1,1))))
    return m
def bitmap(im,srgb=True,size=2048,gain=1.):
    im=im.convert('RGB'); 
    if max(im.size)>size: im=im.resize((size,size))
    a=np.asarray(im,'f4')/255
    if srgb: a=np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)
    return mi.load_dict({'type':'bitmap','bitmap':mi.Bitmap(np.clip(a*gain,0,1).astype('f4')),'raw':True})
def bsdf(p,gain=1.,rough=.75,size=2048,normal=True):
    r={'type':'bitmap','bitmap':mi.Bitmap(np.clip(np.asarray(p['mr'].convert('RGB'),'f4')[...,1:2]/255,.3,1)),'raw':True} if p['mr'] is not None else rough
    d={'type':'principled','base_color':bitmap(p['img'],True,size,gain) if p['img'] is not None and p['uv'] is not None else {'type':'rgb','value':[float(min(1,c*gain)) for c in p['col']]},'roughness':r,'specular':.35}
    if normal and p['nm'] is not None and p['uv'] is not None: d={'type':'normalmap','normalmap':bitmap(p['nm'],False,size),'b':d}
    return mi.load_dict({'type':'twosided','b':d})
