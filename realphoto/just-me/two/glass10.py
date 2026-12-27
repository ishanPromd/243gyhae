"""the pieces of the windscreen fly through the real car: they bounce off the dashboard, the wheel, his legs, the seats, the doors, and come to rest on what is really there, most of them on the floor.
python glass10.py -> glass10.npz (T, O places, sp turning, up: the direction of the ground under a piece that lies)"""
import sys,os,time,math,numpy as np; HERE=os.path.dirname(os.path.abspath(__file__)); t0=time.time(); sys.argv=['x']
import rend9 as R9; from rend9 import *; from mathutils.bvhtree import BVHTree; import fx9
J=Job9(108,192,1,2); dg=lambda:bpy.context.evaluated_depsgraph_get(); lim=np.array([[-1.0,-1.6,.12],[1.0,1.35,1.50]])
def tris(objs):
    d=dg(); VV=[];TT=[];n=0
    for o in objs:
        e=o.evaluated_get(d); m=e.to_mesh(); m.calc_loop_triangles(); v=np.zeros(len(m.vertices)*3,'f4'); m.vertices.foreach_get('co',v); v=v.reshape(-1,3); M=np.array(e.matrix_world); v=v@M[:3,:3].T+M[:3,3]; t=np.zeros(len(m.loop_triangles)*3,'i4'); m.loop_triangles.foreach_get('vertices',t); t=t.reshape(-1,3); e.to_mesh_clear()
        if not len(t): continue
        lo,hi=v[t].min(1),v[t].max(1); k=((hi>lim[0])&(lo<lim[1])).all(1); t=t[k]
        if len(t): TT.append(t+n); VV.append(v); n+=len(v)
    return np.concatenate(VV),np.concatenate(TT)
car=[o for o,_ in J.C.o]+[o for o,_ in J.C.d]; skip=('GLASS','CRACK','UI_','Winds','hz','hd','hb','tl','line','foot','dome'); car=[o for o in car if o.type=='MESH' and not o.name.startswith(skip) and 'Windsh' not in o.name]
v,t=tris(car); CARB=BVHTree.FromPolygons(v.tolist(),t.tolist()); print('car',len(car),'things',len(t),'faces',round(time.time()-t0,1),flush=True)
# the bonnet, the pillars and the frame count too; the open floor of the model is closed by a plate
def dan(F):
    J.P.set(F-A.X0); bpy.context.view_layer.update(); o=[q for q in bpy.data.collections['people'].objects if q.name.startswith('D_') or q in (J.P.d.d.jo,*J.P.d.d.ho.values())] if not isinstance(J.P.d.d.ho,(list,tuple)) else [q for q in bpy.data.collections['people'].objects if q.name.startswith('D_')]
    o=list(dict.fromkeys(o+[q for q in bpy.data.objects if q.type=='MESH' and q.pass_index in (9,10,11,12,13,14,15)])); return BVHTree.FromPolygons(*[q.tolist() for q in tris(o)])
KT=[A.HIT2+.1]+[A.HIT3+q for q in (0.,.12,.24,.40,.60,.90,1.4,2.2)]; BOD=[dan(F) for F in KT]; print('his body',len(BOD),round(time.time()-t0,1),flush=True)
P0,V0,T0,s,k,sd=fx9._born(); r=np.random.default_rng(3); n=len(P0); dt=1/120; T=np.arange(A.HIT2,A.HIT3+7.5,dt); p=P0.copy(); v=V0.copy(); a=np.zeros(n); w=r.uniform(6,34,n)*r.choice([-1,1],n); O=np.zeros((len(T),n,3),'f4'); SP=np.zeros((len(T),n),'f4'); UP=np.zeros((n,3),'f4'); rest=np.zeros(n,bool); on_=np.zeros(n,'i1'); still=np.zeros(n); FL=.225; hits=np.zeros(n,int); ln=0
for i,F in enumerate(T):
    b=max(q for q in range(len(KT)) if KT[q]<=max(F,KT[0])); act=np.nonzero((F>=T0)&~rest)[0]
    if b!=ln:                                                                            # he moved: what lay on him slides on
        ln=b; m=np.nonzero(rest&(on_==2))[0]
        for j in m:
            h=BOD[b].find_nearest(V(p[j].tolist()),.03)
            if h[0] is None or (h[0]-V(p[j].tolist())).length>.012: rest[j]=False; still[j]=0; v[j]=(r.normal(0,.12),r.normal(0,.12),0)
        act=np.nonzero((F>=T0)&~rest)[0]
    if len(act):
        v[act,2]-=9.81*dt; v[act]*=(1-dt*(.35+.0016/s[act])[:,None])
        for j in act:
            left=dt; q=V(p[j].tolist()); u=V(v[j].tolist()); touch=0
            for _ in range(3):
                L_=u.length*left
                if L_<1e-7: break
                h1=CARB.ray_cast(q,u,L_+.0025); h2=BOD[b].ray_cast(q,u,L_+.0025); h=h1; c=1
                if h2[0] is not None and (h1[0] is None or h2[3]<h1[3]): h=h2; c=2
                if h[0] is None:
                    q=q+u*left
                    if q.z<FL+.002 and u.z<0: q.z=FL+.002; nn=V((0,0,1)); c=3
                    else: break
                else:
                    nn=h[1]; nn=nn if nn.dot(u)<0 else -nn; q=h[0]+nn*.0022; left*=max(0.,1-h[3]/max(L_,1e-6))
                e=(.34,.10,.12)[c-1]*(1. if s[j]<.004 else .8); mu=(.30,.42,.55)[c-1] if q.z<1.13 else .04; un=u.dot(nn); ut=u-nn*un; u=ut*(1-mu*(.5 if ut.length>.6 else 1.))-nn*un*e+V((r.normal(0,.05),r.normal(0,.05),0))*min(1.,abs(un)); touch=c; hits[j]+=1; w[j]*=.62; UP[j]=nn
                if c==3: break
            if touch:
                flat=UP[j][2]
                if q.z<1.13 and (u.length<.16 and flat>.80 or (still[j]>18 and flat>.45)): rest[j]=True; on_[j]=touch
                if q.z>=1.13 and u.length<.25: u=u+V((r.normal(0,.10),-.35,r.normal(-.05,.10)))              # nothing stays lying on the sun visor or a pillar: it trembles and slides off
                still[j]+=1 if u.length<.30 else 0
            if not((lim[0]-.3<np.array(q)).all() and (np.array(q)<lim[1]+.5).all()): rest[j]=True; on_[j]=4
            p[j]=q; v[j]=u
        a[act]+=w[act]*dt
    O[i]=p; SP[i]=a
    if i%240==0: print(round(F,2),'fly',len(act),round(time.time()-t0,1),flush=True)
np.savez(os.path.join(HERE,'glass10.npz'),T=T.astype('f8'),O=O,sp=SP,up=UP,on=on_)
m=T0==A.HIT3; e=O[-1][m]; print('big break: lie on the car',int((on_[m]==1).sum()),'on him',int((on_[m]==2).sum()),'floor',int((on_[m]==3).sum()),'outside',int((on_[m]==4).sum()),'still moving',int((~rest[m]).sum()))
for lo,hi,nm_ in ((.0,.35,'floor'),(.35,.62,'low, seat front, tunnel'),(.62,.80,'legs, seat'),(.80,.93,'wheel height'),(.93,1.10,'dashboard')): print(f'{nm_:26s} {int(((e[:,2]>=lo)&(e[:,2]<hi)).sum())}')
d=np.linalg.norm(np.diff(O[:,m],axis=0),axis=2)/dt; mv=(d>.05).sum(1); i0=int((A.HIT3-T[0])/dt); print('still flying after the break',[(q,int(mv[min(len(mv)-1,i0+int(q/dt))])) for q in (.1,.2,.4,.6,.8,1.,1.5,2.,3.)])
