"""the one other vehicle: a semi truck that rushes past on the left. python truck.py still T.. | part STEP OF -> truck/FFFFF.npz"""
import sys,os; sys.path.insert(0,'.'); import car,bpy,math,numpy as np,time; from car import *; import tl as T,road,dn
SZ=1.42; LY=1.16; LEN=10.03*SZ*LY; X0=-2.72; VT=26.; ty=lambda t:(t-T.PASS)*VT; eye=lambda P:np.asarray(P,float)-np.array(EYE)
def stage(k,spp):
    reset(); bpy.ops.import_scene.gltf(filepath='../obj/glb/'+[f for f in os.listdir('../obj/glb') if f.startswith('8d333a52')][0]); mats(); s=bpy.context.scene; o=[q for q in s.objects if q.type=='MESH'][0]; me=o.data; me.transform(o.matrix_world); o.parent=None; o.matrix_world=M4.Identity(4); n=len(me.vertices); v=np.zeros(n*3); me.vertices.foreach_get('co',v); v=v.reshape(-1,3); v=v*[-SZ,-SZ*LY,SZ]; v[:,1]-=v[:,1].max(); me.vertices.foreach_set('co',v.ravel()); me.update()                    # nose at y=0, pointing ahead
    for m in me.materials:
        b=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.38; b.inputs['Coat Weight'].default_value=.35; b.inputs['Coat Roughness'].default_value=.12
        for l in list(b.inputs['Roughness'].links): m.node_tree.links.remove(l)
    for u in [q for q in s.objects if q!=o]: bpy.data.objects.remove(u)
    o.name='truck'; camera(int(CW*k),int(CH*k),CF*k); cy=cycles(spp,denoise=False); s.cycles.max_bounces=3; s.cycles.adaptive_threshold=.03; vl=s.view_layers[0]; [vl.lightgroups.add(name=g) for g in ('amb','head','haz','mark','tail')]; s.world.lightgroup='amb'; bg=s.world.node_tree.nodes['Background']; bg.inputs[0].default_value=(1,1,1,1); bg.inputs[1].default_value=1.; s.render.film_transparent=True; K=[]
    def bulb(n,p,r,g,e): q=lathe(n,[(r*.2,r*.55),(r,.0),(r*.8,-r*.3)],emat('em_'+g+str(e),(1,1,1),e),M4.Translation(p),12,'bulbs'); q.lightgroup=g; q.parent=o; return q
    for y in np.linspace(-.05,-LEN+.1,9)[1:]: bulb('mk',(1.335,y,1.16),.030,'mark',9.); y<-6 and bulb('mk',(1.33,y,3.68),.026,'mark',7.)
    for sg in (-1,1):
        for dx,z in ((1.12,1.02),(.92,1.02),(1.20,3.62)): q=bulb('tl',(sg*dx,-LEN-.02,z),.062 if z<2 else .035,'tail',16.); q.rotation_euler=(pi/2,0,0)
        l=lamp('SPOT','hl%d'%sg,(sg*.68,2.15,.62),(sg*.68-.5,30,.45),900,.05,None,'head',cone=1.75,blend=.9); lamp('AREA','hz%d'%sg,(sg*.88,2.05,.66),(-2.4,2.6,1.2),18,.14,.1,'haz')
        a=lamp('AREA','ta%d'%sg,(sg*1.0,-LEN-.25,1.05),(sg*1.0,-LEN,1.2),7.,.5,.15,'tail'); a.parent=o
    for q in (-LEN*.3,-LEN*.62,-LEN*.92): a=lamp('AREA','ma',(1.75,q,1.1),(1.3,q,1.6),2.2,2.,.1,'mark'); a.parent=o
    s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5; exr('t_tmp%d.exr'%os.getpid()); return o,s
def shot(o,s,t,k):
    y=ty(t); o.animation_data_clear(); 
    for f,yy in ((0,y-VT/30),(1,y),(2,y+VT/30)): o.location=(X0,yy,0); o.keyframe_insert('location',frame=f)
    try: F=o.animation_data.action.fcurves
    except AttributeError: F=[c for L in o.animation_data.action.layers for st in L.strips for b in st.channelbags for c in b.fcurves]
    for c in F: [setattr(p,'interpolation','LINEAR') for p in c.keyframe_points]
    s.frame_set(1); r=y-LEN; C=[(X0+a*1.45,max(b,.9),c) for a in (-1,1) for b in np.linspace(r-.5,y+.5,12) for c in (0,4.15)]; q=eye(C)[:,[0,2,1]]; px,py=road.project(q); m=np.abs(px)<9e4; x0,x1,y0,y1=max(0,int(px.min())-20),min(CW,int(px.max())+20),max(0,int(py.min())-20),min(1080,int(py.max())+20)
    tl=[(X0+a,r,1.02) for a in (-1.12,-.92,.92,1.12)]; X,Y=road.project(eye(tl)[:,[0,2,1]]); tails=np.array([(a,b,.062/max(r,.5)*CF if r>1.6 else 0) for a,b in zip(X,Y)]); base=dict(box=np.array([x0,x1,y0,y1]),tails=tails)
    if x1-x0<8 or y1-y0<8: return dict(base,empty=1)
    R=s.render; R.use_border=True; R.use_crop_to_border=True; R.border_min_x,R.border_max_x=x0/CW,x1/CW; R.border_min_y,R.border_max_y=1-y1/CH,1-y0/CH; f='t_tmp%d.exr'%os.getpid(); R.filepath=os.path.abspath(f); bpy.ops.render.render(write_still=True); G=('amb','head','haz','mark','tail'); L,a=dn.layers(f,G); return dict(base,a=a.astype('f2'),**{g:np.minimum(L[g],6e4).astype('f2') for g in L})
if __name__=='__main__':
    os.makedirs('truck',exist_ok=True); k=.6; o,s=stage(k,int(os.environ.get('SPP','20'))); s.render.threads=int(os.environ.get('TH','2')); a=sys.argv
    if a[1]=='still': J=[int(round(float(x)*30)) for x in a[2:]]
    else: A=int((T.PASS+1.0/VT)*30); J=[i for i in range(A,int((T.PASS+(LEN+50)/VT)*30)+1) if i%int(a[2])==int(a[3])]
    for i in J:
        f=f'truck/{i:05d}.npz'
        if os.path.exists(f) and a[1]!='still': continue
        t0=time.time(); np.savez(f+'.tmp.npz',**shot(o,s,i/30.,k)); os.replace(f+'.tmp.npz',f); print('TRUCK',i,round(time.time()-t0,1),flush=True)
