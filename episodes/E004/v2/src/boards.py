"""The Last Card v2, 'one cut': storyboard panels.  python boards.py OUTDIR [p1 p2 ...]   (uses the comedy-reel-studio skill toolkit)"""
import sys,os
D_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(D_,'../../../../.claude/skills/comedy-reel-studio/scripts'))
from reelkit import *
import reelkit as rk
OUT=os.path.abspath(sys.argv[1]);os.makedirs(OUT,exist_ok=True)
GR,CARD,CARD2,VEST=PAPER,'#E8483F','#F7B4A8','#7A2E5A';VIO=('#7C5CE0','#C3B4F7','#3B2782')
rk.GL.update(C=[(18,-19),(12,-19),(10,-21.5),(7,-20),(6,-13),(7,-6),(10,-4.5),(12,-7),(18,-7),(15,0),(9,1),(2,-1),(0,-13),(2,-25),(9,-27),(15,-26)],O=[(9,1),(2,-2),(0,-13),(2,-24),(9,-27),(16,-24),(18,-13),(16,-2)])
def word(s_,x,y,s,deg,col=INK,hole='#FFFFFF'):
    rot(x,y,deg);a=0
    for ch in s_:
        if ch==' ':a+=12*s;continue
        shape([(a+p*s,q*s,1 if ch in 'HA' else 0) for p,q in rk.GL[ch]],col,edge=False)
        if ch=='A':shape([(a+8*s,-11*s,1),(a+9.5*s,-20*s,1),(a+11*s,-11*s,1)],hole,edge=False)
        if ch=='O':shape([(a+9*s,-5*s),(a+6.4*s,-13*s),(a+9*s,-21*s),(a+11.6*s,-13*s)],hole,edge=False)
        a+=20.5*s
    off()
def card(x,y,deg=0,s=1,back=CARD):
    """x,y = middle of the bottom edge"""
    place(x,y,s);rot(0,0,deg);shape([(-9.5,0,1),(9.5,0,1),(9.5,-26,1),(-9.5,-26,1)],WH,1.2)
    shape([(-7,-2.6,1),(7,-2.6,1),(7,-23.4,1),(-7,-23.4,1)],back,edge=False);shape([(0,-18,1),(4,-13,1),(0,-8,1),(-4,-13,1)],WH,edge=False);off();off()
def tower(x,y,rows=8,s=1,top=1):
    """pyramid of upright cards with flat cards between the rows"""
    g=np.random.default_rng(5);W_,H_=21.5*s,29*s
    for r in range(rows):
        n=rows-r;yy=y-r*H_
        for i in range(n):card(x+(i-(n-1)/2)*W_,yy,g.uniform(-3.5,3.5),s,CARD if (i+r)%2 else '#C9322F')
        a=n*W_/2-2*s;shape([(x-a,yy-26.4*s,1),(x+a,yy-26.4*s,1),(x+a,yy-28.8*s,1),(x-a,yy-28.8*s,1)],WH,1.1)
    if top:card(x,y-rows*H_,0,s)
    return y-rows*H_
def feather(x,y,deg=0,s=1):
    place(x,y,s);rot(0,0,deg);shape([(-15,1,1),(-9,-5),(2,-6.5),(14,-2,1),(6,4),(-6,5)],WH,1.3);line([(-20,2.5),(-6,0),(11,-2)],1);line([(-3,5),(-1,.5)],.8);line([(3,4.6),(4,.2)],.8);off();off()
def gh(x,y,s=1.05):
    place(x,y,s);shape([(-5,0),(-3.5,-5),(1.5,-6),(5.5,-1.5),(3.5,4),(-2,5)],GR,1.4);line([(-1,-4.5),(-.4,-1.5)],.9);line([(2,-4.4),(2.4,-1.4)],.9);off()
def limb(P,a=6.4,b=5.6,col='#F4F1EA'):tube(P,a,b,col,1.5);gh(*P[-1])
def mhead(e,x=0,y=0,deg=0):
    """card master's head: egg, grey side hair, two eyes, heavy brows, dot nose. e = mood"""
    rot(x,y,deg);puff=e=='hold';red={'hold':'#EE8F84','ah':'#F3C9BC','tickle':'#F2DCCB'}.get(e,GR);q=7 if puff else 0
    shape([(0,-50),(-17,-43),(-21,-24),(-17-q,-6),(-9,3),(0,5),(9,3),(17+q,-6),(21,-24),(17,-43)],red,1.6)
    for s_ in(-1,1):shape([(s_*20,-26),(s_*26,-29),(s_*27,-20),(s_*20,-16)],red,1.4)
    for s_ in(-1,1):shape([(s_*17,-43,1),(s_*23,-44),(s_*25,-38),(s_*29,-35),(s_*25,-29),(s_*20,-28,1),(s_*20,-36)],'#A9A9A6',1.3)
    sh=e in('ah','proud','relief','hold')
    for s_ in(-1,1):
        if sh:
            if e in('hold','ah'):line([(s_*13,-31),(s_*5,-27),(s_*13,-23)],1.8)
            else:line([(s_*13,-26),(s_*8.5,-30),(s_*4,-26)],1.7)
        else:
            k=1.25 if e in('horror','tickle') else 1;ell(s_*8.6,-27,7*k+.8,8.2*k+.8,INK);ell(s_*8.6,-27,7*k,8.2*k,WH)
            p={'horror':(0,0),'tickle':(-s_*4.6,4.4),'focus':(-1,-3),'side':(-4,1)}[e];dot(s_*8.6+p[0],-27+p[1],1.3 if e!='horror' else .9)
        b=-40 if e in('horror','tickle','ah','relief') else -37;t={'horror':-3,'tickle':-3,'ah':-4,'hold':4,'focus':1.5}.get(e,-1)
        line([(s_*15,b-t*-.6),(s_*8,b-1.5),(s_*3.5,b+t)],4.2,'#2A2928',taper=(1,1))
    ell(0,-17,3.4,3,'#C94A44' if e in('tickle','ah','hold','sneeze') else '#D9B9A6')
    if e in('focus','side'):line([(-5,-6),(0,-7),(5,-6)],1.4)
    if e=='proud':line([(-7,-8),(0,-4),(7,-8)],1.6)
    if e=='tickle':line([(-8,-7),(-4,-9.5),(0,-6.5),(4,-9.5),(8,-7)],1.5)
    if e=='ah':shape([(-9,-9),(0,-12),(9,-9),(7,1),(0,3.5),(-7,1)],MOUTH,1.5)
    if e=='hold':line([(-4,-7),(0,-8.5),(4,-7)],2);[line([(s_*17,-9),(s_*20,-5)],1.1) for s_ in(-1,1)]
    if e=='relief':shape([(-3,-7),(0,-9.5),(3,-7),(0,-4)],MOUTH,1.3)
    if e=='horror':shape([(-5,-8),(0,-11),(5,-8),(4,0),(0,2),(-4,0)],MOUTH,1.4)
    off()
def master(x,y,s=1,L=((-13,-92),(-24,-78),(-20,-60)),R=((13,-92),(24,-78),(20,-60)),e='focus',hd=(0,0,0),legs=1,lean=0,front=0,flip=1):
    """tall thin card master; feet at x,y"""
    place(x,y,s,lean,flip);w_=1.5
    if legs==1:
        for s_ in(-1,1):shape([(s_*1,-52,1),(s_*13,-52,1),(s_*12,-5,1),(s_*4,-5,1)],'#3A3F4B',w_);shape([(s_*3,-6,1),(s_*13,-6,1),(s_*19,1,1),(s_*3,1,1)],'#1F1E22',w_)
    if legs==2:                                              # sitting on the floor, legs out
        for s_ in(-1,1):tube([(s_*7,-46),(s_*20,-40),(s_*32,-30)],7,6,'#3A3F4B');shape([(s_*27,-32,1),(s_*36,-36,1),(s_*40,-24,1),(s_*31,-20,1)],'#1F1E22',w_)
    if not front:limb(L);limb(R)
    shape([(-14,-98),(14,-98),(17,-78),(13,-48,1),(-13,-48,1),(-17,-78)],VEST,w_);shape([(-7,-99,1),(7,-99,1),(0,-74,1)],'#F4F1EA',1.2);dot(0,-68,1.3,WH);dot(0,-59,1.3,WH)
    shape([(-5,-104,1),(5,-104,1),(5,-97,1),(-5,-97,1)],GR,1.2)
    mhead(e,hd[0],-103+hd[1],hd[2]);shape([(0,-98,1),(-8,-103,1),(-8,-93,1)],'#1F1E22',1);shape([(0,-98,1),(8,-103,1),(8,-93,1)],'#1F1E22',1)
    if front:limb(L);limb(R)
    off()
def ladder(x,y,h=150,s=1):
    place(x,y,s)
    for a,b in((-15,-9),(15,9)):line([(a,0),(b,-h)],5,INK,taper=None,wob=.1);line([(a,0),(b,-h)],3,WOOD,taper=None,wob=.1)
    for i in range(1,8):
        t=i/8;k=15-6*t;line([(-k,-h*t),(k,-h*t)],4.4,INK,taper=None,wob=.1);line([(-k,-h*t),(k,-h*t)],2.6,WOOD,taper=None,wob=.1)
    off()
def hall():
    ground_line(262);grey('tall',26,268);grey('bag',338,272,.95)
TX,TY=150,452
def stage(top,e,L,R,hd=(0,0,0),lad=1):
    hall();table(48,252,TY,46,7);tower(TX,TY,8,1,top)
    if lad:ell(298,498,24,5,SH);ladder(296,498,150)
    master(296,360,1.08,L,R,e,hd,front=1)
TOPY=TY-8*29

# ================================================================= v2: ink world and the one cut
VER='#D8322B';RICE='#F3EFE4';NIGHT='#121015';SL=.5;AN=math.degrees(math.atan(SL));CX,CY=150,303
DV=(math.cos(math.radians(AN)),math.sin(math.radians(AN)))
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
def sever(fn,off=0,cx=CX,cy=CY,gap=.8):
    """draw fn as two pieces along the cut line; the upper piece has slid down the slope by off"""
    P=lambda s_,o:[(cx+o*DV[0]+t*DV[0]+(s_*900*DV[1] if e else 0),cy+o*DV[1]+t*DV[1]-(s_*900*DV[0] if e else 0)) for t,e in((-900,0),(900,0),(900,1),(-900,1))]
    for s_,o in((-1,0),(1,off)):
        Q=P(s_,o);c.save();c.move_to(*Q[0]);[c.line_to(*q) for q in Q[1:]];c.close_path();c.clip()
        T.append(lambda x,y,f=T[-1],o=o:f(x+o*DV[0],y+o*DV[1]));fn();T.pop();c.restore()
def slash(x0,y0,L,wd,col,deg=AN):
    """one tapered blade line"""
    rot(x0,y0,deg);shape([(-L/2,0,1),(-L*.1,-wd/2),(L*.18,-wd*.38),(L/2,0,1),(L*.15,wd*.32),(-L*.15,wd/2)],col,edge=False);off()
def glint(x,y,r,col=WH):
    shape([(x,y-r,1),(x+r*.16,y-r*.16,1),(x+r,y,1),(x+r*.16,y+r*.16,1),(x,y+r,1),(x-r*.16,y+r*.16,1),(x-r,y,1),(x-r*.16,y-r*.16,1)],col,edge=False)
def ronin(x,y,s=1,col=INK,mode='draw',flip=1,eye_=WH):
    """the card master as a black ink shape. draw = hand on the hidden card; done = after the cut"""
    place(x,y,s,0,flip);Z=lambda P,k=col:shape(P,k,edge=False)
    Z([(-6,-46),(10,-46),(20,-30),(38,-22),(42,-4,1),(54,0,1),(30,0,1),(30,-12),(12,-18),(-2,-24),(-20,-12),(-40,-2,1),(-56,0,1),(-52,-7,1),(-36,-16),(-20,-38)])
    Z([(-14,-44),(12,-42),(24,-74),(22,-86),(6,-88),(-8,-74)])
    rot(24,-86,14 if mode=='draw' else 4);Z([(0,-40),(-14,-34),(-17,-18),(-13,-3),(0,2),(12,-3),(17,-18),(14,-34)])
    for q in(-1,1):Z([(q*14,-31,1),(q*21,-33,1),(q*21,-28,1),(q*27,-26,1),(q*23,-22,1),(q*26,-16,1),(q*17,-14,1)],'#A9A9A6')
    if mode=='draw':shape([(-8,-22,1),(3,-17,1),(-7,-17,1)],eye_,edge=False);shape([(16,-22,1),(6,-17,1),(15,-17,1)],eye_,edge=False)
    else:line([(2,-18),(7,-16),(12,-18)],1.8,eye_)
    off()
    for k in(-1,1):Z([(17,-86,1),(17+k*9,-91,1),(17+k*9,-80,1)],VER)
    if mode=='draw':
        tube([(16,-80),(6,-62),(-14,-52)],6,5,col,.1);tube([(6,-80),(-12,-68),(-20,-54)],6.4,5,col,.1);card(-26,-42,-64,.95)
    else:
        tube([(16,-80),(44,-84),(70,-92)],6,4.6,col,.1);tube([(4,-78),(-18,-70),(-36,-58)],6,4.6,col,.1);card(78,-90,62,1)
    off()
def far():
    """something far away that will also be cut"""
    shape([(34,264,1),(34,214,1),(41,214,1),(41,204,1),(55,204,1),(55,214,1),(62,214,1),(62,264,1)],'#8B8B88',edge=False)
    for x in(41,51):
        for y in(222,234,246):shape([(x-2,y,1),(x+2,y,1),(x+2,y+6,1),(x-2,y+6,1)],BG,edge=False)
def base(off=0,cutline=0,man=None,towers=1):
    ground_line(262);grey('bag',338,272,.95)
    B(2);sever(lambda:(B(2),far()),off*.55)
    table(48,252,TY,46,7);ell(298,498,24,5,SH)
    if towers:sever(lambda:(B(4),tower(TX,TY,8,1,1)),off)
    def lad():
        B(5);ladder(296,498,150)
        if man:man()
    sever(lad,off*.42)
    if cutline:slash(CX-2,CY,250,.9,INK)
def half_feather(x,y,deg,s,side):
    c.save();q=T[-1](x,y);a=math.radians(deg+90);u=(math.cos(a),math.sin(a));n_=(u[1]*-side,u[0]*side) if 0 else (math.cos(math.radians(deg))*side,math.sin(math.radians(deg))*side)
    c.move_to(q[0]-u[0]*60,q[1]-u[1]*60);c.line_to(q[0]+u[0]*60,q[1]+u[1]*60);c.line_to(q[0]+u[0]*60+n_[0]*90,q[1]+u[1]*60+n_[1]*90);c.line_to(q[0]-u[0]*60+n_[0]*90,q[1]-u[1]*60+n_[1]*90);c.close_path();c.clip();feather(x,y,deg,s);c.restore()
def p1():
    ground_line(262);grey('bag',338,272,.95);B(2);far();table(48,252,TY,46,7);B(4);tower(TX,TY,8,1,0)
    ell(298,498,24,5,SH);B(5);ladder(296,498,150);master(296,360,1.08,((-13,-92),(-52,-106),(-100,-124)),((13,-92),(24,-76),(14,-60)),'focus',(-2,0,-5),front=1);card(185,TOPY-3,-4)
    B(3);boyback(96,560,.9);girl(158,566,.86,back=1);goose(306,586,.95);feather(262,470,-25,.9);line([(280,520),(272,504),(278,490)],1);line([(258,484),(254,492)],1)
def p2():
    master(206,814,3.6,L=((-13,-92),(-30,-84),(-34,-66)),R=((13,-92),(29,-82),(21,-66)),e='side',legs=0)
    card(276,560,14,2.7);gh(281,574,3.7);glint(306,492,17,WH);glint(306,492,9,VER)
    feather(92,250,-18,2.3);line([(128,120),(92,146),(134,176),(100,212)],1.4)
    B(6);tower(34,640,3,1.9)
def p3():
    full(RICE);ell(214,262,104,104,VER);dry(-10,520,380,506,54,3);dry(20,560,330,556,16,4);splat(120,496,26,90,5);splat(300,480,16,60,8)
    B(4);ronin(168,508,1.75);feather(272,236,-24,1.7);line([(300,150),(276,172),(302,196)],1.2)
def p4():
    full(NIGHT);ell(214,250,104,104,VER)
    slash(180,310,520,13,WH);slash(190,315,300,3.4,VER)
    half_feather(150,214,-24,2.3,-1);half_feather(252,214,-8,2.3,1)
    B(4);ronin(208,540,1.2,WH,'done',eye_=NIGHT);dry(110,548,350,543,12,6,WH,14);dry(20,545,150,546,5,9,WH,8)
    splat(180,300,18,150,5,WH)
def p5():
    base(0,0,lambda:master(296,360,1.08,((-13,-92),(-40,-92),(-60,-112)),((13,-92),(24,-76),(14,-60)),'proud',(0,0,-4),front=1))
    card(231,238,-12,.8);glint(238,212,8,VER)
    half_feather(196,506,30,.9,-1);half_feather(232,520,-30,.9,1)
    B(3);boy(70,566,dict(E['shocked'],p=(5,-3)),near=((-10,-47),(-20,-50),(-15,-62)));girl(150,570,.92,'blank',arms=2,p=(3,-4));goose(306,588,.95,hd=(17.5,-60,-10))
    # the only clue: one hair-thin line through the tower
    slash(CX,CY,92,1.3,INK)
def p6():
    s=2.35;x,y=150,770
    sever(lambda:(B(4),tower(x,y,8,s,1)),44,150,372)
    slash(138,366,176,1.6,INK);slash(196,394,170,1.6,INK)
    B(5);master(330,800,2.5,L=((-13,-92),(-20,-84),(-22,-70)),R=((13,-92),(24,-80),(26,-64)),e='side',legs=0)
    line([(222,250),(232,256)],1.4);line([(226,238),(238,243)],1.4)
def p7():
    base(40,0,lambda:master(296,360,1.08,((-13,-92),(-26,-78),(-22,-60)),((13,-92),(26,-78),(22,-60)),'horror',(0,0,0),front=1))
    B(3);boy(66,566,dict(E['shocked'],p=(5,-4)),near=((-10,-47),(-20,-50),(-15,-62)));girl(142,570,.92,'scream',arms=2,p=(4,-4))
    B(8);goose(236,588,1.0);half_feather(290,590,10,.9,-1);half_feather(322,598,-20,.9,1)
def p8():
    full(NIGHT);ell(150,236,112,112,VER);dry(-10,540,380,528,46,3,'#F3EFE4');splat(210,520,26,120,5,'#F3EFE4')
    B(8);goose(120,530,2.7,neck=((11,-33),(4,-42),(10,-49)),hd=(20,-53,4),shadow=0);card(226,398,72,1.55);glint(262,384,15,WH)
    B(4);ronin(296,268,.42,'#F3EFE4','draw',-1,NIGHT);dry(262,270,334,268,5,7,'#F3EFE4',8)
    for a,b,k in((60,150,-20),(286,120,30),(330,170,80)):feather(a,b,k,.9)
def p9():
    ground_line(262);grey('bag',338,272,.95);B(2);sever(lambda:(B(2),far()),12)
    g=np.random.default_rng(3);ell(92,470,80,10,SH)
    for i in range(26):
        u=max(-1,min(1,g.normal()*.45));card(92+u*76,470-g.uniform(0,1)*44*(1-abs(u))+4,g.uniform(-95,95),.95,CARD if i%2 else '#C9322F')
    X,Y=186,512;ell(X,Y+1,28,6,SH);place(X,Y,1.12)
    for q in(-1,1):tube([(q*8,-34),(q*8,-18),(q*8,-6)],4.4,4,PAPER)
    shape([(-22,-10),(-12,-15),(0,-11),(12,-15),(22,-10),(24,-2),(10,2),(-10,2),(-24,-2)],'#3A3F4B',1.5);line([(-14,-9),(-6,-6),(-12,-3)],1);line([(12,-9),(6,-5),(13,-3)],1)
    shape([(-15,-54,1),(15,-54,1),(18,-28,1),(3,-28,1),(0,-36),(-3,-28,1),(-18,-28,1)],WH,1.5)
    for a,b in((-9,-45),(0,-46),(9,-45),(-11,-34),(11,-34)):shape([(a,b-4,1),(a+3,b,1),(a,b+4,1),(a-3,b,1)],VER,edge=False)
    off();master(X,Y,1.12,((-13,-92),(-25,-78),(-24,-62)),((13,-92),(25,-78),(24,-62)),'side',(0,0,0),legs=0,front=1)
    B(8);goose(268,520,1.15,hd=(17.5,-60,-8));B(9);card(311,456,64,.9)
    B(3);boy(66,592,dict(shut=1,m='smile',hair=3),flip=-1);girl(136,598,.92,'laugh',arms=1)
for n in sys.argv[2:] or [f'p{i}' for i in range(1,10)]:
    start(int(n[1:]));globals()[n]();save(f'{OUT}/{n}.png')
