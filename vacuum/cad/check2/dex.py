import check as C, numpy as np, cadquery as cq, collections, sys, pickle
from concurrent.futures import ProcessPoolExecutor
H=.15; OX,OY=.0371,.0519
def dex(n,lim):
    s=cq.importers.importStep(f'out/parts/{n}.step').val(); D=collections.defaultdict(list)
    for k,q in enumerate(s.Solids()):
        v,t=q.tessellate(.01,.1); V=np.array([p.toTuple() for p in v]);T=V[np.array(t)]
        for a,b,c in T:
            x0,x1=max(min(a[0],b[0],c[0]),lim[0]),min(max(a[0],b[0],c[0]),lim[1]); y0,y1=max(min(a[1],b[1],c[1]),lim[2]),min(max(a[1],b[1],c[1]),lim[3])
            i=np.arange(np.ceil((x0-OX)/H),np.floor((x1-OX)/H)+1); j=np.arange(np.ceil((y0-OY)/H),np.floor((y1-OY)/H)+1)
            if not len(i) or not len(j): continue
            d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
            if abs(d)<1e-12: continue
            X,Y=np.meshgrid(i*H+OX-a[0],j*H+OY-a[1],indexing='ij'); u=(X*(c[1]-a[1])-(c[0]-a[0])*Y)/d; w=((b[0]-a[0])*Y-X*(b[1]-a[1]))/d
            m=(u>=0)&(w>=0)&(u+w<=1); Z=a[2]+u*(b[2]-a[2])+w*(c[2]-a[2])
            for p,r in zip(*np.nonzero(m)): D[(int(i[p]),int(j[r]))].append(Z[p,r])
    for k in D: D[k].sort()
    return D
def job(n):
    B=C.R[n]['bb']; A=dex(n,B); odd=sum(len(z)%2 for z in A.values()); res=[('전체',round(sum(sum(z[1::2])-sum(z[:len(z)//2*2:2]) for z in A.values() if len(z)%2==0)*H*H,1),C.R[n]['vol'],'홀수',odd,len(A))]
    for m in C.R:
        if m==n or not C.bbo(B,C.R[m]['bb'],0): continue
        E=dex(m,B); v=0;dm=0;bad=0;at=None
        for k in A.keys()&E.keys():
            x,y=A[k],E[k]
            if len(x)%2 or len(y)%2: bad+=1; continue
            for i in range(0,len(x),2):
                for j in range(0,len(y),2):
                    l=min(x[i+1],y[j+1])-max(x[i],y[j])
                    if l>0:
                        v+=l
                        if l>dm: dm=l;at=(round(k[0]*H,1),round(k[1]*H,1),round(max(x[i],y[j]),1))
        if v*H*H>.1 or bad>20: res.append((m,round(v*H*H,2),'z길이최대',round(dm,3),at,'못본선',bad))
    return n,res
if __name__=='__main__':
    with ProcessPoolExecutor(4) as ex:
        for n,r in ex.map(job,sys.argv[2].split(',')): print(n,*r,sep='\n   ',flush=True)
