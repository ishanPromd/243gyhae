import numpy as np,act9 as A
z=np.load('snd9_side.npz'); T00=57.; K=('steps','steel','hit','grab','pipe','belt','score','dread','nina','me','heart','breath','rain','mix')
def tab(a,b,s=.2):
    print('F     '+' '.join(f'{k:>6}' for k in K))
    for F in np.arange(a,b,s): i=int(round((F-T00)*10)); print(f'{F:6.1f}'+' '.join(f'{z[k][:,i:i+max(1,int(s*10))].max():6.0f}' for k in K))
print('walking'); tab(88.8,102,1.2); print('on the car'); tab(117.4,120.8,.2); print('break'); tab(126.8,130.2,.2); print('belt'); tab(131.,132.4,.2)
