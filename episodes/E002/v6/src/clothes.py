"""Six clothes options for the hat man."""
import os
D_=os.path.dirname(os.path.abspath(__file__));exec(open(os.path.join(D_,'panels.py')).read().split("names=[n for n")[0])
def job(a):
    global CO,HA,UM,LE,rng
    k,n=a;CO,HA,UM,LE=OUTFIT[k];rng=np.random.default_rng(300);T[:]=[lambda x,y:(x,y)];paper();globals()['P'+n]();return a,grab().resize((1080,1920),Image.LANCZOS)
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex:R=dict(ex.map(job,[(k,n) for k in OUTFIT for n in('02','13b')]))
    cw=350;S=Image.new('RGB',(6*(cw+16)+16,1010),(40,42,48));d=ImageDraw.Draw(S);nm=['Slate blue','Brown','Green','Plum','Dark red','Dark grey']
    for i,k in enumerate(OUTFIT):
        x=16+i*(cw+16);d.text((x,12),f'{i+1}  {nm[i]}',font=ImageFont.load_default(28),fill='white')
        S.paste(R[k,'13b'].crop((0,430,900,1690)).resize((cw,490),Image.LANCZOS),(x,55));S.paste(R[k,'02'].crop((0,500,860,1540)).resize((cw,423),Image.LANCZOS),(x,560))
    S.save(os.path.join(D_,'../clothes_options.png'),optimize=True)
