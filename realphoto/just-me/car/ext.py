import bpy,numpy as np,sys
def grab(p,out):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'../obj/glb/{p}.glb'); d={}
    for o in bpy.context.scene.objects:
        if o.type!='MESH': continue
        m=o.data; n=len(m.vertices); v=np.zeros(n*3); m.vertices.foreach_get('co',v); M=np.array(o.matrix_world); v=v.reshape(-1,3)@M[:3,:3].T+M[:3,3]; m.calc_loop_triangles(); f=np.zeros(len(m.loop_triangles)*3,'i4'); m.loop_triangles.foreach_get('vertices',f); d[o.name+'.v']=v; d[o.name+'.f']=f.reshape(-1,3); print(p,o.name,n,len(f)//3,v.min(0).round(3),v.max(0).round(3),[x.name for x in m.materials])
    np.savez(out,**d)
grab('97611a53','hood.npz'); grab('15a42200','body.npz'); grab('81706ab4','hands.npz'); grab('8d333a52','truck0.npz')
