"""do Daniel's fingers go through a sleeve or a glove? how deep (mm) and how many points. python pen10.py F F ... (env PY_: a line of Python run first)"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../n7')]; import act9; sys.modules['act8']=act9; Fs=[float(x) for x in sys.argv[1:]]; sys.argv=['x']
import bpy,numpy as np; bpy.ops.wm.read_factory_settings(use_empty=True)
for c in ('man','lights','world','grass'):
    if c not in bpy.data.collections: bpy.context.scene.collection.children.link(bpy.data.collections.new(c))
import people9 as P,act9 as A; from mathutils.bvhtree import BVHTree; from mathutils import Vector
exec(os.environ.get('PY_','')); p=P.People()
def W(o):
    e=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m=e.to_mesh(); X=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',X); M=np.array(e.matrix_world); X=X.reshape(-1,3)@M[:3,:3].T+M[:3,3]; T=[tuple(q.vertices) for q in m.polygons]; e.to_mesh_clear(); return X,T
def inside(v,T):
    """ray counting in three directions"""
    n=0
    for d in (Vector((.13,.05,.99)),Vector((.97,.2,.11)),Vector((-.15,-.98,.1))):
        o=Vector(v); c=0; d=d.normalized()
        for _ in range(12):
            h=T.ray_cast(o,d,.35)
            if h[0] is None: break
            c+=1; o=h[0]+d*1e-4
        n+=c%2
    return n>=2
for F in Fs:
    p.set(F-A.X0); bpy.context.view_layer.update(); r=[f'{F:.2f}']
    for h in ('D_hand-1','D_hand1'):
        v,_=W(bpy.data.objects[h]); v=v[::max(1,len(v)//700)]
        for n,g in (('A',p.a),('B',p.b)):
            if g.b.hide_render: continue
            for k,o in (('coat',g.c),('glove',g.b)):
                X,Q=W(o); T=BVHTree.FromPolygons(X.tolist(),Q); N=[(i,T.find_nearest(Vector(x),.12)) for i,x in enumerate(v)]; N=[(i,q[3]) for i,q in N if q[0] is not None]; I=[d for i,d in N if inside(v[i],T)]
                if I: r.append(f'{h[2:]} in {n} {k}: {max(I)*1000:.0f} mm, {len(I)}/{len(v)}')
    print(*r,sep=' | ',flush=True)
