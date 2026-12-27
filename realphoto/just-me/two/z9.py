"""a piece of one finished picture in full size: FR=folder python z9.py OUT x0 y0 x1 y1 FRAME.."""
import sys,cv2,numpy as np; a=sys.argv; sys.argv=['x']; import comp9 as C; x0,y0,x1,y1=map(int,a[2:6]); cv2.imwrite(a[1],np.hstack([C.frame(int(f))[y0:y1,x0:x1,::-1] for f in a[6:]]),[1,92])
