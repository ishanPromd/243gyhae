"""the last part: nobody at the wheel, then the other one climbs over and sits down. Same pictures as fg6.py, other hands.
python fgm6.py plan | run WORKER WORKERS | sheet OUT T.."""
import sys,inspect; import fg6 as F; from fg6 import *; import sitter6 as SI,fig; from fig import sm
N0=int(LAST*FPS); END=T.BLACK; OUT='fgm'; S_=T.SIT; IN=S_+1.66; P0,B0,D0,ST=T.PICK,T.BUCKLE,T.DEAD,T.START; H=act.H; fin=act.fin; RP,LP,off=act.RP,act.LP,act.off
QD=(np.array([.016,.723,.869]),np.array([-.984,.119,.132]),np.array([-.164,-.317,-.934])); STAR=json.load(open('star.json')) if os.path.exists('star.json') else [-.055,.0]
star=QD[0]+QD[1]*STAR[0]+QD[2]*STAR[1]
M_R=dict(RP,ph3=H((-.175,.255,.905),(-.22,.66,.72),(-.58,-.60,.42),'phone'),ph4=H((-.165,.250,.930),(-.20,.62,.76),(-.62,-.58,.42),'phone'),sh0=H(act.SHIFT+[.0,-.055,.055],(-.10,.80,-.58),(0,-.6,-.8),'claw',tip=2),sh1=H(act.SHIFT+[.0,-.02,.012],(-.10,.84,-.53),(0,-.55,-.83),'grip',tip=2),sh2=H(act.SHIFT+[.0,-.075,.010],(-.10,.84,-.53),(0,-.55,-.83),'grip',tip=2),
 sr0=H(star+[-.012,-.055,.004],(.40,.84,.36),(.05,.36,-.93),'point',tip=1),sr1=H(star+[0,-.002,0],(.40,.84,.36),(.05,.36,-.93),'point',tip=1))
M_L=dict(LP,bl0=H((-.640,.02,.98),(-.25,-.55,.79),(.85,-.45,.0),'tight',(-.7,.1,-.4),side=-1),bl1=H((-.52,.17,.93),(.45,-.15,.88),(.55,-.80,-.1),'tight',(-.7,.1,-.5),side=-1),bl2=H((-.375,.155,.745),(.80,-.35,-.48),(-.25,-.75,-.60),'tight',(-.6,.15,-.4),side=-1))
o1,o3=A['o01'],A['o03']; n8=A['n28']
MR=[(IN-1,'low'),(T.SHUT-.1,'low'),(P0-.50,'wl'),(P0-.12,'ph0'),(P0,'ph1'),(P0+.18,'ph1'),(P0+.68,'ph2'),(B0+.45,'ph2'),(B0+1.1,'ph3'),(o1-.35,'ph3'),(o1-.02,'ph4'),(o1+.9,'ph4'),(n8+.8,'ph3'),(A['o02']-.35,'ph3'),(A['o02']-.02,'ph4'),(A['o02']+.9,'ph3'),(D0-.02,'ph3'),(D0+.24,'ph1'),(D0+.34,'ph0'),(ST-.16,'st0'),(ST,'st1'),(ST+.24,'st0'),(ST+1.0,'wl'),(T.END['r01']+.15,'wl'),(T.END['r01']+.55,'sh0'),(T.END['r01']+.78,'sh1'),(o3-.24,'sh1'),(o3-.10,'sh2'),(o3+.06,'sh2'),(o3+.34,'sr0'),(o3+.44,'sr1'),(o3+.56,'sr0'),(o3+1.15,'w'),(END+9,'w')]
ML=[(IN-1,'low'),(T.SHUT-.55,'hd2'),(T.SHUT-.02,'hd1'),(T.SHUT+.25,'hd1'),(T.SHUT+.8,'low'),(B0-1.15,'low'),(B0-.78,'bl0'),(B0-.70,'bl0'),(B0-.34,'bl1'),(B0-.02,'bl2'),(B0+.10,'bl2'),(B0+.65,'wl'),(n8+1.9,'wl')]
for k in range(3): ML+=[(n8+2.10+k*.36,'wi'),(n8+2.28+k*.36,'wl')]                       # his fingers drum on the wheel, and stop
ML+=[(D0+.2,'wl'),(D0+.7,'low'),(ST+1.2,'low'),(ST+1.9,'wl'),(o3,'wl'),(o3+.4,'w'),(END+9,'w')]
def mhand(side,t):
    if t<IN-.02: return None
    K,N=(MR,M_R) if side>0 else (ML,M_L)
    for (a,x),(b,y) in zip(K,K[1:]):
        if t<=b: break
    p,q=N[x],N[y]
    if x==y: return dict(p,still=True)
    u=float(act.mj((t-a)/(b-a))); g=act.slerp(act.frm(p),act.frm(q),u); d=np.linalg.norm(q['p']-p['p']); pp=p['p']*(1-u)+q['p']*u+np.array([0,-.10*d,.16*d])*math.sin(math.pi*u)*(1 if d>.12 else 0); fu=float(act.mj((t-a)/(b-a)*1.25)); return dict(p=pp,y=g[:,1],z=g[:,2],f=p['f']*(1-fu)+q['f']*fu,e=p['e']*(1-u)+q['e']*u)
def mbody(t): k=act.IP(t,[(B0-.9,0),(B0-.4,.10),(B0+.1,.12),(B0+.8,0),(ST-.5,0),(ST,-.05),(ST+.9,0)]); return np.array([-.385,-.085,.930]),k,0.
def mphone(t): return 'floor' if t<P0+.02 else 'hand' if t<D0+.20 else 'down'
KC=np.array([(S_-.75,.36,-.42,1.20,.80,.05),(S_-.30,.30,.10,1.20,.98,.10),(S_+.10,.19,.36,1.15,1.08,.22),(S_+.50,-.02,.47,1.13,1.10,.30),(S_+.90,-.30,.44,1.17,.86,.25),(S_+1.30,-.47,.22,1.23,.45,.05),(S_+1.7,-.50,.02,1.25,.2,0)])
at=lambda t:[float(np.mean([np.interp(t+q,KC[:,0],KC[:,j]) for q in np.linspace(-.13,.13,9)])) for j in range(1,6)]
climbs=lambda t:S_-.55<t<IN-.02
_p=F.pts
def mpts(t):
    o=[_p(t)]; x,y,z,L,yw=at(t) if climbs(t) else (3,-2,1,0,0); o.append(np.array([[x+a,y+b,z+c] for a in (-.16,.1) for b in (-.1,.1) for c in (-.35,-.1,.1)])); r=t*1.; return np.vstack(o)
act.hand=mhand; act.body=mbody; F.phone=mphone; F.pts=mpts; F.OUT=OUT
def mgroups(t): return ['amb','disp','clu','line','btn','haz']+(['dome'] if t<T.SHUT+1.8 else [])+(['torch2'] if t<T.OPEN+1.05 else [])
F.groups=mgroups
def leather():
    m=bpy.data.materials.new('glove'); m.use_nodes=True; t,b=nodes(m); N=t.nodes.new; b.inputs['Base Color'].default_value=(.014,.0125,.012,1); b.inputs['Roughness'].default_value=.46; b.inputs['Coat Weight'].default_value=.12; b.inputs['Coat Roughness'].default_value=.35; c=N('ShaderNodeTexCoord'); v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=520; n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=60; n.inputs['Detail'].default_value=5; a=N('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=.35; u=N('ShaderNodeBump'); u.inputs['Distance'].default_value=.0011; u.inputs['Strength'].default_value=.55; L=t.links.new; L(c.outputs['Object'],v.inputs['Vector']); L(c.outputs['Object'],n.inputs['Vector']); L(v.outputs['Distance'],a.inputs[0]); L(n.outputs['Fac'],a.inputs[2]); L(a.outputs[0],u.inputs['Height']); L(u.outputs['Normal'],b.inputs['Normal']); return m
class MRig(Rig):
    def __init__(s,spp=F.SPP,th=2):
        super().__init__(spp,th); gl=leather(); cl=bpy.data.materials.new('dk'); cl.use_nodes=True; b=nodes(cl)[1]; k=s.d.co.data.materials[0].copy(); kb=nodes(k)[1]
        for nm in ('Base Color',):
            for l in list(kb.inputs[nm].links): k.node_tree.links.remove(l)
            kb.inputs[nm].default_value=(.017,.0175,.020,1)
        kb.inputs['Sheen Weight'].default_value=.10; s.d.co.data.materials[0]=k; j=s.d.jo.data.materials[0].copy(); jb=nodes(j)[1]; [j.node_tree.links.remove(l) for l in list(jb.inputs['Base Color'].links)]; jb.inputs['Base Color'].default_value=(.020,.020,.023,1); s.d.jo.data.materials[0]=j
        for o in s.d.ho.values(): o.data.materials[0]=gl
        s.M=SI.Sitter(); s.mo=[s.M.o,s.M.h,s.M.t]
        for o,n in zip(s.mo,('D_mcoat','D_mhead','D_mhat')): o.name=n; o.pass_index=12
        n=26; me=bpy.data.meshes.new('D_belt'); me.from_pydata(np.zeros((n*2,3)),[],[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n-1)]); me.shade_smooth(); bm=simple('belt',(.022,.023,.025),.62); me.materials.append(bm); s.b=link(bpy.data.objects.new('D_belt',me),'fg'); so=s.b.modifiers.new('s','SOLIDIFY'); so.thickness=.0016; s.b.pass_index=13; bpy.ops.mesh.primitive_cube_add(size=1); q=bpy.context.object; q.name='D_tongue'; q.scale=(.030,.050,.004); bpy.ops.object.transform_apply(scale=True); q.data.materials.append(simple('steel',(.5,.5,.52),.25,1.)); s.tg=q; q.pass_index=13
    def climb(s,t):
        M=s.M; x,y,z,L,yw=at(t); b=math.sin((t-S_)*9.)*.012; z+=b; d=.90; yaw=math.pi+yw; fx,fy=-math.sin(yw),math.cos(yw); hx,hy=x-fx*d*math.sin(L),y-fy*d*math.sin(L); z0=z-d*math.cos(L)-.93; k=float(sm(np.float64(t),S_+.2,S_+.8)); q=lambda v:(v-[0,0,1.50])@M.c.HR.T+M.c.HN+M.c.HR@np.array([0,0,-.03])
        V_,_=M.c.pose(root=(hx,hy,z0),yaw=yaw,lean=L,side=.10*math.sin((t-S_)*3.),twist=-.25*(1-k),head=(-.35-.25*L,.25*(1-k),0),hand={1:(.28,-.52,1.22-.25*k),-1:(-.26,-.50+.1*k,1.05)},elb={g:(g*.7,.2,-.5) for g in (-1,1)}); SI.put(M.o,V_); SI.put(M.h,q(M.hv)); SI.put(M.t,q(M.tv))
    def belt(s,t):
        show=t>B0-.78; s.b.hide_render=s.tg.hide_render=not show
        if not show: return
        h=mhand(-1,min(t,B0)); fx=np.array([-.205,.045,.655]); k=float(act.ss((t-B0+.05)/.06)); g=(h['p']+h['y']*.095+h['z']*.03)*(1-k)+fx*k; a=np.array([-.615,-.10,1.09]); c=np.array([-.455,.105,.915]); w=float(act.ss((t-B0+.60)/.5)); c=c*w+(a+g)/2*(1-w)+[0,.02*(1-w),0]; u=np.linspace(0,1,26)[:,None]; P=(1-u)**2*a+2*u*(1-u)*(2*c-(a+g)/2)+u*u*g; d=np.gradient(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; n=np.array([.05,.85,.52]); sd=np.cross(d,n); sd/=np.linalg.norm(sd,axis=1)[:,None]; Vv=np.empty((52,3)); Vv[0::2]=P-sd*.0235; Vv[1::2]=P+sd*.0235; B6.put(s.b,Vv); y=V(d[-1]); z=V(n); x=y.cross(z).normalized(); z=x.cross(y); c=V(P[-1]+d[-1]*.02); s.tg.matrix_world=M4(((x.x,y.x,z.x,c.x),(x.y,y.y,z.y,c.y),(x.z,y.z,z.z,c.z),(0,0,0,1)))
    def pose(s,t,jk_,ph):
        me=t>=IN-.02; super().pose(t,jk_,ph if ph=='hand' else 'lie'); [setattr(o,'hide_render',not me) for o in (s.d.co,s.d.jo,*s.d.ho.values())]; c=climbs(t); [setattr(o,'hide_render',not c) for o in s.mo]; s.belt(t)
        if c: s.climb(t)
        if ph=='floor': M=M4.Translation((.055,.455,.6365))@M4.Rotation(rad(38),4,'Z')
        elif ph=='down': M=M4.Translation((.080,.470,.6365))@M4.Rotation(rad(-14),4,'Z')
        else: s.pstr.default_value=2.2; return
        s.p.matrix_world=M; s.ps.matrix_world=M@M4.Translation((0,0,.0045)); s.pstr.default_value=2.6 if ph=='floor' else .10
def plan():
    s=inspect.getsource(F.plan); s=s.replace('N=int(LAST*FPS)','N=int(END*FPS)-N0+2').replace('(i/FPS)','((i+N0)/FPS)').replace('c/FPS','(c+N0)/FPS').replace('id=c,','id=c+N0,').replace("open('jobs.json','w')","open('jobsm.json','w')").replace("json.dump(use,open('use.json','w'))","json.dump([(a+N0,b+N0,u) for a,b,u in use],open('usem.json','w'))").replace("r=.44 if sp>130 else","r=.44 if sp>130 or climbs((c+N0)/FPS) else"); assert s.count('N0')>8,s.count('N0'); g=dict(F.__dict__,N0=N0,END=END,climbs=climbs); exec(s,g); return g['plan']()
if __name__=='__main__':
    c=sys.argv[1]
    if c=='plan': plan()
    if c=='sheet':
        r=MRig(int(os.environ.get('SPP','10')),int(os.environ.get('TH','2'))); o=[]; Z=float(os.environ.get('Z','.3')); w,h=int(1080*Z),int(1920*Z)
        for q in sys.argv[3:]:
            t=float(q); hd=act.head(t); r.pose(t,jk(t),mphone(t)); f=hd[3]*Z; b=[-540/hd[3],540/hd[3],-960/hd[3],960/hd[3]]; z=r.shoot(hd[4],hd[:2],f,b,['amb','disp','line'],'sheetm%d'%os.getpid()); I=np.full((h,w,3),38,'u1')
            if z: L,a,d,i,(B,_,cx,cy)=z; p=look6(L); x0,y0=int(round(w/2-.5-cx)),int(round(h/2-.5-cy)); p=p[max(0,-y0):,max(0,-x0):]; al=a[max(0,-y0):,max(0,-x0):]; x0,y0=max(0,x0),max(0,y0); p=p[:h-y0,:w-x0]; al=al[:h-y0,:w-x0,None]; J=I[y0:y0+p.shape[0],x0:x0+p.shape[1]]; J[:]=(J*(1-al)+p*(al>.02)).clip(0,255)
            cv2.putText(I,'%.2f'%t,(6,20),0,.55,(90,220,255),1,cv2.LINE_AA); o.append(I)
        n=int(os.environ.get('N','6')); o+=[o[0]*0]*(-len(o)%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[k:k+n]) for k in range(0,len(o),n)]),[1,90])
    if c=='run':
        me,nw=int(sys.argv[2]),int(sys.argv[3]); O=json.load(open('jobsm.json')); os.makedirs(OUT,exist_ok=True); r=None; n=0; T0=time.time()
        for q,j in enumerate(O):
            f='%s/%04d'%(OUT,j['id'])
            if q%nw!=me or os.path.exists(f+'.npz'): continue
            r=r or MRig(F.SPP,int(os.environ.get('TH','2'))); r.pose(j['t'],j['jk'],j['ph']); r.s.cycles.samples=F.SPP if j['n']<6 else F.SPP+1; store(f,r.shoot(j['eye'],j['yp'],j['f'],j['b'],j['g'],'m%d'%me),j['eye']); n+=1; print('JOBM',j['id'],round((time.time()-T0)/n,1),'s each',flush=True)
