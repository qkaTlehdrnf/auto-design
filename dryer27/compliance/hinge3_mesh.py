# STEP -> 표면 점 (0.5 mm), 경첩 둘레만
import cadquery as cq,numpy as np,sys,os,pickle
def pts(f,xlo,step=.5,tol=.05):
    s=cq.importers.importStep(f).val();b=s.BoundingBox();bb=[round(q,1) for q in(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)]
    v,t=s.tessellate(tol,.2);v=np.array([(p.x,p.y,p.z) for p in v]);t=np.array(t);T=v[t]
    T=T[T[:,:,0].max(1)>xlo];o=[]
    L=np.linalg.norm(T[:,[1,2,2]]-T[:,[0,1,0]],axis=2).max(1)
    for n in np.unique(np.clip(np.ceil(L/step).astype(int),1,400)) if len(T) else []:
        q=T[np.clip(np.ceil(L/step).astype(int),1,400)==n]
        i,j=np.mgrid[0:n+1,0:n+1];m=i+j<=n;u=i[m]/n;w=j[m]/n
        for c in range(0,len(q),max(1,2000000//len(u))):
            r=q[c:c+max(1,2000000//len(u))];P=r[:,None,0]*(1-u-w)[None,:,None]+r[:,None,1]*u[None,:,None]+r[:,None,2]*w[None,:,None];P=P.reshape(-1,3);o.append(P[P[:,0]>xlo])
    return (np.concatenate(o) if o else np.zeros((0,3))),bb,(v,t)
