"""Daniel's own body after the last pull: hands, legs, shoes, jacket (F > end9.BEG). Mixed into people9.Dan"""
import math,numpy as np,end9 as E; from act7 import ease,noise,LT,LS; pi=math.pi; rad=math.radians
def replant(F,sd):
    """where on the road his hand is while he crawls backwards: it stays, is lifted, is put down again behind his shoulder"""
    of=.27 if sd<0 else .16; y0=E.torso(E.CRAWL-.02)['sh'][1]-.10; y=y0; up=0.
    for a,d in E.PUSH: u=float(ease(F,a-of,.20)); y=y*(1-u)+u*(E.torso(a)['sh'][1]-.15) if u>0 else y; up+=.055*math.sin(pi*u)
    return y,.050+up
FIST=np.r_[np.array([(.86,1.26,.70),(.96,1.34,.74),(1.04,1.38,.76),(1.10,1.40,.78)]).ravel(),np.array([.66,.16,.42,.62]),0.]
class Out:
    def out(s,t,P8,A,N1,H6):
        """hands, legs, coat"""
        F=t+A.X0; T=A.torso(t); L,R=s.outhands(t,F,T,P8,A); h=T['h']; lb=float(E.ease(F,E.TOUCH+.05,.28)*(1-E.ease(F,E.FRONT-.02,.34))); s.d.set(L,R,shoulder=tuple(np.array(T['sh'])+np.array([.03,.10,-.12])*lb),recline=T['L'],twist=-rad(h),roll=T['roll']); th,sk,ft,ou=E.legs(F); s.d.legs((ou,ou*1.2),tuple(th),tuple(sk)); M=P8.Zr(T['hb']); P8.B6.put(s.d.jo,(s.d.lv-[0,0,.90])@P8.FL.T@M.T+T['pel']); s.foot={}
        for i,g in enumerate((-1,1)):
            sd=math.sin(ou)*A.LT*1.8; q=np.array([g*(.105+sd),A.LT*math.sin(th[i])+(A.LS-.02)*math.sin(sk[i]),-A.LT*math.cos(th[i])-(A.LS-.02)*math.cos(sk[i])]); P=T['pel']+M@q; Rf=M@P8.rot((1,0,0),ft[i]); s.foot[g]=P; s.sh[g].matrix_world=P8.mat4(Rf@P8.rot((0,0,1),-g*.10),P) if F<E.BEG+.15 else P8.mat4(np.eye(3)*1e-4,np.array([0,0,-30.]))              # from here on the trousers bring their own shoes
        g=A.gaze(t); hv=(s.hv-[0,-.075,1.66])@P8.FL.T; pit=rad(g[1]*.6)-(0 if F<E.SLIP else 1.0*float(E.lie(F))); Rh=P8.Zr(np.clip((g[0]-h+180)%360-180,-80,80)+h)@P8.rot((1,0,0),pit); P8.S6.put(s.head,hv@Rh.T+A.eye(t)); k=1-float(ease(F,140.02,.20))
        if k>0:
            q=N1.fists(min(F,140.10))
            if q: s.pulled(q,k)
        return T
    def pulled(s,Q,m=1.):
        import people9 as P9; o=s.d.co; n=len(o.data.vertices); X=np.empty(n*3,'f4'); o.data.vertices.foreach_get('co',X); X=X.reshape(-1,3); Y=X.copy()
        for c,k,pl,dr in Q:
            d=X-c; r=np.linalg.norm(d*[1,.8,1],axis=1); w=np.exp(-(r/.085)**2); Y+=(m*k*w)[:,None]*(-.45*d+np.array([0,.022,0]))+(m*pl*np.exp(-(r/.16)**2))[:,None]*np.array(dr); Y+=(m*k*.006*np.exp(-(r/.13)**2)*np.sin(np.arctan2(d[:,2],d[:,0])*7.))[:,None]*np.array([0,1.,0])
        P9.B6.put(o,Y)
    def outhands(s,t,F,T,P8,A):
        nz=P8.nz; Zr=P8.Zr; mixf=P8.mixf; sh=T['sh']; R=Zr(T['h']); W=lambda x:sh+R@np.array(x,float); ph=2*pi*E.phase(F); j=lambda a,f,q:a*np.array([noise(t,f,q),noise(t,f*1.1,q+3),noise(t,f*.9,q+6)]); L_=E.L_; B=(R@np.array([1.,0,0]),R@np.array([0,1.,0]))
        def run(sd):
            def f(t):
                q=math.sin(ph+(0 if sd>0 else pi)+.35); a=.08+.80*q; e=1.72+.26*q; up=np.array([0,math.sin(a),-math.cos(a)]); fo=np.array([-sd*(.20+.22*max(0,q)),math.sin(a+e),-math.cos(a+e)]); fo/=np.linalg.norm(fo); p=np.array([sd*.215,.0,-.03])+.285*up+.255*fo+np.array([sd*.02,0,.012*math.sin(2*ph)]); z=nz(np.array([-sd*P8.RUNZ[0],P8.RUNZ[1],P8.RUNZ[2]])); return dict(p=W(p),y=R@fo,z=R@z,f=FIST+.05*np.r_[np.repeat([noise(t,2.5,i+sd) for i in range(4)],3),np.zeros(5)],e=R@np.array([sd*.35,-.6,-.75]))
            return f
        door=lambda q:(lambda H,a:H+P8.rot((0,0,1),-rad(a))@(np.array(q,float)-H))(np.array([-.80,.80,0.]),E.dooropen(F)); road=lambda p,y,e,lift=0.:(lambda t:dict(p=np.array(p,float)+[0,0,lift],y=y,z=(.0,.02,-1.),f='open',e=e)); st=min(t,L_(139.95)); b0=s.seat(st,A.torso(st)); loc=lambda p,y,z,f,e:(lambda t:dict(p=W(p)+j(.006,4.5,3),y=R@np.array(y,float),z=R@np.array(z,float),f=f,e=R@np.array(e,float)))
        def plant(sd):
            def f(t): y,z=replant(F,sd); return dict(p=(E.XE+sd*.36,y,z),y=(sd*.62,-.55,.02),z=(0,0,-1.),f='open',e=(sd*.55,-.35,.55))
            return f
        up=float(ease(F,E.HIT-.42,.26)); tr=.012*(1+1.5*up)
        def ward(sd):
            def f(t):
                be=float(E.ease(F,E.FRONT+.5,.5)-.8*E.ease(F,157.2,1.6)); p=(np.array([.14,.43,.205])+np.array([-.035,.045,.035])*be+np.array([.025,-.05,-.045])*float(E.ease(F,158.6,2.4))*(1-up)+up*np.array([.12,.33,.34])) if sd>0 else (np.array([-.19,.36,.13])*(1-up)+up*np.array([-.14,.30,.37])); return dict(p=W(p)+j(tr,5.5,4+sd),y=R@nz(np.array([-sd*.22,.30+.25*up,.92])),z=R@nz(np.array([-sd*.10,.93,-.34-.2*up])),f=(.62+.38*max(0.,be))*P8.fing('open')+(.38-.38*max(0.,be))*P8.fing('rest')+.05*np.r_[np.repeat([noise(t,4.5,i+sd) for i in range(4)],3),np.zeros(5)],e=R@np.array([sd*.75,-.1,-.65]))
            return f
        a=[(0,0,lambda t:b0[0]),
           (L_(E.HANDLE-.10),.26,lambda t:dict(p=door((-.655,.300,.885)),y=(-.35,.93,.02),z=(-.93,-.35,-.05),f=mixf('rest','grip',ease(t,L_(E.HANDLE+.12),.10)),e=(-.3,-.5,-.8))),
           (L_(E.DOOR+.02),.20,lambda t:dict(p=door((-.69,.330,.905)),y=(-.75,.60,.28),z=(-.75,.10,-.1),f='open',e=(.1,-.6,-.8))),
           (L_(E.OUT+.30),.36,road((-2.10,-.20,.050),(-.93,-.35,.02),(-.2,-.8,.3))),(L_(141.62),.26,road((-1.99,-.03,.050),(.25,-.96,.02),(.8,.2,.3))),(L_(E.GO-.22),.40,run(-1)),
           (L_(E.SLIP-.03),.16,loc((-.52,.22,.26),(-.6,.55,.55),(-.2,.5,-.85),'open',(-.6,-.5,-.6))),(L_(E.SLIP+.24),.24,plant(-1)),(L_(E.TOUCH+.03),.24,lambda t:dict(p=W((-.20,.42,-.06))+j(.010,5.,6),y=R@np.array([.45,.80,.30]),z=R@np.array([.1,.3,-.95]),f='open',e=R@np.array([-.8,-.2,-.5])))]
        c=[(0,0,lambda t:b0[1]),
           (L_(E.BUC-.02),.17,lambda t:dict(p=np.array([-.125,.035,.625]),y=(.05,-.45,-.88),z=(-.10,-.86,.42),f=mixf('rest','point',.7),e=(.7,-.4,.2))),
           (L_(E.HANDLE+.10),.30,lambda t:dict(p=(-.42,.40,1.02),y=(-.45,.75,.45),z=(.1,.5,-.85),f='open',e=(.6,-.3,-.7))),
           (L_(E.OUT+.02),.26,lambda t:dict(p=(-.80,.42,1.02),y=(-.55,.70,.35),z=(-.3,.3,-.88),f='grip',e=(.5,-.3,-.7))),
           (L_(E.OUT+.36),.34,road((-2.20,.36,.050),(-.98,.10,.02),(.1,.9,.3))),(L_(141.72),.28,road((-2.44,.02,.050),(-.18,-.98,.02),(-.8,.2,.3))),(L_(E.GO-.12),.40,run(1)),
           (L_(E.SLIP-.01),.16,loc((.50,.10,.32),(.6,.45,.62),(.2,.5,-.85),'open',(.6,-.5,-.6))),(L_(E.SLIP+.27),.24,plant(1)),(L_(E.FRONT+.28),.38,ward(1))]
        if F>E.HIT-.42: a.append((L_(E.HIT-.42),.22,ward(-1)))
        return P8.blendseq(t,a),P8.blendseq(t,c)
