"""The Stare v9: new look, loaded after rig.py. Thin broken pen strokes, soft colours, smoke and airbrush paint."""
from PIL import ImageFilter
PEN=.7                                                     # overall pen weight; v8 was 1
HAIR=[0];SOFT=[0.]
_hex={}
def rgb(h):
    """soft colours before the HONK: every strong colour is mixed towards the paper"""
    k=(h,SOFT[0],HAIR[0])
    if k not in _hex:
        v=np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
        if SOFT[0] and v.max()-v.min()>.09 and v.max()>.3:v=v*(1-SOFT[0])+(np.full(3,v.mean())*.35+np.array((.937,.937,.847))*.65)*SOFT[0]
        if HAIR[0] and v.max()<.2:v=np.array((.44,.43,.38))
        _hex[k]=list(v)
    return _hex[k]
def stroke(Q,r):
    for (x,y),k in zip(Q,r):c.arc(x,y,max(k,.1),0,7);c.fill()
def ink(Q,w=1.65,col=INK,taper=(4,6),wob=.22,var=.13):
    """one pen stroke: pressure swells in the middle, thin at both ends"""
    n=len(Q)
    if n<3:return
    w=w*LW[0]*PEN*(.72 if HAIR[0] else 1);L=n*.15
    Q=Q+np.c_[noise(n,.15,13),noise(n,.15,13)]*wob*1.35;s=np.arange(n)*.15;r=w/2*(1+(var+.09)*noise(n,.15,14))
    if taper:
        a=min(taper[0]*1.7,L*.35);b=min(taper[1]*1.9,L*.45);r*=np.clip(.25+.75*s/a,0,1)*np.clip(.12+.88*(L-s)/b,0,1)
    c.set_source_rgb(*rgb(col));stroke(Q,r)
def shape(P,fill=PAPER,w=1.65,col=INK,gap=0,edge=True):
    """filled form whose outline is a few separate strokes that do not quite meet"""
    Q=curve(P,True)
    if len(Q)<4:return
    if fill:
        c.set_source_rgb(*rgb(fill));c.move_to(*Q[0]);[c.line_to(*q) for q in Q];c.close_path();c.fill()
    if not edge:return
    n=len(Q);L=n*.15;g=np.random.default_rng((NS[0]//100,NC[0],int(len(P))))
    if L<26*LW[0]:                                         # small forms: one stroke with a little overlap or gap
        k=int(g.uniform(0,n));m=int(n*g.uniform(.93,1.03));i=(k+np.arange(m))%n;ink(Q[i],w,col,taper=(1.2,2.2),wob=.12);return
    parts=2 if L<150 else 3 if L<420 else 4;st=np.sort((np.arange(parts)+g.uniform(-.22,.22,parts)+g.uniform(0,1))/parts%1)
    for j in range(parts):
        a=st[j];b=st[(j+1)%parts]+(1 if j==parts-1 else 0);gp=min(g.uniform(-1.2,3.6)*LW[0]**.8,(b-a)*L*.1)
        i=np.arange(int(a*n),int(b*n-gp/.15))%n;ink(Q[i],w*g.uniform(.9,1.12),col,taper=(3.5,6),wob=.17)
_line=line
def scenery9():
    HAIR[0]=1;scenery();HAIR[0]=0
def ground():
    global PAPER
    PAPER,o=BG,PAPER;scenery9();PAPER=o;crowd()
# ------------------------------------------------------------ painted layers
def put(a):
    """write an RGB float image (0-1, any size) to the canvas"""
    im=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8));im=im.resize((W*K,H*K),Image.BICUBIC);sf.flush()
    np.ndarray((H*K,W*K,4),np.uint8,sf.get_data())[...,:3]=np.asarray(im)[...,::-1];sf.mark_dirty()
def polar(cx,cy,n=540):
    y,x=np.mgrid[0:960,0:540]/1.5;dx,dy=x-cx,y-cy;return np.hypot(dx,dy),np.arctan2(dy,dx)
def angn(th,seed,m,p=1):
    """smooth random value around the circle, m bumps"""
    k=np.random.default_rng(seed).uniform(0,1,m);t=(th/(2*np.pi)%1)*m;i=t.astype(int)%m;f=t-np.floor(t);f=f*f*(3-2*f);return (k[i]*(1-f)+k[(i+1)%m]*f)**p
HX=lambda h:np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
def blur(a,r):
    """near-Gaussian blur: three box passes on each axis"""
    if a.ndim==3:return np.dstack([blur(a[...,i],r) for i in range(3)])
    a=a.astype(np.float32);k=max(1,int(round(r*.95)))
    for ax in(0,1):
        for _ in range(3):
            q=np.cumsum(np.pad(a,[(k+1,k) if d==ax else (0,0) for d in(0,1)],mode='edge'),axis=ax,dtype=np.float64);n=a.shape[ax];a=((q.take(range(2*k+1,2*k+1+n),ax)-q.take(range(n),ax))/(2*k+1)).astype(np.float32)
    return a
def smoke(cx,cy,t,seed=3,grow=1.,dens=1.):
    """charcoal jets thrown out of one point. t = 0..1 age. returns darkness map"""
    r,th=polar(cx,cy);R=(120+430*(1-(1-t)**2.2))*grow
    a=angn(th,seed,9,1.6)*.75+angn(th,seed+1,23,2)*.5;fine=.72+.28*angn(th,seed+2,150)
    x=r/(R*(.35+.9*a));d=np.clip(1-x,0,1)**.8*np.clip((r-14)/40,0,1)*fine*(.35+a)
    return np.clip(blur(d,3+9*t)*1.5*dens,0,.96)
def bristles(cx,cy,r0,r1,n,seed,col,w=3.4,ax=1,ay=1,jit=.25):
    """hand-flicked tapered hairs pointing away from a centre"""
    g=np.random.default_rng(seed);T.append(lambda x,y:(x,y));c.set_source_rgb(*rgb(col))
    for i in range(n):
        a=2*math.pi*(i+g.uniform(-.4,.4))/n;q=r0*g.uniform(1-jit,1+jit);e=q+(r1-r0)*g.uniform(.35,1.1);ca,sa=math.cos(a),math.sin(a);h=w*g.uniform(.4,1)
        m=q+(e-q)*.3;c.move_to(cx+q*ca*ax,cy+q*sa*ay);c.line_to(cx+m*ca*ax-h*sa,cy+m*sa*ay+h*ca);c.line_to(cx+e*ca*ax,cy+e*sa*ay);c.line_to(cx+m*ca*ax+h*sa,cy+m*sa*ay-h*ca);c.close_path();c.fill()
    T.pop()
def rim_hairs(mask,n,seed,l0,l1,col,cx,cy,w=2.):
    """flicked hairs along the edge of a mask"""
    g=np.random.default_rng(seed);m=np.asarray(Image.fromarray((mask*255).astype(np.uint8)).resize((360,640)))/255.;gy,gx=np.gradient(blur(m,2.2));q=np.hypot(gx,gy);ys,xs=np.where((q>.09)&(ys_(640)<632)&(xs_(360)>4)&(xs_(360)<356))
    if len(ys)==0:return
    c.set_source_rgb(*rgb(col))
    for i in g.integers(0,len(ys),n):
        x,y=xs[i],ys[i];d=np.array((-gx[y,x],-gy[y,x]))/(q[y,x]+1e-6);v=np.array((x-cx,y-cy))/(math.hypot(x-cx,y-cy)+1e-6);d=d*.6+v*.7;d/=np.hypot(*d)+1e-6;l=g.uniform(l0,l1);h=w*g.uniform(.4,1);n_=np.array((-d[1],d[0]))*h;p=np.array((x,y))-d*l*.35;e=p+d*l
        m=p+d*l*.35;c.move_to(*(p-d*l*.15));c.line_to(*(m+n_));c.line_to(*e);c.line_to(*(m-n_));c.close_path();c.fill()
ys_=lambda n:np.arange(n)[:,None];xs_=lambda n:np.arange(n)[None]
def mask_of(im,key):return (np.abs(im-np.array(key)).max(2)>.06).astype(float)
