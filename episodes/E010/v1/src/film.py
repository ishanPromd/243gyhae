"""The Wave. 490 frames, 24 fps, 1080x1920. Uses the approved cast drawings (E002/v9/src and series/cast/src).
K=2|6 REPO=/path/to/repo python film.py OUTDIR [first last step | f1,f2,f3]"""
import os,sys,time
REPO=os.environ['REPO'];CWD0=os.getcwd();ME=dict(__file__=REPO+'/episodes/E002/v9/src/anim.py')
__file__=ME['__file__'];_a=open(__file__).read();exec(_a[:_a.index('# ---- timing helpers')])
PEN=.78;SOFT[0]=0
EL_ID.update(car=8,gray=9,bag=10,win=11)
BLUE,BLUE2,REDB,REDB2='#3E6FD6','#2C51A3','#DB3F3A','#A62B2C';GLASS='#DDEBEA';END=490
kf=lambda f,*k:float(np.interp(f,[a for a,_ in k],[b for _,b in k]))
def ek(f,*k):                                              # keys with soft ends
    for (a,x),(b,y) in zip(k,k[1:]):
        if f<=a:return x
        if f<b:t=(f-a)/(b-a);t=t*t*(3-2*t);return x+(y-x)*t
    return k[-1][1]
def spring(t,amp=1,per=7,dec=5):return amp*math.cos(t/per*2*math.pi)*math.exp(-t/dec) if t>=0 else 0
P3=lambda a,b,t:[(p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t) for p,q in zip(a,b)]
def clipP(P):
    Q=curve(P,True);c.save();c.move_to(*Q[0]);[c.line_to(*q) for q in Q];c.close_path();c.clip()
# ------------------------------------------------------------ things
def pack(x,y,s=1,deg=0,open_=0,sand=1,flip=1):
    """the boy's backpack; the tag has his face"""
    place(x,y,s,0,flip);rot(0,0,deg)
    line([(-9,-31),(-6,-38),(4,-38),(8,-31)],2.4)
    if sand and open_:sandwich(3,-35,-74)
    shape([(-14,-3),(-15,-22),(-9,-33),(9,-33),(15,-22),(14,-3),(6,0),(-7,0)],REDB,1.6)
    if open_:shape([(-11,-31),(0,-35),(12,-31),(8,-27),(-7,-27)],'#4A1B1E',1.2)
    shape([(-10,-3,1),(-10,-14),(10,-14),(10,-3,1),(0,-1.5)],REDB2,1.3);line([(-8,-11),(8,-11)],1);line([(-12,-22),(0,-20),(12,-22)],1.1)
    # his two hair spikes and big eyes on the pocket: whose bag it is
    shape([(-6,-15),(-7.5,-21),(-3,-26),(-1,-29.5),(.5,-26.5),(3,-28.5),(3,-25.5),(7,-21),(6,-15),(0,-13)],PAPER,1.1);shape([(-5,-20),(-2.6,-23.4),(-.6,-20),(-2.6,-17)],WH,.9);shape([(0,-20),(2.8,-24),(5.4,-20),(2.8,-16.6)],WH,.9);dot(-3.2,-19.8,.7);dot(2,-19.8,.7)
    off();off()
def bench(x,y,s=1):
    place(x,y,s);ell(0,1,44,5,SH)
    for a in(-30,30):line([(a,-14),(a+1,0)],2)
    shape([(-40,-18,1),(40,-18,1),(42,-13,1),(-42,-13,1)],'#CFA27C',1.4);shape([(-38,-40,1),(38,-40,1),(38,-34,1),(-38,-34,1)],'#CFA27C',1.3)
    for a in(-28,28):line([(a,-34),(a,-18)],1.6)
    off()
def hatman(x,y,flip=-1,w=None,umb=1,chew=0,hop=0,bagarm=None,bs=1.1):
    """w: position of the raised hand relative to him (local units), None = arm down"""
    y0=y;y-=hop;s=.78+(y-404)*.0016
    if hop:ell(x,y0,26*s,6*s,SH)
    place(x,y,s,0,flip)
    if w:
        hx,hy,hd=w;B('hand',3);place(hx,hy-3,1.35);palm(0,0,hd);off();tube([(10,-100),(34,-106),((34+hx)/2+5,(-106+hy)/2+2),(hx,hy+5)],7,6.4,CO)
    off();B('man',0);man(x,y,flip,umb=umb,chew=chew)
    if bagarm:
        place(x,y,s,0,flip);bx,by=bagarm;ty=by+42-37*bs;tube([(-10,-100),((bx-10)/2+2,(ty-100)/2+20),(bx+3,ty+4)],7,6,CO);pack(bx,by+42,bs,-6,flip=flip);fist(bx-2,ty);off()
def graym(x,y,s,hand=None,flip=1,eyes=None,cloth=None):
    """grey passer-by with one arm"""
    B('gray',0);place(x,y,s,0,flip)
    g=GD;e='#454545'
    for a in(-3,3):shape([(a-1.6,-5,1),(a+1.6,-5,1),(a+1.8,0,1),(a-4,0,1),(a-3.4,-2)],g,.8,e)
    shape([(-4,-30,1),(-7,-17),(-9,-4,1),(0,-2.5),(9,-4,1),(7.5,-16),(4,-30,1)],g,1,e)
    shape([(.5+u,-37+v) for u,v in((-8,.5),(-6.2,-6.5),(0,-9.2),(6.3,-6.4),(8,.8),(5.2,7),(0,8.6),(-5.4,6.8))],g,1,e)
    shape([(-8.5,-43,1),(-7.5,-47),(0,-49),(7.5,-47),(9,-43,1),(13,-42),(-9,-41)],'#4E4E50',1,e)
    if eyes:
        for a in(-2.6,3.4):shape([(a-1.9,-37),(a,-40),(a+1.9,-37),(a,-34.4)],WH,.6);dot(a+eyes[0],-37+eyes[1],.55)
    if hand:
        hx,hy=hand
        if cloth:shape([(hx-4,hy-4),(hx+4,hy-5),(hx+5,hy+3),(hx+2,hy+6),(hx-4,hy+4)],cloth,.8)
        tube([(4.5,-26),((4.5+hx)/2+2.5,(-26+hy)/2+2.5),(hx,hy+2)],2.4,2,g,1);shape([(hx-2.8,hy+1),(hx-2.6,hy-3),(hx,hy-4.4),(hx+2.8,hy-2.6),(hx+2.6,hy+1.6),(hx,hy+2.6)],g,.9,e)
    off()
def taxi(x0,bob=0,door=0,boy_in=None,driver=(0,0),tilt=0,lines=0,y0=366,sad=0):
    """side view, nose to the left. door 0..1 = back door open"""
    B('car',0);place(x0,y0);ell(108,2,112,7,SH);off()
    rot(x0,y0,0);
    for a in(44,172):ell(a,-15,15,15,INK);ell(a,-15,7,7,'#C9CCCB')
    off();rot(x0,y0+bob,tilt);w=1.6
    shape([(1,-20),(3,-42),(20,-49),(50,-54),(74,-92),(90,-98),(140,-98),(156,-92),(180,-57),(208,-52),(215,-36),(213,-16,1),(188,-15,1),(186,-26),(172,-33),(158,-26),(156,-15,1),(60,-15,1),(58,-26),(44,-33),(30,-26),(28,-15,1),(4,-15,1)],BLUE,w)
    W1=[(57,-56,1),(77,-88,1),(104,-91,1),(104,-56,1)];W2=[(112,-56,1),(112,-91,1),(141,-90,1),(169,-56,1)]
    for q in(W1,W2):shape(q,GLASS,1.4)
    clipP([(a+(.8 if a<80 else 0),b,1) for a,b,_ in W1]);place(86,-50,1.02);shape([(-4,-18,1),(-10,-6),(-12,6,1),(14,6,1),(9,-8),(4,-18,1)],GD,1.1,'#454545');shape([(-8,-24),(-6,-32),(0,-34),(6,-32),(8,-24),(5,-17),(0,-16),(-6,-17)],GD,1.1,'#454545');shape([(-13,-29),(-8,-32),(-7,-37),(7,-37),(8,-31),(-6,-29)],'#39414F',1)
    [(shape([(a-1.7,-25),(a,-27.6),(a+1.7,-25),(a,-22.6)],WH,.6),dot(a+driver[0]*.55,-25+driver[1]*.8,.6)) for a in(-3.4,1.6)];off();c.restore();shape(W1,None,1.4)
    if door==0:
        if boy_in:clipP([(a,b,1) for a,b,_ in W2]);boy_in();c.restore();shape(W2,None,1.4)
        line([(110,-93),(109,-40),(110,-17)],1.2);line([(170,-56),(160,-44),(156,-30)],1.2);line([(114,-49),(121,-49)],1.8)
    line([(106,-54),(107,-17)],1.2);line([(62,-49),(69,-49)],1.8)
    # white band with dark squares
    shape([(4,-39,1),(212,-39,1),(213,-31,1),(3,-31,1)],'#F6F3EA',1)
    for i in range(26):
        a=7+i*8;b=-38.6 if i%2 else -35;shape([(a,b,1),(a+4,b,1),(a+4,b+3.6,1),(a,b+3.6,1)],INK,edge=False)
    if door:
        shape([(110,-92,1),(142,-91,1),(158,-70,1),(158,-18,1),(110,-18,1)],'#20283A',1.4);shape([(116,-34),(152,-34),(156,-19,1),(114,-19,1)],'#5A6B93',1.1)
        if boy_in:clipP([(110,-92,1),(142,-91,1),(158,-70,1),(158,-18,1),(110,-18,1)]);boy_in();c.restore()
        d=26*door;shape([(158,-88,1),(158+d,-80,1),(158+d,-4,1),(158,-15,1)],BLUE2,1.5);shape([(161,-83,1),(158+d*.86,-76,1),(158+d*.86,-48,1),(161,-51,1)],GLASS,1.1)
    shape([(2,-46),(8,-50),(13,-46),(8,-42)],'#FFF6CF',1.2);shape([(209,-50),(214,-46),(212,-41),(208,-44)],REDB,1.1)
    shape([(100,-98,1),(104,-112,1),(132,-112,1),(136,-98,1)],'#FFFFFF',1.4)
    for i,p in enumerate(([(0,0),(5,0)],[(2.5,0),(2.5,7)],[(7,7),(9,0),(11,7)],[(8,4.6),(10,4.6)],[(13,0),(17,7)],[(17,0),(13,7)],[(20,0),(20,7)])):line([(107.5+a,-109+b) for a,b in p],1.5,taper=None,wob=.04)
    if lines:
        for a,b,l in((222,-88,40),(226,-60,64),(222,-36,34),(228,-16,52)):line([(a,b),(a+l*lines,b)],1.5)
    off()
def shop(clean=0,close=0):
    """shop window at the right edge. clean 0..1 = wiped part"""
    B('win',0);HAIR[0]=1
    shape([(318,196,1),(364,176,1),(364,470,1),(318,430,1)],PAPER,1.2);shape([(326,238,1),(364,226,1),(364,404,1),(326,388,1)],'#E6ECE4',1.2)
    line([(334,300),(346,258)],1);line([(340,312),(350,276)],1);HAIR[0]=0
    shape([(306,214,1),(364,186,1),(364,206,1),(306,232,1)],'#F0A9B4',1.3)
    for a in(318,336,352):line([(a,208-(a-306)*.47+2),(a,226-(a-306)*.45)],1.1)
def street(taxi_=None,goose_far=0):
    """locked wide. far pavement y 292, road 300-378, near pavement below"""
    B('ground',0);HAIR[0]=1;G='#A3A39C'
    for P in([(196,254),(196,214),(214,214),(214,254)],[(214,254),(214,190),(240,190),(240,254)],[(240,254),(240,226),(262,226),(262,254)],[(22,254),(22,224),(48,224),(48,254)]):shape([(a,b,1) for a,b in P],G,edge=False)
    line([(0,255),(120,254),(200,255)],1);line([(262,255),(318,254)],1)
    line([(0,299),(150,298),(300,299),(360,298)],1.2);line([(0,304),(120,303)],1);line([(190,304),(330,303)],1)
    line([(0,380),(130,381),(318,379)],1.3);line([(0,386),(90,387)],1);line([(150,387),(300,385)],1)
    HAIR[0]=0
    for a in(-6,84,174,264):shape([(a,336,1),(a+44,336,1),(a+42,341,1),(a-3,341,1)],'#FCFBF2',edge=False)
    HAIR[0]=1
    # small tree and lamp, open lines
    line([(278,292),(279,250),(277,226)],1.3);line([(262,226),(256,208),(268,192),(284,188),(300,198),(300,216),(288,228),(270,228)],1.1);line([(272,206),(280,204)],.9);line([(284,214),(290,212)],.9)
    for x,y in((60,470),(250,520),(120,566)):line([(x-8,y),(x-2,y-.6)],1);line([(x,y),(x+2,y-4),(x+4,y-.5),(x+6,y-3),(x+7,y)],1)
    HAIR[0]=0
HX_,HY_=74,292;BX,BY=206,448;GX,GY=140,462
def bagbench(open_=0,sand=1,bag=1):
    B('bag',1);bench(134,294,.82)
    if bag:B('bag',0);pack(128,280,.86,0,open_,sand)
def whand(f,a=17,per=8,cx=56,cy=-166):
    t=math.sin(f/per*2*math.pi);return (cx+t*a,cy+abs(t)*7,-62+t*30)
EYE=lambda **k:dict(dict(s=(1.08,1.08),p=(-4,-1.5),pr=1.1),**k)
UPN=lambda t:[(-10,-48),(-27+t*2,-58),(-31+t*9,-83+abs(t)*4)]     # near arm waving
UPF=lambda t:[(13,-48),(29,-58),(31+t*9,-83+abs(t)*4)]
def cleaner(f,x=300,y=466,s=1.75,cloth='#F3F1E6',bucket=1):
    t=math.sin(f/10*2*math.pi)
    if bucket:B('win',3);place(x-24,y+3,1);ell(0,0,12,3,SH);shape([(-8,-15,1),(8,-15,1),(6,0,1),(-6,0,1)],'#8FB6C9',1.3);line([(-8,-15),(0,-25),(8,-15)],1);[ell(a,b,r,r,WH) for a,b,r in((-4,-16,3.4),(2,-17,4),(6,-15,2.6))];off()
    ell(x+2,y+1,19,4.5,SH);graym(x,y,s,hand=(11+t*4,-42-abs(t)*2),cloth=cloth)
def wideset(f,bag=1,man_=None,goose=1,clean=1,open_=0):
    street();shop();bagbench(open_,bag=bag)
    if man_:man_()
# ------------------------------------------------------------ shots
def s1(f):                                                 # somebody waves at him
    g=f//2*2;cam(1.06,180,336);wideset(f,man_=lambda:hatman(HX_,HY_,w=whand(g),hop=3*abs(math.sin(g/8*math.pi))))
    if g<30:
        B('fx',0)
        for a,b,p,q in((108,186,118,178),(112,200,125,198),(92,176,95,164)):line([(a,b),(p,q)],1.4)
    cleaner(g);B('goose',0);goose2(GX,GY)
    B('lead',0)
    if g<10:boy(BX,BY,dict(p=(3,1),m='flat'),flip=1)
    elif g<14:boy(BX,BY,EYE(p=(-4.5,-3),hair=6,m='o',s=(1.25,1.25),ticks=1),lift=0)
    else:
        t=math.sin((g-14)/8*2*math.pi);boy(BX,BY,EYE(m='smile'),near=UPN(t),nh=-65+t*25,lift=5*abs(math.sin((g-14)/8*math.pi)) if g>16 else 0,tr=0)
def s2(f):                                                 # overjoyed, low angle, blank paper
    g=f//2*2-44;t=math.sin(g/8*2*math.pi);u=math.sin(g/8*2*math.pi+1.4);cam(2.75,196,352);B('lead',0)
    boy(196,398,dict(low=(.38,0),pr=1.5,p=(-3.5,-3),m='smile',hair=4),near=UPN(t),nh=-65+t*25,far=UPF(u),fh=-60+u*24,lift=9*abs(math.sin(g/8*math.pi)),lean=.03*t)
    B('fx',1)
    for i,(a,b,p,q) in enumerate(((146,300,138,292),(148,318,137,317),(250,296,259,288),(251,316,262,315))):
        if (g//2+i)%2:line([(a,b),(p,q)],1.3)
def s3(f):                                                 # there is somebody behind him
    k=f-76;g=k//2*2;cam(1.82,214,350)
    t=math.sin(f//2*2/10*2*math.pi);ell(262,398,24,5.5,SH);graym(258,396,2.0,hand=(11+t*4,-43-abs(t)*2))
    B('lead',0);x,y=168,412
    if k<14:
        q=math.sin((g+32)/8*2*math.pi);boy(x,y,dict(low=(.35,0),pr=1.5,p=(-3.4,-2.5),m='smile'),near=UPN(q),nh=-65+q*25)
    elif k<20:boy(x,y,dict(low=(.2,0),pr=1.3,p=(4.6,0),m='smile'),near=UPN(.2),nh=-62)
    elif k<24:boy(x,y,EYE(p=(-1,0),m='flat',shut=1),near=UPN(.2),nh=-62)
    elif k<34:boy(x,y,EYE(s=(1.18,1.2),p=(-4.6,-1),pr=.95,m='flat',hair=3),flip=-1,far=UPF(0),fh=-62)
    else:boy(x,y,EYE(s=(1.28,1.32),p=(-4.8,-1),pr=.75,m='o',hair=6),flip=-1,far=UPF(0),fh=-62)
def s4(f):                                                 # burning with shame: painted
    global PAPER
    k=f-118;cx,cy=180,318;r,th=polar(cx,cy)
    puls=1+.12*math.exp(-(k%11)/3)
    d=np.clip(1-r/(330*puls),0,1);bg=np.ones((960,540,3))*HX('#0A0506')+(d**1.7)[...,None]*(HX('#D8331F')*.9)+(np.clip(1-r/170,0,1)**2)[...,None]*np.array((.28,.22,.05))
    st=angn(th,4,60,1.5);bg*=(1-.55*st*np.clip((r-110)/200,0,1))[...,None]
    n=blur(np.random.default_rng(3+k//3).uniform(0,1,(960,540)),5);bg+=((n-.5)*.9*np.clip(d+.15,0,1))[...,None]*np.array((1,.35,.2));put(bg)
    T[:]=[lambda x,y:(x,y)];bristles(cx,cy,250,470,120,8+k//3,'#050303',9,ax=.8,ay=1.35)
    PAPER='#E5533C';z=5.0+k*.018;sh=((k*5)%3-1)*.35 if k>4 else 0;cam(z,192+sh,340);B('lead',0)
    boy(188,412,dict(s=(1.42,1.45),p=(-2,0),pr=.7,m='wave',hair=8,sweat=0),near=[(-10,-46),(-17,-36),(-21,-31)],far=UPF(0),fh=-62)
    PAPER='#EFEFD8'
    B('fx',4)                                               # hatching painted over the cheeks, steam from the head
    for i in range(9):
        a=171+i*1.6;line([(a,345+i%3),(a-2.4,351+i%2)],.75,'#8E1D14')
    for i in range(3):
        u=((k+i*7)%21)/21;x=176+i*13;y=302-u*34;line([(x,y),(x+4,y-6),(x-2,y-13),(x+4,y-20)],2.6*(1-u)+.4,'#FFE7D2')
    for i in range(3):
        u=((k*1.3+i*8)%24)/24;shape([(207+i*3,318+u*44,1),(209.6+i*3,324+u*44),(207+i*3,327+u*44),(204.4+i*3,324+u*44)],'#BFE2EE',.8)
def s5(f):                                                 # hiding it, the goose watches
    k=f-140;g=k//2*2;cam(2.0,172,352);B('goose',0);hd=(17.5,-60,0);nk=((11,-33),(12.5,-45),(14,-54))
    if k>58:hd=(20,-60,13);nk=((11,-33),(13,-45),(16,-54))
    EYX[0]=1.5 if k>10 else 0;goose2(122,416,.98,neck=nk,hd=hd);EYX[0]=0
    B('lead',0);x,y=212,408
    if g<14:boy(x,y,EYE(s=(1.15,1.15),p=(-4.8,2),pr=.8,m='tight',sweat=1),far=UPF(0),fh=-62)
    elif g<38:                                             # head scratch
        t=math.sin(g/4*2*math.pi)*1.6;boy(x,y,dict(lid=((-.1,.02),(-.1,-.02)),p=(-1 if g<26 else -5,-3 if g<26 else 1.5),m='tight',sweat=1),far=[(13,-48),(31,-59),(37,-78),(33,-94),(24+t,-100)],fh=None);B('hand',1);place(x,y);fist(20.5+t,-99);off()
        if g%4:B('fx',2);line([(x+20,y-108),(x+24,y-113)],1.2);line([(x+9,y-110),(x+9,y-116)],1.2)
    elif g<60:                                             # a yawn: both arms grow
        u=ek(g,(38,0),(46,1));boy(x,y,dict(shut=1,m='scream',stretch=9*u),near=P3([(-10,-48),(-23,-54),(-27,-64),(-28,-72)],[(-10,-48),(-30,-66),(-29,-92),(-27.5,-102)],u),nh='fist',far=P3([(13,-48),(26,-54),(30,-66),(30.5,-75)],[(13,-48),(31,-68),(29,-95),(27.5,-105)],u),fh='fist',lean=-.05*u,lift=0)
    else:                                                  # one arm stays straight up
        u=ek(g,(60,0),(64,1));boy(x,y,dict(low=(.4,0),p=(-4.6,1),pr=1.2,m='tight',sweat=k>66),far=P3([(13,-48),(31,-68),(29,-95),(27.5,-105)],[(13,-48),(25,-72),(24,-104),(22.6,-113)],u),fh=-72)
ARMUP=dict(far=[(13,-48),(25,-72),(24,-104),(22.6,-113)],fh=-72)
def s6(f):                                                 # SCREECH
    k=f-214;cam(1.06,180,336);run=k>=8
    x0=kf(k,(8,420),(10,190),(12,60),(14,38),(16,46),(18,44));door=ek(k,(32,0),(36,1))
    street();shop();bagbench();hatman(HX_,HY_,w=whand(f//2*2),hop=2*abs(math.sin(f//2*2/8*math.pi)))
    if run:taxi(x0,bob=spring(k-13,3.2),tilt=spring(k-13,1.6) if k>12 else -1.2,lines=1 if k<13 else 0,door=door,driver=(1.6 if k>38 else 0,0))
    if 9<k<34:
        B('fx',5);q=(k-9)
        for a in(100,228):
            for i in range(3):r=3+q*.7+i*2;x=a+20+i*9+q*1.6;y=362-i*4-q*.5;shape([(x-r,y),(x,y-r),(x+r,y),(x,y+r*.8)],'#D9D8C4',.9,'#8B8A7C') if q<13 else None
        if k<30:line([(x0+190,368),(x0+250,369),(x0+320,368)],2.2,'#77766C')
    cleaner(f//2*2);B('goose',0);goose2(GX,GY,neck=((11,-33),(12.5,-45),(14,-54)),hd=(17.5,-60,0))
    B('lead',0);wind=k>=10 and k<18
    e=dict(low=(.4,0),p=(-4,1),pr=1.2,m='tight',sweat=1) if k<9 else dict(s=(1.35,1.4),pr=.7,p=(-2,-2),m='o' if k<30 else 'flat',hair=8 if wind else 2,ticks=k<26)
    boy(BX,BY,e,lean=.13 if wind else 0,**ARMUP)
def s7a(f):                                                # the driver waits
    k=f-256;cam(4.3,128,304);taxi(44,driver=(1.7,1.2 if k>7 else 0))
def s7b(f):                                                # the goose waits
    cam(4.6,143,420);B('goose',0);EYX[0]=1.4;goose2(GX,GY);EYX[0]=0
def s7c(f):                                                # no way out
    k=f-278;cam(3.6,206,372);B('lead',0);p=(-5,-1) if k<6 else (4.6,1) if k<12 else (-4.8,2.5) if k<17 else (-4.4,-1)
    m='flat' if k<17 else 'teeth';boy(BX,BY,EYE(s=(1.2,1.22),p=p,pr=.85,m=m,sweat=1),**ARMUP)
def s8(f):                                                 # he gets in
    k=f-302;cam(1.45,176,352);street();shop();hatman(HX_,HY_,w=whand(f//2*2))
    inside=k>=16;x=ek(k,(0,206),(14,184));st=(k//3)%2
    def bi():
        rot(0,0,0);B('lead',0);place(134,-4,.8);torso();head(dict(s=(1.1,1.1),p=(-4,2),pr=.9,m='flat'),0,4);off();off()
    if k<26:taxi(44,door=1 if k<24 else .4,boy_in=bi if inside else None,driver=(1.6,0),bob=1.8*(1 if 16<=k<20 else 0))
    else:taxi(44,boy_in=lambda:binwin(),bob=spring(k-26,2.4,6,4))
    cleaner(f//2*2);B('goose',0);goose2(GX,GY,neck=((11,-33),(12.5,-45),(14,-54)) )
    if not inside:B('lead',0);boy(x,448-k*2.6,dict(lid=((.12,-.14),(.12,.14)),p=(-2.5,4),m='tight'),lift=3*st,tr=0,near=[(-10,-47),(-15,-37),(-18,-28)],lean=.06)
def binwin(e=None,dx=0):
    B('lead',0);place(138+dx,-16,.78);torso();head(e or dict(lid=((.12,-.14),(.12,.14)),p=(-2.5,4),m='down'));off()
def s9(f):                                                 # the taxi goes; the man is still there
    k=f-334;cam(1.06,180,336);x0=44-ek(k,(4,0),(10,14))-max(0,k-10)**1.75*1.7
    run=k>=14;street();shop();bagbench(bag=not run)
    if run:hatman(HX_,HY_,w=None,umb=0,bs=1.25,bagarm=(-50,-140-8*abs(math.sin((k//2*2)/8*math.pi*2))),hop=5*abs(math.sin((k//2*2)/6*math.pi)))
    else:hatman(HX_,HY_,w=whand(f//2*2))
    if x0>-240:taxi(x0,boy_in=binwin,tilt=1.4 if 6<k<20 else 0,lines=.6 if k>14 else 0)
    B('fx',6)
    for i in range(3):
        q=k-8-i*4
        if 0<q<14:r=4+q*.6;x=250-i*24;y=356-q*.8;shape([(x-r,y),(x,y-r*.8),(x+r,y),(x,y+r*.7)],'#D9D8C4',.9,'#8B8A7C')
    cleaner(f//2*2);B('goose',0);st=(k//3)%2*2-1 if k>16 else 0;goose2(GX-max(0,k-16)*.5,GY-max(0,k-16)*2.2,walk=st*.6)
def s10(f):                                                # he was only cleaning
    k=f-364;g=k//2*2;cam(2.5,252,372);B('win',0)
    X0,X1=214,344;shape([(X0-10,214,1),(X1+30,214,1),(X1+30,474,1),(X0-10,474,1)],PAPER,1.3);shape([(X0,226,1),(X1+30,226,1),(X1+30,462,1),(X0,462,1)],'#CBDDDD',1.4)
    t=math.sin(g/10*2*math.pi);hx,hy=297+t*24,314+g*.8
    clipP([(X0,226,1),(X1+30,226,1),(X1+30,462,1),(X0,462,1)]);shape([(256,290),(298,282),(338,290),(340,hy),(298,hy+12),(256,hy)],'#F3F8F6',edge=False)
    for a,b in((272,326),(288,326)):line([(a,b),(a+16,b-34)],1.2,'#9DBDC0')
    for i,(a,b,r) in enumerate(((300,268,6),(309,274,4),(224,260,5),(330,300,5),(326,256,7),(240,256,4))):shape([(a-r,b),(a,b-r),(a+r,b),(a,b+r)],WH,.8)
    c.restore()
    B('win',3);place(206,482,2);shape([(-8,-15,1),(8,-15,1),(6,0,1),(-6,0,1)],'#8FB6C9',1.2);line([(-8,-15),(0,-24),(8,-15)],1);[ell(a,b,r,r,WH) for a,b,r in((-4,-16,3.4),(2,-17,4),(6,-15,2.6))];off()
    B('gray',5);place(252,474,3.0);dy=0;graym(0,0,1,hand=((hx-252)/3,(hy-474)/3),cloth='#F7E08A' if 0 else '#F2A3B0');off()
    B('fx',7)
    if abs(t)>.8:s=1 if t>0 else -1;line([(hx+s*16,hy-8),(hx+s*24,hy-13)],1.3);line([(hx+s*17,hy),(hx+s*27,hy)],1.3)
def s11(f):                                                # it is the boy's bag
    k=f-384;g=k//2*2;h=6*abs(math.sin(g/8*math.pi));cam(2.75,106,236);B('man',0);hatman(86,292,w=None,umb=0,bs=1.75,bagarm=(-58,-138-h),hop=h*.6,chew=(g//2)%2*2)
    B('fx',8);
    for a in(-2.7,-2.1,-1.1,-.5):line([(122+36*math.cos(a),212-h+36*math.sin(a)),(122+45*math.cos(a),212-h+45*math.sin(a))],1.4)
def rear(x,y,s,inside,shake=0):
    place(x+shake,y,s);B('car',3);ell(0,2,86,8,SH)
    for a in(-60,60):shape([(a-13,-20,1),(a+13,-20,1),(a+12,2),(a-12,2)],INK,1)
    shape([(-84,-20,1),(-86,-58),(-76,-68),(-64,-72,1),(-52,-116),(-40,-122),(40,-122),(52,-116),(64,-72,1),(76,-68),(86,-58),(84,-20,1)],BLUE,1.6)
    W=[(-56,-72,1),(-46,-112,1),(46,-112,1),(56,-72,1)];shape(W,'#CFE0E2',1.5);clipP(W);inside();c.restore();shape(W,None,1.5)
    line([(-64,-71),(0,-69),(64,-71)],1.3);shape([(-82,-52,1),(-60,-52,1),(-60,-40,1),(-83,-40,1)],REDB,1.2);shape([(60,-52,1),(82,-52,1),(83,-40,1),(60,-40,1)],REDB,1.2)
    shape([(-20,-48,1),(20,-48,1),(20,-36,1),(-20,-36,1)],'#F6F3EA',1.2);shape([(-87,-28,1),(87,-28,1),(86,-18,1),(-86,-18,1)],'#C9CCCB',1.3)
    shape([(-18,-122,1),(-15,-137,1),(15,-137,1),(18,-122,1)],'#FFFFFF',1.4)
    for p in([(0,0),(6,0)],[(3,0),(3,8)],[(8,8),(10.5,0),(13,8)],[(9,5.2),(12,5.2)],[(15,0),(19.5,8)],[(19.5,0),(15,8)],[(22,0),(22,8)]):line([(-11+a,-133.5+b) for a,b in p],1.5,taper=None,wob=.04)
    off()
def s12(f):                                                # he sees it
    k=f-408;g=k//2*2;s=2.2-.02*k;y=470-k*1.2;cam(1,180,320);B('ground',1);HAIR[0]=1
    line([(20,640),(120,420),(150,340)],1.2);line([(340,640),(240,420),(210,340)],1.2);HAIR[0]=0
    def ins():
        B('gray',2);place(-30,-72,1);shape([(-8,-26),(-6,-33),(0,-35),(6,-33),(8,-26),(5,-19),(0,-18),(-6,-19)],GD,1.1,'#454545');shape([(-14,0,1),(-9,-17),(9,-17),(14,0,1)],GD,1.1,'#454545');off()
        B('lead',0);place(14,-43,.62);torso(back=False)
        if k<8:head(dict(lid=((.12,-.14),(.12,.14)),p=(-2.5,4),m='down'))
        elif k<12:head(EYE(p=(-3,0),shut=1,m='flat'))
        elif k<18:head(EYE(s=(1.45,1.5),p=(-1,0),pr=.65,m='o',hair=0))
        else:
            t=math.sin(g/5*2*math.pi);u=math.sin(g/5*2*math.pi+2);head(EYE(s=(1.35,1.4),p=(-1,0),pr=.7,m='scream',stretch=8,hair=0),x=1.5*t);palm(-30+t*7,-88,-65+t*22);palm(34+u*7,-90,-65+u*22);arm([(-14,-44),(-32,-60),(-31+t*6,-78)]);arm([(17,-44),(34,-60),(33+u*6,-80)])
        off()
    rear(180,y,s,ins,shake=(1.2 if g%4 else -1.2) if k>17 else 0)
    if k>17:
        B('fx',9)
        for a,b,p,q in((62,250,48,240),(56,276,38,274),(298,250,312,240),(304,276,322,274)):line([(a,b-k),(p,q-k)],1.6)
def s13(f):                                                # goodbye!
    k=f-440;g=k//4*4;cam(1.5,128,292);street()
    t=math.sin(g/16*2*math.pi);B('bag',1);bench(134,294,.82);out=ek(k,(14,0),(20,1));B('bag',0);pack(140,280,.86,0,1,sand=k<14)
    hatman(HX_,HY_,w=(56+t*13,-163+abs(t)*5,-62+t*22),umb=1)
    B('goose',0);x,y=196,302
    if k<8:hd=(17.5,-60,0);nk=((11,-33),(12.5,-45),(14,-54))
    elif k<14:hd=(31,-42,28);nk=((11,-33),(17,-46),(25,-47))
    else:hd=(17.5+3*(1-out),-60+6*(1-out),-14+math.sin(k*1.3)*(4 if k<24 else 0));nk=((11,-33),(12.5,-45),(14,-54))
    place(x,y,.82,0,-1)
    if k>=14:sandwich(38,-55+6*(1-out),-14)
    off();goose3(x,y,.82,nk,hd)
def goose3(x,y,s,nk,hd):
    T.append((lambda F:lambda a,b:F(2*x-a,b))(T[-1]));goose2(x,y,s,neck=nk,hd=hd);T.pop()
def s14(f):                                                # muffled scream on the glass
    k=f-472;g=k//2*2;shx=(3 if g%4 else -3) if k>1 else 0;z=1+k*.012
    cam(1,180,320);T[:]=[lambda x,y:((x-180)*z+180+shx,(y-330)*z+330)];LW[0]=1.5;B('car',5)
    shape([(-20,-20,1),(380,-20,1),(380,660,1),(-20,660,1)],BLUE,edge=False);W=[(-10,196),(14,96),(60,74),(300,74),(346,96),(374,196),(384,470),(340,492),(20,492),(-24,470)];shape(W,'#CFE0E2',3)
    clipP(W)
    for a in(20,54,300):line([(a,470),(a+70,110)],5 if a!=54 else 2.4,'#E9F3F2',taper=None)
    LW[0]=2.6;B('lead',0);t=math.sin(g/4*2*math.pi);rot(196+t*3,612,0);place(0,0,4.05)
    torso();head(dict(s=(1.5,1.6),p=(-1,0),pr=.7,m='scream',stretch=22,hair=4),x=0,deg=t*2)
    off();off();c.restore();LW[0]=2.6
    for x,y,d in((66,436,-74),(306,428,-54)):
        place(x,y,4.6);ell(3,-3,12,12,'#EDF5F3');palm(0,0,d);off()
    LW[0]=1.4;B('fx',10)
    shape(W,None,3);line([(120,540),(150,540)],2);line([(210,540),(240,540)],2)
    shape([(150,40,1),(154,6,1),(226,6,1),(230,40,1)],'#FFFFFF',2)
SH_=[(0,s1),(44,s2),(76,s3),(118,s4),(140,s5),(214,s6),(256,s7a),(268,s7b),(278,s7c),(302,s8),(334,s9),(364,s10),(384,s11),(408,s12),(440,s13),(472,s14)]
SIZE=(1080,1920) if SCALE==6 else (360,640)
def frame(f):
    LW[0]=1;T[:]=[lambda x,y:(x,y)];c.reset_clip();B('ground',0);paper();[s for a,s in SH_ if a<=f][-1](f);return grab().convert('RGB').resize(SIZE,Image.LANCZOS)
def job(a):
    f,out=a;frame(f).save(f'{out}/{f:04d}.png',compress_level=1);return f
if __name__=='__main__':
    out=os.path.join(CWD0,sys.argv[1]);os.makedirs(out,exist_ok=True);q=sys.argv[2:]
    F=[int(x) for x in q[0].split(',')] if q and ',' in q[0] else list(range(int(q[0]) if q else 0,(int(q[1]) if len(q)>1 else END-1)+1,int(q[2]) if len(q)>2 else 1))
    t=time.time()
    with ProcessPoolExecutor(4) as ex:list(ex.map(job,[(f,out) for f in F],chunksize=2))
    print(len(F),'frames',round(time.time()-t,1),'s')
