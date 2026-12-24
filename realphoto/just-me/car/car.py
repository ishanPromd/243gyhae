"""An ordinary modern car from the inside, no brand. x right, y forward, z up, metres above the road."""
import bpy,math,mathutils,numpy as np,sys,os
V=mathutils.Vector; M4=mathutils.Matrix; pi=math.pi
EYE=V((-.15,.10,1.225)); YAW,PITCH=math.radians(3),math.radians(-15); CW,CH,CF=1400,2300,880.
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def link(o,col='car'):
    c=bpy.data.collections.get(col)
    if not c: c=bpy.data.collections.new(col); bpy.context.scene.collection.children.link(c)
    c.objects.link(o); return o
# ---------- materials ----------
MT={}
def mat(n,base=(.02,.02,.022),rough=.5,metal=0.,bump=None,coat=0.,spec=.5,sheen=0.,emit=None,var=.12):
    if n in MT: return MT[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; N=t.nodes.new; b.inputs['Base Color'].default_value=(*base,1); b.inputs['Metallic'].default_value=metal; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.06; b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Sheen Weight'].default_value=sheen
    co=N('ShaderNodeTexCoord'); ns=N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=9; ns.inputs['Detail'].default_value=6; t.links.new(co.outputs['Object'],ns.inputs['Vector']); mr=N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=max(.02,rough-var); mr.inputs['To Max'].default_value=min(1,rough+var); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7; t.links.new(ns.outputs['Fac'],mr.inputs['Value']); t.links.new(mr.outputs['Result'],b.inputs['Roughness'])      # wear and dust: no surface is equally shiny everywhere
    if bump:
        sc,st,kind=bump; bu=N('ShaderNodeBump'); bu.inputs['Distance'].default_value=.001; bu.inputs['Strength'].default_value=st
        if kind=='grain': v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=sc; v.feature='SMOOTH_F1'; t.links.new(co.outputs['Object'],v.inputs['Vector']); t.links.new(v.outputs['Distance'],bu.inputs['Height'])
        elif kind=='cloth': w=N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=sc; w.inputs['Detail'].default_value=4; t.links.new(co.outputs['Object'],w.inputs['Vector']); t.links.new(w.outputs['Fac'],bu.inputs['Height'])
        t.links.new(bu.outputs['Normal'],b.inputs['Normal'])
    MT[n]=m; return m
def emat(n,col=(1,1,1),e=1.,img=None):
    if n in MT: return MT[n]
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputMaterial'); s=t.nodes.new('ShaderNodeEmission'); s.inputs['Color'].default_value=(*col,1); s.inputs['Strength'].default_value=e
    if img:
        i=t.nodes.new('ShaderNodeTexImage'); i.image=bpy.data.images.load(os.path.abspath(img)); mx=t.nodes.new('ShaderNodeMixShader'); tr=t.nodes.new('ShaderNodeBsdfTransparent'); t.links.new(i.outputs['Alpha'],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(s.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],o.inputs[0])
    else: t.links.new(s.outputs[0],o.inputs[0])
    MT[n]=m; return m
def mats():
    mat('pad',(.020,.020,.022),.52,bump=(620,.55,'grain')); mat('leather',(.016,.016,.017),.42,bump=(430,.7,'grain'),spec=.45); mat('plastic',(.017,.017,.019),.45,bump=(900,.35,'grain')); mat('satin',(.42,.42,.44),.33,1.,var=.08); mat('dark',(.035,.035,.038),.35,.6,var=.08); mat('gloss',(.006,.006,.007),.09,coat=.6,var=.05); mat('knob',(.05,.05,.052),.4,.3); mat('cloth',(.035,.035,.038),.9,bump=(800,.8,'cloth'),sheen=.3); mat('roof',(.16,.16,.165),.95,bump=(900,.6,'cloth')); mat('stitch',(.22,.22,.23),.7); mat('rubber',(.012,.012,.012),.7); mat('black',(.002,.002,.002),.9); mat('glassy',(.004,.004,.005),.05,coat=1.,var=.03); mat('mirror',(.62,.64,.66),.008,1.,var=.004); mat('skin',(.012,.011,.011),.8)
# ---------- shapes ----------
def mesh(n,v,f,m,smooth=40,col='car'):
    me=bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in v],[],f); me.update(); o=link(bpy.data.objects.new(n,me),col); me.materials.append(MT[m] if isinstance(m,str) else m)
    if smooth: me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(smooth))
    return o
def fillet(P,R,n=7):
    """polyline with rounded corners; R: one radius or one per point"""
    P=[np.array(p,float) for p in P]; R=R if hasattr(R,'__len__') else [R]*len(P); o=[P[0]]
    for a,b,c,r in zip(P,P[1:],P[2:],R[1:]):
        u,w=a-b,c-b; lu,lw=np.linalg.norm(u),np.linalg.norm(w); u/=lu; w/=lw; an=math.acos(np.clip(u@w,-1,1))
        if r<=0 or an>3.1: o.append(b); continue
        d=min(r/math.tan(an/2),lu*.49,lw*.49); p,q=b+u*d,b+w*d
        for k in range(n+1): s=k/n; o.append((1-s)**2*p+2*s*(1-s)*b+s*s*q)
    o.append(P[-1]); return o
def sweep(n,prof,x0,x1,m,bend=lambda x:0.,lift=lambda x:0.,nx=60,caps=True):
    """a profile (y,z) pulled along x"""
    X=np.linspace(x0,x1,nx); K=len(prof); v=[(x,p[0]+bend(x),p[1]+lift(x)) for x in X for p in prof]; f=[(i*K+j,i*K+j+1,(i+1)*K+j+1,(i+1)*K+j) for i in range(nx-1) for j in range(K-1)]
    if caps: f+= [tuple(range(K))[::-1],tuple((nx-1)*K+j for j in range(K))]
    return mesh(n,v,f,m)
def rrect(w,h,r,n=8):
    o=[]
    for cx,cy,a in ((w/2-r,h/2-r,0),(-w/2+r,h/2-r,90),(-w/2+r,-h/2+r,180),(w/2-r,-h/2+r,270)): o+=[(cx+r*math.cos(math.radians(a+90*k/n)),cy+r*math.sin(math.radians(a+90*k/n))) for k in range(n+1)]
    return o
def frame(pos,yaw=0.,tilt=0.,roll=0.):
    """local x right, y up, z towards the driver; tilt>0 leans the top away"""
    return M4.Translation(V(pos))@M4.Rotation(yaw,4,'Z')@M4.Rotation(pi/2-tilt,4,'X')@M4.Rotation(roll,4,'Z')
def slab(n,outline,th,bev,m,T,res=5,holes=()):
    """flat shape with rounded edges; front face at local z=0, thickness goes away from the driver"""
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='2D'; c.fill_mode='BOTH'; bev=min(bev,th*.49); c.extrude=th/2-bev; c.bevel_depth=bev; c.bevel_resolution=res; c.offset=-bev
    for L in (outline,*holes): s=c.splines.new('POLY'); s.points.add(len(L)-1); s.use_cyclic_u=True; [setattr(s.points[i],'co',(p[0],p[1],0,1)) for i,p in enumerate(L)]
    o=bpy.data.objects.new(n,c); link(o); c.materials.append(MT[m]); o.matrix_world=T@M4.Translation((0,0,-th/2)); return o
def plane(n,w,h,m,T,col='car'):
    o=mesh(n,[(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[(0,1,2,3)],m,0,col); u=o.data.uv_layers.new(); [setattr(u.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; o.matrix_world=T; return o
def tube(n,P,r,m,res=6,cyc=False):
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; c.bevel_depth=1.; c.bevel_resolution=res; s=c.splines.new('NURBS' if len(P)>3 else 'POLY'); s.points.add(len(P)-1); R=r if hasattr(r,'__len__') else [r]*len(P)
    for i,p in enumerate(P): s.points[i].co=(*p,1); s.points[i].radius=R[i]
    s.use_cyclic_u=cyc; s.use_endpoint_u=True; s.order_u=3; c.use_fill_caps=True; c.resolution_u=8; o=bpy.data.objects.new(n,c); link(o); c.materials.append(MT[m]); return o
def lathe(n,prof,m,T,k=48,col='car'):
    """prof (radius, height): height towards the driver"""
    v=[(r*math.cos(2*pi*i/k),r*math.sin(2*pi*i/k),h) for i in range(k) for r,h in prof]; K=len(prof); f=[(i*K+j,((i+1)%k)*K+j,((i+1)%k)*K+j+1,i*K+j+1) for i in range(k) for j in range(K-1)]; f+=[tuple(i*K+K-1 for i in range(k))]; o=mesh(n,v,f,m,35,col); o.matrix_world=T; return o
def soft(n,w,h,d,m,T,lev=3,shape=None):
    """a cushion"""
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name=n; me=o.data
    for q in me.vertices: q.co=(q.co.x*w,q.co.y*h,q.co.z*d)
    b=o.modifiers.new('b','BEVEL'); b.width=min(w,h,d)*.30; b.segments=2; s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=lev; me.materials.append(MT[m]); me.shade_smooth(); o.matrix_world=T
    for c in list(o.users_collection): c.objects.unlink(o)
    return link(o)
# ---------- the car ----------
WC,WT=V((-.375,.475,.862)),math.radians(24); DISP=((.036,.685,.993),math.radians(-7),math.radians(9),.324,.196); CLU=((-.375,.772,.972),0.,math.radians(12),.292,.104)
bend=lambda x:-.10*(abs(x)/.72)**2.6; DT=lambda pos,yaw=0.,tilt=0.:frame(pos,yaw,tilt)
WS0,WS1=(1.235,1.035),(.30,1.525)                                                         # windshield: bottom and top (y,z) in the middle of the car
def ws(u,v):                                                                             # u: metres to the right, v 0..1 from bottom to top; slightly curved glass
    k=1-.16*v; return V((u*k,WS0[0]+(WS1[0]-WS0[0])*v-.13*(u/.74)**2,WS0[1]+(WS1[1]-WS0[1])*v-.012*(u/.74)**2))
def icon(n,w,h,T,m): return plane(n,w,h,m,T@M4.Translation((0,0,.0006)))
def build(tex='tex',man=True):
    mats(); T=lambda f:os.path.join(tex,f); bt=lambda n:emat('i_'+n,(.85,.92,1.),1.,T(n+'.png'))
    # dashboard
    sweep('top',fillet([(1.33,1.018),(1.05,1.040),(.868,1.040),(.838,.984),(.875,.976)],[0,.2,.022,.008,0]),-.74,.74,'pad',bend)
    sweep('band',[(.868,.982),(.868,.908)],-.74,.74,'gloss',bend,caps=False); sweep('mid',fillet([(.875,.908),(.815,.905),(.782,.868),(.800,.772),(.87,.760)],[0,.016,.03,.018,0]),-.74,.74,'leather',bend); sweep('low',fillet([(.875,.757),(.838,.750),(.850,.60),(.93,.44)],[0,.012,.10,0]),-.74,.74,'plastic',bend)
    sweep('strip',fillet([(.866,.914),(.838,.913),(.836,.906),(.866,.905)],.002,3),.185,.74,'satin',bend); sweep('strip2',fillet([(.866,.914),(.838,.913),(.836,.906),(.866,.905)],.002,3),-.74,-.565,'satin',bend)
    X=np.arange(.20,.72,.0068); v=[];f=[]
    for sg in (1,-1):
        for x in X:
            if sg<0 and x<.565: continue
            y=.8145+bend(x)-.0012; b=len(v); d=.0021; h=.00042; v+=[(sg*x-d,y+.004,.9000-h),(sg*x+d,y+.004,.9000-h),(sg*x+d,y+.002,.9000+h),(sg*x-d,y+.002,.9000+h),(sg*x-d,y-.0035,.8975-h),(sg*x+d,y-.0035,.8975-h),(sg*x+d,y-.0035,.8975+h),(sg*x-d,y-.0035,.8975+h)]; f+=[tuple(b+i for i in q) for q in ((0,1,2,3),(4,5,6,7),(0,1,5,4),(3,2,6,7),(0,3,7,4),(1,2,6,5))]
    mesh('stitches',v,f,'stitch',0)
    for x0,x1 in ((.235,.445),(.455,.665),(-.70,-.585)):                                         # air vents: thin slats, a tab in the middle
        xm=(x0+x1)/2; w=x1-x0; F=DT((xm,.846+bend(xm),.946),-.38*(xm/.72)*(.8 if xm>0 else .8)); slab('ventframe',rrect(w,.050,.012),.012,.002,'plastic',F,holes=(rrect(w-.010,.040,.008),))
        for k in range(4): o=soft('slat',w-.012,.0022,.022,'plastic',F@M4.Translation((0,-.0135+.009*k,-.014))@M4.Rotation(-.35,4,'X'),1)
        for k in range(int(w/.022)): soft('vane',.0016,.038,.018,'black',F@M4.Translation((-w/2+.014+.022*k,0,-.036)),1)
        slab('tab',rrect(.012,.010,.002),.010,.002,'satin',F@M4.Translation((0,.0,.004)))
    # gauges: a free-standing glass panel with a small roof
    F=DT(*CLU[:3]); slab('clu',rrect(CLU[3]+.022,CLU[4]+.020,.010),.016,.003,'gloss',F@M4.Translation((0,0,-.0012))); plane('SCREEN_clu',CLU[3],CLU[4],'glassy',F); slab('clubase',rrect(.36,.05,.02),.10,.01,'pad',DT((-.375,.765,.916),0,math.radians(20)))
    sweep('cluroof',fillet([(.90,1.034),(.812,1.044),(.768,1.040),(.768,1.034),(.88,1.028)],[0,.05,.004,.004,0]),-.532,-.218,'pad',lambda x:0,lambda x:-.004*(abs(x+.375)/.157)**6)
    # call screen
    F=DT(*DISP[:3]); slab('disp',rrect(DISP[3]+.016,DISP[4]+.016,.013),.011,.0035,'gloss',F@M4.Translation((0,0,-.0010))); slab('disprim',rrect(DISP[3]+.0185,DISP[4]+.0185,.0142),.006,.0015,'satin',F@M4.Translation((0,0,-.0040))); plane('SCREEN_disp',DISP[3],DISP[4],'glassy',F); slab('dispfoot',rrect(.18,.08,.02),.10,.01,'plastic',DT((.03,.735,.935),0,math.radians(9)))
    # climate panel: two knobs, buttons, the red triangle
    F=DT((.030,.766,.822),0,math.radians(14)); slab('clim',rrect(.300,.066,.012),.02,.003,'gloss',F); slab('climrim',rrect(.304,.070,.013),.016,.0015,'satin',F@M4.Translation((0,0,-.002)))
    for sx in (-1,1):
        K=F@M4.Translation((sx*.112,0,0)); lathe('knob',[(.0245,0),(.0245,.004),(.0225,.0045),(.0220,.020),(.0205,.0225),(.0,.0225)],'knob',K,72); lathe('knobring',[(.0250,0),(.0252,.0035),(.0238,.0042),(.0232,.0042)],'satin',K,72); icon('kn',.024,.012,K@M4.Translation((0,0,.0227)),bt('t68' if sx<0 else 't70'))
        for a in range(44): soft('knurl',.0010,.0008,.012,'knob',K@M4.Rotation(2*pi*a/44,4,'Z')@M4.Translation((.0222,0,.0125)),0)
    for i,(n,w) in enumerate((('fan',.015),('def',.015),('haz',.017),('rdef',.015),('ac',.015))):
        x=(i-2)*.0325; big=n=='haz'; slab('btn'+n,rrect(.029,.040,.0045),.008,.0018,'plastic',F@M4.Translation((x,0,.003))); icon('ic_'+n,w,w,F@M4.Translation((x,.0,.003)),emat('hazbtn',(1.,.10,.05),1.,T('haz.png')) if big else bt(n))
    # start button on the dash, right of the wheel
    F=DT((-.158,.787,.870),0,math.radians(-20)); lathe('stb',[(.0195,-.004),(.0195,.003),(.0180,.0045),(.0165,.0040),(.0160,.0028),(.0,.0030)],'gloss',F); lathe('stbr',[(.0215,-.004),(.0215,.0025),(.0200,.0035),(.0196,.0035)],'satin',F); icon('st',.027,.027,F@M4.Translation((0,0,.0032)),bt('start'))
    # tray, console, gear lever
    sweep('tray',fillet([(.86,.752),(.755,.744),(.745,.728),(.86,.720)],[0,.012,.006,0]),-.125,.185,'plastic'); soft('console',.225,.62,.20,'plastic',M4.Translation((.03,.42,.545))); slab('consoletop',rrect(.17,.46,.03),.02,.004,'gloss',M4.Translation((.03,.42,.650))); lathe('boot',[(.046,0),(.040,.012),(.026,.030),(.015,.052),(.012,.060)],'leather',M4.Translation((.035,.50,.648))@M4.Rotation(-.12,4,'X'))
    soft('lever',.044,.074,.050,'leather',M4.Translation((.035,.492,.738))@M4.Rotation(-.15,4,'X'),3); tube('stick',[(.035,.50,.69),(.035,.494,.73)],.0095,'satin'); icon('prnd',.016,.060,M4.Translation((-.030,.50,.6512)),bt('prnd')); lathe('cup',[(.041,-.05),(.041,.001),(.038,.0025),(.036,.0015),(.035,-.05)],'satin',M4.Translation((.035,.30,.650)))
    # steering wheel
    F=frame(WC,0.,WT); R=.181; k=128; j=20; vv=[];ff=[]
    for i in range(k):
        a=2*pi*i/k; g=1+.13*(math.exp(-((math.degrees(a)-22+180)%360-180)**2/160)+math.exp(-((math.degrees(a)-158+180)%360-180)**2/160)); flat=1-.045*math.exp(-(((math.degrees(a)-270+180)%360-180)/26)**4)
        for q in range(j): b=2*pi*q/j; rr,rz=.0148*g*math.cos(b),.0178*g*math.sin(b); vv.append(((R*flat+rr)*math.cos(a),(R*flat+rr)*math.sin(a),rz))
    ff=[(i*j+q,((i+1)%k)*j+q,((i+1)%k)*j+(q+1)%j,i*j+(q+1)%j) for i in range(k) for q in range(j)]; o=mesh('rim',vv,ff,'leather',0); o.data.shade_smooth(); o.matrix_world=F
    vv=[];ff=[]
    for i in range(150):                                                                  # hand stitching on the inside of the rim
        a=2*pi*i/150; c,s=math.cos(a),math.sin(a); b=len(vv); r0=R-.0150
        for da,dz,dr in ((-.010,-.0035,0),(.010,.0035,0),(.012,.0025,0),(-.008,-.0045,0),(-.010,-.0035,-.0012),(.010,.0035,-.0012),(.012,.0025,-.0012),(-.008,-.0045,-.0012)): vv.append(((r0+dr)*math.cos(a+da),(r0+dr)*math.sin(a+da),dz+.004))
        ff+=[tuple(b+q for q in w) for w in ((4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7))]
    mesh('rimstitch',vv,ff,'stitch',0).matrix_world=F
    hub=fillet([(0,.058),(.062,.055),(.080,.020),(.066,-.040),(.030,-.062),(0,-.064)],[0,.03,.03,.04,.03,0],6); hub=hub+[(-x,y) for x,y in hub[::-1]][1:-1]; o=slab('hub',hub,.050,.016,'pad',F@M4.Translation((0,0,.004)),8); slab('hubring',rrect(.040,.026,.0129),.004,.0015,'satin',F@M4.Translation((0,.012,.0062)),holes=(rrect(.0345,.0205,.0102),))
    for sg in (-1,1):
        sp=fillet([(.060,.034),(.110,.030),(.172,.026),(.172,-.012),(.112,-.022),(.060,-.030)],[0,.05,0,0,.03,0]); slab('spoke',[(sg*x,y) for x,y in sp],.022,.006,'plastic',F@M4.Translation((0,0,-.006))); pod=fillet([(.084,.024),(.112,.026),(.143,.021),(.143,-.007),(.113,-.016),(.084,-.018),(.084,.024)],[0,.02,.006,.006,.02,.006,0]); slab('pod',[(sg*x,y) for x,y in pod],.010,.0025,'gloss',F@M4.Translation((0,0,.0006))); icon('pod_i',.050,.034,F@M4.Translation((sg*.1135,.003,.0011)),bt('podl' if sg<0 else 'podr'))
        slab('spokeline',[(sg*x,y) for x,y in fillet([(.150,.022),(.170,.022),(.170,-.008),(.150,-.004)],0)],.010,.002,'satin',F@M4.Translation((0,0,-.002)))
        L=fillet([(.012,-.060),(.044,-.056),(.062,-.166),(.034,-.172),(.012,-.110)],[0,.01,0,0,.02]); slab('lowspoke',[(sg*x,y) for x,y in L],.020,.005,'dark',F@M4.Translation((0,0,-.008)))
    lathe('column',[(.062,-.20),(.062,-.045),(.052,-.030)],'plastic',F)
    for sg in (-1,1): P0,P1,P2=[F@V(p) for p in ((sg*.055,.020,-.062),(sg*.115,.034,-.060),(sg*.168,.052,-.048))]; tube('stalk',[P0,P1,P2,F@V((sg*.180,.056,-.046))],[.0085,.0075,.0095,.0088],'plastic')
    # windshield frame, pillars, roof, mirror, sun visors
    nu=33; g=[ws(-.74+1.48*i/(nu-1),j/12) for j in range(13) for i in range(nu)]; mesh('GLASS',g,[(j*nu+i,j*nu+i+1,(j+1)*nu+i+1,(j+1)*nu+i) for j in range(12) for i in range(nu-1)],'glassy',60,'glass')
    def band(n,a,b,m,off=-.004): vv=[];[vv.extend([ws(*p)+V((0,off,0)),ws(*q)+V((0,off,0))]) for p,q in zip(a,b)]; return mesh(n,vv,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(a)-1)],m,60)
    U=np.linspace(-.74,.74,40); band('frit0',[(u,-.02) for u in U],[(u,.035) for u in U],'black'); band('frit1',[(u,.90) for u in U],[(u,1.02) for u in U],'black'); VV=np.linspace(-.02,1.02,24)
    for sg in (-1,1):
        band('fritS',[(sg*.70,v) for v in VV],[(sg*.80,v) for v in VV],'black'); P=[ws(sg*.735,v)+V((sg*.012,-.035,-.012)) for v in np.linspace(-.12,1.04,12)]; vv=[];ff=[]
        for i,p in enumerate(P):                                                          # pillar: a soft triangle
            for q in ((-.030,.020),(-.034,.004),(-.022,-.020),(.010,-.048),(.050,-.060),(.075,-.030)): vv.append(p+V((sg*q[0],q[1],0)))
        ff=[(i*6+q,i*6+q+1,(i+1)*6+q+1,(i+1)*6+q) for i in range(11) for q in range(5)]; o=mesh('pillar',vv,ff,'roof',0); o.data.shade_smooth(); s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=2
        soft('visor',.42,.155,.016,'roof',M4.Translation((sg*.36,.265,1.500))@M4.Rotation(math.radians(-3),4,'X')@M4.Rotation(0,4,'Z'),3)
        # doors, seats, side mirrors
        soft('door',.10,1.9,.62,'plastic',M4.Translation((sg*.80,.0,.62))); soft('doortop',.09,2.0,.05,'pad',M4.Translation((sg*.775,.05,.945))); soft('bpillar',.06,.12,.6,'roof',M4.Translation((sg*.715,-.33,1.22))@M4.Rotation(sg*-.18,4,'Y'),2); soft('cpillar',.08,.42,.6,'roof',M4.Translation((sg*.66,-1.42,1.27))@M4.Rotation(sg*-.25,4,'Y')@M4.Rotation(.75,4,'X'),2)
        o=soft('seatback',.50,.13,.66,'leather',M4.Translation((sg*.375,-.40,.83))@M4.Rotation(.20,4,'X')); soft('head',.25,.095,.165,'leather',M4.Translation((sg*.375,-.475,1.262))@M4.Rotation(.10,4,'X')); [tube('post',[(sg*.375+q,-.455,1.08),(sg*.375+q,-.465,1.22)],.006,'satin') for q in (-.055,.055)]; soft('seat',.50,.52,.15,'leather',M4.Translation((sg*.375,-.12,.47)))
    zr=lambda x,y:1.525-.028*(x/.7)**2-.018*((y+.4)/1.0)**2; xs=np.linspace(-.68,.68,20); ys=np.linspace(.40,-1.30,24); mesh('roof',[(x,y,zr(x,y)) for y in ys for x in xs],[(j*20+i,j*20+i+1,(j+1)*20+i+1,(j+1)*20+i) for j in range(23) for i in range(19)],'roof',60)
    slab('domehouse',rrect(.17,.12,.03),.03,.008,'roof',M4.Translation((0,.27,1.505))@M4.Rotation(pi,4,'X')); [plane('dome',.040,.030,emat('domee',(1.,.97,.92),1.),M4.Translation((q,.27,1.472))@M4.Rotation(pi,4,'X')) for q in (-.042,.042)]
    Mp=V((-.005,.475,1.352)); Tg=V((-.06,-1.60,1.235)); n=((EYE-Mp).normalized()+(Tg-Mp).normalized()).normalized(); Rm=n.to_track_quat('Z','Y').to_matrix().to_4x4(); F=M4.Translation(Mp)@Rm; out=[(.118*math.copysign(abs(math.cos(a))**.55,math.cos(a)),.0330*math.copysign(abs(math.sin(a))**.62,math.sin(a))+.002*math.cos(2*a)) for a in np.linspace(0,2*pi,72,endpoint=False)]; slab('mirbody',out,.030,.010,'plastic',F@M4.Translation((0,0,-.0012)),8); slab('MIRROR',[(x*.972,y*.92) for x,y in out],.002,.0006,'mirror',F@M4.Translation((0,0,.0002)))
    tube('mirarm',[Mp+V((0,.02,.0)),Mp+V((0,.055,.02)),ws(0,.80)+V((0,-.01,-.004))],[.011,.010,.013],'plastic'); soft('sensor',.085,.085,.024,'plastic',M4.Translation(ws(0,.955)+V((0,-.010,-.012)))@M4.Rotation(-.50,4,'X'),3)
    # the back of the car
    soft('bench',1.25,.55,.17,'leather',M4.Translation((0,-.98,.50))); soft('benchback',1.27,.15,.68,'leather',M4.Translation((0,-1.29,.84))@M4.Rotation(.32,4,'X')); [soft('rhead',.24,.09,.14,'leather',M4.Translation((x,-1.40,1.205))@M4.Rotation(.12,4,'X')) for x in (-.40,.40)]; soft('shelf',1.3,.42,.03,'cloth',M4.Translation((0,-1.62,1.075)))
    b0,b1=(-1.86,1.095),(-1.30,1.470); mesh('REAR',[(-.62,b0[0],b0[1]),(.62,b0[0],b0[1]),(.50,b1[0],b1[1]),(-.50,b1[0],b1[1])],[(0,1,2,3)],'black',0,'rear'); soft('rframe',1.2,.06,.05,'roof',M4.Translation((0,-1.29,1.492)))
    mesh('wall',[(-.9,1.30,.2),(.9,1.30,.2),(.9,1.30,1.01),(-.9,1.30,1.01)],[(0,1,2,3)],'black',0); soft('floor',1.6,3.2,.05,'cloth',M4.Translation((0,-.4,.30)))
    for sg in (-1,1): mesh('SIDE%d'%sg,[(sg*.80,.95,.98),(sg*.80,-1.45,.98),(sg*.66,-1.0,1.46),(sg*.66,.30,1.46)],[(0,1,2,3)],'black',0,'side')
def camera(w=CW,h=CH,f=CF,eye=EYE,yaw=YAW,pitch=PITCH):
    s=bpy.context.scene; c=bpy.data.cameras.new('cam'); o=bpy.data.objects.new('cam',c); s.collection.objects.link(o); s.camera=o; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=36*f/h; c.clip_start=.01; c.clip_end=500; o.matrix_world=M4.Translation(eye)@M4.Rotation(-yaw,4,'Z')@M4.Rotation(pi/2+pitch,4,'X'); s.render.resolution_x,s.render.resolution_y=w,h; return o
def cycles(spp,threads=4,denoise=True):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=.01; c.use_denoising=denoise; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=8; c.diffuse_bounces=4; c.glossy_bounces=4; c.transparent_max_bounces=12; c.caustics_reflective=False; c.sample_clamp_indirect=4; s.render.threads_mode='FIXED'; s.render.threads=threads; s.render.use_persistent_data=True; s.view_settings.view_transform='Standard'; s.view_settings.look='None'; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1); return s

# ---------- light, one group per lamp so that every lamp can be switched and coloured later ----------
GR='amb disp clu btn hazb haz head dome torch torch2 rear'.split()
def lamp(kind,n,pos,to,e,size=1.,sy=None,g=None,col=(1,1,1),cone=None,blend=.3):
    l=bpy.data.lights.new(n,kind); l.energy=e; l.color=col; o=link(bpy.data.objects.new(n,l),'lights'); d=V(to)-V(pos); o.matrix_world=M4.Translation(V(pos))@d.to_track_quat('-Z','Y').to_matrix().to_4x4(); o.lightgroup=g or ''; o.visible_camera=False
    if kind=='AREA': l.shape='RECTANGLE'; l.size=size; l.size_y=sy or size
    else: l.shadow_soft_size=size
    if kind=='SPOT': l.spot_size=cone; l.spot_blend=blend
    return o
def screenmat(n,g):
    o=bpy.data.objects[n]; m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.004,.004,.005,1); b.inputs['Roughness'].default_value=.06; b.inputs['Emission Color'].default_value=(1,1,1,1); b.inputs['Emission Strength'].default_value=1.; o.data.materials[0]=m; o.lightgroup=g
def glassmat():
    o=bpy.data.objects['GLASS']; m=bpy.data.materials.new('ws'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; out=N('ShaderNodeOutputMaterial'); mx=N('ShaderNodeMixShader'); fr=N('ShaderNodeFresnel'); fr.inputs['IOR'].default_value=1.5; tr=N('ShaderNodeBsdfTransparent'); gl=N('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.0; t.links.new(fr.outputs[0],mx.inputs[0]); t.links.new(tr.outputs[0],mx.inputs[1]); t.links.new(gl.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],out.inputs[0]); o.data.materials[0]=m; o.visible_shadow=False; o.visible_diffuse=False
def night(groups=GR):
    s=bpy.context.scene; vl=s.view_layers[0]; [vl.lightgroups.add(name=g) for g in groups]; w=s.world; w.lightgroup='amb'; b=w.node_tree.nodes['Background']; b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=1.; s.render.film_transparent=True
    screenmat('SCREEN_disp','disp'); screenmat('SCREEN_clu','clu'); glassmat()
    for o in bpy.data.objects:
        if o.name.startswith(('ic_','kn','pod_i','st.','prnd')) or o.name=='st': o.lightgroup='btn'
        if o.name.startswith('ic_haz'): o.lightgroup='hazb'
        if o.name.startswith('dome') and o.name!='domehouse': o.lightgroup='dome'
    MT['domee'].node_tree.nodes['Emission'].inputs['Strength'].default_value=60.
    for q in (-1,1): lamp('AREA','haz%d'%q,(q*1.15,3.0,.75),(q*.1,.4,1.25),60,1.1,.8,'haz'); lamp('AREA','hazr%d'%q,(q*1.1,-3.6,.8),(q*.1,-1,1.25),7,1.2,.8,'haz')
    lamp('AREA','head',(0,7.,.6),(0,.4,1.3),260,5.,1.6,'head'); lamp('SPOT','torch',(.36,1.95,1.45),(-.05,0,1.15),60,.02,None,'torch',cone=.75,blend=.6); lamp('SPOT','torch2',(-1.45,.55,1.35),(-.1,.45,1.05),40,.02,None,'torch2',cone=.8,blend=.6)
    [setattr(bpy.data.objects[n],'hide_render',True) for n in ('SIDE-1','SIDE1')]; o=bpy.data.objects['REAR']; o.data.materials[0]=emat('rearw',(1,1,1),1.); o.lightgroup='rear'; o.visible_diffuse=False; o.visible_shadow=False
def exr(path):
    s=bpy.context.scene; s.render.image_settings.media_type='MULTI_LAYER_IMAGE'; s.render.image_settings.file_format='OPEN_EXR_MULTILAYER'; s.render.image_settings.color_depth='16'; s.render.image_settings.exr_codec='ZIP'; s.render.filepath=os.path.abspath(path); vl=s.view_layers[0]; vl.use_pass_normal=True; vl.cycles.denoising_store_passes=True
