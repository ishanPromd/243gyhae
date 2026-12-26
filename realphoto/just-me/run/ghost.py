# where would an in-between picture show things twice? compares the two neighbours after both were moved to the moment between them
import sys,os; os.environ.setdefault('OMP_NUM_THREADS','1')
import numpy as np, cv2; cv2.setNumThreads(1)
P,Q=int(sys.argv[1]),int(sys.argv[2]); R=[int(x) for x in sys.argv[3].split('-')]; sys.argv=sys.argv[:1]
import comp8 as C
fl={int(x) for x in open('fl.txt').read().split(',')}
lum=lambda q:(np.clip(1-np.exp(-6*sum(q['L'][g].mean(-1)*v for g,v in (('amb',.25),('torch',1.),('scr',.6),('trk',.8)) if g in q['L'])),0,1)**.5*255).astype('u1')
for i in [x for x in range(*R) if not C.have(x) and (x not in fl)][P::Q]:
    a=next(j for j in range(i-1,i-9,-1) if C.have(j)); b=next(j for j in range(i+1,i+9) if C.have(j)); u=(i-a)/(b-a)
    X,Y=C.carry(C.raw(a),C.tl(a),C.tl(i)),C.carry(C.raw(b),C.tl(b),C.tl(i)); A_,B_=lum(X),lum(Y); F=C.DIS.calc(A_,B_,None); F2=C.DIS.calc(B_,A_,None); F,F2=[np.clip(cv2.GaussianBlur(f,(0,0),1.2),-40,40) for f in (F,F2)]
    h,w=A_.shape; xx,yy=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4')); wa=lambda q,G,k:cv2.remap(q,xx+k*G[...,0],yy+k*G[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    p=wa(A_.astype('f4'),F2,u); q=wa(B_.astype('f4'),F,1-u); ok=np.minimum(wa(X['ok'].astype('f4'),F2,u),wa(Y['ok'].astype('f4'),F,1-u))>.9
    d=np.abs(cv2.GaussianBlur(p,(0,0),1.5)-cv2.GaussianBlur(q,(0,0),1.5))*ok*np.minimum(1,2*min(u,1-u)+.0); s=float(np.sort(d.ravel())[-1500:].mean()); print(i,a,b,round(s,1),round(float((d>14).sum())),flush=True)
