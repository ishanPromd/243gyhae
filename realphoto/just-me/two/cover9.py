"""the cover: one picture without its caption, a little brighter, the title in the plain sky.  python cover9.py PICTURE OUT.jpg Y1 Y2 LINE1 LINE2"""
import sys; i,o,y1,y2,l1,l2=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6]; sys.argv=['x']
import comp9 as C,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont
C.CAP.clear(); X=(C.frame(i).astype('f4')/255)**(1/1.22); X=X+.60*X*(1-X)*(X-.28); im=(X.clip(0,1)*255).astype('f4'); f=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf",104); s=Image.new('L',(1080,1920),0); d=ImageDraw.Draw(s)
for x,y in ((l1,y1),(l2,y2)): d.text(((1080-d.textlength(x,font=f))/2,y),x,font=f,fill=255)
m=np.asarray(s).astype('f4')[...,None]/255; g=cv2.GaussianBlur(m[...,0],(0,0),18)[...,None]*.6; q=im*(1-g); q=q*(1-m)+m*250; Image.fromarray(q.clip(0,255).astype('u1')).save(o,quality=94,subsampling=0)
