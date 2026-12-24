def ez(t,P):
    for (a,x),(b,y) in zip(P,P[1:]):
        if t<=b: q=min(1,max(0,(t-a)/(b-a))); return x+(y-x)*q*q*(3-2*q)
    return P[-1][1]
