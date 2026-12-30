"""The Perfect Photo: every frame is drawn here.  K=2 python anim.py OUT [first last [step]]   (K=6 = full size)"""
import sys,os
D_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(D_,'../../../../.claude/skills/comedy-reel-studio/scripts'))
from reelkit import *
import reelkit as rk
from concurrent.futures import ProcessPoolExecutor
SEA,SEA2,DEEP='#63C6C4','#8FD9D3','#3FA7AB';GR,GR2='#B7B7B3','#8E8E8A';VIO,RED,NVY='#8A6FD0','#E5484D','#2C3A63';PLK='#D9B48F'
END=536
# ------------------------------------------------------------------ the place
def sea_far():
    HAIR[0]=1
    line([(-60,300),(90,299),(210,300.5),(460,299)],1.1)
    for x,y,l in((20,312,26),(96,322,18),(230,316,30),(318,328,20),(150,338,22),(40,346,18),(280,352,26)):line([(x,y),(x+l*.3,y-1.6),(x+l*.6,y+.6),(x+l,y-1)],1)
    # island with a lighthouse
    line([(18,299),(30,291),(44,287),(62,286),(76,291),(88,299)],1.1)
    shape([(42,287,1),(45,240,1),(57,240,1),(60,287,1)],PAPER,1.2);shape([(43.6,268,1),(58.6,268,1),(59.3,276,1),(43,276,1)],GD,edge=False);shape([(44.7,250,1),(57.6,250,1),(58,258,1),(44.2,258,1)],GD,edge=False)
    shape([(43,240,1),(59,240,1),(59,237.5,1),(43,237.5,1)],PAPER,1.1);shape([(46,237,1),(56,237,1),(56,229,1),(46,229,1)],PAPER,1.1);shape([(44,229,1),(51,222,1),(58,229,1)],GD,1)
    # sail boats
    for x,y,k in((132,298,1),(268,297,.7)):
        place(x,y,k);shape([(-13,-3,1),(13,-3,1),(9,2),(-9,2)],PAPER,1.1);line([(0,-3),(0,-30)],1.1);shape([(2,-29,1),(13,-6,1),(2,-6,1)],PAPER,1.1);shape([(-2,-25,1),(-10,-6,1),(-2,-6,1)],PAPER,1.1);off()
    # clouds: broken curls
    for x,y,k in((226,176,1),(70,150,.8),(320,216,.62)):
        for a in((-34,4,-28,-6,-18,-8),(-16,-11,-6,-20,8,-15),(11,-13,20,-16,28,-6),(30,-4,36,0,34,5),(-30,8,-10,9,4,8),(10,9,20,8,28,8)):line([(x+a[0]*k,y+a[1]*k),(x+a[2]*k,y+a[3]*k),(x+a[4]*k,y+a[5]*k)],1)
    HAIR[0]=0
def gull(x,y,k=1,fl=0):
    place(x,y,k);line([(-10,-2-fl),(-5,-5-fl*.5),(0,0),(5,-5-fl*.5),(10,-2-fl)],1.3);off()
DECK=400;EDGE=318
def water(y0,f,y1=2400):
    shape([(-900,y0,1),(1300,y0,1),(1300,y1,1),(-900,y1,1)],SEA,edge=False);p=(f//4)*3
    for i,(x,y,l) in enumerate(((10,14,46),(120,26,60),(235,12,40),(330,34,56),(60,50,54),(190,60,44),(290,74,52),(20,88,40),(140,98,60),(-120,30,50),(-60,70,60),(440,20,60),(500,60,50),(-200,60,60))):
        d=(p*(1 if i%2 else -1))%16-8;line([(x+d,y0+y),(x+d+l*.3,y0+y-3),(x+d+l*.6,y0+y+1),(x+d+l,y0+y-2)],2.1,SEA2,wob=.1)
    line([(-900,y0),(1300,y0)],1.1,DEEP,taper=None,wob=.1)
def pier(wy=516,bw=0,cat=1,tail=0,hole=1):
    for x in(30,132,240,304):
        shape([(x-5,DECK+8,1),(x+5,DECK+8,1),(x+6,wy+8,1),(x-6,wy+8,1)],PAPER,1.3);HAIR[0]=1
        for q in range(int((wy-DECK)/34)):line([(x-5,DECK+30+q*34),(x+5,DECK+28+q*34)],1)
        HAIR[0]=0
    HAIR[0]=1
    for a,b in((35,127),(137,235)):line([(a,DECK+16),(b,wy-14)],1.1);line([(b,DECK+16),(a,wy-14)],1.1)
    HAIR[0]=0
    for a,b in((-60,161),(183,EDGE)) if hole else((-60,EDGE),):
        shape([(a,DECK,1),(b,DECK,1),(b,DECK+9,1),(a,DECK+9,1)],PLK,1.5)
        for x in np.arange(a+14,b-4,22):line([(x,DECK+.8),(x,DECK+8.4)],1,'#A47C57')
    if bw is not None:                                                  # bucket
        rot(217,DECK,bw);shape([(-8,-17,1),(8,-17,1),(6.5,0,1),(-6.5,0,1)],'#C9CDD0',1.3);line([(-8,-13),(8,-13)],.9);line([(-8,-17),(-6,-26),(6,-26),(8,-17)],1.1);off()
    if cat:                                                             # sleeping cat, tail on the walkway
        T.append(lambda x,y,f=T[-1]:f(x-11,y))
        t=tail;line([(262,DECK-3),(256,DECK-3-t*8),(250+t*3,DECK-2-t*20),(247+t*5,DECK-3-t*27)],3.6,GD,taper=(1,2))
        shape([(258,DECK),(260,DECK-10),(268,DECK-14),(278,DECK-11),(281,DECK-3),(277,DECK)],GD,1.2,'#454545');shape([(274,DECK-9,1),(275,DECK-17,1),(279,DECK-13),(283,DECK-17,1),(285,DECK-8),(281,DECK-2),(275,DECK-3)],GD,1.2,'#454545');line([(277,DECK-7),(279,DECK-6),(281,DECK-7.5)],.9,PAPER)
        T.pop()
# ------------------------------------------------------------------ the photographer
def mitt(x,y,s=1,col=GR):place(x,y,s);shape([(-5,0),(-3.5,-5),(1.5,-6),(5.5,-1.5),(3.5,4),(-2,5)],col,1.3);off()
def thumbup(x,y,s=1):
    place(x,y,s);shape([(-6,1),(-5,-4),(-2,-5),(-2.5,-13),(.5,-15.5),(3.2,-13),(3,-5),(7,-3),(6.5,4),(1,6.5),(-4,6)],GR,1.3);line([(1.5,-1.5),(6,-1)],.9);line([(1.5,1.8),(5.8,2)],.9);off()
def camera(x,y,s=1,deg=0,thumb=1,out=0):
    """side view, lens to the left; the thumb lies across the lens"""
    place(x,y,s);rot(0,0,deg)
    if out:shape([(-3,8,1),(9,8,1),(9,8+out,1),(-3,8+out,1)],WH,1.1)
    shape([(-9,-9,1),(12,-9,1),(12,9,1),(-9,9,1)],RED,1.4);shape([(-3,-13,1),(6,-13,1),(6,-9,1),(-3,-9,1)],'#2B2B30',1.2);shape([(-15,-6,1),(-9,-7,1),(-9,7,1),(-15,6,1)],'#2B2B30',1.2);line([(3,4),(10,4)],1.2,WH)
    if thumb:shape([(-3,10),(-13,8),(-18.5,1),(-18,-4),(-14,-4.5),(-9,1),(-2,4)],GR,1.3)
    off();off()
def man(x,y=DECK,s=1,A=(-13,0),Bf=(13,0),L=((-10,-88),(-28,-86),(-34,-104)),R=((12,-88),(20,-76),(16,-60)),lean=0,hd=(0,0,0),eyes='dot',cam_=(-30,-112,0),hat=1,flip=1,mouth='flat',tu=0,brow=0,thumb=1,out=0,legs=1,shadow=1,wet=0):
    """feet are given as (dx,lift) from x. cam_ None = no camera"""
    if shadow:ell(x+2,y+1,30*s,4.5*s,SH)
    place(x,y,s,0,flip)
    tilt=lean
    hip=((A[0]+Bf[0])/2,-46)
    if legs:
        for q,(fx,l) in((1,Bf),(-1,A)):
            hx=hip[0]+q*7;k=((hx+fx)/2+(-3 if l==0 else -7)*(1 if l else .4),(-46-l)/2-(3 if l else 0));tube([(hx,-44),k,(fx,-9-l)],5.4,4.4,GR,1.4)
            shape([(fx+6,-10-l,1),(fx+7,0-l,1),(fx-13,0-l,1),(fx-12,-4.5-l),(fx-4,-9.5-l,1)],SO,1.4);line([(fx-5,-6-l),(fx+5,-6-l)],1)
    rot(hip[0],-46,tilt)
    def arm_(P,tu=0):
        tube([P[0],((P[0][0]+P[1][0])/2,(P[0][1]+P[1][1])/2),P[1]],4.6,4.6,GR,1.3);tube([P[1],((P[1][0]+P[2][0])/2,(P[1][1]+P[2][1])/2),P[2]],4.6,4.2,GR,1.3)
        tube([P[0],((P[0][0]*.45+P[1][0]*.55),(P[0][1]*.45+P[1][1]*.55))],7.4,7,VIO,1.4)
        (thumbup if tu else mitt)(P[2][0],P[2][1],1.15 if tu else 1)
    arm_([(p[0],p[1]+46) for p in R],tu)
    shape([(-14,2),(-15,14,1),(0,13),(15,14,1),(14,2)],NVY,1.4)                                  # shorts
    shape([(-9,-50),(9,-50),(16,-38),(19,-12),(16,5,1),(-17,5,1),(-21,-12),(-15,-38)],VIO,1.5)    # shirt
    for a,b in((-9,-30),(6,-36),(10,-16),(-6,-10),(-15,-14),(2,-2),(-1,-23)):
        for t in range(5):dot(a+2.1*math.cos(t*1.257),b+2.1*math.sin(t*1.257),1.35,WH)
        dot(a,b,.9,RED)
    # head
    rot(hd[0],-48+hd[1],hd[2])
    shape([(-14,-3),(-16.5,-15),(-13,-29),(0,-34),(13,-29),(16,-15),(12,-2),(0,3)],GR,1.5);shape([(11,-17),(17,-20),(18.5,-13),(13,-10)],GR,1.3)
    if eyes=='dot':
        for q in(-9,0):dot(q-1,-16,1.7)
    if eyes=='wide':
        for q in(-10,1):dot(q-1,-17,2.3);line([(q-4.5,-25),(q-1,-27),(q+2.5,-25)],1.3)
    if eyes=='side':
        for q in(-7,2):dot(q,-16,1.7)
    if eyes=='shut':
        for q in(-10,0):line([(q-4,-15),(q-1,-18.5),(q+2.6,-15)],1.5)
    if mouth=='flat':line([(-9,-6),(-4,-6.8),(1,-6)],1.2)
    if mouth=='smile':line([(-11,-8.5),(-4,-4),(3,-8.5)],1.4)
    if mouth=='o':shape([(-7,-5),(-4,-8.4),(-1,-5),(-4,-1.2)],INK,1)
    if mouth=='wave':line([(-10,-5),(-7,-7),(-4,-5),(-1,-7),(2,-5)],1.3)
    if hat:
        shape([(-15,-24,1),(-12,-38),(0,-41),(12,-38),(15,-24,1)],WH,1.4);shape([(-24,-20),(-15,-26,1),(15,-26,1),(23,-20),(14,-21.5),(0,-22.5),(-14,-21.5)],WH,1.4);shape([(-14.6,-26,1),(14.6,-26,1),(14,-30,1),(-14,-30,1)],RED,edge=False)
    else:[line([(a,-33),(a+b,-40)],1.2) for a,b in((-4,-3),(1,0),(6,3))]
    off()
    if cam_:camera(cam_[0],cam_[1]+46,1.05,cam_[2],thumb,out)
    arm_([(p[0],p[1]+46) for p in L])
    if cam_ and thumb:
        place(cam_[0],cam_[1]+46,1.05);rot(0,0,cam_[2]);shape([(-3,10),(-13,8),(-18.5,1),(-18,-4),(-14,-4.5),(-9,1),(-2,4)],GR,1.3);off();off()
    off();off()
# ------------------------------------------------------------------ children (scaled boy with walking legs)
KS=.72
def kid(x,y,e,s=KS,flip=1,ph=None,hd=(0,0,0),near=((-10,-47),(-19,-38),(-19,-29)),far=((13,-48),(20,-38),(20,-29)),nh='fist',fh='fist',lean=0,hop=0,front=None):
    ell(x+2*flip,y+1,25*s,5*s,SH);place(x,y-hop,s,lean,flip)
    if ph is None:leg(-9,-14,-9,hop/s*.3);leg(8,-14,8,hop/s*.3)
    else:
        a=math.sin(ph*math.tau);leg(-6,-14,-6-13*a,-max(0,a)*7);leg(6,-14,6+13*a,-max(0,-a)*7)
    arm([*far],fh);torso();head(e,*hd)
    if front:front()
    arm([*near],nh);off()
def grin(x,y,k=1):
    place(x,y,k);shape([(-8,-3,1),(0,-4.5),(8,-3,1),(6.5,3.5),(0,4.8),(-6.5,3.5)],WH,1.3)
    for a in(-3.4,0,3.4):line([(a,-3.8),(a,4)],.8,taper=None)
    line([(-7.4,.2),(7.4,.2)],.8,taper=None);off()
FACE=dict(happy=dict(shut=1,m='smile'),scared=E['scared'],shocked=E['shocked'],calm=dict(p=(2.5,1)),sus=dict(E['suspicious'],p=(3.6,1)),angry=dict(E['angry'],p=(3.4,1.5)),down=dict(p=(1,6),m='flat'))
def lk(n,**k):return dict(FACE[n],**k)
RIGHT=dict(p=(4.4,1.2))
# ------------------------------------------------------------------ choreography on the pier
def feet(f):
    B_=kf(f,(10,164),(21,196),(40,196),(51,238),(69,238),(80,280),(99,280),(111,312));A_=kf(f,(22,140),(34,154),(51,154),(62,193),(80,193),(91,236),(110,236),(122,291))
    def lift(ks):
        for a,b,h in ks:
            if a<f<b:return h*math.sin(math.pi*(f-a)/(b-a))
        return 0
    return float(A_),float(B_),lift(((22,34,7),(51,62,15),(80,91,25),(110,122,21))),lift(((10,21,15),(40,51,25),(69,80,20),(99,111,7)))
def walker(f,**k):
    f=f//2*2 if f<126 else f;a,b,la,lb=feet(f);x=(a+b)/2;bob=-1.5*(la+lb)/12
    man(x,DECK,1,(a-x,la),(b-x,lb),lean=float(kf(f,(0,2),(10,2),(16,8),(34,3),(46,8),(62,3),(75,8),(91,3),(105,9),(122,2))),**k)
def wide(f,**k):sea_far();gull(196+f*.12,236-2*math.sin(f/9),.9,3*math.sin(f*.9));gull(214+f*.1,248,.6,3*math.sin(f*.9+1))
W0=(.96,176,330)
def s1(f):
    cam(*W0);B(1);wide(f);B(2);water(516,f)
    bw=0
    if 58<=f<72:bw=9*math.exp(-(f-58)/6)*math.cos((f-58)*1.1)
    tl=float(kf(f,(70,0),(74,1),(82,1),(90,0),(98,.0),(101,1),(118,1),(126,0)))
    B(3);pier(516,bw,1,tl)
    hop1=lambda a:2.6*abs(math.sin((f-a)/3)) if a<=f<a+10 else 0
    if f<14:e1,e2=lk('happy'),'laugh'
    elif f<42:e1,e2=lk('shocked',p=(4,2),ticks=f<30,pr=1.1),'blank'
    else:e1,e2=lk('scared',p=(5,2),pr=1.1),'scream'
    B(5);up=float(kf(f,(12,0),(17,1),(60,1),(66,1)));wv=(5*math.sin(f*1.1) if f>42 else 0)
    n=((-10,-47),(-19,-38-10*up),(-19+3*up,-29-34*up+wv))
    girl(40,DECK,.68,e2,arms=2 if f>=70 else 1,p=(4,1.5));goose(76,DECK,.56,hd=(17.5,-60,float(kf(f,(20,0),(26,-8),(60,-8),(66,6)))),walk=0)
    B(6);kid(110,DECK,e1,hop=hop1(14)+hop1(44)+hop1(72),near=n)
    B(9);walker(f)
def s2(f):
    """heel over the edge"""
    z=float(kf(f,(128,3.5),(163,3.8)));cam(z,292,418);B(1);sea_far();water(516,f);B(3);pier(516,0,1,0)
    t=f-128;sl=float(kf(f,(136,0),(140,3),(146,3),(149,6.5)));wob=1.2*math.sin(f*1.7)*(f>140)
    B(9);man(301,DECK,1,(-15,0),(13+sl*1.6,0),lean=wob+2)
    if f>=149:
        u=f-149
        for i,(a,v) in enumerate(((0,0),(3,.5),(-2,.3))):dot(EDGE+1+a+v*u,DECK+6+.42*u*u*(1+.1*i),1.5-.3*i,'#A47C57')
def s2b(f):
    """the drop: the whole tall frame is empty air"""
    zz=.42;WY=1180;cam(zz,150,820);t=f-164
    B(1);HAIR[0]=1;line([(-300,980),(600,976)],1.6);HAIR[0]=0;B(2);water(WY,f)
    B(3)
    pier(WY,0,1,0);B(5);girl(40,DECK,.68,'scream',arms=2,p=(4,1.5));goose(76,DECK,.56);kid(110,DECK,lk('scared',p=(5,2)))
    B(9);man(302,DECK,1,(-13,0),(17,0),lean=2+1.5*math.sin(f*1.7))
    y=420+1.55*t*t*1.55
    if y<WY:shape([(EDGE+8,y-5),(EDGE+13,y),(EDGE+8,y+5),(EDGE+3,y)],'#A47C57',1.2);line([(EDGE+8,y-12),(EDGE+8,y-12-min(60,t*5))],1.3)
    else:
        u=f-(164+(760/2.4025)**.5)
        for q in(-1,0,1):line([(EDGE+8+q*(6+u*2),WY-3),(EDGE+8+q*(12+u*3),WY-22+abs(q)*8+u*2.2)],2.4,DEEP)
        ell(EDGE+8,WY+3,12+u*5,3+u,SEA2)
def digits(n):return ((-9,-13,-22),(-1,-1,-26),(7,10,-22))[:n]
def s3(f):
    """from the children's side: camera, big thumb, counting"""
    t=f-196;n=3 if f<211 else 2 if f<226 else 1 if f<240 else 0;z=float(kf(f,(196,1),(247,1.06)));cam(z,180,320)
    B(1);HAIR[0]=1;line([(-20,372),(120,370),(380,373)],1.2)
    for x,y,l in((20,392,40),(280,388,46),(300,420,40),(30,430,36)):line([(x,y),(x+l*.3,y-2),(x+l*.6,y+1),(x+l,y-1)],1.1)
    HAIR[0]=0;gull(70+t*.4,170,1.4,4*math.sin(f*.9))
    B(3);place(186,640,1);
    b=1.2*math.sin(f/5)
    shape([(-46,-238+b),(46,-238+b),(82,-204),(92,-90),(90,40,1),(-90,40,1),(-92,-90),(-82,-204)],VIO,1.8)
    for a,c_ in((-52,-150),(-10,-110),(34,-160),(58,-90),(-60,-70),(16,-54),(-22,-190)):
        for q in range(5):dot(a+9*math.cos(q*1.257),c_+9*math.sin(q*1.257),5.6,WH)
        dot(a,c_,3.8,RED)
    shape([(-50,-262),(-62,-312),(-50,-362),(0,-380),(50,-362),(62,-312),(50,-262),(0,-238)],GR,1.8)
    for q in(-1,1):shape([(q*58,-324),(q*74,-332),(q*77,-304),(q*58,-294)],GR,1.6)
    shape([(-56,-352,1),(-48,-404),(0,-418),(48,-404),(56,-352,1)],WH,1.8);shape([(-55,-354,1),(55,-354,1),(53,-370,1),(-53,-370,1)],RED,edge=False);shape([(-88,-338),(-56,-358,1),(0,-362),(56,-358,1),(88,-338),(50,-342),(0,-346),(-50,-342)],WH,1.8)
    # camera over the face
    y=-292+b
    shape([(-24,y-44,1),(24,y-44,1),(20,y-32,1),(-20,y-32,1)],'#2B2B30',1.6);shape([(-58,y-34,1),(58,y-34,1),(60,y+34,1),(-60,y+34,1)],RED,1.8);shape([(-60,y+18,1),(60,y+18,1),(60,y+34,1),(-60,y+34,1)],'#B8323A',edge=False);shape([(34,y-28,1),(52,y-28,1),(52,y-16,1),(34,y-16,1)],WH,1.3)
    ell(0,y-2,31,31,INK);ell(0,y-2,29,29,'#2B2B30');ell(0,y-2,20,20,'#7FB9C9');ell(-7,y-9,6,5,WH)
    # hand on the camera: fingers on top, thumb across the lens
    tube([(118,-172),(112,-214),(84,-262)],16,15,GR,1.7);tube([(66,-184),(98,-168),(124,-184)],25,20,VIO,1.7)
    shape([(58,y+30),(50,y+8),(60,y-12),(78,y-10),(88,y+16),(80,y+38)],GR,1.7)
    tw=1.6*math.sin(f/4);shape([(74,y+34),(52,y+31),(24,y+22),(2,y+15+tw),(-15,y+4+tw),(-15,y-9+tw),(-3,y-14+tw),(18,y-8),(40,y+2),(66,y+4)],GR,1.8);shape([(-12,y-6+tw),(-3,y-10+tw),(5,y-5+tw),(-3,y+4+tw),(-11,y+2+tw)],'#D5D5D2',1.1)
    # counting hand
    hx,hy=-104,-262+(3 if t%15<2 else 0);tube([(-70,-186),(-98,-176),(-108,-196)],22,19,VIO,1.7);tube([(-108,-190),(-110,-222),(hx,hy+22)],14,13,GR,1.6)
    for a,b_,q in((-13,-18,-52),(0,0,-58),(13,17,-51))[:n]:tube([(hx+a,hy-6),((2*hx+a+b_)/2,hy-28),(hx+b_,hy+q)],7,6.4,GR,1.5)
    shape([(hx-22,hy),(hx-20,hy-16),(hx,hy-21),(hx+20,hy-15),(hx+22,hy+4),(hx+13,hy+24),(hx-12,hy+24)],GR,1.7);line([(hx-14,hy+4),(hx,hy+8),(hx+13,hy+2)],1.3)
    if n==0:
        for q in(-10,0,10):line([(hx+q,hy-16),(hx+q+1,hy-6)],1.2)
    off()
def flash(a):
    if a>0:c.set_source_rgba(1,1,1,min(1,a));c.paint()
def s4(f):
    """the children: most frightened smile ever"""
    t=f-248;cam(1,180,320);B(1);HAIR[0]=1;line([(-20,330),(120,328),(380,331)],1.2);HAIR[0]=0
    sh=.8*math.sin(f*2.4)*(f<268)
    B(3);shape([(-20,520,1),(380,520,1),(380,548,1),(-20,548,1)],PLK,1.6);[line([(x,521),(x,546)],1.2,'#A47C57') for x in range(20,360,58)]
    B(5);goose(196,520,1.35,hd=(17.5,-60,-6))
    girl(98+sh,520,1.75,'x',p=(4,2));place(98+sh,520,1.75);shape([(-8,-64),(8,-64),(8,-54),(-8,-54)],PAPER,edge=False);grin(0,-60,.95);shape([(15,-86,1),(17.4,-80),(15,-77),(12.6,-80)],PAPER,1);off()
    B(7);kid(266-sh,520,dict(E['scared'],p=(4.4,1),m='none'),1.7,near=((-10,-47),(-20,-52),(-15,-64)),nh='fist',front=lambda:grin(-7,-59.5,1))
    if f>=268:flash((1,1,.75,.5,.3,.15,.05,0)[min(7,f-268)])
def photo(x,y,s,deg,fn,dev=1):
    """instant photo; fn draws the picture in a 100x100 box; dev = developing 0..1"""
    place(x,y,s);rot(0,0,deg);shape([(-58,-62,1),(58,-62,1),(58,78,1),(-58,78,1)],WH,1.6)
    P=[(-50,-54,1),(50,-54,1),(50,46,1),(-50,46,1)];clip_to(P);fn();c.restore()
    if dev<1:
        Q=curve(P,True);c.move_to(*Q[0]);[c.line_to(*q) for q in Q];c.close_path();c.set_source_rgba(*rgb('#DCDDD8'),1-dev);c.fill()
    shape(P,None,1.4);off();off()
def thumb_picture():
    shape([(-60,-60,1),(60,-60,1),(60,60,1),(-60,60,1)],'#DFF0EC',edge=False);shape([(-60,20,1),(60,20,1),(60,60,1),(-60,60,1)],SEA,edge=False)
    place(-37,66,.9);goose(0,0,1.0,shadow=0,neck=((8,-33),(4,-45),(0,-56)),hd=(3,-62,0));off()
    shape([(70,60),(20,58),(-8,38),(-22,8),(-20,-22),(-2,-42),(22,-44),(44,-28),(62,-6),(80,10)],GR,2.2);shape([(-12,-16),(-2,-33),(16,-37),(29,-27),(27,-10),(8,2),(-8,-2)],'#D5D5D2',1.7)
    for q in(0,7,14):line([(16+q,20+q*.6),(26+q,12+q*.6),(37+q,14+q*.6)],1.2,GR2)
def s5(f):
    """same wide picture: relief, and a very proud man"""
    t=f-276;cam(*W0);B(1);wide(f);B(2);water(516,f);B(3);pier(516,0,1,0)
    kx=float(kf(f,(300,110),(322,140),io));run=300<f<322
    B(5);girl(40,DECK,.68,'laugh' if f>296 else 'blank',p=(4,1));goose(76,DECK,.56)
    e=lk('scared',p=(5,2)) if f<284 else dict(lid=((.1,-.1),(.1,.1)),p=(4,3),m='o',sweat=1) if f<298 else lk('happy')
    B(6);kid(kx,DECK,e,ph=(f-300)/9 if run else None,near=((-10,-47),(-19,-38),(-19,-29)) if f<298 else ((-10,-47),(-22,-56),(-27,-68)),lean=.0)
    # camera comes down, photo slides out, he shows it
    cy=float(kf(f,(278,-112),(286,-84),io));cx=float(kf(f,(278,-30),(286,-26)));o=float(kf(f,(290,0),(302,15),lin)) if f<306 else 0
    if f<306:man(302,DECK,1,(-14,0),(13,0),L=((-10,-88),(-24,-70-(cy+112)*-.0),(cx-4,cy+9)),R=((12,-88),(18,-72),(cx+12,cy+4)),cam_=(cx,cy,0),eyes='dot' if f<296 else 'shut',mouth='smile',out=o)
    else:
        u=float(kf(f,(306,0),(314,1),eo));L=((-10,-88),(-26-8*u,-80-8*u),(-32-22*u,-78-20*u));man(302,DECK,1,(-14,0),(13,0),L=L,R=((12,-88),(22,-74),(10,-62)),cam_=(12,-66,0),thumb=0,eyes='shut',mouth='smile',hd=(0,-1.5*abs(math.sin(f/4)),-4))
        place(302+L[2][0]-3,DECK+L[2][1]-8,.17);rot(0,0,-8);shape([(-58,-62,1),(58,-62,1),(58,78,1),(-58,78,1)],WH,1.2);shape([(-50,-54,1),(50,-54,1),(50,46,1),(-50,46,1)],'#C9CBC6',1);off();off()
def ghand(x,y,s,flip=1,col=GR,cuff=None):
    place(x,y,s,0,flip);tube([(90,150),(66,96),(36,54)],26,19,col,1.8)
    if cuff:tube([(120,200),(84,128)],36,32,cuff,1.8)
    shape([(16,56),(8,30),(18,8),(40,6),(58,28),(54,60),(34,70)],col,1.8);off()
def s6(f):
    """insert: the picture develops"""
    t=f-326;cam(1,180,320);z=float(kf(f,(326,1.95),(379,2.05)));y=300+.8*math.sin(f/7)
    for q in(1,0):
        B(2);place(180,y,z);
        if q:tube([(104,190),(76,124),(46,62)],15,12,GR,1.6)
        off()
        if q:B(4);photo(180,y,z,-3,thumb_picture,float(kf(f,(344,0),(360,1),io)))
    B(6);place(180,y,z);rot(0,0,-3);shape([(64,96),(47,84),(35,66),(37,57),(46,58),(56,68),(70,80)],GR,1.6);off();off()
KID7,GIRL7=196,150
def s7(f):
    """back to him"""
    cam(1.32,252,356);B(1);wide(f);B(2);water(516,f);B(3);pier(516,0,1,0)
    fall=f>=430
    B(5);goose(120,DECK,.56,hd=(17.5,-60,-4));
    girl(GIRL7,DECK,.68,'blank' if f<436 else 'scream',arms=1 if f<436 else 2,p=(1,5) if f<404 else (4.4,1))
    # boy: stares at the picture, then slowly at him, then takes the camera
    if f<394:e=lk('down');hd=(0,0,3)
    elif f<406:e=lk('sus');hd=(0,0,0)
    elif f<434:e=lk('angry');hd=(0,0,0)
    else:e=lk('shocked',p=(4.6,-1),pr=1.1);hd=(0,0,0)
    has=f>=418;reach=float(kf(f,(410,0),(415,1),(422,0)))
    kx=KID7+float(kf(f,(408,0),(415,20),(424,0)))
    def ph_():
        if not has:rot(25,-34,6);place(0,0,.2);shape([(-58,-62,1),(58,-62,1),(58,78,1),(-58,78,1)],WH,1.3);shape([(-50,-54,1),(50,-54,1),(50,46,1),(-50,46,1)],GR,1.1);off();off()
    far=((13,-48),(20+14*reach,-42-8*reach),(25+30*reach,-31-18*reach)) if not has else ((13,-48),(24,-46),(24,-60))
    camy=float(kf(f,(424,-50),(431,-66)))
    def front():
        ph_()
        if has:
            rot(26+30*reach,camy+4,0,-1);camera(0,0,1.25,0,0,0);off()
    B(6);kid(kx,DECK,e,hd=hd,far=far,near=((-10,-47),(-18,-38),(18+20*reach,-32)) if not has else ((-10,-47),(-8,-36),(16+20*reach,camy+12)),front=front)
    # the photographer
    B(9)
    if f<430:
        tu=404<=f<412;st=float(kf(f,(424,0),(430,1),io))
        if f<400:R=((12,-88),(22,-74),(14,-60));ey,m='shut','smile'
        elif f<404:R=((12,-88),(26,-84),(24,-100));ey,m='dot','smile'
        elif f<412:R=((12,-88),(27,-86),(25,-106));ey,m='side','smile'
        else:R=((12,-88),(24,-72),(12,-58));ey,m='side','wave'
        cam_=(-22,-74,0) if not has else None
        if has:L=((-10,-88),(-22,-72),(-10,-60))
        else:L=((-10,-88),(-24,-74),(-27,-66))
        man(302+st*9,DECK,1,(-13-st*4,0),(13+st*16,12*math.sin(math.pi*min(1,st))),L=L,R=R,cam_=cam_,thumb=0,eyes=ey,mouth=m,tu=tu,lean=st*7)
    elif f<444:
        u=f-430;w_=math.sin(f*1.9)*16;man(311,DECK,1,(-17,0),(29,-5),L=((-10,-88),(-34,-96+w_*.5),(-44,-112+w_)),R=((12,-88),(36,-96-w_*.5),(46,-112-w_)),cam_=None,eyes='wide',mouth='o',lean=8+u*.7)
    else:
        u=f-444;falling(326+u*1.6,DECK-60+u*u*.95,20+u*9)
    if f>=450:flash(1)
def falling(x,y,deg,s=1,hat=1,shadow=0):
    """splayed in mid-air, centred on the belly"""
    place(x,y,s);rot(0,0,deg);off();off()
    rot(x,y,deg);place(0,0,s);T_=66
    man(0,T_,1,(-34,18),(36,24),L=((-10,-88),(-32,-98),(-46,-118)),R=((12,-88),(34,-100),(50,-116)),cam_=None,eyes='wide',mouth='o',hat=0,shadow=0)
    off();off()
    if hat:rot(x+44*s,y-74*s,24);place(0,0,s);shape([(-15,0,1),(-12,-14),(0,-17),(12,-14),(15,0,1)],WH,1.4);shape([(-24,4),(-15,-2,1),(15,-2,1),(23,4),(0,2)],WH,1.4);shape([(-14.6,-2,1),(14.6,-2,1),(14,-6,1),(-14,-6,1)],RED,edge=False);off();off()
def fall_picture():
    shape([(-60,-60,1),(60,-60,1),(60,60,1),(-60,60,1)],'#DFF0EC',edge=False);shape([(-60,22,1),(60,22,1),(60,60,1),(-60,60,1)],SEA,edge=False);line([(-60,22),(60,22)],1,DEEP,taper=None)
    for a,b,l in((-44,32,20),(8,38,24),(-20,43,18),(26,29,16)):line([(a,b),(a+l*.4,b-1.5),(a+l,b)],1.3,SEA2)
    place(-34,22,.62);shape([(-22,0,1),(-10,-9),(8,-9),(22,0,1)],PAPER,1.1);shape([(-8,-8,1),(-5,-50,1),(5,-50,1),(8,-8,1)],WH,1.3);shape([(-6.9,-22,1),(6.9,-22,1),(7.6,-14,1),(-7.6,-14,1)],RED,edge=False);shape([(-5.8,-40,1),(5.8,-40,1),(6.4,-31,1),(-6.4,-31,1)],RED,edge=False);shape([(-7,-50,1),(0,-60,1),(7,-50,1)],RED,1.2);off()
    gull(-8,-40,.7,2);gull(6,-46,.5,1)
    falling(12,2,22,.5)
def s8(f):
    """insert: at last, the perfect photo"""
    cam(1,180,320);z=float(kf(f,(462,1.95),(501,2.06)));y=300;sh=0
    if 474<=f<484:sh=3*math.exp(-(f-474)/3)*(-1)**(f)
    B(4);photo(180,y+sh,z,2.5,fall_picture,float(kf(f,(456,.0),(469,1),io)))
    for q in(-1,1):
        B(6+q);place(180,y+sh,z,0,q);tube([(100,170),(84,122),(64,74)],15,12,OR,1.7);shape([(70,76),(56,72),(44,58),(46,48),(56,49),(64,56),(76,60)],PAPER,1.7);off()
    if f>=474:                                                           # spray from the splash falls past
        g=np.random.default_rng(3);u=f-474
        for i in range(26):
            x=g.uniform(0,360);v=g.uniform(7,13);d=g.uniform(0,9);yy=-20+v*max(0,u-d)*1.6
            if u>d:shape([(x,yy-8,1),(x+3.4,yy),(x,yy+4),(x-3.4,yy)],SEA,1)
    if f<460:flash((.8,.6,.4,.25,.14,.07,.03)[f-453])
def s9(f):
    """same wide picture, one man fewer"""
    cam(*W0);B(1);wide(f);B(2);water(516,f)
    X=290;up=float(kf(f,(512,0),(518,1),eo));u=f-502
    if up>0:
        yb=562;y=yb-46*up;tube([(X-14,yb+6),(X-15,(yb+y)/2+4),(X-14,y+6)],7,6,GR,1.5);thumbup(X-14,y-2,1.5)
    B(8);hx,hy=X+30,540+1.4*math.sin(f/3);place(hx,hy,.95);shape([(-15,0,1),(-12,-14),(0,-17),(12,-14),(15,0,1)],WH,1.4);shape([(-14.6,-2,1),(14.6,-2,1),(14,-6,1),(-14,-6,1)],RED,edge=False);shape([(-24,3),(-15,-1,1),(15,-1,1),(23,3),(0,2)],WH,1.4);off()
    for k in range(2):
        r=(u*1.5+k*14)%30;line([(X-14-r,566),(X-14,569+r*.16),(X-14+r,566)],1.8,SEA2,wob=.1)
    line([(X-32,564),(X-14,566.5),(X+6,564)],3,SEA,taper=None)
    B(3);pier(516,0,1,.3 if f%24<4 else 0)
    B(5);goose(120,DECK,.56,hd=(17.5,-60,-8));b=1.6*abs(math.sin(f/3.4));girl(150,DECK-b,.68,'laugh',arms=1)
    def ph():rot(25,-40,4);place(0,0,.24);shape([(-58,-62,1),(58,-62,1),(58,78,1),(-58,78,1)],WH,1.3);shape([(-50,-54,1),(50,-54,1),(50,46,1),(-50,46,1)],SEA,1.1);shape([(-14,-26),(10,-30),(22,0),(0,14),(-20,2)],VIO,.9);off();off()
    B(6);kid(196,DECK,lk('happy'),far=((13,-48),(22,-42),(27,-36)),near=((-10,-47),(-16,-36),(12,-32)),front=ph,hop=b)
SHOTS=[(0,s1),(128,s2),(164,s2b),(196,s3),(248,s4),(276,s5),(326,s6),(380,s7),(453,s8),(502,s9)]
def draw(f):
    a,fn=[s for s in SHOTS if s[0]<=f][-1];start(1);LW[0]=1;fn(f);save(f'{OUT}/{f:04d}.png',SIZE)
OUT=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else '.';SIZE=(1080,1920) if K>=5 else (360,640)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True);a,b,st=(list(map(int,sys.argv[2:]))+[0,END,1][len(sys.argv)-2:])[:3]
    with ProcessPoolExecutor(4) as e:list(e.map(draw,range(a,b,st),chunksize=2))
