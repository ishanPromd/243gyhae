"""the jacket on the back seat: where the cloth sinks into the seat it lies in total darkness; those spots get the light of the cloth around them, and small gaps are closed. python fillgap.py [test]"""
import sys,os,json,numpy as np,cv2
FI,LA,FA=735,830,845
def fill(z,k=1.):
    A=z['a'].astype('f4')/255; I=z['i']; Y=z['amb'].astype('f4').mean(-1); j=(I==10)&(A>.5)
    if j.sum()<4000: return None
    f=float(z['cam'][0])/900; md=np.median(Y[j]); dk=j&(Y<.42*md); dk=cv2.morphologyEx(dk.astype('u1'),cv2.MORPH_OPEN,np.ones((3,3),'u1')); n,L,st,_=cv2.connectedComponentsWithStats(dk); dk=np.isin(L,[q for q in range(1,n) if st[q,4]>120*f*f]).astype('u1')
    rib=cv2.dilate(dk,np.ones((5,5),'u1'))                                       # a little wider than the dark spot, its edge is half dark
    m=(j&(rib==0)).astype('u1'); F=(rib>0)&j
    r=int(12*f)*2+1; c=cv2.morphologyEx(j.astype('u1'),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r))); F=(F|((c>0)&(A<.5)&(I!=9))).astype('u1')
    if F.sum()<30: return None
    al=np.clip(cv2.GaussianBlur(F.astype('f4'),(0,0),1.6*f)*1.25,0,1)*k; ds=cv2.distanceTransform(1-m,cv2.DIST_L2,5)/f; sh=.60+.34*np.exp(-ds/16.); mm=m[...,None].astype('f4'); G=lambda q,s:cv2.GaussianBlur(q,(0,0),s*f); W=G(m.astype('f4'),9)+G(m.astype('f4'),36)*.03+1e-5
    g=np.random.default_rng(4); n1=G(g.normal(size=m.shape).astype('f4'),1.3); n2=G(g.normal(size=m.shape).astype('f4'),9.); tx=1+.055*n1/n1.std()+.05*n2/n2.std(); o={q:z[q] for q in z.files}
    for q in z.files:
        if z[q].dtype==np.float16 and z[q].ndim==3: L_=z[q].astype('f4'); B=(G(L_*mm,9)+G(L_*mm,36)*.03)/W[...,None]; o[q]=(L_*(1-al)[...,None]+B*(sh*tx*al)[...,None]).astype('f2')
    o['a']=(np.maximum(A,al*(I!=9))*255+.5).clip(0,255).astype('u1'); o['i']=np.where((F>0)&(I==0),10,I).astype('u1'); o['fill']=1; return o
if __name__=='__main__':
    t=len(sys.argv)>1; n=0
    for j in json.load(open('jobs.json')):
        i=j['id']; p=f'fg/{i:04d}.npz'
        if not FI<=i<FA or not os.path.exists(p) or __import__('time').time()-os.path.getmtime(p)<90: continue
        z=np.load(p)
        if 'a' not in z.files or 'fill' in z.files: continue
        if t and i not in (753,768,784,802): continue
        o=fill(z,1. if i<=LA else (FA-i)/(FA-LA))
        if o is None: print(i,'nothing'); continue
        if t: f=lambda L:np.clip((L['amb'].astype('f4')*3)**.45*255,0,255).astype('u1')[...,::-1]; cv2.imwrite(f'../prev/fill{i}.jpg',np.hstack([f(z),f(o)])[int(z['a'].shape[0]*.4):]); continue
        np.savez_compressed(p[:-4]+'.fl.npz',**o); os.replace(p[:-4]+'.fl.npz',p); n+=1
    print('filled',n)
