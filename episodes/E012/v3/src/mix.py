"""Wrong Chat: sound, 492 frames. mix.py RAW_DIR AUDIOKIT_DIR OUT.wav CUES.csv"""
import sys;sys.path.insert(0,sys.argv[2])
import audiokit as A
from audiokit import *
N=492;init(N,sys.argv[1]);R=np.random.default_rng(3);nz=lambda x:x/(abs(x).max()+1e-9);C=clip;OFF=-90
def on(x,th=.12):i=int(np.argmax(abs(x)>th));return nz(fades(x[max(0,i-48):],.0008,.02))
def tone(fs,d,dec,a=.001):
    t=np.arange(int(d*SR))/SR;return nz(fades(sum(g*np.sin(2*np.pi*f*t) for f,g in fs)*np.exp(-t/dec),a,.02))
def sweep(f0,f1,d,a=.005):return nz(fades(np.sin(2*np.pi*np.cumsum(np.geomspace(f0,f1,int(d*SR)))/SR),a,.03))
def room(keys):
    n=N*2000;t=np.arange(n)/SR
    for ch in(0,1):y=nz(bp(R.normal(size=n),90,1200))*.6+.08*np.sin(2*np.pi*100*t);y/=np.sqrt((y**2).mean());A.bed[:,ch]+=auto(y,keys)
    A.LOG.append((0,'0.000',0,'S-room',keys[0][1],0,'quiet office air'))
room([(0,-42),(83,-42),(84,OFF),(93,OFF),(94,-40),(152,-40),(153,-46),(174,-42),(376,-42),(378,OFF),(395,OFF),(396,-44),(409,-44),(410,OFF),(417,OFF),(418,-38),(456,-38),(457,OFF),(468,OFF),(469,-42),(491,-42)])
# the boss sleeps: one breath = one swell of his back (44 frames)
SN=[(.15,1.95),(2.5,4.05),(5.05,7.25)]
def snore(f,db,i=0,end=None):a,b=SN[i%3];put(f,C('432997',a,b,lo=70,hi=6000,fi=.06,fo=.2),db,24,'432997','the boss snores',end=end)
snore(2,-13,0);snore(44,-20,1,end=83)
sh=on(C('740526',5.1,5.6));put(0,sh,-3,-18,'740526','CLICK: the photo');put(0,mid(C('268084',.1,.5),1),-13,0,'268084','small boom under the click')
put(9,C('365632',.15,1.45,lo=180),-8,-18,'365632','the boy giggles',end=41)
put(42,C('616088',.05,1.75,pitch=1.12,lo=200),-5,0,'616088','he laughs out loud',end=83)
put(62,C('824189',.17,.3,pitch=1.2),-7,8,'824189','thumb presses send');put(64,C('515625',0,.19,pitch=.9,lo=250),-6,18,'515625','the picture flies out');put(65,sweep(600,1900,.22),-19,20,'S-send','message goes up')
# silence 84-94
def ding(f,db=-3):put(f,tone([(1318,1),(2637,.45),(3951,.18)],.9,.28),db,6,'S-ding','DING');put(f+3,tone([(1760,1),(3520,.4),(5274,.14)],1.1,.33),db-1,6,'S-ding','ding (second note)')
def buzz(f,fr,db=-9):put(f,C('369839',.55,.55+fr/24,lo=70,hi=9000,drive=1.5),db,6,'369839','the phone shakes on the wood')
ding(94);buzz(94,10);buzz(107,9);put(97,C('391967',0,.45),-7,-20,'391967','huh?')
n=int(20/24*SR);put(118,nz(fades(bp(R.normal(size=n),150,2200)*np.linspace(.03,1,n)**2.2+.5*sweep(90,240,20/24)*np.linspace(0,1,n)**2,.02,.004)),-10,0,'S-rise','he looks at the name',end=133)
put(133,C('515625',0,.19,pitch=1.1),-7,0,'515625','snap zoom');put(138,C('802074',0,1.6,lo=25,hi=9000),-.5,0,'802074','DRAMA BOOM: wrong chat',end=153)
put(153,C('536757',0,.75),-4,-5,'536757','he gasps');put(156,sweep(900,170,.5),-17,0,'S-drain','the blood leaves his face')
for f in(158,163,168):put(f,C('22440',0,.36,pitch=1.2),-3,0,'22440','heart')
snore(174,-12,0);snore(216,-13,1);snore(258,-14,2,end=274)
for f in(178,179.5):put(f,nz(foot()),-12,-20,'S-hand','his hands on the desk')
put(190,C('515625',0,.17,pitch=1.4),-13,-15,'515625','he jumps up');put(196,mid(foot(),.7),-8,-15,'S-step','he lands')
for f,p in((199,523),(204,587),(209,659)):put(f,tone([(p,1),(p*2,.5),(p*3,.2)],.22,.05),-11,-12,'S-pluck','tiptoe');put(f,nz(foot()),-19,-12,'S-step','tiptoe step')
put(206,nz(noise(.08,300,2600,.02)),-14,-4,'S-pick','he takes the phone')
for f in(217,220,223,239,242,245):put(f,tone([(2093,1),(4186,.2)],.07,.025),-18,0,'S-scan','the phone looks for a face')
for f,a in((226,0),(246,.7)):put(f,C('493163',a,a+.36,lo=90,hi=7000),-5,0,'493163','NO: wrong face');put(f,C('369839',.55,.85,lo=70),-13,0,'369839','the phone shakes')
put(268,tone([(1568,1),(3136,.4)],.4,.12),-10,-15,'S-idea','idea: two fingers')
put(274,C('515625',0,.19,pitch=.7),-9,0,'515625','the fingers come down')
for f in(276,283):put(f,C('22440',0,.36),-5,0,'22440','heart')
put(284,nz(noise(.06,200,1800,.02)),-14,0,'S-touch','fingers touch the eyelid')
put(290,C('362198',1.5,1.64,pitch=.42,lo=200,hi=6000),-9,0,'362198','the eyelid creaks open');put(291,sweep(280,620,.5),-20,0,'S-stretch','skin stretches')
put(308,C('362198',1.5,1.64,pitch=.6,lo=250,hi=7000),-8,0,'362198','creeeak');put(313,C('824189',.17,.3,pitch=.8),-6,0,'824189','POP: the eye is open')
snore(296,-16,1,end=330)
put(320,tick(2400),-6,10,'S-unlock','click: unlocked')
for i,b in enumerate((1047,1319,1568)):put(320+i*1.5,tone([(b,1),(b*2,.3)],.5,.14),-11,10,'S-unlock','accepted')
put(330,C('392172',.05,2.0,lo=150,hi=9000,fi=.02,fo=.05),-6,0,'392172','AHHH choir: deleted!',end=376);put(330,nz(noise(.12,900,7000,.03)),-10,-20,'S-trash','the photo is thrown away')
for i,f in enumerate(range(335,376,5)):put(f,nz(foot()),-13,-15,'S-step','happy dance')
for i,f in enumerate(range(332,374,4)):b=(1568,2093,2637,3136)[i%4];put(f,tone([(b,1),(b*2,.3)],.3,.09),-21,(-30,20)[i%2],'S-sparkle','confetti')
put(334,C('365632',2.75,3.6,lo=180),-11,-15,'365632','he laughs');snore(330,-15,0,end=358)
put(376,C('71853',0,.3,lo=120,hi=8000),-5,0,'71853','record scratch: something is wrong',end=380)
# silence 380-396
put(396,C('22440',0,.5,pitch=.8),-3,0,'22440','one heartbeat: the eye is awake');put(406,C('362198',1.5,1.58,pitch=1.7,lo=400,hi=7000),-9,0,'362198','one blink',end=410)
# silence 410-418
put(418,C('562189',0,.7,drive=1.6),-1,0,'562189','the desk breaks');put(418,C('257752',0,2.2,lo=60),-4,10,'257752','wood flies',end=456);put(418,mid(C('268084',.1,1.1,drive=2),1),-2,0,'268084','BOOM')
put(420,C('623449',.42,2.0,pitch=.9,lo=80,hi=8000),-3,8,'623449','the boss roars',end=456);put(423,C('104028',.08,1.2,pitch=1.15,lo=250,hi=8000),-5,-22,'104028','the boy screams',end=456)
for f in range(428,456,6):put(f,mid(foot(),.6),-10,-18,'S-step','he runs')
for f in(431,433,435,439):put(f,thud(),-12,R.integers(-30,30),'S-wood','pieces land')
put(454,sh,0,10,'740526','CLICK: a second photo',end=458)
# silence 458-469
ding(469,-2);buzz(469,8,-10);put(476,C('159137',.28,.98,pitch=.86,lo=70,hi=7000),-7,8,'159137','the boss laughs last',end=490)
A.master(sys.argv[3],sys.argv[4],silent=[(84.5,93.9),(380.2,395.9),(410.2,417.9),(458.2,468.9)])
