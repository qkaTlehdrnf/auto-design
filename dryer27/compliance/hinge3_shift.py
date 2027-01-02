import pickle,numpy as np
from scipy.spatial import cKDTree as K
D=pickle.load(open('d27.pkl','rb'));G=pickle.load(open('g.pkl','rb'))
g=G['finger_guard27_s2n1'][0];k=K(g);o=D['finger_guard'][0]
print('old/new bbox',o.min(0),o.max(0),g.min(0),g.max(0))
d,_=K(g).query(o);m=d>.5;print('changed old pts',m.sum(),o[m].min(0) if m.any() else '',o[m].max(0) if m.any() else '')
def run(p,nm,dx,dy,A):
  for a in A:
    c,s=np.cos(np.radians(a)),np.sin(np.radians(a));x,y=p[:,0]-597.5,p[:,1]+22
    q=np.stack([x*c-y*s+597.5+dx,x*s+y*c-22+dy,p[:,2]],1);d,j=k.query(q,distance_upper_bound=20);H=abs(q[:,2]-530)
    r=[]
    for lo,hi in((0,50),(50,95)):
      M=np.where((H>=lo)&(H<hi))[0]
      if len(M):
        i=M[d[M].argmin()];r.append((lo,round(float(d[i]),2),q[i].round(1).tolist()))
    print(nm,dx,dy,a,r,flush=True)
p=D['door_ring'][0];h=abs(p[:,2]-530);p=p[(h<95)&(p[:,0]>570)]
for dx,dy in((0,0),(1.1,.8)):run(p,'ring',dx,dy,(0,1,2,3,4,6,10,20))
p=D['hinge_door'][0];r=np.hypot(p[:,0]-597.5,p[:,1]+22);p=p[(r>17)&(p[:,0]>570)&(abs(p[:,2]-530)<95)]
run(p,'plate',1.1,.8,(0,4,20))
for n in G:
  if 'guard' not in n:
    d1,_=K(o).query(G[n][0]);d2,_=k.query(G[n][0]);print(n,'old',d1.min().round(2),'new',d2.min().round(2))
