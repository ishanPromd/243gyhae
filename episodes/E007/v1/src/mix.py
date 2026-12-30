"""The Snack: sound mix. Usage: mix.py RAW_DIR AUDIOKIT_DIR OUT.wav CUES.csv"""
import sys;sys.path.insert(0,sys.argv[2])
from audiokit import *
init(492,sys.argv[1]);R=np.random.default_rng(5);HT=[0,.7,2.5,2.8,3.5,5.1,5.3]
nz=lambda x:x/(abs(x).max()+1e-9)
hit=lambda i,p=1,d=.3,lo=70:clip('637820',HT[i%7],HT[i%7]+d,pitch=p,lo=lo)
tap=lambda i,p=1:clip('333788',[.3,1.4,2.6,3.8][i%4],[.3,1.4,2.6,3.8][i%4]+.22,pitch=p,lo=120)
sq=lambda p,d=.1:clip('362198',1.5,1.5+d,pitch=p,lo=500)
creak=lambda p=1,t=.3:clip('506665',t,t+.42,pitch=p,lo=280,fi=.03,fo=.1)
crk=lambda t=2.4,d=.22:clip('502043',t,t+d,pitch=1.15,lo=900,fi=.01,fo=.05)
slurp=lambda d=.5,p=1.15:clip('344593',.3,.3+d,pitch=p,lo=300,fi=.03,fo=.06)
step=lambda p=1:fades(np.interp(np.arange(0,int(.11*SR)/1,p),np.arange(int(.11*SR)),foot()),.001,.02)
def bell(f,d=.7):t=np.arange(int(d*SR))/SR;return nz(sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/q) for k,a,q in((1,1,.25),(2.76,.4,.12),(5.4,.2,.05)))*np.clip(t/.002,0,1))
def rumble(d,up=True):n=int(d*SR);x=bp(rg.normal(size=n),40,260);x*=np.linspace(0,1,n)**1.5 if up else np.exp(-np.arange(n)/SR/.35);return nz(np.tanh(3*nz(x)))
bed_('484190',[(0,-38),(149,-38),(155.5,-44),(156,-90),(197.5,-90),(199,-40),(227,-40),(239.5,-34),(240,-90),(300,-90),(306,-42),(327,-42),(329,-90),(335.5,-90),(337,-41),(373,-41),(374.5,-90),(388,-90),(400,-40),(431,-40),(432.5,-90),(439,-90),(441,-40),(491,-40)],lo=90,hi=5000,why='quiet street; off in the silences and the epic scenes')
def hum(a,b,db):
    t=np.arange(int((b-a)*2000))/SR;x=np.sin(2*np.pi*100*t)+.6*np.sin(2*np.pi*200*t+1)+.35*np.sin(2*np.pi*300*t)+.15*np.sin(2*np.pi*600*t);put(a,fades(nz(x),.05,.05),db,14,'S-hum','vending machine motor hums')
hum(0,150,-33);hum(199,228,-35);hum(306,328,-34);hum(337,373,-32)
# 1 face on the glass
put(0,hit(1,.9,.35),-15,0,'637820','the snack jams');put(1,sq(.8,.16),-17,-14,'362198','hands press on the glass');put(1,crk(),-19,4,'502043','packet crinkles')
for i,f in enumerate((8,17.5,27,36.5,45)):put(f,creak(1.25+.08*(i%2),.3+.12*(i%3)),-15-i*.6,5*(-1)**i,'506665','packet swings on its coil')
put(21,clip('457294',.1,.8,pitch=1.2,lo=500,fi=.2,fo=.3),-26,0,'457294','breath on the glass');put(30,sq(1.5,.05),-27,0,'362198','he blinks')
# 2 tap, tap, tap, forehead
for i,f in enumerate((52,57,62)):put(f,tap(i,1.15),-9,-6,'333788','finger taps the glass')
put(68,crk(2.9,.12),-26,6,'502043','packet does not move')
put(84,hit(2,.85,.45),-7,-2,'637820','forehead hits the machine');put(84,tap(3,.8),-9,-2,'333788','forehead on glass');put(86,crk(),-19,8,'502043','packet swings');put(93,clip('242909',0,.8,lo=150),-18,-6,'242909','he sighs')
# 3 shaking
put(110,sq(.7,.12),-18,-8,'362198','he grabs the machine');put(112,clip('391939',.25,.95,pitch=1.35,lo=200),-12,-10,'391939','he pushes with all his power')
for i,f in enumerate(np.arange(112,138,2.62)):put(f,hit(i,.9+.2*R.random(),.17),-9.5-2*(i%2),(-1)**i*12,'637820','machine rocks');put(f+1.2,clip('482745',4.5+i*.23,4.68+i*.23,pitch=1.6,lo=500),-17,(-1)**i*16,'482745','snacks and coins rattle')
# 4 only the packet moves
for i,f in enumerate((140,145,149.5)):put(f,creak(1.3-.1*i,.35+.1*i),-13-i*4,0,'506665','packet swings, slower and slower')
put(153,tick(1500),-22,0,'S-tick','stops. still stuck')
# 5 HAHAHA
put(155,clip('515625',0,.19,lo=500),-12,0,'515625','whoosh into the laugh');put(156,mid(thud(),1.1),-8,0,'S-hit','cut hit')
put(156,clip('403058',.55,2.4,lo=150),-7,0,'403058','the whole queue laughs',end=198);put(156,clip('263775',18.2,19.95,pitch=.92,lo=100,fi=.004),-9,-22,'263775','hat man laughs',end=198);put(158,clip('93775',.7,2.3,lo=250),-10,22,'93775','woman laughs',end=198)
for k,(a,pn)in enumerate(((156,8),(156,-18),(159,14))):
    for i in range(6):put(a+i,clip('824189',.1,.2,pitch=1.1+.1*i+.1*k),-19,pn+i*2,'824189','letters pop in')
put(178,slurp(.5),-13,18,'344593','the girl just drinks')
# 6 he walks away, then...
put(198,clip('71853',0,.25,lo=150),-9,0,'71853','record scratch: laugh stops',end=201)
for i,f in enumerate((203,207,211)):put(f,step(.9+.05*i),-13,-6-4*i,'S-step','sad steps')
put(212,clip('242909',0,.6,pitch=.95,lo=150),-20,-12,'242909','sigh')
put(218,bell(2350,.9),-11,6,'S-ting','his eyes: ting');put(218,mid(clip('268084',.1,1.0,pitch=1.2,drive=2.2,fo=.3),1),-9,0,'268084','deep meme-style boom')
# 7 the run
for i,f in enumerate(np.arange(228,240,2.5)):put(f,step(1.1),-9+i*.5,-16+i*5,'S-step','fast steps')
put(229,clip('515625',0,.19,pitch=.55,lo=300),-12,0,'515625','he shoots forward');put(230,clip('104028',.15,.7,pitch=1.3,lo=250,fo=.04),-10,-6,'104028','battle cry',end=240)
# 8 the serious painting: slow motion
put(240,mid(clip('268084',.1,1.6,pitch=.85,drive=2.5,fo=.6),1),-7,0,'268084','time slows down')
for f in(244,254,263,270):put(f,clip('22440',0,.55,pitch=1.05),-7,0,'22440','slow heartbeat')
n=int(1.5*SR);t=np.arange(n)/SR;put(240,fades(nz(bp(rg.normal(size=n),300,3500)*np.linspace(.05,1,n)**2),.05,.004),-13,0,'S-wind','air screams around the shoe',end=276)
x=sum(np.sin(2*np.pi*np.cumsum(f0*(1+.9*(t/1.5)**2))/SR+i) for i,f0 in enumerate((110,165,220.5,331)));put(240,fades(np.tanh(nz(x)*2)*np.linspace(.15,1,n),.05,.004),-15,0,'S-riser','tension rises',end=276)
put(243,clip('104028',.2,1.3,pitch=.62,lo=120,fo=.1),-14,8,'104028','slow-motion cry',end=276)
# 9 impact, and nothing
put(276,mid(clip('132929',0,1.5,pitch=1.05,fo=.6),.9),-2.5,0,'132929','KICK',end=304);put(276,hit(0,.7,.5),-4,6,'637820','shoe hits steel');put(276,clip('825188',0,.18,pitch=.7),-7,6,'825188','steel rings')
put(277,clip('482745',14,14.9,pitch=1.3,lo=400,fo=.4),-12,10,'482745','everything inside rattles')
for i,f in enumerate((280,284,288.5)):put(f,creak(.8,.35),-14-3*i,12,'506665','machine rocks and stands')
for i in range(14):k=278+i*1.5;put(k,nz(noise(.05,900,5000,.02)),-22-i*.6,(-1)**i*22,'S-wings','birds fly away')
for i,f in enumerate((300,306,312,318)):put(f,clip('362198',.4,.62,pitch=.95-.08*i,lo=350),-10,0,'362198','he slides down the glass')
put(328,mid(thud(),.8),-7,-8,'S-fall','he drops to the ground',end=331)
# 10 the girl
for i,f in enumerate((338,341.5,345,348.5,352)):put(f,step(1.45),-17,-4+4*i,'S-step','small steps')
put(355,slurp(.42,1.2),-10,6,'344593','she drinks');put(365,sq(1.9,.05),-25,8,'362198','one finger up')
put(372,tick(1300),-6,8,'S-poke','poke',end=374);put(372,tap(1,1.5)[:int(.05*SR)],-9,8,'333788','poke',end=374)
# 11 the avalanche
put(388,bell(1318,.8),-9,16,'S-ding','machine: ding');put(388.5,rumble(.5),-9,8,'S-rumble','rumble inside',end=400)
for i,f in enumerate((391,393.5,396,398)):put(f,hit(i,1.1,.14),-15+2*i,10,'637820','machine shakes')
put(399,hit(4,.8,.4),-4,4,'637820','hatch bursts open');put(399,clip('825188',0,.18,pitch=.9),-7,4,'825188','hatch bursts open');put(396,clip('104028',.15,.75,pitch=1.35,lo=250,fo=.08),-9,-18,'104028','he screams under the snacks',end=414)
put(400,clip('482745',4.5,6.2,pitch=1.15,lo=150,fi=.05,fo=.3),-6,2,'482745','snacks pour out');put(402,clip('482745',26,27.3,pitch=1.35,lo=250,fi=.05,fo=.3),-9,-10,'482745','cans roll')
for i in range(60):
    u=i/60;f=388+12+u*26+9+R.random()*6;f=min(f,429);k=i%4;pn=float(R.uniform(-30,8))
    x=crk(2.0+R.random()*.8,.1) if k in(0,2) else hit(i,1.3+.5*R.random(),.09,150) if k==1 else nz(bp(thud(),120,2500))
    put(f,x,-15-5*R.random(),pn,('502043','637820','502043','S-land')[k],'a snack lands')
put(424,bell(1760,.3),-22,-20,'S-coin','coin');put(427,bell(2093,.35),-21,-24,'S-coin','last coin',end=432)
# 12 out of the pile
put(439,clip('824189',.1,.3,pitch=.9),-4,-6,'824189','POP: his head comes out');put(439,crk(2.6,.35),-9,-6,'502043','snacks fly');put(440,clip('515625',0,.19,lo=600),-13,0,'515625','snacks fly up')
put(444,clip('184833',.4,1.3,lo=250,fi=.1,fo=.2),-19,0,'184833','a crowd cheers in his head',end=458.5);put(445,clip('506937',.4,1.0,pitch=1.0,lo=250),-12,-6,'506937','he laughs, so happy',end=458.5)
for f in(451,453,455,457):put(f,(crk(2.7,.09) if f%4 else hit(2,1.6,.08,200)),-15,(f-454)*7,'502043' if f%4 else '637820','snacks fall back down')
put(459,sq(1.3,.12),-12,2,'362198','his eyes turn to the glass');put(463,creak(1.3),-15,8,'506665','creak...')
# 13 his snack
put(468,creak(1.25),-10,4,'506665','his packet, still swinging');put(476,creak(1.33,.42),-11,-4,'506665','swing');put(484.5,creak(1.2,.5),-12,4,'506665','swing')
put(471,clip('175409',.15,.95,lo=180,fo=.15),-9,0,'175409','sad trombone',end=491.5)
master(sys.argv[3],sys.argv[4],silent=[(331,335.8),(375,387.8),(432.4,438.6)])
