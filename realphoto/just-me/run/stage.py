"""the set: car + world + lamps. stage.build() once -> set.blend; stage.open_() for every render job"""
import time; from world import *; import world as Wd
from car6 import mirror_frame
DY=62.                                                                                  # the truck stands this far ahead
def emit(m,c,e,img_=None):
    m=bpy.data.materials[m] if isinstance(m,str) else m; m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); n=t.nodes.new('ShaderNodeEmission'); n.inputs[0].default_value=(*c,1); n.inputs[1].default_value=e; t.links.new(n.outputs[0],o.inputs[0]); m.cycles.emission_sampling='NONE'; return m
def clear(m,ior=1.5):
    m=bpy.data.materials[m]; m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; out=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); fr=N('ShaderNodeFresnel'); ge=N('ShaderNodeNewGeometry'); mr=N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=ior; mr.inputs['To Max'].default_value=1/ior; t.links.new(ge.outputs['Backfacing'],mr.inputs['Value']); t.links.new(mr.outputs['Result'],fr.inputs['IOR']); tr=N('ShaderNodeBsdfTransparent'); gl=N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.02; t.links.new(fr.outputs[0],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(gl.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],out.inputs[0])
def split(o,name,keep):
    """a part of a mesh becomes an object of its own"""
    import bmesh; L=o.copy(); L.data=o.data.copy(); L.name=name; bpy.context.scene.collection.objects.link(L)
    for q,s in ((L,True),(o,False)):
        bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if keep(f.calc_center_median())!=s],context='FACES'); bm.to_mesh(q.data); bm.free()
    return L
def mirrorcar():
    c,n=mirror_frame(); old=bpy.data.objects['RearviewMirror_Shell_0']; bpy.data.objects.remove(old)
    q=M4.Translation(c+n*.012)@n.to_track_quat('Z','Y').to_matrix().to_4x4()@M4.Rotation(rad(1.5),4,'Z'); out=[(.112*math.copysign(abs(math.cos(a))**.42,math.cos(a)),.0285*math.copysign(abs(math.sin(a))**.55,math.sin(a))) for a in np.linspace(0,2*pi,72,endpoint=False)]; me=bpy.data.meshes.new('MIRROR'); me.from_pydata([(x,y,0) for x,y in out],[],[tuple(range(72))]); o=link(bpy.data.objects.new('MIRROR',me)); me.materials.append(simple('mirror',(.80,.82,.84),.004,1.)); o.matrix_world=q
    rings=[(1.0,1.0,.0004),(1.005,1.018,.0012),(1.013,1.050,.0008),(1.018,1.068,-.003),(1.012,1.05,-.014),(.93,.98,-.026),(.70,.66,-.036),(.2,.2,-.040)]; n_=len(out); vs=[(x*a,y*b,z) for a,b,z in rings for x,y in out]+[(0,0,-.040)]; fs=[(i*n_+k,i*n_+(k+1)%n_,(i+1)*n_+(k+1)%n_,(i+1)*n_+k) for i in range(len(rings)-1) for k in range(n_)]+[((len(rings)-1)*n_+k,(len(rings)-1)*n_+(k+1)%n_,len(rings)*n_) for k in range(n_)]; me=bpy.data.meshes.new('MIRRORCASE'); me.from_pydata(vs,[],fs); me.shade_smooth(); me.materials.append(simple('mirrorcase',(.018,.018,.020),.42,0.,.3)); h=link(bpy.data.objects.new('MIRRORCASE',me)); h.matrix_world=q
def build():
    bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,'car7.blend')); D=bpy.data; mirrorcar()
    for n in ('ws','Glass','Glass_headlights','Glass_wavey','Translucent_Glass','Translucent_Glass.001'):
        if n in D.materials: clear(n)
    for n in ('null','null.001','null.002'):
        if n in D.materials: b=nodes(D.materials[n])[1] if any(q.type=='BSDF_PRINCIPLED' for q in D.materials[n].node_tree.nodes) else None; b and b.inputs['Base Color'].__setattr__('default_value',(.01,.01,.01,1))
    m=D.materials['ws'].copy(); m.name='roofglass'; f_=next(n for n in m.node_tree.nodes if n.type=='FRESNEL'); mx_=next(n for n in m.node_tree.nodes if n.type=='MIX_SHADER'); mu=m.node_tree.nodes.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=.35; m.node_tree.links.new(f_.outputs[0],mu.inputs[0]); m.node_tree.links.new(mu.outputs[0],mx_.inputs[0]); D.objects['GLASS SunRoof_Glass_0'].data.materials[0]=m; D.objects['GLASS Windsheild _Glass_0'].data.materials[0]=m; D.objects.remove(D.objects['Emblem Front_Black Glass_0'])
    # what shines on the outside
    emit('turnsignal',(1,.42,.05),1.); emit('Metal_Turnsignal',(1,.42,.05),1.); emit('Turn_signaltaillight',(1,.40,.05),1.); emit('GlassRunninglight',(1.,.97,.92),1.); emit('emission',(1,.03,.015),.35)
    for o in D.objects:
        if o.type!='MESH' or not o.data.materials: continue
        n=o.data.materials[0].name if o.data.materials[0] else ''
        o.lightgroup={'turnsignal':'haz','Metal_Turnsignal':'haz','Turn_signaltaillight':'haz','GlassRunninglight':'head','emission':'haz'}.get(n,'')
        if o.name.startswith('SCREEN'): o.data.materials[0]=simple('scrblack',(.004,.004,.005),.12)
    for n in ('SteeringWheel_Steeringwheel_0','CenterConsole_CenterConsole_0','Dashboard_Dashboard_0','Dashboard_Dashboard_0.001','Plane.057_DoorPanelFront_0','CeilingConsole _Shell_0','Knobs_Dashboard_0','Plane.049_CenterConsole_0','Shifterknob_CenterConsole_0','DL_Plane.057_DoorPanelFront_0'):
        if n in D.objects: D.objects[n].lightgroup='scr'
    CN=dict(disp=[[-0.0525,.7575,.9535],[-.2168,.7774,.9755],[-.1852,.8386,.7909],[-.0209,.8187,.7689]],clu=None); import json; CN=json.load(open(os.path.join(HERE,'corn.json')))
    for n,p in (('disp','disp0.png'),('clu','clu_key1.png')):                         # what the two displays show
        c=np.array(CN[n]); nn=np.cross(c[1]-c[0],c[3]-c[0]); nn/=np.linalg.norm(nn); nn*=-1 if nn[1]>0 else 1; me=bpy.data.meshes.new('UI_'+n); me.from_pydata([tuple(map(float,q+nn*.0012)) for q in c],[],[(0,1,2,3)]); u=me.uv_layers.new(name='uv'); u.data.foreach_set('uv',np.array([(0,1),(1,1),(1,0),(0,0)],'f4').ravel()); o=link(bpy.data.objects.new('UI_'+n,me),'car'); m=bpy.data.materials.new('UI_'+n); m.use_nodes=True; tr=m.node_tree; tr.nodes.clear(); a=tr.nodes.new('ShaderNodeTexImage'); a.image=img('tex/'+p); e=tr.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=1.; q=tr.nodes.new('ShaderNodeOutputMaterial'); tr.links.new(a.outputs[0],e.inputs[0]); tr.links.new(e.outputs[0],q.inputs[0]); m.cycles.emission_sampling='FRONT'; me.materials.append(m); o.lightgroup='scr'
    # rain on the paint: small beads
    t,b=nodes(D.materials['Car_Paint']); N=t.nodes.new; co=N('ShaderNodeTexCoord'); v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=95.; mr=N('ShaderNodeMapRange'); mr.inputs[1].default_value=.0; mr.inputs[2].default_value=.35; mr.inputs[3].default_value=1.; mr.inputs[4].default_value=0.; bu=N('ShaderNodeBump'); bu.inputs['Distance'].default_value=.003; bu.inputs['Strength'].default_value=.45; t.links.new(co.outputs['Object'],v.inputs['Vector']); t.links.new(v.outputs['Distance'],mr.inputs[0]); t.links.new(mr.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Coat Normal']); b.inputs['Coat Weight'].default_value=1.
    ground(); wood(); grass(); truck(); lamps(); crack()
    bpy.ops.outliner.orphans_purge(do_recursive=True)
    for i in D.images:
        if not i.packed_file and i.size[0]: i.pack()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,'set.blend'),compress=False); print('saved',os.path.getsize(os.path.join(HERE,'set.blend'))//1000000,'MB')
def truck():
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(HERE,'../n5/obj/glb/8d333a52.glb')); new=[o for o in bpy.data.objects if o not in a]; bpy.context.view_layer.update(); M=[o for o in new if o.type=='MESH']; P=np.array([o.matrix_world@V(c) for o in M for c in o.bound_box]); lo,hi=P.min(0),P.max(0); d=hi-lo; print('truck',d.round(2)); k=3.9/d[2]; ax=0 if d[0]>d[1] else 1
    print('ends',[(o.name,(np.array([o.matrix_world@V(c) for c in o.bound_box]).mean(0)*k).round(1).tolist()) for o in M][:12]); R=M4.Rotation(rad(float(os.environ.get('TR','90'))) if ax==0 else pi,4,'Z'); T=M4.Translation((RC+1.75,DY+d.max()*k/2,.02))@R@M4.Scale(k,4)@M4.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2]))
    for o in M: q=T@o.matrix_world; o.parent=None; o.data=o.data.copy(); o.data.transform(q); o.matrix_world=M4.Identity(4); o.name='TRUCK '+o.name
    [bpy.data.objects.remove(o) for o in new if o.type!='MESH']
    def disc(n,x,z,r,c,e,g): bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=.03,vertices=20,location=(RC+1.75+x,DY-.05,z),rotation=(pi/2,0,0)); o=bpy.context.object; o.name=n; m=bpy.data.materials.new(n); emit(m,c,e); o.data.materials.append(m); o.lightgroup=g; [c_.objects.unlink(o) for c_ in o.users_collection]; link(o,'world')
    for q in (-1,1): disc('TR%d'%q,q*1.02,1.02,.075,(1,.03,.01),30.,'trk'); disc('TS%d'%q,q*.84,1.02,.055,(1,.03,.01),30.,'trk'); disc('TM%d'%q,q*1.12,3.75,.035,(1,.03,.01),16.,'trk'); lamp('AREA','trl%d'%q,(RC+1.75+q*.95,DY-.15,1.02),(RC+1.75+q*.95,DY-6,.4),9.,.25,.15,'trk',(1,.03,.01))
    lamp('SPOT','trf',(RC+1.75,DY+19,1.),(RC+1.0,DY+60,.0),2500.,.2,None,'trk',(1,.93,.82),cone=1.5,blend=.8)                                                                  # its headlights light the wood far ahead
def lamps():
    AM=(1,.36,.035)
    for q in (-1,1):
        lamp('AREA','hzf%d'%q,(q*.86,2.12,.76),(q*2.2,5.2,.35),62,.16,.10,'haz',AM); lamp('AREA','hzr%d'%q,(q*.80,-2.34,.78),(q*1.6,-5.4,.4),62,.16,.10,'haz',AM); lamp('AREA','hzm%d'%q,(q*1.03,.60,1.045),(q*3.,.9,.7),10,.10,.03,'haz',AM); lamp('AREA','tl%d'%q,(q*.72,-2.38,.84),(q*.9,-6.,.3),9.,.24,.12,'haz',(1,.03,.012))
        lamp('SPOT','hd%d'%q,(q*.68,2.46,.72),(q*.55-.12,22.,.05),5200.,.05,None,'head',(1,.95,.88),cone=1.45,blend=.75); lamp('SPOT','hb%d'%q,(q*.62,2.46,.70),(q*.4-.1,60.,1.4),5200.,.04,None,'head',(1,.95,.88),cone=.42,blend=.9)
    for q in (-1,1): lamp('AREA','hzb%d'%q,(q*1.15,3.2,.80),(q*.1,.4,1.2),9.,1.1,.8,'haz',AM).__setattr__('visible_glossy',False)          # the mist in front of the car glows and shines back
    for x in (-.035,.035): lamp('SPOT','line%d'%(x>0),(x,.30,1.325),(x*1.5-.02,.50,.62),.9,.006,None,'scr',(.75,.88,1.),cone=2.2,blend=.9)
    for x in (-.40,.40): lamp('AREA','foot%d'%(x>0),(x,.80,.60),(x,.55,.25),.10,.10,.03,'scr',(.75,.88,1.))
    lamp('AREA','dome1',(0,.33,1.318),(0,.33,0),7.,.12,.05,'dome',(1,.90,.78)); lamp('AREA','dome2',(0,-.45,1.36),(0,-.45,0),5.,.16,.08,'dome',(1,.90,.78)); lamp('AREA','puddle',(-.83,.35,.42),(-1.3,.35,0),.6,.10,.03,'dome',(1,.92,.82))
    lamp('AREA','spill',(.12,1.02,1.22),(.10,1.7,1.45),3.2,.55,.35,'torch',(1,.95,.88)).visible_glossy=False
    lamp('SPOT','torch',(.25,1.55,1.55),(-.3,0,1.1),90.,.02,None,'torch',(1,.97,.92),cone=.72,blend=.7)
def crack():
    """the windscreen where the post has hit it: a star of real cracks lying on the glass"""
    from mathutils.bvhtree import BVHTree
    g=next(o for o in bpy.data.objects if o.name.startswith('GLASS Windsheild _')); tr=BVHTree.FromObject(g,bpy.context.evaluated_depsgraph_get()); rn=np.random.default_rng(8); C=np.array([-.02,.78]); vs=[];fs=[]
    def strip(P,w):
        Q=[]
        for x,y in P:
            h=tr.ray_cast(V((x,y,2.2)),V((0,0,-1)))
            if h[0] is None: break
            Q.append((np.array(h[0]),np.array(h[1])))
        if len(Q)<2: return
        n0=len(vs)
        for i,(p,n) in enumerate(Q):
            d=Q[min(i+1,len(Q)-1)][0]-Q[max(i-1,0)][0]; s_=np.cross(d,n); s_/=np.linalg.norm(s_)+1e-9; w_=w*(1-.75*i/len(Q))*rn.uniform(.6,1.4); vs.append(tuple(p+s_*w_+n*.001)); vs.append(tuple(p-s_*w_+n*.001))
        fs.extend([(n0+2*i,n0+2*i+1,n0+2*i+3,n0+2*i+2) for i in range(len(Q)-1)])
    A=np.sort(rn.uniform(0,2*pi,30)); R=[]
    for a in A:
        L=rn.uniform(.10,.46)*(1. if rn.random()<.75 else 1.5); q=C.copy(); an=a; P=[q.copy()]
        for i in range(int(L/.012)): an+=rn.normal(0,.10); an+=(a-an)*.15; q=q+.012*np.array([math.cos(an),math.sin(an)*.92]); P.append(q.copy())
        R.append(np.array(P)); strip(P,.0009)
    for r in (.018,.032,.05,.075,.105,.15,.21):
        for i in range(len(A)):
            j=(i+1)%len(A); k=int(r/.012)
            if len(R[i])>k+1 and len(R[j])>k+1 and rn.random()<(.95 if r<.08 else .6): a_,b_=R[i][k],R[j][k]; m_=(a_+b_)/2+(C-(a_+b_)/2)*rn.uniform(.02,.12); strip([a_,(a_+m_)/2+rn.normal(0,.001,2),m_,(b_+m_)/2,b_],.0007)
    me=bpy.data.meshes.new('CRACK'); me.from_pydata([tuple(map(float,v)) for v in vs],[],fs); m=simple('crack',(.75,.80,.82),.25); me.materials.append(m); o=link(bpy.data.objects.new('CRACK',me),'world'); o.visible_shadow=False; print('crack',len(fs))
def open_(spp=16,threads=4,w=540,h=960): bpy.ops.wm.open_mainfile(filepath=os.path.join(HERE,'set.blend')); return setup(spp,threads,w,h)
def cam(eye,yaw,pitch,roll=0.,f=820.,s=None):
    """yaw to the right, pitch up [deg]; f: focal length in pixels of the 1080 wide picture"""
    s=s or bpy.context.scene; o=bpy.data.objects.get('cam')
    if not o: c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); s.collection.objects.link(o); s.camera=o; c.sensor_fit='VERTICAL'; c.sensor_height=36.; c.clip_start=.02; c.clip_end=500
    o.data.lens=36*f/1920; o.matrix_world=M4.Translation(V([float(x) for x in eye]))@M4.Rotation(-rad(yaw),4,'Z')@M4.Rotation(pi/2+rad(pitch),4,'X')@M4.Rotation(-rad(roll),4,'Z'); return o
def door(a):
    """the driver's door, a: degrees open"""
    H=V((-.80,.80,0.)); M=M4.Translation(H)@M4.Rotation(-rad(a),4,'Z')@M4.Translation(-H)
    for o in bpy.data.objects:
        if o.name.startswith('DL_'): o.matrix_world=M
    o=bpy.data.objects['hzm-1']; o['m0']=o.get('m0') or [c for r in o.matrix_world for c in r]; m0=o['m0']; o.matrix_world=M@M4([list(m0[i:i+4]) for i in (0,4,8,12)])                   # the lamp in the mirror goes with the door
if __name__=='__main__' and sys.argv[1]=='build': t=time.time(); build(); print('built in',round(time.time()-t,1))
