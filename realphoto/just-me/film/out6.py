"""the world outside the car and the wet glass in front of it, on the angle map of road6.py. A 1400 px wide window of the map follows his eyes."""
import numpy as np,cv2,math,os,tl as T,road6 as R,glass6 as GL; from road6 import CF,RH,XL,XW,EY,LED,AMB,COL,G,ss,project,oldproject,rays,beam,HL,HZ as HZP
HERE=os.path.dirname(os.path.abspath(__file__)); P_=lambda n:os.path.join(HERE,n); CW=1400; FPS=T.FPS; HZ=.706; A,E=T.AT,T.END; TOR=COL(1.,.97,.90)
M_=lambda n:np.load(P_(f'road6/{n}.npy'),mmap_mode='r'); SH_,SZ_,SM_,FH_,FZ_,AL_,D_,SKY_,VEG_,PUD_=[M_(k) for k in 'SH SZ SM FH FZ al D sky veg pud'.split()]
ip=lambda t,P:float(np.interp(t,[p[0] for p in P],[p[1] for p in P])); st=lambda t,a,b:float(ss(np.float64(t),a,b))
RQ,CQ=RH//4,CW//4; X4,Y4=[q.astype('f4') for q in np.meshgrid(np.arange(CQ)*4+2.,np.arange(RQ)*4+2.)]; XX,YY=[q.astype('f4') for q in np.meshgrid(np.arange(CW),np.arange(RH))]
class Win:
    """the piece of the map that is being looked at"""
    def __init__(s,x0):
        s.x0=x0; c=x0-XL; q=slice(c,c+CW); f=lambda a:np.asarray(a[:,q]).astype('f4'); s.SH=f(SH_); s.SZ=f(SZ_)*.55; s.SM=f(SM_)/64.; s.AL=f(AL_); s.D=f(D_); s.SKY=f(SKY_); s.VEG=np.asarray(VEG_[:,q])>0; s.PUD=f(PUD_); q4=slice(c//4,c//4+CQ); s.FH=np.asarray(FH_[:RQ,q4]).astype('f4'); s.FZ=np.asarray(FZ_[:RQ,q4]).astype('f4'); s.d=rays(XX+x0,YY); s.xx=XX+x0; s.x4=X4+x0
_W=None
def window(yaw):
    global _W
    x0=int(round((700+CF*math.radians(yaw-3)-CW/2)/64.))*64; x0=max(XL,min(XL+XW-CW,x0-(x0-XL)%4))
    if _W is None or _W.x0!=x0: _W=Win(x0)
    return _W
# ---------- light over time ----------
def haz(t):
    if t>=T.ROLL: return 0.
    p=t%HZ; return float(np.clip(p/.05,0,1)*np.clip(1-(p-.33)/.10,0,1)**1.5)
head=lambda t:float((1-st(t,T.LIGHTS,T.LIGHTS+.16)) if t<T.START else st(t,T.START+.50,T.START+.62)*(1-.35*math.exp(-((t-T.START-.72)/.05)**2)))
dome=lambda t:st(t,T.OPEN,T.OPEN+.12)*(1-st(t,T.SHUT+.35,T.SHUT+1.75)); mph=lambda t:max(0.,min(13.,(t-T.ROLL-.25)*5.4)) if t>T.ROLL else 0.
VT=26.; ty=lambda t:(t-T.PASS)*VT
def bright(t): y=ty(t); return 0. if t<T.PASS-9 or y>2.4 else float(1/(1+(abs(y)/14.)**1.7))
seenm=lambda t:st(t,T.TORCH,T.TORCH+.04)*(1-st(t,T.GONE-.25,T.GONE)) if T.TORCH<t<T.GONE else 0.
seenw=lambda t:st(t,T.KNOCK[0]-.4,T.KNOCK[0])*(1-st(t,T.OPEN,T.OPEN+.6))
def aim(t): return 1-.80*st(t,A['d24']-.45,A['d24']+.75) if t<T.CLICK+.2 else .2
rolled=lambda t:max(0,t-T.ROLL-.25)**2*5.4*.447/2 if t>T.ROLL else 0.
# ---------- weather ----------
rg=np.random.default_rng(21); tile=lambda s,k:(lambda q:(q-q.mean())/q.std())(np.real(np.fft.ifft2(np.fft.fft2(rg.normal(size=(480,540)))*np.exp(-2*(np.pi*s)**2*(np.fft.fftfreq(480)[:,None]**2*k+np.fft.fftfreq(540)[None]**2)))).astype('f4'))
FOG=(tile(26,.35)*.65+tile(9,.45)*.35).astype('f4'); SW1,SW2=tile(14,1.),tile(5,1.); up=lambda x,i=cv2.INTER_LINEAR:cv2.resize(x,(CW,RH-RH%4),interpolation=i) if RH%4==0 else cv2.copyMakeBorder(cv2.resize(x,(CW,RQ*4),interpolation=i),0,RH-RQ*4,0,0,cv2.BORDER_REPLICATE); dn=lambda x,k:cv2.resize(x[:x.shape[0]//k*k],(x.shape[1]//k,x.shape[0]//k),interpolation=cv2.INTER_AREA)
def til(T_,dy,dx,w): return np.roll(T_,(int(dy),int(dx)-(w.x0//4)),(0,1))[:RQ,:CQ]
def fog(t,k,w): return np.clip(.80+.38*til(FOG,t*2.1,t*9*k,w),.05,2.2)
def glow(I,w,c,r,g,col,veil=1.,streak=None):
    """a lamp that shines at us: a hard core, a halo in the wet air, streaks from the wiper film"""
    cx,cy=c[0]-w.x0,c[1]; m=int(min(1500,r*60)); x0,x1,y0,y1=max(0,int(cx-m)),min(CW,int(cx+m)),max(0,int(cy-m)),min(RH,int(cy+m))
    if x1<=x0 or y1<=y0: return I
    X,Y=XX[y0:y1,x0:x1]-cx,YY[y0:y1,x0:x1]-cy; q=np.sqrt(X*X+Y*Y); v=6*ss(-q,-r*1.15,-r*.8)+1.0*np.exp(-q/(r*1.5))+veil*(.050*np.exp(-q/(r*4.5))+.0040*np.exp(-q/(r*15)))
    if streak is not None: u=X*math.cos(streak)+Y*math.sin(streak); z=-X*math.sin(streak)+Y*math.cos(streak); v=v+.10*np.exp(-np.abs(u)/(r*6.))*np.exp(-(z/(r*.16+np.abs(u)*.05))**2)
    I[y0:y1,x0:x1]+=(g*v)[...,None]*col; return I
def rain(I,w,t,i,h,z,tr,tor):
    """every drop in the beam is lit by the lamps it falls through"""
    r=np.random.default_rng(5000+i); n=1700; az=math.radians((w.x0+CW/2-700)/CF*57.29578+3); Zz=2.2+17*r.random(n)**1.35; X=r.uniform(-1,1,n)*Zz*.95; Y=r.uniform(-1.1,.62*Zz+.3,n); c_,s_=math.cos(az),math.sin(az); P=np.stack([X*c_+Zz*s_,Y,-X*s_+Zz*c_],-1); g=np.zeros((n,3)); far=np.hypot(P[:,0],P[:,2])
    for l in HL: V=P-COL(*l); q=(V**2).sum(-1); g+=(h*5.*beam(V/np.sqrt(q)[:,None])/np.maximum(q,.6)*(V[:,2]>0))[:,None]*LED
    for l in list(HZP)+list(R.HB): V=P-COL(*l); q=(V**2).sum(-1); g+=(z*.026/np.maximum(q,.5))[:,None]*AMB
    if tr>0: g+=(tr*.12*np.exp(-far/14))[:,None]*COL(1.,.97,.9)
    if tor>0: V=P-COL(.4,.25,2.05); q=(V**2).sum(-1); g+=(tor*.05*np.exp(-q/2.2)*(far<2.6))[:,None]*TOR
    g+=.0011*COL(.6,.8,1.1); a=project(P); b=project(P+np.array([.012,-.135,0])); S=np.zeros((RH,CW,3),'f4'); k=np.argsort(-g.sum(1))[:620]
    for j in k:
        wd=4.2/far[j]; cv2.line(S,(int((a[0][j]-w.x0)*8),int(a[1][j]*8)),(int((b[0][j]-w.x0)*8),int(b[1][j]*8)),tuple(float(v) for v in g[j]*min(.8,wd/1.6+.2)),1,cv2.LINE_AA,3)
    I+=G(S,.8)
    if abs(az)<1.0:
        m=150; Zz=2.4+16*r.random(m)**1.5; x,y=project(np.stack([r.uniform(-6,3.2,m),np.full(m,-EY),Zz],-1)); M=np.zeros((RH,CW),'f4')
        for a_,b_,q in zip(x-w.x0,y,Zz): cv2.ellipse(M,(int(a_*8),int(b_*8)),(int(8*(9/q+1)),int(8*(3/q+.6))),0,0,360,float(r.uniform(.3,1.)),-1,cv2.LINE_AA,3)
        I[880:]+=G(M,.8)[880:,:,None]*(w.SH[880:]*h*1.6+w.SZ[880:]*z*1.3)
    return I
def road(t,h,z,w):
    s=rolled(t)
    if s<=0: return w.SH*h+w.SZ*z+w.SM*1.7
    P=w.d*np.minimum(w.D,300)[...,None]; q=P+np.array([0,0,s],'f4'); q[...,2]=np.where(P[...,2]>.3,np.maximum(q[...,2],.3),P[...,2]); mx,my=project(q); f=1-w.SKY; mx=np.clip(XX+(mx-w.x0-XX)*f,0,CW-1).astype('f4'); my=np.clip(YY+(my-YY)*f,0,RH-1).astype('f4'); a=cv2.remap(w.AL,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); r=np.clip(a/np.maximum(w.AL,.004),.15,6)*f[...,None]+w.SKY[...,None]; return w.SH*h*r+w.SZ*z*r+w.SM*1.7
def oldray(x,y,CH=2300,YAW=math.radians(3),PIT=math.radians(-15)):
    a=(np.asarray(x,float)-(CW/2-.5))/CF; b=-(np.asarray(y,float)-(CH/2-.5))/CF; c=np.ones_like(a); b,c=b*math.cos(PIT)+c*math.sin(PIT),-b*math.sin(PIT)+c*math.cos(PIT); a,c=a*math.cos(YAW)+c*math.sin(YAW),-a*math.sin(YAW)+c*math.cos(YAW); return np.stack([a,b,c],-1)
def oldpt(x,y): X,Y=project(oldray(x,y)); return float(X),float(Y)
def paste(I,w,f,cols,wash=1.):
    """a rendered figure or vehicle over the road; cols: colour of each of its light layers; wash<1: paler paint"""
    d=np.load(f)
    if 'a' not in d.files: return I,d
    x0,x1,y0,y1=d['box']; hs,ws=d['a'].shape
    if 'abs' in d.files:
        a0,a1,b0,b1=max(0,x0-w.x0),min(CW,x1-w.x0),max(0,y0),min(RH,y1)
        if a1-a0<4 or b1-b0<4: return I,d
        mx=((XX[b0:b1,a0:a1]+w.x0-x0+.5)*ws/(x1-x0)-.5).astype('f4'); my=((YY[b0:b1,a0:a1]-y0+.5)*hs/(y1-y0)-.5).astype('f4')
    else:
        e=np.linspace(0,1,9); X,Y=np.meshgrid(x0+(x1-x0)*e,y0+(y1-y0)*e); X,Y=project(oldray(X,Y)); a0,a1,b0,b1=max(0,int(X.min()-w.x0)-1),min(CW,int(X.max()-w.x0)+2),max(0,int(Y.min())-1),min(RH,int(Y.max())+2)
        if a1-a0<4 or b1-b0<4: return I,d
        ox,oy=oldproject(w.d[b0:b1,a0:a1].astype('f8')); mx=((ox-x0+.5)*ws/(x1-x0)-.5).astype('f4'); my=((oy-y0+.5)*hs/(y1-y0)-.5).astype('f4')
    z=lambda q:cv2.remap(q.astype('f4'),mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); a=np.clip(z(d['a']),0,1)[...,None]; c=sum((lambda q:q if wash>=1 else q*wash+(q@COL(.2126,.7152,.0722))[...,None]*(1-wash))(z(d[g]))*k for g,k in cols.items() if g in d.files); I[b0:b1,a0:a1]=I[b0:b1,a0:a1]*(1-a)+np.maximum(c,0); return I,d
def far_man(t): q=t-T.LAMP; z=96-1.17*q; ph=q*2*math.pi*.86; return z,-1.6+.35*math.sin(q*.13)+.012*q,ph
OFF=T.BREATH-1.15; RUN0=T.OPEN+.85
def pool(w,x,z,rx,rz,g):
    d=w.d; k=np.where(d[...,1]<-.004,EY/np.maximum(-d[...,1],.004),1e4); return ((g*np.exp(-((d[...,0]*k-x)/rx)**2-((d[...,2]*k-z)/rz)**2)*(1-w.VEG))[...,None]*w.AL*TOR)
def runner(I,w,x,z,ph,who,h,hz,run=1.):
    """somebody seen from behind; the cycle was rendered once"""
    f=P_(f'old_run/{who}{int(ph/(2*math.pi)*14)%14:02d}.npz' if run>.3 else f'old_run/{who}s.npz')
    if not os.path.exists(f): return I
    d=np.load(f); s=CF/z/float(d['px']); a=d['a'].astype('f4'); hh,ww=a.shape; ox,oy=project(np.array([x,-EY,z])); ox=ox-w.x0; M=np.float32([[s,0,ox-ww/2*s],[0,s,oy-float(d['foot'])*s]]); x0,x1,y0,y1=max(0,int(ox-ww/2*s)-2),min(CW,int(ox+ww/2*s)+3),max(0,int(oy-hh*s)-2),min(RH,int(oy+(hh-float(d['foot']))*s)+3)
    if x1-x0<3 or y1-y0<3: return I
    M[:,2]-=[x0,y0]; W_=lambda q:cv2.warpAffine(G(q.astype('f4'),.42/s) if s<.8 else q.astype('f4'),M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR); a=np.clip(W_(a),0,1)[...,None]; c=W_(d['haz'])*AMB*(hz*1.6/(z*z*.25+1))+W_(d['head'])*LED*(h*60/(z*z+60))+W_(d['amb'])*COL(.55,.8,1.15)*.012; I[y0:y1,x0:x1]=I[y0:y1,x0:x1]*(1-a)+c*(a>0); return I
def wetline(I,w,c,r,g): y=np.maximum(YY[900:]-914,0); I[900:]+=(g*np.exp(-((w.xx[900:]-c[0])/(5+r*.3+.10*y))**2)*np.exp(-y/(110.+r*3))*(YY[900:]>914)*(~w.VEG[900:])*(.10+.12*w.PUD[900:]))[...,None]*TOR; return I
def outside(t,i,w):
    h,z=head(t),haz(t); tr=bright(t); I=road(t,h,z,w).astype('f4'); q=t-T.PASS; mid=w.x0<1500 and w.x0+CW>-100         # does the window hold the road ahead
    if h>.02 or tr>.02 or q>0 and q<3:                                                   # wind in the leaves
        k=1.+3.5*math.exp(-((q-.7)/.7)**2); a=til(SW1,t*7,t*23,w)*2.0+til(SW2,-t*16,t*41,w)*.8; dx=up(a*(.55+.45*math.sin(t*.9))*k)[150:960]*w.VEG[150:960]*(1-w.SKY[150:960]); I[150:960]=cv2.remap(I[150:960],(XX[150:960]+dx).astype('f4'),(YY[150:960]-150+dx*.3).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    F=(w.FH*fog(t,1.,w)*.62*h)[...,None]*LED+(w.FZ*fog(t*.8+40,.7,w)*.0050*z)[...,None]*AMB
    if tr>0 or 0<=q<9:                                                                   # its headlights sweep the road and the trees, its spray hangs in the air
        y=ty(t); g=tr if q<0 else math.exp(-max(0,q-.1)/.55); lx=-2.5; F+=(g*.16*np.exp(-((w.x4-420)/420)**2)*np.exp(-((Y4-900)/170)**2)*fog(t*3,2.,w))[...,None]*COL(1.,.97,.9); az=np.degrees(np.arctan2(w.d[...,0]-(lx/18 if q<0 else 0),w.d[...,2])); I+=(w.AL*(1-w.SKY)[...,None]*(g*.55*np.exp(-((az+6)/16)**2)*np.exp(-np.maximum(0,w.D-14)/38.)*(.35+.65*(w.D>5)))[...,None])*COL(1.,.97,.9)
        if y<3 and tr>.05: I+=(w.AL*(1-w.SKY)[...,None]*(tr*.9*np.exp(-((az+70)/42)**2)*np.exp(-np.maximum(0,w.D-4)/26.))[...,None])*COL(1.,.97,.9); F+=(tr*.10*np.exp(-((w.x4+500)/520)**2)*np.exp(-((Y4-900)/210)**2)*fog(t*3,2.,w))[...,None]*COL(1.,.97,.9)
        if q>.15: k=math.exp(-(q-.15)/1.5); ph=fog(t*4,1.5,w); spr=(np.exp(-((w.x4-(520+min(1,q/2.5)*130))/(330-60*min(1,q/3)))**2)+.7*np.exp(-((w.x4+350)/500)**2)*math.exp(-q/.8))*np.exp(-((Y4-860)/130)**2)*np.clip(ph,0,2)*k; F+=(spr*.085)[...,None]*(LED*h*.8+COL(.5,.6,.7)*.05+AMB*z*.12)
    I+=up(F); f=P_(f'truck6/{i:05d}.npz')
    if os.path.exists(f):
        I,d=paste(I,w,f,dict(amb=COL(.6,.85,1.2)*.013,head=LED*h*.80,haz=AMB*z*.5,mark=COL(1.,.33,.04)*1.,tail=COL(1.,.02,.008)*1.5),wash=.38)
        for x,y,r in np.atleast_2d(d['tails']):
            if r>0: I=glow(I,w,(x,y),max(1.6,r),.50*min(1,r/3+.35),COL(1.,.035,.015),1.4)
    elif q>1.8:
        y=ty(t)-17
        if y>0:
            for sg in (-1,1): x,yp=project(np.array([-2.5+sg*1.05,-.19,y])); g=.5*math.exp(-y/62.)*(1-st(t,T.PASS+7,T.PASS+8.5)); I=glow(I,w,(float(x),float(yp)),1.7,g,COL(1.,.035,.015),1.5) if g>.004 else I
    a,b=A['d07']+.9,A['n07']+1.9
    if a<t<b and mid:                                                                    # an animal at the edge of the road
        k=st(t,a,a+.25)*(1-st(t,b-.18,b)); k*=0. if abs(t-(a+1.75))<.07 or abs(t-(a+2.05))<.06 else 1.; wd=2.1*(1-.75*st(t,b-.35,b)); x,y=project(np.array([4.1,-.70,15.])); x,y=float(x)+2.5*math.sin(t*.8)+5*st(t,b-.5,b)-w.x0,float(y)+1.2*math.sin(t*1.3)
        for sg in (-1,1): u=np.hypot(XX-x-sg*wd,(YY-y)*1.1)[800:1050]; I[800:1050]+=(k*(1.6*np.exp(-(u/1.35)**2)+.05*np.exp(-u/6)))[...,None]*COL(.62,1.,.72)
    if T.LAMP<t<OFF+.05 and mid:
        zf,xf,ph=far_man(t); sw=math.sin(ph); on=st(t,T.LAMP,T.LAMP+.5)*(1-st(t,OFF,OFF+.04)); hx,hy=project(np.array([xf+.30+.10*sw,-EY+.95+.05*abs(math.cos(ph))+.05*sw,zf])); hx,hy=float(hx),float(hy); I=runner(I,w,xf,zf,ph,'w',h,z)
        a=.62+.38*math.cos(ph-.7); r_=2.2+70/(zf+4); g=on*(.42+.62*a)*(.75+.25*math.sin(t*1.7)); I+=pool(w,xf-.2+.5*sw,max(2.5,zf-5.5),1.3,3.2,on*3.0/(1+zf*.02)); I=wetline(I,w,(hx,hy),r_,g*(1.+14/zf)); I=glow(I,w,(hx,hy),r_,g,TOR,1.25)
    FL=None; tor=0.; f=P_(f'old_man/{i-18:05d}.npz')                                       # the pictures of him were made for an earlier clock: 18 frames
    if T.WIPE2<t<T.GONE+.1 and os.path.exists(f) and mid:
        on=st(t,T.TORCH,T.TORCH+.035); am=aim(t); bk=COL(1.,.30,.035); I+=up((np.exp(-((w.x4-770)/300)**2)*np.exp(-((Y4-800)/240)**2)*(.012+.075*z)*fog(t,.6,w))[...,None]*bk+(np.exp(-((w.x4-780)/360)**2-((Y4-760)/260)**2)*.010)[...,None]*COL(.6,.85,1.15))       # the lit mist behind him
        J=I; I,d=paste(I.copy(),w,f,dict(amb=COL(.6,.85,1.2)*.030,haz=AMB*(.95*z+.02),rim=AMB*(.42*z+.03)+COL(.6,.85,1.2)*.012,spill=TOR*(.20*on*(1.2-.5*am)))); tor=on; k=st(t,T.WIPE2+.04,T.WIPE2+.34); I=I if k>=1 else J*(1-k)+I*k; c=d['lens']; FL=(oldpt(c[0],c[1]),20/float(c[2]),on*am)
    f=P_(f'door6/{i:05d}.npz')
    if os.path.exists(f) and w.x0<200:                                                    # he stands at the driver's window, and the wet air behind him glows
        I+=up((np.exp(-((w.x4+260)/420)**2)*np.exp(-((Y4-760)/300)**2)*(.010+.060*z)*fog(t,.6,w))[...,None]*COL(1.,.30,.035)+(np.exp(-((w.x4+230)/460)**2-((Y4-720)/330)**2)*(.030+.030*seenw(t)))[...,None]*COL(.70,.88,1.05))
        I,d=paste(I,w,f,dict(amb=COL(.6,.85,1.2)*.022,haz=AMB*(.9*z+.03),rim=AMB*(.45*z+.03)+COL(.6,.85,1.2)*.014,spill=TOR*.16)); c=d['lens']; tor=.6
        if c[2]>0: FL=((float(c[0]),float(c[1])),float(c[2]),float(c[3]))
    I=rain(I,w,t,i,h,z,tr if q<.3 else .5*math.exp(-q/.4),tor)
    if T.GONE-.1<t<RUN0+.5: g=st(t,T.GONE-.1,T.GONE+.25)*(1-st(t,RUN0-.1,RUN0+.5))*(.8+.2*math.sin(t*9.)); I+=up((g*.055*np.exp(-np.maximum(w.x4,-900)/260.*(w.x4>-200)-(w.x4<=-200)*.0)*np.exp(-((Y4-800)/420)**2)*.8)[...,None]*TOR)*(1. if w.x0>-400 else .35)        # he is at your door
    if t>RUN0 and mid:
        q=t-RUN0; z1=min(46.,2.6+1.2*q+4.1*max(0,q-.35)*min(1,.35+q*.3)); z2=min(47.5,z1+.9); stop=st(z1,42,46); ph=q*2*math.pi*1.42; ph2=ph+1.9; bk=st(t,T.START+1.0,T.START+2.2); s=rolled(t); z1-=s; z2-=s; x1=ip(q,[(0,-2.2),(.8,-1.6),(3,-1.0),(8,-.6)]); x2=ip(q,[(0,-3.0),(.8,-2.3),(3,-.2),(8,.4)]); rn=1-stop
        I+=pool(w,x2+.2*math.sin(ph2),z2+4.5,1.2,2.8,5.*(1-bk)/(1+z2*.03)); I=runner(I,w,x2,z2,ph2,'m',h,z,rn); hx,hy=project(np.array([x2+.38,-.14+.05*math.sin(ph2)*rn,z2])); hx,hy=float(hx),float(hy); r_=1.8+22/(z2+4); g=.07*(1-bk)*(.6+.4*math.sin(ph2))+.62*bk; I=wetline(I,w,(hx,hy),r_,g); I=glow(I,w,(hx,hy),r_,g,TOR,1.1); I=runner(I,w,x1,z1,ph,'d',h,z,rn)
    if FL and FL[2]>0: I=glow(I,w,FL[0],FL[1],FL[2]*.95,TOR,.55*FL[2]+.1,2.2)
    return I
# ---------- the wet glass ----------
RECT=dict(ws=(212,1700,540,1060),le=(-1100,212,330,1228),ri=(1700,3876,400,1120)); DIST=dict(ws=1.05,le=.52,ri=1.3)
class Panes:
    def __init__(s): s.g=dict(ws=GL.Glass(RECT['ws'],True,77),le=GL.Glass(RECT['le'],False,78,push=1.5),ri=GL.Glass(RECT['ri'],False,79,push=.4)); s.i=0
    def step(s): [g.step() for g in s.g.values()]; s.i+=1
def through(I,w,P,t,ins,off):
    """look at I through the water: every drop holds a small upside-down picture. ins: light from inside the car on the drops; off: how far his eyes are from their usual place (right, up, ahead)"""
    h=np.zeros((RH,CW),'f4'); f=np.zeros((RQ,CQ),'f4'); bl_m=np.zeros((RH,CW),'f4'); bl_e=np.zeros((RH,CW),'f4'); e8=[int(round(v)) for v in (0,0)]
    for n,g in P.g.items():
        if g.x1<=w.x0 or g.x0>=w.x0+CW: continue
        az=math.radians({'ws':3.,'le':-68.,'ri':140.}[n]); D0=DIST[n]; sx=-CF*(off[0]*math.cos(az)-off[2]*math.sin(az))/D0; sy=CF*off[1]/D0; zm=1+(off[0]*math.sin(az)+off[2]*math.cos(az))/D0; cx,cy=700+CF*(az-R.AZ0),R.HZY-60          # the glass is near: it slides when the head moves
        def put(src,dst,k):
            M=np.float32([[zm,0,(g.x0+k/2-cx)*zm/k+(cx+sx-w.x0-k/2)/k+.0],[0,zm,(g.y0+k/2-cy)*zm/k+(cy+sy-k/2)/k]]); np.maximum(dst,cv2.warpAffine(src,M,(dst.shape[1],dst.shape[0]),flags=cv2.INTER_LINEAR),out=dst)
        put(g.now(),h,1); put(g.f*(1. if n=='ws' else .30),f,4)
        if n=='ws' and GL.phase(t)>0 or n=='ws': m,e=g.blades(t); put(m,bl_m,1); put(e,bl_e,1)
    hs=G(h,1.0); gx=cv2.Sobel(hs,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(hs,cv2.CV_32F,0,1,ksize=3)/8; cov=np.clip(G((h>0).astype('f4'),.95)*1.05,0,1); q4=dn(I,4); B=G(q4,2.2); B2=G(B,16); k=210.; mx=(np.clip(XX-gx*k*1.1,0,CW-1)/4).astype('f4'); my=(np.clip(YY-gy*k*1.7,0,RQ*4-1)/4).astype('f4'); D1=cv2.remap(B,mx,my,cv2.INTER_LINEAR); eg=np.clip(np.hypot(gx,gy)*1.35,0,1); wd=up(B2)
    D1=(D1*1.05+wd*.30)*(1-.55*eg[...,None]**2)+(np.clip(-gy*1.6-.25*gx,0,1)**3)[...,None]*ins; F=np.clip(up(f,cv2.INTER_CUBIC),0,1)[...,None]; wv=til(SW2,t*5,0,w); bl=up(cv2.remap(B,(X4/4-.5+wv*1.6*f*2).astype('f4'),(Y4/4-.5+wv*2.5*f*2).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)); O=(I*(1-F)+(bl*.80+wd*.20)*F)*(1-.92*cov[...,None])+D1*.92*cov[...,None]+wd*.022; m=G(bl_m,.9)[...,None]; return O*(1-.985*m)+m*(wd*.05+COL(.0011,.0014,.0019))+G(bl_e,.8)[...,None]*(wd*.30+COL(.002,.0026,.0034))
if __name__=='__main__':
    import sys,time; P=Panes(); t0=time.time(); [P.step() for _ in range(30)]; print('step ms',round((time.time()-t0)/30*1000,1)); o=[]
    for t,yaw in ((1.,3),(1.4,-60),(133.5,3),(26.,150)):
        t0=time.time(); w=window(yaw); a=time.time(); I=outside(t,int(t*30),w); b=time.time(); O=through(I,w,P,t,COL(.02,.025,.03),(0,0,0)); print(t,yaw,'window',round(a-t0,2),'outside',round(b-a,2),'glass',round(time.time()-b,2)); o.append((np.clip(1-np.exp(-2.2*O),0,1)**(1/2.2)*255).clip(0,255).astype('u1')[...,::-1][300:])
    cv2.imwrite('o6.jpg',np.vstack([np.hstack(o[:2]),np.hstack(o[2:])])[::2,::2],[1,92])
