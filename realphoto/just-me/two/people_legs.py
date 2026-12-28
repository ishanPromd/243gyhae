"""trousers and shoes cut from the body (standing pose), wide enough to hang like cloth"""
import numpy as np,fig
def trousers():
    b=fig.Body(); v,f=b.part((b.V[:,2]<1.05)&(np.abs(b.V[:,0])<.33)); v=v.copy(); ax=np.where(v[:,0]>0,1,-1); hx=.105; kx=.125; z=v[:,2]; cx=ax*np.interp(z,[0,.10,.50,.92],[.135,.13,kx,hx]); cy=np.interp(z,[.1,.5,.92],[.03,.01,.0]); k=np.interp(z,[0,.09,.14,.5,.9,1.05],[1.10,1.10,1.55,1.30,1.10,1.06]); v[:,0]=cx+(v[:,0]-cx)*k; v[:,1]=np.where(z<.11,v[:,1]*1.08,cy+(v[:,1]-cy)*k)
    v[:,2]+=np.where((z>.12)&(z<.34),.006*np.sin(z*95+ax*2)+.004*np.sin(z*41+6*v[:,1]),0); return v,f                      # folds over the boots
