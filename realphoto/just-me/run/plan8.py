"""which pictures are rendered, and in which order: rough ones first. Calm moments every 4th, quicker ones every 2nd, fast ones all"""
import numpy as np,act8 as A,math,sys
F0,F1=A.F0,A.X0F+int(A.DUR*30); T=lambda i:(i-A.X0F)/30.
def hands():
    import warnings; warnings.filterwarnings('ignore'); return None
n=F1-F0+1; G=np.array([A.gaze(T(i))[:2] for i in range(F0,F1+2)]); E=np.array([A.eye(T(i)) for i in range(F0,F1+2)]); g=np.linalg.norm(np.diff(G,axis=0)*[np.cos(np.radians(20)),1],axis=1)*30; e=np.linalg.norm(np.diff(E,axis=0),axis=1)*30
sp=np.maximum(g/60.,e/.45)
def key(K):                                                                          # hands on the way
    q=np.zeros(n)
    for (a,x),(b,y) in zip(K,K[1:]):
        if x!=y: i,j=int((a+A.X0)*30)-F0,int((b+A.X0)*30)-F0; q[max(0,i):max(0,j)+1]=.6 if b-a<.75 else .3 
    return q
sp=np.maximum(sp,np.maximum(key(A.RKP),key(A.LKP)))
for i in range(n):
    t=T(i+F0)
    if A.wphase(t)>0 or A.wphase(t+1/30)>0: sp[i]=9
    if A.RUSH<t<0 or 12.7<t<17.2: sp[i]=max(sp[i],1.)
    if A.LEAP-.35<t<A.SLAM1+.5 or A.BLOW1-.3<t<A.BLOW1+.35: sp[i]=9
    if 17.2<=t<20.6 or 23.5<t<24.6 or 26.6<t<28.6: sp[i]=max(sp[i],1.)
    if -14.6<t<A.RUSH: sp[i]=max(sp[i],.2)
step=np.where(sp>=1.6,1,np.where(sp>=.5,2,4)); L=[]
for i in range(n):
    s=step[max(0,i-3):i+4]; f=i+F0
    if 2968<=f<3352: continue
    k=step[i]
    if f%4==0 or (f%2==0 and step[max(0,i-1):i+2].min()<=2) or k==1: L.append(f)
if __name__=='__main__':
    L=sorted(set(L)); o=[f for f in L if f%16==0]+[f for f in L if f%16==8]+[f for f in L if f%8==4]+[f for f in L if f%4==2]+[f for f in L if f%2]; print(len(L),'pre',sum(f<2968 for f in L),'post',sum(f>=3352 for f in L),'coarse',sum(f%16==0 for f in L),file=sys.stderr); print(','.join(map(str,o)))
