import numpy as np,sys
z=np.load('snd8/s_side.npz'); a=float(sys.argv[1]); b=float(sys.argv[2]); st=float(sys.argv[3]) if len(sys.argv)>3 else 1.
ks=['truck','rain','dread','steps','bat','behind','belt','hands','wiper','lock','me','nina','heart','breath','feet','car','survey','other','driver','door','grab','hazard']; print('film  test  '+' '.join(k[:6].rjust(6) for k in ks)); T=np.arange(a,b,st)
for x in T:
    i=int((x-50)*10); j=max(i+1,int((x+st-50)*10)); r=[]
    for k in ks: q=z[k][:,i:j]; r.append(10*np.log10((10**(q/10)).mean()+1e-9) if q.size else -99)
    print('%5.1f %5.1f '%(x,x-98.933)+' '.join(('%6.0f'%v if v>-75 else '     .') for v in r))
