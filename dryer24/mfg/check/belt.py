"""벨트 미리 걸기 가능 여부: 아이들러를 벌려 고정했을 때 고리 여유, 뒤쪽에서 고정 핀을 뽑는 직선 경로, 드럼 아래 틈."""
import math,json,trimesh,numpy as np
from trimesh.collision import CollisionManager
from scipy.optimize import brentq
O='/tmp/hp2/hp2/out/parts/'; P=json.load(open('/tmp/hp2/hp2/out/parts.json'))
L=2072.92; C=math.dist((300,530),(525,125)); r=7.5+1.35
def Lo(R):
    a=math.asin((R-r)/C); return 2*math.sqrt(C*C-(R-r)**2)+(math.pi+2*a)*R+(math.pi-2*a)*r
R=brentq(lambda R:Lo(R)-L,250,340); print('아이들러 뺀 벨트 길이(드럼 밀착)',round(Lo(271.35),1),'고리 반지름 여유 mm',round(R-271.35,1))
# 드럼 아래 면: 모듈 덮개 높이 y360~380, 전체
m=trimesh.load(O+'hp_module_upper.stl')
v=m.triangles_center; 
for y0,y1 in((95,555),(360,380)):
    pts=[]
    for y in np.arange(y0,y1+1,5):
        s=m.section([0,1,0],[0,y,0])
        if s is not None: 
            d=np.hypot(s.vertices[:,0]-300,s.vertices[:,2]-530); pts.append((d.min(),y))
    print('덮개~드럼 중심 최소거리',y0,y1,min(pts), '드럼 틈',round(min(pts)[0]-270,2))
names=[n for n,p in P.items() if p['step']<=17 and n not in('evaporator','condenser','idler_arm','idler_pulley')]
cm=CollisionManager()
for n in names: cm.add_object(n,trimesh.load(O+n+'.stl'))
arm=trimesh.load(O+'idler_arm.stl')
ok=[]
for x in range(470,556,3):
  for z in range(206,272,3):
    if not arm.contains([[x,378.2,z]])[0]: continue
    if math.dist((x,z),(545,215))<20: continue
    c=trimesh.creation.cylinder(radius=5,segment=[(x,392,z),(x,680,z)],sections=20)
    h,nm=cm.in_collision_single(c,return_names=True)
    ok.append((x,z,sorted(nm)))
print('핀 후보',len(ok),'막힘 없음',[o[:2] for o in ok if not o[2]][:12]); 
import collections; print(collections.Counter(n for o in ok for n in o[2]).most_common(6))
# 바닥판 받침 자리
