"""3D sound of "Just Me": you sit in the driver's seat. python snd.py SFXDIR VOICEDIR KEMAR.npz OUT.wav
Nothing dangerous is ever in front of you: it is behind your left shoulder until 2:30, and then it sits where you sit."""
import sys,os,types,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import tl as T; SFX_,VO_,KEM_,OUT_=sys.argv[1:5]; A,E=T.AT,T.END
M=types.SimpleNamespace(DUR=T.DUR,AT={}); src=open(os.environ.get('A3',os.path.join(HERE,'../../blender/vacuum-3am/audio3d.py'))).read(); sys.argv=['x',SFX_,'-',KEM_]; exec(src[src.index('import os, subprocess'):src.index('Q = np.arange(0')].replace('import motion as M',''))
Z=lambda:np.zeros(n); nm=lambda x:x/(np.abs(x).max()+1e-9); lv=lambda x,d=-20:x*db(d)/(rms(x[np.abs(x)>.02*np.abs(x).max()])+1e-9); slow=lambda x,k:np.interp(np.arange(int(len(x)/k))*k,np.arange(len(x)),x)
def cabin():                                                               # inside a car: many reflections, all within a few milliseconds
    r=np.random.default_rng(5); k=int(.16*SR); q=np.arange(k)/SR; ir=np.zeros((k,2))
    for d,g,p in ((.0021,.40,.5),(.0029,.34,-.6),(.0043,.28,.2),(.0061,.22,-.3),(.0088,.15,.5),(.0117,.10,-.5)): ir[int(d*SR)]+=g*np.array([1-p,1+p])
    ir=filt(ir,4200,'low',1); tl=filt(r.normal(size=(k,2)),[180,3200],'band',1)*np.exp(-q*6.9/.10)[:,None]*np.minimum(1,q/.004)[:,None]; return ir+.32*tl/np.sqrt((tl**2).sum(0))
IR=cabin(); BUS={}; bus=lambda k:BUS.setdefault(k,np.zeros((n,2)))
def place(k,x,az,el,wet=.35):                                              # az: + = right, 180 = behind you
    nz=np.flatnonzero(np.abs(x)>1e-7)
    if len(nz)<2: return
    if np.ndim(az)==0 and np.ndim(el)==0: a,b=max(0,nz[0]-3000),min(n,nz[-1]+12000)
    else: a,b=max(0,nz[0]-3000),min(n,nz[-1]+12000); az=np.broadcast_to(az,(n,))[a:b]; el=np.broadcast_to(el,(n,))[a:b]
    y=ears(x[a:b],-np.asarray(az,float),el)[:b-a]; bus(k)[a:a+len(y)]+=y+wet*fftconvolve(x[a:b,None]*np.ones(2),IR,axes=0)[:len(y)]
S_={k[:-4]:load(k[:-4]) for k in os.listdir(SFX_) if k.endswith('.mp3') and k not in('roof.mp3','drips.mp3','rain.mp3','coat.mp3','drone.mp3')}
G=lambda k,a,b,fi=.01,fo=.05,d=-20:lv(cut(S_[k],a,b,fi,fo),d)
def at(k,t0,x,g,az,el=0,wet=.35,lp=None): a=Z(); x=filt(x,lp,'low',2) if lp else x; add(a,t0,x,db(g+20)); place(k,a,az,el,wet)
# ---------- voices ----------
def takes():
    c={}
    def v(l):
        f=T.C[l]['take']
        if f not in c: c[f]=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',os.path.join(VO_,f+'.mp3'),'-ac','1','-ar',str(SR),'-f','f32le','-'],capture_output=True,check=True).stdout,'<f4').astype(float)
        P=[cut(c[f],a,b,.012,.03) for a,b in T.C[l]['cut']]; return np.concatenate(sum([[p]+([np.zeros(int(T.GAP*SR))] if l=='d24' and i==0 else []) for i,p in enumerate(P)],[]))
    return v
v=takes(); smooth=lambda x,r=.45,ms=60:x*(lambda e:(np.maximum(e,.06*e.max())/e.max())**(-r))(np.sqrt(uniform_filter1d(x**2,int(ms/1000*SR)|1)+1e-12))        # gentle levelling: whispers stay audible on a phone
LV={'d17':-22,'d20':-20.5,'n19':-19,'d21':-21,'d22':-22,'d23':-19,'d24':-20.5,'n10':-21,'n25':-16.5,'n26':-16,'n29':-22,'o01':-20,'o02':-20,'o03':-19.5,'m01':-17,'n13':-20.5,'n15':-21,'n16':-21,'n17':-21,'n18':-19.5,'n20':-18.5,'n21':-18.5,'n22':-20.5}
car=lambda x:np.tanh((filt(filt(x,[170,6800],'band',1),95,'high',2)+.35*filt(x,[1600,3200],'band',1))*2)/2              # the car's own speakers
def ear(x): y=filt(filt(x,[330,3600],'band',2),300,'high',1); y=y+.6*filt(y,[1700,2900],'band',1); return np.tanh(y*3)/3
K,ER,FL=Z(),Z(),Z(); H=Z(); O=Z(); W=Z()
for l in A:
    x=lv(smooth(filt(v(l),70,'high',2)),LV.get(l,-20)); w=l[0]
    if w=='d': add(H,A[l],x)
    elif w=='o': add(O,A[l],x)
    elif w=='m': add(W,A[l],x)
    elif w=='r' or A[l]<T.EAR: add(K,A[l],car(x))
    elif T.OPEN<A[l]<T.PICK: add(FL,A[l],ear(x))
    else: add(ER,A[l],ear(x))
ln=filt(np.random.default_rng(3).normal(size=n),[300,3400],'band',1); ln/=rms(ln)                                     # the line itself: very soft hiss of an open call
K+=car(ln)*env([(0,-54),(T.EAR-.3,-54),(T.EAR-.28,-90),(T.DUR,-90)]); ER+=ear(ln)*env([(0,-90),(T.EAR,-90),(T.EAR+.02,-52),(T.OPEN,-52),(T.OPEN+.05,-90),(T.PICK,-90),(T.PICK+.05,-52),(T.DEAD,-52),(T.DEAD+.004,-90),(T.DUR,-90)])
ky=nm(S_['keys'])
for t0,a_,b_,g in ((E['d02']+.35,.3,1.8,-27),(E['n03']+1.6,2.0,3.5,-29),(E['d03']-1.4,4.0,5.6,-28),(A['n07']-1.1,.3,1.6,-27),(E['n09']+1.0,2.0,4.0,-32),(E['n12']+.05,4.0,4.0+T.TYPE_END-E['n12']-.05,-24)): add(K,t0,car(cut(ky,a_,b_,.02,.012)),db(g+14))
at('pick',T.EAR-.42,G('jacket',.0,.7,.05,.2),-33,60,-20)
for az in (-32,32): place('car',K*.72,az,-18,.55)
def in_ear(x): bus('ear')[:,1]+=x; bus('ear')[:,0]+=.17*filt(np.r_[np.zeros(30),x[:-30]],1500,'low',1)                 # pressed to your right ear
in_ear(ER); place('floor',filt(FL,2600,'low',1)*db(-5),35,-65,.9)
bus('me')[:]+=(body(H+.35*filt(H,260,'low',1),.0))[:,None]*.92; place('me',H*.30,0,-10,.8)                             # your own voice: in the middle of your head
o=O+.75*filt(O,240,'low',2); bus('other')[:]+=o[:,None]*.80; place('other',o*.45,-14,-6,.5)                            # he is where you were
g1=filt(W,1050,'low',1)+.10*W; place('man',g1*1.5,np.interp(t,[A['m01'],E['m01']],[4,7]),2,.45)                        # through the windshield
# ---------- rain and the car ----------
def bed(k,a): x=bedcut(load(k,False),a); return x/rms(x)
calm=env([(0,0),(E['n18'],0),(E['n18']+1.2,-2),(E['d20'],-3),(E['n22'],-4),(T.BREATH-.4,-8),(T.BREATH+2,-8),(T.WIPE2,-3),(T.SEEN,0),(T.CLICK-.6,-3),(T.CLICK-.1,-10),(T.CLICK+.7,-9),(T.RUN,-2),(T.DUR,0)])
ins=env([(0,0),(T.OPEN,0),(T.OPEN+.25,-2),(T.SHUT-.03,-2),(T.SHUT+.02,0),(T.BLACK,0),(T.BLACK+.02,-90),(T.BLACK+.25,-90),(T.DUR,-14)]); bus('rain')[:]+=((bed('roof',3)*db(-40)+filt(bed('drips',6),5200,'low',1)*db(-43))*(calm*ins)[:,None])
out=env([(0,-90),(T.OPEN-.02,-90),(T.OPEN+.22,-27),(T.SHUT-.25,-28),(T.SHUT+.02,-90),(T.DUR,-90)]); r=bed('rain',8)+.5*bed('coat',5); bus('outside')[:]+=r*out[:,None]*np.array([1.,.62])
HZ=.706; hz=S_['hazard']; tk=[cut(hz,a,a+.12,.002,.05) for a in (0,1.41,2.82,4.23)]; tf=[cut(hz,a,a+.11,.002,.05) for a in (.325,1.035,1.735,2.445)]; h=Z()
for i in range(int(T.ROLL/HZ)): q=np.interp(i*HZ,[0,2,A['n18'],E['n18'],A['d17'],T.CLICK,T.SHUT,T.BUCKLE,T.DEAD],[-7,-10,-12,-7,-9,-9,-10,-8,-9]); add(h,i*HZ,nm(tk[i%4]),db(q-19)); add(h,i*HZ+.33,nm(tf[i%4]),db(q-22))
place('hazard',h,6,-28,.5)
at('jacket',T.REACH,G('jacket',.0,1.05,.05,.15),-29,135,-25); at('jacket',T.REACH+1.0,G('jacket',1.5,2.6,.05,.25),-31,150,-25)
for i,(az,g) in enumerate(((-65,-19),(65,-20),(-135,-21),(135,-22))): at('lock',T.LOCK-.05+.006*i,G('lock',.98,1.45,.004,.1),g,az,-15,.5)
at('relay',T.LIGHTS-.02,G('ignition',.80,.95,.003,.04),-25,10,-20,.5)
def wipe(t0,g): a=Z(); add(a,t0-.10,G('wipe',.05,1.85,.01,.08),db(g+20)); place('wiper',a,np.interp(t,[t0,t0+.8,t0+1.6],[-32,36,-32]),12,.4)
wipe(T.WIPE1,-24); wipe(T.WIPE2,-19)
at('foot',T.WIPE2-1.9,G('run',.29,.55,.01,.1),-43,10,-8,.3,900); at('foot',T.WIPE2-1.1,G('run',.67,.90,.01,.1),-40,8,-8,.3,900)      # two steps in front of the car, if you listen for them
# ---------- behind you ----------
at('behind',E['d07']+.12,slow(G('seat',2.45,3.3,.15,.3),.8),-47,-150,0,.3,2200)                                          # nobody notices this one the first time
at('behind',A['n19']-.9,slow(G('seat',6.6,7.3,.2,.3),.8),-45,-145,0,.3,2600)
x=slow(G('nose',2.0,3.02,.10,.22),.72); at('breath',T.BREATH,x+.5*filt(x,300,'low',2),-25.5,-152,8,.10)
at('click',T.CLICK-.012,nm(cut(S_['unbuckle'],.0,.20,.001,.06)),-17.5,-150,-18,.30); at('click',T.CLICK+.10,G('unbuckle',1.36,1.78,.02,.1),-29,-140,0,.35); at('behind',T.CLICK+1.0,G('seat',2.45,3.6,.1,.3),-34,-150,0,.35)
# ---------- he runs ----------
at('run',T.RUN,nm(cut(S_['unbuckle'],.0,.20,.001,.06)),-25,50,-50,.3); at('run',T.OPEN-.06,G('dooropen',.03,.6,.004,.08),-19,-75,-10,.5); at('run',T.OPEN+.10,G('drop',.37,.75,.003,.08),-20,30,-70,.7); at('run',T.OPEN-.2,G('jacket',.0,1.0,.02,.2),-24,-30,-10,.3)
a=Z(); x=G('run',7.4,12.9,.03,.8); add(a,T.OPEN+.45,x*np.interp(np.arange(len(x))/SR,[0,1,3,5.5],[1,.62,.22,.05]),db(1)); a=.35*a+.65*filt(a,1800,'low',1); place('run',a,np.interp(t,[T.OPEN,T.OPEN+1.5,T.OPEN+5],[-80,-40,-10]),-5,.05)
a=Z(); x=filt(cut(S_['chime'],.66,1.06,.004,.22),2300,'low',1); [add(a,T.OPEN+.45+1.02*i,lv(x,-30)) for i in range(int((T.SHUT-T.OPEN-.8)/1.02)+1)]; place('chime',a,-8,-20,.6)          # ding ... ding ... ding
# ---------- he sits down where you sat ----------
a=Z(); add(a,T.SIT,slow(G('seat',2.45,3.6,.1,.2),.85),db(-9)); add(a,T.SIT+.75,G('sit',.05,1.6,.03,.3),db(-5)); place('him',a,np.interp(t,[T.SIT,T.SIT+.9,T.SIT+1.6],[-150,-95,-20]),np.interp(t,[T.SIT,T.SIT+1.6],[0,-35]),.45)
at('him',T.SHUT-.88,G('doorclose',.0,1.38,.05,.1),-15,-78,-8,.6); at('him',T.PICK-.25,G('jacket',.0,.75,.05,.2),-30,30,-50,.4); at('him',T.PICK,G('drop',.39,.55,.002,.05),-33,40,-55,.5)
at('him',T.BUCKLE-.55,G('beltpull',.14,.62,.05,.05),-30,-40,-15,.4); at('him',T.BUCKLE-.03,nm(cut(S_['buckle'],.09,.45,.001,.08)),-22,42,-45,.5)
x=slow(G('nose',2.0,3.02,.10,.22),.72); at('him',E['o02']+.15,x,-34,-10,-10,.1)
u=Z(); hu=S_['hangup']; add(u,T.DEAD+.10,lv(cut(hu,.19,.54,.004,.01),-31)); add(u,T.DEAD+.10+.51,lv(cut(hu,.70,1.05,.004,.01),-31)); in_ear(ear(u))
p=load('pull',False); eng=np.zeros((n,2)); L1=T.ROLL-T.START+.6; x=cut(p,.45,.45+L1,.01,.6); add(eng,T.START,x/rms(x),1.); x=cut(p,7.6,7.6+T.BLACK-T.ROLL+.3,.5,.01); add(eng,T.ROLL,x/rms(x),db(5))
bus('engine')[:]+=filt(eng,1500,'low',1)*env([(0,-27),(A['r01']-.2,-27),(A['r01'],-31),(T.ROLL-.2,-31),(T.ROLL+.3,-26),(T.BLACK-.2,-19),(T.BLACK,-19),(T.BLACK+.006,-90),(T.DUR,-90)])[:,None]
# ---------- your body, only after you have seen the man ----------
def br(t0,a_,b_,g,sp=1.): bus('fear')[:]+=0; a=Z(); add(a,t0,slow(G('scared',a_,b_,.06,.12),sp),db(g+20)); place('fear',a,0,-25,.1)
br(E['m01']-.55,1.7,3.0,-31); br(E['n24']-.9,3.6,4.3,-34); br(E['d24']+.12,5.3,5.95,-32); br(T.CLICK+.35,8.0,9.6,-29); br(E['n25']-2.0,9.8,11.0,-28)
hh=Z(); x=T.SEEN+.12; th=lambda L,f:np.sin(2*np.pi*f*np.arange(int(L*SR))/SR*(1-.25*np.arange(int(L*SR))/SR/L))*np.exp(-np.arange(int(L*SR))/SR/(L*.27))*shape(int(L*SR),.006,.03)
while x<T.OPEN: f=np.interp(x,[T.SEEN,T.SEEN+1.5,A['d24'],E['d24'],T.CLICK+.1,T.RUN],[.7,.55,.30,.35,.95,.95]); add(hh,x,th(.20,54),db(-21+10*f)); add(hh,x+.19-.03*f,th(.17,64),db(-25+10*f)); x+=60/(80+60*f)
bus('heart')[:]+=body(filt(hh,700,'low',2),1.2)[:,None]
# ---------- almost no music: a weight that is switched off whenever you should listen ----------
d=load('drone',False); d=bedcut(d,3); d=d/rms(d); bus('weight')[:]+=filt(d,420,'low',2)*env([(0,-70),(T.LIGHTS,-70),(T.LAMP+2,-52),(A['n13'],-48),(E['n18'],-44),(E['n18']+1.5,-39),(A['n21'],-40),(A['d20'],-35),(E['n22'],-33),(T.BREATH-.5,-32),(T.BREATH-.45,-90),(T.BREATH+2.2,-90),(A['n23']+1,-46),(T.WIPE2,-38),(T.SEEN,-31),(E['d24'],-36),(T.CLICK-.7,-30),(T.CLICK-.65,-90),(T.CLICK+.9,-90),(T.RUN,-32),(T.OPEN,-90),(T.BUCKLE+1,-90),(A['n28'],-50),(A['o02']-.5,-36),(A['o02']-.45,-90),(T.ROLL,-90),(T.BLACK,-28),(T.BLACK+.01,-90),(T.DUR,-90)])[:,None]
q=np.arange(int(.9*SR))/SR; hit=np.sin(2*np.pi*(44*q+9*(1-np.exp(-q/.05))))*np.exp(-q/.22)*np.minimum(1,q/.004); add(bus('weight'),T.SEEN,body(hit,1.6)[:,None]*db(-8))
G_=dict(car=0,ear=0,me=0,other=1,man=2,rain=0,outside=0,hazard=0); mix=0
for k in BUS: BUS[k]*=db(G_.get(k,0)); mix=mix+BUS[k]
mix=filt(mix,30,'high',2); mix[-int(.05*SR):]*=np.linspace(1,0,int(.05*SR))[:,None]; g=1.
for _ in range(7): y=limit(mix*g,db(CEIL)); l_=loudness(y); g*=db(min(-16-l_,6))
wavfile.write(OUT_,SR,(np.clip(y,-1,1)*32767).astype('<i2')); print('LUFS',round(loudness(y),2),'peak',round(20*np.log10(np.abs(y).max()),2),'gain',round(20*np.log10(g),1)); np.savez_compressed(OUT_[:-4]+'_bus.npz',**{k:np.array([20*np.log10(rms(BUS[k][int(i*.25*SR):int((i+1)*.25*SR)]*g)+1e-6) for i in range(int(T.DUR*4))],np.float32) for k in BUS},all=np.array([[20*np.log10(rms(y[int(i*.25*SR):int((i+1)*.25*SR),c])+1e-6) for i in range(int(T.DUR*4))] for c in (0,1)],np.float32))
