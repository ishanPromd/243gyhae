"""the new walk: the recording of a man who stands, then sets off with a hanging head and walks slowly and evenly (c105_14), at its own speed; a carrying foot never slides -> walk_n.npz (D turns, X hips, w which part of which sole carries, lk how far a foot must be moved to stay put)"""
import sys,os,shutil; sys.path[:0]=['.','../n7']; import act9; sys.modules['act8']=act9
import numpy as np; from bones9 import *
D,H,S=clip('c105_14'); Q=smooth(H[:,:2],91); v=np.gradient(Q,axis=0); h=np.unwrap(np.arctan2(v[:,1],v[:,0]))
def cut(t0,t1,hold=0.):
    """a part, turned so that he walks towards -y; before `hold` he stands, and the direction of his first steps counts"""
    i0,i1=int(t0*60),int(t1*60); g=np.hanning(61); g/=g.sum(); q=h.copy(); j=int(hold*60); q[:j]=np.median(h[j:j+90]) if j else q[:j]; q=np.convolve(np.pad(q,30,'edge'),g,'valid'); a=-pi_/2-q; c,s=np.cos(a),np.sin(a); Z=np.zeros((len(a),3,3)); Z[:,0,0]=c; Z[:,0,1]=-s; Z[:,1,0]=s; Z[:,1,1]=c; Z[:,2,2]=1; return Z[i0:i1,None]@D[i0:i1],H[i0:i1,2],S[i0:i1]
a0,a,b=cut(1.9,9.2,3.4),cut(4.1,9.2),cut(14.3,19.6); W,z,S=chain([a0,b]+[a,b]*4); X,hs,w=ground(W,z,S); t=np.arange(len(W))/60
F=feet(W,X[:,2]); F[...,:2]+=X[:,None,None,:2]; lk=np.zeros((len(W),2,2)); st=[]
for k in (0,1):
    c=w[:,k].sum(1); on=c>.30; i=0; V=np.diff(F[:,k,:,:2],axis=0)*60; ww=w[1:,k]/(w[1:,k].sum(1,keepdims=True)+1e-9); vc=(V*ww[...,None]).sum(1); seg=[]                        # speed of the part that carries
    while i<len(on):
        if on[i]:
            j=i
            while j<len(on) and on[j]: j+=1
            if j-i>8: o=-np.r_[np.zeros((1,2)),np.cumsum(vc[i:j-1],0)]/60; o-=o.mean(0); lk[i:j,k]=o; seg.append((i,j)); st.append((round(i/60,2),SD[k]))
            i=j
        else: i+=1
    for (i,j),(m,n) in zip(seg,seg[1:]): r=np.linspace(0,1,m-j+2)[1:-1,None]; r=r*r*(3-2*r); lk[j:m,k]=lk[j-1,k]*(1-r)+lk[m,k]*r
    lk[:,k]=smooth(lk[:,k],5); G=F[:,k,:,:2]+lk[:,k,None]; v2=(np.diff(G,axis=0)*60*ww[...,None]).sum(1); m=on[1:]; print('foot',SD[k],'moves while it carries, m/s: before',np.percentile(np.linalg.norm(vc[m],axis=1),[50,95]).round(3),'now',np.percentile(np.linalg.norm(v2[m],axis=1),[50,95]).round(3),'moved by at most cm',(np.abs(lk[:,k]).max()*100).round(1))
np.savez_compressed('walk_n.npz',D=W.astype('f4'),X=X.astype('f4'),hs=hs.astype('f4'),w=w.astype('f4'),lk=lk.astype('f4')); v=-np.gradient(X[:,1])*60; v=np.convolve(v,np.ones(60)/60,'same'); print(len(W)/60,'s, metres',(-X[-1,1]).round(2),'speed over time',v[30::120].round(2).tolist()); st=sorted(st); print('steps begin',st[:6],'time between',np.diff([s[0] for s in st]).round(2).tolist())
