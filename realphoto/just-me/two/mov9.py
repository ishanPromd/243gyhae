import numpy as np, one9 as N, act9 as A
IX=N.IX; K=('Head','hand_l','hand_r','spine_03'); T=np.arange(116.55,136.1,1/30); X=np.array([[N.one(F)['P'][IX[k]] for k in K] for F in T]); v=np.linalg.norm(np.diff(X,axis=0),axis=2)*30; dv=np.abs(np.diff(v,axis=0))
for i in np.where((dv>4).any(1))[0]: print('F',T[i+1].round(2),v[i].round(1),'->',v[i+1].round(1))
c=(v[:,:3].max(1)<.05); r=0
for i in range(len(c)):
    r=r+1 if c[i] else 0
    if r and (i==len(c)-1 or not c[i+1]) and r>9: print('still from',T[i-r+1].round(2),'for',round(r/30,2),'s')
print('speed',[(round(float(T[i]),1),*v[i:i+6].max(0)[:3].round(2)) for i in range(0,len(v)-6,9)])
