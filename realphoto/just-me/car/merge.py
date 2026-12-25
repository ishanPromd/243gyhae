"""strips -> one memory-mapped picture per lamp: cab0/<lamp>.npy (all around the driver's seat), cab1/ (looking back)"""
import numpy as np,os,cv2,sys; from car6 import GR
def fillin(D,m):
    """spread known distances into the holes, softly"""
    d=D*m; w=m.astype('f4'); out=np.where(m,D,0).astype('f4'); done=m.copy()
    for s in (2,4,8,16,32,64,128):
        a=cv2.GaussianBlur(d,(0,0),s); b=cv2.GaussianBlur(w,(0,0),s); k=(~done)&(b>.02); out[k]=(a/np.maximum(b,1e-6))[k]; done|=k
    out[~done]=np.median(D[m]); return out
def main(st,names,lon,lat,ppd,over=()):
    W,H=round((lon[1]-lon[0])*ppd),round((lat[1]-lat[0])*ppd); os.makedirs(f'cab{st}',exist_ok=True); wsum=np.zeros(W,'f4'); P=[]
    for n in names:
        if not os.path.exists(f'pano/{n}.npz'): print('missing',n); continue
        z=np.load(f'pano/{n}.npz'); b=z['box']; x0=round((b[0]-lon[0])*ppd); w=z['a'].shape[1]; r=np.ones(w,'f4'); m=2*ppd; e=np.linspace(0,1,m); r[:m]=np.minimum(r[:m],e) if b[0]>lon[0] else r[:m]; r[-m:]=np.minimum(r[-m:],e[::-1]) if b[1]<lon[1] else r[-m:]; a,c=max(0,x0),min(W,x0+w); P.append((z,x0,a,c,r)); wsum[a:c]+=r[a-x0:c-x0]
    PT=[]
    for n in over:                                                                     # smaller pictures laid over the strips, with soft edges
        z=np.load(f'pano/{n}.npz'); b=z['box']; h,w=z['a'].shape; x0,y0=round((b[0]-lon[0])*ppd),round((lat[1]-b[3])*ppd); m=int(ppd*.8); r=np.minimum(np.minimum(np.arange(w),np.arange(w)[::-1])[None]/m,np.minimum(np.arange(h),np.arange(h)[::-1])[:,None]/m).clip(0,1).astype('f4'); a0,a1,b0,b1=max(0,x0),min(W,x0+w),max(0,y0),min(H,y0+h); PT.append((z,np.s_[b0:b1,a0:a1],np.s_[b0-y0:b1-y0,a0-x0:a1-x0],r))
    def put(k,ch,t,mode='mix'):
        o=np.lib.format.open_memmap(f'cab{st}/{k}.npy','w+',t,(H,W,3) if ch==3 else (H,W)); buf=np.zeros(o.shape,'f4')
        for z,x0,a,c,r in P:
            q=z[k][:,a-x0:c-x0].astype('f4')
            if mode=='mix': ww=(r[a-x0:c-x0]/np.maximum(wsum[a:c],1e-6))[None]; buf[:,a:c]+=q*(ww[...,None] if ch==3 else ww)
            else: s=r[a-x0:c-x0]>=.499; buf[:,a:c][:,s]=q[:,s]
        for z,D,Q,r in PT:
            q=z[k][Q].astype('f4'); w=r[Q]
            if mode=='cut': buf[D]=np.where(w>=.5,q,buf[D])
            else: w=w[...,None] if ch==3 else w; buf[D]=buf[D]*(1-w)+q*w
        return o,buf
    oi,I=put('i',1,'u1','cut'); oi[:]=I; oa,A=put('a',1,'f2'); oa[:]=A; od,Dd=put('d',1,'f2','cut'); ok=(Dd>.05)&(A>.6); od[:]=Dd; s=cv2.resize(np.where(ok,Dd,0),(W//4,H//4),interpolation=cv2.INTER_AREA); m=cv2.resize(ok.astype('f4'),(W//4,H//4),interpolation=cv2.INTER_AREA); np.save(f'cab{st}/depth.npy',cv2.GaussianBlur(fillin(s/np.maximum(m,1e-6),m>.5),(0,0),1.).astype('f4'))
    for i,k in ((1,'disp'),(2,'clu'),(3,'mir')): m=(I==i).astype('u1'); ys,xs=np.nonzero(m); print(k,'box px',xs.min(),xs.max(),ys.min(),ys.max(),'lon',(lon[0]+xs.min()/ppd).round(1),(lon[0]+xs.max()/ppd).round(1),'lat',(lat[1]-ys.max()/ppd).round(1),(lat[1]-ys.min()/ppd).round(1)) if len(xs) else print(k,'none')
    for g in GR:
        o,B=put(g,3,'f2')
        if g in('disp','clu'): k=1 if g=='disp' else 2; w=np.clip(A,0,1); B*=(.22+.78*np.where(I==0,w,1))[...,None]; B[cv2.dilate((I==k).astype('u1'),np.ones((3,3)))>0]=0
        o[:]=np.maximum(B,0)
    print('merged',st,W,H)
if __name__=='__main__':
    if sys.argv[1]=='0': main(0,('l0','c0','r0'),(-112,112),(-84,48),18,[n for n in ('ws','mi') if os.path.exists(f'pano/{n}.npz')])
    else: main(1,('a1','b1'),(58,206),(-66,34),15)
