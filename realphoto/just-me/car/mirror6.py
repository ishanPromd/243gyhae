"""what the rear-view mirror shows of the car behind him, one picture for every way the other one sits. python mirror6.py keys | run STEP OF | still OUT KEY.."""
import sys,json,time; from sitter6 import *; import dn,cv2; sys.path.insert(0,'../film')
BOX=(27.,51.,1.5,19.5); PPD=30.; G=("amb","disp","clu","line","haz","head","torch","torch2","rear","dome","truck")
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
    load('car6lo.blend' if os.environ.get('LO') else 'car6.blend'); s=cycles(spp,th); lights(list(GR)+['truck']); s.cycles.max_bounces=5; s.cycles.adaptive_threshold=.03; S=Sitter()
    m=bpy.data.materials.new('dusk'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); o_=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o_.inputs[0]); bpy.ops.mesh.primitive_uv_sphere_add(segments=24,ring_count=12,radius=30,location=(0,0,1)); o=bpy.context.object; o.name='REAR'; o.data.materials.append(m); o.lightgroup='rear'; o.visible_camera=o.visible_diffuse=o.visible_shadow=o.visible_transmission=False; m.cycles.emission_sampling='NONE'          # everything outside, as the mirror sees it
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
