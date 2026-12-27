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
class Ghost:
    """one dark figure: coat (with or without hood), trousers, gloves, a head without a face"""
    G=None; L=None
    def __init__(s,n,cloth,hood=True,pipe=False):
        if Ghost.G is None: Ghost.G=_coat(); Ghost.W=_coat(True); Ghost.L=LegsG()
        F=co.F if hood else co.F[(co.K!=2)[co.F].all(1)]; i,f=seam(co.V,F); u,k=np.unique(f,return_inverse=True); s.ci=i[u]; s.c=S6.meshobj(n+'_coat',k.reshape(-1,3),len(u),cloth); s.t=S6.meshobj(n+'_legs',Ghost.L.f,len(Ghost.L.G.X),dark(n+'_tr',(.0045,.0045,.005),.7)); b=fig.Body(); s.hv,hf=b.head(); s.h=S6.meshobj(n+'_head',hf,len(s.hv),dark(n+'_void',(.0012,.0012,.0014),1.)); s.hh={'r':H6.Hand(1),'l':H6.Hand(-1)}; lm=dark(n+'_leather',(.0075,.0075,.0080),.62,.06,260.); s.g={q:B6.meshobj(n+'_hand_'+q,s.hh[q].pose(**H6.P['grip']),s.hh[q].f,lm,s.hh[q].uv,1) for q in 'lr'}
        for o in (s.c,s.t,s.h,*s.g.values()): o.pass_index=25 if pipe else 26
        s.p=tube(n+'_pipe',steel()) if pipe else None; s.o=[s.c,s.t,s.h,*s.g.values()]+([s.p] if pipe else [])
        if pipe: s.p.pass_index=24
    def show(s,on):
        for o in s.o: o.hide_render=not on
    def set(s,S):
        s.show(S is not None); s.S=S
        if S is None: return
        D,P=S['D'],S['P']; S6.put(s.c,_put(Ghost.W if S.get('wide') else Ghost.G,s.ci,D,P)); S6.put(s.t,Ghost.L.G.put(D,P)); h=IX['Head']; n=IX['neck_01']; S6.put(s.h,(s.hv-[0,0,1.50])@D[h].T+P[n]+D[h]@np.array([0,.0,.045]))
        for q,(p,y,z,k) in S['H'].items():
            y=nz(y); z=nz(np.array(z)-y*(np.array(z)@y)); M=np.stack([np.cross(y,z),y,z],1); fd=nz(p-P[IX['lowerarm_'+q]]); f=M.T@fd; th=math.acos(max(-1,min(1,f[1]))); ax=np.cross([0,1.,0],f); B=np.eye(3) if np.linalg.norm(ax)<1e-5 else rot(ax,min(th,1.2)*.8); a,b=fing('open'),fing('tight'); c=a*(1-k)+b*k; v=s.hh[q].pose(curl=c[:12].reshape(4,3),thumb=c[12:16],spread=c[16],B=B)*1.08; B6.put(s.g[q],v@M.T+p)
        if s.p and S['pipe'] is None: s.p.hide_render=True
        elif s.p: a,b=S['pipe']; s.p.matrix_world=M4.Translation(V(np.asarray(a,float).tolist()))@V(nz(np.array(b)-a).tolist()).to_track_quat('Z','Y').to_matrix().to_4x4()
def _put(G,i,D,P):
    o=np.zeros((len(i),3))
    for k in range(4): j=G.I[i,k]; o+=G.W[i,k,None]*(np.einsum('nij,nj->ni',D[j],G.L[k][i])+P[j])
    return o
OA=A.OA
class Dan(Daniel):
    def seat(s,t,T):
        """the first half's postures and some new ones"""
        H=OA.H; sh=T['sh']; o=[]; j=lambda a,f,q:a*np.array([A.noise(t,f,q),A.noise(t,f*1.1,q+3),A.noise(t,f*.9,q+6)])
        ex={1:dict(guard=H((-.10,.36,1.12),(-.42,.12,.90),(-.15,.96,-.10),'open',(.7,-.1,-.7)),cover=H((-.215,.235,1.100),(-.62,.02,.78),(-.10,.95,.15),'open',(.8,.0,-.6)),push=H((-.185,.40,1.045),(-.10,.30,.95),(-.05,.95,-.28),'open',(.7,-.2,-.7)),push2=H((-.175,.455,1.085),(-.14,.34,.93),(-.05,.93,-.34),'open',(.7,-.2,-.7)),froz=H((-.150,.300,.985),(-.30,.55,.78),(-.05,.80,-.60),'open',(.75,-.3,-.6)),froz2=H((-.130,.260,.965),(-.45,.40,.80),(-.10,.80,-.60),'open',(.75,-.3,-.6)),claw=dict(H((0,0,0),(-.70,-.52,.49),(-.35,-.62,-.70),'grip',(.7,.3,-.6)),p=sh+np.array([.205,.315,.020]))),
            -1:dict(cover=H((-.515,.225,1.115),(.60,.02,.80),(.10,.95,.12),'open',(-.8,.0,-.6)),push=H((-.545,.40,1.050),(.10,.30,.95),(.05,.95,-.28),'open',(-.7,-.2,-.7)),push2=H((-.52,.455,1.095),(.14,.34,.93),(.05,.93,-.34),'open',(-.7,-.2,-.7)),froz=H((-.590,.300,.985),(.30,.55,.78),(.05,.80,-.60),'open',(-.75,-.3,-.6)),froz2=H((-.61,.260,.965),(.45,.40,.80),(.10,.80,-.60),'open',(-.75,-.3,-.6)),claw=dict(H((0,0,0),(.70,-.52,.49),(.35,-.62,-.70),'grip',(-.7,.3,-.6),side=-1),p=sh+np.array([-.205,.315,.020])))}
        F=t+A.X0; S=N1.one(F) if A.SN1-.1<F<A.CUT+.5 else None
        if S:                                                                            # his hands close round the arms that hold him, and push
            for sd,q,n in ((1,'l','gr'),(-1,'r','gl')):
                w,el=S['P'][IX['hand_'+q]],S['P'][IX['lowerarm_'+q]]; d=nz(w-el); c=w-d*(.115 if q=='l' else .125); a=nz(c-(sh+np.array([sd*.17,0,0]))); u=np.array([-sd*.30,.30,.90]); y=nz(u-d*(u@d)); z=a-y*(a@y); z=nz(z-d*(z@d)*.6); ex[sd][n]=dict(H((0,0,0),y,z,.5*fing('open')+.5*fing('grip'),(sd*.75,-.1,-.65),side=sd),p=c-y*.075-z*.070)
            S=N1.two(F)
            if S: w,el=S['P'][IX['hand_r']],S['P'][IX['lowerarm_r']]; d=nz(w-el); c=w-d*.10; z=np.array([-.15,-.95,-.10]); z=nz(z-d*(z@d)); y=nz(np.cross(z,d)); y=y if y[2]>0 else -y; ex[1]['claw']=dict(H((0,0,0),y,z,.45*fing('open')+.55*fing('grip'),(.8,.2,-.6)),p=c-y*.070-z*.072)
        for side,K in ((-1,A.LKP),(1,A.RKP)):
            g=lambda n:ex[side][n] if n in ex[side] else (OA.RP if side>0 else OA.LP)[n]
            for (a,x),(b,y) in zip(K,K[1:]):
                if t<=b: break
            p,q=g(x),g(y); u=float(OA.mj((t-a)/(b-a)))
            if x==y: h=dict(p=p['p'].copy(),y=p['y'],z=p['z'],f=p['f'],e=p['e'])
            else: G=OA.slerp(OA.frm(p),OA.frm(q),u); d=np.linalg.norm(q['p']-p['p']); fu=float(OA.mj((t-a)/(b-a)*1.25)); h=dict(p=p['p']*(1-u)+q['p']*u+np.array([0,-.10*d,.16*d])*math.sin(pi*u)*(1 if d>.12 else 0),y=G[:,1],z=G[:,2],f=p['f']*(1-fu)+q['f']*fu,e=p['e']*(1-u)+q['e']*u)
            f=A.fearp(t); W_=('w','wl','wt','low','wi','lk1'); free=x not in W_ and y not in W_; h['p']=h['p']+(j(.0045,.6,side+2)+j(.0034*f,4.6,side+5) if free else j(.0012*f,5.,side+5)); h['f']=h['f']+.05*np.r_[np.repeat([A.noise(t,.5,i+side) for i in range(4)],3),np.zeros(5)]*(1 if free else .4)
            if free: h['f']=h['f']+.05*max(0,f-.5)*np.r_[np.repeat([A.noise(t,6.,i+side) for i in range(4)],3),np.zeros(5)]
            o.append(h)
        return o[0],o[1]
    def set(s,t):
        T=Daniel.set(s,t); R=N1.fists(t+A.X0)
        if R:                                                                            # where the gloves hold it, the cloth is bunched up and pulled
            o=s.d.co; n=len(o.data.vertices); X=np.empty(n*3,'f4'); o.data.vertices.foreach_get('co',X); X=X.reshape(-1,3); Y=X.copy()
            for c,k,pl,dr in R:
                d=X-c; r=np.linalg.norm(d*[1,.8,1],axis=1); w=np.exp(-(r/.085)**2); Y+=(k*w)[:,None]*(-.45*d+np.array([0,.022,0]))+(pl*np.exp(-(r/.16)**2))[:,None]*np.array(dr); Y+=(k*.006*np.exp(-(r/.13)**2)*np.sin(np.arctan2(d[:,2],d[:,0])*7.))[:,None]*np.array([0,1.,0])
            B6.put(o,Y)
        return T
class People:
    def __init__(s): s.d=Dan(); s.a=Ghost('A',S6.wetcoat('a_wet',(.0050,.0050,.0056),.50,.26),True,True); s.b=Ghost('B',dark('b_cloth',(.0035,.0035,.004),1.,0.,60.),False)
    def set(s,t): F=t+A.X0; s.T=s.d.set(t); s.a.set(N1.one(F)); s.b.set(N1.two(F)); s.b.t.hide_render=True; return s
