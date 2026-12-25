"""the car: a complete modern sedan interior ("S90 Recharge (Free)" by lazercar, CC BY 4.0), made anonymous, re-coloured and lit for the night.
x right, y ahead, z up, metres above the road. python car6.py build -> car6.blend"""
import bpy,math,mathutils,numpy as np,sys,os
V=mathutils.Vector; M4=mathutils.Matrix; pi=math.pi; rad=math.radians
EYE=V((-.37,.0,1.165)); EYE1=V((-.20,.05,1.185))                                         # where you look from; and where your head is when you have turned around
PPD=16.; LON=(-112.,112.); LAT=(-84.,48.); LON1=(58.,206.); LAT1=(-66.,34.)              # the wide pictures: pixels per degree, how far left/right and down/up
WC=V((-.385,.590,.852))                                                                  # middle of the steering wheel
DROP=('Rim','Tire','Wheelhub','Caliper','Brake Disc','Taillight','taillight','Headlight','headlight','Emblem','Grille','Logo','Lettering','Foglight','Exhaust','Diffuser','Bumper','Underbody','Trunk','FrontCamera','Runninglight','Turnsignal','Null_null','LowerGrille','WindsheildWiper','Reflector')
GR='amb disp clu line btn haz head dome torch torch2 rear'.split()
def link(o,col='car'):
    c=bpy.data.collections.get(col)
    if not c: c=bpy.data.collections.new(col); bpy.context.scene.collection.children.link(c)
    c.objects.link(o); return o
def nodes(m): t=m.node_tree; return t,next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
def simple(n,base,rough=.5,metal=0.,coat=0.,em=0.):
    m=bpy.data.materials.new(n); m.use_nodes=True; t,b=nodes(m); b.inputs['Base Color'].default_value=(*base,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08
    if em: b.inputs['Emission Color'].default_value=(1,1,1,1); b.inputs['Emission Strength'].default_value=em
    return m
def glassy(n,ior=1.5):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; out=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); fr=N('ShaderNodeFresnel'); fr.inputs['IOR'].default_value=ior; tr=N('ShaderNodeBsdfTransparent'); gl=N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.0; t.links.new(fr.outputs[0],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(gl.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],out.inputs[0]); return m
def tone(m,sat,val,gam=1.):
    """re-colour a photographed surface without losing its texture"""
    t,b=nodes(m); L=[l for l in b.inputs['Base Color'].links]
    if not L: return
    src=L[0].from_socket; g=t.nodes.new('ShaderNodeGamma'); g.inputs['Gamma'].default_value=gam; h=t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; t.links.new(src,g.inputs['Color']); t.links.new(g.outputs[0],h.inputs['Color']); t.links.new(h.outputs[0],b.inputs['Base Color'])
def bb(o): P=[o.matrix_world@V(c) for c in o.bound_box]; return np.array([[f(p[i] for p in P) for i in range(3)] for f in (min,max)])
def build():
    bpy.ops.wm.open_mainfile(filepath='obj/s90/raw.blend'); s=bpy.context.scene; R=M4.Rotation(pi,4,'Z')
    for o in list(bpy.data.objects):
        if o.type!='MESH' or 'Windsheild' not in o.name and any(k in o.name for k in DROP) and 'Glass_0' not in o.name.replace('Taillight','').replace('Headlight',''): 
            if o.type=='MESH': bpy.data.objects.remove(o)
    for o in list(bpy.data.objects):
        if o.type=='MESH': mw=R@o.matrix_world; o.parent=None; o.data.transform(mw); o.matrix_world=M4.Identity(4)
    for o in list(bpy.data.objects):
        if o.type!='MESH': bpy.data.objects.remove(o)
        elif any(k in o.name for k in ('Taillight','taillight','Headlight','Runninglight','Foglight','Turnsignal glass','Glass Turnsignal')): bpy.data.objects.remove(o)
    D=bpy.data.materials
    for n in ('Shell','Front_Seat','Rear_Seats','DoorPanelFront','DoorPanelRear','CenterConsole','Dashboard','Steeringwheel'): tone(D[n],.28 if n!='Dashboard' else .55,.50,1.15)
    g=glassy('ws')
    for o in bpy.data.objects:
        if 'Glass' in o.name and o.data.materials[0].name.startswith('Glass') : o.data.materials[0]=g; o.visible_shadow=False; o.visible_diffuse=False; o.name='GLASS '+o.name
    for n,k in (('InfoTainment Screen','SCREEN_disp'),('SpeedoScreen','SCREEN_clu')): o=next(o for o in bpy.data.objects if o.name.startswith(n)); o.name=k; m=simple(k,(.004,.004,.005),.10,em=1.); o.data.materials[0]=m
    paint=D['Car_Paint']; t,b=nodes(paint); b.inputs['Base Color'].default_value=(.02,.024,.03,1); b.inputs['Metallic'].default_value=.3; b.inputs['Roughness'].default_value=.3; b.inputs['Coat Weight'].default_value=.8
    mg=simple('sidemirror',(.75,.8,.85),.01,1.)
    o=bpy.data.objects['GLASS MIrror_Glass_0']; o.data.materials[0]=mg; o.name='SIDEMIRROR'; o.visible_shadow=True; o.visible_diffuse=True
    # the little lit symbols: whatever is light on the dark buttons shines by itself
    import cv2
    def icons(mat,k=13,lo=.10,hi=.30):
        t,b=nodes(D[mat]); N=t.nodes.new; L=t.links.new; img=next(n for n in t.nodes if n.type=='TEX_IMAGE' and n.image.colorspace_settings.name=='sRGB'); w,h=img.image.size; a=np.empty(w*h*4,'f4'); img.image.pixels.foreach_get(a); a=a.reshape(h,w,4)[...,:3]; g=a.max(-1); q=np.ones((k,k),np.uint8); op=cv2.morphologyEx(g,cv2.MORPH_OPEN,q); th=np.clip((g-op-lo)/(hi-lo),0,1)*(cv2.blur(op,(31,31))<.22); nc,lb,sts,_=cv2.connectedComponentsWithStats((th>.3).astype('u1'),connectivity=8); th=th*(sts[lb,4]>=14)*(lb>0); th=cv2.GaussianBlur(th.astype('f4'),(0,0),.5); e=np.dstack([a*th[...,None],np.ones((h,w),'f4')]).astype('f4'); im=bpy.data.images.new('icon_'+mat,w,h,float_buffer=False); im.pixels.foreach_set(e.ravel()); im.pack(); n=N('ShaderNodeTexImage'); n.image=im; [L(l.from_socket,n.inputs[0]) for l in img.inputs[0].links]; L(n.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.; D[mat].cycles.emission_sampling='NONE'; cv2.imwrite('icon_%s.png'%mat,(np.flipud(th)*255).astype('u1'))
    for m in ('Steeringwheel','CenterConsole','Dashboard','DoorPanelFront','Shell'): icons(m)
    # a plain badge over the maker's sign
    from mathutils.bvhtree import BVHTree
    w=bpy.data.objects['SteeringWheel_Steeringwheel_0']; tr=BVHTree.FromObject(w,bpy.context.evaluated_depsgraph_get()); y,p=rad(-1.73),rad(-30.3); d=V((math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p))); ring=np.array([tr.ray_cast(EYE,(V((math.sin(y+rad(4.6*math.cos(a)))*math.cos(p+rad(4.*math.sin(a))),math.cos(y+rad(4.6*math.cos(a)))*math.cos(p+rad(4.*math.sin(a))),math.sin(p+rad(4.*math.sin(a)))))))[0] for a in np.linspace(0,2*pi,24)]); n=V(np.linalg.svd(ring-ring.mean(0))[2][2]); n=n if n.y<0 else -n; h=(V(ring.mean(0)),n); k=n.dot(V(ring.mean(0))-EYE)/n.dot(d); c=EYE+d*k+n*.0012; print('HUB',h[0],h[1])
    pr=[(0,.0046),(.012,.0045),(.024,.0040),(.0300,.0030),(.0326,.0014),(.0336,-.0030)]; rn=[(.0300,.0030),(.0312,.0040),(.0328,.0040),(.0342,.0026),(.0346,-.0030)]
    for nm,pf,mt in (('BADGE',pr,simple('badge',(.030,.031,.034),.32,.0,.5)),('BADGERING',rn,simple('badgering',(.55,.56,.58),.22,1.))):
        vs=[(r*math.cos(a),r*math.sin(a),z) for r,z in pf for a in np.linspace(0,2*pi,96,endpoint=False)]; fs=[(i*96+k,i*96+(k+1)%96,(i+1)*96+(k+1)%96,(i+1)*96+k) for i in range(len(pf)-1) for k in range(96)]; me=bpy.data.meshes.new(nm); me.from_pydata(vs,[],fs); me.shade_smooth(); me.materials.append(mt); o=link(bpy.data.objects.new(nm,me)); o.matrix_world=M4.Translation(c)@n.to_track_quat('Z','Y').to_matrix().to_4x4()
    for o in bpy.data.objects: o.data.name=o.name
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    for i in bpy.data.images: 
        if not i.packed_file: i.pack()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('car6.blend'))
    for o in sorted(bpy.data.objects,key=lambda o:o.name): q=bb(o); print('OBJ',o.name,q.round(2).tolist(),len(o.data.polygons))
def mirror_frame():
    """the rear-view mirror, turned so that the driver sees the middle of the back window"""
    c=V((.0,.455,1.283)); tg=V((-.03,-1.45,1.222)); n=((EYE-c).normalized()+(tg-c).normalized()).normalized(); return c,n
def lamp(kind,n,pos,to,e,size=1.,sy=None,g=None,col=(1,1,1),cone=None,blend=.3):
    l=bpy.data.lights.new(n,kind); l.energy=e; l.color=col; o=link(bpy.data.objects.new(n,l),'lights'); d=V(to)-V(pos); o.matrix_world=M4.Translation(V(pos))@d.to_track_quat('-Z','Y').to_matrix().to_4x4(); o.lightgroup=g or ''; o.visible_camera=False
    if kind=='AREA': l.shape='RECTANGLE'; l.size=size; l.size_y=sy or size
    else: l.shadow_soft_size=size
    if kind=='SPOT': l.spot_size=cone; l.spot_blend=blend
    return o
def cycles(spp,threads=4):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.015; c.use_denoising=False; c.max_bounces=6; c.diffuse_bounces=3; c.glossy_bounces=3; c.transparent_max_bounces=10; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=4; s.render.threads_mode='FIXED'; s.render.threads=threads; s.render.use_persistent_data=True; s.view_settings.view_transform='Standard'; s.render.film_transparent=True; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=1.; w.lightgroup='amb'; return s
def lights(groups=GR):
    for n in ('SteeringWheel_Steeringwheel_0','CenterConsole_CenterConsole_0','Dashboard_Dashboard_0','Dashboard_Dashboard_0.001','Plane.057_DoorPanelFront_0','CeilingConsole _Shell_0','Knobs_Dashboard_0','Plane.049_CenterConsole_0','Shifterknob_CenterConsole_0'): bpy.data.objects[n].lightgroup='btn'
    s=bpy.context.scene; vl=s.view_layers[0]; [vl.lightgroups.add(name=g) for g in groups]
    bpy.data.objects['SCREEN_disp'].lightgroup='disp'; bpy.data.objects['SCREEN_clu'].lightgroup='clu'
    for q in (-1,1): lamp('AREA','haz%d'%q,(q*1.15,3.0,.75),(q*.1,.4,1.2),60,1.1,.8,'haz'); lamp('AREA','hazr%d'%q,(q*1.0,-3.4,.85),(q*.1,-.9,1.15),16,1.2,.8,'haz'); lamp('AREA','hazs%d'%q,(q*2.3,.2,.6),(0,.1,1.1),9,1.6,.9,'haz')
    for x in (-.035,.035): lamp('SPOT','line%d'%(x>0),(x,.30,1.325),(x*1.5-.02,.50,.62),.9,.006,None,'line',cone=2.2,blend=.9)          # the small night light in the roof console
    for x in (-.40,.40): lamp('AREA','foot%d'%(x>0),(x,.80,.60),(x,.55,.25),.10,.10,.03,'line')
    for sg in (-1,1): lamp('AREA','dpk%d'%sg,(sg*.70,.25,.80),(sg*.82,.25,.62),.05,.50,.012,'line')
    lamp('AREA','head',(0,7.,.6),(0,.4,1.3),260,5.,1.6,'head'); lamp('SPOT','torch',(.14,1.95,1.45),(-.25,0,1.10),60,.02,None,'torch',cone=.75,blend=.6); lamp('SPOT','torch2',(-1.45,.16,1.32),(-.25,.15,1.0),40,.02,None,'torch2',cone=.9,blend=.6)
    lamp('AREA','domel',(0,.33,1.318),(0,.33,0),3.,.12,.05,'dome')
    for k in groups:
        if k not in GR: continue
    for l in bpy.data.collections['lights'].objects: l.hide_render=l.lightgroup not in groups
    if 'amb' not in groups: s.world.node_tree.nodes['Background'].inputs[1].default_value=0.
def pano(eye,lon,lat,ppd):
    s=bpy.context.scene; c=bpy.data.cameras.new('pano'); o=bpy.data.objects.new('pano',c); s.collection.objects.link(o); s.camera=o; c.type='PANO'; q=c if hasattr(c,'panorama_type') else c.cycles; q.panorama_type='EQUIRECTANGULAR'; q.longitude_min,q.longitude_max=[rad(x) for x in lon]; q.latitude_min,q.latitude_max=[rad(x) for x in lat]; c.clip_start=.01; o.matrix_world=M4.Translation(eye)@M4.Rotation(pi/2,4,'X'); s.render.resolution_x=round((lon[1]-lon[0])*ppd); s.render.resolution_y=round((lat[1]-lat[0])*ppd); return o
def planar(eye,yaw,pitch,f,w,h):
    s=bpy.context.scene; c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); s.collection.objects.link(o); s.camera=o; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=36*f/h; c.clip_start=.01; o.matrix_world=M4.Translation(eye)@M4.Rotation(-rad(yaw),4,'Z')@M4.Rotation(pi/2+rad(pitch),4,'X'); s.render.resolution_x,s.render.resolution_y=w,h; return o
def exr(path,extra=()):
    s=bpy.context.scene; i=s.render.image_settings; i.media_type='MULTI_LAYER_IMAGE'; i.file_format='OPEN_EXR_MULTILAYER'; i.color_depth='32' if extra else '16'; i.exr_codec='ZIP'; s.render.filepath=os.path.abspath(path); vl=s.view_layers[0]; vl.use_pass_normal=True; vl.cycles.denoising_store_passes=True
    for e in extra: setattr(vl,'use_pass_'+e,True)
WHEEL=('SteeringWheel_','BADGE','Stalks','SteeringColumn')
def load(file='car6.blend'):
    bpy.ops.wm.open_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)),file)); c,n=mirror_frame()
    old=bpy.data.objects['RearviewMirror_Shell_0']; bpy.data.objects.remove(old)
    q=M4.Translation(c+n*.012)@n.to_track_quat('Z','Y').to_matrix().to_4x4()@M4.Rotation(rad(1.5),4,'Z'); out=[(.112*math.copysign(abs(math.cos(a))**.42,math.cos(a)),.0285*math.copysign(abs(math.sin(a))**.55,math.sin(a))) for a in np.linspace(0,2*pi,72,endpoint=False)]; me=bpy.data.meshes.new('MIRROR'); me.from_pydata([(x,y,0) for x,y in out],[],[tuple(range(72))]); o=link(bpy.data.objects.new('MIRROR',me)); me.materials.append(simple('mirror',(.80,.82,.84),.004,1.)); o.matrix_world=q
    rings=[(1.0,1.0,.0004),(1.005,1.018,.0012),(1.013,1.050,.0008),(1.018,1.068,-.003),(1.012,1.05,-.014),(.93,.98,-.026),(.70,.66,-.036),(.2,.2,-.040)]; n_=len(out); vs=[(x*a,y*b,z) for a,b,z in rings for x,y in out]+[(0,0,-.040)]; fs=[(i*n_+k,i*n_+(k+1)%n_,(i+1)*n_+(k+1)%n_,(i+1)*n_+k) for i in range(len(rings)-1) for k in range(n_)]+[((len(rings)-1)*n_+k,(len(rings)-1)*n_+(k+1)%n_,len(rings)*n_) for k in range(n_)]; me=bpy.data.meshes.new('MIRRORCASE'); me.from_pydata(vs,[],fs); me.shade_smooth(); me.materials.append(simple('mirrorcase',(.018,.018,.020),.42,0.,.3)); h=link(bpy.data.objects.new('MIRRORCASE',me)); h.matrix_world=q
    a_=c-n*.030; b_=V((.0,.475,1.385)); d_=b_-a_; bpy.ops.mesh.primitive_cylinder_add(radius=.011,depth=d_.length,vertices=24,location=(a_+b_)/2); st=bpy.context.object; st.name='MIRRORSTEM'; st.matrix_world=M4.Translation((a_+b_)/2)@d_.to_track_quat('Z','Y').to_matrix().to_4x4(); st.data.materials.append(me.materials[0]); st.data.shade_smooth()
    g=bpy.data.materials['ws'].node_tree; f=next(n for n in g.nodes if n.type=='FRESNEL'); ge=g.nodes.new('ShaderNodeNewGeometry'); mr=g.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=1.5; mr.inputs['To Max'].default_value=1/1.5; g.links.new(ge.outputs['Backfacing'],mr.inputs['Value']); g.links.new(mr.outputs['Result'],f.inputs['IOR'])          # thin glass reflects the same from both sides
    for i,o in enumerate(sorted(bpy.data.objects,key=lambda o:o.name)): o.pass_index={'SCREEN_disp':1,'SCREEN_clu':2,'MIRROR':3}.get(o.name,5 if o.name.startswith('Hood') else 4 if o.name.startswith(WHEEL) else 0)
    return o
if __name__=='__main__' and sys.argv[1]=='build': build()
