"""Timing of "He only moves when the lights go out": lamps, the cameraman's steps and hands, where the other one stands. Picture and sound both read this."""
import numpy as np
FPS=30; DUR=20.0; N=int(DUR*FPS); END=18.97
FAR,LEFT=2.92,4.30; B1=(6.90,7.32); MID=8.90; B2=((12.38,12.47),(12.60,13.05)); NEAR=13.80; TORCH=15.62; BREATH=17.25; TURN=18.34
HOOK=(0.,3.05,"He only moves when|the lights go out.")
ss=lambda x,a,b:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1))
def lamp(t):
    """near pair, middle, left, far"""
    def dying(t0): return 1. if t<t0 else 0. if t>t0+.30 else [.15,.9,.05,.55,0,0][min(5,int((t-t0)/.05))]
    n=dying(NEAR); m=dying(MID)
    if B1[0]<=t<B1[1]: m=0. if not 6.96<t<7.01 else .35
    if any(a<=t<b for a,b in B2): n=0.
    if 11.70<t<11.77 or 13.42<t<13.47: n*=.35
    return (round(n,3),round(m,3),dying(LEFT),dying(FAR))
torch=lambda t:0. if t<TORCH else [.25,.9][int((t-TORCH)*30)] if t<TORCH+.066 else 1.
# ---- the cameraman ----
CAD=1.84; STEPS=[.20+i/CAD for i in range(6)]+[3.56,4.38,9.92,10.36,10.86,13.34,13.66,18.50]; BACKW=9.
_t=np.arange(0,DUR+1,.01); _v=1.10*ss(_t,-.6,.3)*(1-.55*ss(_t,2.9,3.4))*(1-ss(_t,4.0,4.75))*(1+.17*np.cos(2*np.pi*CAD*(_t-.36))*(_t<3.2))-.62*ss(_t,9.75,9.95)*(1-ss(_t,10.8,11.15))-1.1*ss(_t,13.18,13.3)*(1-ss(_t,13.6,13.85)); _z=-.55+np.cumsum(_v)*.01
def noise(seed,f0,f1,n=24):
    r=np.random.default_rng(seed); f=np.exp(r.uniform(np.log(f0),np.log(f1),n)); p=r.uniform(0,6.283,n); a=(f/f0)**-.9; a/=np.sqrt((a**2).sum()/2); return lambda t:float((a*np.sin(6.283*f*t+p)).sum())
SL=[noise(i+40,.10,.9) for i in range(5)]; TR=[noise(60+i,3.,10.) for i in range(3)]
gait=lambda t:float(ss(t,-.6,.3)*(1-.45*ss(t,2.9,3.4))*(1-ss(t,4.1,4.9))+.7*ss(t,9.75,9.95)*(1-ss(t,10.85,11.2)))
def heel(t):
    k=0.
    for i,s in enumerate(STEPS):
        d=t-s
        if 0<d<.5: k+=(1.35 if s>9 else 1.)*np.exp(-d*13)*np.sin(d*2*np.pi*7.5)*(1 if i%2 else -1.)
    return k
def pos(t):
    """metres from the tripod of the photo: right, up, forward"""
    g=gait(t); p=2*np.pi*CAD*(t-.20); return np.array([.14+.026*g*np.sin(p/2)+.02*SL[3](t)+.30*ss(t,.5,4.5), .024*g*np.cos(p+.5)+.006*SL[4](t)-.014*abs(heel(t)), float(np.interp(t,_t,_z))])
fear=lambda t:float(np.interp(t,[0,2.9,4.3,7.3,7.5,8.9,9.3,11.2,12.4,13.05,13.3,14.6,15.6,16.6,17.3,17.6,18.3,18.6,20],[.2,.3,.55,.6,1.25,1.0,1.7,1.0,1.1,1.5,2.5,1.3,1.7,1.25,1.0,.55,.6,3.,3.]))
def spring(t,t0,f=1.6,z=.45):
    d=t-t0
    if d<=0: return 0.
    w=2*np.pi*f; q=np.sqrt(1-z*z); return 1-np.exp(-z*w*d)*(np.cos(w*q*d)+z/q*np.sin(w*q*d))
def look(t):
    """yaw, pitch, roll in degrees, relative to the photo's axis"""
    g=gait(t); p=2*np.pi*CAD*(t-.20); h=heel(t); F=fear(t)*(1+1.9*float(ss(t,4.7,5.6)*(1-ss(t,9.2,9.7)))); S=spring
    y=.75*SL[0](t)+.80*g*np.sin(p/2+.7)+.55*abs(h)*np.sign(np.sin(p/2))+.060*F*TR[0](t); q=.55*SL[1](t)+.52*g*np.cos(p+1.1)-.80*h*(1 if h>0 else .6)+.060*F*TR[1](t); r=.8*SL[2](t)+1.15*g*np.sin(p/2+.2)+.36*h+.05*F*TR[2](t)+.6
    y+=1.0-1.3*S(t,3.1,.8,.7)-.9*S(t,4.9,.7,.8)*1.; q+=-5.2+1.5*S(t,3.0,.8,.7)+.4*S(t,4.9,.7,.8)
    y+=.5*(S(t,7.36,2.6,.35)-S(t,7.55,1.3,.7)); q+=1.1*(S(t,7.36,2.8,.35)-S(t,7.52,1.4,.7))                          # he is under the lamp
    y+=1.6*S(t,9.25,1.2,.6); q+=-1.0*S(t,9.25,1.2,.6)-.4*S(t,11.2,.6,.9)
    q+=3.6*(S(t,13.10,3.2,.40)-S(t,13.36,1.5,.55)); y+=-2.4*(S(t,13.10,2.9,.42)-S(t,13.40,1.4,.6)); r+=-3.6*(S(t,13.11,2.9,.4)-S(t,13.42,1.5,.5))   # far too near
    q+=-5.5*S(t,14.9,.7,.8)+1.2*S(t,15.7,1.6,.5); y+=2.0*S(t,15.05,.9,.7)-6.5*S(t,15.95,.95,.72)+9.5*S(t,16.62,.80,.78)-3.0*S(t,17.2,.7,.9); q+=1.6*S(t,16.5,.8,.8)       # thumb on the torch, then he searches
    k=float(ss(t,TURN,TURN+.40))**1.15; y+=99*k+4*S(t,18.72,3.4,.4); q+=11.5*float(ss(t,TURN+.05,TURN+.38))+5*S(t,18.74,4.,.4); r+=7*np.sin(np.pi*min(1.,max(0.,(t-TURN)/.42)))-10*S(t,18.73,3.6,.42)
    return y,q,r
zoom=lambda t:1+.95*float(ss(t,4.95,6.15))*(1-float(ss(t,9.22,9.60)))+.18*float(ss(t,7.75,8.35))*(1-float(ss(t,9.22,9.60)))
# ---- the other one. He is never seen moving. x, z, tilt of the head (deg), turn of the body
def him(t):
    if t<LEFT+.30: return (-1.35,33.,0.)
    if t<B1[0]: return (-.52,28.6,0.)
    if t<B1[1]: return None
    if t<MID+.15: return (-.02,23.9,5.)
    if t<MID+.30: return (.08,21.3,5.)
    if t<10.62: return None
    if t<B2[0][0]: return (.62,17.9,5.)
    if t<B2[0][1]: return None
    if t<B2[1][0]: return (.62,17.9,9.)
    if t<B2[1][1]: return None
    if t<NEAR+.30: return (1.02,10.35,13.)
    return None
BEHIND=(108.,.86)                                 # degrees to the right, metres: he has walked round
WHO=[(9.18+i*.262,(.1,21.-i*.72)) for i in range(6)]          # steps heard in the dark: time, where
ROUND=[(14.18,(1.0,7.4)),(14.72,(1.6,5.2)),(15.22,(2.0,3.6))]
