import numpy as np
from view import rot
F=1539.; NG=np.array([0,1,-81/F]); HD=3206/F; UP=-NG/np.linalg.norm(NG); FW=np.array([0,81/F,1.]); FW/=np.linalg.norm(FW)
def ground_y(z): return 1.65+81/F*z if z<12.1 else HD+25/F*z
def cam(p): return np.array([p[0],0,0])+UP*p[1]+FW*p[2]
GRAV=np.stack([np.array([1.,0,0]),UP,-FW]); grav=lambda X: GRAV@np.asarray(X,float)          # y up, -z ahead
at=lambda x,y,d:((x-700)/F*d,(y-500)/F*d,d)
LAMPS=[[(at(483,280,12.1),1.),(at(1175,270,12.1),1.)],[(at(860,432,24.3),1.)],[(at(545,478,33.),1.),(at(570,530,46.),1.4)]]
