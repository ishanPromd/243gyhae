"""turned to the back seat his own shoulder is a hand's width from the eye: it cannot be sharp. python near.py [test]"""
import sys,os,json,time,numpy as np,cv2; sys.path.insert(0,'../film'); import act
t=len(sys.argv)>1; n=0; ss=lambda x:(lambda q:q*q*(3-2*q))(np.clip(x,0,1))
for j in json.load(open('jobs.json')):
    i=j['id']; p=f'fg/{i:04d}.npz'
    if not 728<=i<=850 or not os.path.exists(p) or act.head(j['t'])[5]<=.5 or (t and i not in (753,802)): continue
    z=np.load(p)
    if 'a' not in z.files or 'near' in z.files: continue
    f=float(z['cam'][0])/900; h,w=z['a'].shape; D=cv2.resize(z['d'].astype('f4'),(w,h),interpolation=cv2.INTER_LINEAR); G=lambda q,s:cv2.GaussianBlur(q,(0,0),s*f); w1=G(ss((.60-D)/.22).astype('f4'),4); w2=G(ss((.36-D)/.16).astype('f4'),6)
    def soft(q): m=(lambda a:a[...,None]) if q.ndim==3 else (lambda a:a); a=q*(1-m(w1))+G(q,2.2)*m(w1); return a*(1-m(w2))+G(q,8.)*m(w2)
    o={q:z[q] for q in z.files}
    for q in z.files:
        if z[q].dtype==np.float16 and z[q].ndim==3: o[q]=soft(z[q].astype('f4')).astype('f2')
    o['a']=(soft(z['a'].astype('f4'))+.5).clip(0,255).astype('u1'); o['near']=1
    if t: g=lambda L:np.clip((L['amb'].astype('f4')*3)**.45*255,0,255).astype('u1')[...,::-1]; cv2.imwrite(f'../prev/near{i}.jpg',np.hstack([g(z),g(o)])[int(h*.3):]); print(i,np.percentile(D[z['a']>200],[1,10,50,90]).round(2)); continue
    np.savez_compressed(p[:-4]+'.fl.npz',**o); os.replace(p[:-4]+'.fl.npz',p); n+=1
print('softened',n)
