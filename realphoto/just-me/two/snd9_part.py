# ---------- where things are ----------
F=lambda f:f-P.X0; L=P.L_; HIT1,HIT2,HIT3,REST,CLICK,RISE,GRABF,PULL1,PULL2,CUT,LAND,GONE,DIE=P.HIT1,P.HIT2,P.HIT3,P.REST,P.CLICK,P.RISE,P.GRABF,P.PULL1,P.PULL2,P.CUT,P.LAND,P.GONE,P.DIE
_R=np.array([N1.roady(min(x+P.X0,GONE-.01)) for x in _tc]); my=lambda x:float(np.interp(x,_tc,_R))
FOOT=lambda s:(lambda x:np.array([P.XM-s*.10,my(x),.05])); PIPE=lambda x:np.array([P.XM-.42,my(x)+1.0,.05]); HOOD=(-.25,1.75,1.0); GLS=(-.25,.78,1.18); HOLE=(-.24,.72,1.20); EARL=(-.52,-.10,1.12); TRK=lambda dy,z=1.:(lambda x:(lambda q:np.array([q[0],q[1]+dy,z]))(P.truck(x)))
ST=[(a,s) for a,s,y in N1.steps_()]
# ---------- voices ----------
tick('voices')
smooth=lambda x,r=.40,ms=60:x*(lambda e:(np.maximum(e,.06*e.max())/e.max())**(-r))(np.sqrt(np.maximum(uniform_filter1d(x**2,int(ms/1000*SR)|1),0)+1e-12))
line=lambda k:(lambda q:smooth(filt(vox('vox/%s.mp3'%q[0],q[1],q[2]),70,'high',2)))(P.VO[k])
car=lambda x:np.tanh((filt(filt(x,[170,6800],'band',1),95,'high',2)+.35*filt(x,[1600,3200],'band',1))*2)/2
LV=dict(d1=-19.5,d2=-19.5,d3=-19.5,d4=-19.,d5=-20.5,d6=-18.5,d7=-19.,d8=-19.,d9=-13.5,d10=-12.5,n1=-18.5,n2=-18.,n3=-17.5,n4=-17.5,n5=-18.5,n6=-14.5,n7=-13.,n8=-16.5,n9=-11.5)
me=Z(); ni=Z()
for k in P.VO:
    if k not in LV or P.VO[k][3]<57: continue
    x=lv(line(k),LV[k]); add(me if k[0]=='d' else ni,P.B[k],x if k[0]=='d' else car(x))
g8=lambda a,b,d:lv(smooth(filt(vox('vox/q8_1.mp3',a,b),70,'high',2)),d)
me=me+put(L(PULL1+.02),g8(.10,.62,-14))+put(L(PULL2-.05),g8(1.0,1.42,-15))
for s in (-1,1): obj('nina',ni*.62,SPKR(s),3.2,.40,True,.24,muf=.5)
r=oaconvolve(me[:,None]*np.ones(2),CAB,axes=0)[:n]*.20; head('me',me+.3*filt(me,260,'low',1),0.); b_('me')[:]+=r; b6('me')[:,4:6]+=r*.5
# ---------- the truck: far behind, over him on the left, far in front ----------
tick('truck')
en=bedcut(load('truck2'),1.); en/=rms(en); obj('truck',en*db(-13)*env([(-200,-90),(L(57.1),-12),(L(58.6),-3),(L(60),0),(L(62),-3),(L(66),-9),(L(70),-24),(L(72.5),-80),(60,-90)]),TRK(12.,1.4),14.,.95,wet=.12,muf=.50,lfe=.9,side=3.)
sp=bedcut(load('spray'),8.); sp/=rms(sp); obj('truck',filt(sp,[300,7000],'band',1)*db(-14.5)*env([(-200,-90),(L(57.4),-16),(L(59),-3),(L(59.9),0),(L(62),-4),(L(66),-16),(L(69),-60),(60,-90)]),TRK(1.,.6),11.,.95,wet=.1,muf=.42,side=3.)
x=nm(sec('truckby',1.21,6.6,.05,1.2)); obj('truck',put(L(P.PASS-2.35),x*db(-1.5)),TRK(9.,1.2),9.,.35,wet=.15,muf=.42,lfe=.5,side=3.); x=nm(sec('truckaway',5.2,14.2,.6,3.5)); obj('truck',put(L(P.PASS-.2),x*db(-6)),TRK(2.,1.),16.,.55,wet=.2,muf=.45,side=2.)
y=filt(bedcut(load('lfe',False),3),75,'low',2); y/=rms(y); y=y*env([(-200,-90),(L(58.2),-60),(L(59.4),-21),(L(60.1),-19),(L(61.3),-38),(L(63),-80),(60,-90)])[:,None]; b_('truck')[:]+=y; b6('truck')[:,3]+=y.mean(1)*1.2
for a_,g,px in ((59.42,-13,-.35),(59.92,-5.5,-.15),(60.10,-10,.25)): obj('truck',put(L(a_),filt(nm(sec('run_puddle',2.10,2.62,.004,.25)),[180,7000],'band',1)*db(g)),(px,.9,1.15),1.,.5,True,.3)              # water thrown against the glass
obj('truck',put(L(59.35),lv(sec('rattle',2.2,3.9,.25,.8),-25)),(.15,.75,.95),.8,.5,True)
# ---------- the man: heavy steps and an old pipe pulled over wet asphalt, one jerk per step ----------
tick('man')
BO=onsets('boots',.42,.10); PU=[.43,.95,1.31,2.20,2.66,3.11,4.51,6.34,7.76]
for i,(a_,s) in enumerate(ST):
    q=1. if s in (1,'r') else -1.; k=BO[(i*7)%len(BO)]; x=lv(sec('boots',max(0,k-.01),k+.34,.004,.12),-14 if q>0 else -16.5); obj('steps',put(L(a_)-.012,x+.8*filt(x,170,'low',2)),FOOT(q),6.,.72,wet=.12,muf=.50); w=PU[(i*4)%9]; obj('steps',put(L(a_)-.02,lv(sec('run_puddle',w-.03,w+.24,.004,.12),-19)),FOOT(q),6.,.72,wet=.1,muf=.45)
S3=bedcut(load('steel3'),1.5,.8); S3/=rms(S3); S1=load('steel1'); S2=load('steel2'); tp=np.array([N1.tipspeed(x+P.X0) if P.WALK-.3<x+P.X0<GONE else 0. for x in _tc]); tp=np.convolve(tp,np.hanning(9)/np.hanning(9).sum(),'same'); a=up(np.clip(tp/.95,0,1.5)); d=S3*a**1.15+.55*filt(S3,1500,'high',1)*a**2.2
ev=[(S1,.98,1.62),(S2,.10,1.55),(S1,2.80,4.45),(S2,7.43,9.1),(S1,5.74,8.3),(S2,19.18,21.6)]
rs=[a_ for a_,s in ST if s not in (1,'r')] or [a_ for a_,s in ST]
for i,a_ in enumerate(rs[::2]): S_['_e'],u,v=ev[i%6][0],*ev[i%6][1:]; x=cut(S_['_e'],u,min(v,u+1.0),.05,.35); x=x/rms(x); add(d,L(a_)+.08,x,.85)              # now and then an edge catches the road and it cries out
obj('steel',d*db(-19.5)*env([(-200,0),(L(75),0),(L(88),1.),(L(94),2.),(60,2.)]),PIPE,8.,.78,wet=.16,muf=.34)
x=cut(S2,13.15,16.7,.35,.6); obj('steel',put(L(65.55),x/rms(x)*db(-18)),(P.XM-.3,P.SPY,.1),8.,.70,wet=.5,muf=.32)              # the first sign: one long quiet scrape far in front
for i,(tj,dd) in enumerate(P.JUMP): x=cut(S1 if i%2 else S2,*((5.74,6.55) if i%2 else (7.43,8.25)),.03,.12); x=x/rms(x); d0=P.JUMP[i-1][1] if i else 19.; obj('steel',put(L(tj)-.42,x*db(-13.5+i*1.2)),lambda q,tj=tj,d0=d0,dd=dd:np.array([P.XM-.3,np.interp(q,[L(tj)-.42,L(tj)+.30],[d0,dd]),.1]),6.,.8,wet=.18,muf=.30)              # in the dark he comes nearer all at once
# ---------- the lights die ----------
tick('lights')
for a_,g in ((DIE,-9),(DIE+.22,-14),(DIE+.40,-12),(DIE+.74,-5.5)): obj('car',put(L(a_)-.02,nm(sec('relay',.0,.26,.002,.08))*db(g)),(-.30,.75,.75),.8,.5,True,.3)
q_=np.arange(int(1.3*SR))/SR; x=np.sin(2*np.pi*np.cumsum(420*np.exp(-q_/.42)+38)/SR)*np.exp(-q_/.45)*np.minimum(1,q_/.01); obj('car',put(L(DIE+.74),x*db(-24)),(0.,.9,.8),.8,.5,True,.3)
hz=load('hazard'); TK=(0.,1.41,2.82,4.23); TF=(.325,1.035,1.735,2.445)
_h=np.array([P.hazard(x) for x in np.arange(L(57),L(CUT),.004)]); _q=np.arange(L(57),L(CUT),.004); on=_q[1:][(_h[1:]>.3)&(_h[:-1]<=.3)]; of=_q[1:][(_h[1:]<=.3)&(_h[:-1]>.3)]; quiet=lambda x:-3. if x>L(LAND) else 0.
for i,a_ in enumerate(on): obj('hazard',put(a_-.03,nm(cut(hz,TK[i%4],TK[i%4]+.12,.002,.05))*db(-19.5+quiet(a_))),(-.35,.62,.80),.6,.9,True,.25)
for i,a_ in enumerate(of): obj('hazard',put(a_-.03,nm(cut(hz,TF[i%4],TF[i%4]+.11,.002,.05))*db(-22.5+quiet(a_))),(-.35,.62,.80),.6,.9,True,.25)
def wipe(t0,g): obj('wiper',put(t0-.10,lv(sec('wipe',.05,1.85,.01,.08),-20)*db(g+22)),lambda x:(np.interp(x,[t0,t0+.8,t0+1.6],[.62,-.55,.62]),1.0,1.2),1.,.4,True,.3)
for a_ in P.WIPES_F: wipe(L(a_),-19)
# ---------- he lands on the car ----------
tick('hits')
kick=lambda x,g,a=1.2:body(nm(x),a)*db(g)
def bang(t0,x,p,ref=1.2,wet=.5,lfe=.8,cab=True): obj('hit',put(t0,x),p,ref,.5,cab,wet=wet,lfe=lfe)
W_=L(LAND); bang(W_-.03,kick(sec('hooddeep',0,2.6,.002,1.),4.),HOOD,1.4,.5,1.); bang(W_-.045,kick(sec('hoodjump',22.68,24.4,.004,.6),3.),HOOD,1.4,.55,1.); bang(W_-.03,kick(sec('bonnet',.29,1.25,.002,.3),0.),(-.45,1.6,1.0),1.3,.5,.6); bang(W_+.09,nm(sec('hoodmove',10.86,11.6,.002,.2))*db(-5),(-.05,1.55,1.05)); bang(W_+.02,lv(sec('rattle',2.2,3.6,.004,.6),-19),(.15,.75,.95),.8)
bang(W_+.03,lv(sec('seat',2.45,3.6,.02,.3),-23),(-.37,-.25,.75),.6,.3,0.)
for a_,u,v,g,px in ((LAND+.55,2.08,2.62,-11,.05),(LAND+.98,4.38,4.95,-12,-.3),(HIT1+.95,6.62,7.4,-12,-.1),(HIT1+1.55,3.7,4.2,-14,-.4),(HIT2+1.2,8.05,8.7,-11,-.1),(HIT2+2.1,8.78,9.4,-12,-.35),(HIT2+3.1,10.18,10.75,-11,-.1)): bang(L(a_),filt(nm(sec('hoodmove',u,v,.01,.15)),1700,'low',1)*db(g),(px,1.75,1.0),1.1,.35,.4)              # the metal gives under his boots
PO=[.17,1.67,3.39,5.56,7.53]; ring=lambda i:sec('pole',PO[i]-.01,PO[i]+1.3,.002,.8)
def swing(t0,g): obj('hit',put(t0-.24,sec('whoosh',0,.45,.01,.08,-20)*db(g)),lambda x:(-.25,1.35,np.interp(x,[t0-.25,t0],[2.0,1.25])),1.4,.5,wet=.1,muf=.5)
# first blow: hard, the glass holds, one star
W_=L(HIT1); swing(W_,0); bang(W_-.012,kick(sec('win_in',1.70,2.6,.002,.4),3.5,1.4),GLS,1.1,.5,.9); bang(W_-.012,filt(nm(sec('ws_hammer',.34,1.2,.002,.4)),350,'high',1)*db(5.),GLS,1.,.45,0.); bang(W_-.01,kick(sec('win_in',.0,.7,.002,.3),1.5),HOOD,1.4,.4,.7); bang(W_-.005,filt(nm(ring(0)),300,'high',1)*db(-10),GLS,1.,.4,0.); bang(W_+.03,filt(nm(sec('windshield',2.55,3.15,.02,.25)),2500,'high',1)*db(-5),GLS,1.,.3,0.)
# second blow: deeper, it runs through the whole pane, the glass goes on cracking
W_=L(HIT2); swing(W_,2); bang(W_-.012,kick(sec('win_in',4.43,5.3,.002,.4),5.5,1.5),GLS,1.1,.55,1.); bang(W_-.012,nm(sec('windshield',4.42,6.4,.002,.6))*db(1.5),GLS,1.,.5,.6); bang(W_-.01,kick(sec('win_hits',2.82,3.7,.002,.4),1.5),GLS,1.1,.4,.6); bang(W_-.01,kick(sec('bonnet',.31,1.2,.002,.3),0.),HOOD,1.3,.5,.7); bang(W_-.005,filt(nm(ring(1)),260,'high',1)*db(-7),GLS,1.,.4,0.)
bang(W_+.04,nm(sec('debris',1.0,2.8,.02,1.1))*db(-9),(-.23,.80,1.1),1.,.3,0.)
for a_,u,v,g in ((.45,2.55,4.2,-12),(1.6,3.0,4.1,-17),(2.6,2.6,3.6,-15.5),(3.45,2.9,3.8,-13)): bang(W_+a_,filt(nm(sec('windshield',u,v,.12,.4)),3200,'high',1)*db(g),GLS,1.,.3,0.)
# third blow: everything at once
W_=L(HIT3); swing(W_,4); bang(W_-.012,kick(sec('win_hits',11.22,12.4,.002,.5),6.5,1.5),GLS,1.2,.55,1.); bang(W_-.015,nm(sec('sledge',.35,2.0,.002,.7))*db(4.),GLS,1.2,.5,.5); bang(W_-.01,filt(nm(sec('bigwin',.08,3.6,.002,1.2)),200,'high',1)*db(3.),GLS,1.2,.4,0.); bang(W_-.01,filt(nm(sec('carwin',15.50,17.2,.002,.8)),160,'high',1)*db(4.5),(-.30,.35,1.1),1.,.4,0.); bang(W_-.012,kick(sec('hooddeep',0,2.2,.002,.9),4.5),HOOD,1.4,.4,1.); bang(W_-.005,filt(nm(ring(2)),240,'high',1)*db(-5),GLS,1.,.4,0.)
for a_,p,u,g in ((.10,(-.62,.25,.85),1.3,-3),(.17,(.05,.25,.75),2.6,-4),(.30,(-.37,.05,.72),3.6,-6),(.60,(-.20,.70,.98),4.6,-9)): bang(W_+a_,nm(sec('debris',u,u+1.5,.01,.9))*db(g),p,.7,.25,0.)              # the pieces rain down round him: door, console, his lap, the dashboard
# the pipe comes through and hits the headrest beside his ear
W_=L(REST); obj('hit',put(W_-.30,sec('whoosh',0,.45,.01,.08,-15)),lambda x:(np.interp(x,[W_-.3,W_],[-.30,-.50]),np.interp(x,[W_-.3,W_],[1.0,-.05]),1.14),.5,.6,True,.1); bang(W_-.012,kick(sec('thuds',0.,1.1,.002,.4),1.5,1.4),EARL,.17,.3,.9); bang(W_-.01,kick(filt(sec('slap2',.02,.4,.002,.15),900,'low',2),-2.),EARL,.17,.3,.4); bang(W_-.006,filt(nm(ring(3)),350,'high',1)*db(-10),(-.50,.02,1.13),.20,.3,0.); bang(W_+.05,lv(sec('leather',.3,1.0,.02,.2),-19),EARL,.17,.2,0.)
# he crawls in over the broken glass
for a_,u,v,g,px,py in ((126.15,2.0,3.0,-9,-.40,.95),(126.75,.67,1.5,-6,-.05,.85),(127.25,3.1,4.2,-7,-.35,.80),(127.95,4.3,5.3,-9,-.10,.70)): bang(L(a_),nm(sec('crunch',u,v,.05,.3))*db(g),(px,py,1.08),.9,.35,0.)
for a_,u,v,g in ((126.05,11.72,12.5,-9),(126.65,14.2,14.9,-8),(127.45,2.6,3.2,-9),(128.0,.44,1.0,-10)): bang(L(a_),filt(nm(sec('hoodmove',u,v,.02,.2)),1800,'low',1)*db(g),(-.2,1.4,1.05),1.1,.35,.5)
for a_,u,v,g in ((126.0,.2,1.4,-21),(126.9,1.6,2.9,-19),(127.6,3.2,4.4,-20),(129.4,4.6,5.8,-31),(131.0,6.2,7.4,-33)): bang(L(a_),lv(sec('leather',u,v,.08,.25),g),(-.1,.55,1.15),.6,.2,0.)
for a_,u,v,g in ((CLICK+1.15,2.2,3.0,-22),(CLICK+2.80,.85,1.5,-21),(CLICK+4.35,3.3,4.1,-20)): bang(L(a_),nm(sec('crunch',u,v,.12,.3))*db(g),(-.15,.75,1.08),.9,.3,0.); bang(L(a_)+.05,filt(nm(sec('hoodmove',11.72,12.4,.08,.25)),1200,'low',1)*db(g+1),(-.2,1.3,1.05),1.1,.35,.3)              # slowly, slowly he comes on
for a_,u,v,g in ((CLICK+1.95,1.8,2.6,-30),(CLICK+3.2,3.4,4.2,-28),(CLICK+4.65,.4,1.2,-26)): bang(L(a_),lv(sec('leather',u,v,.10,.25),g),(-.30,.15,1.09),.35,.2,0.)              # the glove closes, opens, near his face
for a_,g in ((GRABF+.10,-3.),(GRABF+.86,-2.)): bang(L(a_),kick(sec('hoodmove',14.2,14.9,.002,.2),g),(-.2,1.2,1.05),1.1,.4,.6); bang(L(a_)+.12,kick(sec('grabj',4.42,5.0,.003,.2),g-1),(-.38,.16,1.0),.35,.3,.2)              # he lunges and claws at the jacket
def hb(t0,a,b,g,p): x=ACT(filt(sec('hisbreath',a,b,.25,.35),[90,5200],'band',1)); obj('behind',put(L(t0),x*db(g)),p,.6,.6,True,.12)
hb(126.35,10.05,12.6,-25,(-.2,.70,1.18)); hb(129.7,17.25,19.2,-32,(-.2,.70,1.18))
# ---------- behind him: a belt opens, leather, a breath, then the hands ----------
tick('behind')
obj('belt',put(L(CLICK)-.012,nm(sec('unbuckle',.0,.55,.001,.08))*db(5.)),(-.06,-.72,.66),.8,.5,True,.30); obj('belt',put(L(CLICK)+.17,ACT(sec('unbuckle',1.36,2.0,.02,.15))*db(-17)),(-.40,-.80,.95),.8,.5,True,.2)
sl_=lambda x,k:np.interp(np.arange(int(len(x)/k))*k,np.arange(len(x)),x)
for t0,a,b,g in ((130.6,.1,.9,-33),(RISE+.05,.1,1.0,-25),(RISE+.85,.9,1.88,-24)): obj('behind',put(L(t0),filt(sl_(ACT(sec('creak',a,b,.08,.25)),.72),2600,'low',1)*db(g)),(-.10,-.80,.90),.5,.5,True,.2)
hb(RISE+.75,24.95,27.0,-20.5,lambda x:np.array([np.interp(x,[L(133.5),L(134.3)],[-.05,-.40]),-.55,1.22]))
W_=L(GRABF); GJ=[1.17,2.37,3.11,4.44,6.83,9.88]
obj('grab',put(W_-.015,kick(filt(sec('slap',.68,1.0,.002,.12),350,'high',1),6.)),(-.38,-.02,1.0),.25,.5,True,.15)
for a_,i,g,s in ((-.02,0,6.5,.16),(.06,2,4.5,-.16)): obj('grab',put(W_+a_,kick(sec('grabj',GJ[i]-.02,GJ[i]+.7,.003,.2),g)),eyeoff(s,.05,-.20),.24,.5,True,.15)
obj('grab',put(W_-.03,lv(sec('leather',7.6,8.4,.01,.1),-13)),eyeoff(.2,.0,-.12),.25,.5,True,.1)
for t0,i,g in ((PULL1,3,3.),(PULL2,5,3.)): obj('grab',put(L(t0)-.02,kick(sec('grabj',GJ[i]-.02,GJ[i]+.8,.003,.25),g)),eyeoff(.0,-.10,-.20),.25,.5,True,.2); bang(L(t0)+.02,kick(sec('thuds',2.82,3.7,.002,.4),2.),(-.37,-.22,.95),.4,.4,.9); bang(L(t0)+.03,lv(sec('seat',6.6,7.5,.02,.3),-15),(-.37,-.25,.8),.4,.3,.3); obj('grab',put(L(t0)+.04,lv(sec('jacket',.3,1.0,.02,.25),-16)),eyeoff(.0,.05,-.2),.25,.5,True,.1)
# ---------- his hands and clothes ----------
tick('hands')
CL=((8.75,9.45),(5.9,6.6),(2.1,2.9),(9.5,10.3),(4.1,4.9)); cn=0; HP=dict(w=(-.46,.42,.93),wt=(-.10,.45,1.0),wl=(-.15,.42,.93),wi=(-.15,.42,.93),low=(-.45,.33,.80),arm=(-.02,.05,.72),talk=(-.08,.33,.98),talk2=(-.08,.33,.98),thigh=(-.22,.12,.66),door=(-.68,.15,.85),guard=(-.10,.36,1.12),shield=(-.50,.35,1.15),palm=(-.50,.40,1.1),palm2=(-.50,.36,1.05),push=(-.35,.40,1.05),push2=(-.35,.45,1.09),cover=(-.35,.23,1.10),froz=(-.37,.30,.98),froz2=(-.37,.26,.97),claw=(-.37,.2,1.0))
for K_ in (P.RKP,P.LKP):
    for (a_,x_),(e_,y_) in zip(K_,K_[1:]):
        if x_==y_ or e_<L(57.3) or a_>L(CUT) or x_ not in HP or y_ not in HP: continue
        p0,p1=np.array(HP[x_]),np.array(HP[y_]); d_=max(.12,np.linalg.norm(p1-p0)); v_=d_/max(e_-a_,.08); g=float(np.clip(-36+7*np.log2(v_/.45),-41,-21)); c0,c1=CL[cn%5]; cn+=1; L_n=min(c1-c0,max(.32,(e_-a_)*.95)); obj('hands',put(a_+.06*(e_-a_),filt(lv(sec('cloth',c0,c0+L_n,.07,.14),-20)*db(g+22),5200,'low',1)),(p0+p1)/2,.6,.5,True,.22)
        if y_ in ('w','wl','wt','low'): obj('hands',put(e_-.06,lv(sec('hands',25.2,25.75,.02,.15),-20)*db(-14 if a_>L(94) else -18)),p1,.6,.5,True,.25)
        if y_ in ('thigh','arm','door'): obj('hands',put(e_-.05,filt(lv(sec('slap',.68,1.0,.004,.12),-20),1000,'low',1)*db(-17)),p1,.6,.5,True,.25)
for t0,a,b,g in ((62.6,6.6,7.3,-35),(74.6,2.45,3.3,-34),(95.5,6.6,7.3,-31),(100.9,2.45,3.3,-28),(HIT1+.03,6.6,7.3,-22),(HIT2+.03,2.45,3.3,-21),(HIT3+.05,6.6,7.5,-18)): obj('hands',put(L(t0),filt(lv(sec('seat',a,b,.04,.3),-20),4200,'low',1)*db(g+22)),(-.37,-.25,.75),.6,.4,True,.3)
# ---------- his breath and heart: from the moment he is really afraid ----------
tick('breath and heart')
br=load('breath'); BP=[1.33,2.43,3.51,4.62,5.72,6.80,7.89,10.07,11.14,12.21]; busy=np.convolve((np.abs(me)>2e-3)[::480].astype(float),np.ones(25),'same')>0; free=lambda a_:not busy[int(np.clip((a_+T0)*100,0,len(busy)-1))]
x=Z(); a_=L(94.9); i=0
while a_<L(PULL2+.5):
    f_=a_+P.X0; per=float(np.interp(f_,[95,100,101.4,103,108,114.5,115.4,LAND,LAND+.1,HIT1,HIT2,HIT3,CLICK-.2],[2.1,1.55,1.3,1.6,1.7,1.9,9.,9.,.95,.85,.8,.62,.62])); g=float(np.interp(f_,[95,100,101.2,103,108,114.,LAND,LAND+.1,HIT3,CLICK],[-15,-10,-7,-9,-12,-15,-20,-2.5,-1.,-1.]))
    if CLICK-.05<f_<GRABF: a_=L(GRABF+.02); i+=1; add(x,a_-.12,lv(cut(br,BP[2]-.12,BP[2]+.30,.03,.1),-20),db(1.)); a_+=9; continue              # he stops breathing when the belt opens
    if free(a_+.2) and g>-19: add(x,a_-.12,lv(cut(br,BP[i%10]-.12,BP[i%10]-.12+min(.95,per*.8),.04,.15),-20),db(g))
    a_+=per; i+=1
add(x,L(LAND+.14)-.12,lv(cut(br,3.39,3.85,.03,.12),-20),db(1.)); head('breath',x*.95)
hh=load('heart'); HB=[.04,1.27,2.5,3.73,4.95,6.18,7.4]; a_=L(90.2); h=Z(); i=0
while a_<L(CUT)-.05:
    f_=a_+P.X0; g=float(np.interp(f_,[90,94,97,100.9,102,107,112,115.4,115.9,LAND-.05,LAND+.1,HIT1,HIT2,HIT3,HIT3+.2,CLICK-.05,CLICK+.1,131,GRABF-.05,GRABF+.1],[-34,-24,-16,-9,-12,-17,-16,-12,-7,-6,-8,-9,-8,-7,-11,-9,-.5,-1.,1.5,-3])); add(h,a_-.03,nm(cut(hh,HB[i%7]-.03,HB[i%7]+.30,.01,.08)),db(g)); a_+=60/float(np.interp(f_,[90,94,97,101,103,112,115.5,LAND,LAND+.1,HIT3,CLICK,CLICK+.3,131,GRABF],[74,84,98,118,104,92,96,104,140,158,160,112,118,146])); i+=1
h=body(filt(h,600,'low',1),1.4)*.80; head('heart',h); b6('heart')[:,3]+=filt(h,120,'low',2)*.8
# ---------- the rain ----------
tick('rain')
hush=env([(-200,0),(L(62.8),0),(L(64.6),-1.5),(L(115.2),-1),(L(115.9),-8),(L(LAND)-.03,-9),(L(LAND),0),(L(CLICK)-.12,0),(L(CLICK)-.03,-10),(L(131),-9),(L(GRABF)-.4,-13),(L(GRABF),-3),(60,-3)]); ho=up(np.array([ease(x+P.X0,HIT3+.01,.10) for x in _tc]))
ro=bedcut(load('roof',False),5); ro/=rms(ro); r_=ro*(db(-27.5)*hush)[:,None]; b_('rain')[:]+=r_; b6('rain')[:,[0,1]]+=r_*.7; b6('rain')[:,[4,5]]+=r_[:,::-1]*.8; dp_=bedcut(load('drips',False),6); dp_/=rms(dp_); r_=dp_*(db(-31)*hush)[:,None]; b_('rain')[:]+=r_; b6('rain')[:,[0,1]]+=r_*.6; b6('rain')[:,[4,5]]+=r_[:,::-1]*.7
ra=load('rain_asphalt'); rl=load('rain_leaves'); ra/=rms(ra); rl/=rms(rl)
for i,az in enumerate((-150,-90,-30,30,90,150)): q_=math.radians(az); obj('rain',bedcut(ra,3+i*12.3)*db(-34.)*(.35+.4*ho)*hush,lambda x,q_=q_:P.eye(min(x,P.DUR))+np.array([math.sin(q_)*3,math.cos(q_)*3,-1.5]),3.,0.,wet=.0,side=2.)
for i,(x0,dy) in enumerate(((-9.,6.),(-9.,-7.),(6.5,6.),(6.5,-7.))): obj('rain',bedcut(rl,2+i*19.)*db(-33.)*(.25+.45*ho)*hush,(x0,dy,2.6),7.,.5,wet=.05,side=3.)
wr=bedcut(load('windrain'),12); wr/=rms(wr); wr2=bedcut(load('windrain'),52); wr2/=rms(wr2)
for x_,p,g in ((wr,(-.42,.75,1.2),-17.5),(wr2,(.02,.75,1.2),-17.5)): obj('rain',x_*db(g)*ho*env([(-200,0),(L(HIT3),4),(L(HIT3+1.6),1.5),(L(CLICK)-.2,0),(L(CLICK),-9),(L(GRABF)-.3,-11),(L(GRABF),0),(60,0)]),p,.85,.6,True,.15)              # the storm comes in through the hole
# ---------- fear under it all ----------
tick('fear')
d=bedcut(load('hdrone',False),6); d/=rms(d); e=env([(-200,-80),(L(63),-70),(L(65.5),-48),(L(74),-43),(L(82),-39),(L(93.5),-36),(L(DIE+.75),-31),(L(101.2),-28),(L(GONE),-26),(L(GONE)+.05,-60),(L(105),-46),(L(113),-37),(L(115.7),-31),(L(116.0),-80),(L(LAND)-.01,-80),(L(LAND)+.05,-27),(L(118),-33),(L(HIT2),-31),(L(HIT3)-.35,-27),(L(HIT3)-.05,-60),(L(HIT3)+.1,-26),(L(CLICK)-.3,-30),(L(CLICK)-.05,-80),(L(CLICK)+1.,-50),(L(RISE),-39),(L(GRABF)-.12,-29),(L(GRABF)-.05,-80),(L(GRABF)+.02,-25),(L(CUT),-24),(60,-24)])
y=filt(d,650,'low',1)*e[:,None]; b_('dread')[:]+=y; b6('dread')[:,[0,1]]+=y*.6; b6('dread')[:,[4,5]]+=y*.8; b6('dread')[:,3]+=filt(y.mean(1),110,'low',2)*.8
def swell(t1,g,L_=9.9):
    x=sec('strings',10.4-L_,10.4,min(2.5,L_*.3),.004); x=lv(filt(x,[220,3600],'band',1),-20)*np.linspace(.08,1,len(x))**1.7; x=put(t1-len(x)/SR,x*db(g)); b_('dread')[:]+=x[:,None]*np.array([1.,.8]); b6('dread')[:,4]+=x*.8; b6('dread')[:,5]+=x*.65; b6('dread')[:,:2]+=x[:,None]*.4
swell(L(GONE),-10.,6.5); swell(L(GRABF)-.10,-9.,4.6)              # it grows and stops dead
l_=bedcut(load('lfe',False),3); l_/=rms(l_); y=filt(l_,70,'low',2)*env([(-200,-90),(L(96.),-60),(L(101.3),-29),(L(GONE)+.03,-90),(L(LAND)-.01,-90),(L(LAND)+.02,-24),(L(HIT1)-.3,-46),(L(HIT3)-.02,-50),(L(HIT3)+.02,-22),(L(CLICK)-.3,-38),(L(CLICK),-90),(L(GRABF)-.01,-90),(L(GRABF)+.02,-25),(L(CUT),-24),(60,-24)])[:,None]; b_('dread')[:]+=y; b6('dread')[:,3]+=y.mean(1)
bA,bB,rk=[load(k_) for k_ in ('boomA','boomB','rock')]; on_=lambda x:x[max(0,int(np.argmax(np.abs(x)>.25*np.abs(x).max()))-int(.006*SR)):]
bA,bB,rk=[body(nm(on_(x)),1.) for x in (bA,bB,rk)]
for a_,x,g in ((DIE+.76,bB,-15),(LAND,bA,-5.5),(HIT1,bB,-9),(HIT2,bB,-6.5),(HIT3,bA,-4),(HIT3,rk,-8),(REST,rk,-9),(GRABF+.01,bA,-4.5),(GRABF+.01,rk,-5),(PULL1+.02,bB,-8),(PULL2+.02,bB,-7),(CUT,bA,-6.5)): x=put(L(a_)-.006,x,g); b_('dread')[:]+=x[:,None]; b6('dread')[:,3]+=x*.9; b6('dread')[:,:2]+=x[:,None]*.4
# ---------- kept for the mixing desk ----------
W_='/dev/shm/b9'; os.makedirs(W_,exist_ok=True)
for k in BUS: np.save(f'{W_}/{k}.2.npy',np.asarray(BUS[k],'f2')); np.save(f'{W_}/{k}.6.npy',np.asarray(b6(k),'f2'))
np.savez(W_+'/voice.npz',me=me.astype('f4'),ni=ni.astype('f4')); tick('ready')
