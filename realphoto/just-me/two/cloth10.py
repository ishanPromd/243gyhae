"""the coat as numbers: how it hangs on the bones and how firmly"""
from man import *
class CS(Skin):
    def __init__(s,c): s.V=c['V']; s.o=c['o']; s.w=c['w']; s.L=[s.V-JH[s.o[:,i]] for i in range(s.o.shape[1])]
_s=lambda x,a,b:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def pinw(c):
    """0: falls free, 1: sewn to the body. shoulders and collar carry it, the skirt and the lower sleeves hang"""
    V=c['V']; z=V[:,2]; arm=np.clip(c['arm'],0,1); hd=np.clip(c['head'],0,1); t=1-arm; torso=(.10+.12*_s(z,.95,1.20)+.20*_s(z,1.36,1.50))*(1-_s(z,1.60,1.68)); sl=.07+.12*_s(z,1.36,1.47)
    for q in SS: a=ARM[q]; r=(V-a['w'])@a['fa']; o=np.linalg.norm((V-a['w'])-r[:,None]*a['fa'],axis=1); sl=np.where((o<.13)&(V[:,0]*(1 if q=='l' else -1)>.25),np.maximum(sl,.45*_s(r,-.045,.015)),sl)       # the cuffs are tight round the gloves
    w=t*(torso*(1-hd)+.55*hd)+arm*sl; return np.clip(np.where(z<.95,.010+.09*_s(z,.70,.95),w),0,1)
g_=lambda *k:W0[:,[i for i,n in enumerate(BN) if n.startswith(k)]].sum(1)
def touchbody():
    """a lighter body to touch: no fingers, toes, inside of the mouth -> points, faces"""
    bad=g_('finger','toe','tongue','eye','oris','oculi','orbicularis','levator','special','risorius','temporalis')>.5; F=F0[~bad[F0].any(1)]; u,i=np.unique(F,return_inverse=True); return u,i.reshape(F.shape)
