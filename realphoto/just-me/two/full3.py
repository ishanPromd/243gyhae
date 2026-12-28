"""postures of the two for the ending, added to the prepared ones. python full3.py -> pose_A.npz pose_B.npz"""
import sys; sys.path[:0]=['.','../n7']; import act9,numpy as np,os,shutil; sys.modules['act8']=act9; import pose10 as Q, gend as G
from one9 import mix
for n,rg,fn in (('A',G.RGA,'one'),('B',G.RGB,'two')):
    if len(sys.argv)>1 and n not in sys.argv[1]: continue
    f=f'pose_{n}.npz'; b=f'pose_{n}_f2.npz'
    if not os.path.exists(b): shutil.copy(f,b)
    setattr(Q,fn,getattr(G,fn)); O=Q.bank(n,rg); K=('D','P','H','pipe'); N={k:np.concatenate([o[k] for o in O]).astype('f8') for k in ('T',)+K}; z=np.load(b); old=z['T']<139.5; o={k:z[k].astype('f8') for k in ('T',)+K}; new=N['T']>=139.5
    J=np.nonzero((N['T']>=139.5)&(N['T']<139.62))[0]                                       # one tenth of a second in which the two solutions melt into each other
    for i in J:
        k=np.argmin(np.abs(o['T']-N['T'][i])); u=(N['T'][i]-139.5)/.12; u=u*u*(3-2*u); N['D'][i]=mix(o['D'][k],N['D'][i],u)
        for q in ('P','H','pipe'): N[q][i]=o[q][k]*(1-u)+N[q][i]*u
    Z={k:np.concatenate([o[k][old],N[k][new]]) for k in K}; T=np.r_[o['T'][old],N['T'][new]]; np.savez_compressed(f,T=T,**{k:Z[k].astype('f4') for k in K}); j=np.linalg.norm(np.diff(Z['P'],axis=0),axis=2).max(1)/np.diff(T); s=(np.diff(T)<.02)&(T[1:]>138.5); a=np.argsort(-np.where(s,j,0))[:5]; print(n,len(T),'fastest points [m/s]',[(round(T[i+1],2),round(j[i],1)) for i in a])
