"""The Perfect Photo: sound mix.  python mix.py RAW_DIR OUT.wav   (CC0 files listed in sound_assets.csv; never commit them)"""
import sys,os
D_=os.path.dirname(os.path.abspath(__file__));sys.path.insert(0,os.path.join(D_,'../../../../.claude/skills/comedy-reel-studio/scripts'))
from audiokit import *
import audiokit as ak
init(536,sys.argv[1]);M=-90
bed_('564437',[(0,-35),(127,-35),(130,-38),(160,-40),(164,M),(194,M),(197,-38),(275,-37),(325,-37),(326,M),(379,M),(381,-36),(429,-37),(431,M),(501,M),(502,-34),(536,-34)],lo=150,hi=6500,why='sea bed; mutes f164-194, f326-379, f431-501')
def whistle(notes,vib=6.2):
    """little tune made in code: (midi, frames)"""
    o=[];ph=0;last=None
    for n,d in notes:
        N=int(d*2000)
        if n is None:o.append(np.zeros(N));last=None;continue
        f1=440*2**((n-69)/12);f0=last or f1*.94;t=np.arange(N)/SR;f=f1+(f0-f1)*np.exp(-t/.022);f*=1+.007*np.sin(2*np.pi*vib*t)*np.clip(t/.12,0,1)
        p=ph+2*np.pi*np.cumsum(f)/SR;ph=p[-1];e=np.clip(t/.02,0,1)*np.clip((N/SR-t)/.035,0,1);o.append((np.sin(p)+.06*np.sin(2*p))*e+.05*noise(N/SR,1500,6000,9)[:N]*e);last=f1
    x=np.concatenate(o);return x/abs(x).max()
TUNE=[(84,8),(88,8),(91,12),(88,4),(89,8),(86,8),(84,12),(None,4),(86,8),(89,8),(93,12),(91,4),(89,8),(88,8)]
put(1,whistle(TUNE),-16,8,'X10','he whistles, sees nothing')
step=lambda:(lambda a,b:fades(np.r_[a,np.zeros(len(b)-len(a))]*.75+b*.7,.001,.03))(foot(),thud())
for f,p in((21,3),(34,-2),(51,10),(62,3),(80,18),(91,10),(111,26),(122,20)):put(f,step(),-11,p,'X02','foot lands on wood')
put(.2,thud(),-14,-5,'X05','first frame')
put(15,clip('536757',.05,.3,pitch=1.55,lo=250),-9,-20,'536757','boy sees the hole: gasp');put(24,clip('506665',.05,.4,pitch=1.2,lo=150),-13,4,'506665','plank bends beside the hole')
put(45,clip('391967',.03,.5,pitch=1.7,lo=250),-10,-20,'391967','boy: huh?');put(56,clip('825188',0,.25,pitch=1.25,lo=300),-9,8,'825188','shoe brushes the bucket');put(61,clip('825188',0,.2,pitch=1.4,lo=400),-18,8,'825188','bucket rocks back')
put(70,clip('362953',.05,.45,pitch=1.35,lo=350),-12,18,'362953','cat lifts its tail just in time');put(73,clip('510939',.045,.35,pitch=1.1,lo=300),-12,-15,'510939','goose warns him')
put(103,clip('616088',1.0,1.0+.3,pitch=1.2,lo=350),-24,-20,'616088','girl squeaks')
# heel over the edge
put(128,boom:=mid(clip('268084',.08,None,pitch=1.7,drive=3,fo=.4,dur=.7),.8),-11,0,'268084','cut to the feet',end=146)
put(134,clip('646695',.05,.55,pitch=.9,lo=120),-11,12,'646695','edge plank creaks');put(147,clip('506665',.05,.4,pitch=.85,lo=120),-9,14,'506665','heel slips over');put(149.5,tick(1100),-15,18,'X03','chips break off');put(152,tick(1500),-21,18,'X03','second chip')
def plink():
    t=np.arange(int(.32*SR))/SR;f=900+1500*(t/.09).clip(0,1)**.6;x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/.045)*np.clip(t/.002,0,1);return fades(x/abs(x).max(),.001,.03)
put(182,plink(),-13,14,'X11','the chip finally hits the water')
# counting
for f,a in((196,1300),(211,1300),(226,1300)):put(f,tick(a),-9,-15,'X03','finger count');put(f,clip('824189',.1,.3,pitch=.9),-15,-15,'824189','finger count')
put(240,tick(1900),-11,-15,'X03','fist closes')
for i in range(19):put(248.3+i,tick(2300+(i%3)*250),-23+(i%2)*2,(-18,18)[i%2],'X03','teeth chatter')
SH=lambda:clip('271010',.68,.85,lo=150,drive=1.4)
put(268,SH(),-4,0,'271010','shutter');put(268,clip('456988',0,.5,lo=200),-13,0,'456988','flash')
# relief, photo comes out
put(284,clip('242909',.05,.62,pitch=1.35,lo=200),-9,-18,'242909','boy breathes out')
put(290,clip('444682',.8,1.4,lo=180,fo=.06),-9,18,'444682','photo slides out');put(303,tick(1200),-14,18,'X03','photo stops');put(306,clip('515625',0,.22,pitch=1.05,lo=250,fo=.05),-12,18,'515625','he holds it up')
put(300,clip('616088',.1,1.15,pitch=1.08,lo=250,fo=.1),-13,-18,'616088','girl laughs',end=325.7);put(308,whistle([(84,4),(88,4),(91,9)]),-13,18,'X10','proud little whistle',end=325.7)
# the thumb picture
put(345,clip('676001',2.0,None,pitch=(.8,.95,1.15),dur=.6,lo=300,hi=5000,fi=.12,fo=.05),-25,0,'676001','picture appears')
put(364,clip('510939',.045,.47,pitch=.95,lo=200),-7,-10,'510939','goose, unimpressed')
# back to him
put(394,clip('362198',.4,.6,pitch=1.2,lo=250),-17,-8,'362198','boy looks up slowly');put(404,clip('824189',.1,.35,pitch=1.15),-9,18,'824189','thumb up')
put(407,clip('391939',.24,.6,pitch=1.75,lo=200),-13,-8,'391939','boy growls');put(412,clip('515625',0,.22,lo=250,fo=.05),-10,4,'515625','boy grabs the camera');put(415.5,clip('825187' if 0 else '271010',2,2.05) if 0 else tick(800),-12,6,'X03','camera changes hands')
put(424.5,clip('646695',.05,.3,pitch=1.05,lo=150),-14,20,'646695','he steps back politely')
put(444,clip('104028',.12,1.4,pitch=(.95,1.05,1.0),lo=260,drive=1.4,fi=.004,dur=.3),-5,24,'104028','he falls',end=450)
put(450,SH(),-3,0,'271010','shutter');put(450,clip('456988',0,.5,lo=200),-13,0,'456988','flash')
put(455,clip('444682',.8,1.3,lo=180,fo=.05),-13,0,'444682','photo slides out',end=465)
put(474,clip('442773',0,1.1,lo=45,drive=1.5,fo=.45),-1,8,'442773','splash');put(474,clip('316744',0,.9,lo=80,fo=.3),-7,-6,'316744','splash, second layer');put(474,mid(clip('268084',.08,None,pitch=1.5,drive=3,fo=.3,dur=.7),.8),-6,0,'268084','splash, low layer',end=492)
for i,f in enumerate((481,484,486.5,489,492,495)):put(f,plink()*.8,-21-i*.5,(-20,14,-6,24,-14,8)[i],'X11','drops fall')
# quiet ending
put(502,clip('616088',.1,1.45,pitch=1.05,lo=250,fo=.15),-12,-8,'616088','children love the photo');put(505,clip('506937',4.3,5.2,pitch=1.05,lo=200,fo=.1),-14,0,'506937','boy laughs')
for f,p in((508,1),(510,1.0),(511.5,1.0)):put(f,plink()[::1],-19,26,'X11','bubbles')
put(513,clip('316744',.05,.35,pitch=1.3,lo=300,fo=.1),-14,28,'316744','arm comes out of the water');put(518,clip('824189',.1,.35,pitch=1.15),-6,28,'824189','thumb up, again')
master(sys.argv[2],os.path.join(D_,'../cue_sheet.csv'),silent=[(166,181.6),(327,344),(431,443.8),(466.5,473.8)])
