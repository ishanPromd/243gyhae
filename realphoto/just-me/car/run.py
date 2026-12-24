"""the two people running away down the road, seen from behind; plus the one who walks towards us. python run.py [names] -> run/<who><frame>.npz"""
import sys,os; sys.path.insert(0,'.'); sys.path.insert(0,'../film5'); import car,bpy,math,numpy as np,time; from car import *; import fig,dn
from fig import sm,rot; from man import meshobj,put,wetcoat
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
def cloth(n,c,r=.8): m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; return m
class Person:
    def __init__(s,who):
        s.who=who; hood=who!='d'; s.c=fig.Coat(hood); b=fig.Body(); s.l=Legs(); s.o=meshobj('c',s.c.F,len(s.c.V),wetcoat('w') if hood else cloth('jacket',(.055,.062,.075),.75)); s.o.modifiers.new('w','WELD').merge_threshold=.0004; s.p=meshobj('p',s.l.f,len(s.l.v),cloth('tr',(.018,.020,.026),.7)); s.hv,hf=b.head(); s.h=meshobj('h',hf,len(s.hv),cloth('sk2',(.22,.14,.105),.6) if not hood else cloth('sk',(.02,.015,.012))); s.hr=None
        if not hood:                                                                     # short hair
            v=s.hv; m=(v[:,2]>1.70)|((v[:,1]>.015)&(v[:,2]>1.585)); f=hf[m[hf].all(1)]; u,i=np.unique(f,return_inverse=True); q=v[u]; c=np.array([0,v[v[:,2]>1.7][:,1].mean(),1.69]); d=q-c; rn=np.random.default_rng(3); g=1.10+.035*np.sin(d[:,0]*190+d[:,2]*90)*np.sin(d[:,1]*160)+.02*rn.random(len(q)); s.hq=c+d*np.stack([g,g,g*1.03],-1); s.hr=meshobj('hr',i.reshape(-1,3),len(q),cloth('hairm',(.020,.013,.008),.55))
        s.hd={g:(lambda q:(q[0],meshobj('n%d'%g,q[1],len(q[0]),cloth('hn%d'%g,(.20,.13,.10) if not hood else (.012,.012,.012)))))(b.hand(g)) for g in (-1,1)}
    def set(s,ph,run,back=True):
        a=ph; L=[]; Kn=[]; An=[]
        for q in (0,math.pi):
            u=a+q; hp=run*(.18+.72*math.sin(u))+(1-run)*(.03+.40*math.sin(u)); kn=run*(.28+1.05*max(0,math.sin(u+1.75))**1.2)+(1-run)*(.06+.75*max(0,math.sin(u+1.9))**2); L.append(hp); Kn.append(kn); An.append(-.25*math.sin(u-.6)*run+.1)
        X=s.l.pose(L,Kn,An); low=X[:,2].min(); fly=run*.05*max(0,math.sin(2*a+.6)); X[:,2]+=-low+fly; lean=-.0+(.20*run+.03); dz=-low+fly
        arm={}
        for g,u in ((-1,a+math.pi),(1,a)): w=math.sin(u); arm[g]=(g*(.27-.05*run*max(0,w)),-(.05+.30*w)*run-.13*w*(1-run)-.10*run,(.98+.20*max(0,w)+.06*run)*run+(1-run)*.82)
        if s.who=='m' and run>.5: arm[1]=(.36,-.18-.10*math.sin(a),1.08+.06*math.sin(2*a))
        V,H=s.c.pose(root=(0,0,dz),lean=lean,side=.03*math.sin(a),twist=.14*math.sin(a)*run,hand=arm,elb={g:(g*.3,.8,-.3) for g in (-1,1)}); hv=(s.hv-[0,0,1.50])@s.c.HR.T+s.c.HN+s.c.HR@np.array([0,.0,-.03]); B=np.diag([-1,-1,1]) if back else np.eye(3); put(s.o,V@B); put(s.p,X@B); put(s.h,hv@B)
        if s.hr: put(s.hr,((s.hq-[0,0,1.50])@s.c.HR.T+s.c.HN+s.c.HR@np.array([0,.0,-.03]))@B)
        for g,(v,o) in s.hd.items(): P,R=H[g]; q=fig.curl(v,.07,1.7,.03,g); put(o,(q@R.T+P-R@np.array([0,0,-.015]))@B)
def main(names):
    os.makedirs('run',exist_ok=True); PX=300.; W_,H_=420,740
    for who in names:
        reset(); mats(); p=Person(who); s=bpy.context.scene; c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); s.collection.objects.link(o); s.camera=o; D=9.; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.lens=36*PX*D/H_; o.matrix_world=M4.Translation((0,-D,1.05))@M4.Rotation(pi/2,4,'X'); c.shift_y=(1.2-.98)*0; s.render.resolution_x,s.render.resolution_y=W_,H_; cycles(24,int(os.environ.get('TH','2')),False); s.cycles.max_bounces=3; vl=s.view_layers[0]; [vl.lightgroups.add(name=g) for g in ('amb','haz','head')]; s.world.lightgroup='amb'; b=s.world.node_tree.nodes['Background']; b.inputs[0].default_value=(1,1,1,1); b.inputs[1].default_value=1.; s.render.film_transparent=True
        for q in (-1,1): lamp('AREA','h%d'%q,(q*1.0,-5.,.66),(0,0,1.0),75,.25,.2,'haz'); lamp('AREA','b%d'%q,(q*.7,-8.,.62),(0,0,.75),330,.2,.15,'head')
        exr(f'run_tmp{os.getpid()}.exr'); foot=H_/2+1.05*PX
        for j in [*range(14)]+(['s'] if who!='w' else []):
            t0=time.time(); p.set(0. if j=='s' else j/14*2*pi,0. if (j=='s' or who=='w') else 1.,back=(who!='w' and j!='s')); s.render.filepath=os.path.abspath(f'run_tmp{os.getpid()}.exr'); bpy.ops.render.render(write_still=True); L,a=dn.layers(f'run_tmp{os.getpid()}.exr',('amb','haz','head')); np.savez(f'run/{who}{j:02d}.npz' if j!='s' else f'run/{who}s.npz',a=a.astype('f2'),px=PX,foot=foot,**{g:L[g].astype('f2') for g in L}); print('RUN',who,j,round(time.time()-t0,1),flush=True)
            if len(sys.argv)>2 and sys.argv[2]=='test' and j==4: break
if __name__=='__main__': main(sys.argv[1].split(','))
