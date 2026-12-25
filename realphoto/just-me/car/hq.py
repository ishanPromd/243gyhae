"""quick look at a mesh without Blender: painter's algorithm, soft light"""
import numpy as np,cv2
def ras(M,cam,size=(700,700),bg=(60,60,64),light=(-.4,-.3,.85)):
    """M: list of (V,F,color); cam: function P->(x,y,depth)"""
    im=np.full((size[1],size[0],3),bg,'u1'); T=[]
    for V,F,c in M:
        x,y,d=cam(V); n=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; l=np.array(light)/np.linalg.norm(light); s=.25+.75*np.abs(n@l); z=d[F].mean(1); p=np.stack([x[F],y[F]],-1); T+=[(z[i],p[i],np.array(c)*s[i]) for i in range(len(F)) if z[i]>.05]
    for z,p,c in sorted(T,key=lambda q:-q[0]): cv2.fillConvexPoly(im,np.round(p*8).astype('i4'),c.tolist(),cv2.LINE_AA,3)
    return im
if __name__=='__main__':
    import fig; b=fig.Body(); R=[]
    for g in (-1,):
        v,f=b.hand(g); print(g,v.min(0).round(3),v.max(0).round(3)); w=v[v[:,2]>-.01]; print('wrist part',w.min(0).round(3),w.max(0).round(3)); print('tips x,y',[(round(float(a),3)) for a in np.sort(v[v[:,2]<-.15][:,1])[::20]])
        for name,q in (('rest',v),('grip',fig.curl(v,.080,3.3,.030,g)),('point',fig.curl(v,.080,1.9,.024,g,True))):
            for ax in ((0,2),(1,2)):
                o=3-sum(ax); sgn=1 if ax==(1,2) else -1; cam=lambda P:(350+P[:,ax[0]]*2600*(1),120-P[:,2]*2300,2+sgn*P[:,o]*-1); im=ras([(q,f,(150,170,200))],cam); cv2.putText(im,f'{name} {"xyz"[ax[0]]}',(10,30),0,.9,(255,255,255),2); R.append(im)
    cv2.imwrite('hq.jpg',np.vstack([np.hstack(R[:3]),np.hstack(R[3:])]))
