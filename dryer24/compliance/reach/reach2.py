import numpy as np, heapq
exec(open('/tmp/chk1.py').read().split("import pickle")[0])
import cadquery as cq
print('overflow-drum',[ (n,round(S['hose_overflow'].distance(S[n]),1)) for n in S if 'drum' in n][:12])
print('cord-ebox',round(S['power_cord'].distance(S['ebox']),1))
x0,x1,y0,y1,z0,z1=100,480,-12,60,22,250; h=1.0
skip={'plinth_filter_cassette','plinth_sponge','plinth_cassette_seal'}
nx,ny,nz=x1-x0,y1-y0,z1-z0
occ=np.zeros((nx,ny,nz),bool); hv=np.zeros_like(occ)
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
# z 단면으로 채우기: 각 z 층에서 단면 면적 -> 점 판정은 느리므로 y 방향 선 교차로
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin,gp_Pnt,gp_Dir
near_=[n for n in S if n not in skip and not(lambda b:(b.xmax<x0 or b.xmin>x1 or b.ymax<y0 or b.ymin>y1 or b.zmax<z0 or b.zmin>z1))(S[n].BoundingBox())]
print(near_)
for n in near_:
  b=S[n].BoundingBox()
  I=IntCurvesFace_ShapeIntersector(); I.Load(S[n].wrapped,1e-4)
  for i in range(max(0,int(b.xmin-x0)),min(nx,int(b.xmax-x0)+1)):
    for k in range(max(0,int(b.zmin-z0)),min(nz,int(b.zmax-z0)+1)):
      I.Perform(gp_Lin(gp_Pnt(x0+i+.503,-900,z0+k+.497),gp_Dir(0,1,0)),0,2500)
      p=sorted(I.Pnt(q).Y() for q in range(1,I.NbPnt()+1))
      u=[]
      for v in p:
        if not u or v-u[-1]>1e-3:u.append(v)
      for a,c in zip(u[::2],u[1::2]):
        ja,jc=max(0,int(np.ceil(a-y0-.5))),min(ny,int(np.floor(c-y0-.5))+1)
        if jc>ja:
          (hv if n=='harness_drive' else occ)[i,ja:jc,k]=True
from scipy import ndimage as nd
dist=nd.distance_transform_edt(~occ); dh=nd.distance_transform_edt(~hv)

np.savez_compressed('/tmp/occ.npz',occ=occ,hv=hv)
hp=np.argwhere(hv&(nd.binary_erosion(hv)==0))[::7]
for d in (5.6,8.6,12.0):
  best=(1e9,);cnt=0
  sx=np.arange(159+d/2,441-d/2+.1,6); sz=np.arange(43+d/2,244-d/2+.1,6)
  G=np.array([(x-x0-.5,-6-y0,z-z0-.5) for x in sx for z in sz])
  for q in hp:
    v=q-G; L=np.linalg.norm(v,axis=1); ok=(L<110)
    g=G[ok];vv=v[ok]/L[ok][:,None];LL=L[ok]
    if not len(g): continue
    T=np.arange(0,110,1.0)
    P=g[:,None,:]+vv[:,None,:]*T[None,:,None]
    I=np.clip(np.rint(P).astype(int),0,np.array(occ.shape)-1)
    dd=dist[I[...,0],I[...,1],I[...,2]]
    bad=(dd<d/2-0.5)
    stop=np.where(bad.any(1),bad.argmax(1),999)
    hit=stop>=LL-d/2
    # 끝까지 간 뒤 남는 거리
    rem=np.maximum(LL-d/2-np.minimum(stop,LL),0); a=rem.argmin()
    if hit.any(): cnt+=1
    if rem[a]<best[0]: best=(round(float(rem[a]),1),'시작',(g[a]+[x0,y0,z0]).round().tolist(),'고압선',(q+[x0,y0,z0]).tolist())
  print('probe',d,'닿는 점',cnt,'/',len(hp),best)
print('module front y at z108 x155..200:',[int(np.argmax(occ[x-x0,20:,108-z0]))+y0+20 if occ[x-x0,20:,108-z0].any() else None for x in(135,145,150,155,160,200)])
