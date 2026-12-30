"""Loud Headphones: sound mix. 24 fps, 120 bpm = 12 frames per beat. Usage: mix.py RAW_DIR AUDIOKIT_DIR OUT.wav CUES.csv"""
import sys;sys.path.insert(0,sys.argv[2])
from audiokit import *
import audiokit as K
init(504,sys.argv[1]);RG=np.random.default_rng(9)
F=lambda n:int(n*2000)
# ---- music made for the film ----
def bell(m,d=.9):
    t=np.arange(int(d*SR))/SR;f=440*2**((m-69)/12);return sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t/q) for k,a,q in((1,1,.32),(2.01,.35,.16),(4.1,.22,.07),(6.8,.1,.03)))*np.clip(t/.002,0,1)
MEL=[84,79,76,79,84,None,86,88, 89,84,81,84,86,None,83,None, 88,84,79,84,91,None,89,88, 86,83,79,83,84,None,None,None]
BAS=[60,None,67,None,64,None,67,None,65,None,69,None,67,None,71,None,60,None,67,None,64,None,72,None,67,None,71,None,60,None,67,None]
def tune(n):
    x=np.zeros(F(n)+SR)
    for i in range(int(n/6)):
        for seq,g in((MEL,1),(BAS,.4)):
            m=seq[i%32]
            if m:b=bell(m)*g*RG.uniform(.85,1);s=F(i*6);x[s:s+len(b)]+=b[:len(x)-s]
    x=x[:F(n)];x=bp(x,520,6200);return fades(x/abs(x).max(),.001,.01)       # small phone speaker
rock=clip('411223',0,4,fi=.001,fo=.001);rk=np.resize(rock,F(504))
def leak(a,b,off=0):return fades(bp(rk[F(off+a%96):F(off+a%96)+F(b-a)],3200,11000),.004,.004)  # what escapes from an earphone
def lk(a,b,db,pan=26,why='metal leaking from the earphones'):x=leak(a,b);put(a,x/abs(x).max(),db,pan,'411223',why)
def gulp():
    return clip('368711',.2,.5,pitch=1.05,lo=120)
hair=lambda p=1:clip('515625',0,.19,pitch=p,lo=700,fi=.03,fo=.06)
def cloth(d=.12):x=noise(d,1200,5200,d/2);return fades(x/abs(x).max(),.02,.05)
def zap():
    n=int(.16*SR);t=np.arange(n)/SR;x=noise(.16,1800,9000,.05)*(np.sin(2*np.pi*70*t)>0)+.4*np.sin(2*np.pi*(2400-9000*t)*t)*np.exp(-t/.03);return fades(x/abs(x).max(),.001,.03)
def whistle(f0,f1,d):
    n=int(d*SR);t=np.arange(n)/SR;f=f0+(f1-f0)*t/d+18*np.sin(2*np.pi*6*t);x=np.sin(2*np.pi*np.cumsum(f)/SR)+.05*noise(d,1500,5000,9)/.5;return fades(x/abs(x).max(),.02,.05)
def click(a=2600):x=tick(a)+.5*np.pad(tick(a*.6),(900,0))[:len(tick(a))];return x/abs(x).max()
# ---- the train ----
bed_('398866',[(0,-31),(119,-31),(126,-29),(134,-37),(143,-41),(160,-44),(160.6,-90),(203.5,-90),(204,-34),(239.5,-34),(240,-90),(311,-90),(313,-38),(347,-38),(348,-41),(395,-41),(396,-90),(467.5,-90),(468,-37),(504,-37)],lo=70,hi=5500,why='inside a moving metro; off in the silences and the HAHAHA world')
clack=lambda:mid(thud(),.7)[:int(.16*SR)]
for f in[17,20,53,56,107,110,207,210]:put(f,clack(),-27,(-1)**f*8,'S-clack','rail joint under the floor')
# ---- A: headbang. down on every beat ----
def bangs(a,b,db=0,pan=-6):
    for f in range(a,b,12):
        put(f,mid(thud(),.8),-15+db,pan,'S-stomp','boot stomps on the beat')
        put(f-1.5 if f else f,hair(RG.uniform(.9,1.1)),-19+db,pan,'515625','long hair whips down')
        put(f+.5,cloth(),-29+db,pan,'S-cloth','leather jacket moves')
def ball(a,b,db=-24):
    for f in range(a,b,12):put(f,bp(thud(),90,1400),db,22,'S-yarn','yarn ball lands on the beat (clue)')
def knit(a,b,db=-32):
    for k,f in enumerate(range(a,b,6)):t=(2.6,3.4,4.0)[k%3];put(f+2.5,clip('505487',t,t+.09,pitch=RG.uniform(.95,1.1),lo=2500),db,26,'505487','knitting needles click')
lk(0,143,-20);bangs(0,72);ball(0,143);knit(0,143)
put(18,clip('536757',.08,.3,lo=300,pitch=1.1),-27,-28,'536757','neighbour breathes in, afraid');put(34,gulp(),-21,16,'368711','woman swallows')
put(60,hair(.7),-15,0,'515625','cut to the big face')
# ---- B: the eye ----
put(72,mid(clip('268084',.1,1.6,pitch=1.25,drive=2.2,fo=.5),1.2),-8,0,'268084','eye opens: deep meme-style boom')
put(75,clip('362198',.4,.62,pitch=.62,lo=400),-20,-5,'362198','eye turns');put(74,clip('506665',.3,.9,pitch=1.2,lo=300),-29,0,'506665','leather creaks')
# ---- C: gulp and whistle ----
put(103,gulp(),-8,-8,'368711','he gulps, close');put(97,clip('22440',0,.5,pitch=1.3),-20,-6,'22440','his heart')
put(110,whistle(1900,2250,.19),-19,-6,'S-whistle','he looks away and whistles');put(115,whistle(2250,1750,.17),-20,-6,'S-whistle','second whistle')
# ---- D: brakes ----
put(120,clip('450888',5.2,6.05,lo=900,pitch=1.12,fi=.05,fo=.2),-13,0,'450888','train brakes: steel squeal')
put(120,(lambda x:x/abs(x).max())(fades(bp(rg.normal(size=int(.7*SR)),45,240),.1,.3)),-24,0,'S-rumble','brake rumble')
put(127,cloth(.2),-17,8,'S-cloth','everybody slides along the seat');put(129,mid(thud(),.9),-10,14,'S-body','bodies bump together');put(128.6,clip('536757',.08,.34,lo=250),-15,-12,'536757','gasp')
for f in[126,130,134,137]:put(f,clip('505487',2.6,2.72,pitch=.55,lo=700),-22,12,'505487','hanging straps rattle')
put(134,mid(thud(),1),-8,-4,'S-body','train stops: everybody thrown back');put(135,clip('506665',.3,.8,pitch=.9,lo=200),-22,0,'506665','seat creaks')
# ---- E: plug ----
put(144,hair(1.2),-20,0,'515625','cut');lk(144,160.5,-31)
put(149,clip('676001',.8,1.3,pitch=[1,1.15,1.6],dur=.42,lo=250),-13,4,'676001','cable pulls tight')
for i,f in enumerate((153,155,157,158.5)):put(f,clip('362198',1.5,1.58,pitch=.9+.18*i,lo=1200),-27+i,0,'362198','plug rubs in its hole')
put(160,clip('824189',.1,.3,pitch=1.05),-3,0,'824189','POP: the plug comes out');put(160,click(3100),-12,0,'S-click','metal plug clicks')
# ---- F: bunny song ----
t1=tune(120);put(180,t1[:F(24)],-8,0,'S-tune','bunny song from the phone, close (melody made for this film)')
for f in range(186,204,12):put(f,clip('362198',1.5,1.6,pitch=1.9),-18,0,'362198','bunny hops')
# ---- G ----
put(204,t1[F(24):F(60)],-14,6,'S-tune','same song across the train');bangs(204,240,-2);ball(204,240);lk(204,240,-31);knit(204,240,-34)
put(207,clip('362198',1.5,1.58,pitch=1.4),-25,-24,'362198','eyes turn to the phone');put(218,clip('253777',.05,.33),-14,-26,'253777','he snorts');put(226,clip('253777',.05,.33,pitch=1.35),-13,18,'253777','she snorts')
put(230,clip('850181',.45,.62,pitch=1.2,lo=300),-17,-26,'850181','laugh leaking out');put(234,clip('850181',1.2,1.42,pitch=1.3,lo=300),-15,18,'850181','laugh leaking out')
# ---- H I J: HAHAHA world ----
def cut(f,p):put(f,mid(thud(),1.1),-9,0,'S-hit','hard cut hit');put(f-1,hair(p),-12,0,'515625','stripe whoosh')
cut(240,1);cut(260,1.2);cut(280,.85)
put(240,clip('403058',.55,3.06,lo=150),-8.5,0,'403058','everybody laughs',end=300)
put(240,clip('263775',18.2,19.05,pitch=1.12,lo=130,fi=.004),-8,-18,'263775','man laughs');put(241,clip('93775',.7,1.5,lo=250),-9,20,'93775','woman laughs',end=260)
put(260,clip('263775',22,22.85,pitch=.95,lo=110,fi=.004),-8,14,'263775','big man laughs',end=280);put(260,clip('616088',.6,1.45,lo=300),-9,-18,'616088','child laughs',end=280)
put(280,clip('616088',1.1,1.9,lo=300),-15,10,'616088','laughs go on',end=300);put(280,t1[F(96):F(116)],-9.5,0,'S-tune','bunny song takes over',end=300)
for a in(240,260,280):
    for i in range(6 if a!=260 else 4):put(a+max(0,i-3)*1.0+i*.15,clip('824189',.1,.22,pitch=1.2+.13*i),-17,-20+8*i,'824189','letter pops in')
for f in(286,292,298):put(f,clip('362198',1.5,1.6,pitch=1.7),-17,(f-292)*3,'362198','bunnies hop')
put(288,mid(thud(),.9),-9,0,'S-stomp','he bangs his head to the bunny song')
# ---- K: he finds out ----
put(300,clip('71853',0,.32,lo=120),-5,0,'71853','record scratch: the laughing stops',end=303)
put(312,tune(36),-19,10,'S-tune','the bunny song plays on, alone')
put(313,cloth(.2),-24,-8,'S-cloth','he lifts the cable');put(319,click(2300),-15,-8,'S-click','plug in his hand');put(319.4,click(1700),-22,-8,'S-click','plug in his hand')
put(324,clip('22440',0,.5,pitch=1.15),-13,0,'22440','his heart: so embarrassed');put(327,clip('368711',.2,.5,pitch=.86,lo=90),-14,0,'368711','he swallows')
# ---- L: but the metal is still there ----
put(347,click(1500),-11,6,'S-click','he taps the phone: song off')
put(350,clip('400663',.2,.42),-20,-24,'400663','one cricket, awkward')
x=leak(354,394);x=x/abs(x).max()*10**(np.interp(np.arange(len(x))/2000,[0,20,30,40],[-6,-1,0,2])/20);put(354,x/abs(x).max(),-13,24,'411223','the metal is STILL playing',end=394)
ball(360,394,-17);knit(356,392,-28)
for f,p,pn in((356,1.25,-6),(359,1.45,-24),(362,1.65,12)):put(f,clip('362198',1.5,1.6,pitch=p),-14,pn,'362198','eyes slide to the right, one after another')
put(357,clip('391967',0,.4,pitch=1.0,lo=150),-19,-6,'391967','huh?')
# ---- M: granny ----
put(384,hair(1.1),-22,20,'515625','cut');put(393.6,click(1200),-17,20,'S-click','song ends, needles stop')
put(408,cloth(.18),-18,14,'S-cloth','she takes out her phone');put(405,cloth(.12),-22,10,'S-cloth','puts the knitting down')
put(413,clip('824189',.1,.3,pitch=1.3),-5,8,'824189','POP: her plug');put(413,click(3300),-12,8,'S-click','metal plug clicks')
# ---- N: the real metal head ----
put(420,rock[:F(84)]if len(rock)>=F(84) else rock,-3,0,'411223','heavy metal out loud',end=504)
put(420,mid(clip('132929',0,1.6,pitch=1.1,fo=.7),.8),-7,0,'132929','explosion');put(420,clip('414208',.0,1.0,lo=250,fo=.1),-13,-10,'414208','air horn')
put(421,clip('184833',.4,2.3,lo=200,fi=.15,fo=.35),-17,0,'184833','a rock concert crowd in her head',end=468);put(424,clip('179924',.15,1.3,pitch=1.05,lo=300),-10,4,'179924','granny cackles')
put(450,clip('179924',2.3,3.2,pitch=1.1,lo=300),-12,4,'179924','granny cackles again')
for f in range(420,504,12):
    v=0 if f<468 else -8;pn=0 if f<468 else 20
    put(f+.1,hair(RG.uniform(.95,1.2)),-13+v,pn,'515625','white hair whips');put(f+6,clip('505487',2.6,2.75,pitch=.8,lo=1200),-15+v,pn,'505487','needles clash');ball(f,f+1,-22)if f>=468 else put(f,zap(),-15,(-1)**(f//12)*28,'S-zap','lightning')
# ---- O ----
put(468,mid(thud(),1),-9,0,'S-hit','cut back to the bench');put(476,clip('536757',.08,.34,lo=250),-15,-20,'536757','the biker gasps');put(488,gulp(),-10,-16,'368711','the biker gulps')
master(sys.argv[3],sys.argv[4],silent=[(163,179.5),(303.2,311.5),(395,404.5),(415.5,419.8)])
