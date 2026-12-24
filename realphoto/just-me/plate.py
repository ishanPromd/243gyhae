"""a real road by day -> what it is made of, how far away it is (plate.npz)"""
import numpy as np,cv2,sys,os; sys.path.insert(0,os.environ.get('CAMDIR','../home-camera')); import cam
W,H=1080,1920; G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
P=((cv2.imread('road.png')[...,::-1]/255.)**2.2).astype('f4'); d=cam.rays(85.5,-1.5,66,k=.12,w=W,h=H); a=np.clip(cam.grab(P,d),1e-4,1).astype('f4'); f_=np.radians(90.4); d=np.stack([d[...,0]*np.cos(f_)-d[...,2]*np.sin(f_),d[...,1],d[...,0]*np.sin(f_)+d[...,2]*np.cos(f_)],-1)   # from here on: z is along the road
Y=a@np.array([.2126,.7152,.0722],'f4'); up=d[...,1]; sat=(a.max(-1)-a.min(-1))/a.max(-1); blue=a[...,2]/np.maximum(a[...,1],1e-4)
sky=((Y>.17)&(up>.004)&(blue>.62)).astype('f4'); sky=np.clip(G(sky,1.0),0,1); sky[up>.80]=1
hc=1.25; g=np.where(up<-.004,hc/np.maximum(-up,.004),1e4)                                     # flat road
xl,xr=-7.6,8.8; wl=np.where(d[...,0]<-.002,xl/np.minimum(d[...,0],-.002),1e4); wr=np.where(d[...,0]>.002,xr/np.maximum(d[...,0],.002),1e4)
grass=((a[...,1]>1.10*a[...,0])&(a[...,1]>1.6*a[...,2])).astype('f4'); grass=G(grass,2.5)
w=np.minimum(wl,wr); veg=(w<g)|(up>-.004); dist=np.minimum(np.minimum(g,w),400.)
ill=G(np.log(Y+1e-3)*(1-sky),40)/np.maximum(G(1-sky,40),.03); al=a/np.exp(ill)[...,None]*.16; al=np.clip(al,0.004,.75)
lum=al@np.array([.2126,.7152,.0722],'f4'); al=lum[...,None]*.42+al*.58                         # night eyes: less colour
np.savez_compressed('plate.npz',al=al.astype('f4'),dist=dist.astype('f4'),d=d.astype('f4'),sky=sky.astype('f4'),veg=veg)
v=np.hstack([a**(1/2.2),np.clip(al,0,1)**(1/2.2),np.repeat(np.clip(8/dist,0,1)[...,None],3,2),np.repeat(sky[...,None],3,2)]); cv2.imwrite('p.jpg',(cv2.resize(v,None,fx=.42,fy=.42,interpolation=cv2.INTER_AREA)[...,::-1]*255),[1,88])
