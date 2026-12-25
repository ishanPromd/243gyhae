"""how much of the extra head movement fits: does every rendered picture of his arms still reach the edges of the frame, now that his head moves more?"""
import json,numpy as np,math,act,tl as T; rad=math.radians; FPS=30
src=open('../car/fg6.py').read(); exec(src[src.index('def basis('):src.index('def pts(')])
from scipy.ndimage import minimum_filter1d,gaussian_filter1d
J={j['id']:j for j in json.load(open('../car/jobs.json'))}; U=json.load(open('../car/fg/use.json')); WIN=[(0,34),(104,160),(279,338),(2440,2512)]; n=5400; act.ALK=np.ones(n); K=np.ones(n)
def short(i):
    h=act.head(i/FPS); w=0.
    for c in set(U[i][:2]):
        j=J[c]; q=foot(h,basis(*j['yp']),1.); w=999. if q is None else max(w,max(j['b'][0]-q[:,0].min(),q[:,0].max()-j['b'][1],j['b'][2]-q[:,1].min(),q[:,1].max()-j['b'][3])*h[3])
    return w
r=[]
for i in range(len(U)):
    if any(a<=i<=b for a,b in WIN): continue
    if short(i)>1.:
        act.ALK[i]=0; z=short(i); lo,hi=0.,1.
        if z>1.: r.append((i,round(z)))
        else:
            for _ in range(7): act.ALK[i]=m=(lo+hi)/2; lo,hi=(m,hi) if short(i)<=1. else (lo,m)
        K[i]=lo; act.ALK[i]=1.
K=gaussian_filter1d(minimum_filter1d(K,31),7.); K=np.minimum(K,1); np.save('alk.npy',K); act.ALK=K; print('mean',K[:4429].mean().round(2),'frames that stay short',r[:20],len(r)); print('left over',[(i,round(short(i))) for i in range(len(U)) if not any(a<=i<=b for a,b in WIN) and short(i)>2.][:20])
