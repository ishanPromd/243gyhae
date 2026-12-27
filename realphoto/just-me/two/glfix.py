"""pieces that stay caught high up behind the sun visor or in a pillar are taken out from the moment they are caught (nobody can see them there)"""
import numpy as np, act9 as A
z=dict(np.load('glass10.npz')); T,O=z['T'],z['O']; e=O[min(len(T)-1,int((A.HIT3+1.5-T[0])*120))]; bad=np.nonzero(e[:,2]>1.13)[0]; v=np.linalg.norm(np.diff(O,axis=0),axis=2)*120
for j in bad: q=np.nonzero((v[:,j]<.6)&(O[1:,j,2]>1.13)&(T[1:]>A.HIT2+.05)&(np.arange(len(v))>(np.nonzero(v[:,j]>.01)[0][:1].sum())))[0]; i=int(q[0]) if len(q) else int((A.HIT3+1.-T[0])*120); O[i:,j]=(0,0,-5)
z['O']=O; np.savez('glass10.npz',**z); m=np.linalg.norm(np.diff(O,axis=0),axis=2)*120; i0=int((A.HIT3-T[0])*120); print('taken out',len(bad),'still flying',[(q,int((m[i0+int(q*120)]>.05).sum())) for q in (.4,.8,1.2,1.6,2.,3.)])
