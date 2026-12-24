"""One photo -> a place you can walk into. Every part of the plate gets its real distance: ground, bridge deck, fences, lamps, bollards, trees.
Frame: x right, y down, z along the axis of the plate, metres from the tripod."""
import cv2,numpy as np,os,pickle
from view import rot,look as plook
F,OX,OY,PW,PH=1539.,500,1300,2400,3600; G=lambda a,s: cv2.GaussianBlur(a,(0,0),s)
Kp=np.array([[F,0,700.+OX],[0,F,500.+OY],[0,0,1.]])
NG,HG=np.array([0,1,-81/F]),1.65; ND,HD=np.array([0,1,-25/F]),3206/F                                        # near ground, bridge deck
NR,HR=np.array([1,0,.1]),4.95; NL,HL=np.array([1,0,.068]),-.942                                             # the two fences
UP=-NG/np.linalg.norm(NG); FW=np.array([0,81/F,1.]); FW/=np.linalg.norm(FW)
def ground_y(z): return 1.65+81/F*z if z<12.1 else HD+25/F*z
def cam(p): return np.array([p[0],0,0])+UP*p[1]+FW*p[2]
def poly(pts,soft=1.0):
    m=np.zeros((PH*2,PW*2),'f4'); cv2.fillPoly(m,[np.round((np.array(pts,float)+[OX,OY])*2).astype(int)],1.,cv2.LINE_AA); return G(cv2.resize(m,(PW,PH),interpolation=cv2.INTER_AREA),soft)
def hfill(I,x0,x1,y0,y1,dy=0,right=False):
    """put what is beside a thin thing where the thin thing was"""
    x0,x1,y0,y1=x0+OX,x1+OX,y0+OY,y1+OY; w=x1-x0; a=np.linspace(0,1,w,dtype='f4')[None,:,None]; l=I[y0-dy:y1-dy,x0-w-3:x1-w-3].copy(); q=I[y0+dy:y1+dy,x0+w+3:x1+w+3].copy(); I[y0:y1,x0:x1]=q if right else (1-a)*l+a*q
def mfill(I,x0,x1,y0,y1,slope=0.):
    """the same for snow: mirrored at both edges, so no line shows"""
    x0,x1,y0,y1=x0+OX,x1+OX,y0+OY,y1+OY; w=x1-x0; C=I[y0-60:y1+60].copy(); Y=np.arange(60,60+y1-y0)
    for d in range(w):
        a=d/(w-1); a=a*a*(3-2*a); l=C[(Y-int(round(slope*(2*d+1)))).clip(0,len(C)-1),x0-1-d]; q=C[(Y+int(round(slope*(2*(w-1-d)+1)))).clip(0,len(C)-1),x1+w-1-d]; I[y0:y1,x0+d]=(1-a)*l+a*q
RF_T=[(1230,668),(1150,633),(1037,607),(950,598),(862,592),(737,583),(630,580)]; RF_B=[(630,599),(737,621),(862,664),(950,703),(1040,738),(1150,785),(1230,815)]
LF_T=[(480,640),(500,628),(550,582),(578,578)]; LF_B=[(578,603),(559,622),(540,655),(506,732),(480,770)]
PEDL=[(466,624),(469,611),(484,605),(498,611),(500,624),(500,797),(466,797)]; PEDR=[(1150,610),(1154,603),(1166,598),(1178,604),(1182,612),(1182,790),(1158,786),(1150,778)]
BOL=[[(669,700),(675,691),(682,693),(688,705),(689,822),(682,823),(669,798)],[(836,705),(843,692),(852,692),(863,706),(866,822),(855,822),(836,800)],[(1001,705),(1010,690),(1026,690),(1040,704),(1044,822),(1031,822),(1001,800)]]
def box(x0,x1,y0,y1,f):
    y,x=np.mgrid[:PH,:PW].astype('f4'); x-=OX; y-=OY; s=lambda a:np.clip(a/f,0,1); q=s(x-x0)*s(x1-x)*s(y-y0)*s(y1-y); return q*q*(3-2*q)
def lamp_shape():
    """arms and globes of the two near lamps"""
    m=np.zeros((PH*2,PW*2),'f4'); q=lambda a,b:(int(round((a+OX)*2)),int(round((b+OY)*2)))
    for cx,cy,r in ((483,262,57),(1167,264,53)):
        z=r/57; w=max(2,int(round(7*z))); L=cv2.LINE_AA; cv2.ellipse(m,q(cx,cy),(int(2*r),int(2*r)),0,180,360,1.,w,L); cv2.line(m,q(cx,cy-70),q(cx,cy+80),1.,int(16*z),L); cv2.ellipse(m,q(cx-r*.72,cy-r*.05),(int(r),int(1.75*r)),0,-10,75,1.,w,L); cv2.ellipse(m,q(cx+r*.72,cy-r*.05),(int(r),int(1.75*r)),0,105,190,1.,w,L)
        for gx,gy in ((r,17*z),(12*z,30*z),(-r,4*z),(-10*z,8*z)): cv2.circle(m,q(cx+gx,cy+gy),int(31*z),1.,-1,L)
    return G(cv2.resize(m,(PW,PH),interpolation=cv2.INTER_AREA),.8)
class Place:
    def __init__(s,path):
        P=np.load(path); B,Off,W,Gl,GW,gm=[P[k] for k in('B','Off','W','Gl','GW','gm')]; y,x=np.mgrid[:PH,:PW].astype('f4'); x-=OX; y-=OY
        Zg=np.where(y>770,1.65*F/np.maximum(y-581,8.),12.); Xg=(x-700)/F*Zg; E=sum(4/((Xg-a)**2+(Zg-12.1)**2+17)**1.5 for a in(-1.73,3.66)); dim=np.clip((E/.045)**.62,.05,1.15)*np.clip((y-770)/40,0,1)+np.clip((810-y)/40,0,1); dim=(1+(np.clip(dim,.05,1.15)-1)*gm)[...,None].astype('f4'); B=Off+(B-Off)*dim; amb=(.50-.22*np.clip((560-y)/500,0,1))[...,None]; B=B-Off*(1-amb); Off=Off*amb
        fence=[poly(RF_T+RF_B),poly(LF_T+LF_B)]; surf=np.clip(gm,0,1)
        q_=lambda a:a*a*(3-2*a); heads=np.maximum(q_(np.clip((205-np.hypot(x-483,y-268))/85,0,1)),q_(np.clip((205-np.hypot(x-1167,y-268))/85,0,1))*np.clip((1330-x)/110,0,1))
        heap=[(496,754),(512,747),(540,745),(566,750),(586,764),(596,784),(600,803),(496,803)]; pile=np.clip(G(poly([(462,742),(600,738),(612,806),(462,806)],1.),3.),0,1); lamps=np.clip(poly(heap,3.)+poly([(477,315),(489,315),(489,612),(477,612)],.8)+poly(PEDL)+poly([(1161,335),(1173,335),(1173,606),(1161,606)],.8)+poly(PEDR)+poly([(1149,314),(1188,314),(1188,346),(1149,346)],.8)+heads,0,1); boll=np.clip(sum(poly(b,.9) for b in BOL),0,1)
        cover=np.clip(surf+fence[0]+fence[1],0,1)>.3; cover[:OY+560]=False; edge=np.where(cover.any(0),cover.argmax(0),PH-1); edge=np.round(G(edge.astype('f4')[None],1.)[0]).astype(int)-3
        halo=np.zeros((PH,PW),'f4')
        for lx,ly,rr in ((483,280,200.),(1172,272,200.)): halo=np.maximum(halo,np.clip((1-np.hypot(x-lx,y-ly)/rr)*4,0,1)*(1 if lx<900 else np.clip((1240-x)/40,0,1)))
        halo*=np.clip((400-y)/40,0,1); halo=(halo*halo*(3-2*halo))[...,None]; near=np.clip((y-770)/6,0,1); deck=surf*np.clip((792-y)/4,0,1)
        s.basis=[]                                                                                            # light without lamps, then each lamp group
        for k in range(5):
            I=(Off if k==0 else (B-Off)*W[k-1][...,None]).astype('f4'); bg=I.copy()
            for r in ((474,492,330,612),(1156,1178,330,606)): hfill(bg,*r)
            z0,z1=OY-160,OY+560; kp=(1-halo[z0:z1])*(1-np.clip(lamps[z0:z1,:,None]*3,0,1))+1e-5; a_=0; b_=0
            for sg,wt in ((14,1.),(40,.03),(110,.001)): a_=a_+wt*G(bg[z0:z1]*kp,sg); b_=b_+wt*G(kp[...,0],sg)[...,None]
            bg[z0:z1]=bg[z0:z1]*(1-halo[z0:z1])+a_/b_*halo[z0:z1]
            yy=np.arange(PH)[:,None]; e=edge[None]; src=np.where(yy>e,np.maximum(2*e-yy,e-90-(yy-e)//9),yy).clip(0,PH-1); bg=np.take_along_axis(bg,src[...,None].astype(int),0)
            w_=(np.clip((yy-e+10)/8.,0,1)*np.clip((470+OX-np.arange(PW)[None])/20.,0,1))[...,None].astype('f4'); z_=np.s_[OY+560:OY+1200]; q_2=cv2.erode(bg[z_],np.ones((13,3),'u1')); bg[z_]=bg[z_]*(1-w_[z_])+cv2.GaussianBlur(q_2,(0,0),sigmaX=26,sigmaY=7)*w_[z_]          # the river has no lines in it
            hfill(bg,460,504,600,800); hfill(bg,1146,1186,596,800); sf=I.copy()
            for r in ((662,695,686,828),(829,872,686,828),(994,1050,686,828,.39),(1146,1186,735,800)): mfill(sf,*r)
            soft=sf.copy(); hfill(soft,470,600,738,802,0,True); pm_=pile[...,None]; sf=sf*(1-pm_)+soft*pm_
            fi=I.copy(); hfill(fi,994,1050,680,800,23); pm=lambda im,m: np.dstack([im*m[...,None],m]).astype('f4')
            s.basis.append(dict(bg=bg,ground=pm(sf,surf*near),deck=pm(sf,deck),fr=pm(fi,fence[0]),fl=s.left_fence(I,fi,fence[1]),lamp=pm(I,lamps),boll=pm(I,boll)))
        s.glare=[(Gl*GW[k][...,None]).astype('f4') for k in range(4)]; s.gz=(12.1,24.3,36.,62.); s.W=s.depth(); s.ratio=None; s.key=None
    def left_fence(s,I,fi,mask,pz=90):
        """the near end of the left fence is hidden behind its post in the photo: use the same railing from the right side"""
        z=np.arange(12.1,30,1/pz); h=np.arange(-.1,2.0,1/pz); Zg,Hg=np.meshgrid(z,h); y3=lambda Z,Hh: HD+25/F*Z-Hh
        XR=HR-.1*Zg; mx=(XR/Zg*F+700+OX).astype('f4'); my=(y3(Zg,Hg)/Zg*F+500+OY).astype('f4'); T=cv2.remap(fi,mx,my,cv2.INTER_CUBIC); top=np.interp(mx[0]-OX,[p[0] for p in RF_T[::-1]],[p[1] for p in RF_T[::-1]]); al=((my-OY)>top[None]+6).astype('f4')
        lum=T@np.array([.07,.72,.21],'f4'); key=np.clip((T[...,0]/(T[...,2]+1e-5)-1.02)/.22,0,1); al=al*np.clip(key*1.2,0,1)
        # plate pixel -> fence coordinates
        yy,xx=np.mgrid[OY+540:OY+830,OX+420:OX+600].astype('f4'); u=(xx-OX-700)/F; v=(yy-OY-500)/F; Z=HL/(u+.068); hh=y3(Z,0)-v*Z; tz=((Z-12.1)*pz).astype('f4'); th=((hh+.1)*pz).astype('f4'); g=lambda a: cv2.remap(a,tz,th,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
        s.fence_tex=getattr(s,'fence_tex',[]); s.fence_tex.append(np.dstack([T*al[...,None],al]).astype('f4')); o=np.dstack([I*mask[...,None],mask]).astype('f4'); x=np.mgrid[:PH,:PW][1]-OX; return o*np.clip((x-507)/10,0,1)[...,None].astype('f4')
    def depth(s):
        """how near the trees, the river and the far lamps are (1/distance), smooth"""
        q=np.array([(-900,-1200,.03),(-500,-500,.05),(-200,-450,.04),(100,-300,.02),(-450,200,.045),(-450,700,.05),(-80,760,.052),(-60,300,.03),(120,250,.018),(200,500,.012),(330,560,.012),(100,680,.016),(300,700,.017),(400,820,.033),(0,840,.036),(440,650,.02),(545,480,.028),(545,590,.028),(660,540,.015),(700,460,.014),(700,300,.007),(700,-100,.003),(700,-1300,.002),(862,400,.041),(862,500,.041),(862,600,.041),(775,520,.018),(940,560,.030),(960,430,.026),(1050,480,.042),(1080,600,.05),(1100,300,.02),(1030,200,.008),(1230,480,.058),(1240,620,.064),(1260,780,.078),(1420,460,.058),(1420,800,.078),(1300,150,.045),(1330,-100,.04),(1150,-250,.022),(1500,-300,.04),(1650,700,.075),(1850,100,.05),(1850,-700,.05),(1200,-900,.01),(1900,1400,.08),(-900,1400,.05),(700,1400,.04),(-900,300,.05)],'f4')
        gy,gx=np.mgrid[0:PH:40,0:PW:40].astype('f4'); gx-=OX; gy-=OY; d=(gx[...,None]-q[:,0])**2+(gy[...,None]-q[:,1])**2; w=1/(d+900)**1.7; w=(w*q[:,2]).sum(-1)/w.sum(-1); return G(cv2.resize(w.astype('f4'),(PW,PH),interpolation=cv2.INTER_CUBIC),22)
    BOX=dict(bg=(-350,1750,-1100,960),ground=(-350,1750,760,2299),deck=(440,1200,570,800),fr=(610,1250,560,830),fl=(490,600,560,790),lamp=(265,1385,50,810),boll=(655,1060,680,835))
    def slim(s):
        c=lambda im,b: im[b[2]+OY:b[3]+OY,b[0]+OX:b[1]+OX].astype('f2'); s.basis=[{k:c(b[k],s.BOX[k]) for k in b} for b in s.basis]; g=[]
        for k,im in enumerate(s.glare): m=im.max(-1)>2e-4; yy,xx=np.nonzero(m); b=(max(xx.min()-4,0),min(xx.max()+4,PW),max(yy.min()-4,0),min(yy.max()+4,PH)); g.append(((b[0],b[2]),im[b[2]:b[3],b[0]:b[1]].astype('f2')))
        s.glare=g; s.fence_tex=[a.astype('f2') for a in s.fence_tex]; s.W=s.W[::2,::2]
    def light(s,st):
        if s.key!=st: s.L={k:s.mixl(k,st) for k in s.basis[0]}; s.key=st
        return s.L
    def mixl(s,k,st):
        a=s.basis[0][k].astype('f4')
        for i in range(4):
            if st[i]>0: a[...,:3]+=s.basis[i+1][k][...,:3]*np.float32(st[i])
        if len(st)>4 and st[4]>0 and k in('boll','fr'): a[...,:3]+=s.basis[1][k][...,:3]*np.float32(st[4]*(.0 if k=='boll' else .006))
        return a
    def ftex(s,st):
        if getattr(s,'fk',None)!=st: s.fk=st; w=[1.]+[st[0]*1.0,st[1],st[2],st[3]]; t=sum(a[...,:3].astype('f4')*np.float32(b) for a,b in zip(s.fence_tex,w)); a=s.fence_tex[1][...,3].astype('f4'); n=t.shape[1]; e=np.clip(np.arange(n)/12,0,1)*np.clip((n*.42-np.arange(n))/160,0,1); s.ft=(np.dstack([t,a])*e[None,:,None]).astype('f4')
        return s.ft
    def homs(s,C,R,Ki):
        """plane -> matrix from output pixel to plate pixel"""
        H=lambda n,h: Kp@(np.eye(3)*(h-n@C)+np.outer(C,n))@R@Ki; z=np.array([0,0,1.]); return dict(ground=H(NG,HG),deck=H(ND,HD),fr=H(NR,HR),fl=H(NL,HL),fn=np.array([[90.,0,-12.1*90],[0,90.,9.],[0,0,1]])@np.stack([C[2]*NL+(HL-NL@C)*np.array([0,0,1]),(HD*NL-(C@np.array([0,1,-25/F]))*NL-(HL-NL@C)*np.array([0,1,-25/F])),NL])@R@Ki,lamp=H(z,12.1),boll=H(z,10.95),glare=[H(z,g) for g in s.gz])
    def bgmap(s,C,R,Ki,W,H,q=4):
        v,u=np.mgrid[0:H+q:q,0:W+q:q].astype('f4'); r=np.stack([u,v,np.ones_like(u)],-1)@(R@Ki).T.astype('f4'); r/=r[...,2:]; w=np.full(u.shape,.01,'f4')
        for _ in range(9):
            l=1/w-C[2]; X=(C[0]+r[...,0]*l)*w; Y=(C[1]+r[...,1]*l)*w; mx,my=(X*F+700+OX).astype('f4'),(Y*F+500+OY).astype('f4'); w=.5*w+.5*np.clip(cv2.remap(s.W,mx/2,my/2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE),.0015,.09)
        M=np.array([[1/q,0,0],[0,1/q,0]],'f4'); up=lambda a: cv2.warpAffine(a,M,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); return up(mx),up(my)
    def snow_detail(s,pano,ppm=150,seed=2):
        """fine relief of the trodden snow, taken from the snow round the tripod and laid out over the whole way"""
        P=cv2.imread(pano).astype('f4')/255; X,Z=np.meshgrid(np.arange(-3.2,3.2,1/ppm),np.arange(1.35,3.75,1/ppm)); d=np.stack([X,1.65+81/F*Z,Z],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True); I=plook(P,(d@rot(*np.radians([36,3,0])).T).astype('f4')).mean(-1)**2.2
        t=np.log(np.maximum(I,1e-3)); t=t-G(t,.16*ppm); t=np.clip(t,-1.2,.9); s.x0,s.z0=-7.,-3.; nx,nz=int(15*ppm),int(19*ppm); A=np.zeros((nz,nx),'f4'); Wt=np.zeros((nz,nx),'f4'); r=np.random.default_rng(seed); S=int(.95*ppm); w=np.hanning(S+2)[1:-1]; w=np.outer(w,w).astype('f4')
        st=int(S*.44)
        for a in range(-S//2,nz,st):
            for b in range(-S//2,nx,st):
                i,j=a+r.integers(-st//4,st//4+1),b+r.integers(-st//4,st//4+1); p,q=r.integers(0,t.shape[0]-S),r.integers(0,t.shape[1]-S); T=t[p:p+S,q:q+S]; T=T[:,::-1] if r.random()<.5 else T
                y0,y1,x0,x1=max(i,0),min(i+S,nz),max(j,0),min(j+S,nx)
                if y1>y0 and x1>x0: c=np.s_[y0-i:y1-i,x0-j:x1-j]; A[y0:y1,x0:x1]+=T[c]*w[c]; Wt[y0:y1,x0:x1]+=w[c]**2
        A/=np.sqrt(Wt+1e-6); s.ratio=[A,cv2.GaussianBlur(A,(0,0),sigmaX=1.2,sigmaY=4.5)]; s.ppm=ppm
    def view(s,st,C,R,f,W,H,mid=None):
        """picture (linear light) from camera C,R; mid(I) may paint somebody standing on the bridge"""
        K=np.array([[f,0,W/2],[0,f,H/2],[0,0,1.]]); Ki=np.linalg.inv(K); L=s.light(st); M=s.homs(C,R,Ki); mx,my=s.bgmap(C,R,Ki,W,H); T=lambda k: np.array([[1,0,-s.BOX[k][0]-OX],[0,1,-s.BOX[k][2]-OY],[0,0,1.]]); M.update({k:T(k)@M[k] for k in('ground','deck','fr','fl','lamp','boll')}); mx=mx-(s.BOX['bg'][0]+OX); my=my-(s.BOX['bg'][2]+OY); wp=lambda im,h: cv2.warpPerspective(im,h,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
        I=cv2.remap(L['bg'],mx,my,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); ov=lambda I,a: I*(1-a[...,3:])+a[...,:3]; g=cv2.warpPerspective(L['ground'],M['ground'],(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE); d=wp(L['deck'],M['deck'])
        if s.ratio is not None:
            r=(R@Ki); v,u=np.mgrid[0:H:8,0:W:8].astype('f4'); q=np.stack([u,v,np.ones_like(u)],-1)@r.T
            for n,h,im in ((NG,HG,g),(ND,HD,d)):
                k=h-n@C; Hw=np.stack([(C[0]*n+k*np.array([1,0,0])-s.x0*n)*s.ppm,(C[2]*n+k*np.array([0,0,1])-s.z0*n)*s.ppm,n])@r; nr=q@n; zc=np.where(nr>1e-4,k/np.maximum(nr,1e-4),99.); zp=zc+C[2]; mag=np.log2(np.maximum((zp/np.maximum(zc,.3))**2*f/F,1e-3)); a=np.clip((mag+.1)/1.3,0,1)*np.clip((11-zc)/6,0,1); b=np.clip((zc-3.5)/3,0,1)
                a,b=[cv2.resize(e.astype('f4'),(W,H),interpolation=cv2.INTER_LINEAR) for e in(a,b)]; t=wp(s.ratio[0],Hw)*(1-b)+wp(s.ratio[1],Hw)*b; im[...,:3]*=np.exp(t*a*.95)[...,None]
        v,u=np.mgrid[0:H+16:16,0:W+16:16].astype('f4'); q=np.stack([u,v,np.ones_like(u)],-1)@(R@Ki).T
        def ahead(n,h): return cv2.warpAffine(np.clip(((q@n)*np.sign(h-n@C)-.002)/.004,0,1).astype('f4'),np.array([[1/16,0,0],[0,1/16,0]]),(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)[...,None]
        I=ov(ov(I,g*ahead(NG,HG)),d*ahead(ND,HD)); I=ov(I,wp(L['fr'],M['fr'])*ahead(NR,HR)); aL=ahead(NL,HL); I=ov(I,wp(L['fl'],M['fl'])*aL); I=ov(I,wp(s.ftex(st),M['fn'])*aL)
        def gl(k): (gx,gy),gi=s.glare[k]; return wp(gi.astype('f4'),np.array([[1,0,-gx],[0,1,-gy],[0,0,1.]])@M['glare'][k])*np.float32(st[k])
        back=[k for k in(1,2,3) if st[k]>0 and mid is not None and s.gz[k]>mid['z']]                             # lamps he stands in front of
        for k in back: q=gl(k); I=I+q*.92
        if mid is not None and not mid.get('front'): I=mid['paint'](I)
        I=ov(ov(I,wp(L['lamp'],M['lamp'])),wp(L['boll'],M['boll']))
        if mid is not None and mid.get('front'): I=mid['paint'](I)
        for k in range(4):
            if st[k]>0: I=I+(gl(k) if k not in back else G(gl(k),9.)*.08)
        return I

def place(d,pano):
    """build once, then load"""
    f=d+'/place.pkl'
    if os.path.exists(f): return pickle.load(open(f,'rb'))
    p=Place(d+'/plate.npz'); p.snow_detail(pano); p.slim(); pickle.dump(p,open(f,'wb'),4); return p
