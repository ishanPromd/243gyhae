"""Storyboard pages and overview chart, built from the CSV files."""
import csv,os,textwrap
from PIL import Image,ImageDraw,ImageFont
O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..');f=lambda s:ImageFont.load_default(s);R=lambda n:list(csv.DictReader(open(f'{O}/{n}.csv')))
sb=R('storyboard')
def wrap(d,x,y,t,s,col,wid):
    l=''
    for wd in t.split():
        if d.textlength(l+wd,font=f(s))>wid:d.text((x,y),l,font=f(s),fill=col);y+=s+5;l=''
        l+=wd+' '
    d.text((x,y),l,font=f(s),fill=col);return y+s+5
ix=lambda a,b:[r for r in sb if a<=int(r['start'])<b]
pages=[ix(0,92),ix(92,210),ix(210,300),ix(300,434),ix(434,510),ix(510,552)]
for i,p in enumerate(pages,1):
    cw=440 if len(p)<=4 else 330 if len(p)==5 else 300;ch=cw*16//9;cols=len(p);S=Image.new('RGB',(cols*(cw+20)+20,ch+330),(40,42,48));d=ImageDraw.Draw(S);d.text((20,14),f'The Stare - storyboard {i}/{len(pages)}',font=f(28),fill='white')
    for k,r in enumerate(p):
        x=20+k*(cw+20);y=60;S.paste(Image.open(f"{O}/{r['panel_image']}").resize((cw,ch),Image.LANCZOS),(x,y));y+=ch+8
        d.text((x,y),f"{r['panel_image'][11:-4]}   f{r['start']}-{r['end']}   {float(r['start_s']):.1f} s",font=f(22),fill=(255,190,120));y+=30
        y=wrap(d,x,y,r['action'],19,'white',cw);wrap(d,x,y+4,'Sound: '+r['sound'],17,(160,210,190),cw)
    S.save(f'{O}/storyboard_page_{i}.png',optimize=True)
W,L=1800,170;X=lambda a:L+a*(W-L-30)/552;S=Image.new('RGB',(W,900),(30,31,35));d=ImageDraw.Draw(S)
d.text((20,12),'The Stare - 552 frames at a glance',font=f(28),fill='white')
d.rectangle((X(286),60,X(306),840),fill=(58,60,72));d.rectangle((X(499),60,X(510),840),fill=(58,60,72));d.text((X(286)-22,842),'silence',font=f(16),fill='white')
inv=R('intensity')
for key,y0,col,nm in(('tension_0_5',200,(120,170,255),'Tension'),('comedy_0_5',340,(255,160,80),'Comedy')):
    d.text((20,y0-60),nm,font=f(20),fill=col)
    for r in inv:d.rectangle((X(int(r['start'])),y0-int(r[key])*22,X(int(r['end'])+1)-2,y0),fill=col)
mv=R('movement_timeline');cols={'lead':(242,122,46),'goose':(225,225,220),'hat man':(150,155,168)}
for j,k in enumerate(cols):
    y=380+j*62;d.text((20,y+10),k.capitalize(),font=f(20),fill=cols[k])
    for r in mv:
        if r['character']!=k:continue
        a,b=int(r['start']),int(r['end'])+1;still=r['drawing_rate'].startswith(('hold','single','not')) or r['motion']=='none'
        d.rectangle((X(a),y+(26 if still else 4),X(b)-2,y+44),fill=tuple(v//2 for v in cols[k]) if still else cols[k])
d.text((L,566),'Tall and bright = moving.  Low and dark = holding still.',font=f(16),fill=(170,175,185))
d.text((20,640),'Hat man',font=f(20),fill='white');d.text((20,664),'gets closer',font=f(16),fill=(170,175,185))
import re
for r in mv:
    if r['character']=='hat man':
        m=re.search(r'x(\d+)',r['detail'])
        if not m:continue
        x=int(m[1]);a=X(int(r['start']));b=X(int(r['end'])+1);y=730-(x-40)*1.1;d.line((a,y,b,y),fill=(230,90,120),width=5)
d.text((20,770),'Sound cues',font=f(20),fill=(100,205,140))
for r in R('cue_sheet'):
    if r['asset']=='CUT':continue
    g=max(4,(int(r['gain_db'])+40)*1.8);a=X(int(r['frame']));d.line((a,828,a,828-g),fill=(100,205,140),width=3)
for r in sb:
    if r['panel_image'][-5].isdigit() or r['panel_image'][-5]=='a':a=X(int(r['start']));d.line((a,60,a,840),fill=(95,98,110));d.text((a+3,56),r['shot'][1:],font=f(16),fill='white')
for s in range(0,24,2):d.text((X(min(s*24,546)),866),f'{s}s',font=f(16),fill=(170,175,185))
S.save(f'{O}/overview.png')
