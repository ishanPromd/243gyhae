"""the lower corner of the driver's window: its glass faces the wrong way there and mirrors like polished black. Gives it the thin reflection of the rest of the pane.  python winfix.py (once, after merge.py)"""
import numpy as np,cv2,os
G='amb btn clu disp dome haz head line rear torch torch2'.split(); Y0,Y1,X0,X1=700,1170,130,1010; O=lambda n:np.lib.format.open_memmap(f'cab0/{n}.npy','r+')
B=[(130,1160),(300,1158),(500,1148),(600,1136),(690,1125),(800,1117),(927,1107),(1010,1096)]                      # where the glass meets its rubber seal
a=O('a'); q=np.array(a[Y0:Y1,X0:X1]).astype('f4'); assert not os.path.exists('cab0_win.npz'),'done already'
yy,xx=np.mgrid[Y0:Y1,X0:X1]; yb=np.interp(xx[0],*zip(*B)); inside=np.clip((yb[None]-yy)/2.+.5,0,1)
t=np.where((xx>597)&(yy>965),1,q<.995)*inside*np.clip((1010-xx)/30.,0,1); r=1-t*(1-np.minimum(1,.09/np.maximum(q,1e-3)))
sv={'a':q.astype('f2')}
for n in G: o=O(n); sv[n]=np.array(o[Y0:Y1,X0:X1]); o[Y0:Y1,X0:X1]=(sv[n].astype('f4')*r[...,None]).astype(o.dtype); o.flush()
np.savez('cab0_win.npz',**sv); a[Y0:Y1,X0:X1]=(q*r).astype(a.dtype); a.flush(); print('ok',r.min(),r.mean())
