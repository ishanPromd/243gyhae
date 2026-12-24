"""Picture of "He only moves when the lights go out". Everything you see is one real 360 degree night photo, falling snow and an outline.
python dark.py OUT.mp4 FIRST LAST | OUTDIR --frames a,b        (p2/place.pkl or p2/plate.npz, the panorama)"""
import sys,os,subprocess,time,cv2,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import dmotion as M,shape; from place2 import *; from view import rot
POST=os.environ.get('POST',os.path.join(HERE,'../../../blender/vacuum-3am/post.py')); D=os.environ.get('DATA','p2'); PANO=os.environ.get('PANO','night_bridge_8k.png'); OUT=sys.argv[1]; STILL=[int(v) for v in sys.argv[3].split(',')] if '--frames' in sys.argv else None
src=open(POST).read(); a=src.index("W, H = 1080, 1920"); b=src.index("# ---- mist:"); exec(src[a:b]); i=src.index("from PIL import Image"); j=src.index("CARDS = ["); exec(src[i:j]); cv2.setNumThreads(int(os.environ.get('TH','2')))
FIRST,LAST=(0,M.N) if STILL else (int(sys.argv[2]),int(sys.argv[3])); PL=place(D,PANO); f0=H/2/np.tan(np.radians(33)); e3=np.array([0,0,1.])
RT=lambda t: rot(*np.radians(M.look(t))); C_=lambda t: cam(M.pos(t)); Km=lambda f: np.array([[f,0,W/2],[0,f,H/2],[0,0,1.]]); SHUT=.0145; ROLL=.020
P8=cv2.imread(PANO); LUT=((np.arange(256)/255.)**2.2).astype('f4'); s_=cv2.resize(P8,(2048,1024),interpolation=cv2.INTER_AREA); s_=LUT[s_].mean(-1); s_=np.hstack([s_[:,-200:],s_,s_[:,:200]]); LOC=cv2.GaussianBlur(s_,(0,0),14)[:,200:-200]   # brightness of the neighbourhood: what is left is the snow itself
AX=rot(*np.radians([36,3,0]))                                                                             # axis of the plate inside the panorama
# ---- he: a hole in the light ----
SHP={}; NG_,HG_=NG,HG
def shp(a):
    if a not in SHP: m=shape.outline(a); SHP[a]=(m,shape.rim(m))
    return SHP[a]
T2M=np.array([[1/shape.PPM,0,-shape.TW/2/shape.PPM],[0,-1/shape.PPM,(shape.TH)/shape.PPM-.08],[0,0,1.]])
LAMP=dict(near=[(-1.73,-2.35,12.1),(3.66,-2.35,12.1)],mid=[(2.5,-2.35,24.3)],left=[(-3.3,-2.2,36.)],far=[(-4.6,-2.0,62.)])
def person(n,t,st):
    q=M.him(t)
    if q is None: return None
    x,z,tilt=q; m,rm=shp(tilt); F0=np.array([x,ground_y(z),z]); C=C_(t); n_,h_=(NG,HG) if z<12.1 else (ND,HD); P=Km(f0*M.zoom(t))@RT(t).T; br=np.sin(t*2*np.pi/3.6)
    def bill(d): r=np.cross(UP,d); r/=np.linalg.norm(r); r=r*np.sign(r[0]) if abs(r[0])>1e-6 else r; return np.stack([r*(1+.004*br),UP*(1+.0025*br),F0],1)
    A=bill(C-F0); Hf=P@(A-np.outer(C,e3))@T2M; wp=lambda im,Hm: cv2.warpPerspective(im,Hm,(W,H),flags=cv2.INTER_LINEAR)
    ppm=f0*M.zoom(t)/(z-C[2]); pre=max(.5,.45*shape.PPM/ppm)
    def paint(I):
        a=np.clip(G(wp(G(m,pre),Hf),1.0+.25*(M.zoom(t)-1)),0,1)[...,None]; ry=G(wp(G(rm,pre),Hf),.9)[...,None]; sh=np.ones((H,W),'f4')
        for name,k in (('near',st[0]),('mid',st[1]),('left',st[2]),('far',st[3])):
            w=dict(near=.40 if z<20 else .10,mid=.72 if z>20 else .15,left=.5 if z>26 else 0,far=.35 if z>26 else 0)[name]*k
            if w<.02: continue
            for l in LAMP[name]:
                l=np.array(l); d=l-F0; d=d-UP*(d@UP); B=bill(d); nl=n_@l; Hs=P@(np.outer(l-C,n_@B-nl*e3)+(B-np.outer(l,e3))*(h_-nl))@T2M; s=wp(G(m,max(pre,5.)),Hs); far_=np.clip(G(s,2.2+.010*ppm),0,1); sh*=1-w*far_
        u,v=(lambda p:(int(p[0]/p[2]),int(p[1]/p[2])))(P@(F0-C)); yy,xx=np.mgrid[:H,:W].astype('f4'); sh*=1-.55*np.exp(-(((xx-u)/(.24*ppm))**2+((yy-v-.01*ppm)/(.035*ppm))**2)); I=I*sh[...,None]
        c=I[np.clip(v-4,0,H-1):np.clip(v+int(.12*ppm)+6,1,H),np.clip(u-int(.8*ppm),0,W-1):np.clip(u+int(.8*ppm),1,W)]; b=np.percentile(c,75,axis=(0,1)) if c.size else np.zeros(3); haze=1-np.exp(-(z-C[2])/95.)
        I=I*(1-a)+a*b*(.022+.28*haze)+a*ry*b*.10
        k=(t*1/3.6)%1.; mo=P@(F0+UP*1.66-C); mu,mv=mo[0]/mo[2],mo[1]/mo[2]                                                        # breath: he is alive
        if k<.55 and max(st[:2])>0: e=np.sin(np.pi*k/.55)**1.5*np.exp(-k*2.2); g=sum(w_*np.exp(-(((xx-mu-ppm*(ox+.16*k))/(sx*ppm*(.5+1.6*k)))**2+((yy-mv+ppm*(oy+.22*k))/(sx*ppm*(.42+1.2*k)))**2)) for ox,oy,sx,w_ in((.05,-.02,.10,1.),(.13,.04,.08,.7),(-.02,.07,.09,.6))); I=I+(g*e*.20)[...,None]*b
        return I
    return dict(paint=paint,front=z<10.9,z=z)
# ---- the torch: brightest close by, almost no shadows because it sits next to the lens ----
def beam(r2,c): return 8.6*(.03+.97*np.exp(-((1-c)/.055)**1.0))/(r2+.12)/(1+r2/26.)
def pano_rays(R,C,f,w,h,tor,amb):
    v,u=np.mgrid[:h,:w].astype('f4'); k=W/w; d=np.stack([((u+.5)*k-W/2)/f,((v+.5)*k-H/2)/f,np.ones_like(u)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); cs=d[...,2].copy(); D_=(d@(AX@R).T).astype('f4'); Cp=AX@C; s=np.where(D_[...,1]>.02,(HG-Cp[1])/np.maximum(D_[...,1],.02),60.); X=Cp+D_*s[...,None]; g=np.clip((26-s)/14,0,1)*(D_[...,1]>.02); L_=X/np.linalg.norm(X,axis=-1,keepdims=True); q=D_*(1-g[...,None])+L_*g[...,None]; q/=np.linalg.norm(q,axis=-1,keepdims=True)
    lon=np.arctan2(q[...,0],q[...,2]); lat=np.arcsin(np.clip(q[...,1],-1,1)); mp=lambda a:(((lon/(2*np.pi)+.5)*a.shape[1]-.5).astype('f4'),((lat/np.pi+.5)*a.shape[0]-.5).astype('f4')); I=LUT[cv2.remap(P8,*mp(P8),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)]; loc=cv2.remap(LOC,*mp(LOC),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
    al=np.clip(I.mean(-1)/np.maximum(loc,.01),.25,1.8)**1.25; r2=(s*s).astype('f4'); E=beam(r2,cs)*np.clip((HG-Cp[1])/np.maximum(s,.3),.05,1)**.75*(s<40); snow=(.80*al*E*g)[...,None]*np.array([1.05,1.,.95],'f4'); thing=(.30*al*beam(np.full_like(r2,170.),cs)*(1-g))[...,None]*(D_[...,1]>-.35)[...,None]
    return I,snow*tor,thing*tor,g
def flash_ground(t,f): R,C=RT(t),C_(t); I,sn,th,g=pano_rays(R,C,f,W//2,H//2,M.torch(t),0); return cv2.resize(sn,(W,H),interpolation=cv2.INTER_CUBIC)
def turned(t):
    """looking away from the bridge: straight from the panorama, with him in the way"""
    f=f0; n_=12; out=0; az,ds=np.radians(M.BEHIND[0]),M.BEHIND[1]; m,rm=shp(9.); w,h=W//2,H//2; r=np.random.default_rng(int(t*30))
    for s in np.linspace(-.0165,.0165,n_):
        R,C=RT(t+s),C_(t+s); I,sn,th,g=pano_rays(R,C,f,w,h,1.,0); I=np.minimum(I,.42)*np.array([1.0,.78,.66],'f4'); I=I*.45+I.mean(-1,keepdims=True)*.55*np.array([1.06,1.,.98],'f4'); yw=M.look(t)[0]; up_=float(M.ss(yw,18,86)); I=I*.20*(.10+.90*up_)*(1-.75*g[...,None])+sn*(1-.45*up_)+th*.5
        F0=cam(M.pos(t+s))+np.array([np.sin(az)*ds,0,np.cos(az)*ds]); F0[1]=1.62; P=np.diag([.5,.5,1])@Km(f)@R.T; dd=C-F0; rr=np.cross(UP,dd); rr/=np.linalg.norm(rr); A=np.stack([rr,UP,F0],1); Hf=P@(A-np.outer(C,e3))@T2M
        ctr=P@(F0+UP*1.5-C)
        if ctr[2]>.15: a_=cv2.warpPerspective(m,Hf,(w,h),flags=cv2.INTER_LINEAR)[...,None]; q_=cv2.warpPerspective(rm,Hf,(w,h),flags=cv2.INTER_LINEAR)[...,None]; I=I*(1-a_)+a_*np.array([.0016,.0015,.0014],'f4')*(1+5.*q_)
        out=out+I/n_
    d=t-M.TURN; return cv2.resize(G(out,max(1.2,6.5-9*abs(d-.40))),(W,H),interpolation=cv2.INTER_CUBIC)
def frame(n,t,st,tor):
    f=f0*M.zoom(t); K=Km(f); R=RT(t); yaw=M.look(t)[0]
    if yaw>21: return turned(t)
    I=PL.view(tuple(st)+((tor,) if tor>0 else ()),C_(t),R,f,W,H,person(n,t,st))
    if tor>0: I=I*(1-.80*tor)+flash_ground(t,f)
    c=np.array([[0,0,1],[W,H,1],[W/2,H/2,1]]).T; hs=lambda s: K@R.T@RT(t+s)@np.linalg.inv(K); a_,b_=[(lambda q:q[:2]/q[2])(hs(s)@c) for s in(-SHUT,SHUT)]; vu,vv=(b_-a_)[:,2]/(2*SHUT); m=int(np.clip(np.hypot(*(a_-b_)).max()/3,1,14)); RS=np.array([[1,vu*ROLL/H,-vu*ROLL/2],[0,1+vv*ROLL/H,-vv*ROLL/2],[0,0,1]])
    return sum(cv2.warpPerspective(I,RS@hs(s),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE) for s in (np.linspace(-SHUT,SHUT,m) if m>1 else [0.]))/m
# ---- falling snow, standing in the world ----
r_=np.random.default_rng(12); NF=7000; BX=np.array([18.,9.,26.]); FL0=r_.random((NF,3))*BX; VV=np.stack([.40+.30*r_.normal(size=NF),.95+.28*r_.normal(size=NF),-.22+.22*r_.normal(size=NF)],1); PHS=r_.uniform(0,6.28,(NF,3)); SZ=np.exp(r_.normal(0,.45,NF))*.0024; GL=np.exp(r_.normal(-.25,.75,NF)); LP=np.array([[-1.73,-2.35,12.1],[3.66,-2.35,12.1],[2.5,-2.35,24.3],[-3.3,-2.35,36.]])
def flakes(t,st,tor):
    q=FL0+VV*t; q[:,0]+=.12*np.sin(1.9*t+PHS[:,0])+.03*np.sin(5.1*t+PHS[:,2]); q[:,2]+=.09*np.sin(1.5*t+PHS[:,1]); C=C_(t); R0=RT(t); mid=C+R0@np.array([0,0,10.]); q=(q-mid)%BX-BX/2+R0@np.array([0,0,10.]); q[:,1]=(FL0[:,1]+VV[:,1]*t-C[1])%BX[1]-6.8; vc=(C_(t+SHUT)-C_(t-SHUT))/(2*SHUT); f=f0*M.zoom(t); out=[]
    for s in(-SHUT,SHUT): v=(q+(VV-vc)*s)@RT(t+s); vz=v[:,2]; zz=np.maximum(vz,.05); out.append(np.stack([v[:,0]/zz*f+W/2,v[:,1]/zz*f+H/2],1))
    r2=(q**2).sum(1); cs=(q@R0[:,2])/np.sqrt(r2); fade=np.clip((15-vz)/6,0,1); E=(.012+sum(k*2.4/(((q+C-l)**2).sum(1)+.5) for k,l in zip((st[0],st[0],st[1],st[2]),LP)))*fade+tor*np.minimum(beam(r2,cs)*2.6,9.)
    L=[np.zeros((H//2,W//2),'f4') for _ in range(4)]; a_,b_=out; ok=(vz>.28)&(a_[:,0]>-80)&(a_[:,0]<W+80)&(a_[:,1]>-80)&(a_[:,1]<H+80)&(E>.01); tw=GL*(.75+.45*np.sin(9*t+PHS[:,2]*3))
    for i in np.nonzero(ok)[0]:
        px=SZ[i]*2*f/vz[i]; co=f*.0036*abs(1/vz[i]-1/7.); w=np.hypot(px,co); ln=np.hypot(*(a_[i]-b_[i])); c=0 if w<1.8 else 1 if w<5 else 2 if w<12 else 3; op=min(1.,(px*px+.04)/((w*w+.5)*(1+ln/max(w,1.2)))); cv2.line(L[c],tuple(int(v*8) for v in a_[i]/2),tuple(int(v*8) for v in b_[i]/2),float(op*E[i]*tw[i]*1.5),max(1,int(round(w/2))),cv2.LINE_AA,3)
    return cv2.resize(G(L[0],.55)+G(L[1],1.0)+G(L[2],1.9)+G(L[3],3.2),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*np.array([1.05,1.,.95],'f4')
def fog(seed):
    r=np.random.default_rng(seed); a=sum(cv2.resize(r.normal(size=(k*2,k)).astype('f4'),(W//4,H//4),interpolation=cv2.INTER_CUBIC)/k**.8 for k in(3,6,12,24)); return (a-a.min())/(a.max()-a.min())
FOG=[fog(s) for s in range(3)]; EXH=((12.95,.0),(15.95,1.),(16.80,.8))
def own_breath(t,st,tor):
    """his own breath drifting through the torch light"""
    o=np.zeros((H//4,W//4),'f4'); yy_,xx_=np.mgrid[:H//4,:W//4].astype('f4'); yy_/=H/4; xx_/=W/4
    for i,(a,k) in enumerate(EXH):
        d=t-a
        if 0<d<1.5 and k*tor>0: g=np.exp(-(((xx_-.47-.10*d)/(.16+.34*d))**2+((yy_-.98+.34*d)/(.12+.26*d))**2)); o+=k*tor*g*np.clip(np.roll(FOG[i%3],int(-90*d),0)*1.15-.12,0,1)*np.sin(np.pi*min(1,d/1.5))**.8*.020
    return cv2.resize(G(o,3.),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*np.array([1.05,1.,.96],'f4')
def zoomed(z,k):
    if k<1.08: return z
    h,w=int(H/k),int(W/k); q=cv2.resize(z[:h,:w],(W,H),interpolation=cv2.INTER_CUBIC); return q if q.ndim==z.ndim else q[...,None]
CARD=card(M.HOOK[2],(255,255,255),54,455)
def write(u,t):
    a,b,_=M.HOOK
    if not a<=t<b: return u
    al,dk,col=CARD; k=min(1,(b-t)/.12); x=u.astype('f4'); x=x*(1-dk*k); x=x*(1-al*k)+col*al*k*.97; return x.clip(0,255).astype('u1')
pipe=None if STILL else subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','9','-g','30','-bf','0','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
EVT=np.array([(0,.10),(M.FAR,.08),(M.LEFT+.3,.06),(M.LEFT+1.5,.10),(M.B1[0],.12),(M.B1[1],.10),(M.B1[1]+.5,.04),(M.MID,.05),(M.MID+.3,.12),(10.6,.42),(12.2,.62),(M.B2[1][1],.42),(M.NEAR,.14),(M.NEAR+.3,.4),(15.4,1.35),(M.TORCH+.02,2.35),(M.TORCH+.5,1.95),(M.TURN,1.95),(M.TURN+.3,1.75),(20,1.75)])     # exposure the phone chooses, late as always
prevL=None; T0=time.time(); WARM=0 if STILL or FIRST==0 else 8
for n in (STILL or range(FIRST-WARM,LAST)):
    t=n/M.FPS
    if t>=M.END: u=np.zeros((H,W,3),'u1')
    else:
        st=M.lamp(t); tor=M.torch(t); z=M.zoom(t); L=frame(n,t,st,tor)*.55; L=L*.98+(flakes(t,st,tor)+own_breath(t,st,tor))*.55; L=np.maximum(L,0).astype('f4')
        q=lambda a,w,k: k*np.exp(-((t-a)/w)**2); fz=q(5.75,.12,.5)+q(6.25,.09,.8)+q(7.50,.12,.7)+q(9.75,.15,.7)+q(13.22,.10,.8)+q(13.55,.08,.5)+q(15.80,.16,1.1)+q(16.15,.09,.5)+.14*(z-1)
        if fz>.05: L=G(L,.35+3.0*fz)
        ev=float(np.interp(t,EVT[:,0],EVT[:,1])); L=L*np.exp(ev)*np.array([1.05,1.,.94],'f4'); L=(L+bloom(L))*VIG+.0004
        sh=np.sqrt(L*.0011+6e-6)*np.exp(max(0,ev-.25)*.50); last,nz=pick(POOL,last); nz=zoomed(nz,z); nz=.55*nz.mean(-1,keepdims=True)*1.5+.45*nz; L=L+sh*nz*.80
        if prevL is not None and not STILL: d=G(np.abs(L-prevL).mean(-1),2.5)/(G(L.mean(-1),2.5)+.01); w=(.36*np.exp(-(d/.16)**2))[...,None]; L=L*(1-w)+prevL*w
        prevL=L; I=curve(L).astype('f4'); Y=I@np.array([.114,.587,.299],'f4'); C=I-Y[...,None]; C=G(cv2.resize(C,(W//2,H//2),interpolation=cv2.INTER_AREA),2.2); C=cv2.resize(C+.0060*pick(BLOT)[1]*np.clip(1.1-2.2*cv2.resize(Y,(W//2,H//2)),0,1)[...,None],(W,H))
        base=cv2.bilateralFilter(Y,5,.045,2.2); Y=.62*base+.38*Y; Y=Y+.20*(Y-G(Y,1.4)); Y=Y+.45*Y*(1-np.clip(Y,0,1))*(Y-.42); Y=np.maximum(Y-.030,0)/.970; I=Y[...,None]+C*1.05*np.clip(Y*7,.3,1)[...,None]; I=I+pick(FINE)[1]*.010*np.clip(1.25-Y,.25,1)[...,None]; u=write((np.clip(I,0,1)*255+.5).astype('u1'),t)
    if STILL: os.makedirs(OUT,exist_ok=True); cv2.imwrite(f'{OUT}/{n:04d}.jpg',u,[1,91])
    elif n>=FIRST: pipe.stdin.write(u.tobytes())
if pipe: pipe.stdin.close(); pipe.wait()
print('seconds per frame',round((time.time()-T0)/len(STILL or range(FIRST-WARM,LAST)),2))
