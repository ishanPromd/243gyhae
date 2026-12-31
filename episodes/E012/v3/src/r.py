"""Wrong Chat v2: redrawn after the three references. REPO WAVE K=6 python r.py OUT ids"""
import os,sys
_o=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'o.py')).read();exec(_o[:_o.index("FR=[o1")])
FLAT=[1];_gf,_shape,_line=gf,shape,line;SH=SH0='#C6C5AE';GL='#8E8D80';WOOD,WOOD2,WOOD3='#CF9468','#B4774C','#E2AE86'
def shape(P,fill=PAPER,w=1.65,col=INK,gap=0,edge=True):
    """clean, closed, smooth outline"""
    Q=curve(P,True)
    if len(Q)<4:return
    if fill:c.set_source_rgb(*rgb(fill));c.move_to(*Q[0]);[c.line_to(*q) for q in Q];c.close_path();c.fill()
    if edge:
        c.set_source_rgb(*rgb(col));c.set_line_width(max(.35,w*LW[0]*.62*(.7 if HAIR[0] else 1)));c.set_line_join(cairo.LINE_JOIN_ROUND);c.move_to(*Q[0]);[c.line_to(*q) for q in Q[1::2]];c.close_path();c.stroke()
def line(P,w=1.65,col=INK,**k):k.setdefault('wob',.05);_line(P,w,col,**k)
def gf(P,p,q,st,edge=0,e=INK):
    if FLAT[0]:
        if len(st[0])>2:return
        shape(P,st[len(st)//2 if len(st)>2 else 0][1],edge or 1,e,edge=bool(edge))
    else:_gf(P,p,q,st,edge,e)
def hair(P,w=1.,col=GL):line(P,w,col,wob=.12)
def back(sky=1):
    """hairline office: window with grey city, clock, plant, waiting grey people"""
    B('ground',0);hair([(-10,352),(120,351),(380,353)],1.3);hair([(-10,357),(90,357)],.9)
    if sky:
        for x,w_,h in((112,18,46),(130,22,74),(152,16,38),(168,26,92),(194,18,58),(212,24,80),(236,16,42)):shape([(x,262,1),(x,262-h,1),(x+w_,262-h,1),(x+w_,262,1)],'#A3A39C',edge=False)
        for a in(96,180,264):hair([(a,130),(a,268)],1.4,'#3A3A35')
        for b in(130,268):hair([(92,b),(180,b),(268,b)],1.4,'#3A3A35')
        hair([(88,274),(272,274)],1.4,'#3A3A35')
    for i in range(5):line([(306+13*math.cos(a),158+13*math.sin(a)) for a in np.linspace(0,6.3,15)],.9,'#3A3A35') if i==0 else None
    hair([(306,158),(306,149)],1.2,'#3A3A35');hair([(306,158),(312,161)],1.2,'#3A3A35')
    grey('tall',34,352,1.25);grey('bag',62,352,1.15,-1);grey('tall',334,352,1.2,-1)
    for x,y in((40,520),(300,560),(92,590)):hair([(x-9,y),(x,y-.8)],.9);hair([(x+2,y),(x+5,y-4),(x+8,y)],.9)
def pdesk(broken=0):
    """big desk seen from the corner: one coloured object on empty paper"""
    B('car',2);shape([(92,452,1),(332,418,1),(372,470,1),(150,520,1)],'#DCC3A6',edge=False)
    shape([(110,398,1),(142,432,1),(142,512,1),(110,470,1)],WOOD2,1.7);shape([(142,432,1),(356,392,1),(356,464,1),(142,512,1)],WOOD,1.7)
    for t0,t1 in((.07,.47),(.54,.94)):
        q=lambda t,v:(142+214*t,(432-40*t)+(80-8*t)*v,1);shape([q(t0,.24),q(t1,.24),q(t1,.86),q(t0,.86)],WOOD3,1.2);a,b=q((t0+t1)/2-.05,.42)[:2],q((t0+t1)/2+.05,.42)[:2];line([a,b],3,INK,taper=None)
    shape([(98,390,1),(306,352,1),(368,386,1),(140,430,1)],WOOD3,1.8);shape([(98,390,1),(140,430,1),(140,438,1),(98,398,1)],WOOD2,1.5);shape([(140,430,1),(368,386,1),(368,394,1),(140,438,1)],WOOD,1.5)
_zz=zz
def zz(x,y,s=1):
    for a,b,q in((0,0,7),(13,-15,10),(30,-34,14)):place(x+a*s,y+b*s,s);line([(-q/2,-q/2,1),(q/2,-q/2,1),(-q/2,q/2,1),(q/2,q/2,1)],1.9,taper=None);off()
def fingers(x,y,s=1,flip=1,deg=0):
    """small open hand with real fingers"""
    place(x,y,s,0,flip);rot(0,0,deg);shape([(-5,6),(-6,-2),(-5,-9,1),(-3.4,-13),(-1.6,-9,1),(-.4,-15),(1.6,-9.5,1),(3.6,-13.6),(5,-8),(5.6,-3),(9.6,-5.4),(10,-2.6),(5.6,3),(4.4,7)],PAPER,1.4);off();off()
def scrphoto():photo(.2,8)
def r1():                                                  # wide, hook in frame 0: the click
    cam(1.08,188,344);back();pdesk();boss(236,392,.98);B('fx',2);zz(290,282,.95)
    B('fx',1);phone(158,410,.36,68);B('lead',0)
    boy(66,492,dict(shut=1,m='smile',hair=2),near=[(-10,-47),(-20,-40),(-8,-33)],far=[(13,-48),(27,-62),(38,-76)],fh=None,lean=.16);phone(110,410,.44,10,lambda:chat());fingers(107,424,.9,1,20)
    B('fx',5)
    for a in np.arange(-1.15,1.0,.42):line([(112+22*math.cos(a),408+22*math.sin(a)),(112+32*math.cos(a),408+32*math.sin(a))],1.8)
def r2():                                                  # he sends it, bent over with laughter
    cam(3.0,184,350);B('lead',0)
    boy(170,408,dict(shut=1,m='smile',hair=4),near=[(-10,-46),(-24,-40),(-9,-30)],nh='fist',far=[(13,-48),(30,-52),(33,-68)],fh=None,lean=-.13);phone(209,328,.52,12,lambda:chat());fingers(204,344,1.0,1,8)
    B('fx',3)
    for q in([(140,296),(134,289)],[(150,287),(147,279)],[(122,372),(114,370)],[(123,381),(116,384)]):line(q,1.4)
    shape([(222,352),(227,346),(228,353),(224,357)],'#BFE2EE',1)
def r3():                                                  # high corner angle, everything still. DING
    base();B('car',1);LW[0]=1.35
    shape([(30,392,1),(330,560,1),(300,600,1),(-10,430,1)],'#DCC3A6',edge=False);shape([(-20,300,1),(-20,372,1),(286,548,1),(286,476,1)],WOOD,1.8);shape([(286,476,1),(286,548,1),(392,470,1),(392,396,1)],WOOD2,1.8);shape([(-20,300,1),(130,206,1),(392,340,1),(392,396,1),(286,476,1)],WOOD3,1.9)
    line([(40,322),(110,360),(170,392)],.8,'#C08B62');line([(250,300),(310,331)],.8,'#C08B62')
    boss(206,292,1.12);B('fx',1);LW[0]=1.35;phone(196,384,1.02,52,lambda:chat(boy_=1));B('fx',2)
    for q in(-1,1):
        for k_ in(0,1,2):rot(196,384,52);line([(q*(28+k_*7)+q*3*math.cos(t),(16+k_*6)*math.sin(t)) for t in np.linspace(-1.2,1.2,7)],2-k_*.3);off()
    B('lead',0);boy(74,560,EYE(s=(1.42,1.46),p=(4.6,-4),pr=.6,m='o',hair=8),near=[(-10,-47),(-19,-38),(-14,-28)],far=[(13,-48),(24,-52),(28,-62)],fh='fist')
def r4():                                                  # thick outline insert: who got it
    base();LW[0]=3.0;B('lead',2)
    shape([(196,700,1),(214,560),(252,496),(300,470),(338,492),(322,560),(300,700,1)],'#F27B2D',1.6)
    shape([(236,520),(230,470),(238,400),(262,380),(276,410),(286,450),(312,474),(304,520),(262,540)],PAPER,1.6)
    phone(170,306,4.35,-7,lambda:chat());LW[0]=3
    shape([(292,470),(262,470),(238,448),(226,418),(238,404),(262,416),(292,430),(318,456),(316,488)],PAPER,1.6);line([(236,412),(246,418),(247,428)],1)
    for i,(a,b) in enumerate(((74,356),(78,396),(84,434))):shape([(a-26,b-15),(a+4,b-17),(a+14,b-6),(a+8,b+13),(a-22,b+16)],PAPER,1.5)
    shape([(-20,330,1),(30,334),(56,350),(66,400),(64,446),(30,462),(-20,470,1)],PAPER,1.6,edge=False);line([(-10,332),(30,334),(54,344)],1.6);line([(62,448),(30,462),(-10,470)],1.6)
    LW[0]=1;words('WRONG CHAT',84,38)
def r5():                                                  # side view, nose to nose with him
    cam(1.66,198,364);B('car',1);shape([(62,418,1),(330,418,1),(420,446,1),(84,446,1)],WOOD3,1.6);shape([(84,446,1),(420,446,1),(420,492,1),(84,492,1)],WOOD,1.6)
    boss(248,428,1.12);B('lead',0);boy(128,438,EYE(s=(1.25,1.28),p=(4.4,-1),pr=.8,m='tight',sweat=1,hair=2),near=[(-10,-47),(-17,-37),(-14,-27)],far=[(13,-48),(27,-56),(41,-62)],fh=None,lean=.07);phone(178,370,.56,6,None);fingers(173,381,1,1,60)
    B('fx',5)
    for i in range(4):line([(192,360+i*7),(204,357+i*9)],1.1,'#35A9C9')
    faceicon(180,304,1.25,'#E0304E')
def r6():                                                  # the one painted shot
    FLAT[0]=0;bigeye((14,-62))
    sf.flush();b=np.ndarray((H*K,W*K,4),np.uint8,sf.get_data());y,x=np.mgrid[0:H*2,0:W*2]/2.;d=np.hypot((x-180)/186,(y-326)/232);v=np.clip((1.12-d)*2.6,0,1);v=np.asarray(Image.fromarray((v*255).astype(np.uint8)).resize((W*K,H*K)),np.float32)[...,None]/255;b[...,:3]=(b[...,:3]*v+np.array((22,12,8),np.float32)*(1-v)).astype(np.uint8);sf.mark_dirty()
    T[:]=[lambda x,y:(x,y)];bristles(180,326,196,330,150,5,'#0B0806',7,ax=.98,ay=1.2);LW[0]=2.6;B('lead',2)
    _gf([(60,-30,1),(226,-30,1),(222,60),(208,96),(150,106),(84,104),(66,70)],(60,0),(226,0),[(0,'#FFFBEF'),(.6,'#F0DFC8'),(1,'#B99A7E')],1.6)
    for a,b_ in((96,196),(178,180)):
        _gf([(a-26,40,1),(a+34,40,1),(a+30,b_-70),(a+24,b_+18),(a+4,b_+38),(a-18,b_+22),(a-28,b_-60)],(a-28,0),(a+34,0),[(0,'#FFFBEF'),(.6,'#F0DFC8'),(1,'#B99A7E')],1.6);line([(a-14,b_-50),(a+2,b_-46),(a+18,b_-51)],1.1);_gf([(a-10,b_+6),(a+4,b_-10),(a+17,b_+5),(a+15,b_+20),(a+3,b_+28),(a-9,b_+20)],(0,b_-10),(0,b_+28),[(0,'#FFFFFF'),(1,'#F3C9BE')],1)
    _gf([(62,34,1),(228,34,1),(222,70),(206,98),(150,108),(86,106),(66,74)],(60,0),(226,0),[(0,'#FFFBEF'),(.6,'#F0DFC8'),(1,'#B99A7E')]);line([(137,106),(140,82),(138,62)],1.4);_gf([(40,-30,1),(250,-30,1),(242,30),(150,42),(48,32)],(40,0),(250,0),[(0,'#FF9A4E'),(1,'#A83F0C')],1.6);FLAT[0]=1
def r7():                                                  # he has won; look at the eye
    cam(1.66,198,364);B('car',1);shape([(62,418,1),(330,418,1),(420,446,1),(84,446,1)],WOOD3,1.6);shape([(84,446,1),(420,446,1),(420,492,1),(84,492,1)],WOOD,1.6)
    boss(252,428,1.12,lid=1,look=(-5.6,1.5),hat=.6);B('lead',0)
    boy(134,440,dict(shut=1,m='smile',hair=3),near=[(-10,-48),(-29,-58),(-33,-80)],nh=None,far=[(13,-48),(46,-64),(88,-82),(122,-89)],fh=None,lean=-.08);phone(106,338,.52,-12,lambda:(shape([(-40,-60,1),(40,-60,1),(40,60,1),(-40,60,1)],'#36C98A',edge=False),line([(-9,-10,1),(9,-10,1),(7,14,1),(-7,14,1),(-9,-10,1)],2.4,'#FFFFFF',taper=None),line([(-12,-13),(12,-13)],2.4,'#FFFFFF',taper=None)));fingers(108,356,1,-1,0);fist(0,0) if 0 else None;place(263,352,1.25);shape([(-9,-3),(-3,-7),(4,-6),(9,-2),(8,3),(5.5,8,1),(3,4),(.6,8.6,1),(-1.6,4),(-6,5)],PAPER,1.3);off()
    B('fx',4)
    for q in([(90,312),(84,304)],[(104,306),(103,296)],[(118,310),(123,301)]):line(q,1.4)
def r8():                                                  # full-frame ending: he stands up
    base();B('fx',1);g=G_(11)
    for i in range(20):                                    # tapered speed strokes from behind him
        a=g.uniform(-3.05,-.1) if i<13 else g.uniform(.3,2.8);r0=g.uniform(215,260);r1=r0+g.uniform(90,220);h=g.uniform(1.5,4);X,Y=182,250;shape([(X+r0*math.cos(a),Y+r0*math.sin(a),1),(X+r1*math.cos(a)-h*math.sin(a),Y+r1*math.sin(a)+h*math.cos(a),1),(X+r1*math.cos(a)+h*math.sin(a),Y+r1*math.sin(a)-h*math.cos(a),1)],'#4A4A44',edge=False)
    for a,b,r in((40,430,44),(92,452,52),(170,462,56),(250,452,50),(318,428,46),(20,396,30),(342,392,32)):shape([(a+r*k_*math.cos(t),b+r*k_*.72*math.sin(t)) for t,k_ in zip(np.arange(0,6.28,.7),(1,.86,1.04,.9,1,.84,1.02,.9,1))],'#DAD8C2',1.5,'#77766A')
    LW[0]=1.9;B('boss',3)
    shape([(70,430,1),(60,330),(92,262),(146,236),(222,236),(276,262),(306,330),(296,430,1)],SUIT,1.7);shape([(150,238),(184,318),(220,238),(200,230),(168,230)],WH,1.3);shape([(176,262),(194,262),(200,330),(186,350),(172,330)],'#C73F52',1.3)
    LW[0]=2.2;B('hand',2)                                   # the big hand
    tube([(266,290),(318,352),(286,428)],36,25,SUIT,1.6);ell(244,300,34,38,SUIT);line([(262,328),(270,352),(271,372)],1.6);shape([(254,424,1),(312,440,1),(306,456,1),(248,440,1)],WH,1.5)
    shape([(252,438),(228,452),(206,452,1),(182,466),(186,476),(210,474,1),(188,496),(196,506),(222,488,1),(212,518),(224,524),(242,496,1),(242,522),(256,524),(262,494,1),(284,500),(292,488),(300,466),(304,454)],'#FFF6E6',1.6);line([(232,466),(244,474)],1);line([(238,482),(250,482)],1)
    tube([(104,290),(46,346),(58,410)],36,24,SUIT,1.6);ell(126,300,34,38,SUIT);line([(108,328),(100,352),(99,372)],1.6);shape([(176,262),(194,262),(200,330),(186,350),(172,330)],'#C73F52',1.3);shape([(32,404),(36,440),(60,452),(84,440),(86,408),(60,398)],'#FFF6E6',1.6);[line([(a,432),(a+2,448)],1.1) for a in(48,60,72)]
    LW[0]=1.9;boss(184,292,2.0,lid=1,look=(-1,3.4),deg=4,body=0,drool=0,hat=.25)
    rot(184,204,4);place(0,0,2.0);ex,ey=-15,-5;Eo=[(ex-11,ey+1,1),(ex-6,ey-10),(ex+3,ey-11),(ex+11,ey+1,1),(ex+4,ey+6),(ex-5,ey+6)];shape([(ex-13,ey-8),(ex+12,ey-9),(ex+12,ey+10),(ex-12,ey+12)],'#FFF6E6',edge=False);shape(Eo,'#FFF9F4',1.3);ell(ex+1,ey+2,4.6,4.6,'#4C8C7A');ell(ex+1,ey+2,2.1,2.1,INK)
    shape([(-29,-20),(-27,-15),(-3,-5),(-3,-11)],'#34332F',1);shape([(29,-20),(27,-15),(3,-5),(3,-11)],'#34332F',1);shape([(-14,21,1),(15,21,1),(18,31),(0,36),(-17,31)],'#5B1E26',1.3);shape([(-12,21.4,1),(13,21.4,1),(12,25,1),(-11,25,1)],WH,.8);off();off()
    LW[0]=1.5;B('fx',4)
    for a,b,r_ in((116,452,34),(166,462,42),(222,470,26),(84,470,26)):shape([(a+r_*k_*math.cos(t),b+r_*k_*.62*math.sin(t)) for t,k_ in zip(np.arange(0,6.28,.7),(1,.86,1.04,.9,1,.84,1.02,.9,1))],'#DAD8C2',1.4,'#77766A')
    for x,y,d,s in((34,150,-24,1.2),(322,120,30,1),(310,214,12,.8),(26,250,40,.9),(96,66,-38,.8),(258,54,18,.9)):rot(x,y,d);place(0,0,s);shape([(-17,-22,1),(15,-24,1),(18,18),(-14,22,1)],WH,1.3);[line([(-10,b),(10,b-1)],.9,'#8A8A84') for b in(-12,-5,2,9)];off();off()
    for P in([(300,560),(352,536),(360,556),(312,584)],[(8,520),(66,506),(74,524),(20,546)],[(120,588),(150,574),(158,586),(130,602)]):shape([(a,b,1) for a,b in P],WOOD3,1.6);a,b=P[3],P[2];shape([(*a,1),(*b,1),(b[0],b[1]+8,1),(a[0],a[1]+8,1)],WOOD2,1.4)
    phone(330,480,.9,38,None);LW[0]=1.35;B('lead',0);ell(118,594,34,7,SH)
    place(120,586,1.12,-.22);leg(-9,-14,-26,-4,-20);leg(8,-14,24,-8,30);arm([(14,-48),(30,-66),(34,-90)],'fist');torso();head(EYE(s=(1.5,1.55),p=(3,-4),pr=.6,m='scream',stretch=12,hair=9,sweat=1));arm([(-10,-47),(-28,-62),(-32,-86)],'fist');off()
FR=[r1,r2,r3,r4,r5,r6,r7,r8]
if __name__=='__main__':
    out=os.path.join(CWD0,sys.argv[1]);os.makedirs(out,exist_ok=True)
    for i in map(int,sys.argv[2:]):
        LW[0]=1;base();c.reset_clip();B('ground',0);paper();FR[i-1]();grab().convert('RGB').resize((1080,1920),Image.LANCZOS).save(f'{out}/{i:04d}.png')
