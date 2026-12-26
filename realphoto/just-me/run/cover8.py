"""the cover: one picture without its caption, a little brighter, the title on the plain sun visor.  python cover8.py PICTURE OUT.jpg Y1 Y2"""
import sys; i,o,y1,y2=int(sys.argv[1]),sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); sys.argv=['x']
import comp8 as C,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFont
C.CAP.clear(); X=(C.frame(i).astype('f4')/255)**(1/1.30); X=X+.55*X*(1-X)*(X-.30); im=(X.clip(0,1)*255).astype('f4'); f=ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Bold.otf",96); s=Image.new('L',(1080,1920),0); d=ImageDraw.Draw(s)
for x,y in (('He told them',y1),('he was alone.',y2)): d.text(((1080-d.textlength(x,font=f))/2,y),x,font=f,fill=255)
m=np.asarray(s).astype('f4')[...,None]/255; g=cv2.GaussianBlur(m[...,0],(0,0),16)[...,None]*.7; q=im*(1-g); q=q*(1-m)+m*250; Image.fromarray(q.clip(0,255).astype('u1')).save(o,quality=94,subsampling=0)
