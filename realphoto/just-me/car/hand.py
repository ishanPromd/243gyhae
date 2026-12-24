"""the gloved hands of whoever sits there at the end. python hand.py still T.. | part STEP OF -> hand/FFFFF.npz (only the frames in which something moves; film.py holds the last one)"""
import sys,os; sys.path.insert(0,'.'); import car,bpy,math,numpy as np,time,json; from car import *; import fig,dn,tl as T,road
from man import meshobj,put,wetcoat,V3; from fig import sm; Q=mathutils.Quaternion
Fw=np.array(frame(WC,0.,WT)); Xw,Yw,Zw=Fw[:3,0],Fw[:3,1],Fw[:3,2]; O=Fw[:3,3]; BT=np.array([-.158,.787,.870]); n3=lambda v:np.asarray(v,float)/np.linalg.norm(v)
G=('amb','disp','clu','btn','haz','head','dome')
import rig
TUBE=.0165; HA={g:rig.Hand(g) for g in (-1,1)}
def local(g,p): return np.array([-g*p[0],p[1],p[2]])                                       # palm side, thumb side (-), fingers (-)
def rimgrip(g,deg,out=0.,op=0.):
    """hand closed around the rim at an angle; out: how far it hovers away from it; op: how open the fingers are"""
    a=math.radians(deg); rad=Xw*math.cos(a)+Yw*math.sin(a); C=O+rad*.181; up=np.cross(Zw,rad); up=up if up[2]>0 else -up; f=n3(-.93*Zw+.10*up+.30*np.array([0,0,1.])); x=n3(-rad-f*(-rad@f)); z=-f; R=np.stack([-g*x,np.cross(z,-g*x),z],1); an=np.array(rig.GRIP)*(1-op)+np.array(rig.OPENED)*op
    return C-R@local(g,(-.004,-.012,-.103))+(rad*.75+Zw*.65)*out,R,an,np.array([.10*(1-op),.12*(1-op)])
ELB={-1:np.array([.16,-.12,.72]),1:np.array([-.80,-.10,.74])}
def poses():
    S=T.START; Rr=rimgrip(-1,16); Lr=rimgrip(1,164); f=n3((-.36,.90,-.10)); x=n3(np.array([-.45,-.15,-1.])-f*(np.array([-.45,-.15,-1.])@f)); z=-f; R=np.stack([x,np.cross(z,x),z],1); an=np.array(rig.POINT); th=np.array([.35,.25]); v=HA[-1].pose(an,th); tip=v[np.argsort(v[:,2])[:14]].mean(0); W=BT-R@tip-f*.004; up=np.array([.03,-.075,.030])
    r0=(np.array([.22,.10,.80]),R,np.array(rig.OPENED),th*0); near=(W+up,R,an,th); push=(W,R,an,th); back=(W+up*1.5,R,(an+np.array(rig.OPENED))/2,th*.4); hov=rimgrip(-1,16,.055,.8)
    return {-1:[(S-1.25,r0),(S-.62,near),(S-.30,near),(S-.05,push),(S+.22,push),(S+.46,back),(S+.86,hov),(S+1.12,Rr)],1:[(0,Lr),(1,Lr)]}
PO=poses()
def at(t,g):
    P=PO[g]
    if t<=P[0][0]: return P[0][1]
    for (a,x),(b,y) in zip(P,P[1:]):
        if t<=b: k=float(sm(np.float64(t),a,b)); q=Q(mathutils.Matrix(x[1]).to_quaternion()).slerp(mathutils.Matrix(y[1]).to_quaternion(),k); return x[0]*(1-k)+y[0]*k,np.array(q.to_matrix()),x[2]*(1-k)+y[2]*k,x[3]*(1-k)+y[3]*k
    return P[-1][1]
NU,NV=40,60; SF=np.array([(j*NU+i,j*NU+(i+1)%NU,(j+1)*NU+(i+1)%NU) for j in range(NV-1) for i in range(NU)]+[(j*NU+i,(j+1)*NU+(i+1)%NU,(j+1)*NU+i) for j in range(NV-1) for i in range(NU)])
def arm(t,g):
    """glove and wet sleeve of one arm"""
    W,R,an,th=at(t,g); H=HA[g]; E=ELB[g]; A=W+R@H.w; d=n3(E-A); dl=R.T@d; v=H.pose(an,th,n3(dl*.75+H.arm*.25)); P=v@R.T+W; d0=n3(R@n3(dl*.75+H.arm*.25)); A=A+d0*.006; M=A+d0*.45*np.linalg.norm(E-A)
    U=np.linspace(0,1,NV)[:,None]; C=(1-U)**2*A+2*U*(1-U)*M+U*U*E; D=np.gradient(C,axis=0); D/=np.linalg.norm(D,axis=1)[:,None]; X=np.cross(D,np.array([0,0,1.])); X/=np.linalg.norm(X,axis=1)[:,None]; Y=np.cross(X,D); a=np.linspace(0,2*np.pi,NU,endpoint=False); u=U[:,0]; rad=.0405+.020*u**.8; rad=rad+.0035*np.exp(-((u-.035)/.016)**2)-.0040*np.exp(-(u/.012)**2); S=[]
    for j in range(NV):                                                                  # folds that run around the arm, deeper near the elbow and above the cuff
        fo=.050*np.sin(u[j]*58+1.6*np.cos(a+1.)+.7*np.sin(2*a))*(.35+.65*u[j])+.030*np.sin(u[j]*97+2.3*np.sin(a))*min(1,u[j]*8)+.035*np.sin(3*a+7*u[j]); k=rad[j]*(1+fo*min(1,.2+u[j]*9)); S.append(C[j]+(X[j][None]*np.cos(a)[:,None]*1.06+Y[j][None]*np.sin(a)[:,None]*.94)*k[:,None])
    return P,H.f,np.vstack(S)
class Hands:
    def __init__(s):
        lea=mat('glove',(.012,.0115,.011),.42,bump=(520,.35,'grain'),coat=.15); s.h={}; sl=wetcoat('sleeve',(.010,.0105,.012),.45,.6)
        for g in (-1,1):
            f=HA[g].f; o=meshobj('H%d'%g,f,len(HA[g].v),lea); o.modifiers.new('w','WELD').merge_threshold=.0004; q=o.modifiers.new('d','DISPLACE'); q.strength=.0022; q.mid_level=0; q=o.modifiers.new('s','SUBSURF'); q.levels=q.render_levels=2; so=meshobj('S%d'%g,SF,NU*NV,sl); q=so.modifiers.new('t','SOLIDIFY'); q.thickness=.002; s.h[g]=(o,so)
    def set(s,t):
        B={}
        for g,(o,so) in s.h.items(): P,_,S=arm(t,g); put(o,P); put(so,S); B[g]=np.vstack([P,S])
        return B
def sketch(ts,out='hd.jpg'):
    import hq,cv2; R=[]
    for t in ts:
        a=np.linspace(0,2*np.pi,90,endpoint=False); b=np.linspace(0,2*np.pi,8,endpoint=False); rim=np.array([O+(Xw*math.cos(p)+Yw*math.sin(p))*(.181+TUBE*math.cos(q))+Zw*TUBE*math.sin(q) for p in a for q in b]); rf=np.array([x for i in range(90) for j in range(8) for x in ((i*8+j,((i+1)%90)*8+j,((i+1)%90)*8+(j+1)%8),(i*8+j,((i+1)%90)*8+(j+1)%8,i*8+(j+1)%8))]); bt=np.array([BT+[.012*math.cos(p),0,.012*math.sin(p)] for p in b]); bf=np.array([(0,i,i+1) for i in range(1,7)])
        def cam(P): q=(P-np.array(EYE))[:,[0,2,1]]; q[:,2]=np.maximum(q[:,2],.06); x,y=road.project(q); return (x-150)*.62,(y-1080)*.62,np.linalg.norm(q,axis=1)*(q[:,2]>.061)
        M=[(rim,rf,(90,90,95)),(bt,bf,(80,80,255))]
        for g in (-1,1): P,f,S=arm(t,g); M+=[(P,f,(150,170,200)),(S,SF,(140,120,100))]
        R.append(hq.ras(M,cam,(680,680)))
    cv2.imwrite(out,np.hstack(R))
def stage(k,spp):
    reset(); build(); H=Hands(); camera(int(CW*k),int(CH*k),CF*k); s=cycles(spp,denoise=False); night(GR); s.cycles.adaptive_threshold=.02; s.cycles.max_bounces=5; s.cycles.diffuse_bounces=2
    for l in bpy.data.collections['lights'].objects: l.hide_render=l.lightgroup not in G
    exr('h_tmp%d.exr'%os.getpid()); return H,s
def shot(H,s,t):
    P=H.set(t)[-1 if t>T.START-1.24 else 1]; q=P-np.array(EYE); q=q[q[:,1]>.10][:,[0,2,1]]; x,y=road.project(q); x0,x1,y0,y1=max(0,int(x.min())-36),min(1240,int(x.max())+36),max(1100,int(y.min())-50),min(2120,int(y.max())+50)
    if x1-x0<40 or y1-y0<40: return None
    r=s.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x=x0/CW,x1/CW; r.border_min_y,r.border_max_y=1-y1/CH,1-y0/CH; f='h_tmp%d.exr'%os.getpid(); r.filepath=os.path.abspath(f); bpy.ops.render.render(write_still=True); L,a=dn.layers(f,G); return dict(box=np.array([x0,x1,y0,y1]),**{g:L[g].astype('f2') for g in L})
def frames(): return [int(T.START*30)-60,*range(int((T.START-1.2)*30),int((T.START+1.15)*30)+2)]
if __name__=='__main__' and sys.argv[1]=='sketch': sketch([float(x) for x in sys.argv[2:]])
elif __name__=='__main__':
    os.makedirs('hand',exist_ok=True); H,s=stage(.6,int(os.environ.get("SPP","10"))); s.render.threads=int(os.environ.get('TH','2')); a=sys.argv; J=[int(round(float(x)*30)) for x in a[2:]] if a[1]=='still' else [i for i in frames() if i%int(a[2])==int(a[3])]
    for i in J:
        f=f'hand/{i:05d}.npz'
        if os.path.exists(f) and a[1]!='still': continue
        t0=time.time(); d=shot(H,s,i/30.)
        if d is None: d=dict(empty=1)
        np.savez(f+'.tmp.npz',**d); os.replace(f+'.tmp.npz',f); print('HAND',i,round(time.time()-t0,1),d.get('box'),flush=True)
