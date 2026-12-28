"""조립 접근성: 드럼이 들어간 뒤 손이 모터 풀리에 닿는가, 드럼 처짐 여유, 베어링 자리 턱."""
import json,trimesh,numpy as np
from trimesh.collision import CollisionManager
O='/tmp/hp2/hp2/out/parts/'; P=json.load(open('/tmp/hp2/hp2/out/parts.json'))
heavy={'evaporator','condenser'}
def mesh(n): return trimesh.load(O+n+'.stl')
have=[n for n,p in P.items() if p['step']<=17 and n not in heavy]
cm=CollisionManager()
for n in have: cm.add_object(n,mesh(n))
def cap(a,b,r):
    return trimesh.creation.cylinder(radius=r,segment=[a,b],sections=24)
mot=np.array([525.,360.,125.])
best=[]
for r in (15,20,25,30,40,45):
  ok=[]
  for x1 in range(470,600,10):
    for z1 in range(270,420,10):
      for ye in (230,260,290,320,345):
        a=(x1,-50,z1); b=(x1,ye,z1)
        h1=cm.in_collision_single(cap(a,b,r))
        if h1: continue
        if not cm.in_collision_single(cap(b,(525,ye if ye<345 else 345,150),r)): ok.append((x1,z1,ye))
  best.append((r*2,len(ok),ok[:2])); print(best[-1],flush=True)
  if not ok: break
# 풀리 앞 직선 접근 (공구)
for r in (6,10,15,20,25):
  ok=[(x,z) for x in range(460,598,6) for z in range(40,420,8) if not cm.in_collision_single(cap((x,-50,z),(525,355,140),r))]
  print('straight tool dia',2*r,len(ok),ok[:3])
