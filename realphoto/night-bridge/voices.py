"""Voice chain for the bridge: raw takes -> a man talking low behind his phone, and a stranger through a scarf. python voices.py RAWDIR OUTDIR    (RAWDIR: a1..a5 = man, s1..s3 = stranger)"""
import sys,os,numpy as np,soundfile as sf
HERE=os.path.dirname(os.path.abspath(__file__)); src=open(os.environ.get('VC',os.path.join(HERE,'../../blender/vacuum-3am/voices.py'))).read(); exec(src[src.index('import sys'):src.index('WH={')])
def deeper(x,semi,form):
    y=x.astype(np.float64); f0,t=pw.harvest(y,SR,f0_floor=60,f0_ceil=300); sp=pw.cheaptrick(y,f0,t,SR); ap=pw.d4c(y,f0,t,SR); k=np.arange(sp.shape[1]); s2=np.stack([np.exp(np.interp(np.minimum(k/form,k[-1]),k,np.log(r))) for r in sp]); m=np.median(f0[f0>0]); f0=np.where(f0>0,m*(f0/m)**.80*2**(semi/12),0); return pw.synthesize(f0,s2,ap,SR)[:len(x)]
for k,w in (('a1',.30),('a2',.34),('a3',.30),('a4',0.),('a5',.0),('s1',0),('s2',0),('s3',0)):
    x=load(f'{T}/{k}.wav')
    if k[0]=='a': y=man(x,w)
    else:
        y=deeper(norm(x),-3.2,.93); b=norm(whisper(x)); y=norm(y)+.10*np.pad(b,(0,max(0,len(y)-len(b))))[:len(y)]; y=bp(y,75,'high'); y=peq(y,150,2.5,.8); y=peq(y,480,1.2,1.); y=peq(y,3000,-1.,.8); y=bp(y,6200,'low',2); y=comp(norm(y),-24,2.8); y=norm(y)
    sf.write(f'{O}/{k}.wav',y,SR,subtype='PCM_16'); print(k,round(len(y)/SR,2),'peak',round(20*np.log10(np.abs(y).max()),1))
