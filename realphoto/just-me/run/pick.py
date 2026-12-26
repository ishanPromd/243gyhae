import os
S=[]
for f in ('gh0.log','gh1.log','gh_2150-2388.log','gh_2438-2968.log','gh_3352.log'):
    for l in open(f):
        a=l.split()
        if len(a)==5: S.append((int(a[0]),int(a[1]),int(a[2]),float(a[3]),float(a[4])))
S.sort(); add=[]
for i,a,b,s,n in S:
    if b-a==2: ok=s>38 or n>6000
    elif i==(a+b)//2: ok=s>33 or n>4500
    else: ok=s>38 or n>7000
    if ok: add.append(i)
print(len(S),len(add)); print(add)
have=lambda x:os.path.exists('fr8/%05d.npz'%x)
k=[int(x) for x in open('fl.txt').read().split(',')]; r=[x for x in k if not have(x)]; w=[x for x in r if 2100<=x<2150 or 1556<=x<1606 or 2388<=x<2438]; o=sorted((set(r)-set(w))|{x for x in add if not have(x)})
P=[]
for a,b in ((1552,2968),(3352,4024)):
    while a<b: P.append((a,min(a+59,b))) if b-a<90 and b-a<=59 else P.append((a,a+59 if b-a>=90 else b)); a=P[-1][1]
os.makedirs('seg_old',exist_ok=True)
for a,b in P:
    f=f'seg/{a:06d}.mp4'
    if os.path.exists(f) and any(a-3<=x<b+3 for x in w+o): os.replace(f,'seg_old/'+os.path.basename(f)); print('again',a,b)
print(len(w),len(o)); open('fl.txt','w').write(','.join(map(str,w+o)))
