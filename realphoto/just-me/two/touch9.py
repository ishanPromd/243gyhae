import sys; sys.argv=['x']
from rend9 import *
import one9 as N
from scipy.spatial import cKDTree as KD
J=Job9(108,192,2,2); BO_=bpy.data.objects; dg=None
def W(n): o=BO_[n].evaluated_get(bpy.context.evaluated_depsgraph_get()); m=o.to_mesh(); X=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',X); M=np.array(o.matrix_world); o.to_mesh_clear(); return X.reshape(-1,3)@M[:3,:3].T+M[:3,3]
for F in (128.27,128.45,128.8,129.6,131.0,132.1,134.0,136.0,136.5,137.4):
    J.P.set(F-A.X0); bpy.context.view_layer.update(); c=W('D_coat'); T=KD(c); o=[]
    for n in ('A_hand_l','A_hand_r')+(('B_hand_l','B_hand_r') if F>136.4 else ()):
        g=W(n); d,i=T.query(g); j=d.argsort()[:60]; o.append((n,'nearest',round(float(d.min()),3),'tips to cloth',(c[i[j]]-g[j]).mean(0).round(3).tolist(),'glove y',g[:,1].min().round(3),'inside',int((g[:,1]<c[i][:,1]-.004)[d<.05].sum())))
    e=A.eye(F-A.X0); 
    if F>136.4: g=W('B_hand_r'); o.append(('mouth: nearest to eye',round(float(np.linalg.norm(g-e,axis=1).min()),3)))
    for n,q in (('D_hand1','A_hand_l'),('D_hand-1','A_hand_r')): d,_=KD(W('A_coat')).query(W(n)); d2,_=KD(W(q)).query(W(n)); o.append((n,'to his arm',round(float(min(d.min(),d2.min())),3)))
    print('F',F,*o,sep='\n   ')
