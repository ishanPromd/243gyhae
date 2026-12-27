"""the walking man alone, truly rendered in the pictures between the full ones: only the part of the picture he fills (with the shine under him on the wet road). FL=... python box9.py OUTDIR W H SPP [persist]"""
import sys,os; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE]; from rend9 import *; import rend9 as R9, numpy as np, time; import pose10 as Q; BK=Q.Bank('A')
def rotm(y,p,r):
    y,p,r=[math.radians(q) for q in (y,p,r)]; F=np.array([math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p)]); R0=np.array([math.cos(y),-math.sin(y),0]); U=np.cross(R0,F); return F,R0*math.cos(r)-U*math.sin(r),U*math.cos(r)+R0*math.sin(r)
def box(F,w,h,pad=6):
    """where he is in the picture: x0,y0,x1,y1 in pixels from the top left"""
    s=BK(F); P=s['P']; X=[P+np.array(o) for o in ((.30,0,.28),(-.30,0,.28),(.30,0,-.12),(-.30,0,-.12))]+[np.array(s['pipe'])]; X=np.vstack(X); M=X[X[:,2]<1.2]*[1,1,0]+[0,0,-.75]; X=np.vstack([X,M]); m=np.array(A.world(F-A.X0)); X=X@m[:3,:3].T+m[:3,3]; g=A.gaze(F-A.X0); E=np.array(A.eye(F-A.X0)); f,r,u=rotm(*g[:3]); q=X-E; z=q@f; x=540+g[3]*(q@r)/z; y=960-g[3]*(q@u)/z; k=w/1080
    x0,y0,x1,y1=int(x.min()*k)-pad,int(y.min()*k)-pad,int(math.ceil(x.max()*k))+pad,int(math.ceil(y.max()*k))+pad; return max(0,x0//3*3),max(0,y0//3*3),min(w,-(-x1//3)*3),min(h,-(-y1//3)*3)
class JobB(Job9):
    def save(s,t,p):
        t0=time.time(); w,h=s.wh; x0,y0,x1,y1=box(t+A.X0,w,h); r=s.s.render; r.use_border=True; r.use_crop_to_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=(x0+.02)/w,(x1+.02)/w,(h-y1+.02)/h,(h-y0+.02)/h
        L,al,c=s.frame(t); z=c['Depth'] if 'Depth' in c else c['Depth.V' if 'Depth.V' in c else next(k for k in c if k.startswith('Depth') or k.startswith('Z'))]; ix=c[next(k for k in c if 'ndex' in k)]; assert z.shape==(y1-y0,x1-x0),(z.shape,x0,y0,x1,y1)
        d={g:np.minimum(L[g],6e4).astype('f2') for g in L}; np.savez_compressed(p+'.tmp.npz',z=np.minimum(z,6e4).astype('f2'),ix=np.rint(ix).astype('u1'),a=(np.clip(al,0,1)*255).astype('u1'),box=np.array([x0,y0,x1,y1,w,h]),**d); os.replace(p+'.tmp.npz',p); return time.time()-t0
if __name__=='__main__':
    a=sys.argv; out=a[1]; w,h,spp=[int(x) for x in a[2:5]]; os.makedirs(out,exist_ok=True); t0=time.time(); J=JobB(w,h,spp,int(os.environ.get('TH','2'))); J.s.render.use_persistent_data=len(a)>5; print('ready',round(time.time()-t0,1),flush=True)
    for i in [int(x) for x in os.environ['FL'].split(',')]:
        p=f'{out}/{i:05d}.npz'
        if os.path.exists(p) or os.path.exists(p+'.lock'): continue
        open(p+'.lock','w').close()
        try: print('F',i,round(J.save((i-A.X0F)/A.FPS,p),1),flush=True)
        finally: os.path.exists(p+'.lock') and os.remove(p+'.lock')
