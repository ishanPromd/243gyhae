import bpy,numpy as np,mathutils,sys
for n in ('689c29ec','bf94969c','289a9b11'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'glb/{n}.glb'); bpy.context.view_layer.update()
    for o in bpy.data.objects:
        if o.type!='MESH': continue
        P=np.array([o.matrix_world@v.co for v in o.data.vertices]); print(n,o.name,len(P),P.min(0).round(3),P.max(0).round(3),[m.name for m in o.data.materials],[(i.name,tuple(i.size)) for i in bpy.data.images])
        if n!='289a9b11':
            import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
            q,i=np.unique(P.round(4),axis=0,return_inverse=True); i=i.reshape(-1); E=np.array([e.vertices[:] for e in o.data.edges]); A=sp.coo_matrix((np.ones(len(E)),(i[E[:,0]],i[E[:,1]])),shape=(len(q),)*2); k,l=cc(A,False); sz=np.bincount(l); print('parts',k,sorted(sz)[-6:]); 
