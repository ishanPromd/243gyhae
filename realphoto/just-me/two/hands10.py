"""his own hands while he runs: a closed fist lets no light through, the lamp behind him does not burn the skin white, and a fast swinging hand is drawn along its way (own movement of the hand, not of the camera)"""
import numpy as np,cv2,os
G=lambda x,s:cv2.GaussianBlur(x,(0,0),s); LIM=float(os.environ.get('HLIM','.016')); SH=float(os.environ.get('HSH','.42'))
def soft(L,ix):
    """the light of the blinking lamps on skin: a soft upper end"""
    m=G(((ix==11)|(ix==12)).astype('f4'),.6)[...,None]; y=np.maximum(L.max(-1,keepdims=True),1e-6); return L*(1-m+m*.62*LIM*np.log1p(y/LIM)/y)
def edge(ix,k):
    """the free edges of the hand: the side that points into the picture and its upper side"""
    m=ix==k
    if m.sum()<60: return None
    c=np.where(m.sum(0)>2)[0]; r=np.where(m.sum(1)>2)[0]; w=m.shape[1]; left=c[0]<w-1-c[-1]; q=float(c[-1] if left else c[0]); mid=m[:,max(0,int(q)-14):int(q)+1] if left else m[:,int(q):int(q)+15]; return left,q,float(r[0])
def hands(I,ix,ia,ib):
    """I: big picture (light), ix/ia/ib: object numbers of this picture and of the ones before and after"""
    H,W=I.shape[:2]; h,w=ix.shape; s=W/w; own=((ix>=10)&(ix<=12)).astype('u1')
    if not ((ix==11)|(ix==12)).any(): return I
    n,lb,st,_=cv2.connectedComponentsWithStats(own,connectivity=8)
    for c in range(1,n):
        q=lb==c; ks=[k for k in (11,12) if (q&(ix==k)).sum()>60]
        if not ks: continue
        k=ks[0]; m=q.astype('u1'); pad=cv2.copyMakeBorder(m,1,1,1,1,cv2.BORDER_CONSTANT,value=0); ff=pad.copy(); cv2.floodFill(ff,None,(0,0),2); hole=((ff==0)[1:-1,1:-1]).astype('u1')
        if 0<hole.sum()<.06*m.sum():                                                      # inside the fist it is dark
            hb=cv2.resize(G(cv2.dilate(hole,np.ones((3,3),'u1')).astype('f4'),.8),(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1)[...,None]; hw=cv2.resize(G(hole.astype('f4'),2.6),(W,H),interpolation=cv2.INTER_LINEAR).clip(0,1)[...,None]; sk=np.median(I.reshape(H,W,3)[cv2.resize(m,(W,H),interpolation=cv2.INTER_NEAREST)>0],0); I=I*(1-hb)+hb*sk*.10*np.array([1.1,.85,.75],'f4'); I=I*(1-.35*hw)
            m=m|hole
        e0,e1=edge(ia,k),edge(ib,k); e=edge(ix,k); v=np.zeros(2)
        if e0 and e1 and e and e0[0]==e1[0]: v=np.array([e1[1]-e0[1],e1[2]-e0[2]])/2.*s*SH
        L=float(np.hypot(*v)); lim=90.
        if L>lim: v*=lim/L; L=lim
        if L<2.5: continue
        a=cv2.resize(G(m.astype('f4'),.7),(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1); N=int(np.ceil(L))|1; K=np.zeros((N+2,N+2),'f4'); c_=(N+1)/2
        for j in np.linspace(-.5,.5,N*3): x,y=c_+v[0]*j,c_+v[1]*j; xi,yi=int(x),int(y); fx,fy=x-xi,y-yi; K[yi:yi+2,xi:xi+2]+=np.array([[(1-fx)*(1-fy),fx*(1-fy)],[(1-fx)*fy,fx*fy]],'f4')[:K.shape[0]-yi,:K.shape[1]-xi]
        K/=K.sum(); fg=cv2.filter2D((I*a[...,None]).astype('f4'),-1,K,borderType=cv2.BORDER_REPLICATE); ab=cv2.filter2D(a.astype('f4'),-1,K,borderType=cv2.BORDER_REPLICATE)[...,None]
        b=(1-cv2.dilate(a,np.ones((5,5),'f4'))); sm=lambda x:cv2.resize(G(cv2.resize(x.astype('f4'),(W//6,H//6),interpolation=cv2.INTER_AREA),7),(W,H),interpolation=cv2.INTER_LINEAR); bg=sm(I*b[...,None])/(sm(b)+1e-3)[...,None]; bg=I*(b>.98)[...,None]+bg*(b<=.98)[...,None]; I=fg+bg*(1-ab)
    return I.astype('f4')
