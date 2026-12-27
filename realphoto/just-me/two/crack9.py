"""the breaking windscreen as three pictures lying on the glass (width -.75..+.75 m, lower edge to roof): 0 a small star, 1 a web over the whole pane that bends inwards, 2 the hole. -> crack9.npz"""
import numpy as np,cv2,math
WS0,WS1=np.array([1.165,1.010]),np.array([.335,1.380]); LN=float(np.hypot(*(WS1-WS0))); S=2000/1.5; W,H=2000,int(LN*S); r=np.random.default_rng(5); px=lambda x,y:np.array([(x+.75)*S,(1-(WS0[0]-y)/(WS0[0]-WS1[0]))*H])
yy,xx=np.mgrid[0:H,0:W].astype('f4'); no=lambda s:(lambda q:q/q.std())(cv2.GaussianBlur(r.normal(size=(H,W)).astype('f4'),(0,0),s))
def star(A,C,n,L,rings,wild=.055,th=2,p=.97):
    """radial cracks that wander, and rings between them"""
    an=np.sort(np.linspace(0,2*np.pi,n,endpoint=False)+r.normal(0,.055,n)); R=[]
    for k,a in enumerate(an):
        l=r.uniform(*L)*(1.7 if k%5==0 else 1.); q=np.array(C,float); b=a; T=[q.copy()]
        for i in range(int(l*S/9)): b+=r.normal(0,wild); b+=(a-b)*.12; q=q+9*np.array([math.cos(b),math.sin(b)]); T.append(q.copy())
        R.append(np.array(T)); m=len(T)
        for i in range(m-1): w=(1-i/m)**.6*min(1.,.45+i*9/S/.05); cv2.line(A,tuple(np.rint(T[i]*8).astype(int).tolist()),tuple(np.rint(T[i+1]*8).astype(int).tolist()),float((.35+.65*w)*(r.uniform(.25,1.) if n>30 else 1.)),th if i<m*.3 and (n<30 or r.random()<.16) else 1,cv2.LINE_AA,3)
    for rr in rings:
        for i in range(n):
            a_,b_=R[i],R[(i+1)%n]; k=int(rr*r.uniform(.92,1.08)*S/9)
            if len(a_)>k+1 and len(b_)>k+1 and r.random()<(p if rr<.12 else p*.72): m_=(a_[k]+b_[k])/2; m_=m_+(C-m_)*r.uniform(.02,.10); cv2.polylines(A,[np.rint(np.array([a_[k],m_,b_[k]])*8).astype('i4')],False,float(r.uniform(.55,1.)),2 if rr<.2 and n>30 and r.random()<.45 else 1,cv2.LINE_AA,3)
    return an
def crooked(C,an,rings,reach):
    dx,dy=xx-C[0],yy-C[1]; d=np.hypot(dx,dy)/S; th=np.mod(np.arctan2(dy,dx),2*np.pi); c=(np.searchsorted(an,th)%len(an))*20+np.searchsorted(rings,d); T=r.normal(0,1,(len(an)*20,2)).astype('f4'); f=np.exp(-d/reach); return T[c,0]*f,T[c,1]*f,d.astype('f4')
C=[px(-.27,.80),px(-.23,.765),px(-.27,.735)]; O={}
A0=np.zeros((H,W),'f4'); R0=(.008,.015,.025,.038,.055); a0=star(A0,C[0],19,(.030,.085),R0); dx,dy,d=crooked(C[0],a0,R0,.05); F0=np.clip(1.2-d/.011+.3*no(7),0,1)*np.clip(.65+.3*no(1.2),0,1); O.update(a0=A0,dx0=dx*(d<.09),dy0=dy*(d<.09),f0=F0,d0=d)
A1=np.zeros((H,W),'f4'); R1=(.012,.021,.028,.040,.054,.070,.088,.108,.130,.155,.185,.220,.260,.305,.355,.41); a1=star(A1,C[1],62,(.24,.66),R1,.075,2,1.3); star(np.zeros_like(A1),C[0],19,(.03,.09),R0); dx,dy,d=crooked(C[1],a1,R1,.30)
fine=np.zeros((H,W),'f4')                                                                # the crushed zone: thousands of small pieces
P=np.stack([r.normal(C[1][0],.13*S,5200),r.normal(C[1][1],.105*S,5200)],1); sd=cv2.Subdiv2D((-9000,-9000,20000,20000)); [sd.insert((float(a),float(b))) for a,b in P if 0<a<W and 0<b<H]; fl,_=sd.getVoronoiFacetList([]); [cv2.polylines(fine,[np.rint(np.clip(f,-3000,5000)*8).astype('i4')],True,1.,1,cv2.LINE_AA,3) for f in fl]
zone=np.clip(1.15-d/.17+.22*no(20),0,1); A1=np.maximum(A1,fine*zone*np.clip(.62+.30*no(5),.1,1)); milk=.52*np.exp(-(d/.115)**2)*np.clip(.75+.25*no(2.),0,1)+np.clip(1.25-d/.026+.35*no(8),0,1)*np.clip(.62+.33*no(1.3),0,1)*.9; O.update(a1=A1,dx1=dx,dy1=dy,f1=np.clip(milk,0,1),d1=d)
# the hole: a torn edge that follows the cracks
C2=px(-.24,.70); e=(xx-C2[0])/S,(yy-C2[1])/S; th=np.arctan2(e[1],e[0]); k=np.linspace(-np.pi,np.pi,181); rad_=.285+.030*np.sin(3*k+1.)+.022*np.sin(5*k+.4)+.016*np.sin(8*k+2); j=r.normal(0,.013,181); j=np.repeat(j[::2],2)[:181]*1.1; rad_=rad_+j; rad_[-1]=rad_[0]; ed=np.interp(th,k,rad_); q=np.hypot(e[0]*.82,e[1]*1.02); hole=(ed-q).astype('f4'); O.update(hole=hole)        # > 0: nothing left there [m from the edge]
np.savez_compressed('crack9.npz',**{n:v.astype('f2') for n,v in O.items()}); im=np.vstack([np.clip(.15+O['a%d'%i]*.7+O['f%d'%i],0,1) for i in (0,1)]+[np.clip(.15+A1*.7+milk,0,1)*(hole<0)]); cv2.imwrite('crack9.jpg',cv2.resize((im*255).astype('u1'),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA)); print(W,H,[c.round().tolist() for c in C])
