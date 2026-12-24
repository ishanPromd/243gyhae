"""what each camera sees. python feeds.py NAME OUTDIR | --still NAME t t t"""
import sys,os,subprocess,numpy as np,cv2; from ir import *; import tl as T
from scipy.interpolate import splprep,splev
ss=lambda x,a,b:float(np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1)))
rn=np.random.default_rng(5); NP=[G(rn.normal(size=(H//2,W//2)).astype('f4'),.75) for _ in range(9)]; NP=[cv2.resize(n/n.std(),(W,H),interpolation=cv2.INTER_LINEAR) for n in NP]; FOLD=G(cv2.resize(rn.normal(size=(40,160)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC),5); FOLD/=np.abs(FOLD).max()
NP0=G(cv2.resize(rn.normal(size=(34,27)).astype('f4'),(W,H),interpolation=cv2.INTER_CUBIC),9)+.6
wob=lambda t,s,f=.23: np.sin(t*f*6.28+s)*.6+np.sin(t*f*2.3*6.28+s*2.1)*.3+np.sin(t*f*4.7*6.28+s*3.7)*.1
def spline(p,n=260): p=np.array(p,float); k,_=splprep(np.vstack([p,p[:1]]).T,s=0,per=1); return np.array(splev(np.linspace(0,1,n,endpoint=False),k)).T
def fill(P,soft): m=np.zeros((H,W),'u1'); cv2.fillPoly(m,[np.int32(np.round(np.array(P)*16))],255,cv2.LINE_AA,4); return G(m.astype('f4')/255,soft)
def limb(pts,w,soft):
    m=np.zeros((H,W),'f4')
    for (a,b,wa,wb) in zip(pts[:-1],pts[1:],w[:-1],w[1:]):
        a,b=np.array(a,float),np.array(b,float); d=b-a; n=np.array([-d[1],d[0]])/max(np.hypot(*d),1e-6); q=np.zeros((H,W),'u1'); cv2.fillPoly(q,[np.int32(np.round(np.array([a+n*wa/2,b+n*wb/2,b-n*wb/2,a-n*wa/2])*16))],255,cv2.LINE_AA,4)
        for c,r in ((a,wa/2),(b,wb/2)): cv2.circle(q,tuple(np.int32(np.round(c*16))),int(round(r*16)),255,-1,cv2.LINE_AA,4)
        m=np.maximum(m,q/255.)
    return G(m.astype('f4'),soft)
FRONT=[(.10,.0),(.17,.05),(.20,.45),(.23,.85),(.255,1.15),(.27,1.36),(.225,1.49),(.12,1.555),(.125,1.66),(.105,1.80),(0,1.88),(-.105,1.80),(-.125,1.66),(-.12,1.555),(-.225,1.49),(-.27,1.36),(-.255,1.15),(-.23,.85),(-.20,.45),(-.17,.05),(-.10,.0)]
SIDE=[(.13,.0),(.17,.3),(.18,.65),(.20,.95),(.235,1.2),(.235,1.40),(.17,1.53),(.155,1.64),(.13,1.78),(.03,1.865),(-.08,1.84),(-.135,1.75),(-.135,1.65),(-.09,1.57),(-.17,1.47),(-.215,1.33),(-.20,1.1),(-.17,.9),(-.18,.6),(-.19,.3),(-.18,.0)]
def rot(p,c,a): c=np.array(c); s,k=np.sin(a),np.cos(a); return (p-c)@np.array([[k,s],[-s,k]])+c
def bent(th,neck):
    p=spline(SIDE); w=np.clip((p[:,1]-.72)/.42,0,1); w=w*w*(3-2*w); q=np.array([rot(v,(0,.92),th*k) for v,k in zip(p,w)]); nk=rot(np.array([0.,1.53]),(0,.92),th); h=np.clip((p[:,1]-1.50)/.10,0,1); return np.array([rot(v,nk,neck*k) for v,k in zip(q,h)])
rooms={}
def get(n):
    if n not in rooms: rooms[n]=room(n); rooms[n]['g']=ae(light(rooms[n]))
    return rooms[n]
def dark(I,m,lum,shade=None): s=lum*(1+.55*FOLD) if shade is None else shade; return I*(1-m)+s*m
def eyes(I,x,y,gap,r,g):
    for k in (-1,1): q=np.exp(-((xx-x-k*gap/2)**2+(yy-y-k*.5)**2)/(2*r*r)); I=I+g*q+g*.10*np.exp(-((xx-x-k*gap/2)**2+(yy-y)**2)/(2*(r*4)**2))
    return I
def living(t):
    r=get('living'); I=light(r)*r['g']*1.0
    if t<T.FREEZE1+.3:                                                      # fingers on the edge of the white door from the first picture on; then the head
        lean=ss(t,*T.LEAN); sx=wob(t,1.)*.9; X=704+sx*.5; behind=np.clip((xx-701)/2.2,0,1)*np.clip((779-xx)/2.5,0,1)*np.clip((yy-262)/6,0,1)
        hx=628+lean*96+sx; hy=350+lean*8+wob(t,2.,.17)*.8; a=.10-.42*ss(t,T.LEAN[0]+.9,T.LEAN[1]+.25); P=[(-.135,.02),(-.12,.14),(-.06,.215),(.02,.225),(.10,.18),(.135,.05),(.125,-.07),(.09,-.15),(.20,-.21),(.29,-.32),(.31,-.6),(.32,-1.0),(.32,-1.62),(-.4,-1.62),(-.4,-.3),(-.12,-.17)]
        p=spline(P)*222; hd=np.clip((p[:,1]+34)/20,0,1); c,s=np.cos(a),np.sin(a); hp=np.stack([p[:,0]*c-(p[:,1]+30)*s,p[:,0]*s+(p[:,1]+30)*c-30],-1); p=p*(1-hd[:,None])+hp*hd[:,None]; m=fill(np.stack([hx+p[:,0],hy-p[:,1]],-1),1.5)*behind
        I=dark(I,m*.985,.010); e=ss(t,T.LEAN[0]+1.25,T.LEAN[0]+1.9); hc=(hx+4*np.sin(-a),hy+2)
        if e>0: E=eyes(np.zeros_like(I),hc[0]+4,hc[1]+4,12,1.15,1.15*e); I=I+E*behind
        for i in range(4):
            y0=497+i*11.5+(i==3)*1; L=(17,20,19,14)[i]+ (3*np.sin(t*3.1+i) if lean>.05 and lean<.98 else 0); m=limb([(X+1,y0),(X-L*.55,y0-1.6),(X-L,y0+1.2)],(9.4,8.8,6.4),1.0)*np.clip((706-xx)/2,0,1); I=I*(1-G(m,4)*.30); I=dark(I,m*.97,.020)
    return I
def stairs(t):
    r=get('stairs'); I=light(r)*r['g']*.92
    if t<T.GONE2:
        x,y,s=826+wob(t,.4)*1.2,424,163; p=spline(FRONT)*s; p[:,0]+=wob(t,2.2,.15)*1.3*np.clip(p[:,1]/300,0,1); hd=np.clip((p[:,1]-1.5*s)/(.08*s),0,1); p[:,0]+=hd*(p[:,1]-1.5*s)*.16; vis=np.clip((r['d']-3.55)/.35,0,1)*np.clip((426-yy)/3,0,1); m=fill(np.stack([x+p[:,0],y-p[:,1]],-1),1.6)*vis; I=dark(I,m*.985,.011); I=eyes(I,x+9,y-1.70*s,10,1.15,1.0*ss(t,T.LIVE2+.5,T.LIVE2+1.0))
    if t>=T.COAT:                                                           # too near the lens to be anything but black cloth
        u=(t-T.COAT)/(T.OFF2-T.COAT); x0=690-520*ss(u,0,.85)+14*wob(t*3,1.); edge=x0+90*np.sin(yy/420.+.6)+.18*(yy-600); m=np.clip((xx-edge)/120,0,1); m=m*m*(3-2*m); I=I*(1-.55*ss(u,0,1)); I=I*(1-m)+m*(.014+.020*np.clip(FOLD+.2,0,1))
        if t>T.KNOCK: a=(t-T.KNOCK)/(T.OFF2-T.KNOCK); M_=cv2.getRotationMatrix2D((W/2,H/2),-28*a,1.25+.3*a); M_[:,2]+=[-260*a,-330*a]; I=cv2.warpAffine(I.astype('f4'),M_,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); I=cv2.blur(I,(int(3+60*a),int(3+60*a)))
    return I
BACK=[(.67,-1.4),(.655,-.72),(.625,-.42),(.575,-.20),(.47,-.055),(.345,.035),(.262,.105),(.222,.19),(.205,.29),(.192,.40),(.158,.505),(.085,.585),(.012,.612),(-.075,.588),(-.150,.515),(-.186,.41),(-.196,.30),(-.222,.195),(-.27,.10),(-.36,.02),(-.485,-.085),(-.575,-.24),(-.618,-.45),(-.64,-.75),(-.65,-1.4)]
RUF=.6*np.array([.006*np.sin(i*.31)+.005*np.sin(i*.83+1)+.003*np.sin(i*1.9+2) for i in range(260)])
def ss_(x,a,b): x=np.clip((x-a)/(b-a),0,1); return x*x*(3-2*x)
_N1=G(np.random.default_rng(21).normal(size=(900,900)).astype('f4'),11); _N1/=_N1.std(); _N2=cv2.GaussianBlur(np.random.default_rng(22).normal(size=(900,900)).astype('f4'),(0,0),sigmaX=7,sigmaY=26); _N2/=_N2.std()
yh,xh=np.mgrid[0:H//2,0:W//2].astype('f4'); NP1=lambda X,Y:cv2.remap((_N1*.6+_N2).astype('f4'),((X+1)*430).astype('f4'),((.7-Y)*430).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
def bed(t):
    r=get('bed'); al=r['al'].copy()
    if 'lump' not in r:                                                     # somebody curled up under the duvet, right up to the pillow
        h=lambda cx,cy,sx,sy,a,g:g*np.exp(-((((xx/2-cx)*np.cos(a)+(yy/2-cy)*np.sin(a))/sx)**2+((-(xx/2-cx)*np.sin(a)+(yy/2-cy)*np.cos(a))/sy)**2))
        z=h(148,372,27,30,0,17)+h(144,412,34,42,.12,15)+h(158,452,36,26,-.5,11); fold=np.sin(xx/29+yy/47+2.2*np.sin(yy/83)+1.3*np.sin(xx/71))*1.1+np.sin(-xx/41+yy/33+1.7*np.sin(xx/97))*.8; cov=np.clip(z/7,0,1); z=G((z+fold*cov*(.4+.6*np.clip(NP0,0,1))).astype('f4'),3)
        gx,gy=cv2.Sobel(z,cv2.CV_32F,1,0,ksize=3)/8,cv2.Sobel(z,cv2.CV_32F,0,1,ksize=3)/8; k=3.4; n=1/np.sqrt(1+(k*gx)**2+(k*gy)**2); r['lump']=np.clip(n*(1-.22*np.clip(-gy*k,-1,1)+.10*np.clip(gx*k,-1,1)),.45,1.2); r['cov']=cov
    al=al*r['lump']; I=r['e']*r['beam']*al*r['g']*1.0
    j=np.array([wob(t*2.4,1.),wob(t*2.7,2.)])*2.6; q=((xx-296-j[0])/40)**2+((yy-752-j[1])/27)**2; I=I+r['cov']*r['lump']**2*(.62*np.exp(-q/1.4)+.20*np.exp(-q/8))*(1+.10*wob(t*3,4.))+.05*np.exp(-(((xx-290)/90)**2+((yy-668)/26)**2))
    u=ss(t,*T.BEND); v=ss(t,T.REACH[0],T.REACH[1]+.5); z=760*(1-.24*v); step=np.abs(np.sin(np.pi*2.0*(t-T.REACH[0])))*ss(t,T.REACH[0],T.REACH[0]+.3)      # he was crouching under the camera; now he stands up between it and the bed
    cx=668-60*u-190*v+wob(t,1.5,.16)*6+7*np.sin(2*np.pi*1.0*t)*v; top=1500-1040*u+70*v-9*step+wob(t,.6,.26)*4+18*np.sin(np.pi*u)*0; P=spline(BACK)
    nr=np.roll(P,-1,0)-np.roll(P,1,0); nr=np.stack([nr[:,1],-nr[:,0]],-1)/np.maximum(np.hypot(*nr.T),1e-6)[:,None]; P=P+nr*RUF[:,None]; a=.24-.34*u+.16*v; hd=np.clip((P[:,1]-.05)/.24,0,1); hp=rot(P,(0,.10),a); P=P*(1-hd[:,None])+hp*hd[:,None]; P=rot(P,(0,-.6),.07-.10*v); Q=np.stack([cx+P[:,0]*z,top+(.612-P[:,1])*z],-1); m=fill(Q,3.2)
    ZF=z; z=z/2; X_,Y_=(xh-cx/2)/z,.612-(yh-top/2)/z; far_=cv2.distanceTransform((cv2.resize(m,(W//2,H//2),interpolation=cv2.INTER_AREA)>.5).astype(np.uint8),cv2.DIST_L2,5).astype('f4')/z       # inflate the outline into a body, then let the lamp next to the lens light it
    def puff(d,R): q=np.clip(d/R,0,1); return R*np.sqrt(np.maximum(1-(1-q)**2,0))
    hood=ss_(Y_,-.02,.16); H_=G((puff(far_,.20)*hood+puff(far_,.30)*(1-hood)*.8).astype('f4'),3.5)
    def fold(x0,y0,ang,L,w,g,cv=0.): u_=(X_-x0)*np.cos(ang)+(Y_-y0)*np.sin(ang); v_=-(X_-x0)*np.sin(ang)+(Y_-y0)*np.cos(ang)-cv*u_*u_; return g*np.exp(-(v_/w)**2)*np.exp(-(u_/L)**4)
    B=0
    for f in ((0,.07,.03,.20,.016,.020,1.7),(.01,.02,-.05,.24,.020,.024,1.3),(-.02,-.06,.04,.30,.024,.022,.9),(-.33,-.17,.95,.20,.018,.018,.6),(-.24,-.26,1.15,.22,.020,.020,-.5),(.33,-.19,2.15,.20,.018,.018,-.6),(.22,-.30,1.95,.24,.020,.020,.4),(-.46,-.52,1.45,.26,.020,.022,.5),(.47,-.50,1.72,.26,.020,.022,-.5),(-.10,-.52,1.75,.24,.026,.018,.3),(.14,-.60,1.35,.28,.026,.018,-.4),(.0,-.44,.25,.26,.022,.016,.8),(.005,.34,1.60,.24,.010,.008,.25),(-.09,.22,1.1,.12,.014,.009,1.),(.10,.20,2.05,.12,.014,.009,-1.)): B=B+fold(*f)
    H_=(H_+B+.0045*NP1(X_,Y_)).astype('f4'); gx,gy=cv2.Sobel(H_,cv2.CV_32F,1,0,ksize=3)/8*z,cv2.Sobel(H_,cv2.CV_32F,0,1,ksize=3)/8*z; k=1.25; nz_=1/np.sqrt(1+(k*gx)**2+(k*gy)**2); sh=np.clip(nz_*(1+.55*np.clip(-gy*k,-1,1)-.18*np.clip(gx*k,-1,1)),0,1.6)**1.5
    sh,hood=[cv2.resize(q.astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR) for q in (sh,hood)]; s=(.043*sh*(1+.22*FOLD)*(.62+.38*hood)*(1-.22*v)+.0025); return I*(1-m)+m*np.clip(s,.002,1)
def sensor(I,t,k):
    I=I*(1+.012*np.sin(t*2.1)); x=look(I); n=NP[(k*7+3)%9]; n=np.roll(np.roll(n,(k*131)%H,0),(k*77)%W,1); x=x+n*(.013+.036*(1-x)**2)
    for i in range(6): a=(t*(.05+.013*i)+i*.371)%1; X,Y=W*((.13+.21*i+.35*a)%1),H*((.2+.17*i-.5*a+.04*np.sin(t+i))%1); x=x+.16*np.exp(-((xx-X)**2+(yy-Y)**2)/(2*(3.4+i*.9)**2))*np.sin(a*3.14)
    return np.clip(x,0,1)
FN=dict(living=(living,T.LIVE1-.2,T.TAP2+.6),stairs=(stairs,T.LIVE2-.1,T.OFF2+.05),bed=(bed,T.LIVE3-.1,T.BLACK+.1))
def pic(n,t,k): return (sensor(FN[n][0](t),t,k)*255).astype('u1')
if __name__=='__main__':
    if sys.argv[1]=='--still': n=sys.argv[2]; cv2.imwrite(f'st_{n}.jpg',np.hstack([cv2.resize(pic(n,float(a),i),(648,810),interpolation=cv2.INTER_AREA) for i,a in enumerate(sys.argv[3:])]),[1,90]); sys.exit()
    n,out=sys.argv[1:]; f,a,b=FN[n]; ks=range(int(a*T.CF),int(b*T.CF)+1); os.makedirs(out,exist_ok=True); tmp=f'{out}/{n}.mp4'
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','gray','-s',f'{W}x{H}','-r',str(T.CF),'-i','-','-vf','scale=864:1080:flags=area','-c:v','libx264','-preset','veryfast','-crf','31','-g','36','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)      # a real camera stream: small and squeezed
    for i,k in enumerate(ks): p.stdin.write(pic(n,k/T.CF,i).tobytes())
    p.stdin.close(); p.wait(); subprocess.run(['ffmpeg','-v','error','-y','-i',tmp,'-start_number',str(ks[0]),'-q:v','2',f'{out}/{n}_%04d.jpg'],check=True); print(n,ks[0],ks[-1],os.path.getsize(tmp)*8/len(ks)*T.CF/1000,'kbit/s')
