src=open('leads.py').read().split("S=Image.new('RGB',(1640,2060)")[0];exec(src)
OR,NV,SO='#F27A2E','#2C3A63','#D8D8D4';w=1.5;MOUTH='#763334'
def push(f):T.append(f)
def tube(P,a,b,col,ww=w):
    Q=curve(P)[::6]; d=np.gradient(Q,axis=0);d/=np.hypot(*d.T)[:,None]+1e-9;n=np.c_[-d[:,1],d[:,0]];r=np.linspace(a,b,len(Q))[:,None]
    L=np.r_[Q+n*r,(Q-n*r)[::-1]];k=len(Q);T.append(lambda x,y:(x,y))
    pts=[(*p,1 if i in(k-1,k) else 0) for i,p in enumerate(L)];pts=[p for i,p in enumerate(pts) if (i%5==0 and 3<i<2*k-4) or i in(k-1,k)]+[tuple(Q[0]-d[0]*a*.55)]
    shape(pts,col,ww);T.pop()
def rot(x,y,deg,flip=1):
    f=T[-1];a=math.radians(deg);T.append(lambda px,py:f(x+flip*(px*math.cos(a))-py*math.sin(a)*flip,y+px*math.sin(a)+py*math.cos(a)))
def fist(x,y):shape([(x-4.5,y),(x-3,y-4.5),(x+2,y-5),(x+4.8,y-1),(x+3,y+4),(x-2,y+4.5)],PAPER,w)
def palm(x,y,deg):
    rot(x,y,deg if abs(deg)<100 else deg+180,1 if abs(deg)<100 else -1);shape([(-3,-3.5),(1,-4.5),(1,-10),(3.8,-10.5),(4.5,-5,1),(8,-9.5),(10,-7.5),(7.4,-2.6,1),(12,-2),(12,.8),(6,3),(1,4.2),(-3,3.5)],PAPER,w);off()
def sandwich(x,y,deg=0):
    rot(x,y,deg);shape([(-12,1,1),(12,1,1),(12,6,1),(-12,6,1)],'#DFB185',1.3);line([(-13,0),(-6,1.5),(0,-.5),(7,1.5),(13,0)],2.3/LW[0],'#5DAA4E',taper=None)
    shape([(-12.5,-1.5,1),(-10,-8),(0,-11),(10,-8),(12.5,-1.5,1)],'#DFB185',1.3);off()
def leg(x0,y0,x1,y1,deg=0,back=False):
    tube([(x0,y0),((x0+x1)/2-.6,(y0+y1)/2),(x1,y1-3)],3.4,3.2,PAPER)
    rot(x1,y1,deg);shape([(-3.4,-6,1),(3.8,-6,1),(4.4,.4,1),(-9,.4,1),(-8,-4)] if not back else [(-4,-6,1),(4,-6,1),(5,.4,1),(-5,.4,1)],SO,w);off()
EL=[(-7,1),(-1,-9),(6,-1),(2,9),(-5,8)];ER=[(-8,1),(0,-10),(9,-1),(5,10),(-4,10)]
def eye(cx,cy,S,sx,sy,px,py,pr,lid=None,low=None):
    P=[(cx+a*sx,cy+b*sy) for a,b in S];shape(P,WH,1.35)
    def cut(a,b,up):
        Q=curve(P,True);c.save();c.move_to(*Q[0]);[c.line_to(*q) for q in Q];c.close_path();c.clip()
        l,rr=cx-14*sx,cx+14*sx;ya=cy+a*10*sy-(b*10*sy);yb=cy+a*10*sy+(b*10*sy);far=-40 if up else 40
        shape([(l,ya,1),(rr,yb,1),(rr,cy+far,1),(l,cy+far,1)],PAPER,1.35);c.restore();shape(P,None,1.35)
    if pr:dot(cx+px,cy+py,pr)
    if lid:cut(*lid,True)
    if low:cut(*low,False)
def head(e,x=0,y=0,deg=0):
    """e: expression settings"""
    rot(x,y,deg);st=e.get('stretch',0)
    shape([(-13,-55+st),(-21,-64+st*.7),(-21,-80),(-14,-93),(-2,-98),(1,-104-e.get('hair',0)),(4,-103-e.get('hair',0)),(3,-98,1),(9,-101-e.get('hair',0)),(9,-97,1),(19,-87),(22,-71),(20,-61+st*.6,1),(25,-59+st*.6),(18,-56+st),(4,-53+st)],PAPER,w)
    if e.get('shut'):
        for a,b in((-21,-10),(-6,6)):line([(a,-72),((a+b)/2,-75.5),(b,-72)],1.7)
        line([(-19,-79),(-12,-81.5)],1.1);line([(-4,-82),(5,-80)],1.1)
    else:
        s=e.get('s',(1,1));px,py=e.get('p',(-3.6,1.5));pr=e.get('pr',1.15);l=e.get('lid');lo=e.get('low')
        eye(-15-(s[0]-1)*4,-76,EL,s[0]*e.get('sl',1),s[1]*e.get('sl',1),px,py,pr,l and l[0],lo)
        eye(0+(s[0]-1)*5,-77,ER,*s,px,py,pr,l and l[1],lo)
    m=e.get('m','flat')
    if m=='flat':line([(-13,-60),(-8.5,-61.2),(-5,-60)],1.25)
    if m=='tight':line([(-13,-60.5),(-6,-60.5)],1.35)
    if m=='o':shape([(-11,-59),(-8.5,-62.5),(-6,-59),(-8.5,-55.8)],MOUTH,1.2)
    if m=='wave':line([(-15,-59),(-12.5,-61),(-10,-58.8),(-7.5,-61),(-5,-58.8),(-2.5,-60.5)],1.35)
    if m=='smile':shape([(-16,-63.5,1),(-7,-62.5),(2,-64,1),(-1,-57.5),(-7,-55.5),(-13,-57.5)],MOUTH,1.3)
    if m=='teeth':
        shape([(-16,-57,1),(-15,-62),(-7,-63.5),(1,-62),(2,-57,1),(-7,-58.5)],WH,1.3)
        for a in(-11.5,-7,-2.5):line([(a,-62.8),(a,-58.2)],.9,taper=None)
    if m=='down':line([(-14,-58),(-9,-61.5),(-3,-58.5)],1.35)
    if m=='scream':
        shape([(-17,-63),(-7,-66.5),(5,-63.5),(8,-50+st*.75),(-3,-57+st),(-14,-52+st*.75)],MOUTH,1.4);shape([(-8,-56+st*.86),(-2,-60+st*.86),(4,-55+st*.8),(-2,-56.5+st*.92)],'#C9545C',1)
    if m=='full':line([(-19,-61),(-14,-59.5),(-9,-61)],1.3);line([(-22,-66),(-26,-62),(-22,-57.5)],1.4);line([(-6,-65),(-2,-61),(-5,-56.5)],1.2)
    if e.get('sweat'):shape([(13,-88,1),(15.6,-82),(13,-79),(10.4,-82)],PAPER,1)
    if e.get('ticks'):
        for a,b,p,q in((-27,-86,-34,-91),(-22,-95,-26,-103),(24,-92,30,-99),(28,-82,36,-85)):line([(a,b),(p,q)],1.5)
    off()
E=dict(calm=dict(),suspicious=dict(lid=((-.1,.02),(-.1,-.02)),p=(-4,2.6),m='tight'),shocked=dict(s=(1.32,1.36),pr=.8,m='o',hair=5,ticks=1,p=(-2,0)),
 scared=dict(s=(1.15,1.12),pr=.75,m='wave',sweat=1,p=(-4,1)),happy=dict(low=(.35,0),pr=1.5,p=(-2.5,-1.5),m='smile'),angry=dict(lid=((-.12,.32),(-.12,-.32)),p=(-2,2.8),m='teeth'),
 defeated=dict(lid=((.12,-.14),(.12,.14)),p=(-2.5,5),m='down'),scream=dict(s=(1.2,1.25),pr=.8,m='scream',stretch=20,hair=6,p=(-1,0)))
def torso(back=False):
    shape([(-14,-27),(15,-27),(20,-16),(13,-9),(4,-10),(1,-13),(-4,-9),(-13,-9),(-18,-16)],NV,w)
    shape([(-10,-54),(0,-56),(12,-54),(19,-42),(19,-26),(11,-21),(-10,-21),(-18,-26),(-16,-42)],OR,w)
    line([(-12,-26),(1,-24.5),(15,-26)],1.1)
    if back:shape([(-12,-54),(0,-57),(13,-54),(12,-43),(1,-37),(-11,-43)],OR,w)
    else:line([(-3,-47),(-3.5,-41)],1.1);line([(4,-47),(4,-41)],1.1);line([(3,-35),(9,-36)],1.1);shape([(4,-56),(14,-60),(24,-54),(20,-46),(9,-48)],OR,w)
def arm(P,h=None,a=5.4,b=5.6):
    x,y=P[-1]
    if h=='fist':fist(x+(P[-1][0]-P[-2][0])*.25,y+(P[-1][1]-P[-2][1])*.25)
    elif h is not None:palm(x+(P[-1][0]-P[-2][0])*.2,y+(P[-1][1]-P[-2][1])*.2,h)
    tube(P,a,b,OR)
def stand():leg(-9,-14,-9,0);leg(8,-14,8,0)
def pose(n,x,y):
    air={'run':0,'jump':0}.get(n,0);ell(x+(3 if n!='jump' else 2),y+1,27 if n!='jump' else 20,6 if n!='jump' else 4.5,SH)
    if n=='stand':
        at(x,y);stand();arm([(14,-48),(20,-38),(20,-29)],'fist');torso();head(E['calm']);sandwich(-24,-37,-6);arm([(-10,-47),(-15,-37),(-22,-32)],'fist');off()
    if n=='guard':at(x,y);off();ell(x,y,1,1,PAPER);lead2('B',x,y)
    if n=='hide':
        at(x,y,1,.07);stand();sandwich(33,-36,62);arm([(12,-49),(24,-46),(28,-36)],'fist');torso();head(E['suspicious'],2,0,2);arm([(-10,-47),(-17,-37),(-13,-28)],'fist');off()
    if n=='run':
        at(x-4,y-9,1,-.16);leg(9,-15,27,-13,-55);arm([(12,-49),(25,-47),(32,-55)],'fist');leg(-8,-14,-23,-6,24);torso();head(E['scared'],-2,0,-4);arm([(-9,-47),(-19,-39),(-27,-47)],'fist');sandwich(-32,-56,-14);fist(-29,-50);off()
        for a,b,l in((44,-62,14),(48,-40,18),(42,-18,12)):at(x,y);line([(a,b),(a+l,b)],1.2);off()
    if n=='offer':
        at(x,y,1,.13);stand();arm([(12,-48),(20,-39),(14,-31)],'fist');torso();head(dict(shut=1,m='wave',sweat=1),5,0,9);sandwich(-43,-47,-4);arm([(-9,-47),(-22,-43),(-35,-42)],'fist');off()
    if n=='jump':
        at(x-2,y-9,.95);leg(-8,-14,-16,-2,20);leg(8,-14,17,-3,-24);arm([(12,-49),(25,-55),(31,-66)],-20);torso();head(E['shocked'],0,-2);arm([(-9,-48),(-23,-53),(-31,-64)],-190);off()
    if n=='back':
        at(x,y);leg(-8,-14,-8,0,0,True);leg(8,-14,8,0,0,True);arm([(13,-48),(19,-38),(19,-29)],'fist');arm([(-13,-48),(-19,-38),(-19,-29)],'fist');torso(True)
        shape([(-14,-54),(-26,-58),(-20,-63,1),(-22,-76),(-18,-89),(-8,-97,1),(-8,-102),(-3,-98,1),(-2,-104),(2,-104),(3,-98),(16,-93),(22,-78),(19,-62),(11,-54),(0,-52)],PAPER,w);line([(-3,-66),(3,-67)],1.1);off()
    if n=='eat':
        at(x,y,1,-.04);stand();arm([(14,-48),(20,-38),(20,-29)],'fist');torso();head(dict(low=(.42,0),p=(-3.5,-.5),pr=1.3,m='full'));sandwich(-29,-54,-10);fist(-24,-49);arm([(-10,-47),(-19,-42),(-27,-46)],'fist')
        for a,b in((-38,-40),(-35,-33),(-42,-29)):dot(a,b,.9,'#DFB185')
        off()
f_=lambda s:ImageFont.load_default(s)
def cells(items,out,title,cw,ch,cols,fn,crop,lw):
    rows=-(-len(items)//cols);S=Image.new('RGB',(cols*(cw+14)+14,rows*(ch+58)+70),(43,45,51));d=ImageDraw.Draw(S);d.text((14,14),title,font=f_(32),fill='white');LW[0]=lw
    global rng
    for i,(k,l) in enumerate(items):
        clear();rng=np.random.default_rng(40+i);fn(k);p=grab().crop([v*K for v in crop]).resize((cw,ch),Image.LANCZOS);x,y=14+i%cols*(cw+14),70+i//cols*(ch+58);S.paste(p,(x,y));d.text((x+4,y+ch+8),l,font=f_(26),fill='white')
    S.save(out)
def face(k):at(60,130);torso();head(E[k]);off()
cells([('calm','Calm'),('suspicious','Suspicious'),('shocked','Shocked'),('scared','Scared'),('happy','Happy'),('angry','Angry'),('defeated','Defeated'),('scream','Screaming')],'out/lead_expressions.png','Lead: expressions',430,430,4,face,(18,16,104,102),.62)
cells([('stand','Standing'),('guard','Guarding the sandwich'),('hide','Hiding it'),('run','Running'),('offer','Giving up'),('jump','Shock jump'),('back','From behind'),('eat','Eating')],'out/lead_poses.png','Lead: poses',430,466,4,lambda k:pose(k,58 if k=='guard' else 66,134),(0,8,130,149),.72)
