"""do the hands touch what they hold? distances in metres (minus: inside). python touch10.py F F ..."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../n7')]; import act9; sys.modules['act8']=act9; Fs=[float(x) for x in sys.argv[1:]]; sys.argv=['x']
import bpy,numpy as np; bpy.ops.wm.read_factory_settings(use_empty=True)
for c in ('man','lights','world','grass'):
    if c not in bpy.data.collections: bpy.context.scene.collection.children.link(bpy.data.collections.new(c))
import people9 as P,act9 as A,man as MN; from scipy.spatial import cKDTree as KD
p=P.People(); print([o.name for o in bpy.data.objects if o.name.startswith('D')])
def W(n): o=bpy.data.objects[n].evaluated_get(bpy.context.evaluated_depsgraph_get()); m=o.to_mesh(); X=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',X); N=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('normal',N); M=np.array(o.matrix_world); o.to_mesh_clear(); return X.reshape(-1,3)@M[:3,:3].T+M[:3,3],N.reshape(-1,3)@M[:3,:3].T
G=P.Ghost.FL; hk=[np.unique(G[1][G[2]==0]) ]; side=np.sign(G[0][:,0])
for F in Fs:
    p.set(F-A.X0); bpy.context.view_layer.update(); (c,cn)=W('D_coat'); T=KD(c); e=A.eye(F-A.X0); o=[]
    def dist(X,V,N,K): d,i=K.query(X); s=((X-V[i])*N[i]).sum(1); return np.where((s<0)&(d<.05),-d,d)
    for n,g in (('A',p.a),('B',p.b)):
        if g.b.hide_render: continue
        X=np.empty(len(g.b.data.vertices)*3,'f4'); g.b.data.vertices.foreach_get('co',X); X=X.reshape(-1,3)
        for q,s_ in (('l',1),('r',-1)):
            H=X[hk[0]][side[hk[0]]*s_>0]; d=dist(H,c,cn,T); w=g.S['H'][q][0]; r=[f'{n} {q}: jacket {d.min():+.3f} (inside {int((d<-.006).sum())})','eye %.3f'%np.linalg.norm(H-e,axis=1).min()]
            for h in ('D_hand1','D_hand-1'):
                v,nn=W(h); d2=dist(H,v,nn,KD(v)); r.append(f'{h} {d2.min():+.3f}')
            o.append(' '.join(r))
        cv,cN=W(g.c.name); k=KD(cv)
        for h in ('D_hand1','D_hand-1'): v,nn=W(h); d2,_=k.query(v); o.append(f'{n} coat to {h} {d2.min():.3f}')
    print('F',F,*o,sep='\n   ',flush=True)
