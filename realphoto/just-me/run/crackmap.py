"""the broken windscreen as pictures lying on the glass (width -.75..+.75 m, from the lower edge to the roof), 3 pictures per millimetre: python crackmap.py -> crackmap.npz"""
import numpy as np,cv2,math
WS0,WS1=np.array([1.165,1.010]),np.array([.335,1.380]); LN=float(np.hypot(*(WS1-WS0))); S=2000/1.5; W,H=2000,int(LN*S); r=np.random.default_rng(21); q=np.load('crack.npz')
px=lambda X,v:np.stack([(np.asarray(X)+.75)*S,(1-np.asarray(v))*H],-1); s=(WS1-WS0)/LN; vv=((q['v'][:,1]-WS0[0])*s[0]+(q['v'][:,2]-WS0[1])*s[1])/LN; P=px(q['v'][:,0],vv); C=px(-.02,((.78-WS0[0])*s[0]+((np.interp(.78,[WS1[0],WS0[0]],[WS1[1],WS0[1]])+.0)-WS0[1])*s[1])/LN)
A=np.zeros((H,W),'f4')
c=np.zeros((H,W),'u1'); cv2.fillPoly(c,[np.rint(P[f]*8).astype('i4') for f in q['f']],255,cv2.LINE_AA,3); A=np.maximum(A,c/255.)          # the star of the scene itself
n=34; an=np.sort(np.linspace(0,2*np.pi,n,endpoint=False)+r.normal(0,.055,n)); R=[]
for k,a in enumerate(an):
    L=r.uniform(.13,.34)*(1.9 if k%5==0 else 1.); p=np.array(C,float); b=a; T=[p.copy()]
    for i in range(int(L*S/9)): b+=r.normal(0,.055); b+=(a-b)*.12; p=p+9*np.array([math.cos(b),math.sin(b)]); T.append(p.copy())
    R.append(np.array(T)); m=len(T)
    for i in range(m-1): w=1.0*(1-i/m)**.6; cv2.line(A,tuple(np.rint(T[i]*8).astype(int).tolist()),tuple(np.rint(T[i+1]*8).astype(int).tolist()),float(.35+.65*w),2 if i<m*.35 else 1,cv2.LINE_AA,3)
for rr in (.012,.021,.032,.045,.062,.083,.108,.14,.18,.23):
    for i in range(n):
        a_,b_=R[i],R[(i+1)%n]; k=int(rr*r.uniform(.93,1.07)*S/9)
        if len(a_)>k+1 and len(b_)>k+1 and r.random()<(.97 if rr<.1 else .62): m_=(a_[k]+b_[k])/2; m_=m_+(C-m_)*r.uniform(.03,.10); T=np.array([a_[k],m_,b_[k]]); cv2.polylines(A,[np.rint(T*8).astype('i4')],False,float(r.uniform(.45,1.)),1,cv2.LINE_AA,3)
yy,xx=np.mgrid[0:H,0:W].astype('f4'); dx,dy=xx-C[0],yy-C[1]; d=np.hypot(dx,dy)/S; th=np.mod(np.arctan2(dy,dx),2*np.pi)
sec=np.searchsorted(an,th)%n; ring=np.searchsorted([.012,.021,.032,.045,.062,.083,.108,.14,.18,.23,.32],d); cell=sec*12+ring; T=r.normal(0,1,(n*12,2)); f=np.exp(-d/.16)*(d<.42); DX=(T[cell,0]*f).astype('f4'); DY=(T[cell,1]*f).astype('f4')          # every piece of glass sits a little crooked
no=cv2.GaussianBlur(r.normal(size=(H,W)).astype('f4'),(0,0),1.3); no/=no.std(); big=cv2.GaussianBlur(r.normal(size=(H,W)).astype('f4'),(0,0),9); big/=big.std(); F=np.clip(1.25-d/.030+.35*big,0,1)*np.clip(.60+.34*no,0,1)+.35*np.clip(1-d/.09,0,1)*np.clip(no-1.35,0,1)          # crushed to white powder where the post has hit
np.savez_compressed('crackmap.npz',a=np.clip(cv2.GaussianBlur(A,(0,0),.55)*1.25,0,1).astype('f2'),dx=DX.astype('f2'),dy=DY.astype('f2'),f=F.astype('f2'),d=d.astype('f2'),c=C); print(W,H,C)
cv2.imwrite('p9.jpg',(np.clip(.15+A*.7+F,0,1)*255).astype('u1'))
