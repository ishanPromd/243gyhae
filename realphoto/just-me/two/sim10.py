"""lets the coat fall as cloth over the moving body. python sim10.py JOB.npz OUT.npz
JOB: body (steps,points,3) bodyF, coat (steps,points,3) goal posture, coatV rest net, coatF, pin (points), sps steps a second, every: which steps are kept, col*: still things (V,F)"""
import bpy,sys,os,struct,time,numpy as np
z=np.load(sys.argv[1]); out=sys.argv[2]; t0=time.time(); T=len(z['body']); sps=float(z['sps']); tmp=out+'.d'; os.makedirs(tmp,exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.fps=int(sps); sc.frame_start=1; sc.frame_end=T; sc.gravity=(0,0,-9.81)
def pc2(p,A):
    with open(p,'wb') as f: f.write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,A.shape[1],1.,1.,A.shape[0])); np.asarray(A,'<f4').tofile(f)
def mesh(n,V,F):
    me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(V).tolist(),[],[list(dict.fromkeys(map(int,f))) for f in F]); me.update(); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o); return o
def moving(o,A,n):
    p=os.path.join(tmp,n+'.pc2'); pc2(p,A); m=o.modifiers.new('mc','MESH_CACHE'); m.cache_format='PC2'; m.filepath=p; m.frame_start=1; m.interpolation='LINEAR'; return m
def collide(o,out_=.005,inn=.02,fr=3.):
    o.modifiers.new('c','COLLISION'); c=o.collision; c.thickness_outer=out_; c.thickness_inner=inn; c.cloth_friction=fr; c.damping=.4; c.use_culling=False if o.name!='body' else True
b=mesh('body',z['body'][0],z['bodyF']); moving(b,z['body'],'body'); collide(b)
for k in [k for k in z.files if k.startswith('colV')]: collide(mesh(k,z[k],z[k.replace('colV','colF')]),.006,.06,12.)
c=mesh('coat',z['coatV'],z['coatF']); c.shape_key_add(name='Basis'); r=c.shape_key_add(name='rest'); moving(c,z['coat'],'coat'); g=c.vertex_groups.new(name='pin'); pin=z['pin']
for q in np.unique(np.round(pin,2)):
    if q>0: g.add(np.nonzero(np.abs(np.round(pin,2)-q)<1e-6)[0].tolist(),float(q),'REPLACE')
m=c.modifiers.new('cl','CLOTH'); s=m.settings; s.quality=int(z['q']) if 'q' in z.files else 5; s.time_scale=25./sps; s.mass=.45; s.air_damping=1.2; s.tension_stiffness=28.; s.compression_stiffness=18.; s.shear_stiffness=9.; s.bending_stiffness=float(z['bend']) if 'bend' in z.files else 10.; s.tension_damping=6.; s.compression_damping=6.; s.shear_damping=5.; s.bending_damping=2.; s.vertex_group_mass='pin'; s.pin_stiffness=float(z['ps']) if 'ps' in z.files else 6.; s.rest_shape_key=r
q=m.collision_settings; q.use_collision=True; q.collision_quality=int(z['cq']) if 'cq' in z.files else 3; q.distance_min=.004; q.use_self_collision=bool(int(z['self'])) if 'self' in z.files else False; q.self_distance_min=.004; q.damping=.2; m.point_cache.frame_start=1; m.point_cache.frame_end=T
keep=z['every']; O=[]; k=0
for f in range(1,T+1):
    sc.frame_set(f)
    if k<len(keep) and keep[k]==f-1:
        e=c.evaluated_get(bpy.context.evaluated_depsgraph_get()); X=np.empty(len(e.data.vertices)*3,'f4'); e.data.vertices.foreach_get('co',X); O.append(X.reshape(-1,3).copy()); k+=1
    if f%120==0: print('step',f,'of',T,round(time.time()-t0,1),flush=True)
np.savez_compressed(out,X=np.array(O,'f4')); print('cloth done',len(O),round(time.time()-t0,1)); import shutil; shutil.rmtree(tmp)
