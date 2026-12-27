s=open('../n7/snd8.py').read(); i=s.index("# ---------- voices ----------"); h=s[:i]
def rep(a,b):
    global h
    assert a in h,a[:70]; h=h.replace(a,b)
rep("import act8 as P; from act8 import ease,ss","import act9 as P; from act9 import ease,ss; import one9 as N1")
rep("T00=50.; T0=P.X0-T00;","T00=57.; P.DUR=P.L_(P.CUT+2.95); T0=P.X0-T00;")
rep("opn=np.array([min(1.,P.dooropen(x)/40.) for x in _tc])","opn=np.array([.62*float(np.clip((x+P.X0-P.HIT3)/.02,0,1)) for x in _tc])")
rep("ins=np.array([1-ease(x,P.OUT-.02,.42) for x in _tc])","ins=np.ones(len(_tc))")
j=h.index("XM=lambda q:"); k=h.index("TRKP=lambda"); h=h[:j]+h[k:]
open('snd9.py','w').write(h.replace('snd7.py','snd9.py')+open('snd9_part.py').read())
