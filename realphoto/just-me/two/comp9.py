"""from light to picture: fog lit by the lamps, rain, drops on the windscreen, the blur of his movements, colours, subtitles.
python comp7.py still OUT FRAMES.. | part FIRST LAST OUT.mp4 ; FR=folder with the rendered light"""
import sys,os,math,time,subprocess,numpy as np,cv2,json; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE]; import act9 as A; sys.modules['act8']=A; from act9 import ease,ss,FPS
from PIL import Image,ImageDraw,ImageFont
cv2.setNumThreads(int(os.environ.get('CT','2'))); W,H=1080,1920; rad=math.radians; FR=os.path.join(HERE,os.environ.get('FR','fr9')); COL=lambda *c:np.array(c,'f4'); SHUT=.27/FPS
AMB=COL(1.,.36,.085); LED=COL(1.,.96,.90); RED=COL(1.,.035,.015); NIGHT=COL(.0165,.0195,.0300)
def cam(t): g=A.gaze(t); return A.eye(t),rotm(*g[:3]),g[3]
def rotm(ya,pi_,ro):
    """columns: right, up, ahead of the picture, in the world"""
    y,p,r=rad(ya),rad(pi_),rad(ro); f=np.array([math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p)]); a=np.array([math.cos(y),-math.sin(y),0.]); u=np.cross(a,f); c,s=math.cos(r),math.sin(r); return np.stack([a*c-u*s,a*s+u*c,f],1)
def grid(w,h,k): x=(np.arange(w,dtype='f4')+.5)/k-W/2; y=(np.arange(h,dtype='f4')+.5)/k-H/2; return np.meshgrid(x,y)
def rays(w,h,k,B,f): X,Y=grid(w,h,k); d=np.stack([X/f,-Y/f,np.ones_like(X)],-1); return d@B.T.astype('f4')                       # length along the view axis is 1
def proj(P,E,B,f): q=(P-E)@B; z=q[...,2]; zz=np.where(z>.02,z,.02); return f*q[...,0]/zz+W/2,H/2-f*q[...,1]/zz,z
# ---- the lamps as points in the fog ----
TNOW=[0.]; TF=lambda:float(np.interp(TNOW[0],[-.50,-.04],[1.,0.])) if TNOW[0]<0 else 1.          # just before he shouts he turns the light past Daniel
TOR=np.zeros(6,'f4')                                                                    # where the flashlight is and where it points (from the rendered frame)
def incar(t):
    """a point of his car -> the road"""
    x,y,w=A.carpos(t); w=rad(w); c,s_=math.cos(w),math.sin(w); return (lambda p:(x+c*p[0]+s_*p[1],y-s_*p[0]+c*p[1],p[2])),(lambda d:(c*d[0]+s_*d[1],-s_*d[0]+c*d[1],d[2]))
def wp(p,t,v=0.):
    q=A.world(t)@np.array([*p,1.-v]); return tuple(q[:3])
def lampset(t):
    hz=A.hazard(t); hd=A.headl(t); L=[]
    if hz>.002:
        for q in (-1,1): L+=[((q*.86,2.12,.76),AMB*.24*hz,None),((q*.80,-2.34,.78),AMB*.24*hz,None),((q*1.03,.60,1.045),AMB*.12*hz,None)]
    for q in (-1,1): L.append(((q*.76,-2.36,.84),RED*.10,None))
    if hd>.002:
        for q in (-1,1): L.append(((q*.68,2.48,.72),LED*2.6*hd,((q*.55-.12-q*.68)/19.5,1.,-.034)))
    tx,ty,_=A.truck(t)
    if ty<230:
        for q in (-1,1): L.append((wp((tx+q*.95,ty-.1,1.02),t),RED*(1.5+2.2*ease(ty,14.,30.)),None))
        if ty+19>-60: [L.append((wp((tx+q*.92,ty+19.3,1.02),t),LED*8.*(1.+1.2*(1-ease(ty+19.,-6.,12.))),wp((.02,1.,-.02),t,1.))) for q in (-1,1)]                       # the beams of the truck in front of it
    return L
def glow(t,E,d,zmax):
    """light scattered by the wet air between the eye and what it sees; the closed formula for a point lamp, steps for a beam"""
    n=np.linalg.norm(d,axis=-1); u=d/n[...,None]; Lm=np.minimum(zmax*n,140.); S=np.zeros(d.shape,'f4'); s0=np.minimum(Lm,1.0)*(1-float(ease(t,A.OUT,.5)))                        # inside the car there is no mist
    for p,c,ax in lampset(t):
        q=np.array(p,'f4')-E.astype('f4'); b=u@q; h2=np.maximum((q@q)-b*b,1e-4)+(.16 if c[0]>7. else 0.); h=np.sqrt(h2+.0009); th0=np.arctan2(s0-b,h); th1=np.arctan2(Lm-b,h); ph=1.
        if ax is None: S+=((th1-th0)/h)[...,None]*c*.0105
        else:
            ax=np.array(ax,'f4'); ax/=np.linalg.norm(ax); I=np.zeros(h.shape,'f4'); m=18
            for k in range(m): th=th0+(th1-th0)*((k+.5)/m); s=b+h*np.tan(th); P=u*s[...,None]-q; r=np.linalg.norm(P,axis=-1)+1e-4; cs=(P@ax)/r; I+=np.exp(-((1-np.clip(cs,-1,1))/.055))+.10*np.exp(-((1-np.clip(cs,-1,1))/.28))
            S+=(I/m*(th1-th0)/h)[...,None]*c*.0105
    return S
SG=.0135                                                                                # how thick the wet air is (per metre)
def lit(P,t,E):
    """how much light a drop of rain at P gets"""
    g=np.full(P.shape,.0010,'f4')*COL(.7,.85,1.15)
    for p,c,ax in lampset(t):
        v=P-np.array(p,'f4'); r2=(v*v).sum(-1); f=1.
        if ax is not None: a=np.array(ax,'f4'); a/=np.linalg.norm(a); cs=(v@a)/np.sqrt(r2); f=np.exp(-((1-np.clip(cs,-1,1))/.055))+.08*np.exp(-((1-np.clip(cs,-1,1))/.28))
        g+=(.11*f/np.maximum(r2,(.35 if t>A.OUT else 1.5)))[...,None]*c*(1. if t>A.OUT or ax is not None else .6)
    return g
BX=COL(17.,17.,7.); _r=np.random.default_rng(77); ND=15000; D0=_r.random((ND,3)).astype('f4')*BX; DV=np.stack([_r.normal(.9,.25,ND),_r.normal(-.6,.25,ND),-_r.normal(8.2,.7,ND)],1).astype('f4'); DS=_r.uniform(.5,1.4,ND).astype('f4')
def rain(t,cm,Z):
    """thousands of falling drops, each a short streak in the light of the lamps; hidden behind whatever stands in front of it"""
    E,B,f=cm; ctr=E.astype('f4')+B[:,2].astype('f4')*6.; P=(D0+DV*t-ctr+BX/2)%BX+ctr-BX/2; P[:,2]=(D0[:,2]+DV[:,2]*t)%BX[2]; cx,y,_=A.carpos(t); blow=(t+A.X0>A.HIT3+.05)&(np.abs(P[:,0]+.25)<.34)&(P[:,1]>-.25)&(P[:,2]>.95)&(np.arange(ND)%2==0); ins=~blow&(np.abs(P[:,0]-cx)<.93)&(P[:,1]-y<2.4)&(P[:,1]-y>-2.4)&(P[:,2]<np.where((P[:,1]-y<1.0)&(P[:,1]-y>-1.9),1.45,1.02)); P=P[~ins]; v=DV[~ins]; ds=DS[~ins]
    a,b=cam(t-SHUT/2),cam(t+SHUT/2); xa,ya,za=proj(P-v*SHUT/2,*a); xb,yb,zb=proj(P+v*SHUT/2,*b); ok=(za>.35)&(zb>.35)&(np.maximum(xa,xb)>-40)&(np.minimum(xa,xb)<W+40)&(np.maximum(ya,yb)>-40)&(np.minimum(ya,yb)<H+40); P,ds,xa,ya,za,xb,yb=[q[ok] for q in (P,ds,xa,ya,za,xb,yb)]
    h,w=Z.shape; xm=np.clip(((xa+xb)/2*w/W).astype(int),0,w-1); ym=np.clip(((ya+yb)/2*h/H).astype(int),0,h-1); vis=Z[ym,xm]>za*.98; P,ds,xa,ya,za,xb,yb=[q[vis] for q in (P,ds,xa,ya,za,xb,yb)]
    g=lit(P,t,E); L=np.hypot(xb-xa,yb-ya); wd=np.clip(.0022*f*ds/za,.0,3.2); br=g*(ds*wd/np.maximum(1.,wd)*np.minimum(1.,60/np.maximum(L,12.))*np.exp(-SG*za))[:,None]*5.2; k=np.argsort(-br.sum(1))[:2600]; S=np.zeros((H,W,3),'f4'); S4=np.zeros((H,W,3),'f4')
    for j in k: cv2.line(S,(int(xa[j]*8),int(ya[j]*8)),(int(xb[j]*8),int(yb[j]*8)),tuple(float(x) for x in br[j]),1 if wd[j]<1.9 else 2,cv2.LINE_AA,3)
    # drops that burst on the road
    r=np.random.default_rng(int((t+200)*FPS)*7+5); m=900; q=np.stack([E[0]+r.uniform(-9,9,m),E[1]+r.uniform(-9,9,m)*1.3+B[1,2]*6,np.full(m,.03)],1).astype('f4'); q=q[(np.abs(q[:,0]-cx)>1.0)|(np.abs(q[:,1]-y)>2.5)]; x,yy,z=proj(q,*cm); ok=(z>.8)&(x>0)&(x<W-1)&(yy>0)&(yy<H-1); q,x,yy,z=q[ok],x[ok],yy[ok],z[ok]; vis=Z[(yy*h/H).astype(int),(x*w/W).astype(int)]>z*.93; q,x,yy,z=q[vis],x[vis],yy[vis],z[vis]; g=lit(q,t,E)
    for j in range(len(q)): s=.022*f/z[j]*r.uniform(.5,1.2); c=tuple(float(v) for v in g[j]*min(1.,s/2.5)*1.1); cv2.ellipse(S,(int(x[j]*8),int(yy[j]*8)),(int(8*(s+.6)),int(8*(s*.38+.4))),0,0,360,c,1,cv2.LINE_AA,3); cv2.line(S,(int(x[j]*8),int(yy[j]*8)),(int(x[j]*8),int((yy[j]-s*1.1)*8)),c,1,cv2.LINE_AA,3)
    return cv2.GaussianBlur(S,(0,0),.75)
# ---- wet windscreen: drops land, grow, run; the blades take them away. One pixel is a millimetre of the glass ----
WS0,WS1=np.array([1.165,1.010]),np.array([.335,1.380]); GW,GH=1500,980; GL_=float(np.hypot(*(WS1-WS0))); PV={-1:((-.62,.040),.665,(2.,97.)),1:((-.07,-.035),.600,(-10.,88.))}
class Wet:
    wa=0.
    def __init__(s):
        s.r=np.random.default_rng(12); s.h=np.zeros((GH,GW),'f4'); s.f=np.full((GH//4,GW//4),.10,'f4'); s.run=[]; s.i=A.F0; s.yy,s.xx=np.mgrid[0:GH,0:GW].astype('f4'); X=(s.xx+.5)/GW*1.5-.75; V_=(1-(s.yy+.5)/GH)*GL_; s.R={g:np.hypot(X-p[0],V_-p[1]) for g,(p,_,_) in PV.items()}; s.An={g:np.degrees(np.arctan2(V_-p[1],X-p[0])) for g,(p,_,_) in PV.items()}
        s.w=np.zeros((GH,GW),'f4'); s.wa=0.
        for _ in range(300): s.rain(1.)
        for k in range(14): s.splash(.9)
        for _ in range(60): s.stamp(GW*s.r.beta(1.,1.2),s.r.uniform(0,GH),s.r.uniform(6,12),s.r.uniform(1.,1.6),s.r.uniform(0,6))          # what the truck threw at the glass
    def stamp(s,x,y,r,el,ph=0.):
        a,b=int(r*1.35)+2,int(r*el*1.3)+2; x0,x1,y0,y1=max(0,int(x)-a),min(GW,int(x)+a+1),max(0,int(y)-b),min(GH,int(y)+b+1)
        if x1<=x0 or y1<=y0: return
        u=(s.xx[y0:y1,x0:x1]-x)/r; v=(s.yy[y0:y1,x0:x1]-y)/(r*el); q=u*u+v*v; w=np.arctan2(v,u); q=q*(1+.17*np.sin(3*w+ph)+.08*np.sin(5*w+2*ph)); s.h[y0:y1,x0:x1]=np.maximum(s.h[y0:y1,x0:x1],r*np.sqrt(np.clip(1-q,0,1)))
    def some(s,n,a,b):
        r=s.r
        for _ in range(n): s.stamp(r.uniform(0,GW),r.uniform(0,GH),r.uniform(a,b),r.uniform(1.,1.3),r.uniform(0,6))
    def rain(s,k):
        r=s.r; s.some(r.poisson(4.4*k),1.4,3.2); s.some(r.poisson(1.25*k),3.2,6.4); s.some(r.poisson(.20*k),6.4,10.5)
        if r.random()<.055 and len(s.run)<11: s.run.append([r.uniform(10,GW-10),r.uniform(0,GH*.5),r.uniform(3.5,6.5),40.,r.uniform(0,6),0.])
    def splash(s,k):
        r=s.r
        for _ in range(int(170*k)): s.stamp(GW*r.beta(1.,1.4),r.uniform(0,GH),r.choice([r.uniform(2,5),r.uniform(5,10),r.uniform(10,16)],p=[.70,.24,.06]),r.uniform(1.,1.9),r.uniform(0,6))
        if len(s.run)<18: s.run.append([GW*r.beta(1.,1.3),r.uniform(0,GH*.5),r.uniform(5.,8.),160.,r.uniform(0,6),.3])
    def burst(s,k):
        """the hail of drops behind a truck: most of them run off again"""
        h0,s.h=s.h,s.w; s.splash(.82*k); s.w,s.h=s.h,h0; s.wa=max(s.wa,.8); s.splash(.18*k)
    def sheet(s,k):
        """a bucket of water thrown at the glass from the left by the wheels: broad tongues that the wind drives over the pane"""
        r=s.r; h0,s.h=s.h,s.w
        for _ in range(int(26*k)):
            x,y=GW*r.beta(.9,1.5),GH*r.uniform(-.02,1.); R=r.uniform(14,34); n=int(r.integers(5,14)); an=r.uniform(-.55,.12)
            for j in range(n): q=1-.72*j/n; s.stamp(x+j*R*.95*math.cos(an)+r.normal()*3,y+j*R*.95*math.sin(an)+r.normal()*3,R*q*r.uniform(.75,1.1),r.uniform(.7,1.15),r.uniform(0,6))
        s.w,s.h=s.h,h0; s.wa=1.
        for _ in range(int(7*k)):
            if len(s.run)<30: s.run.append([GW*r.beta(1.,1.3),r.uniform(0,GH*.6),r.uniform(7.,12.),r.uniform(220,420),r.uniform(0,6),.35])
    def knock(s,x,y,R,k):
        """a blow on the wet glass: near it the drops jump off, further away they let go and run down"""
        r=s.r; u=(x+.75)/1.5*GW; v=(y-WS1[0])/(WS0[0]-WS1[0])*GH; d=np.hypot(s.xx-u,s.yy-v)/GW*1.5; n=cv2.resize(r.random((GH//22+1,GW//22+1)).astype('f4'),(GW,GH),interpolation=cv2.INTER_CUBIC); g=k*1.25*np.exp(-(d/R)**2.4); s.h=(s.h*np.clip((n-g)/.16+.5,0,1)).astype('f4'); s.h[s.h<1.1]=0
        for _ in range(int(260*k*min(1,R/.3)) if R<.6 else 0): a=r.uniform(0,2*np.pi); q=R*(.35+r.gamma(2.,.42)); s.stamp(u+q*math.cos(a)*GW/1.5,v+q*math.sin(a)*GW/1.5,r.uniform(1.2,3.6),r.uniform(1.,1.8),r.uniform(0,6))
        s.some(int(620*k*min(1,R/.5)),1.2,2.6); s.some(int(60*k*min(1,R/.5)),2.8,4.6)
        for _ in range(int(9*k)): s.run.append([float(np.clip(u+r.normal(0,R*GW/1.5),5,GW-5)),float(np.clip(v+r.normal(0,R*.6*GW/1.5),0,GH*.8)),r.uniform(4.,7.5),230.,r.uniform(0,6),.35])
    def step(s):
        t=(s.i-A.X0F)/FPS; s.i+=1; r=s.r; s.rain(1.); F_=t+A.X0; [s.knock(*q_[1:]) for q_ in KNOCK if q_[0]<=F_<q_[0]+1/FPS-1e-6]; [s.sheet(q_) for a_,b_,q_ in ((58.86,58.99,1.),(59.90,60.02,.8)) if a_<=F_+A.SH<b_]; [(s.burst if q_>.3 else s.splash)(q_) for a_,b_,q_ in ((58.86,59.02,2.6),(59.02,59.35,.9),(59.35,59.85,.45),(59.88,60.10,2.2),(60.10,60.4,.6),(60.4,61.3,.10)) if a_<=F_+A.SH<b_]; s.f+=(.42-s.f)*(1/FPS)/34.
        if s.wa>0:                                                                        # the thrown water runs off the glass within a moment and leaves drops behind
            s.wa*=.90; n_=int(3+14*(1-s.wa)); q_=np.zeros_like(s.w); q_[n_:]=s.w[:-n_]; s.w=cv2.GaussianBlur(q_,(0,0),1.6)*.93-.10; s.w[s.w<0]=0; s.some(int(26*s.wa),2.,6.)
            if s.w.max()<.8: s.wa=0.; s.w[:]=0
        for q in s.run:
            q[5]-=1/FPS
            if q[5]<=0: q[3]=r.choice([10.,70.,160.,280.],p=[.38,.30,.24,.08]); q[5]=r.uniform(.12,.7)
            n=max(1,int(q[3]/FPS/2.2))
            for _ in range(n):
                q[1]+=q[3]/FPS/n; q[0]+=.5*np.sin(q[1]*.024+q[4])+r.normal()*.2; x,y,R=q[0],q[1],q[2]
                if y<GH+30: cv2.ellipse(s.h,(int(x),int(y-R)),(int(R*.9),int(R*1.2)),0,0,360,0.,-1)
                if r.random()<.11: s.stamp(x+r.normal()*1.2,y-R*2.3,r.uniform(1.2,3.0),r.uniform(1.,1.8),r.uniform(0,6))
        s.run=[q for q in s.run if q[1]<GH+30]; a,b=A.wphase(t-1/FPS),A.wphase(t)
        if a!=b:
            m=np.zeros((GH,GW),bool)
            for g,(p,R,(a0,a1)) in PV.items(): u,v=a0+(a1-a0)*a,a0+(a1-a0)*b; m|=(s.R[g]<R)&(s.R[g]>.08)&(s.An[g]>min(u,v)-.9)&(s.An[g]<max(u,v)+.9)
            s.h[m]=0; s.f=np.where(cv2.resize(m.astype('u1'),(GW//4,GH//4),interpolation=cv2.INTER_AREA)>0,np.minimum(s.f,.03),s.f).astype('f4'); s.run=[q for q in s.run if not (0<=int(q[1])<GH and 0<=int(q[0])<GW and m[int(q[1]),int(q[0])])]
            for g,(p,Rm,(a0,a1)) in PV.items():
                at=lambda R,an:((p[0]+R*math.cos(an)+.75)/1.5*GW,(1-(p[1]+R*math.sin(an))/GL_)*GH)
                if b<a:
                    for _ in range(12): s.stamp(*at(r.uniform(.12,Rm),rad(a0+(a1-a0)*b-1.5)),r.uniform(1.,2.),1.)
                if b>.97 and b>a:
                    for _ in range(40): s.stamp(*at(r.uniform(.12,Rm),rad(a1+1.+r.uniform(0,1.))),r.uniform(2.,5.),r.uniform(1.,1.7),r.uniform(0,6))
    def maps(s,i):
        while i>=0 and s.i<=i: s.step()
        h=s.h=np.maximum(s.h,0)
        if s.wa>0: h0_=s.h; s.h=np.maximum(s.h,s.w); h=s.h
        if s.run:
            h0=s.h; s.h=s.h.copy()
            for x,y,R,*_ in s.run: s.stamp(x,y,R,1.4,.3)
            h,s.h=s.h,h0
        s.h=h0_ if s.wa>0 else s.h; H_=cv2.GaussianBlur(h*.55,(0,0),.9); return cv2.Sobel(H_,cv2.CV_32F,1,0,scale=.125),cv2.Sobel(H_,cv2.CV_32F,0,1,scale=.125),np.clip(H_/3.1,0,1)**.8,s.f
SW0,SH0=950,406; _V=None
class Side(Wet):
    """the driver's window: nobody wipes it"""
    def __init__(s):
        s.r=np.random.default_rng(31); s.h=np.zeros((SH0,SW0),'f4'); s.run=[]; s.i=A.F0; s.yy,s.xx=np.mgrid[0:SH0,0:SW0].astype('f4'); s.f=np.zeros((SH0//4,SW0//4),'f4')
        for _ in range(430): s.drops(1.)
    def drops(s,k):
        r=s.r
        for n,a,b,e in ((2.0,1.4,3.2,1.3),(.9,3.2,6.,1.5),(.16,6.,9.,1.7)):
            for _ in range(r.poisson(n*k)): s.stamp(r.uniform(0,SW0),r.uniform(0,SH0),r.uniform(a,b),r.uniform(1.,e),r.uniform(0,6))
        if r.random()<.03*k and len(s.run)<7: s.run.append([r.uniform(10,SW0-10),r.uniform(0,SH0*.4),r.uniform(3.5,6.),40.,r.uniform(0,6),0.])
    def stamp(s,x,y,r,el,ph=0.):
        global GW,GH
        g=GW,GH; GW,GH=SW0,SH0; Wet.stamp(s,x,y,r,el,ph); GW,GH=g
    def step(s):
        s.i+=1; r=s.r; s.drops(.35)
        for q in s.run:
            q[5]-=1/FPS
            if q[5]<=0: q[3]=r.choice([8.,60.,140.],p=[.5,.32,.18]); q[5]=r.uniform(.12,.8)
            n=max(1,int(q[3]/FPS/2.2))
            for _ in range(n):
                q[1]+=q[3]/FPS/n; q[0]+=.4*np.sin(q[1]*.03+q[4]); x,y,R=q[0],q[1],q[2]; cv2.ellipse(s.h,(int(x),int(y-R)),(int(R*.9),int(R*1.2)),0,0,360,0.,-1)
                if r.random()<.12: s.stamp(x+r.normal(),y-R*2.3,r.uniform(1.2,2.8),1.3,r.uniform(0,6))
        s.run=[q for q in s.run if q[1]<SH0+20]
def refract(I,t,f,m,mx,my,maps,dist):
    gx,gy,al,fo_=maps; s_=lambda q:cv2.remap(q,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); a=s_(al)*m; gx,gy=s_(gx)*m,s_(gy)*m; x,y=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4')); q=f*dist
    J=cv2.remap(np.minimum(I.astype('f4'),6.),(x-70*np.tanh(gx*q/70)).astype('f4'),(y-70*np.tanh(gy*q/70)).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); sh=np.clip(1-.20*np.hypot(gx,gy)*a,.72,1); rim=np.clip(-gy,0,1)*a; sky=cv2.GaussianBlur(cv2.resize(np.minimum(I,2.).astype('f4'),(W//12,H//12),interpolation=cv2.INTER_AREA),(0,0),3); sky=cv2.resize(sky,(W,H)); w_=1.; k=np.tanh(gy*GK); J=J*(1+w_*.55*k)[...,None]+sky*(w_*.35*np.clip(k,0,1))[...,None]; return I*(1-a[...,None])+a[...,None]*(J*sh[...,None]+sky*.22*rim[...,None]+.0012)
def sidewindow(I,t,E,B,f,Z):
    """the drops on the glass beside him"""
    global _V
    if t>A.DOOR: return I
    if _V is None: _V=Side()
    d=rays(W,H,1.,B,f); den=d[...,0]-.00643*d[...,1]-.48526*d[...,2]; k=(.00643*E[1]+.48526*E[2]-1.28596-E[0])/np.where(np.abs(den)<1e-6,-1e-6,den); y=E[1]+d[...,1]*k; z=E[2]+d[...,2]*k; top=np.interp(z,[1.0,1.15,1.20,1.26,1.32,1.38],[.72,.71,.60,.51,.38,.16]); zf=cv2.resize(Z,(W,H),interpolation=cv2.INTER_NEAREST); m=(k>0)&(k<3)&(z>1.012)&(z<1.385)&(y>-.19)&(y<top)&(zf>k*1.06); m=cv2.GaussianBlur(m.astype('f4'),(0,0),1.)
    if m.max()<.01: return I
    i=int(round(t*FPS))+A.X0F
    while _V.i<=i: _V.step()
    return refract(I,t,f,m,((y+.2)/.95*SW0).astype('f4'),((1.385-z)/.373*SH0).astype('f4'),Wet.maps(_V,-1),.11)
HC=.012; HP_=float(os.environ.get("HP","0.14")); _W=None
MANM=[None]
def windscreen(I,t,E,B,f,Z):
    """what stands behind the glass is seen through the drops on it"""
    global _W
    if t>A.OUT+.10: return I
    if _W is None: _W=Wet()
    d=rays(W,H,1.,B,f); s=(WS1-WS0); L=np.hypot(*s); s=s/L; n=np.array([-s[1],s[0]]) ; k=((WS0-E[1:])@n)/(d[...,1]*n[0]+d[...,2]*n[1]+1e-9); X=E[0]+d[...,0]*k; Yy=E[1]+d[...,1]*k; Zz=E[2]+d[...,2]*k; v=((Yy-WS0[0])*s[0]+(Zz-WS0[1])*s[1])/L; bu=bulge(t+A.X0)
    if bu>0:                                                                              # the bent pane is nearer to his eyes in the middle
        for _ in range(2): off=-bu*np.exp(-(((X+.24)/.30)**2+((v-.50)/.42)**2)); k=((WS0-E[1:])@n+off)/(d[...,1]*n[0]+d[...,2]*n[1]+1e-9); X=E[0]+d[...,0]*k; Yy=E[1]+d[...,1]*k; Zz=E[2]+d[...,2]*k; v=((Yy-off*n[0]-WS0[0])*s[0]+(Zz-off*n[1]-WS0[1])*s[1])/L
    hw=.70-.13*v; zf=cv2.resize(Z,(W,H),interpolation=cv2.INTER_NEAREST); m=(k>0)&(np.abs(X)<hw)&(v>.0)&(v<1.)&(zf>k*1.06); m=m&~((MANM[0]>.15)&((zf<k+.34)|((cv2.resize(cv2.erode(Z.astype('f4'),np.ones((21,21),'u1')),(W,H),interpolation=cv2.INTER_NEAREST)<k)&(zf<k+.9)))) if t+A.X0>A.GLV2 and MANM[0] is not None else m; m=cv2.GaussianBlur(m.astype('f4'),(0,0),1.)
    if m.max()<.01: return I
    gx,gy,al,fo_=_W.maps(int(round(t*FPS))+A.X0F); mx=((X+.75)/1.5*GW).astype('f4'); my=((1-v)*GH).astype('f4'); s_=lambda q:cv2.remap(q,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT); a=s_(al)*m; gx,gy=s_(gx)*m,s_(gy)*m; x,y=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4')); q=f*.13
    ho=None; I0=I
    if t+A.X0>=A.HIT2-.004: I,ho=broken(I,t,mx,my,m,E,B,f,x,y)
    if t<A.OUT+.2:                                                                        # a thin mist on the inside of the glass; the drops are little lenses that catch the lamps
        fg=cv2.remap(fo_,mx/4,my/4,cv2.INTER_LINEAR)*m; sm=cv2.resize(cv2.GaussianBlur(cv2.resize(I.astype('f4'),(W//6,H//6),interpolation=cv2.INTER_AREA),(0,0),4),(W,H)); I=I*(1-.42*fg[...,None])+sm*(.50*fg[...,None])
    J=cv2.remap(np.minimum(I.astype('f4'),6.),(x-70*np.tanh(gx*q/70)).astype('f4'),(y-70*np.tanh(gy*q/70)).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT); sh=np.clip(1-.20*np.hypot(gx,gy)*a,.72,1); rim=np.clip(-gy,0,1)*a; sky=cv2.GaussianBlur(cv2.resize(np.minimum(I,2.).astype('f4'),(W//12,H//12),interpolation=cv2.INTER_AREA),(0,0),3); sky=cv2.resize(sky,(W,H)); w_=1.
    if w_>.01:                                                                            # every drop is a small lens: the world stands on its head in it, and each lamp makes one bright point
        J=J*(1+w_*.55*np.tanh(gy*GK))[...,None]+sky*(w_*.30*np.clip(np.tanh(gy*GK),0,1))[...,None]; S_=0
        for p,c_ in glints(t,E,B,f): S_=S_+np.exp(-(((x+LK*gx-p[0])/LS)**2+((y+LK*gy-p[1])/LS)**2))[...,None]*c_
        J=J+w_*S_*np.clip(a*1.6-.25,0,1)[...,None]
    if MANM[0] is not None: M_=MANM[0][...,None]; J=J*(1-M_)+M_*(I+.05*(J-I)); rim=rim*(1-.85*MANM[0])              # drops in front of the dark man stay dark: a bright one could look like an eye
    lf=.0012*(1-.92*MANM[0][...,None]) if MANM[0] is not None and t+A.X0>110 else .0012                 # and they never make his black coat lighter
    R_=I*(1-a[...,None])+a[...,None]*(J*sh[...,None]+sky*.22*rim[...,None]+lf); fo=float(np.clip((f-930)/260,0,1))*(t+A.X0<A.LAND)
    if fo>.02: sg=max(.3,8.5*fo); g_=lambda q:cv2.GaussianBlur(q.astype('f4'),(0,0),sg); R_=I*(1-g_(a))[...,None]+g_(a[...,None]*np.minimum(J*sh[...,None]+sky*.22*rim[...,None]+lf,3.))                         # he looks at the man far away: the drops right in front of him lose their edges
    return R_ if ho is None or ho.max()<.01 else R_*(1-ho[...,None])+I0*ho[...,None]
_K=None
def crk():
    global _K
    if _K is None: z=np.load(os.path.join(HERE,'crack9.npz')); _K={k:z[k].astype('f4') for k in z.files}
    return _K
def bulge(F):
    """how far the pane bends inwards [m]"""
    if F<A.HIT1: return 0.
    if F<A.HIT2: q=F-A.HIT1; return max(0.,.016*(1-math.exp(-q/.010))*math.exp(-q/.13)*(.6+.4*math.cos(q*40)))              # the first blow: it only shakes
    q=F-A.HIT2; return .052*(1-math.exp(-q/.02))*(1+.55*math.exp(-q/.09)*math.cos(q*34))+.012*ease(F,A.HIT2+.3,2.)
def holed(F): return float(np.clip((F-A.HIT3)/.045,0,1)) if F>=A.HIT3-.004 else 0.
def broken(I,t,mx,my,m,E,B,f,x,y):
    """0 a small star, 1 a web over the whole pane with white powder in the middle, 2 a torn hole; every piece sits a little crooked and catches the lamps"""
    K=crk(); F=t+A.X0; n=1 if F>=A.HIT2-.004 else 0; k=2000/GW; u,v=(mx*k).astype('f4'),(my*K['a0'].shape[0]/GH).astype('f4'); s=lambda q,bv=0.:cv2.remap(q,u,v,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT,borderValue=bv); d=s(K['d%d'%n],9.); T0=(A.HIT1,A.HIT2)[n]; q=F-T0
    R=.03+(.13 if n==0 else .85)*float(np.clip((q+.012)/(.03 if n==0 else .05),0,1)); g=np.clip((R-d)/.03,0,1)*m; a=s(K['a%d'%n])*g; fr=np.clip(s(K['f%d'%n]),0,1)*g; dx,dy=s(K['dx%d'%n])*g,s(K['dy%d'%n])*g; h=holed(F); ho=np.zeros(a.shape,'f4'); rim=ho
    if h>0:
        z=s(K['hole'],-1.); r_=(1-h)*.24; ho=np.clip((z-r_)/.0025,0,1); rim=np.exp(-np.abs(z-r_)/.0045)*m*(1-ho); wd=np.clip(1+(z-r_)/.10,0,1)*m*(1-ho); fr=np.clip(fr+.45*wd*wd,0,1); a=np.clip(a+.35*wd*a,0,1.4)
    amp=f*(.0050 if n==0 else .0085); J=cv2.remap(I.astype('f4'),(x+dx*amp).astype('f4'),(y+dy*amp).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    sky=cv2.resize(cv2.GaussianBlur(cv2.resize(np.minimum(I,2.).astype('f4'),(W//12,H//12),interpolation=cv2.INTER_AREA),(0,0),7),(W,H)); lt=COL(.010,.012,.017)+AMB*.036*A.hazard(t)+LED*.004+sky*.42; fl=math.exp(-max(0,q)/.05)*.9
    tw=.55+.45*np.sin(dx*9.+x*.013+E[0]*60)*np.cos(dy*7.-y*.011+E[1]*50); J=(J*(1+.34*np.clip(dx,-1.6,1.6))[...,None]+sky*(.30*np.clip(dy,0,2.2)*(.3+.7*g))[...,None])*(1-.60*np.clip(cv2.GaussianBlur(a,(0,0),1.6)*1.3,0,1)-.48*fr)[...,None]+lt*((a*tw*2.8+fr*1.75)*(1+fl))[...,None]
    if h>0: J=J+(lt*2.6+LED*.012)*rim[...,None]*(.6+.4*tw)[...,None]; J=J*(1-ho[...,None])+I*ho[...,None]
    return J,ho
GK,LK,LS=1.6,900.,95.
KNOCK=[(A.LAND,-.20,.66,.85,.90),(A.HIT1,-.27,.80,.20,.95),(A.HIT2,-.23,.765,.40,.9)]                    # when, where on the glass, how wide, how hard
def glints(t,E,B,f):
    """the lamps that shine at the glass from outside: where they stand in the picture and how bright they are"""
    o=[]; tx,ty,_=A.truck(t); P=[(wp((tx+q*.9,ty-.1,1.0),t),RED*.16*math.exp(-ty/90.)) for q in (-1,1)] if 3<ty<230 else []
    for p,c_ in P:
        u,v,z=[float(np.ravel(q)[0]) for q in proj(np.array([p],float),E,B,f)]
        if z>.4 and abs(u)<3000 and abs(v)<3000: o.append(((u,v),c_))
    if A.hazard(t)>.02: o.append(((540+0*t,1500.),AMB*.035*A.hazard(t)))
    if A.headl(t)>.02: o.append(((540,1330.),LED*.030*A.headl(t)))
    return o
# ---- displays: sharp pictures laid over the soft ones ----
UIQ=json.load(open(os.path.join(HERE,'corn.json'))); UIP={}
import ui6 as U; VOX=dict(np.load(os.path.join(HERE,'voice8.npz'))) if os.path.exists(os.path.join(HERE,'voice8.npz')) else None
def nina(t):
    i=int(round(t*FPS))+A.X0F
    return 0. if VOX is None or not 0<=i<len(VOX['n']) else float(VOX['n'][i])
def screens(t):
    """what the two displays show now: linear light"""
    T=t+A.X0+A.OT; s=134+int(T); ck='2:%02d'%(47+int((T+18)//60)); hz=A.hazard(t)>.4; drv=1 if t<A.UNBK else 0; b=(drv,0,1,0,0); m='lock' if T<48.2 else 'key'; fl=False; gear='P'
    if A.OFFL+.1<t<A.OFFL+3.2: m='light'
    if t>A.BELT: b=(1,0,2,0,0); m='belt'; fl=int((t-A.BELT)/.28)%2==1
    if t>A.DOOR+.05: m='door'
    if t>A.SLAM+.5: m='keyok'; b=(1,0,0,0,0); gear='D'
    r=np.random.default_rng(int(T*15)); w=np.array([nina(t-abs(j-12.5)*.022) for j in range(26)]); w=np.clip(w*(.35+.75*r.random(26))*(1.15-.03*np.abs(np.arange(26)-12.5)),0,1); sv=t>A.SURV-.12
    return dict(disp=U.centre('survey' if sv else 'call',s//60,s%60,ck,True,5 if t>A.FIVE+.45 else 0,'',w,(T%2.4)/2.4 if T%2.4<1.6 else 1.),clu=U.gauges(0 if t<A.LOOK2 else int(np.gradient([A.cary(t-.05),A.cary(t+.05)])[0]*22.4),b,hz,m,fl,gear,ck))
def display(I,t,E,B,f,ix):
    if t>A.OUT+.3: return I
    S=None; T_c=incar(t)[0]
    for n,k in (('disp',21),('clu',22)):
        m=(ix==k)
        if m.sum()<30: continue
        x,y,z=proj(np.array([T_c(p) for p in UIQ[n]]),E,B,f)
        if z.min()<.05: continue
        S=S or screens(t); T=S[n].astype('f4'); h,w=T.shape[:2]; M=cv2.getPerspectiveTransform(np.array([(0,0),(w,0),(w,h),(0,h)],'f4'),np.stack([x-.5,y-.5],1).astype('f4')); sc=math.sqrt(abs(np.linalg.norm([x[1]-x[0],y[1]-y[0]])/w)); T_=cv2.GaussianBlur(T,(0,0),max(.01,.42/sc**2-.3)) if sc<.9 else T; J=cv2.warpPerspective(T_,M,(W,H),flags=cv2.INTER_LINEAR); on=cv2.warpPerspective(np.ones((h,w),'f4'),M,(W,H),flags=cv2.INTER_LINEAR); a=on*cv2.resize(cv2.erode(m.astype('u1'),np.ones((3,3),'u1')).astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR); a=cv2.GaussianBlur(a,(0,0),1.2)[...,None]; I=I*(1-a)+a*(J*.36+.0010)
    return I
# ---- how bright each kind of light is, and how his eyes get used to it ----
def back(t): return ease(t,A.LOOK2-.05,.35)*(1-ease(t,A.BACK2+.02,.4))+ease(t,13.02,.25)*(1-ease(t,13.6,.35))+ease(t,15.9,.4)*(1-ease(t,18.6,.7))          # he looks into the lamps of his car
def fillin(t,Z,al):
    """the cabin itself stays readable"""
    k=float(np.interp(t+A.X0,[57-A.SH,61-A.SH,94,95.5,116,126,140],[5.6,5.2,4.8,3.3,3.0,2.4,2.2])); k=1+(k-1)*(1-float(ease(t,A.OUT,.5))); m=np.clip((1.75-Z)/.25,0,1)*(al>.5); return (1+(k-1)*m[...,None]*COL(1.16,1.0,.84)).astype('f4')
OHAZ=float(os.environ.get('OHAZ','2.5')); OSKY=float(os.environ.get('OSKY','.45'))
def away(t):
    """1: the lamps of the car are behind his back, his eyes get used to the dark road"""
    y=float(np.mean([A.gaze(t-q)[0] for q in (0.,.1,.2,.3,.4)])); return .5*(1-math.cos(rad(y)))*float(np.clip(-A.eye(t)[1]/6.,0,1))
def weights(t):
    F=t+A.X0; hz=A.hazard(t); k=float(np.interp(F,[94.2,95.2,97,101.5,110],[1.,.50,.55,.75,1.])); o_=float(ease(t,A.OUT,.6)); return dict(amb=COL(.62,.80,1.22)*(.150*k*(1-o_)+OAMB*o_),haz=AMB/COL(1,.36,.035)*COL(1.,.86,1.15)*hz*1.05*(1+o_*OHAZ*away(t)),head=COL(1,1,1)*A.headl(t)*11.,dome=COL(1.,.90,.76)*ODOME*float(ease(t,A.DOOR-.02,.10))*(1-.97*float(ease(t+A.X0,142.5,.9))),torch=COL(0,0,0),trk=COL(1,1,1)*1.30,scr=COL(1,1,1)*.36)
OLAMP=float(os.environ.get('OLAMP','.22')); OAMB=float(os.environ.get('OAMB','.17')); ODOME=float(os.environ.get('ODOME','.55')); OEXP=float(os.environ.get('OEXP','4.3'))
def blind(t):
    """after every flash his eyes see nothing for a moment: whatever comes nearer, comes nearer in the dark"""
    F=t+A.X0; w=ease(F,95.1,.4)*(1-ease(F,101.95,.5))+ease(F,116.05,.35)*(1-ease(F,118.62,.12)); return 1. if w<=0 else 1-w*((.52 if F<105 else .66)*(1-A.hazard(t))-.12*A.hazard(t))
def cool(I):
    """dead grass in white lamps: pale, not yellow"""
    r,g,b=I[...,0],I[...,1],I[...,2]; y=np.maximum(np.minimum(r,g)-b,0); k=np.exp(-((np.log((r+1e-4)/(g+1e-4))-.05)/.45)**2)*.62; J=I.copy(); J[...,2]=b+y*k; J[...,0]=r-.10*y*k; J[...,1]=g-.12*y*k; return J
def expo(t): return float(np.interp(t+A.X0,[38.5,44.,50.,57.-A.SH,61.4-A.SH,63.4-A.SH,94.2,94.9,96.4,101.6,103.,115.,140.,140.7,141.6,170.],[1.34,1.22,1.12,1.12,1.12,1.45,1.45,1.6,2.7,2.7,2.9,3.7,3.9,3.9,OEXP,OEXP]))
_c=lambda l,k,*T_:[(k,A.B[l]+a,A.B[l]+b,x) for a,b,x in T_]
CAP=[*_c('b1','n',(.02,.55,'Huh.'),(.84,3.42,'Your car says two seat belts are fastened.')),*_c('b2','d',(.74,1.40,'Two?'),(1.56,2.70,'It’s just me in here.'),(2.88,3.84,'Must be a fault.')),*_c('b3','n',(.03,.62,'Yeah.'),(.70,1.86,'Probably a fault.'),(2.06,4.0,'Anyway, nobody’s getting in now.')),*_c('d1','d',(0,1.02,'Huh.'),(1.10,3.75,'There’s somebody standing on the road.')),*_c('d1b','d',(0,1.55,'He’s holding something.'),(1.75,2.78,'Something long.')),*_c('n1','n',(0,1.15,'On the road?')),*_c('d2','d',(0,1.80,'He wasn’t there before.')),*_c('d3','d',(0,1.45,'He’s walking.'),(1.50,3.25,'He’s dragging something.'),(3.32,4.85,'Like a steel pipe.')),*_c('n2','n',(0,.92,'Daniel…'),(1.0,2.50,'this happened before.'),(2.62,3.90,'On that road.')),*_c('d4','d',(0,1.45,'What happened?')),
 *_c('n3','n',(0,.88,'Daniel,'),(.94,2.92,'never get out of the car.'),(3.02,4.40,'Whatever happens.')),*_c('d5','d',(0,1.45,'The lights just died.')),*_c('n4','n',(0,1.45,'Stay where you are.'),(1.52,2.80,'He can’t get in.')),*_c('d6','d',(0,1.45,'He’s coming straight at me.')),*_c('d7','d',(0,.95,'He’s gone.'),(1.0,2.75,'Nina, he’s gone.')),*_c('n5','n',(0,1.40,'Can you still hear him?')),*_c('d8','d',(0,1.75,'He’s going around the car.')),
 *_c('n6','n',(0,.78,'Daniel!'),(.84,1.98,'What was that?')),*_c('d9','d',(0,1.60,'He’s breaking the glass!')),*_c('n7','n',(0,1.32,'Stay in the car!'),(1.36,2.50,'Don’t get out!')),*_c('d10','d',(0,1.05,'He’s coming in!'),(1.12,2.25,'He’s coming in!')),*_c('n8','n',(0,.80,'Daniel…')),*_c('n8b','n',(0,2.02,'the second belt just opened.')),*_c('n8c','n',(0,1.50,'Who’s in there with you?')),*_c('n9','n',(0,1.75,'Daniel, don’t get out!'),(1.85,3.2,'Don’t get out!')),*_c('d11','d',(0,.45,'No.'),(.92,1.72,'No, no,'),(2.02,2.95,'please.')),*_c('n10','n',(0,.72,'Daniel?'),(1.16,2.88,'Tell me you’re still in the car.'))]
FT={}; fo=lambda s:FT.setdefault(s,ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-SemiBold.otf",s)); OV={}
def overlay(t):
    c=next((c for c in CAP if c[1]<=t<c[2]),None)
    if c is None: return None
    if c not in OV:
        im=Image.new('RGBA',(W,H),(0,0,0,0)); sh=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); ds=ImageDraw.Draw(sh); f=fo(46); x=540-d.textlength(c[3],font=f)/2; col=dict(n=(176,217,255,255),x=(255,136,136,255),r=(184,184,184,255)).get(c[0],(255,255,255,255)); ds.text((x,1234),c[3],font=f,fill=215,stroke_width=7); d.text((x,1232),c[3],font=f,fill=col,stroke_width=3,stroke_fill=(4,6,10,210)); s=cv2.GaussianBlur(np.asarray(sh).astype('f4')/255,(0,0),11)*.74; pl=np.zeros((H,W),'f4'); w_=540-x
        if True: pl[1226:1296,int(x-12):int(x+2*w_+12)]=1; s=np.maximum(s,.80*cv2.GaussianBlur(pl,(0,0),15))          # the gauges behind the words go dark
        q=np.asarray(im).astype('f4')/255; OV[c]=(q[1190:1330,:,:3],q[1190:1330,:,3:],s[1190:1330,:,None],1190-(118 if t<A.LAND-A.X0 and float(cam((c[1]+c[2])/2)[2])>1200 else 0))          # close to the gauges the words stand above them
    return OV[c]
NB=[np.random.default_rng(900+i).normal(0,1,(1300,740,3)).astype('f4')*.6+cv2.GaussianBlur(np.random.default_rng(950+i).normal(0,1,(1300,740,3)).astype('f4'),(0,0),1.1)*1.7 for i in range(5)]
YV,XV=np.mgrid[0:H,0:W].astype('f4'); VG=(1-.24*(((XV-540)/760)**2+((YV-900)/1300)**2))[...,None]; G=lambda x,s:cv2.GaussianBlur(x,(0,0),s)
def handvel(t):
    import types; return None
import hands10 as HN
def ixof(i,ix): return np.load(pth(i))['ix'] if have(i) else ix
def smear(I,t,Z,ix):
    """the shutter is open for a moment: everything is drawn along the way it moves over the picture meanwhile; his own body moves with him"""
    E,B,f=cam(t); a,b=cam(t-SHUT/2),cam(t+SHUT/2); k=6; w,h=W//k,H//k; d=rays(w,h,1/k,B,f); z=cv2.resize(Z,(w,h),interpolation=cv2.INTER_NEAREST); own=cv2.resize((((ix>=9)&(ix<=15))|((ix>=21)&(ix<=22)&(t>99))).astype('f4'),(w,h),interpolation=cv2.INTER_AREA)[...,None]; P=E+d*np.minimum(z,400)[...,None]; tr=cv2.resize((ix==27).astype('f4'),(w,h),interpolation=cv2.INTER_AREA)[...,None]*(np.array(wp((0,17.,0),t,1.))*SHUT*1.5); x0,y0,z0=proj(P+(a[0]-E)*own-tr/2,*a); x1,y1,z1=proj(P+(b[0]-E)*own+tr/2,*b); vx,vy=(x1-x0),(y1-y0); bad=(z0<.05)|(z1<.05); vx[bad]=0; vy[bad]=0; m=np.hypot(vx,vy); lim=150.; s=np.minimum(1,lim/np.maximum(m,1e-3)); vx,vy=[cv2.GaussianBlur((q*s).astype('f4'),(0,0),1.6) for q in (vx,vy)]; mm=float(np.percentile(np.hypot(vx,vy),98))
    if mm<1.8: return I
    vx,vy=[cv2.resize(q,(W,H),interpolation=cv2.INTER_LINEAR) for q in (vx,vy)]; J=I.astype('f4'); n=int(np.clip(math.ceil(math.sqrt(mm/1.5)),2,8))
    for st in (1/n,1/n/n):
        S=np.zeros_like(J)
        for j in range(n): u=(j-(n-1)/2)*st; S+=cv2.remap(J,(XV-vx*u).astype('f4'),(YV-vy*u).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        J=S/n
    return J
def spot(I,Z,p,cm,col,amp,size,wide=1.,slack=.6):
    """a lamp seen directly: a bright point with a halo in the wet air"""
    E,B,f=cm; x,y,z=[float(np.ravel(v)[0]) for v in proj(np.array([p],float),E,B,f)]
    if z<.4 or not(-160<x<W+160 and -160<y<H+160): return I
    xi,yi=int(np.clip(x/W*Z.shape[1],1,Z.shape[1]-2)),int(np.clip(y/H*Z.shape[0],1,Z.shape[0]-2)); v=float((Z[yi-1:yi+2,xi-1:xi+2]>z-slack).mean())
    if slack==.35 and z<2.6:          # the flashlight close in front of him: fingers cover it bit by bit, not all at once
        r=10; y0,y1,x0,x1=max(0,yi-r),yi+r+1,max(0,xi-r),xi+r+1; Yq,Xq=np.mgrid[y0:min(y1,Z.shape[0]),x0:min(x1,Z.shape[1])]; g=np.exp(-((Xq-xi)**2+(Yq-yi)**2)/18.); q=float((g*(Z[y0:y1,x0:x1]>z-slack)).sum()/g.sum()); u=min(1.,(2.6-z)/.6); v=v*(1-u)+u*min(1.,q/.78)
    if v<=0: return I
    s=max(1.5,f*size/z); a=amp*v; r=int(s*4+3); x0,x1,y0,y1=int(max(0,x-r)),int(min(W,x+r+1)),int(max(0,y-r)),int(min(H,y+r+1))
    if x1>x0 and y1>y0: Yq,Xq=np.mgrid[y0:y1,x0:x1]; I[y0:y1,x0:x1]+=(a*14.*np.exp(-(((Xq-x)/s)**2+((Yq-y)/s)**2)))[...,None]*col
    R=int(min(700,(s*34+30)*wide)); x0,x1,y0,y1=int(max(0,x-R)),int(min(W,x+R)),int(max(0,y-R)),int(min(H,y+R))
    if x1>x0 and y1>y0: Yq,Xq=np.mgrid[y0:y1,x0:x1].astype('f4'); r2=np.hypot(Xq-x,Yq-y); e=np.clip(1-r2/R,0,1)**2; I[y0:y1,x0:x1]+=(a*e*(1.3*np.exp(-r2/(s*2.6))+.16*np.exp(-r2/(s*10*wide))))[...,None]*col
    return I
def points(I,t,Z,cm):
    """the lights of the truck"""
    E=cm[0]; x,y,_=A.truck(t)
    if t>A.OUT+.5:                                                                        # seen from the road: the blinking lamps of his own car and its red tail lights
        for q in (-1,1): I=spot(I,Z,(q*.80,-2.40,.80),cm,AMB,OLAMP*A.hazard(t),.050,1.25,1.2) if A.hazard(t)>.01 else I; I=spot(I,Z,(q*.70,-2.40,.86),cm,RED,.05,.045,1.,1.2)
    if y<230:
        for q in (-1,1):
            for dx,z,r,a in ((1.02,1.02,.085,.30),(.84,1.02,.055,.16),(1.12,3.75,.035,.07)): I=spot(I,Z,wp((x+q*dx,y-.2,z),t),cm,RED*1.2,a*math.exp(-SG*.55*max(y,0))*1.5,r,1.25,1.5)
    return I
_MC,_MN=np.array([0.,.455,1.283]),np.array([-.33651668,-.93378848,-.12163711])
def mirrored(I,t,ix,cm):
    """the headlights behind him, as they stand in the mirror: two bright points that grow, with a halo"""
    x0,y0,_=A.truck(t); y0+=19.06
    if y0>-3. or not (ix==23).any(): return I
    E,B,f=cm; m=cv2.resize(cv2.GaussianBlur((ix==23).astype('f4'),(0,0),.7),(W,H),interpolation=cv2.INTER_LINEAR); far=np.exp(-SG*.5*max(0.,-y0)); h_,w_=ix.shape
    for q in (-1,1):
        p=np.array(wp((x0+q*.92,y0,1.02),t)); p=p-2*((p-_MC)@_MN)*_MN; x,y,z=[float(np.ravel(v)[0]) for v in proj(np.array([p]),E,B,f)]
        if z<.3 or not(-300<x<W+300 and -300<y<H+300): continue
        xi,yi=int(np.clip(x/W*w_,2,w_-3)),int(np.clip(y/H*h_,2,h_-3)); v=float((ix[yi-2:yi+3,xi-2:xi+3]==23).mean()); s=max(2.0,f*.10/z); r2=np.hypot(XV-x,(YV-y)); I=I+((far*(.35+.65*v)*m)*(9.*v*np.exp(-(r2/s)**2)+1.1*np.exp(-r2/(s*2.4+3))+.10*np.exp(-r2/(s*9+22))))[...,None]*COL(1.,.95,.86)
    return I
def lampface(I,t,Z):
    """the two headlights themselves, seen straight on: the brightest thing on the road"""
    a=0.
    if a<.01 or A.cary(t)>118: return I
    E,B,f=cam(t); O=np.zeros((H//4,W//4),'f4'); hit=False; C_,R_=incar(t); fw=np.array(R_((0,1,0))); q=E-np.array(C_((0,2.46,.72))); fc=float(q@fw)/float(np.linalg.norm(q)); a*=float(np.clip((fc-.10)/.45,0,1))**1.3 if t>12.8 else 1.
    if a<.01: return I
    for q in (-1,1):
        p=np.array([C_((q*.68,2.46,.72))]); x,y,z=[float(np.ravel(v)[0]) for v in proj(p,E,B,f)]
        if z<1. or not(-200<x<W+200 and -200<y<H+200): continue
        xi,yi=int(np.clip(x/W*Z.shape[1],0,Z.shape[1]-1)),int(np.clip(y/H*Z.shape[0],0,Z.shape[0]-1))
        if Z[yi,xi]<z-3.: continue
        hit=True; s=min(60.,max(3.2,f*.062/z)); r=int(s*5); x0,x1,y0,y1=int(max(0,x-r)),int(min(W,x+r)),int(max(0,y-r)),int(min(H,y+r))
        if x1>x0 and y1>y0: Yq,Xq=np.mgrid[y0:y1,x0:x1]; I[y0:y1,x0:x1]+=(a*14.*np.exp(-(((Xq-x)/s)**2+((Yq-y)/(s*.72))**2)))[...,None]*COL(1,.97,.92)
        Yq,Xq=np.mgrid[0:H//4,0:W//4]; r2=np.hypot(Xq*4-x,Yq*4-y); O+=a*(1.5*np.exp(-r2/(s*3.0))+.21*np.exp(-r2/(s*12)))
    return I+cv2.resize(O,(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*COL(1,.96,.92) if hit else I
# ---- the light of a picture; between two rendered ones it is carried over along depth and what is left of the movement ----
GN=('amb','haz','head','dome','torch','trk','scr'); _dc={}
def pth(i): return f'{FR}/{i:05d}.npz'
def have(i): return os.path.exists(pth(i))
def pits(z,al):
    """single pixels where the glass itself was measured and not what stands behind it"""
    zz=np.where(al<.5,6e4,z).astype('f4'); m=cv2.medianBlur(zz,5); b=(zz<.72*m)&(zz<1.6); n,L_,S,_=cv2.connectedComponentsWithStats(b.astype('u1'),connectivity=8); small=S[:,4]<=16; small[0]=False; return np.where(small[L_]&b,m,zz)
def clean(z):
    """seen from outside, a wet window is measured half on the glass and half behind it: take what stands behind, or the fog between shows it as grain"""
    zz=np.minimum(z,400).astype('f4'); m=cv2.medianBlur(zz,5); e=(np.abs(np.log(zz/m))>.22).astype('f4'); no=cv2.dilate((cv2.blur(e,(9,9))>.11).astype('u1'),np.ones((7,7),'u1'))>0; c=cv2.morphologyEx(zz,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))); return np.where(no&(z<300),np.maximum(c,z),z)
def raw(i):
    if i in _dc: return _dc[i]
    if len(_dc)>3: _dc.pop(next(iter(_dc)))
    q=prep(np.load(pth(i)),BASE); _dc[i]=q; return q
def prep(D,BASE):
    q=dict(al=D['a'].astype('f4')/255,z=D['z'].astype('f4'),ix=D['ix'],tor=D['tor'].astype('f4') if 'tor' in D.files else np.zeros(6,'f4'),L={g:D[g].astype('f4') for g in GN if g in D.files}); q['z']=pits(q['z'],q['al']); q['z']=np.where(q['al']<.5,6e4,q['z']); h,w=q['al'].shape
    if (w,h)!=BASE and BASE[0]: q['al'],q['z'],q['ix']=[cv2.resize(q[n],BASE,interpolation=cv2.INTER_NEAREST if n!='al' else cv2.INTER_LINEAR) for n in ('al','z','ix')]; q['L']={g:np.maximum(cv2.resize(v,BASE,interpolation=cv2.INTER_CUBIC),0) for g,v in q['L'].items()}
    # seen through the windscreen, single pixels of a man are measured on the glass before him: fill these pinholes from around them
    for w_ in (25,26):
        m=(np.rint(q['ix'])==w_).astype('u1')
        for _ in range(2):
            if m.any():
                o=(cv2.medianBlur(m,5)>0)&(m==0)&(np.rint(q['ix'])==0)
                if o.any(): mz=(m*np.minimum(q['z'],400)).astype('f4'); zf=cv2.blur(mz,(7,7))/np.maximum(cv2.blur(m.astype('f4'),(7,7)),1e-3); q['z']=np.where(o,zf,q['z']); q['ix']=np.where(o,w_,q['ix']); m=np.where(o,1,m).astype('u1')
    return q
BASE=(int(os.environ.get('BW','576')),int(os.environ.get('BH','1024'))); DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
tl=lambda t:(t-A.X0F)/FPS
def carry(q,ta,tb):
    """picture q of moment ta seen from where his eyes are at tb"""
    Ea,Ba,fa=cam(ta); Eb,Bb,fb=cam(tb); h,w=q['al'].shape; k=w/W; d=rays(w,h,k,Ba,fa); z=np.minimum(q['z'],300.); P=Ea.astype('f4')+d*z[...,None]; x,y,zb=proj(P,Eb,Bb,fb); x=(x*k-.5); y=(y*k-.5); zt=np.full((h,w),6e4,'f4'); o=np.argsort(-zb.ravel()); xi=np.rint(x).astype(int).ravel()[o]; yi=np.rint(y).astype(int).ravel()[o]; zz=zb.ravel()[o]; m=(xi>=0)&(xi<w)&(yi>=0)&(yi<h)&(zz>.03); zt[yi[m],xi[m]]=zz[m]; hole=zt>5e4
    zt=np.where(hole,cv2.erode(zt,np.ones((3,3),'u1')),zt); zt=np.where(zt>5e4,cv2.erode(zt,np.ones((5,5),'u1')),zt); bad=zt>5e4; zt=np.where(bad,300.,zt).astype('f4'); db=rays(w,h,k,Bb,fb); Q=Eb.astype('f4')+db*zt[...,None]; u,v,za=proj(Q,Ea,Ba,fa); u=(u*k-.5).astype('f4'); v=(v*k-.5).astype('f4'); s=lambda a,n=cv2.INTER_LINEAR:cv2.remap(a,u,v,n,borderMode=cv2.BORDER_REPLICATE); ok=((u>-.5)&(u<w-.5)&(v>-.5)&(v<h-.5)&~bad).astype('f4'); zs=s(z,cv2.INTER_NEAREST); ok*=np.clip(1-(np.abs(zs-za)/np.maximum(za,.1)-.04)/.12,.05,1)
    return dict(al=s(q['al']),z=np.where(zt>=299.,6e4,zt),ix=s(q['ix'],cv2.INTER_NEAREST),tor=q['tor'],L={g:s(a) for g,a in q['L'].items()},ok=cv2.erode(ok.astype('f4'),np.ones((3,3),'u1')))
def layers(i):
    if have(i): return paste(i,raw(i))
    a=next((j for j in range(i-1,i-9,-1) if have(j)),None); b=next((j for j in range(i+1,i+9) if have(j)),None)
    if a is None or b is None: return raw(a if b is None else b)
    return paste(i,between(i,a,b))
FB=os.path.join(HERE,os.environ.get('FB','fb9'))
def paste(i,q):
    """the walking man himself is never calculated: his part of the picture was rendered"""
    p=f'{FB}/{i:05d}.npz'
    if not os.path.exists(p): return q
    D=np.load(p); x0,y0,x1,y1,w,h=[int(v) for v in D['box']]; k=BASE[0]/w; X0,Y0,X1,Y1=[int(round(v*k)) for v in (x0,y0,x1,y1)]; n=prep(D,(X1-X0,Y1-Y0)); r=7.; H_,W_=n['al'].shape; one=lambda N,lo,hi:np.minimum((np.arange(N)+.5)/r if lo else np.full(N,9.),(N-np.arange(N)-.5)/r if hi else np.full(N,9.))
    m=np.clip(np.minimum(one(W_,x0>0,x1<w)[None],one(H_,y0>0,y1<h)[:,None]),0,1).astype('f4'); m=m*m*(3-2*m); S=np.s_[Y0:Y1,X0:X1]; q=dict(q,L=dict(q['L'])); a=q['al'].copy(); a[S]=a[S]*(1-m)+n['al']*m; q['al']=a
    for g in ('z','ix'): a=np.array(q[g]); a[S]=np.where(m>.5,n[g],a[S]); q[g]=a
    for g in q['L']:
        if g in n['L']: a=q['L'][g].copy(); a[S]=a[S]*(1-m[...,None])+n['L'][g]*m[...,None]; q['L'][g]=a
    return q
def calm(L,ix,g):
    """a picture point half on his wet coat, half on the road shone like a lamp: beside him the road is as bright as the road around it; along the pole the light is even"""
    me=((ix==25)|(ix==24)).astype('f4'); r_=cv2.dilate(me,np.ones((5,5),'f4')); w_=1-r_; b_=G(w_,3.)[...,None]+1e-3; ref=G((L*w_[...,None]).astype('f4'),3.)/b_; e_=((r_>0)&(me==0))[...,None]; L=np.where(e_,np.minimum(L,ref*1.12+.0005),L)
    if g=='head': c_=(ix==25).astype('f4'); y_=np.maximum(L.max(-1),1e-6); L=np.where(((c_>0)&(G(c_,.7)<.97))[...,None],L*(np.minimum(y_,.03)/y_)[...,None],L)
    p_=(ix==24).astype('f4'); k_=G(p_,1.6)[...,None]+1e-3; return np.where((p_>0)[...,None],G((L*p_[...,None]).astype('f4'),1.6)/k_,L)
def between(i,a,b):
    u=(i-a)/(b-a); X,Y=carry(raw(a),tl(a),tl(i)),carry(raw(b),tl(b),tl(i)); lum=lambda q:(np.clip(1-np.exp(-6*sum(q['L'][g].mean(-1)*v for g,v in (('amb',.25),('torch',1.),('scr',.6),('trk',.8)) if g in q['L'])),0,1)**.5*255).astype('u1'); A_,B_=lum(X),lum(Y); F=DIS.calc(A_,B_,None); F2=DIS.calc(B_,A_,None); F=np.clip(cv2.GaussianBlur(F,(0,0),1.2),-40,40); F2=np.clip(cv2.GaussianBlur(F2,(0,0),1.2),-40,40); h,w=A_.shape; xx,yy=np.meshgrid(np.arange(w,dtype='f4'),np.arange(h,dtype='f4')); wa=lambda q,G_,k,n=cv2.INTER_LINEAR:cv2.remap(q,xx+k*G_[...,0],yy+k*G_[...,1],n,borderMode=cv2.BORDER_REPLICATE); FA=wa(F2,F,.0); 
    sa=lambda q,n=cv2.INTER_LINEAR:wa(q,F2,u,n); sb=lambda q,n=cv2.INTER_LINEAR:wa(q,F,1-u,n); oa,ob=sa(X['ok'])*(1-u)+1e-4,sb(Y['ok'])*u+1e-4; k=(ob/(oa+ob)); K=k[...,None]; L={}
    for g in set(X['L'])|set(Y['L']):
        if g in X['L'] and g in Y['L']: L[g]=sa(X['L'][g])*(1-K)+sb(Y['L'][g])*K
        else: L[g]=X['L'][g] if g in X['L'] else Y['L'][g]
    n=cv2.INTER_NEAREST; za,zb=sa(X['z'],n),sb(Y['z'],n); return dict(al=sa(X['al'])*(1-k)+sb(Y['al'])*k,z=np.where(k<.5,za,zb),ix=np.where(k<.5,sa(X['ix'],n),sb(Y['ix'],n)),tor=X['tor'] if not Y['tor'].any() else Y['tor'] if not X['tor'].any() else X['tor']*(1-u)+Y['tor']*u,L=L)
from fx9 import *
def frame(i):
    t=tl(i); r=np.random.default_rng(70000+i); D=layers(i); al=D['al']; h,w=al.shape; Z=clean(D['z']) if A.OUT+.6<t<A.GO+.3 else D['z']; ix=D['ix']; D_Z=Z; TOR[:]=D['tor']; TNOW[0]=t; D=D['L']; wt=weights(t); I=0; C_x,C_y,C_w=A.carpos(t)
    cm=E,B,f=cam(t); d=rays(w,h,w/W,B,f); n=np.linalg.norm(d,axis=-1)
    for g in GN:
        if g in D and np.max(wt[g])>1e-4:
            L=D[g]*wt[g]*(fillin(t,Z,al) if g=='amb' else 1.)
            if g=='head':                                                                 # low beams: a sharp edge a little under the horizon; what stands higher only gets the stray light
                zz=np.minimum(Z,400); hz_=E[2]+d[...,2]*zz; yy=(E[1]+d[...,1]*zz-C_y)*math.cos(rad(C_w))+(E[0]+d[...,0]*zz-C_x)*math.sin(rad(C_w))-2.4; own=(ix>=9)&(ix<=15); k=np.clip((.95+.012*np.maximum(yy,0)+.05*np.sin(yy*.9)-hz_)/.85,0,1); k=np.where((yy<.4)&(t<13.2),1.,.035+.965*k*k*(3-2*k)); k=np.where(own,.34,cv2.GaussianBlur(k.astype('f4'),(0,0),.8)); L=L*k[...,None]
                lk=back(t); y_=L.max(-1); y_=np.maximum(y_,1e-6); lim=.27; L=L*(1-lk+lk*.62*np.where(y_>.05,(.05+(lim-.05)*(1-np.exp(-(y_-.05)/(lim-.05)*.42)))/y_,1.))[...,None]        # his eyes close down against the lamps: the road under them never burns out
            if t+A.X0<110 and (ix==25).any(): L=calm(L,ix,g)
            if (F_:=t+A.X0)<200 and g in ('head','haz','amb'):                               # the two men stay dark shapes: black wet cloth drinks the light
                pm=cv2.GaussianBlur((ix==25).astype('f4'),(0,0),.7); q_={'head':.30,'haz':.26-.20*ease(F_,95.,3.) if F_<110 else .014 if F_<A.LAND else .09,'amb':.62 if F_>125 else .8}[g]; q_=q_+(dict(head=.3,haz=.55,amb=.75)[g]-q_)*float(ease(t,A.OUT+.3,.3)); q_=q_ if F_<125.4 else q_-(q_-.22)*ease(F_,125.4,.8)*(1-float(ease(t,A.OUT+.3,.3)))*np.clip((D_Z-.58)/.14,0,1); L=L*(1-(1-q_)*pm)[...,None]
                if t>A.OUT and g=='haz': L=HN.soft(L,ix)
                if t>A.OUT+3.: p2=cv2.GaussianBlur((ix==26).astype('f4'),(0,0),.7); L=L*(1-(1-dict(head=.3,haz=.22,amb=.62)[g])*p2)[...,None]              # the second one stands with his face to the lamps: black all the same
                if g=='head': y_=np.maximum(L.max(-1),1e-6); os.environ.get('DBG') and print('pipe',np.percentile(y_[ix==25],(10,50,90,99)).round(4)); L=L*(1-pm+pm*HC*(1-np.exp(-y_/HC))/y_)[...,None]; pp=np.clip(cv2.GaussianBlur(cv2.dilate((ix==24).astype('f4'),np.ones((3,3),'f4')),(0,0),.6),0,1); y_=np.maximum(L.max(-1),1e-6); L=L*(1-pp+pp*HP_*(1-np.exp(-y_/HP_))/y_)[...,None]          # wet dark steel, not a white stick
                                        # behind the glass he is only black; the glove inside the car can be seen
            if g=='scr' and t<A.OUT:                                                             # the displays are drawn live; what they showed while rendering must not stay as a coloured seam along a sleeve
                md=cv2.dilate(((ix==21)|(ix==22)).astype('u1'),np.ones((5,5),'u1'))[...,None]>0; L=np.where(md,np.minimum(L,.006),L)
            if g=='haz' and 115<t+A.X0<A.LAND+.1:                                            # drops on his coat must not glitter like gold: the lamps close under him give one soft low sheen
                pm=(ix==25).astype('f4'); lim=.030; y_=np.maximum(L.max(-1),1e-6); q_=(L*(np.minimum(y_,lim)/y_*pm)[...,None]).astype('f4'); q_=G(q_,2.2)/(G(pm,2.2)+1e-3)[...,None]; L=L*(1-pm)[...,None]+q_*pm[...,None]
            if g=='haz' and t+A.X0<61.6-A.SH: L=L*(1-.60*(Z>1.6))[...,None]                       # the blinking lamps only touch the side of the truck, they do not paint it gold
            if g=='amb' and (ix==23).any():                                                 # the mirror: what stands in it is behind him, without help from eyes used to the cabin; the bare sky lamp of the scene becomes the night
                mm=cv2.GaussianBlur((ix==23).astype('f4'),(0,0),.6)[...,None]; q_=D[g]*wt[g]; sk=np.clip((D[g].max(-1)-.10)/.55,0,1)[...,None]; L=L*(1-mm)+mm*(q_*(1-sk)*1.05+sk*(NIGHT*.95+AMB*.010*A.hazard(t)))
            I=I+L
    up=d[...,2]/n; inn=1-ease(t,A.OUT,.5); far=np.minimum(Z,400)*n; T_=np.exp(-SG*np.maximum(far-1.3*inn,0)); fm=(Z>14.).astype('f4'); fw_=G(fm,1.1)+1e-4; T_=np.where(fm>0,G((T_*fm).astype('f4'),1.1)/fw_,T_); sky=NIGHT*(1-OSKY*float(ease(t,A.OUT,.6)))*(.62+.38*np.exp(-np.maximum(up,0)*4.)+.70*np.exp(-np.abs(up)*13.))[...,None]                       # the sky is a little brighter over the end of the road
    I=I*T_[...,None]; air_=sky*(1-T_)[...,None]; sT,sS=spray(t,E,d,Z); I=I*sT[...,None]; air_=air_*sT[...,None]+sS
    q=2; dq=rays(w//q,h//q,w/W/q,B,f); zq=cv2.resize(Z,(w//q,h//q),interpolation=cv2.INTER_NEAREST); gl=glow(t,E,dq,zq)
    if inn>.01: P=E.astype('f4')+dq*np.minimum(zq,50)[...,None]; ib=(np.abs(P[...,0])<.86)&(P[...,1]>-2.1)&(P[...,1]<np.where(P[...,2]>1.0,1.25-(P[...,2]-1.0)*2.2,1.2))&(P[...,2]<1.47); gl=gl*(1-inn*cv2.GaussianBlur(ib.astype('f4'),(0,0),.8))[...,None]*(1-.50*inn)
    gl=cv2.resize(gl.astype('f4'),(w,h),interpolation=cv2.INTER_LINEAR); gl=np.where(fm[...,None]>0,G(gl*fm[...,None],1.3)/(G(fm,1.3)+1e-4)[...,None],gl); gl=gl*(1-(.88 if t+A.X0>115 else .60*ease(t+A.X0,95.,3.))*cv2.GaussianBlur((ix==25).astype('f4'),(0,0),.8))[...,None]; I=I+G((air_+gl).astype('f4'),.75)          # the air between far leaves has no hard edges
    I=np.maximum(cv2.resize(I.astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC),0); I=I+(.55*(1-cv2.resize(np.clip(G(cv2.dilate((ix==24).astype('f4'),np.ones((5,5),'f4')),1.),0,1),(W,H),interpolation=cv2.INTER_LINEAR))[...,None] if t+A.X0<110 and (ix==24).any() else .55)*(I-G(I,1.6)); I=cool(np.maximum(I,0))*blind(t); I=display(I,t,E,B,f,ix); I=points(I,t,Z,cm); I=mirrored(I,t,ix,cm); MANM[0]=cv2.resize(cv2.GaussianBlur((ix==25).astype('f4'),(0,0),1.2),(W,H),interpolation=cv2.INTER_LINEAR) if t+A.X0>70 and (ix==25).any() else None; I=windscreen(I,t,E,B,f,Z); I=sidewindow(I,t,E,B,f,Z); I=smear(I,t,Z,ix); I=HN.hands(I,ix,ixof(i-1,ix),ixof(i+1,ix)) if 142.3<t+A.X0<147.9 else I; I=I+rain(t,cm,Z)*(1. if t+A.X0<A.GLV2 or MANM[0] is None else 1-MANM[0][...,None]); I=shards(I,t,Z)
    I=I*expo(t); I=np.minimum(I,60.); b=G(cv2.resize(I,(W//4,H//4),interpolation=cv2.INTER_AREA),6); I=I+.085*cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)+.045*cv2.resize(G(cv2.resize(b,(W//16,H//16),interpolation=cv2.INTER_AREA),7),(W,H),interpolation=cv2.INTER_CUBIC); I*=VG; I+=COL(.0008,.0011,.0016)
    n=NB[int(r.integers(5))]; n=np.roll(n,(int(r.integers(1300)),int(r.integers(740))),(0,1)); n=n[::-1] if r.random()<.5 else n; n=cv2.resize(np.ascontiguousarray(n),(W,H),interpolation=cv2.INTER_LINEAR); I=np.maximum(I+n*(.0007+.0062*np.sqrt(np.maximum(I,0)))*COL(1.05,.85,1.2),0); o=1-np.exp(-1.7*I); o=np.clip((o**(1/2.2)-.045)/.955,0,1); o=o+.55*o*(1-o)*(o-.36); ov=overlay(t)
    if ov: c,a,s,y0=ov; o[y0:y0+140]=o[y0:y0+140]*(1-s)*(1-a)+c*a
    k=1-ease(t,A.BLACK-.02,.05); return (o*k*255+r.random((H,W,1),dtype='f4')*k).clip(0,255).astype('uint8')
if __name__=='__main__':
    c=sys.argv[1]
    if c=='still':
        o=[]; k=float(os.environ.get('K','.5')); t0=time.time(); J=[int(x) for x in sys.argv[3:]]
        for i in J: o.append(cv2.resize(frame(i),None,fx=k,fy=k,interpolation=cv2.INTER_AREA)[...,::-1].copy()); os.environ.get('LB') and cv2.putText(o[-1],'%d %.2f t%.2f'%(i,i/FPS,tl(i)),(6,24),0,.7,(0,255,255),2)
        n=int(os.environ.get('N','6')); o+=[o[0]*0]*(-len(o)%n if len(o)>n else 0); n=min(n,len(o)); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[j:j+n]) for j in range(0,len(o),n)]),[1,92]); print('s per frame',round((time.time()-t0)/len(J),2))
    if c=='part':
        a,b=int(sys.argv[2]),int(sys.argv[3]); st=int(os.environ.get('ST','1')); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS/st),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','13','-g','30','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[4]+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b,st): p.stdin.write(frame(i).tobytes())
        p.stdin.close(); p.wait(); os.replace(sys.argv[4]+'.tmp.mp4',sys.argv[4])
