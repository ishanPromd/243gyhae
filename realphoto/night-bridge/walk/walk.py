"""Walking test: a camera that really walks into the photo. python walk.py OUT.mp4 FIRST LAST | OUTDIR --frames a,b     (place.pkl, man/NNNN.npz)"""
import sys,os,subprocess,time,cv2,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import wmotion as M; from world import *
POST=os.environ.get('POST',os.path.join(HERE,'../../blender/vacuum-3am/post.py')); D=os.environ.get('DATA','.'); OUT=sys.argv[1]; STILL=[int(v) for v in sys.argv[3].split(',')] if '--frames' in sys.argv else None
_G=G; src=open(POST).read(); a=src.index("W, H = 1080, 1920"); b=src.index("# ---- mist:"); exec(src[a:b]); cv2.setNumThreads(int(os.environ.get('TH','2')))
FIRST,LAST=(0,M.N) if STILL else (int(sys.argv[2]),int(sys.argv[3])); PL=place(D,os.environ.get('PANO','pano/night_bridge_8k.png')); f0=H/2/np.tan(np.radians(33))
RT=lambda t: rot(*np.radians(M.look(t))); C_=lambda t: cam(M.pos(t)); Km=lambda f: np.array([[f,0,W/2],[0,f,H/2],[0,0,1.]])
def foot_light(x,z,k):
    p=Kp@np.array([x,ground_y(z),z]); u,v=int(p[0]/p[2]),int(p[1]/p[2]); l='ground' if z<12.1 else 'deck'; b=PL.BOX[l]; u-=b[0]+OX; v-=b[2]+OY; a=PL.basis[k][l][max(0,v-2):v+3,max(0,u-8):u+9].astype('f4'); return a[...,:3].mean((0,1))/max(a[...,3].mean() if k==0 else PL.basis[0][l][max(0,v-2):v+3,max(0,u-8):u+9,3].astype('f4').mean(),.05)
def someone(n,t,st):
    p=f'{D}/man/{n:04d}.npz'
    if M.man(t) is None or t<M.LEFT+.16 or M.BACK-.1<t<M.BACK or not os.path.exists(p): return None
    d=np.load(p); z=float(d['z']); C=C_(t); ray=RT(t)@np.linalg.inv(Km(f0*M.zoom(t)))@np.array([*d['foot'],1.]); x=C[0]+ray[0]/ray[2]*(z-C[2]); amb=foot_light(x,z,0); Ls=amb.copy(); num=np.zeros(d['a'].shape+(3,),'f4')+amb; man=np.zeros_like(num)+amb*.10
    for k in range(3):
        if st[k]>0 and f'm{k}' in d.files: L=foot_light(x,z,k+1)*st[k]; Ls=Ls+L; num+=L*d[f's{k}'].astype('f4')[...,None]; man+=d[f'm{k}']*(L.mean()/max(float(d[f'n{k}']),1e-9))
    shade=num/np.maximum(Ls,1e-6); shade=1-(1-shade)*.86; h=1-np.exp(-(z-C[2])/110.); man=man*(1-h)+h*np.array([.095,.085,.08],'f4')*(.10+.6*max(st[:2])); a=d['a'].astype('f4')[...,None]; x0,y0=d['box']; hh,ww=a.shape[:2]
    yy,xx=np.mgrid[:hh,:ww]; e=np.minimum(np.minimum(xx,ww-1-xx)/(.12*ww),(hh-1-yy)/(.10*hh)).clip(0,1)[...,None]; shade=1-(1-shade)*e
    def paint(I): s=np.s_[y0:y0+hh,x0:x0+ww]; I=I.copy(); I[s]=I[s]*shade*(1-a)+man*a; return I
    return dict(paint=paint,front=z<10.9)
def frame(n,t,st):
    f=f0*M.zoom(t); R=RT(t); I=PL.view(st,C_(t),R,f,W,H,someone(n,t,st)); K=Km(f); c=np.array([[0,0,1],[W,H,1],[W/2,H/2,1]]).T; hs=lambda s: K@R.T@RT(t+s)@np.linalg.inv(K); a_,b_=[(lambda q:q[:2]/q[2])(hs(s)@c) for s in(-.010,.010)]; m=int(np.clip(np.hypot(*(a_-b_)).max()/3,1,12))
    return I if m<2 else sum(cv2.warpPerspective(I,hs(s),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE) for s in np.linspace(-.010,.010,m))/m
# ---- falling snow, standing in the world: he walks through it ----
r_=np.random.default_rng(12); NF=9000; BX=np.array([18.,9.,30.]); F0=r_.random((NF,3))*BX; VV=np.stack([.55+.35*r_.normal(size=NF),1.15+.30*r_.normal(size=NF),-.25+.25*r_.normal(size=NF)],1); PHS=r_.uniform(0,6.28,(NF,2)); SZ=np.exp(r_.normal(0,.35,NF))*.0032; LP=np.array([[-1.73,-2.35,12.1],[3.66,-2.35,12.1],[2.5,-2.35,24.3],[-3.3,-2.35,33.]])
def flakes(t,st):
    q=F0+VV*t; q[:,0]+=.10*np.sin(1.9*t+PHS[:,0]); q[:,2]+=.08*np.sin(1.5*t+PHS[:,1]); C=C_(t); q=(q-C)%BX-[BX[0]/2,6.5,-.35]; DD=.010; out=[]; vc=(C_(t+DD)-C_(t-DD))/(2*DD); f=f0*M.zoom(t)
    for s in(-DD,DD): v=(q+(VV-vc)*s)@RT(t+s); out.append(np.stack([v[:,0]/v[:,2]*f+W/2,v[:,1]/v[:,2]*f+H/2],1)); vz=v[:,2]
    E=.05+sum(k*3.2/(((q+C-l)**2).sum(1)+.6) for k,l in zip((st[0],st[0],st[1],st[2]),LP)); L=[np.zeros((H//2,W//2),'f4') for _ in range(3)]; a_,b_=out; ok=(vz>.5)&(a_[:,0]>-60)&(a_[:,0]<W+60)&(a_[:,1]>-60)&(a_[:,1]<H+60)
    for i in np.nonzero(ok)[0]:
        px=SZ[i]*2*f/vz[i]; co=f*.0016*abs(1/vz[i]-1/9.); w=np.hypot(px,co); ln=np.hypot(*(a_[i]-b_[i])); c=0 if w<2.2 else 1 if w<9 else 2; op=min(1.,(px*px+.05)/((w*w+.6)*(1+ln/max(w,1.2)))); cv2.line(L[c],tuple(int(v*8) for v in a_[i]/2),tuple(int(v*8) for v in b_[i]/2),float(op*E[i]*1.5),max(1,int(round(w/2))),cv2.LINE_AA,3)
    return cv2.resize(L[0]+G(L[1],.9)+G(L[2],2.6),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*np.array([1.04,1.,.96],'f4')
def zoomed(z,k):
    """noise grows with the digital zoom"""
    if k<1.08: return z
    h,w=int(H/k),int(W/k); q=cv2.resize(z[:h,:w],(W,H),interpolation=cv2.INTER_CUBIC); return q if q.ndim==z.ndim else q[...,None]
pipe=None if STILL else subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','9','-g','30','-bf','0','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
prevL=None; ev=None; T0=time.time(); WARM=0 if STILL or FIRST==0 else 32
for n in (STILL or range(FIRST-WARM,LAST)):
    t=n/M.FPS
    if t>=M.END: u=np.zeros((H,W,3),'u1')
    else:
        st=M.lamp(t); z=M.zoom(t); L=frame(n,t,st)*.55; L=L*.965+flakes(t,st)*.55; L=np.maximum(L,0)
        fz=.8*np.exp(-((t-7.95)/.13)**2)+.45*np.exp(-((t-8.35)/.09)**2)+.9*np.exp(-((t-9.80)/.16)**2)+.45*np.exp(-((t-5.45)/.12)**2)+.16*(z-1)
        if fz>.05: L=G(L,.35+3.0*fz)
        lum=L@np.array([.07,.72,.21],'f4'); m=np.exp(np.log(np.minimum(lum,2)+1e-3).mean()); tgt=np.clip(np.log(.105/m),-.6,2.2); ev=tgt if (ev is None or STILL) else ev+(tgt-ev)*.05
        L=L*np.exp(ev)*np.array([1.03,1.,.97],'f4'); L=(L+bloom(L))*VIG+.0004; sh=np.sqrt(L*.0011+5e-6)*np.exp(max(0,ev)*.40); last,nz=pick(POOL,last); nz=zoomed(nz,z); nz=.55*nz.mean(-1,keepdims=True)*1.5+.45*nz; L=L+sh*nz*.75
        if prevL is not None and not STILL: d=G(np.abs(L-prevL).mean(-1),2.5)/(G(L.mean(-1),2.5)+.01); w=(.34*np.exp(-(d/.16)**2))[...,None]; L=L*(1-w)+prevL*w
        prevL=L; I=curve(L).astype('f4'); Y=I@np.array([.114,.587,.299],'f4'); C=I-Y[...,None]; C=G(cv2.resize(C,(W//2,H//2),interpolation=cv2.INTER_AREA),2.); C=cv2.resize(C+.0055*pick(BLOT)[1]*np.clip(1.1-2.2*cv2.resize(Y,(W//2,H//2)),0,1)[...,None],(W,H))
        base=cv2.bilateralFilter(Y,5,.045,2.2); Y=.5*base+.5*Y; Y=Y+.28*(Y-G(Y,1.3)); Y=Y+.40*Y*(1-np.clip(Y,0,1))*(Y-.40); Y=np.maximum(Y-.028,0)/.972; I=Y[...,None]+C*1.25; I=I+pick(FINE)[1]*.010*np.clip(1.25-Y,.25,1)[...,None]; u=(np.clip(I,0,1)*255+.5).astype('u1')
    if STILL: os.makedirs(OUT,exist_ok=True); cv2.imwrite(f'{OUT}/{n:04d}.jpg',u,[1,90])
    elif n>=FIRST: pipe.stdin.write(u.tobytes())
if pipe: pipe.stdin.close(); pipe.wait()
print('seconds per frame',round((time.time()-T0)/len(STILL or range(FIRST-WARM,LAST)),2))
