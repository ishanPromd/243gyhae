"""what is neither lamp nor thing: the cloud of water behind the truck, and the flying glass"""
import numpy as np,math,cv2,act9 as A; from act9 import ease
W,H=1080,1920; COL=lambda *c:np.array(c,'f4')
# ---- spray: soft clouds torn off the wheels, they hang, spread and sink ----
_r=np.random.default_rng(41); NS=150; _y=np.linspace(-30,170,NS)+_r.uniform(-.6,.6,NS); _sd=_r.choice([-1,1],NS)*_r.uniform(.5,1.35,NS); _h=_r.uniform(.45,1.3,NS); _w=_r.uniform(.75,1.35,NS); _k=_r.uniform(.6,1.4,NS); _dr=_r.normal(0,.35,NS)
def spray(t,E,d,Z):
    F=t+A.X0; h,w=Z.shape
    if not 57.5<F<70: return np.ones((h,w),'f4'),np.zeros((h,w,3),'f4')
    q=4; D=d[q//2::q,q//2::q]; z=cv2.erode(np.minimum(Z,400).astype('f4'),np.ones((3,3),'u1'))[q//2::q,q//2::q]; n=np.linalg.norm(D,axis=-1); u=D/n[...,None]; Lm=z*n; tau=np.zeros(z.shape,'f4'); S=np.zeros(z.shape+(3,),'f4'); hd=A.headl(t); tx,ty,_=A.truck(t)
    for i in range(NS):
        a=F-(A.PASS+_y[i]/17.)                                                            # its age: born when the back wheels are there
        if not 0<a<5.5: continue
        s=(.55+1.55*(1-math.exp(-a/.9)))*_w[i]; am=.46*_k[i]*(1-math.exp(-a/.10))*math.exp(-a/.85)*(1.1/s)**1.6
        if am<.004: continue
        x=-2.45+1.75*float(A.ss((_y[i]-20)/60.))+_sd[i]*(1+.35*a)+_dr[i]*a; c=np.array([x,_y[i]+6.5*(1-math.exp(-a/.55)),max(.25,_h[i]+.9*(1-math.exp(-a/.35))-.55*a)],'f4')-E.astype('f4')
        if c[1]<1.2: continue
        b=u@c; h2=np.maximum((c@c)-b*b,0); g=am*s*1.77*np.exp(-h2/(s*s))*np.clip((Lm-b)/s*.5+.5,0,1)*(b>0)
        dist=max(2.,float(np.linalg.norm(c))); back=max(.4,ty-_y[i]); lt=COL(1.,.05,.02)*(1.35/(1+(back/5.)**2)+.10*math.exp(-back/40.))+COL(1.,.96,.9)*hd*.17*math.exp(-dist/26.)+COL(.0165,.0195,.0300)*.9
        tr=np.exp(-tau); tau+=g; S+=(tr*(1-np.exp(-g)))[...,None]*lt*math.exp(-.0135*dist)
    T=cv2.resize(np.exp(-tau),(w,h),interpolation=cv2.INTER_CUBIC); return np.clip(T,0,1),np.maximum(cv2.resize(S,(w,h),interpolation=cv2.INTER_CUBIC),0)
# ---- the pane bursts: plates, splinters and crumbs of glass with their own flight; they bounce on the dashboard and stay in his lap ----
def _born():
    r=np.random.default_rng(9); P=[];V=[];S=[];K=[]; g=lambda y:1.010+(1.165-y)*.4458
    for kind,n,T0,sg in ((0,90,A.HIT1,.012),(0,420,A.HIT2,.05),(1,14,A.HIT2,.05),(0,2300,A.HIT3,.17),(1,420,A.HIT3,.16),(2,24,A.HIT3,.13)):
        for _ in range(n):
            c={A.HIT1:(-.27,.80),A.HIT2:(-.23,.765),A.HIT3:(-.25,.66)}[T0]; x=c[0]+r.normal(0,sg*1.25); y=float(np.clip(c[1]+r.normal(0,sg),.36,1.10)); f={A.HIT1:.35,A.HIT2:.55,A.HIT3:1.}[T0]; rr=math.hypot(x-c[0],y-c[1]); sp=f*r.gamma(3.,1.25)*math.exp(-rr/.22); v=np.array([(x-c[0])*7*f+r.normal(0,.7*f),-sp-.3+r.normal(0,.4*f),-.35*sp+r.normal(.35,.75*f)]); P.append((x,y,g(y)-.004)); V.append(v); s={0:r.uniform(.0012,.0034),1:r.uniform(.004,.010),2:r.uniform(.012,.030)}[kind]; S.append((T0,s,kind)); K.append(r.integers(1<<30))
    return np.array(P),np.array(V),np.array([q[0] for q in S]),np.array([q[1] for q in S]),np.array([q[2] for q in S]),np.array(K)
_B=None
def _sim():
    """all pieces over time (120 steps a second): place and how far they have tumbled"""
    P,V,T0,s,k,sd=_born(); r=np.random.default_rng(3); n=len(P); dt=1/120; T=np.arange(A.HIT1,A.CUT+.3,dt); O=np.zeros((len(T),n,3),'f4'); sp=np.zeros((len(T),n),'f4'); p=P.copy(); v=V.copy(); a=np.zeros(n); w=r.uniform(6,34,n)*r.choice([-1,1],n); rest=np.zeros(n,bool)
    for i,q in enumerate(T):
        on=(q>=T0)&~rest; v[on,2]-=9.81*dt; v[on]*=(1-dt*(.35+.0016/s[on])[:,None]); p[on]+=v[on]*dt; a[on]+=w[on]*dt
        fl=np.where(p[:,1]>.60,.985+.0*p[:,1],np.where((p[:,1]>.02)&(np.abs(p[:,0]+.38)<.24),.735+.05*np.exp(-((np.abs(p[:,0]+.38)-.11)/.07)**2),np.where(p[:,1]<=.02,.80,.62))); hit=on&(p[:,2]<fl)&(v[:,2]<0); hard=hit&(p[:,1]>.60); p[hit,2]=fl[hit]; v[hit]*=np.where(hard[hit],1,.35)[:,None]*np.array([.55,.55,-.32]); w[hit]*=.5; rest|=hit&(np.abs(v[:,2])<.28)
        O[i]=p; sp[i]=a
    ax=r.normal(size=(n,3)); ax/=np.linalg.norm(ax,axis=1,keepdims=True); b=np.cross(ax,r.normal(size=(n,3))); b/=np.linalg.norm(b,axis=1,keepdims=True); m=[]
    for j in range(n): q=np.random.default_rng(int(sd[j])); c=int(q.choice([3,3,4,5])); an=(np.arange(c)+q.uniform(-.38,.38,c))*2*np.pi/c; rr_=q.uniform(.45,1.2,c); rr_[int(q.integers(c))]*=q.uniform(1.1,2.1); m.append((an,rr_))
    return T,O,sp,T0,s,k,ax,b,np.cross(ax,b),m
def shards(I,t,Z):
    global _B
    F=t+A.X0
    if F<A.HIT1 or F>A.CUT+.2: return I
    import comp9 as C9
    if _B is None: _B=_sim()
    T,O,sp,T0,s,k,ax,b1,b2,m=_B; sd_=np.arange(len(s))*7.31; E,B,f=C9.cam(t); hz=A.hazard(t); h,w=Z.shape; sh=C9.SHUT*.95; L=I.astype('f4').copy(); no=5; Q=[]
    for j_ in range(2): q=F+(j_-.5)*sh; i=min(len(T)-1,max(0,(q-T[0])*120)); a=int(i); u=i-a; a2=min(a+1,len(T)-1); Q.append((O[a]*(1-u)+O[a2]*u,sp[a]*(1-u)+sp[a2]*u))
    al=F>=T0; c=(Q[0][0]+Q[1][0])/2; x,y,z=C9.proj(c.astype('f4'),E,B,f); ok=al&(z>.045)&(x>-60)&(x<W+60)&(y>-60)&(y<H+60); X=np.clip((x*w/W).astype(int),0,w-1); Y=np.clip((y*h/H).astype(int),0,h-1); ok&=Z[Y,X]>z-.03; J=np.nonzero(ok)[0]; J=J[np.argsort(-z[J])]
    lamps=[(np.array(p,'f4'),col*g) for p,col,g in (((.9,2.6,.8),COL(1.,.46,.16),.42*hz),((-.9,2.6,.8),COL(1.,.46,.16),.42*hz),((-.3,3.5,3.),COL(.62,.76,1.),.20),((.03,.75,.88),COL(.75,.95,1.),.050),((-.38,.78,.98),COL(.95,.85,.7),.035))]; sky=COL(.0165,.0195,.0300)
    for j in J:
        r=s[j]*f/z[j]; n=ax[j]*0; an=Q[1][1][j]; ca,sa=math.cos(an),math.sin(an); e1=b1[j]*ca+ax[j]*sa; nn=-b1[j]*sa+ax[j]*ca; e2=b2[j]; vv=E-c[j]; vv=vv/np.linalg.norm(vv); gl_=.35+.65*((sd_[j]*.61803)%1.)**2; ag=F-T0[j]; col=sky*.75
        for p,cl in lamps:
            l=p-c[j]; l/=np.linalg.norm(l); hh=l+vv; hh/=np.linalg.norm(hh); col=col+cl*gl_*(1.9*max(0,abs(hh@nn))**60+.20*max(0,abs(hh@e1))**20+.030)
        xa,ya,_=C9.proj(Q[0][0][j:j+1].astype('f4'),E,B,f); xb,yb,_=C9.proj(Q[1][0][j:j+1].astype('f4'),E,B,f); dx,dy=float(xb[0]-xa[0]),float(yb[0]-ya[0]); ln=math.hypot(dx,dy)
        if r<1.3 or k[j]==0:                                                              # a crumb: one bright grain or a short streak
            g=min(1.,(r/1.1)**2)*min(1.,2.2*max(r,1.)/max(ln,2.2*max(r,1.)))*1.25; th=max(1,int(round(min(r*(.7+.7*((sd_[j]*.377)%1.)),6)))); tl=np.array([x[j],y[j]]); y0,y1,x0,x1=int(max(0,min(ya[0],yb[0])-th-3)),int(min(H,max(ya[0],yb[0])+th+4)),int(max(0,min(xa[0],xb[0])-th-3)),int(min(W,max(xa[0],xb[0])+th+4))
            if y1<=y0 or x1<=x0: continue
            M=np.zeros((y1-y0,x1-x0),'f4'); cv2.line(M,(int((xa[0]-x0)*8),int((ya[0]-y0)*8)),(int((xb[0]-x0)*8),int((yb[0]-y0)*8)),1.,th,cv2.LINE_AA,3); L[y0:y1,x0:x1]+=M[...,None]*(col*g*(1.7 if ag<.5 else .75)); continue
        an_,ra=m[j]; pts=c[j]+(np.cos(an_)*ra)[:,None]*e1*s[j]+(np.sin(an_)*ra)[:,None]*e2*s[j]; px,py,pz=C9.proj(pts.astype('f4'),E,B,f)
        nf=float(np.clip(1-(r-22)/45,0,1)); mv=1/(1+ln/14.)
        if pz.min()<.04 or nf<.02: continue
        steps=max(1,min(26,int(ln/2.6))); x0,x1=int(max(0,min(px.min(),px.min()+dx,px.min()-dx)-4)),int(min(W,max(px.max(),px.max()+dx,px.max()-dx)+5)); y0,y1=int(max(0,min(py.min(),py.min()+dy,py.min()-dy)-4)),int(min(H,max(py.max(),py.max()+dy,py.max()-dy)+5))
        if y1<=y0 or x1<=x0 or (y1-y0)*(x1-x0)>1.2e6: continue
        M=np.zeros((y1-y0,x1-x0),'f4'); R_=np.zeros_like(M)
        for q in range(steps):
            o=((q+.5)/steps-.5); P_=np.rint(np.stack([px+dx*o-x0,py+dy*o-y0],1)*8).astype('i4'); a=np.zeros_like(M); cv2.fillPoly(a,[P_],1.,cv2.LINE_AA,3); M+=a/steps; a=np.zeros_like(M); [cv2.line(a,tuple(P_[e_].tolist()),tuple(P_[(e_+1)%len(P_)].tolist()),.12+.88*((sd_[j]*.733+e_*.391)%1.)**2,max(1,int(min(3,r*.09))),cv2.LINE_AA,3) for e_ in range(len(P_))]; R_+=a/steps
        if z[j]<.30: sg=min(9.,(.30/z[j]-1)*5.); M=cv2.GaussianBlur(M,(0,0),sg+.01); R_=cv2.GaussianBlur(R_,(0,0),sg+.01)*1.6                                             # too near for his eyes: out of focus
        L[y0:y1,x0:x1]=L[y0:y1,x0:x1]*(1-.24*nf*M[...,None])+nf*(M[...,None]*(np.minimum(col,.08)*(.10+.30*mv)+sky*.25)+R_[...,None]*(np.minimum(col,.5)*1.35+sky*.5))
    return L
