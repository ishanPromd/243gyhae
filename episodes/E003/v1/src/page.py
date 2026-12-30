"""storyboard page: python page.py PANELDIR OUT.png"""
import sys
from PIL import Image,ImageDraw,ImageFont
C=['1. 0.0 s  Hook: a huge fluffy sheep,|the proud master, open shears','2. 1.0-4.4 s  SNIP. SNIP. SNIP.|Then a show-off swing past his face','3. 4.4 s  Silence. Nobody moves.|Half of his moustache slowly tips over','4. 7.0 s  It drops onto the wool. "Pit."|He has not noticed yet','5. 9.0 s  Color stripes. Everyone laughs,|even the sheep. He touches his lip','6. 12.4 s  The laugh text stops.|He lifts two shears. Too quiet','7. 14.2 s  He explodes at them','8. 15.2 s  Quiet. All of them are shaved.|His new moustache is made of wool','9. 16.8 s  Half of it falls off again.|All eyes look at him. Hard cut, 17.5 s']
W,H,P=480,853,24;I=Image.new('RGB',(3*W+4*P,3*(H+92)+P),'#2B2D33');d=ImageDraw.Draw(I);f=ImageFont.load_default(23)
for i,t in enumerate(C):
    x,y=P+i%3*(W+P),P+i//3*(H+92);I.paste(Image.open(f'{sys.argv[1]}/p{i+1}.png').resize((W,H),Image.LANCZOS),(x,y));d.multiline_text((x+2,y+H+8),t.replace('|','\n'),font=f,fill='white',spacing=5)
I.save(sys.argv[2])
