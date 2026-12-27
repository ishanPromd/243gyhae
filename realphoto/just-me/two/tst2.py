import one9 as N,act9 as A,numpy as np
IX=N.IX; bad=[]
for F in np.arange(118,A.THROW,1/60):
    a,b=map(np.array,N.one(F)['pipe']); m=min(N.sdg(a+(b-a)*k) for k in np.linspace(0,1,12)); m<0 and bad.append((round(F,2),round(m,3)))
print('steel behind the glass:',bad[:12],len(bad))
for F in (A.HIT1,A.HIT2,A.HIT3): S=N.one(F); print('blow',F,'tip over the glass',round(N.sdg(S['pipe'][1]),3),'length',round(float(np.linalg.norm(np.array(S['pipe'][1])-S['pipe'][0])),3),'tip',np.round(S['pipe'][1],2), 'before',[round(N.sdg(N.one(F-d)['pipe'][1]),2) for d in (.1,.066,.033)],'after',[round(N.sdg(N.one(F+d)['pipe'][1]),2) for d in (.033,.066,.1,.2)])
T=np.arange(117.99,A.CUT,1/30); K=('Head','hand_l','hand_r','spine_03'); X=np.array([[N.one(F)['P'][IX[k]] for k in K] for F in T]); v=np.linalg.norm(np.diff(X,axis=0),axis=2)*30; dv=np.abs(np.diff(v,axis=0))
for i in np.where((dv>4).any(1))[0]: print('F',T[i+1].round(2),v[i].round(1),'->',v[i+1].round(1))
c=(v[:,:3].max(1)<.05); r=0
for i in range(len(c)):
    r=r+1 if c[i] else 0
    if r and (i==len(c)-1 or not c[i+1]) and r>9: print('still from',T[i-r+1].round(2),'for',round(r/30,2))
for F in (127.4,127.65,127.83,128.0,128.25,128.6,128.9,130,132,134,136,137.5): S=N.one(F); print(F,{k:np.round(S['P'][IX[k]],2).tolist() for k in ('pelvis','neck_01','Head','hand_l','hand_r')},'grip',round(S['H']['l'][3],2),round(S['H']['r'][3],2),'pipe',S['pipe'] and np.round(S['pipe'][1],2).tolist())
