"""where the glass of the touchscreen really is: it stands level in the dashboard (the first version of the picture was laid on 8 degrees askew)"""
import numpy as np
C=np.array([.016,.723,.869]); RT=np.array([.9973,-.0735,0]); UP=np.array([.0244,.3306,.9435])          # to the right, up, along the glass
Q=np.array([(-.0752,.1003),(.0764,.1003),(.0708,-.0932),(-.0740,-.0932)]); CORN=C+Q[:,:1]*RT+Q[:,1:]*UP; UW,UH=880,1100
def _h():
    A=[]; 
    for (u,v),(x,y) in zip(((0,0),(UW,0),(UW,UH),(0,UH)),Q): A+=[[u,v,1,0,0,0,-u*x,-v*x,-x],[0,0,0,u,v,1,-u*y,-v*y,-y]]
    return np.linalg.svd(np.array(A,float))[2][-1].reshape(3,3)
_H=_h()
def pt(u,v): p=_H@[u,v,1.]; return C+RT*p[0]/p[2]+UP*p[1]/p[2]          # pixel of the user interface -> place in the car
STAR=pt(736,772)
