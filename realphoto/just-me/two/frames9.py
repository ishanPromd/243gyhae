import act9 as A,math
def r(a,b,s): return list(range(round(a*30),round(b*30)+1,s))
P1=r(59.4,63.9,2)+r(63.9,71.5,4); P2=r(88.8,102.0,3)
P3=r(115.8,118.6,2)+r(118.6,119.2,1)+r(119.2,120.0,2)+r(120.0,120.6,1)+r(120.6,122.8,2)+r(122.8,123.4,1)+r(123.4,127.0,2)+r(127.0,129.1,1)+r(129.1,133.7,2)+r(133.7,137.6,3)+r(137.6,137.7,1)+r(137.7,A.CUT+.04,1)
for a,k in A.HV: P3+=r(a-.04,a+.26,1)
P3+=r(A.GLV1-.05,A.GLV1+.3,1)+r(A.GLV2-.05,A.GLV2+.3,1)+r(A.CLICK-.03,A.CLICK+.45,1)
L=set(P1+P2+P3); lo=lambda f:any(p[0]<=f<=p[-1] for p in (P1,P2,sorted(P3)))
for x in [A.SPAWN,A.GONE,A.LAND,A.HIT2,A.HIT3,A.CLICK]+[A.dark(A.NEAR-.1,A.NEAR+.5)[0]]: k=math.ceil(x*30-1e-6); L|={f for f in (k-1,k) if lo(f)}
L=sorted(L); O=L[::6]+L[3::6]+L[1::3]+L[2::3]; assert sorted(O)==L
if __name__=='__main__': print(','.join(map(str,O)))
