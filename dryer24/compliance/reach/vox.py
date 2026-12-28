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

np.savez_compressed('/tmp/occ2.npz',occ=occ,hv=hv)
b=S['harness_drive_cover'].BoundingBox();print('cover',b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)
W=cq.Workplane('XY').box(2,34,127,centered=False).translate((146.5,2.5,33)).val()
for n in near_:
  if n!='harness_drive_cover':
    d=W.distance(S[n])
    if d<6: print('벽 틈',n,round(d,1))
