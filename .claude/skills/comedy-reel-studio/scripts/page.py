"""Storyboard page.  python page.py PANEL_DIR captions.txt OUT.png   (one caption per line, | = line break; panels are p1.png, p2.png ...)"""
import sys
from PIL import Image,ImageDraw,ImageFont
d_,cap,out=sys.argv[1:4];C=[l.rstrip() for l in open(cap,encoding='utf-8') if l.strip()];W,H,P,N=480,853,24,3;R=-(-len(C)//N)
I=Image.new('RGB',(N*W+(N+1)*P,R*(H+92)+P),'#2B2D33');d=ImageDraw.Draw(I);f=ImageFont.load_default(23)
for i,t in enumerate(C):
    x,y=P+i%N*(W+P),P+i//N*(H+92);I.paste(Image.open(f'{d_}/p{i+1}.png').convert('RGB').resize((W,H),Image.LANCZOS),(x,y))
    for l in t.split('|'):
        if d.textlength(l,font=f)>W:print('caption too wide:',l)
    d.multiline_text((x+2,y+H+8),t.replace('|','\n'),font=f,fill='white',spacing=5)
I.save(out)
