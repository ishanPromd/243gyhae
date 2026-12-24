"""what the one on the back seat does, frame by frame -> mirror.json, backkeys.txt"""
import json,tl as T,numpy as np; from film_ez import ez
A,E=T.AT,T.END; P,C=T.PASS,T.CLICK; k=A['d24']; o={}
RI=[(P-11,0),(P-4.2,1),(P-1.05,1),(P-.35,.12),(T.LAMP+4,.12),(84,.80),(T.BREATH,.86),(T.TORCH,.86),(T.TORCH+.7,.62),(k-.6,.70),(k+1.6,1.),(C+3,1.)]
TU=[(P-2.6,0),(P-1.7,.85),(P-1.0,.85),(P-.35,.2),(P+2,0),(k-.6,0),(k+.4,-.25),(k+1.5,0),(C,0)]
LE=[(k+1.2,0),(C-.2,.25),(C+.25,.25),(C+1.7,1.),(C+4,1.)]
for i in range(int((P-11)*30),int(T.OPEN*30)+40):
    t=i/30; r,tu,le=ez(t,RI),ez(t,TU),ez(t,LE); br=.012*np.sin(t*1.35)
    if r<.02: continue
    if P+.2<t<T.LAMP+4: r=.12
    o[i]=f'{int(round(min(1,r+br*(r>.5))*24)):02d}_{int(round(tu*20)+50):02d}_{int(round(le*24)):02d}'
json.dump(o,open('mirror.json','w')); K=sorted(set(o.values()),key=lambda k:min(i for i,v in o.items() if v==k)); open('../car/backkeys.txt','w').write(' '.join(K)); print(len(o),'frames',len(K),'pictures')
