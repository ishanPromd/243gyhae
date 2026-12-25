"""the cover: one frame without its caption, with the title on the plain sun visor.  python poster6.py SECOND OUT.jpg"""
import sys; t,o=float(sys.argv[1]),sys.argv[2]; sys.argv=['x']
import film6 as F,numpy as np,cv2; from PIL import Image,ImageDraw
F.CAP.clear(); i=int(round(t*30)); X=np.asarray(F.frame(i,F.panes(i))).astype('f4')/255; X=np.clip(X,0,1)**(1/1.20); im=Image.fromarray(cv2.resize((X*255).astype('u1')[10:,3:-3],(1080,1920),interpolation=cv2.INTER_LANCZOS4)); s=Image.new('L',im.size,0); d=ImageDraw.Draw(s); L=[('He told them',345),('he was alone.',453)]; f=F.fo(96,'Bold')
for x,y in L: d.text(((1080-d.textlength(x,font=f))/2,y),x,font=f,fill=255)
g=cv2.GaussianBlur(np.asarray(s).astype('f4')/255,(0,0),16)[...,None]*.75; q=np.asarray(im).astype('f4')*(1-g); a=np.asarray(s).astype('f4')[...,None]/255; q=q*(1-a)+a*np.array([250,250,250]); Image.fromarray(q.clip(0,255).astype('u1')).save(o,quality=94,subsampling=0)
