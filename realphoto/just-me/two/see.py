"""quick look at the bodies: python see.py OUT.png A|B K(pixels/m) F F F ... [views: V=side,front,cam]"""
import os,sys; from view import *; import pose10 as Q; from man import *; from pose10 import IX,A
out,n,k=sys.argv[1],sys.argv[2],float(sys.argv[3]); FS=[float(x) for x in sys.argv[4:]]; S_=Skin(V0,W0)
if os.environ.get('BK'): get=Q.Bank(n)
else:
    L=sorted(FS); O=Q.bank(n,[(a-.35 if i==0 or L[i]-L[i-1]>.7 else L[i-1]+1/60+1e-4,a+(.35 if i==len(L)-1 or L[i+1]-a>.7 else 0)) for i,a in enumerate(L)],0); get=Q.Bank(n,O)
VW=dict(side=(-3,0,.1),side2=(3,0,.1),front=(0,-3,.3),back=(0,3,.5),top=(0,-.3,3),q=(-2,-2.4,.8)); rows=[]; w,h=int(os.environ.get('PW','260')),int(os.environ.get('PH','300')); t2=np.arange(12)/12*2*np.pi
for v in os.environ.get('V','side,front').split(','):
    r=[]
    for F in FS:
        s=get(F); R,p=solve(s['D'],s['P'],{q:s['H'][q] for q in SS},IX); X=S_.put(R,p); a=np.full((h,w,3),40,np.uint8); VV=[X]; FF=[tri(F0)]; CC=[np.tile([185,190,200.],(len(tri(F0)),1))]
        if s['pipe']:
            a0,b0=map(np.array,s['pipe']); d=nz(b0-a0); e1=nz(np.cross(d,[.3,.1,1])); e2=np.cross(d,e1); c=np.array([x+.021*(np.cos(q)*e1+np.sin(q)*e2) for x in (a0,b0) for q in t2]); f=tri([(i,(i+1)%12,12+(i+1)%12,12+i) for i in range(12)]); FF.append(f+sum(map(len,VV))); VV.append(c); CC.append(np.tile([60,120,235.],(len(f),1)))
        if F>110:                                                                        # bonnet, glass, dash as thin sheets
            c=np.array([(-.7,2.3,.85),(.2,2.3,.85),(.2,1.2,1.035),(-.7,1.2,1.035)]); f=tri([(0,1,2,3)]); 
            if F<A.HIT3: c=np.vstack([c,[(-.7,1.165,1.01),(.2,1.165,1.01),(.2,.335,1.38),(-.7,.335,1.38)]]); f=np.vstack([f,tri([(4,5,6,7)])])
            else: th=np.arange(24)/24*2*np.pi; rr=np.array([[-.3857+.1785*np.cos(q),.5545+.1785*np.sin(q)*.2748,.8643+.1785*np.sin(q)*.9615] for q in th]); c=np.vstack([c,[(-.7,1.12,1.03),(.2,1.12,1.03),(.2,.80,1.03),(-.7,.80,1.03)],rr,rr+[0,-.03,.008]]); f=np.vstack([f,tri([(4,5,6,7)]),tri([(8+i,8+(i+1)%24,32+(i+1)%24,32+i) for i in range(24)])])
            FF.append(f+sum(map(len,VV))); VV.append(c); CC.append(np.tile([110,130,90.],(len(f),1)))
        t0=(s['P'][IX['spine_02']]+[0,-.25,.05]) if os.environ.get('AT') is None else (s['H'][os.environ['AT']][0] if os.environ['AT'] in 'lr' else np.array([float(x) for x in os.environ['AT'].split(',')])); draw(a,np.vstack(VV),np.vstack(FF),np.array(VW[v])+t0,t0,k,col=np.vstack(CC)); cv2.putText(a,f'{F:.2f}',(4,14),0,.45,(0,255,255),1); r.append(a)
    rows.append(np.hstack(r))
cv2.imwrite(out,np.vstack(rows))
