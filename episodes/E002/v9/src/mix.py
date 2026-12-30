"""The Stare v9: sound mix. python mix.py RAW_DIR OUT.wav   (RAW_DIR holds the CC0 files listed in sound_assets.csv; never commit them)"""
import sys,os,csv,subprocess,numpy as np
RAW,OUT=sys.argv[1:3];SR=48000;FPS=24;N=502*2000;rg=np.random.default_rng(4)
bed=np.zeros((N,2));mix=np.zeros((N,2));LOG=[];_c={}
def load(i):
    if i not in _c:_c[i]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'{RAW}/{i}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,np.float32).astype(float)
    return _c[i]
def bp(x,lo=0,hi=24000,soft=.25):
    S=np.fft.rfft(x);f=np.fft.rfftfreq(len(x),1/SR);g=np.ones(len(f))
    if lo:g*=1/(1+(lo/np.maximum(f,1))**4)
    if hi<24000:g*=1/(1+(f/hi)**4)
    return np.fft.irfft(S*g,len(x))
def fades(x,a=.003,b=.012):
    x=x.copy();a=max(1,int(a*SR));b=max(1,int(b*SR));a=min(a,len(x)//2);b=min(b,len(x)//2);x[:a]*=np.linspace(0,1,a);x[-b:]*=np.linspace(1,0,b)**1.5;return x
def clip(i,t0=0,t1=None,pitch=1,lo=0,hi=24000,drive=0,fi=.003,fo=.012,dur=None):
    """slice, varispeed (pitch may be a list = curve), filter, drive, fades, peak 1"""
    x=load(i)[int(t0*SR):None if t1 is None else int(t1*SR)]
    P=np.atleast_1d(pitch).astype(float)
    if len(P)>1 or P[0]!=1:
        n=int(dur*SR) if dur else int(len(x)/P.mean());r=np.interp(np.linspace(0,1,n),np.linspace(0,1,len(P)),P);pos=np.cumsum(r);pos=pos[pos<len(x)-2];x=np.interp(pos,np.arange(len(x)),x)
    elif dur:x=x[:int(dur*SR)]
    if lo or hi<24000:x=bp(x,lo,hi)
    x=x/(abs(x).max()+1e-9)
    if drive:x=np.tanh(x*drive)/np.tanh(drive)
    x=fades(x,fi,fo);return x/(abs(x).max()+1e-9)
def put(f,x,db,pan=0,aid='X',why='',end=None):
    """pan -35..35 per cent; end = last frame allowed (hard stop with 4 ms fade)"""
    s=int(round(f*2000));x=x[:N-s]
    if end is not None:x=fades(x[:max(1,int((end-f)*2000))],.0005,.006)
    p=pan/100;L_,R_=np.cos((1+p)*np.pi/4)*2**.5,np.sin((1+p)*np.pi/4)*2**.5;g=10**(db/20);mix[s:s+len(x),0]+=x*g*L_;mix[s:s+len(x),1]+=x*g*R_
    LOG.append((round(f,2),f'{f/FPS:.3f}',s,aid,db,pan,why))
def noise(d,lo,hi,dec):
    n=int(d*SR);return bp(rg.normal(size=n+4000),lo,hi)[2000:2000+n]*np.exp(-np.arange(n)/SR/dec)
def tick(f0=1900):
    t=np.arange(int(.045*SR))/SR;x=np.sin(2*np.pi*f0*t*(1-1.5*t))*np.exp(-t/.007)+.35*noise(.045,1500,7000,.004);return x/abs(x).max()
def foot():
    t=np.arange(int(.11*SR))/SR;x=noise(.11,450,2600,.016)*.9;x/=abs(x).max();x+=.55*np.sin(2*np.pi*(150-500*t)*t)*np.exp(-t/.025);x[int(.018*SR):]+=.45*noise(.11,900,3800,.012)[:len(x)-int(.018*SR)];return fades(x/abs(x).max(),.001,.02)
def thud():
    t=np.arange(int(.3*SR))/SR;x=np.sin(2*np.pi*(95-90*t)*t)*np.exp(-t/.07)+.25*noise(.3,200,1500,.015);return fades(np.tanh(1.8*x/abs(x).max()),.001,.03)
def chirp():
    o=[]
    for a in(0,1,0):
        t=np.arange(int(.06*SR))/SR;o+=[np.sin(2*np.pi*((3300+500*a)*t+9000*t*t))*np.sin(np.pi*t/.06)**2,np.zeros(int(.045*SR))]
    return np.concatenate(o)
def auto(x,K_):
    t=np.arange(len(x))/2000;f,g=zip(*K_);return x*10**(np.interp(t,f,g)/20)
def mid(x,amt,lo=190,hi=1500,d=9):
    """harmonics of a low hit, so that a phone speaker can play it"""
    h=bp(np.tanh(d*x)+.35*np.abs(np.tanh(d*x)),lo,hi);h/=abs(h).max()+1e-9;h*=np.abs(x)**.35*np.exp(-np.arange(len(x))/SR/.16);y=x*.62+amt*h/(abs(h).max()+1e-9);y=fades(y,.001,.03);return y/abs(y).max()
boom=lambda dur=1.6,p=1.7:mid(clip('268084',.08,None,pitch=p,drive=3.2,fo=.5,dur=dur),.8)
stretch=lambda P,d,t0=1.0:clip('676001',t0,None,pitch=P,dur=d,lo=180,hi=6500,fi=.02,fo=.04)
eyesq=lambda d,P=(1.5,1.6,2.3):clip('676001',2.0,None,pitch=P,dur=d,lo=400,hi=6000,fi=.05,fo=.02)
paper_=lambda a,b,p=1:clip('502043',a,b,pitch=p,lo=350,fi=.01,fo=.05)
wh=lambda p=1:clip('515625',0,.22,pitch=p,lo=250,fo=.06)
deep=lambda p=1:clip('523978',.25,1.4,pitch=p,lo=120,drive=1.6,fi=.08,fo=.2)
beat=lambda:mid(clip('22440',0,.62,pitch=1.6,drive=4,hi=1800,fo=.1),.55,170,900,6)
# ------------------------------------------------ beds
M=-90;a=bp(np.resize(load('484190'),N),220,7000);a/=np.sqrt(np.mean(a**2))
bed+=auto(a,[(0,-36),(179,-36),(181,-41),(204,-45),(207,M),(230,M),(246,-41),(331,-41),(333,-37),(423,-37),(423.5,M),(487.5,M),(488,-40),(502,-42)])[:,None]
LOG.append((0,'0.000',0,'484190',-36,0,'street bed, rms level; mutes f207-230 and f424-487'))
e=load('454420');idle=bp(e[int(1.6*SR):int(40*SR)],60,5000);idle/=np.sqrt(np.mean(idle**2));idle=np.resize(idle,N)
bed+=auto(idle,[(0,M),(234,M),(240,-50),(251,-31),(255,-26),(270,-26),(303,-28),(306,-25),(331,-26),(333,-38),(361,-38),(363,-33),(423,-35),(423.5,M),(487.5,M),(488,-36),(502,-38)])[:,None]*np.array([.85,1.12])
LOG.append((234,f'{234/24:.3f}',468000,'454420',-26,15,'bus engine, rms level; mutes f424-487'))
# ------------------------------------------------ cues
put(0,thud(),-13,0,'X05','first frame')
put(14,eyesq(9.5/24),-22,8,'676001','pupils slide to the goose');put(23,boom(.6),-10,0,'268084','pupils reach the goose',end=38)
put(40,wh(.9),-18,0,'515625','cut to wide');put(42,paper_(2.0,2.45),-19,10,'502043','sandwich lowered')
put(62,wh(1.05),-13,18,'515625','sandwich right');put(63,stretch((1.0,1.25),.17),-20,-12,'676001','neck follows');put(68,tick(),-19,-8,'X03','stop')
put(71.5,wh(.95),-12,-5,'515625','sandwich left');put(73,stretch((1.25,.95),.16,1.6),-20,-15,'676001','neck follows');put(77,clip('82375',.05,.2,lo=400),-17,8,'82375','fake start');put(80,tick(1600),-15,-12,'X03','goose stops too')
put(94,wh(.8),-12,15,'515625','sandwich overhead');put(93,stretch((.8,1.2),.27),-14,-12,'676001','neck rise 1');put(108,stretch((1.1,1.45,1.95),.36,1.6),-12,-12,'676001','neck rise 2');put(117,tick(2100),-15,-12,'X03','neck stops');put(119,paper_(2.6,2.9),-24,15,'502043','straining grip')
put(128,stretch((1.7,.8),.23,1.4),-18,-12,'676001','neck comes down');put(129.5,wh(.85),-14,10,'515625','sandwich hidden');put(133,clip('521587',.08,.3),-19,8,'521587','heels land')
put(136,stretch((.75,.85,1.05,1.2,1.5),14.5/24,1.0),-13,-6,'676001','neck goes round');put(151,clip('824189',.1,.35),-8,20,'824189','head pops out')
put(165,stretch((1.9,.7),.16,1.3),-15,-5,'676001','neck snaps back');put(170,tick(1300),-19,-10,'X03','goose is back in place')
for f,g in((181,-14),(190,-12),(198,-10.5),(205,-9)):put(f,beat(),g,0,'22440','heartbeat',end=212)
put(228,paper_(3.1,3.35),-26,0,'502043','arm goes out');put(237,chirp(),-28,-18,'X07','far bird')
put(252,clip('454420',0,1.55,lo=60,fi=.12,fo=.3),-11,20,'454420','bus brakes and air release');put(271,clip('457294',0,.45,lo=500,fi=.004,fo=.25),-14,16,'457294','door opens');put(276.5,thud(),-18,16,'X05','door leaf stops')
for i,f in enumerate((264,270,276,282,288,294)):put(f,foot(),-14+(i%2)*1.2,-15+i*6,'X02','goose foot')
put(306,clip('521587',.08,.2),-23,6,'521587','push off');put(310,foot(),-11,8,'X02','first step');put(313.5,clip('521587',.75,.9),-24,8,'521587','push off');put(318,foot(),-10.5,10,'X02','second step');put(322.5,clip('82375',.05,.2,lo=700),-26,15,'82375','theft, almost hidden')
for f in(321,324):put(f,foot(),-19,12,'X02','walks inside')
put(325,clip('457294',.1,.35,pitch=.9,lo=500,fo=.1),-15,10,'457294','door closes');put(330,thud(),-13,10,'X05','door shut',end=337)
put(340,clip('362198',.4,.6,pitch=1.35,lo=200),-14,-5,'362198','left eye opens');put(342,clip('362198',.4,.6,pitch=1.6,lo=200),-13,5,'362198','right eye opens')
put(344,clip('391967',.03,.55,pitch=1.22,lo=140,drive=1.5,fo=.05),-6,0,'391967','his mouth opens: huh?')
CH=[('362024',.24,.45),('362024',.83,1.02),('362024',.27,.46),('362024',1.22,1.42),('362024',.83,.95)]
def chew(k,p=.85,hi=5200):i,a,b=CH[k%5];return clip(i,a,b,pitch=p,lo=160,hi=hi,fi=.004,fo=.05)
put(334,chew(1,.8,1500),-22,-20,'362024','chew, off screen');put(350,chew(3,.8,1800),-21,-20,'362024','chew, off screen');put(354,wh(.9),-17,8,'515625','turns to the bus')
put(356,clip('391939',.24,.92,pitch=1.35,lo=110,drive=1.5,fi=.03,fo=.06),-9,3,'391939','teeth: angry grunt')
for i,f in enumerate((362,368,374,380,386,392,398,404)):put(f,chew(i),(-9,-10,-9.5,-10,-10,-8,-9,-10)[i],-12,'362024','chew')
put(388,wh(.75),-20,-8,'515625','closer');put(399,tick(1500),-17,-8,'X03','crumb hits the umbrella');put(407,tick(900),-20,-4,'X03','crumb lands')
put(400,eyesq(9/24,(1.3,1.5,2.4)),-19,-5,'676001','pupils slide to the hat man',end=409);put(409,clip('536757',.05,.27,pitch=1.1,lo=200),-11,0,'536757','gasp')
h=clip('510939',.045,.47,pitch=(.64,.48,.36),drive=2.5,lo=120,fo=.05,dur=1.08);h2=clip('510939',.045,.47,pitch=(.42,.32),drive=3,lo=80,hi=3500,fo=.03,dur=1.08);h3=clip('740197',.02,.4,pitch=(.62,.55,.42),drive=2.2,lo=150,fo=.05,dur=.85)
put(424,h,-2,0,'510939','HONK',end=450);put(424,h2,-7,0,'510939','HONK, low layer',end=450);put(424,h3,-5,0,'740197','HONK, real goose',end=450);put(424,boom(.8),-4,0,'268084','cut to paint',end=450)
put(450,clip('71853',.05,.3,lo=150,fo=.05),-6,0,'71853','everything freezes',end=455.5)
put(466,clip('441666',.045,.33,fo=.08),-6,-8,'441666','neck shoots out');put(466,stretch((2.6,1.6,.9),.3,1.5),-8,8,'676001','neck shoots out');put(466,clip('132929',0,1.1,drive=2.2,lo=45,fo=.1),0,0,'132929','explosion',end=488);put(466,boom(.8,1.2),-3,0,'268084','explosion, low layer',end=488)
put(467,clip('104028',.12,1.4,pitch=(.86,.8,.66),lo=220,drive=1.8,fi=.01,fo=.1,dur=.86),-7,4,'104028','war cry',end=488)
put(491,eyesq(3.5/24,(1.5,1.7,2.4)),-11,6,'676001','goose pupil slides');put(494,boom(.32),-6,0,'268084','pupil stops on him',end=502)
# ------------------------------------------------ silences, glue, level
for a_,b_ in((212,228),(455.5,466)):bed[int(a_*2000):int(b_*2000)]=0
x=bed+mix;x[int(212*2000):int(228*2000)]=0;x[int(455.5*2000):466*2000]=0
env=np.ones(N);env[-900:]=np.linspace(1,0,900);x*=env[:,None]
raw=OUT+'.raw.wav'
def save(p,y):subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',p],input=y.astype(np.float32).tobytes(),check=True)
def lufs(p):
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[1];v=lambda k:float(r.split(k)[1].split()[0]);return v('I:'),v('LRA:'),v('Peak:')
def limit(y,ceil=10**(-2.4/20)):
    p=np.abs(y).max(1);w=240;q=np.lib.stride_tricks.sliding_window_view(np.pad(p,(w,w)),2*w+1).max(1);g=np.minimum(1,ceil/np.maximum(q,1e-9));k=np.hanning(2*w+1);k/=k.sum();g=np.convolve(np.pad(g,(w,w),mode='edge'),k,'valid');return y*g[:,None]
g=1.
for _ in range(7):save(raw,limit(x*g));I,LRA,TP=lufs(raw);g*=10**((-14-I)/20)*1.0;print('LUFS',I,'LRA',LRA,'TP',TP)
os.replace(raw,OUT)
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
with open(f'{D}/cue_sheet.csv','w',newline='') as f:w=csv.writer(f);w.writerow('frame,time_s,sample_48k,asset,gain_db,pan_pct,visible_cause'.split(','));w.writerows(sorted(LOG,key=lambda r:r[0]))
y=np.abs(limit(x*g)).max(1);db=[20*np.log10(y[i*2000:(i+1)*2000].max()+1e-6) for i in range(502)]
for a_ in range(0,502,24):print(a_,' '.join(f'{v:.0f}' for v in db[a_:a_+24]))
