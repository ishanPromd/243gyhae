"""what the light of a truck behind us does to the cabin, and the one on the back seat.
python back.py sweep STEP OF | mirror STEP OF | still KEY..."""
import sys,os; sys.path.insert(0,'.'); import car,bpy,math,numpy as np,time; from car import *; import fig,dn,man
from man import meshobj,put,wetcoat,V3
SW=np.r_[-np.geomspace(90,2.6,24),-1.6,-.8,0.,.8]                                       # how far the truck's lamps are behind (-) or ahead of us, metres
class Sitter:
    """somebody upright on the back seat, behind the driver. Bare head, dark clothes"""
    def __init__(s):
        s.c=fig.Coat(False); b=fig.Body(); m=bpy.data.materials.new('plainblack'); m.use_nodes=True; q=m.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=(.012,.012,.013,1); q.inputs['Roughness'].default_value=.85; s.o=meshobj('bcoat',s.c.F,len(s.c.V),m); s.o.modifiers.new('w','WELD').merge_threshold=.0004; sk=bpy.data.materials.new('sk'); sk.use_nodes=True; q=sk.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=(.016,.012,.010,1); q.inputs['Roughness'].default_value=.55; s.hv,hf=b.head(); s.h=meshobj('bhead',hf,len(s.hv),sk); m=s.hv[:,2]>1.700; r_=np.unique(np.round(s.hv,4),axis=0,return_index=True,return_inverse=True); f=r_[1][r_[2].reshape(-1)][hf[m[hf].all(1)]]; u,i=np.unique(f,return_inverse=True); q=s.hv[u].copy(); yc=s.hv[s.hv[:,2]>1.70][:,1].mean(); c=np.array([0,yc,1.70]); d=q-c; low=np.exp(-np.maximum(d[:,2],0)/.02); g=1.07+.030*low; q=c+d*np.stack([g,g,np.full(len(g),1.17)],-1); q[:,2]-=.012*low; F=i.reshape(-1,3); F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; a=np.radians(np.linspace(-74,74,25)); fr=q[np.abs(q[:,2]-1.695)<.02]; hx,hy=np.abs(fr[:,0]).max(),(yc-fr[:,1].min()); V_=[]
        # the crown is the top of the head, a little bigger; its corners are ironed out, the rim stays where it is
        A_=np.zeros((len(q),len(q)),'f4'); [A_.__setitem__((F[:,i_],F[:,j_]),1) for i_ in range(3) for j_ in range(3) if i_!=j_]; A_=A_/np.maximum(1,A_.sum(1,keepdims=True)); fr_=np.clip((q[:,2]-1.702)/.02,0,1)[:,None]; h0=q[:,2].max()
        for _ in range(14): q=q+.5*fr_*(A_@q-q)
        q[:,2]+=np.clip((q[:,2]-1.70)/(q[:,2].max()-1.70),0,1)*(h0-.021-q[:,2].max()); w_=np.clip((q[:,2]-1.70)/.05,0,1)[:,None]; q[:,:2]=np.array([0,yc])+(q[:,:2]-[0,yc])*(1+.03*w_)
        V_=[]; n0=len(q)          # a plain baseball cap: its brim keeps the face in the dark
        for w in np.linspace(0,1,7):
            for b_ in a: x=hx*math.sin(b_)*(1+.04*w); V_.append((x,yc-hy*math.cos(b_)-.074*w*math.cos(b_*.92)**.7,1.703-.012*w-.022*(x/hx)**2*(.35+.65*w)))
        F2=[(n0+r*25+k,n0+r*25+k+1,n0+(r+1)*25+k+1) for r in range(6) for k in range(24)]+[(n0+r*25+k,n0+(r+1)*25+k+1,n0+(r+1)*25+k) for r in range(6) for k in range(24)]; s.tv=np.vstack([q,V_]); kn=bpy.data.materials.new('cap'); kn.use_nodes=True; b_=kn.node_tree.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value=(.012,.012,.014,1); b_.inputs['Roughness'].default_value=.9; s.t=meshobj('hat',np.vstack([F,F2]),len(s.tv),kn); s.t.modifiers.new('ss','SUBSURF').render_levels=2; z=s.t.modifiers.new('so','SOLIDIFY'); z.thickness=.003; [p.__setattr__('use_smooth',True) for o in (s.t,s.h) for p in o.data.polygons]
    def set(s,rise,turn=0.,lean=0.):
        """rise 0: lying low, 1: upright; turn: looks over his shoulder; lean: comes forward"""
        z=-.355-.65*(1-rise)+.17*lean; x=-.13-.10*(1-rise); side=-.55*(1-rise); V,_=s.c.pose(root=(x,-1.02+.30*lean,z),yaw=math.pi,lean=.02+.42*lean,side=side,head=(0,turn,0),hand={1:(.16,-.28,1.0),-1:(-.16,-.28,1.0)}); put(s.o,V); [put(o,(v-[0,0,1.50])@s.c.HR.T+s.c.HN+s.c.HR@np.array([0,0,-.03])) for o,v in ((s.h,s.hv),(s.t,s.tv))]; return s
def stage(k,spp,groups):
    reset(); build(); S=Sitter(); camera(int(CW*k),int(CH*k),CF*k); s=cycles(spp,denoise=False); night(GR+['truck']); s.cycles.adaptive_threshold=.03; s.cycles.max_bounces=5; s.cycles.diffuse_bounces=2
    for l in bpy.data.collections['lights'].objects: l.hide_render=l.lightgroup not in groups
    if 'amb' not in groups: s.world.node_tree.nodes['Background'].inputs[1].default_value=0.
    exr('b_tmp%d.exr'%os.getpid()); return S,s
def trucklamps():
    return [lamp('SPOT','tr%d'%q,(-2.65+q*.95,-50,1.05),(0,0,1.),1.,.11,None,'truck',cone=1.2,blend=.8) for q in (-1,1)]
def grab(s,G,box=None):
    r=s.render; f='b_tmp%d.exr'%os.getpid(); r.filepath=os.path.abspath(f); r.use_border=box is not None
    if box: r.use_crop_to_border=True; r.border_min_x,r.border_max_x=box[0]/CW,box[1]/CW; r.border_min_y,r.border_max_y=1-box[3]/CH,1-box[2]/CH
    bpy.ops.render.render(write_still=True); return dn.layers(f,G)
MB=(690,1400,440,720)                                                                    # the mirror on the canvas
def key(r,tu,le): return f'{round(r*24):02d}_{round(tu*20)+50:02d}_{round(le*24):02d}'
if __name__=='__main__':
    os.makedirs('back',exist_ok=True); a=sys.argv; th=int(os.environ.get('TH','2'))
    if a[1]=='sweep':
        S,s=stage(.4,int(os.environ.get('SPP','20')),('truck',)); s.render.threads=th; L=trucklamps(); S.set(1.); s.view_layers[0].use_pass_normal=True
        for i,y in enumerate(SW):
            if i%int(a[2])!=int(a[3]) or os.path.exists(f'back/s{i:02d}.npz'): continue
            t0=time.time(); d=abs(y)+3.
            for q,l in zip((-1,1),L): p=V((-2.65+q*.95,y,1.05)); to=V((-.3,.6,1.0)) if y<-1 else V((-1.2,y+12,.9)); l.matrix_world=M4.Translation(p)@(to-p).to_track_quat('-Z','Y').to_matrix().to_4x4(); l.data.energy=60*(d*d)**.62
            S.set(1.,turn=-.35+.35*min(1,i/20)); c,al=grab(s,('truck',)); np.savez(f'back/s{i:02d}.npz',truck=c['truck'].astype('f4'),y=y); print('SWEEP',i,round(float(y),1),round(time.time()-t0,1),flush=True)
    else:
        G=('amb','disp','haz','dome','torch','rear','truck'); S,s=stage(1.,int(os.environ.get('SPP','24')),G); s.render.threads=th; L=trucklamps(); y=-22.
        for q,l in zip((-1,1),L): p=V((-2.65+q*.95,y,1.05)); l.matrix_world=M4.Translation(p)@(V((-.3,.6,1.0))-p).to_track_quat('-Z','Y').to_matrix().to_4x4(); l.data.energy=60*(25.**2)**.62
        K=[q for q in a[4 if a[1]=='mirror' else 2:]]
        if a[1]=='mirror': K=[k for i,k in enumerate(open('backkeys.txt').read().split()) if i%int(a[2])==int(a[3])]
        for k in K:
            if os.path.exists(f'back/m{k}.npz'): continue
            t0=time.time(); r,tu,le=[int(x) for x in k.split('_')]; S.set(r/24,(tu-50)/20,le/24); c,al=grab(s,G,MB); np.savez(f'back/m{k}.npz',**{g:c[g].astype('f4') for g in G}); print('MIRROR',k,round(time.time()-t0,1),flush=True)
