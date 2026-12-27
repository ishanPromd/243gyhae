import act9 as A,math
def r(a,b,s): return list(range(round(a*30),round(b*30)+1,s))
P1=r(59.4,63.9,2)+r(63.9,71.5,4); P2=r(88.8,102.0,3); P3=r(115.8,116.3,2)+r(116.3,117.,1)+r(117.,118.,2)+r(118.,118.5,1)+r(118.5,120.7,2)+r(120.7,121.2,1)+r(121.2,124.8,2)+r(124.8,126.1,1)+r(126.1,128.9,2)+r(128.9,131.9,3)+r(131.9,134.1,2)+r(134.1,136.15,1)
L=set(P1+P2+P3); lo=lambda f:any(p[0]<=f<=p[-1] for p in (P1,P2,P3))
for x in [A.SPAWN,A.GONE,A.LAND-.32,A.HIT3,A.CLICK]+[j[0] for j in A.JUMP]: k=math.ceil(x*30-1e-6); L|={f for f in (k-1,k) if lo(f)}
L=sorted(L); O=L[::6]+L[3::6]+L[1::3]+L[2::3]; assert sorted(O)==L
if __name__=='__main__': print(','.join(map(str,O)))
