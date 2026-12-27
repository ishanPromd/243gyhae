"""do his fists stay on the jacket while he tears? and how much do chest, head and elbows move against Daniel"""
import numpy as np,pose10 as Q,one9 as N,act9 as A; from pose10 import IX; np.set_printoptions(precision=2,suppress=True)
O=Q.bank('A',[(137.2,140.25)],0); g=Q.Bank('A',O); T=np.arange(137.6,139.9,1/60); R=[]
for F in T:
    s=g(F); P=s['P']; e=A.eye(F-140); R.append([*(np.linalg.norm(P[IX['hand_'+q]]-N.jhold(F,q)[1])*1000 for q in 'lr'),*(P[IX['Head']]-e),*(P[IX['spine_03']]-e),*(P[IX['lowerarm_l']]-e),*(P[IX['lowerarm_r']]-e)]+[np.degrees(np.arccos(np.clip(np.dot(*(lambda u,v:(u/np.linalg.norm(u),v/np.linalg.norm(v)))(P[IX['lowerarm_'+q]]-P[IX['upperarm_'+q]],P[IX['hand_'+q]]-P[IX['lowerarm_'+q]])),-1,1))) for q in 'lr'])
R=np.array(R); 
for F in (137.9,138.05,138.1,138.2,138.35,138.5,138.75,138.9,139.05,139.3,139.45,139.6,139.8): r=R[int((F-137.6)*60)]; print(F,'slip mm',r[:2].round(),'head-eye',r[2:5],'elbow bend',r[-2:].round())
m=T>138.12; print('largest slip after the grab',R[m,:2].max(0).round(),'head moves against him by',np.ptp(R[m,2:5],0),'elbow bend range',np.ptp(R[m,-2:],0).round())
d=np.linalg.norm(np.diff(R[:,2:5],2,axis=0),axis=1)*3600; k=np.argsort(-d)[:5]; print('head jolts',[(T[i+1].round(2),int(d[i])) for i in k])
