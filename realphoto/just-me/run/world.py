"""the road outside, really there: wet asphalt, verge, the wood on both sides, the car, the truck far ahead. Same axes as the car: x right, y ahead, z up, metres."""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[os.path.join(HERE,'../car')]
import bpy,math,numpy as np,mathutils; from car6 import V,M4,rad,pi,link,nodes,simple,lamp
from fig import sm
RC=-2.35; HW=3.45; GRP=('amb','haz','head','dome','torch','trk','scr')                        # middle of the road, half its width
def img(p,data=False): i=bpy.data.images.load(os.path.join(HERE,p),check_existing=True); i.colorspace_settings.name='Non-Color' if data else 'sRGB'; return i
def gz(x,y=0.):
    """height of the ground"""
    d=np.abs(np.asarray(x,float)-RC)-HW; return np.where(d<0,-.018*(d+HW)**2/HW**2*1.6+.028,.0-.03*sm(d,0,.5)-.22*sm(d,1.0,2.6)+.20*sm(d,3.0,4.6))
def ground():
    ys=np.r_[np.arange(-70,-12,2.),np.arange(-12,40,.5),np.arange(40,141,2.)]; xs=np.r_[np.arange(-40,-12,2.),np.arange(-12,9,.25),np.arange(9,41,2.)]; rn=np.random.default_rng(5); X,Y=np.meshgrid(xs,ys); d=np.abs(X-RC)-HW; Z=gz(X)+np.where(d>.15,(rn.random(X.shape)-.5)*.05*np.clip(d,0,1),0); n=len(xs); f=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(ys)-1) for i in range(n-1)]
    me=bpy.data.meshes.new('ground'); me.from_pydata(np.stack([X,Y,Z],-1).reshape(-1,3).tolist(),[],f); me.shade_smooth(); o=link(bpy.data.objects.new('ground',me),'world')
    m=bpy.data.materials.new('ground'); m.use_nodes=True; t,b=nodes(m); N=t.nodes.new; L=t.links.new; ge=N('ShaderNodeNewGeometry'); P=ge.outputs['Position']; sx=N('ShaderNodeSeparateXYZ'); L(P,sx.inputs[0])
    def mth(op,a,b_=None,c=None,cl=False):
        q=N('ShaderNodeMath'); q.operation=op; q.use_clamp=cl
        for i,v in enumerate((a,b_,c)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L(v,q.inputs[i])
        return q.outputs[0]
    def tex(p,sc,data=False,rotz=0.):
        mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1/sc,)*3; mp.inputs['Rotation'].default_value=(0,0,rotz); L(P,mp.inputs[0]); i=N('ShaderNodeTexImage'); i.image=img(p,data); L(mp.outputs[0],i.inputs[0]); return i.outputs[0]
    def noise(sc,det=3.,off=0.,w=None):
        n_=N('ShaderNodeTexNoise'); n_.inputs['Scale'].default_value=sc; n_.inputs['Detail'].default_value=det
        if w is not None: n_.noise_dimensions='4D'; n_.inputs['W'].default_value=w
        if off: mp=N('ShaderNodeMapping'); mp.inputs['Location'].default_value=(off,off*1.7,0); L(P,mp.inputs[0]); L(mp.outputs[0],n_.inputs['Vector'])
        else: L(P,n_.inputs['Vector'])
        return n_
    def mix(f_,a,b_,kind='RGBA'):
        q=N('ShaderNodeMix'); q.data_type=kind; k={'RGBA':(6,7,2),'FLOAT':(2,3,0),'VECTOR':(4,5,1)}[kind]
        for i,v in ((0,f_),(k[0],a),(k[1],b_)):
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            elif isinstance(v,tuple): q.inputs[i].default_value=v
            else: L(v,q.inputs[i])
        return q.outputs[k[2]]
    def rng(v,a,b_,c=0.,d_=1.): q=N('ShaderNodeMapRange'); q.interpolation_type='SMOOTHSTEP'; L(v,q.inputs[0]); [q.inputs[i+1].__setattr__('default_value',x) for i,x in enumerate((a,b_,c,d_))]; return q.outputs[0]
    e1=noise(2.2,4.).outputs[0]; dist=mth('SUBTRACT',mth('ABSOLUTE',mth('SUBTRACT',sx.outputs[0],RC)),HW); de=mth('ADD',dist,mth('MULTIPLY',mth('SUBTRACT',e1,.5),.55)); onroad=rng(de,.04,-.04); grassy=rng(de,.95,1.5)
    big=noise(.16,2.,7.).outputs[0]; mid=noise(.55,3.,3.).outputs[0]; rut=mth('MULTIPLY',rng(mth('ABSOLUTE',mth('SUBTRACT',mth('ABSOLUTE',mth('SUBTRACT',mth('ABSOLUTE',mth('SUBTRACT',sx.outputs[0],RC)),1.72)),.75)),.42,.0),.09); w=mth('ADD',mth('ADD',mth('MULTIPLY',big,.45),mth('MULTIPLY',mid,.55)),rut); pud=mth('MULTIPLY',rng(w,.50,.66),rng(de,.45,.1))
    # colour: old grey asphalt with a worn line in the middle
    ac=tex('tex/asphalt_02_diff.jpg',2.3); gc=tex('tex/gravel_road_diff.jpg',2.0,rotz=.4); fc=tex('tex/leaves_forest_ground_diff.jpg',2.2,rotz=.9); ln=mth('MULTIPLY',mth('MULTIPLY',rng(mth('ABSOLUTE',mth('SUBTRACT',sx.outputs[0],RC)),.075,.055),mth('LESS_THAN',mth('MODULO',mth('ADD',sx.outputs[1],800.),9.),3.2)),rng(noise(9.,5.).outputs[0],.44,.56)); ln=mth('MULTIPLY',ln,.7)
    c=mix(onroad,mix(grassy,gc,fc),mix(ln,ac,(.55,.55,.52,1))); dk=N('ShaderNodeMix'); dk.data_type='RGBA'; dk.blend_type='MULTIPLY'; dk.inputs[0].default_value=1.; L(c,dk.inputs[6]); v=mix(pud,mix(rng(big,.35,.65),.36,.60,'FLOAT'),.20,'FLOAT'); cb=N('ShaderNodeCombineColor'); [L(v,cb.inputs[i]) for i in range(3)]; L(cb.outputs[0],dk.inputs[7]); L(dk.outputs[2],b.inputs['Base Color'])
    rg=mth('ADD',mth('MULTIPLY',tex('tex/asphalt_02_rough.jpg',2.3,True),.42),mix(rng(mid,.35,.65),.16,-.02,'FLOAT')); L(mix(onroad,.62,mix(pud,rg,.035,'FLOAT'),'FLOAT'),b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value=.55
    nr=N('ShaderNodeNormalMap'); nr.inputs[0].default_value=1.; L(mix(onroad,mix(grassy,tex('tex/gravel_road_nor_gl.jpg',2.0,True,.4),tex('tex/leaves_forest_ground_nor_gl.jpg',2.2,True,.9)),tex('tex/asphalt_02_nor_gl.jpg',2.3,True)),nr.inputs[1]); L(mix(onroad,1.2,mix(pud,.75,.03,'FLOAT'),'FLOAT'),nr.inputs[0])
    rp=noise(26.,1.,0.,0.); rp.name='RIPPLE'; bu=N('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0016; L(rp.outputs[0],bu.inputs['Height']); L(mix(pud,.0,.55,'FLOAT'),bu.inputs['Strength']); L(nr.outputs[0],bu.inputs['Normal']); L(bu.outputs[0],b.inputs['Normal']); me.materials.append(m); return o
def leafmat(n,tex,sheen=0.,gain=1.,trans=.45,hsv=None,alpha=True,src=None):
    """thin leaves: light from behind shines through"""
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L=t.links.new; i=N('ShaderNodeTexImage'); i.image=src or img(tex); c=i.outputs[0]
    if hsv: h=N('ShaderNodeHueSaturation'); h.inputs[0].default_value,h.inputs[1].default_value,h.inputs[2].default_value=hsv; L(c,h.inputs['Color']); c=h.outputs[0]
    d=N('ShaderNodeBsdfDiffuse'); tr=N('ShaderNodeBsdfTranslucent'); g=N('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.38; [L(c,x.inputs[0]) for x in (d,tr)]; m1=N('ShaderNodeMixShader'); m1.inputs[0].default_value=trans; L(d.outputs[0],m1.inputs[1]); L(tr.outputs[0],m1.inputs[2]); m2=N('ShaderNodeMixShader'); m2.inputs[0].default_value=sheen; L(m1.outputs[0],m2.inputs[1]); L(g.outputs[0],m2.inputs[2]); o=N('ShaderNodeOutputMaterial'); out=m2.outputs[0]
    if alpha: tp=N('ShaderNodeBsdfTransparent'); m3=N('ShaderNodeMixShader'); gt=N('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=.45; L(i.outputs[1],gt.inputs[0]); L(gt.outputs[0],m3.inputs[0]); L(tp.outputs[0],m3.inputs[1]); L(out,m3.inputs[2]); out=m3.outputs[0]
    L(out,o.inputs[0]); return m
def wood():
    """three rows of the photographed wood on each side; every row bends in and out a little, so lamps draw it as a body and not as a wall"""
    m=leafmat('wood','tex/wood.png',.03); UL=18.; HT=15.5; rn=np.random.default_rng(11)
    for sd in (-1,1):
        for k,(dx,of,sc) in enumerate(((8.3,3.,.92),(11.3,14.,1.0),(15.5,27.,1.12))):
            x0=RC+sd*dx; ys=np.arange(-66,132,.75); zs=np.array([-.45,.6,1.8,3.5,6.,9.,12.,15.2])*sc; ph=rn.random(6)*6; bd=lambda y,z:.55*np.sin(y*.55+ph[0])+.35*np.sin(y*1.31+ph[1]+z*.35)+.28*np.sin(z*.9+y*.3+ph[2]); vs=[(x0+sd*(bd(y,z)-.10*max(0,4-z)*0),y,z+float(gz(x0))) for z in zs for y in ys]; n=len(ys); f=[(j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i) for j in range(len(zs)-1) for i in range(n-1)]; me=bpy.data.meshes.new('wood%d%d'%(sd,k)); me.from_pydata(vs,[],f); me.shade_smooth(); u=me.uv_layers.new(name='uv'); uv=[]
            for p in me.polygons:
                for v in p.vertices: _,y,_z=vs[v]; z=zs[v//n]/sc; q=((y+of)/(UL*sc)); uv.append((q,(z+.3)/HT))
            u.data.foreach_set('uv',np.array(uv,'f4').ravel()); me.materials.append(m); link(bpy.data.objects.new(me.name,me),'world')
    m.node_tree.nodes['Image Texture'].extension='MIRROR'
def load_glb(p):
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE,'glb',p+'.glb')); new=[o for o in bpy.data.objects if o not in a]; return new
def grass():
    """real tufts and low bushes along the verge, many copies of a few"""
    rn=np.random.default_rng(21); src=[]
    for p,hsv,size,tr in (('6952780b',(.535,.75,.55),None,.4),('8db54bf2',(.5,.55,.55),None,.35)):
        new=load_glb(p); M=[o for o in new if o.type=='MESH']; bpy.context.view_layer.update()
        for o in M:
            im=next((n.image for mt in o.data.materials if mt and mt.use_nodes for n in mt.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and n.image.colorspace_settings.name=='sRGB'),None); T=o.matrix_world.copy(); o.parent=None; o.data.transform(T); o.matrix_world=M4.Identity(4)
            if p=='8db54bf2': continue
            o.data.materials.clear(); o.data.materials.append(leafmat('gr_'+o.name,None,.04,trans=tr,hsv=hsv,src=im))
        if p=='6952780b':
            for o in M: P=np.array([v.co[:] for v in o.data.vertices]); c=(P.min(0)+P.max(0))/2; c[2]=P[:,2].min(); o.data.transform(M4.Translation(-V(c))); d=P.max(0)-P.min(0); src.append((o.data,.55/d[2],d*.55/d[2])); print('grass',o.name,d,len(o.data.polygons))
        [bpy.data.objects.remove(o) for o in new if o.type!='MESH' or p=='6952780b' or p=='8db54bf2']
    n=0
    for sd in (-1,1):
        for y in np.arange(-45,95,.9):
            for r in range(5):
                d_=HW+.75+abs(rn.normal(0,.35))+r*.62+rn.random()*.5; x=RC+sd*d_; me,s,_=src[rn.integers(len(src))]; o=bpy.data.objects.new('g',me); k=s*rn.uniform(.55,1.25)*(.75+.13*r); link(o,'grass'); yy=y+rn.random()*.9; o.matrix_world=M4.Translation((x,yy,float(gz(x))-.03))@M4.Rotation(rn.random()*6.3,4,'Z')@M4.Diagonal((k,k,k*rn.uniform(.8,1.3),1)); n+=1
    print('tufts',n)
def setup(spp=16,threads=4,w=540,h=960):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.03; c.adaptive_min_samples=6; c.use_denoising=False; c.max_bounces=4; c.diffuse_bounces=1; c.glossy_bounces=3; c.transmission_bounces=2; c.transparent_max_bounces=14; c.caustics_reflective=False; c.caustics_refractive=False; c.sample_clamp_indirect=2.; c.sample_clamp_direct=0.; c.blur_glossy=.6; c.use_light_tree=True; s.render.threads_mode='FIXED'; s.render.threads=threads; s.render.use_persistent_data=True; s.view_settings.view_transform='Standard'; s.render.film_transparent=True; s.render.resolution_x,s.render.resolution_y=w,h
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; b=W.node_tree.nodes['Background']; b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=1.; W.lightgroup='amb'; vl=s.view_layers[0]; [vl.lightgroups.add(name=g) for g in GRP]; return s
