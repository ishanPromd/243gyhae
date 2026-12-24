"""the real road photo seen from the driver's seat, the car parked on the right shoulder -> road.npz (what it is made of, how far, how every lamp lights it)"""
import numpy as np,cv2,sys
CW,CH,CF,RH=1400,2300,880.,1230; YAW,PIT=np.radians(3),np.radians(-15); EY=1.225; X0=3.0          # X0: how far right of the photo's camera we stand
G=lambda x,s:cv2.GaussianBlur(x,(0,0),s); ss=lambda x,a,b:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); COL=lambda *c:np.array(c,'f4'); LED=COL(.86,1.0,1.16); AMB=COL(1.0,.235,.022)
y,x=np.mgrid[0:RH,0:CW].astype('f4'); u=(x+.5-CW/2)/CF; v=-(y+.5-CH/2)/CF
def rays(u,v):
    n=np.sqrt(u*u+v*v+1); a,b,c=u/n,v/n,1/n; b,c=b*np.cos(PIT)+c*np.sin(PIT),-b*np.sin(PIT)+c*np.cos(PIT); a,c=a*np.cos(YAW)+c*np.sin(YAW),-a*np.sin(YAW)+c*np.cos(YAW); return np.stack([a,b,c],-1).astype('f4')
d=rays(u,v)
def ground(d): return np.where(d[...,1]<-.0035,EY/np.maximum(-d[...,1],.0035),1e4)
def project(P):
    """3D (right, up, ahead; from the eye) -> canvas pixel"""
    a,b,c=[np.asarray(P)[...,i] for i in range(3)]; a,c=a*np.cos(YAW)-c*np.sin(YAW),a*np.sin(YAW)+c*np.cos(YAW); b,c=b*np.cos(PIT)-c*np.sin(PIT),b*np.sin(PIT)+c*np.cos(PIT); return CW/2-.5+CF*a/c,CH/2-.5-CF*b/c
def beam(n):
    az=np.degrees(np.arctan2(n[...,0],n[...,2])); el=np.degrees(np.arcsin(np.clip(n[...,1],-1,1))); edge=-.6+np.clip(az-1,0,12)*.16; low=ss(-(el-edge),-.5,.7); return np.exp(-(az/19)**2)*(low*(.030+1.0*np.exp(-((el-edge+.9)/1.35)**2)+.14*np.exp(-((el-edge+3.)/4.5)**2))+.012)+.006*np.exp(-(az/60)**2)
HL=[(.15+q*.68,-.60,2.15) for q in (-1,1)]; HZ=[(.15+q*.88,-.58,2.05) for q in (-1,1)]
if __name__=='__main__':
    P=((cv2.imread('road.png')[...,::-1]/255.)**2.2).astype('f4'); h,w=P.shape[:2]; fw=np.radians(90.4); g=ground(d); xl,xr=-7.6-X0,8.8-X0; wl=np.where(d[...,0]<-.002,xl/np.minimum(d[...,0],-.002),1e4); wr=np.where(d[...,0]>.002,xr/np.maximum(d[...,0],.002),1e4); wa=np.minimum(wl,wr); D=np.minimum(np.minimum(g,wa),400.); Pt=d*D[...,None]
    Q=Pt+COL(X0,EY-1.25,0); far=(D>=399)[...,None]; Q=np.where(far,d*400,Q); a=Q[...,0]*np.cos(fw)+Q[...,2]*np.sin(fw); c=-Q[...,0]*np.sin(fw)+Q[...,2]*np.cos(fw); lo=np.arctan2(a,c); la=np.arcsin(np.clip(Q[...,1]/np.linalg.norm(Q,axis=-1),-1,1)); a=np.clip(cv2.remap(P,((lo/(2*np.pi)+.5)*w-.5).astype('f4'),((.5-la/np.pi)*h-.5).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP),1e-4,1).astype('f4')
    Y=a@COL(.2126,.7152,.0722); sky=((Y>.17)&(d[...,1]>.004)&(a[...,2]/a[...,1]>.62)).astype('f4'); sky=np.clip(G(sky,.9),0,1); sky[d[...,1]>.80]=1; veg=(wa<g)|(d[...,1]>-.0035)
    ill=G(np.log(Y+1e-3)*(1-sky),40)/np.maximum(G(1-sky,40),.03); al=np.clip(a/np.exp(ill)[...,None]*.16,.004,.75); lum=al@COL(.2126,.7152,.0722); al=lum[...,None]*.42+al*.58
    # paint: a worn white edge line, a broken centre line
    gx,gz=Pt[...,0]+X0,Pt[...,2]; rn=np.random.default_rng(5); wear=cv2.resize(G(rn.normal(size=(400,400)).astype('f4'),1.6),(1600,1600)); wear/=wear.std(); wm=cv2.remap(wear,((gx*70)%1600).astype('f4'),((gz*22)%1600).astype('f4'),cv2.INTER_LINEAR); px=np.maximum(gz/CF,.004); ln=lambda c,wd:np.clip((wd/2-np.abs(gx-c))/px+.5,0,1); L=ln(2.05,.12)*.8+ln(-3.45,.12)*.7+ln(-.72,.11)*(ss(np.abs((gz+3)%9.0-3.),-1.7,-1.5)*0+((gz+3)%9.<3.2))*.8; L=L*(~veg)*np.clip(.72+.35*wm,0,1); al=al*(1-L[...,None])+L[...,None]*COL(.62,.61,.57)
    wet=np.where(veg,1.,.62)[...,None]; al=al*wet                                         # wet asphalt is darker
    def lit(p,pat): V=Pt-COL(*p); r2=(V**2).sum(-1); n=V/np.sqrt(r2)[...,None]; ci=np.where(veg,.42+.35*np.abs(n[...,0]),np.clip(-n[...,1],0,1)+.012); return (ci/np.maximum(r2,.35)*pat(n)*(1-sky)).astype('f4')
    H=sum(lit(p,beam) for p in HL); Z=sum(lit(p,lambda n:.25+.75*np.clip(n[...,2],0,1)) for p in HZ); pud=cv2.resize(np.clip(G(rn.normal(size=(RH//8,CW//8)).astype('f4'),5)*9+.45,0,1),(CW,RH),interpolation=cv2.INTER_CUBIC)
    # mist: light scattered back from the beams, summed along every line of sight
    k=8; dk=d[k//2::k,k//2::k]; Dk=np.minimum(D[k//2::k,k//2::k],90.); FH=np.zeros(dk.shape[:2],'f4'); FZ=FH*0; S=np.geomspace(1.5,90,64)
    for s0,s1 in zip(S,S[1:]):
        s=(s0+s1)/2; pt=dk*s; m=(Dk>s)*(s1-s0)*np.exp(-s/45.)*np.exp(-np.maximum(pt[...,1]+EY,0)/3.0)
        for p in HL: V=pt-COL(*p); r2=(V**2).sum(-1); FH+=m*beam(V/np.sqrt(r2)[...,None])/np.maximum(r2,.5)*np.exp(-np.sqrt(r2)/45.)*(V[...,2]>0)
        for p in HZ: V=pt-COL(*p); r2=(V**2).sum(-1); FZ+=m*(.3+.7*np.clip(V[...,2]/np.sqrt(r2),0,1))/np.maximum(r2,.5)
    up=lambda f:cv2.resize(G(f,1.2),(CW,RH),interpolation=cv2.INTER_CUBIC)
    def mir(I): m=np.clip(2*914-y*.55-914*.45,0,RH-1).astype('f4'); r=cv2.GaussianBlur(cv2.remap(G(I,7),x,m,cv2.INTER_LINEAR),(0,0),sigmaX=5,sigmaY=38); return I+(~veg)[...,None]*r*(.16+.26*pud)[...,None]
    SH=mir(al*(H*760)[...,None]*LED); SZ=mir(al*(Z*2.6)[...,None]*AMB); sk=sky[...,None]; SM=al*(1-sk)*.0060*COL(.55,.8,1.2)*np.clip(1-D/160,.25,1)[...,None]; SM=mir(SM*(1-sk)+sk*COL(.0034,.0047,.0074)*(.6+.9*ss(y,100,900))[...,None])
    np.savez('road.npz',SH=SH.astype('f4'),SZ=SZ.astype('f4'),SM=SM.astype('f4'),FH=up(FH).astype('f4'),FZ=up(FZ).astype('f4'),al=al.astype('f4'),D=D.astype('f4'),sky=sky.astype('f4'),veg=veg,pud=pud.astype('f4')); print('fog',FH.max(),np.percentile(FH,[50,95]),FZ.max(),np.percentile(FZ,[50,95]))
    t=lambda I:(np.clip(1-np.exp(-1.55*I),0,1)**(1/2.15)*255).astype('u1'); A=SM+SH+up(FH)[...,None]*LED*.6; B=SM*2+SZ+up(FZ)[...,None]*AMB*.012; cv2.imwrite('r.jpg',cv2.resize(np.hstack([t(A),t(B)]),None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA)[...,::-1])
