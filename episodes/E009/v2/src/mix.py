"""The Quiet Snack, second version: sound mix. Usage: mix.py RAW_DIR AUDIOKIT_DIR OUT.wav CUES.csv"""
import sys;sys.path.insert(0,sys.argv[2])
import audiokit as A
from audiokit import *
N=474;init(N,sys.argv[1]);R=np.random.default_rng(5);nz=lambda x:x/(abs(x).max()+1e-9);O=12;_p=A.put
def put(f,x,db,pan=0,aid='X',why='',end=None):_p(f-O,x,db,pan,aid,why,None if end is None else end-O)
def wide(i,keys,lo,hi,off,why):
    x=load(i);n=N*2000;keys=[(max(0,a-O),b) for a,b in keys]
    for c,o in((0,0),(1,off)):
        y=bp(np.resize(np.roll(x,-int(o*SR)),n),lo,hi);y/=np.sqrt((y**2).mean())+1e-9;A.bed[:,c]+=auto(y,keys)
    A.LOG.append((0,'0.000',0,i,keys[0][1],0,why))
wide('484190',[(12,-37),(94,-37),(96,-44),(174,-44),(176,-90),(252,-90),(270,-42),(304,-42),(306,-90),(361,-90),(363,-37),(390,-37),(392,-90),(406,-90),(410,-40),(424,-42),(444,-90),(486,-90)],120,2200,7,'very quiet big room')
def ticks(a,b,step,db,pan=-10,why='wall clock'):
    for i,f in enumerate(np.arange(a,b,step)):put(f,bp(tick(1250 if i%2 else 1600),300,5000),db,pan,'S-clock',why)
page=lambda f,db,p:put(f,clip('457767',0,.35,lo=200,hi=7000),db,p,'457767','newspaper page')
def wind(d,c0,c1,bands=((90,500),(300,1200),(900,3500))):
    n=int(d*SR);x=np.zeros(n);w=R.normal(size=n+4000)
    for k,(lo,hi)in enumerate(bands):x+=bp(w,lo,hi)[2000:2000+n]*(.6+.4*np.sin(np.arange(n)/SR*2*np.pi*(1.3+k*.9)+k))/(k+1)
    return nz(fades(x*np.interp(np.linspace(0,1,n),[0,.2,.8,1],[c0,1,.9,c1]),.03,.1))
eyes=lambda f,db,p,q=1.9:put(f,clip('362198',1.5,1.58,pitch=q,lo=400,hi=7000),db,p,'362198','eyes move')
# 1 the hall
ticks(13,26,12,-27);put(14,nz(noise(.12,300,2500,.05)),-20,8,'S-cloth','his hand goes to the bag')
put(26,clip('118808',.1,.42,lo=250,hi=8000),-3.5,8,'118808','CRINKLE',end=37);put(28,clip('118808',1.5,1.9,pitch=1.1,lo=250,hi=8000),-6,8,'118808','CRINKLE',end=37);put(26,mid(thud(),.8),-9,5,'S-hit','the crinkle feels huge')
for i,p in enumerate((-55,-45,-35,48)):put(29.5+i*.6,nz(noise(.07,250,1900,.025)),-13,p,'S-neck','heads snap round')
put(31,clip('71853',0,.3,lo=120,hi=8000),-7,0,'71853','record scratch: everybody looks');eyes(40,-18,-8);eyes(50,-18,8,2.1)
put(58,clip('431140',.1,1.15,pitch=1.0,lo=500,hi=9000,fi=.05,fo=.12),-10,42,'431140','shhh');put(58,clip('431140',.1,1.15,pitch=.72,lo=300,hi=5000,fi=.05,fo=.12),-15,30,'431140','shhh, low')
put(74,clip('450624',.57,1.0,lo=90),-14,5,'450624','he swallows');put(86,nz(noise(.12,300,2200,.05)),-19,40,'S-cloth','she goes back to her book');page(90,-20,-50)
# 2 the bag, one millimetre at a time
for i,f in enumerate((98,107,116,125,134,143,152)):put(f,clip('22440',0,.45,pitch=1+.05*i),-9+i*.5,0,'22440','his heart',end=f+8.5)
for f,a,g in((112,.3,-7),(130,.5,-6),(148,1.0,-4.5)):put(f,clip('118808',a,a+.09,pitch=1.1,lo=500,hi=8000),g,-8,'118808','the bag opens a little');put(f+2,nz(np.sin(2*np.pi*880*np.arange(4800)/SR)*np.exp(-np.arange(4800)/900)),-22,45,'S-ear','her ear hears it')
put(162,clip('824189',.17,.3,pitch=.9),-5,-8,'824189','POP: open',end=172);put(162,clip('118808',1.8,2.1,lo=300,hi=8000),-7,-8,'118808','foil tears',end=172)
# 3 the chip
put(179,clip('580967',1.75,2.05,pitch=1.2,lo=150),-15,25,'580967','his arm comes in');put(189,clip('515625',0,.19,pitch=1.2,lo=300,hi=7000),-19,20,'515625','stop in front of his mouth');put(196,nz(noise(.06,300,2600,.018)),-11,0,'S-lip','the chip goes between his teeth');put(196,tick(700),-12,0,'S-lip','tk');eyes(204,-13,-12)
# 4 the giant bite
t=np.arange(int(28/24*SR))/SR
put(212,mid(clip('268084',.1,1.1,pitch=.8,drive=2.5,fo=.5),1),-5,0,'268084','the picture turns giant: deep boom',end=240)
for c0,(a,pn)in enumerate(((1,-60),(1.011,60))):put(212,fades(nz(sum(np.sin(2*np.pi*np.cumsum(q*a*(1+.35*(t/1.2)**2))/SR+c0) for q in(73.4,110,155.6)))*np.linspace(.3,1,len(t)),.05,.01),-15,pn,'S-tension','the jaw closes',end=240)
for f,p in((222,.5),(230,.45),(236,.42)):put(f,clip('676001',.8,1.2,pitch=p,lo=90,hi=3500),-14,0,'676001','teeth press on the chip',end=240)
for q,g in((1,-1),(.7,-2.5)):put(246,clip('816237',.02,.38,pitch=q,lo=90,hi=9000),g,0,'816237','CRUNCH')
put(246,clip('411220',.38,.7,pitch=.55,lo=120,hi=8000),-3,0,'411220','CRUNCH, giant');put(246,mid(clip('268084',.1,1.8,pitch=.75,drive=3,fo=.8),1),-1.5,0,'268084','giant bass boom')
# 5 the hall after it
put(250,clip('132929',0,1.6,pitch=.9,lo=60,hi=5000,fo=.7),-6,0,'132929','the crunch hits the hall like a bomb')
for i in range(12):put(256+i*2.6,[nz(noise(.05,300,2600,.018)),clip('457767',.03,.2,pitch=.9+.05*i,lo=200,hi=7000)][i%2],-15-i*.3,(-1)**i*(15+i*4),['S-debris','457767'][i%2],'books and papers land')
put(258,clip('439258',5.45,6.3,lo=150,hi=8000,fo=.15),-9,-30,'439258','everybody gasps',end=274)
put(272,clip('515625',0,.19,pitch=.7,lo=200,hi=6000),-9,45,'515625','she drops behind her desk');put(276,mid(thud(),.6),-13,45,'S-hit','gone')
put(284,clip('391967',0,.4,lo=150,hi=8000),-11,5,'391967','huh?')
for f,a,p in((290,0,35),(296,.9,20),(302,0,5)):put(f,mid(clip('117608',a,a+.22),.6),-8,p,'117608','slow heels, closer and closer')
# 6 the tower
put(310,wind(.6,.1,.1),-12,0,'S-rise','she rises')
for f,a,b,g,n in((310,.25,.6,-6,319),(319,.25,.6,-5,327),(327,1.45,3.2,-3.5,360)):put(f,clip('215558',a,b,lo=50,hi=8000,fo=.12 if f<327 else .5),g,0,'215558','dun dun DUNNN',end=n)
put(318,mid(thud(),1),-6,0,'S-hit','full height');put(328,clip('580967',5.75,6.2,pitch=.8,lo=90,hi=6000),-9,45,'580967','the long arm comes down');put(336,clip('118808',1.1,1.4,lo=250,hi=8000),-6,-10,'118808','she grabs the bag');put(343,clip('118808',1.75,2.1,pitch=1.1,lo=250,hi=8000),-9,15,'118808','the bag goes up');put(350,clip('242909',0,.4,lo=150,hi=8000),-11,-35,'242909','he sighs',end=361)
# 7 peace. then
ticks(364,391,12,-23);page(382,-18,-50)
put(406,clip('411220',.38,.68,lo=250,hi=8000),-3.5,42,'411220','crunch. behind her desk');put(406,clip('816237',.02,.25,pitch=1.15,lo=350,hi=8000),-8,42,'816237','crunch. behind her desk')
for i in range(3):put(411+i*2,bp(tick(1700+i*200),200,5000),-19,45,'S-crumb','crumbs on the desk')
for i,p in enumerate((-55,-45,-35,5)):put(414+i*.8,clip('362198',1.5,1.7,pitch=.5+.07*i,lo=200,hi=6000),-14,p,'362198','heads turn, slowly, together')
# 8 caught
put(424,clip('411220',.38,.6,pitch=.9,lo=200,hi=8000),-6,35,'411220','she is still chewing');put(428,clip('382660',5.75,6.0,pitch=.9,lo=200,hi=8000),-9,35,'382660','cr-');put(430,clip('71853',0,.3,lo=120,hi=8000),-6,0,'71853','record scratch: caught');eyes(434,-14,35)
put(438,clip('515625',0,.19,pitch=.8,lo=200,hi=7000),-6,-30,'515625','all fingers go up')
for i,p in enumerate((-50,-40,-30,-45,-10)):put(438+i*.5,nz(noise(.05,250,2200,.02)),-11,p,'S-fingers','fingers up')
ticks(445,470,3.5,-12,0,'ticking: nobody moves')
# 9 SHHHHH
for i,(a,x0,x1,p,pan,g)in enumerate((('431140',.15,.95,1.0,-20,0),('431140',.4,1.2,.72,40,-1),('491965',.12,.6,.75,-60,-3),('491965',.12,.6,.9,60,-3),('418370',.75,1.2,.7,0,-4),('151224',.08,.35,.45,20,-3))):put(472,clip(a,x0,x1,pitch=p,lo=250,hi=8000,fi=.004,fo=.01),-3+g,pan,a,'SHHH, everybody')
put(472,wind(.62,.9,1),-3,0,'S-wind','the wind blows her away');put(472,mid(clip('268084',.1,.9,pitch=.9,drive=3,fo=.05),1),-1.5,0,'268084','bass boom');put(472,clip('132929',0,.62,lo=60,hi=5000,fo=.01),-6,0,'132929','desk and shelves fly')
put(474,clip('104028',.15,.62,pitch=1.15,lo=250,hi=8000,fo=.02),-6,35,'104028','she screams')
m=A.mix.copy();h=np.stack([bp(m.mean(1),250,3800)]*2,1)
for ch,D in((0,((.029,.16),(.067,.11),(.113,.07))),(1,((.037,.16),(.079,.11),(.127,.07)))):
    for d,g in D:k=int(d*SR);A.mix[k:,ch]+=g*h[:-k,ch]
A.master(sys.argv[3],sys.argv[4],silent=[(a-O,b-O) for a,b in((156,161.7),(207,211.7),(240,245.7),(392,405.7),(470,471.7))])
x=None
