"""The Quiet Snack: sound mix. Usage: mix.py RAW_DIR AUDIOKIT_DIR OUT.wav CUES.csv"""
import sys;sys.path.insert(0,sys.argv[2])
import audiokit as A
from audiokit import *
N=504;init(N,sys.argv[1]);R=np.random.default_rng(5);nz=lambda x:x/(abs(x).max()+1e-9)
def wide(i,keys,lo,hi,off,why):
    x=load(i);n=N*2000
    for c,o in((0,0),(1,off)):
        y=bp(np.resize(np.roll(x,-int(o*SR)),n),lo,hi);y/=np.sqrt((y**2).mean())+1e-9;A.bed[:,c]+=auto(y,keys)
    A.LOG.append((0,'0.000',0,i,keys[0][1],0,why))
wide('484190',[(0,-40),(43,-40),(44,-90),(359,-90),(361,-39),(387,-39),(388,-90),(408,-90),(412,-42),(431,-42),(432,-90),(503,-90)],120,2500,7,'very quiet big room')
clk=lambda db,a,b,p=-40:[put(f,tick(1500 if i%2 else 1900),db,p,'S-clock','wall clock') for i,f in enumerate(np.arange(a,b,12))]
page=lambda f,db,p:put(f,clip('457767',0,.35,lo=250),db,p,'457767','page turns')
shh=lambda a,b,p=1,lo=700:clip('431140',a,b,pitch=p,lo=lo,fi=.05,fo=.08)
def wind(d,c0,c1,why=None):
    n=int(d*SR);x=np.zeros((n,));w=R.normal(size=n+4000);bands=[(150,700),(400,1600),(900,3500)]
    for k,(lo,hi)in enumerate(bands):x+=bp(w,lo,hi)[2000:2000+n]*(.6+.4*np.sin(np.arange(n)/SR*2*np.pi*(1.3+k*.9)+k))/(k+1)
    return nz(fades(x*np.interp(np.linspace(0,1,n),[0,.2,.8,1],[c0,1,.9,c1]),.05,.15))
def group(t0,t1,why,f,db,end=None):
    """one group shush from several different recordings, each at its own place, pitch and moment"""
    for i,(a,x0,x1,p,pan)in enumerate((('431140',.1,.95,1.0,-20),('431140',.4,1.25,.84,45),('491965',.08,.6,.8,-60),('491965',.1,.62,.95,60),('418370',.72,1.2,1.0,-45),('418370',2.75,3.3,.86,25),('151224',.05,.35,.7,5))):
        put(f+i*.35,clip(a,x0,x1,pitch=p,lo=500,fi=.03,fo=.1),db-(i>1)*2-(i>4)*2,pan,a,why,end=end)
# 1 the hall
clk(-31,3,8);page(1,-24,38)
for f,a,b,g,p in((8,.1,.42,-4,1),(10,1.5,2.0,-6,1.15)):put(f,clip('118808',a,b,pitch=p,lo=350),g,5,'118808','CRINKLE: he touches the bag',end=18)
put(8,mid(thud(),.8),-11,5,'S-hit','the crinkle feels huge')
for i in range(8):put(12+i*5%4+i*.25,nz(noise(.06,350,2400,.02)),-17,[-55,-35,-15,20,40,60,-60,50][i],'S-neck','heads snap round')
put(14,clip('71853',0,.3,lo=150),-9,0,'71853','record scratch: everybody looks')
put(20,clip('515625',0,.19,pitch=.8,lo=300),-15,42,'515625','her head snaps round')
clk(-30,31,44);put(33,clip('362198',1.5,1.58,pitch=1.8,lo=500),-24,-5,'362198','his eyes move left');put(34.5,clip('362198',1.5,1.58,pitch=2.0,lo=500),-24,5,'362198','his eyes move right')
# 1b her eyes
put(44,mid(clip('268084',.1,1.1,pitch=1.05,drive=2.5,fo=.4),1),-4,0,'268084','deep boom: her stare',end=60)
g=np.arange(int(.35*SR))/SR;put(49,nz(sum(np.sin(2*np.pi*q*g)*np.exp(-g/.09) for q in(2637,3520,5274)))*.8,-17,30,'S-glint','glasses flash')
# 2 storm
put(61,clip('232263',.3,.75,pitch=1.05,lo=250,fi=.05,fo=.05),-11,40,'232263','she breathes in',end=69)
put(70,shh(.05,2.05),-5,35,'431140','SHHH',end=110);put(70,shh(.05,2.05,.72,300),-10,25,'431140','SHHH, lower, makes it giant',end=110);put(70,wind(1.7,.2,.2),-6,-15,'S-wind','the shhh becomes a storm',end=111)
put(70,mid(thud(),.8),-8,20,'S-hit','wind hits him')
for i in range(11):f=71+i*3;put(f,clip('606969',1.0+.09*(i%5),1.22+.09*(i%5),pitch=1.2+.1*(i%4),lo=400),-13,40-i*9,'606969','papers fly past')
for i,(a,f)in enumerate(((1.75,73),(3.75,82),(5.75,92))):put(f,clip('580967',a,a+.35,lo=150),-13,-45,'580967','his sweater flaps')
put(107,clip('457767',0,.35,lo=300),-15,-50,'457767','last paper lands')
# 3 bomb
for i,f in enumerate((114,125,136,147,157,167,176)):put(f,clip('22440',0,.45,pitch=1+.06*i),-8+i*.5,0,'22440','his heart, faster',end=f+6.5)
wide_t=np.arange(int(74/24*SR))/SR
for c,(a,pn)in enumerate(((1,-60),(1.011,60))):put(112,fades(nz(sum(np.sin(2*np.pi*np.cumsum(q*a*(1+.25*(wide_t/3)**2))/SR+c) for q in(146.8,220,311)))*np.linspace(.1,1,len(wide_t)),.2,.01),-24,pn,'S-tension','high tension',end=185)
for f,a,g in((126,.3,-7),(142,.5,-5.5),(158,1.0,-4)):put(f,clip('118808',a,a+.09,pitch=1.15,lo=700),g,0,'118808','the bag opens one millimetre');put(f+1,tick(2300),g-10,0,'S-foil','foil tick')
for f in(130.5,146.5):put(f,clip('362198',1.5,1.58,pitch=1.9,lo=500),-25,0,'362198','his eyes check the room')
put(174,nz(np.sin(2*np.pi*np.cumsum(np.linspace(1500,520,int(.42*SR)))/SR))*np.linspace(.3,1,int(.42*SR)),-31,12,'S-fall','sweat drop falls',end=184.5)
t=np.arange(int(.12*SR))/SR;put(185,nz(np.sin(2*np.pi*(420*t+5200*t*t))*np.exp(-t/.03)+.3*noise(.12,1500,7000,.008)),-5,10,'S-drop','PLIP: drop hits the bag')
put(200,clip('824189',.1,.3,pitch=.95),-5,0,'824189','POP: the bag opens',end=208);put(200,clip('118808',1.8,2.1,lo=350),-5,0,'118808','foil tears',end=208)
# 4 one chip
put(216,clip('118808',.5,.7,pitch=1.1,lo=600),-19,0,'118808','he takes one chip');put(222,clip('580967',1.75,2.05,pitch=1.3,lo=200),-23,0,'580967','his arm comes up')
put(233,nz(noise(.05,900,5000,.012)),-17,0,'S-lip','chip touches his lips');put(238,clip('580967',3.75,4.05,pitch=1.3,lo=200),-24,0,'580967','hand goes away')
for f,p in((242,-20),(248,20)):put(f,clip('362198',1.5,1.58,pitch=1.9,lo=500),-19,p,'362198','his eyes dart')
for f,p in((264,1),(264.6,.8)):put(f,clip('816237',.02,.38,pitch=p,lo=120),-1.5 if p==1 else -4,0,'816237','CRUNCH')
put(264,mid(clip('268084',.1,1.6,pitch=.85,drive=3,fo=.6),1),-2.5,0,'268084','giant bass boom on the crunch',end=288)
put(264,clip('411220',.38,.7,pitch=.7,lo=200),-5,0,'411220','CRUNCH, more teeth')
for k,(d,g)in enumerate(((5,-11),(10,-16),(15,-21))):put(264+d,clip('816237',.02,.3,pitch=.9,lo=400,hi=5000),g,(-1)**k*60,'816237','the crunch echoes in the hall')
for i in range(7):put(269+i*1.3,nz(noise(.05,250,1800,.02)),-14,[-20,5,25,-60,60,-45,45][i],'S-pop','reader stands up')
put(272,clip('439258',5.45,6.3,lo=200,fo=.15),-9,0,'439258','everybody gasps',end=286)
for i in range(6):put(268+i*2.2,tick(1800+i*250),-20,-40+i*16,'S-crumb','crumbs land')
put(283,wind(.7,0,.1),-15,0,'S-shadow','a shadow falls on him',end=299)
# 5 tower
for f,a in((288,0),(294,.9)):put(f,mid(clip('117608',a,a+.25),.4),-9,30,'117608','slow heels come closer')
x=clip('215558',1.4,3.7,lo=60,fo=.3)
for f,a,b,why in((300,.25,.6,'dun'),(309,.25,.6,'dun'),(318,1.45,2.9,'DUNNN: she is at full height')):put(f,clip('215558',a,b,lo=60,fo=.12 if f<318 else .5),-6 if f<318 else -4,0,'215558',why,end=f+8.5 if f<318 else 346)
put(300,wind(.8,.1,.1),-14,0,'S-rise','she rises');put(320,mid(thud(),1),-5,0,'S-hit','floor shakes')
put(323,clip('580967',5.75,6.2,pitch=.85,lo=120),-12,45,'580967','long sleeve swings down');put(340,clip('118808',1.1,1.4,lo=350),-7,8,'118808','she grabs the bag',end=348);put(346,clip('118808',1.75,2.1,pitch=1.1,lo=350),-9,25,'118808','the bag goes away');put(347,clip('242909',0,.45,lo=200),-14,-25,'242909','he sighs',end=359.5)
# 6 calm
clk(-27,363,386);page(364,-20,-12);page(376,-20,-45)
put(408,clip('411220',.38,.68,lo=300),-4,42,'411220','crunch. behind her desk');put(408,clip('816237',.02,.25,pitch=1.15,lo=500),-9,42,'816237','crunch. behind her desk')
for i in range(3):put(413+i*2,tick(2400+i*300),-23,45,'S-crumb','crumbs on the desk')
for i in range(8):put(414+i*.8,clip('362198',1.5,1.68,pitch=.55+.06*i,lo=250),-19,[-60,-40,-20,10,30,50,-55,55][i],'362198','heads turn slowly, together')
# 7 caught
put(433,clip('411220',.38,.6,pitch=.9,lo=250),-5,8,'411220','she is still chewing');put(436.5,clip('382660',5.75,6.0,pitch=.9,lo=300),-9,8,'382660','cr-')
put(438,clip('71853',0,.3,lo=150),-7,0,'71853','record scratch: caught')
put(445,clip('362198',1.5,1.58,pitch=1.9,lo=500),-19,-25,'362198','her eyes go left');put(445.0+3,nz(noise(.1,300,2600,.04)),-9,0,'S-fingers','all fingers go up');put(448,clip('515625',0,.19,pitch=.9,lo=300),-8,0,'515625','all fingers go up')
group(0,0,'everybody: SHHH',458,-5,end=482);put(458,wind(.95,.2,.15),-7,15,'S-wind','their shhh is a storm too',end=482);put(458,mid(thud(),.9),-6,20,'S-hit','the shhh hits her')
for i in range(5):put(461+i*4,clip('580967',(1.75,3.75,5.75)[i%3],(2.05,4.05,6.05)[i%3],pitch=1.1,lo=150),-14,35,'580967','her hair bends')
put(465,clip('348112',.02,.25,lo=300),-12,10,'348112','the chip is blown into her mouth')
put(489.8,clip('450624',.57,1.0,lo=80,fi=.01),-2.5,8,'450624','GULP',end=500)
put(500.3,tick(2600),-13,20,'S-crumb','one last crumb')
# library reflections: long and soft, quiet shots only get the tail
m=A.mix.copy();h=np.stack([bp(m.mean(1),300,5000)]*2,1)
for ch,D in((0,((.029,.16),(.067,.12),(.113,.08),(.171,.05))),(1,((.037,.16),(.079,.12),(.127,.08),(.193,.05)))):
    for d,g in D:k=int(d*SR);A.mix[k:,ch]+=g*h[:-k,ch]
master(sys.argv[3],sys.argv[4],silent=[(38,43.5),(190,199.5),(208,215),(252,263.9),(390,407.9),(440.5,444.5),(451,457.5),(484,489.6)])
