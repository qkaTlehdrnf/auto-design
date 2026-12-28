import trimesh,numpy as np,json
from trimesh.collision import CollisionManager
O='/tmp/hp2/hp2/out/parts/'; b=trimesh.load(O+'base_pan.stl')
P=json.load(open('/tmp/hp2/hp2/out/parts.json'));F=json.load(open('/tmp/hp2/hp2/out/fasteners.json'))
cm=CollisionManager()
for n,p in P.items():
    if p['step']<=30 and n not in('evaporator','condenser','aux_condenser') :
        m=trimesh.load(O+n+'.stl')
        if m.bounds[0][2]<21.0: cm.add_object(n,m); print(n,m.bounds[0].round(1),m.bounds[1].round(1))
import glob
for f in F:
    try: m=trimesh.load(O+'FAST__'+f['name']+'.stl')
    except Exception: continue
    if m.bounds[0][2]<21.5: cm.add_object(f['name'],m); print('  F',f['name'],m.bounds[0].round(1))
rad=18; ok=[]
for x in range(25,580,5):
  for y in range(25,620,5):
    c=trimesh.creation.cylinder(radius=rad,segment=[(x,y,-20),(x,y,19.7)],sections=20)
    if not cm.in_collision_single(c):
        # 바로 위에 판이 있는가
        hit=b.contains(np.array([[x+dx,y+dy,20.4] for dx in(-12,0,12) for dy in(-12,0,12)]))
        if hit.all(): ok.append((x,y))
print(len(ok)); 
for t in((60,110),(540,110),(60,520),(540,520),(300,60),(300,600),(300,320)):
  print(t,sorted(ok,key=lambda p:(p[0]-t[0])**2+(p[1]-t[1])**2)[:1])
