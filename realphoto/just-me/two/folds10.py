"""folds of a wet raincoat: how far (0..1) every point of the coat stands out, in the rest shape of the coat, so that the folds stick to the cloth.
Sleeves buckle in a diamond pattern where the elbow bends and bunch up at the wrist; the back and chest pull away from the armpits; the hood has a seam and hangs in folds at the neck"""
import numpy as np,man as MN
nz=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def smooth(seed,P,L):
    """a soft random field, about L long"""
    r=np.random.default_rng(seed); o=0
    for _ in range(7): d=nz(r.normal(size=3)); o=o+np.sin(P@d*2*np.pi/(L*r.uniform(.8,1.5))+r.uniform(0,7))
    return o/2.65
crest=lambda f,p=2.4:(.5+.5*np.cos(2*np.pi*f))**p
class Folds:
    def __init__(s,c):
        V=np.asarray(c['V'],float); n=len(V); s.A={}; s.n=n; arm=np.asarray(c['arm'],float); side=np.sign(V[:,0]); hood=np.asarray(c['head'],float)
        for q,sg in (('l',1),('r',-1)):
            M=MN.ARM[q]; a,e,w=[np.asarray(M[k],float) for k in 'aew']; ua,fa=nz(np.array(M['ua'])),nz(np.array(M['fa'])); u=(V-e)@ua; f=(V-e)@fa; fore=f>-u*0+np.where(u>0,0,1e9)*0
            up=np.linalg.norm(V-e-np.minimum(u,0)[:,None]*ua,axis=1)<np.linalg.norm(V-e-np.maximum(f,0)[:,None]*fa,axis=1); al=np.where(up,np.minimum(u,0),np.maximum(f,0)); ax=np.where(up[:,None],ua,fa); c0=e+al[:,None]*ax; r=nz(V-c0-((V-c0)*ax).sum(1)[:,None]*ax); inn=nz(fa-ua); inn=nz(inn-(ax@inn)[:,None]*ax); hin=np.cross(ax,inn); cs,sn=(r*inn).sum(1),(r*hin).sum(1); th=np.arctan2(sn,cs)
            wi=(1+cs)/2; j=.30*smooth(3+sg,V,.10); amp=.55+.45*smooth(11+sg,V,.07); lam=.040+.022*(1-wi)
            dia=np.maximum(crest(al/.062+th/np.pi*.95+j),crest(al/.062-th/np.pi*.95+j*.8+.37)); ring=crest(al/lam+j)
            el=np.exp(-(al/.095)**2)*(.30+.70*wi)*(.55*ring+.60*dia)*np.clip(amp,.15,1.2)
            Lf=np.linalg.norm(w-e); cu=np.exp(-((al-Lf*.93)/.055)**2)*(~up)*crest(al/.030+.5*j+.12*np.sin(th))*np.clip(amp,.2,1.2)
            tw=np.where(up,np.clip(1.15-abs(al)/.36,.25,1),1.)*crest(al/.105+th/np.pi*.9*sg+1.3*j,3.)*np.clip(amp,0,1.2)*np.clip(abs(al)/.08,0,1)
            on=(side==sg)&(np.linalg.norm(V-c0,axis=1)<.17)&((arm>.35)|(al>-.24)); s.A[q]=(np.where(on,el,0),np.where(on,.62*cu+.50*tw,0))
        used=sum((x>0)|(y>0) for x,y in s.A.values())>0; o=np.zeros(n)
        for q,sg in (('l',1),('r',-1)):
            p=np.asarray(MN.ARM[q]['a'],float)+[0,0,-.13]; d=V-p; R=np.linalg.norm(d,axis=1); an=np.arctan2(d[:,2],-sg*d[:,0]); o=np.maximum(o,np.exp(-(R/.20)**2)*crest(an*1.5+.5*smooth(21,V,.14),2.6)*.75)
        z=V[:,2]; o=np.where(z>1.42,0,o); hd=np.clip((z-1.50)/.04,0,1); ang=np.arctan2(V[:,0],-V[:,1])
        neck=np.exp(-((z-1.525)/.045)**2)*crest(z/.036+.35*np.sin(2*ang)+.45*smooth(31,V,.12),1.8)
        seam=hd*np.exp(-(V[:,0]/.011)**2)*(V[:,1]>V[hood>.5,1].min()+.03 if (hood>.5).any() else True); drape=hd*crest(ang*1.6+z/.16+.7*smooth(41,V,.16),2.2)*.55
        s.base=np.clip(np.where(used,o*0,o)+.95*neck+.55*seam+drape,0,1.)
    def __call__(s,P,IX):
        o=s.base.copy()
        for q in 'lr':
            u=nz(P[IX['lowerarm_'+q]]-P[IX['upperarm_'+q]]); f=nz(P[IX['hand_'+q]]-P[IX['lowerarm_'+q]]); b=np.clip((np.degrees(np.arccos(np.clip(u@f,-1,1)))-8)/60,.15,1.); e,r=s.A[q]; o=np.maximum(o,np.clip(e*(.25+.95*b)+r,0,1))
        return o
