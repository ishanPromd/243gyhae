"""does any joint jump? the size of the sudden change (mm) from picture to picture, 60 a second. python smooth10.py [limit]"""
import sys,numpy as np,pose10 as Q; lim=float(sys.argv[1]) if len(sys.argv)>1 else 45.; IX=Q.IX
for n,rs in (('A',((88.6,101.6),(115.6,140.0))),('B',((134.95,140.),))):
    b=Q.Bank(n)
    for a,c in rs:
        T=np.arange(int(a*60)+1,int(c*60))/60; S=[b(t) for t in T]
        for k in ('lowerarm_l','lowerarm_r','upperarm_l','upperarm_r','hand_l','hand_r','calf_l','calf_r','foot_l','foot_r','pelvis','spine_03','Head'):
            X=np.array([s['P'][IX[k]] for s in S]); d=np.linalg.norm(X[2:]-2*X[1:-1]+X[:-2],axis=1)*1000; h=[(T[j+1].round(2),int(d[j])) for j in range(len(d)) if d[j]>lim and d[j]==d[max(0,j-4):j+5].max()]
            if h: print(n,k,h)
        for q in 'lr':
            for m,nm in ((1,'fingers'),(2,'palm')):
                X=np.array([s['H'][q][m] for s in S]); d=np.degrees(np.arccos(np.clip((X[1:]*X[:-1]).sum(1),-1,1))); d=np.abs(np.diff(d)); h=[(T[j+1].round(2),int(d[j])) for j in range(len(d)) if d[j]>8 and d[j]==d[max(0,j-4):j+5].max()]
                if h: print(n,'hand',q,nm,'degrees',h)
