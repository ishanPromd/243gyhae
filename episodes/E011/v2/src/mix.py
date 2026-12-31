"""The Needle: sound track, 20 s (480 frames). Usage: mix.py RAW_DIR AUDIOKIT_DIR OUT.wav CUES.csv"""
import sys;sys.path.insert(0,sys.argv[2])
import audiokit as A
from audiokit import *
N=480;init(N,sys.argv[1]);R=np.random.default_rng(3);nz=lambda x:x/(abs(x).max()+1e-9);C=clip;OFF=-90
def tone(fs,d,dec,a=.001):
    t=np.arange(int(d*SR))/SR;return nz(fades(sum(g*np.sin(2*np.pi*f*t) for f,g in fs)*np.exp(-t/dec),a,.02))
def room(keys):                                             # quiet lamp hum and air
    n=N*2000;t=np.arange(n)/SR
    for ch in(0,1):
        y=nz(bp(R.normal(size=n),90,1400))*.5+.12*np.sin(2*np.pi*100*t)+.05*np.sin(2*np.pi*200*t);y/=np.sqrt((y**2).mean());A.bed[:,ch]+=auto(y,keys)
    A.LOG.append((0,'0.000',0,'S-room',keys[0][1],0,"room air and lamp hum"))
room([(0,-44),(34,-44),(38,-36),(82,-36),(84,OFF),(143,OFF),(145,-38),(234,-38),(237,-50),(255,-50),(257,OFF),(285,OFF),(287,-37),(376,-37),(379,OFF),(439,OFF),(441,-37),(479,-37)])
beep=lambda f,db=-17,p=1:put(f,C('148897',.31,.62,pitch=p,lo=300,hi=6000),db,30,'148897','heart monitor: beep')
heart=lambda f,db,p=1.1:put(f,C('22440',0,.42,pitch=p),db,0,'22440','heart beat')
def clink(f,db,p,w='bottles rattle'):b=R.uniform(2300,4600);put(f,tone([(b,1),(b*1.52,.5),(b*2.7,.25)],.16,.035),db,p,'S-glass',w)
sw=lambda f,db,p=0,q=1.2:put(f,C('515625',0,.17,pitch=q,lo=300,hi=8000),db,p,'515625','fast move')
# 1 the drop on the needle
t=np.arange(int(1.3*SR))/SR
put(0,tone([(3150,1),(4730,.6),(7900,.35)],1.2,.4),-8,-10,'S-steel','needle shines: tiiing');put(0,mid(C('268084',.1,.9,drive=1.5),1),-6,0,'268084','deep boom');put(6,nz(fades(np.sin(2*np.pi*np.cumsum(240+420*(t/1.3)**2)/SR)*(t/1.3)**1.5,.05,.01)),-17,0,'S-rise','the drop grows',end=34);beep(12,-20);beep(26,-20)
put(34,nz(fades(np.sin(2*np.pi*np.cumsum(np.linspace(700,2100,int(.07*SR)))/SR),.002,.02)),-7,0,'S-drop','PLIP: the drop falls')
# 2 the big man laughs
put(37,C('159137',.28,2.15,pitch=.86,lo=70,hi=7000),-7,28,'159137','the huge man laughs',end=84)
for i in range(38,82,3):put(i,bp(tick(2600+R.integers(-400,400)),900,7000),-21,-8,'S-teeth',"the boy's teeth and knees shake")
for f in(40,54,67,78):beep(f,-22,1.05)
sw(44,-14,30,.8)
# 3 the needle in his head
put(84,C('802074',0,1.9,lo=25,hi=9000),-1.5,0,'802074','DRAMA BOOM: giant needle',end=132);heart(92,-5);heart(101,-4,1.2);heart(108,-3,1.3);put(94,nz(fades(bp(R.normal(size=int(.7*SR)),200,2600)*np.linspace(.05,1,int(.7*SR))**2,.01,.01)),-14,0,'S-rise','it comes closer')
put(112,C('104028',.08,1.0,pitch=1.12,lo=150,hi=8000,fo=.01),-2.5,5,'104028','he screams',end=132)
# silence 132-143
put(144,C('824189',.17,.3,pitch=1.5),-10,0,'824189','one eye opens');put(151,C('362198',1.5,1.58,pitch=1.9,lo=400,hi=7000),-14,10,'362198','he looks at his arm')
put(158,C('392172',.05,1.75,pitch=1,lo=150,hi=9000,fi=.05,fo=.2),-8,0,'392172','AHHH choir: champion',end=202)
sw(157,-12,10);put(160,nz(noise(.1,250,2400,.035)),-12,10,'S-cloth','arm up')
for i,b in enumerate((1568,2093,2637,3136)):put(162+i*2,tone([(b,1),(b*2,.3)],.5,.16),-17,(-30,30)[i%2],'S-sparkle','sparkle')
# 4 the big man's turn
for f in(204,211,218):put(f,mid(thud(),1),-7,24,'S-step','heavy steps');clink(f+.6,-24,-40)
put(226,nz(C('629995',.17,.36,lo=200,hi=11000)),-5,-25,'629995','SNAP: the rubber glove');beep(230,-20)
# 5 cotton
put(237,nz(fades(bp(R.normal(size=int(.6*SR)),1800,9000)*np.abs(np.sin(np.linspace(0,9,int(.6*SR)))),.05,.1)),-22,10,'S-cotton','the cotton rubs the skin');put(238,mid(C('268084',.1,.9,pitch=.7,drive=2),1),-7,0,'268084','much too big boom for a cotton ball',end=256);heart(246,-8)
# 6 the eye
put(257,C('362198',1.5,1.64,pitch=1.1,lo=300,hi=7000),-8,0,'362198','the pupil shrinks')
for f,p in((262,1.1),(268,1.2),(273,1.3),(277,1.4)):beep(f,-13,p)
put(281,C('450624',.57,1.0,lo=90,hi=6000),-8,0,'450624','he swallows',end=286)
# 7 like a tree
cr=np.zeros(int(.8*SR));k=0
while k<len(cr)-2000:q=nz(bp(R.normal(size=700),180,1900)*np.exp(-np.arange(700)/110));cr[k:k+700]+=q*R.uniform(.4,1);k+=int(R.uniform(700,2300))
put(287,nz(fades(cr,.02,.02)),-9,10,'S-creak','he creaks like a falling tree',end=306);put(299,C('515625',0,.19,pitch=.55,lo=60,hi=5000),-8,20,'515625','air of the fall')
put(306,mid(thud(),1),-1,10,'S-body','BOOM: he hits the floor');put(306,mid(C('268084',.1,.9,pitch=.9,drive=3),1),-3,0,'268084','the room jumps')
for i in range(11):clink(307+i*1.15+R.uniform(0,.5),-13-i*1.1,-45+R.integers(-10,10))
clink(325,-12,-45,'one late bottle: tink')
# 8 the boy laughs
put(329,C('616088',.05,2.05,pitch=1.12,lo=200),-6,8,'616088','the boy laughs at him',end=374)
for f in(333,341,349,357):put(f,mid(foot(),.6),-15,8,'S-step','he stamps his foot')
for f in(364,368):put(f,mid(foot(),.4),-9,-5,'S-tap','the doctor taps his shoulder')
put(374,C('71853',0,.3,lo=120,hi=8000),-4,0,'71853','record scratch: the needle is full')
# silence 382-391
put(392,C('215558',.5,.72),-6,0,'215558','DUN');put(399,C('215558',1.0,1.28),-6,0,'215558','DUN');put(407,C('215558',1.58,2.75,fo=.25),-3,0,'215558','DUNNN: that was the cotton',end=436)
put(431,C('362198',1.5,1.58,pitch=2.2,lo=400,hi=7000),-13,0,'362198','one blink')
# 9 he falls too
put(441,nz(fades(cr[:int(.42*SR)],.02,.02)),-13,0,'S-creak','a small tree falls too',end=452);put(453,mid(thud(),.8),-4,0,'S-body','small thud');clink(454,-17,-45)
beep(460,-15);put(466,nz(C('629995',.17,.36,lo=200,hi=11000)),-3,-25,'629995','SNAP: the doctor is ready');put(472,tone([(3150,1),(4730,.6),(7900,.35)],.33,.4),-8,-20,'S-steel','tiiing: the needle, hard cut')
A.master(sys.argv[3],sys.argv[4],silent=[(133,143.7),(382,391.7)])
