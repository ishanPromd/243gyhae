"""The Scale: storyboard frames. Standalone, needs pycairo, numpy, pillow.
python boards.py OUT [frame numbers]     world units 360x640, output 1080x1920"""
import cairo,math,sys,os,random
import numpy as np
from PIL import Image
K=6;W,H=360,640
INK='#23222B';PAPER='#E6EEEA';WALL='#D3E4E0';TILE='#B9D1CD';FLOOR='#F1F3EC';RED='#D8343F';RED2='#A8222F';RED3='#EE6A6B'
SKIN='#F8D9C3';SKIN2='#E9B79C';WHITE='#FFFFFF';FUR='#FBFBFD';FUR2='#D5DAE8';GING='#F0A25E';NAVY='#26324F';NAVY2='#18203A';NAVY3='#45557E';LCD='#BFF3C9';PINK='#F29AA5';STEEL='#AEBBC4';SH=(.12,.16,.25,.20)
S=cairo.ImageSurface(cairo.FORMAT_ARGB32,W*K,H*K);c=cairo.Context(S);c.scale(K,K);c.set_line_join(1);c.set_line_cap(1)
def col(h,a=1):
    if isinstance(h,tuple):c.set_source_rgba(*h);return
    h=h.lstrip('#');c.set_source_rgba(*[int(h[i:i+2],16)/255 for i in(0,2,4)],a)
class at:
    def __init__(s,x=0,y=0,k=1,deg=0,flip=1):s.a=(x,y,k,deg,flip)
    def __enter__(s):x,y,k,d,f=s.a;c.save();c.translate(x,y);c.rotate(math.radians(d));c.scale(k*f,k)
    def __exit__(s,*a):c.restore()
def curve(P,closed=True,n=14):
    P=[np.array(p[:2],float) for p in P];m=len(P);o=[]
    for i in range(m if closed else m-1):
        g=(lambda j:P[j%m]) if closed else (lambda j:P[min(max(j,0),m-1)])
        a,b,d,e=g(i-1),g(i),g(i+1),g(i+2)
        for t in np.arange(n)/n:o.append(.5*(2*b+(d-a)*t+(2*a-5*b+4*d-e)*t*t+(3*b-a-3*d+e)*t**3))
    if not closed:o.append(P[-1])
    return np.array(o)
def path(Q,closed=True):
    c.new_path();c.move_to(*Q[0]);[c.line_to(*q) for q in Q[1:]]
    if closed:c.close_path()
def outline(Q,w,color=INK,closed=True):
    """pen line: heavier on the lower right side of a form"""
    R=np.vstack([Q,Q[:1]]) if closed else Q;col(color)
    ar=np.sum(R[:-1,0]*R[1:,1]-R[1:,0]*R[:-1,1]);sg=1 if ar>0 else -1
    for a,b in zip(R[:-1],R[1:]):
        d=b-a;L=math.hypot(*d)
        if L<1e-6:continue
        nx,ny=d[1]/L*sg,-d[0]/L*sg;c.set_line_width(w*(.85+.38*(nx*.5+ny*.86)));c.new_path();c.move_to(*a);c.line_to(*b);c.stroke()
def shape(P,fill,w=1.7,sm=True,inner=None,line=INK):
    Q=curve(P) if sm else np.array([p[:2] for p in P],float);path(Q);col(fill);c.fill()
    if inner:c.save();path(Q);c.clip();inner();c.restore()
    if w:outline(Q,w,line)
def blob(P,color,a=1,sm=True):path(curve(P) if sm else P);col(color,a) if not isinstance(color,tuple) else col(color);c.fill()
def ell(x,y,rx,ry,color,a=1,w=0):
    P=[(x+rx*math.cos(t),y+ry*math.sin(t)) for t in np.linspace(0,2*math.pi,41)[:-1]]
    path(P);col(color,a) if not isinstance(color,tuple) else col(color);c.fill()
    if w:outline(np.array(P),w)
def ink(P,w=1.5,color=INK,taper=(1,1),sm=True):
    Q=curve(P,False) if sm else np.array(P,float);n=len(Q);col(color)
    for i in range(n-1):
        t=i/(n-1);k=min(1,(.25+t*5) if taper[0] else 1,(.25+(1-t)*5) if taper[1] else 1)
        c.set_line_width(w*k);c.new_path();c.move_to(*Q[i]);c.line_to(*Q[i+1]);c.stroke()
def tube(P,r0,r1,fill,w=1.7,shade=None):
    Q=curve(P,False);T=np.gradient(Q,axis=0);T/=np.hypot(T[:,0],T[:,1])[:,None]+1e-9;N=np.stack([-T[:,1],T[:,0]],1);r=np.linspace(r0,r1,len(Q))[:,None]
    a0=math.atan2(*(-T[0])[::-1]);a1=math.atan2(*T[-1][::-1])
    cap=lambda p,a,rr:[p+rr*np.array([math.cos(a+u),math.sin(a+u)]) for u in np.linspace(math.pi/2,-math.pi/2,9)]
    A=np.vstack([Q+N*r,cap(Q[-1],a1,r1),(Q-N*r)[::-1],cap(Q[0],a0,r0)]);path(A);col(fill);c.fill()
    if shade:c.save();path(A);c.clip();path(np.vstack([Q-N*r*1.2,(Q-N*r*.25)[::-1]]) if Q[0][0]<Q[-1][0] or 1 else A);col(shade);c.fill();c.restore()
    outline(A,w)
def grad(x0,y0,x1,y1,stops):
    g=cairo.LinearGradient(x0,y0,x1,y1)
    for t,h in stops:h=h.lstrip('#');g.add_color_stop_rgb(t,*[int(h[i:i+2],16)/255 for i in(0,2,4)])
    c.set_source(g)
# ---------------------------------------------------------------- digits
SEG={'0':'abcdef','1':'bc','2':'abged','4':'fgbc','7':'abc','8':'abcdefg'}
def digits(t,x,y,h,color='#16352A',slant=-.08,sq=1):
    w=h*.5;th=h*.13;c.save();c.transform(cairo.Matrix(1,0,slant,sq,x,y))
    for i,ch in enumerate(t):
        X=i*(w+h*.22);p={'a':(0,0,w,0),'g':(0,h/2,w,h/2),'d':(0,h,w,h),'f':(0,0,0,h/2),'b':(w,0,w,h/2),'e':(0,h/2,0,h),'c':(w,h/2,w,h)}
        for k,(a,b,d,e) in p.items():
            col(color,1 if k in SEG[ch] else .08);c.set_line_width(th);g=th*.62
            if a==d:c.move_to(X+a,b+g);c.line_to(X+d,e-g)
            else:c.move_to(X+a+g,b);c.line_to(X+d-g,e)
            c.stroke()
    c.restore()
# ---------------------------------------------------------------- man
def slipper(x,y,k=1,deg=0,flip=1):
    with at(x,y,k,deg,flip):
        shape([(-12,2),(-11,-5),(0,-7),(12,-3),(17,2),(10,5),(-6,5)],NAVY,1.5);shape([(0,-7),(10,-9),(17,-1),(12,4),(3,4)],NAVY3,1.5);ink([(5,-6),(8,-2),(7,3)],1,NAVY)
def eye(x,y,r,look=(0,0),pr=.3,lid=0,ry=1.12,red=0,w=1.5):
    P=[(x+r*math.cos(t),y+r*ry*math.sin(t)) for t in np.linspace(0,2*math.pi,33)[:-1]]
    def inn():
        if red:
            random.seed(int(x));
            for a in np.linspace(.3,6,9):
                q=[(x+r*u*math.cos(a+random.uniform(-.12,.12)),y+r*ry*u*math.sin(a+random.uniform(-.12,.12))) for u in(1,.85,.7,.55)];ink(q,.09*r**.6,'#E0525C',(0,1))
        ell(x+look[0]*r,y+look[1]*r*ry,r*pr,r*pr,INK);ell(x+look[0]*r-r*pr*.35,y+look[1]*r*ry-r*pr*.4,r*pr*.3,r*pr*.3,WHITE)
        if lid:blob([(x-r*2,y-r*3),(x+r*2,y-r*3),(x+r*2,y-r*ry+lid*2*r*ry),(x-r*2,y-r*ry+lid*2*r*ry)],SKIN,sm=False);ink([(x-r*1.1,y-r*ry+lid*2*r*ry),(x+r*1.1,y-r*ry+lid*2*r*ry)],1.4,taper=(0,0))
    shape(P,WHITE,w,False,inn)
def head(x,y,k=1,mood='calm',look=(0,0),deg=0,hairs=3,face=0,pluck=None,red=0,w=1.7):
    """face = how far the features slide sideways (head turn)"""
    F=face
    with at(x,y,k,deg):
        for i,(a,b) in enumerate([(-7,-8),(0,0),(7,9)][:hairs]):
            if pluck==i:continue
            ink([(a,-37),(a+b*.4,-47),(a+b*1.2-3,-54)],1.7,taper=(0,1))
        for q in(-1,1):
            ex=q*32-F*5
            if q*F<.8:shape([(ex-q*5,-4),(ex+q*3,-9),(ex+q*8,-1),(ex+q*4,8),(ex-q*4,8)],SKIN,w);ink([(ex+q*3,-4),(ex+q*4,1),(ex+q*1,4)],1,SKIN2)
        def sh():
            blob([(38,-30),(24,-10),(27,14),(6,37),(40,44)],SKIN2,.55)
            blob([(-26+F*9,6),(26+F*9,6),(30+F*9,24),(18+F*9,38),(-18+F*9,38),(-30+F*9,24)],'#C9B0AC',.42)
            for q in(-1,1):ell(q*21+F*10,8,6,4,PINK,.45)
        shape([(0,-39),(22,-33),(32,-12),(34,10),(25,32),(0,40),(-25,32),(-34,10),(-32,-12),(-22,-33)],SKIN,w,inner=sh)
        m=mood;cx=F*10
        cfg={'proud':(9.5,.3,.42),'calm':(9.5,.3,.2),'shock':(13.5,.13,0),'pain':(11,.2,0),'freeze':(12.5,.15,0),'rage':(12,.2,.22),'glare':(10.5,.26,.3)}[m]
        for q in(-1,1):eye(cx+q*(cfg[0]+.4),-9,cfg[0]*(1-.12*(q*F>0)),look,cfg[1],cfg[2],red=red,w=1.5)
        by=-25 if m not in('shock','freeze') else -31
        for q in(-1,1):
            bx=cx+q*12
            if m in('rage','glare'):B=[(bx-q*9,by+9),(bx,by+3),(bx+q*9,by-2)]
            elif m in('shock','freeze','pain'):B=[(bx-q*7,by-4),(bx,by-4),(bx+q*8,by+3)]
            else:B=[(bx-q*7,by+1),(bx,by-3),(bx+q*8,by+1)]
            ink(B,4,'#3A2A2C')
        nose=lambda:shape([(cx+F*4-7,3),(cx+F*4-3,-4),(cx+F*4+4,-4),(cx+F*4+8,4),(cx+F*4+1,10)],'#F2B79F',1.5,inner=lambda:ell(cx+F*4-2,-0,2,1.5,WHITE,.8))
        my=22
        if m=='proud':ink([(cx-13,my-3),(cx-4,my+3),(cx+7,my+2),(cx+14,my-5)],1.9);ink([(cx+13,my-8),(cx+16,my-4)],1.2)
        elif m=='calm':ink([(cx-8,my),(cx+8,my)],1.8)
        elif m=='shock':shape([(cx-5,my),(cx,my-5),(cx+5,my),(cx+4,my+7),(cx-4,my+7)],'#6B1F2B',1.5)
        elif m=='pain':shape([(cx-15,my-2),(cx,my-6),(cx+15,my-2),(cx+12,my+7),(cx,my+5),(cx-12,my+7)],WHITE,1.6);ink([(cx-13,my+1),(cx,my-1),(cx+13,my+1)],1,taper=(0,0));[ink([(cx+a,my-5),(cx+a,my+5)],.9,taper=(0,0)) for a in(-7,0,7)]
        elif m=='freeze':ink([(cx-10,my+2),(cx-6,my-1),(cx-2,my+2),(cx+2,my-1),(cx+6,my+2),(cx+10,my-1)],1.7)
        elif m=='rage':shape([(cx-17,my-6),(cx,my-10),(cx+17,my-6),(cx+14,my+9),(cx,my+12),(cx-14,my+9)],'#6B1F2B',1.7,inner=lambda:(blob([(cx-20,my-12),(cx+20,my-12),(cx+20,my-4),(cx-20,my-4)],WHITE,sm=False),ell(cx,my+13,10,6,'#E0606E')))
        elif m=='glare':ink([(cx-10,my+3),(cx,my-1),(cx+10,my+3)],2)
        nose()
def hand(x,y,k=1,deg=0,flip=1,fist=0):
    with at(x,y,k,deg,flip):
        if fist:shape([(-7,-5),(1,-8),(8,-4),(8,5),(0,8),(-7,5)],SKIN,1.5);[ink([(a,-6),(a+.6,0)],1) for a in(-1,3)]
        else:
            shape([(-6,-4),(2,-6),(12,-7),(13,-4),(7,-2),(14,-1),(14,2),(7,2.5),(12,5),(10,7.5),(2,6),(-6,5)],SKIN,1.5);ink([(0,-5),(4,-10),(7,-10)],3.8,INK);ink([(0,-5),(4,-10),(6.6,-10)],2.1,SKIN)
def man(x,y,k=1,mood='proud',look=(0,0),robe=1,L=None,R=None,face=0,deg=0,hd=0,shoes=1,Lh=(0,0),Rh=(0,0),hairs=3,sweat=0):
    """standing front view; feet on y"""
    with at(x,y,k):
        for q in(-1,1):
            tube([(q*13,-58),(q*13.5,-32),(q*13,-8)],7.4,5.4,SKIN,1.6)
            if not robe or 1:
                for b in(-26,-20,-14):ink([(q*13+q*4,b),(q*13+q*7,b+2)],.8)
            if shoes:slipper(q*13+q*1,-3,.86,0,q)
            else:shape([(q*7,-9),(q*18,-9),(q*24,-2),(q*18,2),(q*7,1)],SKIN,1.5);[ink([(q*(16+a),-1),(q*(17+a),1.6)],.9) for a in(0,2.6,5)]
        arm=RED if robe else SKIN;ar=(11,9.5) if robe else (7,5.8)
        def limb(P,h):
            if not P:return
            e=np.array(P[-1],float)-np.array(P[-2],float);a=math.degrees(math.atan2(e[1],e[0]));hand(P[-1][0]+7*math.cos(math.radians(a)),P[-1][1]+7*math.sin(math.radians(a)),1.02,a+h[1],1 if P[-1][0]>=0 else 1,h[0]);tube(P,*ar,arm,1.7,RED2 if robe else SKIN2)
            if robe:u=e/np.hypot(*e);n=np.array([-u[1],u[0]]);p=np.array(P[-1]);ink([p+n*9.5-u*1,p-n*9.5-u*1],3.2,RED3,(0,0),False)
        if robe:
            def sh():
                blob([(50,-130),(24,-120),(34,-80),(26,-20),(60,-20)],RED2,.8);blob([(-8,-64),(-4,-40),(-10,-20),(8,-20),(4,-44)],RED2,.8)
            blob([(-17,-126),(17,-126),(12,-70),(-12,-70)],SKIN)
            shape([(-15,-128),(-30,-120),(-35,-92),(-41,-62),(-37,-28),(0,-24),(37,-28),(41,-62),(35,-92),(30,-120),(15,-128),(0,-126)],RED,1.8,inner=sh)
            shape([(-13,-128),(13,-128),(1,-86)],SKIN,1.4,False,lambda:(blob([(4,-130),(14,-128),(1,-86)],SKIN2,.6,False),[ink([(a,-112+abs(a)),(a+2,-107+abs(a))],.8) for a in(-4,0,4)]))
            shape([(-13,-130),(-21,-126),(-3,-78),(3,-82)],RED3,1.4,False);shape([(13,-130),(21,-126),(3,-76),(-4,-82)],RED3,1.4,False)
            shape([(-40,-76),(0,-71),(39,-76),(41,-65),(0,-60),(-42,-65)],RED2,1.5);shape([(-6,-73),(7,-73),(8,-60),(-5,-60)],RED,1.4);tube([(-2,-60),(-7,-48),(-6,-38)],3,3.4,RED2,1.3);tube([(4,-60),(9,-50),(11,-42)],3,3.4,RED2,1.3)
        else:
            shape([(-32,-66),(-36,-52),(-31,-38),(-4,-37),(0,-46),(4,-37),(31,-38),(36,-52),(32,-66)],WHITE,1.7,inner=lambda:[blob([(a,-70),(a+5,-70),(a+5,-30),(a,-30)],'#6FB4D8',sm=False) for a in range(-36,40,12)])
            def sh():blob([(50,-126),(24,-118),(30,-86),(16,-56),(50,-56)],'#C9D3DA',.8)
            shape([(-15,-126),(-26,-121),(-29,-100),(-36,-76),(-32,-60),(0,-55),(32,-60),(36,-76),(29,-100),(26,-121),(15,-126),(0,-124)],SKIN,1.8)
            shape([(-16,-125),(-21,-112),(-29,-100),(-36,-76),(-33,-63),(0,-58),(33,-63),(36,-76),(29,-100),(21,-112),(16,-125),(10,-114),(0,-109),(-10,-114)],WHITE,1.6,inner=sh);ink([(-4,-73),(0,-70),(4,-73)],1.1)
        limb(L,Lh);limb(R,Rh)
        head(0,-160+hd,1,mood,look,deg,hairs,face)
        if sweat:
            for a,b in((-46,-176),(-50,-150),(46,-178)):shape([(a,b-6),(a+3.5,b+1),(a,b+4),(a-3.5,b+1)],'#8FD0EC',1.1)
# ---------------------------------------------------------------- cat
def cathead(x,y,k=1,deg=0,look=(0,0),lid=.45,turn=0,whistle=0,w=1.6):
    with at(x,y,k,deg):
        for q in(-1,1):
            shape([(q*25,-6),(q*24,-32),(q*7,-19)],GING if q>0 else FUR,w,False);blob([(q*21,-11),(q*21.5,-25),(q*12,-18)],PINK,sm=False)
        def sh():blob([(32,-22),(20,0),(22,20),(-10,26),(36,30)],FUR2,.9);blob([(6,-26),(26,-24),(32,-4),(16,-4),(8,-14)],GING)
        shape([(0,-20),(18,-18),(29,-4),(28,12),(14,21),(0,22),(-14,21),(-28,12),(-29,-4),(-18,-18)],FUR,w,inner=sh)
        T=turn*8
        for q in(-1,1):
            ex,ey=T+q*11,-1;r=6.2
            P=[(ex+r*math.cos(t),ey+r*math.sin(t)) for t in np.linspace(0,2*math.pi,29)[:-1]]
            def inn():
                ell(ex+look[0]*r,ey+look[1]*r,2.5,3.8,INK);ell(ex+look[0]*r-.8,ey+look[1]*r-1.4,.8,.8,WHITE)
                if lid:blob([(ex-9,ey-9),(ex+9,ey-9),(ex+9,ey-r+lid*2*r),(ex-9,ey-r+lid*2*r)],GING if q>0 else FUR,sm=False);ink([(ex-8,ey-r+lid*2*r),(ex+8,ey-r+lid*2*r)],1.5,taper=(0,0))
            shape(P,'#CFE58A',1.3,False,inn)
        shape([(T-3,5),(T+3,5),(T,8.5)],PINK,1.1,False)
        if whistle:shape([(T-2.4,13),(T,10.6),(T+2.4,13),(T,15.6)],'#6B1F2B',1.1)
        else:ink([(T-7,11),(T-3,13),(T,9),(T+3,13),(T+7,11)],1.3)
        for q in(-1,1):
            for b in(6,10):ink([(T+q*14,b),(T+q*36,b-4+(b-6)*1.8)],.9)
def cat(x,y,k=1,look=(0,0),lid=.45,paw=None,deg=0,turn=0,whistle=0,hat=0,flip=1):
    with at(x,y,k,0,flip):
        tube([(24,-8),(48,-6),(58,-20),(50,-34)],7,5,GING,1.6)
        def sh():blob([(50,-70),(26,-50),(30,-10),(-20,2),(50,8)],FUR2,.9);blob([(18,-62),(40,-52),(44,-26),(28,-30)],GING)
        shape([(0,-74),(22,-66),(36,-38),(40,-12),(28,1),(0,3),(-28,1),(-38,-12),(-34,-38),(-20,-66)],FUR,1.7,inner=sh)
        for q in((1,) if paw else(-1,1)):shape([(q*4,-30),(q*3,-2),(q*9,3),(q*17,2),(q*18,-6),(q*15,-30)],FUR,0);ink([(q*4,-26),(q*3,-2),(q*9,3),(q*17,2),(q*18,-6),(q*16,-22)],1.5);[ink([(q*(7+a),-2),(q*(7+a),2)],.9) for a in(0,4,8)]
        cathead(0,-86,1,deg,look,lid,turn,whistle)
        if paw:
            tube(paw,8.5,7.5,FUR,1.6,None);px,py=paw[0];ell(px+3,py-5,9.5,9,FUR);e=paw[-1];[ink([(e[0]-6,e[1]-2+a),(e[0]-9,e[1]-2+a)],1) for a in(0,4)]
        if hat:slipper(-2,-111,1.35,-8)
# ---------------------------------------------------------------- place
def scale_(x,y,k=1,n='82'):
    with at(x,y,k):
        ell(4,9,62,9,SH);shape([(-52,-8),(52,-8),(62,5),(-62,5)],NAVY,1.7,False);blob([(-50,-7),(-12,-7),(-22,4),(-60,4)],NAVY3,.7,False);shape([(-62,5),(62,5),(60,11),(-60,11)],NAVY2,1.6,False)
        shape([(-15,-2),(15,-2),(17,4.4),(-17,4.4)],LCD,1.1,False)
def bathroom(drip=1):
    col(PAPER);c.paint();c.rectangle(0,0,W,392);col(WALL);c.fill()
    # tiles
    for yy in range(224,392,24):ink([(0,yy),(W,yy)],.8,TILE,(0,0),False)
    for r_,yy in enumerate(range(224,392,24)):
        for xx in range(-12+(r_%2)*16,W,32):ink([(xx,yy),(xx,yy+24)],.8,TILE,(0,0),False)
    random.seed(4)
    for _ in range(9):
        xx=-12+32*random.randrange(11);r_=random.randrange(7);blob([(xx+(r_%2)*16+1,225+24*r_),(xx+(r_%2)*16+31,225+24*r_),(xx+(r_%2)*16+31,247+24*r_),(xx+(r_%2)*16+1,247+24*r_)],TILE,.45,False)
    c.rectangle(0,216,W,8);col('#8FB5B3');c.fill();ink([(0,216),(W,216)],1,'#5F8785',(0,0),False);ink([(0,224),(W,224)],1,'#5F8785',(0,0),False)
    # window
    shape([(236,92),(326,92),(326,190),(236,190)],WHITE,1.4,False,line='#5F7F83');shape([(243,99),(319,99),(319,183),(243,183)],'#BFE0EE',1.1,False,lambda:(ell(262,166,26,18,'#A6CDB4'),ell(300,172,32,22,'#8FBFA6'),blob([(286,99),(302,99),(262,183),(246,183)],WHITE,.45,False)),'#5F7F83')
    ink([(281,99),(281,183)],3,WHITE,(0,0),False);shape([(230,190),(332,190),(332,197),(230,197)],WHITE,1.3,False,line='#5F7F83')
    shape([(300,189),(302,176),(318,176),(320,189)],'#E0785A',1.2,False);[ink([(310,176),(310+a*.6,160),(310+a,150+abs(a)*.5)],3,'#4E9B76') for a in(-13,-5,4,13)]
    # mirror + sink
    ell(67,172,37,46,'#8FB5B3',1,1.4);ell(67,172,32,41,'#DDEFF2',1,1.1);blob([(52,140),(62,136),(48,200),(42,186)],WHITE,.8);blob([(74,138),(79,140),(62,208),(57,206)],WHITE,.8)
    c.rectangle(0,392,W,H);grad(0,392,0,640,[(0,'#DDE4DD'),(.5,FLOOR),(1,FLOOR)]);c.fill()
    for a in range(-6,8):ink([(180+a*44,392),(180+a*112,640)],.8,'#CBD6CF',(0,0),False)
    for b in(404,424,456,506,580):ink([(0,b),(W,b)],.8,'#CBD6CF',(0,0),False)
    c.rectangle(0,384,W,9);col(WHITE);c.fill();ink([(0,384),(W,384)],1,'#5F8785',(0,0),False);ink([(0,393),(W,393)],1.3,'#5F8785',(0,0),False)
    shape([(56,300),(80,300),(78,396),(90,403),(46,403),(58,396)],WHITE,1.5,False,lambda:blob([(70,290),(92,290),(92,410),(72,410)],'#C6D3D6',.9,False))
    shape([(20,276),(114,276),(110,296),(92,310),(42,310),(24,296)],WHITE,1.6,inner=lambda:blob([(18,296),(118,286),(110,316),(30,316)],'#C6D3D6',.9));shape([(16,270),(118,270),(118,280),(16,280)],WHITE,1.5,False)
    tube([(66,270),(66,252),(76,246),(84,254)],3.6,3.2,STEEL,1.4);tube([(56,250),(66,248)],2.5,2.5,STEEL,1.2)
    if drip:shape([(84,259),(86.6,264),(84,267),(81.4,264)],'#6FB8DC',1)
    shape([(28,270),(29,254),(39,254),(40,270)],'#F2B84B',1.3,False);ink([(33,254),(30,238)],2.2,'#D8343F');ink([(36,254),(39,240)],2.2,'#3E7FB8')
    # towel + rail
    ink([(134,262),(196,262)],3,STEEL,(0,0),False)
    shape([(144,260),(184,260),(185,330),(143,330)],'#7F6FB5',1.4,False,lambda:(blob([(170,255),(190,255),(190,335),(174,335)],'#61539A',1,False),[blob([(140,b),(190,b),(190,b+4),(140,b+4)],'#C6BCE6',1,False) for b in(312,320)]))
    # tub
    shape([(264,322),(372,322),(372,408),(286,408),(270,372)],WHITE,1.6,False,lambda:blob([(262,370),(372,360),(372,412),(280,412)],'#C6D3D6',.9,False));shape([(256,314),(372,314),(372,325),(256,325)],WHITE,1.6,False)
    for a,b,r in((290,309,8),(304,304,11),(320,308,9),(336,302,12),(353,308,9)):ell(a,b,r,r*.9,'#F4FBFF',1,1);ell(a-r*.3,b-r*.3,r*.2,r*.2,WHITE)
    ell(180,486,128,30,'#A9C9D8');ell(180,484,122,27,'#C7DFE8')
    for i in range(46):t=i/46*2*math.pi;ink([(180+124*math.cos(t),485+28*math.sin(t)),(180+130*math.cos(t),486+32*math.sin(t))],1.2,'#8AB0C2')
def paperbg(top='#E6EEEA',bot='#E6EEEA'):c.rectangle(0,0,W,H);grad(0,0,0,H,[(0,top),(1,bot)]);c.fill()
def brush(x0,y0,x1,y1,w,color,a,seed,n=26):
    random.seed(seed);d=np.array([x1-x0,y1-y0],float);L=np.hypot(*d);u=d/L;nn=np.array([-u[1],u[0]])
    for i in range(n):
        o=random.gauss(0,w/3);s,e=random.uniform(-.05,.25),random.uniform(.7,1.05);p=np.array([x0,y0])+nn*o;q=[p+u*L*(s+(e-s)*t)+nn*random.uniform(-1.5,1.5) for t in(0,.33,.66,1)]
        c.push_group();ink(q,random.uniform(w*.05,w*.2),color);c.pop_group_to_source();c.paint_with_alpha(a)
# ---------------------------------------------------------------- frames
def b1():
    bathroom();ell(262,488,40,7,SH);cat(258,482,.92,look=(-.3,.1),paw=[(-20,-44),(-34,-22),(-42,-3)],flip=1)
    scale_(170,480,1.0);man(164,482,1.28,'proud',(-.05,.55),L=[(-27,-114),(-52,-92),(-40,-72)],R=[(27,-114),(52,-92),(40,-72)],Lh=(1,0),Rh=(1,0),deg=3)
    # the paw goes over the scale edge
    with at(258,482,.92):tube([(-22,-42),(-34,-22),(-44,-4)],8.5,7.5,FUR,1.6);ell(-19,-45,9.4,9,FUR);[ink([(-50,-6+a),(-53,-6+a)],1) for a in(0,4)]
def rr(x0,y0,x1,y1,r):return [(a+r*math.cos(t),b+r*math.sin(t)) for a,b,s in((x1-r,y0+r,-.5),(x1-r,y1-r,0),(x0+r,y1-r,.5),(x0+r,y0+r,1)) for t in np.linspace(s*math.pi,(s+.5)*math.pi,9)]
def b2():
    paperbg('#DCE7E3','#EDF2EE')
    for a in range(-2,9):ink([(a*60-20,0),(a*60-20,640)],1,'#CBD9D4',(0,0),False);ink([(0,a*76+30),(360,a*76+30)],1,'#CBD9D4',(0,0),False)
    shape(rr(52,176,332,526,24),(.12,.16,.25,.2),0,False);shape(rr(40,164,320,510,24),NAVY,2.6,False,lambda:(blob([(30,150),(150,150),(60,520),(30,520)],NAVY3,.55,False),blob([(36,486),(330,486),(330,520),(36,520)],NAVY2,1,False)))
    shape([(112,190),(248,190),(252,196),(252,282),(248,288),(112,288),(108,282),(108,196)],NAVY2,2,False);shape([(118,197),(242,197),(242,281),(118,281)],LCD,1.6,False,lambda:blob([(118,197),(168,197),(138,281),(118,281)],WHITE,.35,False));digits('82',146,211,56)
    for a in range(5):ink([(76,330+a*28),(150,330+a*28)],1.6,NAVY3,(0,0),False);ink([(210,330+a*28),(284,330+a*28)],1.6,NAVY3,(0,0),False)
    for q in(-1,1):
        with at(180+q*62,452,1.5,0,q):
            shape([(-26,90),(-23,10),(-25,-26),(-16,-52),(8,-58),(25,-44),(27,-10),(24,30),(26,90)],SKIN,1.7,inner=lambda:blob([(14,-60),(34,-50),(34,90),(12,90),(18,10)],SKIN2,.7))
            for i,(a,b,r) in enumerate([(-15,-58,11.5),(1,-66,7.6),(12,-62,6.8),(21,-54,6.2),(28,-43,5.6)]):
                ell(a,b,r,r*1.12,SKIN,1,1.6);shape([(a-r*.55,b-r*.25),(a,b-r*.85),(a+r*.55,b-r*.25),(a,b-r*.05)],'#FCEDE2',1);blob([(a-r*.75,b+r*.8),(a+r*.75,b+r*.8),(a+r*.7,b+r*1.6),(a-r*.7,b+r*1.6)],SKIN)
            for a in(-10,-4,2,8):ink([(a,-22+abs(a)),(a+3,-15+abs(a))],1.1)
    shape([(-20,640),(10,574),(90,540),(180,532),(270,540),(350,574),(380,640),(180,700)],RED,2.4,inner=lambda:(blob([(180,530),(230,540),(210,660),(150,660)],RED2,.8),blob([(300,540),(380,560),(380,660),(290,660)],RED2,.8)))
    shape([(118,566),(180,560),(246,566),(250,600),(180,596),(112,600)],RED2,2);shape([(160,556),(202,556),(206,606),(158,606)],RED3,2)
def b3():
    paperbg('#F6C9C6','#F9E3DC')
    with at(180,330):
        for i in range(30):
            a=i*2*math.pi/30+.05;r=190+18*(i%3);blob([(r*math.cos(a),r*1.25*math.sin(a)),(460*math.cos(a-.022),460*math.sin(a-.022)),(460*math.cos(a+.022),460*math.sin(a+.022))],RED,.55,False)
    shape([(60,700),(66,560),(110,500),(250,500),(294,560),(300,700)],RED,2.4,inner=lambda:blob([(220,490),(310,540),(310,700),(240,700)],RED2,.8));shape([(134,470),(226,470),(180,610)],SKIN,2,False,lambda:blob([(196,466),(230,466),(180,612)],SKIN2,.6,False));shape([(136,486),(112,500),(172,640),(184,606)],RED3,2,False);shape([(224,486),(248,500),(188,640),(176,606)],RED3,2,False)
    head(180,330,3.5,'shock',(0,.1),0,red=1,w=1.1)
    for a,b,r in((62,236,1.5),(302,220,1.3),(300,290,1.6)):
        with at(a,b,r):shape([(0,-11),(6,2),(0,8),(-6,2)],'#8FD0EC',1.4,inner=lambda:ell(-2,2,1.4,2.4,WHITE))
def b4():
    bathroom();ell(262,488,40,7,SH);cat(258,482,.92,look=(-.2,.1),lid=.55,hat=1)
    scale_(170,480,1.0);man(164,482,1.28,'rage',(.0,.35),robe=0,shoes=0,L=[(-25,-114),(-48,-124),(-58,-150)],R=[(25,-114),(46,-102),(50,-122)],Lh=(0,0),Rh=(1,0),sweat=1)
    with at(258,482,.92):tube([(-22,-42),(-34,-22),(-44,-4)],8.5,7.5,FUR,1.6);ell(-19,-45,9.4,9,FUR);[ink([(-50,-6+a),(-53,-6+a)],1) for a in(0,4)]
    # robe in the air
    with at(92,138,1.0,-24):
        shape([(-14,-40),(14,-40),(30,-30),(58,-52),(68,-36),(38,-6),(42,34),(20,46),(2,36),(-22,50),(-42,34),(-34,-4),(-64,-22),(-56,-40),(-30,-30)],RED,1.8,inner=lambda:(blob([(20,-40),(70,-60),(60,60),(20,60),(26,0)],RED2,.8),blob([(-10,0),(-2,60),(-20,60)],RED2,.8)));shape([(-14,-41),(0,-34),(14,-41),(4,10),(-4,10)],RED2,1.5);tube([(-34,8),(0,14),(38,8)],3.4,3.4,RED3,1.3);tube([(36,8),(56,20),(52,40)],3,3,RED3,1.3)
    slipper(66,356,1.5,-38);[ink(q,1.5) for q in([(92,366),(104,374)],[(86,378),(96,388)])]
    with at(290,250,1.25,30):shape([(-5,-22),(5,-22),(5,22),(-5,22)],'#7A4B33',1.4,False);ell(0,0,10,10,STEEL,1,1.5);ell(0,0,7,7,WHITE,1,1);ink([(0,0),(0,-5)],1.2);ink([(0,0),(4,1)],1.2)
    [ink(q,1.5) for q in([(272,272),(262,284)],[(284,280),(278,292)],[(128,196),(136,210)],[(110,206),(116,220)])]
def b5():
    paperbg('#CFE3EE','#EAF3F2')
    shape([(66,700),(72,590),(118,528),(242,528),(288,590),(294,700)],SKIN,2.4);shape([(110,700),(92,600),(122,530),(146,566),(180,580),(214,566),(238,530),(268,600),(250,700)],WHITE,2.2,inner=lambda:blob([(220,520),(290,560),(290,700),(240,700)],'#C9D3DA',.8))
    head(180,392,3.1,'pain',(.12,-.8),-2,pluck=2,red=1,w=1.15)
    # the one hair, stretched, with two fingers
    ink([(207,276),(216,246),(222,212)],3.6,taper=(0,0));shape([(200,280),(207,262),(215,279)],SKIN,1.8);ink([(199,281),(216,281)],5,SKIN,(0,0))
    with at(232,196,1.0):
        shape([(140,-70),(60,-34),(36,-30),(20,-14),(30,24),(60,34),(150,24)],SKIN,2.2,inner=lambda:blob([(40,14),(160,6),(160,50),(30,50)],SKIN2,.7))
        tube([(48,-20),(18,-30),(-8,6)],12,8.5,SKIN,2.1);tube([(44,22),(14,32),(-12,17)],12,9,SKIN,2.1);shape([(-13,1),(-4,-5),(0,4),(-8,12)],'#FCEDE2',1.4);tube([(62,26),(44,44),(26,40)],10,8,SKIN,2);blob([(50,-28),(66,-20),(70,26),(50,20),(40,0)],SKIN)
    for a,b,r in((86,412,1.5),(284,420,1.7)):
        with at(a,b,r):shape([(0,-12),(5,1),(0,7),(-5,1)],'#8FD0EC',1.4,inner=lambda:ell(-1.6,2,1.3,2.2,WHITE))
    for t in(-2.5,-2.0,-1.5):ink([(214+34*math.cos(t),238+30*math.sin(t)),(214+50*math.cos(t),238+46*math.sin(t))],2.2)
def b6():
    c.rectangle(0,0,W,H);grad(0,0,0,H,[(0,'#0F1230'),(.55,'#3A1440'),(1,'#A3243C')]);c.fill()
    g=cairo.RadialGradient(180,300,10,180,300,250);g.add_color_stop_rgba(0,1,.62,.42,.85);g.add_color_stop_rgba(.4,.9,.25,.3,.5);g.add_color_stop_rgba(1,.3,.05,.2,0);c.set_source(g);c.paint()
    for i in range(22):
        a=i*2*math.pi/22+.1;brush(180+150*math.cos(a),300+180*math.sin(a),180+420*math.cos(a),300+470*math.sin(a),22,'#0B0C22' if i%2 else '#E5484D',.5,i,12)
    brush(-20,560,380,540,70,'#0B0C22',.9,50,60)
    with at(180,612,1.0):
        # low angle: heavy legs, wide body, small head far up
        for q in(-1,1):
            tube([(q*40,-190),(q*66,-110),(q*62,-20)],38,26,SKIN,2.8,None);blob([(q*78,-170),(q*96,-110),(q*82,-30),(q*70,-60),(q*82,-110)],SKIN2,.9);ink([(q*50,-120),(q*58,-108),(q*70,-108)],2)
            shape([(q*30,-14),(q*60,-34),(q*98,-14),(q*104,12),(q*40,14)],SKIN,2.6)
            for i,(a,rad) in enumerate([(44,13),(62,10),(76,9),(88,8),(98,7)]):ell(q*a,8,rad,rad*.9,SKIN,1,2.2);shape([(q*a-rad*.5,7),(q*a,2),(q*a+rad*.5,7),(q*a,11)],'#FCEDE2',1.1)
        shape([(-78,-236),(-86,-196),(-80,-150),(-10,-140),(0,-160),(10,-140),(80,-150),(86,-196),(78,-236)],WHITE,2.6,inner=lambda:[blob([(a,-250),(a+12,-250),(a+16,-130),(a+2,-130)],'#6FB4D8',sm=False) for a in range(-96,100,28)])
        for q in(-1,1):
            tube([(q*62,-330),(q*104,-352),(q*96,-428)],25,17,SKIN,2.6);blob([(q*72,-318),(q*112,-336),(q*122,-360),(q*104,-352),(q*80,-338)],SKIN2,.95);ink([(q*88,-362),(q*98,-372),(q*96,-386)],2)
        shape([(-50,-352),(-74,-334),(-70,-290),(-88,-240),(-70,-216),(0,-206),(70,-216),(88,-240),(70,-290),(74,-334),(50,-352),(0,-338)],WHITE,2.8,inner=lambda:(blob([(30,-350),(100,-340),(100,-200),(40,-200),(56,-270)],'#B9C3D2',.95),blob([(-60,-238),(0,-226),(60,-238),(0,-216)],'#B9C3D2',.9)))
        shape([(-30,-358),(30,-358),(24,-326),(0,-316),(-24,-326)],SKIN,2.2)
        head(0,-392,1.45,'rage',(0,-.1),0,hairs=2,red=1,w=1.7)
        pass
    # mop with two buckets of water
    ink([(-6,186),(366,174)],9.5,INK,(0,0),False);ink([(-6,186),(366,174)],6,'#D9A066',(0,0),False);ink([(-6,184.6),(366,172.6)],1.6,'#F3CB95',(0,0),False)
    for q in(-1,1):
        with at(180+q*97,181,1.6):hand(0,0,1.25,0,q,1)
    for x_,y_,t in((42,190,-9),(318,180,9)):
        with at(x_,y_,1,t):
            ink([(-27,34),(0,-6),(27,34)],2.6,STEEL,(0,0));shape([(-31,34),(31,34),(24,92),(-24,92)],'#2E8FA3',2.4,False,lambda:(blob([(8,30),(34,30),(34,96),(6,96)],'#1C6478',.95,False),blob([(-26,38),(-18,38),(-15,90),(-21,90)],'#8FD6E0',.8,False)));ell(0,34,31,7,'#8FD6E0',1,2.2)
        random.seed(int(x_))
        for _ in range(9):
            a=random.uniform(-2.8,-.4);r=random.uniform(30,66);px,py=x_+r*math.cos(a)*.9,y_+34+r*math.sin(a)*.9
            with at(px,py,random.uniform(.6,1.3),math.degrees(a)+90):shape([(0,-8),(4,2),(0,6),(-4,2)],'#A9E4F2',1.3)
    for a,b in((112,262),(254,250),(98,330),(268,340),(120,226)):
        with at(a,b,1.1):shape([(0,-9),(4,1),(0,6),(-4,1)],'#D5F2FA',1.3)
def low(paw,n):
    c.rectangle(0,0,W,300);grad(0,0,0,300,[(0,'#C2D9D5'),(1,'#D7E6E2')]);c.fill()
    for a in range(-1,6):
        for b in range(5):ink([(a*80+(b%2)*40,b*62-20),(a*80+(b%2)*40,b*62+42)],1.2,'#AECAC5',(0,0),False)
    for b in range(5):ink([(0,b*62-20),(360,b*62-20)],1.2,'#AECAC5',(0,0),False)
    c.rectangle(0,286,W,14);col(WHITE);c.fill();ink([(0,286),(360,286)],1.4,'#5F8785',(0,0),False);c.rectangle(0,300,W,400);grad(0,300,0,640,[(0,'#CFDAD3'),(.4,FLOOR),(1,FLOOR)]);c.fill();ink([(0,300),(360,300)],1.6,'#5F8785',(0,0),False)
    for a in range(-4,6):ink([(180+a*60,300),(180+a*190,640)],1,'#C3D0C8',(0,0),False)
    for b in(322,364,440,560):ink([(0,b),(360,b)],1,'#C3D0C8',(0,0),False)
    # cat behind on the right, only its chest is in the picture
    shape([(258,-20),(246,60),(236,170),(240,330),(262,356),(400,356),(400,-20)],FUR,2.6,inner=lambda:(blob([(330,-30),(400,-30),(400,360),(300,360),(340,180)],FUR2,.95),blob([(322,20),(400,0),(400,150),(350,140)],GING)))
    [ink([(268+a,60+b),(272+a,74+b)],1.6,'#A9B0C6') for a,b in((0,0),(16,20),(4,48),(26,66),(10,100))]
    shape([(296,240),(290,340),(300,364),(340,366),(352,350),(346,240)],FUR,0);ink([(296,250),(290,340),(300,364),(340,366),(352,350),(347,262)],2.4);[ink([(a,346),(a,362)],1.8) for a in(312,326)]
    # legs
    for x_ in(84,172):
        tube([(x_,-30),(x_+3,110),(x_,262)],33,25,SKIN,2.6);blob([(x_+14,-30),(x_+31,-30),(x_+30,110),(x_+22,250),(x_+12,250),(x_+20,110)],SKIN2,.65)
        random.seed(x_)
        for _ in range(15):a=random.uniform(-22,20);b=random.uniform(10,220);ink([(x_+a,b),(x_+a+4,b+9)],1.3)
    # scale
    ell(158,424,172,20,SH);shape([(26,300),(270,300),(306,344),(-10,344)],NAVY,2.6,False,lambda:blob([(26,298),(110,298),(70,346),(-14,346)],NAVY3,.6,False))
    for x_ in(84,172):
        q=-1 if x_<120 else 1
        shape([(x_-28,250),(x_+28,250),(x_+34,290),(x_+40,322),(x_+30,336),(x_-30,336),(x_-40,322),(x_-34,290)],SKIN,2.5,inner=lambda:blob([(x_+14,250),(x_+50,250),(x_+50,340),(x_+18,340)],SKIN2,.6));blob([(x_-23,236),(x_+23,236),(x_+25,262),(x_-25,262)],SKIN)
        for i,(a,r) in enumerate([(-26,13),(-6,9.5),(9,8.6),(22,8),(33,7)]):
            a=a if q>0 else -a;ell(x_+a,331,r,r*.92,SKIN,1,2.1);shape([(x_+a-r*.5,330),(x_+a,325-r*.2),(x_+a+r*.5,330),(x_+a,334)],'#FCEDE2',1.1)
    shape([(-10,344),(306,344),(302,412),(-6,412)],NAVY2,2.8,False,lambda:blob([(-10,344),(306,344),(306,352),(-10,352)],NAVY3,.8,False))
    ok=n=='74';shape([(84,354),(214,354),(214,406),(84,406)],LCD if not ok else '#FFF1A8',2.2,False,lambda:blob([(84,354),(130,354),(108,406),(84,406)],WHITE,.35,False));digits(n,120,362,36)
    if paw:tube([(272,180),(262,262),(252,322)],27,23,FUR,2.6);blob([(254,150),(300,150),(296,220),(248,220)],FUR);[ink([(a,328),(a-1,344)],2.2) for a in(240,252,264)];blob([(281,200),(290,200),(281,300),(271,330),(268,330)],FUR2,.95)
    else:
        tube([(286,170),(262,206),(214,214)],27,23,FUR,2.6);blob([(270,132),(312,140),(306,190),(272,190)],FUR);ell(206,216,8,7,PINK);[ell(a,b,3.6,3.2,PINK) for a,b in((196,206),(204,200),(214,199))]
        for q in([(250,300),(246,282)],[(262,304),(264,284)],[(238,304),(230,288)]):ink(q,2.4)
def b7():
    with at(-8,-22,1.12):low(1,'82')
def b8():
    with at(-8,-22,1.12):low(0,'74')
def b9():
    bathroom();ell(262,488,40,7,SH);cat(258,482,.92,look=(.75,-.5),lid=.12,turn=1,deg=8,whistle=1)
    scale_(170,480,1.0);man(164,482,1.28,'glare',(.72,.3),robe=0,shoes=0,hairs=2,face=1,L=[(-25,-114),(-40,-94),(-39,-68)],R=[(25,-114),(39,-94),(37,-68)],Lh=(1,0),Rh=(1,0),deg=4)
    with at(258,482,.92):tube([(-22,-42),(-34,-22),(-44,-4)],8.5,7.5,FUR,1.6);ell(-19,-45,9.4,9,FUR);[ink([(-50,-6+a),(-53,-6+a)],1) for a in(0,4)]
    for x_,y_,k in((300,350,1.1),(318,326,1.35)):
        with at(x_,y_,k):ell(0,0,3.6,2.8,INK);ink([(3,0),(3,-15)],1.5,taper=(0,0));ink([(3,-15),(9,-10)],2.2,taper=(0,1))
def b10():
    paperbg('#2A1238','#C22B3E')
    for i in range(34):
        a=i*2*math.pi/34;blob([(180+150*math.cos(a),300+190*math.sin(a)),(180+560*math.cos(a-.035),300+560*math.sin(a-.035)),(180+560*math.cos(a+.035),300+560*math.sin(a+.035))],'#F0545A' if i%2 else '#16091F',.75,False)
    with at(176,268,4.0):
        for a,b in((-7,-9),(0,1)):ink([(a,-37),(a+b*.5,-45),(a+b*1.5-1,-51)],1.9,taper=(0,1))
        for q in(-1,1):shape([(q*30,-10),(q*36,-14),(q*41,-4),(q*37,6),(q*30,6)],'#EE8F80',1.2)
        shape([(0,-39),(22,-34),(33,-14),(35,10),(31,42),(16,60),(0,63),(-16,60),(-31,42),(-35,10),(-33,-14),(-22,-34)],'#F39A86',1.2,inner=lambda:blob([(40,-40),(22,-12),(27,30),(10,64),(44,66)],'#CF5F5C',.7))
        for q in(-1,1):eye(q*13.4,-12,13,(-.0+.18,.35),.11,0,red=1,w=1)
        for q in(-1,1):ink([(q*3,-23),(q*13,-31),(q*25,-33)],4.4,'#3A2A2C')
        shape([(-21,14),(-9,6),(9,6),(21,14),(24,34),(16,52),(0,56),(-16,52),(-24,34)],'#5A1322',1.3,inner=lambda:(shape([(-15,48),(-9,38),(0,41),(9,38),(15,48),(10,60),(-10,60)],'#E8707C',.8),shape([(-3,20),(0,17),(3,20),(2.4,28),(0,30),(-2.4,28)],'#E8707C',.8),blob([(-22,4),(22,4),(22,13),(-22,13)],WHITE,sm=False),ink([(-22,13),(22,13)],.8,taper=(0,0)),[ink([(a,5),(a,13)],.6,taper=(0,0)) for a in(-14,-7,0,7,14)]))
        shape([(-7,1),(-3,-5),(4,-5),(8,2),(1,8)],'#EE7F70',1.1)
        pass
    ell(262,536,62,8,(0,0,0,.35));cat(256,532,1.12,look=(0,0),lid=.6)
FR=[b1,b2,b3,b4,b5,b6,b7,b8,b9,b10]
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True)
    for i in(map(int,sys.argv[2:]) if len(sys.argv)>2 else range(1,11)):
        c.save();paperbg();FR[i-1]();c.restore();S.flush()
        a=np.ndarray((H*K,W*K,4),np.uint8,S.get_data())[:,:,[2,1,0]];Image.fromarray(a).resize((1080,1920),Image.LANCZOS).save(f'{out}/{i:02d}.png')
