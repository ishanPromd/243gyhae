"""what the rear-view mirror shows of the car behind him, one picture for every way the other one sits. python mirror6.py keys | run STEP OF | still OUT KEY.."""
import sys,json,time; from sitter6 import *; import dn,cv2; sys.path.insert(0,'../film')
BOX=(27.,51.,7.,16.); PPD=30.; G=("amb","disp","clu","line","haz","head","torch","torch2","rear","dome","truck","rhaz")
HX,HZ=math.tan(rad(20)),math.tan(rad(10.8)); _BH=[]
def behind():
    """the wet road, the trees and the sky behind the car, and what the hazard lights do to them (1 = sky at the horizon)"""
    if _BH: return _BH
    w,h=2400,1260; X,Y=np.meshgrid((np.arange(w)+.5)/w*2-1,1-(np.arange(h)+.5)/h*2); X=X*HX; Y=Y*HZ; r=np.random.default_rng(11); g=lambda s,q=None:(lambda n:n/n.std())(cv2.GaussianBlur(r.normal(size=(h,w)).astype('f4'),(0,0),s)); X=X-.02          # X,Y: tangents to the right (as he looks back turned round) and up
    sky=.80*np.exp(-np.maximum(Y,0)*2.2)+.16+.05*g(120); I=sky
    def ridge(s,a,sd): q=np.random.default_rng(sd).normal(size=w); return cv2.GaussianBlur(q.astype('f4')[None],(0,0),s)[0]/cv2.GaussianBlur(np.random.default_rng(1).normal(size=w).astype('f4')[None],(0,0),s)[0].std()*a
    for k,(dist,lum) in enumerate(((.012,.30),(.030,.16),(.060,.085))):          # far trees are paler, near ones stand higher and darker
        xx=X[0]; op=.012+.040*k; tp=.012+np.clip(np.abs(xx-.006)-op,0,9)*(.34+.10*k)+ridge(22,.006+.004*k,30+k)+ridge(6,.003+.0022*k,50+k)+ridge(2.2,.0012*k,90+k); q_=np.clip((np.abs(xx-.006)-op*.35)/(op*.9),0,1); tp=tp*q_-.006*(1-q_); tp=np.minimum(tp,.13+.03*k+ridge(14,.012,70+k)); m=np.clip((tp[None]-Y)/.004,0,1)*(Y>-.004); m=m*np.clip(1.05+.22*g(5)*(.5+.5*(tp[None]-Y<.03)),0,1); I=I*(1-m)+lum*(1+.25*g(9))*m
    gr=Y<=0; D=1.28/np.maximum(-Y,1e-3); rx=X*D; verge=.055*(1+.35*g(3)); wet=.80*np.exp(-np.maximum(-Y,0)*1.6); road=wet*(.34+.10*np.clip(g(2.5),-1.5,3))*(np.exp(-((X-.004)/(.03+(-Y)*.55))**2)*.85+.18); on=np.clip((3.5-np.abs(rx+1.7))/.25,0,1); I=np.where(gr,verge*(1-on)+road*on,I); ln=np.exp(-((np.abs(rx+1.7)-3.15)/.07)**2)+np.exp(-((rx+1.7)/.06)**2)*((D%9)<4.5); I=np.where(gr,I+.22*ln*np.exp(-D/45)*(D<200),I); mist=np.exp(-(Y/.045)**2)*.22; I=I*(1-mist*.8)+mist*.55
    I=cv2.GaussianBlur(I.astype('f4'),(0,0),3.2); Hz=np.where(gr,np.exp(-D/9.)*(.35+.75*on*(.6+.35*np.clip(g(3),-1,3)))+.25*np.exp(-D/22),np.exp(-((np.abs(X)-.55)/.45)**2)*np.exp(-np.maximum(Y,0)*3)*.22*(1+.4*g(6))+.10*np.exp(-Y*7)); Hz=cv2.GaussianBlur(Hz.astype('f4'),(0,0),3.5)
    yy,xx=np.mgrid[0:h,0:w]                                                                # raindrops on the back window: little lenses, upside-down pictures of sky and road
    for k in range(620):
        cx,cy=r.uniform(0,w),r.uniform(0,h); R=float(np.clip(r.lognormal(1.75,.45),2.6,14)); a=slice(max(0,int(cy-R*1.6)),int(cy+R*1.6)+1); b=slice(max(0,int(cx-R*1.5)),int(cx+R*1.5)+1); u=(xx[a,b]-cx)/R; v=(yy[a,b]-cy)/(R*1.18); q=u*u+v*v; m=np.clip((1-q)*R*.6,0,1); d=.10+.62*np.clip((v+.15)*1.1,0,1)**1.4+.9*np.exp(-((u+.3)**2+(v+.42)**2)/.03)*.35; I[a,b]=I[a,b]*(1-m*.85)+d*m*.85; Hz[a,b]=Hz[a,b]*(1-m*.6)+(.22*np.clip(-v+.2,0,1))*m*.6
    _BH.extend([np.clip(I,0,4),np.clip(Hz,0,4)]); return _BH
def keys():
    import tl as T; A=T.AT; P,C=T.PASS,T.CLICK; k=A['d24']; o={}
    def ez(t,Q):
        for (a,x),(b,y) in zip(Q,Q[1:]):
            if t<=b: return x+(y-x)*float(sm(np.float64(t),a,b)) if t>a else x
        return Q[-1][1]
    RI=[(P-11,0),(P-4.2,1),(P-1.05,1),(P-.35,.12),(T.LAMP+4,.12),(84,.80),(T.BREATH,.86),(T.TORCH,.86),(T.TORCH+.7,.62),(k-.6,.70),(k+1.6,1.),(C+3,1.)]; TU=[(P-2.6,0),(P-1.7,.85),(P-1.0,.85),(P-.35,.2),(P+2,0),(k-.6,0),(k+.4,-.25),(k+1.5,0),(C,0)]; LE=[(k+1.2,0),(C-.2,.25),(C+.25,.25),(C+1.7,1.),(C+4,1.)]
    for i in range(0,int(T.OPEN*30)+40):
        t=i/30; r,tu,le=ez(t,RI),ez(t,TU),ez(t,LE); br=.012*np.sin(t*1.35); o[i]=f'{int(round(min(1,r+br*(r>.5))*24)):02d}_{int(round(tu*20)+50):02d}_{int(round(le*24)):02d}' if r>=.02 else '00_50_00'
        if P+.2<t<T.LAMP+4: o[i]='00_50_00'
    json.dump(o,open('mirror6.json','w')); K=sorted(set(o.values()),key=lambda k:min(i for i,v in o.items() if v==k)); json.dump(K,open('mkeys6.json','w')); print(len(o),'frames',len(K),'pictures')
def stage(spp,th):
    load('car6lo.blend' if os.environ.get('LO') else 'car6.blend'); s=cycles(spp,th); lights(list(GR)+['truck','rhaz']); s.cycles.max_bounces=5; s.cycles.adaptive_threshold=.03; S=Sitter()
    for nm,lg,ra,ad in (('dusk','rear',30.,0),('duskhaz','rhaz',28.,1)):                          # the road behind the car as the mirror sees it: a picture on a big ball
        m=bpy.data.materials.new(nm); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); N=t.nodes.new; L=t.links.new; e=N('ShaderNodeEmission'); o_=N('ShaderNodeOutputMaterial'); tc=N('ShaderNodeTexCoord'); sx=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],sx.inputs[0]); ng=N('ShaderNodeMath'); ng.operation='MULTIPLY'; ng.inputs[1].default_value=-1.; L(sx.outputs[1],ng.inputs[0]); uv=[]
        for k,(ax,hw) in enumerate(((0,HX),(2,HZ))): dv=N('ShaderNodeMath'); dv.operation='DIVIDE'; L(sx.outputs[ax],dv.inputs[0]); L(ng.outputs[0],dv.inputs[1]); ma=N('ShaderNodeMath'); ma.operation='MULTIPLY_ADD'; ma.inputs[1].default_value=.5/hw; ma.inputs[2].default_value=.5+(.040*.5/hw if ax==2 else 0); L(dv.outputs[0],ma.inputs[0]); uv.append(ma)
        cb=N('ShaderNodeCombineXYZ'); L(uv[0].outputs[0],cb.inputs[0]); L(uv[1].outputs[0],cb.inputs[1]); im=N('ShaderNodeTexImage'); im.extension='EXTEND'; pic=behind()[ad]; i=bpy.data.images.new(nm,pic.shape[1],pic.shape[0],float_buffer=True); i.colorspace_settings.name='Non-Color'; i.pixels.foreach_set(np.dstack([pic[::-1]]*3+[np.ones_like(pic)]).astype('f4').ravel()); i.pack(); im.image=i; L(cb.outputs[0],im.inputs[0]); L(im.outputs[0],e.inputs[0])
        if ad: tr=N('ShaderNodeBsdfTransparent'); aa=N('ShaderNodeAddShader'); L(tr.outputs[0],aa.inputs[0]); L(e.outputs[0],aa.inputs[1]); L(aa.outputs[0],o_.inputs[0])
        else: L(e.outputs[0],o_.inputs[0])
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=ra,location=(0,.45,1.28)); o=bpy.context.object; o.name='REAR'+nm; o.data.materials.append(m); o.lightgroup=lg; o.visible_camera=o.visible_diffuse=o.visible_shadow=o.visible_transmission=False; m.cycles.emission_sampling='NONE'
    for o in bpy.data.objects:
        if o.type=='LIGHT': o.visible_glossy=False
        if o.name.startswith(('Driver Seat_','Windsheild Rear Null','GLASS Windsheild Rear')) or 'SeatBelts Front' in o.name: o.visible_glossy=False          # he sits there himself
    for q in (-1,1): p=V((-2.65+q*.95,-22.,1.05)); l=lamp('SPOT','tr%d'%q,p,(-.3,.6,1.0),60*(25.**2)**.62,.11,None,'truck',cone=1.2,blend=.8)
    for o in bpy.data.objects:
        if 'WindsheildWiper' in o.name: o.visible_camera=False
        if o.name.startswith(WHEEL): o.visible_camera=False
    return S,s
def shoot(s,k,S,spp=None):
    r,tu,le=[int(x) for x in k.split('_')]; S.set(r/24,(tu-50)/20,le/24); [setattr(o,'hide_render',r==0) for o in (S.o,S.h,S.t)]
    for c in list(bpy.data.cameras): bpy.data.cameras.remove(c)
    pano(EYE,BOX[:2],BOX[2:],PPD); f='tmp_m%d.exr'%os.getpid(); exr(f,('object_index',)); bpy.ops.render.render(write_still=True); L,a=dn.layers(f,G); c=dn.load(f); i=c.get('Object Index.X',c.get('IndexOB.X')); os.remove(f); return L,a,i
if __name__=='__main__':
    a=sys.argv; os.makedirs('mir6',exist_ok=True)
    if a[1]=='keys': keys(); sys.exit()
    S,s=stage(int(os.environ.get('SPP','20')),int(os.environ.get('TH','2')))
    if a[1]=='still':
        o=[]
        for k in a[3:]: L,al,i=shoot(s,k,S); W=dict(amb=.5,disp=1.,line=1.,truck=.05,rear=.05,head=.0); I=sum(L[g]*v for g,v in W.items()); o.append((np.clip(1-np.exp(-2.5*I),0,1)**(1/2.2)*255).astype('u1')[...,::-1])
        cv2.imwrite(a[2],np.vstack(o)); print('idx',np.unique(np.round(i)))
    else:
        for j,k in enumerate(json.load(open('mkeys6.json'))):
            f=f'mir6/{k}.npz'
            if j%int(a[3])!=int(a[2]) or os.path.exists(f): continue
            t0=time.time(); L,al,i=shoot(s,k,S); np.savez(f+'.tmp.npz',a=al.astype('f2'),i=np.round(i).astype('u1'),**{g:np.clip(L[g],0,6e4).astype('f2') for g in G}); os.replace(f+'.tmp.npz',f); print('MIR',k,round(time.time()-t0,1),flush=True)
