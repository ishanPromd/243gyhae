import sys,cv2,numpy as np,comp8 as C
o=[]; a=[int(x) for x in sys.argv[3:]]; N=int(sys.argv[2])
for i in a: f=C.frame(i)[...,::-1]; f=cv2.resize(f,(216,384),interpolation=cv2.INTER_AREA).copy(); cv2.putText(f,'%.2f'%(i/30),(4,16),0,.5,(0,255,255),1); o.append(f)
while len(o)%N: o.append(np.zeros_like(o[0]))
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(o[k:k+N]) for k in range(0,len(o),N)]))
