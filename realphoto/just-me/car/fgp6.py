"""new pictures of his arms for the moments where he now looks somewhere else. python fgp6.py plan | run WORKER WORKERS  -> fgp/NNNN.npz, jobsp.json, usep.json"""
import sys,json,os,inspect,time
import fg6; from fg6 import *
WIN=[(0,34),(104,160),(279,338),(2440,2512)]
if __name__=='__main__':
    if sys.argv[1]=='plan':
        J=[]; U={}; src=inspect.getsource(fg6.plan)
        for a,b in WIN:
            ns=dict(vars(fg6)); q=src.replace('N=int(LAST*FPS)','N=%d'%(b-a+1)).replace('i/FPS','((i+%d)/FPS)'%a).replace('c/FPS','((c+%d)/FPS)'%a).replace("open('jobs.json','w')","open('tp_j.json','w')").replace("open('use.json','w')","open('tp_u.json','w')"); assert q.count('+%d)/FPS'%a)>=5,q.count('+%d)/FPS'%a); exec(q,ns); ns['plan']()
            for j in json.load(open('tp_j.json')): j['id']+=a; J.append(j)
            for i,(x,y,u) in enumerate(json.load(open('tp_u.json'))): U[i+a]=(x+a,y+a,u)
        json.dump(J,open('jobsp.json','w')); json.dump(U,open('usep.json','w')); print(len(J),'jobs'); os.remove('tp_j.json'); os.remove('tp_u.json')
    if sys.argv[1]=='run':
        me,nw=int(sys.argv[2]),int(sys.argv[3]); os.makedirs('fgp',exist_ok=True); r=None; T0=time.time(); n=0
        for k,j in enumerate(json.load(open('jobsp.json'))):
            f='fgp/%04d'%j['id']
            if k%nw!=me or os.path.exists(f+'.npz'): continue
            r=r or Rig(SPP,int(os.environ.get('TH','2'))); r.pose(j['t'],j['jk'],j['ph']); r.s.cycles.samples=SPP if j['n']<6 else SPP+1; store(f,r.shoot(j['eye'],j['yp'],j['f'],j['b'],j['g'],'p%d'%me),j['eye']); n+=1; print('JOB',j['id'],round((time.time()-T0)/n,1),'s each',flush=True)
