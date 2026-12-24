"""The other one: only ever an outline. Metres, feet at 0; head may lean."""
import numpy as np,cv2
from scipy.interpolate import splprep,splev
PPM=420; TW,TH=int(1.5*PPM),int(2.1*PPM); G=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
px=lambda x,y:(TW/2+x*PPM,TH-(.08+y)*PPM)
def curve(P,n=400,s=0.): P=np.array(P,float); tck,_=splprep([np.r_[P[:,0],P[0,0]],np.r_[P[:,1],P[0,1]]],s=s,per=1,k=3); return np.stack(splev(np.linspace(0,1,n),tck),1)
COAT=[(.06,1.565),(.13,1.552),(.195,1.528),(.243,1.476),(.255,1.39),(.243,1.27),(.226,1.12),(.222,.98),(.228,.82),(.236,.66),(.228,.555),(.12,.535),(.0,.548),(-.11,.528),(-.205,.540),(-.216,.65),(-.205,.82),(-.200,.98),(-.212,1.12),(-.236,1.26),(-.246,1.37),(-.234,1.452),(-.186,1.508),(-.12,1.538),(-.04,1.56)]
ARM=[[(.205,1.47),(.252,1.41),(.272,1.30),(.279,1.14),(.284,.99),(.286,.88),(.283,.80),(.270,.735),(.246,.728),(.232,.79),(.226,.90),(.214,1.02),(.196,1.18)],[(-.205,1.45),(-.250,1.39),(-.270,1.27),(-.286,1.12),(-.300,.97),(-.303,.87),(-.302,.79),(-.288,.72),(-.262,.716),(-.250,.78),(-.244,.88),(-.226,1.00),(-.196,1.17)]]
HEAD=[(.0,1.885),(.062,1.871),(.106,1.830),(.127,1.765),(.129,1.695),(.121,1.630),(.128,1.580),(.165,1.548),(.0,1.50),(-.160,1.535),(-.124,1.572),(-.114,1.630),(-.121,1.695),(-.119,1.765),(-.099,1.830),(-.056,1.872)]
LEG=[[(.012,.62),(.024,.42),(.036,.24),(.040,.10),(.036,.03),(.046,.0),(.140,.0),(.150,.03),(.142,.085),(.146,.20),(.164,.42),(.180,.62)],[(-.180,.62),(-.160,.42),(-.148,.20),(-.150,.085),(-.176,.035),(-.172,.004),(-.082,.0),(-.056,.03),(-.052,.10),(-.044,.24),(-.030,.42),(-.004,.62)]]
def outline(tilt):
    m=np.zeros((TH*2,TW*2),'f4'); f=lambda P:cv2.fillPoly(m,[np.round(np.array([px(*p) for p in P])*2).astype(int)],1.,cv2.LINE_AA)
    f(curve(COAT)); [f(curve(l)) for l in LEG+ARM]; a=np.radians(tilt); c,s=np.cos(a),np.sin(a); H=np.array(HEAD); d=H-[.0,1.54]; k=np.clip((H[:,1]-1.50)/.12,0,1)[:,None]; H=H*(1-k)+(np.stack([d[:,0]*c+d[:,1]*s,-d[:,0]*s+d[:,1]*c],1)+[.0,1.54])*k; f(curve(H))
    m=cv2.resize(m,(TW,TH),interpolation=cv2.INTER_AREA); r=np.random.default_rng(5); e=G(r.normal(size=m.shape).astype('f4'),7); e/=e.std(); e2=G(r.normal(size=m.shape).astype('f4'),2.2); e2/=e2.std()
    return np.clip((G(m,2.6)+.045*e+.03*e2-.5)*5+.5,0,1).astype('f4')                                   # cloth is never a clean line
def rim(m): return (np.clip(m-np.roll(G(m,4.),9,0),0,1)*m).astype('f4')                                     # snow dust on hood and shoulders
if __name__=='__main__': cv2.imwrite('shape.jpg',np.hstack([255-255*outline(a) for a in (0,5,13)]))
