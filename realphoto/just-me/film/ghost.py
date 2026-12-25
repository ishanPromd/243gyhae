"""looks for hands or things that turn see-through between two pictures. python ghost.py A B STEP -> frames with a soft patch"""
import sys; A_,B_,ST=[int(x) for x in sys.argv[1:4]]; sys.argv=['x']
import film6 as F,numpy as np,cv2,os
out=[]; F.SHUT=0.; done=set()
def view(i): t=i/F.FPS; ya,p,ro,f,e,sta=F.HD[i]; e=np.asarray(e); return F.coarse(F.rot(ya,p,ro),f),e,F.lights(t,(F.COL(.1,.1,.1),F.COL(.1,.1,.1)))
for i in range(A_,B_):
    if i not in F.USE: continue
    a,b,u,dr=F.USE[i]
    if a==b or (ST>1 and i%ST and (a,b) in done): continue
    if (a,b) in done and ST>1: continue
    m=[k for k in range(a,b) if k in F.USE and F.USE[k][:2]==(a,b)]; i=m[len(m)//2]; done.add((a,b))
    d,e,w=view(i)
    try: I,A=F.body(i,d,e,w)
    except FileNotFoundError: continue
    s=((A>.18)&(A<.82)).astype('u1')[::3,::3]; s=cv2.morphologyEx(s,cv2.MORPH_OPEN,np.ones((5,5),'u1')); n=int(s.sum())
    if n>250: y,x=np.nonzero(s); out.append((n,i,round(i/30,2),(a,b),(int(x.mean()*3),int(y.mean()*3))))
print(*sorted(out)[::-1][:40],sep='\n'); print('checked',len(done))
