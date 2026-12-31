"""Important Call: storyboard frames, drawn with the approved cast.
K=6 REPO=<repo root> WAVE=<repo root>/episodes/E010/v1/src/film.py python boards.py OUT 1 2 3 4 5 6 7 8"""
import os,sys
_r=open(os.path.join(os.environ['REPO'],'episodes/E012/v2/src/r.py')).read()
__file__=os.path.join(os.environ['REPO'],'episodes/E012/v2/src/r.py');exec(_r[:_r.index("FR=[r1")])
TQ,TQ2,TQ3='#35B7AE','#1E8783','#7FDCD0';CH,CH2,CH3='#5A3321','#7A4A30','#3B2015';SKIN='#FFF6E6';STONE,STONE2='#DEDCC6','#C9C7B0'
# ------------------------------------------------------------ things
def choc(x,y,s=1,deg=0,bite=0,melt=0,foil=1):
    """chocolate bar, the size and shape of a phone; bite takes the top right corner"""
    rot(x,y,deg);place(0,0,s)
    body=[(-7,-14,1),(7,-14,1),(7,14,1),(-7,14,1)] if not bite else [(-7,-14,1),(-1.5,-14,1),(-2.2,-10.5,1),(1.4,-9.6,1),(1,-6,1),(4.6,-5.2,1),(4.4,-2,1),(7,-1.4,1),(7,14,1),(-7,14,1)]
    shape(body,CH,1.5);clipP(body)
    for i in range(2):
        for j in range(4):a,b=-6+i*6.4,-13+j*6.8;shape([(a,b,1),(a+5.6,b,1),(a+5.6,b+6,1),(a,b+6,1)],CH2,.8,CH3);line([(a+.9,b+1.1),(a+4.4,b+1.1)],.7,'#A87452',taper=None)
    c.restore();shape(body,None,1.5)
    if foil:shape([(-7.6,5,1),(-4.6,2.4,1),(-2,5.2,1),(1,2.2,1),(4,5,1),(7.6,2.6,1),(7.6,14.8,1),(-7.6,14.8,1)],'#E9ECEE',1.3);line([(-4,8),(-3,13)],.8,'#9AA3A8');line([(3,7),(2,12)],.8,'#9AA3A8')
    if melt:shape([(-7,-6),(-9.6,-2),(-9.4,4),(-7.6,7),(-6.4,3),(-5.6,-3)],CH,1)
    off();off()
def pocketphone(x,y,s=1,ring=0,deg=8):
    """the real phone, half out of the pocket of his shorts"""
    rot(x,y,deg);place(0,0,s)
    shape([(-3.6,-8,1),(3.6,-8,1),(3.6,5,1),(-3.6,5,1)],'#7CF08F' if ring else '#1B2130',1.2)
    if ring:shape([(-2.3,-3.5),(-1.6,-5.4),(-.6,-3.6),(.8,-2.2),(2.4,-1.2),(.8,-.3),(-1.4,-1.6)],WH,.5)
    off();off();place(x,y,s);shape([(-6,1.4,1),(6,.4,1),(6,7),(0,8.5),(-6,7.4)],NV,1.1);off()
def wardrobe(x,y,s=1,deg=0,open_=0):
    """giant turquoise wardrobe; origin = middle of its foot"""
    rot(x,y,deg);place(0,0,s)
    for a in(-42,40,60):shape([(a-5,-6,1),(a+5,-6,1),(a+3,2,1),(a-3,2,1)],TQ2,1.3)
    shape([(48,-176,1),(70,-186,1),(70,-14,1),(48,-4,1)],TQ2,1.7)
    shape([(-50,-176,1),(48,-176,1),(48,-4,1),(-50,-4,1)],TQ,1.8)
    for a in(-44,2):
        shape([(a,-168,1),(a+42,-168,1),(a+42,-46,1),(a,-46,1)],TQ3,1.4);shape([(a+6,-160,1),(a+36,-160,1),(a+36,-112,1),(a+6,-112,1)],TQ,1.1);shape([(a+6,-104,1),(a+36,-104,1),(a+36,-54,1),(a+6,-54,1)],TQ,1.1)
    shape([(-44,-40,1),(44,-40,1),(44,-10,1),(-44,-10,1)],TQ3,1.4)
    for a,b in((-6,-104),(6,-104),(-20,-25),(20,-25)):ell(a,b,3.3,3.3,INK);ell(a,b,2.3,2.3,'#F4EFE0')
    shape([(-56,-184,1),(54,-184,1),(48,-174,1),(-50,-174,1)],TQ3,1.6);shape([(54,-184,1),(76,-194,1),(70,-184,1),(48,-174,1)],TQ2,1.5);shape([(-56,-184,1),(54,-184,1),(76,-194,1),(-34,-194,1)],TQ3,1.5)
    off();off()
def eyes(look=(0,0),lid=0,deg=0,s_=1,brow=0):
    """open eyes over the closed ones of the approved head"""
    rot(0,-44,deg)
    for q in(-1,1):
        ex,ey=q*15,-5;shape([(ex-13,ey-9),(ex+13,ey-9),(ex+13,ey+13),(ex-13,ey+13)],SKIN,edge=False)
        Eo=[(ex-10,ey+1),(ex-6,ey-8),(ex+3,ey-9),(ex+10,ey),(ex+5,ey+7),(ex-5,ey+7)];shape(Eo,WH,1.4);clipP(Eo);ell(ex+look[0],ey+look[1],3.4,3.4,INK);ell(ex+look[0]-1,ey-1.1+look[1],.9,.9,WH)
        if lid:shape([(ex-14,ey-16,1),(ex+14,ey-16,1),(ex+14,ey-9+lid*9,1),(ex-14,ey-9+lid*9,1)],SKIN,1.4)
        c.restore();shape(Eo,None,1.4)
        shape([(ex-12,ey-14-brow+q*0),(ex,ey-18-brow),(ex+12,ey-14-brow),(ex+10,ey-10.5-brow),(ex,ey-13.6-brow),(ex-11,ey-10.5-brow)],'#34332F',.8)
    off()
def hand(x,y,s=1.,open_=0,flip=1,deg=0):
    place(x,y,s,0,flip);rot(0,0,deg)
    if open_:shape([(-6,8),(-8,-1),(-7,-11,1),(-4.6,-17),(-2.4,-11,1),(-.6,-19),(2,-11.5,1),(4.6,-17.6),(6.4,-10),(7,-4),(12,-7),(12.6,-3.4),(7,4),(5.4,9)],SKIN,1.5)
    else:shape([(-8,0),(-6,-8),(3,-9),(8.5,-2),(6,7),(-4,8)],SKIN,1.5);line([(-2,-3),(-2.4,3)],1);line([(2.4,-3.4),(2.2,3)],1)
    off();off()
def man_(x,y,s=.62,look=(0,0),lid=0,deg=0,L=None,R=None,Lh=0,Rh=0,flip=1,lean=0,sit=0,mouth=None,front=None,brow=0,shadow=1,sweat=0):
    """the hat man standing. L,R: arm paths; Lh,Rh: open hand"""
    B('boss',2)
    if shadow:ell(x,y+1,46*s,9*s,SH)
    place(x,y,s,lean,flip);NVY='#2F3E5C'
    if sit:
        for a,b in((-14,-1),(12,1)):tube([(a,-26),(a+b*22,-28),(a+b*28,-4)],10,8,NVY,1.6);shape([(a+b*28-10,-8,1),(a+b*28+7,-8,1),(a+b*28+8,3,1),(a+b*28-15,3,1)],'#4A3A34',1.5)
        dy=62
    else:
        for a in(-13,13):shape([(a-11,-50,1),(a+11,-50,1),(a+9,-6,1),(a-9,-6,1)],NVY,1.6);shape([(a-9,-9,1),(a+8,-9,1),(a+9,2,1),(a-15,2,1),(a-14,-4)],'#4A3A34',1.5)
        dy=0
    place(0,dy)
    for P,o in((L,Lh),(R,Rh)):
        if P and not (front and P is front):tube(P,11,8.5,SUIT2,1.7);hand(P[-1][0],P[-1][1]-4,1.15,o,-1 if P is L else 1)
    shape([(-24,-128),(-35,-116),(-36,-84),(-34,-46,1),(34,-46,1),(36,-84),(35,-116),(24,-128)],SUIT,1.7)
    shape([(-17,-129,1),(0,-96,1),(17,-129,1)],WH,1.3);shape([(-4.5,-122),(4.5,-122),(7,-98),(0,-88),(-7,-98)],'#C73F52',1.3);line([(0,-88),(0,-48)],1.2);[dot(4,b,1.4) for b in(-76,-62)]
    place(0,-116);boss(0,0,1,deg=deg,body=0,drool=0);eyes(look,lid,deg,brow=brow)
    if mouth=='smile':rot(0,-44,deg);shape([(-11,20,1),(13,20,1),(8,28),(-5,28)],'#5B1E26',1.3);off()
    if mouth=='chew':rot(0,-44,deg);shape([(-30,10),(-40,16),(-37,28),(-24,30)],SKIN,edge=False);line([(-33,6),(-42,15),(-38,28),(-27,32)],1.6);line([(8,25),(15,24)],1.4);off()
    if sweat:shape([(44,-62,1),(48,-52),(44,-46),(40,-52)],'#BFE2EE',1.1)
    off()
    if front:tube(front,11,8.5,SUIT2,1.7);hand(front[-1][0],front[-1][1]-4,1.15,Lh if front is L else Rh,-1 if front is L else 1)
    off();off()
STEP=[(206,498),(234,474),(262,450),(290,426)]
def street_():
    """hairline street: his front door at the top of five stone steps"""
    B('ground',0)
    for x,w_,h in((-6,30,60),(24,22,96),(46,34,72),(80,20,120),(100,30,84)):shape([(x,366,1),(x,366-h,1),(x+w_,366-h,1),(x+w_,366,1)],'#ABABA2',edge=False)
    hair([(-10,367),(120,366),(196,367)],1.3)
    D='#6F6E64';hair([(178,470),(178,96),(380,96)],1.5,D);hair([(170,96),(170,86),(380,86)],1.5,D)
    for a in(200,):shape([(a,150,1),(a+44,150,1),(a+44,222,1),(a,222,1)],PAPER,1.1,D);hair([(a+22,150),(a+22,222)],1,D);hair([(a,184),(a+44,184)],1,D);hair([(a-5,227),(a+50,227)],1.4,D)
    shape([(292,250,1),(350,250,1),(350,404,1),(292,404,1)],'#E4B9A8',1.4,D);shape([(299,260,1),(343,260,1),(343,318,1),(299,318,1)],PAPER,1.1,D);ell(302,342,3,3,D)
    hair([(284,240),(360,240)],1.8,D)
    for a,b in((186,120),(262,130),(330,122),(188,300),(256,260),(186,400),(262,350)):hair([(a,b),(a+13,b)],.9);hair([(a+4,b+6),(a+17,b+6)],.9)
    for i,(x,y) in list(enumerate([(318,402)]+STEP[::-1])):shape([(x,y,1),(400,y,1),(400,y+26,1),(x,y+26,1)],STONE2,1.5);shape([(x-3,y-1,1),(400,y-1,1),(400,y+6,1),(x-3,y+6,1)],STONE,1.3)
    hair([(-10,524),(400,524)],1.2);grey('tall',20,366,1.05);grey('bag',44,366,1,-1)
    for x,y in((54,590),(300,572),(170,606)):hair([(x-9,y),(x,y-.8)],.9);hair([(x+2,y),(x+5,y-4),(x+8,y)],.9)
def box(x,y,s=1):place(x,y,s);shape([(-18,-24,1),(18,-24,1),(18,0,1),(-18,0,1)],WOOD3,1.5);shape([(18,-24,1),(28,-30,1),(28,-6,1),(18,0,1)],WOOD2,1.4);shape([(-18,-24,1),(18,-24,1),(28,-30,1),(-8,-30,1)],'#EFC9A4',1.3);line([(0,-24),(0,-13)],2.6,'#C9A06E',taper=None);off()
CALL=[(13,-48),(31,-49),(28,-66)]                            # arm that holds the "phone" to his ear
def call(bite=0,melt=0):
    """after-drawing for boy(): chocolate at his ear, fingers round it"""
    def f():
        pocketphone(8,-20,.9);choc(22,-74,1,9,bite,melt)
        shape([(31,-60),(33,-68),(28,-74),(19,-74.5),(18,-71.6),(24,-70.6),(17,-70),(16.4,-67),(23.4,-66.4),(17.6,-65),(17.8,-62),(24,-60.6),(26,-57)],PAPER,1.4)
    return f
def blah(x,y,s=1,flip=1):
    place(x,y,s,0,flip)
    for P in([(0,0),(8,-5)],[(1,6),(11,5)],[(0,12),(8,16)]):line(P,1.6)
    off()
# ------------------------------------------------------------ frames
def b1():                                                  # wide: the oversized thing, the request
    cam(1.1,184,356);street_();box(302,556,.95)
    wardrobe(262,482,1.16,-19);man_(166,524,.62,look=(-5,1),deg=-6,L=[(-28,-112),(-54,-118),(-62,-152)],R=[(28,-112),(44,-128),(48,-160)],Lh=1,sweat=1,brow=2,mouth='smile')
    B('fx',1);[line(q,1.5) for q in([(114,408),(107,402)],[(110,420),(102,419)],[(126,400),(122,392)])]
    B('lead',0);boy(66,536,dict(s=(1.12,1.12),p=(-4.6,-4),pr=1,m='flat',hair=3),near=[(-10,-47),(-25,-42),(-27,-58)],nh=None,flip=-1,after=lambda:pocketphone(8,-20,.9))
    place(66,536,1,0,-1);choc(-25,-68,1,-14,0);fist(-26,-59);off()
def b2():                                                  # same wide: the hand flies to his ear
    cam(1.1,184,356);street_();box(302,556,.95)
    wardrobe(262,482,1.16,-19);man_(166,524,.62,look=(-5,1.5),deg=-6,L=[(-28,-112),(-54,-106),(-66,-126)],R=[(28,-112),(44,-128),(48,-160)],Lh=1,sweat=1,brow=5)
    B('lead',0);boy(66,536,dict(s=(1.1,1.1),p=(3.6,-3.4),pr=1,m='smile',hair=5),near=[(-10,-47),(-25,-46),(-33,-60)],nh=60,far=CALL,fh=None,flip=-1,after=call())
    B('fx',2);[line(q,1.5) for q in([(34,436),(26,430)],[(32,448),(23,447)],[(36,424),(31,416)])]
def b3():                                                  # blank paper: he acts, the man waits
    cam(1.5,184,380);B('car',2);wardrobe(306,482,1.2,-9);man_(232,486,.74,look=(-3,4),lid=.55,R=[(28,-112),(48,-124),(50,-158)],L=[(-28,-112),(-46,-90),(-30,-70)],front=None,deg=2)
    B('lead',0);boy(116,496,dict(shut=1,m='teeth',hair=4),near=[(-10,-47),(-28,-56),(-40,-78)],nh=-40,far=CALL,fh=None,lean=.1,after=call(melt=1));B('fx',2);blah(66,430,1.1,-1);blah(64,404,.8,-1)
    line([(130,517),(144,514),(152,518)],1.2);line([(82,515),(72,518)],1.2)
def b4():                                                  # painted: the most important man in the world
    r,th=polar(180,210);d=np.clip(1-r/430,0,1);bg=np.ones((960,540,3))*HX('#0B0A20')+(d**1.5)[...,None]*HX('#5B2A86')*.95+(np.clip(1-r/190,0,1)**2)[...,None]*np.array((.55,.18,.38))
    n=blur(np.random.default_rng(9).uniform(0,1,(960,540)),7);bg+=((n-.5)*.6*np.clip(d+.2,0,1))[...,None]*np.array((.8,.5,1));put(bg);base();LW[0]=1.3;FLAT[0]=0
    G2='#FF9CD6'
    for q in(1,.72,.34):line([(180+158*q*math.cos(t),206+158*math.sin(t)) for t in np.linspace(0,6.283,50)],1.3,G2,wob=0,taper=None)
    for v in(-100,-52,0,52,100):w2=math.sqrt(158**2-v*v);line([(180-w2,206+v),(180+w2,206+v)],1.1,G2,wob=0,taper=None)
    bristles(180,210,250,420,120,6,'#05040F',9,ax=.86,ay=1.25)
    def hero():
        cam(3.5,190,362);B('lead',0);LW[0]=2.0
        boy(188,440,dict(E['angry'],hair=5,s=(1.08,1.08)),near=[(-10,-47),(-30,-54),(-38,-40)],nh=None,far=CALL,fh=None,after=call(melt=1))
    layer(hero,light=(1,-1),shade='#2B1260',k=.62,rim='#FFC4EA',rk=.75,drop=.5)
    def table():
        base();LW[0]=1.6
        _gf([(-10,470,1),(370,470,1),(420,660,1),(-60,660,1)],(0,470),(0,640),[(0,'#7D3350'),(1,'#2A1030')],1.8);line([(-10,474),(370,474)],1.6,'#F58FB4',taper=None)
        for P in([(66,486),(96,500),(88,520),(130,548),(120,590),(160,640)],[(66,486),(40,512),(52,540),(20,580)],[(96,500),(140,506),(176,530)]):line([(a,b,1) for a,b in P],3.2,'#12061A',wob=0)
        for x in(150,214,278,334):place(x,646,1.9);grey('rider',0,0);off()
    layer(table,light=(0,-1),shade='#160828',k=.4,rim='#FF9CC4',rk=.3,drop=.3)
    def fist_():
        base();LW[0]=2.2;_gf([(34,300,1),(98,318,1),(112,420,1),(30,420,1)],(30,0),(112,0),[(0,'#C9540F'),(1,'#FF9A4E')],1.7)
        _gf([(22,430),(24,408),(50,398),(92,400),(116,414),(120,452),(110,484),(72,492),(32,486),(20,462)],(20,400),(120,490),[(0,'#FFFBEF'),(.6,'#F0DFC8'),(1,'#B99A7E')],1.7)
        for a in(46,70,94):line([(a,440),(a+1,484)],1.5)
        line([(24,440),(50,434),(74,440)],1.3)
    layer(fist_,light=(1,-1),shade='#2B1260',k=.55,rim='#FFC4EA',rk=.7,drop=.6)
    base();LW[0]=1.2
    for x,y,d_,s in((36,250,-24,.9),(326,330,24,.8),(20,356,40,.6),(300,428,-30,.7)):rot(x,y,d_);place(0,0,s);shape([(-15,-20,1),(15,-20,1),(15,20,1),(-15,20,1)],'#F6EFF8',1.2);[line([(-9,b),(9,b)],1,'#9A8FB0') for b in(-10,-2,6)];off();off()
    FLAT[0]=1
def b5():                                                  # stillness: one drop
    cam(4.9,194,362);B('lead',0)
    def aft():
        call(melt=1)();shape([(15.4,-60),(14.4,-54.6),(12.6,-50),(11.2,-46.2),(13.4,-44.4),(15.6,-46.4),(15.8,-52),(17.2,-59)],CH,1.1);line([(13.2,-48.6),(12.8,-46.6)],.7,'#A87452',taper=None)
    boy(192,438,dict(s=(1.18,1.18),p=(4.6,.6),pr=.75,m='wave',hair=0),near=[(-10,-47),(-14,-36),(-15,-26)],far=CALL,fh=None,after=aft)
def b6():                                                  # his pocket rings
    cam(2.05,196,398);B('car',2);man_(266,474,.74,look=(-6,6),L=[(-28,-112),(-42,-92),(-40,-66)],R=[(28,-112),(48,-124),(50,-158)],deg=-3,brow=3);B('lead',0)
    def aft():
        call(melt=1)();shape([(15.4,-60),(14.4,-54.6),(13,-50),(14.4,-48),(16,-50),(17.2,-59)],CH,1);pocketphone(8,-20,1.15,1)
        for q in(-1,1):
            for k_ in(0,1,2):line([(9+q*(10+k_*4.6)+q*2.4*math.cos(t),-24+(5+k_*2.4)*math.sin(t)) for t in np.linspace(-1.1,1.1,7)],2-k_*.35,'#2FA64A')
    boy(150,480,dict(s=(1.2,1.2),p=(4,6.4),pr=.8,m='tight',sweat=1),near=[(-10,-47),(-15,-36),(-16,-27)],far=CALL,fh=None,after=aft)
def b7():                                                  # CRUNCH
    cam(3.0,196,372);B('lead',0)
    boy(140,446,dict(s=(1.34,1.38),p=(3.6,-1),pr=.65,m='o',hair=8),near=[(-10,-47),(-15,-36),(-16,-27)],far=CALL,fh=None,after=call(bite=1,melt=1))
    man_(236,526,.92,look=(-5,3),lid=.5,deg=-7,L=None,R=None,mouth='chew',shadow=0,brow=0)
    B('fx',3);g=G_(5)
    for a,b,r in((178,354,2.6),(184,344,1.8),(173,344,1.6),(181,366,2.),(188,358,1.4),(176,376,1.5)):shape([(a-r,b,1),(a,b-r),(a+r,b+.4,1),(a+.3,b+r)],CH,.8)
    for a in(-2.2,-1.75,-1.3):line([(178+13*math.cos(a),350+13*math.sin(a)),(178+23*math.cos(a),350+23*math.sin(a))],2)
def b8():                                                  # the opening wide again
    cam(1.1,184,356);street_();box(302,556,.95);B('car',2)
    wardrobe(212,384,1.0,-24);rot(212,384,-24);place(0,0,1.0);man_(2,-190,.56,look=(3,5),lid=.45,sit=1,L=[(-28,-112),(-50,-96),(-40,-78)],R=[(28,-112),(42,-92),(20,-82)],mouth='chew',shadow=0,deg=4);choc(12,-206,.95,10,1);off();off()
    B('lead',0)
    def aft():
        shape([(14,-66),(16,-58),(14,-50),(18,-50),(20,-60),(19,-68)],CH,.9);pocketphone(8,-20,1.1,1)
        for q in(-1,1):
            for k_ in(0,1):line([(9+q*(10+k_*4.6)+q*2.4*math.cos(t),-24+(5+k_*2.4)*math.sin(t)) for t in np.linspace(-1.1,1.1,7)],1.9,'#2FA64A')
    boy(220,498,dict(E['scared'],s=(1.15,1.2),p=(-3,3),m='teeth'),near=[(-10,-47),(-30,-62),(-34,-94)],nh='fist',far=[(13,-48),(32,-64),(36,-96)],fh='fist',flip=-1,after=aft)
    B('fx',4);[line(q,1.5) for q in([(182,470),(176,466)],[(180,480),(173,480)],[(262,472),(268,468)],[(263,482),(270,483)])]
FR=[b1,b2,b3,b4,b5,b6,b7,b8]
if __name__=='__main__':
    out=os.path.join(CWD0,sys.argv[1]);os.makedirs(out,exist_ok=True)
    for i in map(int,sys.argv[2:]):
        LW[0]=1;base();c.reset_clip();B('ground',0);paper();FR[i-1]();grab().convert('RGB').resize((1080,1920),Image.LANCZOS).save(f'{out}/{i:04d}.png')
