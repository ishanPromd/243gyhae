"""the three people as bodies: Daniel (seen from his own eyes), the driver of the truck with his nailed bat, and the dark one. people7.People().set(t)"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); CAR=os.path.join(HERE,'../car'); sys.path[:0]=[HERE,CAR]; _cw=os.getcwd(); os.chdir(CAR)
from car6 import *; import fig,hand6 as H6,body6 as B6,sitter6 as S6; from hand6 import rot,nz; from fig import sm; import act8 as A; from act8 import ease,lerpk
os.chdir(_cw)
GL=os.path.join(HERE,'glb'); FL=np.diag([-1.,-1.,1.]); X_=np.array([1.,0,0]); Zr=lambda deg:rot((0,0,1),-rad(deg))                       # Zr: turn to the right
def raw(p):
    a=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(GL,p+'.glb')); new=[o for o in bpy.data.objects if o not in a]; bpy.context.view_layer.update(); M=[o for o in new if o.type=='MESH']
    for o in M: T=o.matrix_world.copy(); o.parent=None; o.data.transform(T); o.matrix_world=M4.Identity(4)
    [bpy.data.objects.remove(o) for o in new if o.type!='MESH']; [(o.users_collection[0].objects.unlink(o),link(o,'people')) for o in M]; return M
pts=lambda o:np.array([v.co[:] for v in o.data.vertices])
def fing(n): q=H6.P[n] if isinstance(n,str) else n; return np.r_[np.array(q['curl'],float).ravel(),np.array(q['thumb'],float),float(q.get('spread',0.))]
def blendseq(t,Q):
    """Q: [(start, duration, f(t)->dict(p,y,z,f))]; one posture melts into the next"""
    v=None
    for a,d,g in Q:
        k=1. if v is None else ease(t,a,d)
        if k<=0: continue
        n=g(t); n=dict(p=np.array(n['p'],float),y=nz(n['y']),z=nz(n['z']),f=fing(n['f']) if not isinstance(n['f'],np.ndarray) else n['f'],e=np.array(n.get('e',(0,0,0)),float)); v=n if v is None or k>=1 else {q:v[q]*(1-k)+n[q]*k for q in n}
    return v
AWAY_=A.AWAY
GLV=fing(dict(curl=[(.62,.42,.22),(.66,.46,.24),(.70,.50,.26),(.74,.55,.30)],thumb=(.10,.35,.10,.15),spread=.10))
RUNH=fing(dict(curl=[(.28,.42,.22),(.37,.50,.27),(.46,.60,.32),(.56,.70,.38)],thumb=(.08,.0,.14,.16),spread=.025))      # loose, frightened, the back of the hand towards his own eyes
RUNZ=(.55,.60,-.56)
class Daniel:
    def __init__(s):
        os.chdir(CAR); s.d=B6.Driver(); os.chdir(_cw); b=fig.Body(); s.hv,hf=b.head(); s.head=S6.meshobj('D_head',hf,len(s.hv),simple('d_hair',(.02,.015,.012),.8)); s.head.visible_camera=False; s.shoes()
        s.d.jo.pass_index=10; s.d.ho[-1].pass_index=11; s.d.ho[1].pass_index=12; s.sh[-1].pass_index=13; s.sh[1].pass_index=14
    def shoes(s):
        o=raw('689c29ec')[0]; P=pts(o); k=.305/(P[:,1].max()-P[:,1].min())/1.0; import bmesh; s.sh={}
        for g in (-1,1):
            q=o.copy(); q.data=o.data.copy(); q.name='D_shoe%d'%g; link(q,'people'); bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if (f.calc_center_median().x>0)!=(g>0)],context='FACES'); bm.to_mesh(q.data); bm.free(); p=pts(q); up=p[p[:,2]>p[:,2].max()*.8].mean(0); c=(p.min(0)+p.max(0))/2; hy=up[1]; fw=1. if (p[:,1].max()-hy)>(hy-p[:,1].min()) else -1.; T=M4.Rotation(0. if fw>0 else pi,4,'Z')@M4.Scale(k,4)@M4.Translation((-c[0],-hy,-p[:,2].min())); q.data.transform(T); q.data.transform(M4.Translation((0,.0,-A.ANK))); r=pts(q); s.sh[g]=q; print('shoe',g,r.min(0).round(3),r.max(0).round(3))
        bpy.data.objects.remove(o); m=s.sh[1].data.materials[0]; t,b=nodes(m); b.inputs['Roughness'].default_value=.35
    def hands(s,t,T):
        """where both hands are, in the world; e: where the elbow points"""
        sh=T['sh']; R=Zr(T['h']); W=lambda x:sh+R@np.array(x,float); ph=2*pi*A.phase(t); j=lambda a,f,q:a*np.array([A.noise(t,f,q),A.noise(t,f*1.1,q+3),A.noise(t,f*.9,q+6)])
        if t<0.: return s.seat(t,T)
        def run(sd):
            def f(t):
                q=math.sin(ph+(0 if sd>0 else pi)+.35); a=.08+.80*q; e=1.72+.26*q; up=np.array([0,math.sin(a),-math.cos(a)]); fo=np.array([-sd*(.20+.22*max(0,q)),math.sin(a+e),-math.cos(a+e)]); fo/=np.linalg.norm(fo); p=np.array([sd*.215,.0,-.03])+.285*up+.255*fo+np.array([sd*.02,0,.012*math.sin(2*ph)]); y=fo; z=nz(np.array([-sd*RUNZ[0],RUNZ[1],RUNZ[2]])); return dict(p=W(p),y=R@y,z=R@z,f=RUNH,e=R@np.array([sd*.35,-.6,-.75]))
            return f
        door=lambda q:(lambda H,a:H+rot((0,0,1),-rad(a))@(np.array(q,float)-H))(np.array([-.80,.80,0.]),A.dooropen(t))
        L=[(0,0,lambda t:dict(B6.wheel(-1,-66),e=(-.45,-.25,-.85))),
           (A.GRAB+.05,.18,lambda t:dict(p=(-.52,.28,1.00),y=(.25,.55,.8),z=(.2,.9,-.35),f='open',e=(-.6,-.1,-.8))),
           (A.HANDLE,.26,lambda t:dict(p=door((-.655,.300,.885)),y=(-.35,.93,.02),z=(-.93,-.35,-.05),f=mixf('rest','grip',ease(t,A.HANDLE+.16,.12)),e=(-.3,-.5,-.8))),
           (A.DOOR+.02,.22,lambda t:dict(p=door((-.69,.330,.905)),y=(-.75,.60,.28),z=(-.75,.10,-.1),f='open',e=(.1,-.6,-.8))),
           (A.OUT+.22,.30,lambda t:dict(p=(-2.24,.66,.055),y=(-.35,.93,.02),z=(.0,.02,-1.),f='open',e=(-.8,-.2,.3))),
           (A.FALL+.26,.42,run(-1))]
        Rr=[(0,0,lambda t:dict(p=np.array([.02,.17,.90])+j(.006,3.,2)+[-.01*ease(t,.2,.15),.02*ease(t,.2,.15),.035*ease(t,.2,.15)-.03*ease(t,.5,.4)],y=(-.22,.55,.80),z=(.10,.86,-.45),f='open',e=(.75,-.2,-.7))),
            (A.GRAB+.14,.17,lambda t:dict(p=sh+np.array([.205,.262,-.045])+j(.008,5.,4),y=(-.24,-.90,.36),z=(-.05,-.38,-.92),f=mixf('rest','grip',.30),e=(.6,.3,-.8))),
            (A.HANDLE+.18,.20,lambda t:dict(p=sh+np.array([.215,.225,-.045])+j(.014,6.,5),y=(-.42,-.72,.52),z=(-.10,-.55,-.83),f=mixf('rest','grip',.5),e=(.6,.3,-.8))),
            (A.DOOR+.12,.24,lambda t:dict(p=(-.54,.52,.985),y=(-.25,.85,.45),z=(.1,.5,-.85),f='grip',e=(.6,-.3,-.7))),
            (A.OUT+.34,.30,lambda t:dict(p=(-1.84,.70,.055),y=(.05,1.,.02),z=(.0,.02,-1.),f='open',e=(.8,-.2,.3))),
            (A.FALL+.44,.42,run(1))]
        if t>12.8:
            b=lambda p,y,z,f,e:(lambda t:dict(p=W(np.array(p)+[0,0,.006*math.sin(2*pi*A.pantp(t))])+j(.004,.7,3),y=R@np.array(y,float),z=R@np.array(z,float),f=f,e=R@np.array(e,float)))
            kn=lambda sd:(lambda t:dict(p=T['pel']+R@np.array([sd*.15,.36,-.17]),y=R@np.array([-sd*.25,.75,-.55]),z=R@np.array([0,-.45,-.88]),f='rest',e=R@np.array([sd*.7,-.3,.0])))
            hg=lambda sd:b((sd*.27,.07,-.555),(-sd*.10,.18,-.97),(-sd*.95,.05,.05),'rest',(sd*.3,-.8,-.3))
            L=[L[-1],(15.02,.30,kn(-1)),(16.0,.5,hg(-1)),(24.0,.7,b((-.20,.30,-.34),(.30,.80,.45),(.35,-.25,.88),RUNH,(-.6,-.3,-.7))),(26.4,.7,hg(-1))]
            Rr=[Rr[-1],(15.08,.30,kn(1)),(16.0,.42,b((.10,.44,.215),(-.50,.10,.86),(-.10,.98,-.12),'open',(.7,-.1,-.7))),(18.15,.85,hg(1)),(AWAY_+.12,.50,b((.155,.555,.045),(-.10,.93,.30),(-.78,.18,-.55),'open',(.55,-.2,-.8))),(25.6,1.0,hg(1)),(A.MYC-.25,.55,b((.215,.52,-.055),(-.16,.97,.16),(-.35,.10,-.93),'point',(.6,-.2,-.75))),(A.MYC+1.25,.8,hg(1))]
        return blendseq(t,L),blendseq(t,Rr)
    def seat(s,t,T):
        """in the seat: he never holds the wheel for long; the postures are those of the first half"""
        OA=A.OA; import hand6; o=[]; j=lambda a,f,q:a*np.array([A.noise(t,f,q),A.noise(t,f*1.1,q+3),A.noise(t,f*.9,q+6)])
        ex=dict(guard=OA.H((-.10,.36,1.12),(-.42,.12,.90),(-.15,.96,-.10),'open',(.7,-.1,-.7)),guard2=OA.H((-.02,.27,.98),(-.25,.45,.84),(-.05,.90,-.42),'open',(.75,-.2,-.7)))
        for side,K in ((-1,A.LKP),(1,A.RKP)):
            def g(n):
                if n=='test':
                    q=s.hands(0.,A.torso(0.))[0 if side<0 else 1]; return dict(p=q['p'],y=q['y'],z=q['z'],f=q['f'],e=q['e'])
                return ex[n] if n in ex else (OA.RP if side>0 else OA.LP)[n]
            for (a,x),(b,y) in zip(K,K[1:]):
                if t<=b: break
            if t+A.X0<A.SW+A.X0-.1 and False: pass
            p,q=g(x),g(y); u=float(OA.mj((t-a)/(b-a)))
            if x==y: h=dict(p=p['p'].copy(),y=p['y'],z=p['z'],f=p['f'],e=p['e'])
            else: G=OA.slerp(OA.frm(p),OA.frm(q),u); d=np.linalg.norm(q['p']-p['p']); fu=float(OA.mj((t-a)/(b-a)*1.25)); h=dict(p=p['p']*(1-u)+q['p']*u+np.array([0,-.10*d,.16*d])*math.sin(pi*u)*(1 if d>.12 else 0),y=G[:,1],z=G[:,2],f=p['f']*(1-fu)+q['f']*fu,e=p['e']*(1-u)+q['e']*u)
            f=A.fearp(t); free=(x not in('w','wl','wt','low','wi','lk1','test') and y not in('w','wl','wt','low','wi','lk1','test')); h['p']=h['p']+(j(.0045,.6,side+2)+j(.0030*f,4.2,side+5) if free else j(.0012*f,5.,side+5)); h['f']=h['f']+.05*np.r_[np.repeat([A.noise(t,.5,i+side) for i in range(4)],3),np.zeros(5)]*(1 if free else .4); o.append(h)
        if t<=A.SW+.02:                                                                    # during the change from the first half: exactly its hands
            for i,side in ((0,-1),(1,1)):
                q=OA.hand(side,t+A.X0)
                if q: o[i]=dict(p=q['p'],y=q['y'],z=q['z'],f=q['f'],e=q['e'])
        elif t<A.SW+.5:
            k=ease(t,A.SW+.02,.45)
            for i,side in ((0,-1),(1,1)): q=OA.hand(side,t+A.X0); o[i]={n:np.array(q[n],float)*(1-k)+np.array(o[i][n],float)*k for n in ('p','y','z','f','e')}
        return o[0],o[1]
    def set(s,t):
        T=A.torso(t); L,R=s.hands(t,T); h=T['h']; s.d.set(L,R,shoulder=tuple(T['sh']),recline=T['L'],twist=-rad(h),roll=T['roll']); r=A.runk(t); ph=A.phase(t); st=lerpk(t,[(0,0,(1.61,1.58,.80,.92)),(A.OUT,.45,(1.25,1.05,.35,.15)),(A.FALL-.2,.3,(1.55,.75,-.35,-.75)),(A.UP+.05,.35,(1.3,.2,.1,-.6)),(14.4,.9,(.10,-.10,.0,-.16)),(15.2,.55,(.62,.42,-.22,-.42)),(15.95,.75,(.07,-.05,.02,-.10))]); a=[A.leg(ph),A.leg(ph+.5)]; th=[(1-r)*st[i]+r*a[i][0] for i in (0,1)]; sk=[(1-r)*st[2+i]+r*a[i][1] for i in (0,1)]; ft=[(1-r)*(-.05 if t<A.OUT else -.5*(1-ease(t,14.4,.9)))+r*a[i][2] for i in (0,1)]; ou=.012*r+(1-r)*.10; s.d.legs((ou,ou*1.2),tuple(th),tuple(sk)); M=Zr(T['hb']); B6.put(s.d.jo,(s.d.lv-[0,0,.90])@FL.T@M.T+T['pel']); s.foot={}
        for i,g in enumerate((-1,1)):
            sd=math.sin(ou)*A.LT*1.8; q=np.array([g*(.105+sd),A.LT*math.sin(th[i])+(A.LS-.02)*math.sin(sk[i]),-A.LT*math.cos(th[i])-(A.LS-.02)*math.cos(sk[i])]); P=T['pel']+M@q; Rf=M@rot((1,0,0),ft[i]); s.foot[g]=P; s.sh[g].matrix_world=mat4(Rf@rot((0,0,1),-g*.10),P)
        E=A.eye(t); hv=(s.hv-[0,-.075,1.66])@FL.T; g=A.gaze(t); Rh=Zr(np.clip((g[0]-h+180)%360-180,-80,80)+h)@rot((1,0,0),rad(g[1]*.6)); S6.put(s.head,hv@Rh.T+E); return T
def mat4(R,p): m=np.eye(4); m[:3,:3]=R; m[:3,3]=p; return M4(m.tolist())
def mixf(a,b,k): return fing(a)*(1-k)+fing(b)*k
class Legs:
    """trousers and shoes cut from the body, bent at hip, knee and ankle"""
    def __init__(s):
        b=fig.Body(); s.v,s.f=b.part((b.V[:,2]<1.05)&(np.abs(b.V[:,0])<.33)); s.v=s.v.copy(); ax=np.where(s.v[:,0]>0,1,-1); hx=.105; kx=.125; z=s.v[:,2]; cx=ax*np.interp(z,[0,.10,.50,.92],[.135,.13,kx,hx]); cy=np.interp(z,[.1,.5,.92],[.03,.01,.0]); k=np.interp(z,[0,.09,.14,.5,.9,1.05],[1.10,1.10,1.55,1.30,1.10,1.06]); s.v[:,0]=cx+(s.v[:,0]-cx)*k; s.v[:,1]=np.where(z<.11,s.v[:,1]*1.08,cy+(s.v[:,1]-cy)*k); s.v[:,0]+=.004*np.sin(z*70+ax); s.g=ax
    def pose(s,hip,knee,ank):
        """angles for (left,right): hip forward +, knee bends back +"""
        X=s.v.copy()
        for q,g in enumerate((-1,1)):
            m=s.g==g; v=s.v[m]; H=np.array([g*.105,.0,.93]); K=np.array([g*.125,.01,.50]); A=np.array([g*.13,.03,.09]); z=v[:,2]; wh=sm(-z,-.98,-.80)[:,None]; wk=sm(-z,-.56,-.44)[:,None]; wa=sm(-z,-.13,-.07)[:,None]; Rh,Rk,Ra=rot((1,0,0),hip[q]),rot((1,0,0),-knee[q]),rot((1,0,0),ank[q])          # he looks towards -y: a positive turn about x brings the leg forward
            p=v*(1-wa)+((v-A)@Ra.T+A)*wa; p=p*(1-wk)+((p-K)@Rk.T+K)*wk; p=p*(1-wh)+((p-H)@Rh.T+H)*wh; X[m]=p
        return X
def welded(o):
    """sew the open seams of a garment once and for all, so nothing has to be done again for every picture"""
    for m in list(o.modifiers):
        if m.type=='WELD': o.modifiers.remove(m)
def seam(V,F):
    _,i,k=np.unique(np.round(V,4),axis=0,return_index=True,return_inverse=True); k=k.reshape(-1); f=k[F]; ok=(f[:,0]!=f[:,1])&(f[:,1]!=f[:,2])&(f[:,0]!=f[:,2]); return i,f[ok]
class Sewn:
    """put() for a sewn mesh"""
    def __init__(s,n,V,F,m,like=None): s.i,f=seam(V,F); s.o=S6.meshobj(n,f,len(s.i),m)
    def put(s,X): S6.put(s.o,X[s.i])
class Figure:
    """coat, hands, head and legs that can be put anywhere: pelvis, heading (which way he faces, degrees to the right of ahead), lean, targets of the hands in the world"""
    def pose(s,pel,face,lean,hands,elb,head=(0,0,0),side=0.,twist=0.,palm={},grip={}):
        yaw=rad(180-face); Ry=rot((0,0,1),yaw); c=s.c; root=np.array(pel,float)-Ry@c.hip; loc={g:Ry.T@(np.array(p,float)-root) for g,p in hands.items()}; tg=dict(loc)
        for _ in range(4):
            V_,H=c.pose(root=root,yaw=yaw,lean=lean,side=side,twist=twist,hand=tg,elb=elb,head=head); er={g:Ry.T@(np.array(hands[g],float)-H[g][0]) for g in tg}; tg={g:tg[g]+rot((1,0,0),-lean)@er[g] for g in tg}
        V_,H=c.pose(root=root,yaw=yaw,lean=lean,side=side,twist=twist,hand=tg,elb=elb,head=head); s.oo.put(V_); S6.put(s.h,(s.hv-[0,0,1.50])@c.HR.T+c.HN+c.HR@np.array([0,0,-.035])); s.H=H; s.Ry=Ry
        if hasattr(s,'t'): S6.put(s.t,(s.tv-[0,0,1.50])@c.HR.T+c.HN+c.HR@np.array([0,0,-.03]))
        for g,(v,o) in s.hd.items():
            P,R=H[g]; f=R@np.array([0,0,-1.]); R=fig.grip(f,palm=np.array(palm[g],float),g=g) if g in palm else R; a,r=grip.get(g,(.8,.05)); q=fig.curl(v*1.02,.078,a,r,g); S6.put(o,q@R.T+P-R@np.array([0,0,-.015])); s.H[g]=(P,R)
        return H
    def legs(s,pel,face,hip,knee,ank):
        X=s.l.pose(hip,knee,ank); S6.put(s.p,(X-[0,.0,.93])@rot((0,0,1),rad(180-face)).T+np.array(pel,float))
class Bat(Figure):
    """the driver of the truck: wet hooded coat, flashlight in the left hand, a bat full of nails in the right"""
    def __init__(s):
        s.c=fig.Coat(); b=fig.Body(); s.oo=Sewn('M_coat',s.c.V,s.c.F,S6.wetcoat('wet',(.030,.031,.030),.40,.8)); s.o=s.oo.o; s.hv,hf=b.head(); s.h=S6.meshobj('M_head',hf,len(s.hv),simple('m_skin',(.0075,.0075,.008),.85)); s.l=Legs(); s.p=S6.meshobj('M_legs',s.l.f,len(s.l.v),simple('m_tr',(.020,.021,.026),.6)); gl=S6.wetcoat('m_glove',(.030,.026,.020),.5,.35); s.hd={g:(lambda q:(q[0],S6.meshobj('M_hand%d'%g,q[1],len(q[0]),gl)))(b.hand(g)) for g in (-1,1)}
        M=raw('289a9b11'); k=.92/1153.; nl=[o for o in M if 'Nail' in o.name][0]; 
        for i,(dz,an,sc) in enumerate(((-150.,.55,.94),)): q=nl.copy(); q.data=nl.data.copy(); q.data.transform(M4.Translation((0,0,dz))@M4.Rotation(an,4,'Z')@M4.Diagonal((sc*1.12,sc*1.12,1,1))); link(q,'people'); M.append(q)
        nl.data.transform(M4.Diagonal((1.12,1.12,1,1))); s.bat=M
        for o in M: o.data.transform(M4.Scale(k,4)@M4.Translation((0,0,567.4-90.))); o.name='M_bat '+o.name                                              # held a hand's breadth above the knob; it points up
        bpy.ops.mesh.primitive_cylinder_add(radius=.019,depth=.17,vertices=28); s.tor=bpy.context.object; s.tor.name='M_torch'; s.tor.data.transform(M4.Translation((0,0,.03))); s.tor.data.materials.append(simple('torchm',(.02,.02,.02),.3,.4)); bpy.ops.mesh.primitive_cylinder_add(radius=.021,depth=.006,vertices=28); s.lens=bpy.context.object; s.lens.name='M_lens'; s.lens.data.transform(M4.Translation((0,0,.118))); m=bpy.data.materials.new('lens'); m.use_nodes=True; tr=m.node_tree; tr.nodes.clear(); e=tr.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=60.; e.inputs[0].default_value=(1,.97,.92,1); u=tr.nodes.new('ShaderNodeOutputMaterial'); tr.links.new(e.outputs[0],u.inputs[0]); m.cycles.emission_sampling='NONE'; s.lens.data.materials.append(m); s.lens.lightgroup='torch'; s.la=bpy.data.objects['torch']
    def local(s,pel,face,q): f=rad(face); return np.array([pel[0],pel[1],0.])+q[0]*np.array([math.cos(f),-math.sin(f),0])+q[1]*np.array([math.sin(f),math.cos(f),0])+np.array([0,0,q[2]])          # his own right, ahead, height
    def kneel(s,t,hk,up=0.):
        """on his knees on the bonnet, bent to the glass (the posture the test starts with); hk: the bat comes down on the glass, up: lifted for the blow"""
        j=lambda a,f,q:a*np.array([A.noise(t,f,q),A.noise(t,f*1.1,q+3),A.noise(t,f*.9,q+6)]); Rw=np.array([-.26,1.60,1.66])+j(.012,2.2,1); Lw=np.array([.40,1.34,1.36])+j(.006,2.,2); Rw=Rw+up*np.array([-.06,.28,.24]); Rw=Rw*(1-hk)+hk*np.array([-.30,1.42,1.545]); bd=nz(nz(np.array([-.50,.10,.80])+up*np.array([.2,.75,.0])+.06*np.array([A.noise(t,2.,7),A.noise(t,1.7,8),0]))*(1-hk)+hk*nz(np.array([.29,-.645,-.335])))
        return dict(pel=np.array([.10,2.20,.92]),face=180.,lean=1.02-.16*up+.05*A.noise(t,.8,3),rh=Rw,lh=Lw,bd=bd,hip=np.array([1.72,1.62]),kn=np.array([2.42,2.36]),an=np.array([-.6,-.6]),er=np.array([-.7,.1,-.2]),el=np.array([.6,.2,-.6]),hd=-.62)
    def walk(s,x,y,face,v,ph,t,drag=1.,up=0.):
        """on foot. drag 1: the bat hangs down and its nails scrape over the road; up 1: it lies on his shoulder, ready"""
        G_,low=A.gait(ph,v); r=float(A.ss((v-2.7)/1.2)); w=2*pi*ph; pel=np.array([x,y,low+.02]); L_=lambda *q:s.local(pel,face,q); sw=math.sin(w)*min(1,v/1.5)
        hz=.845+.012*math.cos(2*w)*min(1,v); rh=L_(.315,-.03-.05*sw,hz)*(1-up)+up*L_(.33,.13+.03*sw*r,1.36+.02*math.cos(2*w)*min(1,v)); lh=L_(-.25,.33+.05*sw*(1+r),1.13+.02*r)
        dz=max(.05,rh[2]-.085-.020); h=math.sqrt(max(.03,.848**2-min(dz,.80)**2)); f=rad(face); bk=-np.array([math.sin(f),math.cos(f),0]); rt=np.array([math.cos(f),-math.sin(f),0]); sc=.10*A.noise(t,1.3,2)+.05*A.noise(t,3.7,4); d0=nz(h*nz(bk+rt*(.18+sc))-np.array([0,0,min(dz,.80)-.010*abs(A.noise(t,9.,3))*min(1,v)])); d1=nz(bk*.62+rt*.12+np.array([0,0,.74])); k=up*up*(3-2*up); dm=rt*.9*math.sin(pi*k); bd=nz(d0*(1-k)+d1*k+dm)
        return dict(pel=pel,face=face,lean=.09+.20*r,rh=rh,lh=lh,bd=bd,hip=np.array([g[0] for g in G_]),kn=np.array([g[1] for g in G_]),an=np.array([g[2] for g in G_]),er=np.array([-.6,.4,-.6]),el=np.array([.5,.4,-.7]),hd=-.05)
    def mixs(s,a,b,k): return {n:(a[n]*(1-k)+b[n]*k if n!='bd' else nz(a[n]*(1-k)+b[n]*k)) for n in a}
    def before(s,t):
        j=lambda a,f,q:a*np.array([A.noise(t,f,q),A.noise(t,f*1.1,q+3),A.noise(t,f*.9,q+6)]); y=A.my(t); x=A.mx(y); v=A.mv(t); face=math.degrees(math.atan2(A.mx(y-.6)-A.mx(y+.6),-1.2))%360; E=A.eye(t); car=np.array([-.12,-.75,1.05]); up=ease(t,A.f_(88.2),1.1)
        road=np.array([x,y,0.])+np.array([.5*math.sin(t*.9)+.25*math.sin(t*2.1),-6.5+.6*math.sin(t*.7),0.]); lk=max(ease(t,A.f_(61.6),.5)*(1-ease(t,A.f_(63.4),.6)),ease(t,A.f_(72.2),.5)*(1-ease(t,A.f_(74.0),.6)),ease(t,A.STARE-.12,.45)); aim=road*(1-lk)+lk*(E+[0,0,-.05])
        k=ease(t,A.f_(86.9),.5)*(1-ease(t,A.f_(88.0),.5))+ease(t,A.f_(89.6),.5)*(1-ease(t,A.f_(91.0),.4)); aim=aim*(1-k)+k*car                             # his light goes past Daniel to the seat behind him
        if t<A.LEAP:
            S=s.walk(x,y,face,v,A.mp(t),t,1.,up); st=ease(t,A.STAND-.2,.5)*(1-ease(t,A.RUSH-.1,.3)); S['lean']+=st*(.05+.05*math.sin(t*1.9)*.5+.05*ease(t,A.f_(86.9),.6)); S['lh']=S['lh']+st*(np.array([.02,-.10,.30])+j(.008,1.2,2)); S['hd']-=st*.05; S['side']=.10*(1-up)+st*.16*(ease(t,A.f_(86.6),.7)-ease(t,A.f_(88.4),.8)); return S,aim
        q=np.clip((t-A.LEAP)/(A.SLAM1-A.LEAP),0,1); S0=s.walk(A.mx(3.05),3.05,face,6.2,A.mp(A.LEAP),t,1.,1.); S0['pel'][2]=.98
        hk=ease(t,A.BLOW1-.22,.22)**2*(1-ease(t,A.BLOW1+.42,.45)); u=ease(t,A.BLOW1-.95,.50)*(1-ease(t,A.BLOW1-.20,.18)); u=max(u,.35*ease(t,-1.3,.7)*(1-ease(t,-.45,.45))); S1=s.kneel(t,hk,u)
        fl=dict(S1,rh=np.array([-.34,1.70,1.17]),lh=np.array([.46,1.62,1.13]),bd=nz(np.array([.18,-.93,-.12])),lean=1.18); g=ease(t,A.SLAM1+.42,.75); S1=s.mixs(fl,S1,g)                     # he lands on hands and knees, the bat hits the metal
        k=float(q*q*(3-2*q)); S=s.mixs(S0,S1,k); S['pel']=S['pel']+np.array([0,0,.26*4*q*(1-q)]); S['side']=0.; b=ease(t,A.SLAM1+.3,.5); p=ease(t,A.f_(96.7),.5)*(1-ease(t,A.f_(98.6),.4)); return S,E*(1-p)+p*car
    def after(s,t):
        j=lambda a,f,q:a*np.array([A.noise(t,f,q),A.noise(t,f*1.1,q+3),A.noise(t,f*.9,q+6)]); y=A.m2y(t); X=lambda q:-3.3+(A.MEND[0]+3.3)*float(A.ss((q-34)/(A.MEND[1]-34))); x=X(y); v=A.m2v(t); face=math.degrees(math.atan2(X(y+.5)-X(y-.5),1.)); st=ease(t,27.0,.9); D=A.eye(t); to=math.degrees(math.atan2(D[0]-x,D[1]-y)); face=face*(1-st)+to*st
        S=s.walk(x,y,face,v,A.m2p(t),t,1.,0.); pt=math.sin(2*pi*1.05*t); S['lean']+=st*(.16+.035*pt-.10*ease(t,A.SAW+1.6,.6)); S['rh']=S['rh']+(1-st)*np.array([0,0,.12]); w=ease(t,A.SAW+1.9,.5)*(1-ease(t,31.2,.6)); S['lh']=S['lh']*(1-w)+w*s.local(S['pel'],face,(-.30,.50,1.34))+st*j(.007,1.3,2); S['side']=.05; S['hd']=-.10*st
        bk=nz(S['bd']*[1,1,0]); S['bd']=nz(S['bd']+(1-st)*np.array([0,0,.35])); aim=np.array([D[0],D[1]-1.2,0.])*(1-st)+st*np.array([x*.45+D[0]*.55,y*.45+D[1]*.55,.0]); north=np.array([-2.,80.,1.2]); aim=aim*(1-w)+w*(S['lh']+(north-S['lh'])*.05); return S,aim
    def set(s,t):
        sk=(.10,.062,.045,1.) if t>20 else (.0075,.0075,.008,1.); b=nodes(bpy.data.materials['m_skin'])[1].inputs['Base Color']
        if tuple(b.default_value)!=sk: b.default_value=sk
        if 0.<=t<20.: return s.test(t)
        if t<A.LAMP-.5: s.show(False); s.lenspos=np.array([0,0,-9.]); s.aim=np.array([0,-1.,0]); s.la.matrix_world=M4.Translation((0,0,-9.)); bpy.data.objects['spill'].hide_render=True; return
        S,aim=s.before(t) if t<0 else s.after(t); s.show(True)
        s.pose(S['pel'],S['face'],S['lean'],{1:S['lh'],-1:S['rh']},{1:tuple(S['el']),-1:tuple(S['er'])},head=(S['hd'],0.,0.),side=S.get('side',0.)); s.legs(S['pel'],S['face'],tuple(S['hip']),tuple(S['kn']),tuple(S['an'])); s.things(t,S['bd'],aim); bpy.data.objects['spill'].hide_render=not(A.SLAM1<t<0)
    def things(s,t,bd,aim):
        P,R=s.H[-1]; c=P+R@np.array([0,0,-.085]); T_=M4.Translation(V(c.tolist()))@V(bd.tolist()).to_track_quat('Z','Y').to_matrix().to_4x4()
        for o in s.bat: o.matrix_world=T_
        P,R=s.H[1]; c=P+R@np.array([0,0,-.085]); d=nz(aim-c); T_=M4.Translation(V(c.tolist()))@V(d.tolist()).to_track_quat('Z','Y').to_matrix().to_4x4(); s.tor.matrix_world=T_; s.lens.matrix_world=T_; s.la.matrix_world=M4.Translation(V((c+d*.13).tolist()))@V(d.tolist()).to_track_quat('-Z','Y').to_matrix().to_4x4(); s.lenspos=c+d*.12; s.aim=d
        if np.linalg.norm(s.lenspos-A.eye(t))>4.: s.lens.hide_render=True                      # far away the lamp itself is drawn as a point of light
    def test(s,t):
        j=lambda a,f,q:a*np.array([A.noise(t,f,q),A.noise(t,f*1.1,q+3),A.noise(t,f*.9,q+6)]); E=np.array([-.37,-.05,1.12])
        if t<A.OUT+.35 or t<LOOK1-.55:
            k=ease(t,A.OUT+.25,.55)                                                       # first bent to the glass, then upright on his knees, turned to Daniel, showing him where to run
            face=180*(1-k)+k*-92; pel=np.array([.10,2.20,.92])*(1-k)+k*np.array([.05,1.80,1.42]); hit=max(math.exp(-((t-.30)/.10)**2),0); lean_=1.02*(1-k)+.10*k+.05*A.noise(t,.8,3)+.07*ease(t,A.MIR-.2,.3)*(1-k); hip=((1.72,1.62) if k<.5 else (1.0,1.0)); hip=tuple(np.array([1.72,1.62])*(1-k)+k*np.array([.95,.90])); kn=tuple(np.array([2.42,2.36])*(1-k)+k*np.array([1.95,1.9])); w=.5+.5*math.sin(2*pi*2.1*t); 
            Rw=np.array([-.26,1.60,1.66])+j(.012,2.2,1); Lw=np.array([.40,1.34,1.36])+j(.006,2.,2); R2=np.array([-.12,2.36,1.80])+j(.02,2.5,3)+np.array([0,.10,.05])*w; L2=np.array([-.42,1.75,1.62])+j(.008,2.,4)
            hk=ease(t,.06,A.HIT-.06)**2*(1-ease(t,1.02,.35)); Rw=Rw*(1-hk)+hk*(np.array([-.30,1.42,1.545])+[0,0,-.02*ease(t,A.HIT+.1,.5)]+.012*math.exp(-max(0,t-A.HIT)/.08)*np.array([0,1.,1.])*(t>A.HIT)); d1=nz(nz(np.array([-.50,.10,.80])+.06*np.array([A.noise(t,2.,7),A.noise(t,1.7,8),0]))*(1-hk)+hk*nz(np.array([.29,-.645,-.335]))); rh=Rw*(1-k)+R2*k; lh=Lw*(1-k)+L2*k; d2=nz(np.array([-.10,.96,.10+.35*w])); bd=nz(d1*(1-k)+d2*k); aim=E*(1-k)+k*A.eye(t)+np.array([.0,0,-.25])*k; g_=(1,-1)                         # which garment side holds what: he faces us, so his right hand is on our left
            s.show(True); s.pose(pel,face,lean_,{-1 if k<2 else 1:rh,1:lh} if False else {1:lh,-1:rh},{1:(.6,.2,-.6),-1:(-.7,.1,-.2)},head=(-.62*(1-k),0.,0.)); s.legs(pel,face,hip,kn,(-.6,-.6))
        else:
            w=ease(t,6.36,.34)*(1-ease(t,A.BANG-.13,.12)); b=ease(t,A.BANG-.13,.13)*(1-ease(t,A.BANG+.2,.4)); k2=ease(t,A.LIGHTS-.1,.8); pel=np.array([1.42+.9*k2,1.55+.5*k2,.96]); face=-128; lean_=.16+.10*b-.08*w; rh=np.array([1.26,1.52,1.72])+j(.012,1.8,1)+np.array([.12,.12,.16])*w+np.array([-.42,-.28,-.30])*b+[.9*k2,.5*k2,0]; lh=np.array([1.00,1.28,1.36])+j(.006,2.,2)+[.9*k2,.5*k2,0]; bd=nz(np.array([.25,.30,.92])*(1-b)+b*np.array([-.85,-.50,-.05])+np.array([.3,.3,0])*w); aim=np.array([-.32,-.35,1.05]); s.show(True); s.pose(pel,face,lean_,{1:lh,-1:rh},{1:(.6,.2,-.6),-1:(-.7,.1,-.3)}); s.legs(pel,face,(.20,-.10),(.20,.12),(.0,-.22))
        # the things in his hands
        P,R=s.H[-1]; c=P+R@np.array([0,0,-.085]); T_=M4.Translation(V(c.tolist()))@V(bd.tolist()).to_track_quat('Z','Y').to_matrix().to_4x4()
        for o in s.bat: o.matrix_world=T_
        P,R=s.H[1]; c=P+R@np.array([0,0,-.085]); d=nz(aim-c); T_=M4.Translation(V(c.tolist()))@V(d.tolist()).to_track_quat('Z','Y').to_matrix().to_4x4(); s.tor.matrix_world=T_; s.lens.matrix_world=T_; s.la.matrix_world=M4.Translation(V((c+d*.13).tolist()))@V(d.tolist()).to_track_quat('-Z','Y').to_matrix().to_4x4(); bpy.data.objects['spill'].hide_render=t>A.LOOK1-.55; s.lenspos=c+d*.12; s.aim=d
    def show(s,on):
        for o in [s.o,s.h,s.p,s.tor,s.lens,*s.bat,*[q[1] for q in s.hd.values()]]: o.hide_render=not on
LOOK1=A.LOOK1
LOOKD=lambda t:ease(t,20.9,1.2)*(1-ease(t,A.AWAY-.25,.5))
class Dark(Figure):
    """never more than a shape: plain dark clothes, a cap, black gloves"""
    def __init__(s):
        os.chdir(CAR); q=S6.Sitter(); os.chdir(_cw); s.c,s.h,s.hv,s.t,s.tv=q.c,q.h,q.hv,q.t,q.tv; s.oo=Sewn('K_coat',s.c.V,s.c.F,simple('k_cloth',(.0045,.0045,.005),1.,0.,0.)); s.o=s.oo.o; q.h.data.materials.clear(); q.h.data.materials.append(simple('k_face',(.0125,.0100,.0085),.62,0.,0.)); q.t.data.materials.clear(); q.t.data.materials.append(simple('k_cap',(.0045,.0045,.005),1.,0.,0.)); bpy.data.objects.remove(q.o); b=fig.Body(); gl=S6.wetcoat('d_glove',(.012,.012,.013),.38,.4); s.hd={}; m=simple('k_leather',(.0045,.0045,.005),.50,0.,.0); tr,bs=nodes(m); bs.inputs['Specular IOR Level'].default_value=.20; n=tr.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=260.; n.inputs['Detail'].default_value=5.; co=tr.nodes.new('ShaderNodeTexCoord'); tr.links.new(co.outputs['Object'],n.inputs['Vector']); bu=tr.nodes.new('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0012; bu.inputs['Strength'].default_value=.5; tr.links.new(n.outputs[0],bu.inputs['Height']); tr.links.new(bu.outputs[0],bs.inputs['Normal']); s.hh={g:H6.Hand(-g) for g in (-1,1)}; s.hr={g:B6.meshobj('K_hand%d'%g,s.hh[g].pose(**H6.P['grip']),s.hh[g].f,m,s.hh[g].uv,1) for g in (-1,1)}; s.hr[-1].pass_index=0
    def glove(s,g,y,z,k,p=None):
        P,R=s.H[g]; p=P if p is None else p; y=nz(y); z=np.array(z,float); z=nz(z-y*(z@y)); M=np.stack([np.cross(y,z),y,z],1); fd=nz(R@np.array([0,0,-1.])); f=M.T@fd; th=math.acos(max(-1,min(1,f[1]))); ax=np.cross([0,1.,0],f); B=np.eye(3) if np.linalg.norm(ax)<1e-5 else rot(ax,th*.8); v=s.hh[g].pose(curl=k[:12].reshape(4,3),thumb=k[12:16],spread=k[16],B=B)*1.07; B6.put(s.hr[g],v@M.T+p)
    def set(s,t):
        j=lambda a,f,q:a*np.array([A.noise(t,f,q),A.noise(t,f*1.1,q+3),A.noise(t,f*.9,q+6)])
        if t<4.9:
            r=.64*ease(t,A.MIR+.02,.42)+.36*ease(t,A.GRAB-.10,.22); g=ease(t,A.GRAB-.16,.20); rel=ease(t,A.DOOR+.12,.25); fo=ease(t,A.DOOR+.2,.5); pel=np.array([-.16-.08*(1-r),-.86+.10*r+.14*g+.10*fo,.62-.52*(1-r)]); lean_=.10+.22*r+.30*g+.12*fo; side=-.35*(1-r); E=A.eye(t); sh=A.torso(t)['sh']; cl=sh+np.array([.150,.000,.066]); rest=np.array([.10,-.50,.62]); up=np.array([-.02,-.26,1.12]); rt=rest*(1-r)+r*up; rt=rt*(1-g)+cl*g; rt=rt*(1-rel)+rel*np.array([-.45,.10,1.06]); lf=np.array([-.45,-.45,.70])*(1-r)+r*np.array([-.60,-.24,1.0]); s.pose(pel,0.,lean_,{-1:rt,1:lf},{-1:(-.8,.35,-.35),1:(.8,.35,-.35)},head=(-.10-.25*g,-.10,0),side=side); y=np.array([-.10,.75,.65])*(1-g)+g*np.array([-.38,.90,-.16]); y=y*(1-rel)+rel*np.array([-.3,.9,.3]); z=np.array([0,-.3,-.95])*(1-g)+g*np.array([-.10,-.20,-.97]); s.glove(-1,y,z,fing('rest')*(1-g)+g*GLV*(1+.10*A.noise(t,4.,3))); s.glove(1,(0,.8,.3),(0,-.3,-.95),fing('rest'))
        else:
            k=ease(t,5.55,.85); m=math.sin(pi*k); dr=ease(t,A.SLAM-.46,.44); pel=np.array([-.05*(1-k)-.37*k,-.46*(1-k)-.02*k,.42*(1-k)+.315*k+.03*m]); lean_=.80*(1-k)-.04*k+.22*m; H=np.array([-.80,.80,0.]); hd_=H+rot((0,0,1),-rad(A.dooropen(t)))@(np.array([-.70,.20,.93])-H); L=np.array([-.45,.20,1.0])*(1-k)+k*np.array([-.55,.45,1.0]); q=ease(t,5.95,.3)*(1-ease(t,A.SLAM+.1,.3)); L=L*(1-q)+hd_*q; R=np.array([.12,.20,1.05])*(1-k)+k*np.array([-.24,.46,1.0]); L=L*(1-ease(t,13.,.5))+ease(t,13.,.5)*np.array([-.765,.20,1.055]); s.pose(pel+[0,0.,0],0.,lean_,{1:L,-1:R},{1:(.8,.35,-.4),-1:(-.8,.35,-.4)},head=(-.25*(1-k)+.05*k,.25*k*(1-ease(t,6.75,.4))+.85*LOOKD(t),0)); W_=ease(t,13.,.5); s.glove(-1,(.1,.8,.5),(0,-.5,-.85),fing('grip')); s.glove(1,np.array((-.3,.9,.1))*(1-W_)+W_*np.array((.25,.92,-.10)),np.array((-.8,-.2,-.3))*(1-W_)+W_*np.array((-.1,-.05,-1.)),fing('grip')*(1-W_)+W_*fing('rest'))
class People:
    def __init__(s): s.d=Daniel(); s.m=Bat(); s.k=Dark()
    def set(s,t): s.T=s.d.set(t); s.m.set(t); s.k.set(t); return s
