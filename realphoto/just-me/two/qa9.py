import cv2,sys,numpy as np
c=cv2.VideoCapture(sys.argv[1]); p=None; o=[]; k=0
while True:
    r,i=c.read()
    if not r: break
    g=cv2.cvtColor(cv2.resize(i,(270,480),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype('f4'); o.append((g.mean(),0 if p is None else np.abs(g-p).mean(),np.percentile(g,99))); p=g
o=np.array(o); np.save('qa9.npy',o); print('frames',len(o),'mean light',o[:,0].mean().round(1))
print('black',[ (int(a[0]),int(a[-1])) for a in np.split(np.where(o[:,0]<2)[0],np.where(np.diff(np.where(o[:,0]<2)[0])>1)[0]+1) if len(a)])
z=np.where((o[1:,1]<.02)&(o[1:,0]>3))[0]+1; print('repeated',z[:40])
d=o[:,1]; m=np.array([np.median(d[max(0,j-4):j+5]) for j in range(len(d))]); s=np.where((d>4*m+2.5))[0]; print('sudden',[(int(j),round(float(d[j]),1),round(float(m[j]),1)) for j in s])
