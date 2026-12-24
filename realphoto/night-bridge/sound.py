"""3D (binaural) soundtrack for the bridge, timed by bmotion.py. python sound.py SFXDIR VOXDIR KEMAR.npz OUT.wav [STEMDIR]"""
import sys,os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import bmotion as M
M.AT={l[0]:l[2] for l in M.LINES}; src=open(os.environ.get('A3',os.path.join(HERE,'../../blender/vacuum-3am/audio3d.py'))).read()
exec(src[src.index('import os, subprocess'):src.index('Q = np.arange(0')].replace('import motion as M','pass'))                                   # same tools, same measured ears
OUT=sys.argv[4]; STEM=sys.argv[5] if len(sys.argv)>5 else None; Q=np.arange(0,M.DUR+.01,.01); up=lambda a:np.interp(t,Q,a); YW,PT=np.array([M.look(q)[:2] for q in Q]).T; EY=np.array([M.eye(q) for q in Q])
def head(az_right,el):                                                     # fixed direction in the world -> direction for the ears (phone turns, the world stays)
    return up(-(np.asarray(az_right)-YW)*1.),up(np.asarray(el)-.6*(PT+3))
def near(p):
    """a point (or path at 100 Hz) in the close-up scene"""
    p=np.broadcast_to(np.asarray(p,float),EY.shape); d=p-EY; a,e=head(np.degrees(np.arctan2(d[:,0],-d[:,2])),np.degrees(np.arctan2(d[:,1],np.hypot(d[:,0],d[:,2])))); return a,e,up(np.linalg.norm(d,axis=1))
def far(x,y,d): return head(np.degrees(np.arctan2(x-700,1539.))*np.ones(len(Q)),np.degrees(np.arctan2(500-y,1539.))*np.ones(len(Q))+3)
def outside(seed=4):
    """open snow: hardly any room, one soft answer from the bridge, a short dark tail"""
    r=np.random.default_rng(seed); k=int(1.3*SR); q=np.arange(k)/SR; ir=np.zeros((k,2))
    for d,g,p in ((.011,.22,.2),(.019,.16,-.3),(.034,.12,.5),(.092,.16,-.5),(.141,.10,.6),(.215,.07,-.2)): i=int(d*SR); ir[i]+=g*np.array([1-p,1+p])
    ir=filt(ir,3800,'low',1); tl=filt(r.normal(size=(k,2)),[180,2400],'band',1)*np.exp(-q*6.9/1.15)[:,None]*np.minimum(1,q/.03)[:,None]; tl/=np.sqrt((tl**2).sum(0)); return ir+.34*tl
IR=outside(); BUS={}
def bus(k): return BUS.setdefault(k,np.zeros((n,2)))
def place(k,x,where_,wet=.2,dist=False):
    """x: mono signal over the whole length"""
    a,e=where_[:2]; x=x[:n]; x=x/np.maximum(where_[2],.62) if dist else x; y=ears(x,a,e)[:n]; w=fftconvolve(x[:,None]*np.ones(2),IR,axes=0)[:n]; bus(k)[:]+=y+wet*w
Z=lambda:np.zeros(n); nm=lambda x:x/(np.abs(x).max()+1e-9); lv=lambda x,d=-20:x*db(d)/(rms(x[np.abs(x)>.02*np.abs(x).max()])+1e-9)
def slow(x,k): return np.interp(np.arange(int(len(x)/k))*k,np.arange(len(x)),x)                             # k<1: deeper and longer
S_={k:load(k) for k in ('growl','snarl','whimper','dogpant','leash','clip','steps','bark','switch','buzz','rope','heart','breath','gasp','boom','drone1','drone2','bowed','riser','sting','suck','jacket')}
one=np.ones(len(Q)); T1=t
# ---- air ----
w=bedcut(load('wind',False),3); w/=rms(w); fo=bedcut(load('forest',False),20); fo/=rms(fo)
gust=1+.25*np.sin(T1*.7)+.18*np.sin(T1*1.9+1); hush=[(0,-33),(2.4,-33),(6,-31),(9.3,-30),(12.70,-28.5),(12.95,-46),(14.9,-47),(15.2,-34),(17,-36),(22,-37),(25,-35),(29.9,-31),(30.28,-30),(30.32,-90),(30.9,-52),(31.5,-43),(34.2,-43)]
bus('air')[:]+=w*(env(hush)*gust)[:,None]+fo*(env([(a,b-5) for a,b in hush]))[:,None]
# ---- lamps ----
sw=nm(S_['switch'][int(.10*SR):int(.62*SR)]); sw2=nm(S_['switch'][int(1.47*SR):int(2.1*SR)]); bz=S_['buzz']; hum=cut(bz,1.2,11,.3,.3); hum/=rms(hum); bm=nm(S_['boom'])
for at,(x,y,d),g,lp in ((M.FAR,(662,535,62),-24,1500),(M.LEFT,(555,500,38),-18,2400),(M.MID,(860,432,24),-9,4200),(M.DARK,(860,275,12),-3,12000)):
    a=Z(); add(a,at,filt(slow(sw,.62 if at==M.DARK else .75),lp,'low',2),db(g)); add(a,at+.05,filt(slow(sw2,.7),lp,'low',2),db(g-2)); place('lamps',a,far(x,y,d),.9 if at<M.MID else .55); add(bus('lamps'),at+.01,(filt(bm,150 if at<M.MID else 300,'low',2)*np.exp(-np.arange(len(bm))/SR/(.55 if at<M.MID else .20))*db(g-1+(6 if at<M.MID else 1)))[:,None]*np.ones(2))
h=Z(); reps=int(np.ceil(M.DARK/9))+1
for i in range(reps): add(h,i*9.0,hum[:int(9.3*SR)]*db(-45))
h*=np.interp(T1,[0,M.MID,M.DARK-.02,M.DARK+.01],[.7,1,1.25,0]); place('lamps',h,far(860,275,12),.15)
fl=cut(bz,11.3,12.0,.004,.03); fl=nm(fl)
for at,g,p in ((M.SEEN1-.16,-25,(860,432,24)),(9.62,-24,(860,432,24)),(9.80,-22,(860,275,12)),(M.CLOSE1-.17,-14,(860,275,12)),(11.30,-19,(860,275,12)),(11.52,-18,(860,275,12)),(M.CLOSE2-.15,-12,(860,275,12)),(12.40,-15,(860,275,12))): a=Z(); add(a,at,fl[:int(.19*SR)]*shape(int(.19*SR),.003,.05),db(g)); place('lamps',a,far(*p),.35)
# ---- snow under boots: single steps picked from a walk ----
st=S_['steps']; e=uniform_filter1d(st**2,int(.05*SR))**.5; pk,_=find_peaks(e[:int(22*SR)],distance=int(.42*SR),height=.35*np.percentile(e,97)); ST=[lv(cut(st,p/SR-.16,p/SR+.30,.03,.12)) for p in pk if p>.2*SR]
low=(0*one-0,-62*one)
for i,(at,g) in enumerate([(.95,-14),(6.95,-13),(7.35,-16)]+[(s,-3 if s<20 else -8) for s in M.STEPS]+[(10.42,-9),(12.02,-9)]): a=Z(); add(a,at,ST[(i*3)%len(ST)],db(g)); place('feet',a,(up(np.full(len(Q),22.*(-1)**i)),up(-62*one)),.08)
jk=S_['jacket']; [add(bus('feet'),at,(lv(cut(jk,b,b+.8,.05,.3))*db(g))[:,None]*np.array([1.,.8])) for at,b,g in ((10.15,6.0,-14),(15.30,14.2,-6),(15.8,11.8,-9),(25.2,6.2,-15),(28.0,12.0,-14),(30.0,14.2,-9))]
# ---- his own dog, low on the left ----
DG=(up(52*one+0*YW),up(-42*one)); gr=S_['growl']; a=Z()
for at,b,L,g in ((6.80,24.6,2.2,-13),(8.75,37.2,1.9,-10),(10.25,58.0,2.55,-6)): s=cut(gr,b,b+L,.25,.18); add(a,at,lv(s),db(g))
a*=np.interp(T1,[M.DARK-.05,M.DARK+.12],[1,0]); place('dog',a,DG,.12); wh=S_['whimper']; a=Z(); add(a,13.30,lv(cut(wh,.35,1.75,.05,.1)),db(-9)); add(a,17.0,lv(cut(wh,2.0,3.6,.1,.2)),db(-19)); add(a,26.75,lv(cut(wh,2.0,3.6,.1,.2)),db(-13)); add(a,28.75,lv(cut(wh,.6,1.75,.06,.1)),db(-10)); place('dog',a,DG,.15)
le=S_['leash']; a=Z(); [add(a,at,nm(cut(le,b,b+L,.02,.15)),db(g)) for at,b,L,g in ((1.35,.5,1.,-21),(6.62,2.0,.9,-17),(8.70,13.0,.9,-16),(10.12,9.5,.8,-14),(13.1,6.0,.8,-18),(15.4,9.5,.9,-13),(26.9,2.0,.9,-19))]; place('dog',a,DG,.1)
# ---- his body: only after he has seen who is there ----
hb=S_['heart']; p0=int(SR+np.argmax(np.abs(hb[SR:int(1.4*SR)]))); b1=nm(cut(hb,p0/SR-.06,p0/SR+.12,.01,.05)); hh=Z()
def beats(a,b,r0,r1,g0,g1):
    x=a
    while x<b: k=(x-a)/(b-a); g=db(g0+(g1-g0)*k); add(hh,x,b1,g); add(hh,x+.17,slow(b1,.92),g*.62); x+=60/(r0+(r1-r0)*k)
beats(M.CLOSE1+.18,M.DARK+.05,112,138,-13,-7); beats(13.15,15.05,104,96,-15,-11); beats(15.45,18.6,152,120,-5,-13); beats(18.7,21.0,112,96,-14,-28); beats(26.1,30.2,104,164,-17,-4); hh=body(filt(hh,900,'low',2),1.); bus('heart')[:]+=hh[:,None]
br=S_['breath']; IN=[(0.12,.92),(1.70,2.60)]; pn=[lv(cut(br,a,b,.05,.12)) for a,b in ((.15,.90),(1.75,2.25),(3.95,5.0))]; bb=Z(); x=M.CLOSE1+.42; i=0
def pant(a,b,p0_,p1_,g0,g1):
    x=a; i=0
    while x<b: k=(x-a)/(b-a); add(bb,x,pn[[0,1][i%2]],db(g0+(g1-g0)*k)); x+=p0_+(p1_-p0_)*k; i+=1
pant(M.CLOSE1+.45,M.DARK-.2,.62,.46,-17,-12); add(bb,14.35,slow(pn[0],.9),db(-20)); pant(16.0,17.5,.44,.62,-10,-16); pant(25.95,30.0,.70,.40,-20,-9); ga=nm(S_['gasp']); add(bb,M.CLOSE1+.10,ga,db(-12)); add(bb,M.TORCH+.07,ga[:int(.26*SR)]*shape(int(.26*SR),.004,.06),db(-7)); add(bb,26.45,ga,db(-19)); place('breath',bb,(up(0*one),up(-35*one)),.04)
# ---- the stranger's dog: nobody there, but it is big ----
sn=S_['snarl']; path=np.array([[0,.55,.95+float(np.interp(q,[25,27,30.0,30.3],[0,.12,1.15,1.7]))] for q in Q]); PD=near(path); a=Z()
for at,b,L,g,k in ((25.35,1.2,1.9,-6,.70),(27.0,4.2,1.7,-11,.68),(28.7,8.6,1.2,-6,.70),(29.62,17.2,.62,-1,.74)): add(a,at,lv(slow(cut(sn,b,b+L,.25,.12),k)),db(g))
bk=nm(slow(S_['bark'][int(.08*SR):int(.34*SR)],.66)); add(a,M.SNAP-.04,bk,db(-3)); a=body(a,.8); a*=T1<M.CUT; place('beast',a,PD,.14,True)
pw_=Z(); [add(pw_,tp-.02,lv(slow(ST[(5+i*2)%len(ST)],.82)),db(-7+i*.9)) for i,tp in enumerate(M.PRINTS)]; [add(pw_,tp,filt(bm[:int(.35*SR)],140,'low',2)*shape(int(.35*SR),.002,.2),db(-9+i)) for i,tp in enumerate(M.PRINTS)]; place('beast',body(pw_,.6),PD,.1,True)
tg=Z(); [add(tg,tp+.05,nm(cut(le,b,b+.45,.01,.15)),db(-15)) for tp,b in zip([24.95,26.10]+M.PRINTS,[2.1,9.6,13.1,.6,2.1,9.6,13.1,6.1,2.1])]; rp=S_['rope']; add(tg,25.1,lv(cut(rp,6.6,11.8,.5,.3)),db(-24)); tg*=T1<M.CUT; place('beast',tg,PD,.1,True)
dp=Z(); add(dp,30.95,lv(slow(cut(S_['dogpant'],15.4,18.0,.25,.5),.72)),db(-15)); place('after',dp,(up(-18*one-0),up(-25*one)),.12)
a=Z(); [add(a,at,ST[i],db(g)) for i,(at,g) in enumerate(((32.75,-13),(33.38,-17),(33.98,-21)))]; [add(a,at,nm(cut(le,b,b+.6,.02,.2)),db(-22)) for at,b in ((32.8,2.0),(33.4,9.5))]; place('after',a,(up(-np.interp(Q,[32.5,34.2],[25,70])),up(-40*one)),.35)
# ---- the phone light ----
ck=nm(S_['clip']); add(bus('hit'),M.TORCH-.115,(filt(ck,1500,'high',1)*db(-15))[:,None]*np.ones(2)); sg=load('sting',False); hit=2.52; s=cut(sg,hit-.06,hit+3.2,.02,1.9); add(bus('hit'),M.TORCH+.02,s/np.abs(s).max()*db(-4.5)); add(bus('hit'),M.TORCH+.03,(body(bm,1.)*db(-5))[:,None]*np.ones(2)); su=nm(S_['suck']); k=int(np.argmax(np.abs(su))); s=cut(su,max(0,k/SR-.75),k/SR,.5,.004); add(bus('hit'),M.TORCH-len(s)/SR-.02,(s*db(-21))[:,None]*np.ones(2))
# ---- music that follows the fear ----
FR=np.array([M.fear(q) for q in Q]); fe=up(FR); norm2=lambda x:x/rms(x); d1=norm2(bedcut(load('drone1',False),2)); d2=norm2(bedcut(load('drone2',False),4)); gate=np.interp(T1,[M.DARK-.03,M.DARK+.05,M.TORCH-.02,M.TORCH+.05,20.3,21.0,24.45,25.1,M.CUT-.005,M.CUT],[1,0,0,1,1,0,0,1,1,0])
bus('music')[:]+=body1(d1)*(db(-39+17*fe)*gate)[:,None] if 'body1' in globals() else d1*(db(-39+17*fe)*gate)[:,None]; bus('music')[:]+=d2*(db(-46+24*fe)*gate*np.interp(T1,[0,9,12,15,18,25,27],[.2,.4,1,1,.6,.8,1.2]))[:,None]
bo=load('bowed',False); bo/=np.abs(bo).max(); [add(bus('music'),at,cut(bo,b,b+L,.8,.9),db(g)) for at,b,L,g in ((5.7,.6,4.2,-20),(9.7,1.5,3.05,-15),(24.55,1.0,3.6,-17))]; ri=load('riser',False); ri/=np.abs(ri).max(); s=cut(ri,0,2.6,.05,.01); add(bus('music'),M.DARK-2.6,s,db(-13)); s=cut(ri,0,3.1,.05,.01); add(bus('music'),M.CUT-3.1,s,db(-10)); add(bus('music'),24.78,(filt(body(bm,1.),400,'low',2)*db(-13))[:,None]*np.ones(2))
bus('music')[int(M.CUT*SR):]=0; bus('music')[int(M.DARK*SR)+int(.05*SR):int((M.TORCH-.02)*SR)]*=0
# ---- voices ----
VO={}; sp=np.zeros(n)
for k,wh_,at,L,_ in M.LINES:
    r,x=wavfile.read(f'{VOX}/{k}.wav'); x=x/32768; a=Z(); add(a,at-.03,x,db(dict(a1=0,a2=0,a3=-1,a4=5.5,a5=1.,s1=1.,s2=2.,s3=2.)[k])); i=int(at*SR); sp[i:i+len(x)]=1
    if wh_=='man': y=ears(a,up(0*one),up(-20*one))[:n]*.6+a[:,None]*.5; bus('voice')[:]+=y+.05*fftconvolve(a[:,None]*np.ones(2),IR,axes=0)[:n]
    elif k=='s3': place('voice',a,(up(-24*one),up(4*one)),.10)
    else: q=near([0,1.60,.12]); y=ears(a,q[0]*1.6-7,q[1])[:n]; bus('voice')[:]+=y+.16*fftconvolve(a[:,None]*np.ones(2),IR,axes=0)[:n]
duck=1-uniform_filter1d(sp,int(.16*SR)); D_=lambda d:db(-d*(1-duck))[:,None]
G_=dict(air=0,lamps=3,feet=5,dog=8,heart=2.5,breath=7,beast=8,hit=1.5,music=2,after=6,voice=6.5); DK=dict(air=3,lamps=0,feet=3,dog=5,heart=5,breath=7,beast=3,hit=3.5,music=5.5,after=2,voice=0)
for k in BUS: BUS[k]*=db(G_[k])*D_(DK[k])
BUS['beast']=limit(BUS['beast'],db(-3.5)); ct=np.interp(T1,[M.CUT-.004,M.CUT+.004],[1,0])[:,None]
for k in BUS:
    if k not in('after','air','voice'): BUS[k]*=ct
BUS['heart']*=np.interp(T1,[26.9,27.2],[1,.72])[:,None]; BUS['music']*=np.interp(T1,[26.9,27.2],[1,.80])[:,None]; BUS['hit']*=np.interp(T1,[15.36,15.42,15.95,16.2],[1,.62,.62,1])[:,None]
mix=sum(BUS.values()); mix=filt(mix,28,'high',2); fd=np.ones(n); fd[-int(.35*SR):]=np.linspace(1,0,int(.35*SR)); mix*=fd[:,None]
g=1.
for _ in range(7): y=limit(mix*g,db(CEIL)); l=loudness(y); g*=db(LUFS-l)
wavfile.write(OUT,SR,(np.clip(y,-1,1)*32767).astype('<i2')); print('LUFS',round(loudness(y),2),'peak',round(20*np.log10(np.abs(y).max()),2),'limiter up to',round(-20*np.log10((np.abs(y).max(1)+1e-6)/(np.abs(mix*g).max(1)+1e-6)).min(),1),'gain',round(20*np.log10(g),1))
gr_=-20*np.log10((np.abs(y).max(1)+1e-6)/(np.abs(mix*g).max(1)+1e-6)); print('limiter by half second',{round(i/2,1):round(float(gr_[int(i/2*SR):int((i+1)/2*SR)].max()),1) for i in range(int(M.DUR*2)) if gr_[int(i/2*SR):int((i+1)/2*SR)].max()>4})
for k,_,at,L,_c in M.LINES:
    s=slice(int(at*SR),int((at+L)*SR)); v=BUS['voice'][s]; o=mix[s]-v; f=lambda z:filt(z,[300,4000],'band'); print(k,'voice over the rest',round(20*np.log10(rms(f(v))/rms(f(o))),1),'dB')
for a_,b_,nme in ((0,2.4,'quiet start'),(10.1,12.7,'closer'),(13,15,'dark'),(15.2,16.2,'light on'),(20.6,23.5,'relief'),(27,30.2,'paws'),(30.35,30.9,'cut')): print(nme.ljust(12),round(20*np.log10(rms(y[int(a_*SR):int(b_*SR)])),1),{k:round(20*np.log10(rms(BUS[k][int(a_*SR):int(b_*SR)]*g))) for k in BUS})
if STEM:
    os.makedirs(STEM,exist_ok=True)
    for k in BUS: wavfile.write(f'{STEM}/{k}.wav',SR,(np.clip(BUS[k]*g,-1,1)*32767).astype('<i2'))
