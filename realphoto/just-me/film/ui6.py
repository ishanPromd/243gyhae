"""what the two screens of the car show. centre(...) -> portrait display, gauges(...) -> the arched cluster; linear-light float RGB. Drawn by code, no brand."""
import numpy as np,cv2,math; from PIL import Image,ImageDraw,ImageFilter
from ui import D,F,K,handset,mic,keys,spk,phone,seat,sig
W,H=880,1100; CW,CH=1288,562
INK=(237,242,246); MUT=(139,152,166); LOW=(70,82,96); ICE=(120,214,222); MINT=(74,214,140); ROSE=(255,82,74); SUN=(255,166,64); BG=(7,10,14); CARD=(20,27,35); CARD2=(32,42,53)
_map=None
def mapimg(w=808,h=300):
    """a night map: one road through woods, a creek, a side track"""
    global _map
    if _map is None:
        r=np.random.default_rng(4); n=cv2.GaussianBlur(r.normal(size=(h*K,w*K)).astype('f4'),(0,0),38); n/=n.std(); b=np.zeros((h*K,w*K,3),'f4')+np.array((17,27,30)); b+=np.clip(n-.1,0,1)[...,None]*np.array((4,16,12)); im=Image.fromarray(b.clip(0,255).astype('u1')); d=ImageDraw.Draw(im); L=lambda P,c,lw:(d.line([(x*K,y*K) for x,y in P],fill=c,width=int(lw*K),joint='curve'))
        x=np.linspace(-20,w+20,90); y=h*.60-.16*h*np.sin(x/210.)-.10*x+30; R=list(zip(x,y)); c=np.linspace(-20,h+20,60); L([(w*.74+26*math.sin(q/40)+q*.22,q) for q in c],(24,52,66),9); L([(w*.30-q*.35+12*math.sin(q/30),h*.58-q) for q in np.linspace(0,h,30)],(52,64,74),5); L([(w*.60+q*.5,h*.50+q) for q in np.linspace(0,h,20)],(44,56,66),4); L(R,(38,50,60),19); L(R,(104,122,136),13); _map=np.asarray(im).copy()
    return _map
def glyph(d,x,y,s,c,k):
    if k=='seat': d.rr(x-.10*s,y-.7*s,x+.26*s,y+.18*s,.14*s,c); d.rr(x-.46*s,y+.12*s,x+.26*s,y+.42*s,.14*s,c); [d.l([(x-.40*s+i*.28*s,y+.62*s),(x-.32*s+i*.28*s,y+.82*s)],c,.09*s) for i in range(3)]
    if k=='fan': [d.d.pieslice([(x-.6*s)*K,(y-.6*s)*K,(x+.6*s)*K,(y+.6*s)*K],a,a+58,fill=c) for a in (0,90,180,270)]; d.c(x,y,.15*s,CARD)
    if k=='glass': d.arc(x,y+.55*s,.95*s,215,325,c,.11*s); d.l([(x-.55*s,y+.42*s),(x+.55*s,y+.42*s)],c,.11*s); [d.l([(x+q*.34*s,y+.24*s),(x+q*.34*s+.06*s,y-.02*s),(x+q*.34*s-.04*s,y-.2*s)],c,.09*s) for q in (-1,0,1)]
_c={}
def base(mode,mm,ss,clock,spkr,stars,eta):
    k=(mode,mm,ss,clock,spkr,stars,eta)
    if k in _c: return _c[k]
    if len(_c)>6: _c.pop(next(iter(_c)))
    d=D(W,H,BG); d.t(40,46,clock,44,INK,'SemiBold','lm'); d.t(W-40,46,'38°F',36,MUT,'Medium','rm'); sig(d,W-196,48,2); d.t(W-268,48,'LTE',26,MUT,'SemiBold','lm')
    m=mapimg(); mk=Image.new('L',(808*K,300*K),0); ImageDraw.Draw(mk).rounded_rectangle([0,0,808*K-1,300*K-1],34*K,fill=255); d.i.paste(Image.fromarray(m),(36*K,86*K),mk); d.d=ImageDraw.Draw(d.i,'RGBA')
    if eta and mode=='call': d.rr(60,302,414,368,33,(9,13,18,225)); d.t(90,336,'Tow truck',32,MUT,'Medium','lm'); d.t(388,336,eta,34,ICE,'SemiBold','rm')
    else: d.rr(60,302,372,368,33,(9,13,18,225)); d.t(90,336,'Location shared',32,MUT,'Medium','lm')
    d.rr(36,404,W-36,944,38,CARD)
    if mode=='call':
        d.c(120,498,50,(34,74,84)); handset(d,120,492,27,INK,0); d.t(194,498,'Roadside Help',64,INK,'SemiBold','lm'); d.t(72,612,f'{mm}:{ss:02d}',92,MINT,'SemiBold','lm',True); d.t(72,690,'Car speakers' if spkr else 'On phone',34,MUT,'Medium','lm')
        for i,(n,f,on) in enumerate((('Mute',mic,0),('Keys',keys,0),('Speaker',spk,spkr),('End',handset,2))):
            x=140+i*200; c=ROSE if on==2 else ICE if on else CARD2; d.c(x,814,58,(206,52,50) if on==2 else c); g=(10,16,20) if on==1 else INK; f(d,x+(6 if f is spk else 0),814+(-8 if f is handset else 0),31,g); d.t(x,906,n,31,MUT if on!=1 else INK,'Medium')
    if mode=='end': d.c(120,498,50,CARD2); handset(d,120,492,27,MUT,0); d.t(194,498,'Roadside Help',64,INK,'SemiBold','lm'); d.t(W/2,660,'Call ended',66,MUT,'SemiBold'); d.t(W/2,740,f'{mm}:{ss:02d}',46,LOW,'Medium')
    if mode=='survey':
        d.c(100,470,34,(34,74,84)); handset(d,100,466,18,INK,0); d.t(150,470,'Roadside Help',40,MUT,'SemiBold','lm'); d.t(W-72,470,f'{mm}:{ss:02d}',38,MINT,'SemiBold','rm'); d.t(W/2,574,'How safe did you',68,INK,'SemiBold'); d.t(W/2,650,'feel tonight?',68,INK,'SemiBold')
        for i in range(5): x=W/2+(i-2)*148; on=i<stars; d.p([(x+(62 if q%2==0 else 27)*math.sin(q*math.pi/5),772-(62 if q%2==0 else 27)*math.cos(q*math.pi/5)) for q in range(10)],(255,206,96) if on else (54,68,82))
        d.t(W/2,888,'Thank you. Drive safely!' if stars==5 else 'Say or tap 1 to 5',42,MINT if stars==5 else MUT,'Medium')
    d.rr(36,964,W-36,1078,38,CARD); d.t(76,1021,'68°',56,INK,'SemiBold','lm'); d.t(W-76,1021,'68°',56,INK,'SemiBold','rm'); glyph(d,288,1016,34,SUN,'seat'); glyph(d,W/2,1021,34,MUT,'fan'); glyph(d,W-288,1010,34,MUT,'glass')
    _c[k]=d.out(); return _c[k]
def centre(mode='call',mm=2,ss=14,clock='2:47',spkr=True,stars=0,eta='',wave=None,pulse=0.):
    """wave: 26 bar heights 0..1 (who is talking right now), pulse: 0..1 of the ring around our position on the map"""
    I=base(mode,mm,ss,clock,spkr,stars,eta).copy(); x,y=430,228; r=16+44*pulse; Y,X=np.mgrid[y-64:y+64,x-64:x+64]; q=np.hypot(X-x,Y-y); lin=lambda c:(np.array(c,'f4')/255)**2.2; J=I[y-64:y+64,x-64:x+64]
    for a,c in ((np.clip(r-q,0,1)*.38*(1-pulse),ICE),(np.clip(20-q,0,1),(240,250,252)),(np.clip(14-q,0,1),(38,150,170))): J=J*(1-a[...,None])+a[...,None]*lin(c)
    I[y-64:y+64,x-64:x+64]=J
    if mode=='call' and wave is not None:
        for i,h in enumerate(wave): x=430+i*15; h=max(4,58*h); cv2.rectangle(I,(int(x*16),int((634-h)*16)),(int((x+7)*16),int((634+h)*16)),tuple(float(v) for v in lin(ICE if h>5 else LOW)),-1,cv2.LINE_AA,4)
    return I
_g={}
def seatmap(d,x,y,s,belts,flash):
    """the car from above, five seats"""
    d.rr(x-1.02*s,y-1.70*s,x+1.02*s,y+1.62*s,.62*s,(17,24,31),(62,76,90),.05*s); d.d.pieslice([(x-.78*s)*K,(y-1.30*s)*K,(x+.78*s)*K,(y-.50*s)*K],200,340,fill=(38,49,60))
    for (u,v),b in zip(((-.42,-.26),(.42,-.26),(-.56,.78),(0,.78),(.56,.78)),belts):
        c={0:(52,64,77),1:MINT,2:ROSE if not flash else (110,34,30)}[b]; w=.33 if v<0 else .24; d.rr(x+(u-w)*s,y+(v-.30)*s,x+(u+w)*s,y+(v+.42)*s,.14*s,c)
        if b: d.l([(x+(u+w*.72)*s,y+(v-.20)*s),(x+(u-w*.72)*s,y+(v+.32)*s)],(8,12,16),.10*s)
def keysym(d,x,y,s,c): d.c(x-.52*s,y,.34*s,None,c,.13*s); d.l([(x-.16*s,y),(x+.86*s,y)],c,.14*s); d.l([(x+.52*s,y),(x+.52*s,y+.30*s)],c,.14*s); d.l([(x+.82*s,y),(x+.82*s,y+.25*s)],c,.14*s)
def gauges(mph=0,belts=(1,0,1,0,0),haz=False,msg='key',flash=False,gear='P',clock='2:47'):
    k=(mph,belts,haz,msg,flash,gear,clock)
    if k in _g: return _g[k]
    if len(_g)>8: _g.pop(next(iter(_g)))
    d=D(CW,CH,(6,8,12)); 
    for i,c in enumerate(((9,13,18),(12,17,23))): d.d.ellipse([(644-520+i*60)*K,(60+i*40)*K,(644+520-i*60)*K,(980-i*20)*K],fill=c)
    for sg in (-1,1): x=644+sg*160; c=MINT if haz else (24,38,34); y=262; d.p([(x+sg*36,y),(x,y-35),(x,y-15),(x-sg*31,y-15),(x-sg*31,y+15),(x,y+15),(x,y+35)],c)          # beside the speed: the rim hides the upper edge
    seatmap(d,1010,338,104,belts,flash)
    if msg=='belt':
        c=ROSE if not flash else (120,36,32); d.rr(238,166,838,470,34,(52,14,15)); seat(d,340,318,66,c); d.t(430,270,'Rear seat belt',56,INK,'SemiBold','lm'); d.t(430,344,'unfastened',56,c,'SemiBold','lm'); return _g.setdefault(k,d.out())
    d.t(644,284,str(mph),196,INK,'SemiBold','mm',True); d.t(644,400,'mph',42,MUT,'Medium'); [d.t(554+i*60,486,g,50 if g==gear else 38,INK if g==gear else LOW,'Bold' if g==gear else 'Medium') for i,g in enumerate('PRND')]
    x=330
    def two(a,b,c=INK): d.t(x,372,a,54,c,'SemiBold'); d.t(x,436,b,37,MUT,'Medium')
    if msg=='key': keysym(d,x-8,278,78,SUN); two('Key not found','Engine won’t start',SUN)
    if msg=='lock': d.rr(x-52,262,x+52,330,14,MINT); d.arc(x,262,34,180,360,MINT,13); two('Doors locked','4 of 4')
    if msg=='light': d.d.pieslice([(x-62)*K,(240)*K,(x+22)*K,(324)*K],90,270,fill=SUN); [d.l([(x+0,248+j*23),(x+52,248+j*23)],SUN,8) for j in range(4)]; two('Lights off','Saving battery')
    if msg=='door': d.rr(x-34,232,x+34,330,18,None,INK,7); d.p([(x-34,262),(x-92,292),(x-92,314),(x-34,300)],ROSE); two('Door open','Driver side',ROSE)
    if msg=='keyok': keysym(d,x-8,278,78,MINT); two('Key found','Ready to drive',MINT)
    return _g.setdefault(k,d.out())
if __name__=='__main__':
    q=lambda a:(np.clip(a,0,1)**(1/2.2)*255).astype('u1')[...,::-1]; r=np.random.default_rng(1); w=np.abs(np.sin(np.arange(26)*.5))*r.random(26); A=[centre(wave=w,pulse=.5),centre('call',3,40,'2:48',False,0,'25 min',w*0+.02,.2),centre('survey',5,2,'2:50',stars=5)]; B=[gauges(0,haz=True),gauges(0,(1,0,2,0,0),msg='belt'),gauges(7,(1,0,0,0,0),msg='keyok',gear='D')]
    cv2.imwrite('ui6.jpg',np.vstack([np.hstack([cv2.resize(q(x),(560,700),interpolation=cv2.INTER_AREA) for x in A]),np.hstack([cv2.resize(q(x),(560,244),interpolation=cv2.INTER_AREA) for x in B])]))
