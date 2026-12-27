"""listening videos: the same moment with different sounds. python opt9.py appear|climax OUT.mp4"""
import sys,subprocess,numpy as np,cv2
from PIL import Image,ImageDraw,ImageFont
import act9 as A
SR=48000; V='just_me_short_test.mp4'; FT=[f for f in __import__('glob').glob('/usr/share/fonts/**/*.ttf',recursive=True)]; import os; FP=os.environ['FP']
def ld(p,ch=2): return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac',str(ch),'-ar',str(SR),'-'],capture_output=True).stdout,'f4').reshape(-1,ch).copy()
base=ld('snd9t.wav'); rms=lambda x:float(np.sqrt((x**2).mean())+1e-9); db=lambda x:10**(x/20)
def seg(n,a,b,fi,fo): x=ld(f'lib/{n}.mp3')[int(a*SR):int(b*SR)]; e=np.ones(len(x)); i,o=int(fi*SR),int(fo*SR); e[:i]*=np.linspace(0,1,i); e[-o:]*=np.linspace(1,0,o)**1.5; return x*e[:,None]
def loud(x):                                                                             # loudest half second as the ear hears it
    X=np.fft.rfft(x.mean(1)); f=np.fft.rfftfreq(len(x),1/SR); w=np.clip(f/150,0,1)**1.2*np.where(f>1500,1.3,1.); y=np.fft.irfft(X*w,len(x)); m=SR//2; return max(rms(y[i:i+m]) for i in range(0,max(1,len(y)-m),m//4))
def put(y,t,x,g):
    i=int(t*SR); a=max(0,-i); i=max(0,i); m=min(len(y)-i,len(x)-a); m>0 and y.__setitem__(slice(i,i+m),y[i:i+m]+x[a:a+m]*g)
f1,f2=ImageFont.truetype(FP,210),ImageFont.truetype(FP,50)
def tag(big,small):
    I=Image.new('RGBA',(1080,1920)); d=ImageDraw.Draw(I); d.text((90,250),big,font=f1,fill=(236,241,248,255)); d.text((98,505),small,font=f2,fill=(196,206,220,255)); a=np.array(I).astype('f4'); al=a[...,3:]/255; sh=cv2.GaussianBlur(al[...,0],(0,0),16)[...,None]*.75; return a[...,:3],al,sh
def make(out,O,F0,F1,vid,mixf,vol=1.):
    n=int((F1-F0)*30); gap=12; c=cv2.VideoCapture(V); W=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','21','-pix_fmt','yuv420p',out+'.v.mp4'],stdin=subprocess.PIPE); S=[]
    for k,(big,small,fn) in enumerate(O):
        i0=int(round(vid(F0)*30)); c.set(1,i0); T=tag(big,small)
        for i in range(n):
            f=c.read()[1][...,::-1].astype('f4'); e=min(1,i/6,(n-1-i)/6); f=f*(1-T[2])*(1-T[1])+T[0]*T[1]; W.stdin.write((f*e).clip(0,255).astype('u1').tobytes())
        W.stdin.write(bytes(1080*1920*3*gap)); m=int((n+gap)/30*SR); y=np.zeros((m,2)); b=base[int(vid(F0)*SR):int(vid(F0)*SR)+int(n/30*SR)]; y[:len(b)]=b*mixf; fn(y); e=np.ones(m); q=int(n/30*SR); e[:4800]=np.linspace(0,1,4800); e[q-9600:q]=np.linspace(1,0,9600); e[q:]=0; S.append(y*e[:,None])
    W.stdin.close(); W.wait(); y=np.concatenate(S)*vol; np.savetxt('/dev/null',[0]); raw=y.astype('f4').tobytes()
    subprocess.run(['ffmpeg','-v','error','-y','-i',out+'.v.mp4','-f','f32le','-ac','2','-ar',str(SR),'-i','-','-map','0:v','-map','1:a','-af','aresample=192000,alimiter=limit=.67:attack=1:release=80:level=false,aresample=48000','-c:v','copy','-c:a','aac','-b:a','256k','-movflags','+faststart','-shortest',out],input=raw); os.remove(out+'.v.mp4'); print(out,[round(20*np.log10(loud(q)),1) for q in S])
if sys.argv[1]=='appear':
    H=63.72; F0,F1=60.4,67.4; vid=lambda F:F-59.4
    def one(n,a,b,hit,fi=.02,fo=.8,g=-13.5,extra=None):
        def fn(y): x=seg(n,a,b,fi,fo); put(y,H-F0-(hit-a),x,db(g)/loud(x)); extra and extra(y)
        return fn
    O=[('A','deep hit',one('ap_evil',0,5.4,.06,.002,1.5)),('B','slow swell, then hit',one('ap_swell',5.2,14.5,8.65,1.2,3.)),('C','film strings',one('ap_strings',0,5.6,1.95,.05,1.5)),('D','scraped metal cry',one('ap_water',5.6,13.8,10.45,.8,1.2)),('E','ghost breath',one('ap_breath',0,8.8,2.1,.3,2.)),('F','low scream',one('ap_scream',1.2,11.,4.78,.6,3.))]
    make(sys.argv[2],O,F0,F1,vid,.80)
else:
    F0,F1=117.4,136.6; vid=lambda F:F-115.8+26.2
    def bed(n,a,b,end,g,fi=.6,fo=.05):
        def fn(y): x=seg(n,a,b,fi,fo); put(y,end-F0-(b-a),x,db(g)/loud(x))
        return fn
    def both(*q): return lambda y:[f(y) for f in q]
    O=[('1','strings that climb',bed('cl_strings',1.,14.5,A.CUT,-15.5)),('2','pulse, faster and faster',both(bed('cl_pulse',.0,15.55,A.GRABF,-15),bed('cl_drone',0,A.CUT-118.3,A.CUT,-25))),('3','dark drone, then horns',both(bed('cl_drone',0,A.CUT-118.3,A.CUT,-20),bed('cl_horn',0,8.1,A.CUT,-15)))]
    make(sys.argv[2],O,F0,F1,vid,.80)
