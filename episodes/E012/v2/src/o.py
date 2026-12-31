"""Wrong Chat: lit, fully painted sample frames. REPO WAVE K=6 python o.py OUT ids"""
import os,sys
_d=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'d.py')).read();exec(_d[:_d.index("FR=[d1")])
EL_ID.setdefault('boss',12)
CY='#74E6F5';SUIT,SUIT2,HATC='#5F78A0','#465B80','#33456A'
def layer(fn,light=(-1,-1),shade='#3A2C6B',k=.5,rim='#FFB3CF',rk=.55,w=16,drop=.45,dd=(10,12),flat=0):
    """draw fn on its own sheet, then light it: soft form shadow, rim light, cast shadow"""
    global c,sf
    c0,s0=c,sf;s0.flush();sf=cairo.ImageSurface(cairo.FORMAT_ARGB32,W*K,H*K);c=cairo.Context(sf);c.scale(K,K);fn();sf.flush()
    a=np.ndarray((H*K,W*K,4),np.uint8,sf.get_data()).astype(np.float32)/255;c,sf=c0,s0
    al=a[...,3];q=4;m=al[::q,::q];sh=lambda m,dx,dy:np.roll(np.roll(m,int(dy),0),int(dx),1);r=K/q
    lx,ly=light;n=math.hypot(lx,ly);lx/=n;ly/=n
    core=np.clip(m-blur(sh(m,lx*w*r,ly*w*r),w*.42*r),0,1);rm=np.clip(m-blur(sh(m,-lx*2.6*r,-ly*2.6*r),1.0*r),0,1);cast=blur(sh(m,dd[0]*r,dd[1]*r),7*r)*drop
    up=lambda x:np.asarray(Image.fromarray((np.clip(x,0,1)*255).astype(np.uint8)).resize((W*K,H*K),Image.BILINEAR),np.float32)[...,None]/255
    bgr=lambda h:HX(h)[::-1].astype(np.float32)
    rgb_=a[...,:3];A_=a[...,3:];core=up(core)*k*A_;rgb_=rgb_*(1-core)+rgb_*bgr(shade)*1.25*core
    if flat:rgb_=rgb_*(1-flat)+rgb_*bgr(shade)*1.2*flat
    lum=rgb_.max(2,keepdims=True);R_=up(rm)*rk*A_*np.clip(lum*3,0,1);rgb_=rgb_+(bgr(rim)*A_-rgb_)*R_
    b=np.ndarray((H*K,W*K,4),np.uint8,s0.get_data());o=b[...,:3].astype(np.float32)/255;d=up(cast);o=o*(1-d)+o*bgr('#1C1540')*d
    b[...,:3]=(np.clip(o*(1-A_)+rgb_,0,1)*255).astype(np.uint8);s0.mark_dirty()
def soft(r=3,dark=0,tint='#1B1642'):
    """push what is painted so far out of focus"""
    sf.flush();b=np.ndarray((H*K,W*K,4),np.uint8,sf.get_data());im=Image.fromarray(b[...,:3].copy()).resize((W*2,H*2),Image.BILINEAR).filter(ImageFilter.GaussianBlur(r*2)).resize((W*K,H*K),Image.BICUBIC)
    x=np.asarray(im,np.float32)/255;x=x*(1-dark)+HX(tint)[::-1]*dark;b[...,:3]=(x*255).astype(np.uint8);sf.mark_dirty()
def glow(x,y,r,h,a=.6):
    base_=T[-1];c.set_operator(cairo.OPERATOR_SCREEN);rf(x,y,r,[(0,h,a),(.35,h,a*.45),(1,h,0)]);c.set_operator(cairo.OPERATOR_OVER)
def vign(a=.55):
    y,x=np.mgrid[0:H*2,0:W*2];v=np.clip(np.hypot((x/(W*2)-.5)*1.15,(y/(H*2)-.5)*1.0)*1.75-.42,0,1)**1.5*a
    v=np.asarray(Image.fromarray((v*255).astype(np.uint8)).resize((W*K,H*K),Image.BILINEAR),np.float32)[...,None]/255
    sf.flush();b=np.ndarray((H*K,W*K,4),np.uint8,sf.get_data());o=b[...,:3].astype(np.float32);b[...,:3]=(o*(1-v)+np.array((52,18,16),np.float32)*v).astype(np.uint8);sf.mark_dirty()
def boss(x,y,s=1,lid=0,look=(0,0),deg=-9,lit=0,hat=0,body=1,drool=1):
    """the hat man asleep on his desk. lid 0..1 opens his right-hand eye; hat lifts the brim"""
    B('boss',0);place(x,y,s)
    if body:
        gf([(-78,2,1),(-72,-34),(-44,-56),(0,-60),(44,-56),(72,-34),(78,2,1)],(0,-60),(0,2),[(0,SUIT),(1,SUIT2)],1.7)
        shape([(-20,-56),(0,-30),(20,-56),(8,-60),(-8,-60)],'#FFFFFF',1.2);shape([(-5,-44),(5,-44),(8,-14),(0,-4),(-8,-14)],'#C73F52',1.2)
    rot(0,-44,deg);sk=[(0,'#FFF6E6'),(1,'#EBDCCB')]
    shape([(-37,-4),(-44,-12),(-45,2),(-38,12)],'#EBDCCB',1.5);shape([(37,-4),(44,-12),(45,2),(38,12)],'#EBDCCB',1.5);line([(-41,-6),(-41,4)],.9);line([(41,-6),(41,4)],.9)
    gf([(-37,-26),(-39,2),(-32,24),(-14,35),(14,35),(32,24),(39,2),(37,-26),(0,-42)],(0,-30),(0,36),sk,1.7)
    rf(-22,14,11,[(0,'#F2A08F',.5),(1,'#F2A08F',0)]);rf(23,14,11,[(0,'#F2A08F',.5),(1,'#F2A08F',0)])
    for q,o in((-1,0),(1,lid)):
        ex=q*15;ey=-5
        if o:
            Eo=[(ex-11,ey+1,1),(ex-6,ey-10*o),(ex+3,ey-11*o),(ex+11,ey+1,1),(ex+4,ey+6),(ex-5,ey+6)];shape(Eo,'#FFF9F4',1.3);clipP(Eo);ell(ex+look[0],ey-1+look[1],4.6,4.6,'#4C8C7A');ell(ex+look[0],ey-1+look[1],2.1,2.1,INK);ell(ex+look[0]-1.4,ey-2.6+look[1],1,1,WH)
            for t in(-1,1):line([(ex+t*10,ey),(ex+t*7,ey-1.6),(ex+t*5,ey)],.5,'#C4333B')
            c.restore();shape(Eo,None,1.3)
        else:line([(ex-10,ey-1),(ex-4,ey+3.4),(ex+4,ey+3.4),(ex+10,ey-1)],2);[line([(ex+t,ey+2.6),(ex+t*1.35,ey+6.6)],.9) for t in(-6,-1.5,3,7)]
        line([(ex-7,ey+9),(ex,ey+11.4),(ex+7,ey+9)],.8,'#A98F86');shape([(ex-12,ey-13),(ex-q*2,ey-18),(ex+12,ey-14),(ex+10,ey-10.5),(ex-q,ey-13.4),(ex-11,ey-10)],'#34332F',.8)
    line([(-3,5),(1,8.4),(4,6)],1.2)
    if drool:shape([(5,23),(12,24),(13,30),(8,33),(4,29)],'#5B1E26',1.1);gf([(10,29),(14,30),(15.4,42),(13,48),(10,43)],(9,30),(16,46),[(0,'#FFFFFF',.95),(1,'#8FD3EC',.9)],.9,'#3D7F9B')
    gf([(-26,16),(-14,11),(-2,14),(0,12),(4,14),(16,11),(27,17),(20,21),(11,20),(2,23),(-9,20),(-19,21)],(0,11),(0,23),[(0,'#4A4844'),(1,'#1F1E1C')],1);[line([(a,14+abs(a)*.03),(a*1.15,19)],.6,'#6A6761') for a in range(-20,22,5)]
    rot(-4,-26-hat*7,-hat*12);gf([(-30,-6),(-29,-34),(-16,-46),(0,-43),(15,-47),(29,-35),(30,-6)],(-30,-40),(30,0),[(0,'#5672A3'),(.6,HATC),(1,'#243250')],1.7);shape([(-31,-12),(0,-9),(31,-12),(31,-3),(0,0),(-31,-3)],'#C73F52',1.1)
    gf([(-56,-1),(-40,-7),(0,-4),(40,-7),(56,-2),(42,5),(0,8),(-42,6)],(0,-7),(0,8),[(0,'#4F6A9A'),(1,'#26355A')],1.7);line([(-14,-41),(-4,-36),(8,-41)],1.1);off();off()
    if body:
        gf([(-86,4,1),(-84,-12),(-60,-22),(-20,-17),(26,-19),(64,-18),(84,-8),(86,4,1)],(0,-22),(0,4),[(0,'#7189B2'),(1,SUIT2)],1.7);line([(-58,-14),(-44,-10),(-30,-13)],1.1);line([(50,-13),(40,-8),(30,-12)],1.1)
        shape([(30,-18,1),(38,-20,1),(40,2,1),(32,3,1)],'#FFFFFF',1.2);shape([(8,-1),(6,-11),(14,-17),(27,-17),(33,-10),(32,0),(18,3)],'#F6E9DA',1.4);[line([(8,a),(16,a-.6)],1) for a in(-10,-5.4)]
    off()
def phone(x,y,s=1,deg=0,scr=None,h=84,w=42):
    rot(x,y,deg);place(0,0,s);rr=lambda m,r:[(cx+r*math.cos(t),cy+r*math.sin(t),1) for cx,cy,t0 in((w/2-m-r,-h/2+m+r,-90),(w/2-m-r,h/2-m-r,0),(-w/2+m+r,h/2-m-r,90),(-w/2+m+r,-h/2+m+r,180)) for t in np.radians(np.arange(t0,t0+91,15))]
    gf(rr(0,6),(-w/2,0),(w/2,0),[(0,'#59637A'),(.12,'#C9D3E4'),(.2,'#262C3B'),(1,'#141824')],1.4)
    P=rr(2.2,4.2);clipP(P)
    if scr:scr()
    else:shape([(-w,-h,1),(w,-h,1),(w,h,1),(-w,h,1)],'#0E1220',edge=False)
    gf([(w*.1,-h/2,1),(w*.5,-h/2,1),(w*.5,-h*.05,1),(-w*.15,h*.5,1),(-w*.42,h*.5,1)],(0,-h/2),(0,h/2),[(0,'#FFFFFF',.16),(1,'#FFFFFF',.03)]);c.restore()
    shape([(-5,-h/2+4),(5,-h/2+4),(5,-h/2+6),(-5,-h/2+6)],'#05070C',edge=False);off();off()
def photo(sc=.2,y=8):
    """the picture he took: the boss asleep, a moustache drawn on is not needed"""
    gf([(-40,-60,1),(40,-60,1),(40,60,1),(-40,60,1)],(0,-50),(0,50),[(0,'#7D6BB8'),(1,'#D77A9E')]);shape([(-40,y+1,1),(40,y,1),(40,60,1),(-40,60,1)],'#8C5A57',edge=False);l=LW[0];LW[0]=l*.6;boss(0,y+3,sc);LW[0]=l
def chat(tick=1,boy_=0):
    gf([(-40,-60,1),(40,-60,1),(40,60,1),(-40,60,1)],(0,-50),(0,50),[(0,'#E9F1FB'),(1,'#CFE0F4')]);shape([(-40,-60,1),(40,-60,1),(40,-28,1),(-40,-28,1)],'#3D5FA8',edge=False)
    if boy_:
        ell(-13,-32.5,4,4,'#F78A3E');shape([(-16,-31),(-16,-34.4),(-14,-36),(-13.4,-38),(-12.6,-36.2),(-11.4,-37.4),(-11,-35.6),(-10,-33),(-10.6,-30.4)],'#F6E9DA',.4)
        for a in(-14.4,-11.8):ell(a,-33.2,1.2,1.4,WH);ell(a,-33.2,.45,.45,INK)
    else:ell(-13,-32.5,3.6,3.6,'#F6E9DA');shape([(-17,-34,1),(-9,-34,1),(-9.6,-33,1),(-16.4,-33,1)],HATC,edge=False);shape([(-15.6,-34),(-15,-37.4),(-11,-37.4),(-10.4,-34)],HATC,edge=False);shape([(-16,-31),(-13,-32),(-10,-31),(-13,-30)],'#34332F',edge=False)
    shape([(-7,-34,1),(9,-34,1),(9,-32,1),(-7,-32,1)],'#DCE6F7',edge=False)
    shape([(-14,-22,1),(17,-22,1),(17,20,1),(-14,20,1)],'#BFE9C9',.7,'#7FB08C');c.save();path([(-12,-20,1),(15,-20,1),(15,15,1),(-12,15,1)]);c.clip();place(1.5,0,.66);photo(.17,9);off();c.restore()
    if not boy_:[line([(a,17.4),(a+1.2,18.6),(a+3.4,15.8)],.8,'#2E8BE0',taper=None) for a in(9,12)]
def skyline(y=300):
    gf([(-60,-60,1),(420,-60,1),(420,y,1),(-60,y,1)],(0,20),(0,y),[(0,'#2A2560'),(.45,'#7A3F8E'),(.8,'#E0708F'),(1,'#F3A5A0')]);g=G_(12)
    rf(238,y-54,38,[(0,'#FFE3E0'),(.55,'#FFD0D0',.9),(.62,'#FFB9C6',.3),(1,'#FFB9C6',0)])
    for lay,h in((0,'#8A4C8C'),(1,'#4A3577')):
        x=-60
        while x<420:
            w=g.uniform(16,38);t=g.uniform(30,88 if lay else 118);shape([(x,y,1),(x,y-t,1),(x+w,y-t,1),(x+w,y,1)],h,edge=False)
            for i in range(int(w//6)):
                for j in range(int(t//9)):
                    if g.uniform()<.36:shape([(x+3+i*6,y-t+4+j*9,1),(x+6+i*6,y-t+4+j*9,1),(x+6+i*6,y-t+8+j*9,1),(x+3+i*6,y-t+8+j*9,1)],('#FFC7C9','#BFE8F5','#F59AB5')[int(g.integers(3))],edge=False)
            x+=w+g.uniform(-2,5)
SH0=SH
def office(y=392):
    global SH
    SH='#211A4C'
    B('ground',0);L='#1D1740';gf([(-60,-60,1),(420,-60,1),(420,y,1),(-60,y,1)],(0,0),(0,y),[(0,'#3B3470'),(1,'#5A4C8E')])
    c.save();path([(84,70,1),(330,70,1),(330,290,1),(84,290,1)]);c.clip();skyline(290);c.restore()
    for a in(84,207,330):shape([(a-3,68,1),(a+3,68,1),(a+3,292,1),(a-3,292,1)],'#2C2558',.8,L)
    for b in(68,180,290):shape([(80,b-3,1),(334,b-3,1),(334,b+3,1),(80,b+3,1)],'#2C2558',.8,L)
    shape([(74,293,1),(340,293,1),(340,300,1),(74,300,1)],'#6E5FA6',.9,L)
    for a in range(-60,420,30):line([(a,302),(a,y-4)],.7,'#463B7A',taper=None)
    shape([(-60,y-9,1),(420,y-9,1),(420,y,1),(-60,y,1)],'#2C2558',.8,L)
    gf([(-60,y,1),(420,y,1),(420,700,1),(-60,700,1)],(0,y),(0,640),[(0,'#4B3F80'),(1,'#241E50')]);gf([(110,y,1),(320,y,1),(250,640,1),(-40,640,1)],(0,y),(0,640),[(0,'#F08CA6',.38),(1,'#F08CA6',.04)])
    for a in range(-900,1300,90):line([(180+(a-180)*.5,y),(a,660)],.8,'#352B66',taper=None)
    # shelf with folders
    shape([(-20,120,1),(62,120,1),(62,y+4,1),(-20,y+4,1)],'#4A3A6E',1.1,L);g=G_(4)
    for b in(176,232,288,344):
        x=-16
        while x<52:
            w=g.uniform(5,10);h=g.uniform(30,44);q=('#C95C7B','#4FA3B5','#E8E3F2','#7F6CC0','#E58A5A','#3E5A96')[int(g.integers(6))];gf([(x,b,1),(x,b-h,1),(x+w,b-h,1),(x+w,b,1)],(x,0),(x+w,0),[(0,q),(1,q,.75)],.7,L);shape([(x+1.6,b-h+6,1),(x+w-1.6,b-h+6,1),(x+w-1.6,b-h+14,1),(x+1.6,b-h+14,1)],'#F5F1FA',edge=False);x+=w+.6
        shape([(-20,b,1),(62,b,1),(62,b+5,1),(-20,b+5,1)],'#6A568F',.9,L)
    # plant
    place(338,y+6,1);shape([(-13,-26,1),(13,-26,1),(10,0,1),(-10,0,1)],'#D77A6A',1.1,L)
    for i,a in enumerate((-1.2,-.75,-.3,.12,.5,.95)):
        l=62+(i%3)*16;X,Y=l*math.sin(a),-26-l*math.cos(a);gf([(0,-26),(X*.5-6,Y*.5-20),(X,Y),(X*.5+7,Y*.5-8)],(0,-26),(X,Y),[(0,'#1F5A5C'),(1,'#4FA68C')],.9,L);line([(0,-26),(X*.5,Y*.5-14),(X*.94,Y*.94)],.6,'#1D4B4E')
    off()
def desk(y=396,x0=100,x1=380,things=1):
    L='#1D1433';gf([(x0,y,1),(x1,y,1),(x1,y+110,1),(x0,y+110,1)],(0,y),(0,y+110),[(0,'#8C4F5C'),(1,'#4C2B4C')],1.4,L)
    for a in(x0+14,x0+118):shape([(a,y+20,1),(a+92,y+20,1),(a+92,y+100,1),(a,y+100,1)],'#74405A',1,L);shape([(a+38,y+30,1),(a+54,y+30,1),(a+54,y+34,1),(a+38,y+34,1)],'#E3B9C4',.7,L)
    gf([(x0-10,y-8,1),(x1+10,y-8,1),(x1+10,y+6,1),(x0-10,y+6,1)],(0,y-8),(0,y+6),[(0,'#D98A86'),(1,'#9A5560')],1.3,L)
def mug(x,y,s=1):
    place(x,y,s);line([(9,-16),(16,-14),(15,-6),(8,-4)],2.6,'#2B2450');gf([(-9,-20,1),(9,-20,1),(8,0,1),(-8,0,1)],(-9,0),(9,0),[(0,'#C9446A'),(.3,'#F58AA6'),(1,'#8C2A4C')],1.2);ell(0,-20,9,2.4,'#2A1420')
    for a in(-4,3):line([(a,-26),(a+3,-32),(a-1,-38),(a+2,-46)],1.2,'#E9DDF2')
    off()
def papers(x,y,s=1):
    place(x,y,s)
    for i in range(7):shape([(-22+i%3,-i*2.4,1),(22-i%2*2,-i*2.4,1),(23,-i*2.4-2.2,1),(-21,-i*2.4-2.2,1)],'#F4EFFA' if i%2 else '#DCD3EA',.6,'#3A2F63')
    off()
def zz(x,y,s=1):
    for i,(a,b,q) in enumerate(((0,0,7),(13,-15,10),(30,-34,14))):place(x+a*s,y+b*s,s);line([(-q/2,-q/2,1),(q/2,-q/2,1),(-q/2,q/2,1),(q/2,q/2,1)],2.4,'#FFFFFF',taper=None);off()
BE=lambda **k:dict(dict(s=(1.15,1.18),p=(4,-1),pr=1.0),**k)
def o1():                                                  # hook: his own phone, the boss on the screen
    cam(1.7,216,330);office();desk();soft(4,.12);base()
    def scr():
        photo(.29,14);w=21
        for a,b in((-1,-1),(1,-1),(1,1),(-1,1)):line([(a*14,b*20-2+a*0),(a*14,b*26-2,1),(a*8,b*26-2)],1.1,'#FFFFFF',taper=None)
        ell(0,34,5.4,5.4,'#FFFFFF');ell(0,34,4.5,4.5,'#C9CFDC');ell(0,34,3.9,3.9,'#FFFFFF')
    layer(lambda:(LW.__setitem__(0,1.7),B('fx',1),phone(182,300,5.0,-4,scr)),light=(.4,-1),k=.12,rk=.5,rim='#FFC2D6',drop=.6,dd=(16,24))
    def hands():
        LW[0]=2.2;B('lead',3)
        gf([(30,660,1),(26,560),(50,500),(92,482),(128,500),(120,540),(98,556),(112,660,1)],(30,0),(120,0),[(0,'#C9551C'),(1,'#F78A3E')],1.6);gf([(52,506),(62,440),(84,398),(106,404),(110,436),(128,470),(126,506),(92,524)],(50,0),(130,0),[(0,'#E2D5BE'),(1,'#FBF4E4')],1.6);line([(88,410),(98,416),(104,428)],1)
        gf([(260,660,1),(272,560),(296,522),(334,530),(352,560),(360,660,1)],(260,0),(360,0),[(0,'#F78A3E'),(1,'#B9480F')],1.6);gf([(262,540),(226,512),(196,486),(200,468),(222,470),(262,494),(300,500),(324,536),(296,560)],(200,0),(330,0),[(0,'#FBF4E4'),(1,'#DCCDB4')],1.6);line([(202,474),(212,474),(214,484)],1)
    layer(hands,light=(-.2,-1),k=.45,w=20,rim='#9CEBF7',rk=.5,drop=.35);glow(182,300,240,'#A7D8F5',.12);vign()
def o2():                                                  # wide: the joke, the room, the mood
    cam(1.2,186,372);office()
    layer(lambda:boss(246,390,.92),light=(.3,-1),k=.5,rim='#FFA9C4',drop=.25)
    layer(lambda:(desk(),papers(338,389,.9),mug(150,389,.8),B('fx',1),phone(186,387,.34,86)),light=(.2,-1),k=.25,rk=.3)
    B('fx',2);zz(282,298,.9);glow(250,120,170,'#FF9DB8',.28)
    def lead():B('lead',0);boy(70,520,dict(shut=1,m='smile',hair=2),near=[(-10,-47),(-24,-42),(-10,-32)],far=[(13,-47),(29,-52),(38,-66)],fh='fist',flip=1);B('fx',4);phone(110,447,.42,8,lambda:chat())
    layer(lead,light=(1,-.8),k=.55,rim='#FFA9C4',rk=.7,drop=.5,dd=(-12,6));glow(108,446,60,CY,.55);vign()
def o3():                                                  # DING: macro of the desk
    cam(2.3,226,356);office();soft(6,.1);base();B('fx',1);LW[0]=1.5
    gf([(-10,300,1),(370,300,1),(370,650,1),(-10,650,1)],(0,300),(0,640),[(0,'#C27880'),(.4,'#94505F'),(1,'#4E2947')]);g=G_(2)
    for i in range(60):y=300+340*g.uniform()**1.2;x=g.uniform(-40,320);l=g.uniform(40,190);line([(x,y),(x+l*.5,y+g.uniform(-2,2)),(x+l,y+g.uniform(-1,1))],g.uniform(.4,1.1),('#6E3A4C','#D9959A')[i%4==0])
    layer(lambda:(LW.__setitem__(0,2),B('lead',0),place(76,322,2.0),boy(0,30,EYE(s=(1.5,1.55),p=(4.5,3),pr=.55,m='o',hair=7),near=[(-10,-47),(-16,-40),(-12,-32)],far=[(13,-47),(17,-38),(12,-30)]),off()),light=(1,.4),k=.5,rim=CY,rk=.8,drop=0)
    soft(1.6)
    c.save();c.rectangle(0,306,360,340);c.clip();gf([(-10,300,1),(370,300,1),(370,650,1),(-10,650,1)],(0,300),(0,640),[(0,'#C27880'),(.4,'#94505F'),(1,'#4E2947')])
    for i in range(70):y=306+334*g.uniform()**1.2;x=g.uniform(-40,320);l=g.uniform(40,190);line([(x,y),(x+l*.5,y+g.uniform(-2,2)),(x+l,y+g.uniform(-1,1))],g.uniform(.4,1.1),('#6E3A4C','#D9959A')[i%4==0])
    c.restore();LW[0]=1.6;layer(lambda:(mug(318,392,2.9),papers(300,628,2.4)),light=(-.6,-1),k=.4,rim=CY,rk=.5)
    glow(182,450,250,CY,.55);LW[0]=1.6;layer(lambda:(B('fx',3),phone(178,452,3.0,14,lambda:chat(boy_=1))),light=(-1,-1),k=.08,rim='#FFFFFF',rk=.5,drop=.7,dd=(12,14))
    for q in(-1,1):
        for k_ in(0,1,2):line([(178+q*(88+k_*13)+16*math.sin(t)*-1,452+(34+k_*13)*math.sin(t)-q*0) if 0 else (178+q*(80+k_*13+8*math.cos(t)),452+q*18+(26+k_*12)*math.sin(t)) for t in np.linspace(-1.2,1.2,7)],2.6-k_*.4,'#FFFFFF')
    vign()
def o4():                                                  # only eyes and a hand over the edge of the desk
    cam(1.75,208,346);office();soft(3.5,.18);layer(lambda:boss(278,398,1.0),light=(-.5,-1),k=.5,rim='#FFA9C4');B('fx',2);zz(292,300,.7)
    def lead():
        B('lead',0);place(144,447,1);torso();head(EYE(s=(1.35,1.4),p=(4.5,1),pr=.7,m='flat',hair=2,sweat=1));off()
    layer(lead,light=(1,-.3),k=.5,rim=CY,rk=.7,drop=.4)
    layer(lambda:(desk(400,60,420),B('fx',3),phone(212,397,.5,84,None),mug(334,391,.95)),light=(0,-1),k=.25,rk=.3)
    def hand():B('hand',2);tube([(186,392),(185,380),(189,370)],5.6,5.2,OR);palm_=[(184,371),(184,363),(190,359),(198,362),(204,372),(205,383),(201,385),(197,376),(192,373)];shape(palm_,'#F6E9DA',1.4);line([(196,366),(200,374)],.8)
    layer(hand,light=(1,-1),k=.3,rim=CY,rk=.6);glow(214,392,60,CY,.6);vign(.7)
def faceicon(x,y,s,h,ok=0):
    place(x,y,s)
    for a,b in((-1,-1),(1,-1),(1,1),(-1,1)):line([(a*13,b*6),(a*13,b*13,1),(a*6,b*13)],2.4,h,taper=None)
    if ok:line([(-7,0),(-2,6),(8,-6)],3,h,taper=None)
    else:
        for a in(-5,5):line([(a-2,-5),(a+2,-1)],1.8,h,taper=None);line([(a+2,-5),(a-2,-1)],1.8,h,taper=None)
        line([(-5,7),(0,4),(5,7)],1.8,h,taper=None)
    off()
def o5():                                                  # the phone wants a face with open eyes
    cam(1.72,208,346);office();soft(4,.22);layer(lambda:boss(246,404,1.25,hat=0),light=(-1,-.4),k=.6,rim=CY,rk=.6)
    c.set_operator(cairo.OPERATOR_SCREEN);gf([(168,336,1),(204,296,1),(292,300,1),(292,382,1),(204,384,1)],(168,340),(292,340),[(0,CY,.75),(1,CY,.12)]);c.set_operator(cairo.OPERATOR_OVER)
    for i in range(6):line([(170,338+i*1.2),(286,304+i*15)],.8,'#D5FAFF')
    layer(lambda:desk(402,60,420),light=(0,-1),k=.2,rk=.3)
    def lead():B('lead',0);boy(142,400,EYE(s=(1.25,1.28),p=(4.4,-1),pr=.8,m='tight',sweat=1,hair=2),near=[(-10,-47),(-16,-37),(-17,-28)],far=[(13,-48),(20,-54),(25,-60)],fh='fist');B('fx',4);phone(168,338,.4,-14,None)
    layer(lead,light=(1,-.3),k=.5,rim=CY,rk=.8,drop=.4);glow(168,336,46,CY,.5);B('fx',5);glow(160,252,46,'#FF4C6A',.6);faceicon(160,252,1.25,'#FF6B82');vign(.7)
def bigeye(look=(0,0),mode=0):
    """painted macro of the boss's eye. mode 0: fingers lift the lid, he sleeps; 1: awake"""
    skin('#D8B79F','#F4DCC8',9,.45,.5);base();B('fx',3);LW[0]=2;ex,ey=180,346;g=G_(6)
    E=[(14,360,1),(70,280),(170,236),(280,266),(346,352,1),(284,414),(178,436),(76,416)];rf(ex,ey,236,[(0,'#8C4F5C',.65),(.7,'#8C4F5C',.3),(1,'#8C4F5C',0)],1,.72)
    for i in range(34):x,y=g.uniform(10,350),g.uniform(470,620);rf(x,y,g.uniform(1.4,3),[(0,'#A9775F',.6),(1,'#A9775F',0)])
    for i in range(190):x=g.uniform(14,340);y0=150+((x-180)/150)**2*32+g.uniform(-22,20);line([(x,y0),(x+14,y0-17),(x+34,y0-26)],2.3,('#1D1B1A','#3B3734','#59534E')[i%3],taper=(2,13))
    gf(E,(180,240),(180,440),[(0,'#C9AEB5'),(.25,'#FFF9F5'),(.8,'#F9ECE8'),(1,'#DDB0AE')]);clipP(E)
    for i in range(56):
        a=g.uniform(-.75,.75)+(0 if i%2 else math.pi);P=[(ex+168*math.cos(a),ey+108*math.sin(a))];h=a+math.pi
        for k in range(5):h+=g.uniform(-.55,.55);P.append((P[-1][0]+13*math.cos(h),P[-1][1]+13*math.sin(h)))
        line(P,g.uniform(.5,1.5),'#C4333B',taper=(1,16))
    x,y=ex+look[0],ey+look[1];R=80;rf(x,y,R+3,[(0,'#8FD6B4'),(.5,'#3F9A83'),(.88,'#1B4F4C'),(.96,'#0B2526'),(1,'#0B2526',0)])
    for i in range(210):a=g.uniform(0,6.28);r0=g.uniform(24,38);r1=g.uniform(50,76);line([(x+r0*math.cos(a),y+r0*math.sin(a)),(x+r1*math.cos(a+.05),y+r1*math.sin(a+.05))],g.uniform(.4,1.1),('#C9F2DC','#23655D','#F0B08A')[i%3])
    if mode:
        ell(x,y,44,44,'#05070C');c.save();c.arc(x,y,43,0,7);c.clip();rf(x,y+30,60,[(0,'#5A3F8E',.8),(1,'#5A3F8E',0)]);l=LW[0];LW[0]=.8;B('lead',0);place(x,y+42,.68);boy(0,0,EYE(s=(1.5,1.55),p=(0,0),pr=.55,m='teeth',hair=8,sweat=1),near=[(-10,-47),(-24,-54),(-27,-70)],far=[(13,-47),(27,-54),(30,-70)],fh='fist');off();LW[0]=l;rf(x,y,46,[(0,'#05070C',0),(.7,'#05070C',.1),(1,'#05070C',.85)]);c.restore()
    else:ell(x,y,30,30,'#050505')
    rf(x-36,y-38,13,[(0,'#FFFFFF'),(.7,'#FFFFFF',.9),(1,'#FFFFFF',0)]);gf([(x+22,y+24,1),(x+40,y+14,1),(x+46,y+34,1),(x+28,y+44,1)],(x+22,y+20),(x+44,y+40),[(0,CY,.9),(1,CY,.35)])
    gf([(0,200,1),(360,200,1),(360,306,1),(180,262),(0,326,1)],(0,240),(0,312),[(0,'#4A2130',.6),(1,'#4A2130',0)]);c.restore();shape(E,None,2.4)
    for i in range(30):t=i/29;xx=26+t*310;yy=358-(1-((xx-180)/168)**2)*120;line([(xx,yy),(xx+(t-.5)*30,yy-22),(xx+(t-.5)*54,yy-33)],2.2,taper=(1,10))
    line([(20,330),(80,250),(174,208),(284,234),(342,316)],2);line([(56,440),(176,470),(300,438)],1.7);line([(80,462),(180,490),(280,460)],1.1,'#9A6A5A')
def o6():
    bigeye((14,-66))
    def fin():
        LW[0]=2.8
        for a,b,d in((96,196,0),(178,176,1)):
            gf([(a-26,-20,1),(a+34,-20,1),(a+30,b-70),(a+24,b+18),(a+4,b+38),(a-18,b+22),(a-28,b-60)],(a-28,0),(a+34,0),[(0,'#FFFBEF'),(.6,'#F3E8D2'),(1,'#CDBB9F')],1.6);line([(a-14,b-56),(a+2,b-52),(a+18,b-57)],1.1)
            gf([(a-10,b+6),(a+4,b-10),(a+17,b+5),(a+15,b+20),(a+3,b+28),(a-9,b+20)],(0,b-10),(0,b+28),[(0,'#FFFFFF'),(1,'#F3C9BE')],1)
        gf([(60,-30,1),(226,-30,1),(222,60),(208,96),(150,106),(84,104),(66,70)],(60,0),(226,0),[(0,'#FFFBEF'),(.6,'#F3E8D2'),(1,'#CDBB9F')],1.6);line([(136,104),(139,78),(137,58)],1.4);gf([(44,-30,1),(246,-30,1),(240,14),(150,26),(50,16)],(0,-30),(0,26),[(0,'#C9551C'),(1,'#F78A3E')],1.6)
    B('lead',2);layer(fin,light=(-1,-.6),k=.45,w=22,rim='#FFFFFF',rk=.4,drop=.55,dd=(10,16));base();B('fx',6);glow(300,540,70,'#54F0A0',.65);faceicon(300,540,1.9,'#2FD583',ok=1);LW[0]=1;vign(.5)
def o7():                                                  # he wins; he does not look behind him
    cam(1.72,200,346);office();soft(4,.18)
    layer(lambda:boss(248,404,1.25,lid=1,look=(-5.5,1),hat=.6),light=(-1,-.4),k=.6,rim='#FFA9C4',rk=.6);layer(lambda:desk(402,60,420),light=(0,-1),k=.2,rk=.3)
    def lead():
        B('lead',0);boy(150,400,dict(shut=1,m='smile',hair=2),flip=1,near=[(-10,-48),(-27,-58),(-28,-80)],nh='fist',far=[(13,-48),(38,-58),(70,-72),(104,-77)],fh=None);B('hand',1);place(259,322,1.35);fist(0,0);off();B('lead',1)
        B('fx',4);phone(121,306,.5,-8,lambda:(gf([(-40,-60,1),(40,-60,1),(40,60,1),(-40,60,1)],(0,-50),(0,50),[(0,'#43D995'),(1,'#1E9E74')]),place(0,0,1),line([(-9,-10,1),(9,-10,1),(7,14,1),(-7,14,1),(-9,-10,1)],2.4,'#FFFFFF',taper=None),line([(-12,-13),(12,-13)],2.4,'#FFFFFF',taper=None),line([(-3,-5),(-2.4,9)],1.8,'#FFFFFF'),line([(3,-5),(2.4,9)],1.8,'#FFFFFF'),off()))
    layer(lead,light=(-1,-1),k=.5,rim='#8CF5C0',rk=.7,drop=.4);glow(121,306,64,'#54F0A0',.5);vign(.65)
def o8():
    bigeye((0,2),1);LW[0]=1;vign(.95)
FR=[o1,o2,o3,o4,o5,o6,o7,o8]
if __name__=='__main__':
    out=os.path.join(CWD0,sys.argv[1]);os.makedirs(out,exist_ok=True)
    for i in map(int,sys.argv[2:]):
        LW[0]=1;base();c.reset_clip();B('ground',0);paper();FR[i-1]();grab().convert('RGB').resize((1080,1920),Image.LANCZOS).save(f'{out}/{i:04d}.png')
