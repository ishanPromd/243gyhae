"""when Ghost 1's boots meet the road in the ending, how the end of the steel moves: numbers for the sound"""
import numpy as np,gend as G,end9 as E; from gend import IX,N,SD
T,Ds,O,hop,V,n0,n1=G.way(); Fs=np.arange(143.1,153.6,1/60); H={s:[] for s in SD}; root=[]; tip=[]
for F in Fs:
    s=G.after(F); root.append(s['P'][0]); tip.append(s['pipe'][1])
    for q in SD: H[q].append((s['P'][IX['foot_'+q]]+(s['D'][IX['foot_'+q]]@N.SOLE_.T).T)[:,2].min())
st=[]
for q in SD:
    h=np.array(H[q]); up=False
    for i in range(1,len(h)):
        if h[i]>.055: up=True
        if up and h[i]<.022: st.append((float(Fs[i]),q)); up=False
st.sort(); root=np.array(root); tip=np.array(tip); hp=np.interp(Fs,T,hop); v=np.linalg.norm(np.gradient(tip,1/60,axis=0)[:,:2],axis=1); land=[float(Fs[i]) for i in range(1,len(Fs)) if hp[i]<=.004<hp[i-1]]
np.savez('g1ev.npz',F=Fs,root=root,tip=tip,hop=hp,v=v,land=np.array(land),st=np.array([a for a,_ in st]),sd=np.array([0 if b=='l' else 1 for _,b in st]))
print('steps',[(round(a,2),b) for a,b in st]); print('gaps',np.diff([a for a,_ in st]).round(2)); print('touches',np.round(land,2)); print('speed of the end',v[::30].round(1)); print('Daniel',[(round(a,2),s) for a,s in E.STR])
