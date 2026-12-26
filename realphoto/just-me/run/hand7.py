import sys,os; sys.argv=['x']; import rend7,people7,act7 as A
o=dict(curl=[(.30,.44,.24),(.38,.52,.28),(.46,.60,.32),(.56,.70,.38)],thumb=(.18,.0,.16,.18),spread=.025)
k=dict(curl=[(.62,.92,.50),(.70,1.0,.54),(.78,1.05,.56),(.86,1.05,.56)],thumb=(.42,.0,.30,.30))
V=dict(a=(o,(.62,.55,-.55)),b=(o,(.85,.30,-.40)),c=(k,(.62,.55,-.55)))
J=rend7.Job(576,1024,4,4)
for n,v in V.items():
    people7.RUNH=people7.fing(v[0]); people7.RUNZ=v[1]; os.system('rm -rf h_'+n); os.makedirs('h_'+n,exist_ok=True)
    for i in (150,160,144): print(n,i,J.save(i/A.FPS,f'h_{n}/{i:05d}.npz'),flush=True)
