"""The Stare: full animation, 552 frames at 24 fps.  python anim.py OUTDIR [scale 2|6] [first last]"""
import sys,os
D_=os.path.dirname(os.path.abspath(__file__));SCALE=int(os.environ.get('K','6'))
_s=open(os.path.join(D_,'panels.py')).read().split("names=[n for n")[0].replace("os.path.dirname(os.path.abspath(__file__))",repr(D_))
# ---- load the approved drawings; small hooks for motion
_rig=open(os.path.join(D_,'rig.py')).read()
def swap(a,b):
    global _rig
    assert _rig.count(a)==1,(_rig.count(a),a[:50]);_rig=_rig.replace(a,b)
swap("if refl and i==0:","if callable(refl) and i==0:refl(a)\n        elif refl and i==0:")
swap("elif refl!=1 or i:","elif not refl or i:")
swap("place(x0,318,1);w=1.5\n    ell(100,1,110,5,SH)","place(x0,318+BDY[0],1);w=1.5\n    ell(100,1-BDY[0],110,5,SH)")
_rig=_rig.replace("a+39.3,-76.7,1),(a+.7,-76.7,1)","a+39.3,-75.6,1),(a+.7,-75.6,1)")
swap("def bus(","BDY=[0]\ndef bus(")
swap("goose2(x0+a+8,318-52,.92);place(x0,318,1)","B('goose',0);goose2(x0+a+8,318-52,.92);place(x0,318+BDY[0],1)")
_i=_s.index("exec(open(");_j=_s.index("\n",_i)
exec(_s[:_i])
if SCALE!=6:                                               # quick preview size
    _d=open(os.path.join(CAST,'draw.py')).read()
    _o=open
    def open(p,*a,**k):
        if os.path.basename(str(p))=='draw.py':
            import io;return io.StringIO(_d.replace("K=6;",f"K={SCALE};"))
        return _o(p,*a,**k)
exec(_rig)
# ---- line wobble: every element owns its noise, so a still character is really still
NS=[0];NC=[0]
def noise(n,step,wl):
    NC[0]+=1;g=np.random.default_rng((NS[0],NC[0]));m=int(n*step/wl)+4;k=g.normal(size=max(m,40));k=(k-k.mean())/(k.std()+1e-6);x=np.arange(n)*step/wl
    return np.interp(x,np.arange(len(k)),k)
EL_ID=dict(ground=1,goose=2,man=3,lead=4,bus=5,fx=6,hand=7)
def B(el,seed=0):NS[0]=EL_ID[el]*100+seed;NC[0]=0
exec(_s[_j+1:])
# ---- timing helpers
lin=lambda t:t
eo=lambda t:1-(1-t)**3
ei=lambda t:t**2.4
io=lambda t:t*t*(3-2*t)
snap=lambda t:min(1,t*1.6)
def kf(f,*K_):
    """keys: (frame, value, ease into this key)"""
    if callable(K_[-1]):K_=(*K_[:-2],(*K_[-2][:2],K_[-1]))  # a trailing ease belongs to the last key
    if f<=K_[0][0]:return np.array(K_[0][1],float)
    for a,b in zip(K_,K_[1:]):
        if f<=b[0]:
            e=b[2] if len(b)>2 else io;t=e((f-a[0])/(b[0]-a[0]));return np.array(a[1],float)*(1-t)+np.array(b[1],float)*t
    return np.array(K_[-1][1],float)
two_=lambda f:f-f%2
boil=lambda f:(f//2)%3
def armto(s,h,dx=0,dy=6):
    return [tuple(s),((s[0]+h[0])/2+dx,(s[1]+h[1])/2+dy),tuple(h)]
def pts(P):return [tuple(p) for p in np.asarray(P)]
def G(f,**k):
    B('ground',(f//12)%3);ground()
def M(f,*a,**k):B('man',k.pop('seed',0));man(*a,**k)
def L(f,*a,still=0,**k):B('lead',0 if still else boil(f));boy(*a,**k)
def GO(*a,**k):B('goose',0);goose2(*a,**k)
def BU(*a,**k):B('bus',0);bus(*a,**k)
def drop(x,y,s):
    rot(x,y,0);shape([(0,-6*s,1),(2.7*s,0),(0,3*s),(-2.7*s,0)],PAPER,1);off()
NECK3=((11,-33),(12.5,-45),(14,-54));NECK5=((11,-33),(12,-39),(12.5,-45),(13.3,-50),(14,-54));HD0=(17.5,-60,0)
# ================================================================= shots
def S01(f):
    cam(4.7,184,347);GO(GX,GY)
    p=kf(f,(21,(1.5,.5)),(33,(-5.2,1.6),ei))
    L(f,BX,BY,EYE(tuple(p),stretch=4),near=((-10,-46),(-14,-42),(-22,-46)),sand=(-31,-57,-4),after=mouth_bite,far=((14,-48),(12,-41),(4,-39)),fh=None)
def S02(f):
    cam(*LOCK);G(f);M(f,44,336);GO(GX,GY);g=two_(f)
    sd=kf(g,(48,(-31,-57,-4)),(58,(-18,-38,-4),eo));nr=kf(g,(48,((-10,-46),(-14,-42),(-22,-46))),(58,((-10,-47),(-13,-38),(-15,-34)),eo))
    lid=kf(f,(60,-.75),(64,-.1))
    e=EYE((-5.2,1.6),stretch=4) if f<50 else dict(E['suspicious'],p=(-4.6,2.6),lid=((lid,.02),(lid,-.02)))
    L(f,BX,BY,e,near=pts(nr),sand=tuple(sd),after=mouth_bite if f<50 else None,lean=float(kf(g,(48,.05),(60,0),eo)))
SX=lambda f:kf(f,(72,(-18,-40,-4)),(76,(28,-48,10),eo),(78,(24,-47,8)),(81,(24,-47,8)),(85,(-31,-45,-8),eo),(87,(-27,-44,-6)),(88,(-19,-44,-3),snap),(90,(-27,-44,-6),eo))
def arcs(cur,pre,ox,oy,n=3):
    v=np.hypot(cur[0]-pre[0],cur[1]-pre[1])
    if v<5:return
    B('fx',int(v)%3);sg=np.sign(cur[0]-pre[0])
    for q in(-6,0,6)[:n]:line([(ox+cur[0]-sg*(17+abs(q)),oy+cur[1]+q),(ox+cur[0]-sg*(17+v*1.1),oy+cur[1]+q+1)],1.3)
def S03(f):
    camp(2.15,182,352,-.1);G(f);M(f,47,348)
    s=SX(f);u=float(np.clip((SX(f-2)[0]+2)/26,-1.15,1.15))
    nk=lambda u:(np.array(NECK3)+(np.array(((0,0),(4.5,-1),(7,-2)))*u if u>0 else np.array(((-1,0),(-6,0),(-8,0)))*-u))
    hd=(17.5+8.5*u,-60-2*max(u,0),4*u);GO(GX,GY,neck=pts(nk(u)),hd=hd)
    r=s[0]>13
    near=armto((-10,-47),(s[0]-3,s[1]+7) if s[0]<12 else (10,-38),-3,7);far=armto((12,-48),(s[0],s[1]+5) if s[0]>2 else (6,-36),4,5)
    arcs(s,SX(f-1),BX,BY)
    L(f,BX,BY,dict(E['suspicious'],p=(-4.4,2.4)),sand=tuple(s),sfar=int(r),near=near,far=far,lean=float(s[0])*.005)
def S03b(f):
    cam(1.45,152,322);S2='#C0C0AE';B('ground',0)
    line([(14,196),(120,190),(290,184)],1.1);line([(14,206),(150,199),(290,194)],1);line([(60,470),(66,468)],1);line([(238,250),(246,249)],1)
    A0=math.atan2(-8,-12)
    def off_(f):                                           # sandwich offset from its final place
        if f>=104:return np.array({104:(3,-2),105:(-1,1)}.get(int(f),(0,0)),float)
        a=A0-(104-f)*math.radians(60);r=22;return np.array((r*math.cos(a)-r*math.cos(A0),r*.95*math.sin(a)-r*.95*math.sin(A0)))
    o=off_(f);h=off_(max(92,f-2))*.85
    for a,b,p,q in((62,268,27,23),(98,394,30,17),(226,350,34,24),(172+o[0],328+o[1],15,12)):ell(a+7,b+8,p,q,S2)
    B('man',0)
    shape([(34,258),(56,246),(80,250),(90,266),(78,280),(48,280),(34,270)],CO,1.5);shape([(82,276,1),(108,296),(112,302),(104,301),(79,281,1)],UM,1.3)
    shape([(36,262),(44,244),(62,238),(80,245),(87,262),(79,279),(61,285),(43,278)],HA,1.5);shape([(47,262),(53,251),(63,249),(74,254),(76,264),(68,273),(56,273)],HA,1.3);line([(55,261),(62,259),(68,262)],1)
    B('goose',0)
    shape([(60,404,1),(72,394),(88,378),(106,376),(124,386),(126,392),(112,404),(92,408),(74,404)],WH,1.5);line([(74,398),(92,390),(112,391)],1.1);line([(76,390),(90,384),(104,384)],1)
    N0=np.array(((118,386),(125,376),(130,365),(134,353),(137,342),(139,330),(140,318)),float);N1=np.array(((118,386),(142,398),(160,384),(140,364),(122,352),(128,330),(140,316)),float)
    w_=float(kf(f,(92,0),(104,1),eo));N=N0*(1-w_)+N1*w_+np.linspace(0,1,7)[:,None]**1.6*h;tube(pts(N),6,5,WH,1.5)
    q=lambda P:[(p[0]+h[0],p[1]+h[1],*p[2:]) for p in P]
    shape(q([(147,298,1),(153,282),(158,281),(156,299,1)]),'#F08A2C',1.4);shape(q([(138,318),(137,304),(144,295),(153,295),(159,303),(156,315),(147,321)]),WH,1.5);line(q([(142,303),(148,300)]),1.5);dot(143+h[0],306.5+h[1],1.3);line(q([(154,300),(158,304)]),1.5);dot(155.5+h[0],307+h[1],1.3)
    B('lead',boil(f))
    X=np.array((166,314))+o;H_=X+(17,3)
    tube([(206,340),((206+H_[0])/2+2,(340+H_[1])/2+3),(H_[0]+1,H_[1]+1)],7,5.5,OR,1.4)
    shape([(X[0]+16*math.cos(t)*(1.08 if i%2 else .96),X[1]+14*math.sin(t)*(1.08 if i%2 else .96)) for i,t in enumerate(np.linspace(0,6.28,15)[:-1])],'#5DAA4E',1);shape([(X[0]+13*math.cos(t),X[1]+11.5*math.sin(t)) for t in np.linspace(0,6.28,9)[:-1]],'#DFB185',1.4)
    fist(*H_)
    shape([(204,318),(222,310),(242,318),(252,342),(246,366),(226,376),(206,366),(200,342)],OR,1.5);tube([(238,366),(228,378),(214,380)],7,5.5,OR,1.4);fist(210,380)
    px=np.clip((X-np.array((201,340)))*.16,-5,5)
    for a,b in((201,332),(202,352)):shape([(a+9*math.cos(t),b+10*math.sin(t)) for t in np.linspace(0,6.28,8)[:-1]],WH,1.4);dot(a+px[0]*.9,b+px[1]*.9,1.3)
    shape([(204,342),(208,326),(224,320),(240,328),(245,343),(239,358),(224,365),(209,359)],PAPER,1.5);shape([(224,342,1),(230,332),(236,331),(233,338,1),(242,340),(238,346),(228,347,1)],PAPER,1.4)
    B('fx',f%3)
    if f<104:
        a=A0-(104-f)*math.radians(60);C=np.array((166,314))-22*np.array((math.cos(A0),.95*math.sin(A0)))
        for r,l in((22,1.7),(29,1.2),(14,1.0)):line([(C[0]+r*math.cos(t),C[1]+r*.95*math.sin(t)) for t in np.linspace(a-.75-l,a-.75,9)],1.4)
    elif f<106:
        for a,b,x,y in((128,292,120,285),(136,284,132,275),(188,296,194,287)):line([(a,b),(x,y)],1.5)
def S04(f):
    n1=float(kf(f,(110,0),(115,.47,eo),(116,.45),(124,.45),(131,1.03,io),(134,1)))
    camp(1.62,186,314-14*n1,.32);G(f)                         # hat man is just outside the frame here
    N=np.array(NECK5)*(1-n1)+np.array(((11,-33),(13,-60),(9,-90),(13,-120),(12,-146)))*n1;N=N.copy();N[1:4,0]+=np.array((1.5,-1.5,1.5))*math.sin(n1*9)*(1 if n1<1 else 0)
    hd=np.array(HD0)*(1-n1)+np.array((16,-153,3))*n1;GO(GX,GY,neck=pts(N),hd=tuple(hd))
    g=two_(f)
    sd=kf(f,(108,(24,-47,8)),(110,(23,-39,12)),(114,(37,-113,-16),eo),(116,(37,-108,-12)))
    far=kf(f,(108,((11,-48),(20,-46),(23,-44),(24,-42))),(110,((11,-48),(20,-42),(23,-37),(23,-34))),(114,((11,-48),(24,-59),(31,-79),(34,-97)),eo),(116,((11,-48),(24,-58),(31,-76),(34,-92))))
    near=kf(f,(108,((-10,-47),(-4,-38),(10,-38))),(115,((-10,-47),(-20,-44),(-27,-40)),eo));up=f>=113
    j=(1 if (g//2)%2 else -1)*(1 if f>=118 else 0)
    py=float(kf(f,(112,1.5),(134,-4.5),io))
    L(f,BX,BY,dict(E['scared'],p=(-5,py),m='tight',sweat=int(f>=126)),sand=tuple(sd+np.array((j*.6,0,0))),sfar=1,far=pts(far+np.array(((0,0),(0,0),(j*.4,0),(j*.6,0)))),near=pts(near),nh=-20 if up else 'fist',lift=5 if up else 0,tr=j*.5,lean=float(kf(f,(108,.05),(110,.02),(114,0))))
PATH=((11,-33),(30,-50),(70,-52),(112,-46),(133,-52),(131,-66))
def neckpath(s):
    T.append(lambda x,y:(x,y));Q=curve([*PATH]);T.pop();n=max(8,int(len(Q)*min(s,1)));P=Q[np.linspace(0,n-1,6).astype(int)];d=Q[n-1]-Q[max(0,n-12)];d/=np.hypot(*d)+1e-9
    b=float(np.clip((s-.8)/.2,0,1));h=P[-1]+np.array((5,-2))*(1-b)+np.array((3,-8))*b;return P,(h[0],h[1],float(math.degrees(math.atan2(d[1],d[0]))*.5*(1-b)+2*b))
def S05(f):
    camp(1.75,186,352,0,1,-float(kf(f,(144,0),(150,9),eo)));G(f);M(f,60,370)
    if f<152:
        n1=float(kf(f,(144,.62),(150,-.06,eo),(151,0)));N=np.array(NECK5)*(1-n1)+np.array(((11,-33),(13,-60),(9,-90),(13,-120),(12,-146)))*n1;hd=np.array(HD0)*(1-n1)+np.array((16,-153,3))*n1
    else:
        s=float(kf(f,(152,.12),(165,.72,io),(166,.95,lin),(167,1.0,lin)));N,hd=neckpath(s);b=float(np.clip((f-151)/3,0,1));N=np.array(kf(0,(0,((11,-33),(11.6,-37),(12.2,-42),(12.8,-46),(13.4,-50),(14,-54)))))*(1-b)+N*b;hd=np.array(HD0)*(1-b)+np.array(hd)*b
        if f==167:hd=hd+np.array((3,-1,3))
    GO(GX,GY,neck=pts(N),hd=tuple(hd))
    g=two_(f);sd=kf(g,(144,(37,-108,-12)),(148,(36,-62,40)),(150,(25,-32,70),eo));far=kf(g,(144,((11,-48),(24,-58),(34,-92))),(148,((12,-49),(27,-52),(35,-54))),(150,((13,-49),(22,-45),(24,-38)),eo));near=kf(g,(144,((-10,-47),(-20,-44),(-27,-40))),(150,((-10,-47),(-17,-37),(-13,-28)),eo))
    if f<152:e=dict(E['suspicious'],p=(-5,-1 if f<147 else 1.5))
    elif f<166:e=dict(calm=1,p=(-4,1),pr=1.2,m='smile',low=(.35,0)) if f>=156 else dict(p=(-4.6,1.5),m='tight')
    else:e=dict(E['shocked'],p=(4.6,2),ticks=int(f<170),m='tight' if f>=170 else 'o',hair=5 if f<168 else 0)
    L(f,BX,BY,e,sand=tuple(sd),sfar=1,far=pts(far),near=pts(near),lean=float(kf(f,(144,0),(151,.03),(165,.03),(167,-.09,eo),(169,-.05))),lift=0)
CR=((193,262),(206,176),(203,300),(206,524))
def S06(f):
    camp(1.5,205,352,.1);G(f)
    n=float(kf(f,(180,.75),(182,-.1,eo),(184,0)));GO(GX+18,GY-6,neck=pts(np.array(NECK3)+np.array(((0,0),(7,1),(13,3)))*n),hd=(17.5+15*n,-60+4*n,4*n))
    near=kf(f if f>=188 else two_(f),(180,((-10,-48),(2,-40),(20,-38))),(183,((-10,-48),(2,-40),(20,-38))),(187,((-10,-48),(-9,-60),(1,-72)),io),(190,((-10,-48),(-25,-55),(-36,-61)),snap),(193,((-10,-48),(-23,-55),(-31,-64)),eo))
    p=(1,3) if f<184 else (-4,-3) if f<194 else (-3.6,4.4) if f<203 else (-5,1.6)
    L(f,BX+22,BY-8,EYE(p,s=(1.05,1.05),m='tight') if 188<=f<198 else dict(E['suspicious'],p=p),sand=(30,-36,40),sfar=1,far=((13,-49),(23,-45),(28,-38)),near=pts(near),nh=200 if f>=190 else 'fist',lean=float(kf(f,(180,.05),(187,.13),(190,-.07,snap),(196,.05,io))))
    cam(1,180,320);ell(54,552,120,24,SH);B('man',0);tip=float(kf(f,(199,0),(203,1.6,eo),(207,1.6),(209,.8)))
    place(66,548,2.7,0,-1);LW[0]=1.9
    for a in(-9,12):shape([(a-6,-60,1),(a+6,-60,1),(a+5,-9),(a+5,-1,1),(a-17,0,1),(a-16,-5),(a-6,-11)],LE,1.5)
    off();rot(60,548,tip);sh=lambda P:[(p[0]-60,p[1]-548,*p[2:]) for p in P]
    shape(sh([(-20,330,1),(118,322,1),(128,440),(136,462),(60,476),(-20,470,1)]),CO,1.5);line(sh([(60,330),(64,468)]),1.2);line(sh([(100,400),(110,440)]),1.1);off()
    shape([(146+tip*3,330,1),(160+tip*3,328,1),(163+tip,420),(152,528),(142+tip,420)],UM,1.4);line([(152+tip*3,340),(152,500)],1)
    if f>=190:
        T.append(lambda x,y:(x,y));Q=curve([*CR]);T.pop();t=float(np.clip((f-190)/8,0,1));t=t**1.25;k=int(t*(len(Q)-1));x,y=Q[k];s=.35+.65*t
        if f>198:y-={199:9,200:13,201:11,202:5,203:0,204:2}.get(f,0);x+=min(f-198,6)*.7
        r=f*47 if f<204 else 0
        if f<198 and k>30:
            B('fx',0);a_=max(0,k-int(len(Q)*.3));line([tuple(q) for q in Q[a_:k:max(1,(k-a_)//8)]]+[(x,y)],1.1,'#8F8E80')
        B('fx',1);rot(x,y+2,0 if f>=204 else r%360);sq=.8 if f==198 else 1
        shape([(-14*s,6*s*sq),(-9*s,-8*s*sq),(4*s,-12*s*sq),(16*s,-5*s*sq),(15*s,7*s*sq),(0,12*s*sq)],'#DFB185',1.4);line([(-6*s,0),(0,-3*s)],1);off()
        if 198<=f<=201:
            for a,b,x2,y2 in((186,522,176,512),(228,518,238,508),(208,508,209,496)):line([(a,b),(x2,y2)],1.4)
def ecu(f,z,cy,e,bg,still=0,dr=None,dx=0):
    cam(z,211,cy);paper(bg);place(BX+dx,BY,1);B('lead',0 if still else boil(f));torso();head(e)
    if dr:B('fx',0);drop(*dr)
    off()
def S07a(f):
    l=float(kf(f,(212,-.95),(216,-.45,eo)));ecu(f,6.2,329,EYE((-4,1.6),s=(1.05,1.05),lid=((l,.05),(l,-.05)) if f>=212 else None,m='tight'),None)
def S07b(f):cam(8,162,355);paper('#DADAC6');GO(GX,GY)
def S07c(f):
    j=((.6,-.3),(-.5,.4),(.2,.6),(-.6,-.4))[f%4];s=float(kf(f,(243,0),(251,1),eo))
    ecu(f,float(kf(f,(242,8.4),(255,8.9),lin)),328,EYE((-4+j[0],1.6+j[1]),s=(1.15,1.15),pr=.85),'#B9B9A9',dr=(13,-82+s,s) if s>.15 else None)
def S07d(f):cam(24,160,349);paper('#8E8F88');GO(GX,GY)
def S07e(f):
    j=(1.2,-1.2,0)[f%3];cam(6.2,197,362);paper('#5E6064')
    L(f,BX,BY,dict(E['calm'],p=(-4,1.4),m='wave'),near=((-10,-46),(-13+j*.5,-40),(-17+j,-35)),sand=(-20+j,-41,-5+j*2));B('fx',boil(f))
    for a,b in((177,350),(210,372),(175,372)):line([(a,b),(a-2,b+3),(a,b+6)],1)
def S07f(f):
    f_=min(f,286);A=[]
    for i in(0,1):
        T[:]=[lambda x,y:(x,y)]
        if i==0:
            t=max(0,f_-279);y=-82+t*t*1.0+t;d=(13+min(t,3)*.8,y,1.05) if f<286 else None
            ecu(f_,8.4,331,EYE((-4,1.4),s=(1.2,1.2),pr=.7),'#1D2440',still=f>=286,dr=d)
        else:cam(9.5,161,352);paper('#1D2440');GO(GX,GY)
        A.append(grab())
    m=Image.new('L',A[0].size,0);W_,H_=m.size;ImageDraw.Draw(m).polygon([(0,H_*.54),(W_,H_*.44),(W_,H_),(0,H_)],fill=255)
    im=Image.composite(Image.fromarray(np.roll(np.asarray(A[1]),int(H_*.22),0)),Image.fromarray(np.roll(np.asarray(A[0]),-int(H_*.22),0)),m);ImageDraw.Draw(im).line([(0,H_*.54),(W_,H_*.44)],fill=(255,255,255),width=5*K);return im
OFF=dict(near=((-9,-47),(-20,-43),(-29,-41)),sand=(-37,-46,-4),lean=.12,hd=(4,0,8),far=((12,-48),(20,-39),(14,-31)))
def bird(f,a,b):
    if a<=f<=b:
        t=(f-a)/(b-a);x,y=160-46*t,206-10*t;B('fx',0);w=3 if (f//3)%2 else -1
        line([(x-7,y-w),(x-3,y-w-1.5),(x,y)],1.2);line([(x,y),(x+3,y-w-1.5),(x+7,y-w)],1.2)
def S08(f):
    camp(1.5,176,352,-.3,.86);G(f);bird(f,316,330);M(f,84,388);GO(GX,GY);g=two_(f);t=lambda a,b:kf(g,(300,a),(309,b),eo)
    e=EYE((-4,1.4),s=(1.2,1.2),pr=.7) if f<302 else dict(shut=1,m='wave')
    L(f,BX,BY,e,near=pts(t(((-10,-46),(-13,-40),(-17,-35)),OFF['near'])),sand=tuple(t((-20,-41,-5),OFF['sand'])),lean=float(t(0,.12)),hd=tuple(t((0,0,0),OFF['hd'])),far=pts(t(((14,-48),(20,-38),(20,-29)),OFF['far'])))
def doors(x0,d):
    """two sliding glass panels in front of the open doorway"""
    if d>=1:return
    q=14*(1-d);place(x0,318+BDY[0],1)
    for a,b in((22,22+q),(52-q,52)):shape([(a,-126,1),(b,-126,1),(b,-18,1),(a,-18,1)],'#DCE9E4',1.2)
    off()
def S09(f):
    cam(1,196,320);G(f);x0=float(kf(f,(331,400),(354,238),eo))
    BDY[0]=float(kf(f,(353,0),(355,2,eo),(358,-.6),(360,0))) if f<361 else (.4 if (f//2)%2 else 0)
    if f>=332:
        d=float(kf(f,(358,0),(364,1),eo));BU(x0,door=int(d>0),lines=int(338<=f<=352))
        if d>0:doors(238,d)
        if 358<=f<=363:
            B('fx',f%2)
            for a,b in((262,308),(296,309)):k=(f-358)*1.5;shape([(a-5-k,b),(a-2,b-5-k*.5),(a+4,b-4-k*.4),(a+6+k,b),(a,b+2)],BG,1)
    BDY[0]=0;M(f,100,392);L(f,BX-4,BY,dict(shut=1,m='wave'),**OFF)
    if f<346:GO(GX,GY)
    else:
        x=float(kf(f,(346,GX),(378,264),lin));y=float(kf(f,(364,409),(378,372),lin));h=two_(f);ph=2*math.pi*(h-346)/12;wk=math.sin(ph) if f<378 else 0;bob=abs(math.cos(ph))*1.6 if f<378 else 0;tx=2.5*math.sin(2*ph) if f<378 else 0
        GO(x,y-bob,s=.92,walk=wk,neck=((11,-33),(12.5+tx*.5,-45),(14+tx,-54)),hd=(17.5+tx,-60,0))
def reflect(f):
    def r(a):
        g='#B4C9C3';a+=1;h=float(kf(f,(385,-26),(395,0),io));rc=float(kf(f,(396,0),(401,1),eo));tk=float(kf(f,(402,0),(407,1),io))
        shape([(a+25,-104),(a+30,-109),(a+35,-104),(a+34,-97),(a+27,-97)],g,edge=False);shape([(a+26,-97,1),(a+35,-97,1),(a+36,-78,1),(a+25,-78,1)],'#D9BFA2',edge=False);line([(a+26,-93),(a+19,-91)],2.2,'#D9BFA2',taper=None)
        Q=curve([(a-.4,-125,1),(a+38,-125,1),(a+38,-77,1),(a-.4,-77,1)],True);c.save();c.move_to(*Q[0]);[c.line_to(*q) for q in Q];c.close_path();c.clip();b=a+h
        shape([(b+3,-108),(b+7,-113),(b+11,-108),(b+10,-100),(b+4,-100)],g,edge=False);shape([(b+0,-109,1),(b+14,-109,1),(b+14,-107.5,1),(b+0,-107.5,1)],'#8FA0B6',edge=False);shape([(b+3,-100,1),(b+11,-100,1),(b+13,-77,1),(b+1,-77,1)],'#A6B8CB',edge=False)
        hx=b+9+6*rc*(1-tk*.7);line([(b+8,-96),(hx,-91+(1-rc)*7*(1-tk))],1.8,g,taper=None);sx=a+13-tk*5
        shape([(sx,-93-tk,1),(sx+6,-93-tk,1),(sx+6,-89.5-tk,1),(sx,-89.5-tk,1)],'#C99F72',edge=False);c.restore()
    return r
def S10(f):
    cam(2.1,276,255);BDY[0]=(.3 if (f//2)%2 else 0);d=float(kf(f,(405,1),(411,0),io))
    BU(238,door=1,refl=reflect(f));BDY[0]=0
    x=float(kf(f,(385,250),(390,263,lin),(393,263),(398,272,lin),(400,272),(408,345,lin)));y=float(kf(f,(385,318),(390,305,lin),(393,305),(398,297,lin)))
    hop=0;w_=0
    if 385<f<390:t=(f-385)/5;hop=-34*t*(1-t);w_=.8
    if 393<f<398:t=(f-393)/5;hop=-30*t*(1-t);w_=-.8
    if f>400:w_=math.sin((f-400)*1.05)
    sq=2 if f in(390,398) else 0
    if f<409:
        c.save();c.rectangle(0,0,(292-276)*2.1+180,640);c.clip();GO(x,y+hop,s=.86,walk=w_,shadow=0,neck=((11,-33),(12.5,-45+sq),(14,-54+sq)),hd=(17.5,-60+sq*1.5,0));c.restore()
        cam(2.1,276,255);B('bus',9);place(238,318,1);line([(54,-130),(54,-12)],1.5,taper=None);shape([(54,-130,1),(49,-128,1),(49,-10,1),(54,-12,1)],'#DCE9E4',1.2);off()
    B('bus',5);doors(238,d)
def S11a(f):
    cam(4.0,211,337);k=dict(OFF);k.pop('sand')
    if f<418:L(f,BX-4,BY,dict(shut=1,m='wave'),**k)
    elif f<420:
        def one():rot(4,0,8);eye(-16,-76,EL,1.15,1.15,-3,1,1);off()
        L(f,BX-4,BY,dict(shut=1,m='wave'),after=one,**k)
    else:L(f,BX-4,BY,dict(EYE((-5,5),s=(1.18,1.2),pr=1,hair=2),m='o'),near=k['near'],lean=.09,hd=(2,0,3),far=k['far'])
    if 418<=f<422:
        B('fx',f%2)
        for a,b,x,y in(((188,312,181,307),(193,303,188,295)) if f<420 else ((184,312,177,307),(189,303,184,295),(243,306,250,300))):line([(a,b),(x,y)],1.4)
def S11b(f):
    cam(1,180,320);ell(96,150,120,26,SH);B('man',0);place(96,138,2.6);LW[0]=1.9
    for a in(-9,12):shape([(a-5,-70,1),(a+7,-70,1),(a+6,-6),(a+7,4),(a+2,10),(a-5,9),(a-7,2)],LE,1.5)
    off();shape([(164,-10,1),(178,-10,1),(172,96),(168,112),(163,96)],UM,1.4);dy=float(kf(f,(422,16),(425,0),eo));k=float(kf(f,(427,1),(429,.42,io),(431,1,io)))
    ell(214,470,74,22,SH);B('lead',boil(f));rot(0,dy,0)
    z=lambda P:[(p[0]+(238-p[0])*(1-k)*.25*(p[1]<430),430-(430-p[1])*k if p[1]<430 else p[1],*p[2:]) for p in P]
    shape([(252,650,1),(246,560),(230,500,1),(300,478,1),(330,560),(362,650,1)],OR,1.6);line([(236,512),(304,490)],1.2)
    shape(z([(232,506,1),(206,470),(176,452),(168,440),(180,434),(208,446,1),(196,400),(170,356),(170,344),(182,342),(210,380),(222,408,1),(216,356),(208,308),(212,298),(224,300),(238,356),(244,402,1),(252,356),(258,318),(266,310),(276,318),(272,366),(272,404,1),(288,376),(300,356),(310,358),(310,370),(300,410),(296,450),(300,486,1)]),PAPER,1.6)
    if k>.8:line([(222,452),(234,440),(238,424)],1.2);line([(244,428),(262,430),(278,420)],1.1)
    line([(250,446),(266,446),(284,436)],1.1);off();B('fx',0)
    for a,b in((196,560),(150,520),(286,250)):shape([(a-5,b),(a,b-5),(a+6,b-1),(a+3,b+4)],'#DFB185',1.1)
def S12(f):
    cam(1,180,320);T_=lambda P,f,w_=1.6:shape(P,f,w_);B('bus',0)
    T_([(-20,-20,1),(380,-20,1),(380,660,1),(-20,660,1)],'#2F7D78');W_=[(34,120),(44,108),(180,104),(338,108),(346,122),(348,300),(344,452),(334,462),(180,466),(46,462),(34,450),(32,300)]
    T_(W_,PAPER,2.2);clip_to(W_);line([(0,236),(120,232),(360,228)],1.1);line([(0,250),(200,246),(360,243)],1);ell(250,478,70,16,SH)
    T.append((lambda f:lambda x,y:f(x*1.75-120,y*1.75-230))(T[-1]))
    z=dict(E['angry'],p=(-4.4,2.4),m='teeth' if f>=440 else 'tight');k=dict(near=((-10,-47),(-13,-38),(-18,-30)))
    if f<436:L(f,212,404,dict(EYE((4,2)),m='o'),flip=-1 if f<435 else 1,lean=-.05)
    else:L(f,212,404,z,flip=1,lean=float(kf(f,(436,.1),(438,.02),(440,.04))),tr=(.5 if f%2 else -.5) if 440<=f<444 else 0,**k)
    T.pop();c.restore();B('bus',50);T_(W_,None,2.4)
    line([(300,140),(262,200)],1.4,'#C9D8D2');line([(318,150),(276,218)],1.2,'#C9D8D2')
    T_([(-20,470,1),(380,474,1),(380,492,1),(-20,488,1)],'#F3F1E6',1.4);T_([(-24,660,1),(-26,420),(-6,372),(50,366),(76,400),(84,660,1)],'#A9B8B4',1.8)
    LW[0]=2.0;place(118,640,4.3,0,-1);GO(0,0,1,shadow=0);off()
def chewv(f):
    v=.6+1.7*math.cos(2*math.pi*(f-452)/6);return v if abs(v)>.05 else .1
ANG=lambda p,m='teeth':dict(E['angry'],p=p,m=m)
RN=((-10,-47),(-13,-38),(-18,-30))
def S13a(f):
    camp(1.95,float(kf(f,(450,214),(458,172),eo)),322,.26);G(f);BU(238,goose_in=0);M(f,127,398,chew=chewv(f),snack=1);L(f,BX,BY,ANG((-5,1.8)),flip=-1,near=RN,lean=.06)
def S13b(f):
    camp(3.5,177,312,0,1,6);G(f);BU(238,goose_in=0);M(f,127,398,chew=chewv(f),snack=1)
    pp=float(kf(f,(470,-5),(478,5.2),ei));L(f,BX,BY,EYE((pp,2),s=(1.12,1.12),pr=.95,m='tight',hair=2),flip=-1,near=RN,lean=.06)
    if f>=469:
        t=f-469;y=297+.75*t*t if t<=5 else 316-(4.5*(t-5)-1.6*(t-5)**2);x=149+t*.5+(max(0,t-5))*1.5;B('fx',0);y=min(y,420)
        shape([(x-2.6,y),(x,y-2.4),(x+2.6,y),(x,y+2)],'#DFB185',1)
def letters(f):
    """HONK, one letter per frame"""
    cam(1,180,320);LW[0]=2.4;s=1.8
    for i in range(4):
        t=f-481-i
        if t<0:continue
        z={0:1.45,1:.9}.get(t,1);j=((0,0),(1.5,-1),(-1,1.5))[(f//2+i)%3];a=math.radians(-7);d=(30*(1,1.14,1.02,1.2)[0]*0+sum(30*s*(1,1.14,1.02,1.2)[k] for k in range(i)))
        B('fx',10+i+((f//2)%3)*4);one_letter('HONK'[i],56+d*math.cos(a)+j[0],152+d*math.sin(a)+j[1],s*(1,1.14,1.02,1.2)[i]*z,-7)
    LW[0]=1
_L=dict(H=[(0,-30),(8,-31),(8,-19),(16,-19),(16,-31),(24,-30),(24,0),(16,0),(16,-11),(8,-11),(8,0),(0,1)],N=[(0,-30),(9,-31),(17,-14),(17,-30),(25,-31),(25,0),(17,0),(8,-16),(8,0),(0,0)],K=[(0,-31),(8,-30),(8,-19),(17,-31),(26,-30),(15,-16),(27,0),(17,0),(8,-12),(8,0),(0,1)])
def one_letter(ch,x,y,z,deg):
    rot(x,y,deg)
    if ch=='O':
        shape([(13*z+13*z*math.cos(t),-15*z+16*z*math.sin(t)) for t in np.linspace(0,6.28,11)[:-1]],'#FEFEFC',1.6);shape([(13*z+4.6*z*math.cos(t),-15*z+7*z*math.sin(t)) for t in np.linspace(0,6.28,9)[:-1]],INK,edge=False)
    else:shape([(p*z,q*z,1) for p,q in _L[ch]],'#FEFEFC',1.6)
    off()
def S14(f):
    g=(f-480)//2;rays(180,372,13,NV,'#3E9C93',.1+math.radians(6)*g);z={480:1.15,481:.95}.get(f,1);j=((0,0),(2,-1),(-2,1),(1,2))[g%4] if f>481 else (0,0)
    camp(5.0*z,212-j[0]*.3,325-j[1]*.3,.12);q=(0,2.4,.8,-1)[g%4]
    def m_():
        shape([(-15,-68),(-2,-71-q*.3),(12,-68),(15+q*.4,-59),(9,-49+q),(-3,-47+q),(-14-q*.3,-52+q)],MOUTH,1.5);shape([(-7,-51+q),(0,-54+q*.4),(7,-51+q),(1,-48.6+q)],'#D9727A',edge=False)
    L(f,BX,BY,EYE((-1,1),s=(1.1,1.04),pr=.7,stretch=3+q,hair=6+q),hd=(0,-3,0),after=m_,near=((-10,-47),(-20,-38),(-24,-30-q)),far=((13,-48),(22,-39),(26,-30-q)))
    letters(f)
COLD=lambda:EYE((-4.6,1.6),s=(1.08,1.08),pr=.75,lid=((-.62,.22),(-.62,-.22)),m='tight')
def S15(f):
    camp(1.25,186,348,-.26,.86);B('ground',0);ground();BU(238,goose_in=0);M(f,127,398,snack=1);L(f,BX,BY,COLD(),still=1)
    t=f-496;x=202+7*math.sin(t*.42);y=216+t*5.2;B('fx',0);rot(x,y,28*math.cos(t*.42));shape([(-7,3),(-1,-5),(5,-4),(1,4)],WH,1);line([(-8,5),(3,-2)],.9);off()
NKA=np.array(((0,-54),(-14,-86),(-40,-94),(-60,-78)),float);NKS=np.array(((0,-54),(-1,-57),(-2,-60),(-3,-62)),float)
def S16(f):
    global ell
    t=f-510;zz={0:1.3,1:.94}.get(t,1+.006*(t-2));camp(1.6*zz,172,322,0,1,-7);e0=ell;B('fx',0)
    for a in np.linspace(0,2*math.pi,21)[:-1]:
        q=1+.02*t;line([(166+132*q*math.cos(a+.1),330+178*q*math.sin(a+.1)),(166+330*math.cos(a+.1),330+440*math.sin(a+.1))],2.2,taper=(90,1))
    ell=lambda *a:None;b=(.72,1.12,1.02,1,1,1,1,1)[t];blast(150,324,86*b);an=float(kf(t,(0,-7),(2,-27),(4,-24)))
    B('man',0);rot(112-t*.5,372,an);place(0,-372);man(0,398,snack=1,umb=0,chew=2);off();off()
    rot(64-t*1.2,300-t*1.5,-48-t*5);shape([(-3,-10,1),(3,-10,1),(4.6,-54),(0,-84),(-4.4,-54)],UM,1.4);line([(0,-10),(0,6),(-4,10),(-8,6)],1.8);off();B('fx',2)
    for a,bb,d_,vx in((268,268,34,1.5),(92,226,-28,-1.5)):rot(a+vx*t,bb-1.8*t,d_+vx*t);grey('tall',0,0,1.05);off()
    ell=e0;B('fx',3);u=(.45,.85,1.07,1)[t] if t<4 else 1
    if t<5:
        for q in(-9,9):line([(238,338+q),(206,304+q*.8),(182,306+q*.7)],1.2)
    N=NKS*(1-u)+NKA*u;hd=np.array((0,0,0))*(1-u)+np.array((-66,2,-6))*u
    L(f,250,412,ANG((-5,2)),neck=pts(N),hd=tuple(hd),lean=.1,near=((-10,-47),(-2,-38),(6,-34)),far=((13,-48),(24,-42),(33,-40)));B('fx',4)
    for a,bb,q in((60,420,5),(120,452,4),(262,452,6),(208,232,5),(150,216,4)):
        a=166+(a-166)*(.8+.05*t);bb=330+(bb-330)*(.8+.05*t)+.25*t*t;rot(a,bb,t*17);shape([(-q,-q*.4,1),(q*.5,-q*.8,1),(q,q*.3,1),(-q*.4,q*.7,1)],'#DFB185',1.1);off()
    if t<2:
        im=grab();A=np.zeros((im.size[1],im.size[0],3),np.float32);w_,h_=im.size
        for i in range(7):
            s=1+(.012 if t==0 else .006)*i;q=im.resize((int(w_*s),int(h_*s)),Image.BILINEAR);x,y=(q.size[0]-w_)//2,(q.size[1]-h_)//2;A+=np.asarray(q.crop((x,y,x+w_,y+h_)),np.float32)[...,:3]
        return Image.fromarray((A/7).astype(np.uint8))
def S17a(f):
    cam(1.62,222,306);G(f);BU(238,goose_in=0);M(f,127,398,snack=1);u=(1.05,1.02,.99,1)[f-518] if f<522 else 1
    N=np.array(((0,-54),(8,-92),(-20,-108),(-50,-84),(-66,-70)),float);w_=np.array((0,.2,.5,.9,1))[:,None]*np.array((-66,0))*(u-1);h=float(kf(f,(518,1),(521,0)))
    L(f,262,404,ANG((-5,2),'tight'),neck=pts(N+w_),hd=(-80*u,4+0*h,0),near=((-10,-47),(-14,-37),(-13,-28)))
def S17b(f):
    cam(9.2,322,213);EYX[0]=float(kf(f,(537,0),(541,-6.3),ei));BU(238,goose_in=0);EYX[0]=0
SHOTS=[(0,S01),(48,S02),(72,S03),(92,S03b),(108,S04),(144,S05),(180,S06),(210,S07a),(228,S07b),(242,S07c),(256,S07d),(268,S07e),(280,S07f),(300,S08),(330,S09),(384,S10),(412,S11a),(422,S11b),(434,S12),(450,S13a),(468,S13b),(480,S14),(496,S15),(510,S16),(518,S17a),(532,S17b)]
SIZE=(1080,1920) if SCALE==6 else (360,640)
def frame(f):
    LW[0]=1;T[:]=[lambda x,y:(x,y)];c.reset_clip();B('ground',0);paper();fn=[s for a,s in SHOTS if a<=f][-1];im=fn(f) or grab();return im.convert('RGB').resize(SIZE,Image.LANCZOS)
def job(a):
    f,out=a;frame(f).save(f'{out}/{f:04d}.png',compress_level=1);return f
if __name__=='__main__':
    out=sys.argv[1];os.makedirs(out,exist_ok=True);out=os.path.abspath(out) if os.path.isabs(sys.argv[1]) else out
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,551);st=int(sys.argv[4]) if len(sys.argv)>4 else 1
    with ProcessPoolExecutor(4) as ex:list(ex.map(job,[(f,out) for f in range(a,b+1,st)],chunksize=4))
