"""the same road at 2:47 at night, seen through a wet windscreen by the car's own camera"""
import numpy as np,cv2,sys
W,H=1080,1920; G=lambda x,s:cv2.GaussianBlur(x,(0,0),s); ss=lambda x,a,b:(lambda q:q*q*(3-2*q))(np.clip((x-a)/(b-a),0,1)); Z=np.load('plate.npz'); AL,D,d,SKY,VEG=[Z[k] for k in ('al','dist','d','sky','veg')]; Pt=d*D[...,None]; yy,xx=np.mgrid[0:H,0:W].astype('f4'); rn=np.random.default_rng(4)
COL=lambda *c:np.array(c,'f4'); LED=COL(.86,1.0,1.16); AMB=COL(1.0,.235,.022); TOR=COL(1.0,.95,.82); wet=np.where(VEG,1.,0.)[...,None]
def lit(p,axis=None,pat=None,rough=1.):
    """light arriving from a lamp at p (metres; x right, y up, z ahead)"""
    v=Pt-np.array(p,'f4'); r2=(v**2).sum(-1); r=np.sqrt(r2); n=v/r[...,None]; cosi=np.where(VEG,.42+.35*np.abs(n[...,0]),np.clip(-n[...,1],0,1)*1.0+.012); e=cosi/np.maximum(r2,.35); return (e*(pat(n) if pat else 1)*(1-SKY)).astype('f4')
def beam(n):                                                               # low beam: bright below the edge, almost nothing above it
    az=np.degrees(np.arctan2(n[...,0],n[...,2])); el=np.degrees(np.arcsin(np.clip(n[...,1],-1,1))); edge=-.6+np.clip(az-1,0,12)*.16; low=ss(-(el-edge),-.5,.7); return np.exp(-(az/17)**2)*(low*(.020+1.0*np.exp(-((el-edge+.9)/1.35)**2)+.10*np.exp(-((el-edge+3.)/4.5)**2))+.010)+.0045*np.exp(-(az/55)**2)
HEAD=sum(lit((x,-.62,1.55),pat=beam) for x in (-.68,.68)); HAZ=sum(lit((x,-.60,1.45),pat=lambda n:.25+.75*np.clip(n[...,2],0,1)) for x in (-.86,.86))
# the car: a dark bonnet at the bottom of the picture
bt=1300+95*(np.abs(xx-590)/560)**2.4-10*np.exp(-((xx-590)/230)**2); BON=ss(yy-bt,-2.5,2.5); BN=np.clip((yy-bt)/620,0,1)
def drops(seed,n,rmin,rmax,pw=2.2):
    """water on the glass, too near for the camera to be sharp: a height map"""
    r_=np.random.default_rng(seed); h=np.zeros((H//2,W//2),'f4'); X=r_.uniform(0,W/2,n); Y=r_.uniform(0,H/2,n); R=(rmin+(rmax-rmin)*r_.power(1/pw,n)**pw*1.)/2; R=rmin/2+(rmax-rmin)/2*r_.random(n)**4
    for x,y,r in zip(X,Y,R):
        a,b=int(r*1.3)+2,int(r*1.6)+2; x0,x1,y0,y1=max(0,int(x)-a),min(W//2,int(x)+a+1),max(0,int(y)-b),min(H//2,int(y)+b+1)
        if x1<=x0 or y1<=y0: continue
        v,u=np.mgrid[y0:y1,x0:x1]; el=r_.uniform(1.0,1.35); q=((u-x)/r)**2+((v-y)/(r*el))**2+.18*np.sin(3*np.arctan2(v-y,u-x)+x)*(((u-x)/r)**2+((v-y)/(r*el))**2); h[y0:y1,x0:x1]=np.maximum(h[y0:y1,x0:x1],r*np.sqrt(np.clip(1-q,0,1)))
    return h
def glass(I,h,film,soft=2.2):
    """look at I through drops (h) and a thin film of water: every drop holds a small upside-down picture"""
    hs=G(h,soft/2); gx=cv2.Sobel(hs,cv2.CV_32F,1,0,ksize=3)/8; gy=cv2.Sobel(hs,cv2.CV_32F,0,1,ksize=3)/8; cov=np.clip(G((h>0).astype('f4'),soft*.55),0,1); gx,gy,cov=[cv2.resize(q,(W,H),interpolation=cv2.INTER_LINEAR) for q in (gx,gy,cov)]
    B=G(cv2.resize(I,(W//4,H//4),interpolation=cv2.INTER_AREA),3.2); B2=G(B,14); far=cv2.resize(B,(W,H),interpolation=cv2.INTER_LINEAR); k=300.
    R=cv2.remap(far,np.clip(xx-gx*k*1.1,0,W-1),np.clip(yy-gy*k*1.5,0,H-1),cv2.INTER_LINEAR); wide=cv2.resize(B2,(W,H),interpolation=cv2.INTER_LINEAR); edge=np.clip(np.hypot(gx,gy)*1.5,0,1); R=(R*.85+wide*.25)*(1-.45*edge[...,None])
    c=cov[...,None]; f=film if np.ndim(film)==0 else film[...,None]; base=I*(1-f)+(far*.75+wide*.25)*f; return base*(1-.88*c)+R*.88*c+wide*.03
def rain(seed,n,g):
    r_=np.random.default_rng(seed); L=np.zeros((H,W),'f4')
    for _ in range(n): x,y=r_.uniform(0,W),r_.uniform(500,1650); l=r_.uniform(18,90); cv2.line(L,(int(x),int(y)),(int(x+l*.07),int(y+l)),float(r_.uniform(.2,1)),1,cv2.LINE_AA)
    return G(L,.9)*g
def look(I,seed=0,expo=1.,iso=.012):
    I=I*expo; b=G(cv2.resize(I,(W//4,H//4),interpolation=cv2.INTER_AREA),7); I=I+.10*cv2.resize(b,(W,H))+.04*cv2.resize(G(b,30),(W,H)); I=I+COL(.0016,.0021,.0030); v=1-.32*(((xx-540)/760)**2+((yy-960)/1300)**2); I=I*v[...,None]
    r_=np.random.default_rng(seed); nz=cv2.resize(r_.normal(size=(H*2//3,W*2//3,3)).astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR); I=I+nz*(iso*.12+iso*np.sqrt(np.maximum(I,0))*1.0)*COL(1.1,.85,1.25); I=np.maximum(I,0); o=(1-np.exp(-1.55*I))**(1/2.15); return np.clip((o-.035)/.965,0,1)
PUD=np.clip(G(rn.normal(size=(H//8,W//8)).astype('f4'),6)*9+.45,0,1); PUD=cv2.resize(PUD,(W,H),interpolation=cv2.INTER_CUBIC)
def scene(head=1.,haz=0.,moon=1.,extra=None):
    E=(HEAD*head*760)[...,None]*LED+(HAZ*haz*2.3)[...,None]*AMB; I=AL*E*(1-.35*(~VEG)[...,None]) ; I=I+AL*(1-SKY)[...,None]*.0045*moon*COL(.55,.8,1.2)*np.clip(1-D/160,.25,1)[...,None]
    s=SKY[...,None]; I=I*(1-s)+s*COL(.0030,.0042,.0066)*moon*(.6+.9*ss(yy,200,1000))[...,None]
    # wet asphalt: a dull mirror
    if head or haz: hor=930.; m=np.clip(2*hor-yy*.55-hor*.45,0,H-1); r=cv2.remap(G(I,9),xx,m.astype('f4'),cv2.INTER_LINEAR); r=cv2.GaussianBlur(r,(0,0),sigmaX=5,sigmaY=42); I=I+(~VEG)[...,None]*r*(.10+.16*PUD)[...,None]
    return I
_w=G(rn.normal(size=(H,W)).astype('f4'),2.0); _w=np.clip(_w/_w.std()-1.55,0,2.); BEAD=np.clip(cv2.Sobel(_w,cv2.CV_32F,0,1,ksize=3)*-.30,0,1)
CR=np.exp(-(((xx-590)-np.sign(xx-590)*(330+.22*(yy-1300)))/16)**2)            # the two pressed lines along the bonnet
def bonnet(I,haz=0.,head=0.,seed=2):
    m=cv2.remap(G(I,11),(590+(xx-590)*(1-.25*BN)).astype('f4'),np.clip(bt-(yy-bt)*1.15-6,0,H-1).astype('f4'),cv2.INTER_LINEAR); fr=(.035+.34*(1-BN)**6)*(1-.35*CR); B=m*(fr*(1+5.*BEAD))[...,None]+COL(.0010,.0013,.0018); rim=np.exp(-np.maximum(yy-bt,0)/9.)*np.exp(-((np.abs(xx-590)-520)/170)**2); B=B+(rim*(.10*haz))[...,None]*AMB+(np.exp(-np.maximum(yy-bt,0)/7.)*.012*head)[...,None]*LED
    return I*(1-BON[...,None])+BON[...,None]*B
# ---- the man with the torch: a dark raincoat, never a face
from scipy.interpolate import CubicSpline
def spline(P): P=np.array(P,'f8'); q=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; return CubicSpline(q,P)(np.linspace(0,q[-1],260))
OUT=[(.60,-1.5),(.585,-.80),(.56,-.45),(.52,-.22),(.43,-.07),(.32,.02),(.235,.09),(.196,.18),(.186,.29),(.176,.40),(.146,.50),(.082,.578),(.010,.605),(-.070,.582),(-.142,.51),(-.176,.405),(-.186,.29),(-.202,.18),(-.245,.09),(-.33,.01),(-.45,-.09),(-.535,-.24),(-.572,-.46),(-.59,-.8),(-.60,-1.5)]
def poly(Q,soft): m=np.zeros((H,W),'uint8'); cv2.fillPoly(m,[np.round(Q*16).astype(np.int32)],255,cv2.LINE_AA,4); return G(m.astype('f4')/255,soft)
def limb(A,B,ra,rb): A,B=np.array(A,float),np.array(B,float); u=(B-A)/np.linalg.norm(B-A); v=np.array([-u[1],u[0]]); a=np.arctan2(v[1],v[0]); t1=np.linspace(0,np.pi,14); c=lambda C,r,s:C+r*np.stack([np.cos(a+s+t1),np.sin(a+s+t1)],-1); return np.vstack([c(A,ra,0),c(B,rb,np.pi)])
def man(I,x=-.05,z=1.35,haz=0.,torch=1.,lean=0.,hand=(.40,.20)):
    s=831/z*.86; ox,oy=620+x/z*831,927-(.10)/z*831; q=lambda P:np.stack([ox+np.asarray(P)[...,0]*s,oy-np.asarray(P)[...,1]*s],-1); P=spline(OUT); P=P+np.stack([.010*np.sin(P[:,1]*31),0*P[:,0]],-1); el=(.60,-.50); body=poly(q(P),2.6); arm=np.maximum(poly(q(limb((.40,-.18),el,.115,.095)),2.6),poly(q(limb(el,(hand[0]+.015,hand[1]-.05),.092,.066)),2.4)); glove=poly(q(limb((hand[0]+.012,hand[1]-.06),(hand[0]-.002,hand[1]+.028),.062,.058)),2.2)
    X,Y=(xx-ox)/s,(oy-yy)/s
    def shade(m,R):
        f=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5).astype('f4')/s; t=np.clip(f/R,0,1); return R*np.sqrt(np.maximum(1-(1-t)**2,0))
    N=cv2.remap(NZ,((X+1)*430).astype('f4'),((1-Y)*430).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
    def fold(x0,y0,a,L,w,g,c=0.): u=(X-x0)*np.cos(a)+(Y-y0)*np.sin(a); v=-(X-x0)*np.sin(a)+(Y-y0)*np.cos(a)-c*u*u; return g*np.exp(-(v/w)**2)*np.exp(-(u/L)**4)
    F=sum(fold(*f) for f in ((0,-.30,1.57,.55,.010,.012),(-.20,-.24,1.2,.24,.022,.022,.5),(-.33,-.40,1.45,.28,.020,.022,-.4),(.18,-.30,1.9,.26,.022,.022,-.5),(-.12,-.62,1.75,.3,.028,.020,.3),(.16,-.70,1.35,.3,.028,.020,-.3),(-.44,-.62,1.5,.3,.022,.024,.4),(0,.055,.0,.24,.020,.026,1.6),(-.02,.0,-.05,.28,.024,.026,1.1),(.52,-.34,2.2,.10,.018,.016),(.50,-.12,1.9,.12,.018,.016),(.56,-.44,.6,.09,.016,.016)))
    O=I.copy()
    for m,R,k in ((body,.26,1.),(arm,.095,1.),(glove,.05,.5)):
        h=G((shade(m,R)+F*(k)+.0040*N).astype('f4'),1.9); gx,gy=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8*s,cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8*s; nz=1/np.sqrt(1+gx*gx+gy*gy); nx,ny=-gx*nz,gy*nz          # ny up
        dn=np.clip(.55*nz-.80*ny,0,1); low=1/(1+((Y+1.0)/.75)**2); sp=np.clip(.30*nz-.95*ny,0,1)**14*2.2                      # hazard lamps shine up at him from below
        tv=np.stack([hand[0]-X,hand[1]-Y],-1); td=np.sqrt((tv**2).sum(-1)+.03); tl=np.clip((tv[...,0]*nx+tv[...,1]*ny)/td*.8+.45*nz,0,1)/(td**2+.05)
        C=(haz*.020*(dn*.8+sp)*low)[...,None]*AMB+(torch*.0009*tl*(1+2.0*np.clip(nz,0,1)**30*0))[...,None]*TOR+(.0006*nz)[...,None]*COL(.6,.85,1.2)
        O=O*(1-m[...,None])+m[...,None]*C
    face=np.exp(-((X/.118)**2+((Y-.325)/.168)**2)**2.6)[...,None]; O=O*(1-face*.93)
    c=q(np.array(hand)); return O,(float(c[0]),float(c[1]))
_a=G(rn.normal(size=(900,900)).astype('f4'),10); _b=cv2.GaussianBlur(rn.normal(size=(900,900)).astype('f4'),(0,0),sigmaX=6,sigmaY=24); NZ=(_a/_a.std()*.6+_b/_b.std()).astype('f4')
def flare(I,c,r,g,streak=None):
    """a lamp that looks into the lens"""
    q=np.hypot(xx-c[0],yy-c[1]); L=g*(6*ss(-q,-r*1.15,-r*.8)+1.1*np.exp(-q/(r*1.5))+.050*np.exp(-q/(r*4.5))+.0042*np.exp(-q/(r*15)))
    if streak is not None: u=(xx-c[0])*np.cos(streak)+(yy-c[1])*np.sin(streak); v=-(xx-c[0])*np.sin(streak)+(yy-c[1])*np.cos(streak); L=L+g*sum(a*np.exp(-np.abs(u)/(r*l))*np.exp(-(v/(r*.16+np.abs(u)*w))**2) for a,l,w in ((.16,5.5,.05),(.05,9,.16)))
    return I+L[...,None]*TOR
def wiped(h,ang,old=None,pivot=(300,1560),R=(250,1330)):
    """the blade has passed: only fine beads left inside its arc"""
    p=np.hypot(xx[::2,::2]-pivot[0],yy[::2,::2]-pivot[1]); a=np.degrees(np.arctan2(pivot[1]-yy[::2,::2],xx[::2,::2]-pivot[0])); m=((p>R[0])&(p<R[1])&(a<ang[1])&(a>ang[0])).astype('f4'); return G(m,1.5)
if __name__=='__main__':
    from PIL import Image,ImageDraw,ImageFont
    FD=sys.argv[1]; fo=lambda s,w:ImageFont.truetype(f"{FD}/Inter{'Display' if s>50 else ''}-{'Bold' if w>650 else 'SemiBold' if w>580 else 'Medium'}.otf",s)
    def text(I,belts,cap=None,title=None,clock='02:47:06'):
        im=Image.fromarray((I*255).astype('uint8')); d_=ImageDraw.Draw(im); f=fo(34,560); d_.text((60,300),f'NOV 28 2026  {clock}',font=f,fill=(232,236,238)); d_.text((60,344),f'0 mph   BELTS {belts}',font=f,fill=(232,236,238))
        def mid(tx,y,s,w): f=fo(s,w); wd=d_.textlength(tx,font=f); d_.text((540-wd/2,y),tx,font=f,fill=(255,255,255),stroke_width=3,stroke_fill=(0,0,0))
        if title: [mid(l,470+i*76,62,700) for i,l in enumerate(title)]
        if cap: [mid(l,1130+i*60,46,620) for i,l in enumerate(cap)]
        return np.asarray(im)/255.
    dA=drops(3,420,5,20); I=scene(1,.0)+rain(1,150,.05)[...,None]*LED*ss(yy,700,1100)[...,None]; A=text(look(glass(bonnet(I,0,1),dA,.10),1),2,title=['He told them','he was alone.'])
    dB=drops(5,2300,5,30); I=scene(0,1); far=man(I,x=.9,z=34.,haz=.2)[0]; I=far+(np.exp(-((xx-645)/(5+.10*np.maximum(yy-930,0)))**2)*np.exp(-np.maximum(yy-930,0)/120.)*(yy>930)*(.10+.12*PUD))[...,None]*TOR; I=flare(bonnet(I,1,0),(655,905),7,.75); B=text(look(glass(I,dB,.62),3,expo=2.0),2,cap=['Your car says two','seat belts are fastened.'],clock='02:48:41')
    w=wiped(dB,(12,168)); dC=dB*(1-w)+drops(9,900,3,7)*w*.8; I=scene(0,1); I,c=man(I,haz=1.); I=bonnet(I,1,0); I=flare(I,c,25,.95,streak=2.2); f=cv2.resize(.58*(1-w)+.07*w,(W,H)); C=text(look(glass(I,dC,f),4,expo=2.0),2,cap=['He’s not looking at me.'],clock='02:49:20')
    o=np.hstack([A,B,C]); cv2.imwrite('look_test.jpg',(cv2.resize(o,None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA)[...,::-1]*255).astype('uint8'),[1,92]); [cv2.imwrite(f'n{k}.png',(q[...,::-1]*255).astype('uint8')) for k,q in zip('ABC',(A,B,C))]
