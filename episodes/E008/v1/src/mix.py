"""The Perfect Parking: sound mix with a real stereo field. Usage: mix.py RAW_DIR AUDIOKIT_DIR OUT.wav CUES.csv"""
import sys;sys.path.insert(0,sys.argv[2])
import audiokit as A
from audiokit import *
N=532;init(N,sys.argv[1]);R=np.random.default_rng(7);nz=lambda x:x/(abs(x).max()+1e-9)
def wide(i,keys,lo,hi,off,why):
    """bed with different parts of the recording left and right, so that it surrounds the listener"""
    x=load(i);n=N*2000
    for c,o in((0,0),(1,off)):
        y=bp(np.resize(np.roll(x,-int(o*SR)),n),lo,hi);y/=np.sqrt((y**2).mean())+1e-9;A.bed[:,c]+=auto(y,keys)
    A.LOG.append((0,'0.000',0,i,keys[0][1],0,why))
wide('484190',[(0,-31),(146,-31),(148,-90),(191,-90),(193,-34),(200,-36),(202,-90),(219,-90),(222,-33),(280,-33),(284,-90),(299,-90),(301,-38),(343,-38),(345,-34),(358,-34),(360,-90),(375,-90),(377,-32),(440,-32),(450,-40),(531,-44)],90,6000,7,'street around the car park, wide')
wide('457294',[(0,-90),(440,-90),(452,-30),(476,-34),(488,-90),(531,-90)],250,5000,.7,'empty wind over the empty car park')
for f,p,d in((14,-55,-27),(44,50,-28),(95,-60,-29),(120,40,-30),(228,-50,-27),(262,58,-29),(396,-55,-28),(436,48,-28),(462,-40,-27),(470,55,-30)):put(f,chirp(),d,p,'S-bird','small bird, far to one side')
beep=clip('883519',0,.085,lo=500)
def beeps(a,b,g0,g1,db,pan=0,why='parking sensor'):
    f=a
    while f<b:
        put(f,beep,db,pan,'883519',why);f+=np.interp(f,[a,b],[g0,g1])
def loop(i,a,b,t0,t1,P=1,lo=0,hi=24000):
    x=load(i)[int(t0*SR):int(t1*SR)];n=int((b-a)*2000);r=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(np.atleast_1d(P))),np.atleast_1d(P));pos=np.cumsum(r)%(len(x)-2);y=np.interp(pos,np.arange(len(x)),x);return fades(nz(bp(y,lo,hi)),.04,.06)
eng=lambda a,b,P,db,pan,why:(put(a,loop('269771',a,b,.05,2.25,P,60,3500),db,pan,'269771',why),put(a,mid(loop('269771',a,b,.05,2.25,P,40,900),.8),db-5,pan,'269771',why+' (body)'))
tyre=lambda a,b,db,pan,why,t=8:put(a,clip('369902',t,t+(b-a)/24,lo=250,hi=6000,fi=.08,fo=.08),db,pan,'369902',why)
door=lambda p=1:clip('433585',.2,.42,pitch=p,lo=120)
sq=lambda p,d=.1,t=1.5:clip('362198',t,t+d,pitch=p,lo=450)
step=lambda p=1:fades(np.interp(np.arange(0,int(.11*SR)/1,p),np.arange(int(.11*SR)),foot()),.001,.02)
wh=lambda t0,t1,p=1:clip('137106',t0,t1,pitch=p,lo=500)
# 1 backing up
eng(0,34,[1.0,1.35,1.2],-15,10,'big car backs up');tyre(0,34,-17,12,'tyres roll on the ground');beeps(0,34,9,5,-17,4)
for f in(2,10,18,26):put(f,wh(.03,.15),-20,-52,'137106','guide whistles: come, come')
put(34,wh(.3,.52),-17,-52,'137106','guide: STOP');put(34,sq(.7,.12),-13,8,'362198','brakes');put(35,nz(noise(.12,120,900,.04)),-14,8,'S-dip','car rocks on its springs')
eng(35,60,[.92,.88],-23,6,'engine idles');put(42,clip('344593',.3,.62,pitch=1.3,lo=400),-21,45,'344593','kid licks the ice cream');put(48,clip('242909',0,.5,lo=200),-24,8,'242909','driver breathes out')
put(58,clip('173007',.1,.4,lo=200),-17,8,'173007','gear goes in');eng(60,88,[1.0,1.4,1.1],-14,4,'backs up again');tyre(60,88,-16,4,'tyres roll',10);beeps(60,88,5,3,-16,2)
for f in(62,70,78):put(f,wh(.03,.15,1.04),-20,-52,'137106','come, come')
put(88,wh(.3,.52,1.04),-17,-52,'137106','STOP');put(88,sq(.75,.12),-13,4,'362198','brakes');eng(89,108,[.9,.9],-23,4,'idle')
# 2 from above
eng(108,144,[1.1,1.5,1.0,1.35,1.0],-15,0,'engine works');tyre(108,144,-13,-8,'tyres turn on the ground',4.5);put(112,clip('676001',.8,1.35,pitch=.8,lo=250),-19,18,'676001','rubber twists');put(125,clip('676001',1.0,1.5,pitch=.9,lo=250),-20,-18,'676001','rubber twists back');beeps(108,144,2.9,1.7,-17,0)
# 3 painted close-up
put(146,clip('515625',0,.19,pitch=.7,lo=300),-12,0,'515625','everything sucks in');put(148,mid(clip('268084',.1,1.6,pitch=.9,drive=2.5,fo=.5),1),-5,0,'268084','deep boom, time slows down')
for i,f in enumerate((152,162,172,181)):put(f,clip('22440',0,.45,pitch=1.05+.05*i),-6,(-1)**i*8,'22440','heartbeat, faster')
beeps(150,191,1.75,1.75,-23,0,'sensor, one long alarm');n=int(43/24*SR);t=np.arange(n)/SR
for c,(a,pn)in enumerate(((1,-60),(1.012,60))):put(148,fades(np.tanh(2*nz(sum(np.sin(2*np.pi*np.cumsum(f0*a*(1+.5*(t/1.8)**2))/SR+c) for f0 in(196,293.7,392.5))))*np.linspace(.08,1,n),.05,.004),-20,pn,'S-tension','tension, left and right a little out of tune',end=191)
for f,p in((158,-35),(168,10),(176,0)):put(f,nz(noise(.14,1500,8000,.05)),-20,p,'S-leaf','leaf turns in the air')
put(174,clip('502043',2.4,2.56,pitch=1.3,lo=1200),-15,0,'502043','leaf slips through the gap')
# 4 perfect
put(193,clip('173007',.1,.45,lo=150),-10,2,'173007','handbrake');put(196,mid(thud(),.8),-13,2,'S-off','engine off',end=202)
put(213,clip('362198',1.5,1.62,pitch=[1.7,.9],lo=500,dur=.2),-22,46,'362198','ice cream slides off');put(220.4,nz(bp(thud(),150,4000)+.7*noise(.3,500,5000,.03)),-6,44,'S-plop','PLOP');put(221,nz(noise(.1,300,2500,.03)),-15,46,'S-plop','ice cream splash')
for i,f in enumerate((226,229.5,233)):put(f,clip('208875',0,.2,pitch=.9+.05*i),-13,-50,'208875','guide claps in his gloves')
# 5 tk. tk.
put(238,clip('50900',.15,.4,lo=200),-13,0,'50900','seat belt click');put(243,clip('50697',.02,.18,lo=200),-13,14,'50697','door handle')
for f,p,g in((244,34,-6),(251,34,-5),(265,-34,-6),(272,-34,-4.5)):put(f,door(1.3),g,p,('433585'),'door hits the next car: tk');put(f,tick(1100),g-4,p,'S-tk','tk')
for f,p in((247,34),(268,-34),(275,-34)):put(f,clip('506665',.3,.5,pitch=1.6,lo=500),-23,p,'506665','door comes back')
put(254,clip('391967',0,.4,lo=200),-13,8,'391967','huh?');put(259,nz(noise(.2,300,2500,.08)),-17,0,'S-seat','he slides across the seats')
put(288.5,sq(1.6,.04),-31,0,'362198','he blinks')
# 6 squeezing out
for i,f in enumerate((304,313,322,331)):
    put(f,clip('676001',.8+.25*i,1.25+.25*i,pitch=1.15-.06*i,lo=200),-11,(-1)**i*30,'676001','body squeezes between the cars');put(f,sq(.8+.12*i,.16),-10,(-1)**i*-34,'362198','skin squeaks on the paint');put(f+1,clip('391939',.3,.75,pitch=1.35+.08*i,lo=200),-13,0,'391939','he pushes')
put(333,clip('824189',.1,.3,pitch=1.4),-5,6,'824189','button shoots off');put(334,clip('515625',.02,.19,pitch=1.6,lo=900),-16,30,'515625','button flies');put(341,tick(2600),-14,48,'S-button','button lands')
# 7 the kids
for i in range(6):put(345+i*2.3,nz(noise(.05,900,4500,.02))*.9,-20+i*1.1,(-1)**i*30,'S-pff','pff... holding it in')
put(350,sq(1.4,.2,1.5),-20,-28,'362198','cheeks tremble');put(355,sq(1.6,.2,1.5),-18,28,'362198','cheeks tremble');put(358.5,clip('824189',.1,.25,pitch=.8),-7,0,'824189','burst')
put(359,clip('616088',0,.72,lo=250),-6,-38,'616088','the boy laughs, on the left',end=376);put(359.5,clip('506937',.35,1.06,pitch=1.08,lo=250),-6,38,'506937','the girl laughs, on the right',end=376);put(360,clip('93775',.7,1.35,pitch=1.25,lo=350),-14,0,'93775','laugh fills the room',end=376)
# 8 pop, pride
put(380,clip('824189',.1,.3,pitch=.75),-3.5,14,'824189','POP, he is out');put(380,clip('515625',0,.19,pitch=.8,lo=300),-11,10,'515625','he flies');put(380.5,clip('104028',.15,.45,pitch=1.35,lo=250,fo=.05),-9,8,'104028','aah',end=387)
put(387,mid(thud(),1),-3.5,0,'S-fall','he hits the ground');put(387.3,clip('825188',0,.15,pitch=.6,lo=80),-13,0,'825188','ground shakes');put(391,nz(noise(.2,500,5000,.07)),-19,-8,'S-dust','he gets up')
for i,f in enumerate((394,399,404,409,414)):put(f,step(.85),-19-2*i,-45-4*i,'S-step','guide walks away')
put(401,clip('515625',0,.19,lo=500),-14,0,'515625','arms up');put(402,clip('414208',0,.75,lo=250),-9,0,'414208','air horn: he did it',end=420)
for c,p in((0,-58),(.9,58)):put(402,clip('184833',.4+c,1.3+c,lo=250,fi=.05,fo=.05),-13,p,'184833','cheering crowd in his head, all around',end=420)
put(420,clip('71853',0,.25,lo=150),-9,0,'71853','record scratch, cheering stops')
for f in(420,425):put(f,clip('396448',.24,.36,lo=300),-8,42,'396448','beep beep: right car')
for f in(430,435):put(f,clip('396448',.24,.36,pitch=.94,lo=300),-8,-42,'396448','beep beep: left car')
x=clip('119829',5,6.3,lo=80,hi=6000,fi=.05,fo=.35);put(425,mid(x,.4),-9,50,'119829','right car drives away');put(435.5,mid(clip('119829',5.4,6.6,pitch=.95,lo=80,hi=6000,fi=.05,fo=.35),.4),-9,-50,'119829','left car drives away')
put(438,clip('391967',0,.4,pitch=.95,lo=200),-15,0,'391967','huh?');put(446,clip('242909',0,.35,pitch=.9,lo=200),-19,0,'242909','his arms sink')
# 9 the empty car park
put(452,clip('400663',.19,.42,lo=800),-17,-48,'400663','cricket');put(464,clip('400663',.65,.88,lo=800),-20,48,'400663','cricket')
eng(455,489,[1.1,1.3,1.0,.9],-19,18,'one more car comes');tyre(455,489,-19,24,'tyres, far below',9);beeps(476,489,3,1.7,-21,8,'its parking sensor')
put(490,door(1.5),-7,8,'433585','tk. right against his car');put(490,tick(1300),-9,8,'S-tk','tk')
put(500,door(1.25),-5,10,'433585','its door hits his car: tk');put(500,tick(1000),-8,10,'S-tk','tk')
# 10 his face
put(510,mid(clip('268084',.1,1.0,pitch=1.15,drive=2.5,fo=.5),1),-3.5,0,'268084','deep meme-style boom on his face')
for f in(517,521):put(f,sq(2.0,.05),-14,0,'362198','his eye twitches')
put(524,clip('242909',0,.33,pitch=1.05,lo=200),-13,0,'242909','he gives up',end=531.5)
# open-air space: short, different reflections left and right
m=A.mix.copy();h=np.stack([bp(m.mean(1),350,7000)]*2,1)
for ch,D in((0,((.013,.20),(.031,-.15),(.057,.10))),(1,((.019,-.20),(.037,.15),(.067,-.10)))):
    for d,g in D:k=int(d*SR);A.mix[k:,ch]+=g*h[:-k,ch]
master(sys.argv[3],sys.argv[4],silent=[(203,212.5),(284,288),(290,299),(494,499.5),(505,509.5)])
