import sys; DZ=[tuple(map(float,a.split(','))) for a in sys.argv[1:]] or [(0,0)]; sys.argv=['x']
from rend9 import *
import one9 as N
J=Job9(108,192,2,2); BO_=bpy.data.objects
def W(n): o=BO_[n].evaluated_get(bpy.context.evaluated_depsgraph_get()); m=o.to_mesh(); X=np.empty(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',X); M=np.array(o.matrix_world); o.to_mesh_clear(); return X.reshape(-1,3)@M[:3,:3].T+M[:3,3]
old=N._nk; n_=np.array([-(N.glassz(1.)-N.glassz(0.))*-1,1.]); 
for dy,dz in DZ:
    print('shift',dy,dz)
    for F in (128.3,128.6,129.2,130.0,131.5,133.0,134.5,136.0,137.0,137.9):
        J.P.set(F-A.X0); bpy.context.view_layer.update(); c=W('A_coat'); s=(c-np.array([0,1.165,1.010]))@N.NG; k=np.abs(s)<.012; i=s<-.012; e=A.eye(F-A.X0); print('F %.1f'%F,'crosses the pane at y %.3f..%.3f'%(c[k][:,1].min(),c[k][:,1].max()),'| inside: highest z %.3f, nearest to eye %.3f'%(c[i][:,2].max() if i.any() else 0,np.linalg.norm(c[i]-e,axis=1).min() if i.any() else 9))
