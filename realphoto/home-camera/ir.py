"""turns a real daytime room photo into what a cheap infrared home camera sees at night"""
import numpy as np,cv2,os
W,H=1080,1350; HERE=os.path.dirname(os.path.abspath(__file__)); G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
yy,xx=np.mgrid[0:H,0:W].astype('f4')
def poly(p,soft=2): m=np.zeros((H,W),'u1'); cv2.fillPoly(m,[np.int32(np.array(p,float)*2)],255,cv2.LINE_AA); return G(m.astype('f4')/255,soft)     # points as seen in the 540x675 preview
R=dict(living=(.75,4.6),bed=(1.3,5.2),hall=(.9,6.5),stairs=(.8,6.))
def room(n):
    z=np.load(f'{HERE}/v_{n}.npz'); lin,disp=z['lin'],z['disp']; a,b=R[n]; d=1/(disp*(1/a-1/b)+1/b)
    L=lin@np.array([.45,.45,.10],'f4'); m=np.median(L); L=np.clip(L/m,.004,6); lg=np.log(L); illum=cv2.bilateralFilter(G(lg,6).astype('f4'),0,.9,40) if False else G(lg,70); al=np.exp(lg-.80*illum); al=al/np.percentile(al,90)*.62; al=np.clip(al,.012,.95)
    if n=='living':
        w=poly([(441,128),(470,112),(540,88),(540,418),(500,402),(441,376)],3); out=.006+.010*np.exp(-((yy-900)/500)**2); al=al*(1-w)+w*out; d=d*(1-w)+w*9
        dk=poly([(352,140),(388,140),(388,362),(352,362)],2.5); d=d*(1-dk)+dk*7.
        ar=poly([(62,250),(62,150),(80,118),(110,112),(134,140),(142,200),(142,262),(120,266),(118,300),(78,300),(74,252)],3); d=d+ar*1.2
    if n=='bed':
        w=poly([(1000-540,196),(1073-540,186),(1080-540,186),(1080-540,372),(1040-540,404),(985-540,408),(1026-540,360),(1031-540,205)],2.5); d=d*(1-w)+w*8.; al=al*(1-w*.45)
        w=poly([(0,100),(262,108),(262,300),(240,322),(192,300),(150,296),(0,304)],9)
        for (cx,cy,rr) in ((49,300,30),(207,280,24)): w=w*(1-np.exp(-(((xx/2-cx)/rr)**2+((yy/2-cy)/(rr*1.15))**2)**3))
        flat=al/np.maximum(G(al,16),1e-3); al=al*(1-w)+w*.40*np.clip(flat,.8,1.12)                                  # the lamps are off at night
        for (cx,cy) in ((49,281),(207,262)): g=np.exp(-(((xx/2-cx)/24)**2+((yy/2-cy)/20)**2)**2); al=al*(1-.38*g)
        al=np.where(al>.34,.34+.42*(1-np.exp(-(al-.34)/.42))*.62,al)
    if n=='stairs':
        w=poly([(75,-8),(118,-8),(112,150),(44,130)],2.5); al=al*(1-w)+w*.012
    if n=='hall':
        w=poly([(1943-1620,224),(2042-1620,224),(2036-1620,456),(1940-1620,452)],2.5); d=d*(1-w)+w*9.
    e=(1/d)**1.55; r2=((xx-W/2)/(W/2))**2+((yy-H*.53)/(H/2))**2; beam=.045+.955*np.exp(-r2/.62)
    return dict(al=al.astype('f4'),d=d.astype('f4'),beam=beam.astype('f4'),e=e.astype('f4'))
def light(r,exp=1.): return r['al']*r['e']*r['beam']*exp
def ae(I): return .185/np.percentile(I,72)
def look(I): x=np.maximum(I,0); return np.clip(1-np.exp(-1.9*x),0,1)**(1/1.85)
if __name__=='__main__':
    o=[]
    for n in ('living','bed','hall','stairs'): r=room(n); I=light(r); I*=ae(I); o.append(cv2.resize((look(I)*255).astype('u1'),(540,675),interpolation=cv2.INTER_AREA))
    cv2.imwrite('ir.jpg',np.hstack(o),[1,90])
