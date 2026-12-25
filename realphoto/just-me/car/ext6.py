"""the world outside the side window, for the map of road6.py.  python ext6.py truck|door still OUT T.. | truck|door run STEP OF -> ../film/truck6|door6/FFFFF.npz"""
import sys,os,time,math; HERE=os.path.dirname(os.path.abspath(__file__)); OLD=os.path.join(HERE,'../../n5/car'); os.chdir(OLD); sys.path[:0]=[os.path.join(HERE,'../film'),OLD]; import numpy as np,car,bpy; from car import *; import tl as T,dn
OUT=os.path.join(HERE,'../film/'); CF=880.; EYE0=np.array([-.37,0,1.165]); PPD=CF*pi/180; MX=lambda lon:700+CF*np.radians(np.asarray(lon)-3); MY=lambda lat:914-CF*np.radians(lat)
def ang(P): q=np.atleast_2d(P)-EYE0; return np.degrees(np.arctan2(q[:,0],q[:,1])),np.degrees(np.arctan2(q[:,2],np.hypot(q[:,0],q[:,1]))),np.linalg.norm(q,axis=1)
def view(lon,lat,k,eye=EYE0):
    s=bpy.context.scene
    for c in list(bpy.data.cameras): bpy.data.cameras.remove(c)
    c=bpy.data.cameras.new('pano'); o=bpy.data.objects.new('pano',c); s.collection.objects.link(o); s.camera=o; c.type='PANO'; q=c if hasattr(c,'panorama_type') else c.cycles; q.panorama_type='EQUIRECTANGULAR'; q.longitude_min,q.longitude_max=[math.radians(x) for x in lon]; q.latitude_min,q.latitude_max=[math.radians(x) for x in lat]; c.clip_start=.01; o.matrix_world=M4.Translation(V(tuple(eye)))@M4.Rotation(pi/2,4,'X'); s.render.resolution_x=max(8,round((lon[1]-lon[0])*PPD*k)); s.render.resolution_y=max(8,round((lat[1]-lat[0])*PPD*k)); s.render.use_border=False
def take(lon,lat,G,k,**kw):
    view(lon,lat,k); s=bpy.context.scene; f='e_tmp%d.exr'%os.getpid(); exr(f); s.render.filepath=os.path.abspath(f); bpy.ops.render.render(write_still=True); L,a=dn.layers(f,G); os.remove(f); return dict(box=np.array([round(float(MX(lon[0]))),round(float(MX(lon[1]))),round(float(MY(lat[1]))),round(float(MY(lat[0])))]),a=a.astype('f2'),abs=1,**{g:np.minimum(L[g],6e4).astype('f2') for g in L},**kw)
# ---------- the truck ----------
class Truck:
    G=('amb','head','haz','mark','tail'); K=.55
    def __init__(s,spp,th):
        import truck as K; s.K_=K; s.o,s.s=K.stage(.3,spp); s.s.render.threads=th; K.X0=-2.92; s.J=list(range(int((T.PASS-.42)*30),int((T.PASS+(K.LEN+60)/K.VT)*30)+1))
        for q in (-1,1): lamp('AREA','sd%d'%q,(-.98,q*1.9,.70),(-2.4,q*1.2,1.0),7,.10,.06,'haz')                # the side lamps of his car
    def shot(s,i):
        K=s.K_; t=i/30.; y=K.ty(t); s.o.animation_data_clear()
        for f,yy in ((0,y-K.VT/30),(1,y),(2,y+K.VT/30)): s.o.location=(K.X0,yy,0); s.o.keyframe_insert('location',frame=f)
        try: F=s.o.animation_data.action.fcurves
        except AttributeError: F=[c for L in s.o.animation_data.action.layers for st in L.strips for b in st.channelbags for c in b.fcurves]
        for c in F: [setattr(p,'interpolation','LINEAR') for p in c.keyframe_points]
        s.s.frame_set(1); r=y-K.LEN; P=np.array([(K.X0+a*1.45,b,c) for a in (-1,1) for b in np.linspace(r-.6,y+.6,60) for c in (0,1.2,4.2)]); lo,la,_=ang(P); lo0,lo1=max(-116.,lo.min()-1.5),min(6.,lo.max()+1.5); la0,la1=max(-22.,la.min()-1),min(44.,la.max()+1)
        l,m,d=ang(np.array([(K.X0+a,r,1.02) for a in (-1.12,-.92,.92,1.12)])); tails=np.array([(float(MX(a)),float(MY(b)),.062/max(q,.5)*CF if r>1.2 else 0) for a,b,q in zip(l,m,d)])
        if lo1-lo0<.4 or la1-la0<.4: return dict(empty=1,tails=tails,box=np.zeros(4,int))
        k=s.K if lo1-lo0>14 else min(1.,s.K*1.6); return take((lo0,lo1),(la0,la1),s.G,k,tails=tails)
# ---------- the man at the driver's window ----------
class Door:
    G=('amb','haz','rim','spill'); K=.8
    def __init__(s,spp,th):
        import man as N; s.N=N; s.M,s.s=N.stage(.3,spp); s.s.render.threads=th; s.M.head.data.materials[0]=mat('dark',(.004,.004,.0045),.6); s.J=list(range(int((T.KNOCK[0]-.42)*30),int((T.OPEN+.95)*30)+1))
        for n in ('hoodtop','sp','h-1','h1','r-1','r1'):
            if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
        lamp('AREA','hf',(-1.02,1.5,.72),(-1.5,.4,1.2),16,.12,.10,'haz'); lamp('AREA','hb',(-1.02,-2.2,.80),(-1.5,.2,1.3),16,.12,.10,'haz'); lamp('AREA','rf',(-3.0,2.6,1.2),(-1.4,.3,1.4),40,1.6,1.4,'rim'); lamp('AREA','rb',(-3.0,-2.4,1.2),(-1.4,.3,1.4),40,1.6,1.4,'rim'); lamp('AREA','sp',(-.86,.25,1.12),(-1.5,.35,1.35),2.4,.35,.25,'spill')
    def pose(s,t):
        N=s.N; ez=N.ez; k=T.KNOCK; a=k[0]-.42; hit=0.
        for q in k: hit=max(hit,ez(t,[(q-.13,0),(q-.055,1),(q,0)]))
        ar=ez(t,[(a,0),(k[0]-.10,1)]); bk=ez(t,[(T.RUN+.10,0),(T.OPEN+.30,1.)]); go=ez(t,[(T.OPEN+.35,0),(T.OPEN+.95,1)]); j=lambda a,f,p:a*(math.sin(t*f+p)+.5*math.sin(t*f*1.73+p*2)); x=-1.96+.20*ar-.45*bk-.5*go; y=.95-.62*ar+.10*bk+1.6*go; L=.12+.60*ar-.50*bk+j(.012,5,0)
        look=ez(t,[(k[2]+.10,0),(k[2]+.45,1),(T.RUN+.1,1),(T.RUN+.4,0)])                          # his light goes to the back seat, then to the forest
        def w(side,fw,up): c,s_=math.cos(L),math.sin(L); return np.array([side,-(fw*c-(up-.93)*s_),.93+fw*s_+(up-.93)*c])          # a place in the world -> the same place for a body that leans
        q=1-(1-ar)*.5; tor=(w(.24+j(.010,9,0),.60*q,1.30+j(.010,11,1)-.03*look)*(1-bk)+w(.36,.34,1.24)*bk); sl=w(-.24,(.60+.23*hit)*q,1.27+.05*hit)*(1-bk)+w(-.36,.12,1.00)*bk
        p=dict(root=(x,y,.02*abs(math.sin((t-a)*9))*(1-ar)+.03*abs(math.sin((t-T.OPEN)*9))*go),yaw=math.pi/2-.9*go*1.2,flat=(1-bk)*.9,lean=L,side=.05*math.sin(t*2.1)+.05*look,twist=.10*look-.12*(1-look)*ar,hand={1:tor,-1:sl},elb={1:(.6,.2,-.6),-1:(-.6,.2,-.6)},head=(.22-.22*bk,-.34*look+.05*math.sin(t*3.),.06*math.sin(t*2.3)))
        aim=EYE0*(1-look)+np.array([-.25,-1.0,1.05])*look; aim=aim*(1-bk)+np.array([-3.,6.,1.2])*bk; g=(.42+.58*(1-look))*(1-bk)*ez(t,[(a,.3),(a+.2,1)])+.05*bk; return p,aim,g
    def shot(s,i):
        t=i/30.; p,aim,g=s.pose(t); s.M.set(p,aim); o=s.M.coat; P=np.zeros(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',P); P=P.reshape(-1,3)[::15]; lo,la,_=ang(P); L=(max(-116.,lo.min()-4),min(10.,lo.max()+4)); l,m,d=ang(s.M.lens); return take(L,(max(-24.,la.min()-1),min(44.,la.max()+4)),s.G,s.K,lens=np.array([float(MX(l[0])),float(MY(m[0])),17./float(d[0]),g]))
if __name__=='__main__':
    a=sys.argv; W=dict(truck=Truck,door=Door)[a[1]](int(os.environ.get('SPP','20')),int(os.environ.get('TH','2'))); dr=OUT+a[1]+'6/'; os.makedirs(dr,exist_ok=True)
    J=[int(round(float(x)*30)) for x in a[3:]] if a[2]=='still' else [i for i in W.J if i%int(a[3])==int(a[4])]
    for i in J:
        f=f'{dr}{i:05d}.npz'
        if os.path.exists(f) and a[2]!='still': continue
        t0=time.time(); np.savez(f+'.tmp.npz',**W.shot(i)); os.replace(f+'.tmp.npz',f); print('EXT',a[1],i,round(time.time()-t0,1),flush=True)
