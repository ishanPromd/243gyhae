"""how loud Daniel and Nina are in every frame -> voice.npz (his head moves when he talks, her voice draws the bars on the display)"""
import subprocess,sys,numpy as np,tl as T; SR=16000; n=int(T.DUR*30)+2; o={k:np.zeros(n) for k in 'dnr'}; c={}
for l in T.AT:
    if l[0] not in 'dnr': continue
    f=T.C[l]['take']; c.setdefault(f,np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{sys.argv[1]}/{f}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4')); x=c[f]; P=[x[int(a*SR):int(b*SR)] for a,b in T.C[l]['cut']]; y=np.concatenate(sum([[p]+([np.zeros(int(T.GAP*SR))] if l=='d24' and i==0 else []) for i,p in enumerate(P)],[])); e=np.array([np.sqrt((y[max(0,int((j-.7)/30*SR)):int((j+1.7)/30*SR)]**2).mean()+1e-12) for j in range(int(len(y)/SR*30))]); e=(e/np.percentile(e,95)).clip(0,1.2); e=np.where(e<.06,0,e)**.8; a=int(round(T.AT[l]*30)); m=min(len(e),n-a); o[l[0]][a:a+m]=np.maximum(o[l[0]][a:a+m],e[:m])
np.savez('voice.npz',**{k:np.minimum(v,1) for k,v in o.items()}); print({k:round(float((v>.1).mean()),2) for k,v in o.items()})
