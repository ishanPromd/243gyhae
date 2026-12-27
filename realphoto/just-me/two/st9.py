import cv2,sys,numpy as np
c=cv2.VideoCapture(sys.argv[1]); out=sys.argv[2]; w=int(sys.argv[3]); n=int(sys.argv[4]); R=[]
for r in sys.argv[5:]:
    a,b,s=[int(x) for x in r.split(':')]; c.set(1,a)
    for i in range(a,b):
        k,f=c.read()
        if (i-a)%s==0: f=cv2.resize(f,(w,w*16//9),interpolation=cv2.INTER_AREA); cv2.putText(f,str(i),(4,18),0,.55,(0,255,255),1); R.append(f)
R+=[R[0]*0]*(-len(R)%n); cv2.imwrite(out,np.vstack([np.hstack(R[j:j+n]) for j in range(0,len(R),n)]),[1,90])
