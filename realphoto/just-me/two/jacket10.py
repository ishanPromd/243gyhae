"""his work jacket as it came to lie on the passenger seat in the first part of the film: the last picture of its cloth movement"""
import re,os,math,numpy as np,cv2,bpy
def add(nodes):
    car=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../n6/car'); s=open(os.path.join(car,'fg6.py')).read(); a=s.index('def canvas():'); src=s[a:s.index('\nclass Rig',a)]; g=dict(bpy=bpy,np=np,cv2=cv2,math=math,nodes=nodes); exec(src,g)
    z=np.load(os.path.join(car,'jacket.npz')); Q=z['Q'][-1]; F=z['F']; u=z['UV']; uv=np.stack([u[:,0]/1.4+.5,u[:,1]/.8+.5],1)[F]; me=bpy.data.meshes.new('JACKET'); me.from_pydata(Q.tolist(),[],F.tolist()); l=me.uv_layers.new(name='uv'); l.data.foreach_set('uv',uv.reshape(-1).astype('f4')); me.shade_smooth(); me.materials.append(g['canvas']())
    o=bpy.data.objects.new('JACKET',me); bpy.data.collections['car'].objects.link(o) if 'car' in bpy.data.collections else bpy.context.scene.collection.objects.link(o); m=o.modifiers.new('s','SUBSURF'); m.levels=m.render_levels=1; m=o.modifiers.new('so','SOLIDIFY'); m.thickness=.0045; m.offset=0; return o
