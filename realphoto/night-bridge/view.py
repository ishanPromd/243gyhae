import cv2,numpy as np
def rot(yaw,pitch,roll):
    c,s=np.cos,np.sin; Y=np.array([[c(yaw),0,s(yaw)],[0,1,0],[-s(yaw),0,c(yaw)]]); P=np.array([[1,0,0],[0,c(pitch),-s(pitch)],[0,s(pitch),c(pitch)]]); R=np.array([[c(roll),-s(roll),0],[s(roll),c(roll),0],[0,0,1]]); return Y@P@R
def rays(w,h,vf,yaw,pitch,roll=0):
    """yaw 0 = middle of the panorama, + = right; pitch + = up; degrees"""
    f=h/2/np.tan(np.radians(vf)/2); u,v=np.meshgrid(np.arange(w)+.5-w/2,np.arange(h)+.5-h/2); d=np.stack([u/f,v/f,np.ones_like(u)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True)
    return (d@rot(*np.radians([yaw,pitch,roll])).T).astype('f4')
def look(P,d):
    H,W=P.shape[:2]; lon=np.arctan2(d[...,0],d[...,2]); lat=np.arcsin(np.clip(d[...,1],-1,1)); return cv2.remap(P,((lon/(2*np.pi)+.5)*W-.5).astype('f4'),((lat/np.pi+.5)*H-.5).astype('f4'),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
