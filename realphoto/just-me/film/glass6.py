"""rain on the windows. Drops land, merge, run, get thrown up by the truck and, on the windshield, wiped away by two real blades. Pixels of the angle map (road6.py)"""
import numpy as np,cv2,math,tl as T
from road6 import CF,rays,project,G,ss
FPS=T.FPS; EX,EY_,EZ=-.37,.0,1.165; B0,B1=np.array([1.163,.998]),np.array([.338,1.386]); DU=(B1-B0)/np.hypot(*(B1-B0)); NR=np.array([-DU[1],DU[0]]); NR=NR if NR[0]>0 else -NR
def plane(d): dn=d[...,2]*NR[0]+d[...,1]*NR[1]; k=((B0[0]-EY_)*NR[0]+(B0[1]-EZ)*NR[1])/np.where(np.abs(dn)<1e-4,1e-4,dn); x=EX+d[...,0]*k; y=EY_+d[...,2]*k-B0[0]; z=EZ+d[...,1]*k-B0[1]; return x,y*DU[0]+z*DU[1]
def onglass(x,s,off=0.): x=np.asarray(x,float); s=np.asarray(s,float); y=B0[0]+DU[0]*s+NR[0]*off; z=B0[1]+DU[1]*s+NR[1]*off; return project(np.stack([x-EX,z-EZ,y-EY_],-1))
PIV=((-.62,.040,.665,2.,97.),(-.07,-.035,.600,-10.,88.)); WP=(T.WIPE0,T.WIPE1,T.WIPE2,T.WIPE3); DUR=1.62
def phase(t):
    for a in WP:
        if a<=t<=a+DUR: p=(t-a)/DUR*2; return .5*(1-math.cos(math.pi*(p if p<1 else 2-p)))
    return 0.
class Glass:
    """rect: x0,x1,y0,y1 on the angle map; wiped: is this the windshield"""
    def __init__(s,rect,wiped=False,seed=77,warm=6.,push=1.):
        s.x0,s.x1,s.y0,s.y1=rect; s.W,s.H=s.x1-s.x0,s.y1-s.y0; s.r=np.random.default_rng(seed); s.k=s.W*s.H/(1400*1120); s.wiped=wiped; s.push=push; s.h=np.zeros((s.H,s.W),'f4'); s.f=np.full((s.H//4,s.W//4),.06,'f4'); s.run=[]; s.i=0; s.yy,s.xx=np.mgrid[0:s.H,0:s.W].astype('f4')
        if wiped: px,ps=plane(rays(s.xx+s.x0,s.yy+s.y0)); s.RR=[np.hypot(px-p[0],ps-p[1]).astype('f4') for p in PIV]; s.AA=[np.degrees(np.arctan2(ps-p[1],px-p[0])).astype('f4') for p in PIV]
        for k in range(int(warm*FPS)): s.rain(.85)
    def stamp(s,h,x,y,r,el,ph=0.):
        a,b=int(r*1.35)+2,int(r*el*1.3)+2; x0,x1,y0,y1=max(0,int(x)-a),min(s.W,int(x)+a+1),max(0,int(y)-b),min(s.H,int(y)+b+1)
        if x1<=x0 or y1<=y0: return
        u=(s.xx[y0:y1,x0:x1]-x)/r; v=(s.yy[y0:y1,x0:x1]-y)/(r*el); q=u*u+v*v; w=np.arctan2(v,u); q=q*(1+.17*np.sin(3*w+ph)+.08*np.sin(5*w+2*ph)); h[y0:y1,x0:x1]=np.maximum(h[y0:y1,x0:x1],r*np.sqrt(np.clip(1-q,0,1)))
    def drops(s,n,r0,r1,el=(1.,1.3)):
        r=s.r
        for _ in range(n): s.stamp(s.h,r.uniform(0,s.W),r.uniform(0,s.H),r.uniform(r0,r1),r.uniform(*el),r.uniform(0,6))
    def rain(s,k=1.):
        r=s.r; k=k*s.k; s.drops(r.poisson(4.6*k),1.2,3.2); s.drops(r.poisson(1.05*k),3.2,6.5); s.drops(r.poisson(.10*k),6.5,11.)
        if r.random()<.055*max(k,.5) and len(s.run)<11: s.run.append([r.uniform(10,s.W-10),r.uniform(0,s.H*.5),r.uniform(4.5,8.),40.,r.uniform(0,6),0.])
    def splash(s,k):
        r=s.r
        for _ in range(int(260*k*s.push*s.k*1.4)): R=r.choice([r.uniform(2,5),r.uniform(5,10),r.uniform(10,18)],p=[.70,.24,.06]); s.stamp(s.h,s.W*r.beta(1.0,1.5),r.uniform(0,s.H),R,r.uniform(1.,1.9),r.uniform(0,6))
        x=np.linspace(0,1,s.W//4)[None]; s.f=np.clip(np.maximum(s.f,(1.05-.35*x).astype('f4')*min(1,.35+k)),0,1.)
        for _ in range(2):
            if len(s.run)<22: s.run.append([s.W*r.beta(1.,1.3),r.uniform(0,s.H*.5),r.uniform(6.,10.),160.,r.uniform(0,6),.3])
    def step(s):
        t=s.i/FPS; s.i+=1; r=s.r; s.rain(1.); s.f+=np.where(s.f<.50,(.50-s.f)*(1/FPS)/38.,(.50-s.f)*(1/FPS)/2.2).astype('f4'); q=t-T.PASS-.10
        if 0<=q<.55: s.splash(math.sin(math.pi*(q/.55))**1.3)
        for q in s.run:
            q[5]-=1/FPS
            if q[5]<=0: q[3]=r.choice([10.,70.,160.,280.],p=[.38,.30,.24,.08]); q[5]=r.uniform(.12,.7)
            n=max(1,int(q[3]/FPS/2.2))
            for _ in range(n):
                q[1]+=q[3]/FPS/n; q[0]+=.5*np.sin(q[1]*.024+q[4])+r.normal()*.2; x,y,R=q[0],q[1],q[2]
                if y<s.H+30: cv2.ellipse(s.h,(int(x),int(y-R)),(int(R*.9),int(R*1.2)),0,0,360,0.,-1)
                if r.random()<.11: s.stamp(s.h,x+r.normal()*1.2,y-R*2.3,r.uniform(1.2,3.0),r.uniform(1.,1.8),r.uniform(0,6))
            a,b=int(np.clip(q[1]/4,0,s.H//4-1)),int(np.clip(q[0]/4,0,s.W//4-1)); s.f[max(0,a-4):a+1,max(0,b-2):b+3]*=.88
        s.run=[q for q in s.run if q[1]<s.H+30]
        if not s.wiped: return
        a,b=phase(t-1/FPS),phase(t)
        if a!=b:
            m=np.zeros((s.H,s.W),bool)
            for p,R,A in zip(PIV,s.RR,s.AA): u,v=p[3]+(p[4]-p[3])*a,p[3]+(p[4]-p[3])*b; m|=(R<p[2])&(R>.08)&(A>min(u,v)-.9)&(A<max(u,v)+.9)
            s.h[m]=0; s.f=np.where(cv2.resize(m.astype('u1'),(s.W//4,s.H//4),interpolation=cv2.INTER_AREA)>0,np.minimum(s.f,.04),s.f).astype('f4'); s.run=[q for q in s.run if not (0<=int(q[1])<s.H and 0<=int(q[0])<s.W and m[int(q[1]),int(q[0])])]
            for p in PIV:
                an0=p[3]+(p[4]-p[3])*b
                if b<a:
                    for _ in range(12): R=r.uniform(.12,p[2]); an=math.radians(an0-1.5); x,y=onglass(p[0]+R*math.cos(an),p[1]+R*math.sin(an)); s.stamp(s.h,float(x)-s.x0,float(y)-s.y0,r.uniform(1.,2.0),1.,0)
                if b>.97 and b>a:
                    for _ in range(40): R=r.uniform(.12,p[2]); an=math.radians(p[4]+1.+r.uniform(0,1.)); x,y=onglass(p[0]+R*math.cos(an),p[1]+R*math.sin(an)); s.stamp(s.h,float(x)-s.x0,float(y)-s.y0,r.uniform(2.,5.),r.uniform(1.,1.7),r.uniform(0,6))
    def now(s):
        h=s.h.copy()
        for x,y,R,*_ in s.run: s.stamp(h,x,y,R,1.4,.3)
        return h
    def blades(s,t):
        k=phase(t); m=np.zeros((s.H,s.W),'f4'); e=np.zeros((s.H,s.W),'f4')
        for p in PIV:
            a=math.radians(p[3]+(p[4]-p[3])*k)
            def strip(M,r0,r1,w0,w1,o,off,v=1.):
                q=[(p[0]+r*math.cos(a)-(o+sg*w)*math.sin(a),p[1]+r*math.sin(a)+(o+sg*w)*math.cos(a)) for r,w in ((r0,w0),(r1,w1)) for sg in (-1,1)]; q=[q[0],q[1],q[3],q[2]]; X,Y=onglass([c[0] for c in q],[c[1] for c in q],off); cv2.fillConvexPoly(M,np.round(np.stack([X-s.x0,Y-s.y0],-1)*16).astype(np.int32),v,cv2.LINE_AA,4)
            strip(m,.07,p[2],.0035,.0035,0,.004); strip(m,.08,p[2]-.012,.0075,.0045,0,.016); strip(m,-.03,p[2]*.56,.0125,.0065,-.010,.030); strip(e,-.03,p[2]*.56,.0020,.0014,0,.034); strip(e,.10,p[2]-.02,.0012,.0010,.006,.018,.6)
        return m,e
