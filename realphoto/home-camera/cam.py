import numpy as np,cv2,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from hd import load
W,H=1080,1350
def rays(yaw,pitch,hfov,k=.18,roll=0,w=W,h=H):
    """wide home-camera lens: a little barrel, vertical 4:5 picture"""
    x,y=np.meshgrid((np.arange(w)+.5)/w*2-1,((np.arange(h)+.5)/h*2-1)*h/w); r=np.hypot(x,y); th=r*np.radians(hfov/2); f=np.where(r>1e-6,np.sin(th)/np.maximum(r,1e-6),np.radians(hfov/2)); d=np.stack([x*f,-y*f,np.cos(th)],-1)
    ro,p,a=np.radians([roll,pitch,yaw]); c,s=np.cos(ro),np.sin(ro); d=d@np.array([[c,-s,0],[s,c,0],[0,0,1]]).T; c,s=np.cos(p),np.sin(p); d=d@np.array([[1,0,0],[0,c,s],[0,-s,c]]).T; c,s=np.cos(a),np.sin(a); return (d@np.array([[c,0,s],[0,1,0],[-s,0,c]]).T).astype('f4')
def grab(pano,d):
    h,w=pano.shape[:2]; u=(np.arctan2(d[...,0],d[...,2])/(2*np.pi)+.5)*w-.5; v=(.5-np.arcsin(np.clip(d[...,1],-1,1))/np.pi)*h-.5; P=cv2.copyMakeBorder(pano,0,0,8,8,cv2.BORDER_WRAP); return cv2.remap(P,(u+8).astype('f4'),v.astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
def tone(a,k=.35): m=np.median(a.mean(-1)); b=a/m*k; return np.clip(b/(1+b)*1.4,0,1)**(1/2.2)
V=dict(living=('kiara_interior',-78,-12,92),bed=('lythwood_room',-120,-14,92),stairs=('church_stairway',150,-10,92))
if __name__=='__main__':                                                   # python cam.py: the three views side by side
    o=[]
    for n,(p,y,pi,f) in V.items(): o.append((tone(np.maximum(grab(load(f'hd/{p}.exr'),rays(y,pi,f,w=540,h=675)),0))*255).astype('u1')[...,::-1])
    cv2.imwrite('views.jpg',np.hstack(o),[1,88])
