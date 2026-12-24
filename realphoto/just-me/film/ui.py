"""What the car's two screens show. Every state is drawn once at 4x and shrunk. No brand.
disp(t) -> centre screen, clu(t) -> gauges, as linear-light float RGB"""
import sys,os,json,math,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont,ImageFilter
FD=os.environ.get('FONTS','/usr/share/fonts/opentype/inter'); K=2; DW,DH=1296,784; CLW,CLH=1168,416
_f={}
def F(s,w='Medium',disp=False): k=(s,w,disp); _f.setdefault(k,ImageFont.truetype(f"{FD}/Inter{'Display' if disp else ''}-{w}.otf",int(s*K))); return _f[k]
WHT,DIM,FAI=(236,240,246),(148,158,174),(84,93,108); GRN,RED,AMBR,BLU=(48,209,108),(255,69,58),(255,170,52),(86,156,255)
class D:
    def __init__(s,w,h,bg): s.w,s.h=w,h; s.i=Image.new('RGB',(w*K,h*K),bg); s.d=ImageDraw.Draw(s.i,'RGBA')
    def t(s,x,y,t,sz,c=WHT,w='Medium',a='mm',disp=False): s.d.text((x*K,y*K),t,font=F(sz,w,disp),fill=c,anchor=a)
    def rr(s,x0,y0,x1,y1,r,fill=None,out=None,lw=2): s.d.rounded_rectangle([x0*K,y0*K,x1*K,y1*K],r*K,fill=fill,outline=out,width=int(lw*K))
    def c(s,x,y,r,fill=None,out=None,lw=2): s.d.ellipse([(x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K],fill=fill,outline=out,width=int(lw*K))
    def l(s,P,c,lw=3): s.d.line([(x*K,y*K) for x,y in P],fill=c,width=int(lw*K),joint='curve'); [s.c(*P[q],lw/2,c) for q in (0,-1)]
    def p(s,P,c): s.d.polygon([(x*K,y*K) for x,y in P],fill=c)
    def arc(s,x,y,r,a,b,c,lw): s.d.arc([(x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K],a,b,fill=c,width=int(lw*K))
    def out(s): q=np.asarray(s.i.resize((s.w,s.h),Image.LANCZOS)).astype('f4')/255; return q**2.2
# ---------- drawn symbols ----------
def handset(d,x,y,s,c,ang=0.):
    A=lambda px,py:(x+s*(px*math.cos(ang)-py*math.sin(ang)),y+s*(px*math.sin(ang)+py*math.cos(ang))); q=[A(math.cos(u)*1.0,-.62*math.sin(u)+.34) for u in np.linspace(math.radians(170),math.radians(10),24)]; r=[A(math.cos(u)*.62,-.36*math.sin(u)+.34) for u in np.linspace(math.radians(10),math.radians(170),24)]; d.p(q+r,c)
    for sg in (-1,1): e=[A(sg*(.80+a),.36+b) for a,b in ((-.22,-.20),(.21,-.20),(.21,.20),(-.22,.24))]; d.p(e,c); d.l(e+[e[0]],c,s*.12)
def mic(d,x,y,s,c,off=False):
    d.rr(x-.26*s,y-.80*s,x+.26*s,y+.12*s,.26*s,c); d.arc(x,y-.10*s,.52*s,0,180,c,.14*s); d.l([(x,y+.42*s),(x,y+.74*s)],c,.14*s); d.l([(x-.28*s,y+.76*s),(x+.28*s,y+.76*s)],c,.14*s)
def keys(d,x,y,s,c): [d.c(x+(i-1)*.52*s,y+(j-1)*.52*s,.145*s,c) for i in range(3) for j in range(3)]
def spk(d,x,y,s,c,waves=2): d.p([(x-.72*s,y-.24*s),(x-.40*s,y-.24*s),(x,y-.60*s),(x,y+.60*s),(x-.40*s,y+.24*s),(x-.72*s,y+.24*s)],c); [d.arc(x-.05*s,y,(.36+.30*k)*s,-48,48,c,.12*s) for k in range(waves)]
def phone(d,x,y,s,c): d.rr(x-.40*s,y-.76*s,x+.40*s,y+.76*s,.14*s,None,c,.12*s); d.l([(x-.10*s,y+.54*s),(x+.10*s,y+.54*s)],c,.09*s)
def person(d,x,y,s,c): d.c(x,y-.34*s,.30*s,c); d.d.pieslice([(x-.62*s)*K,(y+.08*s)*K,(x+.62*s)*K,(y+1.28*s)*K],180,360,fill=c)
def seat(d,x,y,s,c):                                                                     # belted person seen from the front
    d.c(x,y-.62*s,.26*s,c); d.rr(x-.46*s,y-.28*s,x+.46*s,y+.72*s,.24*s,c); d.l([(x+.34*s,y-.24*s),(x-.40*s,y+.62*s)],(9,12,17),.15*s)
def sig(d,x,y,n): [d.rr(x+i*9,y-6-i*5,x+i*9+6,y+8,1.5,WHT if i<n else FAI) for i in range(4)]
BG=(10,13,19); PNL=(22,27,36); PN2=(33,40,52)
def disp(mode,mm,ss,clock,spkr=True,step=0,stars=0,k5=False,typed=0.):
    d=D(DW,DH,BG)
    if mode=='off': return D(DW,DH,(1,1,2)).out()
    # left rail and status line, always there
    d.d.rectangle([0,0,112*K,DH*K],fill=(15,19,27)); 
    for i,(y,f) in enumerate(((130,'home'),(270,'phone'),(410,'music'),(550,'map'),(680,'car'))):
        c=WHT if (f=='phone') else DIM
        if f=='phone': d.rr(18,y-50,94,y+50,20,PN2); handset(d,56,y-4,26,c,0)
        elif f=='home': d.p([(30,y),(56,y-24),(82,y)],c); d.rr(37,y-3,75,y+24,4,c)
        elif f=='music': d.l([(46,y+18),(46,y-20),(74,y-26),(74,y+12)],c,5); d.c(39,y+18,9,c); d.c(67,y+12,9,c)
        elif f=='map': d.p([(56,y+28),(36,y-2),(76,y-2)],c); d.c(56,y-8,21,c); d.c(56,y-8,8,(15,19,27))
        else: d.rr(30,y-6,82,y+16,7,c); d.p([(39,y-4),(47,y-22),(65,y-22),(73,y-4)],c); d.c(42,y+18,7,c); d.c(70,y+18,7,c)
    d.t(152,46,clock,34,WHT,'SemiBold','lm'); d.t(640,46,'38°F',28,DIM,'Medium'); sig(d,1146,48,2); d.t(1190,46,'LTE',22,DIM,'SemiBold','lm'); 
    d.l([(1096,30),(1112,60),(1104,68),(1104,24),(1112,32),(1096,62)],BLU,3)
    if mode=='boot': d.t(700,400,'Connecting phone …',40,DIM); d.arc(700,300,34,step*40,step*40+270,BLU,6); return d.out()
    d.rr(144,92,DW-32,DH-34,30,PNL)
    if mode in('call','end'):
        d.c(270,262,74,(47,74,112)); handset(d,270,254,38,WHT,0); d.t(384,222,'Roadside Help',60,WHT,'SemiBold','lm'); 
        if mode=='end': d.t(384,294,'Call ended',38,RED,'Medium','lm')
        else:
            d.c(393,296,8,GRN); d.t(416,296,f'{mm:02d}:{ss:02d}',42,GRN,'SemiBold','lm'); d.t(560,297,'On call' if spkr else 'On phone',32,DIM,'Medium','lm')
        # where the sound goes
        d.rr(184,384,DW-72,478,24,PN2); half=(184+DW-72)/2; a=(184,half) if spkr else (half,DW-72); d.rr(a[0]+6,390,a[1]-6,472,20,(66,98,150) if mode=='call' else PN2)
        c1,c2=(WHT,DIM) if spkr else (DIM,WHT); spk(d,300,431,26,c1); d.t(344,431,'Car speakers',31,c1,'SemiBold','lm'); phone(d,830,431,26,c2); d.t(868,431,'Phone',31,c2,'SemiBold','lm')
        for i,(n,f) in enumerate((('Mute',mic),('Keypad',keys),('Contacts',person))):
            x=268+i*186; d.c(x,584,56,PN2); f(d,x,584,28,WHT if mode=='call' else FAI); d.t(x,674,n,27,DIM)
        d.rr(834,528,DW-72,640,56,(214,52,48) if mode=='call' else PN2); handset(d,944,576,34,WHT,0); d.t(996,584,'End',38,WHT,'SemiBold','lm')
    if mode=='survey':
        d.c(236,180,44,(47,74,112)); handset(d,236,175,23,WHT,0); d.t(306,160,'Roadside Help',40,WHT,'SemiBold','lm'); d.c(313,206,6,GRN); d.t(330,206,f'{mm:02d}:{ss:02d}',29,GRN,'SemiBold','lm'); d.t(700,316,'How safe did you feel tonight?',46,WHT,'SemiBold')
        for i in range(5):
            x=700+(i-2)*172; on=i<stars; P=[(x+(62 if q%2==0 else 26)*math.sin(q*math.pi/5),462-(62 if q%2==0 else 26)*math.cos(q*math.pi/5)) for q in range(10)]; d.p(P,(255,214,102) if on else (52,62,79)); d.t(x,570,str(i+1),34,WHT if on else DIM,'SemiBold')
        d.t(700,668,'Thank you. Drive safely!' if stars==5 else 'Say or tap a number',36,GRN if stars==5 else DIM,'Medium')
    return d.out()
def clu(mph=0,belts=(1,0,1),haz=False,msg='key',flash=False,gear='P',on=True,clock='2:47',ready=False,left=False):
    """gauges: speed in the middle, the car's own seat map on the right. belts: driver, front passenger, rear (left, middle, right) -> which are fastened"""
    d=D(CLW,CLH,(7,9,14))
    if not on: return D(CLW,CLH,(1,1,1)).out()
    d.t(584,176,str(mph),150,WHT,'SemiBold','mm',True); d.t(584,280,'mph',34,DIM); 
    for i,g in enumerate('PRND'): d.t(494+i*60,356,g,42 if g==gear else 34,WHT if g==gear else FAI,'Bold' if g==gear else 'Medium')
    for sg in (-1,1):
        x=584+sg*190; c=GRN if haz else (26,38,34); d.p([(x+sg*34,76),(x,44),(x,62),(x-sg*30,62),(x-sg*30,90),(x,90),(x,108)],c)
    # left: message
    d.rr(24,132,356,392,22,(17,21,30))
    if msg=='key': d.c(118,216,27,None,AMBR,8); d.l([(145,216),(232,216)],AMBR,9); d.l([(208,216),(208,240)],AMBR,9); d.l([(229,216),(229,236)],AMBR,9); d.t(190,300,'Key not found',38,AMBR,'SemiBold'); d.t(190,350,'Engine will not start',25,DIM)
    elif msg=='lock': d.rr(150,206,230,268,10,GRN); d.arc(190,206,27,180,360,GRN,10); d.t(190,322,'Doors locked',38,WHT,'SemiBold')
    elif msg=='light': d.d.pieslice([(150)*K,184*K,(222)*K,256*K],90,270,fill=AMBR); [d.l([(204,190+j*20),(246,190+j*20)],AMBR,6) for j in range(4)]; d.t(190,310,'Lights off',38,WHT,'SemiBold'); d.t(190,356,'Saving battery',25,DIM)
    elif msg=='belt': c=RED if not flash else (120,34,30); d.rr(30,138,350,386,18,(58,15,16)); seat(d,190,216,46,c); d.t(190,308,'Rear seat belt',35,WHT,'SemiBold'); d.t(190,354,'unfastened',35,WHT,'SemiBold')
    elif msg=='door': d.rr(158,160,222,290,18,None,WHT,6); d.p([(158,196),(110,222),(110,242),(158,232)],RED); d.t(190,338,'Door open',38,WHT,'SemiBold')
    elif msg=='keyok': d.c(118,216,27,None,GRN,8); d.l([(145,216),(232,216)],GRN,9); d.l([(208,216),(208,240)],GRN,9); d.l([(229,216),(229,236)],GRN,9); d.t(190,300,'Key found',38,GRN,'SemiBold'); d.t(190,350,'Ready to drive',25,DIM)
    # right: the seats
    d.rr(812,132,1144,392,22,(17,21,30)); d.t(978,166,'SEAT BELTS',23,DIM,'SemiBold')
    for (x,y),b in zip(((914,232),(1042,232),(884,330),(978,330),(1072,330)),belts): seat(d,x,y,33,{0:(46,54,68),1:GRN,2:RED if not flash else (110,32,28)}[b])
    d.t(60,76,clock,34,WHT,'SemiBold','lm'); d.t(1108,76,'38°F',30,DIM,'Medium','rm'); return d.out()
if __name__=='__main__':
    q=lambda a:(np.clip(a,0,1)**(1/2.2)*255).astype('u1')[...,::-1]; A=[disp('call',2,14,'2:47'),disp('call',3,40,'2:48',False),disp('survey',5,2,'2:50',stars=5)]; B=[clu(0,(1,0,1,0,0),True),clu(0,(1,0,2,0,0),False,'belt'),clu(7,(1,0,0,0,0),False,'keyok',gear='D')]
    a=np.hstack([cv2.resize(q(x),(648,392),interpolation=cv2.INTER_AREA) for x in A]); b=np.hstack([cv2.resize(q(x),(648,231),interpolation=cv2.INTER_AREA) for x in B]); cv2.imwrite('ui.jpg',np.vstack([a,b]))
