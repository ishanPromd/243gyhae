"""everything that moves in front of the driver: his sleeves, hands and legs, the wheel they rest on, the jacket, the phone. One picture per pose, from the place his eyes are.
python fg6.py plan -> jobs.json | python fg6.py run WORKER WORKERS [first last] | python fg6.py sheet OUT T..."""
import sys,json,time; from car6 import *; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../film')); import act,body6 as B6,dn,cv2; from pano import passes; T=act.T; A=act.A; FPS=30
OUT='fg'; LAST=T.OPEN+.82; SPP=int(os.environ.get('SPP','28'))
def key(t):
    """everything that decides how this moment looks, as numbers"""
    L,R=act.hand(-1,t),act.hand(1,t); sh,tw,ro=act.body(t); v=[]
    for h in (L,R): v+=[99.]*26 if h is None else [*h['p'],*(h['y']*.12),*(h['z']*.05),*(h['f']*.03)]
    return np.array(v+[*sh,tw*.3,ro*.3]),L,R,(sh,tw,ro)
def groups(t):
    g=['amb','disp','clu','line','btn','haz']
    if T.PASS-3.2<t<T.PASS+1.6: g+=['head','torch2']
    if T.SEEN-.1<t<T.CLICK+.5: g+=['torch']
    if T.KNOCK[0]-.4<t<T.OPEN+1.: g+=['torch2']
    if t>T.OPEN-.05: g+=['dome']
    return list(dict.fromkeys(g))
def jk(t):
    """0 none in sight/on the back seat, else picture number of the cloth"""
    j=act.jack(); i=int(round(t*FPS))-j['I0']; return i if 0<=i<j['n'] else (0 if i<0 else j['n']-1)
def phone(t): return 'lie' if t<A['n14']+1.42 else 'hand' if t<T.RUN-.30 else 'gone'
def basis(ya,pi_):
    """right, up, ahead of a level camera, as columns"""
    y,p=rad(ya),rad(pi_); f=np.array([math.sin(y)*math.cos(p),math.cos(y)*math.cos(p),math.sin(p)]); r=np.array([math.cos(y),-math.sin(y),0.]); return np.stack([r,np.cross(r,f),f],1)
def foot(h,B,m=1.05):
    """where the edges of the final picture (head pose h) fall on the plane of camera basis B, focal length 1"""
    ya,pi_,ro,f=h[:4]; X=np.array([(x,y) for x in np.linspace(-1,1,5) for y in np.linspace(-1,1,5)])*[540*m,960*m]/f; c,s_=math.cos(rad(ro)),math.sin(rad(ro)); X=X@np.array([[c,s_],[-s_,c]]); d=np.c_[X[:,0],X[:,1],np.ones(len(X))]@basis(ya,pi_).T@B; return (d[:,:2]/d[:,2:]) if d[:,2].min()>.25 else None
def pts(t):
    """places on his arms, hands and on the cloth: what may move"""
    o=[]
    for sd in (-1,1):
        h=act.hand(sd,t)
        if h is None: o.append(np.full((9,3),[sd*3.,-2.,1.])); continue
        x=np.cross(h['y'],h['z']); p=np.array(h['p']); c=h['f'][:12].reshape(4,3).sum(1); o.append(np.array([p,p+h['y']*.09,p+x*.05,p+h['y']*.09+h['z']*.03]+[p+h['y']*(.09+.08*math.cos(a*.6))+h['z']*(.08*math.sin(a*.6))+x*(.03-.02*k) for k,a in enumerate(c)]+[p-h['y']*.12]))
    sh,tw,ro=act.body(t); o.append(np.array([sh+[math.cos(tw)*.19*q,math.sin(tw)*.19*q,-.06] for q in (-1,1)])); k=jk(t); Q=act_Q()[k]; o.append(Q); return np.vstack(o)
_Q=None
def act_Q():
    global _Q
    if _Q is None: _Q=np.load('jacket.npz')['Q'][:,::61].astype(float)
    return _Q
def plan():
    N=int(LAST*FPS); P=[pts(i/FPS) for i in range(N)]; HD=[act.head(i/FPS) for i in range(N)]; EY=np.array([h[4] for h in HD]); BS=[basis(h[0],h[1]) for h in HD]; ST=[h[5]>.5 for h in HD]; PH=[phone(i/FPS) for i in range(N)]
    def moved(i,j,at):
        q=[(P[k]-EY[at])@BS[at] for k in (i,j)]; f=HD[at][3]; m=(q[0][:,2]>.08)&(q[1][:,2]>.08); 
        if not m.any(): return 0.
        u=[x[m][:,:2]/x[m][:,2:]*f for x in q]; v=((np.abs(u[0][:,0])<700)&(np.abs(u[0][:,1])<1150))|((np.abs(u[1][:,0])<700)&(np.abs(u[1][:,1])<1150)); return float(np.linalg.norm(u[0]-u[1],axis=1)[v].max()) if v.any() else 0.
    K=[0]; use=[None]*N; use[0]=(0,0,0.); k=0; last=0
    def covers(a,r):
        X=[foot(HD[q],BS[a]) for q in r]
        if any(x is None for x in X): return False
        X=np.vstack(X); return np.ptp(X[:,0])<2.0 and np.ptp(X[:,1])<2.9
    while last<N-1:
        j=last+1
        if PH[j]==PH[k] and ST[j]==ST[k] and np.linalg.norm(EY[j]-EY[k])<.032 and moved(k,j,j)<1.6 and covers(k,range(k,j+1,3)): use[j]=(k,k,0.); last=j; continue
        n=j
        for q in range(last+7,last+1,-1):
            if q<N and PH[q]==PH[last] and ST[q]==ST[last] and np.linalg.norm(EY[q]-EY[last])<.045 and max(moved(last,q,last),moved(last,q,q))<(40 if q>last+2 else 66) and covers(q,range(last,q)) and covers(k,range(last,q+1)): n=q; break
        for q in range(last+1,n): use[q]=(k,n,(q-last)/(n-last))
        K.append(n); use[n]=(n,n,0.); k=n; last=n
    J={}
    for i,(a,b,u) in enumerate(use):
        for c in {a,b}:
            q=foot(HD[i],BS[c]); j=J.setdefault(c,dict(b=[9,-9,9,-9],g=[],f=0,n=0)); j['b']=[min(j['b'][0],q[:,0].min()),max(j['b'][1],q[:,0].max()),min(j['b'][2],q[:,1].min()),max(j['b'][3],q[:,1].max())]; j['g']=list(dict.fromkeys(j['g']+groups(i/FPS))); j['f']=max(j['f'],HD[i][3]); j['n']+=a==b
    O=[]
    for c in K:
        j=J[c]; sp=max(np.hypot(HD[min(N-1,c+1)][0]-HD[max(0,c-1)][0],HD[min(N-1,c+1)][1]-HD[max(0,c-1)][1])*15,0); r=.44 if sp>130 else .62 if j['n']<6 else .72 if j['n']<15 else .86; ar=(j['b'][1]-j['b'][0])*(j['b'][3]-j['b'][2])*(j['f']*r)**2/2.3e6; r=r/max(1.,ar)**.5; O.append(dict(id=c,t=c/FPS,eye=EY[c].tolist(),yp=[float(HD[c][0]),float(HD[c][1])],f=float(j['f'])*r,b=[float(x) for x in j['b']],g=j['g'],jk=int(jk(c/FPS)),ph=PH[c],n=int(j['n'])))
    json.dump(O,open('jobs.json','w')); json.dump(use,open('use.json','w')); mp=[(j['b'][1]-j['b'][0])*(j['b'][3]-j['b'][2])*j['f']**2/1e6 for j in O]; print('jobs',len(O),'of frames',N,'held',sum(j['n']>1 for j in O),'megapixels',round(sum(mp)),'max',round(max(mp),2)); return O
def canvas():
    """heavy cotton work jacket: twill weave, seams, a worn look"""
    m=bpy.data.materials.new('canvas'); m.use_nodes=True; t,b=nodes(m); N=t.nodes.new; L=t.links.new; S_=1024; r=np.random.default_rng(3); g=lambda s:(lambda q:(q-q.mean())/q.std())(cv2.GaussianBlur(r.normal(size=(S_,S_)).astype('f4'),(0,0),s)); y,x=np.mgrid[0:S_,0:S_].astype('f4'); u=(x/S_-.5)*1.4; v=(y/S_-.5)*.8                     # pattern metres
    base=np.array([.205,.118,.060],'f4'); a=1+.10*g(1.0)+.07*g(6)+.07*g(40); weave=.5+.5*np.sin((x+y*1.0)*math.pi/2.); a*=.90+.16*weave; hgt=weave*.25+.1*g(1.)
    def seam(d,w=.0022): return np.exp(-(d/w)**2)
    sm=np.zeros_like(x); dark=np.zeros_like(x)
    for q in (.29,-.29): k=(v<.05)*1.; sm+=0*k
    for yy_ in (-.330,): sm+=seam(v-yy_)*(np.abs(u)<.3); dark+=.5*seam(v-yy_-.004,.004)*(np.abs(u)<.3)
    for sg in (-1,1):
        px=(np.abs(u-sg*.16)<.066)&(np.abs(v+.18)<.075); e=cv2.GaussianBlur(px.astype('f4'),(0,0),1.); ed=np.clip(np.abs(cv2.Laplacian(e,cv2.CV_32F,ksize=5))*1.2,0,1); sm+=ed; dark+=ed*.6; hgt+=e*1.6
    z=np.exp(-(u/.006)**2)*(v<.30); dark+=z*.6; hgt+=z*1.5; c=base*a[...,None]*(1-.55*np.clip(dark,0,1))[...,None]; rib=(v<-.332)&(np.abs(u)<.32); c[rib]=np.array([.035,.026,.020])*(.8+.4*(np.sin(x[rib]*.9)>0))[:,None]
    for n,a_,cs in (('jc',np.dstack([np.clip(c,0,1)**(1/2.2),np.ones_like(x)]),'sRGB'),('jh',np.dstack([np.clip(hgt*.25+.3,0,1)]*3+[np.ones_like(x)]),'Non-Color')):
        im=bpy.data.images.new(n,S_,S_,float_buffer=False); im.colorspace_settings.name=cs; im.pixels.foreach_set(a_.astype('f4').ravel()); im.pack(); q=N('ShaderNodeTexImage'); q.image=im
        if n=='jc': L(q.outputs[0],b.inputs['Base Color'])
        else: bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.6; bp.inputs['Distance'].default_value=.0018; L(q.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    b.inputs['Roughness'].default_value=.86; b.inputs['Sheen Weight'].default_value=.04; m.use_backface_culling=False; return m
class Rig:
    def __init__(s,spp=SPP,th=2,wheel=True):
        load('car6lo.blend'); s.s=cycles(spp,th); lights(); s.s.cycles.adaptive_threshold=.05; s.s.cycles.max_bounces=3; s.s.cycles.diffuse_bounces=2; s.s.cycles.glossy_bounces=2; s.d=B6.Driver(); act.H6=B6.H6
        for o in bpy.data.objects:
            if o.type!='MESH' or o.name.startswith('D_'): continue
            if o.name.startswith(WHEEL) and wheel: o.pass_index=4
            elif o.name.startswith(('GLASS','WindsheildWiper')) or 'WindsheildWiper' in o.name: o.visible_camera=False
            elif not os.environ.get('SHOW'): o.is_holdout=True
        s.rear=[o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name=='Rear_Seats']; s.front=[o for o in bpy.data.objects if o.type=='MESH' and o.data.materials and o.data.materials[0].name=='Front_Seat']; print('seats',len(s.rear),len(s.front))
        z=np.load('jacket.npz'); s.Q=z['Q']; u=z['UV']; F=z['F']; uv=np.stack([u[:,0]/1.4+.5,u[:,1]/.8+.5],1)[F]; s.j=B6.meshobj('D_jacket',s.Q[0],F,canvas(),uv,1); so=s.j.modifiers.new('so','SOLIDIFY'); so.thickness=.0045; so.offset=0; s.j.pass_index=10
        bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name='D_phone'; o.scale=(.072,.150,.0085); bpy.ops.object.transform_apply(scale=True); bv=o.modifiers.new('b','BEVEL'); bv.width=.0085; bv.segments=5; bv.limit_method='ANGLE'; o.data.materials.append(simple('phonebody',(.012,.013,.015),.25,.4,.6)); s.p=o; o.pass_index=11
        me=bpy.data.meshes.new('D_pscreen'); a,b=.0325,.0715; me.from_pydata([(-a,-b,0),(a,-b,0),(a,b,0),(-a,b,0)],[],[(0,1,2,3)]); u=me.uv_layers.new(name='uv'); u.data.foreach_set('uv',[0,0,1,0,1,1,0,1]); m=simple('pscr',(.004,.004,.005),.08); t,bs=nodes(m); im=bpy.data.images.new('ps',260,572); pic=phonepic(); im.pixels.foreach_set(np.dstack([pic[::-1],np.ones(pic.shape[:2],'f4')]).astype('f4').ravel()); im.pack(); q=t.nodes.new('ShaderNodeTexImage'); q.image=im; t.links.new(q.outputs[0],bs.inputs['Emission Color']); bs.inputs['Emission Strength'].default_value=4.; me.materials.append(m); s.ps=link(bpy.data.objects.new('D_pscreen',me),'fg'); s.ps.lightgroup='btn'; s.ps.pass_index=11; s.pstr=bs.inputs['Emission Strength']
    def pose(s,t,jk_,ph):
        v,L,R,(sh,tw,ro)=key(t); g=lambda h,sd:dict(h) if h else dict(p=(sd*2.6,.6,1.),y=(sd,0,0),z=(0,0,-1),f='rest',e=(sd*.4,-.2,-.8)); s.d.set(g(L,-1),g(R,1),tuple(sh),twist=tw,roll=ro); s.R=R; B6.put(s.j,s.clear(s.Q[jk_],jk_) if jk_<len(s.Q)-1 else s.Q[jk_]); back=act.head(t)[5]>.5; [setattr(o,'visible_camera',bool(os.environ.get('SHOW'))) for o in s.rear]; [setattr(o,'visible_camera',back or bool(os.environ.get('SHOW'))) for o in s.front]
        s.p.hide_render=s.ps.hide_render=ph=='gone'
        if ph=='lie': M=M4.Translation((.080,.470,.6365))@M4.Rotation(rad(-6),4,'Z'); s.pstr.default_value=.12
        elif ph=='hand' and R:
            y,z=V(R['y']),V(R['z']); x=y.cross(z); k=act.ss((t-(T.EAR-.30))/.5); up=(y*.93+x*(-.36)).normalized(); n=(z-up*z.dot(up)).normalized(); r=up.cross(n); c=V(R['p'])+y*.098+z*.046-x*.010; M=M4.Translation(c)@M4((( r.x,up.x,n.x,0),(r.y,up.y,n.y,0),(r.z,up.z,n.z,0),(0,0,0,1))); s.pstr.default_value=float(3.5*(1-k)+.0)
        else: M=M4.Translation((0,0,-9))
        s.p.matrix_world=M; s.ps.matrix_world=M@M4.Translation((0,0,.0045))
    def clear(s,q,k):
        """the cloth never cuts through a sleeve: whatever is inside the arm is pushed out to its surface"""
        q=q.astype(float).copy()
        for sd,(w,e) in s.d.fore.items():
            u=e-w; l=np.linalg.norm(u); u=u/l; w=w+u*.015; x=(q-w)@u; ra=q-w-np.outer(np.clip(x,0,l),u); d=np.linalg.norm(ra,axis=1); R=np.interp(x/l,[-.05,.0,.25,1.,1.1],[.0,.044,.052,.066,.066]); m=(d<R)&(x>-.02)&(x<l+.05)
            if m.any(): n=ra[m]/np.maximum(d[m],1e-4)[:,None]+[0,0,-.35]; n/=np.linalg.norm(n,axis=1)[:,None]; q[m]=q[m]-ra[m]+n*(R[m])[:,None]
        return q
    def points(s):
        P=[]
        for o in bpy.data.objects:
            if o.type=='MESH' and not o.hide_render and (o.name.startswith('D_') or o.name.startswith(WHEEL)): v=np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co',v); P.append(v.reshape(-1,3)@np.array(o.matrix_world.to_3x3()).T+np.array(o.matrix_world.translation))
        return np.vstack(P)
    def shoot(s,eye,yp,f,b,G,name):
        """-> layers, alpha, distance, index, camera (basis, focal length, centre x, centre y); only the part of the picture where something moving can be"""
        B=basis(*yp); q=(s.points()-np.array(eye))@B; m=q[:,2]>.02; u=q[m][:,:2]/q[m][:,2:]; k=(u[:,0]>b[0])&(u[:,0]<b[1])&(u[:,1]>b[2])&(u[:,1]<b[3])
        if k.sum()<12: return None
        u=u[k]; e=.03; x0,x1,y0,y1=max(b[0],u[:,0].min()-e),min(b[1],u[:,0].max()+e),max(b[2],u[:,1].min()-e),min(b[3],u[:,1].max()+e); y0=b[2] if (~m).any() else y0; w,h=max(16,round((x1-x0)*f)),max(16,round((y1-y0)*f))
        for l in bpy.data.collections['lights'].objects: l.hide_render=l.lightgroup not in G
        for c in [c for c in bpy.data.cameras]: bpy.data.cameras.remove(c)
        o=planar(V(eye),yp[0],yp[1],f,w,h); c=o.data; c.sensor_fit='HORIZONTAL'; c.sensor_width=36; c.lens=36*f/w; c.shift_x=(x0+x1)/2*f/w; c.shift_y=(y0+y1)/2*f/w; p='tmp_%s.exr'%name; exr(p,('object_index','position')); bpy.ops.render.render(write_still=True); L,a=dn.layers(p,G); P,i=passes(p); os.remove(p); d=np.linalg.norm(P-np.array(eye),axis=-1)*(np.abs(P).sum(-1)>1e-6); return L,a,d,i,(B,f,-x0*f-.5,y1*f-.5)
def phonepic():
    from PIL import Image,ImageDraw,ImageFont; im=Image.new('RGB',(260,572),(9,13,19)); d=ImageDraw.Draw(im); f=lambda s:ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',s); d.text((130,150),'Roadside Help',font=f(30),fill=(235,240,246),anchor='mm'); d.text((130,196),'On call',font=f(22),fill=(74,214,140),anchor='mm'); [d.ellipse([130+x-30,y-30,130+x+30,y+30],fill=(32,42,53)) for x in (-76,0,76) for y in (340,)]; d.ellipse([96,436,164,504],fill=(206,52,50)); return (np.asarray(im)/255.).astype('f4')**2.2
def store(n,r,eye):
    if r is None: np.savez(n+'.tmp.npz',none=1)
    else:
        L,a,d,i,(B,f,cx,cy)=r; k=np.ones((3,3)); m=(a>.5); D=np.where(m,d,0).astype('f4'); h4,w4=max(2,a.shape[0]//4),max(2,a.shape[1]//4); n_=cv2.resize(D,(w4,h4),interpolation=cv2.INTER_AREA); w_=cv2.resize(m.astype('f4'),(w4,h4),interpolation=cv2.INTER_AREA); s=np.where(w_>0,n_/np.maximum(w_,1e-6),0)
        ok=(w_>.0); out=s.copy()
        for q in (1.5,4,10,25,60): A_=cv2.GaussianBlur(out*ok,(0,0),q); W_=cv2.GaussianBlur(ok.astype('f4'),(0,0),q); z=(~ok)&(W_>.02); out[z]=(A_/np.maximum(W_,1e-6))[z]; ok=ok|z
        out[~ok]=.6; np.savez(n+'.tmp.npz',a=(np.clip(a,0,1)*255+.5).astype('u1'),d=out.astype('f2'),i=np.round(i).astype('u1'),B=B,cam=np.array([f,cx,cy]),eye=np.array(eye),**{g:np.clip(L[g],0,6e4).astype('f2') for g in L})
    os.replace(n+'.tmp.npz',n+'.npz')
def look6(L): W=dict(amb=.62*np.array([.62,.84,1.18]),disp=.9*np.array([.75,.95,1.1]),clu=.8*np.array([.8,.95,1.1]),line=1.5*np.array([.9,.95,1.05]),btn=.5*np.ones(3),haz=.0*np.ones(3),head=.03*np.ones(3),torch=.05*np.ones(3),torch2=.05*np.ones(3),dome=.05*np.ones(3)); I=sum(L[g]*W[g] for g in L); return (np.clip(1-np.exp(-2.2*I),0,1)**(1/2.2)*255).astype('u1')[...,::-1]
if __name__=='__main__':
    c=sys.argv[1]
    if c=='plan': plan()
    if c=='sheet':
        r=Rig(int(os.environ.get('SPP','10')),int(os.environ.get('TH','2'))); o=[]; Z=float(os.environ.get('Z','.3')); w,h=int(1080*Z),int(1920*Z)
        for q in sys.argv[3:]:
            t=float(q); hd=act.head(t); r.pose(t,jk(t),phone(t)); f=hd[3]*Z; b=[-540/hd[3],540/hd[3],-960/hd[3],960/hd[3]]; t0=time.time(); z=r.shoot(hd[4],hd[:2],f,b,['amb','disp','line'],'sheet%d'%os.getpid()); I=np.full((h,w,3),38,'u1')
            if z: L,a,d,i,(B,_,cx,cy)=z; p=look6(L); x0,y0=int(round(w/2-.5-cx)),int(round(h/2-.5-cy)); p=p[max(0,-y0):,max(0,-x0):]; al=a[max(0,-y0):,max(0,-x0):]; x0,y0=max(0,x0),max(0,y0); p=p[:h-y0,:w-x0]; al=al[:h-y0,:w-x0,None]; J=I[y0:y0+p.shape[0],x0:x0+p.shape[1]]; J[:]=(J*(1-al)+p*(al>.02)).clip(0,255)
            cv2.putText(I,'%.2f'%t,(6,20),0,.55,(90,220,255),1,cv2.LINE_AA); o.append(I)
        n=int(os.environ.get('N','6')); o+=[o[0]*0]*(-len(o)%n); cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[k:k+n]) for k in range(0,len(o),n)]),[1,90])
    if c=='run':
        me,nw=int(sys.argv[2]),int(sys.argv[3]); O=json.load(open('jobs.json')); os.makedirs(OUT,exist_ok=True); r=None; n=0; T0=time.time()
        a,b=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (0,10**9)
        for j in O:
            if O.index(j)%nw!=me or not a<=j['id']<b: continue
            f='%s/%04d'%(OUT,j['id'])
            if os.path.exists(f+'.npz'): continue
            r=r or Rig(SPP,int(os.environ.get('TH','2'))); r.pose(j['t'],j['jk'],j['ph']); r.s.cycles.samples=SPP if j['n']<6 else SPP+1; store(f,r.shoot(j['eye'],j['yp'],j['f'],j['b'],j['g'],'w%d'%me),j['eye']); n+=1; print('JOB',j['id'],round((time.time()-T0)/n,1),'s each',flush=True)
