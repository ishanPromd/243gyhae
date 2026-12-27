"""a person of the film alone under bright lamps. python look10.py OUT.png A|B W H 'x,y,z>x,y,z:lens' F F ..."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../n7')]; import act9; sys.modules['act8']=act9
import bpy,numpy as np,cv2; from mathutils import Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True)
for c in ('man','lights','world','grass'):
    if c not in bpy.data.collections: bpy.context.scene.collection.children.link(bpy.data.collections.new(c))
import people9 as P
out,who,W,H,cam=sys.argv[1:6]; W,H=int(W),int(H); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=int(os.environ.get('SPP','24')); s.cycles.use_denoising=True; s.render.threads_mode='FIXED'; s.render.threads=int(os.environ.get('TH','2')); s.render.resolution_x=W; s.render.resolution_y=H; s.view_settings.view_transform='AgX'; s.view_settings.exposure=float(os.environ.get('EX','0'))
if who in 'AB': g=P.Ghost('gA' if who=='A' else 'gB',P.S6.wetcoat('wc'),who=='A',who=='A')
else:
    class G_:                                                                            # everybody together, seen from his eyes ('E') or from anywhere ('P'); the coats a little lighter
        def __init__(s): s.p=P.People(); [setattr(m.node_tree.nodes['Principled BSDF'].inputs['Base Color'],'default_value',(.10,.10,.11,1)) for m in bpy.data.materials if m.name.startswith(('A_','B_','a_wet','b_cloth')) and m.use_nodes and 'Principled BSDF' in m.node_tree.nodes and 'void' not in m.name]
        def set(s,F): s.p.set(F-act9.X0); s.S=s.p.a.S
    g=G_()
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.35,.4,.5,1); w.node_tree.nodes['Background'].inputs[1].default_value=2.5
def lamp(p,e,sz): l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=sz; o=bpy.data.objects.new('l',l); s.collection.objects.link(o); return o
L1,L2=lamp(0,900,1.2),lamp(0,700,.8); c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); s.collection.objects.link(c); s.camera=c; a,b=cam.split('>'); b,l=b.split(':'); a,b=[np.array([float(q) for q in x.split(',')]) for x in (a,b)]; c.data.lens=float(l); c.data.sensor_fit='HORIZONTAL'
rel=os.environ.get('REL'); O=[]
for F in [float(x) for x in sys.argv[6:]]:
    g.set(F); S=g.S; o=np.zeros(3)
    if rel: o=np.array(S['P'][P.IX['pelvis']] if rel=='p' else S['H'][rel][0])
    c.location=V(a+o); c.rotation_euler=V(b-a).to_track_quat('-Z','Y').to_euler(); L1.location=V(b+o+[1.5,-1.2,1.6]); L2.location=V(b+o+[-1.8,.6,1.2])
    for q in (L1,L2): q.rotation_euler=(V(b+o)-q.location).to_track_quat('-Z','Y').to_euler()
    if who=='E': e=act9.eye(F-act9.X0); gz=act9.gaze(F-act9.X0); from math import radians as rd; import mathutils as mu; d=np.array([np.sin(rd(gz[0]))*np.cos(rd(gz[1]+a[1])),np.cos(rd(gz[0]))*np.cos(rd(gz[1]+a[1])),np.sin(rd(gz[1]+a[1]))]); c.location=V(e); c.rotation_euler=V(d).to_track_quat('-Z','Y').to_euler(); c.data.lens=float(l); c.data.clip_start=.02; L1.location=V(e+[.5,-.2,.6]); L2.location=V(e+[-.6,.1,.5]); L1.data.energy=L2.data.energy=60; L1.data.size=L2.data.size=.5
    if who=='E':
        for q in (L1,L2): q.rotation_euler=(V(e+[0,.4,-.2])-q.location).to_track_quat('-Z','Y').to_euler()
    s.render.filepath='/dev/shm/lk%d.png'%os.getpid(); bpy.ops.render.render(write_still=True); I=cv2.imread(s.render.filepath); cv2.putText(I,'%.2f'%F,(6,18),0,.5,(0,220,255),1); O.append(I)
cv2.imwrite(out,np.hstack(O)); os.remove(s.render.filepath)
