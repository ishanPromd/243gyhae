"""sudden changes of speed of the main joints: python jolt.py A|B from to"""
import sys,numpy as np, pose10 as Q
from pose10 import IX
n,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]); O=Q.bank(n,[(a,b)],0); g=Q.Bank(n,O); T=np.arange(a+.1,b-.1,1/60); N=('pelvis','neck_01','Head','hand_l','hand_r','lowerarm_l','lowerarm_r','calf_l','calf_r','foot_l','foot_r'); G=[g(F) for F in T]; X=np.array([[s['P'][IX[q]] for q in N]+[s['pipe'][0],s['pipe'][1]] for s in G]); v=np.linalg.norm(np.gradient(X,1/60,axis=0),axis=2); c=np.linalg.norm(np.diff(X,2,axis=0),axis=2)*3600
for i,q in enumerate(N+('pole0','pole1')): k=np.argsort(-c[:,i])[:4]; print(f'{q:10s} fastest {v[:,i].max():5.2f} m/s at {T[v[:,i].argmax()]:.2f}  jolts',[(round(float(T[j+1]),2),int(c[j,i])) for j in k])
