import pickle,numpy as np,sys
from scipy.spatial import cKDTree as K
pk,ax,ay,mv,fx,rmin=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),sys.argv[4].split(),sys.argv[5].split(),float(sys.argv[6])
D=pickle.load(open(pk,'rb'));F={n:K(D[n][0]) for n in fx if n in D}
for n in mv:
    p=D[n][0];r=np.hypot(p[:,0]-ax,p[:,1]-ay);p=p[r>rmin]
    for f,k in F.items():
        l=[]
        for a in(0,3,6,10,15,20,30,45,60,80,95,107):
            c,s=np.cos(np.radians(a)),np.sin(np.radians(a));x,y=p[:,0]-ax,p[:,1]-ay
            q=np.stack([x*c-y*s+ax,x*s+y*c+ay,p[:,2]],1);d,_=k.query(q,distance_upper_bound=25)
            i=d.argmin();l.append(f'{a}:{d[i]:.1f}'+(f'@{q[i].round(0).astype(int).tolist()}' if a in(0,20) and np.isfinite(d[i]) else ''))
        print(n,'~',f,' '.join(l),flush=True)
