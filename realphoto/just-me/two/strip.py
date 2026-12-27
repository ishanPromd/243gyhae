"""enlarged strip from the finished pieces: strip.py OUT.jpg v0 v1 step x y w h size cols  (v = second of the test film)"""
import cv2,sys,numpy as np
out=sys.argv[1]; v0,v1=map(float,sys.argv[2:4]); st=int(sys.argv[4]); x,y,w,h,s,c=map(int,sys.argv[5:11]); N=1706; o=[]
import subprocess; N=int(subprocess.run(['../v/bin/python','fin9.py','list'],stdout=subprocess.PIPE,text=True).stdout.split()[0])
cap={}
def fr(j):
    k=[k for k in range(8) if N*k//8<=j<N*(k+1)//8][0]
    if k not in cap: cap[k]=[cv2.VideoCapture(f'tp_{k}.mp4'),-1]
    C=cap[k]; i=j-N*k//8
    if i!=C[1]+1: C[0].set(1,i)
    r,I=C[0].read(); C[1]=i; return I
P=((0.,16.7,54.8),(17.15,29.95,88.8),(30.4,56.85,115.8))
for j in range(int(v0*30),int(v1*30),st):
    I=fr(j)[y:y+h,x:x+w]; I=cv2.resize(I,(s,int(s*h/w)),interpolation=cv2.INTER_AREA if s<w else cv2.INTER_CUBIC).copy(); v=j/30; F=[v-a+f for a,b,f in P if a<=v<b]; cv2.putText(I,'%.2f f%.2f'%(v,F[0] if F else 0),(4,14),0,.42,(0,255,255),1); o.append(I)
while len(o)%c: o.append(np.zeros_like(o[0]))
cv2.imwrite(out,np.vstack([np.hstack(o[i:i+c]) for i in range(0,len(o),c)]),[1,88]); print(len(o),'pictures')
