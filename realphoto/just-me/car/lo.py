import bpy; bpy.ops.wm.open_mainfile(filepath='car6.blend'); n=0
for o in bpy.data.objects:
    if o.type!='MESH': continue
    k=len(o.data.polygons)
    if k>6000 and not o.name.startswith(('SteeringWheel_','BADGE','Stalks','SteeringColumn')):
        m=o.modifiers.new('d','DECIMATE'); m.ratio=max(.10,5000/k); dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    n+=len(o.data.polygons)
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath='car6lo.blend'); print('polys',n)
