"""the wide pictures of the empty car, one lamp per layer. python pano.py NAME STATION bg|wheel LON0 LON1 LAT0 LAT1 PPD SPP -> pano/NAME.npz"""
import sys,time; from car6 import *; import dn
def passes(f):
    c=dn.load(f); P=np.stack([c['Position.'+k] for k in 'XYZ'],-1); i=c.get('Object Index.X',c.get('IndexOB.X')); return P,i
def save(name,f,eye,box,groups=GR,**kw):
    L,a=dn.layers(f,groups); P,i=passes(f); d=np.linalg.norm(P-np.array(eye),axis=-1)*(np.abs(P).sum(-1)>1e-6); np.savez(name+'.tmp.npz',a=a.astype('f2'),d=d.astype('f2'),i=np.round(i).astype('u1'),box=np.array(box,float),**{g:np.minimum(L[g],6e4).astype('f2') for g in L},**kw); os.replace(name+'.tmp.npz',name+'.npz')
if __name__=='__main__':
    n,st,mode=sys.argv[1:4]; x0,x1,y0,y1,ppd,spp=map(float,sys.argv[4:10]); t=time.time(); load(); s=cycles(int(spp),int(os.environ.get('TH','4'))); lights(); eye=EYE if st=='0' else EYE1; s.cycles.adaptive_threshold=.02
    for o in bpy.data.objects:
        if o.type=='MESH': w=o.name.startswith(WHEEL); o.visible_camera=(w if mode=='wheel' else not w) and 'WindsheildWiper' not in o.name
    m=1. ; pano(eye,(x0-m,x1+m),(y0,y1),ppd); f='tmp_%s.exr'%n; exr(f,('object_index','position')); bpy.ops.render.render(write_still=True); save('pano/'+n,f,eye,(x0-m,x1+m,y0,y1)); os.remove(f); print('PANO',n,round(time.time()-t),'s',flush=True)
