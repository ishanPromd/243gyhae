# real night photo -> relightable plate: every lamp on the bridge gets its own switch
import cv2,numpy as np; from view import *
PW,PH,F=2400,3600,1539.; CX,CY=PW/2,PH/2; OX,OY=CX-700,CY-500                       # (x,y) of the working crop -> plate
G=lambda a,s: cv2.GaussianBlur(a,(0,0),s); lin=lambda x: np.where(x<.04045,x/12.92,((x+.055)/1.055)**2.4)
def build():
    P=cv2.imread('pano/night_bridge_8k.png'); a=look(P,rays(PW,PH,2*np.degrees(np.arctan(PH/2/F)),36,3)).astype('f4')/255; L=lin(a).astype('f4')
    hot=np.clip((L.mean(-1)-.80)/.2,0,1); L=L*(1+7*hot[...,None])                                 # lamps are far brighter than the photo could hold
    L*=np.array([1.22,1.0,.80],'f4'); lum=L@np.array([.07,.72,.21],'f4'); L=lum[...,None]+(L-lum[...,None])*.80      # out with the pink, cold and quiet
    y,x=np.mgrid[:PH,:PW].astype('f4'); x-=OX; y-=OY                                             # crop coordinates
    # snow you could walk on, and how far away it is
    poly=np.array([(-700,900),(0,845),(200,825),(390,822),(480,792),(500,745),(556,640),(578,601),(632,598),(700,612),(790,630),(862,658),(960,700),(1160,784),(1400,800),(2000,830),(2000,3000),(-700,3000)],'f4')+[OX,OY]
    gm=np.zeros((PH,PW),'f4'); cv2.fillPoly(gm,[np.round(poly).astype(int)],1.); gm=G(gm,3)
    d=np.where(y<790,3206/np.maximum(y-525,20),1.65*F/np.maximum(y-581,20)); X=(x-700)/F*d
    lamps=[('n',483,280,12.1,-1.73,190,1.0,1),('n',1175,270,12.1,3.66,190,1.0,1),('m',860,432,24.3,2.5,85,1.0,2),('l',545,478,33.,-3.3,60,.9,3),('l',570,530,46.,-3.9,62,1.4,3),('f',662,535,62.,-1.5,46,1.0,4)]
    amb=.030; E=[]; gl=[]
    for _,lx,ly,ld,lX,R,k,g in lamps:
        r2=(X-lX)**2+(d-ld)**2; Eg=k*2.3*4/(r2+16)**1.5*4                                       # pool of light on the snow
        rr=np.hypot(x-lx,y-ly); Ea=k*.42*np.exp(-rr/(12.1/ld*330)); E.append(gm*Eg+(1-gm)*Ea); q=np.clip(1-rr/R,0,1); gl.append(q*q*(3-2*q))
    E=np.stack(E); gl=np.stack(gl); tot=E.sum(0); share=E/(tot+1e-6); own=gl/(gl.sum(0)+1e-6); gs=np.clip(gl.sum(0)*3.2,0,1)
    sky=1-np.clip((y-(430-.10*np.abs(x-700)))/170,0,1); L*=(1-.52*sky)[...,None]                        # phones show a night sky darker than a tripod photo
    # the glare is a layer of its own: what is behind it is filled in from around it, the rest belongs to its lamp
    keep=(1-np.clip(gl.sum(0)*6,0,1))[...,None]; fill=0; acc=0
    for sg,wt in ((12,1.),(30,.05),(80,.002)): fill=fill+wt*G(L*keep,sg); acc=acc+wt*G(keep[...,0],sg)[...,None]
    fill=fill/(acc+1e-9); tex=G(np.random.default_rng(1).normal(size=(PH,PW)).astype('f4'),1.6); fill=fill*(1+.5*tex)[...,None]; Base=L*(1-gs[...,None])+np.minimum(L,fill)*gs[...,None]; Gl=np.maximum(L-Base,0)
    sil=np.zeros((PH*2,PW*2),'f4'); s=lambda px,py:(int(round((px+OX)*2)),int(round((py+OY)*2)))
    for cx,cy,r,p0,p1,flip in ((483,262,57,192,790,1),(1167,264,53,195,785,1),(861,432,26,393,600,0),(551,480,19,452,600,0)):
        z=r/57; w=max(2,int(round(7*z))); cv2.ellipse(sil,s(cx,cy),(int(2*r),int(2*r)),0,180,360,1.,w,cv2.LINE_AA); cv2.line(sil,s(cx,p0),s(cx,p1),1.,max(2,int(16*z)),cv2.LINE_AA)
        cv2.ellipse(sil,s(cx-r*.72,cy-r*.05),(int(1.0*r),int(1.75*r)),0,-10,75,1.,w,cv2.LINE_AA); cv2.ellipse(sil,s(cx+r*.72,cy-r*.05),(int(1.0*r),int(1.75*r)),0,105,190,1.,w,cv2.LINE_AA)
        for gx,gy in ((r,17*z),(12*z,30*z),(-r,4*z),(-10*z,8*z)): cv2.circle(sil,s(cx+gx,cy+gy),int(31*z),.72,-1,cv2.LINE_AA)
    sil=cv2.resize(sil,(PW,PH),interpolation=cv2.INTER_AREA); sil=G(sil,.8)[...,None]*np.clip(gs*4,0,1)[...,None]; Base=Base*(1-sil)+np.array([.020,.0175,.016],'f4')*sil; Off=Base*(amb/(amb+tot))[...,None]*np.array([1.10,1.0,.92],'f4')
    ids=[[i for i,l in enumerate(lamps) if l[7]==g] for g in (1,2,3,4)]; W=np.stack([share[k].sum(0) for k in ids]); GW=np.stack([own[k].sum(0) for k in ids])
    np.savez('plate.npz',B=Base.astype('f4'),Off=Off.astype('f4'),W=W.astype('f4'),Gl=Gl.astype('f4'),GW=GW.astype('f4'),gm=gm.astype('f4')); return Base,Off,W,Gl,GW
def state(p,st):
    B,Off,W,Gl,GW=p; return Off+(B-Off)*np.tensordot(np.array(st,'f4'),W,1)[...,None]+Gl*np.tensordot(np.array(st,'f4'),GW,1)[...,None]
if __name__=='__main__':
    p=build(); o=[]
    for st in ((1,1,1,1),(1,1,0,0),(1,0,0,0),(0,0,0,0)):
        I=state(p,st)*.75; I=(1-np.exp(-I*1.6))**(1/2.2); o.append(cv2.resize((I*255).clip(0,255).astype('u1')[int(OY)-560:int(OY)+1360,int(OX)+160:int(OX)+1240],(486,864),interpolation=cv2.INTER_AREA))
    cv2.imwrite('v3.jpg',np.hstack(o),[1,92])
