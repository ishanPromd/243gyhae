"""3D sound for the walking test (no voices): every step, lamp and breath where it is. python wsound.py SFXDIR KEMAR.npz OUT.wav"""
import sys,os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import wmotion as M; SFX_,KEM_,OUT_=sys.argv[1:4]
M.AT={}; M.look3=M.look; src=open(os.environ.get('A3',os.path.join(HERE,'../../blender/vacuum-3am/audio3d.py'))).read(); sys.argv=['x',SFX_,'-',KEM_]
exec(src[src.index('import os, subprocess'):src.index('Q = np.arange(0')].replace('import motion as M','pass')); OUT=OUT_
s2=open(os.environ.get('SND',os.path.join(HERE,'sound.py'))).read(); Q=np.arange(0,M.DUR+.01,.01); up=lambda a:np.interp(t,Q,a); YW,PT=np.array([M.look(q)[:2] for q in Q]).T; PS=np.array([M.pos(q) for q in Q]); T1=t; one=np.ones(len(Q))
exec(s2[s2.index('def head(az_right'):s2.index('def near(p)')]); exec(s2[s2.index('def outside('):s2.index('S_={k:load')])
def far(x,y,d):                                                              # a thing on the photo, seen from where he has walked to
    X,Y=(x-700)/1539*d-PS[:,0],(500-y)/1539*d; z=np.maximum(d-PS[:,2],.5); return head(np.degrees(np.arctan2(X,z)),np.degrees(np.arctan2(Y,z))+3)
S_={k:load(k) for k in ('leash','clip','steps','switch','buzz','breath','gasp','boom','heart','drone1','drone2','bowed','riser','jacket','suck')}
w=bedcut(load('wind',False),3); w/=rms(w); fo=bedcut(load('forest',False),20); fo/=rms(fo); gust=1+.25*np.sin(T1*.7)+.18*np.sin(T1*1.9+1); lvl=[(0,-32),(5.5,-31),(8.5,-29),(9.12,-28),(9.35,-42),(10.40,-44),(10.45,-32),(M.END-.004,-30),(M.END+.004,-90),(M.DUR,-90)]
bus('air')[:]+=w*(env(lvl)*gust)[:,None]+fo*env([(a,b-5) for a,b in lvl])[:,None]
rn=np.random.default_rng(3); rub=filt(rn.normal(size=(n,2)),[90,420],'band',1); rub/=rms(rub); gt=up(np.array([M.gait(q) for q in Q])); bus('air')[:]+=rub*(db(-41)*(.25+gt)*(1+.5*np.sin(2*np.pi*M.CAD*T1)))[:,None]                                  # hand and sleeve on the phone
sw=nm(S_['switch'][int(.10*SR):int(.62*SR)]); s3=nm(S_['switch'][int(1.47*SR):int(2.1*SR)]); bm=nm(S_['boom']); hum=cut(S_['buzz'],1.2,11,.3,.3); hum/=rms(hum)
for at,(x,y,d),g,lp in ((M.FAR,(662,535,62),-20,1800),(M.LEFT,(555,500,38),-15,2800),(M.MID,(860,432,24),-9,4500),(M.NEAR,(483,280,12),-3,12000)):
    a=Z(); add(a,at,filt(slow(sw,.62 if at==M.NEAR else .75),lp,'low',2),db(g)); add(a,at+.05,filt(slow(s3,.7),lp,'low',2),db(g-2)); place('lamps',a,far(x,y,d),.9 if at<M.MID else .5); add(bus('lamps'),at+.01,(filt(bm,300,'low',2)*np.exp(-np.arange(len(bm))/SR/.30)*db(g+1))[:,None]*np.ones(2))
near=up(1/np.maximum(12.1-PS[:,2],1)); h=Z(); add(h,0,hum,1.); add(h,9.2,hum[:int(2.5*SR)],1.); h=h[:n]*near/near.max()*db(-33)*np.interp(T1,[0,M.NEAR-.02,M.NEAR+.01,M.BACK,M.BACK+.02,M.GONE,M.GONE+.02],[1,1.2,0,0,1.8,1.6,0]); place('lamps',h,far(483,280,12.1),.12); fl=nm(cut(S_['buzz'],11.3,12.0,.004,.03))
for at,g in ((8.47,-13),(8.85,-10),(M.BACK-.01,-6),(M.BACK+.14,-7),(M.GONE-.04,-7)): a=Z(); k=int(.20*SR); add(a,at,fl[:k]*shape(k,.003,.05),db(g)); place('lamps',a,far(483,280,12.1),.3)
st=S_['steps']; e=uniform_filter1d(st**2,int(.05*SR))**.5; pk,_=find_peaks(e[:int(22*SR)],distance=int(.42*SR),height=.35*np.percentile(e,97)); ST=[lv(cut(st,p/SR-.16,p/SR+.34,.03,.14)) for p in pk if p>.2*SR]; print(len(ST),'different steps')
for i,at in enumerate(M.STEPS): a=Z(); g=[-9,-10,-8.5,-9.5][i%4]+(5 if at>9 else 0); add(a,at-.015,ST[(i*5+2)%len(ST)],db(g)); th=filt(ST[(i*5+2)%len(ST)],180,'low',2); add(a,at-.015,th,db(g+4)); place('feet',a,(up(20.*(-1)**i*one),up(-64*one)),.07)
jk=S_['jacket']; [add(bus('feet'),at,(lv(cut(jk,b,b+.5,.08,.25))*db(g))[:,None]*np.array(p)) for i,at in enumerate(M.STEPS[:11]) for b,g,p in (((6.,11.8,14.2)[i%3],-23,(1,.7) if i%2 else (.7,1)),)]; [add(bus('feet'),at,(lv(cut(jk,b,b+.8,.03,.3))*db(g))[:,None]*np.array([1.,.8])) for at,b,g in ((6.72,6.0,-20),(9.52,14.2,-7),(M.BACK+.14,11.8,-7))]
# the other man: slow steps on the bridge, heard only once the cameraman stands still; then quick ones in the dark
for i in range(4): a=Z(); at=6.55+i*.625; (at<8.1) and add(a,at,filt(ST[(i*3+1)%len(ST)],2600,'low',2),db(-21)); place('him',a,far(690,640,20),.8)
for i,at in enumerate((9.72,9.99,10.22)): a=Z(); add(a,at,ST[(i*4+3)%len(ST)],db(-13+i*4)); place('him',a,far(760,700,12-i*1.6),.35)
br=S_['breath']; pn=[lv(cut(br,a,b,.05,.12)) for a,b in ((.15,.90),(1.75,2.25),(3.95,5.0))]; bb=Z(); [add(bb,at,pn[i%2],db(g)) for i,(at,g) in enumerate(((.55,-21),(1.65,-22),(2.7,-20),(3.8,-20),(4.75,-19),(6.05,-22),(7.0,-24),(7.75,-22),(8.3,-20)))]
ga=nm(S_['gasp']); add(bb,9.30,ga,db(-12)); [add(bb,at,pn[i%2],db(-13+i)) for i,at in enumerate((9.62,9.98))]; add(bb,M.BACK+.10,ga,db(-11)); place('breath',bb,(up(0*one),up(-35*one)),.04)
hb=S_['heart']; p0=int(SR+np.argmax(np.abs(hb[SR:int(1.4*SR)]))); b1=nm(cut(hb,p0/SR-.06,p0/SR+.12,.01,.05)); hh=Z(); x=6.9
while x<M.END: k=(x-6.9)/4; add(hh,x,b1,db(-17+12*k)); add(hh,x+.17,slow(b1,.92),db(-21+12*k)); x+=60/(92+62*k)
bus('heart')[:]+=body(filt(hh,900,'low',2),1.)[:,None]
n2=lambda x:x/rms(x); d1,d2=n2(bedcut(load('drone1',False),2)),n2(bedcut(load('drone2',False),4)); gate=np.interp(T1,[0,2,5.0,6.8,M.NEAR-.02,M.NEAR+.05,M.BACK-.01,M.BACK+.02],[.35,.4,.8,1,1.0,0,0,.8]); lv2=env([(0,-44),(2.6,-40),(5.1,-33),(7.0,-28),(9.1,-23),(10.4,-22),(12,-22)])
bus('music')[:]+=d1*(lv2*gate)[:,None]+d2*(lv2*gate*.6*np.interp(T1,[0,5,8],[.1,.5,1]))[:,None]; bo=load('bowed',False); bo/=np.abs(bo).max(); [add(bus('music'),at,cut(bo,b,b+L,.8,.8),db(g)) for at,b,L,g in ((3.0,.6,3.6,-22),(6.6,1.5,2.7,-15))]; sg=load('sting',False); s=cut(sg,2.46,4.2,.01,.6); add(bus('hit'),M.BACK-.02,s/np.abs(s).max()*db(-4)); add(bus('hit'),M.BACK,(body(bm,1.)*db(-6))[:,None]*np.ones(2)); su=nm(S_['suck']); k=int(np.argmax(np.abs(su))); s=cut(su,max(0,k/SR-.6),k/SR,.4,.004); add(bus('hit'),M.BACK-len(s)/SR-.01,(s*db(-20))[:,None]*np.ones(2))
G_=dict(air=-2,lamps=3,feet=10,him=7,breath=10,heart=2.5,music=2,hit=2); ct=np.interp(T1,[M.END-.004,M.END+.004],[1,0])[:,None]; mix=0
for k in BUS: BUS[k]*=db(G_[k])*ct; mix=mix+BUS[k]
mix=filt(mix,28,'high',2)*ct; g=1.
for _ in range(7): y=limit(mix*g,db(CEIL)); l=loudness(y); g*=db(min(LUFS-1-l,6))
wavfile.write(OUT,SR,(np.clip(y,-1,1)*32767).astype('<i2')); print('LUFS',round(loudness(y),2),'peak',round(20*np.log10(np.abs(y).max()),2),'gain',round(20*np.log10(g),1))
for k in BUS: print(k.ljust(7),' '.join(f'{max(-99,round(20*np.log10(rms(BUS[k][int(a*SR):int((a+.5)*SR)]*g)))):4d}' for a in np.arange(0,11.5,.5)))
