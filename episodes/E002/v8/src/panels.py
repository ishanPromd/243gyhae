import sys,os
from concurrent.futures import ProcessPoolExecutor
H=os.path.dirname(os.path.abspath(__file__));CAST=os.path.join(H,'../../../../series/cast/src');OUT=os.path.join(H,'../storyboard')
exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'rig.py')).read())
def paper(col=None):c.set_source_rgb(*rgb(col or BG));c.paint()
BX,BY,GX,GY=215,404,139,410                                # lead and goose never move their feet in S01-S08
wide=(1,180,320)
def mouth_bite():
    shape([(-22,-64),(-12,-66.5),(-2,-64),(1,-58),(-3,-52.5),(-14,-52),(-22,-56)],MOUTH,1.4)
def chewless():pass
EYE=lambda p,**k:dict(dict(s=(1.12,1.12),p=p,pr=1.1,m='none'),**k)
LOCK=(1.25,166,335)
def two(e,hat,z=wide,**k):
    cam(*z);ground();man(*hat);
# --- shots -------------------------------------------------------
def p01(p=(1.5,.5)):
    cam(4.7,184,347);goose2(GX,GY)
    boy(BX,BY,EYE(p,stretch=4),near=((-10,-46),(-14,-42),(-22,-46)),sand=(-31,-57,-4),after=mouth_bite,far=((14,-48),(12,-41),(4,-39)),fh=None)
def P01a():p01()
def P01b():p01((-5.2,1.6))
def P02():
    cam(*LOCK);ground();man(44,336);goose2(GX,GY)
    boy(BX,BY,dict(E['suspicious'],p=(-4.6,2.6)),near=((-10,-47),(-13,-38),(-15,-34)),sand=(-18,-38,-4))
def P03():
    camp(2.15,182,352,-.1);ground();man(47,348);goose2(GX,GY,neck=((11,-33),(17,-46),(21,-56)),hd=(26,-62,4))
    boy(BX,BY,E['suspicious'],sand=(24,-47,8),sfar=1,far=((12,-48),(20,-46),(24,-43)),near=((-10,-47),(-4,-38),(10,-38)),lean=.12)
def P03b():                                              # straight down
    cam(1.45,152,322);S2='#C0C0AE'
    line([(14,196),(120,190),(290,184)],1.1);line([(14,206),(150,199),(290,194)],1);line([(60,470),(66,468)],1);line([(238,250),(246,249)],1)
    for a,b,p,q in((62,268,27,23),(98,394,30,17),(226,350,34,24),(172,328,15,12)):ell(a+7,b+8,p,q,S2)
    # hat man: brim, crown, shoulders, umbrella
    shape([(34,258),(56,246),(80,250),(90,266),(78,280),(48,280),(34,270)],CO,1.5);shape([(82,276,1),(108,296),(112,302),(104,301),(79,281,1)],UM,1.3)
    shape([(36,262),(44,244),(62,238),(80,245),(87,262),(79,279),(61,285),(43,278)],HA,1.5);shape([(47,262),(53,251),(63,249),(74,254),(76,264),(68,273),(56,273)],HA,1.3);line([(55,261),(62,259),(68,262)],1)
    # goose from above, neck wound round after the sandwich
    shape([(60,404,1),(72,394),(88,378),(106,376),(124,386),(126,392),(112,404),(92,408),(74,404)],WH,1.5);line([(74,398),(92,390),(112,391)],1.1);line([(76,390),(90,384),(104,384)],1)
    tube([(118,386),(142,398),(160,384),(140,364),(122,352),(128,330),(140,316)],6,5,WH,1.5)
    shape([(147,298,1),(153,282),(158,281),(156,299,1)],'#F08A2C',1.4);shape([(138,318),(137,304),(144,295),(153,295),(159,303),(156,315),(147,321)],WH,1.5);line([(142,303),(148,300)],1.5);dot(143,306.5,1.3);line([(154,300),(158,304)],1.5);dot(155.5,307,1.3)
    # sandwich in the air and its path
    for q0,a0,a1 in((34,.6,2.2),(34,2.9,4.6),(42,3.4,4.9)):line([(178+q0*math.cos(t),326+q0*.95*math.sin(t)) for t in np.linspace(a0,a1,9)],1.4)
    tube([(206,340),(196,326),(184,318)],7,5.5,OR,1.4)
    shape([(166+16*math.cos(t)*(1.08 if i%2 else .96),314+14*math.sin(t)*(1.08 if i%2 else .96)) for i,t in enumerate(np.linspace(0,6.28,15)[:-1])],'#5DAA4E',1);shape([(166+13*math.cos(t),314+11.5*math.sin(t)) for t in np.linspace(0,6.28,9)[:-1]],'#DFB185',1.4)
    fist(183,317)
    # lead from above: hoodie, head, two eyes at the front edge, hair tuft
    shape([(204,318),(222,310),(242,318),(252,342),(246,366),(226,376),(206,366),(200,342)],OR,1.5);tube([(238,366),(228,378),(214,380)],7,5.5,OR,1.4);fist(210,380)
    for a,b in((201,332),(202,352)):shape([(a+9*math.cos(t),b+10*math.sin(t)) for t in np.linspace(0,6.28,8)[:-1]],WH,1.4);dot(a-5,b-3,1.3)
    shape([(204,342),(208,326),(224,320),(240,328),(245,343),(239,358),(224,365),(209,359)],PAPER,1.5);shape([(224,342,1),(230,332),(236,331),(233,338,1),(242,340),(238,346),(228,347,1)],PAPER,1.4)
def P04():
    camp(1.62,186,300,.32);ground();man(52,358);goose2(GX,GY,neck=((11,-33),(13,-60),(9,-90),(13,-120),(12,-146)),hd=(16,-153,3))
    boy(BX,BY,dict(E['scared'],p=(-5,-4.5),m='tight'),sand=(37,-108,-12),sfar=1,far=((11,-48),(24,-58),(31,-76),(34,-92)),near=((-10,-47),(-20,-44),(-27,-40)),nh=-20,lift=5)
def P05():
    camp(1.75,186,352,0,1,-9);ground();man(60,370)
    goose2(GX,GY,neck=((11,-33),(30,-50),(70,-52),(112,-46),(133,-52),(131,-66)),hd=(134,-74,2))
    boy(BX,BY,dict(E['shocked'],p=(4.6,2),ticks=0,m='tight',hair=0),sand=(25,-32,70),sfar=1,far=((13,-49),(22,-45),(24,-38)),near=((-10,-47),(-17,-37),(-13,-28)),lean=-.05)
def P06():                                               # camera on the ground, beside the hat man's shoes
    camp(1.5,205,352,.1);ground();goose2(GX+18,GY-6)
    boy(BX+22,BY-8,E['suspicious'],sand=(30,-36,40),sfar=1,far=((13,-49),(23,-45),(28,-38)),near=((-10,-48),(-23,-55),(-31,-64)),nh=200,lean=.05)
    cam(1,180,320);ell(54,552,120,24,SH);place(66,548,2.7,0,-1);LW[0]=1.9
    for a in(-9,12):shape([(a-6,-60,1),(a+6,-60,1),(a+5,-9),(a+5,-1,1),(a-17,0,1),(a-16,-5),(a-6,-11)],LE,1.5)
    off();shape([(-20,330,1),(118,322,1),(128,440),(136,462),(60,476),(-20,470,1)],CO,1.5);line([(60,330),(64,468)],1.2);line([(100,400),(110,440)],1.1)
    shape([(146,330,1),(160,328,1),(163,420),(152,528),(142,420)],UM,1.4);line([(152,340),(152,500)],1)
    line([(232,262),(200,190),(196,300),(206,500)],1.1,'#8F8E80');shape([(192,532),(197,518),(210,514),(222,521),(221,533),(206,538)],'#DFB185',1.4);line([(200,526),(206,523)],1)
    for a,b,x2,y2 in((186,522,178,514),(228,518,236,510),(208,508,209,498)):line([(a,b),(x2,y2)],1.3)
def ecu_boy(z,cy,e,bg=None,tr=0):
    cam(z,211,cy);paper(bg);place(BX+tr,BY,1);torso();head(e);off()
def P07a():ecu_boy(6.2,329,EYE((-4,1.6),s=(1.05,1.05),lid=((-.45,.05),(-.45,-.05)),m='tight'))
def P07b():
    cam(8,162,355);paper('#DADAC6');goose2(GX,GY)
def P07c():ecu_boy(8.6,328,EYE((-4,1.6),s=(1.15,1.15),pr=.85,sweat=1),'#B9B9A9')
def P07d():
    cam(24,160,349);paper('#8E8F88');goose2(GX,GY)
def P07e():
    cam(6.2,197,362);paper('#5E6064');boy(BX,BY,E['calm'],near=((-10,-46),(-13,-40),(-17,-35)),sand=(-20,-41,-5))
    for a,b in((178,350),(209,372),(176,372)):line([(a,b),(a-2,b+3),(a,b+6)],1)
def P07f():
    A=[];
    for i in(0,1):
        if i==0:ecu_boy(8.4,331,EYE((-4,1.4),s=(1.2,1.2),pr=.7,sweat=1),'#1D2440')
        else:cam(9.5,161,352);paper('#1D2440');goose2(GX,GY)
        A.append(grab())
    m=Image.new('L',A[0].size,0);W_,H_=m.size;ImageDraw.Draw(m).polygon([(0,H_*.54),(W_,H_*.44),(W_,H_),(0,H_)],fill=255)
    B=ImageDraw.Draw(im:=Image.composite(Image.fromarray(np.roll(np.asarray(A[1]),int(H_*.22),0)),Image.fromarray(np.roll(np.asarray(A[0]),-int(H_*.22),0)),m));B.line([(0,H_*.54),(W_,H_*.44)],fill=(255,255,255),width=5*K);return im
def P08():
    camp(1.5,176,352,-.3,.86);ground();man(84,388);goose2(GX,GY)
    boy(BX,BY,dict(shut=1,m='wave'),near=((-9,-47),(-20,-43),(-29,-41)),sand=(-37,-46,-4),lean=.12,hd=(4,0,8),far=((12,-48),(20,-39),(14,-31)))
def P09():
    cam(1,196,320);ground();bus(238,door=1);man(100,392)
    boy(BX-4,BY,dict(shut=1,m='wave'),near=((-9,-47),(-20,-43),(-29,-41)),sand=(-37,-46,-4),lean=.12,hd=(4,0,8),far=((12,-48),(20,-39),(14,-31)))
    goose2(263,404,walk=1)
def P10():
    cam(2.1,276,255);bus(238,door=1,refl=1);goose2(261,299,s=.86,walk=-1,shadow=0)
def P11a():
    cam(4.4,208,333)
    boy(BX-4,BY,dict(EYE((-5,5),s=(1.18,1.2),pr=1,hair=2),m='o'),near=((-9,-47),(-20,-43),(-29,-41)),nh=-60,lean=.06,far=((12,-48),(20,-39),(14,-31)))
def P11b():                                              # his own view: an empty hand, and somebody's shoes
    cam(1,180,320);ell(96,150,120,26,SH);place(96,138,2.6);LW[0]=1.9
    for a in(-9,12):shape([(a-5,-70,1),(a+7,-70,1),(a+6,-6),(a+7,4),(a+2,10),(a-5,9),(a-7,2)],LE,1.5)
    off();shape([(164,-10,1),(178,-10,1),(172,96),(168,112),(163,96)],UM,1.4)
    ell(214,470,74,22,SH)
    shape([(252,650,1),(246,560),(230,500,1),(300,478,1),(330,560),(362,650,1)],OR,1.6);line([(236,512),(304,490)],1.2)
    shape([(232,506,1),(206,470),(176,452),(168,440),(180,434),(208,446,1),(196,400),(170,356),(170,344),(182,342),(210,380),(222,408,1),(216,356),(208,308),(212,298),(224,300),(238,356),(244,402,1),(252,356),(258,318),(266,310),(276,318),(272,366),(272,404,1),(288,376),(300,356),(310,358),(310,370),(300,410),(296,450),(300,486,1)],PAPER,1.6)
    line([(222,452),(234,440),(238,424)],1.2);line([(244,428),(262,430),(278,420)],1.1);line([(250,446),(266,446),(284,436)],1.1)
    for a,b in((196,560),(150,520),(286,250)):shape([(a-5,b),(a,b-5),(a+6,b-1),(a+3,b+4)],'#DFB185',1.1)
def P12():                                               # from inside the bus, behind the goose
    cam(1,180,320);T_=lambda P,f,w_=1.6:shape(P,f,w_)
    T_([(-20,-20,1),(380,-20,1),(380,660,1),(-20,660,1)],'#2F7D78');W_=[(34,120),(44,108),(180,104),(338,108),(346,122),(348,300),(344,452),(334,462),(180,466),(46,462),(34,450),(32,300)]
    T_(W_,PAPER,2.2);clip_to(W_)
    line([(0,236),(120,232),(360,228)],1.1);line([(0,250),(200,246),(360,243)],1);ell(250,478,70,16,SH)
    T.append((lambda f:lambda x,y:f(x*1.75-120,y*1.75-230))(T[-1]));boy(212,404,dict(E['angry'],p=(-5,-2)),flip=1,near=((-10,-47),(-13,-38),(-18,-30)),lean=.04);T.pop();c.restore();T_(W_,None,2.4)
    line([(300,140),(262,200)],1.4,'#C9D8D2');line([(318,150),(276,218)],1.2,'#C9D8D2')
    T_([(-20,470,1),(380,474,1),(380,492,1),(-20,488,1)],'#F3F1E6',1.4)
    T_([(-24,660,1),(-26,420),(-6,372),(50,366),(76,400),(84,660,1)],'#A9B8B4',1.8)
    LW[0]=2.0;place(118,640,4.3,0,-1);goose2(0,0,1,shadow=0);off()
def rev(pp,crumb,ch,z):
    camp(*z);ground();bus(238,goose_in=0);man(127,398,chew=ch,snack=1)
    boy(BX,BY,dict(E['angry'] if pp<0 else EYE((pp,2),s=(1.12,1.12),pr=.95,m='tight',hair=2),**(dict(p=(-5,1.8)) if pp<0 else {})),flip=-1,near=((-10,-47),(-13,-38),(-18,-30)),lean=.06)
    if crumb:shape([(crumb[0]-2.6,crumb[1]),(crumb[0],crumb[1]-2.4),(crumb[0]+2.6,crumb[1]),(crumb[0],crumb[1]+2)],'#DFB185',1)
def P13a():rev(-1,None,2.2,(1.95,172,322,.26))
def P13b():rev(5.2,(151,316),-1,(3.5,177,312,0,1,6))
def P14():                                               # he honks like the goose
    rays(180,372,13,NV,'#3E9C93',.1);camp(5.0,212,325,.12)
    def m_():
        shape([(-15,-68),(-2,-71),(12,-68),(15,-59),(9,-49),(-3,-47),(-14,-52)],MOUTH,1.5);shape([(-7,-51),(0,-54),(7,-51),(1,-48.6)],'#D9727A',edge=False)
    boy(BX,BY,EYE((-1,1),s=(1.1,1.04),pr=.7,stretch=3,hair=6),hd=(0,-3,0),after=m_,near=((-10,-47),(-20,-38),(-24,-30)),far=((13,-48),(22,-39),(26,-30)))
    cam(1,180,320);LW[0]=2.4;honk(56,152,1.8,-7);LW[0]=1
def P15():                                               # high view, everybody has turned to stone
    camp(1.25,186,348,-.26,.86);ground();bus(238,goose_in=0);man(127,398,snack=1)
    boy(BX,BY,EYE((-4.6,1.6),s=(1.08,1.08),pr=.75,lid=((-.62,.22),(-.62,-.22)),m='tight'))
    shape([(172,270),(178,262),(184,263),(180,271)],WH,1);line([(171,272),(181,264)],.9)
NK=((0,-54),(-18,-84),(-52,-96),(-82,-74),(-92,-66))
def P16():                                               # neck shoots out
    global ell
    camp(1.6,172,322,0,1,-7);e0=ell
    for a in np.linspace(0,2*math.pi,21)[:-1]:line([(166+132*math.cos(a+.1),330+178*math.sin(a+.1)),(166+330*math.cos(a+.1),330+440*math.sin(a+.1))],2.2,taper=(90,1))
    ell=lambda *a:None;blast(150,324,86)
    rot(112,372,-24);place(0,-372);man(0,398,snack=1,umb=0,chew=2);off();off()
    rot(64,300,-48);shape([(-3,-10,1),(3,-10,1),(4.6,-54),(0,-84),(-4.4,-54)],UM,1.4);line([(0,-10),(0,6),(-4,10),(-8,6)],1.8);off()
    for a,b,d_ in((268,268,34),(92,226,-28)):rot(a,b,d_);grey('tall',0,0,1.05);off()
    ell=e0
    for q in(-9,9):line([(238,338+q),(206,304+q*.8),(182,306+q*.7)],1.2)
    boy(250,412,dict(E['angry'],p=(-5,2)),neck=((0,-54),(-14,-86),(-40,-94),(-60,-78)),hd=(-66,2,-6),lean=.1,near=((-10,-47),(-2,-38),(6,-34)),far=((13,-48),(24,-42),(33,-40)))
    for a,b,q in((60,420,5),(120,452,4),(262,452,6),(208,232,5),(150,216,4)):shape([(a-q,b-q*.4,1),(a+q*.5,b-q*.8,1),(a+q,b+q*.3,1),(a-q*.4,b+q*.7,1)],'#DFB185',1.1)
def P17a():                                              # the opening picture again, with new roles
    cam(1.62,222,306);ground();bus(238,goose_in=0);man(127,398,snack=1)
    boy(262,404,dict(E['angry'],p=(-5,2),m='tight'),neck=((0,-54),(8,-92),(-20,-108),(-50,-84),(-66,-70)),hd=(-80,4,0),near=((-10,-47),(-14,-37),(-13,-28)))
def P17b():
    cam(9.2,322,213);bus(238,goose_in=0)
    EYX[0]=0
def goose_look():
    cam(9.2,322,213);EYX[0]=-5.2;bus(238,goose_in=0);EYX[0]=0
P17c=goose_look
names=[n for n in list(globals()) if n[0]=='P' and n[1:3].isdigit()]
def run(n):
    global rng
    rng=np.random.default_rng(300);T[:]=[lambda x,y:(x,y)];paper();r=globals()[n]();(r or grab()).resize((1080,1920),Image.LANCZOS).save(f'{OUT}/{n[1:]}.png',optimize=True)
if __name__=='__main__':
    todo=sys.argv[1:] or names
    with ProcessPoolExecutor(8) as ex:list(ex.map(run,todo))
    ims=[(n,Image.open(f'{OUT}/{n[1:]}.png').resize((324,576))) for n in names];S=Image.new('RGB',(9*334,-(-len(ims)//9)*610),(40,42,48));d=ImageDraw.Draw(S)
    for i,(n,m) in enumerate(ims):S.paste(m,(i%9*334,i//9*610+30));d.text((i%9*334+4,i//9*610+4),n[1:],font=ImageFont.load_default(22),fill='white')
    S.save('/tmp/stare_v8_contact.png')
