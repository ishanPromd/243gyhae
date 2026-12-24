"""The other man: he walks (joint angles of real human gait), breathes, shifts his weight; lit by the lamps, never by the phone. One layer per frame.
python walker.py OUTDIR FIRST LAST STEP     (run where glb/ is)"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0,os.environ.get('MAN','.'))
import mitsuba as mi; mi.set_variant('llvm_ad_rgb'); import numpy as np,cv2,time
import man as MN; _sub=MN.sub; MN.sub=lambda p,k=1:_sub(p,1); _cl=MN.cloth; MN.cloth=lambda p,gain,snow=None,tint=(1,1,1),rough=.9:_cl(p,gain*(.27 if gain>.4 else .20),snow,tuple(.6+.4*c for c in tint),1.); from man import parts,bs,R; from glb import mesh; import wmotion as M; from world_geo import *
sst=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
# ---- normal walking, percent of a stride (heel strike = 0): hip flexion, knee flexion, ankle up ----
Q=np.arange(0,101,5); HIP=[27,27,25,21,16,11,6,1,-4,-8,-11,-10,-5,3,12,20,26,30,31,29,27]; KNEE=[4,10,17,18,16,12,9,6,5,7,12,22,35,50,59,60,52,38,22,8,4]; ANK=[1,-4,-3,2,5,7,8,10,11,9,2,-10,-18,-13,-6,-1,1,1,1,1,1]
cyc=lambda a,p: np.interp((p%1)*100,Q,a)
def rx(V,N,w,a,c):
    """bend everything with weight w by angle a (deg, per point) round the x axis through c=(y,z)"""
    th=np.radians(a*w); co,si=np.cos(th),np.sin(th); y,z=V[:,1]-c[0],V[:,2]-c[1]; V=V.copy(); N=N.copy(); V[:,1],V[:,2]=c[0]+co*y-si*z,c[1]+si*y+co*z; n1,n2=N[:,1].copy(),N[:,2].copy(); N[:,1],N[:,2]=co*n1-si*n2,si*n1+co*n2; return V,N
def ry(V,N,a,w=1.):
    th=np.radians(a*w)*np.ones(len(V)); co,si=np.cos(th),np.sin(th); V=V.copy(); N=N.copy(); x,z=V[:,0].copy(),V[:,2].copy(); V[:,0],V[:,2]=co*x+si*z,-si*x+co*z; x,z=N[:,0].copy(),N[:,2].copy(); N[:,0],N[:,2]=co*x+si*z,-si*x+co*z; return V,N
HY,KY,AY=.92,.50,.09
def pose(P,ph,g,t):
    """rest pose -> step phase ph (0..1 = one stride), g = how much he walks; returns posed parts and where the soles are"""
    k=.92*g; ang=[[cyc(a,ph+o)*k+b*(1-g) for a,b in((HIP,0.),(KNEE,3.),(ANK,0.))] for o in(0.,.5)]; out=[]; sole=[]; br=np.sin(t*2*np.pi/3.4); sway=.012*np.sin(t*2*np.pi/6.1)*(1-g); tw=5.5*np.sin(2*np.pi*ph)*g
    for p,d,sn,kind in P:
        V,N=p['V'].astype(float),p['N'].astype(float); x=V[:,0]; s=sst(x,-.035,.035); mixa=lambda j: ang[0][j]*s+ang[1][j]*(1-s); y=V[:,1].copy()
        if kind=='legs':
            V,N=rx(V,N,1-sst(y,AY-.02,AY+.06),-mixa(2),(AY,-.01)); V,N=rx(V,N,1-sst(y,KY-.07,KY+.07),mixa(1),(KY,.01)); V,N=rx(V,N,1-sst(y,HY-.16,HY+.04),-mixa(0),(HY,0.))
            for q in(x>0,x<=0): f=q&(y<.03); sole.append((V[f,1].min(),V[f,2].mean()))
        else:
            aw=sst(np.abs(x),.205,.265)*(1-sst(y,1.36,1.47)); sg=np.sign(x); fw=np.where(sg>0,-1.,1.)*np.sin(2*np.pi*ph+.25)*11*g+2.; V,N=rx(V,N,aw,-fw,(1.42,-.02))
            hw=(1-aw)*(1-sst(y,.72,1.08))*.62; h2=ang[0][0]*sst(x,-.16,.16)+ang[1][0]*(1-sst(x,-.16,.16)); V,N=rx(V,N,hw,-h2,(1.05,0.))
            V[:,1]+=.004*br*sst(y,1.0,1.4); V[:,2]+=.004*br*sst(y,1.1,1.3)*(1-sst(y,1.45,1.6))
        up=sst(V[:,1],.95,1.35); V,N=ry(V,N,tw*up-tw*.6*(1-up)); V,N=rx(V,N,sst(V[:,1],.9,1.7),3.+3.*g,(.95,0.)); V[:,0]+=(sway+.018*np.sin(2*np.pi*ph)*g)*sst(V[:,1],.0,.95)
        if kind=='head': V,N=rx(V,N,1.,7.+1.5*np.sin(t*.9),(1.50,-.02)); V,N=ry(V,N,3.*np.sin(t*.55)-tw*.5)
        out.append((dict(p,V=V.astype('f4'),N=N.astype('f4')),d,sn))
    return out,sole
def rest():
    pr,_=parts(down=(45,45),fwd=(5,3),elbow=(20,22),inn=(8,8)); o=[]
    for i,(p,d,sn) in enumerate(pr):
        nm=p['name']; kind='legs' if 'M_Jeans' in nm else 'body' if nm.startswith('Object') and nm!='Object_1' or nm.startswith('glove') else 'head'
        if sn is not None: sn=np.clip(sn*sst(p['V'][:,1],1.36,1.50)*sst(p['N'][:,1],.55,.95)*.5,0,.45)                         # snow only where it would really lie: hood and shoulders
        if kind!='legs':                                                               # tired shoulders, not a coat hanger
            V=p['V'].copy(); a=np.abs(V[:,0]); V[:,1]-=(.055*sst(a,.09,.24)*sst(V[:,1],1.15,1.40)*(kind=='body')); p=dict(p,V=V)
        if kind=='head' and d.get('type')=='principled' and p.get('img') is not None and nm!='Object_1': d=dict(d,base_color={'type':'rgb','value':[.05,.04,.035]})
        o.append((p,d,sn,kind))
    return o
def track(P,dt=1/60,speed=1.45):
    """how far each instant of a stride carries him, so the standing foot never slides"""
    ph=np.linspace(0,1,41); L=[pose(P,p,1.,0.)[1] for p in ph]; z=[0.]
    for a,b in zip(L,L[1:]): j=int(np.argmin([a[0][0],a[1][0]])); z.append(z[-1]+a[j][1]-b[j][1])
    return ph,np.array(z)
if __name__=='__main__':
    OUT=sys.argv[1]; os.makedirs(OUT,exist_ok=True); fr=[int(v) for v in sys.argv[3].split(',')] if sys.argv[2]=='--frames' else list(range(int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]))); P=rest(); only=[q for q in P if q[3]=='legs']; ph_,z_=track(only); LEN=z_[-1]; print('metres in one stride',round(LEN,2),flush=True); SPD=.80                      # strides per second
    T=mi.ScalarTransform4f; FT=1920/2/np.tan(np.radians(33))
    # where he is: walk backwards in time from the place he stops at
    tt=np.arange(M.WALK[0],M.WALK[1]+.6,1/120); g_=1-M.ss(tt,M.WALK[1]-.35,M.WALK[1]+.35); pp=np.cumsum(SPD*g_)/120; adv=LEN*np.floor(pp)+np.interp(pp%1,ph_,z_)*1.; adv*=1; ZSTOP=20.6
    for n in fr:
        if os.path.exists(f'{OUT}/{n:04d}.npz'): continue
        t0=time.time(); t=n/M.FPS; q=M.man(t)
        if q is None: continue
        if q['still']: x,z,ph,g=q['x'],q['z'],.02,0.
        else: k=min(len(tt)-1,int((q['t']-M.WALK[0])*120)); z=ZSTOP+adv[-1]-adv[k]; ph,g=pp[k],q['g']; x=.10+.35*(1-(z-ZSTOP)/8)*.6
        body,_s=pose(P,ph,g,t); lo=min(p['V'][p['V'][:,1]<.35][:,1].min() for (p,_,_),k_ in zip(body,P) if k_[3]=='legs'); foot=grav(np.array([x,ground_y(z),z])); C=cam(M.pos(t)); RR=rot(*np.radians(M.look(t))); f=FT*M.zoom(t); yaw=float(np.degrees(np.arctan2(C[0]-x,z-C[2])))*.8; sh={}
        for i,(p,d,sn) in enumerate(body): Y=R('y',yaw); sh[f'm{i}']=mesh(dict(p,V=((p['V']-[0,lo,0])@Y.T+foot).astype('f4'),N=(p['N']@Y.T).astype('f4'),attr=sn),bs(d,sn))
        Cg=grav(C); Rg=GRAV@RR@np.diag([-1.,-1.,1.]); W2=np.eye(4); W2[:3,:3]=Rg; W2[:3,3]=Cg; pr=lambda X:(lambda v:(v[0]/v[2]*f+540,v[1]/v[2]*f+960))(RR.T@(X-C)); fx,fy=pr(np.array([x,ground_y(z),z])); ppm=f/(z-C[2]); w0,w1,h0,h1=1.5,1.5,2.05,(1.3 if q['still'] else .5); x0,x1,y0,y1=[int(v) for v in(fx-w0*ppm,fx+w1*ppm,fy-h0*ppm,fy+h1*ppm)]; x0,y0,x1,y1=max(x0,0),max(y0,0),min(x1,1080),min(y1,1920)
        if x1-x0<8 or y1-y0<8: continue
        st=M.lamp(t); act=[k for k in range(3) if st[k]>0]; key=(act or [0])
        def go(ob,Ls,rgba=False,spp=48):
            Lt={f'l{j}':{'type':'sphere','center':[float(v) for v in grav(np.array(l))],'radius':.20,'e':{'type':'area','radiance':20.*b}} for j,(l,b) in enumerate(Ls)}
            sc=mi.load_dict({'type':'scene','i':{'type':'path','max_depth':3},**ob,**Lt,'s':{'type':'perspective','fov':float(2*np.degrees(np.arctan(960/f))),'fov_axis':'y','to_world':T(W2),'film':{'type':'hdrfilm','width':1080,'height':1920,'crop_offset_x':x0,'crop_offset_y':y0,'crop_width':x1-x0,'crop_height':y1-y0,'pixel_format':'rgba' if rgba else 'rgb','component_format':'float32'},'sampler':{'type':'independent','sample_count':spp}}}); return np.array(mi.render(sc,seed=n))
        gd={'g':{'type':'rectangle','to_world':T().translate([float(v) for v in foot]).rotate([1,0,0],-90+(-2. if z>12.1 else 0)).scale(60),'b':{'type':'diffuse','reflectance':{'type':'rgb','value':[.82,.85,.90]}}}}
        a=go(sh,[],True,32)[...,3]; o=dict(a=a.astype('f2'),box=np.array([x0,y0]),z=z,foot=np.array([fx,fy]),ppm=ppm)
        for k in key: both,no=go({**sh,**gd},LAMPS[k]),go(gd,LAMPS[k],spp=16); o[f'm{k}']=both[...,::-1].astype('f4'); nn=no.mean(-1); o[f'n{k}']=float(np.median(nn[max(0,int(fy)-y0-6):int(fy)-y0+6])) ; r_=np.clip(cv2.GaussianBlur(both.mean(-1),(0,0),1.)/np.maximum(cv2.GaussianBlur(nn,(0,0),1.),1e-9),0,1); o[f's{k}']=np.where(nn>.02*max(o[f'n{k}'],1e-9),r_,1.).astype('f2')
        np.savez(f'{OUT}/{n:04d}.npz',**o); print(n,'z',round(float(z),1),(x1-x0,y1-y0),round(time.time()-t0,2),flush=True)
