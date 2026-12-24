"""full.exr -> cab.npy (one clean picture per lamp) + where the screens are"""
import sys; sys.path.insert(0,'.'); import numpy as np,dn,cv2,car,math
from car import GR,CW,CH,CF,DISP,CLU,frame,EYE,YAW,PITCH; from mathutils import Matrix as M4,Vector as V
L,a=dn.layers(sys.argv[1],GR); k=a.shape[1]/CW
cam=M4.Translation(EYE)@M4.Rotation(-YAW,4,'Z')@M4.Rotation(math.pi/2+PITCH,4,'X'); inv=cam.inverted()
def px(p): q=inv@V(p); return (CW/2+CF*q.x/-q.z-.5,CH/2-CF*q.y/-q.z-.5)
def quad(D): F=frame(*D[:3]); w,h=D[3]/2,D[4]/2; return np.array([px(F@V(p)) for p in ((-w,h,0),(w,h,0),(w,-h,0),(-w,-h,0))],'f4')
np.save('cab.npy',np.stack([L[g] for g in GR]).astype('f2')); np.save('cab_a.npy',a.astype('f2')); np.savez('cab_q.npz',disp=quad(DISP),clu=quad(CLU)); print(L['amb'].shape,quad(DISP),quad(CLU))
