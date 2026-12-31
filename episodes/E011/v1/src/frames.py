"""The Needle: sample frames. REPO=... K=6 python n.py OUT [ids]"""
import os,sys
W_=os.environ['WAVE'];_f=open(W_).read();exec(_f[:_f.index("SH_=[(0,s1)")])
LIQ,LIQ2='#D23C8E','#F29AC6';GR,GR2='#969696','#3E3E3E';MINT='#BFE0D2'
def doc(x,y,flip=-1,hands=(),chew=0,z=None):
    """hat man in a white doctor's coat. hands: local (x,y) in front of him; draws arms"""
    global CO
    o=CO;CO='#FBFBF7';B('man',0);man(x,y,flip,umb=0,chew=chew);s=.78+(y-404)*.0016;place(x,y,s,0,flip)
    line([(-14,-104),(-12,-88),(-4,-84),(3,-90),(5,-104)],2.2,'#3C4654');ell(-5,-81,4.4,4.4,'#3C4654');ell(-5,-81,2.4,2.4,'#C9CCCB')
    for i,(hx,hy) in enumerate(hands):
        sx=-8 if i==0 else 8;tube([(sx,-99),((sx+hx)/2+2,(-99+hy)/2+9),(hx+4,hy)],7,6,CO);fist(hx,hy)
    off();CO=o
def syr(x,y,s=1,deg=0,fill=1):
    """tip points to local -x"""
    rot(x,y,deg);place(0,0,s)
    line([(-62,0),(-26,0)],2.2,'#5D6B78',taper=None,wob=.03);shape([(-30,-3.5,1),(-24,-5,1),(-24,5,1),(-30,3.5,1)],'#C9D2D6',1.2)
    shape([(-24,-10,1),(34,-10,1),(34,10,1),(-24,10,1)],'#EAF3F3',1.5)
    if fill:shape([(-23,-8.8,1),(24,-8.8,1),(24,8.8,1),(-23,8.8,1)],LIQ,edge=False);shape([(-20,-6.6,1),(20,-6.6,1),(20,-4,1),(-20,-4,1)],LIQ2,edge=False)
    shape([(24,-9,1),(29,-9,1),(29,9,1),(24,9,1)],'#3C4654',1)
    for a in range(-14,22,9):line([(a,10),(a,4)],1.1)
    shape([(33,-16,1),(37,-16,1),(37,16,1),(33,16,1)],'#C9D2D6',1.3);shape([(37,-3,1),(56,-3,1),(56,3,1),(37,3,1)],'#C9D2D6',1.2);shape([(55,-11,1),(60,-11,1),(60,11,1),(55,11,1)],'#C9D2D6',1.3)
    off();off()
def cotton(x,y,r=6):shape([(x-r,y),(x-r*.6,y-r*.8),(x,y-r*1.05),(x+r*.8,y-r*.7),(x+r,y),(x+r*.7,y+r*.8),(x-r*.1,y+r),(x-r*.8,y+r*.7)],'#FFFFFF',1.2)
def giant(x,y,s=1,flip=1,face='calm',arm_='down',tilt=0,shadow=1,wet=0):
    """huge grey tough man, white vest, scars. faces local -x"""
    B('gray',1)
    if shadow:ell(x,y+1,44*s,8*s,SH)
    rot(x,y,tilt);place(0,0,s,0,flip);e=GR2;w=1.6
    def limb(P,a,b):tube(P,a,b,GR,w)
    if arm_=='down':limb([(36,-126),(52,-100),(50,-66)],14,11);ell(49,-60,10,10,INK);ell(49,-60,8.9,8.9,GR)
    for a in(-17,17):shape([(a-13,-44,1),(a+13,-44,1),(a+11,-3),(a-19,-3,1),(a-14,-12)],'#4A4F58',w)
    shape([(-24,-134),(-43,-124),(-42,-96),(-32,-62),(-31,-40,1),(31,-40,1),(32,-62),(42,-96),(43,-124),(24,-134)],GR,w)
    shape([(-20,-134,1),(-15,-116),(0,-110),(15,-116),(20,-134,1),(28,-132,1),(33,-104),(31,-66),(31,-42,1),(-31,-42,1),(-31,-66),(-33,-104),(-28,-132,1)],'#FAFAF5',w)
    line([(-12,-94),(0,-90),(12,-94)],1.2);line([(-9,-60),(-4,-58)],1)
    # head: square jaw, small on the big body
    shape([(-20,-150),(-19,-170),(-10,-180),(8,-180),(18,-171),(19,-150),(13,-136),(0,-132),(-14,-136)],GR,w)
    line([(17,-166),(22,-160),(18,-152)],1.4)
    # scar over the eye
    line([(-13,-175),(-6,-150)],1.6,e,taper=None);[line([(a-3,b+1),(a+3,b-1)],1.3,e,taper=None) for a,b in((-11.4,-170),(-9,-160.5),(-7.4,-154))]
    if face=='laugh':
        line([(-17,-161),(-12,-164),(-8,-160)],1.8);line([(0,-160),(5,-164),(10,-160)],1.8);shape([(-15,-153,1),(8,-153,1),(5,-141),(-4,-138),(-12,-142)],'#5B1E26',1.4);shape([(-13,-152.4,1),(6,-152.4,1),(5,-149.6,1),(-12,-149.6,1)],WH,.7)
    elif face=='calm':
        for a in(-12,4):shape([(a-5,-161,1),(a+5,-161,1),(a+4,-156),(a-4,-156)],WH,1.1);dot(a-1.5,-159,1.3)
        line([(-19,-163),(-6,-161.5)],2.6);line([(-1,-161.5),(11,-163)],2.6);line([(-10,-145),(2,-146)],1.8)
    else:
        for a in(-12,5):shape([(a-7,-159),(a,-168),(a+7,-159),(a,-150)],WH,1.3);dot(a-(0 if face=='out' else 2),-159 if face!='out' else -164,1.1)
        if face=='out':shape([(-9,-146),(0,-146),(1,-139),(-8,-139)],'#5B1E26',1.2)
        else:line([(-11,-144),(-7,-146),(-3,-144),(1,-146),(5,-144)],1.6)
    if arm_=='point':limb([(-34,-124),(-56,-104),(-70,-84)],13,9);ell(-73,-79,9.5,9.5,INK);ell(-73,-79,8.4,8.4,GR);tube([(-77,-74),(-85,-64)],4,3.4,GR,w)
    if arm_=='held':limb([(-36,-124),(-50,-98),(-66,-78)],14,10);ell(-71,-73,10,10,INK);ell(-71,-73,8.9,8.9,GR)
    if arm_=='down':limb([(-36,-126),(-52,-100),(-50,-66)],14,11);ell(-49,-60,10,10,INK);ell(-49,-60,8.9,8.9,GR);line([(-54,-112),(-46,-104)],1.3,e);line([(-54,-104),(-46,-110)],1.3,e)
    off();off()
def room(hx=0):
    B('ground',0);HAIR[0]=1;line([(0,372),(170,371),(360,372)],1.3);line([(0,378),(140,379)],1)
    G='#A3A39C'
    shape([(20,232,1),(76,232,1),(76,372,1),(20,372,1)],None,1.2);line([(48,232),(48,372)],1);line([(44,300),(44,310)],1.2);line([(52,300),(52,310)],1.2)
    shape([(26,214,1),(38,214,1),(38,232,1),(26,232,1)],MINT,1.1);shape([(46,206,1),(60,206,1),(60,232,1),(46,232,1)],G,1.1);line([(50,206),(50,200),(56,200),(56,206)],1)
    shape([(150,190,1),(206,190,1),(206,268,1),(150,268,1)],'#FBFBF7',1.2)
    for r,(y,z,n) in enumerate(((206,7,1),(221,5,2),(235,3.6,4),(247,2.6,5),(257,1.8,7))):
        for i in range(n):
            x=178+(i-(n-1)/2)*z*2.6;k=(i+r)%4
            if k==0:line([(x+z/2,y-z/2),(x-z/2,y-z/2),(x-z/2,y+z/2),(x+z/2,y+z/2)],1.3,taper=None);line([(x-z/2,y),(x+z/2,y)],1.2,taper=None)
            elif k==1:line([(x-z/2,y+z/2),(x-z/2,y-z/2),(x+z/2,y-z/2)],1.2,taper=None);line([(x-z/2,y),(x+z/3,y)],1.1,taper=None)
            elif k==2:line([(x-z/2,y-z/2),(x+z/2,y-z/2)],1.2,taper=None);line([(x,y-z/2),(x,y+z/2)],1.2,taper=None)
            else:line([(x-z/2,y-z/2),(x-z/2,y+z/2),(x+z/2,y+z/2)],1.2,taper=None)
    HAIR[0]=0
def words(t,y,size):
    c.save();c.select_font_face('Inter Display Black',0,1);c.set_font_size(size);q=c.text_extents(t);c.move_to(180-q.width/2-q.x_bearing,y);c.set_source_rgb(*rgb(INK));c.show_text(t);c.restore()
import subprocess;HASM='Montserrat Black' in subprocess.run(['fc-list'],capture_output=True,text=True).stdout
SHUT=dict(shut=1,m='tight',sweat=1)
def f1():
    cam(1.12,182,350);room();giant(276,462,1.12,face='laugh',arm_='point')
    doc(70,440,hands=((-46,-108),));syr(125,331,.95,180-62)
    B('goose',0);goose2(222,506,.8,neck=((11,-33),(12.5,-45),(14,-54)))
    B('lead',0);boy(158,482,EYE(s=(1.2,1.22),p=(-4.8,-3),pr=.75,m='wave',sweat=1,hair=3),near=[(-10,-47),(-16,-44),(-6,-38)],far=[(13,-47),(17,-42),(5,-36)])
    B('fx',0)
    for q in([(126,424),(122,430),(126,436)],[(192,424),(196,430),(192,436)],[(130,462),(126,468),(130,474)],[(188,462),(192,468),(188,474)]):line(q,1.3)
def f2():
    r,th=polar(120,250);d=np.clip(1-r/520,0,1);bg=np.ones((960,540,3))*HX('#07060F')+(d**1.8)[...,None]*HX('#5A2B86')
    n=blur(np.random.default_rng(4).uniform(0,1,(960,540)),6);bg+=((n-.5)*.7*d)[...,None]*np.array((.7,.4,1));put(bg);T[:]=[lambda x,y:(x,y)];B('fx',1)
    LW[0]=2.4;syr(64,196,3.5,180+47)
    B('fx',2)
    LW[0]=1;q=[(0,0),(3,-13),(0,-18),(-3,-13)]
    tx,ty=64+217*math.cos(math.radians(47)),196+217*math.sin(math.radians(47))
    for a,l in((0,26),(1.57,26),(3.14,26),(4.71,26)):shape([(tx+l*math.cos(a),ty+l*math.sin(a),1),(tx+4*math.cos(a+.78),ty+4*math.sin(a+.78),1),(tx,ty,1),(tx+4*math.cos(a-.78),ty+4*math.sin(a-.78),1)],'#FFFFFF',edge=False)
    T[:]=[lambda x,y:((x-180)*1.5+250,(y-400)*1.5+520)];LW[0]=1.25;B('lead',0);boy(180,400,dict(shut=1,m='scream',stretch=11,hair=7,sweat=1),near=[(-10,-47),(-25,-52),(-31,-66)],nh='fist',far=[(13,-47),(28,-52),(34,-66)],fh='fist',lean=-.06)
def f3():
    cam(2.0,176,356);B('goose',0);EYX[0]=1.4;goose2(108,420,.95);EYX[0]=0;B('lead',0)
    boy(204,414,dict(low=(.42,0),p=(-3,-3),pr=1.4,m='smile',hair=2),near=[(-10,-48),(-31,-54),(-22,-40),(-13,-34)],nh='fist',far=[(13,-48),(31,-64),(32,-92),(31,-103)],fh='fist',lean=-.06,lift=0)
    B('fx',2);shape([(236,352,1),(239.4,359),(236,363),(232.6,359)],'#A9D9EC',1)
    for a,b,p,q in((246,350,254,346),(247,358,256,359),(225,296,221,288),(238,294,240,285),(250,301,257,294)):line([(a,b),(p,q)],1.4)
def f4():
    cam(1.42,186,366);giant(236,470,1.22,face='calm',arm_='down')
    doc(98,466,hands=((-62,-98),(-30,-66)));syr(130,415,.62,75)
    B('fx',3);cotton(161,381,7)
def f5():
    cam(1.1,206,372);B('ground',0);giant(206,474,1.22,face='out',arm_='down',tilt=30)
    doc(84,464,hands=((-62,-98),(-30,-66)));syr(116,413,.62,75);B('fx',3);cotton(149,379,7)
    for r,a0 in((262,-1.52),(232,-1.5),(202,-1.47)):line([(206+r*math.cos(a),474+r*math.sin(a)) for a in np.linspace(a0,a0+.24,6)],1.6)
def f6():
    cam(1.55,160,372);doc(112,452,hands=((-82,-64),(22,-118)));syr(76,318,.85,82)
    B('lead',0);boy(200,462,dict(s=(1.05,1.0),shut=1,m='smile',hair=3),near=[(-10,-46),(-20,-34),(-6,-28)],far=[(13,-47),(32,-52),(46,-62)],fh=-10,lean=.05)
    B('hand',2);place(181,402);fist(0,0);off()
    B('fx',4)
    for a,b,p,q in((172,391,166,386),(178,388,176,380)):line([(a,b),(p,q)],1.4)
def f7():
    cam(2.75,186,346);B('lead',0)
    boy(176,412,dict(s=(1.35,1.4),p=(0,0),pr=.62,m='flat',hair=0,sweat=1),near=[(-10,-47),(-14,-36),(-15,-26)],far=[(13,-47),(17,-36),(17,-26)])
    T[:]=[lambda x,y:(x,y)];LW[0]=1.3;B('fx',5);syr(182,112,1.5,0);LW[0]=1
    words('THAT WAS THE COTTON',172,23)
def f8():
    cam(1.12,182,350);room();giant(318,462,.98,face='out',arm_='down',tilt=-90,shadow=0)
    ell(226,508,100,7,SH) if 0 else None;ell(238,561,56,6,SH);B('lead',0);rot(290,538,-90);boy(0,0,dict(s=(1.3,1.35),p=(0,-1),pr=.62,m='flat'),near=[(-10,-47),(-14,-36),(-15,-26)],far=[(13,-47),(17,-36),(17,-26)]);off()
    doc(66,440,hands=((-44,-104),));syr(121,331,.95,180-62);B('goose',0);goose2(138,548,.85)
FR=[f1,f2,f3,f4,f5,f6,f7,f8]
if __name__=='__main__':
    out=os.path.join(CWD0,sys.argv[1]);os.makedirs(out,exist_ok=True)
    for i in map(int,sys.argv[2:]):
        LW[0]=1;T[:]=[lambda x,y:(x,y)];c.reset_clip();B('ground',0);paper();FR[i-1]();grab().convert('RGB').resize((1080,1920),Image.LANCZOS).save(f'{out}/{i:04d}.png')
