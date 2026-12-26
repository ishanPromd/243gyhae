"""real stones for the shoulder of the road: a tile of 1 m x 1 m, from big stones down to sand"""
import numpy as np,cv2
from scipy.spatial import cKDTree
N=2048; r=np.random.default_rng(5); y,x=np.mgrid[0:N,0:N]; P=np.stack([(x+.5)/N,(y+.5)/N],-1).reshape(-1,2).astype('f4')
w=np.stack([cv2.GaussianBlur(np.tile(r.normal(size=(N,N)).astype('f4'),(1,1)),(0,0),14,borderType=cv2.BORDER_WRAP if False else cv2.BORDER_REFLECT) for _ in range(2)],-1); w=w/w.std()*.0011
def layer(n,round_,seed):
    q=np.random.default_rng(seed); s=q.random((n,2)); T=np.concatenate([s+[i,j] for i in (-1,0,1) for j in (-1,0,1)]); k=np.tile(np.arange(n),9); m=((T>-.15)&(T<1.15)).all(1); t=cKDTree(T[m]); k=k[m]; d,i=t.query((P+w.reshape(-1,2)),k=2,workers=4); e=(d[:,1]-d[:,0])*np.sqrt(n); i=k[i[:,0]]
    dome=np.clip(e/round_,0,1); dome=np.sqrt(1-(1-dome)**2); hgt=q.uniform(.35,1.,n)[i]; tilt=q.normal(0,.35,(n,2))[i]; rel=(P-s[i]+.5)%1-.5; h=dome*hgt+(rel*tilt).sum(1)*np.sqrt(n)*.5*dome; g=q.normal(0,1,n)[i]; b=q.random(n)[i]; pres=q.random(n)[i]
    return [a.reshape(N,N).astype('f4') for a in (h/np.sqrt(n),dome,g,b,pres)]
A=layer(750,.42,1); B=layer(4200,.45,2); C=layer(24000,.5,3); H=C[0]*.8; col=.24+.05*C[2]; warm=.5+.2*C[3]; gap=C[1]
for L,share in ((B,.72),(A,.34)):
    m=(L[4]<share)&(L[0]>.25*L[0].max()*.35)&(L[1]>.12); H=np.where(m,np.maximum(H,L[0]+.004),H); col=np.where(m,.30+.085*L[2],col); warm=np.where(m,L[3],warm); gap=np.where(m,L[1],gap)
fine=r.normal(size=(N,N)).astype('f4'); fine=cv2.GaussianBlur(fine,(0,0),1.2); fine/=fine.std(); col=np.clip(col*(1+.07*fine),.05,.62)*(.42+.58*np.clip(gap*1.5,0,1)); RGB=np.stack([col*(1.0+.10*warm),col*(1.0+.02*warm),col*(1.-.08*warm)],-1)
gx=cv2.Sobel(np.pad(H,2,'wrap'),cv2.CV_32F,1,0,ksize=3,scale=.125)[2:-2,2:-2]*N; gy=cv2.Sobel(np.pad(H,2,'wrap'),cv2.CV_32F,0,1,ksize=3,scale=.125)[2:-2,2:-2]*N; gx,gy=[np.clip(g+.06*fine,-2.2,2.2) for g in (gx,gy)]; n=np.stack([-gx,gy,np.ones_like(gx)],-1); n/=np.linalg.norm(n,axis=-1,keepdims=True)
cv2.imwrite('tex/stones_diff.jpg',(np.clip(RGB,0,1)[...,::-1]**(1/1.0)*255).astype('u1'),[1,95]); cv2.imwrite('tex/stones_nor_gl.jpg',((n*.5+.5)[...,::-1]*255).astype('u1'),[1,95]); print(np.abs(gx).mean(),RGB.mean((0,1)))
s=np.clip((n@np.array([.75,.3,.55])),0,1)[...,None]*RGB*2; cv2.imwrite('p9.jpg',(np.clip(s[:1000,:1400,::-1],0,1)**(1/2.2)*255).astype('u1'))
