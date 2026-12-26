# finishes the film piece by piece behind the render: python pieces.py K N  -> seg/00xxxx.mp4
import os,subprocess,sys,time
K,N=int(sys.argv[1]),int(sys.argv[2]); full={int(x) for x in open('fl_full.txt').read().split(',')}; now={int(x) for x in open('fl.txt').read().split(',')}
P=[]
for a,b in ((1552,2968),(3352,4024)):
    while a<b: P.append((a,min(a+59,b))) if b-a<90 and b-a<=59 else P.append((a,a+59 if b-a>=90 else b)); a=P[-1][1]
P=P[K::N]
while P:
    for q in P:
        a,b=q
        if os.path.exists(f'seg/{a:06d}.mp4'): P.remove(q); break
        if all(os.path.exists(f'fr8/{x:05d}.npz') for x in now if a-8<=x<b+8):
            t=time.time(); r=subprocess.run([sys.executable,'-W','ignore','comp8.py','part',str(a),str(b),f'seg/{a:06d}.mp4'],stdin=subprocess.DEVNULL); print(a,b,r.returncode,round(time.time()-t),flush=True); P.remove(q); break
    else: time.sleep(20)
print('all done',flush=True)
