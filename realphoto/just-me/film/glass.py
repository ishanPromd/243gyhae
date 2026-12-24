"""the windshield: drops land, merge, run, get thrown up by the truck and wiped away by two real blades. All in canvas pixels, the blades move in the plane of the glass"""
import numpy as np,cv2,math,tl as T
from road import CW,CH,CF,RH,YAW,PIT,rays,project
FPS=T.FPS; G=lambda x,s:cv2.GaussianBlur(x,(0,0),s); ss=lambda x,a,b:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
EX,EY_,EZ=-.15,.10,1.225; B0,B1=np.array([1.235,1.035]),np.array([.30,1.525]); LN=float(np.hypot(*(B1-B0))); DU=(B1-B0)/LN; NR=np.array([-DU[1],DU[0]])                     # (y,z) along and across the glass
def plane(d):
    """where a line of sight meets the glass: metres to the right, metres up along the glass"""
    dn=d[...,2]*NR[0]+d[...,1]*NR[1]; k=((B0[0]-EY_)*NR[0]+(B0[1]-EZ)*NR[1])/np.where(np.abs(dn)<1e-4,1e-4,dn); x=EX+d[...,0]*k; y=EY_+d[...,2]*k-B0[0]; z=EZ+d[...,1]*k-B0[1]; return x,y*DU[0]+z*DU[1]
def onglass(x,s,off=0.):
    """glass metres -> canvas pixels"""
    x=np.asarray(x,float); s=np.asarray(s,float); y=B0[0]+DU[0]*s+NR[0]*off; z=B0[1]+DU[1]*s+NR[1]*off; return project(np.stack([x-EX,z-EZ,y-EY_],-1))
if NR[0]<0: NR=-NR                                                                       # points out of the car
yy,xx=np.mgrid[0:RH,0:CW].astype('f4'); PX,PS=[q.astype('f4') for q in plane(rays((xx+.5-CW/2)/CF,-(yy+.5-CH/2)/CF))]
PIV=((-.50,-.035,.640),(.10,-.035,.500)); WP=(T.WIPE0,T.WIPE1,T.WIPE2,T.WIPE3); DUR=1.62; A0,A1=3.5,92.
def ang(t):
    for a in WP:
        if a<=t<=a+DUR: p=(t-a)/DUR*2; return A0+(A1-A0)*.5*(1-math.cos(math.pi*(p if p<1 else 2-p)))
    return A0
RR=[np.hypot(PX-a,PS-b) for a,b,_ in PIV]; AA=[np.degrees(np.arctan2(PS-b,PX-a)) for a,b,_ in PIV]
class Glass:
    def __init__(s,warm=6.):
        s.r=np.random.default_rng(77); s.h=np.zeros((RH,CW),'f4'); s.f=np.full((RH//4,CW//4),.06,'f4'); s.run=[]; s.i=0; s.sp=None
        for k in range(int(warm*FPS)): s.rain(.85)
    def stamp(s,h,x,y,r,el,ph=0.):
        a,b=int(r*1.35)+2,int(r*el*1.3)+2; x0,x1,y0,y1=max(0,int(x)-a),min(CW,int(x)+a+1),max(0,int(y)-b),min(RH,int(y)+b+1)
        if x1<=x0 or y1<=y0: return
        u=(xx[y0:y1,x0:x1]-x)/r; v=(yy[y0:y1,x0:x1]-y)/(r*el); q=u*u+v*v; q=q*(1+.17*np.sin(3*np.arctan2(v,u)+ph)+.08*np.sin(5*np.arctan2(v,u)+2*ph)); h[y0:y1,x0:x1]=np.maximum(h[y0:y1,x0:x1],r*np.sqrt(np.clip(1-q,0,1)))
    def drops(s,n,r0,r1,el=(1.,1.3)):
        r=s.r
        for _ in range(n): s.stamp(s.h,r.uniform(0,CW),r.uniform(0,1120),r.uniform(r0,r1),r.uniform(*el),r.uniform(0,6))
    def rain(s,k=1.):
        r=s.r; s.drops(r.poisson(4.6*k),1.2,3.2); s.drops(r.poisson(1.05*k),3.2,6.5); s.drops(r.poisson(.10*k),6.5,11.)
        if r.random()<.055*k and len(s.run)<11: s.run.append([r.uniform(10,CW-10),r.uniform(0,700),r.uniform(5.,9.),40.,r.uniform(0,6),0.])
    def splash(s,k):
        """dirty water thrown up by the truck's wheels, left side first"""
        r=s.r; n=int(260*k)
        for _ in range(n):
            x=CW*r.beta(1.0,1.5); y=r.uniform(0,1100); R=r.choice([r.uniform(2,5),r.uniform(5,10),r.uniform(10,18)],p=[.70,.24,.06]); s.stamp(s.h,x,y,R,r.uniform(1.,1.9),r.uniform(0,6))
        x=np.linspace(0,1,CW//4)[None]; s.f=np.maximum(s.f,(1.05-.35*x).astype('f4')*min(1,.35+k)); s.f=np.clip(s.f,0,1.)
        for _ in range(3):
            if len(s.run)<26: s.run.append([CW*r.beta(1.,1.3),r.uniform(0,650),r.uniform(6.,11.),160.,r.uniform(0,6),.3])
    def step(s):
        t=s.i/FPS; s.i+=1; r=s.r; s.rain(1.); s.f+=np.where(s.f<.62,(.62-s.f)*(1/FPS)/38.,(.62-s.f)*(1/FPS)/2.2)
        q=(t-T.PASS-.16)
        if 0<=q<.55: s.splash(math.sin(math.pi*(q/.55))**1.3)
        for q in s.run:                                                                  # a heavy drop sticks, lets go, sticks again, and clears a path
            q[5]-=1/FPS
            if q[5]<=0: q[3]=r.choice([10.,80.,190.,330.],p=[.36,.30,.24,.10]); q[5]=r.uniform(.12,.7)
            n=max(1,int(q[3]/FPS/2.2))
            for _ in range(n):
                q[1]+=q[3]/FPS/n; q[0]+=.5*np.sin(q[1]*.024+q[4])+r.normal()*.2+(q[0]-CW/2)*.0004; x,y,R=q[0],q[1],q[2]
                if y<RH+30: cv2.ellipse(s.h,(int(x),int(y-R)),(int(R*.9),int(R*1.2)),0,0,360,0.,-1)
                if r.random()<.11: s.stamp(s.h,x+r.normal()*1.2,y-R*2.3,r.uniform(1.2,3.0),r.uniform(1.,1.8),r.uniform(0,6))
            a,b=int(np.clip(q[1]/4,0,RH//4-1)),int(np.clip(q[0]/4,0,CW//4-1)); s.f[max(0,a-4):a+1,max(0,b-2):b+3]*=.88
        s.run=[q for q in s.run if q[1]<RH+30]; a,b=ang(t-1/FPS),ang(t)
        if a!=b:
            lo,hi=min(a,b)-.9,max(a,b)+.9; m=np.zeros((RH,CW),bool)
            for q,(R,A) in enumerate(zip(RR,AA)): m|=(R<PIV[q][2])&(R>.10)&(A>lo)&(A<hi)
            s.h[m]=0; s.f=np.where(cv2.resize(m.astype('u1'),(CW//4,RH//4),interpolation=cv2.INTER_AREA)>0,np.minimum(s.f,.05),s.f).astype('f4'); s.run=[q for q in s.run if not (0<=int(q[1])<RH and 0<=int(q[0])<CW and m[int(q[1]),int(q[0])])]
            for p in PIV:
                if b<a:                                                                  # the rubber leaves fine beads behind on its way down
                    for _ in range(12): R=r.uniform(.12,p[2]); an=math.radians(b-1.5); x,y=onglass(p[0]+R*math.cos(an),p[1]+R*math.sin(an)); s.stamp(s.h,float(x),float(y),r.uniform(1.,2.2),1.,0)
                if b>A1-3 and b>a:                                                       # and a row of water at the end of the sweep
                    for _ in range(40): R=r.uniform(.12,p[2]); an=math.radians(A1+1.+r.uniform(0,1.)); x,y=onglass(p[0]+R*math.cos(an),p[1]+R*math.sin(an)); s.stamp(s.h,float(x),float(y),r.uniform(2.,6.),r.uniform(1.,1.7),r.uniform(0,6))
    def now(s):
        h=s.h.copy()
        for x,y,R,*_ in s.run: s.stamp(h,x,y,R,1.4,.3)
        return h
def go(i):
    g=Glass()
    for _ in range(i+1): g.step()
    return g
def blades(t):
    """coverage of the two wiper arms and blades, and a soft light edge"""
    a=math.radians(ang(t)); m=np.zeros((RH,CW),'f4'); e=np.zeros((RH,CW),'f4')
    def strip(M,p,r0,r1,w0,w1,o,off,v=1.):
        q=[]
        for r,w in ((r0,w0),(r1,w1)):
            for sg in (-1,1): q.append((p[0]+r*math.cos(a)-(o+sg*w)*math.sin(a),p[1]+r*math.sin(a)+(o+sg*w)*math.cos(a)))
        q=[q[0],q[1],q[3],q[2]]; X,Y=onglass([k[0] for k in q],[k[1] for k in q],off); cv2.fillConvexPoly(M,np.round(np.stack([X,Y],-1)*16).astype(np.int32),v,cv2.LINE_AA,4)
    for p in PIV:
        strip(m,p,.09 if p[2]<.6 else .05,p[2],.0035,.0035,0,.004); strip(m,p,.10,p[2]-.012,.0075,.0045,0,.016); strip(m,p,-.03,p[2]*.56,.0125,.0065,-.010,.030); strip(e,p,-.03,p[2]*.56,.0020,.0014,-.000,.034); strip(e,p,.10,p[2]-.02,.0012,.0010,.006,.018,.6)
    return m,e
