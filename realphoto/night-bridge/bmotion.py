"""One place for every moment of the bridge video. Seconds. Used by the picture and by the sound."""
import numpy as np
FPS=30
# who, start, length, caption
LINES=[('a1','man',.30,1.46,"Watch the lights on the bridge."),('a2','man',2.80,3.17,"There. Every night.|One by one."),('a3','man',8.15,.41,"Who's that?"),('a4','man',15.42,.50,"Whoa!"),
       ('s1','str',17.75,2.10,"Sorry. Is your dog friendly?"),('a5','man',20.60,1.87,"Ha, yeah... yeah,|he's friendly."),('s2','str',23.70,.95,"Mine isn't."),('s3','str',31.60,.62,"Good boy.")]
FAR,LEFT,MID=2.50,4.45,9.30                                   # the lamps die one by one
SEEN1=6.55                                                   # a figure under the middle lamp
CLOSE1=10.05                                                 # the near lamps blink and he is closer
CLOSE2=11.85                                                 # and closer
DARK=12.75                                                   # the last lamps
TORCH=15.20                                                  # the phone light: he is right here
TILT=25.15                                                   # the phone follows the lead down
PRINTS=[27.00,27.62,28.18,28.68,29.12,29.50,29.82]           # paw prints, nearer each time
SNAP=30.12; CUT=30.30; DUR=34.20; N=int(round(CUT*FPS)); NT=int(round(DUR*FPS)); N0=int(round((TORCH-.05)*FPS))
def dying(t0,t): return 1. if t<t0 else (0. if t>t0+.30 else [.15,.9,.05,.55,0,0][min(5,int((t-t0)/.05))])
def lamp(t):
    n=dying(DARK,t); m=dying(MID,t)
    if SEEN1-.16<t<SEEN1: m=0.
    if CLOSE1-.17<t<CLOSE1 or CLOSE2-.15<t<CLOSE2: n=0.
    if any(a<t<a+.07 for a in (9.62,9.80,11.30,11.52,12.40)): n*=.25
    return (n,m,dying(LEFT,t),dying(FAR,t))
def who(t):                                                  # crop x, y of his feet in the photo, metres away
    if t<SEEN1-.16 or t>DARK+.3: return None
    if t<SEEN1: return None
    if t<CLOSE1-.17: return (688,650,25.6)
    if t<CLOSE1: return None
    if t<CLOSE2-.15: return (768,756,13.9)
    if t<CLOSE2: return None
    return (806,905,7.85)
def torch(t):
    d=t-TORCH; return 0. if d<0 else (.55 if d<.034 else 1.)
def fear(t): return float(np.interp(t,[0,2.4,4.5,6.5,8.2,9.3,10.05,11.85,12.75,12.9,14.9,15.2,16.6,17.7,20.4,21.2,23.5,24.8,26.5,28.2,30.1,30.3,34],[.05,.10,.16,.30,.36,.42,.70,.85,.90,.55,.62,1.,.92,.70,.55,.22,.14,.45,.62,.85,1.,0,0]))
# ---- the hand holding the phone ----
def noise(seed,f0,f1,n=24):
    r=np.random.default_rng(seed); f=np.exp(r.uniform(np.log(f0),np.log(f1),n)); p=r.uniform(0,6.283,n); a=(f/f0)**-.9; a/=np.sqrt((a**2).sum()/2); return lambda t:float((a*np.sin(6.283*f*t+p)).sum())
SL=[noise(i,.12,1.2) for i in range(6)]; FA=[noise(9+i,2.5,9.) for i in range(3)]
def st(t,t0,f=1.6,z=.45):
    d=t-t0
    if d<=0: return 0.
    w=np.sqrt(1-z*z); return float(1-np.exp(-z*6.283*f*d)*(np.cos(6.283*f*w*d)+z/w*np.sin(6.283*f*w*d)))
ease=lambda t,a,b:(lambda x:x*x*(3-2*x))(float(np.clip((t-a)/(b-a),0,1)))
STEPS=[15.56,15.80,16.10,16.45,28.05,28.95,29.62]                              # stumbling back
def look(t):
    """yaw (+ right), pitch (+ up), roll in degrees"""
    k=float(np.interp(t,[0,6.5,8,10,10.2,11.8,12.8,14.8,15.2,15.4,16.8,18,20.6,22,24.8,26.5,29.8,30.3],[.18,.20,.28,.45,.8,.9,1.,.9,1.,2.4,1.9,1.2,1.,.45,.4,.7,1.2,1.6]))
    y=.55*SL[0](t)+.10*k*FA[0](t); p=.45*SL[1](t)+.10*k*FA[1](t); r=.6*SL[2](t)+.10*k*FA[2](t)+.8
    y+=2.6-1.0*st(t,SEEN1+.35,1.2,.6); p+=-4.2+.8*st(t,SEEN1+.35,1.2,.6)
    y+=.9*(st(t,CLOSE1+.12,2.2)-st(t,CLOSE1+.42,1.3)); p+=1.5*(st(t,CLOSE1+.12,2.4)-st(t,CLOSE1+.40,1.3)); p+=.9*(st(t,CLOSE2+.10,2.6)-st(t,CLOSE2+.36,1.4)); r+=1.2*(st(t,CLOSE2+.10,2.2)-st(t,CLOSE2+.4,1.3))
    p+=-1.2*ease(t,13.2,14.4)+1.2*ease(t,14.7,15.1)
    e=TORCH+.13; p+=6.5*st(t,e,3.2,.42)-12.5*st(t,e+.26,2.0,.5)+7.4*st(t,e+.80,1.3,.6); y+=-6*st(t,e,3.,.45)+11*st(t,e+.30,2.,.5)-7.2*st(t,e+.90,1.2,.6); r+=-7*st(t,e,3.2,.42)+11*st(t,e+.30,2.1,.5)-4.4*st(t,e+.85,1.4,.55)
    for s in STEPS: d=t-s; p+=0 if d<0 else -1.1*np.exp(-d*9)*np.sin(d*40)
    p+=.5*np.sin((t-20.7)*24)*np.exp(-((t-21.3)/.5)**2)                                         # he laughs, the phone laughs
    p+=1.2*ease(t,16.6,17.6); a=ease(t,TILT,TILT+1.25); p+=-34*a; y+=(-1.5-2.*ease(t,TILT+.2,TILT+1.4))*a; p+=-19*ease(t,27.3,29.9); y+=-2.*ease(t,27.3,29.9)
    e=SNAP; p+=9*st(t,e,4.,.4); y+=9*st(t,e+.02,3.5,.4); r+=-9*st(t,e,3.6,.4)
    return y,p,r
def dist(t):
    """how far the phone is from him once the light is on: 1.25 m, then he stumbles back"""
    return .98+.56*st(t,TORCH+.24,1.1,.75)+.36*st(t,TORCH+.62,1.0,.8)+.15*st(t,TORCH+1.05,.9,.85)+.26*st(t,27.85,1.1,.8)+.24*st(t,28.75,1.1,.8)+.22*st(t,29.45,1.2,.8)
def eye(t):
    b=sum(0 if t<s else .035*np.exp(-(t-s)*7)*np.sin((t-s)*26) for s in STEPS); return np.array([.10*SL[3](t)*.12+.02+.05*st(t,TORCH+.3,1.6,.5),1.47+.010*SL[4](t)+b,dist(t)+.010*SL[5](t)])
