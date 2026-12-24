"""3D sound for "He only moves when the lights go out" (no voices). python dsound.py SFXDIR KEMAR.npz OUT.wav"""
import sys,os,numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); import dmotion as M; SFX_,KEM_,OUT_=sys.argv[1:4]
M.AT={}; M.look3=M.look; src=open(os.environ.get('A3',os.path.join(HERE,'../../../blender/vacuum-3am/audio3d.py'))).read(); sys.argv=['x',SFX_,'-',KEM_]
exec(src[src.index('import os, subprocess'):src.index('Q = np.arange(0')].replace('import motion as M','pass')); OUT=OUT_
s2=open(os.environ.get('SND',os.path.join(HERE,'../sound.py'))).read(); Q=np.arange(0,M.DUR+.01,.01); up=lambda a:np.interp(t,Q,a); YW,PT=np.array([M.look(q)[:2] for q in Q]).T; PS=np.array([M.pos(q) for q in Q]); T1=t; one=np.ones(len(Q))
exec(s2[s2.index('def head(az_right'):s2.index('def near(p)')]); exec(s2[s2.index('def outside('):s2.index('S_={k:load')])
def far(x,y,d): X,Y=(x-700)/1539*d-PS[:,0],(500-y)/1539*d; z=np.maximum(d-PS[:,2],.5); return head(np.degrees(np.arctan2(X,z)),np.degrees(np.arctan2(Y,z))+3)
def spot(x,z,el=-12): X,Z_=x-PS[:,0],z-PS[:,2]; return head(np.degrees(np.arctan2(X,Z_)),el*one)
S_={k:load(k) for k in ('leash','clip','steps','switch','buzz','breath','gasp','boom','heart','jacket','suck','fall')}; env_=lambda p:env(p)
# air: it gets quieter whenever something is about to happen
w=bedcut(load('wind',False),3); w/=rms(w); fo=bedcut(load('forest',False),20); fo/=rms(fo); gust=1+.28*np.sin(T1*.7)+.18*np.sin(T1*1.9+1); E_=M.END
lvl=[(0,-31),(2.8,-31),(6.6,-33),(6.95,-43),(7.4,-34),(8.9,-34),(9.3,-36),(10.7,-40),(12.3,-44),(13.0,-46),(13.2,-34),(13.8,-38),(14.0,-44),(15.6,-44),(16.0,-35),(17.0,-37),(17.25,-56),(18.33,-60),(18.6,-34),(E_-.004,-30),(E_+.004,-90),(M.DUR,-90)]
bus('air')[:]+=w*(env(lvl)*gust)[:,None]+fo*env([(a,b-5) for a,b in lvl])[:,None]; rn=np.random.default_rng(3); rub=filt(rn.normal(size=(n,2)),[90,420],'band',1); rub/=rms(rub); gt=up(np.array([M.gait(q) for q in Q])); bus('air')[:]+=rub*(db(-41)*(.10+gt)*(1+.5*np.sin(2*np.pi*M.CAD*T1)))[:,None]
# lamps dying one after the other
sw=nm(S_['switch'][int(.10*SR):int(.62*SR)]); s3=nm(S_['switch'][int(1.47*SR):int(2.1*SR)]); bm=nm(S_['boom']); hum=cut(S_['buzz'],1.2,11,.3,.3); hum/=rms(hum); fl=nm(cut(S_['buzz'],11.3,12.0,.004,.03))
def clunk(at,p,g,lp,k=.75): a=Z(); add(a,at,filt(slow(sw,k),lp,'low',2),db(g)); add(a,at+.05,filt(slow(s3,.7),lp,'low',2),db(g-2)); place('lamps',a,far(*p),.9 if p[2]>20 else .45); add(bus('lamps'),at+.01,(filt(bm,300,'low',2)*np.exp(-np.arange(len(bm))/SR/.30)*db(g+1))[:,None]*np.ones(2))
PF,PLF,PM_,PN=(662,535,62),(555,500,38),(860,432,24),(483,280,12.1); clunk(M.FAR,PF,-15,2200); clunk(M.LEFT,PLF,-12,3000); clunk(M.B1[0],PM_,-12,4200); clunk(M.B1[1],PM_,-15,5000,.9); clunk(M.MID,PM_,-7,5000); clunk(M.B2[1][0],PN,-9,9000,.8); clunk(M.B2[1][1],PN,-12,9000,.9); clunk(M.NEAR,PN,-2,12000,.6)
near=up(1/np.maximum(12.1-PS[:,2],1)); h=Z(); add(h,0,hum,1.); add(h,9.2,hum[:int(5.2*SR)],1.); on=np.array([M.lamp(q)[0] for q in Q]); h=h[:n]*near/near.max()*db(-31)*np.interp(T1,[0,9,12.3,13.8],[.8,1.1,2.2,2.4])*uniform_filter1d(up(on),int(.004*SR)); place('lamps',h,far(*PN),.12)
for at,g in ((11.69,-14),(12.37,-9),(12.46,-9),(12.59,-8),(M.B2[1][1]-.01,-7),(13.41,-10),(M.NEAR+.05,-8),(M.NEAR+.15,-9)): a=Z(); k=int(.18*SR); add(a,at,fl[:k]*shape(k,.003,.05),db(g)); place('lamps',a,far(*PN),.3)
for at,g in ((6.95,-17),(M.MID+.05,-14),(M.MID+.15,-15)): a=Z(); k=int(.18*SR); add(a,at,fl[:k]*shape(k,.003,.05),db(g)); place('lamps',a,far(*PM_),.6)
# steps: his, and the other one's, only ever in the dark
st=S_['steps']; e=uniform_filter1d(st**2,int(.05*SR))**.5; pk,_=find_peaks(e[:int(22*SR)],distance=int(.42*SR),height=.35*np.percentile(e,97)); ST=[lv(cut(st,p/SR-.16,p/SR+.34,.03,.14)) for p in pk if p>.2*SR]; jk=S_['jacket']
for i,at in enumerate(M.STEPS): a=Z(); g=[-9,-10,-8.5,-9.5][i%4]+(4 if at>13 else 0); x=ST[(i*5+2)%len(ST)]; add(a,at-.015,x,db(g)); add(a,at-.015,filt(x,180,'low',2),db(g+4)); place('feet',a,(up(20.*(-1)**i*one),up(-64*one)),.07); (i<8) and add(bus('feet'),at,(lv(cut(jk,(6.,11.8,14.2)[i%3],(6.5,12.3,14.7)[i%3],.08,.25))*db(-23))[:,None]*np.array([1,.7] if i%2 else [.7,1]))
[add(bus('feet'),at,(lv(cut(jk,b,b+.8,.03,.3))*db(g))[:,None]*np.array([1.,.8])) for at,b,g in ((9.25,6.0,-16),(13.12,14.2,-8),(14.95,6.0,-15),(15.30,11.8,-17),(18.36,14.2,-4),(18.72,11.8,-4))]
for i in range(3): a=Z(); add(a,4.72+i*.62,filt(ST[(i*3+1)%len(ST)],2000,'low',2),db(-21)); place('him',a,spot(-.6,31-i*1.0),.9)              # he comes on in the far dark
for i in range(2): a=Z(); add(a,6.98+i*.19,filt(ST[(i*4+2)%len(ST)],3000,'low',2),db(-15)); place('him',a,spot(-.2,26.5-i*1.5),.8)
for i,(at,(x,z)) in enumerate(M.WHO): a=Z(); add(a,at,filt(ST[(i*4+3)%len(ST)],3500+i*600,'low',2),db(-14+i*1.0)); place('him',a,spot(x,z),.7)                    # running
for i in range(3): a=Z(); add(a,12.62+i*.145,filt(ST[(i*4+1)%len(ST)],6000,'low',2),db(-10+i*1.5)); place('him',a,spot(.8,15.5-i*1.7),.45)
ang=lambda k:np.radians(k); R=[(14.22,18,4.6,-11),(14.74,48,2.9,-8),(15.24,82,1.8,-6)]                                                                                # round him, on the right, and stops
for i,(at,az,d,g) in enumerate(R): a=Z(); x=ST[(i*5+4)%len(ST)]; add(a,at,slow(x,.90),db(g)); add(a,at,filt(x,200,'low',2),db(g+3)); place('him',a,head(az*one,-np.degrees(np.arctan2(1.6,d))*one),.22)
# breathing: his own; then he holds it, and somebody else does not
br=S_['breath']; pn=[lv(cut(br,a,b,.05,.12)) for a,b in ((.15,.90),(1.75,2.25),(3.95,5.0))]; bb=Z(); [add(bb,at,pn[i%2],db(g)) for i,(at,g) in enumerate(((.55,-23),(1.65,-24),(2.6,-23),(3.6,-22),(4.8,-22),(5.9,-21),(8.0,-17),(8.6,-17),(9.55,-14),(10.0,-14),(10.45,-14),(10.95,-15),(11.5,-17),(12.1,-19),(13.45,-9),(13.95,-15),(15.72,-11),(16.15,-13)))]
ga=nm(S_['gasp']); add(bb,7.40,ga,db(-16)); add(bb,13.12,ga,db(-7)); add(bb,16.62,pn[2],db(-10)); add(bb,17.42,ga[:int(.30*SR)]*shape(int(.30*SR),.01,.12),db(-19)); place('breath',bb,(up(0*one),up(-35*one)),.04)
o=Z(); ex=slow(cut(br,3.95,5.0,.12,.30),.62); ex=ex/rms(ex)*db(-20); i2=slow(cut(br,1.75,2.25,.08,.15),.60); i2=i2/rms(i2)*db(-24); add(o,M.BREATH-.02,i2,1.); add(o,M.BREATH+.62,ex,1.12); o=o+filt(o,260,'low',2)*1.3; k_=np.interp(T1,[M.TURN+.02,M.TURN+.10],[1,0]); place('other',o*k_,head(118*one,8*one),.03)
oa=Z(); add(oa,19.18,ex,.62); after=ears((oa+filt(oa,260,'low',2)*1.2)[:n],up(125*one),up(5*one))[:n]
# heart, only once he has seen how near it is
hb=S_['heart']; p0=int(SR+np.argmax(np.abs(hb[SR:int(1.4*SR)]))); b1=nm(cut(hb,p0/SR-.06,p0/SR+.12,.01,.05)); hh=Z(); x=7.62
while x<M.TURN+.3:
    f_=np.interp(x,[7.6,9.3,11.5,12.6,13.3,14.6,15.7,16.8,17.3,18.3],[0,.55,.25,.35,.95,.75,.7,.35,.55,.75]); add(hh,x,b1,db(-22+13*f_)); add(hh,x+.17,slow(b1,.92),db(-26+13*f_)); x+=60/(84+68*f_)
bus('heart')[:]+=body(filt(hh,900,'low',2),1.)[:,None]
# almost no music: a pressure that grows, and holes in it
n2=lambda x:x/rms(x); d1,d2=n2(bedcut(load('drone1',False),2)),n2(bedcut(load('drone2',False),4)); sub=np.sin(2*np.pi*(36*T1+.7*np.sin(T1*.6)))*(1+.3*np.sin(2*np.pi*.9*T1)); gate=np.interp(T1,[0,4.2,6.88,6.92,7.30,7.34,8.9,12.36,12.42,13.03,13.07,M.NEAR-.02,M.NEAR+.05,15.6,16.2,17.18,17.26,18.6,18.62],[.3,.6,1,0,0,1,1,1.1,.1,.1,1.1,1.1,.12,.12,.45,.30,0,0,1.])
lv2=env([(0,-46),(4.2,-39),(6.8,-32),(8.9,-31),(12.3,-26),(13.0,-25),(13.8,-24),(16,-31),(20,-26)]); bus('music')[:]+=d1*(lv2*gate)[:,None]+d2*(lv2*gate*.6)[:,None]+(sub*lv2*gate*1.3)[:,None]
bo=load('bowed',False); bo/=np.abs(bo).max(); [add(bus('music'),at,cut(bo,b,b+L,f1,.7),db(g)) for at,b,L,g,f1 in ((7.32,1.5,1.7,-13,.03),(10.9,.6,1.4,-24,.8),(13.05,1.9,.85,-7,.015))]; sg=load('sting',False); s=cut(sg,2.46,4.2,.01,.6); s/=np.abs(s).max(); HIT=18.60; add(bus('hit'),13.05,s[:int(.8*SR)]*shape(int(.8*SR),.002,.4)[:,None],db(-15)); add(bus('hit'),13.05,(body(bm,1.)*db(-11))[:,None]*np.ones(2)); add(bus('hit'),HIT-.02,s,db(-3)); add(bus('hit'),HIT,(body(bm,1.)*db(-4))[:,None]*np.ones(2)); sc=load('fall',False); sc=sc[:int(.5*SR)]; add(bus('hit'),18.70,sc/np.abs(sc).max(),db(-8))
ck=nm(S_['clip']); [add(bus('hit'),at,(filt(ck,1500,'high',1)*db(g))[:,None]*np.array([.9,1.])) for at,g in ((15.02,-27),(15.33,-26),(M.TORCH-.03,-17))]
G_=dict(air=-1,lamps=3,feet=8,him=9,breath=7,other=13,heart=2.5,music=2,hit=2); ct=np.interp(T1,[E_-.004,E_+.004],[1,0])[:,None]; mix=0
for k in BUS: BUS[k]*=db(G_[k])*ct; mix=mix+BUS[k]
mix=filt(mix,28,'high',2)*ct+after*db(10); g=1.
for _ in range(7): y=limit(mix*g,db(CEIL)); l=loudness(y); g*=db(min(-16-l,6))
wavfile.write(OUT,SR,(np.clip(y,-1,1)*32767).astype('<i2')); print('LUFS',round(loudness(y),2),'peak',round(20*np.log10(np.abs(y).max()),2),'gain',round(20*np.log10(g),1)); print('        '+' '.join(f'{a:4.0f}' for a in np.arange(0,20,.5)))
R_=lambda x:' '.join(f'{max(-99,round(20*np.log10(rms(x[int(a*SR):int((a+.5)*SR)]*1.)+1e-9))):4d}' for a in np.arange(0,20,.5))
for k in BUS: print(k.ljust(7),R_(BUS[k]*g))
print('all    ',R_(y)); yb=y[int(17.4*SR):int(18.3*SR)]; print('breath behind: right minus left ear dB',round(20*np.log10(rms(yb[:,1])/rms(yb[:,0])),1))
