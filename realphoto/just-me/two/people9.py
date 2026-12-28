"""Daniel (seen from his own eyes) and the two ghosts as bodies in the scene. The movements come from one9.py"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE,os.path.join(HERE,'../n7')]
import act9; sys.modules['act8']=act9
import importlib.util as _u; _s=_u.spec_from_file_location('people8',os.path.join(HERE,'../n7/people8.py')); P8=_u.module_from_spec(_s); sys.modules['people8']=P8; _s.loader.exec_module(P8)
from people8 import *; import one9 as N1; from dress import coat as _coat,LegsG,co,BO,IX,g_ ; A=act9
def dark(n,c,rough,coat=0.,bump=0.):
    m=simple(n,c,rough,0.,coat); t,b=nodes(m); b.inputs['Specular IOR Level'].default_value=.3
    if bump: N=t.nodes.new; co_=N('ShaderNodeTexCoord'); x=N('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=bump; x.inputs['Detail'].default_value=6.; bu=N('ShaderNodeBump'); bu.inputs['Distance'].default_value=.004; bu.inputs['Strength'].default_value=.6; t.links.new(co_.outputs['Object'],x.inputs['Vector']); t.links.new(x.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b.inputs['Normal'])
    return m
def steel():
    """an old water pipe: grey wet steel, rust in patches, scratches along it"""
    m=bpy.data.materials.new('pipe'); m.use_nodes=True; t,b=nodes(m); N=t.nodes.new; L=t.links.new; co_=N('ShaderNodeTexCoord'); a=N('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=14.; a.inputs['Detail'].default_value=8.; L(co_.outputs['Object'],a.inputs['Vector']); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.44; r.color_ramp.elements[1].position=.62; r.color_ramp.elements[0].color=(.105,.108,.112,1); r.color_ramp.elements[1].color=(.045,.021,.011,1); L(a.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color']); q=N('ShaderNodeMapRange'); q.inputs[1].default_value=.44; q.inputs[2].default_value=.62; q.inputs[3].default_value=1.; q.inputs[4].default_value=.05; L(a.outputs[0],q.inputs[0]); L(q.outputs[0],b.inputs['Metallic']); w=N('ShaderNodeMapRange'); w.inputs[1].default_value=.44; w.inputs[2].default_value=.62; w.inputs[3].default_value=.30; w.inputs[4].default_value=.75; L(a.outputs[0],w.inputs[0]); L(w.outputs[0],b.inputs['Roughness']); b.inputs['Coat Weight'].default_value=.6; b.inputs['Coat Roughness'].default_value=.12; bu=N('ShaderNodeBump'); bu.inputs['Distance'].default_value=.002; bu.inputs['Strength'].default_value=.6; L(a.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal']); return m
def tube(name,m,L=N1.LP,R=N1.RP_):
    """the pipe along +z from 0 to L: open ends, a thick threaded sleeve on the far end"""
    pr=[(R*.78,.0),(R,.0),(R,L-.075),(R*1.32,L-.072),(R*1.36,L-.066),(R*1.36,L-.006),(R*1.30,L),(R*.92,L),(R*.80,L-.02),(R*.78,L-.10)]; n=28; vs=[(r*math.cos(2*pi*k/n),r*math.sin(2*pi*k/n),z) for r,z in pr for k in range(n)]; fs=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(pr)-1) for k in range(n)]; me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); me.shade_auto_smooth() if hasattr(me,'shade_auto_smooth') else me.shade_smooth(); me.materials.append(m); return link(bpy.data.objects.new(name,me),'people')
import man as MN, cloth10 as CL, pose10 as PO; from folds10 import Folds; from dan9 import Out; import end9 as E9
_g=lambda *k:MN.W0[:,[i for i,n in enumerate(MN.BN) if n.startswith(k)]].sum(1)
def restmap(m):
    """patterns stick to the cloth or leather, not to the place in the room"""
    t=m.node_tree; a=t.nodes.new('ShaderNodeAttribute'); a.attribute_name='rest'
    for l in list(t.links):
        if l.from_node.type=='TEX_COORD': q=l.to_socket; t.links.remove(l); t.links.new(a.outputs['Vector'],q)
    return m
def rested(o,V_): a=o.data.attributes.new('rest','FLOAT_VECTOR','POINT'); a.data.foreach_set('vector',np.asarray(V_,'f4').ravel()); return o
def leather(n,c,rough,big=0.):
    """old wet work gloves: grain, and creases across it"""
    m=bpy.data.materials.new(n); m.use_nodes=True; t,b=nodes(m); N=t.nodes.new; L=t.links.new; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=.10; b.inputs['Coat Roughness'].default_value=.25; co_=N('ShaderNodeTexCoord'); a=N('ShaderNodeTexVoronoi'); a.inputs['Scale'].default_value=420.; w=N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value=70.; w.inputs['Detail'].default_value=5.; w.inputs['Distortion'].default_value=.5; ad=N('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.30; bu=N('ShaderNodeBump'); bu.inputs['Distance'].default_value=.0011; bu.inputs['Strength'].default_value=.6
    for q in (a,w): L(co_.outputs['Object'],q.inputs['Vector'])
    L(a.outputs['Distance'],ad.inputs[0]); L(w.outputs[0],ad.inputs[2]); L(ad.outputs[0],bu.inputs['Height']); L(bu.outputs[0],b.inputs['Normal']); r=N('ShaderNodeMapRange'); r.inputs[1].default_value=.35; r.inputs[2].default_value=.65; r.inputs[3].default_value=rough-.14; r.inputs[4].default_value=rough+.14; L(w.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Roughness']); return m
def flesh():
    """the real body, dressed: gloves up into the sleeves, trousers, boots, a head without light -> net, faces, which stuff, bones"""
    V_,F_=MN.V0,MN.F0; me=bpy.data.meshes.new('tmp'); me.from_pydata(V_.tolist(),[],F_.tolist()); me.update(); Nn=np.empty(len(V_)*3); me.vertices.foreach_get('normal',Nn); Nn=Nn.reshape(-1,3); bpy.data.meshes.remove(me); hand=_g('wrist','finger','metacarpal'); foot=_g('foot','toe'); leg=_g('upperleg','lowerleg','pelvis','root'); hd=_g('head','neck','jaw','eye','oris','levator','special','temporalis','risorius','tongue','orbicularis','oculi'); fa=np.zeros(len(V_)); 
    for q in MN.SS: M=MN.ARM[q]; r=(V_-M['w'])@M['fa']; l=np.linalg.norm(V_-M['w']-r[:,None]*M['fa'],axis=1); fa=np.maximum(fa,(r>-.115)&(l<.13)&(V_[:,0]*(1 if q=='l' else -1)>.25))
    glove=np.maximum(hand>.3,fa>0)>0; sole=V_[:,2].min(); low_=V_[:,2]<.27; legs=(leg>.4)&(V_[:,2]>sole+.085); head=(hd>.5)|((V_[:,2]>1.50)&(np.abs(V_[:,0])<.075)); E=np.vstack([F_[:,[a,(a+1)%4]] for a in range(4)]); dgr=np.maximum(np.bincount(E.ravel(),minlength=len(V_)),1)[:,None]
    def soft(X,on,n):
        for _ in range(n): S_=np.zeros_like(X); np.add.at(S_,E[:,0],X[E[:,1]]); np.add.at(S_,E[:,1],X[E[:,0]]); X=np.where(on[:,None],X*.5+S_/dgr*.5,X)
        return X
    def norm(X): a=np.cross(X[F_[:,2]]-X[F_[:,0]],X[F_[:,3]]-X[F_[:,1]]); N_=np.zeros_like(X); [np.add.at(N_,F_[:,q],a) for q in range(4)]; return N_/np.maximum(np.linalg.norm(N_,axis=1),1e-12)[:,None]
    foot_=low_&(leg+foot>.3); B_=soft(V_.copy(),foot_,30); B_=B_+norm(B_)*np.where(foot_,.012,0)[:,None]; B_=soft(B_,foot_,3); q=B_[:,2]<sole+.004; B_[q,2]=sole-.012+.25*(B_[q,2]-sole-.004)      # boots: no toes, a flat sole
    T_=soft(V_.copy(),legs,10); T_=T_+norm(T_)*(np.where(legs,.013,0)+np.where(legs&(V_[:,2]<.42),.020*np.clip((.42-V_[:,2])/.28,0,1),0))[:,None]              # trousers: wider at the bottom, they hang over the boots
    G_=V_+Nn*.0016; X=[];Fk=[];K=[];Wk=[]; o=0
    for i,(mk,Y,n_) in enumerate(((glove,G_,2),(legs,T_,4),(foot_,B_,4),(head,V_,2))):
        f=F_[mk[F_].sum(1)>=n_]; u,v=np.unique(f,return_inverse=True); X.append(Y[u]); Fk.append(v.reshape(f.shape)+o); K.append(np.full(len(f),i)); Wk.append(MN.W0[u]); o+=len(u)
    from scipy.spatial import ConvexHull,cKDTree                                         # the shoe of the boot: one round shell over the whole foot, seen from its middle
    dr_=np.array([(a,b,c) for a in (-1,0,1) for b in (-1,0,1) for c in (-1,0,1) if (a,b,c)!=(0,0,0)],float); dr_/=np.linalg.norm(dr_,axis=1)[:,None]; nu,nv=40,24
    for q in (1,-1):
        p=V_[(foot>.3)&(V_[:,2]<sole+.082)&(V_[:,0]*q>0)]; h=ConvexHull((p[:,None]+dr_[None]*[.013,.013,.011]).reshape(-1,3)); m=(p.min(0)+p.max(0))/2; e=h.equations; u=np.arange(nu)/nu*2*np.pi; v=np.arange(nv+1)/nv*np.pi; y=np.stack([np.outer(np.cos(u),np.sin(v))*.4,np.outer(np.sin(u),np.sin(v)),np.repeat(np.cos(v)[None],nu,0)*.4],2); y/=np.linalg.norm(y,axis=2)[...,None]
        w=y@e[:,:3].T; b=-(e[:,:3]@m+e[:,3]); r=np.where(w>1e-6,b/np.maximum(w,1e-6),9.).min(2); 
        for _ in range(2): r=.5*r+.125*(np.roll(r,1,0)+np.roll(r,-1,0)+np.c_[r[:,:1],r[:,:-1]]+np.c_[r[:,1:],r[:,-1:]])
        r[:,0]=r[:,0].mean(); r[:,-1]=r[:,-1].mean(); Y=(m+y*r[...,None]).reshape(-1,3); g=lambda a_,b_:(a_%nu)*(nv+1)+b_; f=np.array([(g(a_,b_),g(a_,b_+1),g(a_+1,b_+1),g(a_+1,b_)) for a_ in range(nu) for b_ in range(nv)]); d,k_=cKDTree(V_).query(Y,k=12); W2=(MN.W0[k_]*(1/(d+.004))[...,None]).sum(1); X.append(Y); Fk.append(f+o); K.append(np.full(len(f),2)); Wk.append(W2/W2.sum(1,keepdims=True)); o+=len(Y)
    return np.vstack(X),np.vstack(Fk),np.concatenate(K),np.vstack(Wk)
H10=os.path.dirname(os.path.abspath(__file__))
def void(n):
    """nothing: no light comes back out of the hood"""
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(0,0,0,1); e.inputs[1].default_value=0.; o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); return m
FOLD=.021
class Ghost:
    """one dark figure: a real body in gloves, trousers and boots, a raincoat that is calculated as cloth (bake10), a head without a face"""
    FL=None
    def __init__(s,n,cloth,hood=True,pipe=False):
        if Ghost.FL is None: Ghost.FL=flesh()
        X,F_,k,W_=Ghost.FL; s.sk=MN.Skin(X,W_); m=[restmap(leather(n+'_leather',(.0085,.0083,.0080) if pipe else (.0060,.0060,.0062),.50)),restmap(dark(n+'_tr',(.0045,.0045,.005),.7,0.,300.)),restmap(leather(n+'_boot',(.006,.006,.006),.55)),void(n+'_void')]; s.b=S6.meshobj(n+'_body',F_,len(X),m[0]); rested(s.b,X)
        for x in m[1:]: s.b.data.materials.append(x)
        s.b.data.polygons.foreach_set('material_index',k.astype('i4')); sb=s.b.modifiers.new('s','SUBSURF'); sb.levels=0; sb.render_levels=1
        c=np.load(os.path.join(H10,'coat.npz' if hood else 'coat_b.npz')); s.cs=CL.CS(c); s.c=S6.meshobj(n+'_coat',c['F'],len(c['V']),restmap(cloth)); rested(s.c,c['V']); q=s.c.modifiers.new('i','SMOOTH'); q.factor=.5; q.iterations=2; s.fo=Folds(c) if pipe else None; s.vg=s.c.vertex_groups.new(name='fold') if pipe else None; q=s.c.modifiers.new('f','DISPLACE') if pipe else None; s.fm=q
        if pipe: q.direction='NORMAL'; q.mid_level=0.; q.vertex_group='fold'; q.strength=0.
        q=s.c.modifiers.new('s','SUBSURF'); q.levels=0; q.render_levels=1; p=os.path.join(H10,'coat_A.npz' if pipe else 'coat_BB.npz'); s.sim=None
        if os.path.exists(p): z=np.load(p); s.sim=dict(i=z['i'],c=z['c'],X=z['X'])
        s.bank=PO.Bank('A' if pipe else 'B')
        for o in (s.c,s.b): o.pass_index=25 if pipe else 26
        s.p=tube(n+'_pipe',steel()) if pipe else None; s.o=[s.c,s.b]+([s.p] if pipe else [])
        if pipe: s.p.pass_index=24
    def show(s,on):
        for o in s.o: o.hide_render=not on
    def cloth(s,F,R,p):
        """how the coat hangs at film second F (None: not calculated)"""
        if s.sim is None: return None
        f=F*30; i=s.sim['i']; a=int(np.searchsorted(i,f+1e-3,'right'))-1; g=lambda k:s.sim['X'][k].astype('f4')+s.sim['c'][k]
        if a<0 or f-i[a]>=1: return None
        if f-i[a]<2e-3: return g(a)
        return None if a+1>=len(i) or i[a+1]-i[a]>1 else g(a)*(1-(f-i[a]))+g(a+1)*(f-i[a])
    def set(s,F):
        S=s.bank(F); s.show(S is not None); s.S=S
        if S is None: return
        R,p=MN.solve(S['D'],S['P'],S['H'],IX); S6.put(s.b,s.sk.put(R,p)); X=s.cloth(F,R,p); X=s.cs.put(R,p) if X is None else X; S6.put(s.c,X)
        if s.fo is not None:
            s.fm.strength=FOLD*float(np.clip((F-129.6)/.6,0,1))
            if s.fm.strength>0: [s.vg.add([i],float(w_),'REPLACE') for i,w_ in enumerate(s.fo(S['P'],IX))]
        if s.p and S['pipe'] is None: s.p.hide_render=True
        elif s.p: a,b=S['pipe']; s.p.matrix_world=M4.Translation(V(np.asarray(a,float).tolist()))@V(nz(np.array(b)-a).tolist()).to_track_quat('Z','Y').to_matrix().to_4x4()@M4.Scale(float(np.linalg.norm(np.asarray(b)-a))/N1.LP,4,V((0,0,1)))
OA=A.OA
GZ=.112                                                                                  # the thick sleeve lies between his hand and the arm
class Dan(Out,Daniel):
    def seat(s,t,T):
        """the first half's postures and some new ones"""
        H=OA.H; sh=T['sh']; o=[]; j=lambda a,f,q:a*np.array([A.noise(t,f,q),A.noise(t,f*1.1,q+3),A.noise(t,f*.9,q+6)])
        ex={1:dict(guard=H((-.10,.36,1.12),(-.42,.12,.90),(-.15,.96,-.10),'open',(.7,-.1,-.7)),cover=H((-.215,.235,1.100),(-.62,.02,.78),(-.10,.95,.15),'open',(.8,.0,-.6)),push=H((-.185,.40,1.045),(-.10,.30,.95),(-.05,.95,-.28),'open',(.7,-.2,-.7)),push2=H((-.175,.455,1.085),(-.14,.34,.93),(-.05,.93,-.34),'open',(.7,-.2,-.7)),froz=H((-.150,.300,.985),(-.30,.55,.78),(-.05,.80,-.60),'open',(.75,-.3,-.6)),froz2=H((-.130,.260,.965),(-.45,.40,.80),(-.10,.80,-.60),'open',(.75,-.3,-.6)),duck=H((-.072,.130,.782),(-.25,.35,.90),(-.10,.85,-.50),'open',(.8,-.3,-.6)),claw=dict(H((0,0,0),(-.70,-.52,.49),(-.35,-.62,-.70),'grip',(.7,.3,-.6)),p=sh+np.array([.205,.315,.020]))),
            -1:dict(cover=H((-.515,.225,1.115),(.60,.02,.80),(.10,.95,.12),'open',(-.8,.0,-.6)),push=H((-.545,.40,1.050),(.10,.30,.95),(.05,.95,-.28),'open',(-.7,-.2,-.7)),push2=H((-.52,.455,1.095),(.14,.34,.93),(.05,.93,-.34),'open',(-.7,-.2,-.7)),froz=H((-.600,.195,.865),(.30,.55,.78),(.05,.80,-.60),'open',(-.75,-.3,-.6)),froz2=H((-.615,.165,.855),(.45,.40,.80),(.10,.80,-.60),'open',(-.75,-.3,-.6)),duck=H((-.668,.112,.772),(.25,.35,.90),(.10,.85,-.50),'open',(-.8,-.3,-.6)),claw=dict(H((0,0,0),(.70,-.52,.49),(.35,-.62,-.70),'grip',(-.7,.3,-.6),side=-1),p=sh+np.array([-.205,.315,.020])))}
        F=t+A.X0; S=People.I.a.bank(F) if A.GLV1<F<A.CUT+.2 else None
        if S:                                                                            # his hands close round the arms that hold him, and push
            for sd,q,n in ((1,'l','gr'),(-1,'r','gl')):
                w,el=S['P'][IX['hand_'+q]],S['P'][IX['lowerarm_'+q]]; d=nz(w-el); c=w-d*(.115 if q=='l' else .125); a=nz(c-(sh+np.array([sd*.17,0,0]))); u=np.array([-sd*.30,.30,.90]); y=nz(u-d*(u@d)); z=a-y*(a@y); z=nz(z-d*(z@d)*.6); ex[sd][n]=dict(H((0,0,0),y,z,.5*fing('open')+.5*fing('grip'),(sd*.75,-.1,-.65),side=sd),p=c-y*.075-z*GZ); ex[sd]['o'+n]=dict(ex[sd][n],p=ex[sd][n]['p']+np.array([sd*.11,-.03,-.06]),f=fing('open'))
            S=People.I.b.bank(F)
            if S: w,el=S['P'][IX['hand_r']],S['P'][IX['lowerarm_r']]; d=nz(w-el); c=w-d*.10; z=np.array([-.15,-.95,-.10]); z=nz(z-d*(z@d)); y=nz(np.cross(z,d)); y=y if y[2]>0 else -y; ex[1]['claw']=dict(H((0,0,0),y,z,.45*fing('open')+.55*fing('grip'),(.8,.2,-.6)),p=c-y*.070-z*.082)
        for side,K in ((-1,A.LKP),(1,A.RKP)):
            g=lambda n:ex[side][n] if n in ex[side] else (OA.RP if side>0 else OA.LP)[n]
            for (a,x),(b,y) in zip(K,K[1:]):
                if t<=b: break
            p,q=g(x),g(y); u=float(OA.mj((t-a)/(b-a)))
            if x==y: h=dict(p=p['p'].copy(),y=p['y'],z=p['z'],f=p['f'],e=p['e'])
            else: G=OA.slerp(OA.frm(p),OA.frm(q),u); d=np.linalg.norm(q['p']-p['p']); fu=float(OA.mj((t-a)/(b-a)*1.25)); h=dict(p=p['p']*(1-u)+q['p']*u+np.array([0,-.10*d,.16*d])*math.sin(pi*u)*(1 if d>.12 and 'duck' not in (x,y) and y not in ('gl','gr') else 0),y=G[:,1],z=G[:,2],f=p['f']*(1-fu)+q['f']*fu,e=p['e']*(1-u)+q['e']*u)
            f=A.fearp(t); W_=('w','wl','wt','low','wi','lk1'); free=x not in W_ and y not in W_; h['p']=h['p']+(j(.0045,.6,side+2)+j(.0034*f,4.6,side+5) if free else j(.0012*f,5.,side+5)); h['f']=h['f']+.05*np.r_[np.repeat([A.noise(t,.5,i+side) for i in range(4)],3),np.zeros(5)]*(1 if free else .4)
            if free: h['f']=h['f']+.05*max(0,f-.5)*np.r_[np.repeat([A.noise(t,6.,i+side) for i in range(4)],3),np.zeros(5)]
            o.append(h)
        return o[0],o[1]
    def set(s,t):
        if t+A.X0>E9.BEG: return s.out(t,P8,A,N1,H6)
        T=Daniel.set(s,t); R=N1.fists(t+A.X0)
        if R:                                                                            # where the gloves hold it, the cloth is bunched up and pulled
            o=s.d.co; n=len(o.data.vertices); X=np.empty(n*3,'f4'); o.data.vertices.foreach_get('co',X); X=X.reshape(-1,3); Y=X.copy()
            for c,k,pl,dr in R:
                d=X-c; r=np.linalg.norm(d*[1,.8,1],axis=1); w=np.exp(-(r/.085)**2); Y+=(k*w)[:,None]*(-.45*d+np.array([0,.022,0]))+(pl*np.exp(-(r/.16)**2))[:,None]*np.array(dr); Y+=(k*.006*np.exp(-(r/.13)**2)*np.sin(np.arctan2(d[:,2],d[:,0])*7.))[:,None]*np.array([0,1.,0])
            B6.put(o,Y)
        return T
class People:
    I=None
    def __init__(s): People.I=s; s.d=Dan(); s.a=Ghost('A',S6.wetcoat('a_wet',(.0050,.0050,.0056),.50,.26),True,True); s.b=Ghost('B',dark('b_cloth',(.0035,.0035,.004),1.,0.,60.),False)
    def set(s,t): F=t+A.X0; s.T=s.d.set(t); s.a.set(F); s.b.set(F); return s
