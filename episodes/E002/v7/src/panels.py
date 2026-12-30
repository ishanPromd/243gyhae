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
    cam(*LOCK);ground();man(47,348);goose2(GX,GY,neck=((11,-33),(17,-46),(21,-56)),hd=(26,-62,4))
    boy(BX,BY,E['suspicious'],sand=(24,-47,8),sfar=1,far=((12,-48),(20,-46),(24,-43)),near=((-10,-47),(-4,-38),(10,-38)),lean=.12)
def P03b():
    cam(*LOCK);ground();man(47,348);goose2(GX,GY,neck=((11,-33),(27,-46),(2,-62),(24,-80),(15,-94)),hd=(18,-101,-8))
    boy(BX,BY,dict(E['angry'],m='tight'),near=((-10,-47),(-22,-52),(-27,-66)),sand=(-30,-76,-24),lean=.05,far=((14,-48),(24,-44),(28,-36)))
    for r,a0,a1 in((17,.5,2.4),(21,3.4,5.0),(13,3.6,5.6)):
        line([(BX-26+r*1.05*math.cos(t),BY-80+r*.8*math.sin(t)) for t in np.linspace(a0,a1,7)],1.2)
def P04():
    cam(*LOCK);ground();man(52,358);goose2(GX,GY,neck=((11,-33),(13,-60),(9,-90),(13,-120),(12,-146)),hd=(16,-153,3))
    boy(BX,BY,dict(E['scared'],p=(-5,-4.5),m='tight'),sand=(37,-108,-12),sfar=1,far=((11,-48),(24,-58),(31,-76),(34,-92)),near=((-10,-47),(-20,-44),(-27,-40)),nh=-20,lift=5)
def P05():
    cam(*LOCK);ground();man(60,370)
    goose2(GX,GY,neck=((11,-33),(30,-50),(70,-52),(112,-46),(133,-52),(131,-66)),hd=(134,-74,2))
    boy(BX,BY,dict(E['shocked'],p=(4.6,2),ticks=0,m='tight',hair=0),sand=(25,-32,70),sfar=1,far=((13,-49),(22,-45),(24,-38)),near=((-10,-47),(-17,-37),(-13,-28)),lean=-.05)
def P06():
    cam(*LOCK);ground();man(70,380);goose2(GX,GY)
    boy(BX,BY,E['suspicious'],sand=(30,-36,40),sfar=1,far=((13,-49),(23,-45),(28,-38)),near=((-10,-48),(-23,-55),(-31,-64)),nh=200,lean=.05)
    line([(180,336),(150,300),(118,310),(99,350),(94,392)],1,SH and '#8F8E80');shape([(90,398),(93,394.5),(97,396),(97,399),(92,400)],'#DFB185',1)
    for a,b in((88,393),(100,392)):line([(a,b),(a+(-3 if a<95 else 3),b-3)],1)
def ecu_boy(z,cy,e,bg=None,tr=0):
    cam(z,211,cy);paper(bg);place(BX+tr,BY,1);torso();head(e);off()
def P07a():ecu_boy(6.2,329,EYE((-4,1.6),s=(1.05,1.05),lid=((-.45,.05),(-.45,-.05)),m='tight'))
def P07b():
    cam(8,162,355);paper('#DADAC6');goose2(GX,GY)
def P07c():ecu_boy(8.6,328,EYE((-4,1.6),s=(1.15,1.15),pr=.85,sweat=1),'#B9B9A9')
def P07d():
    cam(12.5,162,354);paper('#8E8F88');goose2(GX,GY)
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
    cam(1.1,180,335);ground();man(84,388);goose2(GX,GY)
    boy(BX,BY,dict(shut=1,m='wave'),near=((-9,-47),(-20,-43),(-29,-41)),sand=(-37,-46,-4),lean=.12,hd=(4,0,8),far=((12,-48),(20,-39),(14,-31)))
def P09():
    cam(1,196,320);ground();bus(238,door=1);man(100,392)
    boy(BX-4,BY,dict(shut=1,m='wave'),near=((-9,-47),(-20,-43),(-29,-41)),sand=(-37,-46,-4),lean=.12,hd=(4,0,8),far=((12,-48),(20,-39),(14,-31)))
    goose2(263,404,walk=1)
def P10():
    cam(2.1,276,255);bus(238,door=1,refl=1);goose2(261,299,s=.86,walk=-1,shadow=0)
def P11():
    cam(2.9,209,345);bus(238,refl=0)
    boy(BX-4,BY,dict(EYE((-5,5),s=(1.18,1.2),pr=1,hair=2),m='o'),near=((-9,-47),(-20,-43),(-29,-41)),nh=-60,lean=.06,far=((12,-48),(20,-39),(14,-31)))
def P12():
    cam(2.0,272,295);bus(238,goose_in=0)
    boy(BX+8,BY,dict(E['angry'],p=(-5,1.8)),flip=-1,near=((-10,-47),(-13,-38),(-18,-30)),lean=.06)
def rev(pp,crumb,ch):
    cam(2.35,172,325);ground();bus(238,goose_in=0);man(127,398,chew=ch,snack=1)
    boy(BX,BY,dict(E['angry'] if pp<0 else EYE((pp,2),s=(1.12,1.12),pr=.95,m='tight',hair=2),**(dict(p=(-5,1.8)) if pp<0 else {})),flip=-1,near=((-10,-47),(-13,-38),(-18,-30)),lean=.06)
    if crumb:shape([(crumb[0]-2.6,crumb[1]),(crumb[0],crumb[1]-2.4),(crumb[0]+2.6,crumb[1]),(crumb[0],crumb[1]+2)],'#DFB185',1)
def P13a():rev(-1,None,2.2)
def P13b():rev(5.2,(151,316),-1)
Z=(1.85,172,322)
SH0=SH
def P14a(k=1,m=1):
    global SH
    cam(*Z);stripes(k);SH='#DCC9B6'
    for q in(('tall',93,380,1.5,-5),('bag',171,378,1.62,4),('tall',258,381,1.5,6)):laugher(*q,mouth=m)
    if m:haha(84,238,1.15,-13);haha(150,262,1.35,-11);haha(186,216,1.5,-15,2)
    man(127,410,chew=2.2,snack=1)
    boy(BX,416,dict(E['angry'],p=(-1,2),m='wave'),flip=-1,near=((-10,-47),(-15,-38),(-16,-30)),far=((13,-48),(17,-39),(17,-30)),tr=1)
    for a,b in((184,350),(246,350),(184,372),(246,372)):line([(a,b),(a+(-2.5 if a<215 else 2.5),b+4),(a,b+8)],1)
    SH=SH0
def P14b():P14a(3)
def P15():
    global SH
    cam(*Z);stripes(0);SH='#DCC9B6'
    for q in(('tall',93,380,1.5),('bag',171,378,1.62),('tall',258,381,1.5)):laugher(*q,mouth=0)
    man(127,410,snack=1,umb=0)
    boy(BX,416,EYE((-4.6,2.2),s=(1.08,1.08),pr=.75,lid=((-.62,.22),(-.62,-.22)),m='tight'),near=((-10,-47),(-20,-44),(-26,-48)),far=((13,-48),(17,-39),(17,-30)),tr=0);brolly(188,366,-24)
    SH=SH0
def P16():
    global ell
    cam(1.42,176,312)
    for a in np.linspace(0,2*math.pi,23)[:-1]:
        a+=.07;q0=158;line([(176+q0*math.cos(a),318+q0*1.25*math.sin(a)),(176+420*math.cos(a),318+420*1.25*math.sin(a))],2.2,taper=(120,1))
    e0=ell;ell=lambda *a:None
    blast(176,318,112)
    rot(276,252,38);laugher('bag',0,0,1.2,mouth=1);off();rot(84,230,-40);laugher('tall',0,0,1.15,mouth=1);off()
    # bench plank and stop sign, thrown up
    shape([(232,206,1),(318,172,1),(323,183,1),(238,218,1)],'#DFB185',1.5);line([(262,206),(258,226)],2);line([(306,188),(306,208)],2)
    line([(112,232),(86,172)],2.2,taper=None);shape([(74,166),(80,150),(96,156),(90,172)],PAPER,1.4);line([(81,161),(90,163)],1)
    # swing arcs
    for rr,w_,c_ in((112,7,'#6B57E0'),(98,3,'#A79BF2')):line([(196+rr*1.15*math.cos(t),330+rr*math.sin(t)) for t in np.linspace(-1.15,-4.0,16)],w_,c_,taper=(60,60))
    # hat man, knocked off his feet
    rot(122,356,-58);place(0,-352);man(0,404,umb=0,chew=2);off();off()
    sandwich(150,196,-24,bite=0)
    boy(236,384,dict(E['angry'],p=(-5,2.4),m='scream') if 0 else dict(E['angry'],p=(-5,2.4)),near=((-10,-47),(-24,-46),(-37,-40)),far=((12,-48),(24,-56),(33,-66)),lift=16,lean=.22)
    brolly(196,330,-72,1.05)
    for a,b,q in((60,430,7),(120,470,5),(262,446,8),(310,398,5),(40,300,5),(330,262,6),(196,486,6)):shape([(a-q,b-q*.4,1),(a+q*.5,b-q*.8,1),(a+q,b+q*.3,1),(a-q*.4,b+q*.7,1)],'#DFB185',1.1)
    for a,b in((168,226),(186,184),(128,178)):shape([(a-3,b),(a,b-3),(a+4,b-1),(a+2,b+2.4)],'#5DAA4E',.8)
    ell=e0
def P17():
    cam(4.1,322,224);bus(238,goose_in=0)
    line([(331,234),(331.5,247)],1.6,'#F3F1E6',taper=(1,6));sandwich(335,228,-14)
    for a,b in((318,220),(347,212),(349,238)):shape([(a-1.4,b),(a,b-1.4),(a+1.6,b),(a,b+1.3)],'#5DAA4E',.6)
names=[n for n in list(globals()) if n[0]=='P' and n[1:3].isdigit()]
def run(n):
    global rng
    rng=np.random.default_rng(300);T[:]=[lambda x,y:(x,y)];paper();r=globals()[n]();(r or grab()).resize((1080,1920),Image.LANCZOS).save(f'{OUT}/{n[1:]}.png',optimize=True)
if __name__=='__main__':
    todo=sys.argv[1:] or names
    with ProcessPoolExecutor(8) as ex:list(ex.map(run,todo))
    ims=[(n,Image.open(f'{OUT}/{n[1:]}.png').resize((324,576))) for n in names];S=Image.new('RGB',(9*334,-(-len(ims)//9)*610),(40,42,48));d=ImageDraw.Draw(S)
    for i,(n,m) in enumerate(ims):S.paste(m,(i%9*334,i//9*610+30));d.text((i%9*334+4,i//9*610+4),n[1:],font=ImageFont.load_default(22),fill='white')
    S.save('/tmp/stare_v7_contact.png')
