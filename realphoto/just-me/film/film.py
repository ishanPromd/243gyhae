"""The picture of "Just Me": one unbroken look through the driver's eyes.  python film.py still T.. OUT.jpg | part FIRST LAST OUT.mp4"""
import sys,os,json,math,time,subprocess; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import numpy as np,cv2,tl as T
cv2.setNumThreads(1); import road as R,glass as GL,ui; from road import CW,CH,CF,RH,LED,AMB,COL,project,beam,HL,HZ as HZP; from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920; FPS=T.FPS; HZ=.706; A,E=T.AT,T.END; CAP=json.load(open(os.path.join(HERE,'caps.json'))); G=GL.G; ss=GL.ss; TOR=COL(1.,.97,.90)
ip=lambda t,P:float(np.interp(t,[p[0] for p in P],[p[1] for p in P])); st=lambda t,a,b:float(ss(np.float64(t),a,b)); P_=lambda n:os.path.join(HERE,n)
def ez(t,P):
    for (a,x),(b,y) in zip(P,P[1:]):
        if t<=b: return x+(y-x)*st(t,a,b) if t>a else x
    return P[-1][1]
Z=np.load(P_('road.npz')); SH,SZ,SM,FH,FZ,AL,D,SKY,VEG,PUD=[Z[k] for k in 'SH SZ SM FH FZ al D sky veg pud'.split()]; SZ=SZ*.55; yy,xx=GL.yy,GL.xx
C=np.load(P_('cab.npy')).astype('f4'); CA=np.load(P_('cab_a.npy')).astype('f4'); GR='amb disp clu btn hazb haz head dome torch torch2 rear'.split(); L={g:C[i] for i,g in enumerate(GR)}; del C; [L.__setitem__(g,L[g]*np.concatenate([.30+.70*CA[:RH],np.ones((CH-RH,CW),'f4')])[...,None]) for g in ('disp','clu')]; Q=np.load(P_('cab_q.npz'))
AW=CA[:RH,:,None]; OPEN=1-AW
# ---------- light over time ----------
def haz(t):
    if t>=T.ROLL: return 0.
    p=t%HZ; return float(np.clip(p/.05,0,1)*np.clip(1-(p-.33)/.10,0,1)**1.5)
head=lambda t:float((1-st(t,T.LIGHTS,T.LIGHTS+.16)) if t<T.START else st(t,T.START+.50,T.START+.62)*(1-.35*math.exp(-((t-T.START-.72)/.05)**2)))
dome=lambda t:st(t,T.OPEN,T.OPEN+.12)*(1-st(t,T.SHUT+.35,T.SHUT+1.75)); mph=lambda t:max(0.,min(13.,(t-T.ROLL-.25)*5.4)) if t>T.ROLL else 0.
VT=26.; ty=lambda t:(t-T.PASS)*VT                                                        # the truck's front, metres ahead of us (0: level with our heads)
def bright(t):                                                                           # how strongly its lamps light us and the mist, 0..1
    y=ty(t); return 0. if t<T.PASS-9 or y>2.4 else float(1/(1+(abs(y)/14.)**1.7))
seenm=lambda t:st(t,T.TORCH,T.TORCH+.04)*(1-st(t,T.GONE-.25,T.GONE)) if T.TORCH<t<T.GONE else 0.
def aim(t): return 1-.80*st(t,A['d24']-.45,A['d24']+.75) if t<T.CLICK+.2 else .2
def _ex():
    e=1.; o=[]
    for i in range(int(T.DUR*FPS)+2):
        t=i/FPS; g=1.; g=1.18 if head(t)<.5 else g; g=.80 if bright(t)>.35 else g; g=.92 if seenm(t)>0 else g; g=.95 if dome(t)>.2 else g; e+=(g-e)*(1/FPS)/(.12 if g<e else .60); o.append(e)
    return o
EX=_ex()
# ---------- your head ----------
c_=A['m01']; k_=T.CLICK
YW=[(0,0),(3.4,0),(9,-.6),(20,.8),(T.PASS-3.2,.3),(T.PASS-2.3,6.6),(T.PASS-.55,6.8),(T.PASS+.12,-3.6),(T.PASS+1.3,-1.0),(T.LAMP-.2,-.4),(T.LAMP+1.2,0),(A['n14']-.2,0) if 'n14' in A else (75,0),(84,.4),(90.2,.2),(91.5,-10.),(94.7,-10.),(96.2,0),(108,.8),(T.BREATH-.6,.2),(T.BREATH+1.2,1.2),(T.SEEN,.2),(T.SEEN+.25,.3),(A['d24']-.3,.4),(A['d24']+2.0,6.4),(k_-.1,6.8),(k_+.42,-10.4),(k_+1.30,-10.6),(k_+1.75,-5.2),(T.RUN,-5.0),(T.OPEN+.5,-1.2),(T.OPEN+1.4,.3),(T.SIT,.3),(T.SHUT,.2),(T.PICK,-.6),(T.START,-1.2),(T.ROLL,-.2),(T.DUR,0)]
PT=[(0,.2),(3.4,.2),(9,-.2),(T.PASS-3.2,.4),(T.PASS-2.3,6.4),(T.PASS-.55,6.6),(T.PASS+.12,1.0),(T.LAMP,.4),(T.LAMP+1.2,1.2),(84,1.0),(90.2,.6),(91.5,-4.2),(94.7,-4.4),(96.2,.8),(T.BREATH+1.2,2.0),(T.SEEN,1.6),(T.SEEN+.16,3.4),(T.SEEN+.8,2.4),(A['d24']-.3,2.2),(A['d24']+2.0,5.8),(k_-.1,6.2),(k_+.42,-4.0),(k_+1.30,-4.0),(k_+1.75,.8),(T.OPEN+.5,1.5),(T.OPEN+1.4,.6),(T.PICK,-.2),(T.START,-.6),(T.ROLL,.8),(T.DUR,1.)]
FC=[(0,838),(3.5,842),(20,880),(T.PASS-3.2,860),(T.PASS-2.3,1130),(T.PASS-.55,1170),(T.PASS+.12,850),(T.LAMP,850),(T.LAMP+8,905),(84,930),(90.2,930),(91.5,1240),(94.7,1280),(96.2,905),(T.BREATH,925),(T.WIPE2,905),(T.SEEN,900),(T.SEEN+.16,838),(A['d24']-.3,880),(A['d24']+2.0,1110),(k_-.1,1150),(k_+.42,1230),(k_+1.30,1250),(k_+1.75,900),(T.OPEN+1.4,845),(T.SIT,845),(T.SHUT,852),(T.START,900),(T.ROLL,870),(T.DUR,880)]
for q in (YW,PT,FC): q.sort()
def shake(t):
    x=y=r=0.
    for a,ax,ay,f,d in ((T.REACH,1.5,2.5,1.5,.7),(T.REACH+1.1,-1,1.8,1.6,.6),(T.LOCK,.6,1.2,7,.12),(T.HIT[0],2.,9,5.5,.22),(T.HIT[1],-3,8,5.5,.22),(T.SEEN+.05,-5,-13,1.3,.4),(k_+.5,-1.5,1.5,2.,.5),*((q,-5,2,8.,.13) for q in T.KNOCK),(T.RUN+.1,4,4,1.8,.5),(T.OPEN+.35,9,-7,1.5,.7),(T.SIT+.75,-10,9,1.4,.8),(T.SHUT,6,5,4.5,.25),(T.PICK,2,1,1.5,.5),(T.START+.35,2,3,8,.3),(T.ROLL+.2,0,6,1.2,.8)):
        if t>a: q=t-a; w=math.exp(-q/d)*math.sin(2*math.pi*f*q); x+=ax*w; y+=ay*w
    if t>T.START+.3: x+=.35*math.sin(t*171); y+=.45*math.sin(t*147)
    q=t-T.PASS                                                                          # the truck: first a hum you can see, then the push of the air, then it rattles away
    if -4<q<3.5:
        g=.35*math.exp(-((q+.9)/1.1)**2)+1.*math.exp(-((q-.28)/.34)**2)+.22*math.exp(-max(0,q-.5)/.8)*(q>.5); g*=1.45; x+=g*(3.2*math.sin(t*83)+2.0*math.sin(t*131+1)); y+=g*(4.6*math.sin(t*97+.4)+2.6*math.sin(t*151))
        if q>-.05: w=math.exp(-max(0,q)/.55)*math.sin(2*math.pi*1.55*(q+.05)); x+=26*w; r+=.9*w; y+=8*math.exp(-max(0,q)/.4)*math.sin(2*math.pi*2.3*(q+.05))
    return x,y,r
breath=lambda t:(.9+1.5*st(t,T.SEEN,T.SEEN+.3)*(1-st(t,T.OPEN,T.OPEN+1.)))*(1-.55*st(t,T.OPEN,T.OPEN+1.))
def view(t):
    b=breath(t); n=lambda a,f,p:a*(math.sin(t*f+p)+.6*math.sin(t*f*1.71+p*2.3)); ya=ez(t,YW)+n(.10*b,.61,0)+n(.03*b,2.3,1); pi_=ez(t,PT)+n(.12*b,.83,2)+n(.035*b,2.9,3); ro=n(.12*b,.47,4)
    f=ez(t,FC); sx,sy,r=shake(t); y,p=math.radians(ya),math.radians(pi_); my=math.radians(37.6)-math.atan(W/2/f)-.012; mp=math.radians(51.6)-math.atan(H/2/f)-.012; y=min(max(y,-my),my); p=min(max(p,-mp),mp); q=math.radians(ro+r)
    Ry=np.array([[math.cos(y),0,math.sin(y)],[0,1,0],[-math.sin(y),0,math.cos(y)]]); Rx=np.array([[1,0,0],[0,math.cos(p),-math.sin(p)],[0,math.sin(p),math.cos(p)]]); Rz=np.array([[math.cos(q),-math.sin(q),0],[math.sin(q),math.cos(q),0],[0,0,1]]); K=np.array([[CF,0,CW/2-.5],[0,CF,CH/2-.5],[0,0,1]]); Kf=np.array([[f,0,W/2-.5+sx],[0,f,H/2-.5+sy],[0,0,1]]); return K@Ry@Rx@Rz@np.linalg.inv(Kf)       # final pixel -> canvas pixel; pitch>0 looks up
# ---------- weather ----------
rg=np.random.default_rng(21); tile=lambda s,k:(lambda q:(q-q.mean())/q.std())(np.real(np.fft.ifft2(np.fft.fft2(rg.normal(size=(480,540)))*np.exp(-2*(np.pi*s)**2*(np.fft.fftfreq(480)[:,None]**2*k+np.fft.fftfreq(540)[None]**2)))).astype('f4'))
FOG=(tile(26,.35)*.65+tile(9,.45)*.35).astype('f4'); SW1,SW2=tile(14,1.),tile(5,1.); up=lambda x,i=cv2.INTER_LINEAR:cv2.resize(x,(CW,RH),interpolation=i); dn=lambda x,k:cv2.resize(x,(x.shape[1]//k,x.shape[0]//k),interpolation=cv2.INTER_AREA); RQ,CQ=RH//4,CW//4
FH4,FZ4=cv2.resize(FH,(CQ,RQ),interpolation=cv2.INTER_AREA),cv2.resize(FZ,(CQ,RQ),interpolation=cv2.INTER_AREA); x4,y4=[q.astype('f4') for q in np.meshgrid(np.arange(CQ)*4+2.,np.arange(RQ)*4+2.)]
def fog(t,k): a=np.roll(FOG,(int(t*2.1),int(t*9*k)),(0,1))[:RQ,:CQ]; return np.clip(.80+.38*a,.05,2.2)
NB=[np.random.default_rng(900+i).normal(size=(H*2//3,W*2//3,3)).astype('f4') for i in range(9)]
def glow(I,c,r,g,col,veil=1.,streak=None):
    """a lamp that shines at us: a hard core, a halo in the wet air, streaks from the wiper film"""
    m=int(min(1500,r*60)); x0,x1,y0,y1=max(0,int(c[0]-m)),min(CW,int(c[0]+m)),max(0,int(c[1]-m)),min(I.shape[0],int(c[1]+m))
    if x1<=x0 or y1<=y0: return I
    X,Y=xx[y0:y1,x0:x1]-c[0],yy[y0:y1,x0:x1]-c[1]; q=np.sqrt(X*X+Y*Y); v=6*ss(-q,-r*1.15,-r*.8)+1.0*np.exp(-q/(r*1.5))+veil*(.050*np.exp(-q/(r*4.5))+.0040*np.exp(-q/(r*15)))
    if streak is not None: u=X*math.cos(streak)+Y*math.sin(streak); w=-X*math.sin(streak)+Y*math.cos(streak); v=v+.10*np.exp(-np.abs(u)/(r*6.))*np.exp(-(w/(r*.16+np.abs(u)*.05))**2)
    I[y0:y1,x0:x1]+=(g*v)[...,None]*col; return I
def rain(I,t,i,h,z,tr,tor):
    """every drop in the beam is lit by the lamps it falls through"""
    r=np.random.default_rng(5000+i); n=1500; Zz=2.2+17*r.random(n)**1.35; X=r.uniform(-1,1,n)*Zz*.95; Y=r.uniform(-1.1,.62*Zz+.3,n); P=np.stack([X,Y,Zz],-1); g=np.zeros((n,3))
    for l in HL: V=P-COL(*l); q=(V**2).sum(-1); g+=(h*5.*beam(V/np.sqrt(q)[:,None])/np.maximum(q,.6))[:,None]*LED
    for l in HZP: V=P-COL(*l); q=(V**2).sum(-1); g+=(z*.026/np.maximum(q,.5))[:,None]*AMB
    if tr>0: g+=(tr*.12*np.exp(-Zz/14))[:,None]*COL(1.,.97,.9)
    if tor>0: V=P-COL(.4,.25,2.05); q=(V**2).sum(-1); g+=(tor*.05*np.exp(-q/2.2)*(Zz<2.6))[:,None]*TOR
    g+=.0011*COL(.6,.8,1.1); a=project(P); b=project(P+np.array([.012,-.135,0])); S=np.zeros((RH,CW,3),'f4'); k=np.argsort(-g.sum(1))[:620]
    for j in k:
        w=4.2/Zz[j]; cv2.line(S,(int(a[0][j]*8),int(a[1][j]*8)),(int(b[0][j]*8),int(b[1][j]*8)),tuple(float(v) for v in g[j]*min(.8,w/1.6+.2)),1,cv2.LINE_AA,3)
    I+=G(S,.8); m=150; Zz=2.4+16*r.random(m)**1.5; x,y=project(np.stack([r.uniform(-6,3.2,m),np.full(m,-1.225),Zz],-1)); M=np.zeros((RH,CW),'f4')
    for a_,b_,q in zip(x,y,Zz): cv2.ellipse(M,(int(a_*8),int(b_*8)),(int(8*(9/q+1)),int(8*(3/q+.6))),0,0,360,float(r.uniform(.3,1.)),-1,cv2.LINE_AA,3)
    I[880:]+=G(M,.8)[880:,:,None]*(SH[880:]*h*1.6+SZ[880:]*z*1.3); return I
# ---------- the road ----------
_dw=None
def road(t,h,z):
    s=max(0,t-T.ROLL-.25)**2*5.4*.447/2 if t>T.ROLL else 0.
    if s<=0: return SH*h+SZ*z+SM*1.7
    P=R.d*np.minimum(D,300)[...,None]; q=P+np.array([0,0,s],'f4'); q[...,2]=np.maximum(q[...,2],.3); mx,my=project(q); f=1-SKY; mx=np.clip(xx+(mx-xx)*f,0,CW-1).astype('f4'); my=np.clip(yy+(my-yy)*f,0,RH-1).astype('f4'); a=cv2.remap(AL,mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); r=np.clip(a/np.maximum(AL,.004),.15,6)*f[...,None]+SKY[...,None]; return SH*h*r+SZ*z*r+SM*1.7
def paste(I,f,cols,wash=1.):
    """a rendered figure or vehicle over the road; cols: colour of each of its light layers; wash<1: paler paint"""
    d=np.load(f)
    if 'a' not in d.files: return I,d
    x0,x1,y0,y1=d['box']; w,h=x1-x0,y1-y0; y2=min(y1,RH); z=lambda q:cv2.resize(q.astype('f4'),(w,h),interpolation=cv2.INTER_CUBIC)[:y2-y0]; a=np.clip(z(d['a']),0,1)[...,None]; c=sum((lambda q:q if wash>=1 else q*wash+(q@COL(.2126,.7152,.0722))[...,None]*(1-wash))(z(d[g]))*k for g,k in cols.items() if g in d.files); I[y0:y2,x0:x1]=I[y0:y2,x0:x1]*(1-a)+np.maximum(c,0); return I,d
def far_man(t): q=t-T.LAMP; z=96-1.17*q; ph=q*2*math.pi*.86; return z,-1.6+.35*math.sin(q*.13)+.012*q,ph
OFF=T.BREATH-1.15; RUN0=T.OPEN+.85
def pool(x,z,rx,rz,g):
    d=R.d; k=np.where(d[...,1]<-.004,1.225/np.maximum(-d[...,1],.004),1e4); return ((g*np.exp(-((d[...,0]*k-x)/rx)**2-((d[...,2]*k-z)/rz)**2)*(1-VEG))[...,None]*AL*TOR)
def runner(I,x,z,ph,who,h,hz,run=1.):
    """somebody seen from behind; the cycle was rendered once"""
    f=P_(f'run/{who}{int(ph/(2*math.pi)*14)%14:02d}.npz' if run>.3 else f'run/{who}s.npz')
    if not os.path.exists(f): return I
    d=np.load(f); s=CF/z/float(d['px']); a=d['a'].astype('f4'); hh,ww=a.shape; ox,oy=project(np.array([x,-1.225,z])); M=np.float32([[s,0,ox-ww/2*s],[0,s,oy-float(d['foot'])*s]]); x0,x1,y0,y1=max(0,int(ox-ww/2*s)-2),min(CW,int(ox+ww/2*s)+3),max(0,int(oy-hh*s)-2),min(RH,int(oy+(hh-float(d['foot']))*s)+3)
    if x1-x0<3 or y1-y0<3: return I
    M[:,2]-=[x0,y0]; k=max(1,int(round(1/s/1.6))); w=lambda q:cv2.warpAffine(G(q.astype('f4'),.42/s) if s<.8 else q.astype('f4'),M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR); a=np.clip(w(a),0,1)[...,None]; c=w(d['haz'])*AMB*(hz*1.6/(z*z*.25+1))+w(d['head'])*LED*(h*60/(z*z+60))+w(d['amb'])*COL(.55,.8,1.15)*.012; I[y0:y1,x0:x1]=I[y0:y1,x0:x1]*(1-a)+c*(a>0); return I
def outside(t,i):
    h,z=head(t),haz(t); tr=bright(t); I=road(t,h,z).astype('f4'); q=t-T.PASS
    if h>.02:                                                                            # wind in the leaves
        k=1.+3.5*math.exp(-((q-.7)/.7)**2); a=np.roll(SW1,(int(t*7),int(t*23)),(0,1))[:RQ,:CQ]*2.0+np.roll(SW2,(-int(t*16),int(t*41)),(0,1))[:RQ,:CQ]*.8; dx=up(a*(.55+.45*math.sin(t*.9))*k)[150:960]*VEG[150:960]*(1-SKY[150:960]); I[150:960]=cv2.remap(I[150:960],(xx[150:960]+dx).astype('f4'),(yy[150:960]-150+dx*.3).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    F=(FH4*fog(t,1.)*.62*h)[...,None]*LED+(FZ4*fog(t*.8+40,.7)*.0050*z)[...,None]*AMB
    if tr>0 or 0<=q<9:                                                                   # its headlights sweep the road and the trees, its spray hangs in the air
        y=ty(t); g=tr if q<0 else math.exp(-max(0,q-.1)/.55); lx=-2.5; F+=(g*.16*np.exp(-((x4-420)/420)**2)*np.exp(-((y4-900)/170)**2)*fog(t*3,2.))[...,None]*COL(1.,.97,.9); az=np.degrees(np.arctan2(R.d[...,0]-(lx/18 if q<0 else 0),R.d[...,2])); I+=(AL*(1-SKY)[...,None]*(g*.55*np.exp(-((az+6)/16)**2)*np.exp(-np.maximum(0,D-14)/38.)*(.35+.65*(D>5)))[...,None])*COL(1.,.97,.9)
        if q>.15: w=math.exp(-(q-.15)/1.5); ph=fog(t*4,1.5); spr=np.exp(-((x4-(520+min(1,q/2.5)*130))/(330-60*min(1,q/3)))**2)*np.exp(-((y4-860)/130)**2)*np.clip(ph,0,2)*w; F+=(spr*.085)[...,None]*(LED*h*.8+COL(.5,.6,.7)*.05+AMB*z*.12)
    I+=up(F)
    f=P_(f'truck/{i:05d}.npz')
    if os.path.exists(f):
        I,d=paste(I,f,dict(amb=COL(.6,.85,1.2)*.013,head=LED*h*.80,haz=AMB*z*.5,mark=COL(1.,.33,.04)*1.,tail=COL(1.,.02,.008)*1.5),wash=.38); 
        for x,y,r in np.atleast_2d(d['tails']): 
            if r>0: I=glow(I,(x,y),max(1.6,r),.50*min(1,r/3+.35),COL(1.,.035,.015),1.4)
    elif q>1.8:
        y=ty(t)-17
        if y>0:
            for sg in (-1,1): x,yp=project(np.array([-2.5+sg*1.05,-.25,y])); g=.5*math.exp(-y/62.)*(1-st(t,T.PASS+7,T.PASS+8.5)); I=glow(I,(float(x),float(yp)),1.7,g,COL(1.,.035,.015),1.5) if g>.004 else I
    a,b=A['d07']+.9,A['n07']+1.9
    if a<t<b:                                                                            # an animal at the edge of the road
        k=st(t,a,a+.25)*(1-st(t,b-.18,b)); k*=0. if abs(t-(a+1.75))<.07 or abs(t-(a+2.05))<.06 else 1.; w=2.1*(1-.75*st(t,b-.35,b)); x,y=project(np.array([4.1,-.72,15.])); x,y=float(x)+2.5*math.sin(t*.8)+5*st(t,b-.5,b),float(y)+1.2*math.sin(t*1.3)
        for sg in (-1,1): u=np.hypot(xx-x-sg*w,(yy-y)*1.1)[800:1050,700:1200]; I[800:1050,700:1200]+=(k*(1.6*np.exp(-(u/1.35)**2)+.05*np.exp(-u/6)))[...,None]*COL(.62,1.,.72)
    if T.LAMP<t<OFF+.05:
        zf,xf,ph=far_man(t); sw=math.sin(ph); on=st(t,T.LAMP,T.LAMP+.5)*(1-st(t,OFF,OFF+.04)); hx,hy=project(np.array([xf+.30+.10*sw,-1.225+.95+.05*abs(math.cos(ph))+.05*sw,zf])); hx,hy=float(hx),float(hy); I=runner(I,xf,zf,ph,'w',h,z)
        a=.62+.38*math.cos(ph-.7); r_=2.2+70/(zf+4); g=on*(.42+.62*a)*(.75+.25*math.sin(t*1.7)); I+=pool(xf-.2+.5*sw,max(2.5,zf-5.5),1.3,3.2,on*3.0/(1+zf*.02)); I=wetline(I,(hx,hy),r_,g*(1.+14/zf)); I=glow(I,(hx,hy),r_,g,TOR,1.25)
    FL=None; tor=0.; f=P_(f'man/{i:05d}.npz')
    if T.WIPE2<t<T.GONE+.1 and os.path.exists(f):
        on=st(t,T.TORCH,T.TORCH+.035); am=aim(t); bk=COL(1.,.30,.035); I+=up((np.exp(-((x4-770)/300)**2)*np.exp(-((y4-800)/240)**2)*(.012+.075*z)*fog(t,.6))[...,None]*bk+(np.exp(-((x4-780)/360)**2-((y4-760)/260)**2)*.010)[...,None]*COL(.6,.85,1.15))       # the lit mist behind him
        J=I; I,d=paste(I.copy(),f,dict(amb=COL(.6,.85,1.2)*.030,haz=AMB*(.95*z+.02),rim=AMB*(.42*z+.03)+COL(.6,.85,1.2)*.012,spill=TOR*(.20*on*(1.2-.5*am)))); tor=on; k=st(t,T.WIPE2+.04,T.WIPE2+.34); I=I if k>=1 else J*(1-k)+I*k; c=d['lens']; FL=((float(c[0]),float(c[1])),20/float(c[2]),on*am)
    I=rain(I,t,i,h,z,tr if q<.3 else .5*math.exp(-q/.4),tor)
    if T.GONE-.1<t<RUN0+.5: g=st(t,T.GONE-.1,T.GONE+.25)*(1-st(t,RUN0-.1,RUN0+.5))*(.8+.2*math.sin(t*9.)); I+=up((g*.055*np.exp(-x4/260.)*np.exp(-((y4-800)/420)**2))[...,None]*TOR)        # he is at your door
    if t>RUN0:
        q=t-RUN0; z1=min(46.,2.6+1.2*q+4.1*max(0,q-.35)*min(1,.35+q*.3)); z2=min(47.5,z1+.9); stop=st(z1,42,46); ph=q*2*math.pi*1.42; ph2=ph+1.9; bk=st(t,T.START+1.0,T.START+2.2); s=max(0,t-T.ROLL-.25)**2*5.4*.447/2 if t>T.ROLL else 0.; z1-=s; z2-=s; x1=ip(q,[(0,-2.2),(.8,-1.6),(3,-1.0),(8,-.6)]); x2=ip(q,[(0,-3.0),(.8,-2.3),(3,-.2),(8,.4)]); rn=1-stop
        I+=pool(x2+.2*math.sin(ph2),z2+4.5,1.2,2.8,5.*(1-bk)/(1+z2*.03)); I=runner(I,x2,z2,ph2,'m',h,z,rn); hx,hy=project(np.array([x2+.38,-.2+.05*math.sin(ph2)*rn,z2])); hx,hy=float(hx),float(hy); r_=1.8+22/(z2+4); g=.07*(1-bk)*(.6+.4*math.sin(ph2))+.62*bk; I=wetline(I,(hx,hy),r_,g); I=glow(I,(hx,hy),r_,g,TOR,1.1); I=runner(I,x1,z1,ph,'d',h,z,rn)
    if FL and FL[2]>0: I=glow(I,FL[0],FL[1],FL[2]*.95,TOR,.55*FL[2]+.1,2.2)
    return I
def wetline(I,c,r,g): I[900:]+=(g*np.exp(-((xx[900:]-c[0])/(5+r*.3+.10*np.maximum(yy[900:]-914,0)))**2)*np.exp(-np.maximum(yy[900:]-914,0)/(110.+r*3))*(yy[900:]>914)*(~VEG[900:])*(.10+.12*PUD[900:]))[...,None]*TOR; return I
def through(I,g,t,ins):
    """look at I through the water: every drop holds a small upside-down picture. ins: light from inside the car on the drops"""
    h=g.now(); hs=G(h,1.0); gx=cv2.Sobel(hs,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(hs,cv2.CV_32F,0,1,ksize=3)/8; cov=np.clip(G((h>0).astype('f4'),.95)*1.05,0,1); q4=dn(I,4); B=G(q4,2.2); B2=G(B,16); k=210.; mx=(np.clip(xx-gx*k*1.1,0,CW-1)/4).astype('f4'); my=(np.clip(yy-gy*k*1.7,0,RH-1)/4).astype('f4'); D_=cv2.remap(B,mx,my,cv2.INTER_LINEAR); eg=np.clip(np.hypot(gx,gy)*1.35,0,1); wd=up(B2)
    D_=(D_*1.05+wd*.30)*(1-.55*eg[...,None]**2)+(np.clip(-gy*1.6-.25*gx,0,1)**3)[...,None]*ins; f=np.clip(up(g.f,cv2.INTER_CUBIC),0,1)[...,None]; wv=np.roll(SW2,(int(t*5),0),(0,1))[:RQ,:CQ]; bl=up(cv2.remap(B,(x4/4+wv*1.6*g.f*2).astype('f4'),(y4/4+wv*2.5*g.f*2).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)); O=(I*(1-f)+(bl*.80+wd*.20)*f)*(1-.92*cov[...,None])+D_*.92*cov[...,None]+wd*.022; m,e=GL.blades(t); m=G(m,1.1)[...,None]; return O*(1-.985*m)+m*(wd*.05+COL(.0011,.0014,.0019))+G(e,.9)[...,None]*(wd*.30+COL(.002,.0026,.0034))
# ---------- the two screens ----------
def _q(n,w,h):
    q=Q[n]; x0,y0=np.floor(q.min(0)).astype(int)-3; x1,y1=np.ceil(q.max(0)).astype(int)+4; return dict(M=cv2.getPerspectiveTransform(np.float32([[0,0],[w,0],[w,h],[0,h]]),(q-[x0,y0]).astype('f4')),b=(x0,x1,y0,y1),s=(w,h))
QD,QC=_q('disp',648,392),_q('clu',584,208); UC={}
def scr(kind,key,make,Qd):
    if (kind,key) not in UC:
        for k in [k for k in UC if k[0]==kind][:-3]: UC.pop(k)
        u=cv2.resize(make(),Qd['s'],interpolation=cv2.INTER_AREA).astype('f4'); x0,x1,y0,y1=Qd['b']; m=cv2.warpPerspective(np.ones((Qd['s'][1]*2,Qd['s'][0]*2),'f4'),Qd['M']@np.diag([.5,.5,1.]),(x1-x0,y1-y0),flags=cv2.INTER_AREA); UC[kind,key]=(cv2.warpPerspective(G(u,.45),Qd['M'],(x1-x0,y1-y0),flags=cv2.INTER_CUBIC),m[...,None],u.mean((0,1)))
    return UC[kind,key]
CALL0=134; ck=lambda t:'2:%02d'%(47+int((t+18)//60))
def screens(t):
    s=CALL0+int(t); hz=haz(t)>.4; b=(1,0,1,0,0); m='key'; gear='P'; on=True
    if T.LOCK<t<T.LOCK+2.6: m='lock'
    if T.LIGHTS+.1<t<T.LIGHTS+3.2: m='light'
    fl=False
    if t>T.CLICK: b=(1,0,2,0,0); m='belt'; fl=int((t-T.CLICK)/.28)%2==1 and t<T.RUN+2
    if t>T.RUN: b=(2,0,2,0,0)
    if t>T.OPEN+.1: m='door'; b=(0,0,2,0,0)
    if t>T.SHUT+.5: m='key'; b=(2,0,0,0,0)
    if t>T.BUCKLE: b=(1,0,0,0,0)
    if t>T.PICK+1.6: m='keyok'
    if t>T.ROLL-.2: gear='D'
    kc=(int(mph(t)),b,hz,m,fl,gear,ck(t)); c=scr('c',kc,lambda:ui.clu(kc[0],b,hz,m,fl,gear,True,kc[6]),QC)
    mode='call'; sp=not(T.EAR<t<T.RUN+.4); stars=0; o1,o2=A['r01'],A['o03']                          # the survey belongs to the recorded voice
    if t>o1-.12: mode='survey'; stars=5 if t>o2+.45 else 0
    kd=(mode,s//60,s%60,ck(t),sp,stars); d=scr('d',kd,lambda:ui.disp(mode,s//60,s%60,kd[3],sp,stars=stars),QD); return c,d
# ---------- the mirror ----------
MB=(690,1400,440,720); MK=json.load(open(P_('mirror.json'))) if os.path.exists(P_('mirror.json')) else {}; MC={}
from car import EYE as EY3; import mathutils as mu
_Mp=mu.Vector((-.005,.475,1.352)); _Tg=mu.Vector((-.06,-1.60,1.235)); _n=((EY3-_Mp).normalized()+(_Tg-_Mp).normalized()).normalized(); EYN=np.array(EY3)
def inmirror(p): p=np.array(p,float); n=np.array(_n); q=p-2*n*((p-np.array(_Mp))@n)-EYN; x,y=project(np.array([q[0],q[2],q[1]])); return float(x),float(y)
def mirror(t,i):
    k=MK.get(str(i))
    if k is None: return None
    if k not in MC:
        while len(MC)>3: MC.pop(next(iter(MC)))
        f=P_(f'back/m{k}.npz')
        if not os.path.exists(f) and os.environ.get('DRAFT'): v=lambda q:np.array([int(x) for x in q.split('_')]); f=P_('back/m'+min((q[1:9] for q in os.listdir(P_('back')) if q[0]=='m' and q[-4:]=='.npz' and len(q)==13),key=lambda q:np.abs(v(q)-v(k)).sum())+'.npz')
        d=np.load(f); MC[k]={g:d[g] for g in d.files}
    return MC[k]
SWP=[(float(np.load(P_(f'back/s{j:02d}.npz'))['y']),np.load(P_(f'back/s{j:02d}.npz'))['truck']) for j in range(64) if os.path.exists(P_(f'back/s{j:02d}.npz'))]
def sweep(t):
    y=ty(t)
    if not SWP or t<T.PASS-9 or y>1.6: return None
    ys=[q[0] for q in SWP]; j=int(np.clip(np.searchsorted(ys,y)-1,0,len(ys)-2)); f=float(np.clip((y-ys[j])/(ys[j+1]-ys[j]),0,1)); a=1 if y<.8 else max(0,1-(y-.8)/.8); return (SWP[j][1]*(1-f)+SWP[j+1][1]*f)*a*min(1.,(t-T.PASS+9)/2)
MM=cv2.getPerspectiveTransform(np.float32([[0,0],[1,0],[1,1],[0,1]]),np.float32([[0,0],[1,0],[1,1],[0,1]])); mx_,my_=[q.astype('f4') for q in np.meshgrid(np.arange(MB[0],MB[1]),np.arange(MB[2],MB[3]))]
def behind(t):
    """what the back window shows"""
    z=haz(t); tr=bright(t); v=(my_-470)/150; I=(.0075+.004*np.exp(-((v-.55)/.35)**2))[...,None]*COL(.6,.85,1.2)+(z*.030*np.exp(-((v-1.05)/.55)**2))[...,None]*AMB*1.3; y=ty(t)
    if tr>0 and y<2:
        fg=np.roll(FOG,int(t*30),1)[:MB[3]-MB[2],:540]; fg=cv2.resize(fg,(MB[1]-MB[0],MB[3]-MB[2])); c=[inmirror((-2.65+q*.95,y+0.,1.05)) for q in (-1,1)] if y<-2.2 else []
        if c: mxx=(c[0][0]+c[1][0])/2; myy=(c[0][1]+c[1][1])/2; I+=(np.clip(.85+.15*fg,.3,2)*(.30*tr**.7*np.exp(-np.hypot(mx_-mxx,(my_-myy)*1.2)/(90+420*tr))+.10*tr))[...,None]*COL(1.,.98,.93)
        for x,yy_ in c:
            d=abs(y); r=1.7+46/d; q=np.hypot(mx_-x,my_-yy_); I+=((2.4*min(1,.35+18/d))*(5*ss(-q,-r*1.15,-r*.8)+1.1*np.exp(-q/(r*1.7))+.07*np.exp(-q/(r*6.))))[...,None]*COL(1.,.97,.90)
        for q in (-.95,-.35,.35,.95):
            if y<-8: x,yy_=inmirror((-2.65+q,y,3.7)); u=np.hypot(mx_-x,my_-yy_); I+=(.8*np.exp(-(u/1.5)**2)+.05*np.exp(-u/6))[...,None]*COL(1.,.42,.06)
    return I
# ---------- one frame ----------
FT={}; fo=lambda s,w:FT.setdefault((s,w),ImageFont.truetype(f"{ui.FD}/Inter{'Display' if s>50 else ''}-{w}.otf",s)); OV={}; CY=1232; UPW=((T.PASS-2.75,T.PASS-.3),(T.AT['d24']+1.9,T.CLICK+.15))          # while you look at the mirror the words stand on the road, not on the display
def overlay(t):
    cp=next(((l,x,886 if any(u<(a+e)/2<v for u,v in UPW) else CY) for l,a,e,x in CAP if a<=t<e),None); ti=T.TITLE[0]<=t<T.TITLE[1]; al=round(min(1,(t-T.TITLE[0])/.25,(T.TITLE[1]-t)/.25),2) if ti else 0; key=(cp,al)
    if key not in OV:
        OV.clear(); im=Image.new('RGBA',(W,H),(0,0,0,0)); sh=Image.new('L',(W,H),0); d=ImageDraw.Draw(im); ds=ImageDraw.Draw(sh)
        def mid(tx,y,s,w,col,sw=3): f=fo(s,w); x=540-d.textlength(tx,font=f)/2; ds.text((x,y+2),tx,font=f,fill=int(col[3]*.85),stroke_width=7); d.text((x,y),tx,font=f,fill=col,stroke_width=sw,stroke_fill=(4,6,10,min(210,col[3])))
        if al>0: [mid(l,452+i*78,64,'Bold',(255,255,255,int(255*al))) for i,l in enumerate(('He told them','he was alone.'))]
        if cp:
            who,x,cy=cp; ls=[x]
            if d.textlength(x,font=fo(46,'SemiBold'))>790: w=x.split(); k=min(range(1,len(w)),key=lambda k:abs(len(' '.join(w[:k]))-len(' '.join(w[k:])))); ls=[' '.join(w[:k]),' '.join(w[k:])]
            [mid(l,cy+i*58,46,'SemiBold',dict(n=(176,217,255,255),r=(196,200,208,255),x=(255,136,136,255),m=(255,136,136,255)).get(who[0],(255,255,255,255))) for i,l in enumerate(ls)]
        if al>0 or cp: s=cv2.GaussianBlur(np.asarray(sh).astype('f4')/255,(0,0),9)*.62; q=np.asarray(im).astype('f4')/255; a=q[...,3:]; bb=np.where((s>.004).any(1))[0]; y0,y1=int(bb[0]),int(bb[-1])+1; OV[key]=(y0,y1,q[y0:y1,:,:3],a[y0:y1],s[y0:y1,:,None])
        else: OV[key]=None
    return OV[key]
BLUE=COL(.62,.84,1.18); bk0,bk1=P_('hand'),None
CB={}
def climber(t,i,w):
    """he climbs past your eyes: where he is, how he is lit, and what his shadow does to the car"""
    f=P_(f'climb/{i:05d}.npz')
    if not os.path.exists(f): return None
    if not CB: CB.update(np.load(P_('climb/base.npz')))
    d=np.load(f); m=np.clip(G(d['m'].astype('f4'),1.0),0,1); s_=lambda q:sum(q[g]*np.asarray(w[g],'f4') for g in ('amb','disp','clu','dome','head')); A_,B_=s_(d),s_(CB); a_,b_=A_.mean(-1),B_.mean(-1); W_=((d['m']<.5)&(cv2.dilate(b_,np.ones((7,7)))<.12)).astype('f4'); rt=(G(np.clip((a_+3e-4)/(b_+3e-4),0,1.04)*W_,5.)+.02)/(G(W_,5.)+.02); u=lambda q:cv2.resize(q,(CW,CH),interpolation=cv2.INTER_CUBIC); return np.clip(u(m),0,1)[...,None],np.clip(u(rt),.1,1.04)[...,None],np.maximum(u(G(A_*m[...,None],.7)),0)
HF=sorted(int(f[:5]) for f in os.listdir(P_('hand')) if f[5:]=='.npz') if os.path.isdir(P_('hand')) else []
def hands(t,i):
    if t<T.SHUT+.95 or not HF: return []
    o=[HF[0]]
    if len(HF)>1 and i>=HF[1]: o=[HF[0],min(max(i,HF[1]),HF[-1])]
    return [f for f in (P_(f'hand/{j:05d}.npz') for j in o) if os.path.exists(f)]
def frame(i,gl):
    t=i/FPS; r=np.random.default_rng(70000+i)
    if t>=T.BLACK: return np.zeros((H,W,3),'uint8')
    h,z,dm=head(t),haz(t),dome(t); tr=bright(t); sm=seenm(t); am=aim(t) if sm else 0.; (cu,cm,cc),(du,dmk,dc)=screens(t); gd,gc=1.05,.95; ins=float(dc@COL(.2126,.7152,.0722))*gd*.33*COL(.78,.95,1.15)+BLUE*.004+COL(1.,.97,.92)*dm*.03
    Mt=np.ones(3,'f4'); w=dict(amb=BLUE*.215,disp=dc*gd*5.2+BLUE*.045,clu=cc*gc*4.6,btn=COL(.75,.88,1.)*.085,hazb=COL(1.,1.,1.)*(.35*z+.012),haz=AMB*(z*.085)+BLUE*.002,head=LED*(.085*h)+COL(1.,.97,.9)*(.10*tr if ty(t)>-6 else 0),dome=COL(1.,.97,.93)*dm*.055,torch=TOR*(sm*(.25+.75*am)*.085),torch2=TOR*(st(t,T.GONE,T.GONE+.2)*(1-st(t,T.OPEN+.3,T.OPEN+1.))*.06*(.8+.2*math.sin(t*9))))
    X=np.zeros((CH,CW,3),'f4')
    for g,c in w.items():
        c=np.asarray(c,'f4')
        if c.max()>1e-5: X+=L[g]*c
    s=sweep(t)
    if s is not None: X+=cv2.resize(np.clip(s,0,.75)*COL(1.,.97,.9)*.62,(CW,CH),interpolation=cv2.INTER_CUBIC)
    x0,x1,y0,y1=MB; B=mirror(t,i); mk=L['rear'][y0:y1,x0:x1]
    if B is not None: X[y0:y1,x0:x1]+=sum((B[g]-L[g][y0:y1,x0:x1])*np.asarray(w[g],'f4') for g in ('amb','disp','haz','dome','torch')); mk=B['rear']
    X[y0:y1,x0:x1]+=np.clip(mk/.78,0,1.05)*behind(t)
    for f in hands(t,i):
        d=np.load(f)
        if 'box' not in d.files: continue
        a0,a1,b0,b1=d['box']; z_=lambda q:cv2.resize(q.astype('f4'),(a1-a0,b1-b0),interpolation=cv2.INTER_CUBIC); n_=sum(z_(d[g])*np.asarray(w[g],'f4') for g in w if g in d.files); e=np.minimum(np.minimum(np.arange(a1-a0),np.arange(a1-a0)[::-1])[None]+(99 if a0==0 else 0),np.arange(b1-b0)[:,None]); e=np.clip(e/22.,0,1).astype('f4')[...,None]; X[b0:b1,a0:a1]=X[b0:b1,a0:a1]*(1-e)+n_*e
    cl=climber(t,i,w)
    if cl: X*=cl[1]
    for (u,m,_),Qd,g,k in ((du,dmk,dc),QD,'disp',gd),((cu,cm,cc),QC,'clu',gc):
        a0,a1,b0,b1=Qd['b']; X[b0:b1,a0:a1]+=m*(-np.asarray(w[g],'f4')*np.minimum(L[g][b0:b1,a0:a1],1.)*.98)+u*m*k
    X=np.maximum(X,0); O=through(outside(t,i),gl,t,ins); q=t-T.PASS
    X[:RH]+=O*OPEN
    if cl: X=X*(1-cl[0])+cl[2]
    M=view(t); I=cv2.warpPerspective(X,M,(W,H),flags=cv2.INTER_CUBIC|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE); I=np.maximum(I,0)
    if sm: I=I+(sm*am**2*(.0012+.0115*np.exp(-np.hypot(xx_-660,yy_-640)/230)))[...,None]*TOR
    I*=EX[i]*1.46; b=G(dn(I,4),6); I=I+.085*cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)+.035*cv2.resize(G(dn(b,4),7),(W,H),interpolation=cv2.INTER_CUBIC); I*=VG; I+=COL(.0008,.0011,.0016)
    n=NB[int(r.integers(9))]; n=np.roll(n,(int(r.integers(1280)),int(r.integers(720))),(0,1)); n=n[::-1] if r.random()<.5 else n; n=cv2.resize(np.ascontiguousarray(n),(W,H),interpolation=cv2.INTER_LINEAR); I=np.maximum(I+n*(.0009+.0085*np.sqrt(I))*COL(1.05,.85,1.2),0); o=1-np.exp(-1.7*I); o=np.clip((o**(1/2.2)-.022)/.978,0,1); o=o+.10*o*(1-o)*(o-.35)*4*.5
    ov=overlay(t)
    if ov: a0,a1,c,a,s=ov; o[a0:a1]=o[a0:a1]*(1-s)*(1-a)+c*a
    return (o*255+r.random((H,W,1),dtype='f4')).clip(0,255).astype('uint8')
yy_,xx_=np.mgrid[0:H,0:W].astype('f4'); VG=(1-.26*(((xx_-540)/760)**2+((yy_-900)/1300)**2))[...,None]
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=sorted(float(x) for x in sys.argv[2:-1]); g=GL.Glass(); o=[]; tm=0; k=float(os.environ.get('K','.5'))
        for t in ts:
            i=int(round(t*FPS))
            while g.i<=i: g.step()
            a=time.time(); o.append(cv2.resize(frame(i,g),None,fx=k,fy=k,interpolation=cv2.INTER_AREA)); tm+=time.time()-a
        cv2.imwrite(sys.argv[-1],np.hstack(o)[...,::-1],[1,92]); print('s per frame',round(tm/len(ts),2))
    else:
        a,b=int(sys.argv[2]),int(sys.argv[3]); g=GL.go(a); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','13','-g','30','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[4]+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b):
            if i>a: g.step()
            p.stdin.write(frame(i,g).tobytes())
        p.stdin.close(); assert p.wait()==0; os.replace(sys.argv[4]+'.tmp.mp4',sys.argv[4])
