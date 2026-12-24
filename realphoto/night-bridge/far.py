"""The same man under the bridge lamps, as layers for the photo: for every lamp group his light and the shadow he throws. python far.py plate.npz OUT.npz"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import mitsuba as mi; mi.set_variant('llvm_ad_rgb'); import numpy as np,cv2
from man import *; import bmotion as M
F,PW,PH=1539.,2400,3600; OX,OY=PW/2-700,PH/2-500; c3,s3=np.cos(np.radians(3)),np.sin(np.radians(3))
def world(x,y,d): X,Y=(x-700)/F*d,(y-500)/F*d; return np.array([X,-(Y*c3-d*s3),-(Y*s3+d*c3)])                         # photo -> metres around the phone
LAMPS=[[(483,280,12.1),(1175,270,12.1)],[(860,432,24.3)],[(545,478,33.),(570,530,46.)]]
P=np.load(sys.argv[1]); B,Off,W=P['B'],P['Off'],P['W']; out={}; pr,_=parts(); T=mi.ScalarTransform4f
for i,t in enumerate((7.5,10.8,12.2)):
    x,y,d=M.who(t); foot=world(x,y,d); ppm=F/d; x0,x1,y0,y1=[int(v) for v in (OX+x-5*ppm,OX+x+5*ppm,OY+y-2.15*ppm,OY+y+2.3*ppm)]; w,h=x1-x0,y1-y0; sh=shapes(pr,foot+[0,-.05,0],yaw=0)
    cam=T([[-1,0,0,0],[0,c3,s3,0],[0,s3,-c3,0],[0,0,0,1]]); film={'type':'hdrfilm','width':PW,'height':PH,'crop_offset_x':x0,'crop_offset_y':y0,'crop_width':w,'crop_height':h,'component_format':'float32'}
    def go(ob,lights,alpha=False,spp=64):
        sc=mi.load_dict({'type':'scene','i':{'type':'path','max_depth':3},**ob,**{f'l{j}':{'type':'sphere','center':[float(v) for v in world(*q)],'radius':.22,'e':{'type':'area','radiance':20.}} for j,q in enumerate(lights)},'s':{'type':'perspective','fov':float(2*np.degrees(np.arctan(PH/2/F))),'fov_axis':'y','to_world':cam,'film':{**film,'pixel_format':'rgba' if alpha else 'rgb'},'sampler':{'type':'independent','sample_count':spp}}}); return np.array(mi.render(sc))
    gr={'g':{'type':'rectangle','to_world':T().translate([float(v) for v in foot]).rotate([1,0,0],-90).scale(90),'b':{'type':'diffuse','reflectance':{'type':'rgb','value':[.82,.85,.90]}}}}
    a=go(sh,[],True,32)[...,3]; fy,fx=int(OY+y),int(OX+x); r=max(3,int(.25*ppm)); m_,s_=[],[]
    for g in range(3):
        both=go({**sh,**gr},LAMPS[g],spp=24); no=go(gr,LAMPS[g],spp=24); G0=np.median(no[int(2.15*ppm)-r:int(2.15*ppm)+r,int(5*ppm)-r:int(5*ppm)+r].reshape(-1,3),0)
        Lg=np.median(((B-Off)*W[g][...,None])[fy-r:fy+r,fx-r:fx+r].reshape(-1,3),0); k=Lg/np.maximum(G0,1e-9)[::-1]; m_.append(np.minimum(both[...,::-1]*k,6)); nn=no.mean(-1); q=np.clip(cv2.GaussianBlur(both.mean(-1),(0,0),1.2)/np.maximum(cv2.GaussianBlur(nn,(0,0),1.2),1e-9),0,1); ok=cv2.GaussianBlur((nn>.02*G0.mean()).astype('f4'),(0,0),4); s_.append(1-(1-q)*ok**2); print(i,g,'snow at his feet',Lg.round(3),flush=True)
    out.update({f'm{i}':np.stack(m_).astype('f4'),f's{i}':np.stack(s_).astype('f4'),f'a{i}':a.astype('f4'),f'o{i}':np.array([x0,y0]),f'g{i}':np.median(Off[fy-r:fy+r,fx-r:fx+r].reshape(-1,3),0)})
np.savez(sys.argv[2],**out)
