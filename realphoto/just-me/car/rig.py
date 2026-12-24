"""a hand with real finger joints. rest hand from fig.Body().hand(g): wrist at 0, fingers along -z, palm towards -g*x, thumb side -y"""
import numpy as np,fig
from fig import sm,turn,nz
FI=dict(index=(-.052,-.070,-.200),middle=(-.026,-.034,-.226),ring=(.004,.007,-.220),pinky=(.030,.038,-.193)); KN=-.118                       # y at the knuckle, y at the tip, z of the tip
class Hand:
    def __init__(s,g):
        v,f=fig.Body().hand(g); s.g=g; s.v=v; s.f=f; th=(v[:,2]<-.035)&(v[:,2]>-.140)&(v[:,1]<-.046-.0*v[:,2])&(v[:,1]<np.interp(v[:,2],[-.140,-.105,-.05],[-.068,-.056,-.040])); s.th=th
        ys=np.stack([a+(b-a)*(v[:,2]-KN)/(z-KN) for a,b,z in FI.values()],1); s.id=np.argmin(np.abs(v[:,1:2]-ys),1); s.fin=(v[:,2]<KN+.022)&~th; s.c=[]
        for k,(a,b,z) in enumerate(FI.values()):                                         # centre line of every finger
            m=s.fin&(s.id==k); L=KN-z; l=np.linspace(-.022,L,15); q=v[m]; c=[]
            for x in l: w=np.exp(-((-q[:,2]+KN-x)/.007)**2)+1e-9; lo=q[:,0]; c.append([(w*lo).sum()/w.sum(),a+(b-a)*x/L])
            s.c.append((l,np.array(c),L))
        w=v[(v[:,2]>-.012)&(v[:,2]<.010)]; s.w=(w.min(0)+w.max(0))/2; w=v[v[:,2]>.035]; s.arm=nz((w.min(0)+w.max(0))/2-s.w)
    def pose(s,ang,thumb=(0,0),arm=None):
        """ang: for index..pinky the bend at the three joints, radians; arm: direction of the forearm in the hand's frame"""
        o=s.v.copy(); g=s.g
        for k,(l,c,L) in enumerate(s.c):
            m=s.fin&(s.id==k); q=s.v[m]; x=np.clip(-q[:,2]+KN,l[0],L); a=ang[k]; J=(.0,.44*L,.72*L); W=(.013,.009,.008); G=np.linspace(l[0],L,160); th=sum(a_*sm(G,j-w,j+w) for a_,j,w in zip(a,J,W)); u=np.interp(G,l,-g*c[:,0]); du=np.gradient(u,G); tz=np.cos(th)-du*np.sin(th); tu=np.sin(th)+du*np.cos(th); d=G[1]-G[0]; Z=G[0]+np.r_[0,np.cumsum((tz[1:]+tz[:-1])/2*d)]; U=u[0]+np.r_[0,np.cumsum((tu[1:]+tu[:-1])/2*d)]; T=np.interp(x,G,th); ou=-g*q[:,0]-np.interp(x,G,u); ow=-q[:,2]+KN-x; o[m,2]=KN-(np.interp(x,G,Z)+ow*np.cos(T)-ou*np.sin(T)); o[m,0]=-g*(np.interp(x,G,U)+ow*np.sin(T)+ou*np.cos(T))
        if any(thumb):                                                                    # swings at its root: towards the palm, and towards the fingers
            c=np.array([-g*-.030,-.030,-.040]); k=sm(np.linalg.norm(s.v-c,axis=1),.012,.050)*s.th; R=fig.rot((0,1,0),-g*-thumb[0])@fig.rot((1,0,0),thumb[1]); o=o*(1-k[:,None])+((o-c)@R.T+c)*k[:,None]
        if arm is not None: R=turn(s.arm,arm); k=sm(s.v[:,2],-.022,.022)[:,None]; o=o*(1-k)+((o-s.w)@R.T+s.w)*k
        return o
GRIP=[(1.12,1.55,.75),(1.15,1.55,.75),(1.18,1.55,.75),(1.22,1.50,.75)]; OPENED=[(.25,.35,.2)]*4; POINT=[(.10,.12,.08),(1.05,1.45,.8),(1.15,1.5,.8),(1.2,1.5,.8)]
if __name__=='__main__':
    import cv2,hq; H=Hand(-1); R=[]
    for n,a,t in (('grip',GRIP,(.25,.0)),('point',POINT,(.35,.25)),('open',OPENED,(0,0))):
        q=H.pose(a,t)
        for ax in ((0,2),(1,2)): sg=1 if ax==(1,2) else -1; o=3-sum(ax); im=hq.ras([(q,H.f,(150,170,200))],lambda P:(350+P[:,ax[0]]*2600,120-P[:,2]*2300,2-sg*P[:,o])); cv2.putText(im,f'{n} {"xyz"[ax[0]]}',(10,30),0,.9,(255,255,255),2); R.append(im)
    cv2.imwrite('hq.jpg',np.vstack([np.hstack(R[:3]),np.hstack(R[3:])])); print('wrist',H.w.round(3),'arm',H.arm.round(2))
