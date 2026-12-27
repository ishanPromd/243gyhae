"""where joints are bent too far: python plim.py FROM TO STEP"""
import sys,pose10 as Q,numpy as np
a,b,st=[float(x) for x in sys.argv[1:4]]; Q.bank('A',[(a,b)],0); T=Q.LOG['A','l',0][0]
for F in np.arange(a,b,st):
    i=np.argmin(np.abs(T-F)); s=Q.one(T[i]); d=Q.nz(s['pipe'][1]-s['pipe'][0]) if s['pipe'] else np.zeros(3); print(f'{F:7.2f}','L turn %4.0f wrist %3.0f up %4.0f'%tuple(x[i] for x in Q.LOG['A','l',0][1:]),'| R turn %4.0f wrist %3.0f up %4.0f'%tuple(x[i] for x in Q.LOG['A','r',0][1:]),'pipe',d.round(2),'hip',s['P'][0].round(2),'neck',s['P'][Q.IX['neck_01']].round(2),'fist r',s['H']['r'][0].round(2))
