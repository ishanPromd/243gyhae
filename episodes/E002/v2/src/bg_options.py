"""Ten background colours for E002. Only paper, ground shadow and scenery fill change; characters keep their approved colours."""
import os,sys,colorsys
D_=os.path.dirname(os.path.abspath(__file__));src=open(os.path.join(D_,'panels.py')).read().split("names=[n for n")[0]
exec(src)
O2=os.path.join(D_,'../color_options');os.makedirs(O2,exist_ok=True)
OPT=[('Clean white','#F6F6F3'),('Cool grey','#D3D8DD'),('Ice blue','#D3E6F0'),('Sky blue','#9CCBE8'),('Mint','#CDEBDD'),('Sage green','#B5CDB0'),('Blush pink','#F7D6DA'),('Bubblegum pink','#F3AFC2'),('Lavender','#DAD3F0'),('Evening violet','#A99BD0')]
def mul(h,k):return '#%02X%02X%02X'%tuple(int(int(h[i:i+2],16)*k) for i in(1,3,5))
SKIN=PAPER;_shape=shape
def shape(P,fill,*a,**k):_shape(P,mul(BG,.93) if fill=='#DEDCC0' else fill,*a,**k)
def ground():
    global PAPER
    PAPER=BG;scenery();PAPER=SKIN
def paper(col=None):c.set_source_rgb(*rgb(col or BG));c.paint()
def job(a):
    global BG,SH,rng
    i,n=a;BG=OPT[i][1];SH=mul(BG,.8);rng=np.random.default_rng(300);T[:]=[lambda x,y:(x,y)];paper();globals()['P'+n]();return a,grab().resize((1080,1920),Image.LANCZOS)
if __name__=='__main__':
    with ProcessPoolExecutor(8) as ex:R=dict(ex.map(job,[(i,n) for i in range(10) for n in('01b','09','13b')]))
    f=ImageFont.load_default;cw=420
    for pg in(0,1):
        S=Image.new('RGB',(5*(cw+20)+20,70+560+15+420+20),(40,42,48));d=ImageDraw.Draw(S)
        for k in range(5):
            i=pg*5+k;x=20+k*(cw+20);nm,hx=OPT[i];d.text((x,16),f'{i+1}  {nm}',font=f(32),fill='white')
            a=R[i,'09'].crop((0,470,1080,1910)).resize((cw,560),Image.LANCZOS);b=R[i,'13b'].crop((0,420,1080,1500)).resize((cw,420),Image.LANCZOS)
            S.paste(a,(x,65));S.paste(b,(x,640))
        S.save(f'{O2}/backgrounds_{pg+1}.png',optimize=True)
