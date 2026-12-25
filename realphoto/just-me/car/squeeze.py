"""store finished pictures of the arms smaller: nothing outside the arms, light values to about 0.8 percent. python squeeze.py DIR.. (keeps watching until the file DIR/done exists)"""
import sys,os,time,json,numpy as np
def one(f):
    z=np.load(f)
    if 'none' in z.files or 'sq' in z.files: return 0
    o={k:z[k] for k in z.files}; m=o['a']>0; b=os.path.getsize(f); st=os.stat(f)
    for k,v in o.items():
        if v.dtype==np.float16 and v.ndim==3: u=np.where(m[...,None],v,0).astype('f2').view('u2').astype('u4'); o[k]=((u+8)&0xFFF0).astype('u2').view('f2')
    np.savez_compressed(f[:-4]+'.sq.npz',sq=1,**o); q=np.load(f[:-4]+'.sq.npz'); assert all(np.abs(q[k].astype(float)-z[k].astype(float))[m].max()<=.009*float(z[k].astype(float).max())+1e-6 for k in o if o[k].ndim==3); os.replace(f[:-4]+'.sq.npz',f); return b-os.path.getsize(f)
seen=set(); sv=0
while True:
    n=0
    for d in sys.argv[1:]:
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            p=f'{d}/{f}'
            if len(f)==8 and f.endswith('.npz') and p not in seen and time.time()-os.path.getmtime(p)>3: sv+=one(p); seen.add(p); n+=1; print(p,round(sv/1e6),'MB saved',round(os.path.getsize(p)/1e6,1),flush=True)
    if os.path.exists('squeeze.stop'): break
    time.sleep(20)
