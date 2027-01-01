import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import dijkstra
h=.5;x0,y0,z0=216,-26,772
lab=np.load('/tmp/esd.npy');N=lab.shape
# 바깥 공기: y 앞에서 곧장 보이는 칸 (첫 고체 앞)
sol=lab>0; first=np.where(sol.any(1),sol.argmax(1),N[1])
from itertools import product
def run(src,name,allow):
  free=allow; idx=-np.ones(N,int); idx[free]=np.arange(free.sum()); n=free.sum()
  R=[];C=[];D=[]
  for d in product((-1,0,1),repeat=3):
    if d<=(0,0,0): continue
    a=tuple(slice(max(0,-t),N[i]-max(0,t)) for i,t in enumerate(d)); b=tuple(slice(max(0,t),N[i]-max(0,-t)) for i,t in enumerate(d))
    m=free[a]&free[b]; R.append(idx[a][m]);C.append(idx[b][m]);D.append(np.full(m.sum(),h*np.sqrt(sum(t*t for t in d))))
  g=coo_matrix((np.concatenate(D),(np.concatenate(R),np.concatenate(C))),shape=(n+1,n+1)).tolil() if 0 else None
  R,C,D=map(np.concatenate,(R,C,D)); s=idx[src&free]; R=np.r_[R,np.full(len(s),n)];C=np.r_[C,s];D=np.r_[D,np.full(len(s),1e-6)]
  dist,pr,_=dijkstra(coo_matrix((D,(R,C)),shape=(n+1,n+1)).tocsr(),directed=False,indices=n,return_predecessors=True,min_only=False) if 0 else (*dijkstra(coo_matrix((D,(R,C)),shape=(n+1,n+1)).tocsr(),directed=False,indices=n,return_predecessors=True),None)
  P=np.argwhere(free)
  for t,tn in((2,'기판·배선'),(3,'강판')):
    T=(lab==t)&free; ids=idx[T]; 
    if not len(ids): continue
    for rg,(xa,xb) in {'전원':(216,265),'다이얼':(265,335),'가운데':(335,540),'시작':(540,604)}.items():
      pp=P[ids]; mm=(pp[:,0]*h+x0>=xa)&(pp[:,0]*h+x0<xb); q=ids[mm]
      if not len(q): continue
      j=q[np.argmin(dist[q])]; L=dist[j]; path=[]
      k=j
      while k!=n and k>=0: path.append(k);k=pr[k]
      pt=[tuple(np.round(P[k]*h+[x0,y0,z0],1).tolist()) for k in path[::max(1,len(path)//8)]]
      print(name,tn,rg,'길',round(float(L),1),pt)
Y=np.arange(N[1])[None,:,None]
src=(Y<first[:,None,:])&~sol&(Y*h+y0<-3.0)&(Y*h+y0>-8)
air=~sol|(lab>=2)
run(src,'빈틈만',air)
# 맞닿은 플라스틱 면도 길로 봄: 부품 표면에서 0.5 안 칸을 통과시키지는 못하므로 아래에서 부품별로 따로
