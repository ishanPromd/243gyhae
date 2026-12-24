# 10 s look test without Blender: real photo plate + switchable lamps + figure + falling snow + hand-held phone. python clip.py OUT.mp4 | OUTDIR --frames a,b,c
import sys,os,subprocess,time,cv2,numpy as np
REPO=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../blender/vacuum-3am/post.py'); OUT=sys.argv[1]; STILL=[int(v) for v in sys.argv[3].split(',')] if len(sys.argv)>3 else None
src=open(REPO).read(); a=src.index("W, H = 1080, 1920"); b=src.index("# ---- mist:"); exec(src[a:b])                         # same phone: noise pool, bloom, lens, tone curve
i=src.index("from PIL import Image"); j=src.index("CARDS = ["); exec(src[i:j])
cv2.setNumThreads(4)
from plate import PW,PH,F,CX,CY,OX,OY; from view import rot
X0,X1,Y0,Y1=int(OX)-250,int(OX)+1650,int(OY)-520,int(OY)+1780; P=np.load('plate.npz'); P={k:P[k][Y0:Y1,X0:X1] if k in('B','Off','Gl','gm') else P[k][:,Y0:Y1,X0:X1] for k in P.files}; ox,oy=OX-X0,OY-Y0
yy_=np.mgrid[:Y1-Y0,:X1-X0][0].astype('f4')-oy; near=(1-.62*np.clip((yy_-860)/800,0,1)**.8)[...,None]            # the snow at his feet is far from any lamp
for k in('B','Off'): P[k]=P[k]*(1+(near-1)*(P['gm'][...,None]))
N,FPS=300,30; OUTS=dict(far=2.2,left=3.3,mid=4.5,near=6.35)
def lamp(t):
    def dying(t0,t): return 1. if t<t0 else (0. if t>t0+.30 else [.15,.9,.05,.55,0,0][min(5,int((t-t0)/.05))])
    n=dying(OUTS['near'],t); m=dying(OUTS['mid'],t); n*=0. if 4.66<t<4.80 else 1.; m*=0. if 3.42<t<3.57 else 1.; n=max(n,.95 if 7.05<t<7.16 else 0)
    if 5.75<t<5.82 or 6.02<t<6.10: n*=.25
    return (n,m,dying(OUTS['left'],t),dying(OUTS['far'],t))
def who(t):                                                                                         # where he stands: crop x, y of his feet, distance
    return (627,606,40.) if t<3.42 else None if t<3.49 else (688,650,25.6) if t<4.62 else None if t<4.72 else (768,756,13.9) if t<6.60 else (812,905,7.85)
def figure(S=640):
    """a person in a long hooded parka, arm out, a taut dog lead going down to nothing"""
    k=S*2; w=int(k*1.5); m=np.zeros((int(k*1.95),w),'f4'); s=lambda x,y:(int(w*.40+x*k),int((1.9-y)*k)); pg=lambda *q: cv2.fillPoly(m,[np.array([s(*p) for p in q])],1.,cv2.LINE_AA); ln=lambda p,q,r: cv2.line(m,s(*p),s(*q),1.,int(r*k),cv2.LINE_AA)
    cv2.ellipse(m,s(.012,1.635),(int(.098*k),int(.142*k)),6,0,360,1.,-1,cv2.LINE_AA); pg((-.085,1.60),(-.12,1.50),(-.185,1.455),(-.235,1.38),(-.225,1.15),(-.205,1.02),(-.225,.70),(-.245,.46),(-.10,.435),(.08,.45),(.235,.47),(.215,.72),(.195,1.02),(.215,1.17),(.215,1.36),(.17,1.44),(.115,1.49),(.10,1.60))
    ln((-.205,1.37),(-.262,1.10),.098); ln((-.262,1.10),(-.238,.86),.082); ln((-.238,.84),(-.228,.77),.066); ln((.19,1.35),(.262,1.12),.098); ln((.262,1.12),(.335,.93),.080); ln((.338,.92),(.362,.86),.062)
    ln((-.085,.50),(-.092,.10),.118); ln((.085,.50),(.115,.12),.118); ln((-.095,.045),(-.135,.035),.075); ln((.118,.055),(.165,.040),.075)
    r=np.random.default_rng(4); m=G(m,k*.010); e=G(r.normal(size=m.shape).astype('f4'),k*.007); e/=e.std(); m=np.clip((m+.035*e-.5)*12+.5,0,1); ln((.365,.86),(.86,.30),.010); m=G(m,1.)
    lit=np.clip(m-np.roll(G(m,k*.006),int(k*.010),0),0,1)*m*.55; fold=cv2.GaussianBlur(r.normal(size=m.shape).astype('f4'),(0,0),sigmaX=k*.016,sigmaY=k*.10); fold/=fold.std(); return m,lit,fold,k,w*.40,1.9*k
FM,FL,FF,FK,FX,FY=figure()
def put(I,t,st):
    q=who(t)
    if q is None: return I
    x,y,d=q; ppm=F/d; z=ppm/FK; sw=.004*np.sin(t*1.3)*ppm; A=np.float32([[z,0,ox+x-FX*z+sw],[0,z,oy+y-FY*z]]); h,w=I.shape[:2]
    pre=max(.3,.42/z); wa=lambda a: cv2.warpAffine(G(a,pre),A,(w,h),flags=cv2.INTER_LINEAR); m,l,f=wa(FM),wa(FL),wa(FF); y0,y1,x0,x1=max(0,int(oy+y-2*ppm)),min(h,int(oy+y+.8*ppm)),max(0,int(ox+x-ppm)),min(w,int(ox+x+1.4*ppm)); s=np.s_[y0:y1,x0:x1]
    E=st[0]*(1.0 if d<20 else .10)+st[1]*(.8 if 20<d<30 else .12)+st[2]*(.6 if d>30 else .1); yy,xx=np.mgrid[y0:y1,x0:x1].astype('f4'); sh=np.exp(-(((xx-ox-x-.05*ppm)/(.34*ppm))**2+((yy-oy-y-.03*ppm)/(.075*ppm))**2)**.8)+.45*np.exp(-(((xx-ox-x-.04*ppm)/(.26*ppm))**2+((yy-oy-y-.30*ppm*(d<20))/(.26*ppm))**2))
    R=I[s]*(1-.62*np.clip(sh,0,1))[...,None]; haze=1-np.exp(-d/80.); c=(np.array([.020,.0175,.0165],'f4')*(.16+1.1*E)*(1+.13*np.clip(f[s],-2,2))[...,None]+l[s][...,None]*np.array([.30,.28,.26],'f4')*E)*(1-haze)+haze*np.array([.10,.09,.085],'f4')*(.15+E)
    I=I.copy(); I[s]=R*(1-m[s][...,None])+c*m[s][...,None]; return I
# ---- the hand ----
def noise(seed,f0,f1,n=24):
    r=np.random.default_rng(seed); f=np.exp(r.uniform(np.log(f0),np.log(f1),n)); p=r.uniform(0,6.283,n); a=(f/f0)**-.9; a/=np.sqrt((a**2).sum()/2); return lambda t:float((a*np.sin(6.283*f*t+p)).sum())
SL=[noise(i,.12,1.2) for i in range(3)]; FA=[noise(9+i,2.5,9.) for i in range(3)]; st_=lambda t,t0,f=1.6,z=.45:(lambda d:0. if d<=0 else 1-np.exp(-z*6.283*f*d)*(np.cos(6.283*f*np.sqrt(1-z*z)*d)+z/np.sqrt(1-z*z)*np.sin(6.283*f*np.sqrt(1-z*z)*d)))(t-t0)
def cam(t):
    fear=np.interp(t,[0,3.4,3.7,4.7,5.0,6.3,7.05,7.3,10],[.18,.22,.45,.5,.8,.75,.9,2.2,1.7]); y=.55*SL[0](t)+.10*fear*FA[0](t); p=.45*SL[1](t)+.10*fear*FA[1](t); r=.6*SL[2](t)+.10*fear*FA[2](t)+.8
    y+=3.2-1.6*st_(t,3.75); p+=-4.2+.9*st_(t,3.75); y+=.9*(st_(t,4.86,2.2)-st_(t,5.15,1.3)); p+=1.6*(st_(t,4.86,2.4)-st_(t,5.12,1.3))
    e=7.14; p+=5.5*st_(t,e,3.2,.42)-13*st_(t,e+.26,2.0,.5)+7.5*st_(t,e+.75,1.4,.55); y+=-4*st_(t,e,3.,.45)+10*st_(t,e+.30,2.,.5)-6.*st_(t,e+.85,1.3,.55); r+=-7*st_(t,e,3.2,.42)+11*st_(t,e+.30,2.1,.5)-4*st_(t,e+.8,1.5,.5)
    for s in (e+.34,e+.60,e+.86): d=t-s; p+=0 if d<0 else -1.1*np.exp(-d*9)*np.sin(d*40)
    return y,p,r
f=H/2/np.tan(np.radians(33)); K=np.array([[f,0,W/2],[0,f,H/2],[0,0,1.]]); Kp=np.array([[F,0,ox+700],[0,F,oy+500],[0,0,1.]])
def hom(t): y,p,r=cam(t); return Kp@rot(*np.radians([y,p,r]))@np.linalg.inv(K)
def shoot(I,t):
    c=np.array([[0,0,1],[W,H,1],[W/2,H/2,1]]).T; a_,b_=[(lambda q:q[:2]/q[2])(hom(t+s)@c) for s in(-.011,.011)]; n=int(np.clip(np.hypot(*(a_-b_)).max()/3,1,14)); L=0
    for q in (np.linspace(-.011,.011,n) if n>1 else [0]): L=L+cv2.warpPerspective(I,hom(t+q),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    return L/n
# ---- falling snow, in metres around the phone ----
r_=np.random.default_rng(12); NF=9000; BX=np.array([18.,9.,30.]); F0=r_.random((NF,3))*BX; VV=np.stack([.55+.35*r_.normal(size=NF),1.15+.30*r_.normal(size=NF),-.25+.25*r_.normal(size=NF)],1); PHS=r_.uniform(0,6.28,(NF,2)); SZ=np.exp(r_.normal(0,.35,NF))*.0032
LP=np.array([[-1.73,-2.35,12.1],[3.66,-2.35,12.1],[2.5,-2.35,24.3],[-3.3,-2.35,33.]])
def flakes(t,st):
    q=F0+VV*t; q[:,0]+=.10*np.sin(1.9*t+PHS[:,0]); q[:,2]+=.08*np.sin(1.5*t+PHS[:,1]); q=q%BX; q=q-[BX[0]/2,6.5,-.35]; D=.011
    y,p,r=np.radians(cam(t)); out=[]
    for s in(-D,D):
        y,p,r=np.radians(cam(t+s)); v=(q+VV*s)@rot(y,p,r); out.append(np.stack([v[:,0]/v[:,2]*f+W/2,v[:,1]/v[:,2]*f+H/2],1))
    z=q[:,2]; E=.05*(1.-.4*0)+sum(k*3.2/(((q-l)**2).sum(1)+.6) for k,l in zip((st[0],st[0],st[1],st[2]),LP)); L=[np.zeros((H//2,W//2),'f4') for _ in range(3)]
    a_,b_=out; ok=(a_[:,0]>-60)&(a_[:,0]<W+60)&(a_[:,1]>-60)&(a_[:,1]<H+60)
    for i in np.nonzero(ok)[0]:
        px=SZ[i]*2*f/z[i]; co=f*.0016*abs(1/z[i]-1/9.); w=np.hypot(px,co); ln=np.hypot(*(a_[i]-b_[i])); c=0 if w<2.2 else 1 if w<9 else 2; op=min(1.,(px*px+.05)/((w*w+.6)*(1+ln/max(w,1.2)))); 
        cv2.line(L[c],tuple(int(v*8) for v in a_[i]/2),tuple(int(v*8) for v in b_[i]/2),float(op*E[i]*.95),max(1,int(round(w/2))),cv2.LINE_AA,3) if z[i]>.5 else None
    return cv2.resize(L[0]+G(L[1],.9)+G(L[2],2.6),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*np.array([1.04,1.,.96],'f4')
HOOK=card("The bridge lights are going out.|One by one.",(255,255,255),54,520)
pipe=None if STILL else subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','medium','-b:v','11M','-maxrate','15M','-bufsize','15M','-g','30','-bf','0','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
B,Off,Wt,Gl,GW=[P[k] for k in('B','Off','W','Gl','GW')]; cache=(None,None); prevL=None; ev=None; T0=time.time()
for n in (STILL or range(N)):
    t=n/FPS; st=lamp(t)
    if cache[0]!=st: s_=np.array(st,'f4'); cache=(st,Off+(B-Off)*np.tensordot(s_,Wt,1)[...,None]+Gl*np.tensordot(s_,GW,1)[...,None])
    L=shoot(put(cache[1],t,st),t)*.55; L=L*.965+flakes(t,st)*.55; L=np.maximum(L,0); L=L+np.minimum(np.maximum(L-1.2,0),6)*0
    q=t-7.45; fz=.9*np.exp(-(q/.12)**2)
    if fz>.05: L=G(L,.4+3.2*fz)
    lum=L@np.array([.07,.72,.21],'f4'); m=np.exp(np.log(np.minimum(lum,2)+1e-3).mean()); tgt=np.clip(np.log(.105/m),-.6,2.2); ev=tgt if (ev is None or STILL) else ev+(tgt-ev)*.05
    L=L*np.exp(ev*.55)*np.array([1.03,1.,.97],'f4'); L=(L+bloom(L))*VIG+.0004
    sh=np.sqrt(L*.0011+5e-6)*np.exp(max(0,ev)*.22); last,nz=pick(POOL,last); nz=.55*nz.mean(-1,keepdims=True)*1.5+.45*nz; L=L+sh*nz*.75
    if prevL is not None and not STILL: d=G(np.abs(L-prevL).mean(-1),2.5)/(G(L.mean(-1),2.5)+.01); w=(.34*np.exp(-(d/.16)**2))[...,None]; L=L*(1-w)+prevL*w
    prevL=L; I=curve(L).astype('f4'); Y=I@np.array([.114,.587,.299],'f4'); C=I-Y[...,None]; C=G(cv2.resize(C,(W//2,H//2),interpolation=cv2.INTER_AREA),2.); C=cv2.resize(C+.0055*pick(BLOT)[1]*np.clip(1.1-2.2*cv2.resize(Y,(W//2,H//2)),0,1)[...,None],(W,H))
    base=cv2.bilateralFilter(Y,5,.045,2.2); Y=.5*base+.5*Y; Y=Y+.28*(Y-G(Y,1.3)); Y=Y+.40*Y*(1-np.clip(Y,0,1))*(Y-.40); Y=np.maximum(Y-.028,0)/.972; I=Y[...,None]+C*1.25; I=I+pick(FINE)[1]*.010*np.clip(1.25-Y,.25,1)[...,None]; I=np.clip(I,0,1)*255
    if t<3.0: al,dk,col=HOOK; k=min(1,(3.0-t)/.12); I=I*(1-dk*k); I=I*(1-al*k)+col*al*k*.97
    u=(I+.5).clip(0,255).astype('u1')
    if STILL: os.makedirs(OUT,exist_ok=True); cv2.imwrite(f'{OUT}/{n:04d}.jpg',u,[1,90])
    else: pipe.stdin.write(u.tobytes())
if pipe: pipe.stdin.close(); pipe.wait()
print('seconds per frame',round((time.time()-T0)/len(STILL or range(N)),2))
