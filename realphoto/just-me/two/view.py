"""quick shaded pictures of numbers"""
import numpy as np,cv2
def tri(F): F=np.asarray(F); return np.vstack([F[:,[0,1,2]],F[:,[0,2,3]]]) if F.shape[1]==4 else F
def draw(img,V,F,eye,to,k,col=(205,205,205),up=(0,0,1),light=(.4,-.6,.7),alpha=None):
    """orthographic: from eye direction looking at 'to', k pixels per metre"""
    f=np.array(to,float)-np.array(eye,float); f/=np.linalg.norm(f); r=np.cross(f,up); r/=np.linalg.norm(r); u=np.cross(r,f); h,w=img.shape[:2]; q=V-np.array(to); x=q@r*k+w/2; y=-(q@u)*k+h/2; z=q@f; T=tri(F); P=np.stack([x,y],1)[T]; a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]; n=np.cross(b-a,c-a); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; back=(n@f)>0; l=np.array(light)/np.linalg.norm(light); s=.22+.78*np.clip(np.abs(n@l),0,1); d=z[T].mean(1); keep=(P[:,:,0].max(1)>0)&(P[:,:,0].min(1)<w)&(P[:,:,1].max(1)>0)&(P[:,:,1].min(1)<h); o=np.argsort(-d); o=o[keep[o]]; pp=np.round(P*8).astype(np.int32)
    C=np.asarray(col,float); C=np.tile(C,(len(T),1)) if C.ndim==1 else (np.vstack([C,C]) if len(C)*2==len(T) else C)
    for i in o: cv2.fillConvexPoly(img,pp[i],[float(v*s[i]*(.55 if back[i] else 1)) for v in C[i]],cv2.LINE_AA,3)
    return img
