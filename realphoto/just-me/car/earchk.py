"""which pictures between phone-to-ear and phone-drops show the phone or the hand that holds it"""
import json,os,sys,numpy as np; sys.path.insert(0,'../film'); import act,tl as T
U=json.load(open('use.json')); a,b=int((T.EAR+.33)*30),int((T.RUN-.3)*30); s={}
for i in range(a,min(b,len(U))):
    for k in U[i][:2]: s.setdefault(k,[]).append(i)
r=[]
for k in sorted(s):
    p=f'fg/{k:04d}.npz'
    if not os.path.exists(p): continue
    z=np.load(p); I=z['i']; A=z['a']>20; n=int((I[A]==11).sum())
    if n>30: h=act.head(k/30); r.append((k,round(n/A.size*100,1),round(float(h[0])),s[k][0],s[k][-1]))
print(a,b,len(s),'pictures; with phone:',len(r)); print(*r,sep='\n')
