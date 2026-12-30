"""The Stare v9: full animation, 502 frames at 24 fps.  K=2|6 python anim.py OUTDIR [first last [step]]"""
import sys,os
CWD=os.getcwd()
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
exec(open(os.path.join(D_,'look.py')).read())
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
# ================================================================= pieces kept from v8
PATH=((11,-33),(30,-50),(70,-52),(112,-46),(133,-52),(131,-66))
def neckpath(s):
    T.append(lambda x,y:(x,y));Q=curve([*PATH]);T.pop();n=max(8,int(len(Q)*min(s,1)));P=Q[np.linspace(0,n-1,6).astype(int)];d=Q[n-1]-Q[max(0,n-12)];d/=np.hypot(*d)+1e-9
    b=float(np.clip((s-.8)/.2,0,1));h=P[-1]+np.array((5,-2))*(1-b)+np.array((3,-8))*b;return P,(h[0],h[1],float(math.degrees(math.atan2(d[1],d[0]))*.5*(1-b)+2*b))
def reflect(f):
    def r(a):
        g='#B4C9C3';a+=1;h=float(kf(f,(385,-26),(395,0),io));rc=float(kf(f,(396,0),(401,1),eo));tk=float(kf(f,(402,0),(407,1),io))
        shape([(a+25,-104),(a+30,-109),(a+35,-104),(a+34,-97),(a+27,-97)],g,edge=False);shape([(a+26,-97,1),(a+35,-97,1),(a+36,-78,1),(a+25,-78,1)],'#D9BFA2',edge=False);line([(a+26,-93),(a+19,-91)],2.2,'#D9BFA2',taper=None)
        Q=curve([(a-.4,-125,1),(a+38,-125,1),(a+38,-77,1),(a-.4,-77,1)],True);c.save();c.move_to(*Q[0]);[c.line_to(*q) for q in Q];c.close_path();c.clip();b=a+h
        shape([(b+3,-108),(b+7,-113),(b+11,-108),(b+10,-100),(b+4,-100)],g,edge=False);shape([(b+0,-109,1),(b+14,-109,1),(b+14,-107.5,1),(b+0,-107.5,1)],'#8FA0B6',edge=False);shape([(b+3,-100,1),(b+11,-100,1),(b+13,-77,1),(b+1,-77,1)],'#A6B8CB',edge=False)
        hx=b+9+6*rc*(1-tk*.7);line([(b+8,-96),(hx,-91+(1-rc)*7*(1-tk))],1.8,g,taper=None);sx=a+13-tk*5
        shape([(sx,-93-tk,1),(sx+6,-93-tk,1),(sx+6,-89.5-tk,1),(sx,-89.5-tk,1)],'#C99F72',edge=False);c.restore()
    return r
def doors(x0,d):
    """two sliding glass panels in front of the open doorway"""
    if d>=1:return
    q=14*(1-d);place(x0,318+BDY[0],1)
    for a,b in((22,22+q),(52-q,52)):shape([(a,-126,1),(b,-126,1),(b,-18,1),(a,-18,1)],'#DCE9E4',1.2)
    off()
def bird(f,a,b):
    if a<=f<=b:
        t=(f-a)/(b-a);x,y=160-46*t,206-10*t;B('fx',0);w=3 if (f//3)%2 else -1
        line([(x-7,y-w),(x-3,y-w-1.5),(x,y)],1.2);line([(x,y),(x+3,y-w-1.5),(x+7,y-w)],1.2)
OFF=dict(near=((-9,-47),(-20,-43),(-29,-41)),sand=(-37,-46,-4),lean=.12,hd=(4,0,8),far=((12,-48),(20,-39),(14,-31)))
def chewv(f):
    v=.6+1.7*math.cos(2*math.pi*(f-452)/6);return v if abs(v)>.05 else .1
ANG=lambda p,m='teeth':dict(E['angry'],p=p,m=m)
RN=((-10,-47),(-13,-38),(-18,-30))
def letters(f):
    """HONK, one letter per frame"""
    cam(1,180,320);LW[0]=2.4;s=1.5
    for i in range(4):
        t=f-481-i
        if t<0:continue
        z={0:1.25,1:.92}.get(t,1);j=((0,0),(1.5,-1),(-1,1.5))[(f//2+i)%3];a=math.radians(-7);d=(30*(1,1.14,1.02,1.2)[0]*0+sum(30*s*(1,1.14,1.02,1.2)[k] for k in range(i)))
        B('fx',10+i+((f//2)%3)*4);one_letter('HONK'[i],74+d*math.cos(a)+j[0],170+d*math.sin(a)+j[1],s*(1,1.14,1.02,1.2)[i]*z,-7)
    LW[0]=1
_L=dict(H=[(0,-30),(8,-31),(8,-19),(16,-19),(16,-31),(24,-30),(24,0),(16,0),(16,-11),(8,-11),(8,0),(0,1)],N=[(0,-30),(9,-31),(17,-14),(17,-30),(25,-31),(25,0),(17,0),(8,-16),(8,0),(0,0)],K=[(0,-31),(8,-30),(8,-19),(17,-31),(26,-30),(15,-16),(27,0),(17,0),(8,-12),(8,0),(0,1)])
def one_letter(ch,x,y,z,deg):
    rot(x,y,deg)
    if ch=='O':
        shape([(13*z+13*z*math.cos(t),-15*z+16*z*math.sin(t)) for t in np.linspace(0,6.28,11)[:-1]],'#FEFEFC',1.6);shape([(13*z+4.6*z*math.cos(t),-15*z+7*z*math.sin(t)) for t in np.linspace(0,6.28,9)[:-1]],INK,edge=False)
    else:shape([(p*z,q*z,1) for p,q in _L[ch]],'#FEFEFC',1.6)
    off()
COLD=lambda:EYE((-4.6,1.6),s=(1.08,1.08),pr=.75,lid=((-.62,.22),(-.62,-.22)),m='tight')
NKA=np.array(((0,-54),(-14,-86),(-40,-94),(-60,-78)),float);NKS=np.array(((0,-54),(-1,-57),(-2,-60),(-3,-62)),float)
# ================================================================= shots
WIDE=lambda:cam(1.12,178,330)                                  # the one locked wide view
def crumb9(x,y):
    shape([(x-2.6,y),(x,y-2.4),(x+2.6,y),(x,y+2)],'#DFB185',1)
def S1(f):                                                 # hook: beak on the sandwich
    cam(3.05,185,352);GO(GX,GY);p=kf(f,(14,(1.5,.5)),(23,(-5.2,1.6),ei))
    L(f,BX,BY,EYE(tuple(p),stretch=4),near=((-10,-46),(-14,-42),(-22,-46)),sand=(-31,-57,-4),after=mouth_bite,far=((14,-48),(12,-41),(4,-39)),fh=None)
UPN=((11,-33),(13,-60),(9,-90),(13,-120),(12,-146))
def S2(f):                                                 # one long take: right, left, up, behind
    WIDE();G(f);t=float(kf(f,(100,0),(150,1),lin));M(f,44+22*t,336+16*t-abs(math.sin(t*math.pi*5))*1.2*(0<t<1))
    # goose
    N=np.array(NECK5);hd=np.array(HD0)
    sx=lambda f:float(kf(f,(62,-18),(66,28,eo),(71,24),(75,-31,eo),(77,-27),(78,-19,snap),(80,-27,eo)))
    if f<92:
        u=float(np.clip((sx(f-2)+2)/26,-1.15,1.15)) if f>=62 else 0;k=np.linspace(0,1,5)[:,None]**1.5
        N=N+k*(np.array((9,-2)) if u>0 else np.array((9,0)))*u;hd=hd+np.array((9*u,-2*max(u,0),4*u))
    elif f<136:
        n1=float(kf(f,(93,0),(99,.47,eo),(100,.45),(108,.45),(116,1.03,io),(119,1),(128,1),(134,-.06,eo),(135,0)));N=N*(1-n1)+np.array(UPN)*n1;N[1:4,0]+=np.array((1.5,-1.5,1.5))*math.sin(n1*9)*(1 if n1<1 else 0);hd=hd*(1-n1)+np.array((16,-153,3))*n1
    elif f<172:
        s=float(kf(f,(136,.12),(149,.72,io),(150,.95,lin),(151,1,lin),(165,1),(169,.12,eo)));b=float(kf(f,(135,0),(138,1),(168,1),(171,0)));Q,h=neckpath(s)
        N=np.array(((11,-33),(11.6,-37),(12.2,-42),(12.8,-46),(13.4,-50),(14,-54)))*(1-b)+Q*b;hd=hd*(1-b)+np.array(h)*b
        if f==151:hd=hd+np.array((3,-1,3))
    GO(GX,GY,neck=pts(N),hd=tuple(hd))
    # sandwich and hands
    g=two_(f)
    sd=kf(f if 62<=f<100 else g,(40,(-31,-57,-4)),(50,(-18,-38,-4),eo),(62,(-18,-40,-4)),(66,(28,-48,10),eo),(68,(24,-47,8)),(71,(24,-47,8)),(75,(-31,-45,-8),eo),(77,(-27,-44,-6)),(78,(-19,-44,-3),snap),(80,(-27,-44,-6),eo),(91,(-27,-44,-6)),(93,(-20,-38,-2)),(98,(37,-113,-16),eo),(100,(37,-108,-12)),(128,(37,-108,-12)),(132,(36,-62,40)),(134,(25,-32,70),eo))
    if f<94:
        r=sd[0]>13;near=armto((-10,-47),(sd[0]-3,sd[1]+7) if sd[0]<12 else (10,-38),-3,7);far=armto((12,-48),(sd[0],sd[1]+5) if sd[0]>2 else (6,-36),4,5)
        if f<50:near=pts(kf(g,(40,((-10,-46),(-14,-42),(-22,-46))),(50,((-10,-47),(-13,-38),(-15,-34)),eo)));far=FAR
    else:
        r=1;far=pts(kf(f,(94,((11,-48),(15,-50),(12,-49),(6,-48))),(98,((11,-48),(24,-59),(31,-79),(34,-97)),eo),(100,((11,-48),(24,-58),(31,-76),(34,-92))),(128,((11,-48),(24,-58),(31,-76),(34,-92))),(132,((12,-49),(24,-52),(31,-54),(35,-54))),(134,((13,-49),(20,-47),(23,-42),(24,-38)),eo))) if f>=95 else [(11,-48),(15,-54),(17,-62),(18,-70)]
        near=pts(kf(f,(94,((-10,-47),(-4,-40),(4,-44))),(99,((-10,-47),(-20,-44),(-27,-40)),eo),(128,((-10,-47),(-20,-44),(-27,-40))),(134,((-10,-47),(-17,-37),(-13,-28)),eo)))
    up=97<=f<130;j=(1 if (g//2)%2 else -1)*(1 if 103<=f<128 else 0)
    if up:sd=sd+np.array((j*.6,0,0))
    if f<42:e=EYE((-5.2,1.6),stretch=4)
    elif f<92:e=dict(E['suspicious'],p=(-4.5,2.5))
    elif f<130:e=dict(E['scared'],p=(-5,float(kf(f,(95,1.5),(118,-4.5),io))),m='tight',sweat=int(f>=112))
    elif f<140:e=dict(E['suspicious'],p=(-5,1.5))
    elif f<150:e=dict(calm=1,p=(-4,1),pr=1.2,m='smile',low=(.35,0))
    elif f<166:e=dict(E['shocked'],p=(4.6,2),ticks=int(f<155),m='tight' if f>=155 else 'o',hair=5 if f<153 else 0)
    else:e=dict(E['suspicious'],p=(-5,1.6))
    if 62<=f<92:
        a,b=sx(f),sx(f-1);v=abs(a-b)
        if v>5:
            B('fx',int(v)%3);sg=np.sign(a-b)
            for q in(-6,0,6):line([(BX+a-sg*(17+abs(q)),BY+sd[1]+q),(BX+a-sg*(17+v*1.1),BY+sd[1]+q+1)],1.4)
    L(f,BX,BY,e,sand=tuple(sd),sfar=int(r),near=near,far=far,nh=-20 if up else 'fist',lift=5 if up else 0,tr=j*.5,after=mouth_bite if f<42 else None,
      lean=float(kf(f,(40,.05),(50,0),(62,-.02),(66,.13,eo),(71,.12),(75,-.14,eo),(91,-.12),(95,0),(128,0),(135,.03),(149,.03),(151,-.09,eo),(153,-.05),(165,-.05),(170,0))))
def S3(f):                                                 # his face alone on blank paper
    cam(3.5,208,346);j=((.5,-.3),(-.4,.3),(.2,.5),(-.5,-.3))[f%4] if f>190 else (0,0);s=float(kf(f,(186,0),(194,1),eo));l=float(kf(f,(181,-.95),(185,-.3),(192,-1.2),eo))
    L(f,BX,BY,EYE((-4+j[0],1.6+j[1]),s=(1.1,1.1),pr=.95,lid=((l,.05),(l,-.05)) if l>-1.1 else None,m='tight'),sand=(25,-32,70),sfar=1,far=((13,-49),(20,-47),(23,-42),(24,-38)),near=((-10,-47),(-17,-37),(-13,-28)))
    place(BX,BY,1)
    if s>.15:B('fx',0);drop(13,-82+s,s)
    off()
def S4(f):                                                 # split view: the stare
    f_=min(f,212);A=[]
    for i in(0,1):
        T[:]=[lambda x,y:(x,y)]
        if i==0:
            t=max(0,f_-205);y=-82+t*t+t;cam(7.2,211,331);paper('#1D2440');place(BX,BY,1);B('lead',0 if f>=212 else boil(f_));torso();head(EYE((-4,1.4),s=(1.2,1.2),pr=.7,m='tight'))
            if f<212:B('fx',0);drop(13+min(t,3)*.8,y,1.05)
            off()
        else:cam(8,162,352);paper('#1D2440');GO(GX,GY)
        A.append(np.asarray(grab()))
    sf.flush();h_,w_=A[0].shape[:2];m=Image.new('L',(w_,h_),0);ImageDraw.Draw(m).polygon([(0,h_*.54),(w_,h_*.44),(w_,h_),(0,h_)],fill=255)
    im=Image.composite(Image.fromarray(np.roll(A[1],int(h_*.22),0)),Image.fromarray(np.roll(A[0],-int(h_*.2),0)),m);ImageDraw.Draw(im).line([(0,h_*.54),(w_,h_*.44)],fill=(239,239,216),width=4*K);return im
def S5(f):                                                 # the same wide view: he gives up, the bus comes
    WIDE();G(f);bird(f,236,250);x0=float(kf(f,(247,400),(268,238),eo));BDY[0]=float(kf(f,(267,0),(269,2,eo),(272,-.6),(274,0))) if f<275 else (.4 if (f//2)%2 else 0)
    if f>=248:
        d=float(kf(f,(271,0),(277,1),eo));BU(x0,door=int(d>0),lines=int(251<=f<=266))
        if d>0:doors(238,d)
        if 271<=f<=276:
            B('fx',f%2)
            for a,b in((262,308),(296,309)):k=(f-271)*1.5;shape([(a-5-k,b),(a-2,b-5-k*.5),(a+4,b-4-k*.4),(a+6+k,b),(a,b+2)],BG,1)
    BDY[0]=0;M(f,float(kf(f,(256,84),(280,100),lin)),float(kf(f,(256,388),(280,392),lin)));g=two_(f);t=lambda a,b:kf(g,(226,a),(235,b),eo)
    e=EYE((-4,1.4),s=(1.2,1.2),pr=.7) if f<228 else dict(shut=1,m='wave')
    L(f,BX,BY,e,near=pts(t(((-10,-46),(-13,-40),(-17,-35)),OFF['near'])),sand=tuple(t((-20,-41,-5),OFF['sand'])),lean=float(t(0,.12)),hd=tuple(t((0,0,0),OFF['hd'])),far=pts(t(((14,-48),(20,-38),(20,-29)),OFF['far'])))
    if f<264:GO(GX,GY)
    else:
        x=float(kf(f,(264,GX),(298,268),lin));y=float(kf(f,(281,409),(298,366),lin));h=two_(f);ph=2*math.pi*(h-264)/12;w_=f<298;wk=math.sin(ph)*w_;tx=2.5*math.sin(2*ph)*w_
        GO(x,y-abs(math.cos(ph))*1.6*w_,s=.92-.06*float(np.clip((f-281)/17,0,1)),walk=wk,neck=((11,-33),(12.5+tx*.5,-45),(14+tx,-54)),hd=(17.5+tx,-60,0))
def S6(f):                                                 # the goose is only a passenger; the glass shows the theft
    f+=80;cam(1.9,280,258);BDY[0]=(.3 if (f//2)%2 else 0);d=float(kf(f,(405,1),(410,0),io));BU(238,door=1,refl=reflect(f));BDY[0]=0
    x=float(kf(f,(385,250),(390,263,lin),(393,263),(398,272,lin),(400,272),(408,345,lin)));y=float(kf(f,(385,318),(390,305,lin),(393,305),(398,297,lin)));hop=0;w_=0
    if 385<f<390:t=(f-385)/5;hop=-34*t*(1-t);w_=.8
    if 393<f<398:t=(f-393)/5;hop=-30*t*(1-t);w_=-.8
    if f>400:w_=math.sin((f-400)*1.05)
    sq=2 if f in(390,398) else 0
    if f<409:
        c.save();c.rectangle(0,0,(292-280)*1.9+180,640);c.clip();GO(x,y+hop,s=.86,walk=w_,shadow=0,neck=((11,-33),(12.5,-45+sq),(14,-54+sq)),hd=(17.5,-60+sq*1.5,0));c.restore()
        cam(1.9,280,258);B('bus',9);place(238,318,1);line([(54,-130),(54,-12)],1.5,taper=None);shape([(54,-130,1),(49,-128,1),(49,-10,1),(54,-12,1)],'#DCE9E4',1.2);off()
    B('bus',5);doors(238,d)
def S7(f):                                                 # empty hand, blank paper
    cam(2.7,204,345);k=dict(OFF);k.pop('sand')
    if f<340:L(f,BX-4,BY,dict(shut=1,m='wave'),**k)
    elif f<342:
        def one():rot(4,0,8);eye(-16,-76,EL,1.15,1.15,-3,1,1);off()
        L(f,BX-4,BY,dict(shut=1,m='wave'),after=one,**k)
    elif f<354:L(f,BX-4,BY,dict(EYE((-5,5),s=(1.18,1.2),pr=1,hair=2),m='o'),near=k['near'],lean=.09,hd=(2,0,3),far=k['far'])
    elif f<356:L(f,BX-4,BY,dict(EYE((2,2),s=(1.12,1.12),pr=1),m='tight'),near=armto((-10,-47),(-22,-36)),lean=.02)
    else:L(f,BX-4,BY,ANG((-5,1.8)),flip=-1,near=RN,lean=float(kf(f,(356,.1),(358,.05),eo)))
    if 340<=f<344:
        B('fx',f%2)
        for a,b,x,y in(((183,312,175,306),(189,301,184,293)) if f<342 else ((181,312,172,307),(187,301,181,292),(243,306,251,300))):line([(a,b),(x,y)],1.5)
chw=lambda f:chewv(f-362+452)
def S8(f):                                                 # the same wide view: everything is in the picture
    WIDE();G(f);BU(238,goose_in=0);M(f,127,398,chew=chw(f),snack=1);L(f,BX,BY,ANG((-5,1.8)),flip=-1,near=RN,lean=.06,tr=(.5 if f%2 else -.5) if 372<=f<378 else 0)
def S9(f):                                                 # his eyes find out
    cam(2.5,176,328);G(f);BU(238,goose_in=0);M(f,127,398,chew=chw(f) if f<412 else 2.2,snack=1)
    p=float(kf(f,(400,-5),(409,5.2),ei));L(f,BX,BY,ANG((-5,1.8)) if f<400 else EYE((p,2),s=(1.12,1.12),pr=.95,m='tight',hair=2),flip=-1,near=RN,lean=.06,still=int(f>=412))
    if f>=394:
        t=f-394;y=297+.75*t*t if t<=5 else 316-(4.5*(t-5)-1.6*(t-5)**2);x=149+t*.5+(max(0,t-5))*1.5;y=min(y,405);x=min(x,163);B('fx',0);crumb9(x,y)
def S10(f):                                                # painted HONK
    g=(f-424)//2;z={424:1.16,425:.95}.get(f,1+.004*(f-426));q=(0,2.4,.8,-1)[g%4]
    r,th=polar(180,352);ph=.05*g;st=angn(th+ph,11,30,2.2)*.8+angn(th-ph*.5,12,110,2)*.55;far=np.clip((r-95)/260,0,1)
    bg=HX('#0B1022')*np.ones((960,540,3))+far[...,None]*st[...,None]*HX('#2FA79C')*1.15+np.exp(-(r/175)**2)[...,None]*HX('#2C4A86')*.9;bg*=(1-.35*np.clip((r-260)/200,0,1))[...,None]
    key=(1.,0.,1.);T[:]=[lambda x,y:(x,y)];c.set_source_rgb(*key);c.paint();sv=globals()['SH'];camp(4.3*z,212,326,.12)
    def m_():
        shape([(-15,-68),(-2,-71-q*.3),(12,-68),(15+q*.4,-59),(9,-49+q),(-3,-47+q),(-14-q*.3,-52+q)],'#4A1418',1.5);shape([(-9,-50+q),(0,-55+q*.4),(9,-50+q),(1,-47.8+q)],'#D9727A',edge=False)
        shape([(-12,-67.4,1),(9,-67.6,1),(8,-64.4),(-2,-66),(-11,-64)],WH,.8)
    e0=globals()['ell'];globals()['ell']=lambda *a:None
    L(f,BX,BY,EYE((-1,1),s=(1.1,1.04),pr=.7,stretch=3+q,hair=6+q),hd=(0,-3,0),after=m_,near=((-10,-47),(-20,-38),(-24,-30-q)),far=((13,-48),(22,-39),(26,-30-q)));globals()['ell']=e0
    im=np.asarray(grab().resize((1080,1920),Image.LANCZOS),np.float32)/255.;lo=np.asarray(Image.fromarray((im*255).astype(np.uint8)).resize((540,960),Image.BOX),np.float32)/255.
    d=np.clip((np.abs(lo-np.array(key)).max(2)-.05)*6,0,1);mh=(np.minimum(np.abs(im[...,0]-im[...,2]),1)+im[...,1]);full=np.clip((np.abs(im-np.array(key)).max(2)-.12)*4,0,1)
    A_,B_=paint_maps(lo,d);up=lambda a:np.asarray(Image.fromarray((np.clip(a/2,0,1)*255).astype(np.uint8)).resize((1080,1920),Image.BICUBIC),np.float32)/127.5
    fg=im.copy();spill=(im[...,0]>.55)&(im[...,2]>.55)&(im[...,1]<.45);fg[spill]=(.05,.04,.04);fg=np.clip(fg*up(A_)+up(B_),0,1);full[spill&(full<.9)]*=.4
    halo=np.clip(blur(d,14)*1.3,0,1)[...,None];T[:]=[lambda x,y:(x,y)];put(bg*(1-halo*.75));bristles(180,352,190,430,56,50+g%3,'#05070F',4.6,ax=.85,ay=1.35);bgf=np.asarray(grab().resize((1080,1920),Image.BOX),np.float32)/255.;out=bgf*(1-full[...,None])+fg*full[...,None];put(out)
    T[:]=[lambda x,y:(x,y)];rim_hairs(d,760,40+g%3,10,32,'#05060A',180,352,1.7)
    letters(f-424+480)
def paint_maps(im,m):
    """rounded shading for a flat drawing: returns multiply and add maps"""
    h=blur(m,34)*.55+blur(m,12)*.45;H_=blur(m,20);gy,gx=np.gradient(H_);lt=np.clip((gx*.6+gy*.8)*30,-1,1);lum=im.mean(2);sat=im.max(2)-im.min(2);core=np.clip((h-.42)/.5,0,1)
    wh=blur(((lum>.95)&(sat<.05)).astype(float),1.5);k=1-.75*wh
    # soft folds: darker near the pen lines, like brushed shadow
    dark=blur((lum<.25).astype(float)*m,7);sh=1-((1-core)*.78+dark*.6)*k;t=((1-core)*.62+dark*.55)*k
    g=blur(np.random.default_rng(2).normal(size=(960,540)),.9)*.22;gr=blur(np.random.default_rng(3).normal(size=(960,540)),5)*.9
    A=np.dstack([sh*(1-t*q) for q in(.18,.55,.62)])*(1+(g+gr)*.5*k)[...,None];A*=(1-np.clip(-lt,0,1)*.35*k)[...,None];B_=np.clip(lt,0,1)[...,None]*np.array((.26,.23,.18))*k[...,None]*(lum>.2)[...,None]*m[...,None]
    return A,B_
def S11(f):                                                # everyone is stone; one feather
    WIDE();G(0);BU(238,goose_in=0);M(f,127,398,snack=1);L(f,BX,BY,COLD(),still=1)
    t=f-450;x=205+7*math.sin(t*.42);y=208+t*4.6;B('fx',0);rot(x,y,28*math.cos(t*.42));shape([(-7,3),(-1,-5),(5,-4),(1,4)],WH,1);line([(-8,5),(3,-2)],.9);off()
def S12(f):                                                # the neck
    global ell
    t=f-466;zz={0:1.22,1:.95}.get(t,1+.005*(t-2));cx,cy=141,336
    if t<1:
        r,th=polar(cx,cy);d=np.clip(angn(th,5,17,1.5)*1.3-.15,0,1)*np.clip((r-40)/60,0,1);bg=np.ones((960,540,3))*HX('#FBF7EC')*(1-d[...,None])+d[...,None]*HX('#15110F')
    else:
        a=t/21;d=smoke(cx,cy,.25+.75*a,seed=6,dens=1.15*(1-.55*max(0,a-.35)/.65));r,th=polar(cx,cy);bg=HX(PAPER)*(1-d[...,None])+HX('#231C18')*d[...,None]
        ho=np.exp(-(r/(78+60*a))**2)*max(0,1-a*1.25)*(.6+.4*angn(th,9,14));bg=bg*(1-ho[...,None])+(HX('#F27A2E')*.75+np.exp(-(r/45)**2)[...,None]*.5)*ho[...,None]
        em=blur(np.random.default_rng(8).uniform(0,1,(960,540)),6);bg-=((em-.5)*1.1*d)[...,None]*.5
    put(bg);T[:]=[lambda x,y:(x,y)]
    if t<8:bristles(cx,cy,95+t*12,250+t*16,54,60+t//2,'#0E0B0A',4.5-.35*t,ay=1.25)
    camp(1.4*zz,179,330,0,1,-7);e0=ell;ell=lambda *a:None;an=float(kf(t,(0,-7),(2,-27),(5,-24),(21,-30)))
    B('man',0);rot(112-t*.8,372-9*math.sin(min(t,14)/14*math.pi*.8),an);place(0,-372);man(0,398,snack=1,umb=0,chew=2 if t<9 else chw(f));off();off()
    rot(58-t*1.6,300-t*2.2+.1*t*t,-48-t*9);shape([(-3,-10,1),(3,-10,1),(4.6,-54),(0,-84),(-4.4,-54)],UM,1.4);line([(0,-10),(0,6),(-4,10),(-8,6)],1.8);off();B('fx',2)
    for a,b,d_,vx in((276,262,34,1.7),(84,222,-28,-1.7)):rot(a+vx*t,b-2.4*t+.09*t*t,d_+vx*t*2);grey('tall',0,0,1.05);off()
    B('fx',4);g=np.random.default_rng(12)
    for i in range(15):                                    # stones and crumbs on gravity arcs
        an_=g.uniform(-3.05,-.1);v=g.uniform(6,15);tt=t+1.5+g.uniform(0,3);x=cx+v*tt*math.cos(an_);y=cy+20+v*tt*math.sin(an_)+.32*tt*tt;q=g.uniform(2.5,8.5);cr=i%3==0;rot(x,y,t*g.uniform(-20,20))
        shape([(-q,-q*.4,1),(q*.1,-q*.9,1),(q,-q*.1,1),(q*.4,q*.7,1),(-q*.6,q*.6,1)],'#DFB185' if cr else '#6E6A66',1.1);line([(q*.1,-q*.9),(-q*.1,q*.1),(q*.4,q*.7)],.8) if not cr else None;off()
    ell=e0;B('fx',3);u=(.45,.85,1.07,1)[t] if t<4 else 1
    if t<5:
        for q in(-9,9):line([(238,338+q),(206,304+q*.8),(182,306+q*.7)],1.4)
    N=NKS*(1-u)+NKA*u;hd=np.array((-66,2,-6))*u;L(f,250,412,ANG((-5,2)),neck=pts(N),hd=tuple(hd),lean=.1,near=((-10,-47),(-2,-38),(6,-34)),far=((13,-48),(24,-42),(33,-40)))
    if t<2:
        im=grab();w_,h_=im.size;A=np.zeros((h_,w_,3),np.float32)
        for i in range(6):
            s=1+(.012 if t==0 else .006)*i;q=im.resize((int(w_*s),int(h_*s)),Image.BILINEAR);x,y=(q.size[0]-w_)//2,(q.size[1]-h_)//2;A+=np.asarray(q.crop((x,y,x+w_,y+h_)),np.float32)[...,:3]
        return Image.fromarray((A/6).astype(np.uint8))
def S13(f):                                                # one quick look
    cam(6.4,318,214);EYX[0]=float(kf(f,(491,0),(494,-6.3),ei));BU(238,goose_in=0);EYX[0]=0
SHOTS=[(0,S1),(40,S2),(180,S3),(205,S4),(226,S5),(304,S6),(332,S7),(362,S8),(388,S9),(424,S10),(450,S11),(466,S12),(488,S13)];END=502
SIZE=(1080,1920) if SCALE==6 else (360,640)
def frame(f):
    SOFT[0]=0. if 424<=f<450 or 466<=f<488 else .26;LW[0]=1;T[:]=[lambda x,y:(x,y)];c.reset_clip();B('ground',0);paper();fn=[s for a,s in SHOTS if a<=f][-1];im=fn(f) or grab();return im.convert('RGB').resize(SIZE,Image.LANCZOS)
def job(a):
    f,out=a;frame(f).save(f'{out}/{f:04d}.png',compress_level=1);return f
if __name__=='__main__':
    out=os.path.join(CWD,sys.argv[1]);os.makedirs(out,exist_ok=True)
    a,b=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,END-1);st=int(sys.argv[4]) if len(sys.argv)>4 else 1
    with ProcessPoolExecutor(4) as ex:list(ex.map(job,[(f,out) for f in range(a,b+1,st)],chunksize=2))
