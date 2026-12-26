"""the plan of the run: where his eyes are, where he looks, what his body does, what the two men do. No Blender in here; picture and sound both read it.
Metres in the car's axes (x right, y ahead, z up), degrees for the eyes: yaw to the right, pitch up, roll clockwise. python act7.py : prints and checks the plan"""
import numpy as np,math
from scipy.interpolate import CubicSpline,PchipInterpolator
FPS=30; DUR=12.8; N=int(DUR*FPS); pi=math.pi; rad=math.radians
ss=lambda x:(lambda q:q*q*q*(10-15*q+6*q*q))(np.clip(x,0,1))                                # minimum-jerk step
ease=lambda t,a,d:float(ss((t-a)/d))
def lerpk(t,K):
    """keys (time, duration, value): moves to each value within its duration, soft start and end"""
    v=np.array(K[0][2],float)
    for a,d,x in K[1:]: k=ease(t,a,d); v=v*(1-k)+np.array(x,float)*k
    return v
# ---- moments ----
HIT=.30; MIR=1.04; GRAB=1.80; HANDLE=2.12; DOOR=2.40; OUT=2.62; FALL=3.36; UP=3.72; GO=4.05; LOOK1=5.35; BACK1=6.86; SLAM=6.66; PUD=7.62; LIGHTS=8.42; LOOK2=9.42; BACK2=10.62; END=DUR
ASK=4.98; YES=6.08; BANG=6.97                                                             # Nina's question, the answer, the bat on the bonnet
CUTG=(.66,1.10); CUTG2=(2.46,2.90); CUTF=(0.,.45); CUTS=(1.70,2.30); SHPK=.085                # pieces of the recordings
# ---- running ----
_P=np.array([0,10,20,30,37,45,55,65,75,85,95,100])/100
_c=lambda v:CubicSpline(_P,v,bc_type='periodic')
HIP=_c([36,28,12,-6,-15,-12,9,32,50,54,43,36]); KNE=_c([17,36,38,26,17,42,84,106,94,56,24,17]); DOR=_c([-8,12,24,6,-20,-20,-12,-8,-4,0,-5,-8])          # hip, knee, ankle through one stride of a fast run, degrees; 0 = the foot lands
LT,LS=.475,.425; ANK=.095; TOE,HEEL=.185,.075
def leg(ph): h,k=float(HIP(ph%1)),float(KNE(ph%1)); return rad(h),rad(h-k),rad(h-k)+rad(float(DOR(ph%1)))       # thigh, shin, foot: angle forward from straight down / toe up
def sole(ph): a,b,c=leg(ph); return -LT*math.cos(a)-LS*math.cos(b)-ANK*math.cos(c)+min(TOE*math.sin(c),-HEEL*math.sin(c))        # lowest point of the shoe under the hip
_f=np.linspace(0,.5,121); _st=np.array([-sole(p) if p<=.36 else np.nan for p in _f]); _h0,_h1=_st[_f<=.36][-1],_st[0]; _q=np.clip((_f-.36)/.14,0,1); _st=np.where(_f>.36,_h0*(1-_q)+_h1*_q+.025*4*_q*(1-_q),_st); _pd=np.tile(_st[:-1],3); _sm=np.convolve(np.r_[_pd,_pd[:0]],np.hanning(27)/np.hanning(27).sum(),'same')[120:241]; _sm=_sm.mean()+.78*(_sm-_sm.mean()); PELV=lambda ph:float(np.interp((ph%.5),_f,_sm))
STEP=2.88                                                                               # steps in a second when he is at full speed
def _phase():
    t=np.arange(0,DUR+1,1/240); f=np.interp(t,[0,GO-.05,GO+.35,GO+1.2,LOOK1,LOOK1+.5,BACK1,BACK1+.5,LIGHTS,LIGHTS+.5,20],[0,0,2.2,2.75,2.75,2.60,2.60,2.85,2.88,3.05,3.05]); return t,np.cumsum(f)/240/2+.30                                      # strides
_TP,_PH=_phase(); phase=lambda t:float(np.interp(t,_TP,_PH))
def strikes():
    """every footfall: (time, side) side -1 left, +1 right"""
    o=[]
    for s,of in ((-1,0.),(1,.5)):
        q=_PH+of; k=np.floor(q); i=np.nonzero(np.diff(k)>0)[0]; o+=[(float(_TP[j]),s) for j in i if GO+.02<_TP[j]<DUR+.3]
    return sorted(o)
STR=strikes()
runk=lambda t:ease(t,GO-.10,.55)
# ---- where the eyes travel ----
K=np.array([(-1.,-.37,-.06,1.165),(0.,-.37,-.06,1.165),(1.0,-.37,-.055,1.163),(1.60,-.37,-.05,1.160),(1.74,-.372,-.02,1.158),(1.92,-.325,-.115,1.140),(2.26,-.375,-.02,1.130),(2.50,-.50,.085,1.095),(2.76,-.80,.155,1.035),(3.02,-1.27,.115,.93),(3.24,-1.70,.09,.76),(3.42,-1.98,.27,.64),(3.66,-2.20,.62,.71),(3.95,-2.38,1.22,1.10),(4.30,-2.48,2.28,1.50),(4.70,-2.52,3.90,1.63)])
_V=[(4.70,3.95,3.90),(5.35,4.4,0),(5.75,3.3,0),(6.80,3.1,0),(7.3,4.5,0),(8.4,5.0,0),(9.4,5.1,0),(10.6,5.0,0),(12.8,5.4,0),(14.,5.4,0)]
_tr=np.arange(4.70,14.,1/120); _sp=np.interp(_tr,[v[0] for v in _V],[v[1] for v in _V]); _yr=3.90+np.r_[0,np.cumsum(_sp[:-1])]/120; _xr=PchipInterpolator([4.70,5.4,6.0,6.7,7.7,9.,10.6,12.,14.],[-2.50,-1.95,-1.42,-1.30,-1.85,-2.30,-2.62,-2.50,-2.4])(_tr)
_kt=np.r_[K[:,0],_tr[30::30]]; _kx=np.r_[K[:,1],_xr[30::30]]; _ky=np.r_[K[:,2],_yr[30::30]]; _kz=np.r_[K[:,3],np.full(len(_tr[30::30]),1.655)]
CX,CY=[PchipInterpolator(_kt,q) for q in (_kx,_ky)]; CZ=PchipInterpolator(_kt,_kz)
_gt=np.arange(-1,14,1/240); _g=np.hanning(int(.16*240)|1); _g/=_g.sum(); _pp=np.stack([np.convolve(np.pad(c(_gt),len(_g)//2,'edge'),_g,'valid') for c in (CX,CY,CZ)],1); path=lambda t:np.array([np.interp(t,_gt,_pp[:,i]) for i in range(3)])
def noise(t,f,s): return sum(math.sin(2*pi*f*k*t+s*(k*2.3+1))/k for k in (1,1.7,2.6))/2.1
def jolts(t,on=1.):
    """the shock of each foot going up through the body: short, dies away in a tenth of a second"""
    z=p=r=0.
    for a,sd in STR:
        q=t-a
        if 0<=q<.45: e=math.exp(-q/.075); z+=-.013*e*math.sin(2*pi*7.5*q); p+=-.55*e*math.sin(2*pi*6.8*q+.3); r+=sd*.35*e*math.sin(2*pi*5.5*q)
    for a,m in ((FALL,1.7),(FALL-.22,.8)):
        q=t-a
        if 0<=q<.6: e=math.exp(-q/.10); z+=-.022*m*e*math.sin(2*pi*5.5*q); p+=-1.6*m*e*math.sin(2*pi*5.*q); r+=1.1*m*e*math.sin(2*pi*4.*q)
    return z*on,p*on,r*on
HEAD=[(-1,1,0)]
def heading(t): return float(lerpk(t,[(0,0,[0.]),(OUT-.30,.55,[-66.]),(FALL-.05,.75,[-9.]),(GO+.2,.8,[-3.]),(5.6,1.2,[1.]),(8.,1.5,[-1.])])[0])          # the way his body faces
# ---- where he looks: yaw, pitch, roll, focal length ----
GZ=[(0,0,(15,5,0,1080)),(HIT+.02,.35,(17,7.5,.5,1240)),(MIR,.17,(36,10.,1.0,1280)),(GRAB+.05,.15,(47,-44,5.,850)),(HANDLE+.08,.17,(-46,-24,-4.,800)),(DOOR+.10,.24,(-74,-17,-7.,770)),(OUT+.26,.26,(-58,-36,-9.,770)),(FALL-.16,.28,(-26,-50,5.,770)),(UP-.12,.34,(-6,-27,-3.,780)),(UP+.24,.27,(94,3,3.,900)),(4.60,.29,(1,-7,-1.5,790)),
    (LOOK1,.40,(158,-4.5,4.,900)),(LOOK1+.34,.45,(162.5,-3.0,3.,1650)),(6.00,.40,(170,-4.3,2.,2900)),(BACK1,.38,(-2,-13,-2.,790)),(PUD-.22,.24,(-3,-31,1.,790)),(PUD+.18,.30,(1,-5.,0,800)),(LIGHTS+.10,.35,(-3,-12,0,790)),(LOOK2,.38,(163,-3.,3.5,900)),(LOOK2+.38,.34,(170,-1.2,2.,1250)),(BACK2,.36,(1,-9,-2.,790)),(11.55,.5,(-1,-3,0,800))]
def gaze(t):
    v=lerpk(t,GZ); w=v.copy(); r=runk(t); ph=2*pi*phase(t); z,p,ro=jolts(t); st=1-r
    v[0]+=r*(1.5*math.sin(ph+.6))+.5*noise(t,.45,1)+r*.7*noise(t,1.1,2)+st*(.35*noise(t,3.3,5)); v[1]+=r*(.85*math.cos(2*ph+1.1))+p+.4*noise(t,.5,3)+st*.30*noise(t,3.9,6)+r*.5*noise(t,1.3,4); v[2]+=r*(1.25*math.sin(ph+.1))+ro+.4*noise(t,.35,7)
    k=float(np.clip(1150/w[3],.38,1)); v[:3]=w[:3]+(v[:3]-w[:3])*k                       # the more closely he looks at something, the calmer his eyes hold it
    return v
def eye(t):
    p=path(t); r=runk(t); ph=phase(t); h=heading(t); z,_,_=jolts(t); R=np.array([math.cos(rad(h)),-math.sin(rad(h)),0]); F=np.array([math.sin(rad(h)),math.cos(rad(h)),0]); zz=PELV(ph)+.50*math.cos(.17)+.235; p[2]=p[2]*(1-r)+r*zz+z; p=p+R*(.018*r*math.sin(2*pi*ph+.2))+F*(.010*r*math.sin(4*pi*ph)); s=1-r; k=ease(t,GRAB,.08)*(1-ease(t,OUT,.3)); return p+s*np.array([.002*noise(t,3.1,1),.002*noise(t,2.7,2),.0025*noise(t,3.6,3)])+k*np.array([.010*noise(t,4.2,8),.012*noise(t,3.7,9),.006*noise(t,5.,4)])
def lean(t): return float(lerpk(t,[(0,0,[.33]),(GRAB,.12,[.40]),(HANDLE,.3,[.18]),(OUT-.1,.35,[-.45]),(FALL-.28,.3,[-1.12]),(UP,.45,[-.52]),(GO+.05,.8,[-.17])])[0])                    # torso against the vertical: + leans back, - forward
def torso(t):
    """middle of the shoulders, lean, heading of the chest, side tilt, pelvis"""
    e=eye(t); h=heading(t); L=lean(t); r=runk(t); ph=2*pi*phase(t); g=gaze(t)[0]; d=(g-h+180)%360-180; tw=r*(7.*math.sin(ph))+.22*np.clip(d,-150,150)*ease(t,OUT,.4)+.10*np.clip(d,-60,60)*(1-ease(t,OUT,.4)); hh=h+tw; F=np.array([math.sin(rad(hh)),math.cos(rad(hh)),0.]); a=-L; Fb=np.array([math.sin(rad(h)),math.cos(rad(h)),0.])
    nk=ease(t,OUT-.1,.4)*(1-ease(t,GO,.6)); sh=e-F*(.085+.10*nk)-np.array([0,0,.235-.09*nk]); pel=sh-Fb*(.50*math.sin(a))-np.array([0,0,.50*math.cos(a)]); return dict(sh=sh,L=L,h=hh,hb=h,roll=rad(1.8)*r*math.sin(ph),pel=pel)
# ---- the lamps ----
def hazard(t): x=((t+.18)*1.42)%1.; return float(ss(x/.10)*(1-ss((x-.50)/.14)))
def headl(t): k=ease(t,LIGHTS,.09); fl=1-.75*math.exp(-((t-LIGHTS-.13)/.03)**2); return k*fl if t>LIGHTS else 0.
def cary(t): return float(np.interp(t,[0,9.35,10.2,11.,12.8,14.],[0,0,.9,3.2,11.5,18.]))                                                 # his own car starts to roll
def dooropen(t):
    q=ease(t,DOOR-.02,.42)*64.; q+=3.5*math.exp(-max(0,t-DOOR-.42)/.12)*math.sin(max(0,t-DOOR-.42)*26); k=ease(t,SLAM-.42,.44); k=k*k; return float(q*(1-k)) if t<SLAM+.02 else 0.
if __name__=='__main__':
    T=np.arange(N)/FPS; E=np.array([eye(t) for t in T]); G=np.array([gaze(t) for t in T]); v=np.linalg.norm(np.diff(E,axis=0),axis=1)*FPS; w=np.abs(np.diff(G[:,:2],axis=0)).max(1)*FPS
    for i in range(0,N,10): print(f'{T[i]:5.2f} eye {E[i].round(2)} yaw {G[i,0]:6.1f} pitch {G[i,1]:5.1f} f {G[i,3]:5.0f} speed {v[min(i,N-2)]:.1f} turn {w[min(i,N-2)]:5.0f} pelvis {torso(T[i])["pel"].round(2)}')
    print('top speed',v.max().round(1),'fastest look',w.max().round(),'deg/s; steps',[(round(a,2),s) for a,s in STR][:30]); print('eye height in the run',E[T>5][:,2].min().round(3),E[T>5][:,2].max().round(3))
