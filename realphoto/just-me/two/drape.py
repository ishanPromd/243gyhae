"""the coat of the second man while he stands over him: it hung straight like a board; now it falls in uneven folds with a wavy hem. python drape.py  (reads coat_BB_flat.npz, writes coat_BB.npz)"""
import numpy as np,os,shutil,math
def drape(X,V,a=1.,t=0.):
    """X: the coat now (n,3), V: in its rest shape. Folds start under the chest and grow towards the hem"""
    z=V[:,2]; top,hem=1.18,z.min(); w=np.clip((top-z)/(top-hem),0,1); w=w*w*(3-2*w)*.55+w*.45; arm=np.clip(1-np.clip((np.abs(V[:,0])-.30)/.05,0,1),0,1); w=w*arm
    lo=(w>.05); c=np.array([X[lo,0].mean(),X[lo,1].mean()]); d=X[:,:2]-c; r=np.linalg.norm(d,axis=1); u=d/np.maximum(r,1e-6)[:,None]; an=np.arctan2(d[:,1],d[:,0])
    f=np.zeros(len(X)); 
    for n,am,ph,sl in ((5,.50,.4,.35),(8,.62,2.1,-.55),(13,.34,4.0,.8)): f+=am*np.cos(n*an+ph+sl*(top-z)*3+.35*np.sin(2*an+ph)+.10*math.sin(t*1.7+n))
    f=np.where(f>0,f,.55*f); Y=X.copy(); Y[:,:2]+=u*(a*w*(.024*f+.020))[:,None]; q=np.clip((.62-z)/(.62-hem),0,1); Y[:,2]+=a*arm*q*(.020*np.cos(3*an+1.)+.011*np.cos(7*an+.3)); return Y
if __name__=='__main__':
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    if not os.path.exists('coat_BB_flat.npz'): shutil.copy('coat_BB.npz','coat_BB_flat.npz')
    z=np.load('coat_BB_flat.npz'); i,c,X=z['i'],z['c'],z['X'].copy(); V=np.load('coat_b.npz')['V'].astype('f8'); n=0
    for k in np.where(i>=4572)[0]: X[k]=drape(X[k].astype('f8'),V,1.,i[k]/30).astype('f2'); n+=1
    np.savez('coat_BB_new.npz',i=i,c=c,X=X); os.replace('coat_BB_new.npz','coat_BB.npz'); print('changed',n)
