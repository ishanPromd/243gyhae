"""reelkit: hand-drawn-look 2D comedy drawing library (pycairo + numpy + Pillow).

World is 360x640 units, origin top left. K env var = pixels per unit (6 = supersampled 1080x1920 master, 2 = fast preview).
    from reelkit import *
    start(1); ground_line(); boy(200,460,E['calm']); save('p1.png')
Points are (x,y) or (x,y,1) for a sharp corner. at()/place()/rot() push a transform, off() pops it.
B(n) reseeds the pen, so an element drawn with the same n is identical in every frame (no flicker).
"""
import os,math,cairo,numpy as np
from PIL import Image,ImageFont
K=int(os.environ.get('K','6'));W,H=360,640
PAPER='#EFEFD8';INK='#0B0A08';WH='#FEFEFC';SH='#C0C0AE';GD='#646464'
OR,NV,SO,MOUTH='#F27A2E','#2C3A63','#D8D8D4','#763334';BG=PAPER;w=1.5
PEN=.95;HAIR=[0];SOFT=[0.];LW=[1.0];NS=[0];NC=[0]
sf=cairo.ImageSurface(cairo.FORMAT_RGB24,W*K,H*K);c=cairo.Context(sf);c.scale(K,K);T=[lambda x,y:(x,y)]
# ------------------------------------------------------------ pen
def noise(n,step,wl):
    NC[0]+=1;g=np.random.default_rng((NS[0],NC[0]));m=int(n*step/wl)+4;k=g.normal(size=max(m,40));k=(k-k.mean())/(k.std()+1e-6);x=np.arange(n)*step/wl
    return np.interp(x,np.arange(len(k)),k)
def B(n):NS[0]=n*100;NC[0]=0
def curve(P,closed=False):
    """Catmull-Rom through points; a third value of 1 marks a sharp corner."""
    P=[(p[0],p[1],p[2] if len(p)>2 else 0) for p in P];n=len(P);out=[]
    for i in range(n if closed else n-1):
        g=lambda j:P[j%n] if closed else P[max(0,min(n-1,j))]
        a,b,d,e=g(i-1),g(i),g(i+1),g(i+2)
        if b[2]:a=b
        if d[2]:e=d
        L=max(3,int(math.hypot(d[0]-b[0],d[1]-b[1])*5))
        for t in np.linspace(0,1,L,endpoint=False):
            out.append([.5*(2*b[k]+(d[k]-a[k])*t+(2*a[k]-5*b[k]+4*d[k]-e[k])*t*t+(3*b[k]-a[k]-3*d[k]+e[k])*t**3) for k in(0,1)])
    out.append(P[0][:2] if closed else P[-1][:2]);out=np.array([T[-1](*q) for q in out],float)
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(out,axis=0).T))];q=np.arange(0,s[-1],.15);return np.c_[np.interp(q,s,out[:,0]),np.interp(q,s,out[:,1])]
_hex={}
def rgb(h):
    """soft colours before the HONK: every strong colour is mixed towards the paper"""
    k=(h,SOFT[0],HAIR[0])
    if k not in _hex:
        v=np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
        if SOFT[0] and v.max()-v.min()>.09 and v.max()>.3:v=v*(1-SOFT[0])+(np.full(3,v.mean())*.35+np.array((.937,.937,.847))*.65)*SOFT[0]
        if HAIR[0] and v.max()<.2:v=np.array((.44,.43,.38))
        _hex[k]=list(v)
    return _hex[k]
def stroke(Q,r):
    for (x,y),k in zip(Q,r):c.arc(x,y,max(k,.1),0,7);c.fill()
def ink(Q,w=1.65,col=INK,taper=(4,6),wob=.22,var=.13):
    """one pen stroke: pressure swells in the middle, thin at both ends"""
    n=len(Q)
    if n<3:return
    w=w*LW[0]*PEN*(.72 if HAIR[0] else 1);L=n*.15
    Q=Q+np.c_[noise(n,.15,13),noise(n,.15,13)]*wob*1.35;s=np.arange(n)*.15;r=w/2*(1+(var+.09)*noise(n,.15,14))
    if taper:
        a=min(taper[0]*1.7,L*.35);b=min(taper[1]*1.9,L*.45);r*=np.clip(.25+.75*s/a,0,1)*np.clip(.12+.88*(L-s)/b,0,1)
    c.set_source_rgb(*rgb(col));stroke(Q,r)
def shape(P,fill=PAPER,w=1.65,col=INK,gap=0,edge=True):
    """filled form whose outline is a few separate strokes that do not quite meet"""
    Q=curve(P,True)
    if len(Q)<4:return
    if fill:
        c.set_source_rgb(*rgb(fill));c.move_to(*Q[0]);[c.line_to(*q) for q in Q];c.close_path();c.fill()
    if not edge:return
    n=len(Q);L=n*.15;g=np.random.default_rng((NS[0]//100,NC[0],int(len(P))))
    if L<26*LW[0]:                                         # small forms: one stroke with a little overlap or gap
        k=int(g.uniform(0,n));m=int(n*g.uniform(.93,1.03));i=(k+np.arange(m))%n;ink(Q[i],w,col,taper=(1.2,2.2),wob=.12);return
    parts=2 if L<150 else 3 if L<420 else 4;st=np.sort((np.arange(parts)+g.uniform(-.22,.22,parts)+g.uniform(0,1))/parts%1)
    for j in range(parts):
        a=st[j];b=st[(j+1)%parts]+(1 if j==parts-1 else 0);gp=min(g.uniform(-1.2,3.6)*LW[0]**.8,(b-a)*L*.1)
        i=np.arange(int(a*n),int(b*n-gp/.15))%n;ink(Q[i],w*g.uniform(.9,1.12),col,taper=(3.5,6),wob=.17)
def line(P,w=1.65,col=INK,**k):
    if w<1.3:k.setdefault('wob',.1)
    ink(curve(P),w*(.88 if w<1.45 else 1),col,**k)
def at(x,y,s=1,lean=0):place(x,y,s,lean)
def off():T.pop()
def grab():
    sf.flush();a=np.ndarray((H*K,W*K,4),np.uint8,sf.get_data())[...,2::-1];return Image.fromarray(a.copy())
def clear(col=None):c.set_source_rgb(*rgb(col or PAPER));c.paint()
def start(n=1,col=None):T[:]=[lambda x,y:(x,y)];LW[0]=1;B(n);clear(col)
def save(path,size=(1080,1920)):grab().resize(size,Image.LANCZOS).save(path)
# ------------------------------------------------------------ transforms and camera
def comp(fn):
    f=T[-1];T.append(lambda a,b:f(*fn(a,b)))
def place(x,y,s=1,lean=0,flip=1):comp(lambda px,py:(x+flip*(s*px-s*py*lean),y+s*py))
def scl():
    a,b=T[-1](0,0),T[-1](1,0);return math.hypot(b[0]-a[0],b[1]-a[1])
def cam(z,cx,cy):T[:]=[lambda x,y:((x-cx)*z+180,(y-cy)*z+320)];LW[0]=z**.55
def lz(x,y):
    a,b=T[-1](x,y),T[-1](x+1,y);return math.hypot(b[0]-a[0],b[1]-a[1])
def camp(z,cx,cy,k=0,sq=1,roll=0):
    """angled camera. k>0 looks up (feet large, heads small), k<0 looks down, sq squashes height, roll tilts"""
    ca,sa=math.cos(math.radians(roll)),math.sin(math.radians(roll))
    def f(x,y):
        u,v=x-cx,(y-cy)*sq;q=max(.25,1+k*v/100);X,Y=u*z*q,v*z*(1+k*v/200);return (X*ca-Y*sa+180,X*sa+Y*ca+320)
    T[:]=[f];LW[0]=z**.55
def ell(x,y,a,b,col):
    q=T[-1](x,y);z=lz(x,y);c.save();c.translate(*q);c.scale(a*z,b*z);c.arc(0,0,1,0,7);c.restore();c.set_source_rgb(*rgb(col));c.fill()
def dot(x,y,r,col=INK):
    q=T[-1](x,y);c.set_source_rgb(*rgb(col));c.arc(*q,r*lz(x,y),0,7);c.fill()
def loc(P,closed=False):
    T.append(lambda x,y:(x,y));Q=curve(P,closed);T.pop();return Q
def tube(P,a,b,col,ww=1.5):
    Q=loc(P)[::6];d=np.gradient(Q,axis=0);d/=np.hypot(*d.T)[:,None]+1e-9;n=np.c_[-d[:,1],d[:,0]];r=np.linspace(a,b,len(Q))[:,None];k=len(Q)
    L=np.r_[Q+n*r,(Q-n*r)[::-1]]
    shape([(*p,1 if i in(k-1,k) else 0) for i,p in enumerate(L) if (i%5==0 and 3<i<2*k-4) or i in(k-1,k)]+[tuple(Q[0]-d[0]*a*.55)],col,ww)
def rot(x,y,deg,flip=1):
    f=T[-1];a=math.radians(deg);T.append(lambda px,py:f(x+flip*(px*math.cos(a))-py*math.sin(a)*flip,y+px*math.sin(a)+py*math.cos(a)))
# ------------------------------------------------------------ lead boy
def fist(x,y):shape([(x-4.5,y),(x-3,y-4.5),(x+2,y-5),(x+4.8,y-1),(x+3,y+4),(x-2,y+4.5)],PAPER,w)
def palm(x,y,deg):
    rot(x,y,deg if abs(deg)<100 else deg+180,1 if abs(deg)<100 else -1);shape([(-3,-3.5),(1,-4.5),(1,-10),(3.8,-10.5),(4.5,-5,1),(8,-9.5),(10,-7.5),(7.4,-2.6,1),(12,-2),(12,.8),(6,3),(1,4.2),(-3,3.5)],PAPER,w);off()
def sandwich(x,y,deg=0,bite=0,wrap=False):
    rot(x,y,deg);shape([(-12,1,1),(12,1,1),(12,6,1),(-12,6,1)],'#DFB185',1.3)
    shape([(-13,-1.5),(-8,-.3),(-3,-1.8),(3,-.2),(8,-1.6),(13,-1),(13,1),(7,2.2),(2,1),(-4,2.4),(-9,1),(-13,1.6)],'#5DAA4E',.6)
    shape([(-12.5,-1.5,1),(-10,-8),(0,-11),(10,-8),(12.5,-1.5,1)],'#DFB185',1.3)
    shape([(-13.5,2.2,1),(-6,3.4),(0,2.6),(7,3.6),(13.5,2,1),(11.5,8,1),(6,7),(3,9.5,1),(-4,7.6),(-10.5,9,1)],WH,1.2);line([(-6,4.5),(-5,7)],.9);line([(6,4.6),(5.4,6.6)],.9)
    if bite:shape([(4,-13,1),(5,-8),(8.5,-6.5),(6,-3),(9,0),(6.5,3),(8,8,1),(16,8,1),(16,-13,1)],bite,edge=False);line([(3.8,-11.4),(5,-8.2),(8.2,-6.5),(6,-3),(9,0),(6.5,3),(7.5,6)],1.2)
    off()
def leg(x0,y0,x1,y1,deg=0,back=False):
    tube([(x0,y0),((x0+x1)/2-.6,(y0+y1)/2),(x1,y1-3)],3.4,3.2,PAPER)
    rot(x1,y1,deg);shape([(-3.4,-6,1),(3.8,-6,1),(4.4,.4,1),(-9,.4,1),(-8,-4)] if not back else [(-4,-6,1),(4,-6,1),(5,.4,1),(-5,.4,1)],SO,w);off()
EL=[(-7,1),(-1,-9),(6,-1),(2,9),(-5,8)];ER=[(-8,1),(0,-10),(9,-1),(5,10),(-4,10)]
def eye(cx,cy,S,sx,sy,px,py,pr,lid=None,low=None):
    P=[(cx+a*sx,cy+b*sy) for a,b in S];shape(P,WH,1.35)
    def cut(a,b,up):
        Q=curve(P,True);c.save();c.move_to(*Q[0]);[c.line_to(*q) for q in Q];c.close_path();c.clip()
        l,rr=cx-14*sx,cx+14*sx;ya=cy+a*10*sy-(b*10*sy);yb=cy+a*10*sy+(b*10*sy);far=-40 if up else 40
        shape([(l,ya,1),(rr,yb,1),(rr,cy+far,1),(l,cy+far,1)],PAPER,1.35);c.restore();shape(P,None,1.35)
    if pr:dot(cx+px,cy+py,pr)
    if lid:cut(*lid,True)
    if low:cut(*low,False)
def head(e,x=0,y=0,deg=0):
    """e: expression settings"""
    rot(x,y,deg);st=e.get('stretch',0)
    shape([(-13,-55+st),(-21,-64+st*.7),(-21,-80),(-14,-93),(-2,-98),(1,-104-e.get('hair',0)),(4,-103-e.get('hair',0)),(3,-98,1),(9,-101-e.get('hair',0)),(9,-97,1),(19,-87),(22,-71),(20,-61+st*.6,1),(25,-59+st*.6),(18,-56+st),(4,-53+st)],PAPER,w)
    if e.get('shut'):
        for a,b in((-21,-10),(-6,6)):line([(a,-72),((a+b)/2,-75.5),(b,-72)],1.7)
        line([(-19,-79),(-12,-81.5)],1.1);line([(-4,-82),(5,-80)],1.1)
    else:
        s=e.get('s',(1,1));px,py=e.get('p',(-3.6,1.5));pr=e.get('pr',1.15);l=e.get('lid');lo=e.get('low')
        eye(-15-(s[0]-1)*4,-76,EL,s[0]*e.get('sl',1),s[1]*e.get('sl',1),px,py,pr,l and l[0],lo)
        eye(0+(s[0]-1)*5,-77,ER,*s,px,py,pr,l and l[1],lo)
    m=e.get('m','flat')
    if m=='flat':line([(-13,-60),(-8.5,-61.2),(-5,-60)],1.25)
    if m=='tight':line([(-13,-60.5),(-6,-60.5)],1.35)
    if m=='o':shape([(-11,-59),(-8.5,-62.5),(-6,-59),(-8.5,-55.8)],MOUTH,1.2)
    if m=='wave':line([(-15,-59),(-12.5,-61),(-10,-58.8),(-7.5,-61),(-5,-58.8),(-2.5,-60.5)],1.35)
    if m=='smile':shape([(-16,-63.5,1),(-7,-62.5),(2,-64,1),(-1,-57.5),(-7,-55.5),(-13,-57.5)],MOUTH,1.3)
    if m=='teeth':
        shape([(-16,-57,1),(-15,-62),(-7,-63.5),(1,-62),(2,-57,1),(-7,-58.5)],WH,1.3)
        for a in(-11.5,-7,-2.5):line([(a,-62.8),(a,-58.2)],.9,taper=None)
    if m=='down':line([(-14,-58),(-9,-61.5),(-3,-58.5)],1.35)
    if m=='scream':
        shape([(-17,-63),(-7,-66.5),(5,-63.5),(8,-50+st*.75),(-3,-57+st),(-14,-52+st*.75)],MOUTH,1.4);shape([(-8,-56+st*.86),(-2,-60+st*.86),(4,-55+st*.8),(-2,-56.5+st*.92)],'#C9545C',1)
    if m=='full':line([(-19,-61),(-14,-59.5),(-9,-61)],1.3);line([(-22,-66),(-26,-62),(-22,-57.5)],1.4);line([(-6,-65),(-2,-61),(-5,-56.5)],1.2)
    if e.get('sweat'):shape([(13,-88,1),(15.6,-82),(13,-79),(10.4,-82)],PAPER,1)
    if e.get('ticks'):
        for a,b,p,q in((-27,-86,-34,-91),(-22,-95,-26,-103),(24,-92,30,-99),(28,-82,36,-85)):line([(a,b),(p,q)],1.5)
    off()
E=dict(calm=dict(),suspicious=dict(lid=((-.1,.02),(-.1,-.02)),p=(-4,2.6),m='tight'),shocked=dict(s=(1.32,1.36),pr=.8,m='o',hair=5,ticks=1,p=(-2,0)),
 scared=dict(s=(1.15,1.12),pr=.75,m='wave',sweat=1,p=(-4,1)),happy=dict(low=(.35,0),pr=1.5,p=(-2.5,-1.5),m='smile'),angry=dict(lid=((-.12,.32),(-.12,-.32)),p=(-2,2.8),m='teeth'),
 defeated=dict(lid=((.12,-.14),(.12,.14)),p=(-2.5,5),m='down'),scream=dict(s=(1.2,1.25),pr=.8,m='scream',stretch=20,hair=6,p=(-1,0)))
def torso(back=False):
    shape([(-14,-27),(15,-27),(20,-16),(13,-9),(4,-10),(1,-13),(-4,-9),(-13,-9),(-18,-16)],NV,w)
    shape([(-10,-54),(0,-56),(12,-54),(19,-42),(19,-26),(11,-21),(-10,-21),(-18,-26),(-16,-42)],OR,w)
    line([(-12,-26),(1,-24.5),(15,-26)],1.1)
    if back:shape([(-12,-54),(0,-57),(13,-54),(12,-43),(1,-37),(-11,-43)],OR,w)
    else:line([(-3,-47),(-3.5,-41)],1.1);line([(4,-47),(4,-41)],1.1);line([(3,-35),(9,-36)],1.1);shape([(4,-56),(14,-60),(24,-54),(20,-46),(9,-48)],OR,w)
def arm(P,h=None,a=5.4,b=5.6):
    x,y=P[-1]
    if h=='fist':fist(x+(P[-1][0]-P[-2][0])*.25,y+(P[-1][1]-P[-2][1])*.25)
    elif h is not None:palm(x+(P[-1][0]-P[-2][0])*.2,y+(P[-1][1]-P[-2][1])*.2,h)
    tube(P,a,b,OR)
def stand():leg(-9,-14,-9,0);leg(8,-14,8,0)
HA_=dict(shut=1,m='scream',stretch=9,hair=2)
FAR=[(14,-48),(20,-38),(20,-29)]
def boy(x,y,e,near=((-10,-47),(-15,-37),(-22,-32)),nh='fist',far=FAR,fh='fist',sand=None,sfar=0,lean=0,flip=1,hd=(0,0,0),lift=0,tr=0,after=None,neck=None):
    ell(x+3*flip,y+1,27,6,SH);place(x+tr,y-lift,1,lean,flip)
    if sand and sfar:sandwich(*sand)
    if lift:leg(-9,-14,-11,3+lift*0,18);leg(8,-14,6,3+lift*0,18)
    else:stand()
    arm([*far],fh);torso()
    if neck:tube(neck,6,5.5,PAPER,1.5)
    head(e,*hd)
    if after:after()
    if sand and not sfar:sandwich(*sand)
    arm([*near],nh);off()
def boyback(x,y,s=1):
    ell(x+2,y+1,27*s,6*s,SH);at(x,y,s);w=1.5
    leg(-8,-14,-8,0,0,True);leg(8,-14,8,0,0,True);arm([(13,-48),(19,-38),(19,-29)],'fist');arm([(-13,-48),(-19,-38),(-19,-29)],'fist');torso(True)
    shape([(-14,-54),(-26,-58),(-20,-63,1),(-22,-76),(-18,-89),(-8,-97,1),(-8,-102),(-3,-98,1),(-2,-104),(2,-104),(3,-98),(16,-93),(22,-78),(19,-62),(11,-54),(0,-52)],PAPER,w);line([(-3,-66),(3,-67)],1.1);off()
# ------------------------------------------------------------ girl
GREEN='#38A169'
def buns(one=3):
    for q in(1,2):
        if one&q:
            k=-1 if q==1 else 1;shape([(k*15,-92),(k*21,-104),(k*32,-101),(k*31,-89),(k*21,-85)],PAPER,1.5);line([(k*22,-96),(k*27,-93)],1)
def girl(x,y,s=1,mode='blank',flip=1,back=0,hair=3,legs=1,arms=1,shadow=1,run=0,p=(3,1)):
    if shadow:ell(x+2,y+1,24*s,5.5*s,SH)
    place(x,y,s,0,flip);w=1.5
    if legs:
        for a in(-7,7):leg(a,-14,a+(a*1.6 if run else 0),0 if not run else -4,0 if not run else -a*4,bool(back))
    if arms==1:
        for q in(1,-1):tube([(q*11,-45),(q*18,-36),(q*18,-27)],4.6,4.6,PAPER);fist(q*18,-25)
    shape([(-11,-52),(11,-52),(17,-32),(24,-13,1),(0,-10),(-24,-13,1),(-17,-32)],GREEN,w);line([(-9,-29),(-10,-19)],1.1);line([(8,-28),(10,-18)],1.1)
    if arms==2:
        for q in(1,-1):tube([(q*11,-46),(q*24,-56),(q*27,-70)],4.6,4.6,PAPER);fist(q*27,-72)
    buns(hair)
    shape([(-12,-54),(-22,-66),(-22,-82),(-12,-95),(2,-98),(15,-93),(23,-80),(22,-65),(12,-54),(0,-51)],PAPER,w)
    if back:line([(0,-97),(1,-88)],1.1)
    else:
        line([(-13,-92),(-5,-86),(3,-91),(9,-86),(14,-91)],1.3)
        if mode=='laugh':
            for a,b in((-15,-4),(3,14)):line([(a,-74),((a+b)/2,-79),(b,-74)],1.7)
            shape([(-10,-69,1),(0,-71),(10,-69,1),(8,-56),(0,-52),(-8,-56)],MOUTH,1.4);shape([(-5,-57),(0,-60),(5,-57),(0,-54)],'#C9545C',edge=False)
        else:
            k=1.12 if mode=='scream' else 1
            eye(-9,-75,EL,k,k,*p,1.15);eye(8,-75,ER,k,k*.95,*p,1.15)
            if mode=='scream':shape([(-8,-64,1),(0,-66),(8,-64,1),(7,-53),(0,-50),(-7,-53)],MOUTH,1.4)
            elif mode=='sad':line([(-5,-58),(0,-61),(5,-58)],1.3)
            else:line([(-4,-60),(4,-60)],1.25)
    off()
# ------------------------------------------------------------ goose
EYX=[0]
def goose(x,y,s=.92,neck=((11,-33),(12.5,-45),(14,-54)),hd=(17.5,-60,0),walk=0,lid=1,neckonly=0,bodyonly=0,shadow=1):
    O='#F08A2C'
    if shadow:ell(x-1*s,y+1*s,21*s,5*s,SH)
    place(x,y,s)
    if not neckonly:
        for a,dx,dy in((-5,-walk*7,-abs(walk)*3 if walk<0 else 0),(5,walk*7,-abs(walk)*3 if walk>0 else 0)):
            line([(a,-13),(a+dx+.5,-2+dy)],2.8,INK,taper=None,wob=.05);line([(a,-13),(a+dx+.5,-2+dy)],1.3,O,taper=None,wob=.05)
            shape([(a+dx-1,-3+dy,1),(a+dx+8,0+dy,1),(a+dx-2,1+dy,1)],O,1.2)
    B=[(-27,-29,1),(-19,-28),(-8,-32),(3,-34),(12,-37),(18,-29),(13,-16),(-2,-11),(-17,-15),(-23,-22)]
    if not neckonly:shape(B,WH)
    if not bodyonly:
        hx,hy,ha=hd;a=math.radians(ha);h=lambda p:(hx+p[0]*math.cos(a)-p[1]*math.sin(a),hy+p[0]*math.sin(a)+p[1]*math.cos(a))
        Q=loc(list(neck));n=len(Q);d=np.gradient(Q,axis=0);d/=np.hypot(*d.T)[:,None]+1e-9;N=np.c_[d[:,1],-d[:,0]]
        w_=np.interp(np.linspace(0,1,n),[0,.25,1],[7.5,5,4.5])[:,None];step=max(1,n//max(4,int(n*.15/7)))
        L=(Q+N*w_)[::step];R=(Q-N*w_)[::step];hp=[h(p) for p in((-7.5,-4),(.5,-8),(7.5,-3),(6.5,4),(0,8))]
        P=[(*L[0],1),*map(tuple,L[1:-1]),*hp,*map(tuple,R[1:-1][::-1]),(*R[0],1)]
        ps=curve(P);c.set_source_rgb(*rgb(WH));c.move_to(*ps[0]);[c.line_to(*q) for q in ps];c.close_path();c.fill();ink(ps,1.5,taper=(1,1),wob=.12)
        shape([(*h((6.5,-4)),1),h((18.5,1)),h((17.5,3.5)),(*h((5.5,4)),1)],O,1.4);line([h((7.5,.5)),h((16.5,1.5))],1)
        line([h((-2,-3.5)),h((5,-1.5))],1.7,taper=(1,1));dot(*h((2+EYX[0],-.6)),1.2)
    if not neckonly:line([(-19,-23),(-8,-19),(4,-22),(8,-28)],1.3);line([(-13,-25),(-6,-23)],1)
    off()
# ------------------------------------------------------------ far grey people
def grey(kind,x,y,s=1,flip=1):
    """Big egg head, narrow neck, bell body, small arch at the bottom: no shoulders, arms or feet."""
    place(x,y,s,0,flip);e='#454545';w_=1.1
    H=lambda dx,dy,a=1,b=1:shape([(dx+a*u,dy+b*v) for u,v in((-8,.5),(-6.2,-6.5),(0,-9.2),(6.3,-6.4),(8,.8),(5.2,7),(0,8.6),(-5.4,6.8))],GD,w_,e)
    if kind=='tall':shape([(-4,-30,1),(-6,-17),(-9,0,1),(-5,.5,1),(-1,-3.5),(4,-3),(8.5,1,1),(7.5,-15),(4,-30,1)],GD,w_,e);H(.5,-36,.95,1)
    if kind=='bag':shape([(-3.5,-24,1),(-7,-12),(-10,0,1),(-4,0,1),(0,-3),(5,0,1),(12,0,1),(8.5,-13),(4,-24,1)],GD,w_,e);H(0,-30);shape([(2,-8),(7,-9),(11,-7),(10,-2.5),(5,-1.5),(2,-4)],GD,w_,e);line([(4.5,-8.6),(5.5,-13),(8,-12.6),(8.6,-8.4)],w_,e)
    if kind=='sit':shape([(-3.5,-19,1),(-6,-10),(-13,-7),(-14.5,0),(-14,13,1),(-8.5,13,1),(-8,1),(8,0,1),(7.5,-9),(4,-19,1)],GD,w_,e);H(0,-25,.95,.95)
    if kind=='rider':shape([(-4,-18,1),(-9,-8),(-12,0,1),(12,0,1),(9,-8),(4,-18,1)],GD,w_,e);H(0,-24,1.05,1.05)
    off()
# ------------------------------------------------------------ effects
def blast(x,y,R0,seed=5,ax=1.25,cols=('#F27A2E','#F7B27C','#FBF7EC','#3E9C93')):
    g=np.random.default_rng(seed)
    def star(n,a,b,col,edge=None,w_=1.4):
        P=[]
        for i in range(n*2):
            t=math.pi*i/n+g.uniform(-.05,.05);q=(b if i%2 else a)*g.uniform(.86,1.14);P.append((x+q*ax*math.cos(t),y+q*math.sin(t),1))
        shape(P,col,w_,edge) if edge else shape(P,col,edge=False)
    star(13,R0*1.42,R0*.8,cols[0]);star(13,R0*1.25,R0*.78,cols[1]);star(9,R0*.82,R0*.62,cols[2])
    for i in range(9):
        t=g.uniform(0,6.28);q=R0*g.uniform(.5,.85);a,b=x+q*ax*math.cos(t),y+q*math.sin(t);line([(a,b),(a+7*math.cos(t+.5),b+7*math.sin(t+.5)),(a+17*math.cos(t),b+17*math.sin(t))],2,cols[3])

def rays(cx,cy,n,c1,c2,ph=0):
    """flat burst behind a face, in the reel's own colours"""
    T.append(lambda x,y:(x,y));shape([(-9,-9,1),(369,-9,1),(369,649,1),(-9,649,1)],c1,edge=False)
    for i in range(n):
        a=ph+2*math.pi*i/n;b=a+math.pi/n*(.8 if i%3 else 1.15);shape([(cx,cy,1),(cx+900*math.cos(a),cy+900*math.sin(a),1),(cx+900*math.cos(b),cy+900*math.sin(b),1)],c2,edge=False)
    T.pop()
def clip_to(P):
    Q=curve(P,True);c.save();c.move_to(*Q[0]);[c.line_to(*q) for q in Q];c.close_path();c.clip()

WOOD,WOOD2='#C98F62','#A06A45'
def table(x0,x1,y,h=66,d=8):
    shape([(x0+4,y+h-8,1),(x1-4,y+h-8,1),(x1+4,y+h+6,1),(x0-6,y+h+6,1)],'#E2D3B4',edge=False)
    for x,q in((x0+16,-1),(x1-16,1)):shape([(x-5,y+d,1),(x+5,y+d,1),(x+5+q*5,y+h,1),(x-4+q*5,y+h,1)],WOOD2,1.4)
    shape([(x0,y,1),(x1,y,1),(x1,y+d,1),(x0,y+d,1)],WOOD,1.5)
GL=dict(H=[(0,0),(6,0),(6,-10),(12,-10),(12,0),(18,0),(18,-26),(12,-26),(12,-16),(6,-16),(6,-26),(0,-26)],A=[(0,0),(5,-26),(14,-26),(19,0),(13,0),(12,-6),(7,-6),(6,0)])
def haha(x,y,s,deg,n=4,col=INK,hole='#FFFFFF'):
    rot(x,y,deg);a=0
    for i in range(n):
        for ch in'HA':
            shape([(a+p*s,q*s*(1+.06*((i*7+ord(ch))%3-1)),1) for p,q in GL[ch]],col,edge=False)
            if ch=='A':shape([(a+8*s,-11*s,1),(a+9.5*s,-20*s,1),(a+11*s,-11*s,1)],hole,edge=False)
            a+=20.5*s
    off()
def full(col):shape([(-20,-20,1),(380,-20,1),(380,660,1),(-20,660,1)],col,edge=False)
def stripes(y1=352,cols=('#12B5AC','#7ADBD3','#0B6E72'),bg='#FFFFFF'):
    """laughing world: slanted flat bars. cols = main, light, dark"""
    shape([(-9,-9,1),(369,-9,1),(369,y1,1),(-9,y1,1)],bg,edge=False)
    for a,b,k in((-40,10,0),(36,41,2),(58,118,0),(124,127,2),(196,203,0),(222,262,1),(270,276,2),(322,372,0)):
        shape([(a,-9,1),(b,-9,1),(b+34,y1,1),(a+34,y1,1)],cols[k],edge=False)
def ground_line(y=236,marks=((40,470),(300,520),(120,590),(330,440))):
    """hairline horizon and grass ticks"""
    HAIR[0]=1;line([(-9,y),(90,y-5),(210,y-2),(369,y-7)],1)
    for x,q in marks:line([(x-6,q),(x-3,q-6),(x,q),(x+3,q-7),(x+6,q)],1)
    HAIR[0]=0
# ------------------------------------------------------------ painted layers
def put(a):
    """write an RGB float image (0-1, any size) to the canvas"""
    im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8));im=im.resize((W*K,H*K),Image.BICUBIC);sf.flush()
    np.ndarray((H*K,W*K,4),np.uint8,sf.get_data())[...,:3]=np.asarray(im)[...,::-1];sf.mark_dirty()
def polar(cx,cy,n=540):
    y,x=np.mgrid[0:960,0:540]/1.5;dx,dy=x-cx,y-cy;return np.hypot(dx,dy),np.arctan2(dy,dx)
def angn(th,seed,m,p=1):
    """smooth random value around the circle, m bumps"""
    k=np.random.default_rng(seed).uniform(0,1,m);t=(th/(2*np.pi)%1)*m;i=t.astype(int)%m;f=t-np.floor(t);f=f*f*(3-2*f);return (k[i]*(1-f)+k[(i+1)%m]*f)**p
HX=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
def blur(a,r):
    """near-Gaussian blur: three box passes on each axis"""
    if a.ndim==3:return np.dstack([blur(a[...,i],r) for i in range(3)])
    a=a.astype(np.float32);k=max(1,int(round(r*.95)))
    for ax in(0,1):
        for _ in range(3):
            q=np.cumsum(np.pad(a,[(k+1,k) if d==ax else (0,0) for d in(0,1)],mode='edge'),axis=ax,dtype=np.float64);n=a.shape[ax];a=((q.take(range(2*k+1,2*k+1+n),ax)-q.take(range(n),ax))/(2*k+1)).astype(np.float32)
    return a
def smoke(cx,cy,t,seed=3,grow=1.,dens=1.):
    """charcoal jets thrown out of one point. t = 0..1 age. returns darkness map"""
    r,th=polar(cx,cy);R=(120+430*(1-(1-t)**2.2))*grow
    a=angn(th,seed,9,1.6)*.75+angn(th,seed+1,23,2)*.5;fine=.72+.28*angn(th,seed+2,150)
    x=r/(R*(.35+.9*a));d=np.clip(1-x,0,1)**.8*np.clip((r-14)/40,0,1)*fine*(.35+a)
    return np.clip(blur(d,3+9*t)*1.5*dens,0,.96)
def bristles(cx,cy,r0,r1,n,seed,col,w=3.4,ax=1,ay=1,jit=.25):
    """hand-flicked tapered hairs pointing away from a centre"""
    g=np.random.default_rng(seed);T.append(lambda x,y:(x,y));c.set_source_rgb(*rgb(col))
    for i in range(n):
        a=2*math.pi*(i+g.uniform(-.4,.4))/n;q=r0*g.uniform(1-jit,1+jit);e=q+(r1-r0)*g.uniform(.35,1.1);ca,sa=math.cos(a),math.sin(a);h=w*g.uniform(.4,1)
        m=q+(e-q)*.3;c.move_to(cx+q*ca*ax,cy+q*sa*ay);c.line_to(cx+m*ca*ax-h*sa,cy+m*sa*ay+h*ca);c.line_to(cx+e*ca*ax,cy+e*sa*ay);c.line_to(cx+m*ca*ax+h*sa,cy+m*sa*ay-h*ca);c.close_path();c.fill()
    T.pop()
def mask_of(im,key):return (np.abs(im-np.array(key)).max(2)>.06).astype(float)

# ------------------------------------------------------------ timing
lin=lambda t:t
eo=lambda t:1-(1-t)**3
ei=lambda t:t**2.4
io=lambda t:t*t*(3-2*t)
def kf(f,*K_):
    """keys: (frame, value, ease into this key)"""
    if callable(K_[-1]):K_=(*K_[:-2],(*K_[-2][:2],K_[-1]))  # a trailing ease belongs to the last key
    if f<=K_[0][0]:return np.array(K_[0][1],float)
    for a,b in zip(K_,K_[1:]):
        if f<=b[0]:
            e=b[2] if len(b)>2 else io;t=e((f-a[0])/(b[0]-a[0]));return np.array(a[1],float)*(1-t)+np.array(b[1],float)*t
    return np.array(K_[-1][1],float)

# ---- ink world: dry brush, splatter, blade line, glint, and cutting a drawing in two
def dry(x0,y0,x1,y1,wd,seed,col=INK,n=26):
    """one dry brush stroke: many hair lines, solid at the start, broken at the end"""
    g=np.random.default_rng(seed);d=np.array((x1-x0,y1-y0),float);L=np.hypot(*d);d/=L;m=np.array((-d[1],d[0]))
    for i in range(n):
        u=(i/(n-1)-.5)*2;a=g.uniform(0,.06)+.05*u*u;b=g.uniform(.62,1.02)-.18*u*u;p=np.array((x0,y0))+m*u*wd/2;q=lambda t:tuple(p+d*L*t+m*math.sin(t*3)*wd*.12)
        line([q(a),q((a+b)/2),q(b)],wd/n*g.uniform(1.5,3.4),col,wob=.1)
        if g.random()<.5:line([q(b+.03),q(min(1.08,b+g.uniform(.06,.16)))],wd/n*1.1,col,wob=.1)
def splat(x,y,n,r,seed,col=INK):
    g=np.random.default_rng(seed)
    for i in range(n):a=g.uniform(0,6.28);q=r*g.uniform(.2,1)**.7;ell(x+q*math.cos(a),y+q*.6*math.sin(a),g.uniform(.5,2.6),g.uniform(.5,2.2),col)
def sever(fn,slide=0,cx=150,cy=303,deg=26.57):
    """draw fn as two pieces along the cut line; the upper piece has slid down the slope by slide"""
    DV=(math.cos(math.radians(deg)),math.sin(math.radians(deg)))
    P=lambda s_,o:[(cx+o*DV[0]+t*DV[0]+(s_*900*DV[1] if e else 0),cy+o*DV[1]+t*DV[1]-(s_*900*DV[0] if e else 0)) for t,e in((-900,0),(900,0),(900,1),(-900,1))]
    for s_,o in((-1,0),(1,slide)):
        Q=P(s_,o);c.save();c.move_to(*Q[0]);[c.line_to(*q) for q in Q[1:]];c.close_path();c.clip()
        T.append(lambda x,y,f=T[-1],o=o:f(x+o*DV[0],y+o*DV[1]));fn();T.pop();c.restore()
def slash(x0,y0,L,wd,col,deg=26.57):
    """one tapered blade line"""
    rot(x0,y0,deg);shape([(-L/2,0,1),(-L*.1,-wd/2),(L*.18,-wd*.38),(L/2,0,1),(L*.15,wd*.32),(-L*.15,wd/2)],col,edge=False);off()
def glint(x,y,r,col=WH):
    shape([(x,y-r,1),(x+r*.16,y-r*.16,1),(x+r,y,1),(x+r*.16,y+r*.16,1),(x,y+r,1),(x-r*.16,y+r*.16,1),(x-r,y,1),(x-r*.16,y-r*.16,1)],col,edge=False)
