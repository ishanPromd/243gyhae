"""Timing of the walking test: the cameraman's steps, the lamps, the other man. Picture and sound both read this."""
import numpy as np
FPS=30; DUR=12.0; N=int(DUR*FPS)
FAR,LEFT,MID=1.75,3.25,5.05; NEAR=9.15; BACK=10.42; GONE=10.72; END=10.95
ss=lambda x,a,b:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
def lamp(t):
    def dying(t0): return 1. if t<t0 else 0. if t>t0+.30 else [.15,.9,.05,.55,0,0][min(5,int((t-t0)/.05))]
    n=dying(NEAR); m=dying(MID)
    if 8.48<t<8.56 or 8.86<t<8.93: n*=.25
    if 4.62<t<4.70: m*=.2
    if BACK<=t<GONE: n=[.7,1.,.9,1.,.35,1.,1.,.2,.6][min(8,int((t-BACK)/.034))]
    return (n,m,dying(LEFT),dying(FAR))
# ---- the cameraman ----
CAD=1.84; STEPS=[.22+i/CAD for i in range(11)]+[6.36,9.62,9.98]; STOP=5.9                       # heel strikes
_t=np.arange(0,DUR+1,.01); _v=1.16*ss(_t,-.6,.3)*(1-ss(_t,5.25,6.35))*(1+.16*np.cos(2*np.pi*CAD*(_t-.22-.16)))-.95*ss(_t,9.5,9.65)*(1-ss(_t,10.0,10.3)); _z=-.45+np.cumsum(_v)*.01
def noise(seed,f0,f1,n=24):
    r=np.random.default_rng(seed); f=np.exp(r.uniform(np.log(f0),np.log(f1),n)); p=r.uniform(0,6.283,n); a=(f/f0)**-.9; a/=np.sqrt((a**2).sum()/2); return lambda t:float((a*np.sin(6.283*f*t+p)).sum())
SL=[noise(i+40,.10,.9) for i in range(5)]; TR=[noise(60+i,3.,10.) for i in range(3)]
gait=lambda t:float(ss(t,-.6,.3)*(1-ss(t,5.4,6.4))+.8*ss(t,9.5,9.6)*(1-ss(t,10.0,10.35)))
def heel(t):
    k=0.
    for i,s in enumerate(STEPS):
        d=t-s
        if 0<d<.5: k+=(1.25 if s>9 else 1.)*np.exp(-d*13)*np.sin(d*2*np.pi*7.5)*(1 if i%2 else -1.)
    return k
def pos(t):
    """metres from the tripod of the photo: right, up, forward"""
    g=gait(t); p=2*np.pi*CAD*(t-.22); return np.array([.14+.022*g*np.sin(p/2)+.02*SL[3](t)+.35*ss(t,1,6), .020*g*np.cos(p+.5)+.006*SL[4](t)-.012*abs(heel(t))+.0, float(np.interp(t,_t,_z))])
fear=lambda t:float(np.interp(t,[0,4.9,5.3,6.6,8.4,9.2,9.45,10.4,10.5,12],[.25,.3,.7,.8,1.,1.5,2.4,1.8,3.,3.]))
def spring(t,t0,f=1.6,z=.45):
    d=t-t0
    if d<=0: return 0.
    w=2*np.pi*f; q=np.sqrt(1-z*z); return 1-np.exp(-z*w*d)*(np.cos(w*q*d)+z/q*np.sin(w*q*d))
def look(t):
    """yaw, pitch, roll in degrees, relative to the photo's axis"""
    g=gait(t); p=2*np.pi*CAD*(t-.22); h=heel(t); F=fear(t)
    y=.75*SL[0](t)+.62*g*np.sin(p/2+.7)+.45*abs(h)*np.sign(np.sin(p/2))+.055*F*TR[0](t); q=.60*SL[1](t)+.42*g*np.cos(p+1.1)-.62*h*(1 if h>0 else .6)+.055*F*TR[1](t); r=.75*SL[2](t)+.95*g*np.sin(p/2+.2)+.30*h+.045*F*TR[2](t)+.5
    y+=1.6-1.1*spring(t,3.7,.9,.7); q+=-6.4+1.5*spring(t,3.6,.8,.7)+1.4*spring(t,5.6,1.,.6)
    z=zoom(t); y+=(-2.05)*(z-1); q+=(1.75)*(z-1)                                                              # he aims the zoom at the figure
    q+=1.8*spring(t,9.38,2.6,.4)-3.6*spring(t,9.60,1.8,.5)+2.4*spring(t,10.1,1.3,.6); y+=-2.4*spring(t,9.40,2.4,.45)+3.6*spring(t,9.66,1.8,.5)-1.0*spring(t,10.05,1.4,.6); r+=-3.*spring(t,9.4,2.4,.42)+4.4*spring(t,9.68,1.8,.5)-1.6*spring(t,10.1,1.4,.6)
    q+=5.*spring(t,BACK+.13,4.2,.40); y+=-4.*spring(t,BACK+.14,3.9,.4); r+=-5*spring(t,BACK+.14,3.6,.4)
    return y,q,r
def zoom(t): return 1+1.05*float(ss(t,6.75,7.75))*(1-float(ss(t,9.30,9.62)))+.12*float(ss(t,7.9,8.4))*(1-float(ss(t,9.30,9.62)))      # two fingers on the screen
# ---- the other man: distance from the tripod along the bridge, walking phase in steps ----
WALK=(2.6,7.95)                                    # visible from .. stands still
def man(t):
    """right, distance, steps taken, how much he is walking; None when nobody can be seen"""
    if BACK-.02<=t<END: return dict(x=.62,z=9.35,ph=.0,g=0.,still=True)
    if t<WALK[0] or t>NEAR+.28: return None
    return dict(x=None,z=None,t=min(t,WALK[1]+.35),g=float(1-ss(t,WALK[1]-.35,WALK[1]+.35)),still=False)
