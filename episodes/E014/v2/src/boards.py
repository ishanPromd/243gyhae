"""The Scale v2: cream paper, tiny people, one huge red weighing machine.
python boards.py OUT [frame numbers]     uses the pen from ../../v1/src/boards.py"""
import os,sys
HERE=os.path.dirname(os.path.abspath(__file__));P1=os.path.join(HERE,'../../v1/src/boards.py')
exec(open(P1).read().split('# ---------------------------------------------------------------- digits')[0])
PAPER='#EEEED7';INK='#17171A';G='#6A6A6A';GL='#8E8E7C';RED,RD,RL='#E8413C','#B4262B','#F98377';VI,VD='#7B52C9','#583596';BK='#2B2A30';SHD='#BDBDAA';WHT='#FFFFFF'
def paper():col(PAPER);c.paint()
def hair(P,w=.8,color=GL,sm=True):ink(P,w,color,(1,1),sm)
def oval(x,y,rx,ry=None,color=SHD):ell(x,y,rx,ry or rx*.2,color)
def grey(x,y,k=1,kind=0,face=0):
    """far people: flat, faceless"""
    with at(x,y,k):
        if kind==0:blob([(-5,-30),(5,-30),(9,-12),(10,0),(-10,0),(-9,-12)],G);ell(0,-38,8,9,G)
        elif kind==1:blob([(-6,-38),(6,-38),(8,-18),(6,0),(-6,0),(-8,-18)],G);ell(1,-47,7.5,9,G);blob([(-9,-51),(10,-51),(8,-56),(-5,-57)],G)
        else:blob([(-6,-26),(6,-26),(13,0),(-13,0)],G);ell(0,-33,8.5,8.5,G);ell(5,-42,4,4,G)
def street():
    hair([(0,336),(70,335),(150,337)],1);hair([(206,336),(290,335),(360,337)],1);hair([(0,344),(118,343)],.7);hair([(250,344),(360,343)],.7)
    # shop with awning, hairlines only
    for q in([(20,335),(20,232)],[(118,335),(118,232)],[(14,232),(124,232)],[(14,214),(124,214)],[(30,334),(30,268),(62,268),(62,334)],[(72,308),(72,268),(110,268),(110,308),(72,308)]):hair(q,.9,sm=False)
    for i in range(6):a=14+i*18.3;hair([(a,232),(a+2,241),(a+9,244),(a+16,241),(a+18.3,232)],.8);hair([(a,214),(a,232)],.7)
    hair([(76,300),(88,284)],.7);hair([(82,304),(100,280)],.7)
    # lamp + tree of dashes
    hair([(326,336),(326,176)],1);hair([(326,176),(318,168),(306,172)],1);hair([(300,173),(312,173),(309,181),(303,181),(300,173)],.9,sm=False)
    random.seed(3)
    for r in(9,17,25,32):
        for i in range(int(r*.8)):t=i/int(r*.8)*2*math.pi+r;hair([(284+r*math.cos(t+u),232+r*.95*math.sin(t+u)) for u in(0,.1,.2)],1)
    hair([(280,264),(281,300),(277,336)],1);hair([(289,264),(288,300),(292,336)],1)
    for x,y in((40,470),(312,452),(66,556),(290,560),(180,590),(330,508)):hair([(x,y),(x+5,y-3),(x+9,y),(x+16,y)],.9)
    c.set_line_width(.7)
    for a in range(-3,5):col('#F8F8EA');c.move_to(180+a*34,350);c.line_to(180+a*130,640);c.stroke()
    for b in(372,410,470,560):col('#F8F8EA');c.move_to(0,b);c.line_to(360,b);c.stroke()
def dial(x,y,r,n,w=1.6,red=1):
    """n: 0 light .. 1 heavy. No numbers, so it reads in every language"""
    ell(x+r*.1,y+r*.05,r*1.2,r*1.2,RD,1,w);ell(x,y,r*1.2,r*1.2,RED,1,w);ell(x,y,r,r,WHT,1,w)
    a0,a1=math.radians(150),math.radians(390)
    c.set_line_cap(0);c.set_line_width(r*.17);col('#F2A09A');c.arc(x,y,r*.76,math.radians(318),a1);c.stroke();c.set_line_cap(1)
    for i in range(13):
        t=a0+(a1-a0)*i/12;u=.72 if i%3==0 else .82;ink([(x+r*u*math.cos(t),y+r*u*math.sin(t)),(x+r*.93*math.cos(t),y+r*.93*math.sin(t))],w*(1 if i%3==0 else .6),taper=(0,0))
    t=a0+(a1-a0)*n;d,e=math.cos(t),math.sin(t);path([(x+r*.8*d,y+r*.8*e),(x-e*r*.07,y+d*r*.07),(x-d*r*.22,y-e*r*.22),(x+e*r*.07,y-d*r*.07)]);col(INK);c.fill();ell(x,y,r*.12,r*.12,RED,1,w*.8)
def machine(n=.86):
    """giant street scale, front view; platform top at y 446"""
    oval(188,470,112,13);shape([(236,250),(262,250),(262,440),(236,440)],RED,1.5,False,lambda:blob([(252,240),(270,240),(270,450),(252,450)],RD,1,False));shape([(228,420),(270,420),(274,446),(224,446)],RED,1.4,False)
    ink([(243,300),(243,396)],2.4,RL);dial(249,204,47,n)
    shape([(96,440),(272,440),(284,452),(84,452)],RL,1.5,False);shape([(84,452),(284,452),(282,468),(86,468)],RED,1.5,False,lambda:blob([(84,461),(284,461),(284,470),(84,470)],RD,1,False))
def man2(x,y,k=1,look=(0,0),brow='flat',mouth='flat',L=None,R=None,legs=None,bare=0,hairs=3,lean=0,tilt=0,blush=0,w=1.5,sweat=0,back=0):
    """hero: egg head the color of the paper, dots for eyes, violet tracksuit"""
    with at(x,y,k,lean):
        for P in(legs or([(-7,-34),(-8,-18),(-8,-3)],[(7,-34),(8,-18),(8,-3)])):
            d=1 if P[0][0]>0 else -1;e=P[-1];shape([(e[0]-d*4,e[1]-3),(e[0]+d*3,e[1]-4),(e[0]+d*10,e[1]+1),(e[0]+d*7,e[1]+4),(e[0]-d*4,e[1]+4)],PAPER if bare else WHT,w*.9);tube(P,5.6 if not bare else 4,4.6 if not bare else 3.2,PAPER if bare else VD,w*.9)
        for P in(L,R):
            if P:
                e=P[-1];ell(e[0],e[1],4.2,4.2,PAPER,1,w*.9);tube(P[:-1]+[(P[-2][0]*.25+e[0]*.75,P[-2][1]*.25+e[1]*.75)],3.6 if bare else 5,3 if bare else 4.6,PAPER if bare else VI,w*.9)
        if bare:
            shape([(-9,-66),(-14,-56),(-17,-42),(-13,-32),(13,-32),(17,-42),(14,-56),(9,-66)],PAPER,w);shape([(-16,-42),(16,-42),(15,-24),(2,-24),(0,-30),(-2,-24),(-15,-24)],VI,w*.95,False);ink([(-2,-47),(0,-45.6),(2,-47)],1);ink([(-8,-58),(-3,-56)],1);ink([(3,-56),(8,-58)],1)
        else:
            shape([(-9,-67),(-15,-58),(-18,-42),(-15,-30),(15,-30),(18,-42),(15,-58),(9,-67)],VI,w);
            if not back:ink([(0,-65),(1,-48),(0,-31)],1.1);ink([(-13,-58),(-15,-42)],1.6,WHT);ink([(13,-58),(15,-42)],1.6,WHT)
        with at(0,-82,1,tilt):
            for a,b in((-4,-5),(1,1),(6,6))[:hairs]:ink([(a,-18),(a+b*.5,-24),(a+b-1,-28)],1.3,taper=(0,1))
            shape([(0,-20),(13,-15),(17,1),(14,14),(0,18),(-14,14),(-17,1),(-13,-15)],PAPER,w)
            if not back:
                lx,ly=look[0]*7,look[1]*6
                for q in(-1,1):
                    ex,ey=lx+q*5.6,ly-1
                    if brow=='shock':ell(ex,ey,5,5.8,WHT,1,1.2);ell(ex+look[0]*1.5,ey+look[1]*2,1.1,1.1,INK)
                    elif brow=='shut':ink([(ex-3.4,ey-1),(ex,ey+1.4),(ex+3.4,ey-1)],1.5)
                    else:ell(ex,ey,1.6,2.1,INK)
                    yb=ey-(9 if brow=='shock' else 6)
                    d={'flat':0,'proud':-1.4,'angry':2.6,'shock':-1.5,'shut':-1.5,'sad':-2.4}[brow];ink([(ex-q*3.6,yb+d),(ex+q*3.6,yb-d)],2.1)
                X,Y=lx,ly+8
                if mouth=='flat':ink([(X-4,Y),(X+4,Y)],1.5)
                elif mouth=='smile':ink([(X-5,Y-1.5),(X,Y+1.6),(X+6,Y-2.6)],1.5)
                elif mouth=='o':ell(X,Y+1,2.6,3.2,'#6B1F2B',1,1.1)
                elif mouth=='wob':ink([(X-6,Y+1),(X-3,Y-1),(X,Y+1),(X+3,Y-1),(X+6,Y+1)],1.4)
                elif mouth=='yell':shape([(X-7,Y-3),(X,Y-5),(X+7,Y-3),(X+5,Y+6),(X,Y+8),(X-5,Y+6)],'#6B1F2B',1.3);ell(X,Y+5,3,1.8,RL)
            if sweat:
                for a,b in((-24,-14),(25,-10),(22,-24)):shape([(a,b-5),(a+2.6,b+1),(a,b+3),(a-2.6,b+1)],'#8FD6EC',.9)
def cat2(x,y,k=1,look=(0,0),paw=None,lid=1,flip=1,w=1.4,whistle=0,bg=None):
    """small paper-colored cat with one grey ear"""
    F=bg or PAPER
    with at(x,y,k,0,flip):
        tube([(-11,-3),(-22,-3),(-25,-11),(-20,-17)],2.8,2.2,G,w*.9);shape([(-2,-26),(8,-22),(12,-9),(11,0),(-11,0),(-13,-9),(-9,-21)],F,w);ink([(2,-9),(2,0)],1);ink([(7,-8),(7,0)],1)
        if paw:tube(paw,3.4,3,F,w*.95);e=paw[0];ell(e[0]-2,e[1]-1,3.4,3.4,F)
        shape([(-11,-33),(-10,-45),(-2,-39)],G,w,False);shape([(11,-33),(11,-45),(3,-39)],F,w,False);shape([(0,-41),(10,-38),(14,-30),(9,-22),(0,-20),(-9,-22),(-14,-30),(-10,-38)],F,w)
        lx,ly=look[0]*4,look[1]*3
        for q in(-1,1):ex=lx+q*5;(ink([(ex-2.6,-31+ly),(ex+2.6,-31+ly)],1.4,taper=(0,0)) if lid else None);ell(ex+look[0],-29.4+ly,1.2,1.5,INK)
        if whistle:ell(lx,-24.6+ly,1.4,1.6,'#6B1F2B',1,.8)
        else:ink([(lx-2.6,-25+ly),(lx-1,-24+ly),(lx,-25.4+ly),(lx+1,-24+ly),(lx+2.6,-25+ly)],1)
        for q in(-1,1):ink([(lx+q*8,-27+ly),(lx+q*17,-28+ly)],.7);ink([(lx+q*8,-25+ly),(lx+q*16,-23+ly)],.7)
CP=[(8,-18),(15,-15),(19,-17)]           # paw resting on the platform
def wide(n,mk,ck,crowd=0):
    paper();street()
    for a,b,k,t in((34,388,1.0,0),(58,384,1.02,1),(316,390,1.0,2),(338,386,1.0,0)):
        grey(a,b,k,t)
    machine(n);man2(158,444,1.12,**mk);oval(66,476,20,4);cat2(66,474,1.12,paw=CP,**ck)
def f1():
    wide(.86,dict(look=(.75,-.75),brow='proud',mouth='smile',L=[(-13,-60),(-26,-50),(-15,-40)],R=[(13,-60),(26,-50),(15,-40)]),dict(look=(0,0)))
def f2():                                                      # blank paper, everything comes off
    paper();oval(180,430,60,9);shape([(66,414),(292,414),(306,430),(52,430)],RL,1.7,False);shape([(52,430),(306,430),(304,450),(54,450)],RED,1.7,False,lambda:blob([(52,441),(306,441),(306,452),(52,452)],RD,1,False))
    man2(186,424,1.75,look=(.5,-.5),brow='angry',mouth='yell',bare=1,L=[(-12,-61),(-26,-70),(-34,-86)],R=[(12,-61),(27,-64),(31,-82)],sweat=1,w=1.3)
    with at(88,206,1.5,-22):shape([(-9,-18),(9,-18),(30,-28),(35,-19),(17,-4),(19,17),(2,13),(-16,20),(-16,-2),(-34,-12),(-31,-22)],VI,1.3,inner=lambda:blob([(4,-20),(40,-30),(30,24),(6,24)],VD));ink([(1,-17),(-1,14)],1,WHT)
    with at(276,214,1.4,30):shape([(-12,-18),(12,-18),(16,18),(5,20),(0,-4),(-7,20),(-17,17)],VD,1.3,False)
    for x,y,d in((62,316,-30),(300,300,40)):
        with at(x,y,1.5,d):shape([(-8,0),(-5,-5),(3,-4),(10,1),(8,5),(-7,5)],WHT,1.1)
    for q in([(120,252),(134,268)],[(104,262),(114,276)],[(252,256),(242,270)],[(84,328),(98,336)],[(278,316),(264,326)]):ink(q,1.5)
    oval(37,452,24,4);cat2(34,450,1.7,paw=[(8,-14),(15,-15),(19,-17)],w=1.2)
def f3():                                                      # one hair, big and silent
    paper();man2(166,790,5.0,look=(.45,-.65),brow='shut',mouth='wob',bare=1,hairs=2,w=.75)
    ink([(188,284),(200,250),(210,222)],3.4,taper=(0,0))
    with at(222,206):
        shape([(170,-66),(70,-34),(42,-30),(22,-16),(26,22),(56,36),(90,30),(180,14)],PAPER,2.8)
        tube([(54,-20),(18,-32),(-9,5)],12,8.5,PAPER,2.6);tube([(66,28),(44,46),(24,42)],10,8.5,PAPER,2.4);tube([(48,20),(16,33),(-12,18)],12,9,PAPER,2.6);blob([(52,-26),(70,-22),(74,22),(54,18),(40,0)],PAPER);ink([(70,-10),(76,2)],1.8)
    for t in(-2.6,-2.1,-1.6):ink([(188+34*math.cos(t),268+34*math.sin(t)),(188+52*math.cos(t),268+52*math.sin(t))],2.4)
def rad(x,y,r0,r1,a,b,aa=1,ab=0):
    f=lambda h:[int(h.lstrip('#')[i:i+2],16)/255 for i in(0,2,4)];g=cairo.RadialGradient(x,y,r0,x,y,r1);g.add_color_stop_rgba(0,*f(a),aa);g.add_color_stop_rgba(1,*f(b),ab);return g
def f4():                                                      # painted: a giant shoe comes down; he is really running
    c.rectangle(0,0,W,H);grad(0,0,0,640,[(0,'#06211F'),(.55,'#0C4A44'),(1,'#041413')]);c.fill();c.set_source(rad(200,300,20,300,'#4FC7A8','#0C4A44',.75));c.paint()
    random.seed(8)
    for i in range(90):
        x,y=random.uniform(-40,380),random.uniform(-20,640);l=random.uniform(20,70);col('#BFF3E4',random.uniform(.08,.4));c.set_line_width(random.uniform(.5,1.6));c.move_to(x,y);c.line_to(x-l*.35,y+l);c.stroke()
    SO=curve([(26,392),(60,420),(150,404),(250,366),(326,326),(336,352),(262,398),(160,440),(66,458),(22,440)]);Q=np.vstack([SO,curve([(180,232),(330,300),(330,350),(26,416),(26,376),(62,336),(122,300)])])
    for i in range(110):                                       # bristles around the form
        a=random.uniform(0,2*math.pi);k=random.choice(Q);ang=math.atan2(k[1]-330,k[0]-190);l=random.uniform(8,30);ink([tuple(k),(k[0]+l*math.cos(ang),k[1]+l*math.sin(ang))],random.uniform(1.4,3.4),'#160A0A',(0,1))
    for i in range(46):
        a=random.uniform(-3.0,-.15);r=random.uniform(60,250);x,y=170+r*math.cos(a)*1.0,494+r*math.sin(a)*.5;k=random.uniform(.6,2)
        with at(x,y,k,math.degrees(a)+90):blob([(0,-9),(3.4,2),(0,6),(-3.4,2)],'#D8FFF4',.9)
    # leg
    leg=[(236,-30),(372,-30),(352,120),(300,236),(196,214),(214,110)];Q=curve(leg);c.save();path(Q);c.clip();c.rectangle(0,-40,400,300);grad(200,0,360,40,[(0,'#7A3F2C'),(.3,'#E6A67E'),(.55,'#F7CDA6'),(.85,'#A65F43'),(1,'#5A2A20')]);c.fill()
    for a,b,r in((262,70,46),(296,150,40)):c.set_source(rad(a,b,2,r,'#FFE6C9','#F7CDA6',.7));c.paint()
    for i in range(70):x,y=random.uniform(200,360),random.uniform(-10,210);ink([(x,y),(x-3,y+7),(x-8,y+12)],1.2,'#4A241C')
    c.restore();outline(Q,3.2,'#160A0A')
    # sock and shoe
    sk=curve([(192,186),(312,214),(300,262),(180,240)]);path(sk);grad(190,200,310,240,[(0,'#9FB3B0'),(.4,'#FFFFFF'),(1,'#7C9290')]);c.fill();outline(sk,3,'#160A0A');ink([(190,204),(250,216),(308,232)],4,RED,(0,0))
    sh=[(180,232),(240,240),(312,256),(330,300),(322,344),(262,372),(170,408),(84,430),(34,416),(26,376),(62,336),(122,300)];Q=curve(sh);c.save();path(Q);c.clip();c.rectangle(0,200,360,260);grad(60,280,220,430,[(0,'#C9A8FF'),(.35,'#8C5FE0'),(.75,'#4D2A94'),(1,'#1F0F45')]);c.fill();c.set_source(rad(118,330,4,90,'#FFFFFF','#C9A8FF',.75));c.paint()
    for i in range(5):t=i/4;x,y=124+t*62,322-t*56;ink([(x-24,y+8),(x+4,y+18),(x+36,y+34)],7,'#1F0F45',(0,0));ink([(x-24,y+6),(x+4,y+15),(x+36,y+31)],4.6,'#FFFFFF',(0,0))
    [ell(a,b,5,5,'#1F0F45') for a,b in((238,318),(258,308),(278,298),(246,336),(266,326),(286,316))];blob([(60,352),(110,318),(120,326),(74,366)],'#FFFFFF',.55);c.restore();outline(Q,3.4,'#160A0A')
    so=[(26,392),(60,420),(150,404),(250,366),(326,326),(336,352),(262,398),(160,440),(66,458),(22,440)];Q=curve(so);path(Q);grad(20,380,330,440,[(0,'#FFFFFF'),(.6,'#D9E8E2'),(1,'#6C8580')]);c.fill();outline(Q,3.2,'#160A0A')
    for i in range(11):t=i/10;x,y=54+t*250,444-t*t*78;ink([(x,y-14),(x+3,y+8)],2,'#160A0A',(0,0))
    c.set_source(rad(170,500,4,170,'#D8FFF4','#0C4A44',.8));c.save();c.translate(0,390);c.scale(1,.22);c.paint();c.restore()
    # the tiny real man: same picture, tiny truth of scale
    with at(286,560,1.0):oval(0,2,20,4,'#04110F')
    man2(286,560,.9,look=(-.7,.1),brow='angry',mouth='yell',bare=1,hairs=2,legs=([(-7,-34),(-18,-26),(-16,-12)],[(7,-34),(14,-16),(28,-14)]),L=[(-12,-61),(-24,-50),(-30,-64)],R=[(12,-61),(24,-54),(20,-40)],lean=-8,sweat=1)
def top(n,paw,heads):
    """high diagonal"""
    paper();blob([(60,330),(250,262),(330,420),(120,520)],SHD,1,False)
    shape([(56,300),(216,238),(306,398),(130,470)],RL,2,False);shape([(56,300),(130,470),(130,488),(54,316)],RD,1.8,False);shape([(130,470),(306,398),(306,416),(130,488)],RED,1.8,False)
    # column and dial seen from above
    shape([(196,262),(222,252),(256,176),(228,170)],RED,1.8,False,lambda:blob([(214,262),(230,250),(262,170),(244,170)],RD,1,False))
    c.save();c.transform(cairo.Matrix(1,.12,-.1,.86,250,146));dial(0,0,58,n,2);c.restore()
    # grey crowd leaning in
    for x,y,k,a in((46,214,1.25,-14),(110,164,1.2,-8),(304,470,1.35,12),(328,330,1.2,10)):
        with at(x,y,k,a):oval(5,34,24,6);blob([(-9,20),(9,20),(8,42),(1,42),(0,30),(-1,42),(-8,42)],G,sm=False);blob([(-21,16),(-13,4),(13,4),(21,16),(15,30),(-15,30)],G);ell(0,-4,15.5,16.5,PAPER);ell(0,-4,13.5,14.5,G)
    # hero from above
    ell(186,384,40,16,'#C9453F',.55)
    for q in(-1,1):shape([(172+q*13,380),(178+q*13,378),(180+q*13,394),(170+q*13,394)],PAPER,1.6)
    shape([(146,342),(176,328),(206,342),(204,372),(178,382),(150,372)],PAPER,1.9);shape([(150,358),(202,358),(203,378),(178,386),(151,378)],VI,1.8)
    tube([(148,346),(134,362),(142,378)],5,4.4,PAPER,1.7);tube([(204,346),(218,362),(210,378)],5,4.4,PAPER,1.7)
    shape([(178,290),(202,298),(208,322),(196,344),(174,348),(154,336),(150,312),(160,296)],PAPER,2)
    for a,b in((-6,-9),(4,4)):ink([(178+a,304),(178+a+b*.7,292),(178+a+b*1.4,284)],1.8,taper=(0,1))
    for q in(-1,1):
        ell(186+q*9,322,6,6.6,WHT,1,1.4);ell(188+q*9,319,1.4,1.4,INK);ink([(181+q*9,311-(q<0)*0),(191+q*9,311)],2.2)
    ink([(179,338),(183,336),(187,338),(191,336),(195,338)],1.5)
    # cat at the lower left edge
    ell(74,462,34,12,SHD)
    with at(70,462,1.65,0):cat2(0,0,1,w=1.2,look=(.2,.3) if paw else (.9,-.2),paw=[(8,-16),(17,-22),(26,-27)] if paw else [(8,-16),(17,-10),(19,-20)],lid=1)
def f5():top(.86,1,0)
def f6():
    top(.42,0,0);[ink(q,2) for q in([(112,414),(108,402)],[(122,412),(124,399)],[(131,417),(138,407)])]
    for t in(.62,.72):
        a=math.radians(150+240*t);ink([(250+40*math.cos(a+u)-0,146+35*math.sin(a+u)+4) for u in(-.12,0,.12)],1.6,G)
def f7():                                                      # the opening wide again; everybody has turned
    paper();street()
    for a,b,k,t,d in((34,388,1.0,0,9),(58,384,1.02,1,7),(316,390,1.0,2,-13),(338,386,1.0,0,-16)):
        with at(a,b,1,d):grey(0,0,k,t)
    machine(.86);man2(158,444,1.12,look=(-1,.35),brow='angry',mouth='flat',bare=1,hairs=2,L=[(-12,-61),(-19,-48),(-17,-32)],R=[(12,-61),(19,-48),(17,-32)],tilt=-6)
    oval(66,476,20,4);cat2(66,474,1.12,paw=CP,look=(-1,-1),lid=0,whistle=1)
    for x,y in((40,414),(30,400)):ell(x,y,2.4,1.9,INK);ink([(x+2,y),(x+2,y-10),(x+6,y-7)],1.1,taper=(0,1))
def f8():                                                      # held attack: the whole machine is the club
    paper();random.seed(11)
    for i in range(70):                                        # dry brush arc
        rr=random.uniform(120,222);t0=random.uniform(196,235);t1=t0+random.uniform(50,128)*(1.15-abs(rr-172)/110);q=[(214+rr*math.cos(math.radians(t)),372+rr*math.sin(math.radians(t))) for t in np.linspace(t0,min(t1,352),9)]
        ink(q[::-1],random.uniform(3,13)*(1.1-abs(rr-172)/80),random.choice(['#2FB3A2','#157568','#2FB3A2','#8FE0D2']),(1,0))
    with at(182,236,.84,-74):
        shape([(-13,-116),(13,-116),(13,84),(-13,84)],RED,2.3,False,lambda:blob([(4,-160),(16,-160),(16,90),(4,90)],RD,1,False));dial(0,-140,46,1.02,2.3);shape([(-62,84),(62,84),(68,100),(-68,100)],RED,2.3,False,lambda:blob([(-70,92),(70,92),(70,102),(-70,102)],RD,1,False))
    man2(214,424,1.75,look=(-.7,.5),brow='angry',mouth='yell',bare=1,hairs=2,lean=-12,legs=([(-7,-34),(-24,-30),(-30,-14)],[(7,-34),(20,-22),(34,-26)]),L=[(-12,-61),(-25,-84),(-14,-108)],R=[(12,-61),(24,-86),(12,-110)],w=1.3,sweat=1)
    oval(214,446,40,7)
    for x,y,r in((60,296,5),(318,372,5),(112,372,4)):
        with at(x,y,1,x):ink([(r*1.2*math.sin(u)+u*2.6,r*math.cos(u)*1.2) for u in np.linspace(0,18,46)],1.7,'#55555A',(0,0))
    for x,y in((326,330),(44,340),(296,420)):shape([(x+6*(1.25 if j%2 else .85)*math.cos(j*math.pi/6)*1.3,y+6*(1.25 if j%2 else .85)*math.sin(j*math.pi/6)*1.3) for j in range(12)],G,1.3,False);ell(x,y,2.6,2.6,PAPER,1,1)
    # the cat, calm, walking away towards us
    oval(98,532,46,7);cat2(98,530,2.3,look=(-.2,.1),w=1.15)
    for q in([(150,494),(166,486)],[(154,508),(174,506)],[(48,494),(32,486)]):ink(q,1.8)
FR=[f1,f2,f3,f4,f5,f6,f7,f8]
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True)
    for i in(map(int,sys.argv[2:]) if len(sys.argv)>2 else range(1,len(FR)+1)):
        c.save();FR[i-1]();c.restore();S.flush();a=np.ndarray((H*K,W*K,4),np.uint8,S.get_data())[:,:,[2,1,0]];Image.fromarray(a).resize((1080,1920),Image.LANCZOS).save(f'{out}/{i:02d}.png')
