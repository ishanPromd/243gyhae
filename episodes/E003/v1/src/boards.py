"""The Perfect Cut: storyboard panels.  K=6 python boards.py OUTDIR [names]"""
import sys,os
D_=os.path.dirname(os.path.abspath(__file__));CAST=os.path.join(D_,'../../../../series/cast/src');OUT=os.path.abspath(sys.argv[1]);os.makedirs(OUT,exist_ok=True)
exec(open(os.path.join(D_,'rig.py')).read())
NS=[0];NC=[0]
def noise(n,step,wl):
    NC[0]+=1;g=np.random.default_rng((NS[0],NC[0]));m=int(n*step/wl)+4;k=g.normal(size=max(m,40));k=(k-k.mean())/(k.std()+1e-6);x=np.arange(n)*step/wl
    return np.interp(x,np.arange(len(k)),k)
def B(n):NS[0]=n*100;NC[0]=0
exec(open(os.path.join(D_,'look.py')).read())
PEN=.95
WOOL,SKIN,GR,GRD='#C8B4F4','#F6B8AE','#969694','#6E6E6E';NAVY='#31406E';STRAW='#E3BE84';WOOD,WOOD2='#C98F62','#A06A45';STEEL='#DDE2E4';GREEN='#38A169';MO='#2A2928';TEAL='#12B5AC';TEAL2='#7ADBD3';TEAL3='#0B6E72'
# ------------------------------------------------------------ sheep
def cloudpts(top,bot,seed,bump=17,amp=6.5):
    """closed outline from smooth path points, turned into wool scallops"""
    Q=loc(top+bot,True);L=np.r_[0,np.cumsum(np.hypot(*np.diff(Q,axis=0).T))];g=np.random.default_rng(seed);n=max(5,int(L[-1]/bump));m=(np.arange(n)+g.uniform(-.16,.16,n))/n*L[-1]
    A=np.c_[np.interp(m,L,Q[:,0]),np.interp(m,L,Q[:,1])];C=A.mean(0);ar=np.sum(A[:,0]*np.roll(A[:,1],-1)-np.roll(A[:,0],-1)*A[:,1]);sg=1 if ar>0 else -1;P=[]
    for i in range(n):
        a,b=A[i],A[(i+1)%n];d=b-a;l=np.hypot(*d)+1e-6;nn=np.array((d[1],-d[0]))/l*sg;h=min(amp,l*.5)*g.uniform(.8,1.15)
        P+=[(*a,1),tuple(a+d*.2+nn*h*.85),tuple(a+d*.5+nn*h*1.1),tuple(a+d*.8+nn*h*.85)]
    return P
def cloud(top,bot,seed,col=WOOL,w=1.5,**k):shape(cloudpts(top,bot,seed,**k),col,w)
def curls(P,col='#8E76C9'):
    for x,y in P:line([(x-4,y-1),(x-1,y+3),(x+4,y+1.5),(x+4,y-2.5)],1.2,col)
def sface(x,y,mode='blank',s=1,flip=1,deg=0):
    place(x,y,s,0,flip);rot(0,0,deg)
    for q in(1,-1):shape([(q*13,-9),(q*24,-13),(q*33,-6),(q*28,1),(q*15,-1)],SKIN,1.4)
    yy=6 if mode in('laugh','scream') else 0
    shape([(-15,-14),(0,-19),(15,-14),(16,4),(11,22+yy),(0,27+yy),(-11,22+yy),(-16,4)],SKIN,1.5)
    if mode=='laugh':
        for q in(1,-1):line([(q*12,-5),(q*7.5,-9),(q*3,-5)],1.6)
        shape([(-9,4,1),(0,2),(9,4,1),(7,20),(0,25),(-7,20)],MOUTH,1.4);shape([(-5,19),(0,15),(5,19),(0,23)],'#C9545C',edge=False)
    else:
        r=8 if mode!='scream' else 9.5
        for q in(1,-1):ell(q*8,-5,r+1,r+1.6,INK);ell(q*8,-5,r,r+.6,WH);dot(q*8+(1.5 if mode=='side' else 0),-4,1.5)
        if mode=='scream':shape([(-8,8,1),(0,6),(8,8,1),(7,24),(0,28),(-7,24)],MOUTH,1.4)
        else:line([(-4,17),(0,19),(4,17)],1.3)
    cloud([(-13,-13),(-8,-23),(6,-25),(14,-14)],[(0,-11)],7,bump=10,amp=4,w=1.4);off();off()
H_=lambda x:104*max(0,1-abs(x/122)**3.2)**.5
def sheep(x,y,s=1,cuts=0,mode='blank',flip=1,face=(-108,-66)):
    """lying on the table, seen from the side; cuts = shaved strips"""
    place(x,y,s,0,flip)
    X=[-58,-4,50];E_=[-116]+[v for c in X[:cuts] for v in(c-9,c+9)]+[116]
    shape([(-112,0,1)]+[(v,-H_(v)*.86) for v in np.linspace(-108,108,9)]+[(112,0,1)],SKIN,1.5)
    for i in range(0,len(E_),2):
        a,b=E_[i],E_[i+1];n=max(3,int((b-a)/22));top=[(v,-max(H_(v),16)) for v in np.linspace(a+(3 if i else 0),b-(3 if i+2<len(E_) else 0),n)]
        cloud([(a,-6)]+top+[(b,-6)],[((a+b)/2,-3)],20+i)
        g=np.random.default_rng(i+3);k=int((b-a)/26);curls([(a+(j+.5)*(b-a)/k+g.uniform(-4,4),-g.uniform(.25,.75)*H_(a+(j+.5)*(b-a)/k)) for j in range(k)])
    off()
    q=flip*face[0];sface(x+s*q,y+s*face[1],mode,s*1.12,flip)
# ------------------------------------------------------------ shears, moustache, shearer
def shears(x,y,deg,op=14,s=1,flip=1):
    place(x,y,s,0,flip);rot(0,0,deg)
    line([(-2,-4),(-17,-9),(-27,0),(-17,9),(-2,4)],4.6,INK,taper=None);line([(-2,-4),(-17,-9),(-27,0),(-17,9),(-2,4)],2.7,'#C4473F',taper=None)
    for q in(1,-1):
        rot(0,0,q*op);shape([(-3,q*1,1),(6,q*9),(20,q*8),(52,-q*1,1),(4,-q*2,1)],STEEL,1.5);line([(8,q*4),(26,q*3.5)],.9,'#8D979B');off()
    off();off()
def half(q,col=MO):
    """one half of the moustache, root at 0,0"""
    if col==MO:shape([(0,-3,1),(q*9,-8),(q*20,-5),(q*30,-1),(q*39,0,1),(q*32,7),(q*23,9),(q*13,7),(0,4,1)],MO,1.2)
    else:cloud([(0,-4),(q*12,-9),(q*26,-7),(q*34,-9)],[(q*30,6),(q*12,8),(0,4)][::1],31,col,bump=9,amp=3.6,w=1.3)
def gfist(x,y,s=1.5):
    at(x,y,s);shape([(-5,0),(-3.5,-5),(1.5,-6),(5.5,-1.5),(3.5,4),(-2,5)],GR,1.5/s**.4);line([(-1,-4.5),(-.4,-1.5)],.9);line([(2,-4.4),(2.4,-1.4)],.9);off()
def garm(P,two=0):
    """grey arm; two=1 draws a sharply bent elbow as two limbs"""
    P=[(math.copysign(32,P[0][0]),-95)]+list(P[1:])
    if two:
        a,b,d=P;tube([a,((a[0]+b[0])/2,(a[1]+b[1])/2),b],11.5,9.5,GR);ell(*a,12.2,12.2,GR);tube([b,((b[0]+d[0])/2,(b[1]+d[1])/2-1),d],10,8,GR);ell(b[0]*.87,b[1]+(d[1]-b[1])*.12,7,7,GR)
    else:tube(P,11.5,8,GR);ell(*P[0],12.2,12.2,GR)
    gfist(*P[-1])
def shearer(x,y,s=1,L=None,R=None,legs=1,mo=(1,1),tilt=0,hd=(0,0),flip=1,front=(),behind=(),mcol=MO,wide=0,lean=0,down=0):
    """broad grey master. L,R = arm paths; front/behind = functions drawn over/under him; mo = left/right half present"""
    place(x,y,s,lean,flip);w=1.6
    for f in behind:f()
    if legs:
        for q in(1,-1):
            k=wide*18;shape([(q*2,-62,1),(q*29,-64),(q*(33+k*.6),-34),(q*(30+k),-7,1),(q*(12+k),-7,1),(q*(10+k*.5),-32),(0,-44,1)],NAVY,w);shape([(q*(10+k),-8,1),(q*(31+k),-8,1),(q*(38+k),1,1),(q*(9+k),1,1)],'#5B4637',w)
    for A in(L,R):
        if A and A[0]=='b':garm(A[1],len(A)>2)
    shape([(-14,-116),(14,-116),(40,-108),(44,-92),(34,-68),(31,-52),(-31,-52),(-34,-68),(-44,-92),(-40,-108)],GR,w)
    shape([(-23,-96,1),(23,-96,1),(33,-68),(33,-50,1),(-33,-50,1),(-33,-68)],NAVY,w)
    for q in(1,-1):shape([(q*22,-97,1),(q*15,-97,1),(q*17,-115,1),(q*25,-114,1)],NAVY,1.4);ell(q*18.5,-92,2.4,2.4,'#E8E4D2')
    line([(-13,-84),(13,-84),(11,-68),(-11,-68),(-13,-84)],1.1)
    hx,hy=hd;rot(hx,-128+hy,tilt)
    shape([(-19,-20),(0,-26),(19,-20),(21,-2),(15,14),(0,20),(-15,14),(-21,-2)],GR,w)
    shape([(-19,-12,1),(19,-12,1),(20,-4),(0,1),(-20,-4)],GRD,edge=False)
    if down:line([(-7,13),(0,10),(7,13)],1.5)
    shape([(-40,-12),(-22,-17),(22,-17),(40,-12),(24,-6),(0,-4),(-24,-6)],STRAW,w);shape([(-19,-15,1),(-16,-33),(0,-36),(16,-33),(19,-15,1),(0,-12)],STRAW,w);shape([(-19,-16,1),(-18,-22,1),(0,-19),(18,-22,1),(19,-16,1),(0,-12.5)],'#B9443D',1)
    if mo[0]:half(-1,mcol) if 0 else (at(0,7 if mcol==MO else 14),half(-1,mcol),off())
    if mo[1]:at(0,7 if mcol==MO else 14);half(1,mcol);off()
    off()
    for A in(L,R):
        if A and A[0]=='f':garm(A[1],len(A)>2)
    for f in front:f()
    off()
# ------------------------------------------------------------ children
HA_=dict(shut=1,m='scream',stretch=9,hair=2)
def buns(one=3):
    for q in(1,2):
        if one&q:
            k=-1 if q==1 else 1;shape([(k*15,-92),(k*21,-104),(k*32,-101),(k*31,-89),(k*21,-85)],PAPER,1.5);line([(k*22,-96),(k*27,-93)],1)
def girl(x,y,s=1,mode='blank',flip=1,back=0,hair=3,legs=1,arms=1,shadow=1,run=0,p=(3,1)):
    if shadow:ell(x+2,y+1,24*s,5.5*s,SH)
    place(x,y,s,0,flip);w=1.5
    if legs:
        for a in(-7,7):leg(a,-14,a+(a*1.6 if run else 0),0 if not run else -4,0 if not run else -a*4,bool(back))
    if arms==1:
        for q in(1,-1):tube([(q*11,-45),(q*18,-36),(q*18,-27)],4.6,4.6,PAPER);fist(q*18,-25)
    shape([(-11,-52),(11,-52),(17,-32),(24,-13,1),(0,-10),(-24,-13,1),(-17,-32)],GREEN,w);line([(-9,-29),(-10,-19)],1.1);line([(8,-28),(10,-18)],1.1)
    if arms==2:
        for q in(1,-1):tube([(q*11,-46),(q*24,-56),(q*27,-70)],4.6,4.6,PAPER);fist(q*27,-72)
    buns(hair)
    shape([(-12,-54),(-22,-66),(-22,-82),(-12,-95),(2,-98),(15,-93),(23,-80),(22,-65),(12,-54),(0,-51)],PAPER,w)
    if back:line([(0,-97),(1,-88)],1.1)
    else:
        line([(-13,-92),(-5,-86),(3,-91),(9,-86),(14,-91)],1.3)
        if mode=='laugh':
            for a,b in((-15,-4),(3,14)):line([(a,-74),((a+b)/2,-79),(b,-74)],1.7)
            shape([(-10,-69,1),(0,-71),(10,-69,1),(8,-56),(0,-52),(-8,-56)],MOUTH,1.4);shape([(-5,-57),(0,-60),(5,-57),(0,-54)],'#C9545C',edge=False)
        else:
            k=1.12 if mode=='scream' else 1
            eye(-9,-75,EL,k,k,*p,1.15);eye(8,-75,ER,k,k*.95,*p,1.15)
            if mode=='scream':shape([(-8,-64,1),(0,-66),(8,-64,1),(7,-53),(0,-50),(-7,-53)],MOUTH,1.4)
            elif mode=='sad':line([(-5,-58),(0,-61),(5,-58)],1.3)
            else:line([(-4,-60),(4,-60)],1.25)
    off()
def boyback(x,y,s=1):
    ell(x+2,y+1,27*s,6*s,SH);at(x,y,s);w=1.5
    leg(-8,-14,-8,0,0,True);leg(8,-14,8,0,0,True);arm([(13,-48),(19,-38),(19,-29)],'fist');arm([(-13,-48),(-19,-38),(-19,-29)],'fist');torso(True)
    shape([(-14,-54),(-26,-58),(-20,-63,1),(-22,-76),(-18,-89),(-8,-97,1),(-8,-102),(-3,-98,1),(-2,-104),(2,-104),(3,-98),(16,-93),(22,-78),(19,-62),(11,-54),(0,-52)],PAPER,w);line([(-3,-66),(3,-67)],1.1);off()
# ------------------------------------------------------------ places and letters
def farm(goose=1):
    HAIR[0]=1
    line([(-9,236),(90,231),(210,234),(369,229)],1)
    for y in(252,268):line([(-9,y),(180,y-2),(369,y+1)],1)
    for x in(18,92,166,240,314):line([(x,241),(x+1,282)],1.1);line([(x+5,241),(x+6,282)],1.1);line([(x,241),(x+5,241)],1)
    for x,y in((40,470),(300,520),(120,590),(330,440)):line([(x-6,y),(x-3,y-6),(x,y),(x+3,y-7),(x+6,y)],1)
    HAIR[0]=0
    shape([(292,232,1),(292,206,1),(309,190,1),(326,206,1),(326,232,1)],'#8B8B88',edge=False);shape([(326,232,1),(326,196),(332,190),(338,196),(338,231,1)],'#8B8B88',edge=False)
    grey('tall',30,250,1.05);grey('bag',58,250,.95)
    if goose:goose2(338,300,.55,lid=1,shadow=0)
def table(x0,x1,y,h=66,d=8):
    shape([(x0+4,y+h-8,1),(x1-4,y+h-8,1),(x1+4,y+h+6,1),(x0-6,y+h+6,1)],'#E2D3B4',edge=False)
    for x,q in((x0+16,-1),(x1-16,1)):shape([(x-5,y+d,1),(x+5,y+d,1),(x+5+q*5,y+h,1),(x-4+q*5,y+h,1)],WOOD2,1.4)
    shape([(x0,y,1),(x1,y,1),(x1,y+d,1),(x0,y+d,1)],WOOD,1.5)
def tuft(x,y,s=1,deg=0,seed=1):rot(x,y,deg);at(0,0,s);cloud([(-13,0),(-8,-9),(5,-10),(13,-2)],[(8,7),(-6,7)],seed,bump=10,amp=4,w=1.4);curls([(0,-1)]);off();off()
GL=dict(H=[(0,0),(6,0),(6,-10),(12,-10),(12,0),(18,0),(18,-26),(12,-26),(12,-16),(6,-16),(6,-26),(0,-26)],A=[(0,0),(5,-26),(14,-26),(19,0),(13,0),(12,-6),(7,-6),(6,0)])
def haha(x,y,s,deg,n=4,col=INK):
    rot(x,y,deg);a=0
    for i in range(n):
        for ch in'HA':
            shape([(a+p*s,q*s*(1+.06*((i*7+ord(ch))%3-1)),1) for p,q in GL[ch]],col,edge=False)
            if ch=='A':shape([(a+8*s,-11*s,1),(a+9.5*s,-20*s,1),(a+11*s,-11*s,1)],'#FFFFFF',edge=False)
            a+=20.5*s
    off()
def full(col):shape([(-20,-20,1),(380,-20,1),(380,660,1),(-20,660,1)],col,edge=False)
def stripes(y1=352):
    shape([(-9,-9,1),(369,-9,1),(369,y1,1),(-9,y1,1)],'#FFFFFF',edge=False)
    for a,b,k in((-40,10,TEAL),(36,41,TEAL3),(58,118,TEAL),(124,127,TEAL3),(196,203,TEAL),(222,262,TEAL2),(270,276,TEAL3),(322,372,TEAL)):
        shape([(a,-9,1),(b,-9,1),(b+34,y1,1),(a+34,y1,1)],k,edge=False)
# ------------------------------------------------------------ panels
def start(n):clear();T[:]=[lambda x,y:(x,y)];LW[0]=1;B(n)
def wide(cuts,sh,mo=(1,1),arcs=0,kids=1,face='blank'):
    farm();sh();table(24,340,352);
    sheep(186,353,.98,cuts,face)
    if kids:boyback(214,466,.98);girl(272,468,.92,back=1)
def p1():
    wide(0,lambda:shearer(178,318,1,L=('b',[(-38,-100),(-60,-84),(-62,-60)]),R=('b',[(38,-102),(64,-124),(58,-168)]),legs=0,behind=(lambda:shears(60,-182,-62,16,1.15),)))
def p2():
    wide(3,lambda:shearer(236,318,1,L=('b',[(-38,-100),(-58,-78),(-50,-58)]),R=('f',[(38,-102),(66,-104),(56,-146)]),legs=0,tilt=-5,front=(lambda:shears(50,-158,-128,3,1.1),)))
    for x,y,s,d in((64,398,1,12),(100,412,.9,-20),(140,404,1.1,5),(168,382,.8,40)):tuft(x,y,s,d,int(x))
    line([(334,240),(338,190),(318,150),(292,136)],1.5);line([(326,236),(329,196),(313,163)],1.2)
    line([(262,150),(272,140)],1.5);line([(256,160),(266,155)],1.5)
def diag(mo,fall=None,drop=None):
    # seen from above: table and sheep on a diagonal, he stands on the far side
    shearer(238,470,1.38,L=('b',[(-38,-100),(-54,-80),(-46,-58)]),R=('b',[(38,-100),(62,-104),(62,-138)]),legs=0,mo=mo,behind=(lambda:shears(63,-152,-86,3,1),),front=(fall,) if fall else ())
    rot(176,392,27)
    shape([(-196,-30,1),(260,-30,1),(260,92,1),(-196,92,1)],'#E2D3B4',edge=False)
    for x in(-176,):shape([(x,56,1),(x+12,56,1),(x+22,104,1),(x+12,108,1)],WOOD2,1.4)
    shape([(-196,-44,1),(262,-44,1),(262,70,1),(-196,70,1)],WOOD,1.5);shape([(-196,70,1),(262,70,1),(262,80,1),(-196,80,1)],WOOD2,1.5)
    for y in(-8,30):line([(-190,y),(-150,y+1)],1,WOOD2)
    ov=lambda x:46*max(0,1-abs((x-20)/150)**2.8)**.5
    shape([(v,-ov(v)*.86+8) for v in np.linspace(-128,168,9)]+[(v,ov(v)*.86+8) for v in np.linspace(168,-128,9)],SKIN,1.5)
    E_=[-131,-66,-48,6,24,78,96,171]
    for i in range(0,8,2):
        a,b=E_[i],E_[i+1];n=4;v=np.linspace(a+4,b-4,n);cloud([(x,8-max(ov(x),14)) for x in v],[(x,8+max(ov(x),14)) for x in v[::-1]],60+i,amp=6);curls([(a+(b-a)*.35,-8),(a+(b-a)*.65,22)])
    off();sface(66,322,'blank',1.2,1,-18)
    if drop:drop()
    B(9);boyback(82,560,1.12);girl(146,592,1.05,back=1)
def p3():
    def f():at(4,-120);rot(0,0,58);half(1);off();off();line([(44,-128),(46,-120)],1.2);line([(50,-124),(52,-115)],1.2)
    diag((1,0),f)
def p4():
    def d():
        at(196,384,1.3);rot(0,0,16);half(1);off();off()
        for a,b,p,q in((192,364,186,356),(216,360,218,350),(242,370,250,363)):line([(a,b),(p,q)],1.4)
    diag((1,0),None,d)
def low(mode,sh,text):
    stripes()
    T.append(lambda x,y,f=T[-1]:f(x,y))
    shape([(120,470,1),(330,506,1),(364,462,1),(364,440,1),(120,430,1)],'#E2D3B4',edge=False)
    for x,y in((300,428),(344,418)):shape([(x,y,1),(x+10,y,1),(x+13,y+66,1),(x+3,y+68,1)],WOOD2,1.4)
    # children behind the sheep
    e=dict(HA_) if mode=='laugh' else dict(HA_)
    at(236,344,.98);torso();head(e);arm([(-10,-47),(-24,-42),(-34,-50)],'fist');off()
    girl(302,350,.95,'laugh',legs=0,arms=2,shadow=0)
    sheep(246,428,.74,3,'laugh',flip=-1,face=(-112,-58))
    shape([(100,420,1),(330,436,1),(330,448,1),(100,430,1)],WOOD,1.5);shape([(330,436,1),(364,420,1),(364,431,1),(330,448,1)],WOOD2,1.5);
    for a,b in((206,236),(214,228),(268,238),(330,246),(338,254)):line([(a,b),(a+(3 if a>250 else -3),b-7)],2,'#3FA7D6')
    if text:haha(160,164,1.0,-12);haha(30,204,.76,-12,4,'#4A4A48');haha(112,232,.9,-12)
    ell(94,522,66,10,SH);sh();T.pop()
def p5():low('laugh',lambda:shearer(92,520,1.28,L=('b',[(-38,-100),(-56,-80),(-46,-60)]),R=('f',[(38,-100),(60,-72),(27,-111)],2),mo=(1,0),hd=(4,4),tilt=8,wide=.7,down=1),1)
def p6():low('laugh',lambda:shearer(92,520,1.28,L=('b',[(-38,-102),(-60,-112),(-54,-146)]),R=('f',[(38,-102),(58,-84),(44,-72)]),mo=(1,0),wide=.9,behind=(lambda:shears(-54,-160,-92,14,1),),front=(lambda:shears(56,-76,14,14,1),)),0)
def p7():
    full('#FFFFFF');shape([(-9,410,1),(369,380,1),(369,649,1),(-9,649,1)],PAPER,edge=False)
    bristles(170,300,250,560,46,4,INK,3.2)
    blast(150,300,118,3,1.25)
    g=np.random.default_rng(6)
    for x,y,a,sx in((292,176,-32,1),(40,380,24,1.1)):
        rot(x,y,a);shape([(-58*sx,-22,1),(56*sx,-26,1),(62*sx,20,1),(-40*sx,26,1),(-52*sx,8,1)],WOOD,1.6);shape([(-40*sx,26,1),(62*sx,20,1),(62*sx,30,1),(-40*sx,36,1)],WOOD2,1.5);off()
    for x,y,s,d in((60,120,1.6,20),(210,90,1.3,-30),(318,300,1.5,50),(36,500,1.7,10),(84,590,1.1,30),(270,60,1,0),(130,60,1.2,60)):tuft(x,y,s,d,int(x))
    shearer(150,412,1.32,L=('f',[(-38,-102),(-66,-116),(-88,-144)]),R=('f',[(38,-100),(66,-84),(78,-58)]),mo=(1,0),hd=(8,6),tilt=10,wide=1,lean=.12,front=(lambda:shears(-96,-156,-150,22,1.25),lambda:shears(90,-50,28,22,1.25)))
    # fleeing
    B(8);X,Y=300,540;ell(182,596,24,5,SH);ell(296,618,34,6,SH)
    girl(178,586,.92,'scream',arms=2,run=1,shadow=0,p=(-2,-2))
    at(296,610,1.0,.14);leg(9,-15,25,-9,-40);leg(-8,-14,-22,-6,24);arm([(12,-49),(25,-58),(24,-74)],'fist');torso();head(dict(s=(1.2,1.25),pr=.8,m='scream',stretch=16,hair=6,p=(2,-2)));arm([(-9,-48),(-23,-56),(-24,-72)],'fist');off()
    B(12);rot(288,450,-8);shape([(-46,-4),(-36,-24),(0,-30),(36,-26),(48,-8),(40,14),(0,20),(-38,14)],SKIN,1.5)
    for a in(-28,26):cloud([(a-13,10),(a-13,-20),(a,-32),(a+13,-20),(a+13,10)],[(a,16)],int(a)+70,bump=12,amp=5)
    for a,b in((-34,-52),(-20,-8),(20,34),(34,54)):line([(a,14),(b,34)],4.4,INK,taper=None);line([(a,14),(b,34)],2.6,SKIN,taper=None)
    off();sface(240,418,'scream',1.0,1,-8)
def shorn(x,y,s=1,mode='side'):
    ell(x+4,y+1,46*s,7*s,SH);at(x,y,s)
    for a in(-24,-14,20,30):line([(a,-26),(a,-2)],6,INK,taper=None);line([(a,-26),(a,-2)],4,SKIN,taper=None);shape([(a-4,-4,1),(a+4,-4,1),(a+4.5,1,1),(a-5,1,1)],'#5B4637',1)
    shape([(-34,-30),(-30,-54),(-4,-60),(28,-58),(40,-42),(34,-24),(0,-20),(-26,-20)],SKIN,1.5)
    cloud([(30,-52),(36,-62),(46,-58),(48,-48)],[(40,-44)],5,bump=9,amp=3.6)
    for a,b in((-12,-46),(2,-36),(14,-48),(-20,-34),(24,-36),(4,-52)):line([(a,b),(a+3,b-3)],1,'#C97F77')
    off();sface(x-34*s,y-62*s,mode,s)
def line_up(mo,fall=None,look=-3.4):
    farm(1);ell(84,470,52,8,SH)
    shearer(84,468,1.12,L=('f',[(-38,-100),(-54,-68),(-7,-74)],2),R=('f',[(38,-100),(54,-66),(7,-66)],2),mo=mo,mcol='#FBFAF6' if 0 else WOOL,front=(fall,) if fall else ())
    B(5);shorn(196,470,.86,'blank')
    boy(262,474,dict(hair=-7,m='down',lid=((.02,-.1),(.02,.1)),p=(look,1)))
    girl(324,474,.93,'sad',hair=1,p=(look,1))
    for a,b in((250,378),(258,373),(267,373)):line([(a,b),(a+1,b-4)],1)
    for a,b in((341,392),(346,388)):line([(a,b),(a+3,b-3)],1)
def p8():line_up((1,1));[tuft(x,y,s,d,int(x)) for x,y,s,d in((150,520,1.1,10),(190,530,.9,-30),(230,516,.8,20))]
def p9():
    def f():at(6,-104);rot(0,0,50);half(1,WOOL);off();off();line([(8,-122),(10,-113)],1.2);line([(20,-120),(22,-111)],1.2)
    line_up((1,0),f,-4.2);[tuft(x,y,s,d,int(x)) for x,y,s,d in((150,520,1.1,10),(190,530,.9,-30),(230,516,.8,20))]
names=sys.argv[2:] or [f'p{i}' for i in range(1,10)]
for n in names:
    start(int(n[1:]));globals()[n]();grab().resize((1080,1920),Image.LANCZOS).save(f'{OUT}/{n}.png')
