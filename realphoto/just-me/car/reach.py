"""does every hand still sit on its arm? distance between the wrist he wants and the wrist the arm can reach, for every 4th frame. python reach.py WORKER WORKERS"""
import sys; from car6 import *; sys.path.insert(0,'../film'); import act,fig,body6 as B6; from fig import sm
c=fig.Coat(False); sh0=(c.J[1][0]+c.J[-1][0])/2; W,N=int(sys.argv[1]),int(sys.argv[2]); bad=[]; A_=[]
for i in range(W*4,int((act.T.OPEN+.8)*30),4*N):
    t=i/30; L,R=act.hand(-1,t),act.hand(1,t); sh,tw,ro=act.body(t); T=B6.rot((0,0,1),tw)@B6.rot((0,1,0),ro); A=T@B6.FLIP*B6.CS; inv=np.linalg.inv(A)
    for g,h in ((1,L),(-1,R)):
        if h is None: continue
        p=inv@(np.array(h['p'],float)-sh)+sh0; S_=c.J[g][0]; ar=np.linalg.norm(c.J[g][1]-c.J[g][0])+np.linalg.norm(c.J[g][2]-c.J[g][1]); d=np.linalg.norm(p-S_); A_.append(d/ar)
        fd=None
        if d>ar*1.0: bad.append((round(t,2),'L' if g>0 else 'R',round((d-ar)*100,1)))
print(W,'worst',round(max(A_),3),'too far [cm]:',bad)
