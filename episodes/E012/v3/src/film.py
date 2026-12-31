"""Wrong Chat. 492 frames, 24 fps, 1080x1920. REPO=/repo WAVE=/repo/episodes/E010/v1/src/film.py K=2|6 python film.py OUTDIR [first last step | f1,f2,f3]"""
import os,sys,time
HERE=os.path.dirname(os.path.abspath(__file__));_r=open(HERE+'/r.py').read();_r=_r[:_r.index("FR=[r1")]
_r=_r.replace("exec(_o[:_o.index(\"FR=[o1\")])","_o='\\n'.join(l for l in _o.split('\\n') if 'xx=26+t*310' not in l);exec(_o[:_o.index(\"FR=[o1\")])")
__file__=HERE+'/r.py';exec(_r)
END=492;GREEN='#36C98A'
sn=lambda f,p,o=0:math.sin((f/p+o)*2*math.pi)
def move(fn):T.append((lambda F:lambda a,b:F(*fn(a,b)))(T[-1]))
def sleeper(x,y,s,f,**k):                                  # the boss breathes: slow swell of the back and head
    b=max(0,sn(f//2*2,44))*.045;move(lambda a,q:(a,y+(q-y)*(1+b)));boss(x,y,s,**k);T.pop()
def zs(x,y,f,s=1):
    B('fx',2)
    for i,(a,b,q) in enumerate(((0,0,7),(13,-15,10),(30,-34,14))):
        if (f//5)%6>=i:place(x+a*s,y+b*s-(f%30)*.12,s);line([(-q/2,-q/2,1),(q/2,-q/2,1),(-q/2,q/2,1),(q/2,q/2,1)],1.9,taper=None);off()
def puff(x,y,r,col='#DAD8C2',e='#77766A'):
    shape([(x+r*k*math.cos(t),y+r*k*.72*math.sin(t)) for t,k in zip(np.arange(0,6.28,.7),(1,.86,1.04,.9,1,.84,1.02,.9,1))],col,1.4,e)
def awake(x,y,s,deg=0,smile=0,open_=1):
    """the boss wide awake: both eyes, angry brows, open mouth"""
    boss(x,y,s,lid=1,look=(-1,3.4),deg=deg,body=0,drool=0,hat=.25);rot(x,y-44*s,deg);place(0,0,s);ex,ey=-15,-5
    shape([(ex-13,ey-8),(ex+12,ey-9),(ex+12,ey+10),(ex-12,ey+12)],'#FFF6E6',edge=False);shape([(ex-11,ey+1,1),(ex-6,ey-10),(ex+3,ey-11),(ex+11,ey+1,1),(ex+4,ey+6),(ex-5,ey+6)],'#FFF9F4',1.3);ell(ex+1,ey+2,4.6,4.6,'#4C8C7A');ell(ex+1,ey+2,2.1,2.1,INK)
    if not smile:shape([(-29,-20),(-27,-15),(-3,-5),(-3,-11)],'#34332F',1);shape([(29,-20),(27,-15),(3,-5),(3,-11)],'#34332F',1)
    h=(31-21)*open_
    if smile:shape([(-17,20,1),(18,20,1),(12,30),(0,33),(-12,30)],WH,1.3);line([(-14,25),(0,27),(15,25)],.8)
    else:shape([(-14,21,1),(15,21,1),(18,21+h),(0,24+h*1.25),(-17,21+h)],'#5B1E26',1.3);shape([(-12,21.4,1),(13,21.4,1),(12,25,1),(-11,25,1)],WH,.8)
    off();off()
CLK=[(-10,-47),(-20,-40),(-8,-33)]
def s1(f):                                                 # CLICK: a photo of the sleeping boss
    g=f//2*2;z=1.08+.0012*f;cam(z,188,344);back();pdesk();sleeper(236,392,.98,f);zs(290,282,f+20,.95);B('fx',1);phone(158,410,.36,68);j=2.2*abs(sn(g,8)) if f>8 else 0;B('lead',0)
    up=ek(f,(12,0),(20,1));fx,fy=38-up*6,-76+up*8
    boy(66,492-j,dict(shut=1,m='smile',hair=2+j),near=CLK if f<14 else [(-10,-47),(-21,-42),(-9,-32-j)],far=[(13,-48),(27,-62),(fx,fy)],fh=None,lean=.16-.2*up)
    phone(72+fx,486+fy-j,.44,10,lambda:chat());fingers(69+fx,500+fy-j,.9,1,20)
    B('fx',5)
    if f<9:
        q=f*2.2
        for a in np.arange(-1.15,1.0,.42):line([(112+(22+q)*math.cos(a),408+(22+q)*math.sin(a)),(112+(32+q)*math.cos(a),408+(32+q)*math.sin(a))],1.8*(1-f/11))
        if f<2:ell(118,398,17-f*5,17-f*5,WH)
def s2(f):                                                 # laughing, he presses send; the picture flies out
    k=f-42;g=k//2*2;j=5*abs(sn(g,8));tap=1 if 20<=k<24 else 0;cam(3.0+.006*k,184,350);B('lead',0)
    boy(170,408,dict(shut=1,m='smile',hair=4+j*.4),near=[(-10,-46),(-24,-40),(-9,-30)],far=[(13,-48),(30,-52),(33,-68)],fh=None,lean=-.13+.03*sn(g,16),lift=0,tr=0,hd=(0,-j*.35,0))
    phone(209,328+tap,.52,12+tap*3,lambda:chat());fingers(204,344+tap,1.0,1,8);B('fx',3)
    for i,q in enumerate(([(140,296),(134,289)],[(150,287),(147,279)],[(122,372),(114,370)],[(123,381),(116,384)])):
        if (g//4+i)%2:line(q,1.4)
    u=(g%14)/14;shape([(218+u*12,352+u*10),(223+u*12,346+u*12),(224+u*12,353+u*12),(220+u*12,357+u*11)],'#BFE2EE',1)
    if k>=22:
        t=(k-22)/9;x=212+t*18+t*t*26;y=322-t*52;s=.55+.5*t;B('fx',7);rot(x,y,8+t*24);place(0,0,s)
        shape([(-15,-21,1),(16,-21,1),(16,19,1),(-15,19,1)],'#BFE9C9',1.2,'#5C9A6E');c.save();path([(-13,-19,1),(14,-19,1),(14,15,1),(-13,15,1)]);c.clip();place(.5,0,.66);photo(.17,9);off();c.restore();off();off()
        for a in(-7,0,7):line([(x-10+a,y+22),(x-16+a-t*8,y+36+t*10)],1.3)
def s3(f):                                                 # silence ... DING on the other phone
    k=f-74;on=k>=20;base();cz=1+.0018*max(0,k-20);T[:]=[lambda x,y:((x-180)*cz+180,(y-340)*cz+340)];B('car',1);LW[0]=1.35
    shape([(30,392,1),(330,560,1),(300,600,1),(-10,430,1)],'#DCC3A6',edge=False);shape([(-20,300,1),(-20,372,1),(286,548,1),(286,476,1)],WOOD,1.8);shape([(286,476,1),(286,548,1),(392,470,1),(392,396,1)],WOOD2,1.8);shape([(-20,300,1),(130,206,1),(392,340,1),(392,396,1),(286,476,1)],WOOD3,1.9)
    line([(40,322),(110,360),(170,392)],.8,'#C08B62');line([(250,300),(310,331)],.8,'#C08B62')
    sleeper(206,292,1.12,f);B('fx',1);LW[0]=1.35;bz=(20<=k<30 or 33<=k<42);d=(2.4 if k%2 else -2.4) if bz else 0
    phone(196+d,384-d*.6,1.02*(1+.12*spring(k-20,1,8,4)),52+d,(lambda:chat(boy_=1)) if on else None);B('fx',2)
    if bz:
        for q in(-1,1):
            for k_ in(0,1,2):rot(196,384,52);r=(k%4)*1.5;line([(q*(28+k_*7+r)+q*3*math.cos(t),(16+k_*6)*math.sin(t)) for t in np.linspace(-1.2,1.2,7)],2-k_*.3);off()
    B('lead',0)
    if k<10:j=2*abs(sn(k//2*2,8));boy(74,560,dict(shut=1,m='smile',hair=2),near=[(-10,-46),(-22,-40),(-9,-31-j)],far=[(13,-48),(24,-42),(20,-31)],fh='fist',hd=(0,-j,0))
    elif k<20:boy(74,560,dict(shut=1,m='smile'),far=[(13,-48),(24,-42),(20,-31)])
    elif k<23:boy(74,560,EYE(p=(-1,0),m='flat',hair=3),far=[(13,-48),(24,-42),(20,-31)])
    else:boy(74,560,EYE(s=(1.42,1.46),p=(4.6,-4),pr=.6,m='o',hair=6+3*spring(k-23,1,6,4)),near=[(-10,-47),(-19,-38),(-14,-28)],far=[(13,-48),(24,-52),(28,-62)],fh='fist',lift=5*max(0,1-abs(k-25)/3))
def bigphone(scr,dx=0,dy=0,z=1,deg=-7,thumb=0,cx=170,cy=306):
    """thick-line insert: the phone in his hands"""
    base();T[:]=[lambda x,y:((x-cx)*z+180+dx+(cx-180)*(1 if z==1 else 0),(y-cy)*z+(306 if z==1 else 330)+dy+(cy-306)*(1 if z==1 else 0))];LW[0]=3.;B('lead',2)
    shape([(196,700,1),(214,560),(252,496),(300,470),(338,492),(322,560),(300,700,1)],'#F27B2D',1.6);shape([(236,520),(230,470),(238,400),(262,380),(276,410),(286,450),(312,474),(304,520),(262,540)],PAPER,1.6)
    phone(170,306,4.35,deg,scr);LW[0]=3.;t=thumb
    shape([(292,470),(262,470),(238-t,448-t),(226-t,418-t*2),(238-t,404-t*2),(262,416-t),(292,430),(318,456),(316,488)],PAPER,1.6);line([(236-t,412-t*2),(246-t,418-t*2),(247-t,428-t)],1)
    for a,b in((74,356),(78,396),(84,434)):shape([(a-26,b-15),(a+4,b-17),(a+14,b-6),(a+8,b+13),(a-22,b+16)],PAPER,1.5)
    shape([(-20,330,1),(30,334),(56,350),(66,400),(64,446),(30,462),(-20,470,1)],PAPER,1.6,edge=False);line([(-10,332),(30,334),(54,344)],1.6);line([(62,448),(30,462),(-10,470)],1.6)
def s4(f):                                                 # who got it? push into the face at the top
    k=f-118;u=ek(k,(15,0),(20,1));shk=(1.6 if k%4<2 else -1.6) if k>=20 else 0;b=spring(k,.05,9,4)
    X,Y=170-13*4.35*.99-32.5*4.35*.12,306-32.5*4.35*.99+13*4.35*.12;bigphone(lambda:chat(),dx=shk,z=1+1.9*u+(.0001 if u else 0)+.004*max(0,k-20),cx=170+(X+17-170)*u if u else 170,cy=306+(Y+8-306)*u if u else 306)
    base();LW[0]=1
    if k>=20:words('WRONG CHAT',84,38+6*max(0,1-(k-20)/3))
def s4b(f):                                                # the blood leaves his face
    global PAPER,SH
    k=f-152;p0=PAPER;s0=SH;SH='#EFEFD8';u=ek(k,(3,0),(12,1));mix_=lambda a,b,t:'#%02X%02X%02X'%tuple(int(255*(x+(y-x)*t)) for x,y in zip(HX(a),HX(b)))
    cam(4.3+.02*k,188,338);d=(.5 if k%2 else -.5) if k>10 else 0;PAPER=mix_(p0,'#C9DDE6',u)
    B('lead',0);boy(184+d,412,EYE(s=(1.42+.1*u,1.46+.12*u),p=(2-2*u,-1),pr=.8-.35*u,m='o' if k<12 else 'wave',hair=5+6*u),near=[(-10,-46),(-17,-36),(-21,-31)],far=[(13,-48),(26,-52),(27,-66)],fh='fist');PAPER=p0;SH=s0
    B('fx',4)
    for i in range(6):
        if k>6:x=171+i*3.4;line([(x,310-i%2),(x,310+min(12,(k-6)*1.6)+i%3)],.7,'#5B87A0')
    for i in range(2):
        q=((k*1.2+i*9)%18)/18;X=204+i*5;Y=322+q*34;shape([(X,Y-4,1),(X+2.4,Y+1),(X,Y+4),(X-2.4,Y+1)],'#BFE2EE',.8)
def side():
    B('car',1);shape([(62,418,1),(330,418,1),(420,446,1),(84,446,1)],WOOD3,1.6);shape([(84,446,1),(420,446,1),(420,492,1),(84,492,1)],WOOD,1.6)
def s5a(f):                                                # up on the desk, on tiptoe
    k=f-174;cam(1.5,184,364);B('lead',0)
    if k<16:
        u=ek(k,(1,0),(5,1));look=(4.6,-1) if k<9 else (-4.4,-1) if k<12 else (4.8,1);boy(114,512-u*34,EYE(s=(1.3,1.34),p=look,pr=.75,m='tight',sweat=1,hair=3),near=[(-10,-47),(-16,-40),(-14,-30)])
    if k<16:shape([(0,447,1),(400,447,1),(400,640,1),(0,640,1)],PAPER,edge=False)
    side();sleeper(252,428,1.12,f);zs(268,286,f,.8)
    if k<16:
        B('hand',1);u=ek(k,(3,0),(6,1))
        if u>.5:
            for x in(88,142):place(x,421,1);shape([(-6,3),(-6,-4),(-2,-6),(3,-6),(6,-3),(6,3)],PAPER,1.3);line([(-1.5,-3),(-1.5,2)],.8);line([(2,-3),(2,2)],.8);off()
    if k<33:B('fx',1);phone(170,432,.5,82)
    if k>=16:
        B('lead',0);h=kf(k,(16,14),(17,28),(18,33),(19,31),(20,22),(22,0));st=max(0,k-22)//5;q=((k-22)%5)/5 if k>=22 else 0;x=98+min(4,st)*8+min(1,q*2)*8*(k>=22 and st<4);lift=0 if k<22 or st>=4 else 7*math.sin(min(1,q*1.6)*math.pi)
        r=ek(k,(32,0),(36,1)) if k>=33 else 0;far=P3([(13,-48),(24,-46),(30,-36)],[(13,-48),(29,-50),(40,-62)],r)
        if 29<=k<33:far=[(13,-48),(30,-38),(42,-20)]
        boy(x,440-h,EYE(s=(1.25,1.28),p=(4.4,1),pr=.8,m='tight',sweat=1,hair=2+h*.2),near=[(-10,-47),(-22,-46),(-28,-38)],far=far,fh='fist' if r==0 else None,lift=lift,lean=.1)
        if r:phone(x+far[2][0]+6,440+far[2][1]-2,.56,6+20*(1-r),None);fingers(x+far[2][0]+1,440+far[2][1]+8,1,1,60)
def s5(f):                                                 # the phone wants a face; he is asleep
    k=f-214;cam(1.5+.0012*k,184,364);side();buz=(12<=k<20) or (32<=k<40);sleeper(252,428,1.12,f);zs(268,286,f,.8);B('lead',0)
    d=(1.6 if k%2 else -1.6) if buz else 0;near2=ek(k,(22,0),(26,1),(41,1),(46,0));px=178+near2*9+d;py=370-near2*2
    if k<44:
        e=EYE(s=(1.25,1.28),p=(4.4,-1),pr=.8,m='tight',sweat=1,hair=2) if not buz else EYE(s=(1.36,1.4),p=(4.4,-1),pr=.6,m='teeth',sweat=1,hair=6)
        boy(128+near2*4,440,e,near=[(-10,-47),(-17,-37),(-14,-27)],far=[(13,-48),(27,-56),(px-132-near2*4,-66)],fh=None,lean=.07);phone(px,py,.56,6,None);fingers(px-5,py+11,1,1,60)
    else:                                                  # the phone changes hands; an idea
        j=k-44;e=dict(low=(.35,0),p=(4.8,-2),pr=1.1,m='flat') if j<8 else EYE(s=(1.2,1.24),p=(3,-5),pr=1.1,m='smile',hair=5)
        u=ek(j,(8,0),(12,1));far=P3([(13,-48),(22,-42),(20,-31)],[(13,-48),(28,-60),(32,-84)],u)
        boy(128,440,e,near=[(-10,-48),(-22,-44),(-30,-56)],far=far,fh=None if u>0 else 'fist');phone(96,378,.52,-12,None);fingers(98,391,1,-1,0)
        if u>0:place(128+far[2][0],440+far[2][1],1.15);shape([(-5,6),(-6,-2),(-4.6,-13),(-2.4,-14),(-1,-5,1),(1.6,-14),(3.8,-13.4),(3.8,-3),(6,1),(4.6,7)],PAPER,1.4);off()
    B('fx',5)
    if (3<=k<12 or 25<=k<32) and k%4<3:
        for i in range(5):line([(px+14,356+i*7),(px+27,352+i*9)],1.2,'#35A9C9')
    if buz:faceicon(178+d,300,1.25*(1+.15*spring(k-(12 if k<20 else 32),1,6,3)),'#E0304E')
_eye={}
def eyebase(look,mode):
    """the one painted shot; expensive, so each eye position is painted once"""
    q=(look,mode)
    if q not in _eye:
        FLAT[0]=0;bigeye(look,mode);sf.flush();b=np.ndarray((H*K,W*K,4),np.uint8,sf.get_data());_eye[q]=b[...,:3].copy();FLAT[0]=1
    sf.flush();np.ndarray((H*K,W*K,4),np.uint8,sf.get_data())[...,:3]=_eye[q];sf.mark_dirty();base()
def lid(a):
    """a 0 open .. 1 shut, with the lashes on its edge"""
    X=np.linspace(14,346,25);up=np.interp(X,(14,70,120,170,225,280,346),(357,280,250,236,243,266,352));lo=np.interp(X,(14,76,125,178,230,284,346),(362,416,431,436,431,414,354));E=up+(lo-up)*a;LW[0]=2;B('fx',3)
    if a>.02:
        P=[(x,y-3) for x,y in zip(X[::3],up[::3])]+[(x,y) for x,y in zip(X[::-3],E[::-3])];_gf(P,(180,230),(180,436),[(0,'#C99D88'),(.5,'#E8C6B0'),(1,'#CFA490')]);line([(x,y) for x,y in zip(X[1:-1:3],E[1:-1:3]+0)],3.4)
    for i in range(30):
        t=i/29;xx=26+t*310;yy=float(np.interp(xx,X,E));d=-1+1.75*a;line([(xx,yy),(xx+(t-.5)*30,yy+22*d+4*a),(xx+(t-.5)*54,yy+33*d)],2.2,taper=(1,10))
_vm=[None]
def dark(seed=5,k=1.):
    if _vm[0] is None:
        y,x=np.mgrid[0:H*2,0:W*2]/2.;d=np.hypot((x-180)/186,(y-326)/232);v=np.clip((1.12-d)*2.6,0,1);_vm[0]=np.asarray(Image.fromarray((v*255).astype(np.uint8)).resize((W*K,H*K)),np.float32)[...,None]/255
    v=_vm[0];sf.flush();b=np.ndarray((H*K,W*K,4),np.uint8,sf.get_data());b[...,:3]=(b[...,:3]*v+np.array((22,12,8),np.float32)*(1-v)).astype(np.uint8);sf.mark_dirty();T[:]=[lambda x,y:(x,y)];bristles(180,326,196,330,150,seed,'#0B0806',7,ax=.98,ay=1.2)
def twofingers(dy):
    LW[0]=2.6;B('lead',2);S_=[(0,'#FFFBEF'),(.6,'#F0DFC8'),(1,'#B99A7E')];move(lambda x,y:(x,y+dy))
    _gf([(60,-30,1),(226,-30,1),(222,60),(208,96),(150,106),(84,104),(66,70)],(60,0),(226,0),S_,1.6)
    for a,b_ in((96,196),(178,180)):
        _gf([(a-26,40,1),(a+34,40,1),(a+30,b_-70),(a+24,b_+18),(a+4,b_+38),(a-18,b_+22),(a-28,b_-60)],(a-28,0),(a+34,0),S_,1.6);line([(a-14,b_-50),(a+2,b_-46),(a+18,b_-51)],1.1);_gf([(a-10,b_+6),(a+4,b_-10),(a+17,b_+5),(a+15,b_+20),(a+3,b_+28),(a-9,b_+20)],(0,b_-10),(0,b_+28),[(0,'#FFFFFF'),(1,'#F3C9BE')],1)
    _gf([(62,34,1),(228,34,1),(222,70),(206,98),(150,108),(86,106),(66,74)],(60,0),(226,0),S_);line([(137,106),(140,82),(138,62)],1.4);_gf([(40,-300,1),(250,-300,1),(242,30),(150,42),(48,32)],(40,0),(250,0),[(0,'#FF9A4E'),(1,'#A83F0C')],1.6);T.pop()
def s6(f):                                                 # two fingers open the eye
    k=f-274;a=1-ek(k,(16,0),(30,.28),(33,.26),(40,1));tr=.6*sn(k,3) if 16<k<40 else 0
    dy=ek(k,(0,-300),(9,104),(11,96),(16,104)) if k<16 else 104*a+tr
    eyebase((14,-62) if k<44 else (6,-40),0);lid(a);dark(5+k//4);twofingers(dy)
    if k>=46:B('fx',6);LW[0]=1.6;faceicon(300,548,2.3*(1+.25*spring(k-46,1,7,3)),'#2FD583',ok=1)
def s7(f):                                                 # deleted! he dances, still holding the eyelid
    k=f-330;g=k//2*2;fz=k>=46;cam(1.5+(.012*max(0,k-46) if k<60 else .17),184+min(14,max(0,k-46))*.4,364);side();b=0 if k<28 else 1
    lk=(ek(k,(28,0),(33,-5.6)),ek(k,(28,-6),(33,1.5)));(sleeper if not b else lambda x,y,s,f,**q:boss(x,y,s,**q))(252,428,1.12,f,lid=1,look=lk,hat=.6)
    if not b:zs(268,280,f,.8)
    j=0 if fz else 8*abs(sn(g,10));B('lead',0);x,y=134,440;p=0 if fz else 5*sn(g,10)
    e=dict(shut=1,m='smile',hair=3+j*.4) if k<50 else EYE(s=(1.15,1.18),p=(-1,0),m='smile') if k<54 else EYE(s=(1.44,1.48),p=(4.9,-2),pr=.55,m='tight',hair=7,sweat=1)
    boy(x,y,e,near=[(-10,-48),(-29,-58),(-33,-80-p)],nh=None,far=[(13,-48),(46,-64+j*.5),(88,-82+j),(122,-89+j)],fh=None,lift=j)
    phone(106,342-p-j,.52,-12+p,lambda:(shape([(-40,-60,1),(40,-60,1),(40,60,1),(-40,60,1)],GREEN,edge=False),line([(-9,-10,1),(9,-10,1),(7,14,1),(-7,14,1),(-9,-10,1)],2.4,'#FFFFFF',taper=None),line([(-12,-13),(12,-13)],2.4,'#FFFFFF',taper=None)));fingers(108,360-p-j,1,-1,0)
    place(263,352,1.25);shape([(-9,-3),(-3,-7),(4,-6),(9,-2),(8,3),(5.5,8,1),(3,4),(.6,8.6,1),(-1.6,4),(-6,5)],PAPER,1.3);off();B('fx',4)
    if not fz:
        for i,(X,Y,h) in enumerate(((88,296,'#E94F6B'),(120,286,'#35A9C9'),(150,300,'#F2B632'),(104,276,'#36C98A'),(140,272,'#8E6AD8'),(74,318,'#F27B2D'))):
            t=((k+i*5)%22)/22;xx=X+(X-112)*t*.6;yy=Y-30*math.sin(t*math.pi)+34*t;rot(xx,yy,k*20+i*50);shape([(-2.6,-1.6,1),(2.6,-1.6,1),(2.6,1.6,1),(-2.6,1.6,1)],h,.8);off()
def s7b(f):                                                # the terrified boy inside the eye. one blink
    k=f-396;a=kf(k,(10,0),(12,1),(13,1),(16,0));eyebase((0,0),1);lid(a);dark(5)
def s8(f,flash=1):                                         # he stands up
    k=f-418;u=ek(k,(0,0),(5,1));up=(1-u)*330-26*spring(k-5,1,9,4)*(k>=5);sh=((k*7)%5-2)*(2.6 if k<10 else 1.2 if k<22 else .5);base();T[:]=[lambda x,y:(x+sh,y+sh*.6)];B('fx',1);g=G_(11+k//3)
    for i in range(20):
        a=g.uniform(-3.05,-.1) if i<13 else g.uniform(.3,2.8);r0=g.uniform(215,260);r1=r0+g.uniform(90,220);h=g.uniform(1.5,4);X,Y=182,250;shape([(X+r0*math.cos(a),Y+r0*math.sin(a),1),(X+r1*math.cos(a)-h*math.sin(a),Y+r1*math.sin(a)+h*math.cos(a),1),(X+r1*math.cos(a)+h*math.sin(a),Y+r1*math.sin(a)-h*math.cos(a),1)],'#4A4A44',edge=False)
    gr=min(1,.45+k*.08)+k*.004
    for a,b,r in((40,430,44),(92,452,52),(170,462,56),(250,452,50),(318,428,46),(20,396,30),(342,392,32)):puff(180+(a-180)*(.8+.2*gr)+(a-180)*k*.004,b-k*.4,r*gr)
    move(lambda x,y:(x,y+up));LW[0]=1.9;B('boss',3);op=.25+.3*abs(sn(k,6)) if k<26 else .4
    shape([(70,430,1),(60,330),(92,262),(146,236),(222,236),(276,262),(306,330),(296,520,1),(70,520,1)],SUIT,1.7);shape([(150,238),(184,318),(220,238),(200,230),(168,230)],WH,1.3);shape([(176,262),(194,262),(200,330),(186,350),(172,330)],'#2E8C86',1.3)
    LW[0]=1.5;B('fx',14)
    for i,(a,b,r_) in enumerate(((60,506,38),(118,520,42),(182,524,44),(244,518,42),(304,506,38))):puff(a,b,r_*gr)
    LW[0]=2.2;B('hand',2);rch=6*sn(k//2*2,12)
    tube([(266,290),(318,352),(286+rch,428)],36,25,SUIT,1.6);ell(244,300,34,38,SUIT);line([(262,328),(270,352),(271,372)],1.6);move(lambda x,y:(x+rch,y))
    shape([(254,424,1),(312,440,1),(306,456,1),(248,440,1)],WH,1.5);shape([(252,438),(228,452),(206,452,1),(182,466),(186,476),(210,474,1),(188,496),(196,506),(222,488,1),(212,518),(224,524),(242,496,1),(242,522),(256,524),(262,494,1),(284,500),(292,488),(300,466),(304,454)],'#FFF6E6',1.6);line([(232,466),(244,474)],1);line([(238,482),(250,482)],1);T.pop()
    tube([(104,290),(46,346),(58,410)],36,24,SUIT,1.6);ell(126,300,34,38,SUIT);line([(108,328),(100,352),(99,372)],1.6);shape([(176,262),(194,262),(200,330),(186,350),(172,330)],'#2E8C86',1.3);shape([(32,404),(36,440),(60,452),(84,440),(86,408),(60,398)],'#FFF6E6',1.6);[line([(a,432),(a+2,448)],1.1) for a in(48,60,72)]
    LW[0]=1.9;awake(184,292,2.0,4+2*sn(k,8),open_=op);T.pop()
    LW[0]=1.5;B('fx',4)
    for i,(a,b,r_) in enumerate(((116,456,34),(166,466,42),(222,474,26),(84,474,26))):puff(a+(a-150)*k*.01,b-k*.3,r_*gr)
    e=1-math.exp(-k/5)
    for i,(x,y,d,s) in enumerate(((34,150,-24,1.2),(322,120,30,1),(310,214,12,.8),(26,250,40,.9),(96,66,-38,.8),(258,54,18,.9))):
        X=180+(x-180)*e*1.05;Y=430+(y-430)*e+max(0,k-10)*1.5;rot(X+5*sn(k,20,i*.2),Y,d+k*(5 if i%2 else -6));place(0,0,s);shape([(-17,-22,1),(15,-24,1),(18,18),(-14,22,1)],WH,1.3);[line([(-10,b),(10,b-1)],.9,'#8A8A84') for b in(-12,-5,2,9)];off();off()
    for i,(X1,Y1,w,d) in enumerate(((330,560,58,-24),(40,526,62,-12),(300,330,40,40),(60,300,36,-50),(212,610,40,10))):
        e2=1-math.exp(-k/4);X=180+(X1-180)*e2;Y=440+(Y1-440)*e2-70*math.sin(min(1,k/13)*math.pi)+(max(0,k-13)*5 if i in(2,3) else 0);rot(X,Y,d+max(0,13-k)*18*(1 if i%2 else -1));shape([(-w/2,-9,1),(w/2,-10,1),(w/2,8,1),(-w/2,9,1)],WOOD3,1.6);shape([(-w/2,9,1),(w/2,8,1),(w/2,15,1),(-w/2,16,1)],WOOD2,1.4);off()
    LW[0]=1.35;B('lead',0);q=(k//3)%2;x=104+k*1.1;hop=9*abs(sn(k,12))+(46*math.sin(min(1,k/9)*math.pi) if k<9 else 0);ell(x,596,34,7,SH);place(x,588-hop,1.12,-.22 if q else -.12)
    if q:leg(-9,-14,-26,-4,-20);leg(8,-14,24,-8,30)
    else:leg(-9,-14,-12,-1,10);leg(8,-14,10,-14,-30)
    v=5*sn(k,6);arm([(14,-48),(30,-66),(34+v*.5,-90+v)],'fist');torso();head(EYE(s=(1.5,1.55),p=(3,-4),pr=.6,m='scream',stretch=12,hair=9,sweat=1));arm([(-10,-47),(-28,-62),(-32-v*.5,-86-v)],'fist');off()
def selfie():
    """the boss's answer: his own smile, the screaming boy behind him"""
    shape([(-40,-60,1),(40,-60,1),(40,60,1),(-40,60,1)],'#8FC7DE',edge=False);l=LW[0];LW[0]=l*.42
    shape([(-40,14,1),(40,14,1),(40,60,1),(-40,60,1)],'#CFA27C',edge=False)
    B('lead',0);place(-7.5,10,.27);leg(-9,-14,-26,-4,-20);leg(8,-14,24,-8,30);arm([(14,-48),(30,-66),(34,-90)],'fist');torso();head(EYE(s=(1.5,1.55),p=(3,-2),pr=.7,m='scream',stretch=12,hair=9));arm([(-10,-47),(-28,-62),(-32,-86)],'fist');off()
    LW[0]=l*.5;shape([(-10,26),(-5,18.5),(7,16.5),(18,18),(28,30),(-12,30)],SUIT,1.5);awake(7.5,21,.235,5,smile=1);LW[0]=l
def reply(on,s=1):
    """his chat again: empty, then the answer arrives"""
    shape([(-40,-60,1),(40,-60,1),(40,60,1),(-40,60,1)],'#E9F1FB',edge=False);shape([(-40,-60,1),(40,-60,1),(40,-28,1),(-40,-28,1)],'#3D5FA8',edge=False)
    ell(-13,-32.5,3.6,3.6,'#F6E9DA');shape([(-17,-34,1),(-9,-34,1),(-9.6,-33,1),(-16.4,-33,1)],HATC,edge=False);shape([(-15.6,-34),(-15,-37.4),(-11,-37.4),(-10.4,-34)],HATC,edge=False);shape([(-16,-31),(-13,-32),(-10,-31),(-13,-30)],'#34332F',edge=False);shape([(-7,-34,1),(9,-34,1),(9,-32,1),(-7,-32,1)],'#DCE6F7',edge=False)
    if on:place(.2,0,s*.94);shape([(-17,-23,1),(18,-23,1),(18,21,1),(-17,21,1)],WH,.8,'#8C99B5');c.save();path([(-15,-21,1),(16,-21,1),(16,19,1),(-15,19,1)]);c.clip();place(.5,0,1);selfie();off();c.restore();off()
def s9(f):                                                 # the punchline: the boss sends one back
    k=f-458;on=k>=11;shk=(1.8 if k%2 else -1.8) if 11<=k<19 else 0;bigphone(lambda:reply(on,1+.2*spring(k-11,-1,8,3)),dx=shk,deg=-4,thumb=0);base()
SH_=[(0,s1),(42,s2),(74,s3),(118,s4),(152,s4b),(174,s5a),(214,s5),(274,s6),(330,s7),(396,s7b),(418,s8),(458,s9)]
SIZE=(1080,1920) if K==6 else (360,640)
def frame(f):
    LW[0]=1;FLAT[0]=1;T[:]=[lambda x,y:(x,y)];c.reset_clip();B('ground',0);paper();[s for a,s in SH_ if a<=f][-1](f);im=grab().convert('RGB').resize(SIZE,Image.LANCZOS)
    if 454<=f<458:im=Image.blend(im,Image.new('RGB',SIZE,'white'),(.82,.7,.45,.22)[f-454])   # the boss's camera flash
    return im
def job(a):f,out=a;frame(f).save(f'{out}/{f:04d}.png',compress_level=1);return f
if __name__=='__main__':
    out=os.path.join(CWD0,sys.argv[1]);os.makedirs(out,exist_ok=True);q=sys.argv[2:]
    F=[int(x) for x in q[0].split(',')] if q and ',' in q[0] else list(range(int(q[0]) if q else 0,(int(q[1]) if len(q)>1 else END-1)+1,int(q[2]) if len(q)>2 else 1))
    t=time.time()
    with ProcessPoolExecutor(4) as ex:list(ex.map(job,[(f,out) for f in F],chunksize=4))
    print(len(F),'frames',round(time.time()-t,1),'s')
