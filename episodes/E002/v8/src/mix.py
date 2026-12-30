"""The Stare: sound mix. python mix.py RAW_DIR OUT.wav   (RAW_DIR holds the CC0 files listed in sound_assets.csv; never commit them)"""
import sys,os,csv,subprocess,numpy as np
RAW,OUT=sys.argv[1:3];SR=48000;FPS=24;N=552*2000;rg=np.random.default_rng(4)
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
a=load('484190');a=bp(np.tile(a,1)[:N],220,7000);a/=np.sqrt(np.mean(a**2));M=-90
bed+=auto(a,[(0,-39),(203,-39),(226,M),(551,M)] if 0 else [(0,-39),(203,-39),(224,M),(328,M),(345,-44),(410,-44),(416,-50),(450,-44),(479,-44),(479.5,M),(517.5,M),(519,-42),(536,-42),(542,-46),(552,-46)])[:,None]
LOG.append((0,'0.000',0,'484190',-39,0,'street bed, rms level; mutes f224-328 and f480-517'))
e=load('454420');idle=e[int(1.6*SR):int(40*SR)];idle=bp(idle,60,5000);idle/=np.sqrt(np.mean(idle**2));idle=np.resize(idle,N)
bed+=(auto(idle,[(0,M),(320,M),(326,-52),(337,-33),(341,-28),(356,-28),(384,-29),(388,-27),(411,-28),(413,-41),(433,-43),(434,-34),(449,-35),(450,-38),(479,-40),(479.5,M),(517.5,M),(519,-40),(551,-41)]))[:,None]*np.array([.85,1.12])
LOG.append((320,f'{320/24:.3f}',640000,'454420',-28,15,'bus engine, rms level; mutes f480-517'))
# ------------------------------------------------ cues
put(0,thud(),-15,0,'X05','first frame')
put(22,eyesq(11.5/24),-25,10,'676001','pupils creep to the goose');put(33,boom(.55),-13,0,'268084','pupils reach the goose',end=47)
put(48,wh(.9),-17,0,'515625','snap to wide');put(50,paper_(2.0,2.45),-21,12,'502043','sandwich lowered')
put(72,wh(1.05),-15,20,'515625','sandwich right');put(73,stretch((1.0,1.25),.17),-23,-15,'676001','neck follows');put(78,tick(),-22,-10,'X03','stop')
put(81.5,wh(.95),-14,-5,'515625','sandwich left');put(83,stretch((1.25,.95),.16,1.6),-23,-20,'676001','neck follows');put(87,clip('82375',.05,.2,lo=400),-20,8,'82375','fake start');put(90,tick(1600),-19,-15,'X03','goose stops too')
for f,p in((92,.95),(98,1.12)):put(f,wh(p),-14,5,'515625','circle')
put(102,wh(1.3),-13,5,'515625','circle');put(93,stretch((.9,1.15,.95,1.3,1.6),11/24,2.0),-19,-12,'676001','neck winds up');put(104,tick(1300),-12,-8,'X03','dead stop')
put(110.5,wh(.8),-14,18,'515625','sandwich overhead');put(110,stretch((.8,1.2),.27),-17,-15,'676001','neck rise 1');put(124,stretch((1.1,1.45,1.95),.36,1.6),-15,-15,'676001','neck rise 2');put(133,tick(2100),-19,-15,'X03','neck stops');put(136,paper_(2.6,2.9),-28,18,'502043','straining grip')
put(144,stretch((1.7,.8),.23,1.4),-22,-15,'676001','neck comes down');put(146,wh(.85),-17,12,'515625','sandwich hidden');put(146.5,clip('521587',.08,.3),-22,10,'521587','heels land')
put(152,stretch((.75,.85,1.05,1.2,1.5),14.5/24,1.0),-16,-8,'676001','neck goes round');put(166,clip('824189',.1,.35),-12,25,'824189','head pops out')
put(180,stretch((1.9,.7),.16,1.3),-18,-5,'676001','neck snaps back');put(183,clip('82375',.05,.25,lo=400),-22,15,'82375','pinches a crumb');put(189,wh(1.35),-17,-8,'515625','throw');put(198,tick(900),-17,-12,'X03','crumb lands');put(202,tick(1000),-26,-12,'X03','crumb bounce')
for f,g in((214,-19),(232,-17.5),(246,-16),(258,-14.5),(268,-13),(275,-12),(282,-10.5)):put(f,beat(),g,0,'22440','heartbeat',end=286)
put(268,paper_(1.95,2.45,1.1),-22,8,'502043','sandwich shakes',end=280)
put(306,paper_(3.1,3.35),-27,0,'502043','arm goes out');put(317,chirp(),-31,-22,'X07','far bird')
put(337,clip('454420',0,1.55,lo=60,fi=.12,fo=.3),-13,22,'454420','bus brakes and air release');put(358,clip('457294',0,.45,lo=500,fi=.004,fo=.25),-15,18,'457294','door opens');put(363.5,thud(),-20,18,'X05','door leaf stops')
for i,f in enumerate((346,352,358,364,370,376)):put(f,foot(),-19+(i%2)*1.2,-18+i*7,'X02','goose foot')
put(386,clip('521587',.08,.2),-26,6,'521587','push off');put(390,foot(),-13,8,'X02','first step');put(393.5,clip('521587',.75,.9),-27,8,'521587','push off');put(398,foot(),-12.5,10,'X02','second step');put(402.5,clip('82375',.05,.2,lo=700),-29,20,'82375','theft, almost hidden')
for f in(401,404):put(f,foot(),-22,14,'X02','walks inside')
put(405,clip('457294',.1,.4,pitch=.9,lo=500,fo=.12),-17,12,'457294','door closes');put(411,thud(),-15,12,'X05','door shut',end=417)
put(418,clip('362198',.4,.6,pitch=1.35,lo=200),-17,-6,'362198','left eye opens');put(420,clip('362198',.4,.6,pitch=1.6,lo=200),-16,6,'362198','right eye opens')
CH=[('362024',.24,.45),('362024',.83,1.02),('362024',.27,.46),('362024',1.22,1.42),('362024',.83,.95)]
def chew(k,p=.85,hi=5200):i,a,b=CH[k%5];return clip(i,a,b,pitch=p,lo=160,hi=hi,fi=.004,fo=.05)
put(430,chew(1,.8,1500),-27,-28,'362024','chew, off screen');put(435,wh(.9),-20,10,'515625','turns to the bus')
put(439.5,stretch((.32,.36,.3),.36,1.2),-19,8,'676001','low growl');put(444,chew(3,.8,1800),-25,-28,'362024','chew, off screen')
for i,f in enumerate((452,458,464,470,476)):put(f,chew(i),(-13,-12,-13,-14,-14)[i],-15,CH[i][0],'chew')
put(450,wh(.75),-21,-10,'515625','camera pan');put(474,tick(1500),-23,-8,'X03','crumb hits coat')
put(470,eyesq(8/24,(1.3,1.5,2.4)),-24,-5,'676001','pupils slide to the hat man',end=478.5)
h=clip('510939',.045,.47,pitch=(.74,.68,.62),drive=2.5,lo=120,fo=.03,dur=.7);h2=clip('510939',.045,.47,pitch=(.42,.36),drive=3,lo=80,hi=3500,fo=.03,dur=.7);put(480,h,-1.5,0,'510939','HONK',end=496);put(480,h2,-6,0,'510939','HONK, low layer',end=496);put(480,boom(.67),-5,0,'268084','cut to rays',end=496)
put(496,clip('71853',.05,.3,lo=150,fo=.05),-8,0,'71853','everything freezes',end=501.5)
put(510,clip('441666',.045,.33,fo=.08),-7,-10,'441666','neck shoots out');put(510,stretch((2.6,1.6,.9),.3,1.5),-8,10,'676001','neck shoots out');put(511,clip('132929',0,.5,drive=2.2,lo=45,fo=.05),0,0,'132929','air burst',end=518);put(511,boom(.4,1.2),-3,0,'268084','air burst, low layer',end=518)
put(518,stretch((.7,.55),.17,1.7),-23,-10,'676001','head stops');put(520,tick(1200),-24,-12,'X03','head settles')
put(537,eyesq(4.5/24,(1.5,1.7,2.4)),-15,8,'676001','goose pupil slides');put(541,boom(.46),-8,0,'268084','pupil stops on him')
# ------------------------------------------------ silences, glue, level
for a_,b_ in((286,306),(501.5,510)):bed[int(a_*2000):int(b_*2000)]=0
x=bed+mix;x[int(286*2000):int(306*2000)]=0
env=np.ones(N);env[-900:]=np.linspace(1,0,900);x*=env[:,None]
raw=OUT+'.raw.wav'
def save(p,y):subprocess.run(['ffmpeg','-v','error','-y','-f','f32le','-ar',str(SR),'-ac','2','-i','-','-c:a','pcm_s24le',p],input=y.astype(np.float32).tobytes(),check=True)
def lufs(p):
    r=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[1];v=lambda k:float(r.split(k)[1].split()[0]);return v('I:'),v('LRA:'),v('Peak:')
def limit(y,ceil=10**(-2.4/20)):
    p=np.abs(y).max(1);w=240;q=np.lib.stride_tricks.sliding_window_view(np.pad(p,(w,w)),2*w+1).max(1);g=np.minimum(1,ceil/np.maximum(q,1e-9));k=np.hanning(2*w+1);k/=k.sum();g=np.convolve(np.pad(g,(w,w),mode='edge'),k,'valid');return y*g[:,None]
g=1.
for _ in range(5):save(raw,limit(x*g));I,LRA,TP=lufs(raw);g*=10**((-15-I)/20)*1.0;print('LUFS',I,'LRA',LRA,'TP',TP)
os.replace(raw,OUT)
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')
with open(f'{D}/cue_sheet.csv','w',newline='') as f:w=csv.writer(f);w.writerow('frame,time_s,sample_48k,asset,gain_db,pan_pct,visible_cause'.split(','));w.writerows(sorted(LOG,key=lambda r:r[0]))
y=np.abs(limit(x*g)).max(1);db=[20*np.log10(y[i*2000:(i+1)*2000].max()+1e-6) for i in range(552)]
for a_ in range(0,552,24):print(a_,' '.join(f'{v:.0f}' for v in db[a_:a_+24]))
