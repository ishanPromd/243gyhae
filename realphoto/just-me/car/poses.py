"""quick look at the poses without the car: python poses.py OUT.jpg T..  (left: his own eyes, right: from the side)"""
import sys,cv2; from car6 import *; sys.path.insert(0,'../film'); import act,body6 as B6
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; c=sc.cycles; c.samples=int(os.environ.get('SPP','6')); c.use_denoising=True; c.max_bounces=2; sc.render.threads_mode='FIXED'; sc.render.threads=int(os.environ.get('TH','2')); w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.38,.45,1); w.node_tree.nodes['Background'].inputs[1].default_value=.5
q=bpy.data.collections.new('fg'); sc.collection.children.link(q)
l=bpy.data.objects.new('l',bpy.data.lights.new('l','AREA')); l.data.energy=25; l.data.size=1.2; l.location=(.3,1.2,2.2); l.rotation_euler=(-.5,.1,0); sc.collection.objects.link(l)
def box(a,b,col):
    bpy.ops.mesh.primitive_cube_add(size=1,location=[(x+y)/2 for x,y in zip(a,b)]); o=bpy.context.object; o.scale=[y-x for x,y in zip(a,b)]; m=bpy.data.materials.new('b'); m.use_nodes=True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*col,1); o.data.materials.append(m)
box((-.645,-.25,.30),(-.125,.55,.485),(.25,.25,.27)); box((-.10,-.05,.3),(.10,.40,.632),(.35,.2,.2)); box((-.85,-.05,.3),(-.75,.42,.713),(.2,.35,.2))
bpy.ops.mesh.primitive_torus_add(major_radius=B6.RIM,minor_radius=.014,location=B6.WHC,rotation=V(B6.WHN).to_track_quat('Z','Y').to_euler()); D=B6.Driver(); O=[]; W_,H_=360,520
for t in map(float,sys.argv[2:]):
    L,R=act.hand(-1,t),act.hand(1,t); p=act.body(t); D.set(L,R,tuple(p[0]),twist=p[1],roll=p[2]); ya,pi,ro,f,e,st=act.head(t); o=[]
    for cam in ('pov','side'):
        if cam=='pov': planar(V(act.EYE),float(os.environ.get('YA','0')),float(os.environ.get('PI','-38')),340,W_,H_)
        else: planar(V((-1.5,1.05,1.15)),120,-22,420,W_,H_)
        sc.render.filepath=os.path.abspath('../prev/_p%d.png'%os.getpid()); bpy.ops.render.render(write_still=True); o.append(cv2.imread(sc.render.filepath))
    i=np.vstack(o); cv2.putText(i,'%.2f'%t,(8,24),0,.7,(255,255,255),2); O.append(i)
os.remove(sc.render.filepath); cv2.imwrite(sys.argv[1],np.hstack(O))
