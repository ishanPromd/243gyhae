import numpy as np,os,act9 as P
SR=48000; W='/dev/shm/b9'; z=np.load('snd9_side.npz'); T00=57.
n=np.load(W+'/pipe.2.npy',mmap_mode='r').shape[0]; print('samples',n/SR)
B=((60,200),(200,600),(600,1500),(1500,3000),(3000,7000))
def bd(y): X=np.abs(np.fft.rfft(y*np.hanning(len(y))[:,None],axis=0))**2; f=np.fft.rfftfreq(len(y),1/SR); return np.array([X[(f>=a)&(f<b)].sum()/len(y)**2*8+1e-14 for a,b in B])
for nm,F in (('tong',P.DROP),('tang',P.DROP+.42),('tang2',P.DROP+.71),('tang3',P.DROP+.98)):
    i=int((F-T00)*SR); R={}
    for f in sorted(os.listdir(W)):
        if f.endswith('.2.npy'): R[f[:-6]]=bd(np.load(f'{W}/{f}',mmap_mode='r')[i:i+int(.22*SR)].astype('f8'))
    y=np.load(W+'/pipe.2.npy',mmap_mode='r')[i:i+int(.22*SR)].astype('f8'); print(nm,'L-R of the steel alone',round(10*np.log10((y[:,0]**2).mean()/(y[:,1]**2).mean()),1))
    for k,v in sorted(R.items(),key=lambda q:-q[1].sum())[:8]: print('   %-7s'%k,(10*np.log10(v)).round(0).astype(int))
