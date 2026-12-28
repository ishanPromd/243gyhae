"""the walking man in the FINISHED pictures, followed and enlarged. man6.py OUT.jpg i0 i1 step cols [size]   (i = film picture number)"""
import cv2,sys,numpy as np,os
out=sys.argv[1]; i0,i1,st,c=map(int,sys.argv[2:6]); s=int(sys.argv[6]) if len(sys.argv)>6 else 200; N=1706; cap={}; o=[]
def fr(j):
    k=[k for k in range(8) if N*k//8<=j<N*(k+1)//8][0]
    if k not in cap: cap[k]=[cv2.VideoCapture(f'tp_{k}.mp4'),-1]
    C=cap[k]; i=j-N*k//8
    if i!=C[1]+1: C[0].set(1,i)
    r,I=C[0].read(); C[1]=i; return I
for i in range(i0,i1,st):
    j=round((i/30-88.8+17.15)*30); I=fr(j); b=np.load(f'fb9/{i:05d}.npz')['box']; k=I.shape[1]/b[4]; cx=(b[0]+b[2])/2*k; y0=b[1]*k; y1=b[3]*k; h=(y1-y0)*1.05; w=h*.62
    M=np.float32([[s/w,0,-(cx-w/2)*s/w],[0,s/w,-(y0-.0*h)*s/w]]); P=cv2.warpAffine(I,M,(s,int(s*h/w)//2*2),flags=cv2.INTER_CUBIC); P=cv2.resize(P,(s,int(s/.62)//2*2)); cv2.putText(P,f'{i} {j/30:.2f}',(3,13),0,.4,(0,255,255),1); o.append(P)
while len(o)%c: o.append(np.zeros_like(o[0]))
cv2.imwrite(out,np.vstack([np.hstack(o[a:a+c]) for a in range(0,len(o),c)]),[1,90]); print(len(o),'pictures')
