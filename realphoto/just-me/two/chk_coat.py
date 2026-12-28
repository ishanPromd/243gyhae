import numpy as np
for n in ('coat_A','coat_BB'):
    z=np.load(n+'.npz'); i,c=z['i'],z['c']; print(n,'gaps',[(int(a),int(b)) for a,b in zip(i,i[1:]) if b-a>1 and b>4180]); k=np.where(i>=4170)[0]; X=z['X'][k].astype('f4')+c[k][:,None]; j=i[k]; d=np.linalg.norm(np.diff(X,axis=0),axis=2); ok=np.diff(j)==1; m=d.max(1)*ok*1000; a=np.median(d,1)*ok*1000; print(' largest cloth move mm/picture',m.max().round(),'at F',j[1:][m.argmax()]/30,' median',a.max().round(),'at',j[1:][a.argmax()]/30); zz=X[...,2].min(1); print(' lowest point of the cloth (road is about -.75)',zz.min().round(3),'at',j[zz.argmin()]/30)
    s=np.abs(np.diff(d.max(1)))*1000; top=np.argsort(-m)[:8]; print(' top',[(round(float(j[1:][q]/30),2),int(m[q]),int(a[q])) for q in top])
