"""does the cloth tremble? size of the second difference (mm) from picture to picture"""
import numpy as np
for n,rs in (('coat_A.npz',((88.8,101.6),(115.8,117.1),(118.1,119.0),(119.1,120.1),(120.3,122.9),(123.1,127.1),(127.4,129.8),(130.,131.),(131.,134.4),(134.6,137.6),(137.7,139.9))),('coat_BB.npz',((135.,137.1),(137.3,139.9)))):
    z=np.load(n); i=z['i']; X=z['X'].astype('f4')+z['c'][:,None]
    for a,b in rs:
        k=[j for j in range(1,len(i)-1) if a<=i[j]/30<=b and i[j+1]-i[j-1]==2]; d=np.array([np.linalg.norm(X[j+1]-2*X[j]+X[j-1],axis=1) for j in k])*1000; w=k[int(np.argmax(np.percentile(d,99,axis=1)))]; print(n[:7],a,b,'median %.2f p95 %.1f p99 %.1f max %.0f'%(np.median(d),np.percentile(d,95),np.percentile(d,99),d.max()),'worst at %.2f'%(i[w]/30))
