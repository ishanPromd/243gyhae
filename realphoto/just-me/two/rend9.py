"""renders the light of every picture of the new second half: FL=1800,1802 python rend9.py OUTDIR W H SPP -> OUTDIR/00000.npz"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../n7')]; import act9; sys.modules['act8']=act9; import people9
import importlib.util as _u; _s=_u.spec_from_file_location('rend8',os.path.join(HERE,'../n7/rend8.py')); R=_u.module_from_spec(_s); sys.modules['rend8']=R; _s.loader.exec_module(R); from rend8 import *; A=act9
GR=dict(haz=lambda t:A.hazard(t)>.003,head=lambda t:A.headl(t)>.002,trk=lambda t:A.truck(t)[1]<230,scr=lambda t:True,dome=lambda t:A.dooropen(t)>.5)
def active(t):
    on=['amb']+[g for g,f in GR.items() if f(t)]
    for o in bpy.data.collections['lights'].objects:
        h=o.lightgroup not in on or o.name in ('spill','torch')
        if o.hide_render!=h: o.hide_render=h
    return on
class Job9(Job):
    def __init__(s,w,h,spp,th):
        s.s=open_(spp,th,w,h); bpy.data.objects['UI_disp'].pass_index=21; bpy.data.objects['MIRROR'].pass_index=23; bpy.data.objects['UI_clu'].pass_index=22; bpy.data.objects['GLASS SpeedoGlass_Glass_0'].pass_index=22; s.P=people9.People(); s.C=Car(); soften(); import jacket10; jacket10.add(nodes); s.f=os.path.join(HERE,'r%d.exr'%os.getpid()); exr(s.f); s.s.view_layers[0].use_pass_z=True; s.s.view_layers[0].use_pass_object_index=True; s.spp=spp; s.wh=(w,h); s.rip=next(n for m in bpy.data.materials if m.name=='ground' for n in m.node_tree.nodes if n.name=='RIPPLE'); s.ui=None
        s.ws=[o for o in bpy.data.objects if o.name.startswith('GLASS Windsheild')]; s.C.set(L_t(80)); s.lamps(); s.tr=[o for o,_ in s.C.t]; s.w=bpy.data.objects.new('WORLD',None); bpy.context.scene.collection.objects.link(s.w); no={o.name for o in s.tr}|{'TS-1','TS1','TR-1','TR1'}
        for c in ('world','grass'):                                                      # the car stands still in the numbers: when it dips and rocks, the whole world outside tilts the other way
            for o in bpy.data.collections[c].objects:
                if o.name not in no and o.parent is None: o.parent=s.w; o.matrix_parent_inverse.identity()
    def lamps(s):
        """the face of the truck as it stands in the mirror: two headlights and the small amber ones on the roof"""
        import stage as ST; tx,ty,_=A.truck(L_t(80)); src=bpy.data.objects['TR1']; bpy.data.objects['trf'].visible_glossy=False
        for o in bpy.data.objects:                                                       # the model is only 13.4 m long: a longer trailer makes it a real 19 m road train, so its nose, lights, wind and sound pass at the same moment
            if o.name.startswith('TRUCK') and o.type=='MESH':
                X=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',X); X=X.reshape(-1,3); X[X[:,1]>67.5,1]+=81.-float(X[:,1].max()); o.data.vertices.foreach_set('co',X.ravel()); o.data.update(); print('truck',X.min(0).round(2),X.max(0).round(2))
        for n,x,z,r,c,e in [('TF%d'%q,q*.92,1.02,.115,(1,.95,.86),260.) for q in (-1,1)]+[('TA%d'%k,(k-2)*.44,3.53,.045,(1,.42,.06),26.) for k in range(5)]:
            bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=.03,vertices=20,location=(tx+x,ty+(19.06 if n[1]=='F' else 15.55),z),rotation=(pi/2,0,0)); o=bpy.context.object; o.name=n; m=bpy.data.materials.new(n); ST.emit(m,c,e); o.data.materials.append(m); o.lightgroup='trk'; [c_.objects.unlink(o) for c_ in o.users_collection]; bpy.data.collections['world'].objects.link(o); bpy.context.view_layer.update(); s.C.t.append((o,M4.Translation((tx+.60,ty-62.,0.)).inverted()@o.matrix_world))
        s.C.t=[(o,M4.Translation((0,.3 if o.name=='trf' else 0,0))@m) for o,m in s.C.t]
        for o,_ in s.C.t:
            if o.type=='MESH': o.pass_index=27
    def frame(s,t,spp=None):
        F=t+A.X0; s.P.set(t); on=active(t); W_=M4(A.world(t).tolist()); s.w.matrix_world=W_;
        for o in s.P.a.o: o.matrix_world=(W_ if F<A.HND_-.1 else M4.Identity(4))@(o.matrix_world if o is s.P.a.p else M4.Identity(4))
        s.rip.inputs['W'].default_value=t*7.; far=A.truck(t)[1]>230.
        tx,ty,_=A.truck(t); Q=W_@M4.Translation((tx+.60,ty-62.,0.))
        for o,m in s.C.t:
            o.hide_render=far
            if not far: o.matrix_world=Q@m
        for n_ in ('TS-1','TS1','TR-1','TR1'):
            for e in s.C.e.get(n_,[]):
                if e.type=='EMISSION': e.inputs[1].default_value=30.
        for q_ in (-1,1): bpy.data.objects['trl%d'%q_].data.energy=22.; bpy.data.objects['trf'].data.energy=2500.+6500.*(1-float(A.ease(ty+19.,-4.,9.)))
        s.C.c.hide_render=F<A.X0+A.OUT+.6; HD_=V((-.80,.80,0.)); MD=M4.Translation(HD_)@M4.Rotation(-rad(A.dooropen(t)),4,'Z')@M4.Translation(-HD_); [setattr(o,'matrix_world',MD@m) for o,m in s.C.d] if F>139. else None; w=A.wphase(t); n=V((0,WS1[1]-WS0[1],WS0[0]-WS1[0])).normalized()
        for o in s.ws: o.hide_render=F>=A.HIT3
        for o,g in s.C.w: (px,pv),(a0,a1)=PIV[g]; d=(WS1-WS0)/np.hypot(*(WS1-WS0)); c=V((px,WS0[0]+d[0]*pv,WS0[1]+d[1]*pv)); o.matrix_world=M4.Translation(c)@M4.Rotation(-rad((a1-a0)*w),4,n)@M4.Translation(-c)@M4.Translation(n*(.012*(w>0)))
        ui='clu_key%d.png'%(A.hazard(t)>.4)
        for m,p in (('UI_disp','disp0.png'),('UI_clu',ui)): n=next(n for n in bpy.data.materials[m].node_tree.nodes if n.type=='TEX_IMAGE'); i=img('tex/'+p); n.image=i if n.image!=i else n.image
        g=A.gaze(t); cam(A.eye(t),g[0],g[1],g[2],g[3]); g2=A.gaze(t+1/60); g1=A.gaze(t-1/60); tu=max(abs(g2[0]-g1[0]),abs(g2[1]-g1[1]))*30; s.s.render.resolution_x,s.s.render.resolution_y=s.wh; s.s.cycles.samples=spp or (max(4,int(s.spp*.6)) if tu>170 else s.spp); s.s.render.filepath=s.f; bpy.ops.render.render(write_still=True); c=dn.load(s.f); L,al=dn.layers(s.f,on); return L,al,c
    def save(s,t,p):
        t0=time.time(); L,al,c=s.frame(t); z=c['Depth'] if 'Depth' in c else c['Depth.V' if 'Depth.V' in c else next(k for k in c if k.startswith('Depth') or k.startswith('Z'))]; ix=c[next(k for k in c if 'ndex' in k)]
        d={g:np.minimum(L[g],6e4).astype('f2') for g in L}; np.savez_compressed(p+'.tmp.npz',z=np.minimum(z,6e4).astype('f2'),ix=np.rint(ix).astype('u1'),a=(np.clip(al,0,1)*255).astype('u1'),tor=np.zeros(6,'f4'),**d); os.replace(p+'.tmp.npz',p); return time.time()-t0
L_t=lambda F:F-A.X0
if __name__=='__main__':
    a=sys.argv; out=a[1]; w,h,spp=[int(x) for x in a[2:5]]; os.makedirs(out,exist_ok=True); t0=time.time(); J=Job9(w,h,spp,int(os.environ.get('TH','2'))); print('ready',round(time.time()-t0,1),flush=True)
    for i in [int(x) for x in os.environ['FL'].split(',')]:
        p=f'{out}/{i:05d}.npz'
        if os.path.exists(p) or os.path.exists(p+'.lock'): continue
        open(p+'.lock','w').close()
        try: print('F',i,round(J.save((i-A.X0F)/A.FPS,p),1),flush=True)
        finally: os.path.exists(p+'.lock') and os.remove(p+'.lock')
