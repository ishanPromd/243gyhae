"""turned to the back seat, thin slivers of his body can poke through the leather of the seat: loose specks are taken out of the arm pictures. python specks.py [test]"""
import sys,os,json,time,numpy as np,cv2
U=json.load(open('fg/use.json')); t=len(sys.argv)>1; n=0; tot=0
for j in json.load(open('jobs.json')):
    i=j['id']; p=f'fg/{i:04d}.npz'
    if not 728<=i<=850 or not os.path.exists(p) or time.time()-os.path.getmtime(p)<30: continue
    z=np.load(p)
    if 'a' not in z.files or 'spk' in z.files: continue
    A=z['a']; k,L,st,_=cv2.connectedComponentsWithStats((A>6).astype('u1'),connectivity=8); f=float(z['cam'][0])/900; big=st[1:,4].max() if k>1 else 0; bad=[q for q in range(1,k) if st[q,4]<min(3500*f*f,.05*big)]; m=np.isin(L,bad); 
    # slivers that touch the body by a thread
    a=((A>6)&~m).astype('u1'); o=cv2.morphologyEx(a,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))); core=cv2.dilate(o,np.ones((7,7),'u1')); m|=(a>0)&(core==0)
    tot+=int(m.sum())
    if t:
        if i in (787,791): print(i,k-1,len(bad),int(m.sum())); cv2.imwrite(f'../prev/spk{i}.jpg',np.hstack([A,np.where(m,0,A).astype('u1')])[::2,::2])
        continue
    if m.any():
        o={q:z[q] for q in z.files}; o['a']=np.where(m,0,A).astype('u1'); o['spk']=1; np.savez_compressed(p[:-4]+'.fl.npz',**o); os.replace(p[:-4]+'.fl.npz',p); n+=1
print('cleaned',n,tot)
