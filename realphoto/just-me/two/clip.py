"""a part of the film as a small video or as a strip: python clip.py a b step OUT.mp4|OUT.jpg [x y w h size cols]"""
import sys,os; os.environ.setdefault('FR','fr9'); os.environ.update(BW='432',BH='768',CT='1'); a,b,st,out=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; q=[int(v) for v in sys.argv[5:]]; sys.argv=['x']; import numpy as np,cv2,comp9 as C
x,y,w,h,s,n=(q+[0,0,1080,1920,216,10][len(q):]); o=[]
for i in range(a,b,st):
    f=C.frame(i)[y:y+h,x:x+w]; f=cv2.resize(f,(s,int(s*h/w)),interpolation=cv2.INTER_AREA)[...,::-1].copy(); cv2.putText(f,'%d %.2f'%(i,i/30),(5,18),0,.5,(0,255,255),1); o.append(f)
np.save(out+'.npy',np.stack(o)) if os.environ.get('KEEP') else None
while len(o)%n: o.append(o[-1]*0)
cv2.imwrite(out,np.vstack([np.hstack(o[k:k+n]) for k in range(0,len(o),n)]),[1,88])
