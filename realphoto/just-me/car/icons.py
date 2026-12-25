"""white symbols for the buttons (drawn, no brand)"""
from PIL import Image,ImageDraw,ImageFont
import math,os
os.makedirs('tex',exist_ok=True); F=lambda s,w='SemiBold':ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',s)
def I(w=256,h=256): i=Image.new('RGBA',(w,h),(255,255,255,0)); return i,ImageDraw.Draw(i)
W=(255,255,255,255)
def txt(n,t,w,h,s,wt='SemiBold'): i,d=I(w,h); d.text((w/2,h/2),t,font=F(s,wt),fill=W,anchor='mm'); i.save(f'tex/{n}.png')
txt('t68','68°',256,128,96,'Medium'); txt('t70','70°',256,128,96,'Medium'); txt('ac','A/C',256,256,104)
i,d=I(); d.line([(128,30),(228,210),(28,210),(128,30)],fill=W,width=20,joint='curve'); d.line([(128,92),(178,182),(78,182),(128,92)],fill=W,width=13,joint='curve'); i.save('tex/haz.png')
i,d=I(); [d.ellipse([128+62*math.cos(a)-34,128+62*math.sin(a)-34,128+62*math.cos(a)+34,128+62*math.sin(a)+34],outline=W,width=13) for a in (math.radians(q) for q in (-90,30,150))]; d.ellipse([112,112,144,144],fill=W); i.save('tex/fan.png')
for n,box in (('def',0),('rdef',1)):
    i,d=I(); (d.rounded_rectangle([26,40,230,200],22,outline=W,width=13) if box else d.line([(24,190),(50,60),(128,40),(206,60),(232,190),(24,190)],fill=W,width=13,joint='curve'))
    for x in (84,128,172): d.line([(x+12*math.sin(y/14.),y) for y in range(84,236,3)],fill=W,width=13,joint='curve')
    i.save(f'tex/{n}.png')
i,d=I(512,512); d.ellipse([20,20,492,492],outline=W,width=5); [d.text((256,y),t,font=F(s),fill=W,anchor='mm') for t,y,s in (('ENGINE',150,62),('START',256,92),('STOP',356,72))]; i.save('tex/start.png')
i,d=I(128,512); [d.text((64,70+k*124),c,font=F(92 if k else 104,'Bold' if k==0 else 'Medium'),fill=(255,255,255,255 if k==0 else 110),anchor='mm') for k,c in enumerate('PRND')]; i.save('tex/prnd.png')
def pod(n,L):
    i,d=I(500,340)
    for x,y,k in L:
        if k in '+–': d.text((x,y),k,font=F(96),fill=W,anchor='mm')
        elif k=='ph': d.arc([x-44,y-22,x+44,y+66],200,340,fill=W,width=20); d.rounded_rectangle([x-50,y-2,x-22,y+24],7,fill=W); d.rounded_rectangle([x+22,y-2,x+50,y+24],7,fill=W)
        elif k in('l','r'): s=-1 if k=='l' else 1; d.line([(x-s*12,y-26),(x+s*14,y),(x-s*12,y+26)],fill=W,width=13,joint='curve')
        elif k=='ok': d.rounded_rectangle([x-30,y-30,x+30,y+30],14,outline=W,width=9)
        elif k=='v': d.polygon([(x-34,y-14),(x-12,y-14),(x+14,y-36),(x+14,y+36),(x-12,y+14),(x-34,y+14)],fill=W); d.arc([x+2,y-26,x+44,y+26],-60,60,fill=W,width=9)
        else: d.text((x,y),k,font=F(50),fill=W,anchor='mm')
    i.save(f'tex/{n}.png')
pod('podl',[(110,100,'+'),(110,240,'–'),(250,90,'v'),(250,250,'ph'),(400,100,'l'),(400,240,'r')]); pod('podr',[(110,100,'RES'),(110,240,'SET'),(250,170,'ok'),(400,100,'+'),(400,240,'–')])
