"""he climbs from the back seat to the driver's seat, right past your eyes. python climb.py still T.. | part STEP OF -> climb/FFFFF.npz, climb/base.npz (the same view without him)"""
import sys,os; sys.path.insert(0,'.'); import car,bpy,math,numpy as np,time; from car import *; import fig,dn,tl as T,back
from man import put; from fig import sm; S_=T.SIT; G=('amb','disp','clu','dome','head')
K=[(S_-.75,.36,-.42,1.20,.80,.05),(S_-.30,.30,.10,1.20,.98,.10),(S_+.10,.19,.36,1.15,1.08,.22),(S_+.50,-.02,.47,1.13,1.10,.30),(S_+.90,-.30,.44,1.17,.86,.25),(S_+1.30,-.47,.22,1.23,.45,.05),(S_+1.7,-.50,.02,1.25,.2,0)]
def at(t):                                                                               # a smooth path through all keys
    A=np.array(K); return [float(np.interp(t+q,A[:,0],A[:,j])) for j in range(1,6) for q in (0,)] if False else [float(np.mean([np.interp(t+q,A[:,0],A[:,j]) for q in np.linspace(-.13,.13,9)])) for j in range(1,6)]
def setman(M,t):
    x,y,z,L,yw=at(t); b=math.sin((t-S_)*9.)*.012; z+=b; d=.90; yaw=math.pi+yw; fx,fy=math.sin(yw)*-1.,math.cos(yw); hx,hy=x-fx*d*math.sin(L),y-fy*d*math.sin(L); z0=z-d*math.cos(L)-.93; k=float(sm(np.float64(t),S_+.2,S_+.8))
    V,H=M.c.pose(root=(hx,hy,z0),yaw=yaw,lean=L,side=.10*math.sin((t-S_)*3.),twist=-.25*(1-k),head=(-.35-.25*L,.25*(1-k),0),hand={1:(.28,-.52,1.22-.25*k),-1:(-.26,-.50+.1*k,1.05)},elb={g:(g*.7,.2,-.5) for g in (-1,1)}); put(M.o,V); put(M.h,(M.hv-[0,0,1.50])@M.c.HR.T+M.c.HN+M.c.HR@np.array([0,0,-.03])); put(M.t,(M.tv-[0,0,1.50])@M.c.HR.T+M.c.HN+M.c.HR@np.array([0,0,-.03]))
def main():
    k=.32; os.makedirs('climb',exist_ok=True); M,s=back.stage(k,int(os.environ.get('SPP','10')),G); s.render.threads=int(os.environ.get('TH','2')); bpy.data.objects['REAR'].hide_render=True; s.view_layers[0].use_pass_object_index=True
    for o in (M.o,M.h,M.t): o.pass_index=7
    f='c_tmp%d.exr'%os.getpid(); exr(f); s.render.filepath=os.path.abspath(f); a=sys.argv; A=int((S_+.08)*30); J=[int(round(float(x)*30)) for x in a[2:]] if a[1]=='still' else [i for i in range(A,int((S_+1.62)*30)) if i%int(a[2])==int(a[3])]
    if not os.path.exists('climb/base.npz') and (a[1]=='still' or a[3]=='0'):
        for o in (M.o,M.h,M.t): o.hide_render=True
        s.cycles.samples=24; bpy.ops.render.render(write_still=True); L,al=dn.layers(f,G); np.savez('climb/base.npz',**{g:L[g].astype('f4') for g in G}); s.cycles.samples=int(os.environ.get('SPP','10'))
        for o in (M.o,M.h,M.t): o.hide_render=False
    for i in J:
        p=f'climb/{i:05d}.npz'
        if os.path.exists(p) and a[1]!='still': continue
        t0=time.time(); setman(M,i/30.); bpy.ops.render.render(write_still=True); c=dn.load(f); n=[q for q in c if 'Index' in q]; m=(np.abs(c[n[0]]-7)<.5).astype('f4'); L,al=dn.layers(f,G); np.savez(p+'.tmp.npz',m=m.astype('f2'),**{g:L[g].astype('f4') for g in G}); os.replace(p+'.tmp.npz',p); print('CLIMB',i,round(time.time()-t0,1),round(float(m.mean()),2),flush=True)
if __name__=='__main__': main()
