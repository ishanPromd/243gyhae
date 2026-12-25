"""the glass of the door mirrors showed a white test sky: make it the dark road behind the car, and keep a mask of it for the lamps of the truck"""
import numpy as np,cv2
a=np.lib.format.open_memmap('cab0/amb.npy','r+'); px=lambda lo,la:(int((lo+112)*18),int((48-la)*18)); M=np.zeros(a.shape[:2],'f4')
for lo0,lo1 in ((-60,-28),(52,78)):
    x0,y0=px(lo0,8); x1,y1=px(lo1,-18); q=np.asarray(a[y0:y1,x0:x1]).astype('f4'); m=(q.mean(-1)>.70).astype('u1'); n,L,s,c=cv2.connectedComponentsWithStats(m)
    if n<2: print('no mirror',lo0); continue
    k=1+int(np.argmax(s[1:,4])); m=(L==k).astype('u1'); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),'u1')); g=cv2.GaussianBlur(cv2.dilate(m,np.ones((3,3),'u1')).astype('f4'),(0,0),.8); print(lo0,'area',s[k],'centre lon',(lo0+c[k][0]/18).round(1),'lat',(8-c[k][1]/18).round(1)); h=np.linspace(0,1,y1-y0)[:,None]*np.ones((1,x1-x0)); ys=np.nonzero(m.any(1))[0]; v=np.clip((np.arange(y1-y0)-ys[0])/(ys[-1]-ys[0]+1),0,1)[:,None]; sky=np.where(v<.42,.16,.045)+.03*np.exp(-((v-.42)/.05)**2); sky=cv2.GaussianBlur((sky*np.ones((1,x1-x0))).astype('f4'),(0,0),3); q=q*(1-g[...,None])+g[...,None]*sky[...,None]; a[y0:y1,x0:x1]=q; M[y0:y1,x0:x1]=np.maximum(M[y0:y1,x0:x1],g)
if M.max()>0: np.save('cab0/dm.npy',M.astype('f2'))
