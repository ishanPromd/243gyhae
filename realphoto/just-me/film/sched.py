"""renders the film in pieces of 150 frames, each one as soon as all its pictures are there. python sched.py (runs until the film is complete)"""
import json,os,time,subprocess,sys,tl as T
C='../car/'; U={i:(a,b,'fg') for i,(a,b,u) in enumerate(json.load(open(C+'use.json')))}; U.update({i+4429:(a,b,'fgm') for i,(a,b,u) in enumerate(json.load(open(C+'usem.json')))}); MK=json.load(open(C+'mirror6.json')); N=int(round(T.DUR*30)); sys.path.insert(0,C)
TR=range(int(sys.argv[1]),int(sys.argv[2])+1); DO=range(int(sys.argv[3]),int(sys.argv[4])+1); STEP=150; run={}; o='../parts/'; os.makedirs(o,exist_ok=True); E=os.path.exists
def need(a,b):
    s=set()
    for i in range(a,min(b+1,N)):                                                         # one more: the blur of the last hand looks ahead
        if i in U: s|={f'{C}{U[i][2]}/{U[i][0]:04d}.npz',f'{C}{U[i][2]}/{U[i][1]:04d}.npz'}
        s.add(C+'mir6/'+MK.get(str(i),'00_50_00')+'.npz')
        if i in TR: s.add(f'truck6/{i:05d}.npz')
        if i in DO: s.add(f'door6/{i:05d}.npz')
    return s
P=[(a,min(a+STEP,N),need(a,min(a+STEP,N))) for a in range(0,N,STEP)]; old=lambda f:E(f) and time.time()-os.path.getmtime(f)>45
free=lambda:int(next(l for l in open('/proc/meminfo') if l.startswith('MemAvailable')).split()[1])/1e6
env=dict(os.environ,OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',CVT='1'); env.pop('DRAFT',None)
if 'list' in sys.argv: print([(a,sum(not E(f) for f in s)) for a,b,s in P]); sys.exit()
while True:
    for a in list(run):
        if run[a].poll() is not None: print(time.strftime('%H:%M'),'part',a,'ok' if run[a].returncode==0 else 'FAILED',flush=True); run.pop(a)
    left=[(a,b,s) for a,b,s in P if not E(f'{o}{a:05d}.mp4') and a not in run]
    if not left and not run: print('all parts',flush=True); break
    big=int(subprocess.run("pgrep -fc 'fg6.py run|fgm6.py run|fgp6.py run'",shell=True,capture_output=True,text=True).stdout or 0)-1; mx={2:1,1:2}.get(max(0,big),4) if big>0 else 4
    if E('sched.max'): mx=int(open('sched.max').read())
    if len(run)<mx and free()>2.6:
        for a,b,s in left:
            if all(old(f) for f in s): run[a]=subprocess.Popen([sys.executable,'film6.py','part',str(a),str(b),f'{o}{a:05d}.mp4'],env=env,stdout=open(f'{o}{a:05d}.log','w'),stderr=subprocess.STDOUT); time.sleep(6); break
    time.sleep(6)
