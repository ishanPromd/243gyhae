"""renders the light of every picture: python rend7.py FIRST LAST STEP OFFSET [OUTDIR W H SPP] -> OUTDIR/00000.npz (light layers, depth, what belongs to him)"""
from stage import *; import people8 as people7,act8 as A,dn; from act8 import ease; from car6 import exr
GRPS=dict(haz=lambda t:A.hazard(t)>.003,head=lambda t:A.headl(t)>.002,dome=lambda t:A.DOOR-.05<t<A.SLAM+1.1,torch=lambda t:True,trk=lambda t:True,scr=lambda t:t<A.FALL or 13.4<t<26.5)
def active(t):
    on=['amb']+[g for g,f in GRPS.items() if f(t)]
    for o in bpy.data.collections['lights'].objects:
        h=o.lightgroup not in on
        if o.name=='spill': h=h or t>A.LOOK1-.55 or t<A.SLAM1
        if o.name=='torch': h=h or t<A.LAMP-.5
        if o.hide_render!=h: o.hide_render=h
    q=ease(t,A.LOOK1-.6,.2); bpy.data.objects['dome1'].data.energy=7.*(1-.45*q); bpy.data.objects['dome2'].data.energy=5.*(1+1.0*q)                  # looking back, the lamp over the rear seats stays on: he is a black shape in front of it
    return on
PIV={-1:((-.62,.040),(2.,97.)),1:((-.07,-.035),(-10.,88.))}; WS0,WS1=np.array([1.165,1.010]),np.array([.335,1.380])
class Car:
    """everything that rolls when his car starts to move; its wheels, its wipers; and the truck that stops ahead"""
    def __init__(s):
        s.o=[(o,o.matrix_world.copy()) for o in bpy.data.objects if o.type in ('MESH','LIGHT') and not any(c.name in ('world','grass','people','man','fg') for c in o.users_collection) and not o.name.startswith(('DL_','hzm-1','TRUCK','tr','torch','spill','D_','M_','K_','ground','WindsheildWiper'))]; s.d=[(o,o.matrix_world.copy()) for o in bpy.data.objects if o.name.startswith('DL_') or o.name=='hzm-1']; s.c=bpy.data.objects['CRACK']; s.o.append((s.c,s.c.matrix_world.copy())); s.w=[(o,-1 if 'Left' in o.name else 1) for o in bpy.data.objects if o.name.startswith('WindsheildWiper')]; s.last=None; print('car parts',len(s.o),len(s.d),'wipers',len(s.w))
        R=('Rim','Tire','Wheelhub','Brake Disc'); s.rot=[k for k,(o,m) in enumerate(s.o) if o.name.startswith(R)]; s.ax={k:(1.612 if ' F' in s.o[k][0].name else -1.331) for k in s.rot}; s.glass=[o for o,_ in s.d if 'FrontDoorGlass' in o.name]
        s.t=[(o,o.matrix_world.copy()) for o in bpy.data.objects if o.name.startswith(('TRUCK','TR-','TR1','TS','TM','trl','trf'))]; s.e={n:bpy.data.materials[n].node_tree.nodes for n in ('TS-1','TS1','TR-1','TR1') if n in bpy.data.materials}; print('truck parts',len(s.t),list(s.e)); s.vis=True
        for o in s.glass: o['h0']=False
    def set(s,t):
        x,y,yw=A.carpos(t); a=A.dooropen(t); T=M4.Translation((x,y,0))@M4.Rotation(-rad(yw),4,'Z'); far=y>118.; k=(x,y,yw,far)
        if k!=s.last:
            for i,(o,m) in enumerate(s.o):
                if i in s.ax: c=V((0,s.ax[i],.385)); o.matrix_world=T@M4.Translation(c)@M4.Rotation(-(y/.355),4,'X')@M4.Translation(-c)@m
                else: o.matrix_world=T@m
                if o.type=='MESH' and o.name!='CRACK': o.hide_render=far
            for o,_ in s.d:
                if o.type=='MESH': o.hide_render=far
        s.c.hide_render=t<A.BLOW1 or far
        H=V((-.80,.80,0.)); M=T@M4.Translation(H)@M4.Rotation(-rad(a),4,'Z')@M4.Translation(-H)
        for o,m in s.d: o.matrix_world=M@m
        for o in s.glass: o.hide_render=far or t>12.95                                       # his window is down when the car comes back
        w=A.wphase(t); n=V((0,WS1[1]-WS0[1],WS0[0]-WS1[0])).normalized()
        for o,g in s.w:
            (px,pv),(a0,a1)=PIV[g]; d=(WS1-WS0)/np.hypot(*(WS1-WS0)); c=V((px,WS0[0]+d[0]*pv,WS0[1]+d[1]*pv)); o.matrix_world=T@M4.Translation(c)@M4.Rotation(-rad((a1-a0)*w),4,n)@M4.Translation(-c)@M4.Translation(n*(.012*(w>0))); o.hide_render=far
        if t<A.STOPT+.1 or s.last is None or t>=0:
            tx,ty,b=A.truck(t); Q=M4.Translation((tx+.60,ty-62.,0.))
            for o,m in s.t: o.matrix_world=Q@m
        b=A.truck(t)[2]; q=float(ease(t,A.TDOOR-.7,.2)); f=(.08+5.*b) if t<A.BRK+.01 or q<=0 else (1.+4.08*(1-q)); f=f if t<0 else 1.
        for n_ in ('TS-1','TS1'):
            for e in s.e[n_]:
                if e.type=='EMISSION': e.inputs[1].default_value=30.*f
        for q_ in (-1,1): bpy.data.objects['trl%d'%q_].data.energy=9.*(.45+.55*f if t<0 else 1.)
        s.last=k
    def K(s,t): x,y,yw=A.carpos(t); return M4.Translation((x,y,0))@M4.Rotation(-rad(yw),4,'Z')
def soften():
    """the cloth of roof and visor: a lamp from the side must not turn its weave into stripes"""
    for n in bpy.data.materials['Shell'].node_tree.nodes:
        if n.type=='NORMAL_MAP': n.inputs[0].default_value=.22          # visor
class Job:
    def __init__(s,w,h,spp,th):
        s.s=open_(spp,th,w,h); bpy.data.objects['UI_disp'].pass_index=21; bpy.data.objects['UI_clu'].pass_index=22; bpy.data.objects['GLASS SpeedoGlass_Glass_0'].pass_index=22; s.P=people7.People(); s.C=Car(); soften(); s.f=os.path.join(HERE,'r%d.exr'%os.getpid()); exr(s.f); s.s.view_layers[0].use_pass_z=True; s.s.view_layers[0].use_pass_object_index=True; s.spp=spp; s.wh=(w,h); s.rip=next(n for m in bpy.data.materials if m.name=='ground' for n in m.node_tree.nodes if n.name=='RIPPLE')
    def frame(s,t,spp=None):
        s.P.set(t); s.C.set(t); T=s.C.K(t); far=A.cary(t)>118.; [(o.__setattr__('matrix_world',T),o.__setattr__('hide_render',far)) for o in (s.P.k.o,s.P.k.h,s.P.k.t,*s.P.k.hr.values())]
        on=active(t); s.rip.inputs['W'].default_value=t*7.; s.grav(t); q=min(2,max(0,int(t-.2))); sc=bpy.data.materials['UI_disp'].node_tree.nodes; ui='clu_%s%d.png'%('door' if t>A.DOOR+.05 else 'key',A.hazard(t)>.4)
        for m,p in (('UI_disp','disp%d.png'%q),('UI_clu',ui)):
            n=next(n for n in bpy.data.materials[m].node_tree.nodes if n.type=='TEX_IMAGE'); i=img('tex/'+p); n.image=i if n.image!=i else n.image
        g=A.gaze(t); cam(A.eye(t),g[0],g[1],g[2],g[3]); g2=A.gaze(t+1/60); g1=A.gaze(t-1/60); tu=max(abs(g2[0]-g1[0]),abs(g2[1]-g1[1]))*30; lo=spp is None and tu>150 and t>.1; s.s.render.resolution_x,s.s.render.resolution_y=(432,768) if lo else s.wh; s.s.cycles.samples=spp or (max(3,int(s.spp*.6)) if tu>170 else s.spp if t>A.OUT+.5 else int(s.spp*1.25)); s.s.render.filepath=s.f; bpy.ops.render.render(write_still=True); c=dn.load(s.f); L,al=dn.layers(s.f,on); return L,al,c
    def grav(s,t):
        """the shoulder of the road comes close under his eyes at the end: from the moment he turns away from the headlights it is made of single stones"""
        near=t>=13.7
        if getattr(s,'near',None)==near: return
        s.near=near; N_=next(m for m in bpy.data.materials if m.name=='ground').node_tree.nodes
        if not hasattr(s,'gn'): s.gn=[(n,n.image,tuple(n.inputs[0].links[0].from_node.inputs['Scale'].default_value)) for n in N_ if n.type=='TEX_IMAGE' and 'gravel_road' in n.image.filepath+n.image.name]; print('gravel',len(s.gn))
        for n,i,sc in s.gn:
            nor='nor' in i.filepath+i.name
            if near:
                j=bpy.data.images.load(os.path.join(HERE,'tex/stones_%s.jpg'%('nor_gl' if nor else 'diff')),check_existing=True); j.colorspace_settings.name='Non-Color' if nor else 'sRGB'
            n.image=j if near else i; n.inputs[0].links[0].from_node.inputs['Scale'].default_value=(1/.95,)*3 if near else sc
        n=next(n for n in N_ if n.type=='NORMAL_MAP'); n.inputs[0].links[0].from_node.inputs[2].default_value=.62 if near else 1.2
    def save(s,t,p):
        t0=time.time(); L,al,c=s.frame(t); z=c['Depth'] if 'Depth' in c else c['Depth.V' if 'Depth.V' in c else next(k for k in c if k.startswith('Depth') or k.startswith('Z'))]; ix=c[next(k for k in c if 'ndex' in k)]
        tor=np.r_[s.P.m.lenspos,s.P.m.aim] if (t<0 or t>=20) else np.zeros(6)
        d={g:np.minimum(L[g],6e4).astype('f2') for g in L}; np.savez_compressed(p+'.tmp.npz',z=np.minimum(z,6e4).astype('f2'),ix=np.rint(ix).astype('u1'),a=(np.clip(al,0,1)*255).astype('u1'),tor=np.array(tor,'f4'),**d); os.replace(p+'.tmp.npz',p); return time.time()-t0
if __name__=='__main__':
    a=sys.argv; f0,f1,st,of=[int(x) for x in a[1:5]]; out=a[5] if len(a)>5 else 'fr8'; w,h,spp=[int(x) for x in a[6:9]] if len(a)>8 else (576,1024,16); os.makedirs(out,exist_ok=True); J=Job(w,h,spp,int(os.environ.get('TH','2')))
    if os.environ.get('FL'): f0,f1,st,of=0,10**6,1,0
    for i in ([int(x) for x in os.environ['FL'].split(',')] if os.environ.get('FL') else range(f0,f1)):
        p=f'{out}/{i:05d}.npz'
        if i%st!=of or os.path.exists(p): continue
        print('F',i,round(J.save((i-A.X0F)/A.FPS,p),1),flush=True)
