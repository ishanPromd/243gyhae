"""The Stare: storyboard rig. One world, one camera: every panel is the same scene seen through cam(zoom, cx, cy)."""
import os
_src=''
os.chdir(CAST)                                             # folder that holds the approved cast code
exec(open('sheet.py').read().split("f_=lambda s:ImageFont")[0])
BG=PAPER;GD="#646464"                                  # cream paper, same as the skin; far-away grey measured in reference 01
def comp(fn):
    f=T[-1];T.append(lambda a,b:f(*fn(a,b)))
def place(x,y,s=1,lean=0,flip=1):comp(lambda px,py:(x+flip*(s*px-s*py*lean),y+s*py))
def at(x,y,s=1,lean=0):place(x,y,s,lean)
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
def sandwich(x,y,deg=0,bite=0,wrap=False):
    rot(x,y,deg);shape([(-12,1,1),(12,1,1),(12,6,1),(-12,6,1)],'#DFB185',1.3)
    shape([(-13,-1.5),(-8,-.3),(-3,-1.8),(3,-.2),(8,-1.6),(13,-1),(13,1),(7,2.2),(2,1),(-4,2.4),(-9,1),(-13,1.6)],'#5DAA4E',.6)
    shape([(-12.5,-1.5,1),(-10,-8),(0,-11),(10,-8),(12.5,-1.5,1)],'#DFB185',1.3)
    shape([(-13.5,2.2,1),(-6,3.4),(0,2.6),(7,3.6),(13.5,2,1),(11.5,8,1),(6,7),(3,9.5,1),(-4,7.6),(-10.5,9,1)],WH,1.2);line([(-6,4.5),(-5,7)],.9);line([(6,4.6),(5.4,6.6)],.9)
    if bite:shape([(4,-13,1),(5,-8),(8.5,-6.5),(6,-3),(9,0),(6.5,3),(8,8,1),(16,8,1),(16,-13,1)],bite,edge=False);line([(3.8,-11.4),(5,-8.2),(8.2,-6.5),(6,-3),(9,0),(6.5,3),(7.5,6)],1.2)
    off()
# ------------------------------------------------------------ goose
EYX=[0]
def goose2(x,y,s=.92,neck=((11,-33),(12.5,-45),(14,-54)),hd=(17.5,-60,0),walk=0,lid=1,neckonly=0,bodyonly=0,shadow=1):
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
# ------------------------------------------------------------ hat man (approved drawing; only chew, hat tilt and one arm are added)
_p=open('draw.py').read();_p=_p[_p.index("def passer("):_p.index("scenery();goose(")]
_p=_p.replace("def passer(x,y,s=1):","def man(x,y,flip=-1,chew=0,snack=0,reach=0,umb=1):\n    s=.78+(y-404)*.0016").replace("at(x,y,s);w=1.5","place(x,y,s,0,flip);w=1.5")
i=_p.index("    shape([(-24,-121)");j=_p.index("\n",i)
_p=_p[:i]+"""    k=chew;shape([(-24,-121+k),(-18,-127),(-12,-127),(-5,-126-k),(2,-120-k),(-6,-121),(-12,-123+k*.5),(-18,-121+k)],'#34332F',1.2)
    if chew:line([(1,-130),(5,-125),(2,-119)],1.2);line([(-26,-126),(-29,-122),(-26,-117)],1.2)
    if snack:sandwich(-22,-86,-8,bite=PAPER);fist(-14,-82);tube([(12,-98),(9,-78),(-8,-81)],5,5,PAPER)
    if reach:fist(-47,-62);tube([(10,-100),(-14,-78),(-42,-63)],5.4,5.4,PAPER)
"""+_p[j+1:]
for _a,_b in(("(a-4,-8)]","LE"),("(-33,-40)]","UM"),("(-20,-90)]","CO"),("(-10,-93)]","CO"),("(0,-149)]","HA"),("(-12,-142)]","HA")):
    assert _p.count(_a+",PAPER")==1,_a
    _p=_p.replace(_a+",PAPER",_a+","+_b)
_p=_p.replace("    shape([(-31,-76,1)","    if umb:shape([(-31,-76,1)",1);assert "if umb" in _p
_p=_p.replace("bite=PAPER)","bite=CO)").replace("5,5,PAPER)","5,5,CO)").replace("5.4,5.4,PAPER)","5.4,5.4,CO)")
# hat man's clothes: coat, hat, umbrella, trousers
OUTFIT=dict(slate=('#7089A8','#3F5270','#C24B45','#3A3F4B'),brown=('#A0745A','#5F4438','#3E6F78','#3F3733'),green=('#6B8F6A','#3F5B47','#B5533F','#37423A'),plum=('#8E6290','#573B5C','#2C3A63','#3B3340'),red=('#B14A55','#642D38','#5C6470','#3A3236'),grey=('#6B6F78','#3A3D45','#A8434D','#2F3138'))
CO,HA,UM,LE=OUTFIT['slate']
exec(_p)
# ------------------------------------------------------------ grey people: far away, one flat colour, no faces
def grey(kind,x,y,s=1,flip=1):
    """Big egg head, narrow neck, bell body, small arch at the bottom: no shoulders, arms or feet."""
    place(x,y,s,0,flip);e='#454545';w_=1.1
    H=lambda dx,dy,a=1,b=1:shape([(dx+a*u,dy+b*v) for u,v in((-8,.5),(-6.2,-6.5),(0,-9.2),(6.3,-6.4),(8,.8),(5.2,7),(0,8.6),(-5.4,6.8))],GD,w_,e)
    if kind=='tall':shape([(-4,-30,1),(-6,-17),(-9,0,1),(-5,.5,1),(-1,-3.5),(4,-3),(8.5,1,1),(7.5,-15),(4,-30,1)],GD,w_,e);H(.5,-36,.95,1)
    if kind=='bag':shape([(-3.5,-24,1),(-7,-12),(-10,0,1),(-4,0,1),(0,-3),(5,0,1),(12,0,1),(8.5,-13),(4,-24,1)],GD,w_,e);H(0,-30);shape([(2,-8),(7,-9),(11,-7),(10,-2.5),(5,-1.5),(2,-4)],GD,w_,e);line([(4.5,-8.6),(5.5,-13),(8,-12.6),(8.6,-8.4)],w_,e)
    if kind=='sit':shape([(-3.5,-19,1),(-6,-10),(-13,-7),(-14.5,0),(-14,13,1),(-8.5,13,1),(-8,1),(8,0,1),(7.5,-9),(4,-19,1)],GD,w_,e);H(0,-25,.95,.95)
    if kind=='rider':shape([(-4,-18,1),(-9,-8),(-12,0,1),(12,0,1),(9,-8),(4,-18,1)],GD,w_,e);H(0,-24,1.05,1.05)
    off()
def crowd():
    grey('tall',304,303);grey('bag',160,311,.95);grey('sit',282,289)
# ------------------------------------------------------------ lead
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
# ------------------------------------------------------------ bus
BUS,BUS2='#3E9C93','#2F7D78'
def bus(x0=238,door=0,goose_in=None,refl=0,lines=0):
    """x0 = front edge, wheels on y=318, travels left, door side faces us."""
    place(x0,318,1);w=1.5
    ell(100,1,110,5,SH)
    shape([(2,-14,1),(0,-60),(6,-128),(16,-146),(40,-150,1),(300,-150,1),(300,-14,1)],BUS,w)
    shape([(1,-40,1),(300,-40,1),(300,-32,1),(1,-32,1)],'#F3F1E6',1)
    shape([(3,-70,1),(8,-126,1),(14,-126,1),(14,-70,1)],'#DCE9E4',1.2)
    # doorway
    shape([(20,-130,1),(54,-130,1),(54,-12,1),(20,-12,1)],'#26313A' if door else BUS2,w)
    if door:
        shape([(20,-12,1),(54,-12,1),(54,-20,1),(20,-20,1)],'#9AA3A0',1.2);shape([(26,-20,1),(54,-20,1),(54,-29,1),(26,-29,1)],'#7E8885',1.2)
        shape([(20,-130,1),(25,-128,1),(25,-10,1),(20,-12,1)],'#DCE9E4',1.2);shape([(54,-130,1),(49,-128,1),(49,-10,1),(54,-12,1)],'#DCE9E4',1.2)
    else:
        for a in(22,38):shape([(a,-126,1),(a+14,-126,1),(a+14,-18,1),(a,-18,1)],'#DCE9E4',1.2)
    for i in range(5):
        a=62+i*48;shape([(a,-126,1),(a+40,-126,1),(a+40,-76,1),(a,-76,1)],'#DCE9E4',1.3)
        if i==goose_in:
            Q=curve([(a+.7,-125.3,1),(a+39.3,-125.3,1),(a+39.3,-76.7,1),(a+.7,-76.7,1)],True);c.save();c.move_to(*Q[0]);[c.line_to(*q) for q in Q];c.close_path();c.clip()
            shape([(a+2,-76,1),(a+2,-100),(a+14,-102),(a+16,-76,1)],'#A9B8B4',1);off();goose2(x0+a+8,318-52,.92);place(x0,318,1);c.restore();shape([(a,-126,1),(a+40,-126,1),(a+40,-76,1),(a,-76,1)],None,1.3)
        elif i in(1,2,4):
            Q=curve([(a+.7,-125.3,1),(a+39.3,-125.3,1),(a+39.3,-76.7,1),(a+.7,-76.7,1)],True);c.save();c.move_to(*Q[0]);[c.line_to(*q) for q in Q];c.close_path();c.clip()
            off();grey('rider',x0+a+{1:21,2:17,4:23}[i],318-75,1);place(x0,318,1);c.restore();shape([(a,-126,1),(a+40,-126,1),(a+40,-76,1),(a,-76,1)],None,1.3)
        elif refl!=1 or i:line([(a+8,-90),(a+18,-112)],.9,'#9DB5AE');line([(a+15,-88),(a+22,-103)],.9,'#9DB5AE')
        if refl and i==0:                                   # faint mirror image of the theft
            g='#B4C9C3';a+=1
            shape([(a+25,-104),(a+30,-109),(a+35,-104),(a+34,-97),(a+27,-97)],g,edge=False);shape([(a+26,-97,1),(a+35,-97,1),(a+36,-78,1),(a+25,-78,1)],'#D9BFA2',edge=False);line([(a+26,-93),(a+17,-91)],2.2,'#D9BFA2',taper=None)
            shape([(a+3,-108),(a+7,-113),(a+11,-108),(a+10,-100),(a+4,-100)],g,edge=False);shape([(a+0,-109,1),(a+14,-109,1),(a+14,-107.5,1),(a+0,-107.5,1)],'#8FA0B6',edge=False);shape([(a+3,-100,1),(a+11,-100,1),(a+13,-77,1),(a+1,-77,1)],'#A6B8CB',edge=False);line([(a+9,-96),(a+15,-91)],1.8,g,taper=None)
            shape([(a+13,-93,1),(a+19,-93,1),(a+19,-89.5,1),(a+13,-89.5,1)],'#D5B794',edge=False)
    for a in(92,250):ell(a,-6,14,14,INK);ell(a,-6,6,6,'#B9BDBA')
    shape([(-2,-26),(3,-29),(6,-25),(3,-21)],'#F3F1E6',1.1)
    if lines:
        for a,b,l in((306,-120,18),(304,-80,26),(306,-46,14)):line([(a,b),(a+l,b)],1.2)
    off()
def ground():
    """approved scenery; paper colour covers nothing"""
    global PAPER
    PAPER,o=BG,PAPER;scenery();PAPER=o;crowd()

# ------------------------------------------------------------ comic effects (own drawings, after the timing of reference 01, 9-15 s)
def blast(x,y,R0,seed=5,ax=1.25):
    g=np.random.default_rng(seed)
    def star(n,a,b,col,edge=None,w_=1.4):
        P=[]
        for i in range(n*2):
            t=math.pi*i/n+g.uniform(-.05,.05);q=(b if i%2 else a)*g.uniform(.86,1.14);P.append((x+q*ax*math.cos(t),y+q*math.sin(t),1))
        shape(P,col,w_,edge) if edge else shape(P,col,edge=False)
    star(13,R0*1.42,R0*.8,'#F27A2E');star(13,R0*1.25,R0*.78,'#F7B27C');star(9,R0*.82,R0*.62,'#FBF7EC')
    for i in range(9):
        t=g.uniform(0,6.28);q=R0*g.uniform(.5,.85);a,b=x+q*ax*math.cos(t),y+q*math.sin(t);line([(a,b),(a+7*math.cos(t+.5),b+7*math.sin(t+.5)),(a+17*math.cos(t),b+17*math.sin(t))],2,'#3E9C93')

def rays(cx,cy,n,c1,c2,ph=0):
    """flat burst behind a face, in the reel's own colours"""
    T.append(lambda x,y:(x,y));shape([(-9,-9,1),(369,-9,1),(369,649,1),(-9,649,1)],c1,edge=False)
    for i in range(n):
        a=ph+2*math.pi*i/n;b=a+math.pi/n*(.8 if i%3 else 1.15);shape([(cx,cy,1),(cx+900*math.cos(a),cy+900*math.sin(a),1),(cx+900*math.cos(b),cy+900*math.sin(b),1)],c2,edge=False)
    T.pop()
def honk(x,y,s,deg,col='#FEFEFC'):
    """hand-cut letters"""
    rot(x,y,deg);L=dict(H=[(0,-30),(8,-31),(8,-19),(16,-19),(16,-31),(24,-30),(24,0),(16,0),(16,-11),(8,-11),(8,0),(0,1)],N=[(0,-30),(9,-31),(17,-14),(17,-30),(25,-31),(25,0),(17,0),(8,-16),(8,0),(0,0)],K=[(0,-31),(8,-30),(8,-19),(17,-31),(26,-30),(15,-16),(27,0),(17,0),(8,-12),(8,0),(0,1)])
    a=0
    for i,ch in enumerate('HONK'):
        z=s*(1,1.14,1.02,1.2)[i]
        if ch=='O':
            shape([(a+13*z+13*z*math.cos(t),-15*z+16*z*math.sin(t)) for t in np.linspace(0,6.28,11)[:-1]],col,1.6);shape([(a+13*z+4.6*z*math.cos(t),-15*z+7*z*math.sin(t)) for t in np.linspace(0,6.28,9)[:-1]],INK,edge=False)
        else:shape([(a+p*z,q*z,1) for p,q in L[ch]],col,1.6)
        a+=30*z
    off()
def clip_to(P):
    Q=curve(P,True);c.save();c.move_to(*Q[0]);[c.line_to(*q) for q in Q];c.close_path();c.clip()
