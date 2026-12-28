"""the coats as cloth over the prepared movements. python bake10.py NAME -> sim_NAME.npz (30 pictures a second); python bake10.py join -> coat_A.npz coat_B.npz"""
import sys,os,subprocess,time; import numpy as np; from cloth10 import *; import pose10 as Q; from pose10 import IX,A,mix,ease,Zt,fk

# name: who, from, to, steps a second, how it begins (0: from a standing man who takes the posture; else seconds of the movement before), what lies around
SEG=dict(p1=('A',A.SPAWN+.02,67.33,60,0,''),p1b=('A',66.9,71.6,60,1.1,''),w0a=('A',71.3,80.4,90,1.1,''),w0b=('A',80.1,88.9,90,1.1,''),w1=('A',88.6,93.4,90,0,''),w2=('A',93.2,97.6,90,1.1,''),w3=('A',97.4,A.GONE-.02,90,1.1,''),f1=('A',115.7,118.9,120,0,'bg'),h1=('A',118.7,121.2,120,1.0,'bg'),h2=('A',121.0,124.6,120,1.0,'bg'),h3=('A',124.4,127.9,120,1.0,'b'),h4=('A',127.7,131.0,120,.9,'bd'),h5=('A',130.8,134.6,90,1.1,'bd'),h6=('A',134.4,137.75,90,1.1,'bd'),h7=('A',137.55,A.CUT+.2,120,1.0,'bd'),b1=('B',A.RISE-.02,137.3,90,0,''),b2=('B',137.1,A.CUT+.2,120,1.0,''),c1=('A',139.7,142.74,120,1.0,'bd'),r1=('A',143.15,145.8,90,0,''),r2=('A',145.6,148.3,90,1.1,''),r3=('A',148.1,150.95,90,1.1,''),r4=('A',150.75,153.58,90,1.1,''),v1=('A',154.36,157.2,90,0,''),v2=('A',157.0,160.0,60,1.1,''),v3=('A',159.8,162.63,120,1.0,''),c2=('B',139.7,142.74,120,1.0,''),t1=('B',152.36,155.28,60,0,''))
def things(s):
    o={}
    if 'b' in s: ys=[1.17,1.25,1.4,1.6,1.8,2.0,2.2,2.3,2.36]; z=[1.036,1.034,1.024,1.004,.981,.951,.907,.86,.70]; v=[(x,y,h) for y,h in zip(ys,z) for x in (-.95,-.6,-.2,.2,.6)]; o['b']=(np.array(v),[(i*5+j,i*5+j+1,(i+1)*5+j+1,(i+1)*5+j) for i in range(8) for j in range(4)])
    if 'g' in s: o['g']=(np.array([(-.75,1.165,1.012),(.75,1.165,1.012),(.75,.335,1.382),(-.75,.335,1.382)]),[(0,1,2,3)])
    if 'd' in s: o['d']=(np.array([(-.75,1.17,1.036),(.6,1.17,1.036),(.6,.80,1.03),(-.75,.80,1.03),(.6,.74,.90),(-.75,.74,.90)]),[(0,1,2,3),(3,2,4,5)])
    return o
def run(n):
    who,a,b,sps,pre,env=SEG[n]; c=np.load(os.path.join(Q.HERE,'coat.npz' if who=='A' else 'coat_b.npz')); bank=Q.Bank(who); u,bf=touchbody(); SB=Skin(V0[u],W0[u]); SC=CS(c); roll=pre if pre else 1.25; f0=int(np.ceil(a*30-1e-6)); f1=int(np.floor(b*30+1e-6)); sub=sps//30; T=f0/30-np.arange(int(round(roll*sps/sub))*sub,0,-1)/sps; T=np.r_[T,f0/30+np.arange((f1-f0)*sub+1)/sps]; B_=[];C_=[]; s0=bank(max(f0/30,a+.001)); yaw=0. if who=='A' else np.pi
    D1=np.repeat(Zt(yaw)[None],len(Q.BO),0); P1=fk(D1,s0['P'][0]+np.array([0,0,.42 if who=='B' else .0])); H1={q:(P1[IX['hand_'+q]],nz(P1[IX['hand_'+q]]-P1[IX['lowerarm_'+q]]),Zt(yaw)@np.array([-1. if q=='l' else 1.,0,0]),HV_('rest')) for q in SS}
    for F in T:
        if pre or F>=f0/30: s=bank(float(np.clip(F,a-pre+.0005,b)))
        else:
            k=float(ease(F,f0/30-roll,.85)); s=dict(D=mix(D1,s0['D'],k),P=P1*(1-k)+s0['P']*k,H={q:tuple(H1[q][j]*(1-k)+np.asarray(s0['H'][q][j])*k for j in range(4)) for q in SS})
            for q in SS:                                                                 # the arm stays as long as it is
                M=ARM[q]; ia,ie,iw=[IX[x+q] for x in ('upperarm_','lowerarm_','hand_')]; s['P'][ie]=s['P'][ia]+nz(s['P'][ie]-s['P'][ia])*M['L1']; w=s['P'][ie]+nz(s['H'][q][0]-s['P'][ie])*M['L2']; s['P'][iw]=w; s['H'][q]=(w,*s['H'][q][1:])
        R,p=solve(s['D'],s['P'],{q:s['H'][q] for q in SS},IX); B_.append(SB.put(R,p).astype('f4')); C_.append(SC.put(R,p).astype('f4'))
    z=dict(body=np.array(B_),bodyF=bf,coat=np.array(C_),coatV=SC.V,coatF=c['F'],pin=pinw(c),sps=sps,every=np.arange(len(T)-(f1-f0)*sub-1,len(T),sub),q=3,cq=2,bend=25.,ps=8.)
    for k,(v,f) in things(env).items(): z['colV'+k]=v; z['colF'+k]=np.array(f)
    np.savez(f'job_{n}.npz',**z); goal=z['coat'][z['every']]; subprocess.run([sys.executable,'-W','ignore','sim10.py',f'job_{n}.npz',f'simraw_{n}.npz'],check=True); X=np.load(f'simraw_{n}.npz')['X']; np.savez_compressed(f'sim_{n}.npz',X=X.astype('f4'),i=np.arange(f0,f1+1),G=goal); os.remove(f'job_{n}.npz'); os.remove(f'simraw_{n}.npz')
def join():
    for who in 'AB':
        I={}; S=[k for k in SEG if SEG[k][0]==who and os.path.exists(f'sim_{k}.npz')]
        for k in S:
            z=np.load(f'sim_{k}.npz'); X,i=z['X'],z['i']; new=[j for j in i if j in I]; m=len(new)
            for x,j in zip(X,i): I[j]=x if j not in I else I[j]*(1-(new.index(j)+1)/(m+1))+x*((new.index(j)+1)/(m+1))
        if not I: continue
        i=np.array(sorted(I)); X=np.array([I[j] for j in i]); c=X.mean(1); np.savez(f'coat_{who}.npz' if who=='A' else 'coat_BB.npz',i=i,c=c,X=(X-c[:,None]).astype('f2')); print(who,len(i),'pictures',i[0]/30,i[-1]/30)
if __name__=='__main__':
    if sys.argv[1]=='join': join()
    else: t0=time.time(); [run(n) for n in sys.argv[1:]]; print(sys.argv[1:],round(time.time()-t0),'s')
