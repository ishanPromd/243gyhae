import cv2,numpy as np,subprocess,sys
o=[]
for k0,n in ((2412,28),(2560,28),(2700,28),(2850,28)):
    s=(k0-1239)//60*60+1239; r=[]; p=subprocess.Popen(['ffmpeg','-v','error','-ss','%.4f'%(k0/30-.001),'-i','out/Just_Me.mp4','-frames:v',str(n),'-f','rawvideo','-pix_fmt','bgr24','-'],stdout=subprocess.PIPE)
    for j in range(n):
        im=np.frombuffer(p.stdout.read(1080*1920*3),'u1').reshape(1920,1080,3); b=np.load('fb9/%05d.npz'%(k0+j-225))['box']; f=1080/b[4]; cx,cy,h=(b[0]+b[2])/2*f,(b[1]+b[3])/2*f,max(150,(b[3]-b[1])*f*1.08); w=h*.62; q=cv2.warpAffine(im,np.float32([[180/w,0,90-cx*180/w],[0,290/h,145-cy*290/h]]),(180,290),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); r.append(np.clip(q*1.35,0,255).astype('u1'))
    p.kill(); o+=[np.hstack(r[:14]),np.hstack(r[14:])]
cv2.imwrite('pt/pz/fo.jpg',np.vstack(o))
