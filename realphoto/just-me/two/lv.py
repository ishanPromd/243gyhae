"""loudness of every kind of sound per half second in one stretch: python lv.py DIR W0 F0 F1 [step]"""
import sys,glob,os,numpy as np
d,W0,a,b=sys.argv[1],*[float(x) for x in sys.argv[2:5]]; st=float(sys.argv[5]) if len(sys.argv)>5 else .5; SR=48000; T=np.arange(a,b,st); print('F      '+' '.join(f'{x:4.0f}' if st>=1 else f'{x%100:4.1f}' for x in T))
for f in sorted(glob.glob(d+'/*.npz')):
    k=os.path.basename(f)[:-4]
    if k=='voice': continue
    z=np.load(f); x=z['two'].astype('f4'); off=int(z['off']); o=[]
    for q in T: i=int((q-W0)*SR)-off; s=x[max(0,i):max(0,i+int(st*SR))]; o.append(20*np.log10(np.sqrt((s**2).mean()) +1e-6) if len(s) else -120)
    if max(o)>-60: print(f'{k:7s}'+' '.join('   .' if v<-60 else f'{v:4.0f}' for v in o))
