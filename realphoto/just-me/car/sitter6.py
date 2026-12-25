"""the one on the back seat: the figure made for version one, put into the new car"""
import sys; from car6 import *; import fig
XS,YS,ZS=-.20,-.86,-.34
from fig import sm
def meshobj(n,F,nv,m):
    me=bpy.data.meshes.new(n); me.from_pydata(np.zeros((nv,3)),[],F.tolist()); me.shade_smooth(); me.materials.append(m); return link(bpy.data.objects.new(n,me),'man')
def put(o,V): o.data.vertices.foreach_set('co',np.asarray(V,'f4').ravel()); o.data.update()
def wetcoat(n,base=(.010,.0105,.012),rough=.42,coat=.7):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=t.nodes['Principled BSDF']; N=t.nodes.new; b.inputs['Base Color'].default_value=(*base,1); b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.16; co=N('ShaderNodeTexCoord'); a=N('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=16; a.inputs['Detail'].default_value=7; v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=150; mp=N('ShaderNodeMapRange'); mp.inputs['From Min'].default_value=.0; mp.inputs['From Max'].default_value=.32; mp.inputs['To Min'].default_value=1; mp.inputs['To Max'].default_value=0; add=N('ShaderNodeMath'); add.operation='MULTIPLY_ADD'; add.inputs[1].default_value=.35; bu=N('ShaderNodeBump'); bu.inputs['Distance'].default_value=.006; bu.inputs['Strength'].default_value=.55
    for q in (a,v): t.links.new(co.outputs['Object'],q.inputs['Vector'])
    t.links.new(v.outputs['Distance'],mp.inputs['Value']); t.links.new(mp.outputs['Result'],add.inputs[0]); t.links.new(a.outputs['Fac'],add.inputs[2]); t.links.new(add.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs['Normal'],b.inputs['Normal']); t.links.new(bu.outputs['Normal'],b.inputs['Coat Normal']); return m
V3=lambda p:V([float(x) for x in p])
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
        z=ZS-.65*(1-rise)+.17*lean; x=XS-.10*(1-rise); side=-.55*(1-rise); V,_=s.c.pose(root=(x,YS+.30*lean,z),yaw=math.pi,lean=.02+.42*lean,side=side,head=(0,turn,0),hand={1:(.16,-.28,1.0),-1:(-.16,-.28,1.0)}); put(s.o,V); [put(o,(v-[0,0,1.50])@s.c.HR.T+s.c.HN+s.c.HR@np.array([0,0,-.03])) for o,v in ((s.h,s.hv),(s.t,s.tv))]; return s
