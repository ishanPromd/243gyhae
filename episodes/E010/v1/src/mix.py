"""The Wave: sound mix. Usage: mix.py RAW_DIR AUDIOKIT_DIR OUT.wav CUES.csv"""
import sys;sys.path.insert(0,sys.argv[2])
import audiokit as A
from audiokit import *
N=490;init(N,sys.argv[1]);R=np.random.default_rng(8);nz=lambda x:x/(abs(x).max()+1e-9);C=lambda i,a,b,**k:clip(i,a,b,**k)
def wide(i,keys,lo,hi,off,why):
    x=load(i);n=N*2000
    for c,o in((0,0),(1,off)):
        y=bp(np.resize(np.roll(x,-int(o*SR)),n),lo,hi);y/=np.sqrt((y**2).mean())+1e-9;A.bed[:,c]+=auto(y,keys)
    A.LOG.append((0,'0.000',0,i,keys[0][1],0,why))
OFF=-90
wide('444660',[(0,-31),(42,-31),(46,-40),(74,-40),(78,-33),(98,-34),(103,OFF),(117,OFF),(139,OFF),(142,-36),(212,-36),(215,-31),(243,-32),(247,OFF),(301,OFF),(303,-33),(362,-33),(366,-44),(406,-42),(409,-46),(438,-44),(441,-32),(462,-34),(466,OFF),(489,OFF)],150,5000,9,'city street, far away')
cloth=lambda f,db,p=0,d=.09:put(f,nz(noise(d,250,2400,.035)),db,p,'S-cloth','sleeve moves')
sq=lambda f,db,p,q=1,w='cloth squeaks on glass',a=0:put(f,C('327991',.4+a,.4+a+.2,pitch=q,lo=350,hi=6000),db,p,'327991',w)
eyes=lambda f,db,p,q=1.9:put(f,C('362198',1.5,1.58,pitch=q,lo=400,hi=7000),db,p,'362198','eyes move')
hop=lambda f,db,p:put(f,mid(foot(),.5),db,p,'S-step','feet land')
# 1 somebody waves
put(0,C('137106',0,.62,lo=300,hi=8000),-9,-45,'137106','hat man whistles across the road')
for i,f in enumerate(range(0,44,8)):cloth(f+2,-19,-45);hop(f+8,-19,-45)
for i,f in enumerate((5,15,25,35)):sq(f,-17,50,1+.1*(i%2),a=i*.8)          # the truth is audible from the start
put(10,C('824189',.17,.3,pitch=1.3),-9,10,'824189','he notices');eyes(10,-14,10,2.2)
put(14,C('616088',.05,.75,pitch=1.05,lo=200),-10,12,'616088','he laughs, so happy')
for f in(18,26,34,42):cloth(f,-13,12);hop(f+4,-13,12)
# 2 overjoyed
for i,f in enumerate((44,48,52,56,60,64,68,72)):cloth(f,-10,(-30,30)[i%2],.11)
for i,f in enumerate((52,60,68,76)):put(f,mid(thud(),.8),-11,0,'S-step','he jumps and lands')
for i,f in enumerate((46,54,62,70)):put(f,C('515625',0,.17,pitch=1.3+.08*i,lo=400,hi=8000),-13,(-20,20)[i%2],'515625','big arms swing')
put(45,C('506937',.1,1.25,pitch=1.15,lo=200),-7,0,'506937','he laughs',end=76)
# 3 there is a man behind him
for i,f in enumerate((79,84,89,94,99)):sq(f,-13+i*.8,45,1+.08*(i%2),a=i*.7)
eyes(90,-10,20,2.1);cloth(98,-10,0);put(100,C('71853',0,.3,lo=120,hi=8000),-5,0,'71853','record scratch: oh no')
# 4 burning with shame
put(118,mid(C('268084',.1,1.1,pitch=.85,drive=2.5,fo=.3),1),-3,0,'268084','deep boom: the picture burns',end=139)
put(118,C('181718',4.0,4.85,pitch=np.float64(1.0),lo=900,hi=9000,fi=.12,fo=.02),-9,0,'181718','his head boils like a kettle',end=139)
for f in(118,129):put(f,C('22440',0,.42,pitch=1.15),-4,0,'22440','his heart',end=f+10.5)
put(119,wn:=nz(fades(bp(R.normal(size=int(.8*SR)),2500,9000)*np.linspace(.2,1,int(.8*SR)),.02,.02)),-19,0,'S-steam','steam',end=139)
# 5 the cover-up
put(142,C('400663',0,.5,lo=1500,hi=9000),-16,-40,'400663','one cricket');eyes(150,-15,-35,1.3)
cloth(154,-10,15,.13)
for f in range(157,178,3):put(f,nz(noise(.05,900,5200,.018)),-15,12,'S-scratch','he scratches his head')
put(181,C('564231',.95,2.05,pitch=1.25,lo=150,hi=8000),-7,10,'564231','a big fake yawn');put(178,C('676001',.8,1.2,pitch=.9,lo=200,hi=4000),-19,12,'676001','both arms stretch')
cloth(200,-9,18,.14);put(203,C('362198',1.5,1.62,pitch=1.6,lo=400,hi=7000),-12,18,'362198','one arm stays up');put(199,C('740197',0,.12,pitch=.9,lo=300,hi=6000),-17,-40,'740197','goose: hm?')
# 6 SCREECH
put(219,C('515625',0,.19,pitch=.6,lo=90,hi=5000),-7,70,'515625','a car rushes in');put(221,C('104026',.05,1.05,pitch=1.05,lo=250,hi=9000,fo=.12),-2.5,10,'104026','tyres SCREECH',end=231)
put(222,wx:=nz(fades(bp(R.normal(size=int(.5*SR)),80,900)*np.linspace(1,0,int(.5*SR))**1.5,.02,.1)),-8,15,'S-wind','wind of the car')
put(228,mid(thud(),1),-6,0,'S-body','the car rocks on its springs');put(230,C('104026',.9,1.3,pitch=1.3,lo=500,hi=8000,fo=.1),-16,10,'104026','last little squeak')
put(235,C('170243',.06,.2,lo=250,hi=8000),-8,-25,'170243','beep');put(238,C('170243',.06,.24,lo=250,hi=8000),-7,-25,'170243','beep')
put(245,C('50697',0,.3,lo=120,hi=8000),-6,20,'50697','the door opens by itself')
# 7 three looks, near silence
for f,a,p in((256,1,-20),(268,1.12,0),(278,.8,0)):put(f,mid(C('268084',.1,.75,pitch=a,drive=1.5,fo=.25),1),-8,p,'268084','boom on each look',end=f+(10 if f<278 else 14))
eyes(263,-15,-10,1.5);put(272,bp(tick(1500),300,6000),-17,0,'S-blink','goose does not blink')
eyes(278,-13,0);eyes(284,-13,15,2.2);eyes(290,-13,-10,1.8);put(295,C('450624',.57,1.0,lo=90),-7,0,'450624','he swallows')
# 8 he gets in
for i,f in enumerate((305,308,311,314)):put(f,mid(foot(),.7),-9,10-i*3,'S-step','tiny ashamed steps')
put(318,C('676001',.2,.5,pitch=.8,lo=120,hi=4000),-12,5,'676001','the seat creaks');put(326,C('433585',.22,.5,lo=60,hi=8000),-2,8,'433585','door shuts: CLUNK');put(328,mid(thud(),1),-7,8,'S-body','car rocks')
sq(306,-18,60)
put(331,C('209578',0,.4,lo=300,hi=9000),-9,-5,'209578','taxi meter starts: ding')
# 9 it drives away
t=np.arange(int(1.35*SR))/SR;eng=np.sin(2*np.pi*np.cumsum(48+38*t)/SR)+.6*np.sin(4*np.pi*np.cumsum(48+38*t)/SR)+.4*np.sin(6*np.pi*np.cumsum(48+38*t)/SR)
put(336,nz(np.tanh(2*eng)*np.interp(t,[0,.1,.6,1.35],[0,.8,1,0])),-9,-35,'S-engine','engine pulls away',end=364);put(337,C('119829',2.6,3.9,lo=80,hi=6000,fi=.05,fo=.3),-9,-30,'119829','taxi drives off',end=364)
for i,f in enumerate((338,345,352,359)):sq(f,-15+i*1.2,55,1+.08*(i%2),a=i)
for f in(352,355,358,361):put(f,bp(tick(900),200,4000),-19,-5,'S-webbed','goose walks off')
# 10 he was cleaning
for i,f in enumerate((364,369,374,379)):sq(f,(-3,-5,-3,-5)[i],(35,-10)[i%2],(1,1.12)[i%2],'SQUEAK: he was cleaning a window',a=i*.9)
put(372,bp(tick(2400),800,8000),-18,-40,'S-drop','a drop falls in the bucket')
# 11 the bag
put(384,C('137106',0,.6,lo=300,hi=8000),-6,-10,'137106','hat man whistles again');put(384,mid(C('268084',.1,.9,drive=2),1),-6,0,'268084','boom: it is the boy\'s bag',end=407)
for f in(386,390,394,398,402):put(f,bp(tick(3000+R.integers(-300,300)),1200,9000),-14,20,'S-zip','zip of the bag jingles');cloth(f+1,-15,10)
# 12 he sees it
put(408,bp(nz(np.convolve(R.normal(size=int(1.3*SR)),np.ones(300)/300,'same')),40,700),-14,0,'S-road','inside the road noise',end=440);put(417,C('71853',0,.26,pitch=1.1,lo=150,hi=8000),-7,10,'71853','record scratch: he understands')
put(420,C('536757',0,.45,lo=100,hi=1500),-9,12,'536757','gasp behind glass')
put(426,C('615839',.12,.7,pitch=1.15,lo=100,hi=2600),-6,12,'615839','muffled scream behind glass',end=440)
for i,f in enumerate((427,429.5,432,434.5,437)):put(f,C('333788',.05,.16,lo=120,hi=5000),-9,(0,25)[i%2],'333788','hands on the glass')
# 13 goodbye
put(442,C('391967',.42,.75,pitch=.85,lo=120,hi=6000),-15,-30,'391967','hm. goodbye');cloth(446,-13,-30,.13);cloth(452,-13,-30,.13);cloth(460,-13,-30,.13)
put(454,C('118808',.1,.3,lo=300,hi=8000),-7,20,'118808','the goose takes the sandwich');put(460,C('740197',.05,.3,pitch=1.05,lo=250,hi=8000),-4,28,'740197','one proud HONK')
# 14 the last picture
put(472,C('104028',.1,.85,pitch=1.05,lo=150,hi=3800,fo=.01),-1.5,0,'104028','he screams on the glass');put(472,C('615839',.1,.8,pitch=.8,lo=100,hi=3000,fo=.01),-5,0,'615839','he screams on the glass')
put(472,mid(C('268084',.1,.85,pitch=.95,drive=3,fo=.02),1),-2,0,'268084','bass boom')
for i,f in enumerate((472,475,478,481,484,487)):put(f,mid(thud(),.7),-7,(-35,35)[i%2],'S-hands','hands hit the glass')
put(481,C('351304',0,.36,lo=300,hi=9000,fo=.01),-7,0,'351304','cha-ching: the meter')
m=A.mix.copy();h=np.stack([bp(m.mean(1),250,3800)]*2,1)
for ch,D in((0,((.031,.08),(.071,.05))),(1,((.041,.08),(.083,.05)))):
    for d,g in D:k=int(d*SR);A.mix[k:,ch]+=g*h[:-k,ch]
A.master(sys.argv[3],sys.argv[4],silent=[(108,117.7),(139,139.8),(250,255.7),(468,471.7)])
