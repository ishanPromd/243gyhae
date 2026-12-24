"""Photo of the bridge + path-traced close-ups + falling snow + breath -> phone footage. python film.py OUT.mp4 FIRST LAST | OUTDIR --frames a,b,c     (needs plate.npz, far.npz, near/NNNN.npy)"""
import sys,os,subprocess,time,cv2,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import bmotion as M
POST=os.environ.get('POST',os.path.join(HERE,'../../blender/vacuum-3am/post.py')); D=os.environ.get('DATA','.'); OUT=sys.argv[1]; STILL=[int(v) for v in sys.argv[3].split(',')] if '--frames' in sys.argv else None
src=open(POST).read(); a=src.index("W, H = 1080, 1920"); b=src.index("# ---- mist:"); exec(src[a:b])                         # same phone: noise pool, bloom, lens, tone curve
i=src.index("from PIL import Image"); j=src.index("CARDS = ["); exec(src[i:j]); cv2.setNumThreads(int(os.environ.get('TH','4')))
from view import rot
PW,PH,F=2400,3600,1539.; OX,OY=PW/2-700,PH/2-500; X0,X1,Y0,Y1=int(OX)-250,int(OX)+1650,int(OY)-720,PH-4; ox,oy=OX-X0,OY-Y0
FIRST,LAST=(0,M.NT) if STILL else (int(sys.argv[2]),int(sys.argv[3])); needplate=True
P=np.load(f'{D}/plate.npz'); P={k:P[k][Y0:Y1,X0:X1] if k in('B','Off','Gl','gm') else P[k][:,Y0:Y1,X0:X1] for k in P.files}
yy_=np.mgrid[:Y1-Y0,:X1-X0][0].astype('f4')-oy; near_=(1-.62*np.clip((yy_-860)/800,0,1)**.8)[...,None]                  # the snow at his feet is far from any lamp
for k in('B','Off'): P[k]=P[k]*(1+(near_-1)*(P['gm'][...,None]))
B,Off,Wt,Gl,GW=[P[k] for k in('B','Off','W','Gl','GW')]; Q=np.load(f'{D}/far.npz'); Q={k:Q[k] for k in Q.files}
def put(I,t,st):
    q=M.who(t)
    if q is None: return I
    i={25.6:0,13.9:1,7.85:2}[q[2]]; x0,y0=Q[f'o{i}']-[X0,Y0]; a=Q[f'a{i}']; h,w=a.shape; sy,sx=max(0,-y0),max(0,-x0); s=np.s_[y0+sy:min(I.shape[0],y0+h),x0+sx:min(I.shape[1],x0+w)]; c=np.s_[sy:sy+s[0].stop-s[0].start,sx:sx+s[1].stop-s[1].start]
    dx=.35*np.sin(t*1.3)*(F/q[2])*.008; sh=lambda z:cv2.warpAffine(z,np.float32([[1,0,dx],[0,1,0]]),(w,h),borderMode=cv2.BORDER_REPLICATE); l=np.array(st[:3],'f4'); g=Q[f'g{i}']; haze=1-np.exp(-q[2]/80.)
    wg=np.array([M_.mean() for M_ in Q[f'm{i}']],'f4')*l+1e-5; shd=.24+.76*sh((Q[f's{i}']*wg[:,None,None]).sum(0)/wg.sum())[c]; yy,xx=np.mgrid[c]; e_=np.minimum(np.minimum(xx,w-1-xx)/(.10*w),(h-1-yy)/(.22*h)).clip(0,1); shd=1-(1-shd)*e_*e_*(3-2*e_); man=sh((Q[f'm{i}']*l[:,None,None,None]).sum(0))[c]; al=sh(a)[c][...,None]
    man=man*(1-haze)+g*(.22+haze*.6)+haze*np.array([.10,.09,.085],'f4')*.35*l.max(); gm=P['gm'][s][...,None]; I=I.copy(); I[s]=I[s]*(1-gm*(1-shd[...,None]))*(1-al)+man*al; return I
f=H/2/np.tan(np.radians(33)); K=np.array([[f,0,W/2],[0,f,H/2],[0,0,1.]]); Ki=np.linalg.inv(K); Kp=np.array([[F,0,ox+700],[0,F,oy+500],[0,0,1.]]); RT=lambda t:rot(*np.radians(M.look(t)))
hom=lambda t:Kp@RT(t)@Ki
def smear(fn,t,most=14):
    """average over the open shutter; fn(time) -> homography output pixel -> source pixel, returns list of homographies"""
    c=np.array([[0,0,1],[W,H,1],[W/2,H/2,1]]).T; a_,b_=[(lambda q:q[:2]/q[2])(fn(t+s)@c) for s in(-.011,.011)]; n=int(np.clip(np.hypot(*(a_-b_)).max()/3,1,most)); return [fn(t+q) for q in (np.linspace(-.011,.011,n) if n>1 else [0])]
def shoot(I,t): hs=smear(hom,t); return sum(cv2.warpPerspective(I,h,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE) for h in hs)/len(hs)
v_,u_=np.mgrid[:H,:W].astype('f4'); th=np.degrees(np.arctan(np.hypot(u_-W/2-20,v_-H/2+10)/f)); BEAM=(.04+.96*np.exp(-(th/40.)**2.6))[...,None]                                # the light cone of a phone
GAIN=4.2; DIR=np.stack([(u_[::2,::2]+.5-W/2)/f,(v_[::2,::2]+.5-H/2)/f,np.ones((H//2,W//2))],-1); DIR/=np.linalg.norm(DIR,axis=-1,keepdims=True); DIR=DIR.astype('f4'); CW=np.exp(-(((u_-W/2)/(W*.38))**2+((v_-H*.52)/(H*.30))**2)); CW/=CW.sum()
def closeup(n,t):
    A=np.load(f'{D}/near/{n:04d}.npy').astype('f4'); A=np.nan_to_num(A); L=np.minimum(np.maximum(A[...,2::-1],0),40); Z=A[...,3]; L=cv2.resize(L,(W,H),interpolation=cv2.INTER_CUBIC); L=np.maximum(L,0); Z=cv2.resize(Z,(W//2,H//2),interpolation=cv2.INTER_NEAREST); Z=np.where(Z<.05,99.,Z)
    gy=M.eye(t)[1]-(DIR@RT(t).T)[...,1]*Z; gnd=G(((gy<.10)|(Z>50)).astype('f4'),1.); L=np.minimum(L,2.2/GAIN*4); b_,g_,r_c=L[...,0]+1e-4,L[...,1]+1e-4,L[...,2]+1e-4; sk=G((np.clip((r_c/b_-1.45)/.35,0,1)*np.clip((g_/b_-1.10)/.12,0,1)).astype('f4'),1.5)[...,None]; Y_=L@np.array([.07,.72,.21],'f4'); L=L*(1-.42*sk)+.42*sk*Y_[...,None]*np.array([.93,.97,1.10],'f4')*.92
    hs=smear(lambda q:K@RT(t).T@RT(q)@Ki,t); L=sum(cv2.warpPerspective(L,h,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE) for h in hs)/len(hs) if len(hs)>1 else L; return L*BEAM*GAIN*M.torch(t),Z,cv2.resize(gnd,(W,H))[...,None]
# ---- falling snow, in metres around the phone ----
r_=np.random.default_rng(12); NF=9000; BX=np.array([18.,9.,30.]); F0=r_.random((NF,3))*BX; VV=np.stack([.55+.35*r_.normal(size=NF),1.15+.30*r_.normal(size=NF),-.25+.25*r_.normal(size=NF)],1); PHS=r_.uniform(0,6.28,(NF,2)); SZ=np.exp(r_.normal(0,.35,NF))*.0032
LP=np.array([[-1.73,-2.35,12.1],[3.66,-2.35,12.1],[2.5,-2.35,24.3],[-3.3,-2.35,33.]])
def flakes(t,st,Z=None):
    q=F0+VV*t; q[:,0]+=.10*np.sin(1.9*t+PHS[:,0]); q[:,2]+=.08*np.sin(1.5*t+PHS[:,1]); q=q%BX; q=q-[BX[0]/2,6.5,-.12]; DD=.011; out=[]
    for s in(-DD,DD): v=(q+VV*s)@RT(t+s); out.append(np.stack([v[:,0]/v[:,2]*f+W/2,v[:,1]/v[:,2]*f+H/2],1)); vz=v[:,2]
    z=vz; r2=(q**2).sum(1); E=.05+sum(k*3.2/(((q-l)**2).sum(1)+.6) for k,l in zip((st[0],st[0],st[1],st[2]),LP)); T=M.torch(t); L=[np.zeros((H//2,W//2),'f4') for _ in range(3)]
    if T>0: E=E*.6+np.minimum(T*GAIN*.42/(r2+.02),7.)
    a_,b_=out; ok=(z>.16 if T>0 else z>.5)&(a_[:,0]>-60)&(a_[:,0]<W+60)&(a_[:,1]>-60)&(a_[:,1]<H+60); fz=2.4 if T>0 else 9.
    for i in np.nonzero(ok)[0]:
        if Z is not None:
            cx,cy=int(np.clip(a_[i,0]/2,0,W//2-1)),int(np.clip(a_[i,1]/2,0,H//2-1))
            if r2[i]**.5>Z[cy,cx]: continue
        px=SZ[i]*2*f/z[i]; co=f*.0016*abs(1/z[i]-1/fz); w=np.hypot(px,co); ln=np.hypot(*(a_[i]-b_[i])); c=0 if w<2.2 else 1 if w<9 else 2; op=min(1.,(px*px+.05)/((w*w+.6)*(1+ln/max(w,1.2))))
        cv2.line(L[c],tuple(int(v*8) for v in a_[i]/2),tuple(int(v*8) for v in b_[i]/2),float(op*E[i]*1.5),max(1,int(round(w/2))),cv2.LINE_AA,3)
    return cv2.resize(L[0]+G(L[1],.9)+G(L[2],2.6),(W,H),interpolation=cv2.INTER_LINEAR)[...,None]*np.array([1.04,1.,.96],'f4')
# ---- breath: his, the stranger's, and something's ----
rb=np.random.default_rng(5); PUFF=[]
for k in range(4): n_=sum(G(rb.normal(size=(256,256)).astype('f4'),s)*s**1.4 for s in (5,11,24,44)); n_=(n_-n_.min())/np.ptp(n_); yy,xx=np.mgrid[:256,:256]/127.5-1; PUFF.append((np.clip(n_*1.5-.35,0,1)*np.clip(1-xx**2-yy**2,0,1)**2.2).astype('f4'))
BR=[(15.45,'me',1.),(16.35,'me',.8),(17.0,'me',.7),(17.6,'me',.5),(20.65,'me',.8),(21.4,'me',.9),(22.2,'me',.8),(25.0,'me',.5),(27.2,'me',.6),(28.2,'me',.7),(28.95,'me',.8),(29.6,'me',.8),(17.85,'man',.8),(18.6,'man',1.),(19.3,'man',.8),(23.8,'man',1.),(24.2,'man',.8)]+[(25.5+.62*i,'dog',.8+.07*i) for i in range(8)]
NAPE=None
def dogpos(t):
    z=.90+sum((PZ[i]-(PZ[i-1] if i else .98))*M.st(t,tp-.10,2.4,.75) for i,tp in enumerate(M.PRINTS)); return np.array([0.,.60,z+.30])
PZ=[1.12,1.30,1.48,1.65,1.82,1.99,2.15]
def pix(p,t):
    e=M.eye(t); d=np.array([p[0]-e[0],-(p[1]-e[1]),-(p[2]-e[2])]); y,pp,r=np.radians(M.look(t)); v=d@rot(y,pp+np.radians(3),r); return v[0]/max(v[2],.05)*f+W/2,v[1]/max(v[2],.05)*f+H/2,v[2]
def breath(L,t):
    if M.torch(t)<=0: return L
    acc=np.zeros((H//4,W//4),'f4')
    for i,(tb,who,s) in enumerate(BR):
        d=t-tb
        if not 0<d<1.5: continue
        if who=='me': x,y,R,I=W*(.42+.1*np.sin(i))+60*d,H*(1.03-.46*d),W*(.34+.42*d),.115
        else:
            p=np.array([.0+.10*d,1.585-.03+.10*d,.17+.32*(1-np.exp(-2*d))]) if who=='man' else dogpos(tb)+np.array([.05*d*np.sin(i*2),.04+.13*d,.26*(1-np.exp(-2.5*d))]); x,y,z=pix(p,t)
            if z<.25: continue
            R=(.08+.24*d)*f/z; I=.36/(z*z+.3)*(1. if who=='man' else 1.25)
        R=max(R,4); tex=PUFF[i%4]; A=cv2.getRotationMatrix2D((128,128),i*77+d*25,R/4/128); A[:,2]+=[x/4-128,y/4-128]; acc+=cv2.warpAffine(tex,A,(W//4,H//4))*I*s*min(1,d/.12)*np.exp(-d*1.9)*(1-d/1.5)
    return L+cv2.resize(acc,(W,H),interpolation=cv2.INTER_CUBIC)[...,None]*GAIN*.42*BEAM*np.array([1.03,1.,.97],'f4') if acc.max()>1e-4 else L
TINTS=dict(man=(255,255,255),str=(255,158,152)); CARDS=[]
for i,(k_,w_,at,ln_,txt) in enumerate(M.LINES): nx=M.LINES[i+1][2]-.06 if i+1<len(M.LINES) else M.DUR; CARDS.append((0. if i==0 else at-.05,min(at+ln_+(.75 if i==0 else .50),nx),card(txt,TINTS[w_],58 if i==0 else 52,520 if at<M.CUT else 900)))
def caption(I,t):
    for a,b,(al,dk,col) in CARDS:
        if a<=t<b: k=min(1,(t-a)/.08+(a<=0),(b-t)/.10); I=I*(1-dk*k); return I*(1-al*k)+col*al*k*.97
    return I
pipe=None if STILL else subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','9','-g','30','-bf','0','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
cache=(None,None); prevL=None; ev=None; T0=time.time(); WARM=0 if STILL or FIRST==0 else 30; GHOST=None
if os.path.exists(f'{D}/near/{M.N0:04d}.npy'): GHOST=cv2.resize((np.load(f'{D}/near/{M.N0:04d}.npy')[...,3].astype('f4')<1.6).astype('f4')*(np.load(f'{D}/near/{M.N0:04d}.npy')[...,3]>.05),(W,H)); GHOST=G(GHOST,11)
for n in (STILL or range(FIRST-WARM,LAST)):
    t=n/M.FPS
    if n>=M.N:
        u=(caption(np.zeros((H,W,3),'f4'),t)+.5).clip(0,255).astype('u1')
    else:
        st=M.lamp(t); lit=t>=M.TORCH
        if cache[0]!=st: s_=np.array(st,'f4'); cache=(st,Off+(B-Off)*np.tensordot(s_,Wt,1)[...,None]+Gl*np.tensordot(s_,GW,1)[...,None])
        L=shoot(put(cache[1],t,st),t)*.55; Z=None
        if lit: C,Z,gnd=closeup(n,t); L=L*.8*gnd+C
        elif t>14.0 and GHOST is not None: g_=cv2.warpPerspective(GHOST,K@RT(M.N0/M.FPS).T@RT(t)@Ki,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE); L=L*(1-.27*g_*M.ease(t,14.2,15.0))[...,None]                 # somebody is already there
        L=L*.965+flakes(t,st,Z)*.55; L=np.maximum(breath(L,t),0)
        q=t-M.TORCH-.22; fz=(1.*np.exp(-(q/.11)**2)+.5*np.exp(-((q-.42)/.10)**2)) if t>M.TORCH-.4 else .55*np.exp(-((t-M.CLOSE1-.25)/.12)**2)+.5*np.exp(-((t-26.55)/.13)**2)
        if fz>.05: L=G(L,.4+3.0*fz)
        lum=L@np.array([.07,.72,.21],'f4')
        if lit: m=float((np.minimum(lum,1.6)*CW).sum()); tgt=np.clip(np.log(.30/m),-2.2,2.2)
        else: m=np.exp(np.log(np.minimum(lum,2)+1e-3).mean()); tgt=np.clip(np.log(.105/m),-.6,2.2)*.55
        ev=tgt if (ev is None or STILL) else ev+(tgt-ev)*(.20 if lit else .05)
        L=L*np.exp(ev)*np.array([1.03,1.,.97],'f4')
        if lit: hl=np.maximum(L.max(-1,keepdims=True)-.42,0); L=L/(1+1.15*hl)                              # the phone holds back what its own light burns out
        L=(L+bloom(L))*VIG+.0004
        sh=np.sqrt(L*.0011+5e-6)*np.exp(max(0,ev)*.40); last,nz=pick(POOL,last); nz=.55*nz.mean(-1,keepdims=True)*1.5+.45*nz; L=L+sh*nz*.75
        if prevL is not None and not STILL: d=G(np.abs(L-prevL).mean(-1),2.5)/(G(L.mean(-1),2.5)+.01); w=(.34*np.exp(-(d/.16)**2))[...,None]; L=L*(1-w)+prevL*w
        prevL=L; I=curve(L).astype('f4'); Y=I@np.array([.114,.587,.299],'f4'); C=I-Y[...,None]; C=G(cv2.resize(C,(W//2,H//2),interpolation=cv2.INTER_AREA),2.); C=cv2.resize(C+.0055*pick(BLOT)[1]*np.clip(1.1-2.2*cv2.resize(Y,(W//2,H//2)),0,1)[...,None],(W,H))
        base=cv2.bilateralFilter(Y,5,.045,2.2); Y=.5*base+.5*Y; Y=Y+.28*(Y-G(Y,1.3)); Y=Y+.40*Y*(1-np.clip(Y,0,1))*(Y-.40); Y=np.maximum(Y-.028,0)/.972; I=Y[...,None]+C*1.25; I=I+pick(FINE)[1]*.010*np.clip(1.25-Y,.25,1)[...,None]; I=np.clip(I,0,1)*255
        u=(caption(I,t)+.5).clip(0,255).astype('u1')
    if STILL: os.makedirs(OUT,exist_ok=True); cv2.imwrite(f'{OUT}/{n:04d}.jpg',u,[1,90])
    elif n>=FIRST: pipe.stdin.write(u.tobytes())
if pipe: pipe.stdin.close(); pipe.wait()
print('seconds per frame',round((time.time()-T0)/len(STILL or range(FIRST-WARM,LAST)),2))
