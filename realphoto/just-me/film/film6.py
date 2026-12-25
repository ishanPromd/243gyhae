"""The picture of "Just Me", version two: one unbroken look through the driver's eyes, and he never sits still.  python film6.py still OUT.jpg T.. | part FIRST LAST OUT.mp4 | snap"""
import sys,os,json,math,time,subprocess,pickle; HERE=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[HERE]; import numpy as np,cv2,tl as T; cv2.setNumThreads(int(os.environ.get('CVT','1')))
import out6 as O6,act,ui6 as U,road6 as R; from out6 import haz,head,dome,mph,bright,seenm,aim,ty,st,ip,LED,AMB,COL,TOR,G,ss,A,E; from PIL import Image,ImageDraw,ImageFont
W,H=1080,1920; FPS=T.FPS; CAR=os.path.join(HERE,'../car'); P_=lambda n:os.path.join(HERE,n); C_=lambda n:os.path.join(CAR,n); GR='amb disp clu line btn haz head dome torch torch2'.split(); BLUE=COL(.62,.84,1.18)
CAP=json.load(open(P_('caps.json'))) if os.path.exists(P_('caps.json')) else []
# ---------- the empty car ----------
class Cab:
    def __init__(s,k,eye,lon,lat,ppd):
        L=lambda n:np.load(C_(f'cab{k}/{n}.npy'),mmap_mode='r'); s.g={g:L(g) for g in GR}; s.a=L('a'); s.i=L('i'); s.dep=np.asarray(np.load(C_(f'cab{k}/depth.npy'))); s.eye=np.array(eye); s.lon=lon; s.lat=lat; s.ppd=ppd; s.h,s.w=s.a.shape
    def px(s,lo,la): return (lo-s.lon[0])*s.ppd-.5,(s.lat[1]-la)*s.ppd-.5
    def maps(s,d,off,mid):
        """directions (coarse grid) seen from an eye moved by off -> place in the stored picture; near things slide more than far ones"""
        def pl(X): lo=np.degrees(np.arctan2(X[...,0],X[...,1])); lo=mid+(lo-mid+180)%360-180; return s.px(lo,np.degrees(np.arctan2(X[...,2],np.hypot(X[...,0],X[...,1]))))
        x,y=pl(d); r=1.
        for _ in range(4 if np.abs(off).max()>.002 else 1):
            D=cv2.remap(s.dep,((x+.5)/4-.5).astype('f4'),((y+.5)/4-.5).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            b=(d*off).sum(-1); q=np.maximum(b*b-(off@off)+D*D,1e-4); r=np.maximum(-b+np.sqrt(q),.05); x,y=pl(d*r[...,None]+off)
        return x.astype('f4'),y.astype('f4')
CB=[Cab(0,act.EYE,(-112,112),(-84,48),18),Cab(1,act.EYE1,(58,206),(-66,34),15) if os.path.exists(C_('cab1/a.npy')) else None]
def rot(ya,pi_,ro): y,p,r=[math.radians(v) for v in (ya,pi_,ro)]; f=np.array([math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p)]); a=np.array([math.cos(y),-math.sin(y),0.]); u=np.cross(a,f); return np.stack([a*math.cos(r)+u*math.sin(r),-a*math.sin(r)+u*math.cos(r),f],1)       # right, up, ahead of the tilted head
Q=8; GX,GY=np.meshgrid((np.arange(W//Q+2)-1+.5)*Q-.5,(np.arange(H//Q+2)-1+.5)*Q-.5)
def grow(m): h,w=m.shape[:2]; return cv2.resize(m,(w*Q,h*Q),interpolation=cv2.INTER_LINEAR)[Q:Q+H,Q:Q+W]
def coarse(B,f): d=np.stack([(GX-(W/2-.5))/f,-(GY-(H/2-.5))/f,np.ones_like(GX)],-1)@B.T; return d/np.linalg.norm(d,axis=-1,keepdims=True)
soft=lambda c,k:c*k+(c@COL(.2126,.7152,.0722))*(1-k)*COL(.92,.98,1.08)          # the glow of a screen on its frame is paler than the screen
MK_=json.load(open(C_('mirror6.json'))) if os.path.exists(C_('mirror6.json')) else {}; MC={}; MBOX=(27.,51.,7.,16.); MPPD=30.
def mpic(n):
    if n not in MC:
        f=C_(f'mir6/{n}.npz')
        if not os.path.exists(f):
            if not os.environ.get('DRAFT'): raise FileNotFoundError(f)
            q=sorted(os.listdir(C_('mir6'))) if os.path.exists(C_('mir6')) else []; q=[x for x in q if x.endswith('.npz') and 'tmp' not in x]
            if not q: return None
            r=int(n[:2]); f=C_('mir6/'+min(q,key=lambda x:abs(int(x[:2])-r)))
        while len(MC)>5: MC.pop(next(iter(MC)))
        z=np.load(f); q={k:z[k] for k in z.files}; r=q['rear'][...,1].astype('f4'); o=((r>.035)&(q['i']==3)).astype('u1'); o=cv2.morphologyEx(o,cv2.MORPH_CLOSE,np.ones((5,5),'u1')); q['out']=cv2.GaussianBlur(o.astype('f4'),(0,0),.8)         # out: where the mirror sees the road behind the car, past headrests and heads
        h,w_=o.shape; yy,xx=np.mgrid[0:h,0:w_]; d=np.minimum(np.hypot(xx-120.8,yy-86.4),np.hypot(xx-264.2,yy-94.5)); T_=q['truck'].astype('f4'); q['truck']=np.where((d<44)[...,None],0,T_).astype('f2'); MC[n]=q            # the two lamps of the light set are taken out: rearlamps draws them where the truck really is
    return MC[n]
_e=np.array([-.37,0,1.165]); _u=lambda v:v/np.linalg.norm(v); _c=np.array([0,.455,1.283]); _n=_u(_u(_e-_c)+_u(np.array([-.03,-1.45,1.222])-_c)); _c=_c+_n*.012
def mirpx(L): R=L-2*((L-_c)@_n)*_n; d=R-_e; return (np.degrees(np.arctan2(d[0],d[1]))-MBOX[0])*MPPD,(MBOX[3]-np.degrees(np.arctan2(d[2],np.hypot(d[0],d[1]))))*MPPD
def rearlamps(t,p):
    """the truck in the rear-view mirror: two lamps at its true distance, hidden by whatever stands in front of them, their haze in the rain and their streaks on the wet road"""
    y=ty(t)-.45; D=max(abs(y),2.); g=bright(t); o=p['out']; h,wd=o.shape; Y,X=np.mgrid[0:h,0:wd].astype('f4'); r=max(1.15,190./D*.62); k=min(1.,.30+g*1.9)*st(t,T.PASS-9,T.PASS-8.2); v=0; f=0; ang=math.radians(3.3); ca,sa=math.cos(ang),math.sin(ang)
    for s_ in (-.98,.98):
        d=_u(np.array([(-2.92+s_)/D+.022,-1.,(1.02-1.28)/D-.040])); x0,y0=mirpx(np.array([0,.45,1.28])+d*min(D,30.)); a,b=X-x0,Y-y0; a,b=a*ca+b*sa,-a*sa+b*ca; z=np.hypot(a,b); i,j=int(round(x0)),int(round(y0)); q=float(o[max(0,j-2):j+3,max(0,i-2):i+3].mean()) if 2<i<wd-3 and 2<j<h-3 else 0.
        v=v+2.6*np.exp(-(z/r)**2)+.40*np.exp(-z/(r*1.7+1.5))+.085*np.exp(-z/38.)*(.4+.6*min(1,g*6)); v=v+.30*np.exp(-(a/(r*1.5+1.5))**2)*np.exp(-np.maximum(b,0)/(9+260./D))*(b>0)*(.6+.4*np.sin(Y*1.9+X*.13+t*7)); f=f+q*.030*np.exp(-z/26.)
    return ((v*o+f)*k)[...,None]*COL(1.,.97,.9)
def mirror(i,t,X,al,c,Xa,Ya,w):
    """lay today's picture of the mirror over the cabin. Xa,Ya: place of every pixel on the wide picture c"""
    p=mpic(MK_.get(str(i),'00_50_00'))
    if p is None: return X,al
    h,wd=p['a'].shape; x=((Xa+.5)/c.ppd+c.lon[0]-MBOX[0])*MPPD-.5; y=((Ya+.5)/c.ppd-(c.lat[1]-MBOX[3]))*MPPD-.5; e=np.minimum(np.minimum(x,wd-1-x),np.minimum(y,h-1-y))
    if e.max()<2: return X,al
    ys,xs=np.nonzero(e>0); b=np.s_[ys.min():ys.max()+1,xs.min():xs.max()+1]; k=np.clip(e[b]/24,0,1); W2=dict(w); yy=ty(t); far=bright(t) if yy<1 else 0.; W2['rear']=BLUE*.075; W2['rhaz']=AMB*haz(t)*.085; W2['truck']=COL(1.,.97,.9)*(far*3.2); W2['amb']=w['amb']; I=0
    m=cv2.GaussianBlur((p['i']==3).astype('f4'),(0,0),.7)[...,None]
    for g,v in W2.items():
        if g in p and np.max(v)>1e-5: q=p[g].astype('f4')*np.asarray(v,'f4'); I=I+(q*(1-m*.45) if g=='amb' else q)
    I=I*(1-m*.22)
    if far>0: I=I+rearlamps(t,p)*(p['i']==3)[...,None]
    rm=lambda q,f=cv2.INTER_CUBIC:cv2.remap(q,x[b].astype('f4'),y[b].astype('f4'),f,borderMode=cv2.BORDER_REPLICATE); I=np.maximum(rm(I.astype('f4')),0); A_=np.clip(rm(p['a'].astype('f4'),cv2.INTER_LINEAR),0,1); X[b]=X[b]*(1-k)[...,None]+I*k[...,None]; al[b]=al[b]*(1-k)+A_*k; return X,al
DM=np.asarray(np.load(C_('cab0/dm.npy'))).astype('f4') if os.path.exists(C_('cab0/dm.npy')) else None; DMC=[(-42.6,-6.2),(65.8,-3.5)]
def sidemirror(t,X,c,Xa,Ya):
    """the truck's lamps grow in the door mirror before it comes"""
    y=ty(t); g=bright(t)
    if DM is None or y>-3 or g<.01: return X
    x0,y0=c.px(*DMC[0]); q=np.hypot(Xa-x0,Ya-y0)
    if q.min()>160: return X
    m=cv2.remap(DM,Xa,Ya,cv2.INTER_LINEAR); r=2.+34./(1+abs(y)/9.); v=0
    for s_ in (-1,1): dx,dy=Xa-(x0+16+s_*r*1.3),Ya-(y0-6+r*.35); z=np.hypot(dx,dy); v=v+3.2*np.exp(-(z/(r*.55))**2)+.45*np.exp(-z/(r*2.2))+.10*np.exp(-z/60.)
    return X+(m*v*min(1.,.15+g*1.6)*1.1)[...,None]*COL(1.,.97,.9)
def lights(t,scr):
    """how strong every lamp is right now"""
    h,z,dm=head(t),haz(t),dome(t); tr=bright(t); y=ty(t); sm=seenm(t); am=aim(t) if sm else 0.; dc,cc=scr; pas=math.exp(-((t-T.PASS-.08)/.26)**2)*(1. if t<T.PASS+2 else 0.); lamp=sum(st(t,k-.10,k+.02)*(1-st(t,k+.10,k+.45)) for k in T.KNOCK)
    return dict(amb=BLUE*.20,line=COL(.80,.92,1.10)*(.62*(1-.55*st(t,T.LIGHTS,T.LIGHTS+.3)*(1-st(t,T.START+.3,T.START+.6)))),disp=soft(dc,.6)*2.6+BLUE*.010,clu=soft(cc,.35)*2.0+BLUE*.004,btn=COL(.72,.88,1.)*.42,haz=AMB*(z*.115)+BLUE*.0015,head=LED*(.0045*h)+COL(1.,.97,.9)*(.030*tr if y>-6 else 0),dome=COL(1.,.97,.93)*dm*.32,torch=TOR*(sm*(.25+.75*am)*.10),torch2=TOR*(st(t,T.GONE,T.GONE+.2)*(1-st(t,T.OPEN+.3,T.OPEN+1.))*.16*(.75+.25*math.sin(t*9)+.5*lamp))+COL(1.,.97,.9)*(.42*pas+.05*(tr if y<3 else 0)))
def cabin(k,d,off,mid,w):
    """-> light from the car itself, how solid it is, masks of the two displays and the mirror"""
    c=CB[k]; x,y=c.maps(d,off,mid); X,Y=grow(x),grow(y); a0,a1=max(0,int(X.min())-2),min(c.w,int(X.max())+4); b0,b1=max(0,int(Y.min())-2),min(c.h,int(Y.max())+4); a0=min(a0,c.w-8); b0=min(b0,c.h-8); a1=max(a1,a0+8); b1=max(b1,b0+8); I=None; s=np.s_[b0:b1,a0:a1]
    for g,v in w.items():
        v=np.asarray(v,'f4')
        if v.max()<1e-5: continue
        q=c.g[g][s].astype('f4'); q*=v; I=q if I is None else cv2.add(I,q)
    Xa,Ya=X,Y; X=X-a0; Y=Y-b0; rm=lambda q,i=cv2.INTER_CUBIC:cv2.remap(q,X,Y,i,borderMode=cv2.BORDER_REPLICATE); ix=np.asarray(c.i[s]); I=rm(I); a=np.clip(rm(c.a[s].astype('f4'),cv2.INTER_LINEAR),0,1); M={n:rm((ix==j).astype('f4'),cv2.INTER_LINEAR) if (ix==j).any() else None for j,n in ((1,'disp'),(2,'clu'),(3,'mir'),(5,'hood'))} if k==0 else {}
    return np.maximum(I,0),a,M,Xa,Ya
# ---------- his arms, hands, legs ----------
USE={i:(a,b,u,'fg') for i,(a,b,u) in enumerate(json.load(open(C_('use.json'))))}; FC={}
if os.path.exists(C_('usem.json')): USE.update({i+4429:(a,b,u,'fgm') for i,(a,b,u) in enumerate(json.load(open(C_('usem.json'))))})
if os.path.exists(C_('usep.json')): USE.update({int(k):(a,b,u,'fgp') for k,(a,b,u) in json.load(open(C_('usep.json'))).items()})
assert min(k for k,v in USE.items() if v[3]=='fgm')==4429==max(k for k,v in USE.items() if v[3]=='fg')+1
def job(n,dr='fg'):
    if (dr,n) in FC: return FC[dr,n]
    f=C_(f'{dr}/{n:04d}.npz')
    if not os.path.exists(f):
        if not os.environ.get('DRAFT'): raise FileNotFoundError(f)
        H_=sorted(int(q[:4]) for q in os.listdir(C_(dr)) if q.endswith('.npz') and q[:4].isdigit()); n2=min(H_,key=lambda q:abs(q-n)); f=C_(f'{dr}/{n2:04d}.npz')
    while len(FC)>5: FC.pop(next(iter(FC)))
    z=np.load(f); FC[dr,n]=None if 'none' in z.files else {k:z[k] for k in z.files}; return FC[dr,n]
def arms(n,d,e,w,dr='fg'):
    """picture n of his arms, moved to where the eye is now -> colour (times alpha), alpha, index"""
    j=job(n,dr)
    if j is None: return np.zeros((H,W,3),'f4'),np.zeros((H,W),'f4')
    off=e-j['eye']; f,cx,cy=j['cam']; B=j['B']; h,w_=j['a'].shape; D=j['d'].astype('f4'); hd,wd=D.shape; s=D.mean()
    def pl(X): q=X@B; z=np.maximum(q[...,2],.02); return np.where(q[...,2]>.05,f*q[...,0]/z+cx,-99).astype('f4'),np.where(q[...,2]>.05,-f*q[...,1]/z+cy,-99).astype('f4')
    x,y=pl(d)
    if np.abs(off).max()>.0008:
        for _ in range(3): D_=cv2.remap(D,(x+.5)*wd/w_-.5,(y+.5)*hd/h-.5,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); b=(d*off).sum(-1); r=-b+np.sqrt(np.maximum(b*b-(off@off)+D_*D_,1e-4)); x,y=pl(d*np.maximum(r,.03)[...,None]+off)
    I=None
    for g,v in w.items():
        v=np.asarray(v,'f4')
        if g in j and v.max()>1e-5: q=j[g].astype('f4')*v; I=q if I is None else I+q
    X,Y=grow(x),grow(y); o=np.clip(1-np.maximum(np.maximum(-X,X-(w_-1)),np.maximum(-Y,Y-(h-1)))/40,0,1)>0; rm=lambda q:cv2.remap(q,X,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)          # a few missing rows at the edge are continued
    return np.maximum(rm(I),0)*o[...,None],np.clip(rm(j['a'].astype('f4')/255),0,1)*o
SHUT=.36; DIS=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); XX,YY=np.meshgrid(np.arange(W,dtype='f4'),np.arange(H,dtype='f4'))
def body(i,d,e,w):
    if i not in USE: return None
    a,b,u,dr=USE[i]; Ia,Aa=arms(a,d,e,w,dr); nx=USE.get(i+1); du=1.
    if a==b and nx and nx[3]==dr and nx[1]!=a and nx[0] in (a,nx[1]): b=nx[1]; u=0.; du=nx[2] if nx[0]==a else 1.; 
    elif a==b: return Ia,Aa
    else:
        if nx and nx[:2]==(a,b): du=nx[2]-u
        else: du=1.-u
    Ib,Ab=arms(b,d,e,w,dr); tm=lambda I,A_:cv2.resize((np.clip(1-np.exp(-9*I.mean(-1)),0,1)**.6*190+A_*60).clip(0,255).astype('u1'),(W//3,H//3),interpolation=cv2.INTER_AREA); F=DIS.calc(tm(Ia,Aa),tm(Ib,Ab),None); F=cv2.resize(cv2.GaussianBlur(F,(0,0),1.5),(W,H),interpolation=cv2.INTER_LINEAR)*3; wa=lambda q,k:cv2.remap(q,XX+k*F[...,0],YY+k*F[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    mix=lambda u:(wa(Ia,-u)*(1-u)+wa(Ib,1-u)*u,wa(Aa,-u)*(1-u)+wa(Ab,1-u)*u); m=np.hypot(F[...,0],F[...,1])[::8,::8]; m=float(np.percentile(m[Aa[::8,::8]>.3],97)) if (Aa[::8,::8]>.3).any() else 0.; px=m*du*SHUT          # how far the hands get while the shutter is open
    if px<1.5: return mix(u)
    n=int(min(7,max(3,px/3)))|1; q=[mix(float(min(1.,max(0.,u+k*du*SHUT)))) for k in np.linspace(-.5,.5,n)] if n>1 else [mix(u)]; return sum(x[0] for x in q)/n,sum(x[1] for x in q)/n
# ---------- the two screens ----------
QS=dict(disp=(np.array([.016,.723,.869]),(-.984,.119,.132),(-.164,-.317,-.934),(.0835,-.0760),(-.1045,.0990)),clu=(np.array([-.387,.851,.914]),(.999,.051,-.006),(.011,-.328,-.945),(-.1672,.1700),(-.0802,.0706)))
def corners(n): c,x,y,(x0,x1),(y0,y1)=QS[n]; x,y=np.array(x),np.array(y); return np.array([c+x*a+y*b for a,b in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
import scr6; CN={n:corners(n) for n in QS}; CN['disp']=scr6.CORN; CALL0=134; ck=lambda t:'2:%02d'%(47+int((t+18)//60))
def say(t):
    """Nina's voice as bars: loud now, and what she said during the last moments"""
    r=np.random.default_rng(int(t*15)); k=np.array([act.voice(t-abs(j-12.5)*.022)[1] for j in range(26)]); return np.clip(k*(.35+.75*r.random(26))*(1.15-.03*np.abs(np.arange(26)-12.5)),0,1)
def screens(t):
    s=CALL0+int(t); hz=haz(t)>.4; b=(1,0,1,0,0); m='key'; gear='P'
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
    c=U.gauges(int(mph(t)),b,hz,m,fl,gear,ck(t)); mode='call'; sp=t<T.EAR; stars=0; o1,o2=A['r01'],A['o03']                          # the survey belongs to the recorded voice
    if t>o1-.12: mode='survey'; stars=5 if t>o2+.45 else 0
    eta='' if t<A['n10'] else f'{max(1,40-int((t-A["n10"])/6))} min'; d=U.centre(mode,s//60,s%60,ck(t),sp,stars,'',say(t) if sp and mode=='call' else np.zeros(26),(t%2.4)/2.4 if t%2.4<1.6 else 1.); return d,c
def stamp(X,u,n,B,f,e,k):
    """draw screen n into the picture"""
    q=(CN[n]-e)@B
    if (q[:,2]<.05).any(): return None
    p=np.stack([f*q[:,0]/q[:,2]+W/2-.5,-f*q[:,1]/q[:,2]+H/2-.5],1); wd=(np.linalg.norm(p[1]-p[0])+np.linalg.norm(p[2]-p[3]))/2; hh,ww=u.shape[:2]
    if p[:,0].max()<0 or p[:,0].min()>W or p[:,1].max()<0 or p[:,1].min()>H: return None
    z=min(1.,max(.1,wd*1.25/ww)); v=cv2.resize(u,(round(ww*z),round(hh*z)),interpolation=cv2.INTER_AREA); h2,w2=v.shape[:2]; M=cv2.getPerspectiveTransform(np.float32([[-.5,-.5],[w2-.5,-.5],[w2-.5,h2-.5],[-.5,h2-.5]]),p.astype('f4')); x0,x1,y0,y1=max(0,int(p[:,0].min())-6),min(W,int(p[:,0].max())+7),max(0,int(p[:,1].min())-6),min(H,int(p[:,1].max())+7); M=np.array([[1,0,-x0],[0,1,-y0],[0,0,1.]])@M; J=cv2.warpPerspective(v,M,(x1-x0,y1-y0),flags=cv2.INTER_CUBIC); X[y0:y1,x0:x1]+=np.maximum(J,0)*k[y0:y1,x0:x1,None]; return p
# ---------- exposure and words ----------
def _ex():
    e=1.; o=[]
    for i in range(int(T.DUR*FPS)+2):
        t=i/FPS; g=1.; g=1.18 if head(t)<.5 else g; g=.80 if bright(t)>.35 else g; g=.92 if seenm(t)>0 else g; g=.95 if dome(t)>.2 else g; e+=(g-e)*(1/FPS)/(.12 if g<e else .60); o.append(e)
    return o
EX=_ex(); HD=[act.head(i/FPS) for i in range(int(T.DUR*FPS)+2)]
NB=[np.random.default_rng(900+i).normal(size=(H*2//3,W*2//3,3)).astype('f4') for i in range(9)]
FT={}; fo=lambda s,w:FT.setdefault((s,w),ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter{'Display' if s>50 else ''}-{w}.otf",s)); OV={}; CY=1232
def overlay(t):
    cp=next(((l,x,CY) for l,a,e,x in CAP if a<=t<e),None); ti=T.TITLE[0]<=t<T.TITLE[1]; al=round(min(1,(t-T.TITLE[0])/.25,(T.TITLE[1]-t)/.25),2) if ti else 0; key=(cp,al)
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
# ---------- one frame ----------
def swish(I,i):
    """the blur of a turning head: the picture is smeared along the way it moves while the shutter is open"""
    a,b=HD[max(0,i-1)],HD[min(len(HD)-1,i+1)]; Ba,Bb,B=rot(*a[:3]),rot(*b[:3]),rot(*HD[i][:3]); f=HD[i][3]; K=np.array([[f,0,W/2-.5],[0,-f,H/2-.5],[0,0,1.]]); Ki=np.linalg.inv(K); R1=Ba.T@Bb; ang=math.acos(max(-1,min(1,(np.trace(R1)-1)/2))); px=ang/2*f*SHUT                       # half a frame of shutter
    if px<1.6: return I
    ax=np.array([R1[2,1]-R1[1,2],R1[0,2]-R1[2,0],R1[1,0]-R1[0,1]]); ax=ax/max(1e-9,np.linalg.norm(ax)); z=1 if px<44 else 2; J=I if z==1 else cv2.resize(I,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); D_=np.diag([1/z,1/z,1.]); n=int(min(7,max(2,math.ceil(math.sqrt(px/z/1.3))))); sp=SHUT*ang/2          # two passes of n pictures give n*n even steps: no echoes
    for step,m in ((sp/n,n),(sp/n/n,n)):
        S=np.zeros_like(J)
        for u in range(m): th=(u-(m-1)/2)*step; k=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); Rr=np.eye(3)+math.sin(th)*k+(1-math.cos(th))*k@k; M=D_@K@Rr@Ki@np.linalg.inv(D_); S+=cv2.warpPerspective(J,M.astype('f8'),(J.shape[1],J.shape[0]),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
        J=S/m
    return J if z==1 else cv2.resize(J,(W,H),interpolation=cv2.INTER_LINEAR)
YV,XV=np.mgrid[0:H,0:W].astype('f4'); VG=(1-.24*(((XV-540)/760)**2+((YV-900)/1300)**2))[...,None]
def scene(i,gl):
    """light that reaches the eye"""
    t=i/FPS; ya,pi_,ro,f,e,sta=HD[i]; e=np.asarray(e); B=rot(ya,pi_,ro); d=coarse(B,f); ud,uc=screens(t); w=lights(t,(ud.mean((0,1)),uc.mean((0,1)))); ins=COL(.004,.0055,.0065)+BLUE*.002+COL(1.,.97,.92)*dome(t)*.03
    win=O6.window(ya); off=e-act.EYE; OI=O6.through(O6.outside(t,i,win),win,gl,t,ins,(off[0],off[2],off[1]) if sta<.5 else (0,0,0)); x,y=R.project(d[...,[0,2,1]]); mx=700+R.CF*(math.radians(ya)-R.AZ0); per=R.CF*2*math.pi; x=mx+(x-mx+per/2)%per-per/2; OI=cv2.remap(OI,grow((x-win.x0).astype('f4')),grow(y.astype('f4')),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    ks=[(0,1-sta),(1,sta)] if CB[1] is not None and 0<sta<1 else [(int(sta>=.5 and CB[1] is not None),1.)]; X=0; al=0; MK={}
    for k,q in ks:
        c,a,m,Xa,Ya=cabin(k,d,e-CB[k].eye,ya,w)
        if k==0: c,a=mirror(i,t,c,a,CB[0],Xa,Ya,w); c=sidemirror(t,c,CB[0],Xa,Ya)
        X=X+c*q; al=al+a*q; MK=m if k==0 else MK
    fb=body(i,d,e,w)
    if fb is not None and sta<.5:                                                         # his eyes rest on the road: what is close is a little out of focus
        q=float(np.clip((pi_+21)/12,0,1)); q=1.7*q*q*(3-2*q)
        if q>.35: fb=(cv2.GaussianBlur(fb[0].astype('f4'),(0,0),q),cv2.GaussianBlur(fb[1].astype('f4'),(0,0),q))
    if fb is not None: sh=cv2.resize(G(cv2.resize(fb[1],(W//8,H//8),interpolation=cv2.INTER_AREA),3.),(W,H),interpolation=cv2.INTER_LINEAR); X=X*(1-.42*np.roll(sh,10,0))[...,None]
    for n,u,g in (('disp',ud,.62),('clu',uc,.60)):
        if MK.get(n) is not None: stamp(X,u,n,B,f,e,MK[n]*g)
    X=X+np.maximum(OI,0)*(1-al)[...,None]
    if fb is not None: X=X*(1-fb[1])[...,None]+fb[0]
    return X
def frame(i,gl):
    t=i/FPS; r=np.random.default_rng(70000+i)
    if t>=T.BLACK: return np.zeros((H,W,3),'uint8')
    I=np.maximum(scene(i,gl),0); I=swish(I,i); I=cv2.GaussianBlur(I.astype('f4'),(0,0),.55); sm=seenm(t)          # no lens draws razor-sharp edges at night
    I=I*(EX[i]*1.46); b=G(cv2.resize(I,(W//4,H//4),interpolation=cv2.INTER_AREA),6); I=I+.085*cv2.resize(b,(W,H),interpolation=cv2.INTER_LINEAR)+.035*cv2.resize(G(cv2.resize(b,(W//16,H//16),interpolation=cv2.INTER_AREA),7),(W,H),interpolation=cv2.INTER_CUBIC); I*=VG; I+=COL(.0008,.0011,.0016)
    n=NB[int(r.integers(9))]; n=np.roll(n,(int(r.integers(1280)),int(r.integers(720))),(0,1)); n=n[::-1] if r.random()<.5 else n; n=cv2.resize(np.ascontiguousarray(n),(W,H),interpolation=cv2.INTER_LINEAR); I=np.maximum(I+n*(.0006+.0055*np.sqrt(I))*COL(1.05,.85,1.2),0); o=1-np.exp(-1.7*I); o=np.clip((o**(1/2.2)-.045)/.955,0,1); o=o+.55*o*(1-o)*(o-.36)
    ov=overlay(t)
    if ov: a0,a1,c,a,s=ov; o[a0:a1]=o[a0:a1]*(1-s)*(1-a)+c*a
    return (o*255+r.random((H,W,1),dtype='f4')).clip(0,255).astype('uint8')
STEP=150
def panes(i):
    """the wet glass as it is at frame i"""
    k=i//STEP*STEP; f=P_(f'snap/{k:05d}.pkl'); g=pickle.load(open(f,'rb')) if os.path.exists(f) else O6.Panes()
    while g.i<=i: g.step()
    return g
if __name__=='__main__':
    c=sys.argv[1]
    if c=='snap':
        os.makedirs(P_('snap'),exist_ok=True); g=O6.Panes()
        for i in range(int(T.DUR*FPS)+1):
            if i%STEP==0: pickle.dump(g,open(P_(f'snap/{i:05d}.pkl'),'wb'))
            g.step()
    if c=='still':
        o=[]; k=float(os.environ.get('K','.5')); tm=0
        for t in map(float,sys.argv[3:]): i=int(round(t*FPS)); g=panes(i); a=time.time(); o.append(cv2.resize(frame(i,g),None,fx=k,fy=k,interpolation=cv2.INTER_AREA)); tm+=time.time()-a
        n=int(os.environ.get('N','6')); o+=[o[0]*0]*(-len(o)%n if len(o)>n else 0); n=min(n,len(o)); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[j:j+n]) for j in range(0,len(o),n)])[...,::-1],[1,92]); print('s per frame',round(tm/len(sys.argv[3:]),2))
    if c=='part':
        a,b=int(sys.argv[2]),int(sys.argv[3]); g=panes(a); p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','13','-g','30','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',sys.argv[4]+'.tmp.mp4'],stdin=subprocess.PIPE)
        for i in range(a,b):
            if i>a: g.step()
            p.stdin.write(frame(i,g).tobytes())
        p.stdin.close(); assert p.wait()==0; os.replace(sys.argv[4]+'.tmp.mp4',sys.argv[4])
