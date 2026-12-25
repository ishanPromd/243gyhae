"""Daniel, as he sees himself: sleeves and chest ("Hoodie" by Virtual Pandora), jeans ("Hoodie and Jeans" by lizhiqiang), bare hands ("hands animation" by hugo colauto), all CC BY 4.0.
Everything is posed with plain matrices; pose = wrists (place, direction of the fingers, direction of the palm, finger bend)."""
import sys; from car6 import *; import hand6 as H6,fig; from hand6 import rot,nz; from fig import sm
WHC=np.array([-.3857,.5545,.8643]); WHN=np.array([0,-.9615,.2748]); WHU=np.array([0,.2748,.9615]); RIM=.1785
def skin(tint=(1,1,1)):
    m=bpy.data.materials.new('skin'); m.use_nodes=True; t,b=nodes(m); N=t.nodes.new; L=t.links.new; i=N('ShaderNodeTexImage'); i.image=bpy.data.images.load(os.path.abspath('h_Image_0.png')); mu=N('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1.; mu.inputs[7].default_value=(*tint,1); L(i.outputs[0],mu.inputs[6]); L(mu.outputs[2],b.inputs['Base Color']); nm=N('ShaderNodeTexImage'); nm.image=bpy.data.images.load(os.path.abspath('h_Image_2.png')); nm.image.colorspace_settings.name='Non-Color'; q=N('ShaderNodeNormalMap'); q.inputs[0].default_value=1.; L(nm.outputs[0],q.inputs[1]); L(q.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.48; b.inputs['Subsurface Weight'].default_value=.10; b.inputs['Subsurface Radius'].default_value=(.008,.003,.0015); b.inputs['Subsurface Scale'].default_value=1.; return m
def denim():
    m=bpy.data.materials.new('denim'); m.use_nodes=True; t,b=nodes(m); N=t.nodes.new; L=t.links.new; i=N('ShaderNodeTexImage'); i.image=bpy.data.images.load(os.path.abspath('j_Image_2.png')); h=N('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=.8; h.inputs['Value'].default_value=.95; L(i.outputs[0],h.inputs['Color']); L(h.outputs[0],b.inputs['Base Color']); nm=N('ShaderNodeTexImage'); nm.image=bpy.data.images.load(os.path.abspath('j_Image_3.png')); nm.image.colorspace_settings.name='Non-Color'; q=N('ShaderNodeNormalMap'); q.inputs[0].default_value=1.; L(nm.outputs[0],q.inputs[1]); L(q.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.88; b.inputs['Sheen Weight'].default_value=.15; return m
def knit(c=(.085,.105,.125)):
    """soft sweatshirt cloth: heather yarn, a little fuzz at the edges"""
    m=bpy.data.materials.new('knit'); m.use_nodes=True; t,b=nodes(m); N=t.nodes.new; L=t.links.new; tc=N('ShaderNodeTexCoord'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=420.; n.inputs['Detail'].default_value=3.; L(tc.outputs['UV'] if False else tc.outputs['Generated'],n.inputs['Vector']); r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[1].position=.64; r.color_ramp.elements[0].color=(*[x*.62 for x in c],1); r.color_ramp.elements[1].color=(*[x*1.45 for x in c],1); L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color']); bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=.25; bp.inputs['Distance'].default_value=.0008; L(n.outputs[0],bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.92; b.inputs['Sheen Weight'].default_value=.18; b.inputs['Sheen Roughness'].default_value=.5; return m
def meshobj(n,v,f,mat,uv=None,sub=0):
    me=bpy.data.meshes.new(n); me.from_pydata(np.asarray(v).tolist(),[],f if isinstance(f,list) else np.asarray(f).tolist()); 
    if uv is not None: u=me.uv_layers.new(name='uv'); u.data.foreach_set('uv',np.asarray(uv).reshape(-1).astype('f4'))
    me.shade_smooth(); me.materials.append(mat); o=link(bpy.data.objects.new(n,me),'fg'); o.pass_index=9
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    return o
def put(o,v): o.data.vertices.foreach_set('co',np.asarray(v,'f4').ravel()); o.data.update()
FLIP=np.diag([-1.,-1.,1.]); CS=.95
def closeneck(V,F,c):
    """where the collar was cut away the cloth is closed again, like a bunched-up hood"""
    from collections import defaultdict; q,inv=np.unique(np.round(V,4),axis=0,return_inverse=True); inv=inv.reshape(-1); e=defaultdict(int); rep={}
    for f in F:
        g=inv[f]
        for i in range(len(f)): a,b=g[i],g[(i+1)%len(f)]; e[(a,b)]+=1; rep[a]=f[i]; rep[b]=f[(i+1)%len(f)]
    nx={a:b for a,b in e if (b,a) not in e}; out=[]; seen=set()
    for a in list(nx):
        if a in seen: continue
        l=[a]; seen.add(a)
        while nx[l[-1]] in nx and nx[l[-1]] not in seen: l.append(nx[l[-1]]); seen.add(l[-1])
        p=q[l]
        if len(l)>12 and p[:,2].mean()-c[2]>-.10 and abs(p[:,0].mean())<.10: out.append([rep[x] for x in l]); print('neck opening',len(l),(p.mean(0)-c).round(3),flush=True)
    n=len(V); T_=[(l[(i+1)%len(l)],l[i],n+k) for k,l in enumerate(out) for i in range(len(l))]; F=F.tolist() if F.shape[1]==3 else F.tolist(); return [list(f) for f in F]+[list(t) for t in T_],[(np.array(l),0.) for l in out]
class Driver:
    def __init__(s,legs=True):
        s.c=fig.Coat(False); s.sh=(s.c.J[1][0]+s.c.J[-1][0])/2; F=s.c.F; r=s.c.V-s.sh; keep=((r[:,2]>-.60)|(s.c.K==1))&~((r[:,2]>.035)&(np.abs(r[:,0])<.16)); s.cf=F[keep[F].all(1)]; s.cf,s.cap=closeneck(s.c.V,s.cf,s.sh); s.co=meshobj('D_coat',np.vstack([s.c.V,np.zeros((len(s.cap),3))]),s.cf,knit()); s.co.modifiers.new('w','WELD').merge_threshold=.0004
        s.arm=np.zeros(len(s.c.V)); 
        for g in (-1,1): m,up,fo=s.c.w[g]; s.arm[m]=up
        sk=skin(); s.h={g:H6.Hand(g) for g in (-1,1)}; s.ho={g:meshobj('D_hand%d'%g,s.h[g].pose([(0,0,0)]*4),s.h[g].f,sk,s.h[g].uv,1) for g in (-1,1)}
        if legs: j=np.load('jeans.npz'); s.jv=j['v']; s.jo=meshobj('D_jeans',s.jv,j['F'],denim(),j['uv'],1); s.legs()
        s.legsvis=legs
    def legs(s,out=(.10,.13),th=(1.61,1.58),sh=(.80,.92)):
        """a grown man's legs in a car seat: every ring of the trousers is carried along a line hip - knee - ankle that bends in a round knee. out: how far each knee falls outward, th, sh: angle of thigh and shin from straight down [rad]; first the left leg"""
        v=s.jv; X=v.copy(); ZH,ZK,ZA=.90,.50,.10; LT,LS=.475,.425; IPZ=lambda z,P:np.interp(z,[p[0] for p in P],[p[1] for p in P])
        for q,g in enumerate((1,-1)):                                                      # the garment's x is mirrored in the car: +1 is his left leg
            m=np.sign(v[:,0]+1e-9)==g; p=v[m]; z=p[:,2]; zz=np.arange(.02,1.0,.03); cx=np.array([np.mean([p[np.abs(z-a)<.03][:,0].min(),p[np.abs(z-a)<.03][:,0].max()]) if (np.abs(z-a)<.03).sum()>5 else np.nan for a in zz]); cy=np.array([np.mean([p[np.abs(z-a)<.03][:,1].min(),p[np.abs(z-a)<.03][:,1].max()]) if (np.abs(z-a)<.03).sum()>5 else np.nan for a in zz]); ok=~np.isnan(cx); hi=zz>.80; cx[hi]=g*.105; lo=zz<.13; cy[lo]=.035; cx=np.interp(z,zz[ok],cx[ok]); cy=np.interp(z,zz[ok],cy[ok])
            gx=IPZ(z,[(0,1.),(.10,1.),(.25,1.10),(.36,1.14),(.46,1.12),(.52,1.13),(.62,1.20),(.74,1.22),(.86,1.12),(.95,1.)]); gy=IPZ(z,[(0,1.),(.10,1.),(.25,1.08),(.36,1.05),(.46,.98),(.52,.99),(.62,1.05),(.74,1.06),(.86,1.04),(.95,1.)]); dx=(p[:,0]-cx)*gx; dy=(p[:,1]-cy)*gy
            l=np.where(z>ZK,(ZH-z)*LT/(ZH-ZK),LT+(ZK-z)*LS/(ZK-ZA)); a0,a1=th[q],sh[q]; S_=np.linspace(-.12,1.1,1221); k=np.clip((S_-(LT-.085))/.17,0,1); ph=a0+(a1-a0)*k*k*(3-2*k); ds=S_[1]-S_[0]; Cy=np.cumsum(-np.sin(ph))*ds; Cz=np.cumsum(-np.cos(ph))*ds; i0=120; Cy-=Cy[i0]; Cz-=Cz[i0]; f=np.interp(l,S_,ph); y0=np.interp(l,S_,Cy); z0=np.interp(l,S_,Cz)
            side=np.interp(l,[0,LT,LT+LS],[0,math.sin(out[q])*LT,math.sin(out[q])*LT*.80]); P=np.stack([g*(.105+side)+dx,y0+dy*np.cos(f),ZH+z0-dy*np.sin(f)],1); r=np.abs(dx)+np.abs(dy); wh=sm(-z,-1.00,-.84)[:,None]; X[m]=p*(1-wh)+P*wh
        s.lv=X; put(s.jo,(X-[0,0,.90])@FLIP.T*[1,1.0,1]+[-.385,.085,.560])
    def set(s,L,R,shoulder=(-.385,-.085,.930),recline=.33,twist=0.,roll=0.,shr=(0,0)):
        """L,R: dict(p=wrist, y=fingers, z=palm, f=finger pose, e=elbow hint) in car metres; None hides the hand's arm"""
        sh=np.array(shoulder,float); T=rot((0,0,1),twist)@rot((0,1,0),roll); A=T@FLIP*CS; inv=np.linalg.inv(A); hand={}; elb={}; k={1:L,-1:R}; s.fore={}
        for g,h in k.items():                                                            # garment side g=+1 is the left arm
            pl=inv@(np.array(h['p'],float)-sh)+s.sh; S0=s.c.J[g][0]; ar=.992*(np.linalg.norm(s.c.J[g][1]-S0)+np.linalg.norm(s.c.J[g][2]-s.c.J[g][1])); dl=np.linalg.norm(pl-S0)
            if dl>ar: h['p']=A@(S0+(pl-S0)*ar/dl-s.sh)+sh                                  # nobody's arm is longer than it is
            hand[g]=inv@(np.array(h['p'],float)-sh)+s.sh; elb[g]=inv@np.array(h.get('e',(-g*.45,-.25,-.85)),float)
        X,H=s.c.pose(hand=hand,elb=elb); Y=(X-s.sh)@A.T; a=s.arm[:,None]; Rr=T@rot((1,0,0),recline)@T.T; Y=Y*a+(Y@Rr.T)*(1-a); put(s.co,np.vstack([Y]+[(Y[l].mean(0)+k_*(Y[l]-Y[l].mean(0)).mean(0)+[0,0,.012])[None] for l,k_ in s.cap])+sh)
        for g,h in k.items():
            sd=-g; y=nz(h['y']); z=np.array(h['z'],float); z=nz(z-y*(z@y)); M=np.stack([np.cross(y,z),y,z],1); el=(A@(s.c.pose.__self__.J[g][1]*0)).sum()*0; P,R2=H[g]; fd=nz(A@(R2@nz(s.c.J[g][2]-s.c.J[g][1]))); f=M.T@fd; th=math.acos(max(-1,min(1,f[1]))); ax=np.cross([0,1.,0],f); B=np.eye(3) if np.linalg.norm(ax)<1e-5 else rot(ax,th)
            q=dict(H6.P[h['f']]) if isinstance(h['f'],str) else dict(curl=h['f'][:12].reshape(4,3),thumb=h['f'][12:16],spread=h['f'][16]); q['B']=B; v=s.h[sd].pose(**q); p=np.array(h["p"],float)+fd*.012; put(s.ho[sd],v@M.T+p); h['tips']=s.h[sd].tips@M.T+p; s.fore[sd]=(p,p-fd*float(np.linalg.norm(s.c.J[g][2]-s.c.J[g][1]))*CS)
def wheel(side,phi,beta=.6,pose='grip',along=0.,off=(.082,.026)):
    """a hand on the rim. phi: degrees from the top, clockwise (left hand about -75)"""
    a=rad(phi); eo=math.sin(a)*np.array([1.,0,0])+math.cos(a)*WHU; y=math.sin(beta)*eo-math.cos(beta)*WHN; z=-math.cos(beta)*eo-math.sin(beta)*WHN; return dict(p=WHC+RIM*eo-y*off[0]-z*off[1],y=y,z=z,f=pose)
if __name__=='__main__':
    import cv2,dn; a=sys.argv; W,H,spp=int(a[2]),int(a[3]),int(a[4]); load(); s=cycles(spp,int(os.environ.get('TH','2'))); G=('amb','disp','clu','line'); lights(G); d=Driver(); d.set(wheel(-1,-68),wheel(1,64)); o=[]
    for q in a[5:]:
        x=[float(v) for v in q.split(',')]; planar(V(x[:3]),x[3],x[4],x[5],W,H); exr('bd.exr'); bpy.ops.render.render(write_still=True); L,al=dn.layers('bd.exr',G); I=L['amb']*.6+L['line']*1.5+L['disp']*.8+L['clu']*.8; o.append((np.clip(1-np.exp(-2*I),0,1)**(1/2.2)*255).astype('u1')[...,::-1])
    cv2.imwrite(a[1],np.hstack(o),[1,92])
