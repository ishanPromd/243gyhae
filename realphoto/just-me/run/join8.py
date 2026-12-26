"""the old first half and the new second half as one sound: python join8.py LIBDIR KEMAR OUTBASE"""
import sys,os,types,numpy as np
LIB,KEM_,OUT_=sys.argv[1:4]; OG=float(os.environ.get('OG','0')); LU=float(os.environ.get('LU','-15.8')); D=134.133; M=types.SimpleNamespace(DUR=D+.2,AT={}); src=open(os.environ['A3']).read(); sys.argv=['x',LIB,'-',KEM_]
exec(src[src.index('import os, subprocess'):src.index('Q = np.arange(0')].replace('import motion as M',''))
from scipy.io import wavfile
o=np.load('snd8/old.npz'); q=np.load(OUT_+'_new.npz'); n=int(D*SR); T=np.arange(n)/SR; A2=np.zeros((n,2)); A6=np.zeros((n,6)); f=lambda a,b,c0,c1:np.sin(np.pi/2*np.interp(T,[a,b],[c0,c1]))[:,None]
fr,fk,fn=f(51.4,52.2,1,0),f(52.5,55.5,1,0),f(51.3,52.1,0,1)
for S,a,b,c in ((A2,'rest','keep','mix'),(A6,'rest6','keep6','m6')):
    m=min(n,len(o[a])); S[:m]+=o[a][:m]*fr[:m]*db(OG)+o[b][:m]*fk[:m]*db(OG); k=int(50*SR); w=q[c][:n-k]; S[k:k+len(w)]+=w*fn[k:k+len(w)]
g=1.
for _ in range(7): y=limit(A2*g,db(-1.2)); l_=loudness(y); g*=db(min(LU-l_,6))
wavfile.write(OUT_+'.wav',SR,(np.clip(y,-1,1)*32767).astype('<i2')); z=limit(A6*g*db(-3),db(-3.)); wavfile.write(OUT_+'_51.wav',SR,(np.clip(z,-1,1)*32767).astype('<i2'))
print('LUFS',round(loudness(y),2),'first',round(loudness(y[:51*SR]),2),'52-98',round(loudness(y[52*SR:98*SR]),2),'98-134',round(loudness(y[98*SR:]),2),'peak',round(20*np.log10(np.abs(y).max()),2),'gain',round(20*np.log10(g),1),'six peak',np.abs(z).max(0).round(2))
np.savez_compressed(OUT_+'_all.npz',all=np.array([[20*np.log10(rms(y[int(i*.1*SR):int((i+1)*.1*SR),c])+1e-6) for i in range(int(D*10))] for c in (0,1)],'f4'),c51=np.array([[20*np.log10(rms(z[int(i*.1*SR):int((i+1)*.1*SR),c])+1e-6) for i in range(int(D*10))] for c in range(6)],'f4'))
