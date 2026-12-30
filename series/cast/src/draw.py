import cairo,math,numpy as np
from PIL import Image
K=6; W,H=360,640              # drawn in 360x640 units, 2x supersampled 1080x1920
PAPER='#EFEFD8';INK='#0B0A08'
sf=cairo.ImageSurface(cairo.FORMAT_RGB24,W*K,H*K);c=cairo.Context(sf);c.scale(K,K)
rgb=lambda h:[int(h[i:i+2],16)/255 for i in(1,3,5)]
c.set_source_rgb(*rgb(PAPER));c.paint()
rng=np.random.default_rng(7);T=[lambda x,y:(x,y)]
def noise(n,step,wl):
    m=int(n*step/wl)+4;k=rng.normal(size=m);k=(k-k.mean())/(k.std()+1e-6);x=np.arange(n)*step/wl;return np.interp(x,np.arange(m),k)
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
def ink(Q,w=1.65,col=INK,taper=(4,6),wob=.22,var=.13):
    n=len(Q)
    if n<3:return
    Q=Q+np.c_[noise(n,.15,11),noise(n,.15,11)]*wob;r=w/2*(1+var*noise(n,.15,9));s=np.arange(n)*.15
    if taper:
        L=n*.15;a=min(taper[0],L*.3);b=min(taper[1],L*.4);r*=np.clip(.3+.7*s/a,0,1)*np.clip(.22+.78*(L-s)/b,0,1)
    c.set_source_rgb(*rgb(col))
    for (x,y),k in zip(Q,r):c.arc(x,y,max(k,.12),0,7);c.fill()
def line(P,w=1.65,col=INK,**k):
    if w<1.3:k.setdefault('wob',.1)
    ink(curve(P),w*(.88 if w<1.45 else 1),col,**k)
def shape(P,fill=PAPER,w=1.65,col=INK,gap=0,edge=True):
    Q=curve(P,True);c.set_source_rgb(*rgb(fill));c.move_to(*Q[0]);[c.line_to(*q) for q in Q];c.close_path();c.fill()
    if edge:
        over=np.r_[Q,Q[:14]];ink(over,w,col,taper=(1.5,3),wob=.16)
def ell(x,y,a,b,col):
    c.save();c.translate(x,y);c.scale(a,b);c.arc(0,0,1,0,7);c.restore();c.set_source_rgb(*rgb(col));c.fill()
def at(x,y,s=1,lean=0):
    T.append(lambda px,py:(x+s*px-s*py*lean,y+s*py))
def off():T.pop()
RED,TEAL,DARK,SH='#D9472E','#23918C','#34332F','#C0C0AE'

# ---------- scenery: thin, unfinished lines ----------
def scenery():
    g='#1A1915'
    # grey silhouettes: water tower + sheds
    G='#8B8B86'
    for P in([(30,262),(30,246),(41,238),(52,246),(52,262)],[(52,262),(52,252),(76,252),(76,262)],[(18,262),(18,254),(30,254),(30,262)]):shape([(a,b,1) for a,b in P],G,edge=False)
    shape([(88,226,1),(110,226,1),(110,208,1),(99,200,1),(88,208,1)],G,edge=False)
    for a,b in((90,87),(99,99),(108,111)):line([(a,226),(b,262)],1.5,G,taper=None,wob=.05)
    line([(0,263),(14,262)],.95,g);line([(26,262),(60,263),(104,262),(126,263.5)],1.05,g);line([(136,264),(146,256),(166,255),(176,262)],1.05,g);line([(334,259),(346,254),(360,256)],1.05,g);line([(338,266),(350,265)],.9,g)
    # bus shelter
    shape([(206,196,1),(330,190,1),(334,200,1),(204,206,1)],PAPER,1.2,g)
    for x in(214,322):shape([(x-2,204,1),(x+2,204,1),(x+2.4,306,1),(x-2.2,306,1)],PAPER,1.15,g)
    line([(220,224),(317,220)],1.1,g);line([(220,286),(268,284)],1.1,g);line([(276,284),(317,283)],1.1,g)
    line([(232,262),(247,236)],1,g);line([(239,266),(251,246)],1,g)
    shape([(238,290,1),(306,288,1),(309,294,1),(236,296,1)],PAPER,1.2,g)
    line([(246,296),(245,309)],1.2,g);line([(300,294),(301,307)],1.2,g)
    # stop pole
    line([(182,314),(181,250),(182,190)],1.5,g,taper=None);
    shape([(172,186),(182,176),(192,186),(182,196)],PAPER,1.2,g);line([(177,184),(187,184)],1.1,g);line([(178,188.5),(185,188)],1.1,g)
    shape([(175,204,1),(189,204,1),(189,222,1),(175,222,1)],PAPER,1.15,g);line([(178,209),(186,209)],.9,g);line([(178,213),(184,213)],.9,g)
    # kerb
    line([(0,318),(70,316),(118,315)],1.1,g);line([(130,314.5),(164,314)],1.1,g);line([(196,313.4),(262,312)],1.1,g);line([(274,311.6),(360,309)],1.1,g);line([(0,324),(48,322)],1,g);line([(204,319),(300,316)],1,g)
    # marks on the ground
    for x,y,s in((46,352,1),(318,356,1.1),(24,470,1.3)):
        line([(x-8*s,y),(x-2*s,y-.6)],1,g);line([(x,y),(x+2*s,y-4*s),(x+4*s,y-.5*s),(x+6*s,y-3*s),(x+7*s,y)],1,g);line([(x+11*s,y),(x+16*s,y-.4)],1,g)
    for x,y in((258,344),(98,560),(330,580)):shape([(x-6,y),(x-1,y-4),(x+6,y-1),(x+4,y+1)],PAPER,1,g)
    # crumbs
    # big flat ground shadow, corner
    shape([(0,560,1),(64,574,1),(46,604,1),(104,640,1),(0,640,1)],'#DEDCC0',edge=False)

# ---------- lead: beanie, dungarees ----------
def lead(x,y,s=1):
    ell(x+3*s,y+1*s,27*s,6*s,SH);at(x,y,s,.10);w=1.5
    # far arm, holding lunch up and away
    shape([(8,-51),(20,-54),(34,-66),(42,-86),(47.5,-85),(41,-63),(27,-48),(12,-41)],PAPER,w)
    # legs
    shape([(-9,-14,1),(-1,-14,1),(-2,-3),(-2,0,1),(-13,0,1),(-12,-3),(-8,-4)],PAPER,w)
    shape([(5,-14,1),(12,-15,1),(15,-5),(18,-4),(17,0,1),(6,-1,1),(7,-5)],PAPER,w)
    # sweater
    shape([(-9,-53),(0,-55),(11,-53),(15,-40),(14,-28,1),(-13,-28,1),(-14,-40)],PAPER,w)
    # dungarees
    shape([(-8,-44,1),(9,-45,1),(10,-33),(15,-29),(17,-12),(14,-9,1),(4,-9,1),(2,-15,1),(0,-9,1),(-12,-9,1),(-15,-14),(-14,-29),(-9,-34)],TEAL,w)
    line([(-7,-44),(-6,-53)],1.7);line([(8,-45),(9,-53)],1.7)
    line([(-3,-37),(4,-37.5)],1.2);line([(-9,-22),(-4,-19)],1.1);line([(12,-24),(9,-20)],1.1)
    # near arm: flat palm toward the goose
    shape([(-9,-50),(-16,-46),(-24,-39),(-27,-40),(-27.5,-46),(-30,-46.5),(-30.5,-41,1),(-34,-45),(-36,-43),(-33,-38,1),(-38,-39),(-38,-36.5),(-32,-34),(-26,-32),(-17,-34),(-9,-40)],PAPER,w)
    # head
    shape([(-15,-56),(-22,-64),(-22,-78),(-13,-89),(4,-92),(19,-86),(25,-73),(21,-60),(5,-53)],PAPER,w)
    # beanie: slumps backwards
    shape([(-22,-77),(-18,-91),(-4,-101),(12,-101),(25,-96),(33,-86),(33,-79),(27,-80),(24,-74),(2,-79)],RED,w)
    line([(-19,-82),(3,-85),(24,-80)],1.4);line([(24,-94),(27,-87)],1.1);line([(-11,-85),(-11,-81)],1);line([(-2,-86),(-2,-82)],1);line([(8,-86),(8,-81.5)],1);line([(17,-84),(16.5,-80)],1)
    # face
    for ex in(-17.5,-7):
        q=T[-1](ex,-68.3);c.set_source_rgb(*rgb(INK));c.arc(*q,1.05*s,0,7);c.fill()
    line([(-20.5,-69.8),(-14,-70.3)],1.15);line([(-10.5,-70.6),(-2.5,-70.2)],1.15)
    line([(-14.5,-60.5),(-9.5,-60.9)],1.2)
    line([(23,-68),(27.5,-64.5),(23.5,-64.5),(25.5,-60.5),(20.5,-61)],1.5)      # hair at the nape
    shape([(8,-75.5,1),(10.3,-70.5),(8,-68),(5.7,-70.5)],PAPER,1)
    # sandwich
    T.append((lambda f:lambda a,b:f(a+13,b-12))(T[-1]))
    shape([(20,-78,1),(43,-87,1),(44.5,-82,1),(22,-73,1)],'#DFB185',1.4);line([(20,-79.5),(26,-83),(32,-83.5),(38,-87),(44,-88.5)],2.3,'#5DAA4E',taper=None)
    shape([(19,-81),(23,-90),(35,-96),(43.5,-90,1),(20,-80,1)],'#DFB185',1.4)
    shape([(27,-81,1),(29,-84),(32,-82,1),(34,-85),(36.5,-81),(35,-75),(30,-73)],PAPER,1.4)
    T.pop()
    off()

# ---------- goose ----------
def goose(x,y,s=1):
    ell(x-1*s,y+1*s,21*s,5*s,SH);at(x,y,s);w=1.5;O='#F08A2C'
    for a in(-5,5):
        line([(a,-13),(a+.5,-2)],2.6,INK,taper=None,wob=.05);line([(a,-13),(a+.5,-2)],1.2,O,taper=None,wob=.05)
        shape([(a-1,-3,1),(a+8,0,1),(a-2,1,1)],O,1.2)
    shape([(-27,-29,1),(-19,-28),(-8,-32),(2,-33),(7,-41),(7,-55),(10,-65),(18,-68),(25,-63),(24,-55),(17,-51),(16,-40),(18,-29),(13,-16),(-2,-11),(-17,-15),(-23,-22)],'#FEFEFC',w)
    line([(-19,-23),(-8,-19),(4,-22),(8,-28)],1.3);line([(-13,-25),(-6,-23)],1)
    shape([(24,-64,1),(36,-59),(35,-56.5),(23,-56,1)],O,1.4);line([(25,-59.5),(34,-58.5)],1)
    line([(15.5,-63.5),(22.5,-61.5)],1.7,taper=(1,1));q=T[-1](19.5,-60.6);c.set_source_rgb(*rgb(INK));c.arc(*q,1.2*s,0,7);c.fill()
    off()

# ---------- uncoloured passer-by, near camera ----------
def passer(x,y,s=1):
    ell(x,y,30*s,8*s,SH);at(x,y,s);w=1.5
    for a in(-9,8):shape([(a-4,-24,1),(a+4,-24,1),(a+3,-7),(a+3,-1,1),(a-11,0,1),(a-10,-4),(a-4,-8)],PAPER,w)
    # folded umbrella behind
    shape([(-31,-76,1),(-27,-77,1),(-24,-40),(-30,-6),(-33,-40)],PAPER,1.4);line([(-29,-77),(-29,-90),(-33,-95),(-37,-91)],1.7);line([(-29,-68),(-30,-22)],1)
    # coat
    shape([(-12,-112),(0,-115),(12,-111),(21,-88),(24,-50),(27,-23),(0,-17),(-25,-22),(-22,-55),(-20,-90)],PAPER,w)
    line([(-3,-108),(-6,-70),(-6,-24)],1.1);line([(-12,-54),(-18,-52)],1.1);line([(14,-42),(18,-30)],1);line([(-1,-88),(0,-87)],1.8);line([(-2,-72),(-1,-71)],1.8)
    line([(14,-100),(16,-80),(8,-66)],1.5)
    shape([(-14,-108),(-22,-98),(-31,-84),(-32,-79),(-26,-77),(-18,-86),(-10,-93)],PAPER,w)
    # head, hat brim over the eyes, moustache
    shape([(-19,-120),(-22,-136),(-17,-150),(2,-154),(18,-148),(21,-132),(16,-117),(0,-111)],PAPER,w)
    shape([(-19,-146),(-15,-167),(2,-172),(17,-166),(20,-146),(0,-149)],PAPER,w);shape([(-33,-141),(-20,-149),(2,-151),(24,-148),(33,-140),(10,-143),(-12,-142)],PAPER,w)

    shape([(-24,-121),(-18,-127),(-12,-127),(-5,-126),(2,-120),(-6,-121),(-12,-123),(-18,-121)],'#34332F',1.2)
    line([(17,-134),(21,-131),(18,-127)],1.2)
    off()
scenery();goose(98,410,.92);lead(190,404,1.0);passer(292,540,1.0)
a=np.ndarray((H*K,W*K,4),np.uint8,sf.get_data())[...,2::-1]
im=Image.fromarray(a.copy()).resize((1080,1920),Image.LANCZOS);im.save('out/test_frame_01.png')
