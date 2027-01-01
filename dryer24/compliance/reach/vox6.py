import numpy as np, heapq
exec(open('/tmp/chk1.py').read().split("import pickle")[0])
import cadquery as cq
x0,x1,y0,y1,z0,z1=100,480,-12,60,22,250; h=1.0
skip={'kick_flap','flap_magnet_1','flap_magnet_2','plinth_filter_cassette','plinth_sponge','plinth_cassette_seal'}
nx,ny,nz=x1-x0,y1-y0,z1-z0
occ=np.zeros((nx,ny,nz),bool); hv=np.zeros_like(occ); fp=np.zeros_like(occ)
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
# z 단면으로 채우기: 각 z 층에서 단면 면적 -> 점 판정은 느리므로 y 방향 선 교차로
from OCP.IntCurvesFace import IntCurvesFace_ShapeIntersector
from OCP.gp import gp_Lin,gp_Pnt,gp_Dir


B=lambda n:[round(v,1) for v in(lambda b:(b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax))(S[n].BoundingBox())]
for n in('front_panel','tank_housing','fill_channel_cover','hose_overflow','harness_drive_sleeve','kick_flap'):
  if n in S: print('bb',n,B(n))

q=S['tank_housing']; bx=lambda a,b,c,d,e,f:cq.Workplane().box(b-a,d-c,f-e,centered=False).translate((a,c,e)).val()
t=q.intersect(bx(0,170,50,580,848.65,850)); print('z848.65 위',round(t.Volume(),1),[[round(v,1) for v in(w.BoundingBox().xmin,w.BoundingBox().xmax,w.BoundingBox().ymin,w.BoundingBox().ymax,w.BoundingBox().zmax)] for w in t.Solids()])
for nm,x,y in(('오른앞',104.9,325.1),('오른뒤',104.9,540.1),('왼뒤',77.9,540.1)):
  c=cq.Workplane().box(4.8,13.8,5.5,centered=False).edges('|Z').fillet(1.5).translate((x,y,842.6)).val(); print('지붕 구멍',nm,'막힘',round(q.intersect(c).Volume(),1))
I=lambda x,y,z:any(k.isInside(cq.Vector(x,y,z)) for k in q.Solids())
print('하우징 덩어리',len(q.Solids()))
for y in(70,200,330,460,470,480,520,540,555):
  z=680.0
  top=max([z+.1*k for k in range(140) if I(21.5,y,z+.1*k)] or [0]); f2=max([z+.1*k for k in range(140) if I(45,y,z+.1*k)] or [0]); print('바닥 y',y,'골 z',round(top,1),'평지 x45 z',round(f2,1))
import pickle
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
          (hv if n=='harness_drive' else fp if n=='front_panel' else occ)[i,ja:jc,k]=True

np.savez_compressed('/tmp/occ6.npz',occ=occ,hv=hv,fp=fp)
b=S['harness_drive_cover'].BoundingBox();print('cover',b.xmin,b.xmax,b.ymin,b.ymax,b.zmin,b.zmax)
