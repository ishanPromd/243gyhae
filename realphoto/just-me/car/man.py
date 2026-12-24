"""the man with the flashlight at the hood. python man.py still T.. | part FIRST LAST : writes man/FFFFF.npz (light layers, alpha, where the flashlight is)"""
import sys,os; sys.path.insert(0,'.'); sys.path.insert(0,'../film5'); import car,bpy,math,numpy as np,time; from car import *; import fig,tl as T,road,dn
from fig import sm
ip=lambda t,P:float(np.interp(t,[p[0] for p in P],[p[1] for p in P]))
def ez(t,P):                                                                             # like ip, but every move starts and ends softly
    for (a,x),(b,y) in zip(P,P[1:]):
        if t<=b: return x+(y-x)*float(sm(np.float64(t),a,b)) if t>a else x
    return P[-1][1]
K,E=T.AT['m01'],T.END['m01']; B=T.AT['d24']; C=T.CLICK; H0,H1=T.HIT
def act(t):
    """where he is and what he does; car coordinates"""
    x=ez(t,[(T.WIPE2,.10),(H0-.25,.10),(H0,.03),(E,-.02),(E+.9,.06),(C+.15,.06),(C+.60,-.55),(C+1.05,-1.55)]); y=ez(t,[(T.WIPE2,2.66),(H0-.30,2.66),(H0,2.40),(H0+.30,2.46),(H1-.18,2.46),(H1,2.36),(H1+.4,2.42),(E,2.42),(E+.9,2.58),(C+.2,2.58),(C+.6,2.35),(C+1.05,1.55)])
    lean=ez(t,[(H0-.28,.03),(H0,.42),(H0+.28,.26),(H1-.20,.26),(H1,.46),(H1+.4,.30),(E,.28),(E+.9,.07),(C+.2,.07),(C+.6,.16)]); br=math.sin(t*2.5)*.010+.004*math.sin(t*5.3+1)
    up=ez(t,[(T.TORCH-.32,0.),(T.TORCH-.02,1.)]); side=.03*math.sin(t*.9)+ez(t,[(E,0),(E+1.,.05),(B+1.2,-.05),(C+.2,-.02),(C+.6,.16)]); yaw=ez(t,[(C+.1,0),(C+.55,-1.05)])
    j=lambda a,f,p:a*(math.sin(t*f+p)+.5*math.sin(t*f*1.73+p*2)); tor=np.array([.30,-.10,.95])*(1-up)+up*np.array([ez(t,[(T.TORCH,.33),(E,.32),(B-.4,.34),(B+.8,.30)]),ez(t,[(T.TORCH,-.50),(E,-.46),(B-.4,-.50),(B+.8,-.52)]),ez(t,[(T.TORCH,1.42),(E,1.36),(B-.4,1.42),(B+.8,1.56)])]); tor=tor+[j(.006,7,0)+j(.004,13,2),0,j(.006,8,1)+j(.004,15,3)]
    lift=max(ez(t,[(H0-.40,0),(H0-.13,1),(H0,0)]),ez(t,[(H1-.32,0),(H1-.13,1),(H1,0)])); down=ez(t,[(H0-.30,0),(H0-.02,1),(E+.1,1),(E+.7,0)]); sl=np.array([-.31,.02,.86])*(1-down)+down*np.array([-.24,-.30-.02*0,.86+.30*lift]); sl=sl+[0,-.16*lift*down,0]
    st=ez(t,[(C+.15,0),(C+.4,1)]); bob=.03*abs(math.sin((t-C)*9))*st
    return dict(root=(x,y,bob),yaw=yaw,flat=down*(1-.6*lift),lean=lean+br,side=side,twist=ez(t,[(H0-.3,0),(H0,-.16),(E,-.10),(E+.8,.05)]),hand={1:tor,-1:sl},elb={1:(.55,.25,-.75),-1:(-.6,.3,-.6)},head=(ez(t,[(T.WIPE2,.10),(H0,-.22),(E,-.16),(B-.2,.0),(C,.02)]),ez(t,[(E,0),(B,.0),(B+.7,.10),(C+.1,.10),(C+.4,-.3)])+.03*math.sin(t*1.7),ez(t,[(B,0),(B+.8,.10),(C,.10)])))
def meshobj(n,F,nv,m):
    me=bpy.data.meshes.new(n); me.from_pydata(np.zeros((nv,3)),[],F.tolist()); me.shade_smooth(); me.materials.append(m); return link(bpy.data.objects.new(n,me),'man')
def put(o,V): o.data.vertices.foreach_set('co',np.asarray(V,'f4').ravel()); o.data.update()
def wetcoat(n,base=(.010,.0105,.012),rough=.42,coat=.7):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; N=t.nodes.new; b.inputs['Base Color'].default_value=(*base,1); b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.16; co=N('ShaderNodeTexCoord'); a=N('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=16; a.inputs['Detail'].default_value=7; v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=150; mp=N('ShaderNodeMapRange'); mp.inputs['From Min'].default_value=.0; mp.inputs['From Max'].default_value=.32; mp.inputs['To Min'].default_value=1; mp.inputs['To Max'].default_value=0; add=N('ShaderNodeMath'); add.operation='MULTIPLY_ADD'; add.inputs[1].default_value=.35; bu=N('ShaderNodeBump'); bu.inputs['Distance'].default_value=.006; bu.inputs['Strength'].default_value=.55
    for q in (a,v): t.links.new(co.outputs['Object'],q.inputs['Vector'])
    t.links.new(v.outputs['Distance'],mp.inputs['Value']); t.links.new(mp.outputs['Result'],add.inputs[0]); t.links.new(a.outputs['Fac'],add.inputs[2]); t.links.new(add.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs['Normal'],b.inputs['Normal']); t.links.new(bu.outputs['Normal'],b.inputs['Coat Normal']); return m
class Man:
    def __init__(s):
        s.c=fig.Coat(); b=fig.Body(); s.coat=meshobj('coat',s.c.F,len(s.c.V),wetcoat('wet')); s.coat.modifiers.new('w','WELD').merge_threshold=.0004; dark=mat('skin'); s.hv,hf=b.head(); s.head=meshobj('head',hf,len(s.hv),dark); s.h={}
        glove=wetcoat('glove',(.012,.011,.010),.5,.35)
        for g in (-1,1): v,f=b.hand(g); s.h[g]=(v,meshobj('hand%d'%g,f,len(v),glove))
        F=M4.Identity(4); s.t=[lathe('tb',[(.017,-.10),(.017,.045),(.026,.070),(.026,.095),(.0225,.097),(.0225,.090)],'dark',F,40,'man')]
    def set(s,p,aim=None):
        V,H=s.c.pose(**{k:v for k,v in p.items() if k!='flat'}); put(s.coat,V); hv=(s.hv-[0,.0,1.50])@s.c.HR.T*1.0+s.c.HN+s.c.HR@np.array([0,.0,-.035]); put(s.head,hv)
        aim=np.array(aim if aim is not None else EYE,float); dn_=p.get('flat',0.); fw=np.array([math.sin(p['yaw']),-math.cos(p['yaw']),0.])
        for g,(v,o) in s.h.items():
            P,R=H[g]; f=R@np.array([0,0,-1.])
            if g==1: R=fig.grip(f,thumb=aim-P,g=g); q=fig.curl(v*.95,.074,3.7,.025,g); s.c0=P+R@np.array([-.027,0,-.078])
            else: f=f*(1-dn_)+dn_*(fw+np.array([0,0,-.12])); R=fig.grip(f,palm=(0,0,-1) if dn_>.3 else R@np.array([1.,0,0]),g=g); q=fig.curl(v*1.05,.085,.75-.55*dn_,.05,g)
            put(o,q@R.T+P-R@np.array([0,0,-.015]))
        d=V3(aim)-V3(s.c0); d.normalize(); s.t[0].matrix_world=M4.Translation(V3(s.c0))@d.to_track_quat('Z','Y').to_matrix().to_4x4(); s.lens=np.array(V3(s.c0)+d*.095); return s
V3=lambda p:V([float(x) for x in p])
def stage(k=.6,spp=16):
    reset(); mats(); M=Man(); cam=camera(int(CW*k),int(CH*k),CF*k); s=cycles(spp,denoise=False); s.cycles.max_bounces=3; s.cycles.diffuse_bounces=1; s.cycles.adaptive_threshold=.03; s.world.lightgroup='amb'; s.view_layers[0].lightgroups.add(name='amb'); s.world.node_tree.nodes['Background'].inputs[0].default_value=(1,1,1,1); s.render.film_transparent=True
    for g in ('haz','spill','rim'): s.view_layers[0].lightgroups.add(name=g)
    for q in (-1,1): lamp('AREA','h%d'%q,(q*.80,2.12,.68),(q*.35,2.7,1.15),14,.16,.10,'haz'); lamp('AREA','r%d'%q,(q*1.7,4.4,.9),(0,2.5,1.4),26,1.4,1.2,'rim')        # lamps at the corners of the car; the glowing mist behind him
    lamp('AREA','sp',(.0,1.75,1.0),(.05,2.6,1.4),5,.7,.5,'spill')                          # his own light, thrown back by the hood and the windshield
    hood=mesh('hoodtop',[(x,y,.915-.10*(x/.8)**2-.075*((y-1.3)/.95)**2) for y in np.linspace(1.25,2.24,14) for x in np.linspace(-.85,.85,24)],[(j*24+i,j*24+i+1,(j+1)*24+i+1,(j+1)*24+i) for j in range(13) for i in range(23)],mat('hoodm',(.01,.01,.011),.2,coat=1.),60,'man'); hood.is_holdout=True
    exr('man_tmp%d.exr'%os.getpid()); return M,s
def roi(P,k):
    x,y=road.project(P); return max(0,int(x.min())-24),min(CW,int(x.max())+24),max(0,int(y.min())-24),min(1080,int(y.max())+24)
eye=lambda P:np.asarray(P)-np.array(EYE)
def shot(M,s,t,k):
    p=act(t); back=float(sm(np.float64(t),B-.45,B+.75)); aim=np.array(EYE)*(1-back)+back*np.array([-.55,-1.1,1.18]); M.set(p,aim); V=np.zeros(len(M.coat.data.vertices)*3); M.coat.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); A=np.vstack([V[::20],M.lens[None]]); q=eye(A)[:,[0,2,1]]; q=q[q[:,2]>.3]; x0,x1,y0,y1=roi(q,k)
    lx,ly=road.project(eye(M.lens)[[0,2,1]]); base=dict(box=np.array([x0,x1,y0,y1]),lens=np.array([lx,ly,float(np.linalg.norm(eye(M.lens)))]),back=back)
    if x1-x0<8 or y1-y0<8: return dict(base,empty=1)
    r=s.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x=x0/CW,x1/CW; r.border_min_y,r.border_max_y=1-y1/CH,1-y0/CH; f='man_tmp%d.exr'%os.getpid(); r.filepath=os.path.abspath(f); bpy.ops.render.render(write_still=True); L,a=dn.layers(f,('amb','haz','spill','rim')); return dict(base,a=a.astype('f2'),**{g:L[g].astype('f2') for g in L})
if __name__=='__main__':
    os.makedirs('man',exist_ok=True); k=.75; M,s=stage(k,int(os.environ.get('SPP','20'))); s.render.threads=int(os.environ.get('TH','4'))
    if sys.argv[1]=='still': J=[int(round(float(x)*30)) for x in sys.argv[2:]]
    else: a,b,st,of=[int(x) for x in sys.argv[2:6]]; J=[i for i in range(a,b) if i%st==of]
    for i in J:
        o=f'man/{i:05d}.npz'
        if os.path.exists(o) and sys.argv[1]!='still': continue
        t0=time.time(); d=shot(M,s,i/30.,k); np.savez(o+'.tmp.npz',**d); os.replace(o+'.tmp.npz',o); print('MAN',i,round(time.time()-t0,1),d['box'],flush=True)
