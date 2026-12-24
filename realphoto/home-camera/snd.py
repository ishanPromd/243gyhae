"""3D sound: you lie in bed, the phone is in front of your face. python snd.py SFXDIR KEMAR.npz OUT.wav"""
import sys,os,types,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import tl as T; SFX_,KEM_,OUT_=sys.argv[1:4]
M=types.SimpleNamespace(DUR=T.DUR,AT={}); src=open(os.environ.get('A3',os.path.join(HERE,'../../blender/vacuum-3am/audio3d.py'))).read(); sys.argv=['x',SFX_,'-',KEM_]; exec(src[src.index('import os, subprocess'):src.index('Q = np.arange(0')].replace('import motion as M','pass')); OUT=OUT_
Z=lambda:np.zeros(n); nm=lambda x:x/(np.abs(x).max()+1e-9); lv=lambda x,d=-20:x*db(d)/(rms(x[np.abs(x)>.02*np.abs(x).max()])+1e-9); slow=lambda x,k:np.interp(np.arange(int(len(x)/k))*k,np.arange(len(x)),x)
def bedroom():                                                             # a small carpeted room, felt more than heard
    r=np.random.default_rng(8); k=int(.55*SR); q=np.arange(k)/SR; ir=np.zeros((k,2))
    for d,g,p in ((.0041,.34,.3),(.0068,.28,-.4),(.0113,.22,.5),(.0157,.18,-.2),(.0229,.12,.6),(.031,.08,-.6)): ir[int(d*SR)]+=g*np.array([1-p,1+p])
    ir=filt(ir,5200,'low',1); tl=filt(r.normal(size=(k,2)),[150,4200],'band',1)*np.exp(-q*6.9/.38)[:,None]*np.minimum(1,q/.012)[:,None]; return ir+.30*tl/np.sqrt((tl**2).sum(0))
IR=bedroom(); BUS={}; bus=lambda k:BUS.setdefault(k,np.zeros((n,2)))
def place(k,x,az,el,wet=.35): x=x[:n]; y=ears(x,-np.asarray(az,float),el)[:n]; bus(k)[:]+=y+wet*fftconvolve(x[:,None]*np.ones(2),IR,axes=0)[:n]     # az: + = right, 180 = behind
S_={k:load(k) for k in ('breath','clock','door','floor','fridge','handle','knock','leather','night','nose','scared','sheet','stairs','vib')}; G=lambda k,a,b,fi=.03,fo=.08,d=-20:lv(cut(S_[k],a,b,fi,fo),d)
# the real room around you
w=bedcut(load('night',False),12); w/=rms(w); bus('room')[:]+=w*env([(0,-46),(12.6,-46),(14,-49),(22.7,-50),(23,-54),(26,-56),(28.4,-52),(33.8,-50),(T.BLACK,-90),(T.BLACK+.3,-90),(T.BLACK+.5,-57),(T.CARD-.05,-57),(T.CARD,-90),(T.DUR,-90)])[:,None]
for at,g in ((T.BUZZ1,0),(T.BUZZ2,0),(T.BUZZ3,2.5)):                       # the phone buzzes in your hand and in the mattress
    a=Z(); x=nm(cut(S_['vib'],.57,1.06,.004,.05)); add(a,at,x,db(-13+g)); lo=np.sin(2*np.pi*np.cumsum(np.full(len(x),158.))/SR)*np.convolve(np.abs(x),np.ones(700)/700,'same'); add(a,at,nm(lo),db(-15+g)); place('buzz',a,0,-28,.25); add(bus('buzz'),at,(filt(nm(lo),240,'low',2)*db(-14+g))[:,None]*np.ones(2))
for at,a_,b_,g,az in ((2.25,11.5,12.5,-37,20),(4.9,8.2,8.8,-40,-30),(12.62,16.7,17.2,-27,15),(13.5,5.5,6.6,-36,-20),(17.25,8.2,8.8,-38,30),(22.9,13.0,13.9,-34,-15),(28.5,5.6,6.5,-38,20)): a=Z(); add(a,at,G('sheet',a_,b_),db(g+20)); place('cloth',a,az,-40,.1)
# him: nothing until he has seen something
def br(at,k,a_,b_,g,sp=1.): x=slow(G(k,a_,b_,.05,.14),sp); a=Z(); add(a,at,x,db(g+20)); place('breath',a,0,-32,.06)
br(12.02,'scared',1.80,2.27,-17); br(12.95,'scared',4.28,5.22,-27); br(14.05,'scared',5.28,6.3,-30); br(15.1,'breath',29.05,29.7,-31); br(16.3,'scared',.2,.70,-27); br(17.2,'breath',34.0,34.7,-32); br(19.05,'scared',.2,.7,-26); br(20.6,'breath',29.05,29.7,-30); br(22.5,'scared',1.80,2.27,-18); br(23.1,'scared',7.5,8.8,-27); br(26.25,'scared',.2,.70,-22); br(27.1,'breath',37.5,38.36,-27); br(28.6,'breath',29.05,29.7,-27); br(31.15,'scared',1.80,2.27,-20)
# the phone's little loudspeaker: what the cameras hear
def speaker(x): y=filt(x,[420,4600],'band',2); y=y+.9*filt(y,[850,1250],'band',1)+.6*filt(y,[2300,3100],'band',1); return np.tanh(y*2.2)/2.2
rn=np.random.default_rng(2); hs=filt(rn.normal(size=n),[700,5000],'band',1); hs/=rms(hs); on=lambda a,b,g:env([(0,-90),(a-.012,-90),(a,g),(b,g),(b+.012,-90),(T.DUR,-90)]) if b<T.DUR-.1 else None
P=Z(); fr=bedcut(S_['fridge'],5); fr/=rms(fr); ck=bedcut(S_['clock'],3); ck=nm(ck)
for a,b,h,f,c in ((T.LIVE1,T.FREEZE1,-41,-30,-19),(T.BACK1,T.TAP2+.1,-41,-30,-19),(T.LIVE2,T.GONE2-.08,-39,-46,-32),(T.BACK2,T.OFF2,-39,-46,-32),(T.LIVE3,T.BLACK,-40,-50,-60)): P+=hs*on(a,b,h)+fr*on(a,b,f)+ck*on(a,b,c)
Pg=Z()
for at,k,a_,b_,g,sp in ((9.35,'floor',1.88,2.2,-31,.9),(10.25,'door',23.2,24.9,-29,1.),(12.25,'floor',.45,.62,-24,.9),(18.55,'stairs',2.84,3.3,-29,1.),(19.4,'stairs',4.78,4.96,-31,1.),(20.55,'stairs',7.58,8.0,-26,1.),(21.15,'stairs',9.18,9.68,-22,1.),(21.62,'stairs',10.95,11.32,-18,1.),(21.95,'leather',4.4,5.1,-18,.9),(T.KNOCK-.03,'knock',.08,.40,-2,1.),(T.KNOCK+.2,'knock',5.5,5.75,-5,1.)): add(Pg,at,slow(G(k,a_,b_,.02,.05),sp),db(g+20))
nose=lambda a_,b_,sp,g:slow(G('nose',a_,b_,.12,.25,g),sp)
for at,a_,b_,g in ((29.80,3.14,4.35,-30),(31.15,4.4,6.02,-28),(32.75,6.56,7.75,-26)): add(Pg,at,nose(a_,b_,.86,g),1.)      # somebody breathes next to the bedroom camera
add(Pg,31.2,slow(G('leather',.2,1.6,.2,.3),.85),db(-30+20))
gate=Z(); [np.maximum(gate,((t>=a)&(t<b))*1.,out=gate) for a,b in ((T.LIVE1,T.FREEZE1),(T.BACK1,T.TAP2+.1),(T.LIVE2,T.GONE2-.08),(T.BACK2,T.OFF2),(T.LIVE3,T.BLACK))]; gate=uniform_filter1d(gate,97); place('phone',speaker((P+Pg)*gate),0,-24,.16)
# the house itself, in 3D: he is on his way
def house(at,k,a_,b_,g,az,el,lp,sp=1.,wet=.6): a=Z(); x=slow(G(k,a_,b_,.02,.10),sp); add(a,at,filt(x,lp,'low',2),db(g+20)); add(a,at,filt(x,170,'low',2),db(g+21)); place('house',a,-az,el,wet)       # the bedroom door and he are on your left (you look at the camera)
house(23.55,'stairs',9.18,9.68,-31,135,-15,900,.92,1.); house(24.55,'stairs',13.98,14.36,-28,125,-15,1500,.92,.9); house(25.35,'floor',1.88,2.2,-26,105,-20,2300,.85,.7); house(26.95,'handle',2.18,2.6,-29,88,-10,5200,.9,.45); house(27.55,'door',25.3,27.4,-30,84,0,6000,.95,.45); house(29.2,'floor',.93,1.12,-27,60,-25,5200,.85,.4); house(31.25,'leather',.2,1.6,-33,28,0,8000,.85,.3); house(32.62,'floor',1.88,2.2,-21,36,-25,8000,.85,.3); house(33.35,'floor',2.8,2.98,-18,62,-25,9000,.85,.25)
# heart, once he has seen the hand and the head
hh=Z(); x=11.55; th=lambda L,f:np.sin(2*np.pi*f*np.arange(int(L*SR))/SR*(1-.25*np.arange(int(L*SR))/SR/L))*np.exp(-np.arange(int(L*SR))/SR/(L*.27))*shape(int(L*SR),.006,.03)
while x<T.BLACK-.05: f=np.interp(x,[11.5,12.5,16,18,19.5,22.6,24,26.1,28.3,30,33.8],[.2,.7,.35,.4,.6,.9,.5,.75,.8,.8,1.]); add(hh,x,th(.20,54),db(-21+11*f)); add(hh,x+.19-.03*f,th(.17,64),db(-25+11*f)); x+=60/(78+62*f)
bus('heart')[:]+=body(filt(hh,700,'low',2),1.2)[:,None]
# hardly any music: a weight that grows and is switched off with the screen
d=load('drone',False)[int(3*SR):int(3*SR)+n]; d=d/rms(d); bus('weight')[:]+=filt(d,420,'low',2)*env([(0,-60),(9.5,-52),(12.2,-40),(12.75,-38),(14.5,-46),(18,-42),(21.9,-34),(T.OFF2-.01,-30),(T.OFF2+.01,-90),(26.1,-90),(26.4,-44),(29.7,-40),(33.8,-27),(T.BLACK,-90),(T.DUR,-90)])[:,None]
q=np.arange(int(.9*SR))/SR; hit=np.sin(2*np.pi*(44*q+9*(1-np.exp(-q/.05))))*np.exp(-q/.20)*np.minimum(1,q/.004); add(bus('weight'),T.KNOCK,body(hit,1.6)[:,None]*db(-9))          # the camera is hit: you feel it more than you hear it
# black: the duvet is lifted off you, and he breathes out
a=Z(); add(a,T.BLACK+.42,slow(G('sheet',19.9,20.45,.05,.2),.62),db(-17+20)); add(a,T.BLACK+.42,slow(G('sheet',11.4,12.6,.3,.3),.8),db(-24+20)); place('black',a,np.interp(t,[34.2,35.3],[-20,-95]),np.interp(t,[34.2,35.3],[45,25]),.10)
o=Z(); x=nose(4.4,6.02,.74,-20); add(o,T.BLACK+1.02,x[:int(1.10*SR)]*shape(int(1.10*SR),.10,.12),1.); o=o+1.1*filt(o,280,'low',2); place('black',o,-104,12,.03)
for f,at,g in ((784,T.CARD+.03,-25),(1175,T.CARD+.15,-25)): q=np.arange(int(.7*SR))/SR; add(bus('ui'),at,((np.sin(2*np.pi*f*q)+.25*np.sin(4*np.pi*f*q))*np.exp(-q/.13)*np.minimum(1,q/.004)*db(g))[:,None]*np.ones(2))
G_=dict(room=0,buzz=1,cloth=2,breath=3,phone=4.5,house=5,heart=1,weight=4,black=3,ui=0); mix=0
for k in BUS: BUS[k]*=db(G_[k]); mix=mix+BUS[k]
mix=filt(mix,30,'high',2); g=1.
for _ in range(7): y=limit(mix*g,db(CEIL)); l=loudness(y); g*=db(min(-17-l,6))
wavfile.write(OUT,SR,(np.clip(y,-1,1)*32767).astype('<i2')); print('LUFS',round(loudness(y),2),'peak',round(20*np.log10(np.abs(y).max()),2),'gain',round(20*np.log10(g),1)); R_=lambda x:' '.join(f'{max(-99,round(20*np.log10(rms(x[int(a*SR):int((a+1)*SR)])+1e-9))):4d}' for a in range(0,38)); print('        '+' '.join(f'{a:4d}' for a in range(38)))
for k in BUS: print(k.ljust(7),R_(BUS[k]*g))
print('all    ',R_(y)); yb=y[int(34.9*SR):int(35.9*SR)]; pk=lambda a,b:round(20*np.log10(max(rms(y[int(q*SR):int((q+.1)*SR)]) for q in np.arange(a,b,.02))),1); print('loudest 0.1 s: buzz',pk(.6,1.3),'gasp',pk(12,12.6),'coat+knock',pk(21.9,22.75),'floor',pk(32.6,33.8),'bed cam',pk(29.8,32.5),'last breath',pk(34.8,36)); print('last breath, left minus right ear, dB',round(20*np.log10(rms(yb[:,0])/rms(yb[:,1])),1))
