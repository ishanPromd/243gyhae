"""The Last Card: storyboard panels.  python boards.py OUTDIR [p1 p2 ...]   (uses the comedy-reel-studio skill toolkit)"""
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
def p1():
    stage(0,'focus',((-13,-92),(-52,-106),(-100,-124)),((13,-92),(24,-76),(14,-60)),(-2,0,-5))
    card(185,TOPY-3,-4)
    B(3);boyback(96,560,.9);girl(158,566,.86,back=1);goose(306,586,.95);feather(262,470,-25,.9);line([(280,520),(272,504),(278,490)],1);line([(258,484),(254,492)],1)
def p2():
    # close view: the feather comes down on his nose
    master(196,814,3.6,L=((-13,-92),(-30,-84),(-34,-66)),R=((13,-92),(26,-80),(28,-64)),e='tickle',legs=0)
    feather(196,384,-12,2.1);line([(262,196),(232,218),(266,240),(236,262)],1.4)
    B(6);tower(34,640,3,1.9)
def p3():
    full('#3B2782');rays(200,420,26,'#3B2782','#4B34A0',.1)
    master(196,814,3.6,L=((-13,-92),(-40,-96),(-46,-114)),R=((13,-92),(40,-96),(46,-114)),e='ah',legs=0,hd=(6,-6,17))
    feather(238,360,12,1.8);word('AH',52,176,1.5,-10,WH,'#3B2782');word('AH',176,118,2.1,-6,WH,'#3B2782')
def p4():
    stage(1,'hold',((-13,-92),(-30,-92),(-4,-116)),((13,-92),(30,-92),(5,-114)),(0,0,0))
    for a,b,p,q in((262,206,254,198),(330,206,339,198),(256,230,246,228),(336,230,346,228)):line([(a,b),(p,q)],1.6)
    B(3);boy(66,512,dict(E['scared'],s=(1.3,1.3),p=(4,-3)),flip=1,near=((-10,-47),(-20,-54),(-24,-68)),far=[(14,-48),(26,-54),(30,-68)]);girl(196,520,.96,'scream',arms=2,p=(3,-4))
def p5():
    stage(1,'relief',((-13,-92),(-26,-76),(-20,-58)),((13,-92),(36,-98),(18,-134)),(-2,0,-6))
    line([(262,236),(236,230),(182,222)],1.5);line([(258,244),(240,242),(222,238)],1.2);line([(182,222),(173,217),(178,210),(185,215)],1.2)
    B(3);boy(66,560,dict(shut=1,m='smile'),flip=1,lean=.05);girl(150,566,.92,'laugh',legs=1,arms=1);goose(228,580,.9)
def p6():
    # insert: only the top card moves
    tower(140,700,5,2.6,0);y=700-5*29*2.6;card(152,y-1,34,2.6);line([(214,y-70),(222,y-56),(224,y-42)],1.6);line([(202,y-86),(210,y-82)],1.4)
    B(5);master(322,762,2.5,L=((-13,-92),(-20,-84),(-22,-70)),R=((13,-92),(24,-80),(26,-64)),e='horror',legs=0)
def pile(x,y,n,wd,ht,seed,s=1):
    g=np.random.default_rng(seed)
    for i in range(n):
        u=g.normal()*.42;u=max(-1,min(1,u));card(x+u*wd,y-g.uniform(0,1)*ht*(1-abs(u))+6,g.uniform(-95,95),s,CARD if i%2 else '#C9322F')
def p7():
    stripes(330,VIO);B(2)
    boy(214,392,dict(HA_));girl(284,396,.98,'laugh',arms=2);goose(328,452,.95)
    for a,b in((180,284),(190,276),(252,288),(318,292)):line([(a,b),(a+(3 if a>240 else -3),b-7)],2,'#3FA7D6')
    haha(150,150,1.0,-12);haha(24,190,.78,-12,4,'#4A4A48');haha(100,214,.9,-12)
    ell(126,560,118,14,SH);pile(126,548,16,108,40,3,1.05);master(118,588,1.5,L=((-13,-92),(-24,-74),(-20,-56)),R=((13,-92),(24,-74),(20,-56)),e='side',legs=2);pile(126,566,20,112,30,4,1.05)
    card(118,352,72,1.05)
def p8():
    full('#FFFFFF');rk.LW[0]=1;bristles(120,250,170,600,46,4,INK,3)
    blast(172,280,112,8,1.3,('#5B3FC4','#A996F2','#F6F2FF',CARD));g=np.random.default_rng(9)
    for i in range(26):
        a=g.uniform(-.5,2.6);r=g.uniform(150,380);card(130+r*math.cos(a),250+r*math.sin(a)*1.0,g.uniform(0,360),g.uniform(.9,2.1),CARD if i%2 else '#C9322F')
    master(120,470,1.75,L=((-13,-92),(-36,-86),(-50,-68)),R=((13,-92),(34,-80),(50,-64)),e='ah',legs=1,hd=(9,8,-14),lean=-.16,front=1)
    word('ACHOO',40,150,1.95,-9,INK)
    B(8);at(290,600,1.05,.2);leg(9,-15,25,-9,-40);leg(-8,-14,-22,-6,24);arm([(12,-49),(25,-58),(30,-76)],'fist');torso();head(dict(s=(1.2,1.25),pr=.8,m='scream',stretch=16,hair=6,p=(-2,-2)));arm([(-9,-48),(-23,-56),(-30,-72)],'fist');off()
    girl(200,606,.95,'scream',arms=2,run=1,shadow=0,p=(-2,-3));rot(322,470,28);goose(0,0,1.0,shadow=0);off()
def p9():
    hall();table(48,252,TY,46,7);ell(276,500,26,5,SH);card(140,TY,0);card(162,TY,3)
    master(276,498,1.08,((-13,-92),(-46,-74),(-76,-64)),((13,-92),(24,-76),(18,-58)),'focus',(-2,0,-4),front=1);card(188,424,-6)
    feather(262,300,-20,1.0);line([(300,214),(276,238),(304,262),(272,284)],1.1)
    for x,y,d in((70,560,80),(120,588,-70),(214,566,100),(310,590,60),(330,548,-85)):card(x,y,d,.9)
for n in sys.argv[2:] or [f'p{i}' for i in range(1,10)]:
    start(int(n[1:]));globals()[n]();save(f'{OUT}/{n}.png')
