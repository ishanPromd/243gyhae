"""the whole car, inside and outside, for the part where he gets out: the finished inside (car6.blend) + the outside of the same model; the driver's door is its own part and can open.
python car7.py build -> car7.blend"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(HERE,'../car')]; from car6 import *; import bmesh
OUT=('Rim','Tire','Wheelhub','Caliper','Brake Disc','aillight','eadlight','Grille','Foglight','Exhaust','Diffuser','Bumper','Underbody','Trunk','unninglight','urnsignal','WindsheildWiper')
NO=('Emblem','Logo','Lettering','Null_null','FrontCamera','License')
DOOR=('Door Front','FrontDoorGlass','Plane.057_DoorPanelFront','MIrror','MirrorTurnsignal','SIDEMIRROR')
HINGE=V((-.80,.80,0.))
def build():
    os.chdir(os.path.join(HERE,'../car')); bpy.ops.wm.open_mainfile(filepath='car6.blend'); have={o.name for o in bpy.data.objects}; have|={h.replace('GLASS ','') for h in have}
    with bpy.data.libraries.load(os.path.abspath('../../n5/obj/s90/raw.blend')) as (a,b): b.objects=[n for n in a.objects]
    R=M4.Rotation(pi,4,'Z'); new=[]; bpy.context.view_layer.update()
    for o in b.objects:                                                              # places first, while the parents are still there
        if o is None: continue
        bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update(); mw={o.name:o.matrix_world.copy() for o in b.objects if o}
    for o in list(b.objects):
        if o is None: continue
        n=o.name; base=n[:-4] if n[-4:-3]=='.' and n[-3:].isdigit() and n[:-4] in have else n
        if o.type!='MESH' or base in have or not any(k in n for k in OUT) or any(k in n for k in NO): continue
        o.parent=None; o.data=o.data.copy(); o.data.transform(R@mw[n]); o.matrix_world=M4.Identity(4); new.append(o)
    ok=set(id(o) for o in new); [bpy.data.objects.remove(o) for o in list(b.objects) if o is not None and id(o) not in ok]
    for m in list(bpy.data.materials):                                               # one set of materials: the ones already re-coloured for the night
        if m.name[-4:-3]=='.' and m.name[:-4] in bpy.data.materials and m.name[:-4] in ('Car_Paint','Black_Glossy','Chrome','Plastic','rubber'): m.user_remap(bpy.data.materials[m.name[:-4]])
    for o in list(bpy.data.objects):
        if o.type!='MESH': bpy.data.objects.remove(o)
    # the driver's door: everything left of the middle that belongs to a front door
    for o in list(bpy.data.objects):
        if not any(k in o.name for k in DOOR) or 'Rearview' in o.name: continue
        L=o.copy(); L.data=o.data.copy(); L.name='DL_'+o.name; bpy.context.scene.collection.objects.link(L)
        for q,s in ((L,1),(o,-1)):
            bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.calc_center_median().x*s>0],context='FACES'); bm.to_mesh(q.data); bm.free()
        for q in (L,o):
            if not len(q.data.polygons): bpy.data.objects.remove(q)
    bpy.ops.outliner.orphans_purge(do_recursive=True); [i.pack() for i in bpy.data.images if not i.packed_file and i.size[0]]
    for m in bpy.data.materials: print('MAT',m.name,m.users)
    for o in sorted(bpy.data.objects,key=lambda o:o.name):
        if o.name not in have: print('NEW',o.name,len(o.data.polygons),[m.name for m in o.data.materials])
    print('faces',sum(len(o.data.polygons) for o in bpy.data.objects)); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'car7.blend'),compress=True)
if __name__=='__main__': build()
